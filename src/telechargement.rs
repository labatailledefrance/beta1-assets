//! Téléchargement des fichiers du manifeste.
//!
//! Le fichier `x` est reçu dans `x.partiel`, vérifié (taille, SHA-256,
//! licence d'un GLB), puis renommé : un fichier présent sous son nom définitif
//! a été vérifié. Comme un `docker pull` : couche reçue, digest contrôlé, puis
//! seulement rendue visible. Les fichiers sont petits (10 Mo au plus) : pas de
//! reprise par plage, on recommence le fichier.

use std::fs::{self, File};
use std::io::{self, Read, Write};
use std::path::{Path, PathBuf};
use std::time::Duration;

use ureq::Agent;

use crate::manifeste::{Asset, Fichier, partiel};
use crate::verification;

pub const AGENT_HTTP: &str =
    concat!("beta1-assets/", env!("CARGO_PKG_VERSION"), " (+https://github.com/labatailledefrance/beta1-assets)");

#[derive(Debug, Clone)]
pub struct Options {
    pub racine: PathBuf,
    pub essais: u32,
    /// Attente après le premier échec, doublée à chaque essai.
    pub attente: Duration,
    /// HTTPS seul, redirections comprises (faux seulement pour les tests).
    pub https_seul: bool,
}

impl Options {
    pub fn nouvelles(racine: PathBuf) -> Self {
        Options { racine, essais: 5, attente: Duration::from_secs(5), https_seul: true }
    }
}

#[derive(Debug, Default)]
pub struct Bilan {
    pub recus: usize,
    pub presents: usize,
    /// (fichier, dernière erreur).
    pub echecs: Vec<(PathBuf, String)>,
}

/// Télécharge les fichiers absents (ou invalides) des `assets`.
pub fn telecharger(assets: &[Asset], o: &Options) -> Bilan {
    let agent: Agent = Agent::config_builder()
        .user_agent(AGENT_HTTP)
        .https_only(o.https_seul)
        .max_redirects(5)
        .timeout_connect(Some(Duration::from_secs(30)))
        .timeout_recv_response(Some(Duration::from_secs(60)))
        .timeout_per_read(Some(Duration::from_secs(60)))
        .build()
        .into();
    let mut b = Bilan::default();
    for a in assets {
        for f in &a.fichier {
            let chemin = f.chemin(&o.racine, a);
            match un_fichier(&agent, a, f, &chemin, o) {
                Ok(Etat::Present) => b.presents += 1,
                Ok(Etat::Recu) => {
                    b.recus += 1;
                    println!("ok {}", chemin.display());
                }
                Err(e) => {
                    eprintln!("échec {} : {e}", chemin.display());
                    b.echecs.push((chemin, e));
                }
            }
        }
    }
    b
}

enum Etat {
    Present,
    Recu,
}

enum Echec {
    /// Inutile de réessayer (404, disque…).
    Definitif(String),
    Passager(String),
}

fn un_fichier(agent: &Agent, a: &Asset, f: &Fichier, but: &Path, o: &Options) -> Result<Etat, String> {
    if but.exists() {
        match verification::verifier(f, &a.licence, but) {
            Ok(()) => return Ok(Etat::Present),
            Err(e) => {
                eprintln!("{} invalide ({e}) : téléchargé à nouveau", but.display());
                fs::remove_file(but).map_err(|e| format!("{}: {e}", but.display()))?;
            }
        }
    }
    let dossier = but.parent().ok_or("chemin sans dossier")?;
    fs::create_dir_all(dossier).map_err(|e| format!("{}: {e}", dossier.display()))?;
    let tmp = partiel(but);
    let mut derniere = String::new();
    for essai in 0..o.essais.max(1) {
        if essai > 0 {
            let attente = o.attente.saturating_mul(1 << (essai - 1).min(10));
            eprintln!("essai {essai} {} dans {} s : {derniere}", but.display(), attente.as_secs());
            std::thread::sleep(attente);
        }
        match recevoir(agent, &f.url, f.octets, &tmp) {
            Ok(()) => {}
            Err(Echec::Definitif(e)) => {
                let _ = fs::remove_file(&tmp);
                return Err(e);
            }
            Err(Echec::Passager(e)) => {
                let _ = fs::remove_file(&tmp);
                derniere = e;
                continue;
            }
        }
        match verification::verifier(f, &a.licence, &tmp) {
            Ok(()) => {
                fs::rename(&tmp, but).map_err(|e| format!("renommage : {e}"))?;
                return Ok(Etat::Recu);
            }
            Err(e) => {
                let _ = fs::remove_file(&tmp);
                // Le contenu publié n'est plus celui du manifeste : réessayer
                // ne changera rien.
                return Err(e);
            }
        }
    }
    Err(derniere)
}

fn echec_http(e: ureq::Error) -> Echec {
    match e {
        ureq::Error::StatusCode(c) if (400..500).contains(&c) && c != 408 && c != 429 => {
            Echec::Definitif(format!("statut HTTP {c}"))
        }
        e => Echec::Passager(e.to_string()),
    }
}

fn recevoir(agent: &Agent, url: &str, octets: u64, tmp: &Path) -> Result<(), Echec> {
    let mut r = agent.get(url).call().map_err(echec_http)?;
    let mut sortie = File::create(tmp).map_err(|e| Echec::Definitif(format!("{}: {e}", tmp.display())))?;
    // Jamais plus que la taille du manifeste (plus un octet, pour détecter un
    // fichier trop long) : un serveur ne remplit pas le disque.
    let mut corps = r.body_mut().as_reader().take(octets + 1);
    let mut tampon = vec![0u8; 1 << 16];
    loop {
        let n = match corps.read(&mut tampon) {
            Ok(0) => break,
            Ok(n) => n,
            Err(e) if e.kind() == io::ErrorKind::Interrupted => continue,
            Err(e) => return Err(Echec::Passager(format!("réception : {e}"))),
        };
        sortie.write_all(&tampon[..n]).map_err(|e| Echec::Passager(format!("écriture : {e}")))?;
    }
    sortie.sync_all().map_err(|e| Echec::Passager(format!("écriture : {e}")))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::verification::tests::dossier;
    use std::collections::HashMap;
    use std::io::{BufRead, BufReader};
    use std::net::TcpListener;

    /// Serveur HTTP minimal : chemin → (statut, corps).
    fn serveur(routes: HashMap<String, (u16, Vec<u8>)>) -> String {
        let l = TcpListener::bind("127.0.0.1:0").unwrap();
        let base = format!("http://{}", l.local_addr().unwrap());
        std::thread::spawn(move || {
            for c in l.incoming() {
                let Ok(mut c) = c else { return };
                let mut lecteur = BufReader::new(c.try_clone().unwrap());
                let mut ligne = String::new();
                lecteur.read_line(&mut ligne).unwrap();
                let chemin = ligne.split_whitespace().nth(1).unwrap_or_default().to_owned();
                loop {
                    let mut h = String::new();
                    lecteur.read_line(&mut h).unwrap();
                    if h.trim().is_empty() {
                        break;
                    }
                }
                let (statut, corps) = routes.get(&chemin).cloned().unwrap_or((404, b"absent".to_vec()));
                let _ =
                    write!(c, "HTTP/1.1 {statut} X\r\nContent-Length: {}\r\nConnection: close\r\n\r\n", corps.len());
                let _ = c.write_all(&corps);
            }
        });
        base
    }

    #[test]
    fn telechargement_direct() {
        let base = serveur(HashMap::from([("/a.wav".to_owned(), (200, b"contenu".to_vec()))]));
        let racine = dossier("direct");
        let (mut f, _) = crate::verification::tests::fichier_pour("a.wav", b"contenu", &dossier("source-a.wav"));
        f.url = format!("{base}/a.wav");
        let mut a = Asset {
            id: "essai".into(),
            titre: "Essai".into(),
            auteur: "x".into(),
            licence: "CC0-1.0".into(),
            page: "https://github.com/x".into(),
            modifications: "aucune".into(),
            remarque: None,
            fichier: vec![f],
        };
        let o = Options {
            essais: 2,
            attente: Duration::from_millis(10),
            https_seul: false,
            ..Options::nouvelles(racine.clone())
        };
        let b = telecharger(std::slice::from_ref(&a), &o);
        assert_eq!((b.recus, b.presents, b.echecs.len()), (1, 0, 0), "{:?}", b.echecs);
        assert_eq!(fs::read(racine.join("essai/a.wav")).unwrap(), b"contenu");
        // Déjà là et valide.
        let b = telecharger(std::slice::from_ref(&a), &o);
        assert_eq!((b.recus, b.presents), (0, 1));
        // Contenu publié différent du manifeste : refusé, rien de visible.
        a.fichier[0].sha256 = "0".repeat(64);
        let b = telecharger(&[a], &o);
        assert_eq!(b.echecs.len(), 1);
        assert!(b.echecs[0].1.contains("SHA-256"), "{:?}", b.echecs);
        assert!(!racine.join("essai/a.wav").exists());
        assert!(!racine.join("essai/a.wav.partiel").exists());
    }
}

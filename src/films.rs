//! Films des tutoriels (`films.toml`, compilé dans le binaire) : tournés dans le jeu, gardés dans une release de ce dépôt,
//! un fichier chacun, et servis tels quels dans `tutoriels/`. La table est figée comme le manifeste ; `assets films`
//! l'écrit depuis un dossier de films.

use std::collections::BTreeMap;
use std::fs;
use std::path::Path;

use beta1_common::asset::{IdAsset, Place};
use beta1_mods::assets::{Genre, verifier_fichier};
use serde::Deserialize;

use crate::conversion::rendus::lier_fichier;
use crate::manifeste::{Asset, Fichier, hexa};
use crate::verification::empreinte;

/// La table du dépôt.
pub const TABLE: &str = include_str!("../films.toml");
/// Dossier des films téléchargés : `<racine>/tutoriels/`.
pub const ID: &str = "tutoriels";
/// Ce qui précède le tag dans l'URL d'un fichier d'une release de ce dépôt.
const RELEASES: &str = "https://github.com/labatailledefrance/beta1-assets/releases/download";
/// Taille d'un film au plus (octets) : le client refuse au-delà.
const OCTETS_MAX: u64 = 10 << 20;
const ENTETE: &str = "\
# Films des tutoriels, tournés dans le jeu. Écrit par `assets films DOSSIER --release TAG > films.toml` : ne pas le modifier à
# la main. Chaque film est un fichier de cette release du dépôt, figé par sa taille et son SHA-256.
";

/// Les films d'une release, par nom.
#[derive(Debug, Default, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Films {
    /// Tag de la release ; vide sans film.
    release: String,
    #[serde(default)]
    film: BTreeMap<String, Empreinte>,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
struct Empreinte {
    octets: u64,
    sha256: String,
}

/// Minuscules, chiffres et tirets.
fn nom_valide(n: &str) -> bool {
    !n.is_empty() && n.len() <= 64 && n.bytes().all(|o| o.is_ascii_lowercase() || o.is_ascii_digit() || o == b'-')
}

fn release_valide(r: &str) -> bool {
    !r.starts_with('.') && r.bytes().all(|o| o.is_ascii_alphanumeric() || matches!(o, b'.' | b'-' | b'_'))
}

impl Films {
    /// Lit et valide une table ; rend toutes les erreurs.
    pub fn lire(texte: &str) -> Result<Films, Vec<String>> {
        let f: Films = toml::from_str(texte).map_err(|e| vec![format!("films.toml illisible : {e}")])?;
        let mut e = Vec::new();
        if !release_valide(&f.release) || (f.release.is_empty() && !f.film.is_empty()) {
            e.push(format!("release refusée : « {} »", f.release));
        }
        for (nom, x) in &f.film {
            if !nom_valide(nom) {
                e.push(format!("{nom} : nom refusé (minuscules, chiffres, tirets)"));
            }
            if x.octets == 0 || x.octets > OCTETS_MAX {
                e.push(format!("{nom} : {} octets", x.octets));
            }
            if !hexa(&x.sha256, 64) {
                e.push(format!("{nom} : sha256 invalide"));
            }
        }
        if e.is_empty() { Ok(f) } else { Err(e) }
    }

    /// Les films du dépôt, validés.
    pub fn charger() -> Result<Films, Vec<String>> {
        Films::lire(TABLE)
    }

    pub fn noms(&self) -> Vec<String> {
        self.film.keys().cloned().collect()
    }

    /// Ce qu'il faut télécharger, comme un asset du manifeste ; rien sans film.
    pub fn source(&self) -> Option<Asset> {
        let fichier = |(nom, x): (&String, &Empreinte)| Fichier {
            url: format!("{RELEASES}/{}/{nom}.ivf", self.release),
            nom: format!("{nom}.ivf"),
            octets: x.octets,
            sha256: x.sha256.clone(),
        };
        (!self.film.is_empty()).then(|| Asset {
            id: ID.to_owned(),
            titre: "Films des tutoriels".to_owned(),
            auteur: "La Bataille de France".to_owned(),
            licence: "CC-BY-SA-4.0".to_owned(),
            page: format!("https://github.com/labatailledefrance/beta1-assets/releases/tag/{}", self.release),
            modifications: "aucune".to_owned(),
            remarque: None,
            fichier: self.film.iter().map(fichier).collect(),
        })
    }

    /// Pose dans la publication `sortie` les films téléchargés sous `racine` ; rend leur nombre.
    pub fn poser(&self, racine: &Path, sortie: &Path) -> Result<usize, String> {
        for nom in self.film.keys() {
            let source = racine.join(ID).join(format!("{nom}.ivf"));
            verifier_fichier(&source, Genre::Film).map_err(|e| format!("film « {nom} » : {e}"))?;
            let but =
                sortie.join(IdAsset::lire(nom).ok_or_else(|| format!("« {nom} » illisible"))?.chemin(Place::Film));
            let dossier = but.parent().ok_or("chemin sans dossier")?;
            fs::create_dir_all(dossier).map_err(|e| format!("{} : {e}", dossier.display()))?;
            lier_fichier(&source, &but)?;
        }
        Ok(self.film.len())
    }
}

/// La table des films de ce dossier, que porte cette release.
pub fn table(dossier: &Path, release: &str) -> Result<String, String> {
    let refus = |e: std::io::Error| format!("{} : {e}", dossier.display());
    let mut noms = Vec::new();
    for f in fs::read_dir(dossier).map_err(refus)? {
        let nom = f.map_err(refus)?.file_name().to_string_lossy().into_owned();
        noms.extend(nom.strip_suffix(".ivf").map(str::to_owned));
    }
    noms.sort();
    let mut t = format!("{ENTETE}\nrelease = \"{release}\"\n");
    for nom in noms {
        let chemin = dossier.join(format!("{nom}.ivf"));
        verifier_fichier(&chemin, Genre::Film).map_err(|e| format!("film « {nom} » : {e}"))?;
        let (sha256, octets) = empreinte(&chemin).map_err(|e| format!("{} : {e}", chemin.display()))?;
        t.push_str(&format!("\n[film.{nom}]\noctets = {octets}\nsha256 = \"{sha256}\"\n"));
    }
    Films::lire(&t).map_err(|e| e.join("\n"))?;
    Ok(t)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::verification::tests::dossier;

    fn film() -> Vec<u8> {
        let mut o = b"DKIF\0\0\x20\0AV01".to_vec();
        o.resize(100, 0);
        o
    }

    #[test]
    fn les_films_du_depot() {
        let f = Films::charger().unwrap_or_else(|e| panic!("{}", e.join("\n")));
        assert_eq!(f.source().map_or(0, |a| a.fichier.len()), f.noms().len());
        assert!(TABLE.starts_with(ENTETE), "à refaire avec `assets films`");
    }

    /// Du dossier à la table, puis de la table à la publication.
    #[test]
    fn un_dossier_de_films() {
        let (racine, sortie) = (dossier("films"), dossier("films-sortie"));
        let d = racine.join(ID);
        fs::create_dir_all(&d).unwrap();
        for nom in ["tirer-1.ivf", "bouger-2.ivf"] {
            fs::write(d.join(nom), film()).unwrap();
        }
        fs::write(d.join("notes.txt"), "pas un film").unwrap();
        let f = Films::lire(&table(&d, "tutoriels-1").unwrap()).unwrap();
        assert_eq!(f.noms(), ["bouger-2", "tirer-1"]);
        let a = f.source().unwrap();
        assert_eq!(a.fichier[1].url, format!("{RELEASES}/tutoriels-1/tirer-1.ivf"));
        assert_eq!((a.fichier[1].octets, a.fichier[1].chemin(&racine, &a)), (100, d.join("tirer-1.ivf")));
        assert_eq!(f.poser(&racine, &sortie), Ok(2));
        assert_eq!(fs::read(sortie.join("tutoriels/bouger-2.ivf")).unwrap(), film());
        // Un film sans release, ou qui n'en est pas un.
        assert!(table(&d, "").is_err() && table(&d, "a/b").is_err());
        fs::write(d.join("faux.ivf"), "RIFF").unwrap();
        assert!(table(&d, "tutoriels-1").unwrap_err().contains("faux"));
    }

    #[test]
    fn sans_film() {
        let f = Films::lire("release = \"\"").unwrap();
        assert!(f.source().is_none() && f.noms().is_empty());
        assert_eq!(f.poser(Path::new("/absent"), Path::new("/absent")), Ok(0));
    }

    #[test]
    fn refus() {
        let bonne = format!("release = \"r\"\n[film.a-1]\noctets = 9\nsha256 = \"{}\"\n", "0".repeat(64));
        assert!(Films::lire(&bonne).is_ok());
        for (a, b) in [
            ("release = \"r\"", "release = \"\""),
            ("release = \"r\"", "release = \"../r\""),
            ("film.a-1", "film.A"),
            ("film.a-1", "film.\"../a\""),
            ("octets = 9", "octets = 0"),
            ("octets = 9", "octets = 99999999"),
            ("sha256 = \"0", "sha256 = \"g"),
            ("octets = 9", "octets = 9\ninconnu = 1"),
        ] {
            assert!(bonne.contains(a) && Films::lire(&bonne.replacen(a, b, 1)).is_err(), "accepté : {a} → {b}");
        }
    }
}

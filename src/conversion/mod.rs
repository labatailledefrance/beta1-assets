//! Production des assets du jeu.
//!
//! Sortie, servie aux clients :
//! - `modeles/`, faits par les scripts de `blender/` : personnages animés en `.vat` ; arbres en `arbres.p24a` et
//!   `arbres.p24t` ; véhicules, aéronefs, navires, munitions en vol, armes portées et monuments en
//!   `vehicules/<nom>.p24v`, un fichier par modèle (format : `blender/glb.py`) ; constructions, épaves, cargaison et
//!   mobilier urbain en `constructions-projet.p24v`, `epaves-projet.p24v` et `objets-projet.p24v` ; planches
//!   d'effets en `.p24t` ; et les matières des murs, des toits, des sols et des chaussées, calculées ici, en
//!   `surfaces.p24s` ([`surfaces`]) ;
//! - `sons/` : WAV mono 16 bits, calculés ([`sons`], et l'inventaire) ;
//! - `icones/` : icônes provisoires (PNG) ; `modeles/effets-provisoires.p24t` : planches provisoires
//!   ([`provisoires`], depuis `inventaire.toml`) ;
//! - `polices/` : VT323, Jersey 10, OpenDyslexic, DotGothic16 et leurs licences ;
//! - `ATTRIBUTIONS.md`, pour l'écran de crédits.
//!
//! Blender ne sert qu'aux maillages et aux animations ; le reste est en Rust.

pub mod dessin;
pub mod mt;
pub mod provisoires;
pub mod rendus;
pub mod sons;
pub mod surfaces;
pub mod wav;

use std::ffi::OsStr;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::thread;

use crate::attributions;
use crate::inventaire::Inventaire;
use crate::manifeste::Asset;
use surfaces::Photos;

/// Polices : (id du manifeste, fichier téléchargé, nom servi). VT323 et Jersey 10
/// (titres) sont celles de l'interface et du site ; OpenDyslexic, celle de l'option
/// d'accessibilité pour la dyslexie ; DotGothic16 reste pour les clients d'avant.
pub const POLICES: [(&str, &str, &str); 8] = [
    ("dotgothic16", "DotGothic16-Regular.ttf", "DotGothic16-Regular.ttf"),
    ("dotgothic16", "OFL.txt", "DotGothic16-OFL.txt"),
    ("vt323", "VT323-Regular.ttf", "VT323-Regular.ttf"),
    ("vt323", "OFL.txt", "VT323-OFL.txt"),
    ("jersey10", "Jersey10-Regular.ttf", "Jersey10-Regular.ttf"),
    ("jersey10", "OFL.txt", "Jersey10-OFL.txt"),
    ("opendyslexic", "OpenDyslexic-Regular.otf", "OpenDyslexic-Regular.otf"),
    ("opendyslexic", "OFL.txt", "OpenDyslexic-OFL.txt"),
];

/// Tous les fichiers lus par la conversion : des polices.
pub fn entrees() -> impl Iterator<Item = (&'static str, &'static str)> {
    surfaces::ajourees::POLICES.into_iter().chain(POLICES.map(|(id, nom, _)| (id, nom)))
}

/// Blender, sans fenêtre.
#[derive(Debug, Clone)]
pub struct Blender {
    pub executable: PathBuf,
    /// Dossier des scripts Blender ([`SCRIPTS`]).
    pub scripts: PathBuf,
    /// Cache des rendus, adressé par leurs entrées ([`rendus`]) ; aucun : tout est rendu.
    pub cache: Option<PathBuf>,
}

impl Blender {
    /// Première ligne de `--version` : une entrée de chaque rendu.
    pub fn version(&self) -> Result<String, String> {
        let v = Command::new(&self.executable)
            .arg("--version")
            .output()
            .map_err(|e| format!("{} : {e}", self.executable.display()))?;
        Ok(String::from_utf8_lossy(&v.stdout).lines().next().unwrap_or_default().to_owned())
    }

    /// Lance un script de [`Blender::scripts`] avec ces arguments.
    pub fn lancer(&self, script: &str, arguments: &[&OsStr]) -> Result<(), String> {
        let etat = Command::new(&self.executable)
            .args(["-b", "--factory-startup", "--python-exit-code", "1", "-P"])
            .arg(self.scripts.join(script))
            .arg("--")
            .args(arguments)
            .status()
            .map_err(|e| format!("{} : {e}", self.executable.display()))?;
        if etat.success() { Ok(()) } else { Err(format!("Blender, {script} : {etat}")) }
    }

    /// Pose dans `sortie` ce que `rendre` produit (dans le dossier donné), repris du cache si sa clé y
    /// est ; rend s'il l'a été.
    pub fn poser(
        &self,
        cle: &str,
        sortie: &Path,
        rendre: impl FnOnce(&Path) -> Result<(), String>,
    ) -> Result<bool, String> {
        let Some(cache) = &self.cache else { return rendre(sortie).map(|()| false) };
        fs::create_dir_all(cache).map_err(|e| format!("{}: {e}", cache.display()))?;
        rendus::poser(cache, cle, sortie, rendre)
    }
}

/// Un Blender à la fois par tranche de tant de cœurs : l'ombre se calcule sur plusieurs, le reste d'un modèle sur un seul.
const COEURS: usize = 3;
/// Scripts assez longs pour être partagés entre plusieurs Blender, et en combien de lots au plus.
const LOTS: [(&str, usize); 1] = [("terrestres.py", 4)];

/// Scripts Blender, dans l'ordre où la conversion les lance : les plus longs d'abord.
pub const SCRIPTS: [&str; 22] = [
    "terrestres.py",
    "personnages.py",
    "effets.py",
    "flotte.py",
    "civils.py",
    "arbres.py",
    "a400m.py",
    "rafale.py",
    "avions.py",
    "helicos.py",
    "pha-mistral.py",
    "eda-r.py",
    "eda-s.py",
    "ctm.py",
    "ferry.py",
    "roulier.py",
    "trains.py",
    "constructions.py",
    "monuments.py",
    "munitions.py",
    "objets.py",
    "armement.py",
];

/// Fait `faire` sur chacun de `travaux`, `n` à la fois ; après un échec, plus rien n'est commencé.
fn repartir<T: Sync>(n: usize, travaux: &[T], faire: impl Fn(&T) -> Result<(), String> + Sync) -> Result<(), String> {
    let suivant = AtomicUsize::new(0);
    let atelier = || -> Result<(), String> {
        while let Some(t) = travaux.get(suivant.fetch_add(1, Ordering::Relaxed)) {
            faire(t).inspect_err(|_| suivant.store(travaux.len(), Ordering::Relaxed))?;
        }
        Ok(())
    };
    thread::scope(|s| {
        let fils: Vec<_> = (0..n).map(|_| s.spawn(atelier)).collect();
        // Tous attendus : la première erreur est rendue une fois les autres rendus finis.
        let faits: Vec<_> =
            fils.into_iter().map(|f| f.join().unwrap_or_else(|_| Err("rendu interrompu".into()))).collect();
        faits.into_iter().collect()
    })
}

/// Rend tous les scripts dans `modeles`, plusieurs à la fois si la machine a de quoi.
fn rendre(b: &Blender, racine: &Path, modeles: &Path) -> Result<(), String> {
    let version = b.version()?;
    let ateliers = thread::available_parallelism().map_or(1, |n| n.get() / COEURS).clamp(1, SCRIPTS.len());
    repartir(ateliers, &SCRIPTS, |&script| {
        let cle = rendus::cle(script, &rendus::contenu(&b.scripts, script)?, &version);
        let lots = LOTS.iter().find(|l| l.0 == script).map_or(1, |l| l.1.min(ateliers));
        let noms: Vec<String> = (1..=lots).map(|k| format!("lot:{k}/{lots}")).collect();
        let repris = b.poser(&cle, modeles, |dossier| match lots {
            1 => b.lancer(script, &[racine.as_os_str(), dossier.as_os_str()]),
            _ => {
                repartir(lots, &noms, |lot| b.lancer(script, &[racine.as_os_str(), dossier.as_os_str(), lot.as_ref()]))
            }
        })?;
        println!("{script} : rendu {cle} {}", if repris { "repris du cache" } else { "fait" });
        Ok(())
    })
}

fn ecrire(chemin: &Path, contenu: &[u8]) -> Result<(), String> {
    fs::write(chemin, contenu).map_err(|e| format!("{}: {e}", chemin.display()))
}

/// Convertit les fichiers téléchargés sous `racine` ; `photos` : celles que des mods donnent aux matières
/// ([`crate::mods::photos`]).
pub fn convertir(
    assets: &[Asset],
    racine: &Path,
    photos: &Photos,
    sortie: &Path,
    blender: Option<&Blender>,
) -> Result<(), String> {
    let manquants: Vec<String> = entrees()
        .filter(|(id, nom)| !racine.join(id).join(nom).exists())
        .map(|(id, nom)| format!("{id}/{nom}"))
        .collect();
    if !manquants.is_empty() {
        return Err(format!("fichiers absents (assets telecharger) : {}", manquants.join(", ")));
    }
    let modeles = sortie.join("modeles");
    let polices = sortie.join("polices");
    for d in [&modeles, &polices] {
        fs::create_dir_all(d).map_err(|e| format!("{}: {e}", d.display()))?;
    }
    ecrire(&modeles.join("surfaces.p24s"), &surfaces::convertir(racine, photos)?)?;
    println!(
        "surfaces : {} opaques, {} ajourées ({})",
        surfaces::OPAQUES,
        surfaces::ajourees::AJOUREES,
        surfaces::noms().join(", ")
    );
    let s = sons::convertir(&sortie.join("sons"))?;
    println!("sons : {} fichiers", s.len());
    let inventaire = Inventaire::charger().map_err(|e| e.join("\n"))?;
    let p = provisoires::convertir(sortie, &inventaire)?;
    println!("provisoires (sons, icônes, effets) : {p} fichiers");
    for (id, nom, but) in POLICES {
        fs::copy(racine.join(id).join(nom), polices.join(but)).map_err(|e| format!("{id}/{nom}: {e}"))?;
    }
    ecrire(&sortie.join("ATTRIBUTIONS.md"), attributions::generer(assets).as_bytes())?;
    if let Some(b) = blender {
        rendre(b, racine, &modeles)?;
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::manifeste;

    #[test]
    fn chaque_travail_est_fait_une_fois() {
        let faits: [AtomicUsize; 9] = Default::default();
        for n in [1, 4, 20] {
            repartir(n, &faits, |f| {
                f.fetch_add(1, Ordering::Relaxed);
                Ok(())
            })
            .unwrap();
        }
        assert!(faits.iter().all(|f| f.load(Ordering::Relaxed) == 3));
    }

    #[test]
    fn un_echec_arrete_la_suite() {
        let faits = AtomicUsize::new(0);
        let r = repartir(1, &[1, 2, 3, 4], |k| {
            faits.fetch_add(1, Ordering::Relaxed);
            if *k == 2 { Err("panne".to_string()) } else { Ok(()) }
        });
        assert_eq!((r, faits.into_inner()), (Err("panne".into()), 2));
    }

    /// Les lots d'un script sont ceux que le script comprend.
    #[test]
    fn les_scripts_partages_savent_leurs_lots() {
        let scripts = Path::new(env!("CARGO_MANIFEST_DIR")).join("blender");
        for (script, lots) in LOTS {
            assert!(SCRIPTS.contains(&script) && lots > 1);
            assert!(fs::read_to_string(scripts.join(script)).unwrap().contains("startswith('lot:')"), "{script}");
        }
    }

    /// Chaque fichier lu par la conversion est au manifeste.
    #[test]
    fn entrees_au_manifeste() {
        let assets = manifeste::charger().unwrap_or_else(|e| panic!("{}", e.join("\n")));
        for (id, nom) in entrees() {
            let a = assets.iter().find(|a| a.id == id).unwrap_or_else(|| panic!("asset absent : {id}"));
            assert!(a.fichier.iter().any(|f| f.nom == nom), "{id}/{nom} absent du manifeste");
        }
    }

    /// Chaque asset du manifeste sert à la conversion.
    #[test]
    fn aucun_asset_inutile() {
        let assets = manifeste::charger().unwrap_or_else(|e| panic!("{}", e.join("\n")));
        for a in &assets {
            assert!(entrees().any(|(id, _)| id == a.id), "{} n'est utilisé par aucune conversion", a.id);
        }
    }
}

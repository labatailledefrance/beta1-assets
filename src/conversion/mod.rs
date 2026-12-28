//! Conversion des fichiers téléchargés en assets du jeu.
//!
//! Sortie (celle de P-26, servie aux clients) :
//! - `modeles/` : véhicules en GLB, personnages en `.vat`, arbres en
//!   `arbres.p24a` et `arbres.p24t` (modélisés par `blender/arbres.py`, sans source), véhicules, aéronefs et navires militaires
//!   texturés en `vehicules/<nom>.p24v` (un fichier par modèle), constructions en
//!   `constructions.p24v` et, modélisées par `blender/constructions.py` sans source, en
//!   `constructions-projet.p24v` (Blender, scripts de `blender/`), `textures.p24t`, matières des
//!   bâtiments vus de près en `matieres.p24m`, matières des murs, des toits, des sols et des
//!   chaussées calculées sans source en `surfaces.p24s` ; véhicules militaires et civils, hélicoptères,
//!   avions et drones à hélices, trains, frégates, patrouilleurs, vedettes, cargos et munitions en
//!   vol, armes et outils portés vus seuls, monuments, modélisés par `blender/terrestres.py`,
//!   `civils.py`, `helicos.py`, `avions.py`, `trains.py`, `flotte.py`, `munitions.py`, `armement.py`
//!   et `monuments.py` sans source, en `vehicules/<nom>.p24v` ; épaves (`blender/civils.py`) en `epaves-projet.p24v` ;
//!   cargaison et mobilier urbain, modélisés par `blender/objets.py` sans source, en
//!   `objets-projet.p24v` ;
//! - `sons/` : WAV mono 16 bits et deux OGG, et les sons provisoires ;
//! - `icones/` : icônes provisoires (PNG) ; `modeles/effets-provisoires.p24t` et
//!   `modeles/textures-provisoires.p24t` : planches et textures provisoires
//!   ([`provisoires`], depuis `inventaire.toml`) ;
//! - `polices/` : VT323, Jersey 10, OpenDyslexic, DotGothic16 et leurs licences ;
//! - `ATTRIBUTIONS.md`, pour l'écran de crédits.
//!
//! Blender ne sert qu'aux maillages et aux animations ; le reste est en Rust.

pub mod dessin;
pub mod matieres;
pub mod mt;
pub mod provisoires;
pub mod rendus;
pub mod sons;
pub mod surfaces;
pub mod textures;
pub mod wav;

use std::ffi::OsStr;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

use crate::attributions;
use crate::inventaire::Inventaire;
use crate::manifeste::Asset;

/// Modèles lus par les scripts Blender (id du manifeste, fichier).
pub const ENTREES_BLENDER: [(&str, &str); 46] = [
    ("leclerc", "char_leclerc.glb"),
    ("vbci", "vbci_low_poly.glb"),
    ("rafale", "dassault_rafale.glb"),
    ("charles-de-gaulle", "charles_de_gaulle_aircraft_carrier.glb"),
    ("quaternius-truck", "truck2.glb"),
    ("quaternius-tree", "tree.glb"),
    ("quaternius-swat", "swat.glb"),
    // Forces armées (blender/militaires.py).
    ("rran81-caesar", "caesar.glb"),
    ("rran81-crotale-ng", "crotale-ng.glb"),
    ("rran81-ebrc-jaguar", "ebrc-jaguar.glb"),
    ("rran81-gbc-180", "gbc-180.glb"),
    ("rran81-leclerc", "leclerc.glb"),
    ("rran81-leclerc-xlr", "leclerc-xlr.glb"),
    ("rran81-mirage-2000d-multirole", "mirage-2000d-multirole.glb"),
    ("rran81-mirage-2000d-strike", "mirage-2000d-strike.glb"),
    ("rran81-mirage-2000d-strike-2", "mirage-2000d-strike-2.glb"),
    ("rran81-mirage-2000d-strike-3", "mirage-2000d-strike-3.glb"),
    ("rran81-mirage-2000d-strike-4", "mirage-2000d-strike-4.glb"),
    ("rran81-mirage-2000-5f", "mirage-5f.glb"),
    ("rran81-mmp", "mmp.glb"),
    ("rran81-nh90-caiman", "nh90-caiman.glb"),
    ("rran81-pvp", "pvp.glb"),
    ("rran81-rafale-c-air-air", "rafale-c-air-to-air.glb"),
    ("rran81-rafale-c-air-air-2", "rafale-c-air-to-air-2.glb"),
    ("rran81-rafale-c-cas-2", "rafale-c-cas-2.glb"),
    ("rran81-rafale-c-cas-3", "rafale-c-cas-3.glb"),
    ("rran81-rafale-c-cas-aasm", "rafale-c-cas-aasm.glb"),
    ("rran81-samp-t-mamba", "samp-t-mamba.glb"),
    ("rran81-spyranger", "spyranger.glb"),
    ("rran81-tigre-had-aa", "tigre-had-aa.glb"),
    ("rran81-tigre-had-atgm", "tigre-had-atgm.glb"),
    ("rran81-tigre-hap-aa", "tigre-hap-aa.glb"),
    ("rran81-vbci", "vbci.glb"),
    ("rran81-vbmr-griffon", "vbmr-griffon.glb"),
    ("rran81-vbmr-griffon-command", "vbmr-griffon-command.glb"),
    ("rran81-vbmr-griffon-mepac", "vbmr-griffon-mepac.glb"),
    ("rran81-vbmr-griffon-voa", "vbmr-griffon-voa.glb"),
    ("rran81-vcp", "vcp.glb"),
    ("rran81-vps", "vps.glb"),
    ("rran81-vt4", "vt4.glb"),
    // Constructions (blender/militaires.py).
    ("kidosn-hesco", "hesco.glb"),
    ("endbored-bremer", "bremer.glb"),
    ("drcrazzie-conteneurs", "container_pack.glb"),
    ("lafayette50-sna-suffren", "sna-suffren.glb"),
    ("matte0-snle-le-triomphant", "snle-le-triomphant.glb"),
    ("javierfernandez-porte-conteneurs", "cargo-ship.glb"),
];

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

/// Tous les fichiers lus par la conversion, ceux de Blender en premier.
pub fn entrees() -> Vec<(&'static str, &'static str)> {
    let mut e: Vec<(&str, &str)> = ENTREES_BLENDER.to_vec();
    e.extend(textures::COUCHES.iter().map(|(id, nom, _)| (*id, *nom)));
    for (id, nom, _) in textures::BATIMENTS {
        if !e.contains(&(id, nom)) {
            e.push((id, nom));
        }
    }
    e.extend(matieres::entrees().into_iter().filter(|x| !e.contains(x)).collect::<Vec<_>>());
    e.extend(sons::ENTREES);
    e.extend(POLICES.iter().map(|(id, nom, _)| (*id, *nom)));
    e
}

/// Fichiers lus par une conversion sans Blender.
pub fn entrees_sans_blender() -> Vec<(&'static str, &'static str)> {
    entrees().split_off(ENTREES_BLENDER.len())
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

/// Scripts Blender, dans l'ordre de la conversion.
pub const SCRIPTS: [&str; 24] = [
    "vehicules.py",
    "personnages.py",
    "arbres.py",
    "militaires.py",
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
    "flotte.py",
    "terrestres.py",
    "civils.py",
    "trains.py",
    "constructions.py",
    "monuments.py",
    "munitions.py",
    "objets.py",
    "armement.py",
    "effets.py",
];

fn ecrire(chemin: &Path, contenu: &[u8]) -> Result<(), String> {
    fs::write(chemin, contenu).map_err(|e| format!("{}: {e}", chemin.display()))
}

/// Convertit les fichiers téléchargés sous `racine` ; `photos` : la même racine, où des mods ont remplacé des
/// photos de textures ([`crate::mods::photos`]).
pub fn convertir(
    assets: &[Asset],
    racine: &Path,
    photos: Option<&Path>,
    sortie: &Path,
    blender: Option<&Blender>,
) -> Result<(), String> {
    let requises = if blender.is_some() { entrees() } else { entrees_sans_blender() };
    let manquants: Vec<String> = requises
        .into_iter()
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
    let photos = photos.unwrap_or(racine);
    ecrire(&modeles.join("textures.p24t"), &textures::convertir(photos)?)?;
    println!("textures : {} couches", textures::COUCHES.len());
    ecrire(&modeles.join("batiments.p24t"), &textures::convertir_batiments(photos)?)?;
    println!("grain des bâtiments : {} couches", textures::BATIMENTS.len());
    ecrire(&modeles.join("matieres.p24m"), &matieres::convertir(photos)?)?;
    println!("matières des bâtiments : {} opaques, {} ajourées", matieres::OPAQUES, matieres::AJOUREES);
    ecrire(&modeles.join("surfaces.p24s"), &surfaces::convertir(racine)?)?;
    println!(
        "surfaces : {} opaques, {} ajourées ({})",
        surfaces::OPAQUES,
        matieres::AJOUREES,
        surfaces::noms().join(", ")
    );
    ecrire(&modeles.join("sol.p24t"), &textures::convertir_sol(photos)?)?;
    println!("grain du sol : {} couches", textures::SOL.len());
    let s = sons::convertir(racine, &sortie.join("sons"))?;
    println!("sons : {} fichiers", s.len());
    let inventaire = Inventaire::charger().map_err(|e| e.join("\n"))?;
    let p = provisoires::convertir(racine, sortie, &inventaire)?;
    println!("provisoires (sons, icônes, effets, textures) : {p} fichiers");
    for (id, nom, but) in POLICES {
        fs::copy(racine.join(id).join(nom), polices.join(but)).map_err(|e| format!("{id}/{nom}: {e}"))?;
    }
    ecrire(&sortie.join("ATTRIBUTIONS.md"), attributions::generer(assets).as_bytes())?;
    if let Some(b) = blender {
        let version = b.version()?;
        for script in SCRIPTS {
            let cle = rendus::cle(script, &rendus::contenu(&b.scripts, script)?, &version, assets);
            let rendre = |dossier: &Path| b.lancer(script, &[racine.as_os_str(), dossier.as_os_str()]);
            let repris = b.poser(&cle, &modeles, rendre)?;
            println!("{script} : rendu {cle} {}", if repris { "repris du cache" } else { "fait" });
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::manifeste;

    /// Chaque fichier lu par la conversion est au manifeste (téléchargé ou extrait).
    #[test]
    fn entrees_au_manifeste() {
        let assets = manifeste::charger().unwrap_or_else(|e| panic!("{}", e.join("\n")));
        for (id, nom) in entrees() {
            let a = assets.iter().find(|a| a.id == id).unwrap_or_else(|| panic!("asset absent : {id}"));
            let present = a.fichier.iter().any(|f| f.nom == nom || f.extraits().any(|(_, n)| n == nom));
            assert!(present, "{id}/{nom} absent du manifeste");
        }
    }

    /// Chaque asset du manifeste sert à la conversion.
    #[test]
    fn aucun_asset_inutile() {
        let assets = manifeste::charger().unwrap_or_else(|e| panic!("{}", e.join("\n")));
        let e = entrees();
        for a in &assets {
            assert!(e.iter().any(|(id, _)| *id == a.id), "{} n'est utilisé par aucune conversion", a.id);
        }
    }
}

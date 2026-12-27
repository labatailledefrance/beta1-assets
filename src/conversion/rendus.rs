//! Cache des rendus Blender, adressé par leurs entrées (F-03, 2026-12-01).
//!
//! Un script Blender (planches d'effets, modèles convertis) est long à rendre :
//! les planches du feu prennent environ 13 minutes. Le Job `assets` tourne à
//! chaque installation du chart et produit une nouvelle publication dès que
//! l'image change ; sans cache, tout serait rendu à nouveau pour une ligne du
//! manifeste.
//!
//! Chaque rendu a une **clé** : le hash de ses seules entrées (le script, les
//! modules du dossier qu'il importe, la version de Blender et, s'il lit des
//! sources, leurs empreintes au manifeste).
//! Il est rangé sous `<cache>/<clé>/` ; un rendu dont la clé existe est repris
//! (lien physique, copie à défaut) au lieu d'être refait. Comme un cache de
//! build : on ne recompile que ce dont une entrée a changé. Le rendu n'a pas à
//! être identique octet pour octet d'une fois sur l'autre : la clé porte sur ce
//! qui entre, pas sur ce qui sort.

use std::fs;
use std::path::Path;

use sha2::{Digest, Sha256};

use crate::manifeste::Asset;

/// Version du format de la clé : la changer refait tous les rendus.
const VERSION: &str = "rendus 1";
/// Marqueur d'un rendu terminé.
const FAIT: &str = "FAIT";

/// Scripts qui ne lisent aucune source : leur clé ne dépend pas du manifeste.
pub const SANS_SOURCES: [&str; 20] = [
    "a400m.py",
    "armement.py",
    "avions.py",
    "civils.py",
    "constructions.py",
    "ctm.py",
    "eda-r.py",
    "eda-s.py",
    "effets.py",
    "ferry.py",
    "flotte.py",
    "helicos.py",
    "monuments.py",
    "munitions.py",
    "objets.py",
    "pha-mistral.py",
    "rafale.py",
    "roulier.py",
    "terrestres.py",
    "trains.py",
];

/// Modules nommés par une ligne d'import Python (`from x import …`, `import x, y as z`).
fn importes(ligne: &str) -> Vec<&str> {
    let noms = if let Some(suite) = ligne.strip_prefix("from ") {
        suite.split(" import ").next().unwrap_or_default()
    } else {
        ligne.strip_prefix("import ").unwrap_or_default()
    };
    noms.split(',').filter_map(|n| n.split_whitespace().next()).collect()
}

/// Fichiers dont dépend un rendu : le script, puis les modules du même dossier
/// qu'il importe, de proche en proche.
fn fichiers(scripts: &Path, script: &str) -> Result<Vec<(String, String)>, String> {
    let mut noms = vec![script.to_string()];
    let mut lus: Vec<(String, String)> = Vec::new();
    while let Some(nom) = noms.get(lus.len()).cloned() {
        let chemin = scripts.join(&nom);
        let texte = fs::read_to_string(&chemin).map_err(|e| format!("{}: {e}", chemin.display()))?;
        for module in texte.lines().flat_map(importes) {
            let module = format!("{module}.py");
            if !noms.contains(&module) && scripts.join(&module).is_file() {
                noms.push(module);
            }
        }
        lus.push((nom, texte));
    }
    Ok(lus)
}

/// Texte dont dépend un rendu : le script et les modules qu'il importe.
pub fn contenu(scripts: &Path, script: &str) -> Result<Vec<u8>, String> {
    Ok(fichiers(scripts, script)?.into_iter().flat_map(|(_, texte)| texte.into_bytes()).collect())
}

/// Clé d'un rendu : script, version de Blender, et empreintes des sources s'il en lit.
pub fn cle(script: &str, contenu: &[u8], blender: &str, assets: &[Asset]) -> String {
    let mut sources = String::new();
    if !SANS_SOURCES.contains(&script) {
        for a in assets {
            for f in &a.fichier {
                sources.push_str(&format!("\n{}/{} {}", a.id, f.nom, f.sha256));
            }
        }
    }
    cle_de(script, contenu, blender, &sources)
}

/// Clé d'un rendu dont `sources` dit tout ce qui y entre, en plus du script et de Blender.
pub fn cle_de(script: &str, contenu: &[u8], blender: &str, sources: &str) -> String {
    let mut h = Sha256::new();
    h.update(VERSION.as_bytes());
    h.update([0]);
    h.update(script.as_bytes());
    h.update([0]);
    h.update(contenu);
    h.update([0]);
    h.update(blender.as_bytes());
    h.update(sources.as_bytes());
    h.finalize().iter().take(16).map(|o| format!("{o:02x}")).collect()
}

/// Lien physique de `src` en `dst` (copie si le lien échoue). Ce qui était en `dst` est retiré, jamais
/// récrit : ce peut être un lien vers un rendu du cache.
pub fn lier_fichier(src: &Path, dst: &Path) -> Result<(), String> {
    let _ = fs::remove_file(dst);
    if fs::hard_link(src, dst).is_err() {
        fs::copy(src, dst).map_err(|e| format!("{} → {}: {e}", src.display(), dst.display()))?;
    }
    Ok(())
}

/// Lien physique de chaque fichier de `de` dans `vers` (copie si le lien échoue).
fn lier(de: &Path, vers: &Path) -> Result<usize, String> {
    let mut n = 0;
    for e in fs::read_dir(de).map_err(|e| format!("{}: {e}", de.display()))? {
        let e = e.map_err(|e| format!("{}: {e}", de.display()))?;
        let nom = e.file_name();
        if nom == FAIT {
            continue;
        }
        let (src, dst) = (e.path(), vers.join(&nom));
        if e.file_type().map_err(|e| e.to_string())?.is_dir() {
            fs::create_dir_all(&dst).map_err(|e| format!("{}: {e}", dst.display()))?;
            n += lier(&src, &dst)?;
            continue;
        }
        lier_fichier(&src, &dst)?;
        n += 1;
    }
    Ok(n)
}

/// Pose dans `sortie` le rendu de clé `cle` : repris du cache s'il y est, sinon
/// produit par `rendre` (qui écrit dans le dossier donné), rangé, puis posé.
/// Rend `true` s'il a été repris.
pub fn poser(
    cache: &Path,
    cle: &str,
    sortie: &Path,
    rendre: impl FnOnce(&Path) -> Result<(), String>,
) -> Result<bool, String> {
    let fini = cache.join(cle);
    if fini.join(FAIT).exists() {
        lier(&fini, sortie)?;
        return Ok(true);
    }
    let travail = cache.join(format!("{cle}.partiel"));
    for d in [&travail, &fini] {
        if d.exists() {
            fs::remove_dir_all(d).map_err(|e| format!("{}: {e}", d.display()))?;
        }
    }
    fs::create_dir_all(&travail).map_err(|e| format!("{}: {e}", travail.display()))?;
    rendre(&travail)?;
    fs::write(travail.join(FAIT), "").map_err(|e| format!("{FAIT} : {e}"))?;
    fs::rename(&travail, &fini).map_err(|e| format!("{}: {e}", fini.display()))?;
    lier(&fini, sortie)?;
    Ok(false)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn dossier(nom: &str) -> std::path::PathBuf {
        let d = std::env::temp_dir().join(format!("rendus-{nom}-{}", std::process::id()));
        let _ = fs::remove_dir_all(&d);
        fs::create_dir_all(&d).unwrap();
        d
    }

    #[test]
    fn cles() {
        let a = cle("effets.py", b"x", "Blender 5.3.0", &[]);
        assert_eq!(a.len(), 32);
        assert_eq!(a, cle("effets.py", b"x", "Blender 5.3.0", &[]));
        assert_ne!(a, cle("effets.py", b"y", "Blender 5.3.0", &[]), "script changé");
        assert_ne!(a, cle("effets.py", b"x", "Blender 5.4.0", &[]), "Blender changé");
        // Les effets ne lisent aucune source : le manifeste n'y entre pas.
        let assets = crate::manifeste::charger().unwrap_or_default();
        assert_eq!(a, cle("effets.py", b"x", "Blender 5.3.0", &assets));
        if !assets.is_empty() {
            assert_ne!(cle("arbres.py", b"x", "B", &[]), cle("arbres.py", b"x", "B", &assets));
        }
    }

    #[test]
    fn imports_python() {
        assert_eq!(importes("from navires import *"), ["navires"]);
        assert_eq!(importes("import bpy, sys, numpy as np"), ["bpy", "sys", "numpy"]);
        assert!(importes("# import nappes").is_empty());
        assert!(importes("from").is_empty());
    }

    /// Un script qui importe des outils communs les a dans sa clé, de proche en proche, et lui seul.
    #[test]
    fn modules_importes_dans_la_cle() {
        let scripts = Path::new(env!("CARGO_MANIFEST_DIR")).join("blender");
        for script in crate::conversion::SCRIPTS {
            let communs: &[&str] = match script {
                "a400m.py" => &["nappes.py"],
                "rafale.py" => &["nappes.py", "cellule.py", "bombes.py", "missiles.py", "projectiles.py", "formes.py"],
                "pha-mistral.py" | "eda-r.py" | "eda-s.py" | "ctm.py" | "ferry.py" | "roulier.py" => {
                    &["navires.py", "formes.py", "nappes.py"]
                }
                "civils.py" => &[
                    "engins.py",
                    "nappes.py",
                    "pompiers.py",
                    "routiers.py",
                    "agricoles.py",
                    "chalutier.py",
                    "deux_roues.py",
                    "voilier.py",
                    "voitures.py",
                    "coques.py",
                    "roulants.py",
                    "navires.py",
                    "formes.py",
                    "colis.py",
                    "conteneurs.py",
                    "defenses.py",
                    "largage.py",
                    "toiles.py",
                ],
                "constructions.py" => &[
                    "nappes.py",
                    "aires.py",
                    "atelier.py",
                    "conteneurs.py",
                    "controle.py",
                    "defenses.py",
                    "depots.py",
                    "energie.py",
                    "incinerateur.py",
                    "largage.py",
                    "ponts.py",
                    "terrassements.py",
                    "toiles.py",
                    "formes.py",
                    "bidons.py",
                    "engins.py",
                    "roulants.py",
                    "colis.py",
                    "pfm.py",
                    "sprat.py",
                    "piles.py",
                    "stocks.py",
                    "routiers.py",
                    "trm.py",
                    "camions.py",
                    "voitures.py",
                ],
                "monuments.py" => &["nappes.py", "abbaye.py", "chambord.py", "eiffel.py", "batisses.py", "formes.py"],
                "munitions.py" => &["nappes.py", "bombes.py", "missiles.py", "projectiles.py", "formes.py"],
                "objets.py" => &[
                    "nappes.py",
                    "bidons.py",
                    "colis.py",
                    "fils.py",
                    "mobilier.py",
                    "parachute.py",
                    "piles.py",
                    "stocks.py",
                    "formes.py",
                    "conteneurs.py",
                    "defenses.py",
                    "largage.py",
                    "roulants.py",
                    "depots.py",
                    "toiles.py",
                ],
                "terrestres.py" => &[
                    "nappes.py",
                    "buffalo.py",
                    "caesar.py",
                    "camions.py",
                    "centaure.py",
                    "dcl.py",
                    "deux_roues.py",
                    "ebg.py",
                    "egame.py",
                    "griffon.py",
                    "lru.py",
                    "pfm.py",
                    "petits_porteurs.py",
                    "porte_char.py",
                    "porteurs.py",
                    "serval.py",
                    "souvim.py",
                    "sprat.py",
                    "trm.py",
                    "vbci.py",
                    "vbl.py",
                    "engins.py",
                    "roulants.py",
                    "agricoles.py",
                    "routiers.py",
                    "formes.py",
                    "colis.py",
                    "voitures.py",
                    "conteneurs.py",
                    "defenses.py",
                    "largage.py",
                    "toiles.py",
                ],
                "trains.py" => &[
                    "nappes.py",
                    "engins.py",
                    "routiers.py",
                    "voitures.py",
                    "roulants.py",
                    "formes.py",
                    "colis.py",
                    "conteneurs.py",
                    "defenses.py",
                    "largage.py",
                    "toiles.py",
                ],
                "helicos.py" => &[
                    "nappes.py",
                    "cellule.py",
                    "nh90.py",
                    "caracal.py",
                    "guepard.py",
                    "gazelle.py",
                    "roulants.py",
                    "formes.py",
                    "colis.py",
                    "conteneurs.py",
                    "defenses.py",
                    "largage.py",
                    "toiles.py",
                ],
                "flotte.py" => &[
                    "nappes.py",
                    "brf.py",
                    "chalutier.py",
                    "chasseur.py",
                    "drone_surface.py",
                    "fdi.py",
                    "fremm.py",
                    "cargos.py",
                    "paquebot.py",
                    "patrouilleur60.py",
                    "patrouilleur.py",
                    "pneumatique.py",
                    "vedettes.py",
                    "voilier.py",
                    "coques.py",
                    "navires.py",
                    "formes.py",
                ],
                "avions.py" => &[
                    "nappes.py",
                    "hercules.py",
                    "bombardiers_eau.py",
                    "drones.py",
                    "voilure.py",
                    "bombes.py",
                    "missiles.py",
                    "cellule.py",
                    "projectiles.py",
                    "formes.py",
                ],
                "armement.py" => &[
                    "formes.py",
                    "nappes.py",
                    "mecanique.py",
                    "fusils.py",
                    "materiel.py",
                    "mitrailleuses.py",
                    "roulants.py",
                    "colis.py",
                    "conteneurs.py",
                    "defenses.py",
                    "largage.py",
                    "toiles.py",
                ],
                "personnages.py" => {
                    &["corps.py", "gens.py", "gestes.py", "soldats.py", "tenues.py", "zombies.py", "armes.py"]
                }
                "militaires.py" => &["glb.py"],
                _ => &[],
            };
            let lus = fichiers(&scripts, script).unwrap();
            let noms: Vec<&str> = lus.iter().map(|(nom, _)| nom.as_str()).collect();
            assert_eq!(noms, [&[script][..], communs].concat(), "{script}");
            let taille: usize = lus.iter().map(|(_, texte)| texte.len()).sum();
            assert_eq!(contenu(&scripts, script).unwrap().len(), taille, "{script}");
        }
    }

    #[test]
    fn repris_du_cache() {
        let (cache, s1, s2) = (dossier("cache"), dossier("s1"), dossier("s2"));
        let mut rendus = 0;
        for s in [&s1, &s2] {
            let repris = poser(&cache, "abc", s, |d| {
                rendus += 1;
                fs::create_dir_all(d.join("modeles")).unwrap();
                fs::write(d.join("modeles/effets.p24t"), b"planches").map_err(|e| e.to_string())
            })
            .unwrap();
            assert_eq!(repris, rendus == 1 && s == &s2);
            assert_eq!(fs::read(s.join("modeles/effets.p24t")).unwrap(), b"planches");
            assert!(!s.join(FAIT).exists());
        }
        assert_eq!(rendus, 1, "rendu une seule fois");
        // Un rendu interrompu (sans FAIT) est refait.
        fs::create_dir_all(cache.join("def")).unwrap();
        let repris = poser(&cache, "def", &s1, |d| fs::write(d.join("x"), b"1").map_err(|e| e.to_string())).unwrap();
        assert!(!repris);
        for d in [cache, s1, s2] {
            let _ = fs::remove_dir_all(d);
        }
    }
}

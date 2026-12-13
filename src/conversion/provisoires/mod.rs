//! Provisoires faits en Rust, depuis l'inventaire (`inventaire.toml`) : sons,
//! icônes, planches d'effets et textures du monde de chaque asset provisoire.
//! Ceux des modèles, des personnages et des animations sont faits par Blender
//! (`blender/provisoires.py`, `blender/personnages.py`).
//!
//! Tous sont faits par le projet, sans IA (CC-BY-SA-4.0) ; les sons tirés des
//! enregistrements CC0 du manifeste gardent leur source aux crédits. Chacun se
//! signale : damier magenta des icônes, des effets et des textures.
//!
//! Sorties : `sons/<id>.wav`, `icones/<categorie>/<id>.png`,
//! `modeles/effets-provisoires.p24t`, `modeles/textures-provisoires.p24t`.

pub mod effets;
pub mod icones;
pub mod png;
pub mod sons;

use std::fs;
use std::path::Path;

use crate::inventaire::{Etat, Inventaire};

/// Magenta des damiers (celui de `blender/provisoires.py`).
pub const MAGENTA: [u8; 3] = [190, 50, 170];

/// Côté d'une texture provisoire (px) et cases du damier par côté.
pub const COTE_TEXTURE: usize = 256;
const CASES_TEXTURE: usize = 8;

/// Ajoute à `o` l'image RGBA carrée `px` de côté `cote` et ses mipmaps
/// (moyenne de 2 × 2 pixels), jusqu'à 1 px : le format P24T.
pub fn mipmaps(cote: usize, px: &[u8], o: &mut Vec<u8>) {
    let mut w = cote;
    let mut niveau = px.to_vec();
    loop {
        o.extend_from_slice(&niveau);
        if w == 1 {
            break;
        }
        let h = w / 2;
        let mut suivant = vec![0u8; h * h * 4];
        for y in 0..h {
            for x in 0..h {
                for k in 0..4 {
                    let p = |dx: usize, dy: usize| u32::from(niveau[((2 * y + dy) * w + 2 * x + dx) * 4 + k]);
                    suivant[(y * h + x) * 4 + k] = ((p(0, 0) + p(1, 0) + p(0, 1) + p(1, 1) + 2) / 4) as u8;
                }
            }
        }
        niveau = suivant;
        w = h;
    }
}

/// Le fichier P24T des textures provisoires : un damier de la teinte et magenta
/// par texture, ou rien s'il n'y en a pas.
pub fn textures(inv: &Inventaire) -> Option<Vec<u8>> {
    let teintes: Vec<[u8; 3]> =
        inv.textures.iter().filter(|t| t.etat == Etat::Provisoire).filter_map(|t| t.teinte).collect();
    if teintes.is_empty() {
        return None;
    }
    let mut o = b"P24T".to_vec();
    o.extend((COTE_TEXTURE as u32).to_le_bytes());
    o.extend((teintes.len() as u32).to_le_bytes());
    let case = COTE_TEXTURE / CASES_TEXTURE;
    for t in teintes {
        let mut px = vec![255u8; COTE_TEXTURE * COTE_TEXTURE * 4];
        for y in 0..COTE_TEXTURE {
            for x in 0..COTE_TEXTURE {
                let c = if (x / case + y / case).is_multiple_of(2) { t } else { MAGENTA };
                px[(y * COTE_TEXTURE + x) * 4..][..3].copy_from_slice(&c);
            }
        }
        mipmaps(COTE_TEXTURE, &px, &mut o);
    }
    Some(o)
}

/// Fait tous les provisoires Rust de l'inventaire sous `sortie` ; rend le nombre de fichiers.
pub fn convertir(racine: &Path, sortie: &Path, inv: &Inventaire) -> Result<usize, String> {
    let ecrire = |chemin: &Path, octets: &[u8]| -> Result<(), String> {
        if let Some(d) = chemin.parent() {
            fs::create_dir_all(d).map_err(|e| format!("{}: {e}", d.display()))?;
        }
        fs::write(chemin, octets).map_err(|e| format!("{}: {e}", chemin.display()))
    };
    let mut n = sons::produire(racine, &sortie.join("sons"), inv)?.len();
    n += icones::produire(&sortie.join("icones"), inv)?.len();
    if let Some(o) = effets::produire(inv) {
        ecrire(&sortie.join("modeles/effets-provisoires.p24t"), &o)?;
        n += 1;
    }
    if let Some(o) = textures(inv) {
        ecrire(&sortie.join("modeles/textures-provisoires.p24t"), &o)?;
        n += 1;
    }
    Ok(n)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn mipmaps_jusqu_a_un_pixel() {
        let mut o = Vec::new();
        mipmaps(4, &[100; 64], &mut o);
        assert_eq!(o.len(), (16 + 4 + 1) * 4);
        assert!(o.iter().all(|&x| x == 100));
    }

    #[test]
    fn textures_de_l_inventaire() {
        let inv = Inventaire::charger().unwrap_or_else(|e| panic!("{}", e.join("\n")));
        let n = inv.textures.iter().filter(|t| t.etat == Etat::Provisoire).count();
        let o = textures(&inv).unwrap_or_default();
        let niveau: usize = (0..=8).map(|k| (COTE_TEXTURE >> k).pow(2) * 4).sum();
        assert_eq!(o.len(), 12 + n * niveau);
    }

    #[test]
    fn effets_de_l_inventaire() {
        let inv = Inventaire::charger().unwrap_or_else(|e| panic!("{}", e.join("\n")));
        let n = inv.effets.iter().filter(|e| e.etat == Etat::Provisoire).count();
        let o = effets::produire(&inv).unwrap_or_default();
        let niveau: usize = (0..=6).map(|k| (effets::COTE >> k).pow(2) * 4).sum();
        assert_eq!(o.len(), 12 + n * effets::IMAGES * niveau);
    }
}

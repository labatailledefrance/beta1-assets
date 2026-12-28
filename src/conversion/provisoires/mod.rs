//! Provisoires faits en Rust, depuis l'inventaire (`inventaire.toml`) : sons,
//! icônes et planches d'effets de chaque asset provisoire. Les modèles et les
//! matières n'en ont pas : ils sont faits pour de bon (`blender/`, `surfaces/`).
//!
//! Tous sont faits par le projet, sans IA (CC-BY-SA-4.0) ; les sons tirés des
//! enregistrements CC0 du manifeste gardent leur source aux crédits. Chacun se
//! signale : damier magenta des icônes et des effets.
//!
//! Sorties : `sons/<id>.wav`, `icones/<categorie>/<id>.png`,
//! `modeles/effets-provisoires.p24t`.

pub mod effets;
pub mod icones;
pub mod png;
pub mod sons;

use std::fs;
use std::path::Path;

use crate::inventaire::Inventaire;

/// Magenta des damiers.
pub const MAGENTA: [u8; 3] = [190, 50, 170];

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
    Ok(n)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::inventaire::Etat;

    #[test]
    fn mipmaps_jusqu_a_un_pixel() {
        let mut o = Vec::new();
        mipmaps(4, &[100; 64], &mut o);
        assert_eq!(o.len(), (16 + 4 + 1) * 4);
        assert!(o.iter().all(|&x| x == 100));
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

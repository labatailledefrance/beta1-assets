//! Icônes provisoires (`icones/<categorie>/<id>.png`) : un carré de la couleur
//! de la catégorie, cadré d'un damier magenta, et le libellé de l'inventaire
//! en capitales de 5 × 7 pixels. Curseurs : 32 px, une flèche et une lettre.
//! Faites par le projet (CC-BY-SA-4.0) ; on les reconnaît au premier coup d'œil.

use std::fs;
use std::path::Path;

use super::{MAGENTA, png};
use crate::inventaire::{Etat, Icone, Inventaire};

/// Côté d'une icône, et d'un curseur (px).
pub const COTE: usize = 64;
pub const COTE_CURSEUR: usize = 32;
/// Épaisseur du cadre au damier et côté de ses cases (px).
const CADRE: usize = 4;
const CASE: usize = 4;

/// Capitales et chiffres, 5 × 7 : une ligne par rangée, bit 4 à gauche.
fn glyphe(c: u8) -> [u8; 7] {
    match c {
        b'0' => [0x0e, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0e],
        b'1' => [0x04, 0x0c, 0x04, 0x04, 0x04, 0x04, 0x0e],
        b'2' => [0x0e, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1f],
        b'3' => [0x1f, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0e],
        b'4' => [0x02, 0x06, 0x0a, 0x12, 0x1f, 0x02, 0x02],
        b'5' => [0x1f, 0x10, 0x1e, 0x01, 0x01, 0x11, 0x0e],
        b'6' => [0x06, 0x08, 0x10, 0x1e, 0x11, 0x11, 0x0e],
        b'7' => [0x1f, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
        b'8' => [0x0e, 0x11, 0x11, 0x0e, 0x11, 0x11, 0x0e],
        b'9' => [0x0e, 0x11, 0x11, 0x0f, 0x01, 0x02, 0x0c],
        b'A' => [0x0e, 0x11, 0x11, 0x1f, 0x11, 0x11, 0x11],
        b'B' => [0x1e, 0x11, 0x11, 0x1e, 0x11, 0x11, 0x1e],
        b'C' => [0x0e, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0e],
        b'D' => [0x1c, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1c],
        b'E' => [0x1f, 0x10, 0x10, 0x1e, 0x10, 0x10, 0x1f],
        b'F' => [0x1f, 0x10, 0x10, 0x1e, 0x10, 0x10, 0x10],
        b'G' => [0x0e, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0f],
        b'H' => [0x11, 0x11, 0x11, 0x1f, 0x11, 0x11, 0x11],
        b'I' => [0x0e, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0e],
        b'J' => [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0c],
        b'K' => [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
        b'L' => [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1f],
        b'M' => [0x11, 0x1b, 0x15, 0x15, 0x11, 0x11, 0x11],
        b'N' => [0x11, 0x11, 0x19, 0x15, 0x13, 0x11, 0x11],
        b'O' => [0x0e, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0e],
        b'P' => [0x1e, 0x11, 0x11, 0x1e, 0x10, 0x10, 0x10],
        b'Q' => [0x0e, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0d],
        b'R' => [0x1e, 0x11, 0x11, 0x1e, 0x14, 0x12, 0x11],
        b'S' => [0x0f, 0x10, 0x10, 0x0e, 0x01, 0x01, 0x1e],
        b'T' => [0x1f, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
        b'U' => [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0e],
        b'V' => [0x11, 0x11, 0x11, 0x11, 0x11, 0x0a, 0x04],
        b'W' => [0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0a],
        b'X' => [0x11, 0x11, 0x0a, 0x04, 0x0a, 0x11, 0x11],
        b'Y' => [0x11, 0x11, 0x11, 0x0a, 0x04, 0x04, 0x04],
        b'Z' => [0x1f, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1f],
        _ => [0; 7],
    }
}

/// Couleur de fond d'une catégorie.
pub fn couleur(categorie: &str) -> [u8; 3] {
    match categorie {
        "ordres" => [52, 96, 160],
        "ressources" => [168, 120, 36],
        "lieux" => [48, 124, 66],
        "couches" => [36, 132, 142],
        "alertes" => [166, 38, 38],
        "chantiers" => [196, 110, 30],
        "curseurs" => [228, 228, 222],
        _ => [96, 96, 106],
    }
}

struct Image {
    cote: usize,
    px: Vec<u8>,
}

impl Image {
    fn new(cote: usize) -> Self {
        Image { cote, px: vec![0; cote * cote * 4] }
    }

    fn poser(&mut self, x: usize, y: usize, c: [u8; 3], a: u8) {
        if x < self.cote && y < self.cote {
            let i = (y * self.cote + x) * 4;
            self.px[i..i + 4].copy_from_slice(&[c[0], c[1], c[2], a]);
        }
    }

    /// Texte centré en (cx, cy), agrandi `e` fois.
    fn texte(&mut self, t: &str, cx: usize, cy: usize, e: usize, c: [u8; 3]) {
        let largeur = (t.len() * 6).saturating_sub(1) * e;
        let x0 = cx.saturating_sub(largeur / 2);
        let y0 = cy.saturating_sub(7 * e / 2);
        for (k, o) in t.bytes().enumerate() {
            for (j, rang) in glyphe(o).iter().enumerate() {
                for i in 0..5 {
                    if rang & (0x10 >> i) != 0 {
                        for dy in 0..e {
                            for dx in 0..e {
                                self.poser(x0 + (k * 6 + i) * e + dx, y0 + j * e + dy, c, 255);
                            }
                        }
                    }
                }
            }
        }
    }
}

/// Icône de 64 px : cadre au damier, fond de la catégorie, libellé blanc.
pub fn icone(i: &Icone) -> Vec<u8> {
    let mut im = Image::new(COTE);
    let fond = couleur(&i.categorie);
    for y in 0..COTE {
        for x in 0..COTE {
            let bord = x < CADRE || y < CADRE || x >= COTE - CADRE || y >= COTE - CADRE;
            let c = if !bord {
                fond
            } else if (x / CASE + y / CASE).is_multiple_of(2) {
                MAGENTA
            } else {
                [24, 24, 24]
            };
            im.poser(x, y, c, 255);
        }
    }
    let e = if i.libelle.len() <= 3 { 3 } else { 2 };
    im.texte(&i.libelle, COTE / 2, COTE / 2, e, [250, 250, 245]);
    png::encoder(COTE as u32, COTE as u32, &im.px)
}

/// Curseur de 32 px : flèche au damier (pointe en haut à gauche) et sa lettre.
pub fn curseur(i: &Icone) -> Vec<u8> {
    let mut im = Image::new(COTE_CURSEUR);
    for y in 0..20usize {
        for x in 0..=y.min(14) {
            let contour = x == 0 || x == y.min(14) || y == 19;
            let c = if contour {
                [16, 16, 16]
            } else if (x / 2 + y / 2).is_multiple_of(2) {
                MAGENTA
            } else {
                couleur("curseurs")
            };
            im.poser(x, y, c, 255);
        }
    }
    im.texte(&i.libelle, 24, 24, 1, [16, 16, 16]);
    png::encoder(COTE_CURSEUR as u32, COTE_CURSEUR as u32, &im.px)
}

/// Écrit les icônes provisoires sous `sortie` (`<categorie>/<id>.png`) ; rend leurs chemins.
pub fn produire(sortie: &Path, inv: &Inventaire) -> Result<Vec<String>, String> {
    let mut produits = Vec::new();
    for i in inv.icones.iter().filter(|i| i.etat == Etat::Provisoire) {
        let dossier = sortie.join(&i.categorie);
        fs::create_dir_all(&dossier).map_err(|e| format!("{}: {e}", dossier.display()))?;
        let octets = if i.categorie == "curseurs" { curseur(i) } else { icone(i) };
        let chemin = dossier.join(format!("{}.png", i.id));
        fs::write(&chemin, octets).map_err(|e| format!("{}: {e}", chemin.display()))?;
        produits.push(i.fichier());
    }
    Ok(produits)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn chaque_caractere_a_son_glyphe() {
        for c in (b'A'..=b'Z').chain(b'0'..=b'9') {
            assert_ne!(glyphe(c), [0; 7], "{}", c as char);
        }
    }

    #[test]
    fn libelle_dans_le_cadre() {
        // Quatre caractères agrandis deux fois : 46 px, dans les 56 px du fond.
        const { assert!((4 * 6 - 1) * 2 <= COTE - 2 * CADRE) };
        const { assert!((3 * 6 - 1) * 3 <= COTE - 2 * CADRE) };
    }
}

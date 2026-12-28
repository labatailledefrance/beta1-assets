//! Couches ajourées de `surfaces.p24s` (B-02, E-01), dessinées par [`crate::conversion::dessin`] : ferronneries,
//! feuillages, horloge, inscriptions des façades.

use std::fs;
use std::path::Path;

use skrifa::FontRef;
use texpresso::Format;

use super::niveaux::{blocs, moitie, octet};
use crate::conversion::dessin::{self, COTE, Couche, srgb};

/// Ferronnerie, barreaux, grillage, lambrequin, balustre, lierre, fleurs, touffe, horloge, deux couches
/// d'inscriptions.
pub const AJOUREES: usize = 11;

/// Polices des inscriptions : (id du manifeste, fichier), à empattements puis bâton.
pub const POLICES: [(&str, &str); 2] = [("oldstandardtt", "OldStandard-Bold.ttf"), ("anton", "Anton-Regular.ttf")];

/// Inscriptions, huit par couche, dans l'ordre attendu par le client : (rang de la police, texte).
const INSCRIPTIONS: [(usize, &str); 16] = [
    (0, "MAIRIE"),
    (0, "ÉCOLE"),
    (0, "LIBERTÉ · ÉGALITÉ · FRATERNITÉ"),
    (0, "BOULANGERIE"),
    (0, "CAFÉ DU COMMERCE"),
    (1, "SUPERMARCHÉ"),
    (1, "GYMNASE MUNICIPAL"),
    (0, "FILATURE"),
    (0, "À NOS MORTS"),
    (0, "1914 — 1918"),
    (1, "PHARMACIE"),
    (0, "BOUCHERIE"),
    (0, "ÉPICERIE"),
    (1, "TABAC · PRESSE"),
    (0, "COIFFURE"),
    (0, "HÔTEL DES VOYAGEURS"),
];

/// Force à donner à l'opacité d'un niveau réduit pour qu'il laisse passer autant que l'original :
/// sans cela, un garde-corps disparaît de loin.
fn force_opacite(v: &[[f32; 4]], voulue: f32) -> f32 {
    let (mut a, mut b) = (0.5f32, 8.0f32);
    for _ in 0..12 {
        let m = (a + b) / 2.0;
        let part = v.iter().filter(|t| t[3] * m > 0.5).count() as f32 / v.len() as f32;
        if part < voulue { a = m } else { b = m }
    }
    b
}

/// Tous les niveaux d'une couche, sRGB et opacité (BC3).
pub fn niveaux(c: &Couche) -> Vec<u8> {
    let pleins = c.iter().filter(|t| t[3] > 0.5).count() as f32 / c.len() as f32;
    let (mut v, mut cote, mut o) = (c.clone(), COTE, Vec::new());
    loop {
        let k = if cote < COTE { force_opacite(&v, pleins) } else { 1.0 };
        let px: Vec<u8> =
            v.iter().flat_map(|t| [octet(srgb(t[0])), octet(srgb(t[1])), octet(srgb(t[2])), octet(t[3] * k)]).collect();
        blocs(Format::Bc3, &px, cote, &mut o);
        if cote == 1 {
            return o;
        }
        (v, cote) = (moitie(&v, cote), cote / 2);
    }
}

/// Couches ajourées, dans l'ordre de [`AJOUREES`].
pub fn ajourees(racine: &Path) -> Result<[Couche; AJOUREES], String> {
    let mut polices = Vec::new();
    for (id, nom) in POLICES {
        let chemin = racine.join(id).join(nom);
        let octets = fs::read(&chemin).map_err(|e| format!("{}: {e}", chemin.display()))?;
        polices.push((chemin, octets));
    }
    let polices = polices
        .iter()
        .map(|(chemin, octets)| FontRef::new(octets).map_err(|e| format!("{}: {e}", chemin.display())))
        .collect::<Result<Vec<_>, _>>()?;
    let lignes: Vec<(&FontRef, &str)> = INSCRIPTIONS.iter().map(|(p, t)| (&polices[*p], *t)).collect();
    let (haut, bas) = lignes.split_at(COTE / dessin::LIGNE);
    let verts = [[58, 84, 34], [72, 98, 40], [46, 70, 32], [92, 108, 48], [104, 92, 44]];
    let fleuris = [[62, 92, 40], [74, 104, 46], [196, 70, 92], [214, 96, 120], [186, 58, 70], [60, 86, 38]];
    Ok([
        dessin::ferronnerie(),
        dessin::barreaux(),
        dessin::grillage(),
        dessin::lambrequin(),
        dessin::balustre(),
        dessin::feuillage(186, 330, &verts, 0.041),
        dessin::feuillage(155, 260, &fleuris, 0.033),
        dessin::touffe(),
        dessin::horloge(),
        dessin::inscriptions(haut)?,
        dessin::inscriptions(bas)?,
    ])
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn niveaux_complets() {
        let blocs: usize = (0..=COTE.trailing_zeros()).map(|k| (COTE >> k).div_ceil(4).pow(2)).sum();
        assert_eq!(niveaux(&vec![[0.4, 0.4, 0.4, 1.0]; COTE * COTE]).len(), 16 * blocs);
    }

    #[test]
    fn opacite_gardee_de_loin() {
        // Un trait d'un pixel sur huit : moyenné, il passerait sous le seuil et disparaîtrait.
        let c: Couche =
            (0..COTE * COTE).map(|k| [0.4, 0.4, 0.4, if k.is_multiple_of(8) { 1.0 } else { 0.0 }]).collect();
        let m = moitie(&c, COTE);
        let k = force_opacite(&m, 0.125);
        assert!(m.iter().any(|t| t[3] * k > 0.5));
    }

    #[test]
    fn inscriptions_par_huit() {
        assert_eq!(INSCRIPTIONS.len(), 2 * COTE / dessin::LIGNE);
    }
}

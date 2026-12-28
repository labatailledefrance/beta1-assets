//! Niveaux réduits d'une couche, en blocs que lit le GPU.

use texpresso::{Format, Params};

use crate::conversion::dessin::COTE;

/// Niveau suivant (côté moitié) : moyenne de quatre pixels.
pub fn moitie<const N: usize>(v: &[[f32; N]], cote: usize) -> Vec<[f32; N]> {
    let c = cote / 2;
    (0..c * c)
        .map(|k| {
            let (i, j) = (2 * (k % c), 2 * (k / c));
            let q = [j * cote + i, j * cote + i + 1, (j + 1) * cote + i, (j + 1) * cote + i + 1];
            std::array::from_fn(|n| q.iter().map(|p| v[*p][n]).sum::<f32>() / 4.0)
        })
        .collect()
}

/// Ajoute une image compressée en blocs.
pub fn blocs(format: Format, rgba: &[u8], cote: usize, o: &mut Vec<u8>) {
    let debut = o.len();
    o.resize(debut + format.compressed_size(cote, cote), 0);
    format.compress(rgba, cote, cote, Params::default(), &mut o[debut..]);
}

pub fn octet(x: f32) -> u8 {
    (x.clamp(0.0, 1.0) * 255.0 + 0.5) as u8
}

/// Tous les niveaux d'une image.
pub fn niveaux<const N: usize>(mut v: Vec<[f32; N]>, format: Format, px: impl Fn(&[f32; N]) -> [u8; 4]) -> Vec<u8> {
    let (mut o, mut cote) = (Vec::new(), COTE);
    loop {
        blocs(format, &v.iter().flat_map(&px).collect::<Vec<u8>>(), cote, &mut o);
        if cote == 1 {
            return o;
        }
        (v, cote) = (moitie(&v, cote), cote / 2);
    }
}

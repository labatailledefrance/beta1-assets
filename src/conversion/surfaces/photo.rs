//! Matière dont un mod remplace la couleur par sa photo (F-03).

use std::fs;
use std::path::Path;

use zune_core::{bytestream::ZCursor, colorspace::ColorSpace, options::DecoderOptions};

use super::carte::{self, Matiere, N, Point};
use crate::conversion::dessin::lineaire;

/// Rayon du flou (points) qui ôte au relief le grain de la photo.
const GRAIN: usize = 2;

/// RGB 8 bits, (largeur, hauteur, pixels).
fn decoder(chemin: &Path) -> Result<(usize, usize, Vec<u8>), String> {
    let d = fs::read(chemin).map_err(|e| format!("{}: {e}", chemin.display()))?;
    let o = DecoderOptions::default().jpeg_set_out_colorspace(ColorSpace::RGB);
    let mut dec = zune_jpeg::JpegDecoder::new_with_options(ZCursor::new(&d), o);
    let px = dec.decode().map_err(|e| format!("{}: {e:?}", chemin.display()))?;
    let (l, h) = dec.dimensions().ok_or_else(|| format!("{}: dimensions inconnues", chemin.display()))?;
    if px.len() != l * h * 3 {
        return Err(format!("{}: {} octets pour {l} × {h}", chemin.display(), px.len()));
    }
    Ok((l, h, px))
}

fn sinc(x: f64) -> f64 {
    if x == 0.0 {
        1.0
    } else {
        let p = x * std::f64::consts::PI;
        p.sin() / p
    }
}

fn lanczos(x: f64) -> f64 {
    if -3.0 < x && x < 3.0 { sinc(x) * sinc(x / 3.0) } else { 0.0 }
}

/// Coefficients de PIL (`precompute_coeffs`) : (premier indice, poids normalisés).
fn coefficients(entree: usize, sortie: usize) -> Vec<(usize, Vec<f64>)> {
    let echelle = entree as f64 / sortie as f64;
    let filtre = echelle.max(1.0);
    let support = 3.0 * filtre;
    (0..sortie)
        .map(|x| {
            let centre = (x as f64 + 0.5) * echelle;
            let min = ((centre - support + 0.5) as i64).max(0) as usize;
            let max = ((centre + support + 0.5) as usize).min(entree);
            let mut k: Vec<f64> = (min..max).map(|xx| lanczos((xx as f64 - centre + 0.5) / filtre)).collect();
            let s: f64 = k.iter().sum();
            if s != 0.0 {
                k.iter_mut().for_each(|w| *w /= s);
            }
            (min, k)
        })
        .collect()
}

fn octet(x: f64) -> u8 {
    x.round().clamp(0.0, 255.0) as u8
}

/// Redimensionnement Lanczos séparable, horizontal puis vertical, avec un
/// passage intermédiaire en 8 bits, comme PIL.
fn redimensionner(l: usize, h: usize, px: &[u8], cote: usize) -> Vec<u8> {
    let ch = coefficients(l, cote);
    let mut tmp = vec![0u8; cote * h * 3];
    for y in 0..h {
        for (x, (min, k)) in ch.iter().enumerate() {
            for c in 0..3 {
                let s: f64 = k.iter().enumerate().map(|(i, w)| w * f64::from(px[(y * l + min + i) * 3 + c])).sum();
                tmp[(y * cote + x) * 3 + c] = octet(s);
            }
        }
    }
    let cv = coefficients(h, cote);
    let mut o = vec![0u8; cote * cote * 3];
    for (y, (min, k)) in cv.iter().enumerate() {
        for x in 0..cote {
            for c in 0..3 {
                let s: f64 =
                    k.iter().enumerate().map(|(i, w)| w * f64::from(tmp[((min + i) * cote + x) * 3 + c])).sum();
                o[(y * cote + x) * 3 + c] = octet(s);
            }
        }
    }
    o
}

/// Moyenne et écart type.
fn dispersion(v: impl Iterator<Item = f32> + Clone) -> (f32, f32) {
    let n = v.clone().count() as f64;
    let m = v.clone().map(f64::from).sum::<f64>() / n;
    let e = v.map(|x| (f64::from(x) - m).powi(2)).sum::<f64>() / n;
    (m as f32, e.sqrt() as f32)
}

/// Les points de `m`, sa couleur prise à une photo JPEG. Une photo ne dit ni hauteur ni rugosité : ses clairs font les
/// bosses, d'autant de relief (écart type) que la matière remplacée, qui garde sa rugosité moyenne.
pub fn points(m: &Matiere, photo: &Path) -> Result<Vec<Point>, String> {
    let (l, h, px) = decoder(photo)?;
    let px = redimensionner(l, h, &px, N);
    let c: Vec<[f32; 3]> = px.as_chunks::<3>().0.iter().map(|t| t.map(|x| lineaire(f32::from(x) / 255.0))).collect();
    let clarte = carte::flou(&c.iter().map(|t| (t[0] + t[1] + t[2]) / 3.0).collect::<Vec<_>>(), GRAIN);
    let remplacee = carte::points(m);
    let (r, _) = dispersion(remplacee.iter().map(|p| p.r));
    let (_, relief) = dispersion(remplacee.iter().map(|p| p.h));
    let (moyenne, ecart) = dispersion(clarte.iter().copied());
    let force = relief / ecart.max(1e-3);
    Ok(c.into_iter().zip(clarte).map(|(c, x)| Point { h: (x - moyenne) * force, c, r }).collect())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::verification::tests::dossier;

    /// JPEG de 16 px : la moitié gauche sombre, la droite claire.
    const PHOTO: &str = "ffd8ffe000104a46494600010100000100010000ffdb0043000d090a0b0a080d0b0a0b0e0e0d0f13201513121213271c1e17\
         202e2931302e292d2c333a4a3e333646372c2d405741464c4e525352323e5a615a50604a51524fffdb0043010e0e0e131113\
         261515264f352d354f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f4f\
         4f4f4f4f4f4f4f4fffc00011080010001003011100021101031101ffc4001500010100000000000000000000000000000706\
         ffc40014100100000000000000000000000000000000ffc4001501010100000000000000000000000000000203ffc4001411\
         0100000000000000000000000000000000ffda000c03010002110311003f00904ccbc0a084d32f028fffd9";

    #[test]
    fn la_photo_donne_couleur_et_relief() {
        let d = dossier("photo");
        let (bonne, fausse) = (d.join("bonne.jpg"), d.join("fausse.jpg"));
        let octets: Vec<u8> =
            (0..PHOTO.len() / 2).map(|k| u8::from_str_radix(&PHOTO[2 * k..][..2], 16).unwrap()).collect();
        std::fs::write(&bonne, octets).unwrap();
        std::fs::write(&fausse, b"\xff\xd8\xff\xe0 tronquee").unwrap();
        let vagues =
            |x: f32, _: f32| Point { h: 0.01 * (std::f32::consts::TAU * x).sin(), c: [1.0; 3], r: 0.4 + 0.2 * x };
        let m = Matiere { nom: "vagues", cote: 1.0, f: vagues };
        let p = points(&m, &bonne).unwrap();
        assert_eq!(p.len(), N * N);
        let (sombre, clair) = (p[N / 4], p[3 * N / 4]);
        assert!(sombre.h < 0.0 && clair.h > 0.0, "{} {}", sombre.h, clair.h);
        assert!(clair.c[0] > 5.0 * sombre.c[0] && clair.c[0] > clair.c[2], "{:?} {:?}", sombre.c, clair.c);
        let relief = |p: &[Point]| dispersion(p.iter().map(|q| q.h)).1;
        assert!(
            (relief(&p) / relief(&carte::points(&m)) - 1.0).abs() < 0.01,
            "autant de relief que la matière remplacée"
        );
        assert!(p.iter().all(|q| (q.r - 0.5).abs() < 1e-3), "sa rugosité moyenne");
        assert!(points(&m, &fausse).is_err() && points(&m, &d.join("absente.jpg")).is_err());
    }

    #[test]
    fn coefficients_normalises() {
        for (_, k) in coefficients(1024, 512) {
            assert!((k.iter().sum::<f64>() - 1.0).abs() < 1e-12);
        }
        // Agrandissement : support de 3 px.
        assert!(coefficients(4, 8).iter().all(|(_, k)| k.len() <= 6));
    }

    #[test]
    fn uniforme_reste_uniforme() {
        let px = vec![128u8; 8 * 8 * 3];
        assert!(redimensionner(8, 8, &px, 4).iter().all(|&v| v == 128));
    }
}

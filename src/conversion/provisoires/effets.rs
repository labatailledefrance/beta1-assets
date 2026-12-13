//! Planches d'effets provisoires (`modeles/effets-provisoires.p24t`) : une
//! planche de [`IMAGES`] images de [`COTE`] px par effet provisoire de
//! l'inventaire, dans son ordre, dessinées en 2D par du bruit (sans
//! simulation ni rendu : les vraies seront rendues par `blender/effets.py`).
//! Couleur RGB et opacité A, sRGB ; un damier magenta léger les signale.

use super::{MAGENTA, mipmaps};
use crate::inventaire::{Etat, Inventaire, RecetteEffet};

/// Côté d'une image (px) et images par planche.
pub const COTE: usize = 64;
pub const IMAGES: usize = 16;

/// Hachage d'un nœud du réseau de bruit.
fn hache(x: i64, y: i64, graine: u32) -> f64 {
    let mut h =
        (x as u32).wrapping_mul(0x8da6_b343) ^ (y as u32).wrapping_mul(0xd816_3841) ^ graine.wrapping_mul(0xcb1a_b31f);
    h ^= h >> 13;
    h = h.wrapping_mul(0x5bd1_e995);
    h ^= h >> 15;
    f64::from(h) / f64::from(u32::MAX)
}

/// Bruit de valeur lissé, dans [0, 1].
fn valeur(x: f64, y: f64, graine: u32) -> f64 {
    let (x0, y0) = (x.floor(), y.floor());
    let (fx, fy) = (x - x0, y - y0);
    let (sx, sy) = (fx * fx * (3.0 - 2.0 * fx), fy * fy * (3.0 - 2.0 * fy));
    let (i, j) = (x0 as i64, y0 as i64);
    let a = hache(i, j, graine) + sx * (hache(i + 1, j, graine) - hache(i, j, graine));
    let b = hache(i, j + 1, graine) + sx * (hache(i + 1, j + 1, graine) - hache(i, j + 1, graine));
    a + sy * (b - a)
}

/// Bruit fractal (quatre octaves), dans [0, 1].
fn fbm(x: f64, y: f64, graine: u32) -> f64 {
    let (mut s, mut a, mut f, mut total) = (0.0, 0.5, 1.0, 0.0);
    for o in 0..4 {
        s += a * valeur(x * f, y * f, graine.wrapping_add(o));
        total += a;
        a *= 0.5;
        f *= 2.0;
    }
    s / total
}

fn lisse(a: f64, b: f64, x: f64) -> f64 {
    let t = ((x - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// Pixel (u, v dans [-1, 1], v vers le haut) de l'image `t` dans [0, 1[ :
/// couleur (0 à 1) et opacité.
fn pixel(r: &RecetteEffet, u: f64, v: f64, t: f64) -> ([f64; 3], f64) {
    let c = r.couleur.map(|x| f64::from(x) / 255.0);
    let (ct, st) = ((std::f64::consts::TAU * t).cos(), (std::f64::consts::TAU * t).sin());
    match r.genre.as_str() {
        // Nuage qui bouillonne sur place, en boucle (le bruit tourne en cercle).
        "fumee" => {
            let d = (u * u + (v * 1.2) * (v * 1.2)).sqrt();
            let n = fbm(u * 2.5 + ct * 0.8, v * 2.5 - t * 1.5 + st * 0.8, 11);
            let a = lisse(0.95, 0.35, d + 0.35 * (n - 0.5)) * (0.55 + 0.6 * n);
            let ombre = 0.75 + 0.25 * v;
            (c.map(|x| x * ombre), a.min(1.0))
        }
        // Fusée éclairante : cœur blanc, halo qui vacille, parachute sombre au-dessus.
        "lueur" => {
            let (cx, cy) = (0.0, -0.1);
            let d = ((u - cx).powi(2) + (v - cy).powi(2)).sqrt();
            let vacille = 0.85 + 0.15 * (std::f64::consts::TAU * 3.0 * t).sin() * fbm(t * 4.0, 0.5, 5);
            let halo = (1.0 - d / (0.9 * vacille)).max(0.0).powi(2);
            let coeur = lisse(0.12, 0.04, d);
            let voile = v > 0.45 && v < 0.7 && u.abs() < 0.32 * (1.0 - (v - 0.45) / 0.25 * 0.4);
            if voile {
                ([0.25, 0.25, 0.22], 0.9)
            } else {
                let k = halo * 1.3 + coeur;
                (c.map(|x| (x * (0.6 + 0.4 * coeur)).min(1.0)), k.min(1.0))
            }
        }
        // Explosion nucléaire jouée une fois : boule de feu qui monte, tige, chapeau
        // qui s'étale ; du feu vers le gris.
        "champignon" => {
            let haut = -0.7 + 1.1 * t;
            let rayon = 0.15 + 0.35 * t;
            let chapeau = ((u / (rayon * 1.6)).powi(2) + ((v - haut) / rayon).powi(2)).sqrt();
            let tige = if v < haut && v > -1.0 { (u / (0.08 + 0.1 * t)).abs() } else { 9.0 };
            let n = fbm(u * 3.0, v * 3.0 - t * 2.0, 23);
            let a = lisse(1.1, 0.7, chapeau + 0.3 * (n - 0.5)).max(lisse(1.1, 0.6, tige + 0.4 * (n - 0.5)));
            let feu = (1.0 - t * 1.4).max(0.0) * (1.0 - chapeau).max(0.0);
            let gris = [0.45, 0.42, 0.40];
            let col = [0, 1, 2].map(|k| gris[k] + (c[k] - gris[k]) * (0.4 + feu).min(1.0));
            (col, a)
        }
        // Jet de flammes de gauche à droite, en boucle.
        "jet" => {
            let x = (u + 1.0) / 2.0;
            let largeur = 0.05 + 0.3 * x;
            let n = fbm(x * 6.0 - t * 6.0, v * 4.0 + st, 37);
            let a = lisse(1.0, 0.4, v.abs() / largeur + 0.5 * (n - 0.5)) * lisse(1.0, 0.8, x);
            let chaud = (1.0 - x).max(0.0);
            let col = [c[0], (c[1] + 0.5 * chaud).min(1.0), (c[2] + 0.6 * chaud * chaud).min(1.0)];
            (col, a)
        }
        // Rideau d'eau largué, qui tombe et s'élargit vers le bas, en boucle.
        _ => {
            let y = (1.0 - v) / 2.0;
            let largeur = 0.25 + 0.6 * y;
            let stries = fbm(u * 9.0, v * 2.0 + t * 4.0, 41);
            let a = lisse(1.0, 0.6, u.abs() / largeur) * (0.35 + 0.65 * stries) * lisse(0.0, 0.15, y);
            (c, a.min(1.0))
        }
    }
}

/// Une planche : `IMAGES` couches RGBA (avec leurs mipmaps) ajoutées à `o`.
fn planche(r: &RecetteEffet, o: &mut Vec<u8>) {
    for k in 0..IMAGES {
        let t = k as f64 / IMAGES as f64;
        let mut px = vec![0u8; COTE * COTE * 4];
        for y in 0..COTE {
            for x in 0..COTE {
                let u = (x as f64 + 0.5) / COTE as f64 * 2.0 - 1.0;
                let v = 1.0 - (y as f64 + 0.5) / COTE as f64 * 2.0;
                let (mut c, a) = pixel(r, u, v, t);
                // Damier magenta léger (cases de 8 px) : un provisoire.
                if (x / 8 + y / 8).is_multiple_of(2) {
                    c = [0, 1, 2].map(|i| 0.7 * c[i] + 0.3 * f64::from(MAGENTA[i]) / 255.0);
                }
                let i = (y * COTE + x) * 4;
                for (k, cv) in c.iter().enumerate() {
                    px[i + k] = (cv.clamp(0.0, 1.0) * 255.0 + 0.5) as u8;
                }
                px[i + 3] = (a.clamp(0.0, 1.0) * 255.0 + 0.5) as u8;
            }
        }
        mipmaps(COTE, &px, o);
    }
}

/// Le fichier P24T des effets provisoires, ou rien s'il n'y en a pas.
pub fn produire(inv: &Inventaire) -> Option<Vec<u8>> {
    let recettes: Vec<&RecetteEffet> =
        inv.effets.iter().filter(|e| e.etat == Etat::Provisoire).filter_map(|e| e.recette.as_ref()).collect();
    if recettes.is_empty() {
        return None;
    }
    let mut o = b"P24T".to_vec();
    o.extend((COTE as u32).to_le_bytes());
    o.extend(((recettes.len() * IMAGES) as u32).to_le_bytes());
    for r in recettes {
        planche(r, &mut o);
    }
    Some(o)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn bruit_borne_et_deterministe() {
        for k in 0..100 {
            let (x, y) = (k as f64 * 0.37, k as f64 * 0.11);
            let a = fbm(x, y, 3);
            assert!((0.0..=1.0).contains(&a));
            assert_eq!(a, fbm(x, y, 3));
        }
    }

    #[test]
    fn chaque_genre_dessine_quelque_chose() {
        for g in crate::inventaire::GENRES_EFFETS {
            let r = RecetteEffet { genre: g.to_owned(), couleur: [200, 200, 200] };
            let vu = (0..IMAGES).any(|k| pixel(&r, 0.0, 0.0, k as f64 / IMAGES as f64).1 > 0.1);
            assert!(vu, "{g} : planche vide au centre");
        }
    }
}

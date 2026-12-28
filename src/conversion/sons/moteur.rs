//! Moteurs diesel, en boucle : chaque cylindre détone à son tour dans la ligne d'échappement, cogne et entraîne ses
//! engrenages ; par-dessus, le turbo, le ventilateur et le roulement.

use std::f64::consts::TAU;

use super::outils::*;
use crate::conversion::mt::Mt;

/// Un diesel et ce qu'il entraîne.
#[derive(Debug, Clone, Copy)]
pub(crate) struct Diesel {
    /// Tours par minute.
    pub regime: f64,
    pub cylindres: usize,
    /// Bruit de roulement, part du tout.
    pub roulement: f64,
    /// Pompe hydraulique d'un engin, part du tout.
    pub hydraulique: f64,
}

/// Ce moteur, en boucle d'environ `duree` s : un nombre entier de cycles, sans raccord.
pub(crate) fn diesel(m: &Diesel, duree: f64, rng: &mut Mt) -> Vec<f64> {
    // Quatre temps : chaque cylindre détone une fois tous les deux tours.
    let cycle = (FE * 120.0 / m.regime) as usize;
    let cycles = (duree * FE / cycle as f64).round() as usize;
    let len = cycle * cycles;
    let (mut bouffees, mut cogne) = (vec![0.0; len], vec![0.0; len]);
    let inegaux: Vec<(f64, f64)> =
        (0..m.cylindres).map(|_| (rng.uniform(0.72, 1.0), rng.uniform(-0.05, 0.05))).collect();
    let bouffee: Vec<f64> = (0..n(0.02)).map(|i| instant(i) / 0.0016 * (1.0 - instant(i) / 0.0016).exp()).collect();
    for c in 0..cycles {
        for (j, (force, avance)) in inegaux.iter().enumerate() {
            let i = c * cycle + ((j as f64 + 0.5 + avance) * cycle as f64 / m.cylindres as f64) as usize;
            poser_en_boucle(&mut bouffees, &bouffee, i, force * rng.uniform(0.86, 1.1));
            // Le cognement du gazole qui s'enflamme : bref, clair, jamais deux fois le même.
            let a = rng.uniform(0.9, 1.1);
            let modes = [
                (1150.0 * a, 0.0030, 0.8),
                (1900.0 * a, 0.0022, 1.0),
                (2900.0 * a, 0.0016, 0.8),
                (4300.0 * a, 0.0010, 0.5),
            ];
            poser_en_boucle(&mut cogne, &frappe(&modes, 0.016), i, force * rng.uniform(0.55, 1.25));
        }
    }
    // La ligne d'échappement et la caisse.
    let mut echappement = vec![0.0; len];
    for (f, bande, gain) in
        [(68.0, 30.0, 0.9), (128.0, 45.0, 1.0), (205.0, 60.0, 0.75), (345.0, 95.0, 0.5), (610.0, 170.0, 0.28)]
    {
        let v = filtrer_en_boucle(&bouffees, &[Filtre::passe_haut(35.0, PLAT), Filtre::passe_bande(f, f / bande)]);
        poser(&mut echappement, &v, 0, gain);
    }
    let echappement = a_un(echappement);
    let cogne = a_un(filtrer_en_boucle(&cogne, &[Filtre::passe_haut(500.0, PLAT)]));
    let souffle = bruit(rng, len);
    let bande =
        |f: f64, q: f64| a_un(filtrer_en_boucle(&souffle, &[Filtre::passe_bande(f, q), Filtre::passe_bande(f, q)]));
    let (route, air, gaz) = (bande(210.0, 0.5), bande(1300.0, 0.5), bande(480.0, 0.7));
    let (derive, houle) = (errance(rng, len, 0.35), errance(rng, len, 0.22));
    // Une hauteur qui tombe juste au bout de la boucle.
    let juste = |f: f64| (f * len as f64 / FE).round() * FE / len as f64;
    let tour = m.regime / 60.0;
    let (engrenage, turbo, pompe) = (juste(23.0 * tour), juste(5150.0 + 0.5 * m.regime), juste(9.0 * tour));
    let mut v: Vec<f64> = (0..len)
        .map(|i| {
            let t = instant(i);
            let bat = 1.0 + 0.35 * (TAU * m.cylindres as f64 * i as f64 / cycle as f64).sin();
            let chante = (TAU * engrenage * t + 0.8 * derive[i]).sin() + 0.5 * (TAU * 2.0 * engrenage * t).sin();
            let pompe =
                (TAU * pompe * t).sin() + 0.7 * (TAU * 2.0 * pompe * t).sin() + 0.4 * (TAU * 3.0 * pompe * t).sin();
            echappement[i] * (0.92 + 0.16 * houle[i])
                + 0.20 * cogne[i]
                + 0.22 * bat * gaz[i]
                + 0.09 * air[i]
                + 0.030 * chante
                + 0.012 * (0.6 + 0.8 * houle[i]) * (TAU * turbo * t + 3.0 * derive[i]).sin()
                + m.roulement * (0.8 + 0.4 * derive[i]) * route[i]
                + m.hydraulique * (0.35 * pompe + 0.4 * air[i])
        })
        .collect();
    saturer(&mut v, 1.4);
    v
}

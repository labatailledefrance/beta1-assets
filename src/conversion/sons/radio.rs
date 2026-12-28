//! La radio : ce qu'on entend en donnant un ordre, et ce que l'unité répond.
//!
//! Un poste à bande étroite (300 à 2 800 Hz), qui sature ; le silencieux s'ouvre et se ferme sur un souffle franc.

use std::f64::consts::TAU;

use super::outils::*;
use super::voix::{self, Gorge, Pose};
use crate::conversion::mt::Mt;

/// À travers le poste : aigus relevés, niveau tenu, écrêtage, bande étroite.
fn poste(v: &[f64], force: f64) -> Vec<f64> {
    let etroit = |v: &[f64]| {
        let bas = Filtre::passe_haut(380.0, PLAT);
        let haut = Filtre::passe_bas(2700.0, 0.9);
        filtrer(v, &[bas, bas, haut, haut])
    };
    let releve: Vec<f64> = (0..v.len()).map(|i| v[i] - 0.88 * if i > 0 { v[i - 1] } else { 0.0 }).collect();
    let mut v = a_un(etroit(&releve));
    // Le gain automatique : une syllabe faible sort aussi fort qu'une autre.
    let mut suit = 0.0;
    for x in &mut v {
        let a = x.abs();
        suit += (a - suit) * if a > suit { 0.010 } else { 0.0006 };
        *x *= 0.5 / (suit + 0.06);
    }
    saturer(&mut v, force);
    etroit(&v)
}

/// Souffle d'une porteuse sans voix, ou du silencieux ouvert : plus d'aigus que de graves.
fn souffle(len: usize, rng: &mut Mt) -> Vec<f64> {
    let b = bruit(rng, len);
    let monte: Vec<f64> = (0..len).map(|i| b[i] - 0.75 * if i > 0 { b[i - 1] } else { 0.0 }).collect();
    let bas = Filtre::passe_haut(450.0, PLAT);
    a_un(filtrer(&monte, &[bas, Filtre::passe_bas(3000.0, 0.9), Filtre::passe_bas(3400.0, PLAT)]))
}

/// La pédale d'émission : un petit déclic de plastique.
fn pedale(rng: &mut Mt) -> Vec<f64> {
    let a = rng.uniform(0.92, 1.08);
    frappe(&[(720.0 * a, 0.0030, 0.7), (1650.0 * a, 0.0020, 1.0), (2600.0 * a, 0.0012, 0.6)], 0.018)
}

/// Le silencieux se referme : un souffle franc, coupé net.
fn silencieux(v: &mut [f64], de: f64, duree: f64, gain: f64, rng: &mut Mt) {
    let s = souffle(n(duree), rng);
    let forme: Vec<f64> = s
        .iter()
        .enumerate()
        .map(|(i, x)| {
            let t = instant(i);
            x * (t / 0.002).min(1.0) * (1.0 - 0.45 * t / duree) * ((duree - t) / 0.0025).clamp(0.0, 1.0)
        })
        .collect();
    poser(v, &forme, n(de), gain);
    poser(v, &frappe(&[(310.0, 0.004, 1.0), (900.0, 0.002, 0.6)], 0.02), n(de + duree), 1.2 * gain);
}

/// Bip : attaque et fin courtes, un rien d'harmonique.
fn bip(f: f64, duree: f64) -> Vec<f64> {
    (0..n(duree))
        .map(|i| {
            let t = instant(i);
            let bord = rampe(t, 0.0, 0.004) * rampe(duree - t, 0.0, 0.006);
            bord * (1.15 * (TAU * f * t).sin()).tanh()
        })
        .collect()
}

/// L'ordre donné : déclic d'émission, souffle, bip de fin, queue du silencieux ; quatre variantes.
pub(crate) fn ordre(rang: usize, rng: &mut Mt) -> Vec<f64> {
    // Souffle (s), bips (fréquence, durée), queue (s).
    let (porteuse, bips, queue): (f64, &[(f64, f64)], f64) = match rang {
        0 => (0.17, &[(1020.0, 0.075)], 0.085),
        1 => (0.14, &[(830.0, 0.045), (1240.0, 0.055)], 0.100),
        2 => (0.20, &[(1240.0, 0.045), (930.0, 0.065)], 0.070),
        _ => (0.11, &[(1160.0, 0.090)], 0.130),
    };
    let sonne: f64 = bips.iter().map(|b| b.1 + 0.012).sum();
    let fin = 0.012 + porteuse + sonne;
    let mut v = vec![0.0; n(fin + queue + 0.045)];
    poser(&mut v, &pedale(rng), 0, 0.55);
    let air = souffle(n(fin - 0.010), rng);
    let forme: Vec<f64> =
        air.iter().enumerate().map(|(i, x)| x * (0.6 * enveloppe(instant(i), 0.003, 0.030) + 0.40)).collect();
    poser(&mut v, &forme, n(0.010), 0.085);
    let mut t = 0.012 + porteuse;
    for &(f, d) in bips {
        poser(&mut v, &bip(f, d), n(t), 0.42);
        t += d + 0.012;
    }
    silencieux(&mut v, fin, queue, 0.16, rng);
    let mut v = filtrer(&v, &[Filtre::passe_haut(260.0, PLAT), Filtre::passe_bas(4200.0, PLAT)]);
    eteindre(&mut v, 0.012);
    v
}

/// Une syllabe : début et durée (s), hauteur, voyelle, consonne soufflée qui la précède.
type Syllabe = (f64, f64, f64, [f64; 3], f64);

/// Une voix d'homme au micro : des syllabes sans mots, sur la mélodie d'une réponse.
fn marmonner(syllabes: &[Syllabe], rng: &mut Mt) -> Vec<f64> {
    let g = Gorge { conduit: rng.uniform(0.98, 1.05), raucite: 0.07, grogne: (30.0, 0.0), gargouille: 0.0, force: 0.8 };
    let mut poses = vec![Pose { t: 0.0, f0: 110.0, voix: 0.0, souffle: 0.0, bouche: voix::E }];
    for &(debut, duree, f0, bouche, siffle) in syllabes {
        let p = |t: f64, k: f64, voix: f64, souffle: f64, bouche| Pose { t, f0: f0 * k, voix, souffle, bouche };
        let ferme = [250.0, bouche[1] * 0.9, bouche[2]];
        poses.extend([
            p(debut - 0.035, 1.0, 0.03, siffle, ferme),
            p(debut, 1.02, 0.5, siffle * 0.6, ferme),
            p(debut + 0.3 * duree, 1.05, 1.0, 0.03, bouche),
            p(debut + 0.75 * duree, 0.96, 0.85, 0.03, bouche),
            p(debut + duree, 0.9, 0.05, 0.02, ferme),
        ]);
    }
    let fin = poses.last().map_or(0.0, |p| p.t);
    poses.push(Pose { t: fin + 0.05, f0: 90.0, voix: 0.0, souffle: 0.0, bouche: voix::E });
    voix::parler(&g, &poses, rng)
}

/// L'unité accuse réception : le silencieux s'ouvre, une voix brouillée, il se referme ; quatre variantes.
pub(crate) fn recu(rang: usize, rng: &mut Mt) -> Vec<f64> {
    let syllabes: &[Syllabe] = match rang {
        0 => &[
            (0.05, 0.14, 124.0, voix::E, 0.10),
            (0.23, 0.10, 132.0, voix::E, 0.16),
            (0.37, 0.20, 112.0, voix::I, 0.42),
        ],
        1 => &[(0.05, 0.12, 138.0, voix::O, 0.20), (0.20, 0.24, 108.0, voix::I, 0.30)],
        2 => &[
            (0.05, 0.10, 118.0, voix::A, 0.08),
            (0.18, 0.09, 126.0, voix::OU, 0.30),
            (0.30, 0.10, 131.0, voix::AI, 0.12),
            (0.43, 0.09, 120.0, voix::E, 0.35),
            (0.55, 0.19, 98.0, voix::A, 0.10),
        ],
        _ => &[
            (0.05, 0.13, 145.0, voix::AI, 0.25),
            (0.24, 0.12, 128.0, voix::A, 0.12),
            (0.39, 0.17, 116.0, voix::OU, 0.35),
        ],
    };
    let parole = a_un(poste(&marmonner(syllabes, rng), 3.4));
    let ouvre = 0.075;
    let fin = ouvre + instant(parole.len()) + 0.03;
    let queue = [0.11, 0.09, 0.13, 0.10][rang % 4];
    let mut v = vec![0.0; n(fin + queue + 0.045)];
    // Il s'ouvre sur un souffle, qui reste derrière la voix, et par moments la couvre.
    poser(&mut v, &pedale(rng), 0, 0.5);
    let air = souffle(n(fin - 0.008), rng);
    let parasites = errance(rng, air.len(), 0.06);
    let couvre: Vec<f64> = parasites.iter().map(|x| rampe(*x, 0.72, 0.98)).collect();
    let forme: Vec<f64> = air
        .iter()
        .enumerate()
        .map(|(i, x)| x * (0.10 * enveloppe(instant(i), 0.002, 0.035) + 0.035 + 0.05 * couvre[i]))
        .collect();
    poser(&mut v, &forme, n(0.008), 1.0);
    let hache: Vec<f64> = parole
        .iter()
        .enumerate()
        .map(|(i, x)| x * (1.0 - 0.75 * couvre[(n(ouvre) + i).min(couvre.len() - 1)]))
        .collect();
    poser(&mut v, &hache, n(ouvre), 0.15);
    silencieux(&mut v, fin, queue, 0.15, rng);
    let mut v = filtrer(&v, &[Filtre::passe_haut(300.0, PLAT), Filtre::passe_bas(3600.0, PLAT)]);
    eteindre(&mut v, 0.012);
    v
}

//! Voix calculées : une glotte qui bat, irrégulière, le souffle qui y passe, et un conduit de cinq formants (la méthode
//! de D. Klatt). Un mort n'a ni les cordes ni le contrôle d'un vivant : elles battent de travers (une période sur deux
//! plus faible), les bandes au-dessus grognent avec elles, l'air fuit, et du liquide y clapote.

use std::f64::consts::{PI, TAU};

use super::outils::*;
use crate::conversion::mt::Mt;

/// Ce que fait la voix à un instant ; entre deux, elle glisse.
#[derive(Debug, Clone, Copy)]
pub(crate) struct Pose {
    pub t: f64,
    /// Battements de la glotte par seconde.
    pub f0: f64,
    /// Force de la voix, et du souffle.
    pub voix: f64,
    pub souffle: f64,
    /// Les trois premiers formants (Hz), pour un conduit d'homme.
    pub bouche: [f64; 3],
}

/// Une gorge.
#[derive(Debug, Clone, Copy)]
pub(crate) struct Gorge {
    /// Échelle des formants : 1 un homme, plus une femme, moins un colosse.
    pub conduit: f64,
    /// Irrégularité des battements, de 0 (un vivant qui parle) à 1.
    pub raucite: f64,
    /// Bandes qui grognent au-dessus des cordes : fréquence (Hz) et part.
    pub grogne: (f64, f64),
    /// Liquide qui clapote dans la gorge, de 0 à 1.
    pub gargouille: f64,
    /// Pression : écrête et durcit la voix.
    pub force: f64,
}

/// Voyelles d'un homme : les trois premiers formants.
pub(crate) const A: [f64; 3] = [700.0, 1180.0, 2500.0];
pub(crate) const O: [f64; 3] = [430.0, 850.0, 2400.0];
pub(crate) const OU: [f64; 3] = [320.0, 760.0, 2250.0];
pub(crate) const E: [f64; 3] = [480.0, 1450.0, 2450.0];
pub(crate) const AI: [f64; 3] = [560.0, 1750.0, 2550.0];
pub(crate) const I: [f64; 3] = [290.0, 2050.0, 2900.0];

/// La pose à l'instant `t`.
fn pose(t: f64, poses: &[Pose]) -> Pose {
    let apres = poses.partition_point(|p| p.t <= t).min(poses.len() - 1);
    let (a, b) = (poses[apres.saturating_sub(1)], poses[apres]);
    let x = rampe(t, a.t, b.t.max(a.t + 1e-6));
    let entre = |a: f64, b: f64| a + (b - a) * x;
    Pose {
        t,
        f0: entre(a.f0, b.f0),
        voix: entre(a.voix, b.voix),
        souffle: entre(a.souffle, b.souffle),
        bouche: std::array::from_fn(|k| entre(a.bouche[k], b.bouche[k])),
    }
}

/// Débit d'air dérivé d'un battement, à la part `x` de sa période : la glotte s'ouvre, puis claque.
fn battement(x: f64) -> f64 {
    const OUVRE: f64 = 0.42;
    const FERME: f64 = 0.14;
    if x < OUVRE {
        0.5 * PI / OUVRE * (PI * x / OUVRE).sin()
    } else if x < OUVRE + FERME {
        -0.5 * PI / FERME * (0.5 * PI * (x - OUVRE) / FERME).sin()
    } else {
        // La glotte se referme sans rebond.
        -0.5 * PI / FERME * (-(x - OUVRE - FERME) / 0.012).exp()
    }
}

/// La voix de `gorge` qui passe par ces `poses`, de la première à la dernière.
pub(crate) fn parler(gorge: &Gorge, poses: &[Pose], rng: &mut Mt) -> Vec<f64> {
    let Some(fin) = poses.last() else { return Vec::new() };
    let len = n(fin.t);
    let source = glotte(gorge, poses, len, rng);
    conduit(gorge, poses, &source, rng)
}

/// Ce qui sort de la glotte : battements et souffle.
fn glotte(gorge: &Gorge, poses: &[Pose], len: usize, rng: &mut Mt) -> Vec<f64> {
    let (mut x, mut periode, mut fort) = (0.0, 1.0, 1.0);
    let mut impair = false;
    let (mut lent, mut grogne) = (0.0, 0.0f64);
    let mut clair = Filtre::passe_bas(3200.0 + 1800.0 * gorge.force, PLAT);
    let mut souffle = [Filtre::passe_haut(450.0, PLAT), Filtre::passe_bas(6500.0, PLAT)];
    (0..len)
        .map(|i| {
            let p = pose(instant(i), poses);
            x += p.f0 * periode / FE;
            if x >= 1.0 {
                x -= 1.0;
                impair = !impair;
                let r = gorge.raucite;
                // Une dérive lente, un tremblement d'un battement à l'autre, et une période sur deux de travers.
                lent = 0.85 * lent + 0.15 * rng.uniform(-1.0, 1.0);
                let boite = if impair { 0.16 * r } else { -0.16 * r };
                periode =
                    (1.0 + 0.012 * rng.uniform(-1.0, 1.0) + r * (0.35 * lent + 0.10 * rng.uniform(-1.0, 1.0)) + boite)
                        .max(0.4);
                fort = 1.0 - r * (0.35 * rng.random() + if impair { 0.35 } else { 0.0 });
            }
            grogne += gorge.grogne.0 * (1.0 + 0.5 * lent) / FE;
            let bandes = 1.0 - gorge.grogne.1 * (0.5 + 0.5 * (TAU * grogne).sin()).powi(2);
            let voix = clair.suivant(battement(x)) * 0.13 * fort * bandes;
            let ouverte = if x < 0.56 { 1.0 } else { 0.35 };
            let air = souffle.iter_mut().fold(rng.uniform(-1.0, 1.0), |s, f| f.suivant(s));
            p.voix * voix + p.souffle * (0.30 + 0.70 * ouverte * bandes) * air
        })
        .collect()
}

/// La gorge et la bouche : cinq résonances l'une après l'autre, qui suivent les poses ; le liquide qui y clapote.
fn conduit(gorge: &Gorge, poses: &[Pose], source: &[f64], rng: &mut Mt) -> Vec<f64> {
    let formants = |t: f64| {
        let [a, b, c] = pose(t, poses).bouche;
        let k = gorge.conduit;
        let mou = 1.0 + 0.7 * gorge.raucite;
        [(a * k, 75.0 * mou), (b * k, 95.0 * mou), (c * k, 140.0 * mou), (3450.0 * k, 220.0 * mou), (4400.0 * k, 320.0)]
            .map(|(f, bande)| Filtre::resonance(f, bande))
    };
    let mut filtres = formants(0.0);
    let mut v: Vec<f64> = source
        .iter()
        .enumerate()
        .map(|(i, x)| {
            if i.is_multiple_of(32) {
                filtres.iter_mut().zip(formants(instant(i))).for_each(|(f, r)| f.regler(r));
            }
            filtres.iter_mut().fold(*x, |x, f| f.suivant(x))
        })
        .collect();
    if gorge.gargouille > 0.0 {
        clapoter(&mut v, gorge.gargouille, rng);
    }
    frotter(&mut v, gorge, rng);
    // La poitrine résonne avec la voix ; ce qui est plus grave ne passe pas.
    let poitrine = filtrer(&v, &[Filtre::passe_bande(125.0 * gorge.conduit, 1.1)]);
    v.iter_mut().zip(&poitrine).for_each(|(x, p)| *x += 0.9 * p);
    let mut v = filtrer(&v, &[Filtre::passe_haut(65.0, PLAT)]);
    saturer(&mut v, 0.6 + 2.2 * gorge.force);
    let len = v.len();
    for x in v.iter_mut().take(n(0.012)).enumerate().map(|(i, x)| (i as f64 / n(0.012) as f64, x)) {
        *x.1 *= x.0;
    }
    eteindre(&mut v, (0.12f64).min(0.3 * instant(len)));
    v
}

/// L'air frotte sur des chairs sèches : un souffle aigu, par bouffées, au rythme des battements.
fn frotter(v: &mut [f64], gorge: &Gorge, rng: &mut Mt) {
    let k = gorge.conduit;
    let filtres = [Filtre::passe_haut(1700.0 * k, PLAT), Filtre::passe_bas(3700.0 * k, PLAT)];
    let air = filtrer(&bruit(rng, v.len()), &filtres);
    let part = (0.03 + 0.12 * gorge.raucite) / efficace(&air).max(1e-9);
    let mut suit = 0.0;
    for (x, b) in v.iter_mut().zip(&air) {
        let a = x.abs();
        suit += (a - suit) * if a > suit { 0.25 } else { 0.006 };
        *x += part * suit * b;
    }
}

/// Des bulles crèvent dans la gorge : chacune coupe la voix un instant, et sonne.
fn clapoter(v: &mut [f64], part: f64, rng: &mut Mt) {
    let e = efficace(v);
    let mut t = rng.uniform(0.01, 0.05);
    while n(t) < v.len() {
        let creux = n(rng.uniform(0.006, 0.022));
        let i = n(t);
        let fort: f64 = v.iter().skip(i).take(creux.max(1)).fold(0.0, |p, x| p.max(x.abs()));
        for (k, x) in v.iter_mut().skip(i).take(creux).enumerate() {
            *x *= 1.0 - 0.85 * part * (PI * k as f64 / creux as f64).sin();
        }
        let sonne = bulle(rng.uniform(150.0, 430.0), rng.uniform(0.03, 0.18));
        poser(v, &sonne, i + creux / 2, part * (0.35 * fort + 0.30 * e) * rng.uniform(0.3, 1.0));
        t += rng.uniform(0.018, 0.075);
    }
}

/// Les dix voix de zombies : leur gorge, et ce qu'elle fait.
pub(crate) fn zombie(rang: usize, rng: &mut Mt) -> Vec<f64> {
    let p = |t: f64, f0: f64, voix: f64, souffle: f64, bouche: [f64; 3]| Pose { t, f0, voix, souffle, bouche };
    let gorge = |conduit, raucite, grogne, gargouille, force| Gorge { conduit, raucite, grogne, gargouille, force };
    let (g, poses): (Gorge, Vec<Pose>) = match rang {
        // Râle long, qui retombe.
        0 => (
            gorge(0.94, 0.55, (31.0, 0.55), 0.25, 0.7),
            vec![
                p(0.0, 78.0, 0.0, 0.05, OU),
                p(0.18, 98.0, 0.8, 0.10, O),
                p(0.42, 108.0, 1.0, 0.12, A),
                p(0.80, 74.0, 0.7, 0.14, O),
                p(1.05, 55.0, 0.0, 0.10, OU),
            ],
        ),
        // Grognement bref.
        1 => (
            gorge(0.88, 0.45, (36.0, 0.7), 0.15, 0.9),
            vec![
                p(0.0, 92.0, 0.1, 0.05, OU),
                p(0.07, 118.0, 1.0, 0.08, O),
                p(0.24, 96.0, 0.9, 0.10, E),
                p(0.52, 58.0, 0.0, 0.08, OU),
            ],
        ),
        // Gémissement qui monte, puis se brise.
        2 => (
            gorge(1.0, 0.55, (27.0, 0.45), 0.15, 0.7),
            vec![
                p(0.0, 84.0, 0.0, 0.06, OU),
                p(0.25, 96.0, 0.7, 0.08, OU),
                p(0.62, 158.0, 1.0, 0.10, O),
                p(0.78, 149.0, 0.9, 0.16, A),
                p(1.12, 82.0, 0.0, 0.14, O),
            ],
        ),
        // Cri de gorge, rauque.
        3 => (
            gorge(0.97, 0.95, (52.0, 0.80), 0.0, 1.6),
            vec![
                p(0.0, 150.0, 0.2, 0.15, E),
                p(0.09, 236.0, 1.0, 0.22, A),
                p(0.36, 248.0, 1.0, 0.26, AI),
                p(0.62, 170.0, 0.7, 0.24, A),
                p(0.86, 95.0, 0.0, 0.12, O),
            ],
        ),
        // Plainte de femme, soufflée.
        4 => (
            gorge(1.17, 0.62, (33.0, 0.50), 0.10, 0.7),
            vec![
                p(0.0, 168.0, 0.0, 0.12, E),
                p(0.16, 208.0, 0.8, 0.16, AI),
                p(0.46, 184.0, 0.9, 0.18, A),
                p(0.92, 118.0, 0.0, 0.16, O),
            ],
        ),
        // L'air rentre : un râle d'inspiration, à peine voisé.
        5 => (
            gorge(1.03, 0.85, (24.0, 0.5), 0.30, 0.6),
            vec![
                p(0.0, 36.0, 0.1, 0.05, O),
                p(0.30, 44.0, 0.5, 0.30, E),
                p(0.68, 62.0, 0.7, 0.42, AI),
                p(0.84, 58.0, 0.2, 0.20, I),
                p(0.95, 50.0, 0.0, 0.0, I),
            ],
        ),
        // Crécelle : la glotte claque un coup après l'autre, dans du liquide.
        6 => (
            gorge(0.92, 0.70, (19.0, 0.3), 0.75, 0.8),
            vec![
                p(0.0, 40.0, 0.2, 0.05, O),
                p(0.22, 34.0, 1.0, 0.08, O),
                p(0.85, 29.0, 0.9, 0.10, E),
                p(1.25, 24.0, 0.6, 0.08, OU),
                p(1.50, 21.0, 0.0, 0.04, OU),
            ],
        ),
        // Grondement tenu, menaçant.
        7 => (
            gorge(0.84, 0.50, (24.0, 0.85), 0.20, 1.1),
            vec![
                p(0.0, 60.0, 0.1, 0.05, OU),
                p(0.25, 70.0, 0.9, 0.08, OU),
                p(0.95, 82.0, 1.0, 0.12, O),
                p(1.30, 92.0, 1.0, 0.14, A),
                p(1.60, 58.0, 0.0, 0.08, O),
            ],
        ),
        // Deux coups de gorge.
        8 => (
            gorge(0.96, 0.55, (34.0, 0.6), 0.20, 0.9),
            vec![
                p(0.0, 88.0, 0.1, 0.05, O),
                p(0.09, 112.0, 1.0, 0.08, A),
                p(0.30, 78.0, 0.6, 0.10, O),
                p(0.42, 70.0, 0.05, 0.06, OU),
                p(0.54, 104.0, 0.9, 0.08, O),
                p(0.72, 122.0, 1.0, 0.12, A),
                p(1.12, 62.0, 0.0, 0.10, OU),
            ],
        ),
        // Feulement : l'air force d'abord, la voix vient dessous.
        _ => (
            gorge(1.08, 0.80, (43.0, 0.7), 0.05, 1.2),
            vec![
                p(0.0, 95.0, 0.0, 0.10, I),
                p(0.12, 100.0, 0.1, 0.62, AI),
                p(0.38, 128.0, 0.7, 0.50, AI),
                p(0.66, 146.0, 1.0, 0.34, A),
                p(1.08, 84.0, 0.0, 0.18, E),
            ],
        ),
    };
    parler(&g, &poses, rng)
}

/// Rumeur d'une foule, en boucle de `duree` s : leurs voix, lentes ou pressées, certaines loin derrière.
pub(crate) fn foule(duree: f64, rng: &mut Mt) -> Vec<f64> {
    let voix: Vec<Vec<f64>> = (0..10).map(|k| a_un(zombie(k, rng))).collect();
    let loin: Vec<Vec<f64>> = voix.iter().map(|v| a_un(filtrer(v, &[Filtre::passe_bas(700.0, PLAT); 2]))).collect();
    let mut v = vec![0.0; n(duree)];
    let mut t = 0.0;
    while t < duree {
        // Le cri de gorge et le feulement restent rares.
        let k = [0, 0, 1, 2, 2, 4, 4, 5, 6, 6, 7, 7, 8, 8, 3, 9][(rng.random() * 16.0) as usize % 16];
        let (d, derriere) = (rng.uniform(0.80, 1.16), rng.random() < 0.65);
        let source = if derriere { &loin[k] } else { &voix[k] };
        let ralenti: Vec<f64> = (0..(source.len() as f64 / d) as usize)
            .map(|i| {
                let x = i as f64 * d;
                let (j, r) = (x as usize, x.fract());
                source[j] * (1.0 - r) + source.get(j + 1).copied().unwrap_or(0.0) * r
            })
            .collect();
        poser_en_boucle(&mut v, &ralenti, n(t), rng.uniform(0.25, 1.0) * if derriere { 0.6 } else { 0.8 });
        t += rng.uniform(0.05, 0.26);
    }
    filtrer_en_boucle(&v, &[Filtre::passe_bas(3800.0, PLAT)])
}

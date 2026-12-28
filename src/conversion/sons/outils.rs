//! Outils des sons calculés : filtres, bruits, enveloppes, boucles sans raccord.
//!
//! Tout est en flottants 64 bits à [`R`] échantillons par seconde ; le hasard vient du Mersenne Twister, d'une graine
//! fixe : un son a toujours les mêmes octets.

use std::f64::consts::{PI, TAU};

use super::R;
use crate::conversion::mt::Mt;

/// Échantillons par seconde.
pub(crate) const FE: f64 = R as f64;

/// Nombre d'échantillons de `t` secondes.
pub(crate) fn n(t: f64) -> usize {
    (t * FE) as usize
}

/// Instant (s) de l'échantillon `i`.
pub(crate) fn instant(i: usize) -> f64 {
    i as f64 / FE
}

/// 0 avant `a`, 1 après `b`, lisse entre les deux.
pub(crate) fn rampe(x: f64, a: f64, b: f64) -> f64 {
    let t = ((x - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// Monte en `attaque` s, puis décroît d'un facteur e toutes les `chute` s ; nulle avant 0.
pub(crate) fn enveloppe(t: f64, attaque: f64, chute: f64) -> f64 {
    if t < 0.0 {
        0.0
    } else if t < attaque {
        t / attaque
    } else {
        (-(t - attaque) / chute).exp()
    }
}

/// Bruit blanc dans [-1, 1].
pub(crate) fn bruit(rng: &mut Mt, len: usize) -> Vec<f64> {
    (0..len).map(|_| rng.uniform(-1.0, 1.0)).collect()
}

/// Filtre du second ordre (formules de R. Bristow-Johnson), forme transposée.
#[derive(Debug, Clone, Copy)]
pub(crate) struct Filtre {
    b: [f64; 3],
    a: [f64; 2],
    z: [f64; 2],
}

/// Qualité d'un filtre sans bosse.
pub(crate) const PLAT: f64 = std::f64::consts::FRAC_1_SQRT_2;

impl Filtre {
    fn new(b: [f64; 3], a: [f64; 3]) -> Self {
        Filtre { b: b.map(|x| x / a[0]), a: [a[1] / a[0], a[2] / a[0]], z: [0.0; 2] }
    }

    /// Cosinus et largeur d'un filtre réglé à `f` Hz, de qualité `q`.
    fn angles(f: f64, q: f64) -> (f64, f64) {
        let w = TAU * f.clamp(5.0, 0.47 * FE) / FE;
        (w.cos(), w.sin() / (2.0 * q))
    }

    pub(crate) fn passe_bas(f: f64, q: f64) -> Self {
        let (c, l) = Filtre::angles(f, q);
        Filtre::new([(1.0 - c) / 2.0, 1.0 - c, (1.0 - c) / 2.0], [1.0 + l, -2.0 * c, 1.0 - l])
    }

    pub(crate) fn passe_haut(f: f64, q: f64) -> Self {
        let (c, l) = Filtre::angles(f, q);
        Filtre::new([(1.0 + c) / 2.0, -(1.0 + c), (1.0 + c) / 2.0], [1.0 + l, -2.0 * c, 1.0 - l])
    }

    /// Gain de 1 à `f`.
    pub(crate) fn passe_bande(f: f64, q: f64) -> Self {
        let (c, l) = Filtre::angles(f, q);
        Filtre::new([l, 0.0, -l], [1.0 + l, -2.0 * c, 1.0 - l])
    }

    /// Résonance à `f` Hz, large de `bande` Hz, de gain 1 dans le grave : un formant.
    pub(crate) fn resonance(f: f64, bande: f64) -> Self {
        let r = (-PI * bande / FE).exp();
        let (b, c) = (2.0 * r * (TAU * f.min(0.47 * FE) / FE).cos(), -r * r);
        Filtre { b: [1.0 - b - c, 0.0, 0.0], a: [-b, -c], z: [0.0; 2] }
    }

    /// Les réglages d'un autre filtre, sans perdre ce que celui-ci a en mémoire.
    pub(crate) fn regler(&mut self, autre: Filtre) {
        (self.b, self.a) = (autre.b, autre.a);
    }

    pub(crate) fn suivant(&mut self, x: f64) -> f64 {
        let y = self.b[0] * x + self.z[0];
        self.z[0] = self.b[1] * x - self.a[0] * y + self.z[1];
        self.z[1] = self.b[2] * x - self.a[1] * y;
        y
    }
}

/// `v` à travers ces filtres, l'un après l'autre.
pub(crate) fn filtrer(v: &[f64], filtres: &[Filtre]) -> Vec<f64> {
    let mut f = filtres.to_vec();
    v.iter().map(|x| f.iter_mut().fold(*x, |x, f| f.suivant(x))).collect()
}

/// Comme [`filtrer`], pour un son en boucle : le filtre a déjà fait un tour, la fin s'enchaîne sur le début.
pub(crate) fn filtrer_en_boucle(v: &[f64], filtres: &[Filtre]) -> Vec<f64> {
    let mut f = filtres.to_vec();
    let mut tour = || -> Vec<f64> { v.iter().map(|x| f.iter_mut().fold(*x, |x, f| f.suivant(x))).collect() };
    tour();
    tour()
}

/// Bruit filtré en passe-bas dont la coupure suit `coupure(t)` (Hz).
pub(crate) fn bruit_filant(rng: &mut Mt, len: usize, coupure: impl Fn(f64) -> f64) -> Vec<f64> {
    let mut f = [Filtre::passe_bas(coupure(0.0), PLAT); 2];
    (0..len)
        .map(|i| {
            if i.is_multiple_of(16) {
                let r = Filtre::passe_bas(coupure(instant(i)), PLAT);
                f.iter_mut().for_each(|f| f.regler(r));
            }
            let x = rng.uniform(-1.0, 1.0);
            f.iter_mut().fold(x, |x, f| f.suivant(x))
        })
        .collect()
}

/// Ajoute `w` à `v` à partir de l'échantillon `i`, avec un gain ; ce qui dépasse la fin est perdu.
pub(crate) fn poser(v: &mut [f64], w: &[f64], i: usize, gain: f64) {
    v.iter_mut().skip(i).zip(w).for_each(|(a, b)| *a += gain * b);
}

/// Comme [`poser`], dans un son en boucle : ce qui dépasse la fin revient au début.
pub(crate) fn poser_en_boucle(v: &mut [f64], w: &[f64], i: usize, gain: f64) {
    let len = v.len();
    w.iter().enumerate().for_each(|(k, x)| v[(i + k) % len] += gain * x);
}

/// Corps frappé : une somme de sinus amortis `(fréquence, chute en s, gain)`, pendant `duree` s.
pub(crate) fn frappe(modes: &[(f64, f64, f64)], duree: f64) -> Vec<f64> {
    let voix = |t: f64, &(f, chute, g): &(f64, f64, f64)| g * (-t / chute).exp() * (TAU * f * t).sin();
    (0..n(duree)).map(|i| modes.iter().map(|m| voix(instant(i), m)).sum()).collect()
}

/// Bulle qui remonte (van den Doel, 2005) : un sinus amorti, d'autant plus vite qu'il est aigu, qui monte de `monte`.
pub(crate) fn bulle(f: f64, monte: f64) -> Vec<f64> {
    let chute = 0.043 * f + 0.0014 * f.powf(1.5);
    let mut phase = 0.0;
    (0..n(6.0 / chute))
        .map(|i| {
            let t = instant(i);
            phase += TAU * f * (1.0 + monte * chute * t) / FE;
            (-chute * t).exp() * f64::sin(phase)
        })
        .collect()
}

/// Écrête en douceur ce que `force` pousse au-delà de 1 : le micro et l'oreille saturent.
pub(crate) fn saturer(v: &mut [f64], force: f64) {
    let p = super::crete(v).max(1e-9);
    v.iter_mut().for_each(|x| *x = (*x / p * force).tanh());
}

/// Éteint les `t` dernières secondes.
pub(crate) fn eteindre(v: &mut [f64], t: f64) {
    let len = v.len();
    let f = n(t).min(len);
    for (k, x) in v[len - f..].iter_mut().enumerate() {
        *x *= (1.0 - (k + 1) as f64 / f as f64).powi(2);
    }
}

/// Valeur efficace.
pub(crate) fn efficace(v: &[f64]) -> f64 {
    (v.iter().map(|x| x * x).sum::<f64>() / v.len().max(1) as f64).sqrt()
}

/// `v` ramené à une valeur efficace de 1.
pub(crate) fn a_un(mut v: Vec<f64>) -> Vec<f64> {
    let e = efficace(&v).max(1e-12);
    v.iter_mut().for_each(|x| *x /= e);
    v
}

/// Grandeur qui erre entre 0 et 1, sans période audible, dans un son en boucle de `len` échantillons ; `pas` : durée (s)
/// d'un glissement.
pub(crate) fn errance(rng: &mut Mt, len: usize, pas: f64) -> Vec<f64> {
    let k = ((len as f64 / FE / pas).round() as usize).max(2);
    let points: Vec<f64> = (0..k).map(|_| rng.random()).collect();
    (0..len)
        .map(|i| {
            let x = i as f64 * k as f64 / len as f64;
            let j = x as usize;
            points[j % k] + (points[(j + 1) % k] - points[j % k]) * rampe(x, j as f64, (j + 1) as f64)
        })
        .collect()
}

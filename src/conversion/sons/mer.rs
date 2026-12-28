//! La mer, en boucle : le ressac d'une plage, et la houle du large contre une coque.

use super::outils::*;
use crate::conversion::mt::Mt;

/// Bandes du bruit de l'eau : fréquence (Hz) et qualité.
const BANDES: [(f64, f64); 6] = [(75.0, 0.6), (210.0, 0.6), (560.0, 0.6), (1400.0, 0.6), (3400.0, 0.6), (8000.0, 0.7)];

/// Le même bruit, en boucle de `len` échantillons, séparé en [`BANDES`] de force égale.
fn bandes(rng: &mut Mt, len: usize) -> Vec<Vec<f64>> {
    let b = bruit(rng, len);
    BANDES.iter().map(|&(f, q)| a_un(filtrer_en_boucle(&b, &[Filtre::passe_bande(f, q); 2]))).collect()
}

/// Temps écoulé depuis `t0`, dans une boucle de `duree` s : de -`duree`/4 à 3/4.
fn depuis(t: f64, t0: f64, duree: f64) -> f64 {
    (t - t0 + 0.25 * duree).rem_euclid(duree) - 0.25 * duree
}

/// Écume : des bulles crèvent, `par_s` par seconde au plus fort de `force(t)`.
fn ecume(v: &mut [f64], rng: &mut Mt, (par_s, gain): (f64, f64), aigu: (f64, f64), force: impl Fn(f64) -> f64) {
    let duree = v.len() as f64 / FE;
    for _ in 0..(par_s * duree) as usize {
        let t = rng.random() * duree;
        let f = force(t);
        if rng.random() < f {
            // Les petites bulles sont les plus nombreuses.
            let hz = aigu.0 * (aigu.1 / aigu.0).powf(rng.random().powf(0.7));
            let fort = gain * f.sqrt() * rng.uniform(0.2, 1.0) * (aigu.0 / hz).powf(0.35);
            poser_en_boucle(v, &bulle(hz, 0.02), n(t), fort);
        }
    }
}

/// Une vague : instant où elle déferle (s), taille, durée de son déferlement (s).
type Vague = (f64, f64, f64);

/// Ressac sur une plage de sable et de galets, en boucle de `duree` s : chaque vague monte, déferle d'un bout à l'autre,
/// s'étale en écume, puis se retire ; au loin, la mer ne se tait jamais.
pub(crate) fn ressac(duree: f64, rng: &mut Mt) -> Vec<f64> {
    let len = n(duree);
    let eau = bandes(rng, len);
    // Des vagues inégales, une toutes les six à neuf secondes, chacune en deux ou trois pans.
    let nombre = (duree / 7.4).round() as usize;
    let mut pans: Vec<Vague> = Vec::new();
    for k in 0..nombre {
        let t = (k as f64 + rng.uniform(-0.14, 0.14)) * duree / nombre as f64;
        let taille = rng.uniform(0.55, 1.0);
        pans.push((t, taille, rng.uniform(0.9, 1.4)));
        for _ in 0..2 {
            pans.push((t + rng.uniform(0.35, 1.7), taille * rng.uniform(0.35, 0.75), rng.uniform(0.6, 1.1)));
        }
    }
    // Ce que chaque bande reçoit d'un pan, `d` s après qu'il a déferlé.
    let part = |b: usize, d: f64, chute: f64| -> f64 {
        let monte = rampe(d, -2.6, 0.1) * rampe(-d, -1.2, 0.3);
        let casse = |a: f64, c: f64| if d < 0.0 { rampe(d, -a, 0.0) } else { (-d / c).exp() };
        let etale = |a: f64, c: f64| if d < 0.0 { 0.0 } else { rampe(d, 0.0, a) * (-(d - a).max(0.0) / c).exp() };
        let retire = rampe(d, 2.2, 3.6) * rampe(-d, -6.2, -4.0);
        match b {
            0 => 0.55 * monte + 1.00 * casse(0.35, 0.8 * chute),
            1 => 0.35 * monte + 1.00 * casse(0.30, 0.9 * chute),
            2 => 0.12 * monte + 0.95 * casse(0.24, 1.0 * chute) + 0.10 * retire,
            3 => 0.80 * casse(0.18, 0.9 * chute) + 0.30 * etale(0.5, 1.3) + 0.12 * retire,
            4 => 0.50 * casse(0.12, 0.7 * chute) + 0.34 * etale(0.8, 1.8) + 0.12 * retire,
            _ => 0.22 * casse(0.08, 0.5 * chute) + 0.24 * etale(1.0, 2.1) + 0.05 * retire,
        }
    };
    let loin = errance(rng, len, 2.7);
    let remous: Vec<Vec<f64>> =
        [0.21, 0.13, 0.09, 0.06, 0.045, 0.03].iter().map(|pas| errance(rng, len, *pas)).collect();
    let fond = [0.13, 0.12, 0.085, 0.05, 0.026, 0.010];
    let mut v = vec![0.0; len];
    let mut gains = [0.0; BANDES.len()];
    for (i, x) in v.iter_mut().enumerate() {
        if i.is_multiple_of(64) {
            let t = instant(i);
            gains = std::array::from_fn(|b| {
                pans.iter().map(|&(t0, taille, chute)| taille * part(b, depuis(t, t0, duree), chute)).sum::<f64>()
            });
        }
        for (b, g) in gains.iter().enumerate() {
            *x += eau[b][i] * (fond[b] * (0.6 + 0.8 * loin[i]) + 0.62 * g * (0.55 + 0.9 * remous[b][i]));
        }
    }
    // L'écume pétille sur le sable, les galets roulent quand l'eau se retire.
    let mousse = |t: f64| -> f64 {
        pans.iter()
            .map(|&(t0, a, _)| {
                let d = depuis(t, t0, duree);
                a * rampe(d, 0.1, 1.1) * (-(d - 1.1).max(0.0) / 1.7).exp()
            })
            .sum::<f64>()
            .min(1.0)
    };
    ecume(&mut v, rng, (2600.0, 0.20), (1500.0, 9500.0), mousse);
    let galets = |t: f64| -> f64 {
        pans.iter()
            .map(|&(t0, a, _)| {
                let d = depuis(t, t0, duree);
                0.8 * a * rampe(d, 2.3, 3.4) * rampe(-d, -5.6, -3.9)
            })
            .sum::<f64>()
            .min(1.0)
    };
    for _ in 0..(90.0 * duree) as usize {
        let t = rng.random() * duree;
        if rng.random() < galets(t) {
            let f = rng.uniform(900.0, 3600.0);
            let choc = frappe(&[(f, 0.0035, 1.0), (2.3 * f, 0.0018, 0.5)], 0.02);
            poser_en_boucle(&mut v, &choc, n(t), rng.uniform(0.02, 0.14));
        }
    }
    v
}

/// Pleine mer, en boucle de `duree` s : la houle gronde et soulève, une crête blanchit de loin en loin, l'eau claque et
/// glougloute contre la coque.
pub(crate) fn houle(duree: f64, rng: &mut Mt) -> Vec<f64> {
    let len = n(duree);
    let eau = bandes(rng, len);
    let lames = (duree / 8.6).round() as usize;
    let creux: Vec<(f64, f64)> = (0..lames)
        .map(|k| ((k as f64 + rng.uniform(-0.12, 0.12)) * duree / lames as f64, rng.uniform(0.6, 1.0)))
        .collect();
    let cretes: Vec<(f64, f64)> =
        (0..lames).map(|k| (creux[k].0 + rng.uniform(0.5, 6.0), rng.uniform(0.2, 0.9))).collect();
    let souleve = |t: f64| -> f64 {
        creux
            .iter()
            .map(|&(t0, a)| {
                let d = depuis(t, t0, duree);
                a * rampe(d, -3.4, 0.0) * rampe(-d, -4.2, 0.2)
            })
            .sum()
    };
    let blanchit = |t: f64| -> f64 {
        cretes
            .iter()
            .map(|&(t0, a)| {
                let d = depuis(t, t0, duree);
                a * rampe(d, -0.4, 0.3) * (-(d - 0.3).max(0.0) / 1.1).exp()
            })
            .sum()
    };
    let remous: Vec<Vec<f64>> =
        [0.35, 0.19, 0.11, 0.07, 0.05, 0.04].iter().map(|pas| errance(rng, len, *pas)).collect();
    let (calme, lame, crete) = (
        [0.34, 0.24, 0.10, 0.036, 0.016, 0.006],
        [1.0, 0.72, 0.24, 0.05, 0.015, 0.0],
        [0.0, 0.05, 0.16, 0.20, 0.13, 0.05],
    );
    let mut v = vec![0.0; len];
    let (mut s, mut b) = (0.0, 0.0);
    for (i, x) in v.iter_mut().enumerate() {
        if i.is_multiple_of(64) {
            (s, b) = (souleve(instant(i)), blanchit(instant(i)));
        }
        for k in 0..BANDES.len() {
            *x += eau[k][i] * (calme[k] + lame[k] * s + crete[k] * b) * (0.5 + remous[k][i]);
        }
    }
    clapot(&mut v, &souleve, rng);
    v
}

/// L'eau contre la coque : une claque sourde, la tôle qui répond, puis des bulles qui remontent ; surtout quand la lame passe.
fn clapot(v: &mut [f64], lame: &impl Fn(f64) -> f64, rng: &mut Mt) {
    let duree = v.len() as f64 / FE;
    let mut t = rng.uniform(0.2, 0.9);
    while t < duree - 0.3 {
        let fort = (0.25 + 0.75 * lame(t).min(1.0)) * rng.uniform(0.35, 1.0);
        let len = n(0.35);
        let claque = bruit_filant(rng, len, |t| 260.0 + 1700.0 * (-t / 0.030).exp());
        let claque: Vec<f64> =
            claque.iter().enumerate().map(|(i, x)| x * enveloppe(instant(i), 0.006, 0.055)).collect();
        poser_en_boucle(v, &claque, n(t), 3.4 * fort);
        let a = rng.uniform(0.92, 1.10);
        let tole = frappe(
            &[(88.0 * a, 0.16, 1.0), (143.0 * a, 0.12, 0.7), (226.0 * a, 0.08, 0.45), (371.0 * a, 0.05, 0.25)],
            0.6,
        );
        poser_en_boucle(v, &tole, n(t + 0.004), 0.75 * fort);
        for _ in 0..(4.0 + 12.0 * fort * rng.random()) as usize {
            let retard = 0.05 + 0.65 * rng.random().powf(1.3);
            let f = rng.uniform(190.0, 420.0) * (1.0 + 1.3 * rng.random().powi(2));
            poser_en_boucle(v, &bulle(f, rng.uniform(0.05, 0.30)), n(t + retard), fort * rng.uniform(0.10, 0.42));
        }
        t += rng.uniform(0.7, 2.6) * (1.25 - 0.5 * lame(t).min(1.0));
    }
}

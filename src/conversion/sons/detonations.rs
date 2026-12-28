//! Coups de feu, coups de canon et explosions.
//!
//! Une détonation est la même chose à toute échelle : une onde de choc (montée immédiate, puis dépression : l'onde de
//! Friedlander), des gaz turbulents dont les aigus s'éteignent d'abord, un coup sourd, l'écho du sol et des façades, puis
//! une traîne diffuse. Le calibre (mm) ou la charge (kg de TNT) règle le tout : plus il est gros, plus c'est long et grave.

use std::f64::consts::TAU;

use super::crete;
use super::outils::*;
use crate::conversion::mt::Mt;

/// Ce qui distingue une détonation d'une autre.
struct Detonation {
    /// Durée de la surpression (s).
    onde: f64,
    /// Gaz : chute (s), coupure au départ (Hz), force.
    gaz: (f64, f64, f64),
    /// Coup sourd : fréquence (Hz), chute (s), force.
    coup: (f64, f64, f64),
    /// Écho des alentours : nombre, étendue (s), force.
    echos: (usize, f64, f64),
    /// Traîne : chute (s), coupure à la fin (Hz), force.
    traine: (f64, f64, f64),
}

impl Detonation {
    fn faire(&self, duree: f64, rng: &mut Mt) -> Vec<f64> {
        let len = n(duree);
        let direct = self.direct(rng);
        let mut v = vec![0.0; len];
        poser(&mut v, &direct, 0, 1.0);
        // Le sol, tout de suite ; puis ce qui entoure, de plus en plus sourd et serré.
        poser(&mut v, &filtrer(&direct, &[Filtre::passe_bas(5000.0, PLAT)]), n(0.0035 + 2.0 * self.onde), 0.55);
        let (nombre, etendue, force) = self.echos;
        let sourds = [4200.0, 2200.0, 1000.0].map(|f| filtrer(&direct, &[Filtre::passe_bas(f, PLAT)]));
        for k in 0..nombre {
            let part = (k as f64 + rng.random()) / nombre as f64;
            let retard = 0.011 + etendue * part.powf(1.4);
            let gain =
                force * (1.0 - part).powf(1.6) * rng.uniform(0.35, 1.0) * if rng.random() < 0.5 { -1.0 } else { 1.0 };
            poser(&mut v, &sourds[((part * 3.0) as usize).min(2)], n(retard), gain);
        }
        let (chute, fin, force) = self.traine;
        let depart = self.gaz.1 * 0.6;
        let traine = bruit_filant(rng, len, |t| fin + (depart - fin).max(0.0) * (-t / (0.45 * chute)).exp());
        let traine = a_un(traine.iter().enumerate().map(|(i, x)| x * enveloppe(instant(i), 0.012, chute)).collect());
        // Rapportée à ce qu'elle dure : la même force pour un pistolet et pour une bombe.
        let force = force * (chute / duree).sqrt();
        let creux = errance(rng, len, 0.05);
        for (i, x) in v.iter_mut().enumerate() {
            *x += force * (0.5 + creux[i]) * traine[i];
        }
        v
    }

    /// Ce qui arrive droit de la source.
    fn direct(&self, rng: &mut Mt) -> Vec<f64> {
        let (chute, clair, fort) = self.gaz;
        let (grave, tenue, sourd) = self.coup;
        let len = n((16.0 * chute).max(7.0 * tenue).max(8.0 * self.onde));
        let gaz = bruit_filant(rng, len, |t| 700.0 + clair * (-t / (1.3 * chute)).exp());
        // Le corps du coup : des graves et des médiums en désordre, à peine une hauteur.
        let blanc = bruit(rng, len);
        let bande = |f: f64| a_un(filtrer(&blanc, &[Filtre::passe_bas(f, PLAT); 2]));
        let (ventre, fond) = (bande(0.15 * clair), bande(2.4 * grave));
        let mut phase = 0.0;
        (0..len)
            .map(|i| {
                let t = instant(i);
                let u = t / self.onde;
                phase += TAU * grave * (1.0 + 1.6 * (-t / (0.35 * tenue)).exp()) / FE;
                (1.0 - u) * (-1.1 * u).exp()
                    + fort * enveloppe(t, 0.0006, chute) * 1.6 * gaz[i]
                    + fort * enveloppe(t, 0.0015, 2.4 * chute) * 0.38 * ventre[i]
                    + sourd
                        * enveloppe(t, 0.0025, tenue)
                        * (0.55 * fond[i] + 0.35 * (-t / (0.6 * tenue)).exp() * phase.sin())
            })
            .collect()
    }
}

/// Un coup, de calibre `calibre` (mm), entendu à quelques mètres ; `etouffe` : à travers un réducteur de son.
pub(crate) fn coup(calibre: f64, etouffe: bool, duree: f64, rng: &mut Mt) -> Vec<f64> {
    let k = calibre / 5.56;
    let mut d = Detonation {
        onde: 0.0006 * k,
        gaz: (0.013 * k.powf(0.55), 9500.0 * k.powf(-0.35), 1.0),
        coup: (165.0 * k.powf(-0.36), 0.030 * k.powf(0.62), 0.60 + 0.12 * k.ln()),
        echos: (24, 0.22 * k.powf(0.3), 0.50),
        traine: (0.15 * k.powf(0.40), 1000.0 * k.powf(-0.28), 0.74),
    };
    if etouffe {
        d = Detonation {
            onde: 0.0018,
            gaz: (0.020, 2600.0, 0.9),
            coup: (190.0, 0.018, 0.5),
            echos: (8, 0.08, 0.14),
            traine: (0.05, 500.0, 0.14),
        };
    }
    let mut v = d.faire(duree, rng);
    saturer(&mut v, if etouffe { 1.2 } else { 2.4 });
    // La culasse : elle recule, puis referme ; une grosse pièce la couvre.
    if calibre < 15.0 {
        let force = if etouffe { 0.42 } else { 0.10 };
        for (t, g) in [(0.028, 0.7), (0.072, 1.0)] {
            let a = rng.uniform(0.94, 1.06);
            let modes = [(1480.0, 0.010, 0.6), (2350.0, 0.007, 0.8), (3720.0, 0.005, 0.7), (5480.0, 0.003, 0.5)];
            let mut choc = frappe(&modes.map(|(f, c, g)| (f * a * k.powf(-0.3), 0.6 * c * k.sqrt(), 0.5 * g)), 0.06);
            let frotte = filtrer(&bruit(rng, choc.len()), &[Filtre::passe_bande(3100.0, 0.6)]);
            choc.iter_mut()
                .zip(frotte)
                .enumerate()
                .for_each(|(i, (x, b))| *x += 2.2 * enveloppe(instant(i), 0.001, 0.006) * b);
            poser(&mut v, &choc, n(t * k.powf(0.3) * a), force * g);
        }
    }
    finir(v)
}

/// Coupe ce qui ne s'entend plus à la fin (sous un cinq-centième de la crête), et y mène en douceur.
fn finir(mut v: Vec<f64>) -> Vec<f64> {
    let seuil = 0.002 * crete(&v);
    let fin = v.iter().rposition(|x| x.abs() > seuil).map_or(0, |i| i + 1);
    v.truncate(fin);
    eteindre(&mut v, 0.35 * instant(fin));
    v
}

/// Une rafale : `coups` coups, un toutes les `cadence` s, chacun un peu différent.
pub(crate) fn rafale(calibre: f64, coups: usize, cadence: f64, rng: &mut Mt) -> Vec<f64> {
    let seul = 0.30 + 0.012 * calibre;
    let mut v = vec![0.0; n(cadence * (coups - 1) as f64 + seul + 0.01)];
    for k in 0..coups {
        let c = coup(calibre * rng.uniform(0.96, 1.04), false, seul, rng);
        let gigue = rng.uniform(0.0, 0.05) * cadence;
        poser(&mut v, &c, n(cadence * k as f64 + gigue), rng.uniform(0.82, 1.0));
    }
    saturer(&mut v, 1.25);
    finir(v)
}

/// L'explosion de `charge` kg de TNT, entendue de près : le coup, le grondement, et ce qui retombe.
pub(crate) fn explosion(charge: f64, duree: f64, rng: &mut Mt) -> Vec<f64> {
    let k = charge.cbrt();
    let d = Detonation {
        onde: 0.0045 * k,
        gaz: (0.075 * k.powf(0.45), 5200.0 * k.powf(-0.25), 1.15),
        coup: (72.0 * k.powf(-0.26), 0.13 * k.powf(0.5), 1.0),
        echos: (28, 0.50 * k.powf(0.25), 0.45),
        traine: (0.36 * k.powf(0.42), 420.0 * k.powf(-0.2), 0.85),
    };
    let mut v = d.faire(duree, rng);
    saturer(&mut v, 3.0);
    // Terre et débris : serrés d'abord, puis épars.
    let mut t = 0.10 * k.powf(0.4);
    while t < duree * 0.92 {
        let (a, g) = (rng.random(), (-t / (0.35 * duree)).exp() * rng.uniform(0.02, 0.13));
        let gros = n(0.004 + 0.03 * a * a);
        let motte = bruit_filant(rng, gros, |_| 700.0 + 4200.0 * (1.0 - a).powi(2));
        let chute: Vec<f64> =
            motte.iter().enumerate().map(|(i, x)| x * (1.0 - i as f64 / gros as f64).powi(3)).collect();
        poser(&mut v, &chute, n(t), 2.2 * g);
        t += rng.uniform(0.002, 0.010) * (1.0 + 5.0 * t / duree);
    }
    finir(v)
}

/// `v` entendu de loin : l'air a mangé ce qui dépasse `coupure` (Hz), le front est émoussé, et le relief renvoie le reste
/// pendant `roule` s.
pub(crate) fn de_loin(v: &[f64], coupure: f64, roule: f64, rng: &mut Mt) -> Vec<f64> {
    let bas = |f: f64| [Filtre::passe_bas(f, PLAT), Filtre::passe_bas(1.4 * f, PLAT)];
    let sourd = a_un(filtrer(v, &bas(coupure)));
    let plus_sourd = a_un(filtrer(v, &bas(0.45 * coupure)));
    let mut o = vec![0.0; v.len() + n(roule)];
    poser(&mut o, &sourd, 0, 1.0);
    // Une vingtaine de renvois, de plus en plus serrés, faibles et graves.
    for k in 0..20 {
        let part = (k as f64 + rng.random()) / 20.0;
        let gain = 0.5 * (1.0 - part).powi(2) * rng.uniform(0.3, 1.0);
        poser(&mut o, if part < 0.3 { &sourd } else { &plus_sourd }, n(0.05 + (roule - 0.05) * part.powf(0.85)), gain);
    }
    finir(o)
}

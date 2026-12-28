//! Sons des armes, des munitions, des engins et des lieux (`sons/<id>.wav`) : chaque son de l'inventaire qui a une
//! recette, fait par elle. Tous sont calculés par le projet (CC-BY-SA-4.0) : les détonations, les moteurs et les voix
//! par les outils de [`crate::conversion::sons`], le reste ici.
//!
//! Déterministes : bruit du Mersenne Twister, graine tirée de l'identifiant ;
//! l'essai de conversion compare leurs empreintes.

use std::f64::consts::TAU;
use std::fs;
use std::path::Path;

use crate::conversion::mt::Mt;
use crate::conversion::sons::moteur::{Diesel, diesel};
use crate::conversion::sons::{R, detonations, encoder, graine, voix};
use crate::inventaire::{Inventaire, RecetteSon};

fn n(t: f64) -> usize {
    (t * f64::from(R)) as usize
}

/// Passe-bas d'un pôle (`a` dans ]0, 1] : plus petit, plus sourd).
fn passe_bas(v: &[f64], a: f64) -> Vec<f64> {
    let mut y = 0.0;
    v.iter()
        .map(|x| {
            y += a * (x - y);
            y
        })
        .collect()
}

fn passe_haut(v: &[f64], a: f64) -> Vec<f64> {
    let b = passe_bas(v, a);
    v.iter().zip(b).map(|(x, y)| x - y).collect()
}

/// Ajoute `w` à `v` à partir de l'échantillon `i`, avec un gain.
fn meler(v: &mut Vec<f64>, w: &[f64], i: usize, gain: f64) {
    if v.len() < i + w.len() {
        v.resize(i + w.len(), 0.0);
    }
    for (k, x) in w.iter().enumerate() {
        v[i + k] += gain * x;
    }
}

/// Bouclé : la fin se fond dans le début sur `f` s (comme le réacteur).
fn boucler(v: &[f64], f: f64) -> Vec<f64> {
    let f = n(f).min(v.len() / 3);
    let m = v.len();
    let mut o: Vec<f64> =
        (0..f).map(|i| v[i] * i as f64 / f as f64 + v[m - f + i] * (1.0 - i as f64 / f as f64)).collect();
    o.extend_from_slice(&v[f..m - f]);
    o
}

fn enveloppe_exp(t: f64, attaque: f64, chute: f64) -> f64 {
    if t < attaque { t / attaque } else { (-(t - attaque) / chute).exp() }
}

/// Bruit blanc dans [-1, 1].
fn bruit(rng: &mut Mt, len: usize) -> Vec<f64> {
    (0..len).map(|_| rng.uniform(-1.0, 1.0)).collect()
}

/// Sinus à fréquence variable `f(t)` (phase intégrée).
fn balayage(len: usize, f: impl Fn(f64) -> f64) -> Vec<f64> {
    let mut phase = 0.0;
    (0..len)
        .map(|i| {
            phase += TAU * f(i as f64 / f64::from(R)) / f64::from(R);
            phase.sin()
        })
        .collect()
}

/// Bips successifs : (fréquence, durée) ; attaque et chute courtes.
fn bips(notes: &[(f64, f64)], pause: f64) -> Vec<f64> {
    let mut o = Vec::new();
    for &(f, d) in notes {
        let len = n(d);
        for i in 0..len {
            let t = i as f64 / f64::from(R);
            let env = (t / 0.005).min(1.0) * ((d - t) / 0.03).clamp(0.0, 1.0);
            o.push(env * ((TAU * f * t).sin() + 0.25 * (TAU * 2.0 * f * t).sin()));
        }
        o.extend(std::iter::repeat_n(0.0, n(pause)));
    }
    o
}

/// Impulsions brèves de bruit filtré, aux instants donnés (pas, coups de pelle).
fn impulsions(rng: &mut Mt, len: usize, instants: &[f64], duree: f64, a: f64) -> Vec<f64> {
    let mut o = vec![0.0; len];
    for &t0 in instants {
        let d = n(duree);
        let b = passe_bas(&bruit(rng, d), a);
        for (k, x) in b.iter().enumerate() {
            let i = n(t0) + k;
            if i < len {
                o[i] += x * (-(k as f64) / d as f64 * 5.0).exp();
            }
        }
    }
    o
}

/// Instants irréguliers autour d'une période.
fn instants(rng: &mut Mt, duree: f64, periode: f64, ecart: f64) -> Vec<f64> {
    let mut v = Vec::new();
    let mut t = rng.uniform(0.0, periode);
    while t < duree {
        v.push(t);
        t += periode * (1.0 + rng.uniform(-ecart, ecart));
    }
    v
}

/// Son synthétisé par le projet : celui de sa famille, la musique du menu sinon. Une
/// famille ne tire dans `rng` que pour ses propres sons.
fn synthese(modele: &str, duree: f64, vit: f64, rng: &mut Mt) -> Vec<f64> {
    armes(modele, duree, vit, rng)
        .or_else(|| moteurs(modele, duree, rng))
        .or_else(|| chantier(modele, duree, rng))
        .or_else(|| ambiances(modele, duree, rng))
        .or_else(|| interface(modele, duree, rng))
        .unwrap_or_else(|| musique(duree))
}

/// Armes : départs, obus en vol, explosion nucléaire ; bâtiment qui s'effondre.
fn armes(modele: &str, duree: f64, vit: f64, rng: &mut Mt) -> Option<Vec<f64>> {
    let len = n(duree);
    let t = |i: usize| i as f64 / f64::from(R);
    Some(match modele {
        // Départ d'une grenade de 40 mm : « bloup » grave et claquement.
        "bloop" => {
            let ton = balayage(len, |s| 60.0 + 140.0 * (-s * 18.0).exp());
            let clic = passe_bas(&bruit(rng, len), 0.3);
            (0..len).map(|i| enveloppe_exp(t(i), 0.004, 0.09) * (ton[i] + 0.4 * clic[i])).collect()
        }
        // Obus en vol : sifflement qui descend, plus fort en approchant.
        "sifflement" => {
            let ton = balayage(len, |s| 1700.0 - 1100.0 * s / duree);
            let souffle = passe_haut(&bruit(rng, len), 0.2);
            (0..len)
                .map(|i| {
                    let p = t(i) / duree;
                    (p * p).min(1.0) * ((1.0 - p) / 0.04).min(1.0) * (ton[i] + 0.15 * souffle[i])
                })
                .collect()
        }
        // Départ d'une roquette ou d'un missile : coup sourd, puis le souffle du moteur.
        "souffle" => {
            let b = bruit(rng, len);
            let coup = passe_bas(&b, 0.25 * vit);
            let jet = passe_bas(&passe_haut(&b, 0.02), 0.5 * vit);
            (0..len)
                .map(|i| {
                    1.2 * enveloppe_exp(t(i), 0.003, 0.08) * coup[i] + enveloppe_exp(t(i), 0.05, duree / 2.5) * jet[i]
                })
                .collect()
        }
        // Explosion nucléaire : claquement, puis grondement qui monte et dure.
        "nucleaire" => {
            let b = bruit(rng, len);
            let gronde = passe_bas(&passe_bas(&b, 0.01), 0.02);
            let crac = passe_bas(&b, 0.4);
            (0..len)
                .map(|i| {
                    let s = t(i);
                    0.8 * enveloppe_exp(s, 0.002, 0.15) * crac[i]
                        + 9.0 * enveloppe_exp(s, 0.8, duree / 2.5) * gronde[i]
                        + 0.3 * enveloppe_exp(s, 0.3, duree / 3.0) * (TAU * 31.0 * s).sin()
                })
                .collect()
        }
        // Bâtiment qui s'effondre : les planchers tombent d'un bloc, puis les gravats roulent.
        "eboulement" => {
            let b = bruit(rng, len);
            let (masse, plaques) = (passe_bas(&passe_bas(&b, 0.02), 0.05), passe_bas(&b, 0.2));
            let gravats = {
                let i = instants(rng, duree, 0.022, 0.9);
                impulsions(rng, len, &i, 0.02, 0.35)
            };
            (0..len)
                .map(|i| {
                    let s = t(i);
                    let fin = ((duree - s) / 0.6).clamp(0.0, 1.0);
                    fin * (enveloppe_exp(s, 0.12, 1.0) * (9.0 * masse[i] + 0.5 * plaques[i])
                        + 1.1 * enveloppe_exp(s, 0.35, 1.2) * gravats[i])
                })
                .collect()
        }
        _ => return None,
    })
}

/// Moteurs, en boucle : chenillés, avions, navires, trains.
fn moteurs(modele: &str, duree: f64, rng: &mut Mt) -> Option<Vec<f64>> {
    let len = n(duree);
    let t = |i: usize| i as f64 / f64::from(R);
    Some(match modele {
        // Chenillé : ronflement du moteur et cliquetis des patins.
        "chenilles" => {
            let b = bruit(rng, len);
            let grave = passe_bas(&b, 0.02);
            let cliquetis = {
                let i = instants(rng, duree, 0.085, 0.1);
                impulsions(rng, len, &i, 0.012, 0.6)
            };
            let v: Vec<f64> = (0..len)
                .map(|i| {
                    let s = t(i);
                    let moteur = (TAU * 42.0 * s).sin() + 0.5 * (TAU * 84.0 * s).sin() + 0.3 * (TAU * 126.0 * s).sin();
                    0.4 * moteur * (1.0 + 0.2 * (TAU * 7.0 * s).sin()) + 3.0 * grave[i] + 0.8 * cliquetis[i]
                })
                .collect();
            boucler(&v, 0.5)
        }
        // Postcombustion : grondement large et crépitant.
        "postcombustion" => {
            let b = bruit(rng, len);
            let grave = passe_bas(&passe_bas(&b, 0.03), 0.05);
            let crepite = passe_haut(&b, 0.3);
            let v: Vec<f64> = (0..len)
                .map(|i| 6.0 * grave[i] + 0.25 * b[i] + 0.15 * crepite[i] * (1.0 + (TAU * 13.0 * t(i)).sin()))
                .collect();
            boucler(&v, 0.5)
        }
        // Turbopropulseur : passage des pales, harmoniques, sifflement de la turbine.
        "turbopropulseur" => {
            let souffle = passe_bas(&bruit(rng, len), 0.06);
            let v: Vec<f64> = (0..len)
                .map(|i| {
                    let s = t(i);
                    let pales = (TAU * 98.0 * s).sin().powi(3) + 0.4 * (TAU * 196.0 * s).sin();
                    0.6 * pales + 0.08 * (TAU * 2250.0 * s).sin() + 1.5 * souffle[i]
                })
                .collect();
            boucler(&v, 0.5)
        }
        // Navire : diesel lent et eau sur la coque.
        "navire" => {
            let eau = passe_bas(&bruit(rng, len), 0.04);
            let v: Vec<f64> = (0..len)
                .map(|i| {
                    let s = t(i);
                    let diesel = (TAU * 28.0 * s).sin() + 0.6 * (TAU * 56.0 * s).sin() + 0.3 * (TAU * 84.0 * s).sin();
                    0.5 * diesel * (1.0 + 0.3 * (TAU * 4.7 * s).sin()) + 2.5 * eau[i]
                })
                .collect();
            boucler(&v, 0.5)
        }
        // Train électrique : bourdonnement, roulement, joints de rail.
        "train" => {
            let roulement = passe_bas(&bruit(rng, len), 0.05);
            let mut joints = Vec::new();
            let mut s = 0.2;
            while s < duree {
                joints.extend([s, s + 0.11]);
                s += 1.1;
            }
            let clac = impulsions(rng, len, &joints, 0.03, 0.4);
            let v: Vec<f64> = (0..len)
                .map(|i| {
                    let s = t(i);
                    0.2 * (TAU * 100.0 * s).sin() + 0.1 * (TAU * 300.0 * s).sin() + 2.0 * roulement[i] + 1.2 * clac[i]
                })
                .collect();
            boucler(&v, 0.5)
        }
        _ => return None,
    })
}

/// Chantier : pelle, marteau, scie.
fn chantier(modele: &str, duree: f64, rng: &mut Mt) -> Option<Vec<f64>> {
    let len = n(duree);
    let t = |i: usize| i as f64 / f64::from(R);
    Some(match modele {
        // Pelle : raclements dans la terre.
        "pelle" => {
            let i = instants(rng, duree, 0.9, 0.2);
            impulsions(rng, len, &i, 0.35, 0.25)
        }
        // Marteau : coups métalliques amortis.
        "marteau" => {
            let mut v = vec![0.0; len];
            for t0 in instants(rng, duree, 0.5, 0.1) {
                for k in 0..n(0.25) {
                    let i = n(t0) + k;
                    if i < len {
                        let s = k as f64 / f64::from(R);
                        v[i] += (-s * 25.0).exp() * ((TAU * 830.0 * s).sin() + 0.6 * (TAU * 2310.0 * s).sin());
                    }
                }
            }
            v
        }
        // Scie : bruit râpeux modulé par les allers-retours.
        "scie" => {
            let b = passe_haut(&bruit(rng, len), 0.15);
            (0..len).map(|i| b[i] * (0.2 + 0.8 * (TAU * 2.5 * t(i)).sin().abs())).collect()
        }
        _ => return None,
    })
}

/// Ambiances et zombies : pas, feu, pluie, ville, oiseaux.
fn ambiances(modele: &str, duree: f64, rng: &mut Mt) -> Option<Vec<f64>> {
    let len = n(duree);
    let t = |i: usize| i as f64 / f64::from(R);
    Some(match modele {
        // Course de zombies : pas rapides et irréguliers de plusieurs coureurs.
        "pas" => {
            let mut v = vec![0.0; len];
            for _ in 0..4 {
                let i = instants(rng, duree, 0.17, 0.25);
                let p = impulsions(rng, len, &i, 0.05, 0.15);
                v.iter_mut().zip(p).for_each(|(a, b)| *a += b);
            }
            boucler(&v, 0.3)
        }
        // Incendie : grondement et crépitements.
        "incendie" => {
            let gronde = passe_bas(&bruit(rng, len), 0.015);
            let pops = {
                let i = instants(rng, duree, 0.06, 0.9);
                impulsions(rng, len, &i, 0.008, 0.7)
            };
            let v: Vec<f64> = (0..len).map(|i| 4.0 * gronde[i] + 0.7 * pops[i]).collect();
            boucler(&v, 0.5)
        }
        // Lance-flammes : jet sous pression, rugissant.
        "lance-flammes" => {
            let b = bruit(rng, len);
            let jet = passe_bas(&b, 0.08);
            (0..len)
                .map(|i| {
                    let s = t(i);
                    let env = (s / 0.15).min(1.0) * ((duree - s) / 0.3).clamp(0.0, 1.0);
                    env * (2.0 * jet[i] * (1.0 + 0.25 * (TAU * 9.0 * s).sin()) + 0.2 * b[i])
                })
                .collect()
        }
        // Lance à incendie : l'eau chuinte sous pression, l'ajutage gronde, le jet éclabousse.
        "jet-d-eau" => {
            let b = bruit(rng, len);
            let (chuinte, gronde) = (passe_haut(&passe_bas(&b, 0.45), 0.06), passe_bas(&b, 0.03));
            let eclabousse = {
                let i = instants(rng, duree, 0.03, 0.9);
                impulsions(rng, len, &i, 0.006, 0.5)
            };
            let tremble = |i: usize| 1.0 + 0.12 * (TAU * 7.0 * t(i)).sin();
            let v: Vec<f64> =
                (0..len).map(|i| tremble(i) * (0.9 * chuinte[i] + 1.2 * gronde[i]) + 0.35 * eclabousse[i]).collect();
            boucler(&v, 0.5)
        }
        // Largage d'eau : la masse qui tombe, ses embruns, et ce qui frappe les arbres.
        "largage" => {
            let b = bruit(rng, len);
            let (masse, embruns) = (passe_bas(&passe_bas(&b, 0.05), 0.12), passe_haut(&passe_bas(&b, 0.3), 0.08));
            let frappe = {
                let i = instants(rng, duree, 0.02, 0.9);
                impulsions(rng, len, &i, 0.012, 0.3)
            };
            let v: Vec<f64> = (0..len).map(|i| 3.0 * masse[i] + 1.2 * embruns[i] + 0.5 * frappe[i]).collect();
            boucler(&v, 0.5)
        }
        // Pluie : gouttes serrées sur un souffle clair.
        "pluie" => {
            let fond = passe_haut(&bruit(rng, len), 0.3);
            let gouttes = {
                let i = instants(rng, duree, 0.012, 0.9);
                impulsions(rng, len, &i, 0.003, 0.9)
            };
            let v: Vec<f64> = (0..len).map(|i| 0.3 * fond[i] + gouttes[i]).collect();
            boucler(&v, 0.5)
        }
        // Ville vide : vent sourd qui va et vient, craquements lointains.
        "ville" => {
            let vent = passe_bas(&passe_bas(&bruit(rng, len), 0.01), 0.03);
            let craque = {
                let i = instants(rng, duree, 2.3, 0.6);
                impulsions(rng, len, &i, 0.08, 0.1)
            };
            let v: Vec<f64> =
                (0..len).map(|i| 8.0 * vent[i] * (1.2 + (TAU * t(i) / duree).sin()) + 0.3 * craque[i]).collect();
            boucler(&v, 1.0)
        }
        // Oiseaux : gazouillis brefs, montants ou descendants.
        "oiseaux" => {
            let mut v = vec![0.0; len];
            for t0 in instants(rng, duree, 0.45, 0.8) {
                let f0 = rng.uniform(2200.0, 4800.0);
                let pente = rng.uniform(-6000.0, 6000.0);
                let d = rng.uniform(0.04, 0.12);
                let gazouillis = balayage(n(d), |s| f0 + pente * s);
                let w: Vec<f64> = gazouillis
                    .iter()
                    .enumerate()
                    .map(|(k, x)| x * (TAU * 0.5 * k as f64 / n(d) as f64).sin())
                    .collect();
                meler(&mut v, &w, n(t0), 0.4);
            }
            v.truncate(len);
            boucler(&v, 0.3)
        }
        _ => return None,
    })
}

/// Interface : radio, clic, ordre, alerte, vote.
fn interface(modele: &str, duree: f64, rng: &mut Mt) -> Option<Vec<f64>> {
    let len = n(duree);
    let t = |i: usize| i as f64 / f64::from(R);
    Some(match modele {
        // Radio : bip, souffle en bande étroite, bip.
        "radio" => {
            let b = passe_bas(&passe_haut(&bruit(rng, len), 0.06), 0.35);
            let mut v: Vec<f64> = b.iter().map(|x| 0.5 * x).collect();
            meler(&mut v, &bips(&[(1250.0, 0.08)], 0.0), 0, 0.5);
            meler(&mut v, &bips(&[(1250.0, 0.08)], 0.0), len.saturating_sub(n(0.1)), 0.5);
            v.truncate(len);
            v
        }
        "clic" => (0..len).map(|i| (-t(i) * 300.0).exp() * (TAU * 2000.0 * t(i)).sin()).collect(),
        "ordre" => bips(&[(660.0, 0.11), (880.0, 0.13)], 0.03),
        "alerte" => bips(&[(880.0, 0.18), (880.0, 0.18), (880.0, 0.18)], 0.12),
        "vote" => bips(&[(523.25, 0.25), (659.25, 0.25), (783.99, 0.45)], 0.05),
        _ => return None,
    })
}

/// Musique du menu : nappe lente sur quatre accords (la mineur, fa, do, sol).
fn musique(duree: f64) -> Vec<f64> {
    let accords: [[f64; 3]; 4] =
        [[110.0, 130.81, 164.81], [87.31, 110.0, 130.81], [130.81, 164.81, 196.0], [98.0, 123.47, 146.83]];
    let par = duree / 4.0;
    (0..n(duree))
        .map(|i| {
            let s = i as f64 / f64::from(R);
            let k = ((s / par) as usize).min(3);
            let u = s - k as f64 * par;
            let env = (u / 1.5).min(1.0) * ((par - u) / 1.5).clamp(0.0, 1.0);
            let accord: f64 = accords[k]
                .iter()
                .map(|f| (TAU * f * s).sin() + 0.3 * (TAU * 2.0 * f * s).sin() + 0.1 * (TAU * 3.0 * f * s).sin())
                .sum();
            env * accord * (1.0 + 0.1 * (TAU * 0.25 * s).sin())
        })
        .collect()
}

/// Le son d'une recette, avant normalisation.
fn faire(r: &RecetteSon, rng: &mut Mt) -> Vec<f64> {
    // De loin, l'air garde d'autant moins d'aigus que le coup est petit ; le relief roule d'autant plus qu'il est gros.
    match r.genre.as_str() {
        "coup" if r.lointain => {
            let v = detonations::coup(r.calibre, r.etouffe, r.duree, rng);
            detonations::de_loin(&v, 900.0, 1.1 + 0.012 * r.calibre, rng)
        }
        "coup" => detonations::coup(r.calibre, r.etouffe, r.duree, rng),
        "rafale" if r.lointain => {
            let v = detonations::rafale(r.calibre, r.coups as usize, r.cadence, rng);
            detonations::de_loin(&v, 950.0, 1.0, rng)
        }
        "rafale" => detonations::rafale(r.calibre, r.coups as usize, r.cadence, rng),
        "explosion" if r.lointain => {
            let v = detonations::explosion(r.charge, r.duree, rng);
            detonations::de_loin(&v, 420.0, 1.4 + 0.9 * r.charge.powf(0.2), rng)
        }
        "explosion" => detonations::explosion(r.charge, r.duree, rng),
        "moteur" => {
            let m = Diesel { regime: r.regime, cylindres: 6, roulement: r.roulement, hydraulique: r.hydraulique };
            diesel(&m, r.duree, rng)
        }
        "foule" => voix::foule(r.duree, rng),
        _ => synthese(r.modele.as_deref().unwrap_or_default(), r.duree, r.vitesse, rng),
    }
}

/// Écrit les sons de l'inventaire qui ont une recette dans `sortie` ; rend leurs noms.
pub fn produire(sortie: &Path, inv: &Inventaire) -> Result<Vec<String>, String> {
    fs::create_dir_all(sortie).map_err(|e| format!("{}: {e}", sortie.display()))?;
    let mut produits = Vec::new();
    for son in &inv.sons {
        let Some(r) = &son.recette else { continue };
        let mut rng = Mt::python(graine(&son.id));
        let v = faire(r, &mut rng);
        if v.is_empty() {
            return Err(format!("son {} : vide", son.id));
        }
        // Plus doux de loin, plus discret étouffé ; l'interface reste discrète.
        let niveau = if r.etouffe {
            0.45
        } else if r.lointain {
            0.6
        } else if son.id.starts_with("interface-") {
            0.5
        } else {
            0.85
        };
        let nom = format!("{}.wav", son.id);
        fs::write(sortie.join(&nom), encoder(&v, niveau)).map_err(|e| format!("{nom}: {e}"))?;
        produits.push(nom);
    }
    Ok(produits)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::inventaire::MODELES_SONS;

    #[test]
    fn graines_distinctes() {
        assert_ne!(graine("tir-hk416f"), graine("tir-hk417"));
    }

    #[test]
    fn synthese_de_chaque_modele() {
        for m in MODELES_SONS.iter().chain(["vote", "musique"].iter()) {
            let mut rng = Mt::python(1);
            let v = synthese(m, 2.0, 1.0, &mut rng);
            assert!(!v.is_empty(), "{m}");
            assert!(v.iter().all(|x| x.is_finite()), "{m}");
            assert!(v.iter().any(|x| x.abs() > 1e-3), "{m} : silence");
        }
    }

    /// De loin, un coup est plus long et plus sourd.
    #[test]
    fn lointain_plus_long_et_plus_sourd() {
        let [pres, loin] = [false, true].map(|lointain| {
            let texte = format!("genre = \"coup\"\ncalibre = 5.56\nduree = 0.5\nlointain = {lointain}");
            let recette: RecetteSon = toml::from_str(&texte).unwrap_or_else(|e| panic!("{e}"));
            faire(&recette, &mut Mt::python(3))
        });
        assert!(loin.len() > pres.len());
        let aigus = |v: &[f64]| {
            let e = |v: &[f64]| v.iter().map(|x| x * x).sum::<f64>();
            // Deux fois : une seule laisse passer trop de grave pour comparer.
            e(&passe_haut(&passe_haut(v, 0.3), 0.3)) / e(v)
        };
        assert!(aigus(&loin) < 0.1 * aigus(&pres));
    }

    #[test]
    fn boucle_sans_saut() {
        let v: Vec<f64> = (0..n(2.0)).map(|i| (i as f64 * 0.01).sin()).collect();
        let b = boucler(&v, 0.5);
        assert_eq!(b.len(), v.len() - n(0.5));
    }
}

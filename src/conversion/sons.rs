//! Sons du jeu, calculés : mono 16 bits, 44,1 kHz. Aucun enregistrement n'entre ici.
//!
//! Sous les noms que le client connaît : tirs et explosions génériques ([`detonations`]), voix de zombies ([`voix`]),
//! moteur ([`moteur`]), radio ([`radio`]), mer ([`mer`]), réacteur et rotor. Les sons d'une arme, d'une munition ou d'un
//! lieu sont dans l'inventaire ([`super::provisoires::sons`]), faits des mêmes outils.
//!
//! Déterministes : le hasard vient d'une graine fixe, l'essai de conversion compare les empreintes.

use std::fs;
use std::path::Path;

use super::{mt::Mt, wav};

pub(crate) mod detonations;
mod mer;
pub(crate) mod moteur;
pub(crate) mod outils;
mod radio;
pub(crate) mod voix;

pub const R: u32 = 44_100;

/// Mono, en flottants dans [-1, 1], rééchantillonné à 44,1 kHz (plus proche voisin).
pub(crate) fn lire(chemin: &Path) -> Result<Vec<f64>, String> {
    let w = wav::lire(chemin)?;
    let (v, e): (Vec<i64>, f64) = if w.largeur == 2 {
        (w.donnees.as_chunks::<2>().0.iter().map(|o| i64::from(i16::from_le_bytes(*o))).collect(), 32768.0)
    } else {
        let v = w
            .donnees
            .as_chunks::<3>()
            .0
            .iter()
            .map(|o| i64::from(i32::from_le_bytes([0, o[0], o[1], o[2]]) >> 8))
            .collect();
        (v, f64::from(1u32 << 23))
    };
    let c = w.canaux;
    let mut m = Vec::with_capacity(v.len() / c);
    let mut i = 0;
    while i + c <= v.len() {
        let s: i64 = v[i..i + c].iter().sum();
        m.push(s as f64 / c as f64 / e);
        i += c;
    }
    if m.is_empty() {
        return Err(format!("{} : aucun échantillon", chemin.display()));
    }
    let r = f64::from(w.frequence);
    let n2 = (m.len() as f64 * f64::from(R) / r) as usize;
    Ok((0..n2).map(|i| m[(m.len() - 1).min((i as f64 * r / f64::from(R)) as usize)]).collect())
}

pub(crate) fn crete(v: &[f64]) -> f64 {
    v.iter().fold(0.0f64, |p, x| if x.abs() > p { x.abs() } else { p })
}

pub(crate) fn encoder(v: &[f64], niveau: f64) -> Vec<u8> {
    let p = crete(v);
    let p = if p == 0.0 { 1.0 } else { p };
    let e: Vec<i16> = v.iter().map(|x| (x / p * niveau * 32767.0) as i16).collect();
    wav::encoder(&e, R)
}

/// Le son d'un mod, au format du jeu (mono, 16 bits, 44,1 kHz), à son niveau ; tel quel s'il l'est déjà.
pub fn d_un_mod(chemin: &Path) -> Result<Vec<u8>, String> {
    let w = wav::lire(chemin)?;
    if (w.canaux, w.largeur, w.frequence) == (1, 2, R) {
        return fs::read(chemin).map_err(|e| format!("{}: {e}", chemin.display()));
    }
    let v = lire(chemin)?;
    Ok(encoder(&v, crete(&v).min(1.0)))
}

fn reacteur() -> Vec<f64> {
    let mut rng = Mt::python(1);
    let (mut a, mut b) = (0.0f64, 0.0f64);
    let mut v = Vec::with_capacity(4 * R as usize);
    for i in 0..4 * R as usize {
        let x = rng.uniform(-1.0, 1.0);
        a += 0.09 * (x - a);
        b += 0.02 * (a - b);
        v.push(a * 0.6 + b * 2.0 + 0.03 * (i as f64 * 0.31).sin());
    }
    // Bouclé par fondu.
    let f = R as usize / 2;
    let n = v.len();
    let mut o: Vec<f64> =
        (0..f).map(|i| v[i] * i as f64 / f as f64 + v[n - f + i] * (1.0 - i as f64 / f as f64)).collect();
    o.extend_from_slice(&v[f..n - f]);
    o
}

/// Fréquence de passage des pales d'un rotor principal (Hz) : quatre pales à
/// environ 4,4 tours par seconde (NH90, Tigre). 44 100 / 17,5 = 2 520
/// échantillons, une période entière.
const PALES: f64 = 17.5;

/// Rotor d'hélicoptère, en boucle de 4 s : le claquement de chaque pale (un
/// souffle grave, filtré, qui retombe vite après le passage), le bourdonnement
/// du rotor de queue et le sifflement des turbines ; même bouclage que le réacteur.
fn rotor() -> Vec<f64> {
    let mut rng = Mt::python(2);
    let (mut a, mut b) = (0.0f64, 0.0f64);
    let periode = f64::from(R) / PALES;
    let mut v = Vec::with_capacity(4 * R as usize);
    for i in 0..4 * R as usize {
        let t = i as f64 / f64::from(R);
        let x = rng.uniform(-1.0, 1.0);
        // Souffle : bruit passé deux fois en passe-bas.
        a += 0.12 * (x - a);
        b += 0.05 * (a - b);
        // Claquement : attaque franche, retombée exponentielle sur la période.
        let phase = (i as f64 % periode) / periode;
        let pale = (-phase * 7.0).exp();
        let claque = pale * (b * 3.0 + 0.5 * (std::f64::consts::TAU * 55.0 * t).sin());
        // Rotor de queue (environ 95 Hz de passage de pales), turbines (deux sifflements).
        let queue = 0.08 * (std::f64::consts::TAU * 95.0 * t).sin().powi(3);
        let turbine =
            0.015 * (std::f64::consts::TAU * 1130.0 * t).sin() + 0.01 * (std::f64::consts::TAU * 1710.0 * t).sin();
        v.push(claque + queue + turbine + 0.25 * a);
    }
    let f = R as usize / 2;
    let n = v.len();
    let mut o: Vec<f64> =
        (0..f).map(|i| v[i] * i as f64 / f as f64 + v[n - f + i] * (1.0 - i as f64 / f as f64)).collect();
    o.extend_from_slice(&v[f..n - f]);
    o
}

/// Graine d'un son : FNV-1a de son nom.
pub(crate) fn graine(nom: &str) -> u32 {
    nom.bytes().fold(0x811c_9dc5u32, |h, o| (h ^ u32::from(o)).wrapping_mul(0x0100_0193))
}

/// Durées des boucles de la mer (s) : plusieurs vagues, sans qu'on en reconnaisse le motif.
const RESSAC: f64 = 44.0;
const HOULE: f64 = 34.0;

/// Le son `nom`, avant normalisation, et son niveau de crête ; `None` : inconnu.
fn faire(nom: &str) -> Option<(Vec<f64>, f64)> {
    let mut rng = Mt::python(graine(nom));
    let rng = &mut rng;
    let rang = |prefixe: &str| nom.strip_prefix(prefixe).and_then(|k| k.parse::<usize>().ok());
    if let Some(k) = rang("zombie_") {
        // Même niveau moyen d'une voix à l'autre : un râle continu ne couvre pas un cri.
        let v = voix::zombie(k, rng);
        let niveau = (0.16 * crete(&v) / outils::efficace(&v)).min(0.8);
        return Some((v, niveau));
    }
    if let Some(k) = rang("radio-ordre-") {
        return Some((radio::ordre(k, rng), 0.5));
    }
    if let Some(k) = rang("radio-recu-") {
        return Some((radio::recu(k, rng), 0.5));
    }
    Some(match nom {
        "fusil_0" => (detonations::coup(5.56, false, 0.60, rng), 0.9),
        "fusil_1" => (detonations::coup(6.2, false, 0.62, rng), 0.9),
        "fusil_2" => (detonations::coup(7.62, false, 0.66, rng), 0.9),
        "mitrailleuse_0" => (detonations::coup(5.56, false, 0.34, rng), 0.9),
        "mitrailleuse_1" => (detonations::coup(7.62, false, 0.36, rng), 0.9),
        "canon25" => (detonations::coup(25.0, false, 0.95, rng), 0.9),
        "canon120" => (detonations::coup(120.0, false, 2.4, rng), 0.9),
        "explosion_0" => (detonations::explosion(2.0, 1.9, rng), 0.9),
        "explosion_1" => (detonations::explosion(60.0, 4.0, rng), 0.9),
        "moteur" => (
            moteur::diesel(
                &moteur::Diesel { regime: 1650.0, cylindres: 6, roulement: 0.30, hydraulique: 0.0 },
                3.0,
                rng,
            ),
            0.7,
        ),
        "reacteur" => (reacteur(), 0.7),
        "rotor" => (rotor(), 0.7),
        "vagues" => (mer::ressac(RESSAC, rng), 0.7),
        "houle" => (mer::houle(HOULE, rng), 0.7),
        _ => return None,
    })
}

/// Noms des sons faits ici, sans leur extension.
pub fn noms() -> Vec<String> {
    let suite = |nom: &str, n: usize| (0..n).map(|k| format!("{nom}{k}")).collect::<Vec<_>>();
    let mut noms = [
        suite("fusil_", 3),
        suite("mitrailleuse_", 2),
        suite("explosion_", 2),
        suite("zombie_", 10),
        suite("radio-ordre-", 4),
        suite("radio-recu-", 4),
    ]
    .concat();
    noms.extend(["canon25", "canon120", "moteur", "reacteur", "rotor", "vagues", "houle"].map(str::to_owned));
    noms
}

/// Produit `sortie/*.wav` ; rend leurs noms.
pub fn convertir(sortie: &Path) -> Result<Vec<String>, String> {
    fs::create_dir_all(sortie).map_err(|e| format!("{}: {e}", sortie.display()))?;
    let mut produits = Vec::new();
    for nom in noms() {
        let (v, niveau) = faire(&nom).ok_or_else(|| format!("son {nom} : inconnu"))?;
        let c = sortie.join(format!("{nom}.wav"));
        fs::write(&c, encoder(&v, niveau)).map_err(|e| format!("{}: {e}", c.display()))?;
        produits.push(format!("{nom}.wav"));
    }
    Ok(produits)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rotor_boucle_et_claque() {
        let v = rotor();
        assert_eq!(v.len(), 4 * R as usize - R as usize / 2);
        // Plus fort juste après le passage d'une pale qu'avant le suivant (périodes entières).
        let p = (f64::from(R) / PALES) as usize;
        let energie = |de: usize, a: usize| -> f64 {
            (0..40).map(|k| v[20 * p + k * p + de..20 * p + k * p + a].iter().map(|x| x * x).sum::<f64>()).sum()
        };
        assert!(energie(0, p / 5) > 3.0 * energie(4 * p / 5, p), "pas de claquement");
    }

    #[test]
    fn reacteur_boucle() {
        let v = reacteur();
        assert_eq!(v.len(), 4 * R as usize - R as usize / 2);
    }

    /// Chaque son se fait, reste dans les bornes du client, et ne dépasse pas une taille raisonnable.
    #[test]
    fn chaque_son_se_fait() {
        for nom in noms() {
            let (v, niveau) = faire(&nom).unwrap_or_else(|| panic!("{nom} : inconnu"));
            assert!(v.iter().all(|x| x.is_finite()), "{nom}");
            assert!(outils::efficace(&v) > 0.02 * crete(&v), "{nom} : presque muet");
            assert!(encoder(&v, niveau).len() < 4 << 20, "{nom} : trop lourd");
        }
        assert!(faire("inconnu").is_none());
    }

    #[test]
    fn memes_octets_a_chaque_fois() {
        for nom in ["fusil_0", "zombie_3", "radio-recu-1"] {
            let octets = || faire(nom).map(|(v, niveau)| encoder(&v, niveau));
            assert_eq!(octets(), octets(), "{nom}");
        }
    }

    /// Une boucle s'enchaîne sur elle-même : au raccord, pas de saut plus grand qu'ailleurs.
    #[test]
    fn boucles_sans_raccord() {
        for nom in ["moteur", "houle", "vagues"] {
            let (v, _) = faire(nom).unwrap_or_else(|| panic!("{nom} : inconnu"));
            let saut = v.windows(2).map(|p| (p[1] - p[0]).abs()).fold(0.0, f64::max);
            assert!((v[0] - v[v.len() - 1]).abs() <= saut, "{nom}");
        }
    }

    /// Plus le calibre est gros, plus le coup est grave et long.
    #[test]
    fn un_gros_calibre_gronde() {
        let grave = |calibre: f64| {
            let v = detonations::coup(calibre, false, 1.0, &mut Mt::python(1));
            let bas = outils::filtrer(&v, &[outils::Filtre::passe_bas(200.0, outils::PLAT)]);
            outils::efficace(&bas) / outils::efficace(&v)
        };
        assert!(grave(5.56) < grave(25.0) && grave(25.0) < grave(120.0));
    }
}

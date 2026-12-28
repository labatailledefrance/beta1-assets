//! Matières des murs, des toits, des sols et des chaussées (`surfaces.p24s`, E-01), sans source : chacune est une fonction
//! ([`murs`], [`fabrique`], [`sols`]) qui dit la hauteur, la couleur et la rugosité d'un point. Couleur, relief, rugosité et
//! creux viennent de la même hauteur. Le vitrail et les couches ajourées ([`mod@ajourees`]) sont dessinés. Un mod peut
//! remplacer la couleur d'une matière par sa photo ([`photo`]).
//!
//! Format (petit-boutien) : `"P24S"`, u32 côté, u32 couches opaques, u32 couches ajourées, puis quatre tableaux, couche par
//! couche, chacune du plus grand niveau au plus petit (512 à 1 px), en blocs que lit le GPU : couleurs (BC1, sRGB), reliefs
//! (BC5 : x et y de la normale, +y vers le haut de l'image), surfaces (BC5 : rugosité, creux), ajourées (BC3, sRGB,
//! opacité). Une couleur vaut 0,4 × (texel ÷ moyenne de la couche) : la teinte vient du jeu.

pub mod ajourees;
mod bruit;
mod carte;
mod fabrique;
mod murs;
mod niveaux;
mod photo;
mod sols;

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicUsize, Ordering};

use texpresso::Format;

use super::dessin::{self, COTE, srgb};
use ajourees::{AJOUREES, ajourees};
use carte::{Carte, Matiere};
use niveaux::{niveaux, octet};

/// Photo (JPEG) que des mods donnent à une matière, par son nom.
pub type Photos = BTreeMap<String, PathBuf>;

/// Rang du vitrail, dessiné par [`dessin::vitrail`], dans l'ordre des couches qu'attend le client (module `matieres`).
const VITRAIL: usize = murs::MURS.len() + fabrique::FABRIQUEES.len();
/// Couches opaques.
pub const OPAQUES: usize = VITRAIL + 1 + sols::SOLS.len();

/// Les matières calculées, dans l'ordre des couches, le vitrail à part.
fn calculees() -> impl Iterator<Item = &'static Matiere> {
    murs::MURS.iter().chain(&fabrique::FABRIQUEES).chain(&sols::SOLS)
}

/// Noms des matières calculées.
pub fn noms() -> Vec<&'static str> {
    calculees().map(|m| m.nom).collect()
}

/// Longueur d'une normale moyenne : 1 pour un plan, moins quand le relief qu'elle résume est en désordre.
fn longueur(v: &[f32; 5]) -> f32 {
    (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt().clamp(1e-6, 1.0)
}

/// Couleurs, reliefs et surfaces d'une couche, tous niveaux.
fn couche(k: &Carte) -> [Vec<u8>; 3] {
    let couleurs = niveaux(k.c.clone(), Format::Bc1, |c| {
        let [r, v, b] = c.map(|x| octet(srgb(0.4 * x)));
        [r, v, b, 255]
    });
    let unis: Vec<[f32; 5]> = (0..k.n.len()).map(|i| [k.n[i][0], k.n[i][1], k.n[i][2], k.r[i], k.o[i]]).collect();
    let reliefs = niveaux(unis.clone(), Format::Bc5, |v| {
        let l = longueur(v);
        [octet(v[0] / l * 0.5 + 0.5), octet(v[1] / l * 0.5 + 0.5), 0, 255]
    });
    // De loin, les normales se moyennent et leur désordre se perd : il passe dans la rugosité, sinon tout se met à luire.
    let surfaces = niveaux(unis, Format::Bc5, |v| {
        let l = longueur(v);
        let r2 = (v[3].powi(4) + 0.5 * (1.0 - l) / l).min(1.0);
        [octet(r2.powf(0.25)), octet(v[4]), 0, 255]
    });
    [couleurs, reliefs, surfaces]
}

/// Le vitrail : lisse, sans creux.
fn vitrail() -> Carte {
    let c: Vec<[f32; 3]> = dessin::vitrail().iter().map(|t| [t[0], t[1], t[2]].map(|x| x / 0.4)).collect();
    let n = c.len();
    Carte { c, n: vec![[0.0, 0.0, 1.0]; n], r: vec![0.25; n], o: vec![1.0; n] }
}

/// Les couches opaques, dans l'ordre, une par tâche.
fn opaques(photos: &Photos) -> Result<Vec<[Vec<u8>; 3]>, String> {
    let matieres: Vec<&Matiere> = calculees().collect();
    let suivante = AtomicUsize::new(0);
    let travailler = || {
        let mut faites = Vec::new();
        while let Some(m) = matieres.get(suivante.fetch_add(1, Ordering::Relaxed)) {
            let points = photos.get(m.nom).map_or_else(|| Ok(carte::points(m)), |p| photo::points(m, p))?;
            faites.push((m.nom, couche(&carte::composer(&points, m.cote))));
        }
        Ok::<_, String>(faites)
    };
    let taches = std::thread::available_parallelism().map_or(1, usize::from).min(matieres.len());
    let mut faites = std::thread::scope(|s| {
        let fils: Vec<_> = (0..taches).map(|_| s.spawn(travailler)).collect();
        fils.into_iter()
            .map(|f| f.join().map_err(|_| "surfaces : calcul interrompu".to_owned())?)
            .collect::<Result<Vec<_>, _>>()
    })?
    .concat();
    let rang = |nom: &str| matieres.iter().position(|m| m.nom == nom);
    faites.sort_by_key(|(nom, _)| rang(nom));
    let mut couches: Vec<[Vec<u8>; 3]> = faites.into_iter().map(|(_, c)| c).collect();
    couches.insert(VITRAIL, couche(&vitrail()));
    Ok(couches)
}

/// Produit `surfaces.p24s` (contenu du fichier) ; `racine` : les polices des inscriptions.
pub fn convertir(racine: &Path, photos: &Photos) -> Result<Vec<u8>, String> {
    let opaques = opaques(photos)?;
    let mut o = b"P24S".to_vec();
    for n in [COTE, opaques.len(), AJOUREES] {
        o.extend((n as u32).to_le_bytes());
    }
    for tableau in 0..3 {
        opaques.iter().for_each(|c| o.extend(&c[tableau]));
    }
    for c in &ajourees(racine)? {
        o.extend(ajourees::niveaux(c));
    }
    Ok(o)
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Écart moyen de hauteur d'un intervalle au suivant : le plus grand des deux bords, puis le plus grand ailleurs. Les
    /// intervalles se touchent : un joint de planches ou de pierres se compare à d'autres joints.
    fn couture(m: &Matiere) -> (f32, f32) {
        const N: usize = 128;
        let ecart = |k: usize, point: &dyn Fn(f32, f32) -> f32| {
            let (a, b) = (k as f32 / N as f32, ((k + N - 1) % N) as f32 / N as f32);
            let v = (0..64).map(|t| (t as f32 + 0.5) / 64.0);
            v.map(|t| (point(a, t) - point(b, t)).abs()).sum::<f32>() / 64.0
        };
        let (long, travers) = (|a: f32, t: f32| (m.f)(a, t).h, |a: f32, t: f32| (m.f)(t, a).h);
        let pire = |k: usize| ecart(k, &long).max(ecart(k, &travers));
        (pire(0), (1..N).map(pire).fold(0.0, f32::max))
    }

    #[test]
    fn chaque_matiere_se_repete_sans_couture() {
        for m in calculees() {
            let (bord, ailleurs) = couture(m);
            assert!(bord <= 1.5 * ailleurs + 1e-5, "{} : {bord} au bord, {ailleurs} ailleurs", m.nom);
        }
        let pente = |x: f32, _: f32| carte::Point { h: 0.02 * x, c: [1.0; 3], r: 0.5 };
        let (bord, ailleurs) = couture(&Matiere { nom: "pente", cote: 1.0, f: pente });
        assert!(bord > 10.0 * ailleurs, "une matière qui ne se répète pas se voit : {bord}, {ailleurs}");
    }

    #[test]
    fn hauteurs_et_rugosites_plausibles() {
        for m in calculees() {
            for k in 0..400 {
                let p = (m.f)((k as f32 * 0.618_034).fract(), (k as f32 * 0.754_878).fract());
                assert!(p.h.abs() < 0.25 && (0.0..=1.2).contains(&p.r), "{} : {} {}", m.nom, p.h, p.r);
                assert!(p.c.iter().all(|c| c.is_finite() && *c < 4.0), "{} : {:?}", m.nom, p.c);
            }
        }
    }

    #[test]
    fn une_couche_a_tous_ses_niveaux() {
        let plat = |_: f32, y: f32| carte::Point { h: 0.0, c: [2.0, 1.0, 0.5 + y], r: 0.5 };
        let k = carte::composer(&carte::points(&Matiere { nom: "plate", cote: 1.0, f: plat }), 1.0);
        let moyenne = k.c.iter().map(|c| c[2]).sum::<f32>() / k.c.len() as f32;
        assert!((moyenne - 1.0).abs() < 1e-3 && k.n.iter().all(|n| n[2] > 0.999) && k.o.iter().all(|o| *o > 0.999));
        let blocs: usize = (0..=COTE.trailing_zeros()).map(|z| (COTE >> z).div_ceil(4).pow(2)).sum();
        assert_eq!(couche(&k).map(|t| t.len()), [8 * blocs, 16 * blocs, 16 * blocs]);
    }

    /// L'ordre des couches est celui du client : rien ne s'y insère, tout s'ajoute à la fin.
    #[test]
    fn couches_a_leur_rang() {
        let noms = noms();
        assert_eq!((noms.len() + 1, OPAQUES), (40, 40));
        assert_eq!([noms[0], noms[21], noms[22], noms[28]], ["granite", "parpaing", "zinc", "verre"]);
        assert_eq!([noms[29], noms[38]], ["herbe", "dalle"], "un rang plus loin dans le fichier, après le vitrail");
    }
}

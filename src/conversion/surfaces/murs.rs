//! Matières des murs et des toits : chacune dit la hauteur, la couleur et la rugosité d'un point. L'œil juge un mur entre
//! 1 et 5 cm par pixel : ce qui compte est ce qui fait 2 à 50 cm (pierre à pierre, coulures, éclats), le grain vient après.
use std::f32::consts::PI;

use super::bruit::{
    Piece, bruit, cassure, cellules, cloche, doux, fbm, fbm2, fentes, hache, mel, mel3, pierres, rangs, tour,
};
use super::carte::{Matiere, Point};

/// Dans l'ordre des couches (`batiments::matiere::Mat` du client).
pub const MURS: [Matiere; 22] = [
    Matiere { nom: "granite", cote: 2.4, f: granite },
    Matiere { nom: "taille", cote: 2.4, f: taille },
    Matiere { nom: "meuliere", cote: 2.4, f: meuliere },
    Matiere { nom: "moellon", cote: 2.4, f: moellon },
    Matiere { nom: "brique", cote: 1.4, f: brique },
    Matiere { nom: "enduit", cote: 3.6, f: enduit },
    Matiere { nom: "enduit-use", cote: 3.6, f: enduit_use },
    Matiere { nom: "beton", cote: 2.4, f: beton },
    Matiere { nom: "beton-lisse", cote: 2.7, f: beton_lisse },
    Matiere { nom: "bardage", cote: 1.6, f: bardage },
    Matiere { nom: "planches", cote: 1.8, f: planches },
    Matiere { nom: "planches-peintes", cote: 1.8, f: planches_peintes },
    Matiere { nom: "canal", cote: 2.5, f: canal },
    Matiere { nom: "plate", cote: 2.6, f: plate },
    Matiere { nom: "mecanique", cote: 3.5, f: mecanique },
    Matiere { nom: "ardoise", cote: 3.0, f: ardoise },
    Matiere { nom: "tole", cote: 1.14, f: tole },
    Matiere { nom: "tole-rouille", cote: 1.8, f: tole_rouille },
    Matiere { nom: "bac", cote: 2.0, f: bac },
    Matiere { nom: "gravier", cote: 2.0, f: gravier },
    Matiere { nom: "pave", cote: 2.5, f: pave },
    Matiere { nom: "parpaing", cote: 2.0, f: parpaing },
];

/// Grain d'un pixel : tirage d'un carré d'un 512e de côté.
fn grain(x: f32, y: f32, g: u32) -> f32 {
    hache((x * 512.0) as i32, (y * 512.0) as i32, g)
}

/// Un point décalé d'une façon propre à la pièce : deux pierres n'ont pas la même cassure.
fn propre(p: &Piece, x: f32, y: f32) -> (f32, f32) {
    (tour(x + p.t(9)), tour(y + p.t(8)))
}

/// Coulures verticales, de 0 à 1.
fn coulures(x: f32, y: f32, g: u32) -> f32 {
    let fin = 0.6 * bruit(x, y, 40, 3, g) + 0.4 * bruit(x, y, 90, 5, g + 1);
    doux(0.05, 0.70, fin) * doux(-0.35, 0.45, fbm(x, y, 4, 3, g + 2))
}

/// Une maçonnerie de pierres cassées : `n` × `m` pierres, joints à fleur.
struct Maconnerie {
    n: i32,
    m: i32,
    jeu: f32,
    /// Hauteur (m) des éclats, du bombé des bords.
    eclat: f32,
    bombe: f32,
    /// Demi-largeur du joint (part du rang).
    joint: f32,
    mortier: [f32; 3],
    g: u32,
}

impl Maconnerie {
    /// Part de pierre, hauteur, pièce.
    fn lire(&self, x: f32, y: f32) -> (f32, f32, Piece) {
        let g = self.g;
        let u = tour(x + 0.014 * fbm(x, y, 8, 5, g));
        let v = tour(y + 0.012 * fbm(x, y, 8, 5, g + 5));
        let p = pierres(u, v, self.n, self.m, self.jeu, g + 10);
        let joint = self.joint * (1.0 + 0.9 * fbm(x, y, 12, 3, g + 20));
        let pierre = doux(joint, joint + 0.045, p.d);
        let (a, b) = propre(&p, x, y);
        let face = self.eclat * cassure(a, b, g + 30) + 0.016 * (p.a * (p.t(1) - 0.5) + p.b * (p.t(2) - 0.5));
        let mortier = 0.001 + 0.004 * fbm(x, y, 20, 4, g + 40) + 0.0012 * bruit(x, y, 170, 170, g + 45);
        let haut = 0.004 + self.bombe * doux(joint, joint + 0.22, p.d) + face + 0.010 * (p.t(3) - 0.3);
        (pierre, mel(mortier, haut.max(mortier - 0.004), pierre), p)
    }

    fn mortier(&self, x: f32, y: f32) -> [f32; 3] {
        let f = 0.86 + 0.22 * fbm(x, y, 26, 4, self.g + 50) + 0.12 * (grain(x, y, self.g) - 0.5);
        self.mortier.map(|z| z * f)
    }
}

fn granite(x: f32, y: f32) -> Point {
    let m = Maconnerie {
        n: 8,
        m: 14,
        jeu: 0.70,
        eclat: 0.0046,
        bombe: 0.009,
        joint: 0.024,
        mortier: [1.05, 0.98, 0.84],
        g: 200,
    };
    let (pierre, h, p) = m.lire(x, y);
    let g1 = grain(x, y, 250);
    let mica = if g1 > 0.90 {
        -0.22
    } else if g1 < 0.12 {
        0.18
    } else {
        0.0
    };
    let ton = (0.62 + 0.52 * p.t(4)) * (1.0 + mica) * (1.0 + 0.18 * fbm(x, y, 26, 4, 255));
    let ocre = 0.16 * (p.t(6) * p.t(6) - 0.10) + 0.05 * fbm(x, y, 9, 3, 256);
    let c = [ton * (1.0 + ocre), ton, ton * (1.0 - 1.1 * ocre)];
    let lichen = 0.6 * doux(0.22, 0.44, fbm(x, y, 12, 6, 260));
    let c = mel3(c, [0.98, 1.02, 0.80].map(|z| z * (0.9 + 0.2 * g1)), lichen);
    Point { h, c: mel3(m.mortier(x, y), c, pierre), r: mel(0.95, 0.80, pierre) }
}

fn meuliere(x: f32, y: f32) -> Point {
    let m = Maconnerie {
        n: 9,
        m: 14,
        jeu: 0.85,
        eclat: 0.0040,
        bombe: 0.013,
        joint: 0.040,
        mortier: [0.95, 0.92, 0.86],
        g: 400,
    };
    let (pierre, h, p) = m.lire(x, y);
    // Une pierre mitée de trous.
    let (u, v) = (tour(x + 0.006 * fbm(x, y, 70, 2, 435)), tour(y + 0.006 * fbm(x, y, 70, 2, 437)));
    let ((a, _, i), (b, _, j)) = (cellules(u, v, 72, 440), cellules(u, v, 130, 445));
    let mite = |d: f32, id: i32, r: f32| (1.0 - doux(0.3 * r, r, d)) * doux(0.45, 0.8, hache(id, 1, 5));
    let trou = mite(a, i, 0.46).max(0.7 * mite(b, j, 0.5)) * pierre * doux(-0.35, 0.25, fbm(x, y, 9, 3, 447));
    let ton = (0.70 + 0.50 * p.t(4)) * (1.0 + 0.22 * fbm(x, y, 22, 5, 450)) * (1.0 - 0.45 * trou);
    let roux = p.t(5);
    let c = mel3([1.10, 0.96, 0.74], [1.22, 0.80, 0.48], roux * roux).map(|z| z * ton);
    Point { h: h - 0.007 * trou, c: mel3(m.mortier(x, y), c, pierre), r: 0.93 }
}

fn moellon(x: f32, y: f32) -> Point {
    let m = Maconnerie {
        n: 7,
        m: 16,
        jeu: 0.60,
        eclat: 0.0024,
        bombe: 0.009,
        joint: 0.050,
        mortier: [0.98, 0.93, 0.82],
        g: 500,
    };
    let (pierre, h, p) = m.lire(x, y);
    let ton = (0.84 + 0.30 * p.t(4)) * (1.0 + 0.15 * fbm(x, y, 20, 5, 550)) * (1.0 - 0.22 * coulures(x, y, 555));
    let gris = p.t(5) * p.t(5) * 0.6;
    let c = mel3([1.06, 1.0, 0.86], [0.86, 0.87, 0.84], gris).map(|z| z * ton);
    Point { h, c: mel3(m.mortier(x, y), c, pierre), r: 0.92 }
}

/// Pierre de taille : grands blocs, ciselure lisse au bord, face bouchardée, arêtes écornées.
fn taille(x: f32, y: f32) -> Point {
    let p = rangs(x, tour(y + 0.0008 * bruit(x, y, 8, 8, 600)), 4, 8, 0.5, 2.4);
    let ecorne = 0.018 * doux(0.32, 0.62, fbm(x, y, 22, 4, 610));
    let bord = p.d - ecorne;
    let pierre = doux(0.0025, 0.0055, bord);
    let (a, b) = propre(&p, x, y);
    let bouche = doux(0.020, 0.026, p.d);
    let face = 0.0016 * bouche * fbm(a, b, 90, 3, 620) + 0.0016 * fbm(a, b, 9, 4, 630) - 0.0010 * bouche;
    let trou = 0.004 * doux(0.55, 0.70, fbm(a, b, 40, 3, 640));
    let h = mel(-0.005, 0.004 * doux(0.0025, 0.010, bord) + face - trou + 0.003 * (p.t(1) - 0.5), pierre);
    let veine = bruit(tour(a + 0.05 * fbm(a, b, 5, 3, 650)), b, 3, 34, 651);
    let ton = (0.88 + 0.22 * p.t(4)) * (1.0 + 0.05 * veine + 0.10 * fbm(x, y, 7, 5, 660) - 0.30 * coulures(x, y, 670));
    let chaud = 0.06 * (p.t(5) - 0.5);
    let c = [ton * (1.03 + chaud), ton, ton * (0.93 - 1.5 * chaud)].map(|z| z * (1.0 - 25.0 * trou));
    Point { h, c: mel3([0.70, 0.66, 0.58], c, pierre), r: mel(0.95, 0.84, pierre) }
}

fn brique(x: f32, y: f32) -> Point {
    let u = tour(x + 0.0016 * fbm(x, y, 20, 3, 700));
    let v = tour(y + 0.0016 * fbm(x, y, 20, 3, 705));
    let p = rangs(u, v, 6, 18, 0.5, 1.4);
    let ecorne = 0.007 * doux(0.15, 0.55, fbm(x, y, 40, 3, 710));
    let brique = doux(0.0045, 0.0075, p.d - ecorne);
    let (a, b) = propre(&p, x, y);
    let peau = 0.0011 * fbm(a, b, 26, 5, 720) - 0.0024 * doux(0.45, 0.62, fbm(a, b, 34, 3, 730));
    let pose = 0.0035 * (p.t(1) - 0.5) + 0.002 * (p.a * (p.t(2) - 0.5) + p.b * (p.t(3) - 0.5));
    let joint = -0.0055 + 0.0014 * fbm(x, y, 60, 3, 740);
    let h = mel(joint, 0.001 + pose + peau, brique);
    // La cuisson : quelques briques presque noires, d'autres pâles.
    let cuit = p.t(4);
    let teinte = mel3([1.14, 1.10, 1.02], [0.76, 0.72, 0.74], cuit * cuit);
    let ton = 1.0 + 0.20 * fbm(a, b, 12, 5, 750) + 0.12 * (grain(x, y, 751) - 0.5);
    let blanc = 0.35 * doux(0.15, 0.6, fbm(x, y, 5, 5, 760));
    let c = mel3(teinte.map(|z| z * ton), [1.5, 2.1, 2.4], blanc * 0.45);
    let f = 0.9 + 0.25 * fbm(x, y, 40, 3, 770);
    Point { h, c: mel3([1.35 * f, 2.55 * f, 3.1 * f], c, brique), r: mel(0.95, 0.86, brique) }
}

/// Relief d'un enduit taloché : reprises, ondes de la règle, grain projeté ; et sa rugosité de surface.
fn taloche(x: f32, y: f32) -> f32 {
    let (u, v) = (tour(x + 0.08 * fbm(x, y, 3, 3, 800)), tour(y + 0.08 * fbm(x, y, 3, 3, 805)));
    let (d, b, id) = cellules(u, v, 9, 810);
    let arc = (d * 40.0 + 20.0 * hache(id, 1, 3) + 1.6 * fbm(x, y, 20, 2, 815)).sin();
    let reprise = 0.0020 * (1.0 - doux(0.0, 0.09, b - d));
    let onde = 0.0050 * bruit(u, v, 9, 11, 820) + 0.0036 * bruit(u, v, 23, 27, 821);
    let (gd, _, gi) = cellules(x, y, 230, 830);
    let projete = 0.0016 * (1.0 - (gd / 0.6) * (gd / 0.6)).max(0.0) * hache(gi, 2, 3);
    onde + reprise + 0.0003 * arc * hache(id, 4, 3) + projete + 0.0014 * fbm(x, y, 90, 3, 835)
}

fn enduit(x: f32, y: f32) -> Point {
    let t = taloche(x, y);
    let zone = doux(0.10, 0.45, fbm(x, y, 3, 3, 850));
    let fente = fentes(x, y, 8, 0.014, 840) * zone;
    let sale = 0.5 + 0.5 * fbm(x, y, 4, 6, 855);
    let coule = coulures(x, y, 860);
    // Raccord d'une reprise d'enduit : une plage un peu plus claire, au bord net.
    let raccord = doux(0.30, 0.32, fbm(x, y, 3, 3, 870));
    let ton = (1.06 + 5.0 * t - 0.22 * sale - 0.18 * coule + 0.05 * raccord)
        * (1.0 - 0.45 * fente)
        * (0.96 + 0.08 * grain(x, y, 871));
    let c = [ton, ton * (0.99 - 0.02 * sale), ton * (0.97 - 0.08 * sale - 0.03 * coule)];
    Point { h: t + 0.0012 * raccord - 0.003 * fente, c, r: 0.86 + 0.09 * sale }
}

/// Le même, trente ans plus tard : décollé par plaques sur la maçonnerie, moisi, fendu.
fn enduit_use(x: f32, y: f32) -> Point {
    let e = enduit(x, y);
    let t = 0.55 * fbm(x, y, 9, 5, 900) + 0.35 * fbm(x, y, 4, 2, 903) + 0.12 * fbm(x, y, 40, 3, 905);
    let chute = doux(0.265, 0.278, t);
    let bord = doux(0.19, 0.265, t) * (1.0 - chute);
    let m = Maconnerie {
        n: 11,
        m: 22,
        jeu: 0.62,
        eclat: 0.0024,
        bombe: 0.008,
        joint: 0.05,
        mortier: [0.86, 0.80, 0.68],
        g: 910,
    };
    let (pierre, hm, p) = m.lire(x, y);
    let ton = (0.62 + 0.30 * p.t(4)) * (1.0 + 0.2 * fbm(x, y, 30, 4, 920));
    let mur = mel3(m.mortier(x, y).map(|z| 0.8 * z), [ton * 1.08, ton * 0.96, ton * 0.78], pierre);
    let fente = fentes(x, y, 6, 0.018, 930) * (1.0 - chute);
    let moisi = 0.85 * doux(0.02, 0.42, fbm(x, y, 9, 6, 940));
    let coule = coulures(x, y, 950);
    let c = e.c.map(|z| z * (1.0 - 0.28 * coule) * (1.0 - 0.6 * fente) * (1.0 + 0.06 * bord));
    let c = mel3(c, [0.42, 0.44, 0.34], moisi * 0.7);
    // La plaque restée se soulève au bord du trou.
    let h = mel(e.h + 0.004 * bord - 0.004 * fente, hm - 0.022, chute);
    Point { h, c: mel3(c, mur, chute), r: 0.93 }
}

/// Bulles d'un béton coulé : trous ronds, de 0 à 1.
fn bulles(x: f32, y: f32, n: i32, part: f32, g: u32) -> f32 {
    let (a, _, id) = cellules(x, y, n, g);
    let r = 0.10 + 0.22 * hache(id, 2, 9);
    if hache(id, 1, 9) < part { 1.0 - doux(0.5 * r, r, a) } else { 0.0 }
}

/// Béton brut : empreinte des planches du coffrage, bulles, reprises, coulures de rouille.
fn beton(x: f32, y: f32) -> Point {
    let p = rangs(x, tour(y + 0.0012 * bruit(x, y, 5, 10, 1000)), 1, 12, 0.37, 2.4);
    let fil = fbm2(tour(x + p.t(3)), y, 5, 150, 3, 1010);
    let bavure = cloche(p.d, 0.0035);
    let (b1, b2) = (bulles(x, y, 60, 0.22, 1020), bulles(x, y, 120, 0.22, 1030));
    let nid = 0.55 * doux(0.40, 0.60, fbm(x, y, 9, 5, 1040));
    let (gd, _, gi) = cellules(x, y, 90, 1050);
    let cailloux = 0.006 * (1.0 - gd) * hache(gi, 1, 2);
    let h = 0.0060 * (p.t(1) - 0.5) + 0.0015 * fil + 0.0034 * bavure * p.t(2) - 0.0050 * b1 - 0.0028 * b2
        + nid * (cailloux - 0.009)
        + 0.0009 * fbm(x, y, 60, 3, 1060);
    let coule = coulures(x, y, 1070);
    let rouille = doux(0.45, 0.85, bruit(x, y, 34, 3, 1080)) * doux(0.15, 0.5, fbm(x, y, 3, 2, 1081));
    let ton = (0.94 + 0.14 * p.t(4))
        * (1.0 + 0.06 * fil + 0.18 * fbm(x, y, 5, 5, 1090) - 0.30 * coule)
        * (1.0 - 0.30 * b1 - 0.22 * b2 - 0.16 * nid);
    let c = mel3([ton, ton * 0.99, ton * 0.965], [0.80, 0.52, 0.32], 0.45 * rouille);
    Point { h, c, r: 0.88 }
}

/// Béton lisse : panneaux préfabriqués, trous de banche, bulles, nuages.
fn beton_lisse(x: f32, y: f32) -> Point {
    let p = rangs(x, y, 2, 1, 0.0, 2.7);
    let v = (1.0 - p.b.abs()) * 1.35;
    let bord = ((1.0 - p.a.abs()) * 0.675).min(v);
    let joint = 1.0 - doux(0.006, 0.010, bord);
    let chanfrein = doux(0.008, 0.022, bord);
    let (du, dv) = ((p.a.abs() - 0.62) * 0.675, (p.b.abs() - 0.58) * 1.35);
    let d = (du * du + dv * dv).sqrt();
    let banche = 1.0 - doux(0.013, 0.016, d);
    let (b1, b2) = (bulles(x, y, 80, 0.14, 1100), bulles(x, y, 150, 0.16, 1110));
    let onde = 0.0032 * bruit(x, y, 6, 5, 1120) + 0.0022 * bruit(x, y, 16, 15, 1121);
    let fente = fentes(x, y, 5, 0.012, 1125) * doux(0.15, 0.4, fbm(x, y, 3, 2, 1126));
    let h = onde + 0.0010 * fbm(x, y, 50, 4, 1130) + 0.004 * chanfrein + 0.0026 * (p.t(1) - 0.5)
        - 0.012 * joint
        - 0.012 * banche
        - 0.0035 * b1
        - 0.0022 * b2
        - 0.0025 * fente;
    let coule = coulures(x, y, 1140);
    let goutte = cloche(du, 0.012) * doux(0.0, 0.03, dv) * (1.0 - doux(0.10, 0.42, dv));
    let ton = (0.95 + 0.10 * p.t(4))
        * (1.0 + 0.18 * fbm(x, y, 5, 6, 1150) - 0.24 * coule - 0.22 * goutte)
        * (1.0 - 0.55 * joint)
        * (1.0 - 0.5 * banche)
        * (1.0 - 0.20 * b1 - 0.15 * b2 - 0.3 * fente);
    Point { h, c: [ton, ton * 0.99, ton * (0.965 - 0.03 * coule)], r: 0.80 + 0.10 * fbm(x, y, 9, 4, 1160) }
}

/// Fil du bois le long de `s`, en travers `t` : nœuds compris. Hauteur (−1 à 1) et part de nœud.
fn bois(s: f32, t: f32, n: i32, m: i32, g: u32) -> (f32, f32) {
    let (a, _, id) = cellules(s, t, 6, g);
    let noeud = if hache(id, 1, 4) > 0.62 { 1.0 - doux(0.05, 0.12, a) } else { 0.0 };
    let ecarte = 0.010 * cloche(a, 0.22) * if hache(id, 1, 4) > 0.62 { 1.0 } else { 0.0 };
    let t = tour(t + ecarte + 0.004 * bruit(s, t, 5, 9, g + 5));
    (0.65 * bruit(s, t, n, m, g + 10) + 0.35 * bruit(s, t, 2 * n, 2 * m, g + 11), noeud)
}

/// Clins : lames posées à recouvrement, le bas de chacune en avant.
fn bardage(x: f32, y: f32) -> Point {
    let p = rangs(x, tour(y + 0.0010 * bruit(x, y, 6, 10, 1200)), 1, 10, 0.31, 1.6);
    let v = 0.5 + 0.5 * p.b;
    let (fil, noeud) = bois(tour(x + p.t(2)), y, 4, 110, 1210);
    let bout = 0.7 - 0.7 * doux(0.0015, 0.003, (1.0 - p.a.abs()) * 0.8);
    let ombre = 1.0 - doux(0.0, 0.05, v);
    let h = 0.016 * v * doux(1.0, 0.955, v).max(0.0) + 0.0012 * fil - 0.004 * bout + 0.004 * p.a * (p.t(5) - 0.5)
        - 0.001 * noeud;
    let passe = 0.5 + 0.5 * fbm2(x, y, 3, 8, 4, 1220);
    let ton =
        (0.78 + 0.40 * p.t(3)) * (1.0 + 0.34 * fil) * (1.0 - 0.45 * noeud) * (1.0 - 0.35 * ombre) * (1.0 - 0.5 * bout);
    let c = mel3([1.12, 1.0, 0.86], [0.92, 0.95, 0.97], passe).map(|z| z * ton);
    Point { h, c, r: 0.84 }
}

/// Planches verticales : jours, clous, nœuds, bois grisé.
fn planches(x: f32, y: f32) -> Point {
    let p = rangs(tour(x + 0.0012 * bruit(x, y, 9, 4, 1300)), y, 9, 1, 0.0, 1.8);
    let u = (1.0 - p.a.abs()) * 0.1;
    let jour = 1.0 - doux(0.002, 0.0045, u);
    let (fil, noeud) = bois(tour(y + p.t(2)), x, 4, 120, 1310);
    let gerce = doux(0.62, 0.80, bruit(tour(y + p.t(6)), x, 7, 170, 1320)) * doux(-0.1, 0.3, fbm(x, y, 5, 2, 1321));
    let cintre = -0.0022 * p.a * p.a * (0.4 + p.t(7));
    let clou = |c: f32| {
        let (dx, dy) = ((p.a.abs() - 0.62) * 0.1, (y - c) * 1.8);
        1.0 - doux(0.0035, 0.0050, (dx * dx + dy * dy).sqrt())
    };
    let clous = clou(0.18).max(clou(0.71));
    let h = 0.007 * (p.t(1) - 0.5) + cintre + 0.0013 * fil - 0.0024 * gerce - 0.014 * jour - 0.0012 * clous;
    let gris = doux(-0.4, 0.5, fbm2(x, y, 9, 3, 4, 1330) + 0.6 * (p.t(4) - 0.5));
    let coule = cloche((p.a.abs() - 0.62) * 0.1, 0.006)
        * (doux(0.18, 0.20, y) * (1.0 - doux(0.22, 0.36, y)) + doux(0.71, 0.73, y) * (1.0 - doux(0.75, 0.88, y)));
    let ton = (0.80 + 0.36 * p.t(3))
        * (1.0 + 0.26 * fil)
        * (1.0 - 0.45 * noeud)
        * (1.0 - 0.5 * gerce)
        * (1.0 - 0.8 * jour)
        * (1.0 - 0.6 * clous)
        * (1.0 - 0.3 * coule);
    Point { h, c: mel3([1.18, 0.98, 0.76], [0.90, 0.92, 0.93], gris).map(|z| z * ton), r: 0.86 }
}

/// Planches peintes : la peinture s'écaille et laisse voir le bois.
fn planches_peintes(x: f32, y: f32) -> Point {
    let b = planches(x, y);
    let p = rangs(x, y, 9, 1, 0.0, 1.8);
    let t = 0.75 * fbm2(x, y, 34, 7, 4, 1400)
        + 0.25 * fbm2(x, y, 110, 14, 2, 1410)
        + 0.22 * (p.t(6) - 0.5)
        + 0.15 * p.a.abs();
    let nu = doux(0.34, 0.37, t);
    let leve = doux(0.22, 0.34, t) * (1.0 - nu);
    let (fil, _) = bois(tour(y + p.t(2)), x, 4, 120, 1310);
    let terne = 0.14 * fbm2(x, y, 6, 4, 5, 1420) + 0.05 * fil + 0.10 * (p.t(4) - 0.5) - 0.16 * coulures(x, y, 1430);
    let jour = 1.0 - doux(0.002, 0.0045, (1.0 - p.a.abs()) * 0.1);
    let peinture = [1.08; 3].map(|z: f32| z * (1.0 + terne) * (1.0 + 0.06 * leve) * (1.0 - 0.7 * jour));
    let bois_nu = [b.c[0] * 0.74, b.c[1] * 0.62, b.c[2] * 0.52];
    Point { h: b.h + (1.0 - nu) * 0.0010 + 0.0016 * leve, c: mel3(peinture, bois_nu, nu), r: mel(0.52, 0.88, nu) }
}

/// Teinte d'une terre cuite selon la cuisson, de l'ocre au brun, et sa crasse.
fn terre_cuite(p: &Piece, x: f32, y: f32, g: u32) -> [f32; 3] {
    let t = p.t(4);
    let c = if t < 0.5 {
        mel3([1.22, 1.32, 1.40], [1.02, 0.98, 0.95], 2.0 * t)
    } else {
        mel3([1.02, 0.98, 0.95], [0.58, 0.54, 0.62], 2.0 * t - 1.0)
    };
    let (a, b) = propre(p, x, y);
    let ton = 1.0 + 0.20 * fbm(a, b, 12, 5, g) + 0.10 * (grain(x, y, g + 9) - 0.5);
    let noir = 0.65 * doux(0.05, 0.50, fbm(x, y, 14, 5, g + 20));
    let lichen = doux(0.34, 0.48, fbm(x, y, 16, 5, g + 30));
    mel3(mel3(c.map(|z| z * ton), [0.42, 0.55, 0.62], noir), [1.15, 2.1, 2.5], 0.30 * lichen)
}

/// Tuile canal : un couvert bombé, un courant creux, d'un rang à l'autre à recouvrement.
fn canal(x: f32, y: f32) -> Point {
    let n = 13;
    let col = (x * n as f32).floor() as i32;
    let decale = 0.18 * (hache(col, 3, 1500) - 0.5);
    let u0 = tour(x + 0.0050 * bruit(x, tour(y + decale), 13, 8, 1505));
    let p = rangs(u0, tour(y + decale), n, 8, 0.0, 2.5);
    let v = 0.5 + 0.5 * p.b;
    // Le couvert tient sur 62 % du pas, et se resserre vers le haut de la tuile.
    let demi = mel(0.52, 0.64, v) + 0.03 * (p.t(6) - 0.5);
    let dessus = p.a.abs() < demi;
    let dos = 0.085 * (1.0 - (p.a / demi) * (p.a / demi)).max(0.0).sqrt();
    let fond = -0.012 * ((p.a.abs() - demi) / (1.0 - demi)).clamp(0.0, 1.0);
    let q = Piece { d: 0.0, a: 0.0, b: 0.0, id: p.id + if dessus { 0 } else { 50_000 + i32::from(p.a > 0.0) } };
    let marche = 0.013 * v;
    let (a, b) = propre(&q, x, y);
    let h =
        if dessus { dos + marche + 0.006 * (p.t(1) - 0.5) } else { fond + marche } + 0.0018 * fbm(a, b, 30, 4, 1510);
    let ombre = 1.0 - doux(0.0, 0.05, v);
    let creux = if dessus { 1.0 } else { 0.55 };
    let mousse = 0.5 * doux(0.1, 0.5, fbm(x, y, 9, 5, 1540)) * if dessus { 0.35 } else { 1.0 };
    let c = terre_cuite(&q, x, y, 1520).map(|z| z * creux * (1.0 - 0.40 * ombre));
    Point { h, c: mel3(c, [0.36, 0.62, 0.52], mousse), r: 0.86 }
}

/// Tuile plate : petite, un peu voilée, trois épaisseurs, rangs serrés.
fn plate(x: f32, y: f32) -> Point {
    let bas = 0.010 * bruit(x, y, 15, 20, 1600) * 0.35;
    let p = rangs(tour(x + 0.0010 * bruit(x, y, 30, 20, 1601)), tour(y + bas), 15, 20, 0.5, 2.6);
    let v = 0.5 + 0.5 * p.b;
    let cote = (1.0 - p.a.abs()) * 0.0867;
    let jour = 1.0 - doux(0.0015, 0.0035, cote);
    let (a, b) = propre(&p, x, y);
    let voile = 0.0050 * (p.t(1) - 0.35) * p.a * p.a + 0.005 * p.a * (p.t(2) - 0.5);
    let h = 0.017 * v + voile + 0.004 * (p.t(3) - 0.5) + 0.0013 * fbm(a, b, 34, 4, 1610) - 0.010 * jour;
    let ombre = 1.0 - doux(0.0, 0.10, v);
    let mousse = 0.75 * doux(0.05, 0.45, fbm(x, y, 7, 6, 1640)) * doux(0.9, 0.1, v).max(jour);
    let c = terre_cuite(&p, x, y, 1620).map(|z| z * (1.0 - 0.45 * ombre) * (1.0 - 0.6 * jour));
    Point { h, c: mel3(c, [0.34, 0.60, 0.42], mousse), r: 0.88 }
}

/// Tuile mécanique : nervures, emboîtement de côté, losange au milieu.
fn mecanique(x: f32, y: f32) -> Point {
    let p = rangs(tour(x + 0.0007 * bruit(x, y, 30, 20, 1700)), y, 15, 10, 0.0, 3.5);
    let v = 0.5 + 0.5 * p.b;
    let u = p.a;
    let bourrelet = 0.022 * cloche(u - 0.80, 0.16);
    let nervure = 0.012 * cloche(u - 0.02, 0.10) * doux(0.02, 0.10, v) * (1.0 - doux(0.86, 0.95, v));
    let cote = 0.008 * cloche(u + 0.78, 0.09);
    let losange = 0.007
        * doux(
            0.16,
            0.0,
            ((u + 0.38).abs() * 0.55 + (v - 0.5).abs() * 0.5).min((u - 0.40).abs() * 0.55 + (v - 0.5).abs() * 0.5)
                - 0.05,
        );
    let nez = 0.010 * doux(0.86, 0.95, v);
    let (a, b) = propre(&p, x, y);
    let h = 0.026 * v
        + bourrelet
        + nervure
        + cote
        + losange
        + nez
        + 0.005 * (p.t(1) - 0.5)
        + 0.004 * u * (p.t(2) - 0.5)
        + 0.0011 * fbm(a, b, 40, 4, 1710)
        - 0.010 * (1.0 - doux(0.0, 0.02, 1.0 - u.abs()));
    let ombre = 1.0 - doux(0.0, 0.07, v);
    let mousse = 0.7 * doux(0.08, 0.5, fbm(x, y, 8, 6, 1740)) * (1.0 - doux(0.006, 0.024, h - 0.026 * v));
    let c = terre_cuite(&p, x, y, 1720).map(|z| z * (1.0 - 0.42 * ombre));
    Point { h, c: mel3(c, [0.34, 0.62, 0.44], mousse), r: 0.84 }
}

/// Ardoise : minces feuilles au bord éclaté, chacune son reflet.
fn ardoise(x: f32, y: f32) -> Point {
    let eclat = 0.0035 * fbm(x, y, 60, 3, 1800);
    let p = rangs(tour(x + 0.0010 * bruit(x, y, 40, 40, 1801)), tour(y + eclat), 14, 26, 0.5, 3.0);
    let v = 0.5 + 0.5 * p.b;
    let jour = 1.0 - doux(0.0012, 0.0030, (1.0 - p.a.abs()) * 0.107);
    let (a, b) = propre(&p, x, y);
    let feuillet = {
        let t = 2.2 * fbm(a, b, 9, 4, 1810);
        t.floor() + doux(0.35, 0.65, t - t.floor())
    };
    let h =
        0.0085 * v + 0.0009 * feuillet + 0.0055 * (p.a * (p.t(1) - 0.5) + (v - 0.5) * (p.t(2) - 0.5)) + 0.003 * p.t(3)
            - 0.007 * jour;
    let ombre = 1.0 - doux(0.0, 0.12, v);
    let t = p.t(4);
    let teinte = mel3(mel3([0.80, 0.80, 0.82], [1.18, 1.18, 1.16], t), [1.05, 1.14, 1.02], 0.5 * p.t(5));
    let lichen = 0.5 * doux(0.30, 0.46, fbm(x, y, 18, 5, 1830)) * doux(-0.2, 0.3, fbm(x, y, 4, 2, 1835));
    let ton = (1.0 + 0.10 * feuillet * 0.4 + 0.12 * fbm(a, b, 20, 4, 1820)) * (1.0 - 0.45 * ombre) * (1.0 - 0.6 * jour);
    Point { h, c: mel3(teinte.map(|z| z * ton), [2.3, 2.4, 1.7], lichen), r: mel(0.42, 0.70, p.t(6)) + 0.3 * lichen }
}

/// Onde d'une tôle : hauteur (−1 à 1).
fn onde(x: f32, n: f32) -> f32 {
    (2.0 * PI * n * x).sin()
}

/// Vis à rondelle au sommet de l'onde, tous les trois sommets, sur deux rangs.
fn vis(x: f32, y: f32, n: i32, cote: f32) -> (f32, f32) {
    let px = x * n as f32 - 0.25;
    let i = px.round();
    let dx = (px - i) / n as f32 * cote;
    let dy = (y - if y < 0.5 { 0.20 } else { 0.70 }) * cote;
    if (i as i32).rem_euclid(3) != 0 {
        return (0.0, 0.0);
    }
    let coule = cloche(dx, 0.006) * doux(0.0, 0.02, dy) * (1.0 - doux(0.05, 0.30, dy));
    (1.0 - doux(0.007, 0.010, (dx * dx + dy * dy).sqrt()), coule)
}

fn tole(x: f32, y: f32) -> Point {
    let (v, coule) = vis(x, y, 15, 1.14);
    let bosse = 0.0032 * fbm(x, y, 5, 4, 1900);
    let recouvre = 1.0 - doux(0.0, 0.004, tour(y + 0.004 * fbm(x, y, 6, 2, 1901)));
    let h = 0.0095 * onde(x, 15.0) + bosse + 0.004 * v - 0.004 * recouvre;
    // Fleurs du zinc.
    let (_, _, id) = cellules(x, y, 40, 1910);
    let fleur = 0.09 * (hache(id, 1, 6) - 0.5);
    let blanc = doux(0.05, 0.5, fbm(x, y, 7, 5, 1920));
    let creux = 0.5 - 0.5 * onde(x, 15.0);
    let ton = 1.0 + fleur + 0.12 * blanc - 0.16 * creux * (0.5 + 0.5 * fbm2(x, y, 15, 4, 3, 1930)) - 0.4 * recouvre;
    let c = mel3([ton, ton, ton * 1.01], [0.72, 0.46, 0.28], 0.6 * coule);
    Point { h, c: c.map(|z| z * (1.0 - 0.35 * v)), r: mel(0.36, 0.62, blanc) + fleur }
}

fn tole_rouille(x: f32, y: f32) -> Point {
    let (v, coule) = vis(x, y, 24, 1.8);
    let creux = 0.5 - 0.5 * onde(x, 24.0);
    let t = 0.8 * fbm2(x, y, 14, 8, 6, 2000) + 0.40 * bruit(x, y, 48, 5, 2010) + 0.14 * creux + 0.25 * coule + 0.14;
    let rouille = doux(-0.10, 0.20, t);
    let vive = doux(0.18, 0.55, t);
    let croute = fbm(x, y, 70, 4, 2020);
    let h = 0.0095 * onde(x, 24.0) + 0.004 * fbm(x, y, 5, 4, 2030) + rouille * 0.0011 * croute + 0.004 * v;
    let zinc = [1.15, 1.40, 1.60].map(|z| z * (0.95 + 0.15 * fbm(x, y, 12, 4, 2040)));
    let brun = mel3([0.95, 0.74, 0.62], [1.20, 0.72, 0.42], vive).map(|z| z * (0.95 + 0.45 * croute));
    let c = mel3(zinc, brun, rouille);
    Point { h, c, r: mel(0.50, 0.93, rouille) }
}

/// Bac acier : dix nervures en trapèze.
fn bac(x: f32, y: f32) -> Point {
    let u = (tour(x) * 8.0).fract();
    let nervure = doux(0.10, 0.17, u) * (1.0 - doux(0.33, 0.40, u));
    let raidi = 0.003 * (cloche(u - 0.60, 0.020) + cloche(u - 0.80, 0.020));
    let (dx, k) = ((u - 0.60) * 0.25, (x * 8.0) as i32);
    let dy = (y - 0.33) * 2.0;
    let tete = if k % 2 == 0 { 1.0 - doux(0.008, 0.011, (dx * dx + dy * dy).sqrt()) } else { 0.0 };
    let bosse = 0.0030 * fbm(x, y, 5, 4, 2100) + 0.0015 * bruit(x, y, 16, 9, 2101);
    let coule = coulures(x, y, 2110);
    let sale = doux(0.17, 0.06, u) + doux(0.33, 0.44, u) * (1.0 - doux(0.44, 0.60, u));
    let ton = 1.04 + 0.07 * fbm(x, y, 5, 5, 2120) - 0.20 * coule - 0.10 * sale;
    let raye = 0.10 * doux(0.70, 0.85, bruit(x, y, 90, 7, 2130));
    Point {
        h: 0.030 * nervure + raidi + bosse + 0.005 * tete,
        c: [ton + raye, ton + raye, (ton + raye) * (1.0 - 0.05 * coule)].map(|z| z * (1.0 - 0.4 * tete)),
        r: 0.42 + 0.22 * coule + 0.08 * fbm(x, y, 9, 3, 2140),
    }
}

/// Galets de deux tailles, `n` par côté ; hauteur (m), rang de la pierre, part de pierre.
pub fn galets(x: f32, y: f32, n: i32, cote: f32, g: u32) -> (f32, i32, f32) {
    let u = tour(x + 0.25 / n as f32 * fbm(x, y, 2 * n, 2, g + 20));
    let v = tour(y + 0.25 / n as f32 * fbm(x, y, 2 * n, 2, g + 25));
    let maille = cote / n as f32;
    let (mut h, mut id, mut part) = (0.0f32, -1, 0.0);
    for (k, e, base) in [(n, 1.0f32, 0.0), (2 * n, 0.5, -0.12)] {
        let (a, b, i) = cellules(u, v, k, g + k as u32);
        let r = 0.42 + 0.20 * hache(i, 1, g);
        let t = (a / r).min(1.0);
        let bord = doux(0.0, 0.10, b - a);
        let z = maille * (base + e * (0.45 + 0.35 * hache(i, 2, g)) * (1.0 - t * t).max(0.0).sqrt() * bord);
        if t < 1.0 && z > h {
            (h, id, part) = (z, i + k * 100_000, doux(0.0, 0.18, 1.0 - t));
        }
    }
    (h, id, part)
}

fn gravier(x: f32, y: f32) -> Point {
    let (h, id, part) = galets(x, y, 54, 2.0, 2200);
    let h = 0.5 * h;
    let t = |k| hache(id, k, 2210);
    let ton = 0.62 + 0.75 * t(1);
    let ocre = 0.22 * (t(2) - 0.35);
    let c = [ton * (1.0 + ocre), ton, ton * (1.0 - ocre)].map(|z| z * (1.0 + 0.15 * fbm(x, y, 90, 2, 2220)));
    let fond = [0.46, 0.43, 0.38];
    let mousse = 0.5 * doux(0.10, 0.45, fbm(x, y, 5, 5, 2230));
    let c = mel3(mel3(fond, c, part), [0.52, 0.60, 0.36], mousse * (1.0 - 0.6 * part));
    Point { h: h + 0.010 * fbm(x, y, 6, 3, 2240), c, r: 0.90 }
}

/// Pavés de granite : têtes usées par le passage, joints de terre et de mousse.
fn pave(x: f32, y: f32) -> Point {
    let (u, v) = (tour(x + 0.006 * fbm(x, y, 12, 4, 300)), tour(y + 0.006 * fbm(x, y, 12, 4, 305)));
    let p = pierres(u, v, 18, 18, 0.30, 310);
    let joint = 0.030 + 0.026 * fbm(x, y, 26, 3, 320);
    let pierre = doux(joint, joint + 0.055, p.d);
    let (a, b) = propre(&p, x, y);
    let tete = 0.009 * doux(joint, joint + 0.24, p.d)
        + 0.007 * (p.t(1) - 0.5)
        + 0.010 * (p.a * (p.t(2) - 0.5) + p.b * (p.t(3) - 0.5));
    let h = mel(-0.002 + 0.0024 * fbm(x, y, 60, 4, 340), 0.003 + tete + 0.0017 * cassure(a, b, 330), pierre)
        + 0.006 * fbm(x, y, 4, 2, 345);
    let g1 = grain(x, y, 350);
    let mica = if g1 > 0.91 {
        -0.2
    } else if g1 < 0.10 {
        0.16
    } else {
        0.0
    };
    let ton = (0.78 + 0.40 * p.t(4)) * (1.0 + mica) * (1.0 + 0.14 * fbm(x, y, 30, 4, 355));
    let ocre = 0.10 * (p.t(5) * p.t(5) - 0.02);
    let mousse = doux(0.05, 0.45, fbm(x, y, 4, 5, 360));
    let f = 0.85 + 0.35 * fbm(x, y, 80, 3, 365);
    let j = mel3([0.44, 0.40, 0.33], [0.32, 0.38, 0.20], mousse).map(|z| z * f);
    let use_ = doux(0.004, 0.013, tete);
    Point {
        h,
        c: mel3(j, [ton * (1.0 + ocre), ton, ton * (1.0 - ocre)], pierre),
        r: mel(0.95, mel(0.84, 0.54, use_), pierre),
    }
}

/// Parpaings : grain ouvert, joints bavés.
fn parpaing(x: f32, y: f32) -> Point {
    let p = rangs(
        tour(x + 0.0008 * bruit(x, y, 30, 30, 2300)),
        tour(y + 0.0008 * bruit(x, y, 30, 30, 2301)),
        4,
        10,
        0.5,
        2.0,
    );
    let bave = 0.006 * fbm(x, y, 14, 4, 2310);
    let bloc = doux(0.006, 0.009, p.d + bave);
    let (gd, _, gi) = cellules(x, y, 130, 2320);
    let (pd, _, pi) =
        cellules(tour(x + 0.004 * fbm(x, y, 90, 2, 2331)), tour(y + 0.004 * fbm(x, y, 90, 2, 2333)), 100, 2330);
    let pore = (1.0 - doux(0.10, 0.42, pd)) * doux(0.35, 0.75, hache(pi, 5, 8));
    let h = mel(
        -0.002 + 0.0022 * fbm(x, y, 40, 4, 2340),
        0.0030 * (1.0 - gd) * hache(gi, 1, 8) - 0.0042 * pore + 0.004 * (p.t(1) - 0.5) + 0.0025 * p.a * (p.t(2) - 0.5),
        bloc,
    );
    let coule = coulures(x, y, 2350);
    let ton = (0.88 + 0.22 * p.t(4))
        * (1.0 - 0.34 * pore + 0.18 * (hache(gi, 3, 8) - 0.5) + 0.10 * fbm(x, y, 5, 4, 2360) - 0.20 * coule);
    let j = 1.05 + 0.16 * fbm(x, y, 30, 4, 2370) - 0.16 * coule;
    Point { h, c: mel3([j, j * 0.985, j * 0.95], [ton, ton * 0.99, ton * 0.96], bloc), r: 0.94 }
}

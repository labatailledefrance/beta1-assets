//! Matières d'atelier : zinc, persiennes, rideaux de fer, panneaux, peinture, bronze, vitrage.
use std::f32::consts::PI;

use super::bruit::{Piece, bruit, cellules, cloche, doux, fbm, fbm2, hache, mel3, rangs, tour};
use super::carte::{Matiere, Point};

/// À la suite des murs, avant le vitrail.
pub const FABRIQUEES: [Matiere; 7] = [
    Matiere { nom: "zinc", cote: 2.6, f: zinc },
    Matiere { nom: "persienne", cote: 0.5, f: persienne },
    Matiere { nom: "rideau", cote: 1.0, f: rideau },
    Matiere { nom: "panneau", cote: 2.0, f: panneau },
    Matiere { nom: "uni", cote: 1.0, f: uni },
    Matiere { nom: "patine", cote: 1.5, f: patine },
    Matiere { nom: "verre", cote: 3.0, f: verre },
];

/// Zinc à joint debout : quatre feuilles, agrafes en travers décalées, tôle qui gondole, traînées blanches.
fn zinc(x: f32, y: f32) -> Point {
    let k = (x * 4.0).floor();
    let u = (x * 4.0).fract() - 0.5;
    let t = |n| hache(k as i32, n, 4000);
    let joint = cloche(u, 0.022);
    let agrafe = cloche((y + 0.37 * k).fract() - 0.5, 0.004);
    let onde = 0.0060 * bruit(x, y, 8, 5, 4010) + 0.0030 * bruit(x, y, 17, 13, 4011);
    let h = 0.026 * joint + 0.005 * agrafe + onde + 0.0004 * fbm(x, y, 60, 3, 4015);
    let trainee = doux(0.0, 0.7, bruit(x, y, 60, 3, 4020)) * doux(-0.3, 0.4, fbm(x, y, 4, 3, 4021));
    let terni = fbm(x, y, 6, 5, 4030);
    let ton = 1.0 + 0.10 * (t(1) - 0.5) + 0.12 * terni + 0.12 * trainee - 0.30 * cloche(u - 0.06, 0.02) - 0.18 * agrafe;
    Point { h, c: [ton, ton, ton * (1.0 + 0.02 * terni)], r: 0.44 + 0.22 * trainee + 0.10 * terni }
}

/// Dix lames inclinées, peinture passée.
fn persienne(x: f32, y: f32) -> Point {
    let v = (y * 10.0).fract();
    let k = (y * 10.0) as i32;
    let t = |n| hache(k, n, 4100);
    let lame = v < 0.86;
    let use_ = doux(0.16, 0.30, fbm2(x, y, 14, 40, 4, 4110));
    let h = if lame { 0.016 * v } else { -0.004 } + 0.0004 * fbm2(x, y, 4, 60, 3, 4120) + 0.0012 * (t(1) - 0.5);
    let ton = if lame { 0.72 + 0.40 * (v * 1.25).min(1.0) } else { 0.22 };
    let ton = ton * (1.0 + 0.10 * (t(2) - 0.5) + 0.10 * fbm2(x, y, 6, 12, 4, 4130));
    Point { h, c: mel3([ton; 3], [0.80 * ton, 0.72 * ton, 0.62 * ton], 0.5 * use_), r: 0.58 + 0.25 * use_ }
}

/// Rideau de fer : lames bombées, coups, rouille au bas des lames.
fn rideau(x: f32, y: f32) -> Point {
    let v = (y * 12.0).fract();
    let bombe = (PI * v).sin();
    let coup = 0.006 * doux(0.35, 0.7, fbm(x, y, 5, 3, 4200));
    let h = 0.010 * bombe - 0.004 * f32::from(v > 0.93) - coup;
    let rouille = doux(0.12, 0.45, fbm2(x, y, 12, 9, 5, 4210) + 0.18 * (1.0 - bombe));
    let coule = doux(0.2, 0.8, bruit(x, y, 40, 3, 4220));
    let ton = (0.80 + 0.32 * bombe - 0.4 * f32::from(v > 0.93)) * (1.0 + 0.12 * fbm(x, y, 5, 5, 4230) - 0.12 * coule);
    Point { h, c: mel3([ton; 3], [0.62, 0.40, 0.26], 0.55 * rouille), r: 0.46 + 0.40 * rouille }
}

/// Panneaux de façade : joints creux, chacun posé à sa façon, fixations, coulures sous les joints.
fn panneau(x: f32, y: f32) -> Point {
    let p: Piece = rangs(x, y, 2, 1, 0.0, 2.0);
    let (du, dv) = ((1.0 - p.a.abs()) * 0.5, (1.0 - p.b.abs()) * 1.0);
    let joint = 1.0 - doux(0.005, 0.009, du.min(dv));
    let arete = doux(0.008, 0.018, du.min(dv));
    let tete = {
        let (a, b) = (du - 0.05, ((y * 4.0).fract() - 0.5) * 0.5);
        1.0 - doux(0.007, 0.010, (a * a + b * b).sqrt())
    };
    let onde = 0.0030 * bruit(x, y, 5, 4, 4300) + 0.0018 * bruit(x, y, 11, 10, 4301);
    let coule = doux(0.05, 0.7, 0.6 * bruit(x, y, 44, 3, 4310) + 0.4 * bruit(x, y, 90, 5, 4311))
        * doux(-0.2, 0.4, fbm(x, y, 5, 3, 4312));
    let h = onde + 0.002 * arete + 0.004 * (p.t(1) - 0.5) + 0.006 * p.a * (p.t(2) - 0.5) - 0.016 * joint
        + 0.0012 * tete
        + 0.0003 * fbm(x, y, 90, 3, 4315);
    let ton = (1.0 + 0.08 * (p.t(3) - 0.5) + 0.10 * fbm(x, y, 5, 6, 4320) - 0.16 * coule)
        * (1.0 - 0.62 * joint)
        * (1.0 - 0.25 * tete);
    Point {
        h,
        c: [ton, ton * 0.995, ton * (0.98 - 0.03 * coule)],
        r: 0.50 + 0.22 * coule + 0.12 * fbm(x, y, 7, 4, 4330),
    }
}

/// Peinture unie : traces de brosse, éclats, voile de crasse.
fn uni(x: f32, y: f32) -> Point {
    let brosse = bruit(x, y, 5, 140, 4400);
    let eclat = doux(0.42, 0.50, fbm(x, y, 20, 4, 4410));
    let voile = fbm(x, y, 5, 5, 4420);
    let h = 0.0004 * brosse - 0.0007 * eclat + 0.0012 * bruit(x, y, 7, 7, 4430) + 0.0002 * fbm(x, y, 80, 2, 4431);
    let ton = (1.0 + 0.02 * brosse + 0.13 * voile) * (1.0 - 0.18 * eclat);
    Point { h, c: [ton, ton * (1.0 - 0.01 * voile), ton * (1.0 - 0.02 * voile)], r: 0.55 + 0.14 * voile + 0.2 * eclat }
}

/// Bronze et pierre sculptée : coulures claires, creux sombres.
fn patine(x: f32, y: f32) -> Point {
    let (a, b) = (fbm(x, y, 7, 5, 4500), fbm(x, y, 26, 4, 4510));
    let coule = doux(0.0, 0.7, bruit(x, y, 40, 4, 4520));
    let ton = 1.0 + 0.22 * a + 0.12 * b + 0.16 * coule;
    Point {
        h: 0.0030 * a + 0.0016 * b,
        c: [ton * (1.0 - 0.05 * coule), ton, ton * (1.0 - 0.02 * coule)],
        r: 0.62 + 0.18 * coule - 0.10 * a,
    }
}

/// Vitrage de serre : ondes, poussière lavée par la pluie, algues au bas des carreaux.
fn verre(x: f32, y: f32) -> Point {
    let (_, _, id) = cellules(x, y, 4, 4600);
    let coule = doux(-0.1, 0.8, bruit(x, y, 70, 4, 4610));
    let algue = doux(0.10, 0.5, fbm(x, y, 6, 5, 4620));
    let ton = 1.0 + 0.12 * coule - 0.20 * algue + 0.02 * hache(id, 1, 1);
    let h = 0.0016 * bruit(x, y, 6, 5, 4630) + 0.0006 * bruit(tour(x), y, 14, 12, 4631);
    Point { h, c: [ton * (1.0 - 0.10 * algue), ton, ton * (1.0 - 0.14 * algue)], r: 0.08 + 0.16 * coule + 0.35 * algue }
}

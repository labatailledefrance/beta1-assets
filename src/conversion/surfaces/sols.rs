//! Matières du sol et des chaussées, vues d'en haut.
use std::f32::consts::PI;

use super::bruit::{bruit, cassure, cellules, doux, fbm, fbm2, fentes, hache, mel, mel3, rangs, tour};
use super::carte::{Matiere, Point};
use super::murs::galets;

/// Dans l'ordre des couches, à la suite des murs.
pub const SOLS: [Matiere; 10] = [
    Matiere { nom: "herbe", cote: 2.5, f: herbe },
    Matiere { nom: "terre", cote: 2.5, f: terre },
    Matiere { nom: "sous-bois", cote: 2.5, f: sous_bois },
    Matiere { nom: "lande", cote: 4.0, f: lande },
    Matiere { nom: "sable", cote: 4.0, f: sable },
    Matiere { nom: "roche", cote: 5.0, f: roche },
    Matiere { nom: "ballast", cote: 2.5, f: ballast },
    Matiere { nom: "enrobe", cote: 2.5, f: enrobe },
    Matiere { nom: "enrobe-use", cote: 4.0, f: enrobe_use },
    Matiere { nom: "dalle", cote: 2.5, f: dalle },
];

/// Le brin ou la feuille qui passe au-dessus d'un point : hauteur (0 à 1), rang, place en long (0 au pied, 1 à la
/// pointe) et en travers (−1 à 1).
#[derive(Clone, Copy)]
struct Brin {
    h: f32,
    id: i32,
    s: f32,
    t: f32,
}

/// Un semis de brins : un par case d'une grille de `n` ; longueur et demi-largeur en cases, `courbe`, `pointu` (0 : une
/// feuille ronde au bout, 1 : une aiguille).
struct Semis {
    n: i32,
    long: f32,
    large: f32,
    courbe: f32,
    pointu: f32,
    g: u32,
}

impl Semis {
    fn lire(&self, x: f32, y: f32) -> Option<Brin> {
        let (px, py) = (x * self.n as f32, y * self.n as f32);
        let (i, j) = (px.floor() as i32, py.floor() as i32);
        let porte = self.long.ceil() as i32;
        let mut haut: Option<Brin> = None;
        for dj in -porte..=porte {
            for di in -porte..=porte {
                let (ci, cj) = ((i + di).rem_euclid(self.n), (j + dj).rem_euclid(self.n));
                let t = |k: u32| hache(ci, cj, self.g + k);
                let (dx, dy) = (px - (i + di) as f32 - t(0), py - (j + dj) as f32 - t(1));
                let long = self.long * (0.55 + 0.45 * t(3));
                if dx * dx + dy * dy > long * long {
                    continue;
                }
                let (sin, cos) = (2.0 * PI * t(2)).sin_cos();
                let s = (dx * cos + dy * sin) / long;
                if !(0.0..=1.0).contains(&s) {
                    continue;
                }
                let e = (dy * cos - dx * sin) - self.courbe * (t(4) - 0.5) * s * s * long;
                // Large au pied ou au milieu, pointu au bout.
                let profil = mel(
                    (4.0 * s * (1.0 - s)).max(0.0).sqrt(),
                    (1.0 - s).sqrt() * (0.6 + 0.4 * doux(0.0, 0.3, s)),
                    self.pointu,
                );
                let l = self.large * profil * (0.7 + 0.6 * t(5));
                if e.abs() > l || l <= 0.0 {
                    continue;
                }
                let v = e / l;
                // Un brin monte puis retombe ; chacun a son étage.
                let h = 0.55 * t(6) + 0.45 * (s * (1.6 - s)) - 0.06 * v * v;
                if haut.is_none_or(|b| h > b.h) {
                    haut = Some(Brin { h, id: cj * 4096 + ci, s, t: v });
                }
            }
        }
        haut
    }
}

/// Prairie : touffes, brins couchés en tous sens, quelques-uns secs, trèfles.
fn herbe(x: f32, y: f32) -> Point {
    let touffe = fbm(x, y, 7, 4, 3000);
    let mut p = Point { h: 0.0, c: [0.58, 0.66, 0.42].map(|z| z * (0.85 + 0.4 * fbm(x, y, 60, 3, 3005))), r: 0.96 };
    let semis = [
        Semis { n: 70, long: 2.0, large: 0.17, courbe: 0.9, pointu: 1.0, g: 3010 },
        Semis { n: 95, long: 2.4, large: 0.17, courbe: 1.0, pointu: 1.0, g: 3030 },
        Semis { n: 48, long: 2.6, large: 0.10, courbe: 1.2, pointu: 1.0, g: 3050 },
    ];
    for (k, s) in semis.iter().enumerate() {
        if let Some(b) = s.lire(x, y) {
            let h = 0.006 + 0.012 * b.h + 0.003 * k as f32;
            if h > p.h {
                let t = |k| hache(b.id, k, 3070);
                let sec = doux(0.80, 0.95, t(1) + 0.25 * touffe);
                let vert = mel3([0.84, 1.00, 0.64], [1.04, 1.16, 0.80], t(2));
                let c = mel3(vert, [1.65, 1.35, 0.98], sec);
                let ton = (0.72 + 0.34 * b.h + 0.10 * b.s)
                    * (1.0 - 0.20 * (b.t.abs() < 0.18) as u8 as f32)
                    * (1.0 + 0.22 * touffe);
                p = Point { h, c: c.map(|z| z * ton), r: 0.72 };
            }
        }
    }
    p.h += 0.018 * touffe;
    p
}

/// Terre battue : mottes, cailloux, croûte fendue, ornières effacées.
fn terre(x: f32, y: f32) -> Point {
    let motte = fbm(x, y, 9, 6, 3100);
    let (h, id, part) = galets(x, y, 30, 2.5, 3110);
    let garde = if hache(id, 5, 3111) > 0.78 { part } else { 0.0 };
    let fente = fentes(x, y, 16, 0.05, 3120) * doux(0.0, 0.35, fbm(x, y, 4, 3, 3125));
    let sol = 0.016 * motte + 0.004 * fbm(x, y, 70, 4, 3130) - 0.005 * fente;
    let ton = 1.0 + 0.28 * motte + 0.14 * fbm(x, y, 40, 4, 3140) - 0.35 * fente;
    let clair = doux(-0.1, 0.4, fbm(x, y, 5, 4, 3150));
    let c = mel3([0.98, 0.94, 0.88], [1.16, 1.12, 1.06], clair).map(|z| z * ton);
    let t = 0.85 + 0.6 * hache(id, 1, 3112);
    let pierre = [t * 1.02, t * 1.08, t * 1.16];
    Point { h: mel(sol, sol.max(0.55 * h - 0.004), garde), c: mel3(c, pierre, garde), r: mel(0.96, 0.84, garde) }
}

/// Sous-bois : humus, feuilles mortes empilées, brindilles, mousse.
fn sous_bois(x: f32, y: f32) -> Point {
    let bosse = fbm(x, y, 6, 4, 3200);
    let mut p = Point { h: 0.0, c: [0.42, 0.38, 0.32].map(|z| z * (0.8 + 0.6 * fbm(x, y, 70, 3, 3205))), r: 0.96 };
    let semis = [
        Semis { n: 37, long: 1.5, large: 0.42, courbe: 0.4, pointu: 0.15, g: 3210 },
        Semis { n: 30, long: 1.4, large: 0.40, courbe: 0.4, pointu: 0.25, g: 3230 },
        Semis { n: 50, long: 1.4, large: 0.36, courbe: 0.4, pointu: 0.1, g: 3250 },
    ];
    for (k, s) in semis.iter().enumerate() {
        if let Some(b) = s.lire(x, y) {
            let t = |k| hache(b.id, k, 3270);
            // La feuille gondole ; nervure au milieu.
            let h = 0.004 + 0.016 * b.h + 0.004 * k as f32 + 0.004 * b.t * b.t * (t(4) - 0.2);
            if h > p.h {
                let c = if t(1) < 0.6 {
                    mel3([1.20, 0.98, 0.62], [0.82, 0.70, 0.50], t(2))
                } else {
                    mel3([1.55, 1.22, 0.78], [0.62, 0.52, 0.46], t(2))
                };
                let nervure = 1.0 - doux(0.0, 0.10, b.t.abs());
                let cote = 0.5 + 0.5 * (26.0 * b.s - 7.0 * b.t.abs()).sin();
                let ton = (0.62 + 0.55 * b.h) * (1.0 + 0.16 * nervure - 0.06 * cote);
                p = Point { h: h + 0.0010 * nervure, c: c.map(|z| z * ton), r: 0.80 };
            }
        }
    }
    let branche = Semis { n: 9, long: 1.5, large: 0.030, courbe: 0.5, pointu: 0.6, g: 3280 };
    if let Some(b) = branche.lire(x, y) {
        p = Point { h: 0.030 - 0.010 * b.t * b.t, c: [0.62, 0.54, 0.46].map(|z| z * (1.0 - 0.3 * b.t)), r: 0.88 };
    }
    let mousse = 0.55 * doux(0.12, 0.45, fbm(x, y, 11, 5, 3290));
    let f = 0.75 + 0.5 * hache((x * 512.0) as i32, (y * 512.0) as i32, 3291);
    p.c = mel3(p.c, [0.52, 0.72, 0.28].map(|z| z * f), mousse);
    p.h += 0.030 * bosse + 0.006 * mousse;
    p
}

/// Lande : coussins de bruyère et d'ajonc ras, herbe jaunie entre eux.
fn lande(x: f32, y: f32) -> Point {
    let (u, v) = (tour(x + 0.05 * fbm(x, y, 14, 4, 3300)), tour(y + 0.05 * fbm(x, y, 14, 4, 3305)));
    let (a, b, id) = cellules(u, v, 11, 3310);
    let t = |k| hache(id, k, 3320);
    let coussin = doux(0.02, 0.55, b - a + 0.25 * fbm(x, y, 30, 3, 3315)) * doux(0.30, 0.60, t(1));
    let dome = 0.055 * coussin * (1.0 - 0.8 * a * a).max(0.0);
    let brins = Semis { n: 120, long: 2.4, large: 0.20, courbe: 0.9, pointu: 1.0, g: 3330 }.lire(x, y);
    let (hb, id_b, sb) = brins.map_or((0.0, 0, 0.0), |b| (b.h, b.id, b.s));
    let tb = hache(id_b, 1, 3340);
    let ton = 0.45 + 0.75 * hb + 0.12 * sb;
    let paille = mel3([1.35, 1.22, 0.86], [0.98, 1.05, 0.66], tb);
    let vert = mel3([0.62, 0.78, 0.46], [0.82, 0.96, 0.54], tb);
    let fleur =
        if t(2) > 0.55 && tb > 0.72 { if t(3) > 0.5 { [1.9, 1.62, 0.36] } else { [1.12, 0.72, 0.95] } } else { vert };
    let c = mel3(paille, mel3(vert, fleur, 0.8), coussin).map(|z| z * ton * (1.0 + 0.2 * fbm(x, y, 5, 4, 3350)));
    Point { h: dome + 0.030 * hb + 0.02 * fbm(x, y, 6, 3, 3360), c, r: 0.90 }
}

/// Sable : rides du vent et de l'eau, coquilles, laisses.
fn sable(x: f32, y: f32) -> Point {
    let (u, v) = (x + 0.05 * fbm(x, y, 4, 3, 3400), y + 0.035 * fbm(x, y, 5, 4, 3405));
    let phase = 2.0 * PI * (38.0 * v + 3.0 * u + 0.6 * bruit(x, y, 13, 26, 3410));
    let ride = phase.sin() + 0.25 * (2.0 * phase).sin();
    let force = doux(-0.35, 0.35, fbm(x, y, 4, 3, 3420));
    let (h, id, part) = galets(x, y, 110, 4.0, 3430);
    let coquille = if hache(id, 5, 3431) > 0.975 { part } else { 0.0 };
    let sol = 0.0060 * ride * force + 0.010 * fbm(x, y, 6, 4, 3440) + 0.0016 * fbm(x, y, 120, 2, 3450);
    let ton = 1.0
        + 0.05 * ride * force
        + 0.10 * fbm(x, y, 5, 5, 3460)
        + 0.10 * (hache((x * 512.0) as i32, (y * 512.0) as i32, 3461) - 0.5);
    let t = 0.8 + 0.5 * hache(id, 1, 3432);
    Point {
        h: sol + 0.3 * h * coquille,
        c: mel3([ton, ton, ton * 0.99], [t * 1.1, t * 1.08, t * 1.1], coquille),
        r: 0.92,
    }
}

/// Roche : bancs cassés en gradins, failles en long, éboulis fins, lichen.
fn roche(x: f32, y: f32) -> Point {
    let (u, v) = (tour(x + 0.07 * fbm(x, y, 3, 5, 3500)), tour(y + 0.05 * fbm(x, y, 3, 5, 3505)));
    let banc = 3.2 * fbm2(u, v, 3, 5, 5, 3510) + 1.1 * bruit(u, v, 7, 13, 3515);
    let gradin = banc.floor() + doux(0.30, 0.62, banc - banc.floor());
    let faille = 1.0 - doux(0.0, 0.045, bruit(u, v, 4, 11, 3520).abs());
    let faille = faille * doux(-0.15, 0.25, fbm(x, y, 4, 3, 3525));
    let casse = cassure(u, v, 3530);
    let h = 0.050 * gradin + 0.030 * banc + 0.011 * casse + 0.004 * fbm(x, y, 70, 3, 3540) - 0.050 * faille;
    let ton = (1.0 + 0.07 * gradin + 0.03 * casse + 0.16 * fbm(x, y, 12, 6, 3570)) * (1.0 - 0.5 * faille);
    let ocre = 0.13 * fbm(x, y, 5, 5, 3580) + 0.02;
    let lichen = 0.55 * doux(0.12, 0.42, fbm(x, y, 11, 6, 3590)) * (1.0 - faille);
    let c = mel3([ton * (1.0 + ocre), ton, ton * (1.0 - ocre)], [1.18, 1.22, 0.94], lichen);
    Point { h, c, r: 0.88 }
}

/// Ballast : pierres anguleuses de 4 à 6 cm.
fn ballast(x: f32, y: f32) -> Point {
    let (a, b, id) =
        cellules(tour(x + 0.006 * fbm(x, y, 50, 2, 3600)), tour(y + 0.006 * fbm(x, y, 50, 2, 3605)), 46, 3610);
    let t = |k| hache(id, k, 3620);
    let (px, py) = ((x * 46.0).fract() - 0.5, (y * 46.0).fract() - 0.5);
    let bord = doux(0.0, 0.16, b - a);
    let h = 0.034 * bord * (0.45 + 0.55 * t(1))
        + 0.016 * bord * (px * (t(2) - 0.5) + py * (t(3) - 0.5))
        + 0.0016 * fbm(x, y, 90, 3, 3630);
    let ton = (0.70 + 0.62 * t(4)) * (0.45 + 0.55 * bord) * (1.0 + 0.12 * fbm(x, y, 100, 2, 3640));
    let rouille = 0.35 * doux(-0.2, 0.4, fbm(x, y, 5, 3, 3650));
    Point { h, c: mel3([ton, ton * 0.99, ton * 0.97], [ton * 1.15, ton * 0.86, ton * 0.66], rouille), r: 0.92 }
}

/// Gravillons d'un enrobé, un peu déchaussés ; `nu` : la part dont le bitume est parti.
fn gravillons(x: f32, y: f32, nu: f32) -> Point {
    let sol = 0.0006 * fbm(x, y, 12, 4, 3700);
    let mut p = Point { h: sol, c: [0.62; 3], r: 0.93 };
    for (n, g, haut) in [(170, 3710, 0.0034), (290, 3720, 0.0022)] {
        let (d, _, id) = cellules(x, y, n, g);
        let v = |k| hache(id, k, g + 3);
        let t = d / (0.34 + 0.24 * v(3));
        if t < 1.0 {
            let h = sol + haut * ((1.0 - t * t * t).max(0.0).sqrt() - 0.62 + 0.5 * v(1));
            if h > p.h {
                let part = doux(0.0002, 0.0014, h - sol) * (nu + (1.0 - nu) * v(5));
                let clair = 0.75 + 1.1 * v(7);
                let rose = 0.12 * (v(9) - 0.4);
                p = Point {
                    h,
                    c: mel3([0.62; 3], [clair * (1.0 + rose), clair, clair * (1.0 - 0.6 * rose)], part),
                    r: mel(0.92, 0.70, part),
                };
            }
        }
    }
    p
}

fn enrobe(x: f32, y: f32) -> Point {
    let p = gravillons(x, y, 0.3);
    let plage = 1.0 + 0.12 * fbm(x, y, 5, 5, 3750);
    // Ressuage : là où le bitume remonte, lisse et sombre.
    let gras = 0.7 * doux(0.22, 0.45, fbm(x, y, 6, 4, 3760));
    Point { h: p.h * (1.0 - 0.6 * gras), c: p.c.map(|z| z * plage * (1.0 - 0.22 * gras)), r: mel(p.r, 0.62, gras) }
}

/// Le même, vieux : faïençage et pelade. Longues fissures et rustines se posent dans le monde, par le shader.
fn enrobe_use(x: f32, y: f32) -> Point {
    let p = gravillons(tour(2.0 * x), tour(2.0 * y), 0.55);
    let zone = 0.85 * doux(-0.05, 0.35, fbm(x, y, 5, 3, 3800));
    let faience = fentes(x, y, 26, 0.10, 3810) * zone;
    let pelade = 0.8 * doux(0.30, 0.36, fbm(x, y, 14, 5, 3840));
    let h = p.h - 0.006 * faience - 0.006 * pelade + 0.004 * fbm(x, y, 7, 3, 3850);
    let ton = (1.05 + 0.16 * fbm(x, y, 5, 5, 3860)) * (1.0 - 0.50 * faience) * (1.0 + 0.18 * pelade);
    Point { h, c: p.c.map(|z| z * ton), r: p.r }
}

/// Dalles de béton : joints goudronnés tous les mètres et demi, balayage, taches.
fn dalle(x: f32, y: f32) -> Point {
    let p = rangs(x, y, 1, 1, 0.0, 2.5);
    let joint = 1.0 - doux(0.008, 0.012, p.d + 0.003 * fbm(x, y, 30, 3, 3900));
    let balai = bruit(x, y, 6, 240, 3910) * 0.0009;
    let fente = fentes(x, y, 4, 0.010, 3920) * doux(0.05, 0.35, fbm(x, y, 3, 2, 3925));
    let tache = 0.6 * doux(0.0, 0.45, fbm(x, y, 7, 5, 3930));
    let ton = (0.95 + 0.12 * p.t(1)) * (1.0 + 0.12 * fbm(x, y, 5, 6, 3940) - 0.22 * tache - 0.4 * fente);
    let h = balai + 0.003 * (p.t(2) - 0.5) + 0.0012 * fbm(x, y, 60, 3, 3950) - 0.006 * joint - 0.004 * fente
        + 0.003 * bruit(x, y, 7, 7, 3960);
    Point { h, c: mel3([ton, ton * 0.985, ton * 0.95], [0.30, 0.29, 0.28], joint), r: mel(0.88, 0.70, joint) }
}

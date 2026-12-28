//! Bruits, cellules et appareils de pierres qui se répètent sur le carré [0, 1[ : la base de toutes les matières.

/// Tirage de 0 à 1 du nœud (x, y), graine `g`.
pub fn hache(x: i32, y: i32, g: u32) -> f32 {
    let mut v =
        (x as u32).wrapping_mul(0x9E37_79B1) ^ (y as u32).wrapping_mul(0x85EB_CA77) ^ g.wrapping_mul(0xC2B2_AE3D);
    v = (v ^ (v >> 15)).wrapping_mul(0x2C1B_3C6D);
    v = (v ^ (v >> 12)).wrapping_mul(0x297A_2D39);
    ((v ^ (v >> 15)) >> 8) as f32 / 16_777_216.0
}

/// De 0 à 1 quand `x` va de `a` à `b`, sans cassure.
pub fn doux(a: f32, b: f32, x: f32) -> f32 {
    let t = ((x - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// Mélange de `a` et `b`.
pub fn mel(a: f32, b: f32, t: f32) -> f32 {
    a + (b - a) * t
}

/// Mélange de deux couleurs.
pub fn mel3(a: [f32; 3], b: [f32; 3], t: f32) -> [f32; 3] {
    std::array::from_fn(|k| mel(a[k], b[k], t))
}

/// Reste dans [0, 1[.
pub fn tour(x: f32) -> f32 {
    let r = x.rem_euclid(1.0);
    if r >= 1.0 { 0.0 } else { r }
}

/// Bosse de largeur `e` autour de zéro.
pub fn cloche(x: f32, e: f32) -> f32 {
    (-(x / e) * (x / e)).exp()
}

/// Bruit de valeur de -1 à 1, `n` × `m` nœuds sur la répétition.
pub fn bruit(x: f32, y: f32, n: i32, m: i32, g: u32) -> f32 {
    let (px, py) = (x * n as f32, y * m as f32);
    let (i, j) = (px.floor() as i32, py.floor() as i32);
    let q = |t: f32| t * t * t * (t * (t * 6.0 - 15.0) + 10.0);
    let (u, v) = (q(px - px.floor()), q(py - py.floor()));
    let h = |a: i32, b: i32| hache((i + a).rem_euclid(n), (j + b).rem_euclid(m), g);
    2.0 * mel(mel(h(0, 0), h(1, 0), u), mel(h(0, 1), h(1, 1), u), v) - 1.0
}

/// Bruit de `oct` octaves, `n` × `m` nœuds pour la première.
pub fn fbm2(x: f32, y: f32, n: i32, m: i32, oct: u32, g: u32) -> f32 {
    let (mut s, mut a, mut t) = (0.0, 1.0, 0.0);
    for k in 0..oct {
        s += a * bruit(x, y, n << k, m << k, g + k);
        t += a;
        a *= 0.5;
    }
    s / t
}

/// Bruit de `oct` octaves.
pub fn fbm(x: f32, y: f32, n: i32, oct: u32, g: u32) -> f32 {
    fbm2(x, y, n, n, oct, g)
}

/// Cellules : distances aux deux graines les plus proches (en cellules), et rang de la première.
pub fn cellules(x: f32, y: f32, n: i32, g: u32) -> (f32, f32, i32) {
    let (px, py) = (x * n as f32, y * n as f32);
    let (i, j) = (px.floor() as i32, py.floor() as i32);
    let (mut a, mut b, mut id) = (9.0f32, 9.0f32, 0);
    for dj in -1..=1 {
        for di in -1..=1 {
            let (ci, cj) = ((i + di).rem_euclid(n), (j + dj).rem_euclid(n));
            let gx = (i + di) as f32 + 0.1 + 0.8 * hache(ci, cj, g);
            let gy = (j + dj) as f32 + 0.1 + 0.8 * hache(ci, cj, g + 1);
            let d = ((gx - px) * (gx - px) + (gy - py) * (gy - py)).sqrt();
            if d < a {
                (b, a, id) = (a, d, cj * 4096 + ci);
            } else if d < b {
                b = d;
            }
        }
    }
    (a, b, id)
}

/// Une pierre, une brique, une planche : distance (part du rang) à son bord, place (−1 à 1) et rang.
pub struct Piece {
    pub d: f32,
    pub a: f32,
    pub b: f32,
    pub id: i32,
}

impl Piece {
    /// Tirage `k` propre à la pièce.
    pub fn t(&self, k: i32) -> f32 {
        hache(self.id, k, 77)
    }
}

/// Pierres irrégulières, `n` par rang et `m` rangs ; `jeu` : leur désordre. La norme 4 les donne équarries à la main,
/// ni rectangles parfaits ni galets.
pub fn pierres(x: f32, y: f32, n: i32, m: i32, jeu: f32, g: u32) -> Piece {
    let (px, py) = (x * n as f32, y * m as f32);
    let (i, j) = (px.floor() as i32, py.floor() as i32);
    let (mut a, mut b) = (9.0f32, 9.0f32);
    let mut p = Piece { d: 0.0, a: 0.0, b: 0.0, id: 0 };
    for dj in -2..=2 {
        for di in -2..=2 {
            let (ci, cj) = ((i + di).rem_euclid(n), (j + dj).rem_euclid(m));
            let gx = (i + di) as f32 + 0.25 + 0.5 * (cj % 2) as f32 + jeu * (hache(ci, cj, g) - 0.5);
            let gy = (j + dj) as f32 + 0.5 + 0.55 * jeu * (hache(ci, cj, g + 1) - 0.5);
            // Plus ou moins grosses.
            let t = 0.86 + 0.28 * hache(ci, cj, g + 2);
            let (dx, dy) = ((px - gx) / t, (py - gy) / t);
            let d = (dx * dx * dx * dx + dy * dy * dy * dy).sqrt().sqrt();
            if d < a {
                (b, a) = (a, d);
                p = Piece { d: 0.0, a: dx, b: dy, id: cj * 512 + ci };
            } else if d < b {
                b = d;
            }
        }
    }
    Piece { d: (b - a) * 0.5, ..p }
}

/// Briques, planches, blocs taillés : `n` par rang, `m` rangs, `decale` d'un rang à l'autre (part d'une pièce). Distance
/// au bord en mètres, pour une répétition de `cote` mètres.
pub fn rangs(x: f32, y: f32, n: i32, m: i32, decale: f32, cote: f32) -> Piece {
    let py = y * m as f32;
    let j = py.floor();
    let px = x * n as f32 + decale * j;
    let i = px.floor();
    let (u, v) = (px - i, py - j);
    let d = (u.min(1.0 - u) * cote / n as f32).min(v.min(1.0 - v) * cote / m as f32);
    // Le décalage d'un tour complet retombe sur la même pièce.
    let tours = (i as i32).rem_euclid(n);
    Piece { d, a: 2.0 * u - 1.0, b: 2.0 * v - 1.0, id: (j as i32).rem_euclid(m) * 512 + tours }
}

/// Cassure d'une pierre : éclats en facettes adoucies, creux, grain ; à peu près de −3 à 3.
pub fn cassure(x: f32, y: f32, g: u32) -> f32 {
    let t = 2.6 * bruit(x, y, 11, 17, g) + 1.3 * bruit(x, y, 23, 41, g + 1) + 0.5 * bruit(x, y, 51, 90, g + 2);
    let marche = t.floor() + doux(0.15, 0.85, t - t.floor());
    let usee = doux(-0.3, 0.3, bruit(x, y, 13, 19, g + 7));
    let creux = 0.9 * (1.0 - (3.0 * bruit(x, y, 9, 21, g + 8).abs()).min(1.0));
    mel(t, marche, 0.55 * usee) - creux * (1.0 - usee) + 0.75 * fbm(x, y, 60, 4, g + 3)
}

/// Fentes fines et tortueuses, 1 au fond ; `n` : plaques par côté, `l` : largeur.
pub fn fentes(x: f32, y: f32, n: i32, l: f32, g: u32) -> f32 {
    let (u, v) = (tour(x + 0.030 * fbm(x, y, 3 * n / 2, 4, g + 5)), tour(y + 0.030 * fbm(x, y, 3 * n / 2, 4, g + 10)));
    let (a, b, _) = cellules(u, v, n, g);
    1.0 - doux(0.0, l, b - a)
}

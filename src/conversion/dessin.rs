//! Matières que le projet dessine lui-même (B-02, E-01) : ferronneries, feuillages, vitrail,
//! inscriptions. Une toile suréchantillonnée, des formes peintes l'une sur l'autre, puis une
//! réduction à [`COTE`] pixels. Tout est calculé : même image à chaque conversion.

use std::f64::consts::PI;

use skrifa::instance::{LocationRef, Size};
use skrifa::outline::{DrawSettings, OutlinePen};
use skrifa::{FontRef, MetadataProvider};

/// Côté d'une couche (px).
pub const COTE: usize = 512;
/// Points de la toile par pixel, dans chaque sens.
const SUR: usize = 3;

/// Une couche en cours de fabrication : RGB linéaire et opacité, ligne 0 en haut.
pub type Couche = Vec<[f32; 4]>;

/// sRGB (0 à 1) → linéaire.
pub fn lineaire(x: f32) -> f32 {
    if x <= 0.040_45 { x / 12.92 } else { ((x + 0.055) / 1.055).powf(2.4) }
}

/// Linéaire → sRGB (0 à 1).
pub fn srgb(x: f32) -> f32 {
    let x = x.clamp(0.0, 1.0);
    if x <= 0.003_130_8 { x * 12.92 } else { 1.055 * x.powf(1.0 / 2.4) - 0.055 }
}

/// Tirages reproductibles (splitmix64).
pub struct Alea(u64);

impl Alea {
    pub fn new(graine: u64) -> Alea {
        Alea(graine)
    }

    fn suivant(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut x = self.0;
        x = (x ^ (x >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        x = (x ^ (x >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        x ^ (x >> 31)
    }

    /// Dans [0, 1[.
    pub fn uniforme(&mut self) -> f64 {
        (self.suivant() >> 11) as f64 / (1u64 << 53) as f64
    }

    /// Loi normale centrée réduite (Box-Muller).
    pub fn normale(&mut self) -> f64 {
        let r = (-2.0 * (1.0 - self.uniforme()).ln()).sqrt();
        r * (2.0 * PI * self.uniforme()).cos()
    }

    /// Un élément d'une liste non vide.
    pub fn choisir<T: Copy>(&mut self, l: &[T]) -> T {
        l[(self.uniforme() * l.len() as f64) as usize % l.len()]
    }
}

/// Toile où l'on peint : x de 0 à 1 vers la droite, y de 0 à `rapport` vers le bas ; couleurs sRGB.
struct Toile {
    rapport: f64,
    px: Vec<[f32; 4]>,
}

impl Toile {
    fn new(rapport: f64, fond: [f32; 4]) -> Toile {
        Toile { rapport, px: vec![fond; (COTE * SUR).pow(2)] }
    }

    /// Peint `c` partout où `dedans` le dit, dans la boîte (x0, y0, x1, y1).
    fn peindre(&mut self, [x0, y0, x1, y1]: [f64; 4], c: [f32; 4], dedans: impl Fn(f64, f64) -> bool) {
        let n = (COTE * SUR) as f64;
        let borne = |v: f64| v.clamp(0.0, n) as usize;
        let (i0, i1) = (borne((x0 * n).floor()), borne((x1 * n).ceil()));
        let (j0, j1) = (borne((y0 / self.rapport * n).floor()), borne((y1 / self.rapport * n).ceil()));
        for j in j0..j1 {
            let y = (j as f64 + 0.5) / n * self.rapport;
            for i in i0..i1 {
                if dedans((i as f64 + 0.5) / n, y) {
                    self.px[j * COTE * SUR + i] = c;
                }
            }
        }
    }

    fn rectangle(&mut self, b: [f64; 4], c: [f32; 4]) {
        self.peindre(b, c, |x, y| x >= b[0] && x <= b[2] && y >= b[1] && y <= b[3]);
    }

    /// Ellipse de centre (cx, cy) et de demi-axes (rx, ry), pleine si `trait_` est nul.
    fn ellipse(&mut self, [cx, cy]: [f64; 2], [rx, ry]: [f64; 2], trait_: f64, c: [f32; 4]) {
        let e = trait_ / 2.0;
        self.peindre([cx - rx - e, cy - ry - e, cx + rx + e, cy + ry + e], c, |x, y| {
            let d = |a: f64, b: f64| ((x - cx) / a).powi(2) + ((y - cy) / b).powi(2);
            d(rx + e, ry + e) <= 1.0 && (trait_ <= 0.0 || d(rx - e, ry - e) >= 1.0)
        });
    }

    fn polygone(&mut self, p: &[[f64; 2]], c: [f32; 4]) {
        let b = p.iter().fold([f64::MAX, f64::MAX, f64::MIN, f64::MIN], |b, q| {
            [b[0].min(q[0]), b[1].min(q[1]), b[2].max(q[0]), b[3].max(q[1])]
        });
        self.peindre(b, c, |x, y| {
            let mut r = false;
            for (k, a) in p.iter().enumerate() {
                let q = p[(k + 1) % p.len()];
                if (a[1] > y) != (q[1] > y) && x < (q[0] - a[0]) * (y - a[1]) / (q[1] - a[1]) + a[0] {
                    r = !r;
                }
            }
            r
        });
    }

    /// Ligne brisée d'épaisseur `e`, bouts ronds.
    fn trace(&mut self, p: &[[f64; 2]], e: f64, c: [f32; 4]) {
        for w in p.windows(2) {
            let (a, b, r) = (w[0], w[1], e / 2.0);
            let bte = [a[0].min(b[0]) - r, a[1].min(b[1]) - r, a[0].max(b[0]) + r, a[1].max(b[1]) + r];
            let (dx, dy) = (b[0] - a[0], b[1] - a[1]);
            let l2 = (dx * dx + dy * dy).max(1e-12);
            self.peindre(bte, c, |x, y| {
                let t = (((x - a[0]) * dx + (y - a[1]) * dy) / l2).clamp(0.0, 1.0);
                (x - a[0] - t * dx).hypot(y - a[1] - t * dy) <= r
            });
        }
    }

    /// Réduit à [`COTE`] pixels : couleurs linéaires × `gain`, `fond` (sRGB) là où rien n'est peint.
    fn reduire(&self, gain: f32, fond: [f32; 3]) -> Couche {
        let mut o = Vec::with_capacity(COTE * COTE);
        for j in 0..COTE {
            for i in 0..COTE {
                let mut s = [0.0f32; 4];
                for b in 0..SUR {
                    for a in 0..SUR {
                        let p = self.px[(j * SUR + b) * COTE * SUR + i * SUR + a];
                        for (t, v) in s.iter_mut().zip([p[0] * p[3], p[1] * p[3], p[2] * p[3], p[3]]) {
                            *t += v;
                        }
                    }
                }
                let c: [f32; 3] = if s[3] > 0.05 { std::array::from_fn(|k| s[k] / s[3]) } else { fond };
                let l = c.map(|v| lineaire(v) * gain);
                o.push([l[0], l[1], l[2], s[3] / (SUR * SUR) as f32]);
            }
        }
        o
    }
}

const VIDE: [f32; 4] = [0.0; 4];
/// Peint en blanc : la teinte vient du jeu.
const PLEIN: [f32; 4] = [1.0; 4];

/// Métal ou bois découpé, d'une seule teinte (0,4 : le shader divise par 0,4).
fn decoupe(rapport: f64, dessin: impl FnOnce(&mut Toile)) -> Couche {
    let mut t = Toile::new(rapport, VIDE);
    dessin(&mut t);
    t.reduire(0.4, [1.0; 3])
}

/// Garde-corps en fonte d'un balcon d'immeuble : motif de 0,5 m de large sur 1 m de haut.
pub fn ferronnerie() -> Couche {
    decoupe(2.0, |t| {
        let e = 1.0 / 34.0;
        for (y, k) in [(0.06, 1.9), (0.24, 1.0), (1.72, 1.0), (1.93, 1.5)] {
            t.rectangle([0.0, y - e * k / 1.4, 1.0, y + e * k / 1.4], PLEIN);
        }
        for x in [0.0, 0.5, 1.0] {
            t.rectangle([x - e * 0.6, 0.06, x + e * 0.6, 1.94], PLEIN);
        }
        for x in [0.25, 0.75] {
            for (y, sens) in [(0.66, 1.0), (1.32, -1.0)] {
                let volute: Vec<[f64; 2]> = (0..60)
                    .map(|k| {
                        let u = f64::from(k) / 59.0;
                        let (a, r) = (sens * (PI / 2.0 + u * 3.2 * PI), 0.19 * (1.0 - 0.82 * u));
                        [x + r * a.cos(), y + r * a.sin()]
                    })
                    .collect();
                t.trace(&volute, e, PLEIN);
            }
            t.ellipse([x, 0.99], [0.05; 2], 0.0, PLEIN);
            for s in [-0.2, 0.2] {
                t.trace(&[[x + s, 0.32], [x, 0.99], [x + s, 1.66]], e * 0.8, PLEIN);
            }
        }
        for k in 0..8 {
            t.ellipse([(f64::from(k) + 0.5) / 8.0, 0.15], [0.035; 2], e * 0.6, PLEIN);
        }
    })
}

/// Barreaux droits et leurs lisses : 0,5 m sur 1 m.
pub fn barreaux() -> Couche {
    decoupe(2.0, |t| {
        let e = 1.0 / 40.0;
        t.rectangle([0.0, 0.0, 1.0, e * 2.2], PLEIN);
        t.rectangle([0.0, 1.86, 1.0, 1.86 + e * 1.6], PLEIN);
        for k in 0..5 {
            let x = (f64::from(k) + 0.5) / 5.0;
            t.rectangle([x - e * 0.7, 0.0, x + e * 0.7, 2.0], PLEIN);
        }
    })
}

/// Grillage à mailles en losange : 1 m de côté.
pub fn grillage() -> Couche {
    decoupe(1.0, |t| {
        for k in -10..=20 {
            let x = f64::from(k) / 10.0;
            t.trace(&[[x, 0.0], [x + 1.0, 1.0]], 1.0 / 90.0, PLEIN);
            t.trace(&[[x, 0.0], [x - 1.0, 1.0]], 1.0 / 90.0, PLEIN);
        }
    })
}

/// Frise créole en tôle découpée : 0,5 m de large, 0,25 m de haut.
pub fn lambrequin() -> Couche {
    decoupe(0.5, |t| {
        t.rectangle([0.0, 0.0, 1.0, 0.11], PLEIN);
        let r = 0.125;
        for k in 0..4 {
            let c = (f64::from(k) + 0.5) / 4.0;
            let pan = [[c - r, 0.1], [c + r, 0.1], [c + r * 0.75, 0.275], [c, 0.485], [c - r * 0.75, 0.275]];
            t.polygone(&pan, PLEIN);
        }
        for k in 0..4 {
            let c = (f64::from(k) + 0.5) / 4.0;
            t.ellipse([c, 0.18], [r * 0.33; 2], 0.0, VIDE);
            t.polygone(&[[c, 0.28], [c + r * 0.2, 0.33], [c, 0.4], [c - r * 0.2, 0.33]], VIDE);
            for x in [c - r, c + r] {
                t.ellipse([x, 0.15], [r * 0.22; 2], 0.0, VIDE);
            }
        }
    })
}

/// Balcon de chalet en planches découpées : 0,6 m sur 1 m, quatre planches.
pub fn balustre() -> Couche {
    decoupe(2.0, |t| {
        for k in 0..4 {
            let k = f64::from(k);
            t.rectangle([(k + 0.06) / 4.0, 0.0, (k + 0.94) / 4.0, 2.0], PLEIN);
        }
        for k in 0..=4 {
            for (y, q) in [(0.64, 0.30), (1.0, 0.22), (1.36, 0.30)] {
                t.ellipse([f64::from(k) / 4.0, y], [q / 4.0, q * 0.3], 0.0, VIDE);
            }
        }
        t.rectangle([0.0, 0.0, 1.0, 0.14], PLEIN);
        t.rectangle([0.0, 1.86, 1.0, 2.0], PLEIN);
    })
}

/// Cadran d'horloge : cercle, douze traits, deux aiguilles.
pub fn horloge() -> Couche {
    decoupe(1.0, |t| {
        t.ellipse([0.5; 2], [0.46; 2], 0.06, PLEIN);
        let vers = |a: f64, r: f64| [0.5 + a.cos() * r, 0.5 + a.sin() * r];
        for k in 0..12 {
            let a = f64::from(k) * PI / 6.0;
            t.trace(&[vers(a, 0.33), vers(a, 0.41)], 1.0 / 32.0, PLEIN);
        }
        t.trace(&[[0.5; 2], vers(-2.2, 0.22)], 1.0 / 26.0, PLEIN);
        t.trace(&[[0.5; 2], vers(0.35, 0.32)], 1.0 / 40.0, PLEIN);
    })
}

/// Couleur sRGB d'octets, assombrie ou éclaircie.
fn teinte([r, v, b]: [u8; 3], k: f64) -> [f32; 4] {
    let c = |x: u8| (f64::from(x) / 255.0 * k).clamp(0.0, 1.0) as f32;
    [c(r), c(v), c(b), 1.0]
}

/// Massif de `n` feuilles lobées, du fond sombre vers l'avant clair ; `taille` en part du côté.
pub fn feuillage(graine: u64, n: usize, teintes: &[[u8; 3]], taille: f64) -> Couche {
    let mut r = Alea::new(graine);
    let mut t = Toile::new(1.0, VIDE);
    // Rayon de la feuille selon l'angle depuis sa pointe, une moitié puis l'autre.
    let lobes = [(0.0, 1.0), (0.55, 0.55), (1.0, 0.85), (1.7, 0.5), (2.35, 0.72), (PI, 0.28)];
    for k in 0..n {
        let p = k as f64 / n as f64;
        let (q, b) = (r.uniforme().sqrt() * 0.43, r.uniforme() * 2.0 * PI);
        let (x, y, a) = (0.5 + q * b.cos(), 0.5 + q * b.sin(), PI / 2.0 + r.normale() * 0.8);
        let s = taille * (0.7 + 0.6 * r.uniforme());
        let couleur = r.choisir(teintes);
        let ton = (0.45 + 0.65 * p) * (0.85 + 0.3 * r.uniforme());
        let autre = lobes[1..5].iter().rev().map(|(b, q)| (2.0 * PI - b, *q));
        let bord: Vec<[f64; 2]> = lobes
            .iter()
            .copied()
            .chain(autre)
            .map(|(b, q)| [x + s * q * (a + b).cos(), y + s * q * (a + b).sin()])
            .collect();
        t.polygone(&bord, teinte(couleur, ton));
        let nervure = |d: f64| [x + s * d * a.cos(), y + s * d * a.sin()];
        t.trace(&[nervure(-0.25), nervure(0.85)], 1.0 / 512.0, teinte(couleur, ton * 1.35));
    }
    let fond = teinte(teintes[0], 0.6);
    t.reduire(0.4, [fond[0], fond[1], fond[2]])
}

/// Touffe d'herbes folles, brins courbes partant du bas.
pub fn touffe() -> Couche {
    let mut r = Alea::new(41);
    let mut t = Toile::new(1.0, VIDE);
    let teintes = [[112, 118, 58], [92, 108, 50], [140, 132, 78], [78, 94, 44]];
    for k in 0..230 {
        let x = 0.04 + 0.92 * r.uniforme();
        let h = (0.29 + 0.6 * r.uniforme()) * (1.0 - 0.55 * (2.0 * x - 1.0).powi(2));
        let pente = r.normale() * 0.127;
        let e = 0.005 + 0.005 * r.uniforme();
        let brin = |s: f64, d: f64| [x + pente * s * s + d * e * (1.0 - s), 1.0 - h * s];
        let pas = |i: i32| f64::from(i) / 7.0;
        let bord: Vec<[f64; 2]> =
            (0..8).map(|i| brin(pas(i), -1.0)).chain((0..8).rev().map(|i| brin(pas(i), 1.0))).collect();
        t.polygone(&bord, teinte(teintes[k % 4], 0.55 + 0.55 * k as f64 / 230.0));
    }
    t.reduire(0.4, [0.38, 0.42, 0.2])
}

/// Vitrail : losanges plombés, bordure et médaillon, 1 m sur 2 m.
pub fn vitrail() -> Couche {
    let mut r = Alea::new(7);
    let plomb = teinte([12, 12, 14], 1.0);
    let mut t = Toile::new(2.0, plomb);
    let verres =
        [[38, 62, 128], [140, 34, 40], [190, 142, 50], [52, 104, 74], [92, 120, 160], [150, 150, 140], [70, 52, 110]];
    let pas = 0.2;
    for i in -1i32..12 {
        for k in -1..7 {
            let (cx, cy) = (f64::from(k) * pas + f64::from(i.rem_euclid(2)) * pas / 2.0, f64::from(i) * pas);
            let (rx, ry) = (pas * 0.47, pas * 0.94);
            let c = teinte(r.choisir(&verres), 0.55 + 0.7 * r.uniforme());
            t.polygone(&[[cx, cy - ry], [cx + rx, cy], [cx, cy + ry], [cx - rx, cy]], c);
        }
    }
    let b = 1.0 / 14.0;
    for cote in [[0.0, 0.0, 1.0, b], [0.0, 2.0 - b, 1.0, 2.0], [0.0, 0.0, b, 2.0], [1.0 - b, 0.0, 1.0, 2.0]] {
        t.rectangle(cote, teinte([24, 40, 92], 1.0));
    }
    for k in 0..26 {
        let c = teinte(if k % 2 == 1 { [150, 40, 40] } else { [190, 150, 60] }, 1.0);
        let (y0, y1) = (f64::from(k) / 13.0, (f64::from(k) + 0.8) / 13.0);
        t.rectangle([0.003, y0, b - 0.004, y1], c);
        t.rectangle([1.0 - b + 0.004, y0, 0.997, y1], c);
    }
    for (d, c) in [(0.26, [180, 140, 60]), (0.20, [48, 70, 140])] {
        t.ellipse([0.5, 0.66], [d; 2], 0.0, teinte(c, 1.0));
        t.ellipse([0.5, 0.66], [d; 2], 0.012, plomb);
    }
    t.reduire(0.4, [0.0; 3])
}

/// Hauteur d'une ligne d'inscriptions dans sa couche (px), et marge autour du texte.
pub const LIGNE: usize = 64;
/// Voir [`LIGNE`].
pub const MARGE: usize = 4;

/// Contours d'un texte, courbes redressées en segments : (x, y), y vers le haut.
#[derive(Default)]
struct Contours {
    x: f64,
    segments: Vec<[[f64; 2]; 2]>,
    debut: [f64; 2],
    ici: [f64; 2],
}

impl Contours {
    fn vers(&mut self, p: [f64; 2]) {
        self.segments.push([self.ici, p]);
        self.ici = p;
    }

    fn point(&self, x: f32, y: f32) -> [f64; 2] {
        [self.x + f64::from(x), f64::from(y)]
    }

    /// Courbe de Bézier de points de contrôle `p` (le premier : la position courante).
    fn courbe<const N: usize>(&mut self, p: [[f64; 2]; N]) {
        const PARTS: usize = 12;
        for k in 1..=PARTS {
            let t = k as f64 / PARTS as f64;
            let mut q = p;
            for n in (1..N).rev() {
                for i in 0..n {
                    q[i] = [0, 1].map(|c| q[i][c] + (q[i + 1][c] - q[i][c]) * t);
                }
            }
            self.vers(q[0]);
        }
    }
}

impl OutlinePen for Contours {
    fn move_to(&mut self, x: f32, y: f32) {
        self.debut = self.point(x, y);
        self.ici = self.debut;
    }

    fn line_to(&mut self, x: f32, y: f32) {
        self.vers(self.point(x, y));
    }

    fn quad_to(&mut self, cx0: f32, cy0: f32, x: f32, y: f32) {
        self.courbe([self.ici, self.point(cx0, cy0), self.point(x, y)]);
    }

    fn curve_to(&mut self, cx0: f32, cy0: f32, cx1: f32, cy1: f32, x: f32, y: f32) {
        self.courbe([self.ici, self.point(cx0, cy0), self.point(cx1, cy1), self.point(x, y)]);
    }

    fn close(&mut self) {
        self.vers(self.debut);
    }
}

/// Contours d'un texte au corps 200, lettres espacées de 0,12 corps.
fn contours(police: &FontRef, texte: &str) -> Result<Contours, String> {
    const CORPS: f32 = 200.0;
    let (taille, position) = (Size::new(CORPS), LocationRef::default());
    let (lettres, dessins) = (police.charmap(), police.outline_glyphs());
    let chasses = police.glyph_metrics(taille, position);
    let mut o = Contours::default();
    for c in texte.chars() {
        let g = lettres.map(c).ok_or_else(|| format!("« {c} » absent de la police"))?;
        if let Some(d) = dessins.get(g) {
            d.draw(DrawSettings::unhinted(taille, position), &mut o).map_err(|e| format!("« {c} » : {e}"))?;
        }
        o.x += f64::from(chasses.advance_width(g).unwrap_or(CORPS / 2.0) + CORPS * 0.12);
    }
    Ok(o)
}

/// Texte rasterisé, rogné au plus juste : largeur, hauteur, couverture (0 à 255). Quatre lignes de
/// balayage par pixel, règle de l'enroulement non nul (une police superpose parfois ses contours).
fn rasteriser(police: &FontRef, texte: &str) -> Result<(usize, usize, Vec<u8>), String> {
    const LIGNES: usize = 4;
    let s = contours(police, texte)?.segments;
    let b = s.iter().flatten().fold([f64::MAX, f64::MAX, f64::MIN, f64::MIN], |b, p| {
        [b[0].min(p[0]), b[1].min(p[1]), b[2].max(p[0]), b[3].max(p[1])]
    });
    if b[2] <= b[0] || b[3] <= b[1] {
        return Err(format!("« {texte} » : rien à dessiner"));
    }
    let (l, h) = ((b[2] - b[0]).ceil() as usize, (b[3] - b[1]).ceil() as usize);
    let mut couverture = vec![0.0f64; l * h];
    for j in 0..h * LIGNES {
        let y = b[3] - (j as f64 + 0.5) / LIGNES as f64;
        let mut passages: Vec<(f64, i32)> = s
            .iter()
            .filter(|[a, c]| (a[1] > y) != (c[1] > y))
            .map(|[a, c]| {
                let x = a[0] + (c[0] - a[0]) * (y - a[1]) / (c[1] - a[1]);
                (x - b[0], if c[1] > a[1] { 1 } else { -1 })
            })
            .collect();
        passages.sort_by(|p, q| p.0.total_cmp(&q.0));
        let mut tours = 0;
        for w in passages.windows(2) {
            tours += w[0].1;
            if tours == 0 {
                continue;
            }
            for i in w[0].0 as usize..(w[1].0.ceil() as usize).min(l) {
                let part = (w[1].0.min(i as f64 + 1.0) - w[0].0.max(i as f64)).max(0.0);
                couverture[j / LIGNES * l + i] += part / LIGNES as f64;
            }
        }
    }
    Ok((l, h, couverture.iter().map(|v| (v * 255.0).round().clamp(0.0, 255.0) as u8).collect()))
}

/// Couche d'inscriptions : une par ligne de [`LIGNE`] pixels, étirée sur toute la largeur (le
/// client lui rend ses proportions).
pub fn inscriptions(lignes: &[(&FontRef, &str)]) -> Result<Couche, String> {
    let mut o = vec![[0.4, 0.4, 0.4, 0.0]; COTE * COTE];
    for (rang, (police, texte)) in lignes.iter().enumerate().take(COTE / LIGNE) {
        let (l, h, px) = rasteriser(police, texte)?;
        let (cl, ch) = (COTE - 2 * MARGE, LIGNE - 2 * MARGE);
        for j in 0..ch {
            for i in 0..cl {
                // Moyenne des points du texte que couvre ce pixel.
                let (x0, x1) = (i * l / cl, ((i + 1) * l).div_ceil(cl).min(l));
                let (y0, y1) = (j * h / ch, ((j + 1) * h).div_ceil(ch).min(h));
                let s: u32 = (y0..y1).flat_map(|y| (x0..x1).map(move |x| y * l + x)).map(|k| u32::from(px[k])).sum();
                let n = ((x1 - x0) * (y1 - y0)).max(1) as f32;
                o[(rang * LIGNE + MARGE + j) * COTE + MARGE + i][3] = s as f32 / n / 255.0;
            }
        }
    }
    Ok(o)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn couverture(c: &Couche) -> f32 {
        c.iter().map(|p| p[3]).sum::<f32>() / c.len() as f32
    }

    #[test]
    fn decoupes_ajourees() {
        for (nom, c, mini, maxi) in [
            ("ferronnerie", ferronnerie(), 0.15, 0.6),
            ("barreaux", barreaux(), 0.1, 0.4),
            ("grillage", grillage(), 0.1, 0.4),
            ("lambrequin", lambrequin(), 0.4, 0.8),
            ("balustre", balustre(), 0.6, 0.95),
            ("horloge", horloge(), 0.1, 0.4),
            ("touffe", touffe(), 0.15, 0.9),
        ] {
            let k = couverture(&c);
            assert_eq!(c.len(), COTE * COTE);
            assert!((mini..maxi).contains(&k), "{nom} : {k}");
        }
    }

    #[test]
    fn feuillage_reproductible() {
        let f = || feuillage(3, 40, &[[58, 84, 34], [72, 98, 40]], 0.04);
        assert_eq!(f(), f());
        // Vert là où il y a des feuilles, et le même fond ailleurs : pas de liseré noir.
        assert!(f().iter().all(|p| p[1] > p[2]));
    }

    #[test]
    fn vitrail_opaque_et_colore() {
        let v = vitrail();
        assert!(v.iter().all(|p| (p[3] - 1.0).abs() < 1e-6));
        assert!(v.iter().any(|p| p[0] > 2.0 * p[2]) && v.iter().any(|p| p[2] > 2.0 * p[0]));
    }

    #[test]
    fn couleurs_aller_retour() {
        for k in 0..=20u8 {
            let x = f32::from(k) / 20.0;
            assert!((srgb(lineaire(x)) - x).abs() < 1e-4);
        }
    }
}

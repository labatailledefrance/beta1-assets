//! D'une fonction qui dit la hauteur, la couleur et la rugosité d'un point, les textures d'une couche : relief et creux
//! viennent de la même hauteur que la couleur, ils tombent donc toujours juste.
use crate::conversion::dessin::COTE;

/// Échantillons par pixel et par côté.
const FIN: usize = 2;
/// Points par côté.
pub const N: usize = COTE * FIN;

/// Un point d'une matière : hauteur (m), couleur (relative, sa moyenne est ramenée à 1), rugosité.
#[derive(Clone, Copy)]
pub struct Point {
    pub h: f32,
    pub c: [f32; 3],
    pub r: f32,
}

/// Une matière : côté d'une répétition (m) et sa fonction, sur le carré [0, 1[, y vers le bas.
pub struct Matiere {
    pub nom: &'static str,
    pub cote: f32,
    pub f: fn(f32, f32) -> Point,
}

/// Textures d'une couche : couleur (moyenne 1), normale (+y vers le haut), rugosité, creux (1 : ouvert au ciel).
pub struct Carte {
    pub c: Vec<[f32; 3]>,
    pub n: Vec<[f32; 3]>,
    pub r: Vec<f32>,
    pub o: Vec<f32>,
}

/// Flou d'une image qui se répète : quatre passes de boîte de rayon `r`.
pub fn flou(v: &[f32], r: usize) -> Vec<f32> {
    let passe = |v: &[f32]| {
        let mut o = vec![0.0; N * N];
        for j in 0..N {
            let l = &v[j * N..(j + 1) * N];
            let mut s: f32 = (0..2 * r + 1).map(|i| l[(i + N - r) % N]).sum();
            for i in 0..N {
                o[i * N + j] = s / (2 * r + 1) as f32;
                s += l[(i + r + 1) % N] - l[(i + N - r) % N];
            }
        }
        o
    };
    passe(&passe(&passe(&passe(v))))
}

/// Moyenne des échantillons de chaque pixel.
fn reduire<const K: usize>(v: impl Fn(usize) -> [f32; K]) -> Vec<[f32; K]> {
    (0..COTE * COTE)
        .map(|k| {
            let (i, j) = (k % COTE * FIN, k / COTE * FIN);
            let mut s = [0.0; K];
            for b in 0..FIN {
                for a in 0..FIN {
                    let e = v((j + b) * N + i + a);
                    for z in 0..K {
                        s[z] += e[z] / (FIN * FIN) as f32;
                    }
                }
            }
            s
        })
        .collect()
}

/// Les points d'une matière, ligne par ligne.
pub fn points(m: &Matiere) -> Vec<Point> {
    (0..N * N).map(|k| (m.f)(((k % N) as f32 + 0.5) / N as f32, ((k / N) as f32 + 0.5) / N as f32)).collect()
}

/// Textures d'une couche dont voici les points et le côté d'une répétition (m).
pub fn composer(p: &[Point], cote: f32) -> Carte {
    let h: Vec<f32> = p.iter().map(|q| q.h).collect();
    let pas = cote / N as f32;
    // Creux : ce qui est plus bas que ses alentours voit moins de ciel, à trois échelles.
    let mut o = vec![1.0f32; N * N];
    for r in [3usize, 9, 27] {
        let f = flou(&h, r);
        for k in 0..N * N {
            o[k] *= 1.0 - (1.5 * (f[k] - h[k]).max(0.0) / (r as f32 * pas)).min(0.45);
        }
    }
    let g = |a: usize, b: usize| h[b % N * N + a % N];
    let pente = reduire(|k| {
        let (i, j) = (k % N, k / N);
        [(g(i + 1, j) - g(i + N - 1, j)) / (2.0 * pas), (g(i, j + 1) - g(i, j + N - 1)) / (2.0 * pas)]
    });
    let n = pente
        .iter()
        .map(|[x, y]| {
            let l = (x * x + y * y + 1.0).sqrt();
            [-x / l, y / l, 1.0 / l]
        })
        .collect();
    let mut c = reduire(|k| p[k].c.map(|v| v.max(0.0)));
    let moyenne: [f32; 3] = std::array::from_fn(|z| c.iter().map(|t| t[z]).sum::<f32>() / c.len() as f32);
    c.iter_mut().for_each(|t| (0..3).for_each(|z| t[z] /= moyenne[z].max(1e-4)));
    let ro = reduire(|k| [p[k].r, o[k]]);
    Carte { c, n, r: ro.iter().map(|v| v[0].clamp(0.05, 1.0)).collect(), o: ro.iter().map(|v| v[1]).collect() }
}

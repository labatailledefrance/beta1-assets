//! Matières des bâtiments vus de près (`matieres.p24m`, B-02, E-01) : couleur et relief de 512 px.
//!
//! Même règle que le grain (`batiments.p24t`) : chaque texel vaut 0,4 × (texel / moyenne), la
//! teinte vient du style régional. Les photos sont de Poly Haven (CC0) ; les grandes taches y
//! sont effacées, ce sont elles qui trahissent la répétition sur un grand mur. Le reste est
//! dessiné ici et dans [`super::dessin`].
//!
//! Format (petit-boutien) : `"P24M"`, u32 côté, u32 nombre d'opaques, u32 nombre d'ajourées, puis,
//! couche par couche et du plus grand niveau au plus petit (512 à 1 px), en blocs que lit le GPU :
//! couleurs des opaques (BC1, sRGB), reliefs des opaques (BC5 : x et y de la normale, +y vers le
//! haut de l'image), ajourées (BC3, sRGB, opacité). Compressé : 22 Mo au lieu de 100.

use std::f32::consts::PI;
use std::fs;
use std::path::Path;

use skrifa::FontRef;
use texpresso::{Format, Params};

use super::dessin::{self, Alea, COTE, Couche, lineaire, srgb};
use super::textures::{decoder, redimensionner};

/// Une photo : couleur et normales (OpenGL), en 1k.
struct Photo {
    /// Identifiant du manifeste ; ses fichiers sont `<base>.jpg` et `<base>_nor.jpg`.
    id: &'static str,
    couleur: &'static str,
    normales: &'static str,
    /// Part gardée de la saturation, puis contraste.
    sat: f32,
    contraste: f32,
    /// Taches effacées : leur taille (part du côté) et la force du gommage.
    taches: Option<(f64, f32)>,
    /// Bande gardée (premier rang, hauteur, en 1/1024) : un nombre entier de rangs de tuiles.
    rangs: Option<(usize, usize)>,
    /// Rangs de tuiles de la photo, prise un peu penchée : sa pente moyenne est retirée du relief.
    pente: Option<usize>,
}

const fn photo(id: &'static str, couleur: &'static str, normales: &'static str, sat: f32, contraste: f32) -> Photo {
    Photo { id, couleur, normales, sat, contraste, taches: None, rangs: None, pente: None }
}

const fn sans_taches(p: Photo, taille: f64, force: f32) -> Photo {
    Photo { taches: Some((taille, force)), ..p }
}

/// Matières prises d'une photo, dans l'ordre des couches : granite, pierre de taille, meulière,
/// moellon, brique, enduit, enduit usé, béton, béton lisse, bardage, planches, planches peintes,
/// tuile canal, tuile plate, tuile mécanique, ardoise, tôle, tôle rouillée, bac acier, gravier,
/// pavés, parpaings.
const PHOTOS: [Photo; 22] = [
    sans_taches(
        photo(
            "polyhaven-castle-wall-varriation",
            "castle_wall_varriation.jpg",
            "castle_wall_varriation_nor.jpg",
            0.35,
            0.85,
        ),
        0.12,
        0.7,
    ),
    sans_taches(
        photo("polyhaven-medieval-blocks-03", "medieval_blocks_03.jpg", "medieval_blocks_03_nor.jpg", 0.25, 0.55),
        0.07,
        0.85,
    ),
    photo("polyhaven-yellow-stone-wall", "yellow_stone_wall.jpg", "yellow_stone_wall_nor.jpg", 0.55, 0.95),
    sans_taches(
        photo(
            "polyhaven-white-sandstone-bricks-03",
            "white_sandstone_bricks_03.jpg",
            "white_sandstone_bricks_03_nor.jpg",
            0.4,
            0.9,
        ),
        0.12,
        0.8,
    ),
    sans_taches(photo("polyhaven-red-brick", "red_brick.jpg", "red_brick_nor.jpg", 0.45, 0.9), 0.12, 0.8),
    sans_taches(
        photo("polyhaven-plastered-wall-03", "plastered_wall_03.jpg", "plastered_wall_03_nor.jpg", 0.2, 0.8),
        0.10,
        0.6,
    ),
    photo(
        "polyhaven-worn-mossy-plasterwall",
        "worn_mossy_plasterwall.jpg",
        "worn_mossy_plasterwall_nor.jpg",
        0.35,
        0.75,
    ),
    sans_taches(
        photo("polyhaven-concrete-layers-02", "concrete_layers_02.jpg", "concrete_layers_02_nor.jpg", 0.2, 0.9),
        0.12,
        0.7,
    ),
    sans_taches(
        photo("polyhaven-concrete-wall-008", "concrete_wall_008.jpg", "concrete_wall_008_nor.jpg", 0.2, 0.9),
        0.10,
        0.7,
    ),
    photo("polyhaven-weathered-plank-siding", "weathered_plank_siding.jpg", "weathered_plank_siding_nor.jpg", 0.3, 0.8),
    photo("polyhaven-old-planks-02", "old_planks_02.jpg", "old_planks_02_nor.jpg", 0.35, 0.8),
    photo("polyhaven-white-planks-clean", "white_planks_clean.jpg", "white_planks_clean_nor.jpg", 0.2, 0.9),
    Photo {
        pente: Some(8),
        ..photo("polyhaven-clay-roof-tiles-02", "clay_roof_tiles_02.jpg", "clay_roof_tiles_02_nor.jpg", 0.55, 0.8)
    },
    Photo {
        pente: Some(12),
        ..sans_taches(
            photo("polyhaven-clay-roof-tiles-03", "clay_roof_tiles_03.jpg", "clay_roof_tiles_03_nor.jpg", 0.5, 0.9),
            0.12,
            0.7,
        )
    },
    Photo {
        rangs: Some((102, 907)),
        pente: Some(26),
        ..sans_taches(
            photo("polyhaven-ceramic-roof-01", "ceramic_roof_01.jpg", "ceramic_roof_01_nor.jpg", 0.5, 0.85),
            0.12,
            0.8,
        )
    },
    Photo {
        rangs: Some((102, 884)),
        pente: Some(11),
        ..sans_taches(
            photo("polyhaven-roof-slates-03", "roof_slates_03.jpg", "roof_slates_03_nor.jpg", 0.3, 0.9),
            0.10,
            0.9,
        )
    },
    photo("polyhaven-corrugated-iron", "corrugated_iron.jpg", "corrugated_iron_nor.jpg", 0.2, 0.9),
    photo("polyhaven-worn-corrugated-iron", "worn_corrugated_iron.jpg", "worn_corrugated_iron_nor.jpg", 0.6, 0.9),
    photo(
        "polyhaven-box-profile-metal-sheet",
        "box_profile_metal_sheet.jpg",
        "box_profile_metal_sheet_nor.jpg",
        0.15,
        0.8,
    ),
    sans_taches(
        photo("polyhaven-gravel-concrete-02", "gravel_concrete_02.jpg", "gravel_concrete_02_nor.jpg", 0.25, 0.9),
        0.08,
        0.9,
    ),
    sans_taches(
        photo(
            "polyhaven-patterned-cobblestone",
            "patterned_cobblestone.jpg",
            "patterned_cobblestone_nor.jpg",
            0.25,
            0.8,
        ),
        0.12,
        0.8,
    ),
    photo("polyhaven-concrete-block-wall", "concrete_block_wall.jpg", "concrete_block_wall_nor.jpg", 0.15, 0.7),
];

/// Matières dessinées, à la suite des photos : zinc, persienne, rideau de fer, panneau, peinture
/// unie, patine, verre, vitrail.
const DESSINEES: usize = 8;
/// Couches opaques.
pub const OPAQUES: usize = PHOTOS.len() + DESSINEES;
/// Couches ajourées : ferronnerie, barreaux, grillage, lambrequin, balustre, lierre, fleurs,
/// touffe, horloge, deux couches d'inscriptions.
pub const AJOUREES: usize = 11;

/// Polices des inscriptions : (id du manifeste, fichier), à empattements puis bâton.
const POLICES: [(&str, &str); 2] = [("oldstandardtt", "OldStandard-Bold.ttf"), ("anton", "Anton-Regular.ttf")];

/// Inscriptions, huit par couche, dans l'ordre attendu par le client : (rang de la police, texte).
const INSCRIPTIONS: [(usize, &str); 16] = [
    (0, "MAIRIE"),
    (0, "ÉCOLE"),
    (0, "LIBERTÉ · ÉGALITÉ · FRATERNITÉ"),
    (0, "BOULANGERIE"),
    (0, "CAFÉ DU COMMERCE"),
    (1, "SUPERMARCHÉ"),
    (1, "GYMNASE MUNICIPAL"),
    (0, "FILATURE"),
    (0, "À NOS MORTS"),
    (0, "1914 — 1918"),
    (1, "PHARMACIE"),
    (0, "BOUCHERIE"),
    (0, "ÉPICERIE"),
    (1, "TABAC · PRESSE"),
    (0, "COIFFURE"),
    (0, "HÔTEL DES VOYAGEURS"),
];

/// Fichiers lus (id du manifeste, nom).
pub fn entrees() -> Vec<(&'static str, &'static str)> {
    PHOTOS.iter().flat_map(|p| [(p.id, p.couleur), (p.id, p.normales)]).chain(POLICES).collect()
}

/// Relief : une normale par pixel, +y vers le haut de l'image.
type Relief = Vec<[f32; 3]>;

/// Flou gaussien d'une image qui se répète, d'écart type `s` (part du côté).
fn flou(v: &[f32], s: f64) -> Vec<f32> {
    let sigma = s * COTE as f64;
    let r = (3.0 * sigma) as usize;
    let mut k: Vec<f32> = (0..=2 * r).map(|i| (-0.5 * ((i as f64 - r as f64) / sigma).powi(2)).exp() as f32).collect();
    let total: f32 = k.iter().sum();
    k.iter_mut().for_each(|x| *x /= total);
    // Une passe par sens : la seconde lit la première, transposée.
    let passe = |v: &[f32]| {
        let mut o = vec![0.0f32; COTE * COTE];
        for j in 0..COTE {
            for i in 0..COTE {
                let mut t = 0.0;
                for (n, w) in k.iter().enumerate() {
                    t += w * v[j * COTE + (i + n + 4 * COTE - r) % COTE];
                }
                o[i * COTE + j] = t;
            }
        }
        o
    };
    passe(&passe(v))
}

/// Couleur d'une photo : 512 px, détail autour de la moyenne, taches effacées.
fn couleur(p: &Photo, racine: &Path) -> Result<Couche, String> {
    let px = charger(racine, p.id, p.couleur, p.rangs)?;
    let mut c: Couche = px
        .as_chunks::<3>()
        .0
        .iter()
        .map(|t| {
            let l = t.map(|x| lineaire(f32::from(x) / 255.0));
            [l[0], l[1], l[2], 1.0]
        })
        .collect();
    ramener(&mut c, p.sat, p.contraste);
    if let Some((taille, force)) = p.taches {
        let s: Vec<[f32; 3]> = c.iter().map(|t| [srgb(t[0]), srgb(t[1]), srgb(t[2])]).collect();
        let gris: Vec<f32> = s.iter().map(|t| (t[0] + t[1] + t[2]) / 3.0).collect();
        let moyenne = gris.iter().sum::<f32>() / gris.len() as f32;
        for ((t, s), b) in c.iter_mut().zip(&s).zip(flou(&gris, taille)) {
            let r = 1.0 + force * (moyenne / b.max(0.05) - 1.0);
            for (x, y) in t.iter_mut().zip(s) {
                *x = lineaire((y * r).clamp(0.0, 1.0));
            }
        }
    }
    Ok(c)
}

/// Ramène une couche à 0,4 × (texel / moyenne), saturation et contraste réduits.
fn ramener(c: &mut Couche, sat: f32, contraste: f32) {
    let n = c.len() as f32;
    let m: [f32; 3] = std::array::from_fn(|k| (c.iter().map(|t| t[k]).sum::<f32>() / n).max(1e-4));
    for t in c {
        let x: [f32; 3] = std::array::from_fn(|k| t[k] / m[k]);
        let g = (x[0] + x[1] + x[2]) / 3.0;
        for k in 0..3 {
            t[k] = 0.4 * (g + (x[k] - g) * sat).max(1e-3).powf(contraste);
        }
    }
}

/// Lit une photo, sa bande de rangs entiers seulement, en [`COTE`] pixels de côté.
fn charger(racine: &Path, id: &str, nom: &str, rangs: Option<(usize, usize)>) -> Result<Vec<u8>, String> {
    let (l, h, px) = decoder(&racine.join(id).join(nom))?;
    let (y0, hauteur) = rangs.map_or((0, h), |(y0, n)| (y0 * h / 1024, n * h / 1024));
    let bande = px.get(y0 * l * 3..(y0 + hauteur) * l * 3).ok_or_else(|| format!("{id}/{nom} : trop petite"))?;
    Ok(redimensionner(l, hauteur, bande, COTE))
}

fn normer(v: [f32; 3]) -> [f32; 3] {
    let l = (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt().max(1e-6);
    v.map(|x| x / l)
}

/// Relief d'une photo ; la pente moyenne d'un toit photographié de biais ferait des bandes d'une
/// répétition à l'autre : retirée, profil par profil, en gardant ce qui va plus vite qu'un rang.
fn relief(p: &Photo, racine: &Path) -> Result<Relief, String> {
    let px = charger(racine, p.id, p.normales, p.rangs)?;
    let mut v: Relief = px.as_chunks::<3>().0.iter().map(|t| t.map(|x| f32::from(x) / 127.5 - 1.0)).collect();
    if let Some(rangs) = p.pente {
        let r = (COTE / rangs * 2).max(3);
        for colonnes in [false, true] {
            let place = |a: usize, b: usize| if colonnes { b * COTE + a } else { a * COTE + b };
            for k in 0..2 {
                let profil: Vec<f32> =
                    (0..COTE).map(|a| (0..COTE).map(|b| v[place(a, b)][k]).sum::<f32>() / COTE as f32).collect();
                let moyenne = profil.iter().sum::<f32>() / COTE as f32;
                for a in 0..COTE {
                    let (mut s, mut t) = (0.0, 0.0);
                    for d in 0..=2 * r {
                        // Fenêtre de Hann, bords en miroir.
                        let w = 0.5 - 0.5 * (PI * d as f32 / r as f32).cos();
                        let i = (a + d).abs_diff(r);
                        let i = if i >= COTE { 2 * COTE - 2 - i } else { i };
                        (s, t) = (s + w * profil[i], t + w);
                    }
                    let ecart = s / t - moyenne;
                    for b in 0..COTE {
                        v[place(a, b)][k] -= ecart;
                    }
                }
            }
        }
    }
    Ok(v.into_iter().map(normer).collect())
}

/// Bruit qui se répète, `cel` cellules de côté et `octaves` : moyenne nulle, écart type 1.
fn bruit(r: &mut Alea, cel: usize, octaves: u32) -> Vec<f32> {
    let cubique = |x: f32| {
        let x = x.abs();
        if x < 1.0 {
            (1.5 * x - 2.5) * x * x + 1.0
        } else if x < 2.0 {
            ((-0.5 * x + 2.5) * x - 4.0) * x + 2.0
        } else {
            0.0
        }
    };
    let mut o = vec![0.0f32; COTE * COTE];
    for k in 0..octaves {
        let c = cel << k;
        let g: Vec<f32> = (0..c * c).map(|_| r.normale() as f32).collect();
        let force = 1.7f32.powi(-(k as i32));
        // Poids des quatre cellules voisines de chaque pixel, le même dans les deux sens.
        let poids: Vec<[(usize, f32); 4]> = (0..COTE)
            .map(|i| {
                let x = (i as f32 + 0.5) / COTE as f32 * c as f32 - 0.5;
                let b = x.floor();
                std::array::from_fn(|d| {
                    let q = b + d as f32 - 1.0;
                    ((q as i32).rem_euclid(c as i32) as usize, cubique(x - q))
                })
            })
            .collect();
        for (j, wj) in poids.iter().enumerate() {
            for (i, wi) in poids.iter().enumerate() {
                let s: f32 = wj.iter().map(|(b, v)| v * wi.iter().map(|(a, u)| u * g[b * c + a]).sum::<f32>()).sum();
                o[j * COTE + i] += force * s;
            }
        }
    }
    let n = o.len() as f32;
    let m = o.iter().sum::<f32>() / n;
    let e = (o.iter().map(|x| (x - m).powi(2)).sum::<f32>() / n).sqrt().max(1e-6);
    o.iter().map(|x| (x - m) / e).collect()
}

/// Matière dessinée : clarté et hauteur de chaque pixel, `force` du relief.
fn dessinee(
    clarte: impl Fn(usize, f32, f32) -> f32,
    hauteur: impl Fn(usize, f32, f32) -> f32,
    force: f32,
) -> (Couche, Relief) {
    let a = |f: &dyn Fn(usize, f32, f32) -> f32| -> Vec<f32> {
        (0..COTE * COTE).map(|k| f(k, (k % COTE) as f32 / COTE as f32, (k / COTE) as f32 / COTE as f32)).collect()
    };
    let mut c: Couche =
        a(&clarte).into_iter().map(|v| [v.clamp(0.1, 2.0); 3]).map(|v| [v[0], v[1], v[2], 1.0]).collect();
    ramener(&mut c, 1.0, 1.0);
    let h = a(&hauteur);
    let r = (0..COTE * COTE)
        .map(|k| {
            let (i, j) = (k % COTE, k / COTE);
            let (droite, gauche) = (j * COTE + (i + 1) % COTE, j * COTE + (i + COTE - 1) % COTE);
            let (dessous, dessus) = ((j + 1) % COTE * COTE + i, (j + COTE - 1) % COTE * COTE + i);
            normer([(h[gauche] - h[droite]) * force, (h[dessous] - h[dessus]) * force, 1.0])
        })
        .collect();
    (c, r)
}

/// Les matières dessinées, dans l'ordre de [`DESSINEES`].
fn dessinees() -> [(Couche, Relief); DESSINEES] {
    let mut r = Alea::new(7);
    let mut b = |cel, octaves| bruit(&mut r, cel, octaves);
    let cloche = |x: f32, e: f32| (-(x / e).powi(2)).exp();
    // Zinc à joint debout : quatre feuilles sur 2,6 m, agrafes décalées d'une feuille à l'autre.
    let (large, fin, plage) = (b(4, 4), b(8, 4), b(2, 2));
    let joint = |x: f32| (x * 4.0).fract() - 0.5;
    let agrafe = |x: f32, y: f32| cloche((y + 0.37 * (x * 4.0).floor()).fract() - 0.5, 0.004);
    let zinc = dessinee(
        |k, x, y| {
            let feuille = [0.4, -0.6, 0.8, -0.3][(x * 4.0) as usize % 4];
            1.0 + 0.06 * large[k] + 0.05 * feuille + 0.25 * cloche(joint(x), 0.022)
                - 0.3 * cloche(joint(x) - 0.06, 0.02)
                - 0.2 * agrafe(x, y)
                + 0.1 * plage[k] * (y - 0.5)
        },
        |k, x, y| cloche(joint(x), 0.022) + 0.25 * agrafe(x, y) + 0.012 * fin[k],
        3.2,
    );
    // Persienne : dix lames inclinées sur 0,5 m.
    let usure = b(3, 4);
    let lame = |y: f32, n: f32| (y * n).fract();
    let persienne = dessinee(
        |k, _, y| {
            let t = lame(y, 10.0);
            (0.55 + 0.65 * (t * 1.25).min(1.0) - if t > 0.86 { 0.45 } else { 0.0 }) * (1.0 + 0.05 * usure[k])
        },
        |_, _, y| if lame(y, 10.0) < 0.86 { lame(y, 10.0) } else { 0.0 },
        7.0,
    );
    // Rideau de fer : douze lames bombées par mètre.
    let bombe = |y: f32| (PI * lame(y, 12.0)).sin();
    let rideau = dessinee(
        |k, _, y| 0.8 + 0.35 * bombe(y) - if lame(y, 12.0) > 0.93 { 0.5 } else { 0.0 } + 0.06 * usure[k],
        |_, _, y| bombe(y),
        6.0,
    );
    // Panneaux de façade lisses, joints tous les mètres en travers et tous les deux mètres en hauteur.
    let voile = b(2, 3);
    let creux = |x: f32, y: f32| {
        let bord = |v: f32, pas: f32| (v % pas).min(pas - v % pas) < 0.006;
        bord(x, 0.5) || bord(y, 1.0)
    };
    let panneau = dessinee(
        |k, x, y| if creux(x, y) { 0.45 } else { 1.0 + 0.05 * voile[k] },
        |_, x, y| if creux(x, y) { 0.4 } else { 1.0 },
        2.0,
    );
    // Peinture unie un peu passée : menuiseries, métal, bois peint.
    let grain = b(24, 2);
    let uni = dessinee(|k, _, _| 1.0 + 0.06 * usure[k] + 0.03 * grain[k], |k, _, _| 0.02 * grain[k], 1.0);
    // Bronze et pierre sculptée : relief doux.
    let (taches, grenu) = (b(5, 4), b(9, 3));
    let patine = dessinee(|k, _, _| 1.0 + 0.16 * taches[k], |k, _, _| 0.12 * grenu[k], 1.0);
    // Vitrage des serres et des verrières.
    let onde = b(3, 2);
    let verre = dessinee(|k, _, _| 1.0 + 0.05 * usure[k], |k, _, _| 0.01 * onde[k], 1.0);
    let vitrail = (dessin::vitrail(), vec![[0.0, 0.0, 1.0]; COTE * COTE]);
    [zinc, persienne, rideau, panneau, uni, patine, verre, vitrail]
}

/// Niveau suivant (côté moitié) : moyenne de quatre pixels.
pub(super) fn moitie<const N: usize>(v: &[[f32; N]], cote: usize) -> Vec<[f32; N]> {
    let c = cote / 2;
    (0..c * c)
        .map(|k| {
            let (i, j) = (2 * (k % c), 2 * (k / c));
            let q = [j * cote + i, j * cote + i + 1, (j + 1) * cote + i, (j + 1) * cote + i + 1];
            std::array::from_fn(|n| q.iter().map(|p| v[*p][n]).sum::<f32>() / 4.0)
        })
        .collect()
}

/// Ajoute une image compressée en blocs.
pub(super) fn blocs(format: Format, rgba: &[u8], cote: usize, o: &mut Vec<u8>) {
    let debut = o.len();
    o.resize(debut + format.compressed_size(cote, cote), 0);
    format.compress(rgba, cote, cote, Params::default(), &mut o[debut..]);
}

pub(super) fn octet(x: f32) -> u8 {
    (x.clamp(0.0, 1.0) * 255.0 + 0.5) as u8
}

/// Force à donner à l'opacité d'un niveau réduit pour qu'il laisse passer autant que l'original :
/// sans cela, un garde-corps disparaît de loin.
fn force_opacite(v: &[[f32; 4]], voulue: f32) -> f32 {
    let (mut a, mut b) = (0.5f32, 8.0f32);
    for _ in 0..12 {
        let m = (a + b) / 2.0;
        let part = v.iter().filter(|t| t[3] * m > 0.5).count() as f32 / v.len() as f32;
        if part < voulue { a = m } else { b = m }
    }
    b
}

/// Tous les niveaux d'une couche de couleur, sRGB ; `ajouree` : avec son opacité.
pub(super) fn niveaux_couleur(c: &Couche, ajouree: bool, o: &mut Vec<u8>) {
    let format = if ajouree { Format::Bc3 } else { Format::Bc1 };
    let pleins = c.iter().filter(|t| t[3] > 0.5).count() as f32 / c.len() as f32;
    let (mut v, mut cote) = (c.clone(), COTE);
    loop {
        let k = if ajouree && cote < COTE { force_opacite(&v, pleins) } else { 1.0 };
        let px: Vec<u8> =
            v.iter().flat_map(|t| [octet(srgb(t[0])), octet(srgb(t[1])), octet(srgb(t[2])), octet(t[3] * k)]).collect();
        blocs(format, &px, cote, o);
        if cote == 1 {
            break;
        }
        (v, cote) = (moitie(&v, cote), cote / 2);
    }
}

/// Tous les niveaux d'un relief.
fn niveaux_relief(r: &Relief, o: &mut Vec<u8>) {
    let (mut v, mut cote) = (r.clone(), COTE);
    loop {
        let px: Vec<u8> = v
            .iter()
            .map(|n| normer(*n))
            .flat_map(|n| [octet(n[0] * 0.5 + 0.5), octet(n[1] * 0.5 + 0.5), 0, 255])
            .collect();
        blocs(Format::Bc5, &px, cote, o);
        if cote == 1 {
            break;
        }
        (v, cote) = (moitie(&v, cote), cote / 2);
    }
}

/// Couches ajourées, dans l'ordre de [`AJOUREES`].
pub(super) fn ajourees(racine: &Path) -> Result<[Couche; AJOUREES], String> {
    let mut polices = Vec::new();
    for (id, nom) in POLICES {
        let chemin = racine.join(id).join(nom);
        let octets = fs::read(&chemin).map_err(|e| format!("{}: {e}", chemin.display()))?;
        polices.push((chemin, octets));
    }
    let polices = polices
        .iter()
        .map(|(chemin, octets)| FontRef::new(octets).map_err(|e| format!("{}: {e}", chemin.display())))
        .collect::<Result<Vec<_>, _>>()?;
    let lignes: Vec<(&FontRef, &str)> = INSCRIPTIONS.iter().map(|(p, t)| (&polices[*p], *t)).collect();
    let (haut, bas) = lignes.split_at(COTE / dessin::LIGNE);
    let verts = [[58, 84, 34], [72, 98, 40], [46, 70, 32], [92, 108, 48], [104, 92, 44]];
    let fleuris = [[62, 92, 40], [74, 104, 46], [196, 70, 92], [214, 96, 120], [186, 58, 70], [60, 86, 38]];
    Ok([
        dessin::ferronnerie(),
        dessin::barreaux(),
        dessin::grillage(),
        dessin::lambrequin(),
        dessin::balustre(),
        dessin::feuillage(186, 330, &verts, 0.041),
        dessin::feuillage(155, 260, &fleuris, 0.033),
        dessin::touffe(),
        dessin::horloge(),
        dessin::inscriptions(haut)?,
        dessin::inscriptions(bas)?,
    ])
}

/// Produit `matieres.p24m` (contenu du fichier).
pub fn convertir(racine: &Path) -> Result<Vec<u8>, String> {
    let mut opaques: Vec<(Couche, Relief)> = Vec::with_capacity(OPAQUES);
    for p in &PHOTOS {
        opaques.push((couleur(p, racine)?, relief(p, racine)?));
    }
    opaques.extend(dessinees());
    let mut o = b"P24M".to_vec();
    for n in [COTE, OPAQUES, AJOUREES] {
        o.extend((n as u32).to_le_bytes());
    }
    for (c, _) in &opaques {
        niveaux_couleur(c, false, &mut o);
    }
    for (_, r) in &opaques {
        niveaux_relief(r, &mut o);
    }
    for c in &ajourees(racine)? {
        niveaux_couleur(c, true, &mut o);
    }
    Ok(o)
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Octets d'une couche, tous niveaux : blocs de 4 × 4 pixels, un au moins par niveau.
    fn taille(bloc: usize) -> usize {
        (0..=COTE.trailing_zeros()).map(|k| (COTE >> k).div_ceil(4).pow(2) * bloc).sum()
    }

    #[test]
    fn niveaux_complets() {
        let c = vec![[0.4, 0.4, 0.4, 1.0]; COTE * COTE];
        let mut o = Vec::new();
        niveaux_couleur(&c, false, &mut o);
        assert_eq!(o.len(), taille(8));
        o.clear();
        niveaux_couleur(&c, true, &mut o);
        assert_eq!(o.len(), taille(16));
        o.clear();
        niveaux_relief(&vec![[0.0, 0.0, 1.0]; COTE * COTE], &mut o);
        assert_eq!(o.len(), taille(16));
    }

    #[test]
    fn bruit_centre_et_repete() {
        let b = bruit(&mut Alea::new(1), 4, 3);
        let m = b.iter().sum::<f32>() / b.len() as f32;
        assert!(m.abs() < 1e-3);
        // D'un bord à l'autre, pas plus d'écart qu'entre deux pixels voisins.
        let saut =
            |a: usize, c: usize| (0..COTE).map(|j| (b[j * COTE + a] - b[j * COTE + c]).abs()).fold(0.0, f32::max);
        assert!(saut(0, COTE - 1) < 3.0 * saut(255, 256).max(0.02));
    }

    #[test]
    fn taches_effacees() {
        // Une tache d'un demi-côté : le flou la retrouve, un aplat reste un aplat.
        let v: Vec<f32> = (0..COTE * COTE).map(|k| if k % COTE < COTE / 2 { 1.0 } else { 0.0 }).collect();
        let f = flou(&v, 0.05);
        assert!(f[COTE / 4] > 0.95 && f[3 * COTE / 4] < 0.05 && (f[COTE / 2] - 0.5).abs() < 0.05);
        assert!(flou(&vec![0.3; COTE * COTE], 0.1).iter().all(|x| (x - 0.3).abs() < 1e-3));
    }

    #[test]
    fn opacite_gardee_de_loin() {
        // Un trait d'un pixel sur huit : moyenné, il passerait sous le seuil et disparaîtrait.
        let c: Couche = (0..COTE * COTE).map(|k| [0.4, 0.4, 0.4, if k % 8 == 0 { 1.0 } else { 0.0 }]).collect();
        let m = moitie(&c, COTE);
        let k = force_opacite(&m, 0.125);
        assert!(m.iter().any(|t| t[3] * k > 0.5));
    }

    #[test]
    fn dessinees_autour_de_0_4() {
        for (n, (c, r)) in dessinees().iter().enumerate().take(DESSINEES - 1) {
            let m = c.iter().map(|t| t[1]).sum::<f32>() / c.len() as f32;
            assert!((m - 0.4).abs() < 0.01, "couche {n} : {m}");
            assert!(r.iter().all(|v| v[2] > 0.0));
        }
    }

    #[test]
    fn inscriptions_par_huit() {
        assert_eq!(INSCRIPTIONS.len(), 2 * COTE / dessin::LIGNE);
        assert_eq!(entrees().len(), 2 * PHOTOS.len() + POLICES.len());
    }
}

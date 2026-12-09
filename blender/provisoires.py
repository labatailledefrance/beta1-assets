# Modèles provisoires (E-01), même format que blender/militaires.py : ils
# bouchent un trou le temps de trouver un vrai modèle, puis disparaissent (une
# ligne de MODELES à retirer). Navires : modeles/vehicules/<nom>.p24v ;
# constructions : modeles/constructions-provisoires.p24v, lu par le client en
# plus de constructions.p24v.
#
# Modélisés par le projet, sans source ni IA (CC-BY-SA-4.0) : des volumes
# simples aux dimensions réelles (navires) ou à celles de l'emprise du
# catalogue (constructions, mod `base`), qui donnent la silhouette, rien de
# plus. Leur texture les signale : un damier magenta et d'une teinte de la
# pièce, projeté sur chaque face selon son axe dominant (répété), pour qu'on ne
# les prenne jamais pour un asset fini. Marquages (zone de poser, pont d'envol)
# en couleur unie.
#
# Repère et format : ceux de militaires.py (mètres, +X avant ou longueur,
# +Y gauche, +Z haut ; navires : origine à la flottaison, au milieu de la
# coque ; constructions : au sol, au centre de l'emprise). Une seule pièce (la
# caisse), deux niveaux : 0 détaillé (arêtes arrondies), 1 simplifié.
#
# blender -b --factory-startup -P blender/provisoires.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue ; des noms : seulement ces modèles, pour un essai).
import bpy, bmesh, sys, os, struct, math, tempfile
import numpy as np
from mathutils import Matrix, Vector

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(SORTIE, exist_ok=True)

VERSION = 2
# Genres (beta1-client, modeles_vehicules.rs).
TERRESTRE, HELICOPTERE, AVION, DRONE, NAVIRE, CONSTRUCTION = range(6)
CAISSE = 0
AUCUN = 255

# Damier : cases par côté de la texture, pixels par case.
CASES = 8
PIXELS = 16
MAGENTA = (190, 50, 170)
QUALITE = 92
ANGLE_LISSAGE = math.radians(35)
SOMMETS_MAX = 65535

# Teintes (sRGB) : du damier, ou unies.
GRIS_MARINE = (118, 124, 130)
KAKI = (150, 136, 100)
METAL = (120, 120, 115)
OLIVE = (95, 102, 70)
BOIS = (135, 104, 72)
BETON = (150, 150, 145)
BLANC = (225, 225, 220)
NOIR = (30, 32, 34)
SANGLE = (60, 62, 50)

# ---------------------------------------------------------------------------
# Géométrie. Chaque fonction de construction reçoit le bmesh et `pres` (niveau
# 0 : détaillé) ; `m` est l'indice du matériau dans la liste du modèle.


def faces_de(verts):
    return list({f for v in verts for f in v.link_faces})


def matiere(verts, m):
    """Matériau `m` sur les faces des sommets ; rend ces faces."""
    faces = faces_de(verts)
    for f in faces:
        f.material_index = m
    return faces


def boite(bm, x0, x1, y0, y1, z0, z1, m=0, arrondi=0.0):
    """Pavé aligné sur les axes, arêtes arrondies de `arrondi` ; rend ses sommets."""
    r = bmesh.ops.create_cube(bm, size=1.0)
    v = r['verts']
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=v)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=v)
    faces = matiere(v, m)
    if arrondi > 0:
        aretes = list({e for x in v for e in x.link_edges})
        r = bmesh.ops.bevel(bm, geom=aretes + v, offset=arrondi, segments=1, affect='EDGES', profile=0.5,
                            clamp_overlap=True)
        faces = [f for f in faces if f.is_valid] + r['faces']
        for f in faces:
            f.material_index = m
        v = list({x for f in faces for x in f.verts})
    return v


def tourner(bm, verts, matrice, centre=(0, 0, 0)):
    bmesh.ops.rotate(bm, verts=verts, cent=centre, matrix=matrice)


def poutre(bm, a, b, section, m=0):
    """Pièce de section carrée de a à b (contreventement, montant incliné)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    v = boite(bm, -section / 2, section / 2, -section / 2, section / 2, 0, d.length, m)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    tourner(bm, v, q.to_matrix())
    bmesh.ops.translate(bm, vec=a, verts=v)
    return v


def cylindre(bm, x, y, z0, z1, rayon, cotes=12, m=0):
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=cotes, radius1=rayon, radius2=rayon, depth=z1 - z0)
    bmesh.ops.translate(bm, vec=(x, y, (z0 + z1) / 2), verts=r['verts'])
    matiere(r['verts'], m)
    return r['verts']


def tore(bm, centre, grand, petit, n_grand, n_petit, matrice=None, m=0):
    """Anneau d'axe X (normale du plan de l'anneau), centré en `centre`."""
    anneaux = []
    for i in range(n_grand):
        a = 2 * math.pi * i / n_grand
        c, s = math.cos(a), math.sin(a)
        anneau = []
        for j in range(n_petit):
            b = 2 * math.pi * j / n_petit
            r = grand + petit * math.cos(b)
            anneau.append(bm.verts.new((petit * math.sin(b), r * c, r * s)))
        anneaux.append(anneau)
    for i in range(n_grand):
        a1, a2 = anneaux[i], anneaux[(i + 1) % n_grand]
        for j in range(n_petit):
            k = (j + 1) % n_petit
            bm.faces.new((a1[j], a2[j], a2[k], a1[k])).material_index = m
    v = [x for a in anneaux for x in a]
    if matrice is not None:
        tourner(bm, v, matrice)
    bmesh.ops.translate(bm, vec=centre, verts=v)
    return v


def loft(bm, sections, m=0):
    """Coque par sections le long de X : (x, demi-largeur en bas, en haut, z bas,
    z haut) ; fermée aux deux bouts. Une section de demi-largeurs nulles est une
    arête (étrave)."""
    anneaux = []
    for x, lb, lh, zb, zh in sections:
        anneaux.append([bm.verts.new(p) for p in ((x, -lb, zb), (x, lb, zb), (x, lh, zh), (x, -lh, zh))])
    for a1, a2 in zip(anneaux, anneaux[1:]):
        for j in range(4):
            k = (j + 1) % 4
            try:
                bm.faces.new((a1[j], a2[j], a2[k], a1[k])).material_index = m
            except ValueError:
                pass
    for a in (anneaux[0], anneaux[-1][::-1]):
        try:
            bm.faces.new(a[::-1]).material_index = m
        except ValueError:
            pass
    return [x for a in anneaux for x in a]


def grille(bm, x0, x1, y0, y1, nx, ny, hauteur, m=0):
    """Surface z = hauteur(x, y), sur une grille de nx × ny carreaux."""
    pts = [[bm.verts.new((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 0.0)) for j in range(ny + 1)]
           for i in range(nx + 1)]
    for ligne in pts:
        for v in ligne:
            v.co.z = hauteur(v.co.x, v.co.y)
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((pts[i][j], pts[i + 1][j], pts[i + 1][j + 1], pts[i][j + 1])).material_index = m
    return [v for l in pts for v in l]


# ---------------------------------------------------------------------------
# Navires (dimensions publiques, à vérifier).


def eda_r(bm, pres):
    """EDA-R (engin de débarquement amphibie rapide, CNIM L-CAT) : catamaran à
    plateforme centrale, rampes avant et arrière, timonerie sur le flotteur
    tribord. 30 m de long, 12,8 m de large, tirant d'eau 1,3 m."""
    a = 0.08 if pres else 0.0
    lg, larg_flotteur, ecart = 30.0, 2.6, 5.1
    for y in (-ecart, ecart):
        v = boite(bm, -lg / 2, lg / 2, y - larg_flotteur / 2, y + larg_flotteur / 2, -1.3, 2.0, arrondi=a)
        # Étrave : le bas de l'avant reculé (coque relevée vers la plage).
        for s in v:
            if s.co.x > 0 and s.co.z < 0:
                s.co.x -= 2.5
    pont = 0.9
    boite(bm, -11.0, 13.0, -ecart + larg_flotteur / 2, ecart - larg_flotteur / 2, 0.2, pont, arrondi=a)
    # Rampes relevées : avant (grande), arrière (petite).
    for longueur, x, angle in ((4.0, 13.0, 75), (-2.5, -11.0, 80)):
        x0, x1 = sorted((0.0, longueur))
        v = boite(bm, x0, x1, -3.2, 3.2, -0.25, 0.0, arrondi=a)
        tourner(bm, v, Matrix.Rotation(math.radians(-angle if longueur > 0 else angle), 3, 'Y'))
        bmesh.ops.translate(bm, vec=(x, 0, pont), verts=v)
    # Timonerie sur le flotteur tribord (-Y), à l'arrière, toit débordant, mât.
    yt = -ecart
    boite(bm, -13.5, -8.5, yt - 1.1, yt + 1.1, 2.0, 4.6, arrondi=a)
    boite(bm, -13.8, -8.2, yt - 1.3, yt + 1.3, 4.6, 4.8, arrondi=a)
    cylindre(bm, -11.0, yt, 4.8, 8.0, 0.12)
    boite(bm, -14.0, -11.0, ecart - 0.9, ecart + 0.9, 2.0, 3.0, arrondi=a)
    if pres:
        for x in (-13.0, 13.0):
            for y in (-ecart, ecart):
                cylindre(bm, x, y, 2.0, 2.4, 0.15, 8)


def pha_mistral(bm, pres):
    """PHA classe Mistral : 199 m de long, 32 m de large au pont d'envol,
    tirant d'eau 6,3 m ; pont d'envol d'un bout à l'autre, îlot à tribord,
    porte du radier à l'arrière. Hauteur du pont d'envol (environ 15 m) à
    vérifier."""
    a = 0.4 if pres else 0.0
    # Coque, de l'arrière à l'étrave.
    loft(bm, [
        (-99.5, 13.0, 15.0, -6.3, 14.5),
        (-60.0, 14.0, 15.5, -6.3, 14.5),
        (40.0, 14.0, 15.5, -6.3, 14.5),
        (70.0, 9.0, 14.5, -6.0, 14.5),
        (88.0, 3.0, 11.0, -5.0, 14.5),
        (97.0, 0.6, 6.0, -2.0, 14.5),
        (99.5, 0.0, 3.0, 2.0, 14.5),
    ])
    # Pont d'envol, débordant.
    loft(bm, [
        (-99.5, 16.0, 16.0, 14.5, 15.6),
        (60.0, 16.0, 16.0, 14.5, 15.6),
        (88.0, 11.0, 11.0, 14.5, 15.6),
        (99.5, 3.5, 3.5, 14.5, 15.6),
    ])
    # Îlot à tribord (-Y), passerelle, mât.
    boite(bm, 5.0, 42.0, -16.0, -10.0, 15.6, 28.0, arrondi=a)
    boite(bm, 26.0, 44.0, -16.0, -9.5, 28.0, 32.0, arrondi=a)
    boite(bm, 12.0, 22.0, -15.0, -11.0, 28.0, 31.0, arrondi=a)
    cylindre(bm, 20.0, -13.0, 32.0, 46.0, 0.6, 8)
    boite(bm, 19.0, 21.0, -15.0, -11.0, 41.0, 41.6)
    # Porte du radier.
    boite(bm, -99.7, -99.4, -8.0, 8.0, -0.5, 10.0, m=1)
    # Marquages du pont : axe et six spots.
    boite(bm, -95.0, 92.0, -0.3, 0.3, 15.6, 15.65, m=2)
    for k in range(6):
        x = -80.0 + k * 30.0
        boite(bm, x - 4.0, x + 4.0, 4.0, 12.0, 15.6, 15.65, m=2)
        boite(bm, x - 3.4, x + 3.4, 4.6, 11.4, 15.65, 15.66, m=0)


# ---------------------------------------------------------------------------
# Constructions (emprise du catalogue, mod `base`, constructions/*.toml).


def sacs_de_sable(bm, pres):
    """Mur de sacs de sable, 2 × 0,7 × 1 m : rangs de sacs en quinconce."""
    rangs, long_sac, larg_sac = 5, 0.5, 0.35
    h = 1.0 / rangs
    for r in range(rangs):
        decale = (r % 2) * long_sac / 2
        for j in (-1, 1):
            y = j * larg_sac / 2
            x = -1.0 - decale
            while x < 1.0 - 1e-6:
                x0, x1 = max(x, -1.0), min(x + long_sac, 1.0)
                if x1 - x0 > 0.05:
                    boite(bm, x0 + 0.01, x1 - 0.01, y - larg_sac / 2 + 0.01, y + larg_sac / 2 - 0.01, r * h,
                          (r + 1) * h, arrondi=0.05 if pres else 0.0)
                x += long_sac


def reseau_barbeles(bm, pres):
    """Réseau de barbelés, 10 × 1,2 × 1 m : deux rouleaux de concertina au sol,
    un par-dessus, piquets tous les 2,5 m."""
    for x in np.arange(-5.0, 5.01, 2.5):
        for y in (-0.55, 0.55):
            boite(bm, x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.0, 1.0, m=0)
    rayon = 0.27
    pas = 0.25 if pres else 0.5
    n_grand, n_petit = (10, 3) if pres else (6, 3)
    for y, z in ((-0.29, rayon), (0.29, rayon), (0.0, rayon + 0.47)):
        x, k = -4.9, 0
        while x <= 4.9:
            incline = Matrix.Rotation(math.radians(18 if k % 2 else -18), 3, 'Z')
            tore(bm, (x, y, z), rayon, 0.025, n_grand, n_petit, incline)
            x += pas
            k += 1


def tente(bm, pres):
    """Tente militaire, 6 × 5 × 3 m : parois de 1,6 m, toit à deux pans,
    faîtage dans la longueur."""
    a = 0.05 if pres else 0.0
    boite(bm, -3.0, 3.0, -2.5, 2.5, 0.0, 1.6, arrondi=a)
    loft(bm, [(-3.0, 2.5, 0.0, 1.6, 3.0), (3.0, 2.5, 0.0, 1.6, 3.0)])
    # Porte, rabat plus sombre.
    boite(bm, 2.96, 3.0, -0.7, 0.7, 0.0, 1.9, m=1)


def filet_de_camouflage(bm, pres):
    """Filet de camouflage, 12 × 8 × 3 m : nappe portée par des mâts, plus haute
    que l'œil, retombant sur les bords."""
    mats = [(-4.0, -2.0, 2.7), (-4.0, 2.0, 2.7), (4.0, -2.0, 2.7), (4.0, 2.0, 2.7), (0.0, 0.0, 3.0)]
    def hauteur(x, y):
        # Nappe tendue sur les mâts, qui pend entre eux et vers les bords.
        z = max(h - 0.22 * math.hypot(x - mx, y - my) for mx, my, h in mats)
        return min(3.0, max(2.0, z))
    n = (24, 16) if pres else (6, 4)
    grille(bm, -6.0, 6.0, -4.0, 4.0, *n, hauteur)
    for mx, my, h in mats:
        cylindre(bm, mx, my, 0.0, hauteur(mx, my), 0.05, 6, m=1)


def tour_de_guet(bm, pres):
    """Tour de guet en bois, 3 × 3 × 6 m : quatre pieds, plancher à 4 m,
    parapet, toit sur poteaux, échelle."""
    c = 1.35
    for x in (-c, c):
        for y in (-c, c):
            boite(bm, x - 0.1, x + 0.1, y - 0.1, y + 0.1, 0.0, 5.9)
    boite(bm, -1.5, 1.5, -1.5, 1.5, 3.85, 4.0)
    for x0, x1, y0, y1 in ((-1.5, 1.5, -1.5, -1.42), (-1.5, 1.5, 1.42, 1.5), (-1.5, -1.42, -1.5, 1.5),
                           (1.42, 1.5, -1.5, 1.5)):
        boite(bm, x0, x1, y0, y1, 4.0, 5.0)
    boite(bm, -1.5, 1.5, -1.5, 1.5, 5.85, 6.0)
    if pres:
        # Contreventements en croix sur les quatre faces.
        for (xa, ya), (xb, yb) in (((-c, -c), (c, -c)), ((-c, c), (c, c)), ((-c, -c), (-c, c)), ((c, -c), (c, c))):
            poutre(bm, (xa, ya, 0.3), (xb, yb, 3.7), 0.08)
            poutre(bm, (xb, yb, 0.3), (xa, ya, 3.7), 0.08)
        # Échelle droite sur la face +X, dans l'emprise.
        for y in (-0.25, 0.25):
            boite(bm, 1.44, 1.5, y - 0.03, y + 0.03, 0.0, 4.0)
        for k in range(1, 13):
            z = 4.0 * k / 13
            boite(bm, 1.44, 1.5, -0.25, 0.25, z - 0.02, z + 0.02)


def zone_de_poser(bm, pres):
    """Zone de poser hélicoptère, 25 × 25 m, au ras du sol : aire et marquage
    (cadre et H)."""
    boite(bm, -12.5, 12.5, -12.5, 12.5, 0.0, 0.04)
    z0, z1 = 0.04, 0.06
    for x0, x1, y0, y1 in ((-12.0, 12.0, -12.0, -11.4), (-12.0, 12.0, 11.4, 12.0), (-12.0, -11.4, -12.0, 12.0),
                           (11.4, 12.0, -12.0, 12.0), (-4.0, -2.8, -5.0, 5.0), (2.8, 4.0, -5.0, 5.0),
                           (-2.8, 2.8, -0.6, 0.6)):
        boite(bm, x0, x1, y0, y1, z0, z1, m=1)


def plateforme(bm, pres, pleine):
    """Plateforme de largage lourd, 6,1 × 2,7 m : plateau, nid d'abeille
    d'amortissement, et pleine, la charge sanglée (1,2 m en tout)."""
    a = 0.03 if pres else 0.0
    boite(bm, -3.05, 3.05, -1.35, 1.35, 0.0, 0.15, arrondi=a)
    boite(bm, -2.9, 2.9, -1.2, 1.2, 0.15, 0.35, m=1, arrondi=a)
    if pleine:
        boite(bm, -2.7, 2.7, -1.1, 1.1, 0.35, 1.2, m=2, arrondi=a)
        for x in (-2.0, -0.7, 0.7, 2.0):
            boite(bm, x - 0.05, x + 0.05, -1.13, 1.13, 0.33, 1.22, m=3)


def voile(bm, pres):
    """Voile ronde d'une plateforme de largage, 15 m de diamètre, ouverte :
    origine au centre de sa jupe, dôme vers le haut ; cheminée au sommet."""
    n_tour, n_lat = (24, 6) if pres else (12, 3)
    rayon, haut = 7.5, 4.5
    anneaux = []
    for i in range(n_lat + 1):
        t = 0.08 + 0.92 * i / n_lat  # de la cheminée à la jupe
        a = t * math.pi / 2
        r, z = rayon * math.sin(a), haut * math.cos(a)
        anneaux.append([bm.verts.new((r * math.cos(2 * math.pi * k / n_tour), r * math.sin(2 * math.pi * k / n_tour),
                                      z)) for k in range(n_tour)])
    for a1, a2 in zip(anneaux, anneaux[1:]):
        for k in range(n_tour):
            j = (k + 1) % n_tour
            bm.faces.new((a1[k], a1[j], a2[j], a2[k])).material_index = (k // 2) % 2


# (nom servi, genre, fichier de sortie, construction, côté d'une case du
# damier (m), matériaux : ('damier', teinte) ou ('unie', couleur)).
NAVIRES = 'vehicules/{}.p24v'
CONSTRUCTIONS = 'constructions-provisoires.p24v'
MODELES = [
    ('eda-r', NAVIRE, NAVIRES, eda_r, 1.0, [('damier', GRIS_MARINE)]),
    ('pha-mistral', NAVIRE, NAVIRES, pha_mistral, 4.0,
     [('damier', GRIS_MARINE), ('unie', NOIR), ('unie', BLANC)]),
    ('sacs-de-sable', CONSTRUCTION, CONSTRUCTIONS, sacs_de_sable, 0.25, [('damier', KAKI)]),
    ('reseau-barbeles', CONSTRUCTION, CONSTRUCTIONS, reseau_barbeles, 0.25, [('damier', METAL)]),
    ('tente', CONSTRUCTION, CONSTRUCTIONS, tente, 0.5, [('damier', OLIVE), ('unie', SANGLE)]),
    ('filet-de-camouflage', CONSTRUCTION, CONSTRUCTIONS, filet_de_camouflage, 1.0,
     [('damier', OLIVE), ('unie', BOIS)]),
    ('tour-de-guet', CONSTRUCTION, CONSTRUCTIONS, tour_de_guet, 0.5, [('damier', BOIS)]),
    ('zone-de-poser-helicoptere', CONSTRUCTION, CONSTRUCTIONS, zone_de_poser, 2.0,
     [('damier', BETON), ('unie', BLANC)]),
    ('plateforme-largage-lourd', CONSTRUCTION, CONSTRUCTIONS, lambda bm, p: plateforme(bm, p, True), 0.5,
     [('damier', METAL), ('unie', KAKI), ('damier', OLIVE), ('unie', SANGLE)]),
    ('plateforme-largage-lourd-vide', CONSTRUCTION, CONSTRUCTIONS, lambda bm, p: plateforme(bm, p, False), 0.5,
     [('damier', METAL), ('unie', KAKI)]),
    ('voile-largage', CONSTRUCTION, CONSTRUCTIONS, voile, 1.0, [('damier', OLIVE), ('unie', OLIVE)]),
]

# ---------------------------------------------------------------------------
# Écriture.


def damier(teinte):
    """Texture du damier, en JPEG : cases teinte et magenta."""
    n = CASES * PIXELS
    i = np.arange(n) // PIXELS
    cases = (i[:, None] + i[None, :]) % 2
    rgb = np.where(cases[..., None] == 0, np.array(teinte), np.array(MAGENTA)).astype(np.float32) / 255.0
    img = bpy.data.images.new('damier', n, n)
    px = np.ones((n, n, 4), dtype=np.float32)
    px[..., :3] = rgb
    img.pixels.foreach_set(px.ravel())
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'd.jpg')
        img.file_format = 'JPEG'
        img.save(filepath=f, quality=QUALITE)
        octets = open(f, 'rb').read()
    bpy.data.images.remove(img)
    return octets


def projeter(bm, case):
    """UV en projection sur l'axe dominant de chaque face : une case par `case` mètres."""
    uv = bm.loops.layers.uv.verify()
    echelle = 1.0 / (case * CASES)
    bm.normal_update()
    for f in bm.faces:
        a = max(range(3), key=lambda k: abs(f.normal[k]))
        u, v = [k for k in range(3) if k != a]
        for l in f.loops:
            l[uv].uv = (l.vert.co[u] * echelle, l.vert.co[v] * echelle)


def objet(construire, pres, case):
    bm = bmesh.new()
    construire(bm, pres)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    projeter(bm, case)
    me = bpy.data.meshes.new('m')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('o', me)
    bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth_by_angle(angle=ANGLE_LISSAGE)
    return o


def niveau(o, n_mats):
    """Sous-maillages d'un niveau, un par matériau présent ; sommets soudés par
    (position, normale, UV) ; comme militaires.py."""
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    tl = np.empty(n * 3, dtype=np.int32); me.loop_triangles.foreach_get('loops', tl)
    tm = np.empty(n, dtype=np.int32); me.loop_triangles.foreach_get('material_index', tm)
    if tm.max() >= n_mats:
        raise RuntimeError(f'matériau {tm.max()} sur {n_mats}')
    nl = len(me.loops)
    vi = np.empty(nl, dtype=np.int32); me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get('co', co)
    nr = np.empty(nl * 3, dtype=np.float32); me.corner_normals.foreach_get('vector', nr)
    uv = np.empty(nl * 2, dtype=np.float32); me.uv_layers.active.data.foreach_get('uv', uv)
    P = co.reshape(-1, 3)[vi]
    N = nr.reshape(-1, 3)
    UV = uv.reshape(-1, 2).copy()
    UV[:, 1] = -UV[:, 1]  # (0, 0) en haut à gauche ; la texture est répétée.
    cle = np.concatenate([np.round(P * 1e4), np.round(N * 1e3), np.round(UV * 1e5)], axis=1)
    presents = sorted(set(tm.tolist()))
    sortie = bytearray(struct.pack('<B', len(presents)))
    for m in presents:
        coins = tl.reshape(-1, 3)[tm == m].ravel()
        _, premier, inverse = np.unique(cle[coins], axis=0, return_index=True, return_inverse=True)
        rep = coins[premier]
        if len(rep) > SOMMETS_MAX:
            raise RuntimeError(f'{len(rep)} sommets')
        normales = N[rep] / np.maximum(np.linalg.norm(N[rep], axis=1, keepdims=True), 1e-6)
        sortie += struct.pack('<BI', m, len(rep))
        sortie += P[rep].astype('<f4').tobytes() + normales.astype('<f4').tobytes() + UV[rep].astype('<f4').tobytes()
        sortie += struct.pack('<I', len(inverse)) + inverse.reshape(-1).astype('<u2').tobytes()
    return bytes(sortie)


def modele(nom, genre, _fichier, construire, case, materiaux):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    entete = bytearray(struct.pack('<B', len(materiaux)))
    for sorte, teinte in materiaux:
        if sorte == 'damier':
            jpeg = damier(teinte)
            entete += bytes((255, 255, 255)) + struct.pack('<I', len(jpeg)) + jpeg
        else:
            entete += bytes(teinte) + struct.pack('<I', 0)
    pres, loin = objet(construire, True, case), objet(construire, False, case)
    P = np.array([v.co for v in pres.data.vertices])
    print('MODELE', nom, 'triangles', len(pres.data.polygons), len(loin.data.polygons),
          'dimensions', [round(float(x), 2) for x in P.max(axis=0) - P.min(axis=0)],
          'z', [round(float(P[:, 2].min()), 2), round(float(P[:, 2].max()), 2)])
    b = nom.encode()
    return (struct.pack('<B', len(b)) + b + struct.pack('<B', genre) + bytes(entete)
            + struct.pack('<B', 1) + struct.pack('<BBB3f', CAISSE, 2, AUCUN, 0.0, 0.0, 0.0)
            + niveau(pres, len(materiaux)) + niveau(loin, len(materiaux)))


fichiers = {}
for m in MODELES:
    if not SEULS or m[0] in SEULS:
        fichiers.setdefault(m[2].format(m[0]), []).append(m)
for nom_fichier, liste in fichiers.items():
    chemin = os.path.join(SORTIE, nom_fichier)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    contenu = b'P24V' + struct.pack('<2I', VERSION, len(liste)) + b''.join(modele(*m) for m in liste)
    with open(chemin, 'wb') as f:
        f.write(contenu)
    print(nom_fichier, len(contenu), 'octets')

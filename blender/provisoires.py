# Modèles provisoires (E-01), même format que blender/militaires.py : ils
# bouchent un trou le temps de trouver un vrai modèle, puis disparaissent (une
# ligne de MODELES à retirer). Un provisoire par modèle provisoire de
# l'inventaire (inventaire.toml), que `cargo test` confronte à MODELES.
# Véhicules terrestres, aéronefs, navires et munitions en vol :
# modeles/vehicules/<nom>.p24v ; constructions :
# modeles/constructions-provisoires.p24v, lu par le client en plus de
# constructions.p24v ; cargaison et mobilier urbain : objets-provisoires.p24v ;
# armes et outils portés : armes-provisoires.p24v ; épaves :
# epaves-provisoires.p24v (64 modèles au plus par fichier, comme le client).
#
# Modélisés par le projet, sans source ni IA (CC-BY-SA-4.0) : des volumes
# simples aux dimensions réelles (véhicules, navires, avions, munitions, objets ;
# valeurs publiques approchées, à vérifier) ou à celles de l'emprise du
# catalogue (constructions, mod `base`), qui donnent la silhouette, rien de
# plus. La plupart sortent de gabarits (blindé à roues, camion, voiture,
# chenillé, avion, hélicoptère, navire, missile). Leur texture les signale : un
# damier magenta et d'une teinte de la pièce, projeté sur chaque face selon son
# axe dominant (répété), pour qu'on ne les prenne jamais pour un asset fini.
# Marquages (zone de poser, pont d'envol, croix rouge, bandes des munitions,
# gyrophares) en couleur unie.
#
# Repère et format : ceux de militaires.py (mètres, +X avant ou longueur,
# +Y gauche, +Z haut ; véhicules terrestres et hélicoptères : au sol, au centre
# de la caisse ; navires : à la flottaison, au milieu de la coque ; avions,
# drones et munitions, qui volent : au centre du modèle, le client relevant un
# avion posé sur ses roues ; constructions, objets, épaves : au sol, au centre de
# l'emprise ; armes : à la poignée, +X vers la bouche). Les munitions en vol
# (bombes, obus, missiles) sont du genre avion. Une pièce, la caisse, sauf les
# hélicoptères : leurs rotors sont des pièces à part, que le client fait tourner
# (axe Z pour le rotor principal, Y pour le rotor de queue ou le fenestron).
# Deux niveaux : 0 détaillé (arêtes arrondies), 1 simplifié.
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
# Rôles des pièces (beta1-client, modeles_vehicules.rs).
CAISSE, TOURELLE, CANON, ROTOR = range(4)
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
GRIS_AVION = (132, 138, 144)
ROUGE = (180, 35, 35)
JAUNE = (215, 175, 40)
CUIVRE = (184, 115, 51)
BLEU = (40, 70, 160)
BLEU_NUIT = (32, 42, 82)
VERT = (45, 120, 60)
VERT_CLAIR = (150, 200, 120)
ORANGE = (220, 120, 30)
GRIS = (110, 112, 116)
GRIS_CLAIR = (170, 172, 175)
GRIS_FONCE = (62, 64, 68)
SABLE = (190, 165, 120)
BRUN = (100, 70, 50)
TERRE = (115, 90, 62)
ROUILLE = (122, 74, 46)
# Matériaux des épaves : rouille, vitres et pneus noirs, marquages rouillés.
EPAVE = [('damier', ROUILLE), ('unie', NOIR), ('unie', ROUILLE)]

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


def anneaux(bm, sections, m=0):
    """Volume fermé par sections de même nombre de points, jointes dans l'ordre ;
    une section d'un seul point est une pointe (nez, ogive). Normales vers
    l'extérieur ; rend ses sommets."""
    vs = [[bm.verts.new(p) for p in s] for s in sections]
    faces = []
    for a1, a2 in zip(vs, vs[1:]):
        if len(a1) == 1 or len(a2) == 1:
            pointe, anneau = (a1[0], a2) if len(a1) == 1 else (a2[0], a1)
            for j in range(len(anneau)):
                faces.append(bm.faces.new((pointe, anneau[j], anneau[(j + 1) % len(anneau)])))
        else:
            for j in range(len(a1)):
                k = (j + 1) % len(a1)
                faces.append(bm.faces.new((a1[j], a2[j], a2[k], a1[k])))
    for bout in (vs[0], vs[-1]):
        if len(bout) > 2:
            faces.append(bm.faces.new(bout))
    for f in faces:
        f.material_index = m
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    return [v for s in vs for v in s]


def fuseau(bm, sections, cotes, m=0, y=0.0):
    """Corps d'axe X (fuselage, nacelle, bombe, obus) : sections (x, demi-largeur,
    demi-hauteur, z du centre), elliptiques ; une demi-largeur nulle est une
    pointe."""
    s = []
    for x, ry, rz, zc in sections:
        if ry == 0:
            s.append([(x, y, zc)])
        else:
            s.append([(x, y + ry * math.cos(2 * math.pi * k / cotes), zc + rz * math.sin(2 * math.pi * k / cotes))
                      for k in range(cotes)])
    return anneaux(bm, s, m)


def surface(bm, racine, bout, normale, m=0):
    """Surface portante (aile, dérive, empennage, ailette) au profil en losange :
    `racine` et `bout` sont (bord d'attaque, bord de fuite, épaisseur), qui suit
    `normale`."""
    n = Vector(normale)
    s = []
    for ba, bf, ep in (racine, bout):
        ba, bf = Vector(ba), Vector(bf)
        c = ba + (bf - ba) * 0.3
        s.append([ba, c + n * ep / 2, bf, c - n * ep / 2])
    return anneaux(bm, s, m)


def ailettes(bm, x_ba, x_bf, r0, r1, corde_bout, ep, n=4, angle0=45.0, m=0):
    """`n` ailettes en étoile autour de l'axe X, du corps (rayon r0) à r1 ; bord de
    fuite droit en x_bf, bord d'attaque en flèche, de x_ba à x_bf + corde_bout."""
    for k in range(n):
        a = math.radians(angle0 + 360.0 * k / n)
        d = Vector((0.0, math.cos(a), math.sin(a)))
        normale = Vector((0.0, -math.sin(a), math.cos(a)))
        surface(bm, (Vector((x_ba, 0, 0)) + d * r0, Vector((x_bf, 0, 0)) + d * r0, ep),
                (Vector((x_bf + corde_bout, 0, 0)) + d * r1, Vector((x_bf, 0, 0)) + d * r1, ep * 0.5), normale, m)


def roue(bm, x, y, z, rayon, largeur, cotes=12, m=0):
    """Roue d'axe Y, centrée en (x, y, z)."""
    v = cylindre(bm, 0.0, 0.0, -largeur / 2, largeur / 2, rayon, cotes, m)
    tourner(bm, v, Matrix.Rotation(math.radians(90), 3, 'X'))
    bmesh.ops.translate(bm, vec=(x, y, z), verts=v)
    return v


def helice(bm, x, y, z, rayon, pales, cotes, m=0):
    """Hélice d'axe X, plan des pales en x : cône de l'hélice et pales calées."""
    fuseau(bm, [(x + 0.75, 0, 0, z), (x + 0.3, 0.38, 0.38, z), (x - 0.15, 0.5, 0.5, z)], cotes, m, y)
    for k in range(pales):
        v = boite(bm, -0.03, 0.03, -0.17, 0.17, 0.4, rayon, m)
        tourner(bm, v, Matrix.Rotation(math.radians(35), 3, 'Z'))
        tourner(bm, v, Matrix.Rotation(2 * math.pi * k / pales, 3, 'X'))
        bmesh.ops.translate(bm, vec=(x, y, z), verts=v)


# ---------------------------------------------------------------------------
# Véhicules terrestres (dimensions publiques, formes approchées, à vérifier) : au sol, au
# centre de la caisse.


def vitrage(verts, x0, x1, z0, m=1):
    """Faces des sommets `verts` dont le centre est entre x0 et x1 et au-dessus de z0 : en
    matériau `m` (pare-brise d'une caisse faite par loft)."""
    for f in faces_de(verts):
        c = f.calc_center_median()
        if x0 < c.x < x1 and c.z > z0:
            f.material_index = m


def vbl(bm, pres):
    """VBL : 3,8 m de long, 2,0 m de large, 1,7 m de haut à la caisse ; 4 × 4, capot bas à
    l'avant, pare-brise incliné, tourelleau et mitrailleuse sur le toit."""
    c = 16 if pres else 10
    caisse = loft(bm, [(-1.9, 0.9, 0.85, 0.45, 1.7), (0.55, 0.95, 0.85, 0.45, 1.7), (1.25, 0.95, 0.9, 0.45, 1.15),
                       (1.9, 0.9, 0.85, 0.5, 1.0)])
    vitrage(caisse, 0.6, 1.2, 1.2)
    for x in (-1.25, 1.25):
        for y in (-0.85, 0.85):
            roue(bm, x, y, 0.42, 0.42, 0.3, c, m=1)
    # Tourelleau, bouclier et mitrailleuse.
    cylindre(bm, -0.3, 0.0, 1.7, 1.85, 0.45, c)
    boite(bm, 0.05, 0.12, -0.3, 0.3, 1.85, 2.15)
    boite(bm, -0.4, 0.9, -0.04, 0.04, 1.98, 2.06, m=1)


def serval(bm, pres):
    """Serval VPB : 6,0 m de long, 2,5 m de large, 2,5 m de haut à la caisse ; 4 × 4, caisse
    en V, cabine avancée, tourelleau téléopéré et sa mitrailleuse sur le toit."""
    c = 16 if pres else 10
    caisse = loft(bm, [(-3.0, 0.8, 1.2, 0.6, 2.5), (1.6, 0.8, 1.2, 0.6, 2.5), (2.4, 0.8, 1.2, 0.6, 1.6),
                       (3.0, 0.75, 1.1, 0.7, 1.3)])
    vitrage(caisse, 1.65, 2.35, 1.7)
    for x in (-1.9, 1.9):
        for y in (-1.0, 1.0):
            roue(bm, x, y, 0.55, 0.55, 0.45, c, m=1)
    # Tourelleau téléopéré : socle, boîtier des capteurs, mitrailleuse.
    boite(bm, -0.9, -0.1, -0.35, 0.35, 2.5, 2.85, arrondi=0.04 if pres else 0.0)
    boite(bm, -0.3, -0.05, 0.35, 0.55, 2.6, 2.85, m=1)
    boite(bm, -0.2, 0.9, -0.04, 0.04, 2.7, 2.78, m=1)


def lru(bm, pres):
    """LRU : 7,0 m de long, 3,0 m de large, 2,6 m de haut ; chenillé, cabine blindée à
    l'avant, lanceur au repos à l'arrière : deux conteneurs de six roquettes, bouches vers
    l'avant."""
    a = 0.05 if pres else 0.0
    # Chenilles, caisse entre elles, garde-boue.
    for s in (-1, 1):
        boite(bm, -3.4, 3.3, *sorted((s * 1.0, s * 1.48)), 0.0, 0.85, m=1, arrondi=0.25 if pres else 0.0)
    boite(bm, -3.4, 3.4, -1.0, 1.0, 0.4, 1.2, arrondi=a)
    boite(bm, -3.5, 3.5, -1.5, 1.5, 0.85, 1.0, arrondi=a)
    # Cabine blindée.
    cabine = loft(bm, [(1.8, 1.4, 1.35, 1.0, 2.25), (3.0, 1.4, 1.35, 1.0, 2.25), (3.5, 1.4, 1.3, 1.0, 1.6)])
    vitrage(cabine, 3.05, 3.45, 1.7)
    # Lanceur : tourelle basse, puis le caisson des deux conteneurs.
    boite(bm, -3.4, 1.6, -1.35, 1.35, 1.0, 1.4, arrondi=a)
    boite(bm, -3.3, 1.5, -1.3, 1.3, 1.45, 2.6, arrondi=a)
    # Bouches des tubes : deux conteneurs de deux rangées de trois.
    for y0 in (-1.2, 0.1):
        for i in range(3):
            for j in range(2):
                y, z = y0 + 0.18 + i * 0.37, 1.75 + j * 0.5
                boite(bm, 1.5, 1.53, y - 0.14, y + 0.14, z - 0.14, z + 0.14, m=1)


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
# Avions (dimensions publiques, formes et positions approchées, à vérifier).


def a400m(bm, pres):
    """A400M Atlas : 45,1 m de long, 42,4 m d'envergure, 14,7 m de haut ; aile
    haute, quatre turbopropulseurs à hélices de huit pales (5,3 m de diamètre),
    empennage en T, trains principaux dans des carénages latéraux. Modélisé
    roues au sol, puis centré (origine au centre du modèle)."""
    c = 16 if pres else 12
    a = 0.1 if pres else 0.0
    corps = fuseau(bm, [
        (22.55, 0, 0, 3.3),
        (22.2, 0.7, 0.6, 3.35),
        (21.3, 1.7, 1.6, 3.45),
        (20.6, 2.1, 2.05, 3.52),
        (19.5, 2.5, 2.5, 3.6),
        (17.0, 2.85, 2.85, 3.8),
        (-8.0, 2.85, 2.85, 3.8),
        (-13.0, 2.55, 2.35, 4.35),
        (-18.0, 1.7, 1.45, 5.45),
        (-21.6, 0.5, 0.45, 6.2),
        (-21.9, 0, 0, 6.25),
    ], c)
    # Vitrage du poste : le haut du nez, en couleur unie.
    for f in faces_de(corps):
        centre = f.calc_center_median()
        if 19.4 < centre.x < 20.7 and centre.z > 4.7:
            f.material_index = 1
    # Aile haute, en flèche au bord d'attaque.
    for s in (-1, 1):
        surface(bm, ((3.0, 0.0, 6.75), (-3.6, 0.0, 6.75), 0.9), ((-1.9, s * 21.2, 6.55), (-4.5, s * 21.2, 6.55), 0.3),
                (0, 0, 1))
    # Nacelles sous l'aile (intérieures, extérieures) et hélices.
    for y, dx in ((7.3, 0.0), (13.5, -1.43)):
        for s in (-1, 1):
            fuseau(bm, [(4.2 + dx, 0.55, 0.6, 6.05), (3.6 + dx, 0.75, 0.85, 6.05), (-1.0 + dx, 0.7, 0.8, 6.15),
                        (-3.4 + dx, 0.25, 0.25, 6.4)], c, y=s * y)
            helice(bm, 4.45 + dx, s * y, 6.05, 2.66, 8, c, m=1)
    # Dérive et empennage horizontal en T.
    surface(bm, ((-13.2, 0.0, 6.2), (-22.0, 0.0, 6.2), 0.9), ((-18.6, 0.0, 14.5), (-22.55, 0.0, 14.5), 0.4), (0, 1, 0))
    for s in (-1, 1):
        surface(bm, ((-17.8, 0.0, 14.5), (-22.4, 0.0, 14.5), 0.4),
                ((-20.6, s * 9.8, 14.5), (-22.5, s * 9.8, 14.5), 0.15), (0, 0, 1))
    # Trains principaux : carénages latéraux, trois roues de chaque côté ; train avant.
    for s in (-1, 1):
        boite(bm, -4.2, 4.2, *sorted((s * 2.2, s * 3.4)), 0.55, 2.6, arrondi=a)
        for x in (-2.6, 0.0, 2.6):
            roue(bm, x, s * 3.05, 0.62, 0.62, 0.45, c, m=1)
    boite(bm, 16.8, 17.2, -0.12, 0.12, 0.4, 1.3)
    for y in (-0.3, 0.3):
        roue(bm, 17.0, y, 0.45, 0.45, 0.3, c, m=1)
    bmesh.ops.translate(bm, vec=(0.0, 0.0, -14.7 / 2), verts=bm.verts[:])


# ---------------------------------------------------------------------------
# Munitions en vol (dimensions publiques approchées, formes à vérifier).


def aasm(bm, pres):
    """AASM Hammer 250 (SBU-38) : corps de bombe de 250 kg (0,27 m), kit de
    guidage à l'avant (quatre gouvernes canard), kit d'extension de portée à
    l'arrière (propulseur, deux ailes, quatre ailettes) ; 3,1 m de long. Bande
    de marquage (matériau 1) : sa couleur fait la variante. Kits en matériau 2."""
    c = 16 if pres else 12
    r = 0.137
    fuseau(bm, [(0.9, r, r, 0.0), (-1.2, r, r, 0.0)], c)
    fuseau(bm, [(1.55, 0, 0, 0.0), (1.42, 0.06, 0.06, 0.0), (1.25, 0.11, 0.11, 0.0), (1.0, r + 0.002, r + 0.002, 0.0),
                (0.85, r + 0.002, r + 0.002, 0.0)], c, m=2)
    fuseau(bm, [(-1.15, r + 0.002, r + 0.002, 0.0), (-1.45, r + 0.002, r + 0.002, 0.0), (-1.55, 0.09, 0.09, 0.0)], c,
           m=2)
    fuseau(bm, [(0.45, r + 0.004, r + 0.004, 0.0), (0.33, r + 0.004, r + 0.004, 0.0)], c, m=1)
    ailettes(bm, 1.05, 0.88, r, r + 0.11, 0.08, 0.012, m=2)
    ailettes(bm, -1.18, -1.53, r, r + 0.16, 0.15, 0.016, m=2)
    ailettes(bm, -0.2, -0.95, r, r + 0.5, 0.3, 0.02, n=2, angle0=0.0, m=2)


def obus_155(bm, pres):
    """Obus de 155 mm explosif : fusée (matériau 2), ogive et corps, bande jaune
    (matériau 1), ceinture de cuivre (matériau 3), culot ; 0,8 m de long avec sa
    fusée."""
    c = 16 if pres else 12
    r = 0.0775
    fuseau(bm, [(0.40, 0, 0, 0.0), (0.38, 0.01, 0.01, 0.0), (0.33, 0.024, 0.024, 0.0), (0.27, 0.033, 0.033, 0.0)], c,
           m=2)
    fuseau(bm, [(0.28, 0.031, 0.031, 0.0), (0.2, 0.052, 0.052, 0.0), (0.1, 0.07, 0.07, 0.0), (0.02, r, r, 0.0),
                (-0.36, r, r, 0.0), (-0.40, 0.068, 0.068, 0.0)], c)
    fuseau(bm, [(0.0, r + 0.001, r + 0.001, 0.0), (-0.04, r + 0.001, r + 0.001, 0.0)], c, m=1)
    fuseau(bm, [(-0.26, r + 0.0025, r + 0.0025, 0.0), (-0.29, r + 0.0025, r + 0.0025, 0.0)], c, m=3)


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


def croix_rouge(bm, x, y, z, cote, normale):
    """Croix rouge sur fond blanc, carré de `cote` centré en (x, y, z), posé à
    plat (normale 'Z') ou sur un flanc tourné vers -Y (normale '-Y')."""
    b, e = cote * 0.75 / 2, cote * 0.25 / 2
    if normale == 'Z':
        boite(bm, x - cote / 2, x + cote / 2, y - cote / 2, y + cote / 2, z, z + 0.01, m=2)
        boite(bm, x - b, x + b, y - e, y + e, z + 0.01, z + 0.02, m=3)
        boite(bm, x - e, x + e, y - b, y + b, z + 0.01, z + 0.02, m=3)
    else:
        boite(bm, x - cote / 2, x + cote / 2, y - 0.03, y, z - cote / 2, z + cote / 2, m=2)
        boite(bm, x - b, x + b, y - 0.04, y - 0.03, z - e, z + e, m=3)
        boite(bm, x - e, x + e, y - 0.04, y - 0.03, z - b, z + b, m=3)


def hopital_de_campagne(bm, pres):
    """Hôpital de campagne, 12 × 6 × 3 m : deux conteneurs de 20 pieds bout à
    bout côté -Y (bloc opératoire), portes aux bouts ; une tente accolée sur
    leur long côté (soins, lits) ; croix rouges sur le toit et le flanc des
    conteneurs."""
    a = 0.04 if pres else 0.0
    y0, y1 = -2.96, -0.52
    for x0, x1, xp in ((-5.96, -0.03, -6.0), (0.03, 5.96, 5.96)):
        boite(bm, x0, x1, y0, y1, 0.0, 2.59, arrondi=a)
        boite(bm, xp, xp + 0.04, y0 + 0.1, y1 - 0.1, 0.1, 2.49, m=4)
        xc = (x0 + x1) / 2
        croix_rouge(bm, xc, (y0 + y1) / 2, 2.59, 1.8, 'Z')
        croix_rouge(bm, xc, y0, 1.35, 1.6, '-Y')
    # Tente : parois de 1,8 m, toit à deux pans, faîtage dans la longueur, porte au bout.
    yt0, yt1 = -0.52, 3.0
    boite(bm, -5.6, 5.6, yt0, yt1, 0.0, 1.8, m=1, arrondi=a)
    v = loft(bm, [(-5.6, (yt1 - yt0) / 2, 0.0, 1.8, 3.0), (5.6, (yt1 - yt0) / 2, 0.0, 1.8, 3.0)], m=1)
    bmesh.ops.translate(bm, vec=(0.0, (yt0 + yt1) / 2, 0.0), verts=v)
    boite(bm, 5.6, 5.64, 0.5, 2.0, 0.0, 1.9, m=4)


def incinerateur(bm, pres):
    """Incinérateur de campagne à rideau d'air, 8 × 4 × 2,5 m : caisson ouvert
    en haut le long de l'axe (parois épaisses, cendres au fond), collecteur
    d'air sur le bord du rideau ; soufflante et moteur au bout +X, conduit
    jusqu'au collecteur, cheminée d'échappement."""
    a = 0.04 if pres else 0.0
    x0, x1, y0, y1, h, e = -4.0, 2.4, -2.0, 2.0, 2.2, 0.3
    boite(bm, x0, x1, y0, y1, 0.0, 0.25, arrondi=a)
    boite(bm, x0, x1, y0, y0 + e, 0.25, h, arrondi=a)
    boite(bm, x0, x1, y1 - e, y1, 0.25, h, arrondi=a)
    boite(bm, x0, x0 + e, y0 + e, y1 - e, 0.25, h, arrondi=a)
    boite(bm, x1 - e, x1, y0 + e, y1 - e, 0.25, h, arrondi=a)
    boite(bm, x0 + e, x1 - e, y0 + e, y1 - e, 0.25, 0.5, m=1)
    if pres:
        # Tas de cendres et de braises éteintes, en buttes.
        for x, y, r in ((-2.6, -0.4, 0.6), (-0.9, 0.5, 0.7), (0.8, -0.3, 0.5)):
            boite(bm, x - r, x + r, y - r * 0.8, y + r * 0.8, 0.5, 0.75, m=1, arrondi=0.15)
    boite(bm, x0 + 0.2, x1 - 0.2, y1 - 0.55, y1, h, h + 0.25, m=2, arrondi=a)
    boite(bm, 2.55, 4.0, -1.3, 1.3, 0.0, 1.5, m=2, arrondi=a)
    boite(bm, 2.4, 2.9, 1.25, 1.75, 0.6, h + 0.2, m=2)
    cylindre(bm, 3.6, -0.9, 1.5, 2.5, 0.09, 8 if pres else 6, m=3)


def emplacement(bm, pres, longueur, largeur, trait):
    """Emplacement d'avion, au ras du sol : dalle, cadre et axe de guidage jaunes,
    barre d'arrêt en travers de l'axe, vers l'avant (+X)."""
    lx, ly, t = longueur / 2, largeur / 2, trait
    boite(bm, -lx, lx, -ly, ly, 0.0, 0.04)
    z0, z1 = 0.04, 0.06
    for x0, x1, y0, y1 in ((-lx + t, lx - t, -ly + t, -ly + 2 * t), (-lx + t, lx - t, ly - 2 * t, ly - t),
                           (-lx + t, -lx + 2 * t, -ly + t, ly - t), (lx - 2 * t, lx - t, -ly + t, ly - t),
                           (-lx + 3 * t, lx - 3 * t, -t / 2, t / 2),
                           (0.45 * lx - t / 2, 0.45 * lx + t / 2, -0.2 * ly, 0.2 * ly)):
        boite(bm, x0, x1, y0, y1, z0, z1, m=1)


# ---------------------------------------------------------------------------
# Gabarits : volumes simples paramétrés par les dimensions publiques (à
# vérifier), dont sortent la plupart des provisoires. Matériau 0 : le damier ;
# 1 : noir (vitres, pneus, chenilles, pales) ; au-delà : propre au modèle.


def roues(bm, xs, voie, rayon, largeur, pres, m=1):
    """Une paire de roues par abscisse, à `voie` d'écartement (centre à centre)."""
    c = 14 if pres else 8
    for x in xs:
        for s in (-1, 1):
            roue(bm, x, s * voie / 2, rayon, rayon, largeur, c, m=m)


def essieux(x0, x1, n):
    """n essieux de x0 (arrière) à x1 (avant)."""
    return [x0] if n == 1 else [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]


def blinde(bm, pres, L, l, h, n, rayon, nez=0.2):
    """Blindé à roues : caisse à bas en V, avant incliné et vitré, n essieux."""
    g = rayon * 0.85
    a = l / 2
    c = loft(bm, [(-L / 2, a * 0.7, a * 0.9, g + 0.2, h * 0.94), (-L / 2 + 0.3, a * 0.72, a, g, h),
                  (L / 2 - L * nez, a * 0.72, a, g, h), (L / 2, a * 0.66, a * 0.86, g + 0.25, h - L * nez * 0.8)])
    vitrage(c, L / 2 - L * nez, L / 2 + 0.01, h - L * nez * 0.5)
    roues(bm, essieux(-L / 2 + rayon * 1.4, L / 2 - rayon * 1.7, n), l - 0.45, rayon, 0.42, pres)
    return c


def tourelleau(bm, x, z, pres, canon=1.0, y=0.0):
    """Tourelleau téléopéré et sa mitrailleuse, posé en z."""
    c = 12 if pres else 8
    cylindre(bm, x, y, z, z + 0.15, 0.4, c)
    boite(bm, x - 0.3, x + 0.25, y - 0.25, y + 0.25, z + 0.15, z + 0.45, arrondi=0.03 if pres else 0.0)
    boite(bm, x + 0.1, x + 0.1 + canon, y - 0.035, y + 0.035, z + 0.27, z + 0.34, m=1)


def mat(bm, x, y, z, h, pres, tete=0.25, m=0):
    """Mât télescopique et sa tête (radar, caméra, antenne)."""
    cylindre(bm, x, y, z, z + h, 0.06, 8 if pres else 6, m=1)
    boite(bm, x - tete, x + tete, y - tete, y + tete, z + h, z + h + tete * 1.2, m=m,
          arrondi=0.02 if pres else 0.0)


def antennes(bm, points, z, h, pres):
    for x, y in points:
        cylindre(bm, x, y, z, z + h, 0.015, 6 if pres else 4, m=1)


def caisson(bm, x0, x1, y0, y1, z0, z1, site=0.0, m=0, pivot=None):
    """Pavé relevé de `site` degrés autour de Y (lanceur, bras, rampe), autour de `pivot`."""
    v = boite(bm, x0, x1, y0, y1, z0, z1, m=m)
    if site:
        tourner(bm, v, Matrix.Rotation(math.radians(-site), 3, 'Y'), pivot or (x0, 0.0, z0))
    return v


def essieux_camion(L, cab, n, rayon):
    x_av = L / 2 - cab * 0.55
    x_ar = -L / 2 + rayon * 1.8
    if n == 2:
        return [x_ar, x_av]
    if n == 3:
        return [x_ar, x_ar + rayon * 2.4, x_av]
    return [x_ar, x_ar + rayon * 2.4, x_av - rayon * 2.4, x_av]


def camion(bm, pres, L, l, h, n, rayon, cab=2.3):
    """Camion : châssis, cabine avancée au pare-brise vitré, n essieux. Rend le z du
    plateau et l'abscisse de l'arrière de la cabine."""
    zc = rayon + 0.15
    boite(bm, -L / 2, L / 2 - 0.3, -l * 0.36, l * 0.36, zc, zc + 0.35, m=1)
    x1 = L / 2
    x0 = x1 - cab
    c = loft(bm, [(x0, l / 2, l / 2, zc, h), (x1 - 0.5, l / 2, l / 2 * 0.96, zc, h),
                  (x1, l / 2 * 0.98, l / 2 * 0.94, zc, zc + (h - zc) * 0.55)])
    vitrage(c, x1 - 0.5, x1 + 0.01, zc + (h - zc) * 0.6)
    roues(bm, essieux_camion(L, cab, n, rayon), l - 0.45, rayon, 0.45, pres)
    return zc + 0.35, x0


def plateau(bm, x0, x1, l, z, ridelle=0.5, m=0):
    boite(bm, x0, x1, -l / 2, l / 2, z, z + 0.12, m=m)
    for y0, y1 in ((-l / 2, -l / 2 + 0.06), (l / 2 - 0.06, l / 2)):
        boite(bm, x0, x1, y0, y1, z + 0.12, z + ridelle, m=m)
    boite(bm, x0, x0 + 0.06, -l / 2, l / 2, z + 0.12, z + ridelle, m=m)


def bache(bm, x0, x1, l, z, h, m=0):
    """Caisse bâchée : parois, toit arrondi."""
    a = l / 2
    loft(bm, [(x0, a, a, z, z + h * 0.75), (x1, a, a, z, z + h * 0.75)], m=m)
    loft(bm, [(x0, a, a * 0.55, z + h * 0.75, z + h), (x1, a, a * 0.55, z + h * 0.75, z + h)], m=m)


def citerne(bm, x0, x1, r, z, pres, m=0, ry=None):
    """Citerne d'axe X, posée en z (section elliptique si ry)."""
    c = 16 if pres else 10
    ry = ry or r
    fuseau(bm, [(x1, ry * 0.8, r * 0.8, z + r), (x1 - 0.25, ry, r, z + r), (x0 + 0.25, ry, r, z + r),
                (x0, ry * 0.8, r * 0.8, z + r)], c, m=m)


def voiture(bm, pres, L, l, h, ar, av, garde=0.16, rayon=0.32):
    """Voiture : caisse et pavillon vitré de ar à av (abscisses du bas des vitres),
    toit plein."""
    a = l / 2
    zc = garde + (h - garde) * 0.5
    loft(bm, [(-L / 2, a * 0.92, a * 0.95, garde + 0.08, zc - 0.05), (-L / 2 + 0.2, a, a, garde, zc),
              (L / 2 - 0.25, a, a, garde, zc - 0.05), (L / 2, a * 0.9, a * 0.92, garde + 0.12, zc - 0.18)])
    p = loft(bm, [(ar, a * 0.94, a * 0.92, zc - 0.01, zc), (ar + 0.3, a * 0.94, a * 0.8, zc - 0.01, h),
                  (av - 0.55, a * 0.94, a * 0.8, zc - 0.01, h), (av, a * 0.94, a * 0.92, zc - 0.01, zc)], m=1)
    for f in faces_de(p):
        if f.calc_center_median().z > h - 0.01:
            f.material_index = 0
    roues(bm, (-L / 2 + rayon * 2.2, L / 2 - rayon * 2.5), l - 0.25, rayon, 0.22, pres)


def gyrophares(bm, x, z, l, m=2):
    boite(bm, x - 0.12, x + 0.12, -l * 0.35, l * 0.35, z, z + 0.1, m=m)


def epave(construire, affaisse=0.18, roulis=4.0):
    """Épave d'un modèle : affaissée, penchée (pneus crevés), sa teinte rouillée."""
    def f(bm, pres):
        construire(bm, pres)
        v = bm.verts[:]
        tourner(bm, v, Matrix.Rotation(math.radians(roulis), 3, 'X'))
        bmesh.ops.translate(bm, vec=(0.0, 0.0, -affaisse), verts=v)
    return f


def chenilles(bm, pres, L, l, h, larg=0.6, hc=0.95):
    """Deux chenilles, la caisse entre elles et les garde-boue."""
    a = 0.05 if pres else 0.0
    for s in (-1, 1):
        boite(bm, -L / 2, L / 2, *sorted((s * (l / 2 - larg), s * l / 2)), 0.0, hc, m=1,
              arrondi=0.25 if pres else 0.0)
    boite(bm, -L / 2 + 0.2, L / 2 - 0.2, -(l / 2 - larg), l / 2 - larg, 0.4, h, arrondi=a)
    boite(bm, -L / 2 + 0.1, L / 2 - 0.1, -l / 2, l / 2, hc - 0.06, hc + 0.06, arrondi=a)


def moto_(bm, pres, L, h, scooter=False):
    c = 12 if pres else 8
    for x in (-L / 2 + 0.33, L / 2 - 0.33):
        roue(bm, x, 0.0, 0.32, 0.32, 0.12, c, m=1)
    if scooter:
        boite(bm, -L / 2 + 0.2, L / 2 - 0.45, -0.2, 0.2, 0.3, 0.55)
        boite(bm, L / 2 - 0.55, L / 2 - 0.35, -0.25, 0.25, 0.3, h - 0.1)
    else:
        boite(bm, -L / 2 + 0.3, L / 2 - 0.4, -0.18, 0.18, 0.45, 0.9)
        poutre(bm, (L / 2 - 0.33, 0.0, 0.32), (L / 2 - 0.55, 0.0, h - 0.1), 0.06, m=1)
    boite(bm, -0.4, 0.2, -0.17, 0.17, h * 0.68, h * 0.78, m=1)
    boite(bm, L / 2 - 0.6, L / 2 - 0.5, -0.35, 0.35, h - 0.12, h - 0.06, m=1)


# --- Véhicules terrestres -------------------------------------------------------


def griffon(bm, pres, variante):
    """Griffon (VBMR) : 7,8 m de long, 2,55 m de large, 3,3 m de haut ; 6 × 6."""
    blinde(bm, pres, 7.8, 2.55, 2.85, 3, 0.6, nez=0.18)
    if variante == 'vss':
        # Sanitaire : caisse rehaussée à l'arrière, croix rouges.
        boite(bm, -3.9, 0.4, -1.1, 1.1, 2.85, 3.2, arrondi=0.04 if pres else 0.0)
        croix_rouge(bm, -1.7, 0.0, 3.2, 1.1, 'Z')
        croix_rouge(bm, -1.7, -1.28, 2.0, 0.9, '-Y')
    else:
        # Génie : tourelleau, lame de déblaiement repliée à l'avant, outils sur le toit.
        tourelleau(bm, 0.3, 2.85, pres)
        caisson(bm, 3.9, 4.15, -1.25, 1.25, 0.3, 1.2)
        boite(bm, -3.5, -0.5, -1.0, 1.0, 2.85, 3.05)


def vbci_vpc(bm, pres):
    """VBCI VPC : 7,6 × 2,98 × 3,0 m ; 8 × 8, sans tourelle, mât et antennes."""
    blinde(bm, pres, 7.6, 2.98, 2.3, 4, 0.6, nez=0.2)
    boite(bm, -3.6, 1.0, -1.2, 1.2, 2.3, 2.6, arrondi=0.04 if pres else 0.0)
    tourelleau(bm, 0.0, 2.6, pres, canon=0.8)
    antennes(bm, [(-3.4, 1.2), (-3.4, -1.2), (-2.5, 1.2)], 2.6, 2.2, pres)
    mat(bm, -2.0, 0.0, 2.6, 1.0, pres, tete=0.2)


def serval_caisse(bm, pres):
    """Caisse du Serval (6,0 × 2,5 × 2,5 m) sans son tourelleau : celle de serval()."""
    c = 16 if pres else 10
    caisse = loft(bm, [(-3.0, 0.8, 1.2, 0.6, 2.5), (1.6, 0.8, 1.2, 0.6, 2.5), (2.4, 0.8, 1.2, 0.6, 1.6),
                       (3.0, 0.75, 1.1, 0.7, 1.3)])
    vitrage(caisse, 1.65, 2.35, 1.7)
    for x in (-1.9, 1.9):
        for y in (-1.0, 1.0):
            roue(bm, x, y, 0.55, 0.55, 0.45, c, m=1)


def serval_variante(bm, pres, equipement):
    serval_caisse(bm, pres)
    z = 2.5
    if equipement == 'mct':
        tourelleau(bm, -0.5, z, pres, canon=0.6)
        caisson(bm, -1.1, 0.2, 0.3, 0.6, z + 0.45, z + 0.75, site=8)
    elif equipement == 'lad':
        tourelleau(bm, -0.3, z, pres)
        mat(bm, -2.2, 0.0, z, 1.2, pres, tete=0.3)
    elif equipement == 'mistral':
        boite(bm, -1.2, 0.0, -0.4, 0.4, z, z + 0.35)
        for y in (-0.45, 0.45):
            caisson(bm, -1.3, 0.6, y - 0.15, y + 0.15, z + 0.5, z + 0.8, site=12)
    elif equipement == 'genie':
        tourelleau(bm, -0.3, z, pres)
        caisson(bm, 3.0, 3.25, -1.2, 1.2, 0.3, 1.0)
    elif equipement == 'nrbc':
        tourelleau(bm, -0.3, z, pres)
        boite(bm, -2.8, -1.6, -0.6, 0.6, z, z + 0.4, m=2)
        antennes(bm, [(-2.6, 0.9)], z, 1.2, pres)
    else:
        mat(bm, -1.5, 0.0, z, 1.6, pres, tete=0.35)
        antennes(bm, [(-2.6, 0.9), (-2.6, -0.9), (0.5, 0.9)], z, 1.5, pres)


def vbl_variante(bm, pres, variante):
    """VBL (3,8 × 2,02 × 1,7 m) ; VB2L plus long (4,4 m) et plus haut."""
    c = 16 if pres else 10
    if variante == 'vb2l':
        caisse = loft(bm, [(-2.2, 0.9, 0.85, 0.45, 1.95), (0.85, 0.95, 0.85, 0.45, 1.95),
                           (1.55, 0.95, 0.9, 0.45, 1.15), (2.2, 0.9, 0.85, 0.5, 1.0)])
        vitrage(caisse, 0.9, 1.5, 1.2)
        xs = (-1.5, 1.5)
        antennes(bm, [(-1.9, 0.8), (-1.9, -0.8), (-1.0, 0.8)], 1.95, 2.0, pres)
    else:
        caisse = loft(bm, [(-1.9, 0.9, 0.85, 0.45, 1.7), (0.55, 0.95, 0.85, 0.45, 1.7),
                           (1.25, 0.95, 0.9, 0.45, 1.15), (1.9, 0.9, 0.85, 0.5, 1.0)])
        vitrage(caisse, 0.6, 1.2, 1.2)
        xs = (-1.25, 1.25)
    for x in xs:
        for y in (-0.85, 0.85):
            roue(bm, x, y, 0.42, 0.42, 0.3, c, m=1)
    if variante == 'ultima':
        tourelleau(bm, -0.3, 1.7, pres)
    elif variante == 'porte-missiles':
        cylindre(bm, -0.3, 0.0, 1.7, 1.85, 0.45, c)
        caisson(bm, -0.9, 0.5, -0.12, 0.12, 2.0, 2.25, site=6)
        boite(bm, -0.5, -0.2, -0.3, 0.3, 1.85, 2.2)


def caesar_mk2(bm, pres):
    """CAESAR Mk II : 10,0 × 2,55 × 3,7 m (à vérifier) ; 6 × 6 à cabine blindée,
    canon de 155 mm en route vers l'avant, bêche à l'arrière."""
    z, xc = camion(bm, pres, 10.0, 2.55, 3.0, 3, 0.62, cab=2.6)
    boite(bm, -4.6, xc, -1.15, 1.15, z, z + 0.8)
    caisson(bm, -5.0, -4.6, -1.0, 1.0, 0.3, 1.6, site=-25, pivot=(-4.6, 0.0, 1.6))
    cylindre(bm, -2.4, 0.0, z + 0.8, z + 1.3, 0.6, 12 if pres else 8)
    fuseau(bm, [(5.4, 0.1, 0.1, 3.05), (-2.6, 0.12, 0.12, 3.05)], 10 if pres else 6, m=1)
    boite(bm, -3.2, -1.6, -0.45, 0.45, 2.7, 3.35)


def camion_bache(bm, pres, L, l, h_cab, h, n, rayon):
    z, xc = camion(bm, pres, L, l, h_cab, n, rayon)
    bache(bm, -L / 2, xc - 0.1, l, z, h - z)


def camion_plateau(bm, pres, L, l, h_cab, n, rayon, crochet=False):
    z, xc = camion(bm, pres, L, l, h_cab, n, rayon)
    plateau(bm, -L / 2, xc - 0.1, l, z)
    if crochet:
        caisson(bm, xc - 1.0, xc - 0.6, -0.3, 0.3, z, z + 1.4, site=-15, pivot=(xc - 0.6, 0.0, z))


def camion_citerne_(bm, pres, L, l, h_cab, n, rayon, r):
    z, xc = camion(bm, pres, L, l, h_cab, n, rayon)
    citerne(bm, -L / 2 + 0.1, xc - 0.2, r, z, pres)


def camion_caisse(bm, pres, L, l, h_cab, h, n, rayon):
    z, xc = camion(bm, pres, L, l, h_cab, n, rayon)
    boite(bm, -L / 2, xc - 0.1, -l / 2, l / 2, z, h)


def semi(bm, pres, citerne_=False):
    """Semi-remorque : tracteur et remorque de 13,6 m ; 16,5 × 2,55 × 4,0 m, à caisse ou
    citerne."""
    c = loft(bm, [(5.0, 1.27, 1.27, 0.9, 3.8), (7.7, 1.27, 1.22, 0.9, 3.8), (8.25, 1.25, 1.2, 0.9, 2.4)])
    vitrage(c, 7.7, 8.26, 2.7)
    boite(bm, 3.0, 8.0, -0.9, 0.9, 0.9, 1.25, m=1)
    roues(bm, (3.8, 7.2), 2.0, 0.52, 0.5, pres)
    if citerne_:
        citerne(bm, -8.25, 4.6, 1.3, 1.1, pres, ry=1.25)
        boite(bm, -8.25, 4.6, -0.8, 0.8, 1.0, 1.3, m=1)
    else:
        boite(bm, -8.25, 4.6, -1.27, 1.27, 1.2, 4.0)
    roues(bm, (-6.8, -5.5, -4.2), 2.0, 0.5, 0.5, pres)


def fardier(bm, pres):
    """Fardier : 2,6 × 1,5 × 1,2 m, petit porteur 4 × 4 à plateau."""
    roues(bm, (-0.85, 0.85), 1.3, 0.33, 0.25, pres)
    boite(bm, -1.3, 1.3, -0.62, 0.62, 0.4, 0.6)
    plateau(bm, -1.3, 0.3, 1.24, 0.6, ridelle=0.3)
    boite(bm, 0.4, 0.8, -0.5, 0.5, 0.6, 1.0)
    boite(bm, 0.9, 1.0, -0.3, 0.3, 0.6, 1.2, m=1)


def quad(bm, pres):
    """Quad : 2,2 × 1,2 × 1,2 m."""
    roues(bm, (-0.7, 0.7), 0.95, 0.3, 0.28, pres)
    boite(bm, -0.9, 0.9, -0.38, 0.38, 0.35, 0.75, arrondi=0.05 if pres else 0.0)
    boite(bm, -0.3, 0.2, -0.2, 0.2, 0.75, 0.9, m=1)
    boite(bm, 0.5, 0.6, -0.4, 0.4, 1.05, 1.1, m=1)
    poutre(bm, (0.7, 0.0, 0.6), (0.55, 0.0, 1.1), 0.05, m=1)


def dcl(bm, pres):
    """DCL (dépanneur de char Leclerc) : 9,6 × 3,7 × 2,9 m ; chenillé, lame, grue repliée."""
    chenilles(bm, pres, 8.6, 3.7, 2.3)
    boite(bm, -4.3, 0.5, -1.4, 1.4, 2.3, 2.9)
    caisson(bm, 4.3, 4.8, -1.8, 1.8, 0.0, 1.2)
    poutre(bm, (-2.5, 0.6, 2.9), (3.2, 0.6, 3.2), 0.35)
    boite(bm, 1.0, 2.6, -1.2, -0.2, 2.3, 2.8, m=1)


def depanneur_roues(bm, pres):
    """Dépanneur à roues : 9,8 × 2,55 × 3,6 m ; 6 × 6, grue arrière repliée."""
    z, xc = camion(bm, pres, 9.8, 2.55, 3.4, 3, 0.6)
    boite(bm, -4.9, xc - 0.1, -1.15, 1.15, z, z + 0.9)
    poutre(bm, (-4.2, 0.0, z + 0.9), (xc - 0.4, 0.0, 3.5), 0.35)
    caisson(bm, -5.1, -4.9, -0.8, 0.8, 0.4, 1.4)


def porte_char(bm, pres):
    """Tracteur porte-char et sa semi-remorque : 20 × 3,0 × 3,6 m, à vide."""
    # Tracteur (avant) : 7,5 m.
    a = 0.04 if pres else 0.0
    c = loft(bm, [(7.4, 1.27, 1.27, 0.95, 3.6), (9.4, 1.27, 1.22, 0.95, 3.6), (10.0, 1.25, 1.2, 0.95, 2.4)])
    vitrage(c, 9.4, 10.01, 2.7)
    boite(bm, 2.5, 10.0, -0.9, 0.9, 0.95, 1.35, m=1)
    roues(bm, (3.3, 4.8, 6.3, 9.0), 2.1, 0.6, 0.5, pres)
    # Semi-remorque : col de cygne, plateau surbaissé, rampes.
    boite(bm, 2.2, 5.0, -1.5, 1.5, 1.35, 1.75, arrondi=a)
    boite(bm, -10.0, 2.2, -1.5, 1.5, 0.75, 1.05, arrondi=a)
    for y in (-1.0, 1.0):
        caisson(bm, -10.6, -10.0, y - 0.35, y + 0.35, 0.75, 0.9, site=-30, pivot=(-10.0, 0.0, 0.9))
    roues(bm, (-8.8, -7.6, -6.4, -5.2), 2.6, 0.45, 0.6, pres)
    for x in range(-10, 3, 2):
        boite(bm, x, x + 0.05, -1.5, 1.5, 1.05, 1.1, m=1)


def ebg(bm, pres):
    """EBG VT : 7,9 × 3,4 × 2,9 m (lame comprise) ; chenillé, lame avant, bras arrière."""
    chenilles(bm, pres, 6.8, 3.4, 1.9)
    boite(bm, -1.0, 1.6, -1.2, 0.2, 1.9, 2.9)
    caisson(bm, 3.4, 3.65, -1.8, 1.8, 0.0, 1.0)
    poutre(bm, (-3.0, 0.8, 1.9), (-1.0, 0.8, 2.7), 0.25)
    poutre(bm, (-1.0, 0.8, 2.7), (-3.6, 0.8, 1.2), 0.2)


def egame(bm, pres):
    """EGAME : 9,8 × 2,55 × 3,4 m ; pelle sur roues, bras replié vers l'avant."""
    roues(bm, (-2.6, -1.2, 2.2), 2.1, 0.6, 0.5, pres)
    boite(bm, -3.6, 3.0, -1.2, 1.2, 0.8, 1.4)
    c = loft(bm, [(-0.5, 1.2, 1.2, 1.4, 3.3), (1.0, 1.2, 1.15, 1.4, 3.3), (1.3, 1.2, 1.1, 1.4, 2.4)])
    vitrage(c, 1.0, 1.31, 2.4)
    boite(bm, -3.6, -0.6, -1.2, 1.2, 1.4, 2.5)
    poutre(bm, (0.0, -0.8, 1.8), (3.5, -0.8, 3.0), 0.3)
    poutre(bm, (3.5, -0.8, 3.0), (4.6, -0.8, 1.0), 0.25)
    boite(bm, 4.3, 4.9, -1.2, -0.4, 0.3, 1.0, m=1)
    caisson(bm, -4.9, -4.6, -1.2, 1.2, 0.4, 1.2)


def sprat(bm, pres, travure):
    """SPRAT : 12,4 × 2,55 × 4,0 m (avec travure) ; 8 × 8, travure repliée sur le dos."""
    z, xc = camion(bm, pres, 12.4, 2.55, 3.3, 4, 0.6, cab=2.5)
    boite(bm, -6.2, xc - 0.1, -1.0, 1.0, z, z + 0.4, m=1)
    if travure:
        for y in (-0.75, 0.75):
            boite(bm, -6.0, xc - 0.2, y - 0.5, y + 0.5, z + 0.4, 4.0)


def pfm_porteur(bm, pres):
    """PFM, module sur camion : 10,9 × 2,55 × 3,9 m ; 8 × 8, module plié sur le dos."""
    z, xc = camion(bm, pres, 10.9, 2.55, 3.2, 4, 0.6)
    boite(bm, -5.4, xc - 0.2, -1.27, 1.27, z, 3.9, m=2)
    for x in (-4.0, -1.6):
        boite(bm, x - 0.05, x + 0.05, -1.28, 1.28, z, 3.91, m=1)


def souvim(bm, pres, neutralisation):
    """SOUVIM : 6,1 × 2,5 × 3,0 m ; véhicule protégé, panneau de détection ou rouleaux."""
    blinde(bm, pres, 6.1, 2.5, 3.0, 2, 0.55, nez=0.15)
    if neutralisation:
        for y in (-0.8, 0.8):
            roue(bm, 4.3, y, 0.35, 0.35, 0.7, 12 if pres else 8)
        poutre(bm, (3.0, 0.0, 0.9), (4.3, 0.0, 0.4), 0.15)
    else:
        caisson(bm, 3.3, 4.4, -1.3, 1.3, 0.2, 0.35, m=2)
        poutre(bm, (3.0, 0.0, 0.9), (3.8, 0.0, 0.35), 0.15)


def buffalo(bm, pres):
    """Buffalo : 8,2 × 2,6 × 4,0 m ; 6 × 6 haut sur roues, bras articulé à l'avant."""
    blinde(bm, pres, 8.2, 2.6, 3.4, 3, 0.65, nez=0.15)
    boite(bm, -3.5, 2.0, -1.2, 1.2, 3.4, 4.0, arrondi=0.04 if pres else 0.0)
    poutre(bm, (2.0, -0.9, 2.8), (5.2, -0.9, 2.0), 0.2)
    poutre(bm, (5.2, -0.9, 2.0), (5.6, -0.9, 0.4), 0.15)


# Trains : origine au rail, au milieu du véhicule.
def bogies(bm, pres, xs):
    for x in xs:
        boite(bm, x - 1.3, x + 1.3, -1.0, 1.0, 0.25, 0.8, m=1)
        for dx in (-0.9, 0.9):
            roue(bm, x + dx, 0.0, 0.45, 0.45, 1.5, 12 if pres else 8, m=1)


def locomotive(bm, pres):
    """Locomotive électrique (fret) : 19,5 × 3,0 × 4,3 m, deux cabines, pantographe."""
    bogies(bm, pres, (-6.0, 6.0))
    c = loft(bm, [(-9.75, 1.4, 1.3, 1.1, 3.4), (-9.2, 1.5, 1.4, 1.1, 4.0), (9.2, 1.5, 1.4, 1.1, 4.0),
                  (9.75, 1.4, 1.3, 1.1, 3.4)])
    vitrage(c, 9.2, 9.76, 3.0)
    vitrage(c, -9.76, -9.2, 3.0)
    poutre(bm, (3.0, 0.0, 4.0), (4.2, 0.0, 4.6), 0.06, m=1)
    boite(bm, 3.8, 4.6, -0.8, 0.8, 4.55, 4.6, m=1)


def wagon(bm, pres, genre):
    """Wagons de 19,6 m (plat, porte-conteneurs) ou 16 m (citerne)."""
    L = 16.0 if genre == 'citerne' else 19.6
    bogies(bm, pres, (-L / 2 + 2.5, L / 2 - 2.5))
    if genre == 'citerne':
        boite(bm, -L / 2, L / 2, -1.3, 1.3, 0.8, 1.1)
        citerne(bm, -L / 2 + 0.3, L / 2 - 0.3, 1.45, 1.1, pres)
    elif genre == 'conteneurs':
        boite(bm, -L / 2, L / 2, -0.6, 0.6, 0.8, 1.1)
        for x in (-L / 2, -L / 6, L / 6, L / 2 - 0.2):
            boite(bm, x, x + 0.2, -1.3, 1.3, 0.9, 1.2)
    else:
        boite(bm, -L / 2, L / 2, -1.45, 1.45, 0.8, 1.25)
        for x in range(-9, 10, 3):
            for y in (-1.4, 1.4):
                boite(bm, x - 0.05, x + 0.05, y - 0.05, y + 0.05, 1.25, 1.9, m=1)


def rame(bm, pres):
    """Rame électrique, une voiture motrice : 26,5 × 2,9 × 4,0 m, nez profilé à l'avant."""
    bogies(bm, pres, (-10.5, 10.5))
    c = loft(bm, [(-13.25, 1.45, 1.4, 0.9, 3.9), (11.0, 1.45, 1.4, 0.9, 3.9), (12.6, 1.4, 1.2, 0.9, 3.5),
                  (13.25, 1.2, 0.8, 0.9, 2.2)])
    vitrage(c, 11.0, 12.7, 2.6)
    for x in range(-12, 10, 2):
        boite(bm, x, x + 1.4, -1.46, 1.46, 2.2, 3.0, m=1)
    poutre(bm, (-6.0, 0.0, 3.9), (-4.8, 0.0, 4.5), 0.06, m=1)


def voiture_gendarmerie(bm, pres):
    """Voiture de patrouille : SUV de 4,6 × 1,85 × 1,65 m, rampe lumineuse bleue."""
    voiture(bm, pres, 4.6, 1.85, 1.65, -2.1, 1.2, garde=0.2, rayon=0.35)
    gyrophares(bm, -0.2, 1.65, 1.85)


def fourgon_(bm, pres, L, l, h, toit=None):
    """Fourgon : caisse haute, cabine courte vitrée."""
    a = l / 2
    c = loft(bm, [(-L / 2, a, a, 0.35, h), (L / 2 - 1.3, a, a, 0.35, h), (L / 2 - 0.7, a, a * 0.95, 0.35, h * 0.75),
                  (L / 2, a * 0.95, a * 0.92, 0.4, h * 0.45)])
    vitrage(c, L / 2 - 1.3, L / 2 - 0.69, h * 0.55)
    roues(bm, (-L / 2 + 1.0, L / 2 - 0.9), l - 0.25, 0.36, 0.25, pres)
    if toit:
        gyrophares(bm, L / 2 - 1.5, h, l, m=toit)


def centaure(bm, pres):
    """Centaure (gendarmerie) : 6,3 × 2,55 × 2,9 m ; blindé 4 × 4, lame à l'avant."""
    blinde(bm, pres, 6.3, 2.55, 2.7, 2, 0.6, nez=0.2)
    caisson(bm, 3.15, 3.4, -1.3, 1.3, 0.3, 1.1)
    gyrophares(bm, 0.0, 2.7, 2.55)


def pompiers(bm, pres, genre):
    """Fourgon-pompe (7,6 m), camion-citerne feux de forêts (7,0 m), échelle (10,5 m)."""
    if genre == 'fpt':
        z, xc = camion(bm, pres, 7.6, 2.5, 3.0, 2, 0.5, cab=2.6)
        boite(bm, -3.8, xc - 0.1, -1.25, 1.25, z, 3.2)
    elif genre == 'ccf':
        z, xc = camion(bm, pres, 7.0, 2.5, 3.1, 2, 0.55, cab=2.3)
        boite(bm, -3.5, xc - 0.1, -1.2, 1.2, z, 2.9)
        citerne(bm, -3.3, xc - 0.4, 0.5, 2.0, pres)
    else:
        z, xc = camion(bm, pres, 10.5, 2.5, 3.1, 3, 0.55, cab=2.5)
        boite(bm, -5.2, xc - 0.1, -1.25, 1.25, z, 2.5)
        cylindre(bm, -3.6, 0.0, 2.5, 2.9, 0.8, 12 if pres else 8)
        caisson(bm, -4.2, 5.0, -0.5, 0.5, 2.9, 3.3, m=1)
    gyrophares(bm, 7.6 / 2 - 1.0 if genre == 'fpt' else 2.6, 3.1, 2.5)


def ambulance(bm, pres):
    """Ambulance : 5,9 × 2,05 × 2,7 m, croix et gyrophares."""
    fourgon_(bm, pres, 5.9, 2.05, 2.7, toit=4)
    croix_rouge(bm, -1.0, 0.0, 2.7, 0.9, 'Z')
    croix_rouge(bm, -1.0, -1.03, 1.6, 0.7, '-Y')


def car_(bm, pres, L, l, h, urbain):
    """Bus (12 m, plancher bas) ou car (12,5 m) : caisse, vitres en bande, pare-brise."""
    a = l / 2
    garde = 0.3 if urbain else 0.45
    c = loft(bm, [(-L / 2, a, a * 0.98, garde, h), (L / 2 - 0.3, a, a * 0.98, garde, h), (L / 2, a * 0.97, a * 0.95, garde, h - 0.25)])
    vitrage(c, L / 2 - 0.31, L / 2 + 0.01, garde + 0.9)
    zv = garde + (0.8 if urbain else 1.3)
    boite(bm, -L / 2 + 0.6, L / 2 - 0.6, -a - 0.01, a + 0.01, zv, h - 0.25, m=1)
    roues(bm, (-L / 2 + 3.2, L / 2 - 2.6), l - 0.3, 0.5, 0.35, pres)


def tracteur_agricole(bm, pres):
    """Tracteur agricole : 4,5 × 2,3 × 2,9 m ; grandes roues arrière, cabine vitrée."""
    c = 14 if pres else 8
    for y in (-0.95, 0.95):
        roue(bm, -1.1, y, 0.85, 0.85, 0.55, c, m=1)
        roue(bm, 1.5, y, 0.5, 0.5, 0.4, c, m=1)
    boite(bm, -1.4, 2.2, -0.5, 0.5, 0.6, 1.6)
    boite(bm, -1.6, -0.1, -0.7, 0.7, 1.4, 2.9, m=1)
    boite(bm, -1.7, 0.0, -0.75, 0.75, 2.85, 2.95)


def remorque_agricole(bm, pres):
    """Remorque agricole : 6,5 × 2,45 × 2,2 m, benne et timon."""
    roues(bm, (-1.0, 0.2), 2.0, 0.5, 0.4, pres)
    boite(bm, -3.0, 2.6, -1.22, 1.22, 1.0, 1.15)
    for y0, y1 in ((-1.22, -1.17), (1.17, 1.22)):
        boite(bm, -3.0, 2.6, y0, y1, 1.15, 2.2)
    boite(bm, -3.0, -2.95, -1.22, 1.22, 1.15, 2.2)
    boite(bm, 2.55, 2.6, -1.22, 1.22, 1.15, 2.2)
    poutre(bm, (2.6, 0.0, 0.9), (3.25, 0.0, 0.6), 0.1, m=1)


def pelle_mecanique(bm, pres):
    """Pelle mécanique sur chenilles : 9,5 × 2,9 × 3,1 m, bras replié vers l'avant."""
    chenilles(bm, pres, 4.4, 2.9, 1.0, larg=0.6, hc=1.0)
    cylindre(bm, 0.0, 0.0, 1.0, 1.2, 1.2, 12 if pres else 8)
    boite(bm, -2.6, 0.8, -1.3, 1.3, 1.2, 2.3)
    boite(bm, 0.0, 0.9, -1.3, -0.4, 2.3, 3.1, m=1)
    poutre(bm, (0.6, 0.0, 2.0), (3.6, 0.0, 3.0), 0.4)
    poutre(bm, (3.6, 0.0, 3.0), (4.6, 0.0, 0.8), 0.3)
    boite(bm, 4.2, 4.75, -0.5, 0.5, 0.2, 0.9, m=1)


def chargeuse(bm, pres):
    """Chargeuse : 7,5 × 2,6 × 3,3 m ; quatre grandes roues, godet à l'avant."""
    roues(bm, (-1.5, 1.3), 2.0, 0.75, 0.55, pres)
    boite(bm, -3.2, 2.2, -0.9, 0.9, 0.8, 1.7)
    boite(bm, -0.6, 0.6, -0.8, 0.8, 1.7, 3.3, m=1)
    boite(bm, -0.7, 0.7, -0.85, 0.85, 3.25, 3.35)
    for y in (-0.7, 0.7):
        poutre(bm, (1.5, y, 1.5), (3.0, y, 0.8), 0.2)
    boite(bm, 3.0, 3.75, -1.3, 1.3, 0.2, 1.2)


def bulldozer(bm, pres):
    """Bulldozer : 5,5 × 3,4 × 3,2 m ; chenillé, lame avant, cabine."""
    chenilles(bm, pres, 4.2, 2.6, 1.6, larg=0.55, hc=0.9)
    boite(bm, -1.6, 0.2, -0.8, 0.8, 1.6, 3.2, m=1)
    caisson(bm, 2.4, 2.75, -1.7, 1.7, 0.0, 1.4)
    for y in (-1.2, 1.2):
        poutre(bm, (0.5, y, 0.8), (2.4, y, 0.6), 0.15, m=1)


def grue_mobile(bm, pres):
    """Grue mobile : 13,2 × 2,75 × 3,9 m ; porteur 4 essieux, flèche couchée vers l'avant."""
    z, xc = camion(bm, pres, 13.2, 2.75, 3.0, 4, 0.6, cab=2.2)
    boite(bm, -6.6, xc - 0.1, -1.3, 1.3, z, z + 0.7)
    boite(bm, -5.6, -2.8, -1.2, 1.2, z + 0.7, 3.0)
    caisson(bm, -4.5, 6.4, -0.45, 0.45, 3.0, 3.8)


# --- Aéronefs (posés sur leur train, puis centrés) ----------------------------


def helice_(bm, x, y, z, rayon, pales, cotes, moyeu=1.0, m=1):
    """Hélice d'axe X à l'échelle du moyeu (1 : celle de l'A400M)."""
    fuseau(bm, [(x + 0.75 * moyeu, 0, 0, z), (x + 0.3 * moyeu, 0.38 * moyeu, 0.38 * moyeu, z),
                (x - 0.15 * moyeu, 0.5 * moyeu, 0.5 * moyeu, z)], cotes, m, y)
    for k in range(pales):
        v = boite(bm, -0.03 * moyeu, 0.03 * moyeu, -0.17 * moyeu, 0.17 * moyeu, 0.4 * moyeu, rayon, m)
        tourner(bm, v, Matrix.Rotation(math.radians(35), 3, 'Z'))
        tourner(bm, v, Matrix.Rotation(2 * math.pi * k / pales, 3, 'X'))
        bmesh.ops.translate(bm, vec=(x, y, z), verts=v)


def aile(bm, x_ba, corde, env, z, fleche=0.0, effile=0.45, y0=0.0, ep=None, m=0, dz=0.0):
    """Deux demi-ailes, de la racine (y0) au bout (env / 2), bord d'attaque en flèche."""
    ep = ep or corde * 0.12
    for s in (-1, 1):
        surface(bm, ((x_ba, s * y0, z), (x_ba - corde, s * y0, z), ep),
                ((x_ba - fleche, s * env / 2, z + dz), (x_ba - fleche - corde * effile, s * env / 2, z + dz), ep * 0.5),
                (0, 0, 1), m)


def derive(bm, x_ba, corde, h, z0, fleche, m=0, y=0.0):
    surface(bm, ((x_ba, y, z0), (x_ba - corde, y, z0), corde * 0.1),
            ((x_ba - fleche, y, z0 + h), (x_ba - fleche - corde * 0.55, y, z0 + h), corde * 0.05), (0, 1, 0), m)


def fuselage(bm, L, r, zc, c, nez=0.1, queue=0.28, monte=0.6, m=0):
    """Fuselage d'axe X : nez arrondi, queue qui remonte de `monte` × r."""
    x1, x0 = L / 2, -L / 2
    return fuseau(bm, [(x1, 0, 0, zc), (x1 - 0.015 * L, r * 0.45, r * 0.4, zc), (x1 - nez * L * 0.5, r * 0.85, r * 0.8, zc),
                       (x1 - nez * L, r, r, zc), (x0 + queue * L, r, r, zc),
                       (x0 + 0.05 * L, r * 0.35, r * 0.3, zc + monte * r), (x0, 0, 0, zc + monte * r)], c, m=m)


def poste(corps, L, nez, zc, r):
    """Vitrage du poste de pilotage : le haut du nez."""
    for f in faces_de(corps):
        p = f.calc_center_median()
        if L / 2 - nez * L * 1.1 < p.x < L / 2 - nez * L * 0.35 and p.z > zc + r * 0.35:
            f.material_index = 1


def nacelle(bm, x, y, z, longueur, r, c, m=0):
    fuseau(bm, [(x, r * 0.75, r * 0.75, z), (x - 0.25 * longueur, r, r, z), (x - longueur, r * 0.3, r * 0.3, z)], c, m, y)


def train(bm, pres, avant, arriere, voie, rayon=0.45, z_fus=1.0):
    """Train d'atterrissage : roue avant, deux principales, jambes jusqu'au fuselage."""
    c = 12 if pres else 8
    roue(bm, avant, 0.0, rayon * 0.8, rayon * 0.8, 0.25, c, m=1)
    boite(bm, avant - 0.06, avant + 0.06, -0.06, 0.06, rayon * 0.8, z_fus, m=1)
    for s in (-1, 1):
        roue(bm, arriere, s * voie / 2, rayon, rayon, 0.3, c, m=1)
        poutre(bm, (arriere, s * voie / 2, rayon), (arriere, s * voie * 0.25, z_fus), 0.08, m=1)


def centrer(bm, H):
    bmesh.ops.translate(bm, vec=(0.0, 0.0, -H / 2), verts=bm.verts[:])


def rafale(bm, pres, biplace=False, crosse=False):
    """Rafale : 15,3 m de long, 10,9 m d'envergure, 5,3 m de haut ; aile delta, plans
    canard, une dérive, deux réacteurs ; B : biplace ; M : crosse d'appontage."""
    c = 16 if pres else 10
    zc = 1.85
    fuseau(bm, [(7.65, 0, 0, zc - 0.15), (6.9, 0.3, 0.3, zc - 0.08), (5.5, 0.55, 0.55, zc), (3.0, 0.8, 0.7, zc),
                (-1.0, 1.1, 0.7, zc), (-6.4, 1.0, 0.6, zc), (-7.6, 0.75, 0.55, zc)], c)
    long = 2.7 if biplace else 1.8
    fuseau(bm, [(5.7, 0, 0, zc + 0.45), (5.0, 0.36, 0.36, zc + 0.6), (5.0 - long, 0.36, 0.36, zc + 0.6),
                (5.0 - long - 0.9, 0, 0, zc + 0.5)], c, m=1)
    aile(bm, 1.5, 7.5, 10.9, zc - 0.15, fleche=5.2, effile=0.25, y0=0.9, ep=0.35)
    aile(bm, 3.6, 1.4, 4.0, zc + 0.2, fleche=1.0, effile=0.5, y0=0.7, ep=0.1)
    derive(bm, -3.0, 3.4, 2.75, zc + 0.6, fleche=2.4)
    for s in (-1, 1):
        boite(bm, 0.0, 3.2, *sorted((s * 0.6, s * 1.15)), zc - 0.9, zc - 0.25)
    for y in (-0.45, 0.45):
        fuseau(bm, [(-7.4, 0.42, 0.42, zc - 0.1), (-7.9, 0.38, 0.38, zc - 0.1)], c, m=1, y=y)
    train(bm, pres, 4.0, -1.2, 2.7, 0.4, zc - 0.5)
    if crosse:
        poutre(bm, (-5.0, 0.0, zc - 0.6), (-7.0, 0.0, zc - 1.1), 0.08, m=2)
    centrer(bm, 5.3)


def cargo(bm, pres, L, env, H, r, moteurs, r_helice, pales, en_t=True, pods=False, z_aile=None, flotteurs=False):
    """Avion de transport à aile haute et turbopropulseurs (C-130, Dash 8, Canadair)."""
    c = 16 if pres else 10
    zc = r + (0.9 if not flotteurs else 0.3)
    corps = fuselage(bm, L, r, zc, c)
    poste(corps, L, 0.1, zc, r)
    za = z_aile or zc + r * 0.95
    aile(bm, L * 0.12, env * 0.11, env, za, fleche=env * 0.02, effile=0.55, ep=env * 0.011)
    for k, y in enumerate(moteurs):
        for s in (-1, 1):
            nacelle(bm, L * 0.15, s * y, za - 0.2, env * 0.13, r * 0.28, c)
            helice_(bm, L * 0.15 + 0.2, s * y, za - 0.2, r_helice, pales, c, moyeu=r * 0.25)
    if en_t:
        derive(bm, -L * 0.33, L * 0.15, H - zc - r * 0.6, zc + r * 0.6, fleche=L * 0.08)
        aile(bm, -L * 0.43, L * 0.08, env * 0.35, H - 0.4, fleche=L * 0.03, effile=0.6)
    else:
        derive(bm, -L * 0.33, L * 0.16, H - zc - r * 0.6, zc + r * 0.6, fleche=L * 0.09)
        aile(bm, -L * 0.36, L * 0.09, env * 0.4, zc + r * 0.6, fleche=L * 0.03, effile=0.6)
    if pods:
        for s in (-1, 1):
            nacelle(bm, L * 0.08, s * env * 0.42, za - 0.6, 3.0, 0.4, c, m=2)
    if flotteurs:
        for s in (-1, 1):
            nacelle(bm, L * 0.05, s * env * 0.42, zc - 0.2, 2.6, 0.35, c)
            poutre(bm, (L * 0.02, s * env * 0.42, zc - 0.2), (L * 0.02, s * env * 0.42, za), 0.08, m=1)
    else:
        train(bm, pres, L * 0.36, -L * 0.02, r * 2.4, 0.6, zc - r * 0.6)
    centrer(bm, H)


def drone_male(bm, pres, L, env, H, propulsif, queue_v):
    """Drone MALE : fuselage fin, longues ailes, hélice à l'arrière (Reaper) ou à l'avant."""
    c = 14 if pres else 10
    r = 0.45
    zc = 1.4
    fuselage(bm, L, r, zc, c, nez=0.15, queue=0.3, monte=0.1)
    aile(bm, L * 0.05, 1.0, env, zc + 0.3, fleche=0.15, effile=0.5, ep=0.12)
    if queue_v:
        for s in (-1, 1):
            surface(bm, ((-L * 0.36, 0, zc + 0.2), (-L * 0.48, 0, zc + 0.2), 0.08),
                    ((-L * 0.42, s * 1.6, zc + 1.4), (-L * 0.48, s * 1.6, zc + 1.4), 0.04), (0, -s * 0.7, 0.7))
        derive(bm, -L * 0.36, 1.0, -1.0, zc - 0.2, fleche=0.4)
    else:
        derive(bm, -L * 0.35, 1.0, 1.6, zc + 0.3, fleche=0.5)
        aile(bm, -L * 0.42, 0.6, 3.0, zc + 1.8, fleche=0.2, effile=0.6)
    if propulsif:
        helice_(bm, -L / 2 - 0.1, 0.0, zc, 1.0, 3, c, moyeu=0.3)
    else:
        helice_(bm, L / 2 + 0.05, 0.0, zc, 0.8, 3, c, moyeu=0.3)
    train(bm, pres, L * 0.3, -L * 0.05, 2.0, 0.25, zc - 0.3)
    centrer(bm, H)


# Hélicoptères : au sol, au centre de la caisse ; rotors en pièces à part, que le
# client fait tourner (axe Z : rotor principal ; Y : rotor de queue, fenestron).


def rotor_principal(zr, rayon, pales):
    def f(bm, pres):
        cylindre(bm, 0.0, 0.0, zr - 0.15, zr + 0.12, 0.35, 12 if pres else 8, m=1)
        for k in range(pales):
            v = boite(bm, 0.3, rayon, -0.26, 0.26, -0.04, 0.04, m=1)
            tourner(bm, v, Matrix.Rotation(2 * math.pi * k / pales, 3, 'Z'))
            bmesh.ops.translate(bm, vec=(0.0, 0.0, zr), verts=v)
    return f


def rotor_queue(xq, yq, zq, rayon, pales):
    def f(bm, pres):
        for k in range(pales):
            v = boite(bm, -0.07, 0.07, -0.03, 0.03, 0.08, rayon, m=1)
            tourner(bm, v, Matrix.Rotation(2 * math.pi * k / pales, 3, 'Y'))
            bmesh.ops.translate(bm, vec=(xq, yq, zq), verts=v)
    return f


def helico(L, rotor, H, r, pales, fenestron=False, patins=False, armes=None, flotteurs=False):
    """Hélicoptère de `L` m (fuselage, queue comprise), rotor de `rotor` m de diamètre,
    `H` m de haut ; armes : 'canon', 'missiles', 'mistral', 'viseur', ou None."""
    def construire(bm, pres):
        c = 14 if pres else 10
        zc = H * 0.4
        corps = fuseau(bm, [(L * 0.45, 0, 0, zc - 0.2 * r), (L * 0.42, r * 0.55, r * 0.55, zc - 0.05 * r),
                            (L * 0.3, r, r * 1.05, zc + 0.05 * r), (-L * 0.05, r, r * 1.05, zc + 0.05 * r),
                            (-L * 0.15, r * 0.35, r * 0.4, zc + 0.4 * r), (-L * 0.5, r * 0.16, r * 0.2, zc + 0.55 * r)], c)
        vitrage(corps, L * 0.27, L * 0.46, zc + 0.1 * r)
        zq = zc + 0.55 * r
        xq = -L * 0.46
        derive(bm, xq + L * 0.06, L * 0.1, H * 0.32, zq - 0.2, fleche=L * 0.05)
        aile(bm, -L * 0.36, L * 0.05, r * 3.2, zq - 0.1, effile=0.8)
        zr = H - 0.25
        boite(bm, -r * 0.9, r * 0.9, -r * 0.6, r * 0.6, zc + r * 0.9, zr - 0.35, arrondi=0.05 if pres else 0.0)
        cylindre(bm, 0.0, 0.0, zr - 0.4, zr - 0.15, 0.15, c, m=1)
        if patins:
            for s in (-1, 1):
                boite(bm, -L * 0.18, L * 0.22, s * r * 1.1 - 0.05, s * r * 1.1 + 0.05, 0.0, 0.08, m=1)
                for x in (-L * 0.1, L * 0.12):
                    poutre(bm, (x, s * r * 1.1, 0.05), (x, s * r * 0.6, zc - r * 0.8), 0.05, m=1)
        else:
            train(bm, pres, L * 0.3, -L * 0.05, r * 2.4, 0.35, zc - r * 0.8)
        if armes:
            for s in (-1, 1):
                poutre(bm, (0.0, s * r * 0.9, zc - 0.1 * r), (0.0, s * r * 2.0, zc - 0.1 * r), 0.08)
                if armes == 'canon' and s > 0:
                    fuseau(bm, [(L * 0.15, 0.05, 0.05, zc - 0.3 * r), (-0.4, 0.1, 0.1, zc - 0.3 * r)], 8, m=1, y=s * r * 1.9)
                elif armes in ('missiles', 'mistral', 'viseur'):
                    for dy in (-0.15, 0.15):
                        fuseau(bm, [(0.7, 0.07, 0.07, zc - 0.25 * r), (-0.6, 0.07, 0.07, zc - 0.25 * r)], 8, m=2,
                               y=s * r * 2.0 + dy)
            if armes == 'viseur':
                cylindre(bm, 0.0, 0.0, zr - 0.15, zr + 0.55, 0.22, c, m=1)
        if flotteurs:
            for s in (-1, 1):
                boite(bm, -L * 0.05, L * 0.25, s * r * 1.05 - 0.15, s * r * 1.05 + 0.15, zc - r * 0.6, zc - r * 0.3, m=2)
        pieces = [(ROTOR, 2, 0, (0.0, 0.0, zr), rotor_principal(zr, rotor / 2, pales))]
        if fenestron:
            tore(bm, (xq + L * 0.02, 0.0, zq + H * 0.12), 0.45, 0.08, 16 if pres else 10, 6,
                 Matrix.Rotation(math.radians(90), 3, 'Z'))
            pieces.append((ROTOR, 1, 0, (xq + L * 0.02, 0.0, zq + H * 0.12),
                           rotor_queue(xq + L * 0.02, 0.0, zq + H * 0.12, 0.4, 8)))
        else:
            pieces.append((ROTOR, 1, 0, (xq, -0.35, zq + H * 0.15),
                           rotor_queue(xq, -0.35, zq + H * 0.15, rotor * 0.1, 4)))
        return pieces
    return construire


# --- Navires (à la flottaison, au milieu de la coque) ------------------------------


def coque(bm, L, l, tirant, fb, etrave=0.18, tableau=0.85, m=0):
    """Coque : arrière à tableau, étrave en pointe, pont à fb au-dessus de l'eau."""
    x0, x1 = -L / 2, L / 2
    return loft(bm, [(x0, l / 2 * 0.65 * tableau, l / 2 * tableau, -tirant * 0.6, fb),
                     (x0 + L * 0.08, l / 2 * 0.8, l / 2, -tirant, fb),
                     (x1 - L * etrave, l / 2 * 0.75, l / 2, -tirant, fb),
                     (x1 - L * etrave * 0.4, l / 2 * 0.3, l / 2 * 0.7, -tirant * 0.8, fb + L * 0.004),
                     (x1, 0.0, l * 0.05, -tirant * 0.2, fb + L * 0.008)], m=m)


def tourelle_navale(bm, x, z, r, canon, pres, m=0):
    fuseau(bm, [(x + r, r * 0.4, r * 0.5, z + r * 0.5), (x, r, r * 0.8, z + r * 0.5), (x - r, r, r * 0.8, z + r * 0.5)],
           12 if pres else 8, m=m)
    fuseau(bm, [(x + canon, 0.08, 0.08, z + r * 0.6), (x + r * 0.5, 0.12, 0.12, z + r * 0.6)], 8, m=1)


def fremm(bm, pres, da):
    """FREMM : 142,2 × 20 m, tirant d'eau 5 m ; mât intégré, hangar et plateforme à l'arrière."""
    a = 0.3 if pres else 0.0
    coque(bm, 142.2, 20.0, 5.0, 7.0)
    boite(bm, -38.0, 34.0, -8.0, 8.0, 7.0, 15.0, arrondi=a)
    boite(bm, 10.0, 30.0, -6.0, 6.0, 15.0, 20.0, arrondi=a)
    boite(bm, 12.0, 20.0, -3.5, 3.5, 20.0, 38.0 if da else 34.0, arrondi=a)
    boite(bm, 13.0, 19.0, -4.5, 4.5, 30.0, 33.0 if da else 30.5, m=1)
    boite(bm, -12.0, -4.0, -3.0, 3.0, 15.0, 22.0, arrondi=a)
    tourelle_navale(bm, 52.0, 7.0, 2.2, 6.0, pres)
    boite(bm, 40.0, 46.0, -4.0, 4.0, 7.0, 7.6, m=1)


def fdi(bm, pres):
    """FDI : 121,6 × 17,7 m, tirant d'eau 5,4 m ; mât intégré unique."""
    a = 0.3 if pres else 0.0
    coque(bm, 121.6, 17.7, 5.4, 6.5)
    boite(bm, -32.0, 26.0, -7.0, 7.0, 6.5, 14.0, arrondi=a)
    loft(bm, [(4.0, 5.0, 3.5, 14.0, 34.0), (18.0, 5.0, 3.5, 14.0, 34.0)])
    boite(bm, 5.0, 17.0, -3.6, 3.6, 30.0, 34.5, m=1)
    tourelle_navale(bm, 42.0, 6.5, 2.0, 5.5, pres)


def brf(bm, pres):
    """BRF (Jacques Chevallier) : 194 × 27,4 m, tirant d'eau 9,3 m ; passerelle à l'avant,
    portiques de ravitaillement, hangar à l'arrière."""
    a = 0.4 if pres else 0.0
    coque(bm, 194.0, 27.4, 9.3, 9.0, etrave=0.12)
    boite(bm, 58.0, 82.0, -12.0, 12.0, 9.0, 28.0, arrondi=a)
    boite(bm, 62.0, 78.0, -13.0, 13.0, 25.0, 28.0, m=1)
    for x in (-10.0, 10.0, 30.0):
        for y in (-11.0, 11.0):
            boite(bm, x - 1.0, x + 1.0, y - 1.0, y + 1.0, 9.0, 24.0)
        boite(bm, x - 1.0, x + 1.0, -12.0, 12.0, 23.0, 25.0)
    boite(bm, -80.0, -55.0, -12.0, 12.0, 9.0, 21.0, arrondi=a)
    cylindre(bm, -66.0, 0.0, 21.0, 27.0, 2.2, 10 if pres else 6)


def chasseur_de_mines(bm, pres):
    """Chasseur de mines tripartite : 51,5 × 8,9 m, tirant d'eau 3,6 m."""
    a = 0.1 if pres else 0.0
    coque(bm, 51.5, 8.9, 3.6, 4.0)
    boite(bm, -6.0, 14.0, -3.6, 3.6, 4.0, 8.5, arrondi=a)
    boite(bm, 8.0, 14.0, -3.8, 3.8, 7.5, 8.5, m=1)
    cylindre(bm, 4.0, 0.0, 8.5, 17.0, 0.4, 8)
    boite(bm, -22.0, -12.0, -3.0, 3.0, 4.0, 5.0, m=2)


def batiment_simple(bm, pres, L, l, tirant, fb, x0, x1, h, mat_=None, rampe=False):
    """Petit bâtiment : coque, timonerie de x0 à x1 haute de h, mât."""
    a = 0.06 if pres else 0.0
    coque(bm, L, l, tirant, fb, etrave=0.25, tableau=0.9)
    boite(bm, x0, x1, -l * 0.35, l * 0.35, fb, fb + h, arrondi=a)
    boite(bm, x1 - (x1 - x0) * 0.35, x1, -l * 0.36, l * 0.36, fb + h * 0.55, fb + h * 0.9, m=1)
    if mat_:
        cylindre(bm, (x0 + x1) / 2, 0.0, fb + h, fb + h + mat_, max(0.08, l * 0.01), 8 if pres else 6)
    if rampe:
        caisson(bm, L / 2 - 0.5, L / 2, -l * 0.4, l * 0.4, fb, fb + 2.5, m=1)


def chaland(bm, pres, L, l, tirant):
    """Engin de débarquement (EDA-S, CTM) : coque plate, radier, rampe avant relevée,
    timonerie à l'arrière."""
    a = 0.05 if pres else 0.0
    boite(bm, -L / 2, L / 2, -l / 2, l / 2, -tirant, 0.8, arrondi=a)
    for y0, y1 in ((-l / 2, -l / 2 + 0.4), (l / 2 - 0.4, l / 2)):
        boite(bm, -L / 2, L / 2 - 1.0, y0, y1, 0.8, 2.6)
    caisson(bm, L / 2 - 0.4, L / 2, -l / 2 + 0.5, l / 2 - 0.5, 0.8, 3.4, m=2)
    boite(bm, -L / 2, -L / 2 + 4.5, -l / 2 + 0.4, -l / 2 + 2.6, 2.6, 5.0, arrondi=a)
    boite(bm, -L / 2 + 2.5, -L / 2 + 4.5, -l / 2 + 0.4, -l / 2 + 2.6, 4.0, 4.8, m=1)


def drone_de_surface(bm, pres):
    """Drone de surface de déminage : 12 × 3,5 m, tirant d'eau 0,8 m (à vérifier)."""
    coque(bm, 12.0, 3.5, 0.8, 1.0, etrave=0.3)
    boite(bm, -2.0, 1.5, -1.0, 1.0, 1.0, 2.2, m=2)
    cylindre(bm, 0.0, 0.0, 2.2, 4.0, 0.08, 6)
    boite(bm, -5.6, -4.4, -1.2, 1.2, 1.0, 1.8, m=1)


def ferry(bm, pres):
    """Ferry : 186 × 31 m, tirant d'eau 6,8 m ; superstructure haute sur les deux tiers."""
    a = 0.4 if pres else 0.0
    coque(bm, 186.0, 31.0, 6.8, 12.0, etrave=0.15)
    boite(bm, -70.0, 78.0, -15.0, 15.0, 12.0, 34.0, arrondi=a)
    boite(bm, -60.0, 74.0, -15.1, 15.1, 18.0, 30.0, m=1)
    boite(bm, 60.0, 78.0, -15.5, 15.5, 34.0, 37.0, arrondi=a)
    boite(bm, -40.0, -24.0, -4.0, 4.0, 34.0, 44.0, m=2)


def paquebot(bm, pres):
    """Paquebot : 290 × 36 m, tirant d'eau 8,5 m ; ponts en terrasses."""
    a = 0.5 if pres else 0.0
    coque(bm, 290.0, 36.0, 8.5, 14.0, etrave=0.14)
    for k, (x0, x1, z1) in enumerate(((-130.0, 125.0, 30.0), (-120.0, 115.0, 44.0), (-100.0, 100.0, 58.0))):
        boite(bm, x0, x1, -17.5 + k, 17.5 - k, 14.0, z1, arrondi=a)
        boite(bm, x0 + 5, x1 - 5, -17.6 + k, 17.6 - k, z1 - 9.0, z1 - 3.0, m=1)
    boite(bm, -40.0, -20.0, -5.0, 5.0, 58.0, 66.0, m=2)


def vraquier(bm, pres, petrolier=False):
    """Vraquier (190 × 32 m) ou pétrolier (250 × 44 m) : château à l'arrière."""
    L, l, t, fb = (250.0, 44.0, 15.0, 8.0) if petrolier else (190.0, 32.0, 11.0, 7.0)
    a = 0.4 if pres else 0.0
    coque(bm, L, l, t, fb, etrave=0.1, tableau=0.9)
    x0 = -L / 2 + 6.0
    boite(bm, x0, x0 + 22.0, -l * 0.4, l * 0.4, fb, fb + 26.0, arrondi=a)
    boite(bm, x0 + 14.0, x0 + 22.0, -l * 0.48, l * 0.48, fb + 22.0, fb + 26.0, m=1)
    boite(bm, x0 + 2.0, x0 + 8.0, -3.0, 3.0, fb + 26.0, fb + 34.0, m=2)
    if petrolier:
        boite(bm, x0 + 30.0, L / 2 - 20.0, -1.5, 1.5, fb, fb + 2.0, m=1)
    else:
        n = 5
        for k in range(n):
            x = x0 + 32.0 + k * (L - 60.0) / n
            boite(bm, x, x + (L - 60.0) / n - 4.0, -l * 0.35, l * 0.35, fb, fb + 2.0, m=2)
            if k % 2 == 0:
                cylindre(bm, x - 2.0, 0.0, fb, fb + 20.0, 0.8, 8)


def roulier(bm, pres):
    """Roulier : 200 × 32 m, tirant d'eau 8 m ; coque haute et carrée, passerelle à l'avant."""
    a = 0.4 if pres else 0.0
    coque(bm, 200.0, 32.0, 8.0, 10.0, etrave=0.1)
    boite(bm, -98.0, 85.0, -15.5, 15.5, 10.0, 36.0, arrondi=a)
    boite(bm, 75.0, 85.0, -16.0, 16.0, 36.0, 40.0, m=1)
    caisson(bm, -101.0, -98.0, -8.0, 8.0, 10.0, 16.0, m=2)


def voilier(bm, pres):
    """Voilier de plaisance : 11 × 3,7 m, tirant d'eau 1,9 m (quille), mât de 15 m."""
    coque(bm, 11.0, 3.7, 0.6, 1.0, etrave=0.3, tableau=0.7)
    boite(bm, -0.3, 0.3, -0.05, 0.05, -1.9, -0.5, m=1)
    boite(bm, -2.0, 1.5, -1.1, 1.1, 1.0, 1.6, arrondi=0.1 if pres else 0.0)
    cylindre(bm, 1.0, 0.0, 1.0, 16.0, 0.08, 8)
    poutre(bm, (1.0, 0.0, 2.6), (-3.8, 0.0, 2.6), 0.07)


def bateau_de_peche(bm, pres):
    """Bateau de pêche : 20 × 6,5 m, tirant d'eau 2,8 m ; timonerie à l'avant, portique."""
    batiment_simple(bm, pres, 20.0, 6.5, 2.8, 2.0, 1.0, 6.0, 3.5, mat_=4.0)
    for y in (-2.6, 2.6):
        boite(bm, -9.0, -8.6, y - 0.15, y + 0.15, 2.0, 7.0, m=2)
    boite(bm, -9.0, -8.6, -2.75, 2.75, 6.6, 7.0, m=2)


# --- Munitions en vol (au centre ; +X vers l'avant) ------------------------------


def missile(L, d, nez=0.12, ailes=None, gouvernes=None, ailettes_=(0.1, 0.6, 4, 45.0), booster=None,
            bande=None, prises=False, ogive_ronde=False):
    """Missile d'axe X : corps de diamètre d ; `ailes` (x du bord d'attaque, corde,
    envergure, nombre), `gouvernes` (canards à l'avant : corde, envergure),
    `ailettes_` (corde, envergure relative au diamètre, nombre, angle) à l'arrière ;
    `booster` (longueur, diamètre) ; `bande` (x) : bande de marquage en matériau 1."""
    def f(bm, pres):
        c = 16 if pres else 10
        r = d / 2
        x1 = L / 2
        x0 = -L / 2 + (booster[0] if booster else 0.0)
        pointe = [(x1, 0, 0, 0.0)] if not ogive_ronde else [(x1, r * 0.3, r * 0.3, 0.0)]
        fuseau(bm, pointe + [(x1 - nez * L * 0.4, r * 0.65, r * 0.65, 0.0), (x1 - nez * L, r, r, 0.0),
                             (x0 + 0.01, r, r, 0.0), (x0, r * 0.8, r * 0.8, 0.0)], c)
        if booster:
            lb, db = booster
            fuseau(bm, [(x0 + 0.02, db / 2 * 0.7, db / 2 * 0.7, 0.0), (x0 - 0.1 * lb, db / 2, db / 2, 0.0),
                        (-L / 2, db / 2, db / 2, 0.0)], c, m=2)
            ailettes(bm, -L / 2 + lb * 0.3, -L / 2, db / 2, db / 2 + d * 0.9, lb * 0.12, 0.01, m=2)
        if bande is not None:
            fuseau(bm, [(bande + 0.03 * L, r * 1.02, r * 1.02, 0.0), (bande, r * 1.02, r * 1.02, 0.0)], c, m=1)
        if prises:
            for s in (-1, 1):
                boite(bm, x0 + 0.15 * L, x1 - 0.5 * L, *sorted((s * r * 0.6, s * r * 1.25)), -r * 0.3, r * 0.3)
        if ailes:
            xa, corde, env, n = ailes
            ailettes(bm, xa, xa - corde, r, env / 2, corde * 0.5, max(0.004, d * 0.04), n=n, angle0=0.0 if n == 2 else 45.0)
        if gouvernes:
            corde, env = gouvernes
            xg = x1 - nez * L - 0.02
            ailettes(bm, xg, xg - corde, r, env / 2, corde * 0.4, max(0.003, d * 0.03))
        if ailettes_:
            corde, ev, n, ang = ailettes_
            ailettes(bm, x0 + corde * L, x0, r, r + ev * d, corde * L * 0.4, max(0.004, d * 0.04), n=n, angle0=ang)
    return f


def obus_variante(bm, pres, guide=False):
    """Obus de 155 mm : celui de obus_155(), et pour le guidé, quatre gouvernes canard."""
    obus_155(bm, pres)
    if guide:
        ailettes(bm, 0.24, 0.16, 0.06, 0.12, 0.04, 0.006)


def gbu(bm, pres):
    """GBU-12 : 3,27 m, corps de bombe de 0,27 m, tête de guidage, ailettes arrière."""
    c = 16 if pres else 10
    r = 0.137
    fuseau(bm, [(1.0, r, r, 0.0), (-1.1, r, r, 0.0), (-1.4, 0.09, 0.09, 0.0)], c)
    fuseau(bm, [(1.63, 0, 0, 0.0), (1.5, 0.08, 0.08, 0.0), (1.2, 0.1, 0.1, 0.0), (1.0, r, r, 0.0)], c, m=2)
    fuseau(bm, [(0.4, r + 0.003, r + 0.003, 0.0), (0.3, r + 0.003, r + 0.003, 0.0)], c, m=1)
    ailettes(bm, 1.25, 1.1, 0.1, 0.22, 0.06, 0.01, m=2)
    ailettes(bm, -1.0, -1.6, r, r + 0.3, 0.35, 0.012, m=2)


# --- Constructions (au sol, au centre de l'emprise) -----------------------------


def chevaux_de_frise(bm, pres):
    """Chevaux de frise, 3 × 1,4 × 1,4 m : poutre centrale et piquets croisés."""
    fuseau(bm, [(1.5, 0.07, 0.07, 0.7), (-1.5, 0.07, 0.07, 0.7)], 8 if pres else 6)
    for x in (-1.2, -0.4, 0.4, 1.2):
        for a in (45, -45):
            v = boite(bm, x - 0.04, x + 0.04, -0.04, 0.04, -0.95, 0.95)
            tourner(bm, v, Matrix.Rotation(math.radians(a), 3, 'X'))
            bmesh.ops.translate(bm, vec=(0.0, 0.0, 0.7), verts=v)


def champ_de_mines(bm, pres):
    """Champ de mines, 10 × 10 m : piquets, bande à 0,8 m, panneaux triangulaires."""
    for x, y in [(x, y) for x in (-5.0, -2.5, 0.0, 2.5, 5.0) for y in (-5.0, 5.0)] + \
                [(x, y) for x in (-5.0, 5.0) for y in (-2.5, 0.0, 2.5)]:
        boite(bm, x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.0, 1.0)
    for x0, x1, y0, y1 in ((-5.0, 5.0, -5.01, -4.99), (-5.0, 5.0, 4.99, 5.01), (-5.01, -4.99, -5.0, 5.0),
                           (4.99, 5.01, -5.0, 5.0)):
        boite(bm, x0, x1, y0, y1, 0.78, 0.82, m=1)
    for x, y in ((0.0, -5.0), (0.0, 5.0), (-5.0, 0.0), (5.0, 0.0)):
        v = loft(bm, [(x - 0.01, 0.25, 0.0, 0.45, 0.9), (x + 0.01, 0.25, 0.0, 0.45, 0.9)], m=1)
        bmesh.ops.translate(bm, vec=(0.0, y, 0.0), verts=v)


def eclairage_perimetre(bm, pres):
    """Éclairage de périmètre, 2 × 2 × 7 m : groupe au pied, mât, barre de projecteurs."""
    boite(bm, -1.0, 1.0, -0.6, 0.6, 0.0, 1.0, arrondi=0.03 if pres else 0.0)
    cylindre(bm, 0.0, 0.0, 1.0, 6.6, 0.08, 8 if pres else 6, m=1)
    boite(bm, -0.05, 0.05, -0.9, 0.9, 6.6, 6.7, m=1)
    for y in (-0.7, -0.25, 0.25, 0.7):
        boite(bm, 0.0, 0.25, y - 0.18, y + 0.18, 6.55, 6.95, m=2)


def point_de_controle(bm, pres):
    """Point de contrôle, 8 × 4 × 2,7 m : guérite, barrière levante, blocs."""
    boite(bm, -3.9, -2.3, 0.3, 1.9, 0.0, 2.5, arrondi=0.03 if pres else 0.0)
    boite(bm, -4.0, -2.2, 0.2, 2.0, 2.5, 2.7)
    boite(bm, -3.95, -2.25, 0.29, 1.91, 1.2, 1.9, m=1)
    boite(bm, -2.0, -1.7, -0.15, 0.15, 0.0, 1.1)
    boite(bm, -1.7, 3.9, -0.05, 0.05, 0.95, 1.05, m=2)
    for x in (-1.0, 1.5):
        boite(bm, x - 0.6, x + 0.6, -1.9, -1.1, 0.0, 0.8)


def pont_assaut(bm, pres):
    """Pont d'assaut posé (travure du SPRAT), 26 × 4 × 1 m : deux voies, rampes aux bouts."""
    for y in (-1.25, 1.25):
        v = loft(bm, [(-13.0, 0.75, 0.75, 0.0, 0.1), (-10.0, 0.75, 0.75, 0.0, 1.0), (10.0, 0.75, 0.75, 0.0, 1.0),
                      (13.0, 0.75, 0.75, 0.0, 0.1)])
        bmesh.ops.translate(bm, vec=(0.0, y, 0.0), verts=v)


def pont_flottant(bm, pres):
    """Pont flottant, un module à l'eau (PFM), 10 × 6,8 × 1 m : tablier et flotteurs."""
    boite(bm, -5.0, 5.0, -3.4, 3.4, 0.0, 0.25)
    for y in (-2.6, -0.9, 0.9, 2.6):
        boite(bm, -4.8, 4.8, y - 0.6, y + 0.6, -0.8, 0.0, m=1, arrondi=0.1 if pres else 0.0)
    for y in (-3.4, 3.4):
        boite(bm, -5.0, 5.0, y - 0.05, y + 0.05, 0.25, 0.9, m=2)


def piste_sommaire(bm, pres):
    """Piste sommaire, tronçon de 60 × 30 m : terre compactée, balises des bords."""
    boite(bm, -30.0, 30.0, -15.0, 15.0, 0.0, 0.05)
    for x in range(-28, 30, 8):
        for y in (-14.5, 14.5):
            boite(bm, x - 0.4, x + 0.4, y - 0.4, y + 0.4, 0.05, 0.4, m=1)


def depot_carburant(bm, pres):
    """Dépôt de carburant, 14 × 8 × 1,6 m : deux citernes souples dans une levée de terre,
    groupe de pompage."""
    for y in (-1.8, 1.8):
        v = loft(bm, [(-5.5, 1.2, 0.6, 0.0, 1.2), (-4.5, 1.5, 1.0, 0.0, 1.4), (4.5, 1.5, 1.0, 0.0, 1.4),
                      (5.5, 1.2, 0.6, 0.0, 1.2)], m=1)
        bmesh.ops.translate(bm, vec=(0.0, y, 0.0), verts=v)
    for x0, x1, y0, y1 in ((-7.0, 7.0, -4.0, -3.6), (-7.0, 7.0, 3.6, 4.0), (-7.0, -6.6, -4.0, 4.0), (6.6, 7.0, -4.0, 4.0)):
        boite(bm, x0, x1, y0, y1, 0.0, 0.5, m=2)
    boite(bm, 5.7, 6.5, -0.6, 0.6, 0.0, 1.0)


def depot_munitions(bm, pres):
    """Dépôt de munitions, 16 × 10 × 3 m : deux conteneurs de 20 pieds dans un merlon en U."""
    for y in (-1.5, 1.5):
        boite(bm, -3.03, 3.03, y - 1.22, y + 1.22, 0.0, 2.59, arrondi=0.03 if pres else 0.0)
    for x0, x1, y0, y1 in ((-8.0, 8.0, -5.0, -3.5), (-8.0, 8.0, 3.5, 5.0), (-8.0, -5.5, -5.0, 5.0)):
        v = loft(bm, [(x0, (y1 - y0) / 2, (y1 - y0) / 4, 0.0, 3.0), (x1, (y1 - y0) / 2, (y1 - y0) / 4, 0.0, 3.0)], m=2)
        bmesh.ops.translate(bm, vec=(0.0, (y0 + y1) / 2, 0.0), verts=v)


def atelier_maintenance(bm, pres):
    """Atelier de maintenance, hangar de 20 × 15 × 8 m à toit cintré, grande porte."""
    boite(bm, -10.0, 10.0, -7.5, 7.5, 0.0, 5.0)
    loft(bm, [(-10.0, 7.5, 2.0, 5.0, 8.0), (10.0, 7.5, 2.0, 5.0, 8.0)])
    boite(bm, 9.98, 10.02, -5.0, 5.0, 0.0, 4.6, m=1)


def abri_modulaire(bm, pres):
    """Abri modulaire : conteneur de 20 pieds aménagé (6,06 × 2,44 × 2,59 m), porte,
    fenêtre, climatiseur."""
    boite(bm, -3.03, 3.03, -1.22, 1.22, 0.0, 2.59, arrondi=0.03 if pres else 0.0)
    boite(bm, -1.0, 0.0, -1.24, -1.21, 0.0, 2.1, m=1)
    boite(bm, 0.8, 2.2, -1.24, -1.21, 1.0, 1.9, m=2)
    boite(bm, 2.2, 2.9, 1.22, 1.6, 1.2, 1.8)


def groupe_electrogene(bm, pres):
    """Groupe électrogène, 3,5 × 1,4 × 1,9 m : capot, réservoir, échappement."""
    boite(bm, -1.75, 1.75, -0.7, 0.7, 0.0, 0.3, m=1)
    boite(bm, -1.6, 1.6, -0.65, 0.65, 0.3, 1.7, arrondi=0.04 if pres else 0.0)
    cylindre(bm, 1.2, 0.3, 1.7, 2.0, 0.07, 8, m=1)


def point_traitement_eau(bm, pres):
    """Point de traitement de l'eau, 8 × 5 × 2,6 m : unité en conteneur et deux cuves."""
    boite(bm, -3.0, 0.0, -1.2, 1.2, 0.0, 2.6)
    for x in (1.6, 3.2):
        cylindre(bm, x, 0.0, 0.0, 1.8, 0.75, 16 if pres else 10, m=2)
    boite(bm, 0.0, 3.2, -0.05, 0.05, 1.0, 1.1, m=1)


def fosse_commune(bm, pres):
    """Fosse commune, 12 × 5 × 0,8 m : fond sombre entouré de déblais."""
    boite(bm, -5.0, 5.0, -1.8, 1.8, 0.0, 0.02, m=1)
    for x0, x1, y0, y1 in ((-6.0, 6.0, -2.5, -1.8), (-6.0, 6.0, 1.8, 2.5), (-6.0, -5.0, -1.8, 1.8), (5.0, 6.0, -1.8, 1.8)):
        v = loft(bm, [(x0, (y1 - y0) / 2, (y1 - y0) / 6, 0.0, 0.8), (x1, (y1 - y0) / 2, (y1 - y0) / 6, 0.0, 0.8)])
        bmesh.ops.translate(bm, vec=(0.0, (y0 + y1) / 2, 0.0), verts=v)


# --- Objets : cargaison et mobilier urbain (au sol, au centre) -------------------


def caisse_munitions(bm, pres):
    """Caisse de munitions, 0,75 × 0,45 × 0,4 m, poignées."""
    boite(bm, -0.375, 0.375, -0.225, 0.225, 0.0, 0.4, arrondi=0.01 if pres else 0.0)
    for x in (-0.39, 0.38):
        boite(bm, x, x + 0.01, -0.08, 0.08, 0.25, 0.3, m=1)
    boite(bm, -0.2, 0.2, -0.226, -0.225, 0.15, 0.3, m=2)


def palette(bm, pres, chargee):
    """Palette (1,2 × 0,8 × 0,144 m), chargée : un lot filmé de 1,1 m."""
    for x in (-0.55, 0.0, 0.55):
        boite(bm, x - 0.05, x + 0.05, -0.4, 0.4, 0.0, 0.1)
    for y in (-0.35, -0.12, 0.12, 0.35):
        boite(bm, -0.6, 0.6, y - 0.05, y + 0.05, 0.1, 0.144)
    if chargee:
        boite(bm, -0.58, 0.58, -0.38, 0.38, 0.144, 1.25, m=1, arrondi=0.02 if pres else 0.0)


def fut(bm, pres):
    """Fût de 200 l : 0,585 m de diamètre, 0,88 m de haut, deux cerclages."""
    c = 16 if pres else 10
    cylindre(bm, 0.0, 0.0, 0.0, 0.88, 0.29, c)
    for z in (0.29, 0.59):
        cylindre(bm, 0.0, 0.0, z - 0.01, z + 0.01, 0.295, c, m=1)


def jerrican(bm, pres):
    """Jerrican de 20 l : 0,47 × 0,17 × 0,345 m, poignées et bec."""
    boite(bm, -0.235, 0.235, -0.085, 0.085, 0.0, 0.32, arrondi=0.01 if pres else 0.0)
    boite(bm, -0.2, 0.1, -0.03, 0.03, 0.32, 0.345)
    cylindre(bm, 0.17, 0.0, 0.32, 0.36, 0.025, 8, m=1)


def citerne_souple(bm, pres):
    """Citerne souple, 6 × 3 × 1,2 m : un coussin."""
    loft(bm, [(-3.0, 1.1, 0.5, 0.0, 0.9), (-2.4, 1.5, 1.2, 0.0, 1.2), (2.4, 1.5, 1.2, 0.0, 1.2), (3.0, 1.1, 0.5, 0.0, 0.9)])
    cylindre(bm, 3.0, 0.0, 0.2, 0.35, 0.08, 8, m=1)


def sac(bm, pres, L, l, h, m=0):
    """Sac : un coussin de L × l × h."""
    loft(bm, [(-L / 2, l * 0.35, l * 0.2, 0.0, h * 0.7), (-L * 0.35, l / 2, l * 0.4, 0.0, h),
              (L * 0.35, l / 2, l * 0.4, 0.0, h), (L / 2, l * 0.35, l * 0.2, 0.0, h * 0.7)], m=m)


def parachute(bm, pres):
    """Parachute de personnel ouvert : dôme de 8 m, suspentes ; origine au parachutiste."""
    n_tour, n_lat = (16, 4) if pres else (10, 2)
    rayon, haut, z0 = 4.0, 2.5, 7.0
    anneaux = []
    for i in range(n_lat + 1):
        a = (0.1 + 0.9 * i / n_lat) * math.pi / 2
        r, z = rayon * math.sin(a), z0 + haut * math.cos(a)
        anneaux.append([bm.verts.new((r * math.cos(2 * math.pi * k / n_tour), r * math.sin(2 * math.pi * k / n_tour), z))
                        for k in range(n_tour)])
    for a1, a2 in zip(anneaux, anneaux[1:]):
        for k in range(n_tour):
            j = (k + 1) % n_tour
            bm.faces.new((a1[k], a1[j], a2[j], a2[k])).material_index = (k // 2) % 2
    for k in range(0, n_tour, 2):
        a = 2 * math.pi * k / n_tour
        poutre(bm, (0.0, 0.0, 1.6), (rayon * math.cos(a), rayon * math.sin(a), z0), 0.015, m=2)


def lampadaire(bm, pres):
    """Lampadaire : mât de 8 m, crosse de 1,5 m, lanterne."""
    c = 10 if pres else 6
    cylindre(bm, 0.0, 0.0, 0.0, 0.6, 0.15, c)
    cylindre(bm, 0.0, 0.0, 0.6, 8.0, 0.07, c)
    poutre(bm, (0.0, 0.0, 7.8), (1.5, 0.0, 8.0), 0.05)
    boite(bm, 1.2, 1.8, -0.18, 0.18, 7.75, 7.95, m=1)


def feu_tricolore(bm, pres):
    """Feu tricolore : mât de 3,5 m et son boîtier."""
    cylindre(bm, 0.0, 0.0, 0.0, 2.6, 0.06, 8 if pres else 6, m=1)
    boite(bm, -0.15, 0.15, -0.15, 0.15, 2.6, 3.5, m=1)
    for z, m in ((3.3, 2), (3.05, 3), (2.8, 4)):
        boite(bm, 0.15, 0.17, -0.09, 0.09, z - 0.09, z + 0.09, m=m)


def abribus(bm, pres):
    """Abribus, 4 × 1,6 × 2,5 m : toit, paroi du fond vitrée, côté, banc."""
    boite(bm, -2.0, 2.0, -0.8, 0.8, 2.4, 2.5)
    boite(bm, -2.0, 2.0, 0.7, 0.75, 0.1, 2.4, m=1)
    boite(bm, -2.0, -1.95, -0.6, 0.75, 0.1, 2.4, m=1)
    for x, y in ((-1.95, 0.75), (1.95, 0.75), (-1.95, -0.75), (1.95, -0.75)):
        boite(bm, x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, 2.4)
    boite(bm, -1.2, 1.2, 0.35, 0.7, 0.45, 0.5)


def poubelle(bm, pres):
    """Poubelle, conteneur à roulettes : 0,6 × 0,7 × 1,05 m."""
    loft(bm, [(-0.3, 0.3, 0.35, 0.05, 1.0), (0.3, 0.3, 0.35, 0.05, 1.0)])
    boite(bm, -0.33, 0.33, -0.37, 0.37, 1.0, 1.05, m=1)
    for y in (-0.25, 0.25):
        roue(bm, -0.25, y, 0.08, 0.08, 0.05, 8, m=1)


def banc(bm, pres):
    """Banc, 1,8 × 0,6 × 0,8 m : assise, dossier, pieds."""
    boite(bm, -0.9, 0.9, -0.25, 0.2, 0.42, 0.47)
    boite(bm, -0.9, 0.9, 0.2, 0.25, 0.47, 0.8)
    for x in (-0.75, 0.75):
        boite(bm, x - 0.04, x + 0.04, -0.25, 0.25, 0.0, 0.42, m=1)


def panneau(bm, pres, direction):
    """Panneau de signalisation (disque de 0,7 m sur un mât de 2,5 m) ou de direction
    (1,5 × 0,6 m sur deux mâts)."""
    if direction:
        for y in (-0.6, 0.6):
            cylindre(bm, 0.0, y, 0.0, 2.8, 0.04, 8 if pres else 6, m=1)
        boite(bm, -0.02, 0.02, -0.75, 0.75, 2.1, 2.7)
    else:
        cylindre(bm, 0.0, 0.0, 0.0, 2.2, 0.035, 8 if pres else 6, m=1)
        v = cylindre(bm, 0.0, 0.0, -0.01, 0.01, 0.35, 16 if pres else 8)
        tourner(bm, v, Matrix.Rotation(math.radians(90), 3, 'Y'))
        bmesh.ops.translate(bm, vec=(0.02, 0.0, 2.5), verts=v)


# --- Armes et outils portés (+X : bouche ou bout ; origine à la poignée) -----------


def fusil(bm, pres, L, crosse=0.25, canon=0.35, chargeur=True, lunette=False, lg=False, bipied=False, tube=0.0):
    """Arme d'épaule de L m : crosse, carcasse, canon, chargeur ; options."""
    c = 10 if pres else 6
    x0 = -crosse
    boite(bm, x0, 0.0, -0.02, 0.02, -0.05, 0.06)
    boite(bm, 0.0, L - crosse - canon, -0.025, 0.025, -0.01, 0.07)
    fuseau(bm, [(L - crosse, 0.012 + tube, 0.012 + tube, 0.045), (L - crosse - canon, 0.014 + tube, 0.014 + tube, 0.045)], c, m=1)
    boite(bm, 0.0, 0.03, -0.015, 0.015, -0.1, 0.0, m=1)
    if chargeur:
        poutre(bm, (0.1, 0.0, 0.0), (0.14, 0.0, -0.17), 0.03, m=1)
    if lunette:
        fuseau(bm, [(0.3, 0.025, 0.025, 0.12), (0.0, 0.025, 0.025, 0.12)], c, m=1)
    if lg:
        fuseau(bm, [(0.42, 0.025, 0.025, 0.0), (0.12, 0.025, 0.025, 0.0)], c, m=2)
    if bipied:
        for s in (-1, 1):
            poutre(bm, (L - crosse - canon * 0.6, 0.0, 0.03), (L - crosse - canon * 0.5, s * 0.1, -0.2), 0.012, m=1)


def glock(bm, pres):
    """Glock 17 : 0,186 × 0,032 × 0,138 m."""
    boite(bm, -0.03, 0.156, -0.016, 0.016, 0.08, 0.12)
    poutre(bm, (0.0, 0.0, 0.08), (-0.025, 0.0, -0.02), 0.028, m=1)


def mag58(bm, pres):
    """MAG 58 sur trépied : arme de 1,26 m, trépied de 0,6 m."""
    fusil(bm, pres, 1.26, crosse=0.25, canon=0.5, chargeur=False)
    boite(bm, 0.05, 0.25, -0.08, 0.0, 0.0, 0.08, m=2)
    for a in (0, 120, 240):
        x, y = 0.5 * math.cos(math.radians(a)), 0.5 * math.sin(math.radians(a))
        poutre(bm, (0.2, 0.0, -0.02), (0.2 + x, y, -0.6), 0.02, m=1)


def at4(bm, pres):
    """AT4 CS : tube de 1,0 m et 0,1 m de diamètre, poignées, viseur."""
    c = 12 if pres else 8
    fuseau(bm, [(0.7, 0.05, 0.05, 0.0), (-0.3, 0.05, 0.05, 0.0)], c)
    for x in (0.0, 0.2):
        boite(bm, x, x + 0.03, -0.015, 0.015, -0.12, -0.05, m=1)
    boite(bm, 0.25, 0.32, -0.02, 0.02, 0.05, 0.09, m=1)


def lance_flammes(bm, pres):
    """Lance-flammes : lance de 0,9 m, deux réservoirs dorsaux et leur bâti."""
    c = 10 if pres else 6
    fuseau(bm, [(0.75, 0.025, 0.025, 0.0), (-0.15, 0.025, 0.025, 0.0)], c, m=1)
    boite(bm, -0.05, 0.25, -0.03, 0.03, -0.08, 0.05)
    for y in (-0.12, 0.12):
        cylindre(bm, -0.45, y, -0.5, 0.15, 0.1, c, m=2)
    poutre(bm, (-0.45, 0.0, -0.45), (-0.1, 0.0, -0.05), 0.02, m=1)


def grenade(bm, pres):
    """Grenade à main, couchée : corps de 6 cm sur 10, cuillère."""
    fuseau(bm, [(0.05, 0, 0, 0.03), (0.04, 0.025, 0.025, 0.03), (0.0, 0.03, 0.03, 0.03), (-0.035, 0.025, 0.025, 0.03),
                (-0.05, 0, 0, 0.03)], 10 if pres else 6)
    boite(bm, -0.04, 0.04, -0.008, 0.008, 0.055, 0.065, m=1)


def drone_leger(bm, pres):
    """Drone léger du télépilote : quadricoptère de 0,35 m."""
    boite(bm, -0.08, 0.08, -0.05, 0.05, 0.0, 0.05)
    for a in (45, 135, 225, 315):
        x, y = 0.15 * math.cos(math.radians(a)), 0.15 * math.sin(math.radians(a))
        poutre(bm, (0.0, 0.0, 0.03), (x, y, 0.03), 0.015, m=1)
        cylindre(bm, x, y, 0.045, 0.05, 0.07, 10 if pres else 6, m=1)


def lbd(bm, pres):
    """Lanceur de balles de défense : 0,7 m, tube de 40 mm."""
    fusil(bm, pres, 0.7, crosse=0.2, canon=0.3, chargeur=False, tube=0.012)


def bouclier(bm, pres):
    """Bouclier de maintien de l'ordre : 1,0 × 0,55 m."""
    boite(bm, -0.015, 0.015, -0.275, 0.275, -0.3, 0.7, m=1, arrondi=0.005 if pres else 0.0)
    boite(bm, -0.06, -0.015, -0.05, 0.05, 0.15, 0.25)


def outil(bm, pres, L, tete):
    """Pelle ou masse : manche de L m, tête au bout."""
    fuseau(bm, [(L, 0.018, 0.018, 0.0), (0.0, 0.018, 0.018, 0.0)], 8 if pres else 6)
    if tete == 'pelle':
        boite(bm, L, L + 0.3, -0.11, 0.11, -0.01, 0.01, m=1)
    else:
        boite(bm, L - 0.04, L + 0.04, -0.1, 0.1, -0.04, 0.04, m=1)


def brancard(bm, pres):
    """Brancard : deux hampes de 2,2 m, toile de 1,9 × 0,55 m."""
    for y in (-0.28, 0.28):
        fuseau(bm, [(1.1, 0.02, 0.02, 0.15), (-1.1, 0.02, 0.02, 0.15)], 8 if pres else 6, y=y)
    boite(bm, -0.95, 0.95, -0.27, 0.27, 0.13, 0.15, m=1)
    for x in (-0.8, 0.8):
        for y in (-0.28, 0.28):
            boite(bm, x - 0.02, x + 0.02, y - 0.02, y + 0.02, 0.0, 0.15, m=1)


# (nom servi, genre, fichier de sortie, construction, côté d'une case du
# damier (m), matériaux : ('damier', teinte) ou ('unie', couleur)).
VEHICULES = 'vehicules/{}.p24v'
CONSTRUCTIONS = 'constructions-provisoires.p24v'
OBJETS = 'objets-provisoires.p24v'
ARMES = 'armes-provisoires.p24v'
EPAVES = 'epaves-provisoires.p24v'
MODELES = [
    ('eda-r', NAVIRE, VEHICULES, eda_r, 1.0, [('damier', GRIS_MARINE)]),
    ('pha-mistral', NAVIRE, VEHICULES, pha_mistral, 4.0,
     [('damier', GRIS_MARINE), ('unie', NOIR), ('unie', BLANC)]),
    ('a400m', AVION, VEHICULES, a400m, 1.0, [('damier', GRIS_AVION), ('unie', NOIR)]),
    ('vbl', TERRESTRE, VEHICULES, vbl, 0.25, [('damier', OLIVE), ('unie', NOIR)]),
    ('serval-vpb', TERRESTRE, VEHICULES, serval, 0.25, [('damier', OLIVE), ('unie', NOIR)]),
    ('lru', TERRESTRE, VEHICULES, lru, 0.5, [('damier', OLIVE), ('unie', NOIR)]),
    ('aasm-hammer', AVION, VEHICULES, aasm, 0.05, [('damier', OLIVE), ('unie', JAUNE), ('damier', GRIS_AVION)]),
    ('aasm-hammer-incendiaire', AVION, VEHICULES, aasm, 0.05,
     [('damier', OLIVE), ('unie', ROUGE), ('damier', GRIS_AVION)]),
    ('obus-155-explosif', AVION, VEHICULES, obus_155, 0.02,
     [('damier', OLIVE), ('unie', JAUNE), ('unie', METAL), ('unie', CUIVRE)]),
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
    ('hopital-de-campagne', CONSTRUCTION, CONSTRUCTIONS, hopital_de_campagne, 0.5,
     [('damier', KAKI), ('damier', OLIVE), ('unie', BLANC), ('unie', ROUGE), ('unie', SANGLE)]),
    ('incinerateur', CONSTRUCTION, CONSTRUCTIONS, incinerateur, 0.5,
     [('damier', METAL), ('unie', NOIR), ('damier', OLIVE), ('unie', NOIR)]),
    ('emplacement-avion', CONSTRUCTION, CONSTRUCTIONS, lambda bm, p: emplacement(bm, p, 17.0, 11.0, 0.25), 1.0,
     [('damier', BETON), ('unie', JAUNE)]),
    ('emplacement-avion-gros-porteur', CONSTRUCTION, CONSTRUCTIONS,
     lambda bm, p: emplacement(bm, p, 48.0, 46.0, 0.5), 2.0, [('damier', BETON), ('unie', JAUNE)]),
    # Véhicules terrestres.
    ('vbmr-griffon-vss', TERRESTRE, VEHICULES, lambda bm, p: griffon(bm, p, 'vss'), 0.3,
     [('damier', OLIVE), ('unie', NOIR), ('unie', BLANC), ('unie', ROUGE)]),
    ('vbmr-griffon-genie', TERRESTRE, VEHICULES, lambda bm, p: griffon(bm, p, 'genie'), 0.3,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('vbci-vpc', TERRESTRE, VEHICULES, vbci_vpc, 0.3, [('damier', OLIVE), ('unie', NOIR)]),
    ('serval-mct', TERRESTRE, VEHICULES, lambda bm, p: serval_variante(bm, p, 'mct'), 0.25,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('serval-lad', TERRESTRE, VEHICULES, lambda bm, p: serval_variante(bm, p, 'lad'), 0.25,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('serval-mistral', TERRESTRE, VEHICULES, lambda bm, p: serval_variante(bm, p, 'mistral'), 0.25,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('serval-genie', TERRESTRE, VEHICULES, lambda bm, p: serval_variante(bm, p, 'genie'), 0.25,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('serval-nrbc', TERRESTRE, VEHICULES, lambda bm, p: serval_variante(bm, p, 'nrbc'), 0.25,
     [('damier', OLIVE), ('unie', NOIR), ('unie', JAUNE)]),
    ('serval-ge', TERRESTRE, VEHICULES, lambda bm, p: serval_variante(bm, p, 'ge'), 0.25,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('vbl-ultima', TERRESTRE, VEHICULES, lambda bm, p: vbl_variante(bm, p, 'ultima'), 0.25,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('vbl-porte-missiles', TERRESTRE, VEHICULES, lambda bm, p: vbl_variante(bm, p, 'porte-missiles'), 0.25,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('vb2l', TERRESTRE, VEHICULES, lambda bm, p: vbl_variante(bm, p, 'vb2l'), 0.25,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('caesar-mk2', TERRESTRE, VEHICULES, caesar_mk2, 0.4, [('damier', OLIVE), ('unie', NOIR)]),
    ('ppt', TERRESTRE, VEHICULES, lambda bm, p: camion_plateau(bm, p, 9.8, 2.55, 3.4, 3, 0.6), 0.4,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('ppld', TERRESTRE, VEHICULES, lambda bm, p: camion_plateau(bm, p, 10.5, 2.55, 3.5, 4, 0.6, crochet=True), 0.4,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('trm-10000', TERRESTRE, VEHICULES, lambda bm, p: camion_bache(bm, p, 9.4, 2.48, 3.0, 3.35, 3, 0.55), 0.4,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('camion-citerne', TERRESTRE, VEHICULES, lambda bm, p: camion_citerne_(bm, p, 9.0, 2.5, 3.1, 3, 0.55, 0.95), 0.4,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('fardier', TERRESTRE, VEHICULES, fardier, 0.15, [('damier', OLIVE), ('unie', NOIR)]),
    ('quad', TERRESTRE, VEHICULES, quad, 0.15, [('damier', OLIVE), ('unie', NOIR)]),
    ('moto', TERRESTRE, VEHICULES, lambda bm, p: moto_(bm, p, 2.2, 1.2), 0.15, [('damier', OLIVE), ('unie', NOIR)]),
    ('dcl', TERRESTRE, VEHICULES, dcl, 0.4, [('damier', OLIVE), ('unie', NOIR)]),
    ('depanneur-roues', TERRESTRE, VEHICULES, depanneur_roues, 0.4, [('damier', OLIVE), ('unie', NOIR)]),
    ('porte-char', TERRESTRE, VEHICULES, porte_char, 0.5, [('damier', OLIVE), ('unie', NOIR)]),
    ('ebg-vt', TERRESTRE, VEHICULES, ebg, 0.4, [('damier', OLIVE), ('unie', NOIR)]),
    ('egame', TERRESTRE, VEHICULES, egame, 0.4, [('damier', OLIVE), ('unie', NOIR)]),
    ('sprat', TERRESTRE, VEHICULES, lambda bm, p: sprat(bm, p, True), 0.4, [('damier', OLIVE), ('unie', NOIR)]),
    ('sprat-sans-travure', TERRESTRE, VEHICULES, lambda bm, p: sprat(bm, p, False), 0.4,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('pfm-porteur', TERRESTRE, VEHICULES, pfm_porteur, 0.4, [('damier', OLIVE), ('unie', NOIR), ('damier', KAKI)]),
    ('souvim-detection', TERRESTRE, VEHICULES, lambda bm, p: souvim(bm, p, False), 0.3,
     [('damier', OLIVE), ('unie', NOIR), ('unie', JAUNE)]),
    ('souvim-neutralisation', TERRESTRE, VEHICULES, lambda bm, p: souvim(bm, p, True), 0.3,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('buffalo', TERRESTRE, VEHICULES, buffalo, 0.4, [('damier', SABLE), ('unie', NOIR)]),
    ('locomotive-electrique', TERRESTRE, VEHICULES, locomotive, 0.5, [('damier', GRIS_CLAIR), ('unie', NOIR)]),
    ('wagon-plat', TERRESTRE, VEHICULES, lambda bm, p: wagon(bm, p, 'plat'), 0.5, [('damier', BRUN), ('unie', NOIR)]),
    ('wagon-conteneurs', TERRESTRE, VEHICULES, lambda bm, p: wagon(bm, p, 'conteneurs'), 0.5,
     [('damier', BRUN), ('unie', NOIR)]),
    ('wagon-citerne', TERRESTRE, VEHICULES, lambda bm, p: wagon(bm, p, 'citerne'), 0.5,
     [('damier', GRIS_CLAIR), ('unie', NOIR)]),
    ('rame-electrique', TERRESTRE, VEHICULES, rame, 0.5, [('damier', BLANC), ('unie', NOIR)]),
    ('voiture-gendarmerie', TERRESTRE, VEHICULES, voiture_gendarmerie, 0.2,
     [('damier', BLEU_NUIT), ('unie', NOIR), ('unie', BLEU)]),
    ('fourgon-gendarmerie', TERRESTRE, VEHICULES, lambda bm, p: fourgon_(bm, p, 5.9, 2.05, 2.5, toit=2), 0.25,
     [('damier', BLEU_NUIT), ('unie', NOIR), ('unie', BLEU)]),
    ('centaure', TERRESTRE, VEHICULES, centaure, 0.3, [('damier', BLEU_NUIT), ('unie', NOIR), ('unie', BLEU)]),
    ('fourgon-pompe', TERRESTRE, VEHICULES, lambda bm, p: pompiers(bm, p, 'fpt'), 0.3,
     [('damier', ROUGE), ('unie', NOIR), ('unie', BLEU)]),
    ('camion-citerne-feux-forets', TERRESTRE, VEHICULES, lambda bm, p: pompiers(bm, p, 'ccf'), 0.3,
     [('damier', ROUGE), ('unie', NOIR), ('unie', BLEU)]),
    ('echelle-pompiers', TERRESTRE, VEHICULES, lambda bm, p: pompiers(bm, p, 'echelle'), 0.3,
     [('damier', ROUGE), ('unie', NOIR), ('unie', BLEU)]),
    ('ambulance', TERRESTRE, VEHICULES, ambulance, 0.25,
     [('damier', BLANC), ('unie', NOIR), ('unie', BLANC), ('unie', ROUGE), ('unie', BLEU)]),
    ('citadine', TERRESTRE, VEHICULES, lambda bm, p: voiture(bm, p, 3.9, 1.75, 1.48, -1.75, 1.0), 0.2,
     [('damier', GRIS_CLAIR), ('unie', NOIR)]),
    ('berline', TERRESTRE, VEHICULES, lambda bm, p: voiture(bm, p, 4.7, 1.83, 1.45, -1.4, 1.1), 0.2,
     [('damier', BLEU), ('unie', NOIR)]),
    ('break', TERRESTRE, VEHICULES, lambda bm, p: voiture(bm, p, 4.75, 1.83, 1.5, -2.2, 1.1), 0.2,
     [('damier', VERT), ('unie', NOIR)]),
    ('suv', TERRESTRE, VEHICULES, lambda bm, p: voiture(bm, p, 4.5, 1.85, 1.68, -2.05, 1.05, garde=0.2, rayon=0.36),
     0.2, [('damier', GRIS), ('unie', NOIR)]),
    ('fourgonnette', TERRESTRE, VEHICULES, lambda bm, p: fourgon_(bm, p, 4.4, 1.85, 1.85), 0.2,
     [('damier', BLANC), ('unie', NOIR)]),
    ('fourgon', TERRESTRE, VEHICULES, lambda bm, p: fourgon_(bm, p, 6.0, 2.05, 2.55), 0.25,
     [('damier', BLANC), ('unie', NOIR)]),
    ('camion-porteur', TERRESTRE, VEHICULES, lambda bm, p: camion_caisse(bm, p, 9.0, 2.55, 3.1, 3.6, 2, 0.5), 0.4,
     [('damier', BLANC), ('unie', NOIR)]),
    ('semi-remorque', TERRESTRE, VEHICULES, semi, 0.5, [('damier', GRIS_CLAIR), ('unie', NOIR)]),
    ('camion-citerne-civil', TERRESTRE, VEHICULES, lambda bm, p: semi(bm, p, True), 0.5,
     [('damier', GRIS_CLAIR), ('unie', NOIR)]),
    ('bus', TERRESTRE, VEHICULES, lambda bm, p: car_(bm, p, 12.0, 2.55, 3.0, True), 0.4,
     [('damier', VERT), ('unie', NOIR)]),
    ('car', TERRESTRE, VEHICULES, lambda bm, p: car_(bm, p, 12.5, 2.55, 3.6, False), 0.4,
     [('damier', BLANC), ('unie', NOIR)]),
    ('tracteur-agricole', TERRESTRE, VEHICULES, tracteur_agricole, 0.25, [('damier', VERT), ('unie', NOIR)]),
    ('remorque-agricole', TERRESTRE, VEHICULES, remorque_agricole, 0.3, [('damier', ROUGE), ('unie', NOIR)]),
    ('pelle-mecanique', TERRESTRE, VEHICULES, pelle_mecanique, 0.4, [('damier', JAUNE), ('unie', NOIR)]),
    ('chargeuse', TERRESTRE, VEHICULES, chargeuse, 0.4, [('damier', JAUNE), ('unie', NOIR)]),
    ('bulldozer', TERRESTRE, VEHICULES, bulldozer, 0.4, [('damier', JAUNE), ('unie', NOIR)]),
    ('grue-mobile', TERRESTRE, VEHICULES, grue_mobile, 0.5, [('damier', JAUNE), ('unie', NOIR)]),
    ('moto-civile', TERRESTRE, VEHICULES, lambda bm, p: moto_(bm, p, 2.1, 1.2), 0.15,
     [('damier', ROUGE), ('unie', NOIR)]),
    ('scooter', TERRESTRE, VEHICULES, lambda bm, p: moto_(bm, p, 1.9, 1.2, True), 0.15,
     [('damier', GRIS_CLAIR), ('unie', NOIR)]),
    # Aéronefs.
    ('rafale-b', AVION, VEHICULES, lambda bm, p: rafale(bm, p, biplace=True), 0.3,
     [('damier', GRIS_AVION), ('unie', NOIR)]),
    ('rafale-m', AVION, VEHICULES, lambda bm, p: rafale(bm, p, crosse=True), 0.3,
     [('damier', GRIS_AVION), ('unie', NOIR), ('unie', JAUNE)]),
    ('nh90-nfh', HELICOPTERE, VEHICULES, helico(16.1, 16.3, 5.3, 1.3, 4, flotteurs=True), 0.3,
     [('damier', GRIS_MARINE), ('unie', NOIR), ('unie', ORANGE)]),
    ('caracal', HELICOPTERE, VEHICULES, helico(16.8, 16.2, 4.97, 1.25, 5), 0.3, [('damier', OLIVE), ('unie', NOIR)]),
    ('gazelle-canon', HELICOPTERE, VEHICULES, helico(9.5, 10.5, 3.19, 0.75, 3, True, True, 'canon'), 0.2,
     [('damier', OLIVE), ('unie', NOIR), ('unie', OLIVE)]),
    ('gazelle-hot', HELICOPTERE, VEHICULES, helico(9.5, 10.5, 3.19, 0.75, 3, True, True, 'missiles'), 0.2,
     [('damier', OLIVE), ('unie', NOIR), ('unie', OLIVE)]),
    ('gazelle-viviane', HELICOPTERE, VEHICULES, helico(9.5, 10.5, 3.19, 0.75, 3, True, True, 'viseur'), 0.2,
     [('damier', OLIVE), ('unie', NOIR), ('unie', OLIVE)]),
    ('gazelle-mistral', HELICOPTERE, VEHICULES, helico(9.5, 10.5, 3.19, 0.75, 3, True, True, 'mistral'), 0.2,
     [('damier', OLIVE), ('unie', NOIR), ('unie', BLANC)]),
    ('guepard-terre', HELICOPTERE, VEHICULES, helico(13.7, 13.4, 3.95, 0.95, 5, fenestron=True), 0.25,
     [('damier', OLIVE), ('unie', NOIR)]),
    ('guepard-air', HELICOPTERE, VEHICULES, helico(13.7, 13.4, 3.95, 0.95, 5, fenestron=True), 0.25,
     [('damier', GRIS_AVION), ('unie', NOIR)]),
    ('guepard-marine', HELICOPTERE, VEHICULES, helico(13.7, 13.4, 3.95, 0.95, 5, fenestron=True), 0.25,
     [('damier', GRIS_MARINE), ('unie', NOIR)]),
    ('c-130h', AVION, VEHICULES, lambda bm, p: cargo(bm, p, 29.8, 40.4, 11.6, 2.2, (5.0, 10.2), 2.05, 4, en_t=False),
     1.0, [('damier', GRIS_AVION), ('unie', NOIR)]),
    ('c-130j', AVION, VEHICULES, lambda bm, p: cargo(bm, p, 29.8, 40.4, 11.6, 2.2, (5.0, 10.2), 2.05, 6, en_t=False),
     1.0, [('damier', GRIS_AVION), ('unie', NOIR)]),
    ('kc-130j', AVION, VEHICULES,
     lambda bm, p: cargo(bm, p, 29.8, 40.4, 11.6, 2.2, (5.0, 10.2), 2.05, 6, en_t=False, pods=True), 1.0,
     [('damier', GRIS_AVION), ('unie', NOIR), ('unie', GRIS_CLAIR)]),
    ('mq-9-reaper', DRONE, VEHICULES, lambda bm, p: drone_male(bm, p, 11.0, 20.0, 3.8, True, True), 0.3,
     [('damier', GRIS_AVION), ('unie', NOIR)]),
    ('patroller', DRONE, VEHICULES, lambda bm, p: drone_male(bm, p, 8.5, 18.0, 2.4, False, False), 0.3,
     [('damier', GRIS_CLAIR), ('unie', NOIR)]),
    ('canadair-cl415', AVION, VEHICULES,
     lambda bm, p: cargo(bm, p, 19.8, 28.6, 9.0, 1.4, (4.0,), 1.95, 4, flotteurs=True), 0.5,
     [('damier', JAUNE), ('unie', NOIR)]),
    ('dash8-q400mr', AVION, VEHICULES, lambda bm, p: cargo(bm, p, 32.8, 28.4, 8.3, 1.35, (4.2,), 2.05, 6), 0.5,
     [('damier', JAUNE), ('unie', NOIR)]),
    # Navires.
    ('eda-s', NAVIRE, VEHICULES, lambda bm, p: chaland(bm, p, 28.0, 7.8, 1.3), 1.0,
     [('damier', GRIS_MARINE), ('unie', NOIR), ('unie', GRIS_FONCE)]),
    ('ctm', NAVIRE, VEHICULES, lambda bm, p: chaland(bm, p, 23.8, 6.35, 1.25), 1.0,
     [('damier', GRIS_MARINE), ('unie', NOIR), ('unie', GRIS_FONCE)]),
    ('fremm-asm', NAVIRE, VEHICULES, lambda bm, p: fremm(bm, p, False), 4.0, [('damier', GRIS_MARINE), ('unie', NOIR)]),
    ('fremm-da', NAVIRE, VEHICULES, lambda bm, p: fremm(bm, p, True), 4.0, [('damier', GRIS_MARINE), ('unie', NOIR)]),
    ('fdi', NAVIRE, VEHICULES, fdi, 4.0, [('damier', GRIS_MARINE), ('unie', NOIR)]),
    ('brf', NAVIRE, VEHICULES, brf, 4.0, [('damier', GRIS_MARINE), ('unie', NOIR)]),
    ('chasseur-de-mines', NAVIRE, VEHICULES, chasseur_de_mines, 1.0,
     [('damier', GRIS_MARINE), ('unie', NOIR), ('unie', GRIS_FONCE)]),
    ('drone-de-surface', NAVIRE, VEHICULES, drone_de_surface, 0.4,
     [('damier', ORANGE), ('unie', NOIR), ('unie', GRIS_FONCE)]),
    ('patrouilleur-oceanique', NAVIRE, VEHICULES,
     lambda bm, p: batiment_simple(bm, p, 80.0, 13.0, 3.8, 5.0, -5.0, 15.0, 9.0, mat_=10.0), 2.0,
     [('damier', GRIS_MARINE), ('unie', NOIR)]),
    ('vedette-cotiere', NAVIRE, VEHICULES,
     lambda bm, p: batiment_simple(bm, p, 32.0, 7.0, 2.0, 2.5, -4.0, 6.0, 4.0, mat_=5.0), 1.0,
     [('damier', GRIS_MARINE), ('unie', NOIR)]),
    ('vedette-gendarmerie-maritime', NAVIRE, VEHICULES,
     lambda bm, p: batiment_simple(bm, p, 20.0, 5.3, 1.6, 1.8, -2.0, 4.0, 3.0, mat_=3.0), 0.5,
     [('damier', BLEU_NUIT), ('unie', NOIR)]),
    ('vedette-fluviale', NAVIRE, VEHICULES,
     lambda bm, p: batiment_simple(bm, p, 12.0, 3.6, 0.8, 1.0, -1.5, 2.5, 2.0, mat_=2.0), 0.4,
     [('damier', GRIS_MARINE), ('unie', NOIR)]),
    ('ferry', NAVIRE, VEHICULES, ferry, 4.0, [('damier', BLANC), ('unie', NOIR), ('unie', BLEU)]),
    ('paquebot', NAVIRE, VEHICULES, paquebot, 4.0, [('damier', BLANC), ('unie', NOIR), ('unie', ROUGE)]),
    ('vraquier', NAVIRE, VEHICULES, vraquier, 4.0, [('damier', BRUN), ('unie', NOIR), ('unie', BLANC)]),
    ('petrolier', NAVIRE, VEHICULES, lambda bm, p: vraquier(bm, p, True), 4.0,
     [('damier', ROUGE), ('unie', NOIR), ('unie', BLANC)]),
    ('roulier', NAVIRE, VEHICULES, roulier, 4.0, [('damier', BLANC), ('unie', NOIR), ('unie', GRIS_FONCE)]),
    ('bateau-de-peche', NAVIRE, VEHICULES, bateau_de_peche, 0.5, [('damier', BLEU), ('unie', NOIR), ('unie', ORANGE)]),
    ('voilier', NAVIRE, VEHICULES, voilier, 0.3, [('damier', BLANC), ('unie', NOIR)]),
    # Munitions en vol.
    ('obus-155-fumigene', AVION, VEHICULES, obus_155, 0.02,
     [('damier', OLIVE), ('unie', VERT_CLAIR), ('unie', METAL), ('unie', CUIVRE)]),
    ('obus-155-eclairant', AVION, VEHICULES, obus_155, 0.02,
     [('damier', OLIVE), ('unie', BLANC), ('unie', METAL), ('unie', CUIVRE)]),
    ('obus-155-bonus', AVION, VEHICULES, obus_155, 0.02,
     [('damier', OLIVE), ('unie', ORANGE), ('unie', METAL), ('unie', CUIVRE)]),
    ('obus-155-guide', AVION, VEHICULES, lambda bm, p: obus_variante(bm, p, True), 0.02,
     [('damier', OLIVE), ('unie', JAUNE), ('unie', METAL), ('unie', CUIVRE)]),
    ('gbu', AVION, VEHICULES, gbu, 0.05, [('damier', OLIVE), ('unie', JAUNE), ('damier', GRIS_AVION)]),
    ('roquette-227', AVION, VEHICULES, missile(3.94, 0.227, gouvernes=(0.08, 0.35)), 0.05,
     [('damier', OLIVE), ('unie', JAUNE)]),
    ('akeron-mp', AVION, VEHICULES, missile(1.3, 0.14, ailes=(0.1, 0.12, 0.3, 4)), 0.02,
     [('damier', OLIVE), ('unie', JAUNE)]),
    ('hellfire', AVION, VEHICULES, missile(1.63, 0.178, nez=0.08, ailes=(0.2, 0.15, 0.33, 4), ogive_ronde=True),
     0.02, [('damier', OLIVE), ('unie', JAUNE)]),
    ('hot', AVION, VEHICULES, missile(1.27, 0.136, ailettes_=(0.12, 1.2, 4, 45.0)), 0.02,
     [('damier', OLIVE), ('unie', JAUNE)]),
    ('mistral', AVION, VEHICULES, missile(1.86, 0.09, gouvernes=(0.04, 0.12)), 0.02,
     [('damier', BLANC), ('unie', BLEU)]),
    ('vt1', AVION, VEHICULES, missile(2.29, 0.165, nez=0.25), 0.03, [('damier', BLANC), ('unie', BLEU)]),
    ('mica', AVION, VEHICULES, missile(3.1, 0.16, ailes=(0.6, 0.9, 0.56, 4)), 0.04,
     [('damier', BLANC), ('unie', BLEU)]),
    ('meteor', AVION, VEHICULES, missile(3.65, 0.178, prises=True), 0.04, [('damier', BLANC), ('unie', BLEU)]),
    ('aster-15', AVION, VEHICULES, missile(4.2, 0.18, booster=(2.0, 0.36)), 0.05,
     [('damier', BLANC), ('unie', BLEU), ('damier', GRIS_AVION)]),
    ('aster-30', AVION, VEHICULES, missile(4.9, 0.18, booster=(2.6, 0.54)), 0.05,
     [('damier', BLANC), ('unie', BLEU), ('damier', GRIS_AVION)]),
    ('exocet', AVION, VEHICULES, missile(5.8, 0.35, ailes=(0.4, 0.7, 1.1, 4)), 0.08,
     [('damier', GRIS_AVION), ('unie', BLEU)]),
    ('mdcn', AVION, VEHICULES, missile(6.5, 0.5, ailes=(0.5, 0.4, 2.5, 2), prises=True, booster=(1.4, 0.5)), 0.1,
     [('damier', GRIS_AVION), ('unie', BLEU), ('damier', GRIS_MARINE)]),
    ('scalp', AVION, VEHICULES, missile(5.1, 0.6, nez=0.18, ailes=(0.4, 0.5, 2.84, 2)), 0.1,
     [('damier', GRIS_AVION), ('unie', BLEU)]),
    ('asmp-a', AVION, VEHICULES, missile(5.38, 0.38, prises=True), 0.08, [('damier', BLANC), ('unie', ROUGE)]),
    ('m51', AVION, VEHICULES, missile(12.0, 2.3, nez=0.18, ailettes_=None, ogive_ronde=True), 0.25,
     [('damier', BLANC), ('unie', ROUGE)]),
    # Constructions.
    ('chevaux-de-frise', CONSTRUCTION, CONSTRUCTIONS, chevaux_de_frise, 0.25, [('damier', METAL)]),
    ('champ-de-mines', CONSTRUCTION, CONSTRUCTIONS, champ_de_mines, 0.5, [('damier', BOIS), ('unie', ROUGE)]),
    ('eclairage-perimetre', CONSTRUCTION, CONSTRUCTIONS, eclairage_perimetre, 0.25,
     [('damier', OLIVE), ('unie', NOIR), ('unie', BLANC)]),
    ('point-de-controle', CONSTRUCTION, CONSTRUCTIONS, point_de_controle, 0.25,
     [('damier', BETON), ('unie', NOIR), ('unie', ROUGE)]),
    ('pont-assaut', CONSTRUCTION, CONSTRUCTIONS, pont_assaut, 1.0, [('damier', OLIVE)]),
    ('pont-flottant', CONSTRUCTION, CONSTRUCTIONS, pont_flottant, 0.5,
     [('damier', OLIVE), ('unie', NOIR), ('unie', OLIVE)]),
    ('piste-sommaire', CONSTRUCTION, CONSTRUCTIONS, piste_sommaire, 2.0, [('damier', TERRE), ('unie', ORANGE)]),
    ('depot-carburant', CONSTRUCTION, CONSTRUCTIONS, depot_carburant, 0.5,
     [('damier', OLIVE), ('unie', NOIR), ('damier', TERRE)]),
    ('depot-munitions', CONSTRUCTION, CONSTRUCTIONS, depot_munitions, 0.5,
     [('damier', OLIVE), ('unie', NOIR), ('damier', TERRE)]),
    ('atelier-maintenance', CONSTRUCTION, CONSTRUCTIONS, atelier_maintenance, 1.0, [('damier', GRIS), ('unie', NOIR)]),
    ('abri-modulaire', CONSTRUCTION, CONSTRUCTIONS, abri_modulaire, 0.25,
     [('damier', OLIVE), ('unie', NOIR), ('unie', GRIS_FONCE)]),
    ('groupe-electrogene', CONSTRUCTION, CONSTRUCTIONS, groupe_electrogene, 0.2, [('damier', OLIVE), ('unie', NOIR)]),
    ('point-traitement-eau', CONSTRUCTION, CONSTRUCTIONS, point_traitement_eau, 0.3,
     [('damier', OLIVE), ('unie', NOIR), ('damier', BLEU)]),
    ('fosse-commune', CONSTRUCTION, CONSTRUCTIONS, fosse_commune, 0.5, [('damier', TERRE), ('unie', NOIR)]),
    # Objets : cargaison et mobilier urbain.
    ('caisse-munitions', CONSTRUCTION, OBJETS, caisse_munitions, 0.05,
     [('damier', OLIVE), ('unie', NOIR), ('unie', JAUNE)]),
    ('palette', CONSTRUCTION, OBJETS, lambda bm, p: palette(bm, p, False), 0.05, [('damier', BOIS)]),
    ('palette-chargee', CONSTRUCTION, OBJETS, lambda bm, p: palette(bm, p, True), 0.1,
     [('damier', BOIS), ('damier', GRIS_CLAIR)]),
    ('fut', CONSTRUCTION, OBJETS, fut, 0.05, [('damier', BLEU), ('unie', NOIR)]),
    ('jerrican', CONSTRUCTION, OBJETS, jerrican, 0.03, [('damier', OLIVE), ('unie', NOIR)]),
    ('citerne-souple', CONSTRUCTION, OBJETS, citerne_souple, 0.25, [('damier', OLIVE), ('unie', NOIR)]),
    ('sac-vivres', CONSTRUCTION, OBJETS, lambda bm, p: sac(bm, p, 0.6, 0.4, 0.3), 0.04, [('damier', KAKI)]),
    ('sac-de-sable', CONSTRUCTION, OBJETS, lambda bm, p: sac(bm, p, 0.5, 0.32, 0.14), 0.03, [('damier', KAKI)]),
    ('sac-mortuaire', CONSTRUCTION, OBJETS, lambda bm, p: sac(bm, p, 2.0, 0.75, 0.3), 0.1, [('damier', NOIR)]),
    ('parachute', CONSTRUCTION, OBJETS, parachute, 0.5, [('damier', OLIVE), ('unie', OLIVE), ('unie', NOIR)]),
    ('lampadaire', CONSTRUCTION, OBJETS, lampadaire, 0.25, [('damier', GRIS), ('unie', JAUNE)]),
    ('feu-tricolore', CONSTRUCTION, OBJETS, feu_tricolore, 0.1,
     [('damier', GRIS), ('unie', NOIR), ('unie', ROUGE), ('unie', ORANGE), ('unie', VERT)]),
    ('abribus', CONSTRUCTION, OBJETS, abribus, 0.2, [('damier', GRIS), ('unie', NOIR)]),
    ('poubelle', CONSTRUCTION, OBJETS, poubelle, 0.05, [('damier', VERT), ('unie', NOIR)]),
    ('banc', CONSTRUCTION, OBJETS, banc, 0.1, [('damier', BOIS), ('unie', NOIR)]),
    ('panneau-signalisation', CONSTRUCTION, OBJETS, lambda bm, p: panneau(bm, p, False), 0.1,
     [('damier', ROUGE), ('unie', GRIS)]),
    ('panneau-direction', CONSTRUCTION, OBJETS, lambda bm, p: panneau(bm, p, True), 0.1,
     [('damier', BLANC), ('unie', GRIS)]),
    # Armes et outils portés.
    ('hk416f', CONSTRUCTION, ARMES, lambda bm, p: fusil(bm, p, 0.84, 0.25, 0.3), 0.01,
     [('damier', GRIS_FONCE), ('unie', NOIR)]),
    ('hk416f-lg', CONSTRUCTION, ARMES, lambda bm, p: fusil(bm, p, 0.84, 0.25, 0.3, lg=True), 0.01,
     [('damier', GRIS_FONCE), ('unie', NOIR), ('unie', GRIS)]),
    ('glock-17', CONSTRUCTION, ARMES, glock, 0.005, [('damier', GRIS_FONCE), ('unie', NOIR)]),
    ('minimi', CONSTRUCTION, ARMES, lambda bm, p: fusil(bm, p, 1.04, 0.25, 0.45, bipied=True), 0.01,
     [('damier', GRIS_FONCE), ('unie', NOIR)]),
    ('mag-58', CONSTRUCTION, ARMES, mag58, 0.01, [('damier', GRIS_FONCE), ('unie', NOIR), ('unie', OLIVE)]),
    ('scar-h-pr', CONSTRUCTION, ARMES, lambda bm, p: fusil(bm, p, 1.1, 0.28, 0.45, lunette=True), 0.01,
     [('damier', SABLE), ('unie', NOIR)]),
    ('hk417', CONSTRUCTION, ARMES, lambda bm, p: fusil(bm, p, 1.0, 0.27, 0.42, lunette=True), 0.01,
     [('damier', GRIS_FONCE), ('unie', NOIR)]),
    ('hecate-ii', CONSTRUCTION, ARMES,
     lambda bm, p: fusil(bm, p, 1.38, 0.3, 0.7, lunette=True, bipied=True, tube=0.004), 0.01,
     [('damier', GRIS_FONCE), ('unie', NOIR)]),
    ('at4-cs', CONSTRUCTION, ARMES, at4, 0.02, [('damier', OLIVE), ('unie', NOIR)]),
    ('lance-flammes', CONSTRUCTION, ARMES, lance_flammes, 0.02, [('damier', GRIS_FONCE), ('unie', NOIR), ('unie', ROUGE)]),
    ('grenade', CONSTRUCTION, ARMES, grenade, 0.005, [('damier', OLIVE), ('unie', METAL)]),
    ('drone-leger', CONSTRUCTION, ARMES, drone_leger, 0.01, [('damier', GRIS_FONCE), ('unie', NOIR)]),
    ('fusil-de-chasse', CONSTRUCTION, ARMES, lambda bm, p: fusil(bm, p, 1.15, 0.35, 0.7, chargeur=False), 0.01,
     [('damier', BOIS), ('unie', NOIR)]),
    ('lbd', CONSTRUCTION, ARMES, lbd, 0.01, [('damier', GRIS_FONCE), ('unie', NOIR)]),
    ('bouclier', CONSTRUCTION, ARMES, bouclier, 0.02, [('damier', GRIS_FONCE), ('unie', GRIS)]),
    ('pelle', CONSTRUCTION, ARMES, lambda bm, p: outil(bm, p, 1.0, 'pelle'), 0.02, [('damier', BOIS), ('unie', METAL)]),
    ('masse', CONSTRUCTION, ARMES, lambda bm, p: outil(bm, p, 0.9, 'masse'), 0.02, [('damier', BOIS), ('unie', METAL)]),
    ('brancard', CONSTRUCTION, ARMES, brancard, 0.05, [('damier', OLIVE), ('unie', KAKI)]),
    # Épaves : la teinte de la rouille, affaissées et penchées.
    ('epave-citadine', CONSTRUCTION, EPAVES, epave(lambda bm, p: voiture(bm, p, 3.9, 1.75, 1.48, -1.75, 1.0)), 0.2,
     EPAVE),
    ('epave-berline', CONSTRUCTION, EPAVES, epave(lambda bm, p: voiture(bm, p, 4.7, 1.83, 1.45, -1.4, 1.1)), 0.2,
     EPAVE),
    ('epave-break', CONSTRUCTION, EPAVES, epave(lambda bm, p: voiture(bm, p, 4.75, 1.83, 1.5, -2.2, 1.1)), 0.2,
     EPAVE),
    ('epave-suv', CONSTRUCTION, EPAVES,
     epave(lambda bm, p: voiture(bm, p, 4.5, 1.85, 1.68, -2.05, 1.05, garde=0.2, rayon=0.36)), 0.2, EPAVE),
    ('epave-fourgonnette', CONSTRUCTION, EPAVES, epave(lambda bm, p: fourgon_(bm, p, 4.4, 1.85, 1.85)), 0.2, EPAVE),
    ('epave-fourgon', CONSTRUCTION, EPAVES, epave(lambda bm, p: fourgon_(bm, p, 6.0, 2.05, 2.55)), 0.25, EPAVE),
    ('epave-camion-porteur', CONSTRUCTION, EPAVES,
     epave(lambda bm, p: camion_caisse(bm, p, 9.0, 2.55, 3.1, 3.6, 2, 0.5)), 0.4, EPAVE),
    ('epave-semi-remorque', CONSTRUCTION, EPAVES, epave(semi, roulis=2.0), 0.5, EPAVE),
    ('epave-camion-citerne-civil', CONSTRUCTION, EPAVES, epave(lambda bm, p: semi(bm, p, True), roulis=2.0), 0.5,
     EPAVE),
    ('epave-bus', CONSTRUCTION, EPAVES, epave(lambda bm, p: car_(bm, p, 12.0, 2.55, 3.0, True), roulis=2.0), 0.4,
     EPAVE),
    ('epave-car', CONSTRUCTION, EPAVES, epave(lambda bm, p: car_(bm, p, 12.5, 2.55, 3.6, False), roulis=2.0), 0.4,
     EPAVE),
    ('epave-tracteur-agricole', CONSTRUCTION, EPAVES, epave(tracteur_agricole), 0.25, EPAVE),
    ('epave-remorque-agricole', CONSTRUCTION, EPAVES, epave(remorque_agricole), 0.3, EPAVE),
    ('epave-pelle-mecanique', CONSTRUCTION, EPAVES, epave(pelle_mecanique, affaisse=0.05, roulis=2.0), 0.4, EPAVE),
    ('epave-chargeuse', CONSTRUCTION, EPAVES, epave(chargeuse), 0.4, EPAVE),
    ('epave-bulldozer', CONSTRUCTION, EPAVES, epave(bulldozer, affaisse=0.05, roulis=2.0), 0.4, EPAVE),
    ('epave-grue-mobile', CONSTRUCTION, EPAVES, epave(grue_mobile, roulis=2.0), 0.5, EPAVE),
    ('epave-moto-civile', CONSTRUCTION, EPAVES, epave(lambda bm, p: moto_(bm, p, 2.1, 1.2), affaisse=-0.06, roulis=70.0),
     0.15, EPAVE),
    ('epave-scooter', CONSTRUCTION, EPAVES, epave(lambda bm, p: moto_(bm, p, 1.9, 1.2, True), affaisse=-0.12,
                                                   roulis=70.0), 0.15, EPAVE),
    ('epave-bateau-de-peche', CONSTRUCTION, EPAVES, epave(bateau_de_peche, affaisse=1.2, roulis=14.0), 0.5, EPAVE),
    ('epave-voilier', CONSTRUCTION, EPAVES, epave(voilier, affaisse=0.6, roulis=25.0), 0.3, EPAVE),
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
    """Un modèle : sa caisse, et les pièces mobiles que rend sa construction
    (rôle, axe, parent, pivot, construction de la pièce)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    entete = bytearray(struct.pack('<B', len(materiaux)))
    for sorte, teinte in materiaux:
        if sorte == 'damier':
            jpeg = damier(teinte)
            entete += bytes((255, 255, 255)) + struct.pack('<I', len(jpeg)) + jpeg
        else:
            entete += bytes(teinte) + struct.pack('<I', 0)
    autres = []

    def caisse(bm, pres):
        r = construire(bm, pres)
        if pres and r:
            autres.extend(r)

    pres, loin = objet(caisse, True, case), objet(caisse, False, case)
    pieces = [(CAISSE, 2, AUCUN, (0.0, 0.0, 0.0), pres, loin)]
    for role, axe, parent, pivot, f in autres:
        pieces.append((role, axe, parent, pivot, objet(f, True, case), objet(f, False, case)))
    P = np.array([v.co for p in pieces for v in p[4].data.vertices])
    print('MODELE', nom, 'pièces', len(pieces), 'triangles', sum(len(p[4].data.polygons) for p in pieces),
          sum(len(p[5].data.polygons) for p in pieces),
          'dimensions', [round(float(x), 2) for x in P.max(axis=0) - P.min(axis=0)],
          'z', [round(float(P[:, 2].min()), 2), round(float(P[:, 2].max()), 2)])
    corps = bytearray(struct.pack('<B', len(pieces)))
    for role, axe, parent, pivot, p, l in pieces:
        corps += struct.pack('<BBB3f', role, axe, parent, *pivot)
        corps += niveau(p, len(materiaux)) + niveau(l, len(materiaux))
    b = nom.encode()
    return struct.pack('<B', len(b)) + b + struct.pack('<B', genre) + bytes(entete) + bytes(corps)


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

# EDA-S, engin de débarquement amphibie standard (E-01) -> modeles/vehicules/eda-s.p24v,
# format de militaires.py.
#
# Modélisé par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers. Cotes publiques :
# 28,5 m de long, 7 m de large ; le reste est relevé sur des photographies (approché, à
# vérifier). Pont à véhicules traversant, rampes avant et arrière relevées, timonerie à
# tribord. Tirant d'eau de 1,3 m, celui du catalogue (mod base, navires/eda-s.toml).
# Marques de l'Arbalète (L9100), communes aux quatorze engins.
#
# Construction et peinture : nappes.py et navires.py. Repère : mètres, +X avant, +Y
# gauche (bâbord), +Z haut, origine à la flottaison, au milieu de la coque.
#
# blender -b --factory-startup -P blender/eda-s.py -- <racine> <sortie>
# (<racine> n'est pas lue.)
import bpy, sys, os, math
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from navires import *

_RACINE, SORTIE = sys.argv[sys.argv.index('--') + 1:][:2]

AR = -14.25                 # tableau arrière
B = 3.5                     # demi-largeur
PUITS = 2.4                 # demi-largeur du pont à véhicules
FOND, SOLE = -1.3, 0.85     # fond de la coque, pont à véhicules
LISSE, HAUT = 2.1, 3.3      # plat-bord, dessus des caissons
CAISSON = (-12.0, -5.6)     # caissons latéraux : x arrière, x avant

# Avant de la coque, par hauteur : x et y des deux arêtes de la facette de proue.
NIVEAUX = [(FOND, 9.4, 3.2, 9.8, 2.35), (-0.95, 10.4, 3.42, 10.9, 2.42), (0.0, 12.0, B, 12.9, 2.45),
           (SOLE, 12.25, B, 13.55, 2.45), (LISSE, 12.45, B, 14.2, 2.5)]

# ---------------------------------------------------------------------------
# Coque.


def flanc(c, nom):
    """Bordé d'un bord, facette de proue comprise ; q = (x, z, 0 sur le flanc, 1 sur la facette)."""
    A, Q, U = [], [], []
    v = 0.0
    for i, (z, x1, y1, x2, y2) in enumerate(NIVEAUX):
        if i:
            v += math.hypot(z - NIVEAUX[i - 1][0], y1 - NIVEAUX[i - 1][2])
        xs = [AR, -9.0, -3.0, 3.0, 8.5, x1]
        l = math.hypot(x2 - x1, y2 - y1)
        A.append([(x, c * y1, z) for x in xs] + [(x1, c * y1, z), (x2, c * y2, z)])
        Q.append([(x, z, 0) for x in xs] + [(x1, z, 1), (x1 + l, z, 1)])
        U.append([(x, v) for x in xs] + [(x1, v), (x1 + l, v)])
    nappe(A, U, nom, nom, (0, c, 0), (1, 1), q=Q)


def coque():
    flanc(BABORD, 'flanc-b'); flanc(TRIBORD, 'flanc-t')
    # Fond, proue sous la rampe, tableau arrière.
    z, x1, y1, x2, y2 = NIVEAUX[0]
    nappe([[(AR, s * y1, z) for s in (-1, 1)], [(x1, s * y1, z) for s in (-1, 1)], [(x2, s * y2, z) for s in (-1, 1)]],
          [[(x, s * y) for s in (-1, 1)] for x, y in ((AR, y1), (x1, y1), (x2, y2))], 'fond', 'carene', (0, 0, -1))
    P = [(x2, y2, z) for z, _, _, x2, y2 in NIVEAUX[:4]]
    v = cumul([math.dist(P[i], P[i + 1]) for i in range(3)])
    nappe([[(x, s * y, z) for s in (-1, 1)] for x, y, z in P], [[(s * y, w) for s in (-1, 1)] for (_, y, _),
                                                                w in zip(P, v)],
          'proue', 'proue', (1, 0, -0.5))
    nappe([[(AR, s * y, z) for s in (-1, 1)] for y, z in ((3.2, FOND), (3.42, -0.95), (B, 0.0), (B, 0.3))],
          [[(s * y, z) for s in (-1, 1)] for y, z in ((3.2, FOND), (3.42, -0.95), (B, 0.0),
                                                      (B, 0.3))], 'tableau', 'tableau',
          (-1, 0, 0))
    # Plan incliné sous la rampe arrière, entre deux jambes.
    quad((AR, -2.2, 0.3), (AR, 2.2, 0.3), (-13.5, 2.2, SOLE), (-13.5, -2.2, SOLE), (-0.5, 0, 1), 'sole')
    n = len(NAPPES)
    bloc(AR, -13.4, 2.2, B - 0.002, 0.3, LISSE, 'jambe', 'plat-bord')
    # Mur du puits et plat-bord.
    A = np.array([[(x, PUITS, z) for x in (-13.4, -9, -3, 3, 9, 13.0)] for z in (SOLE, LISSE)])
    nappe(A, A[..., ::2], 'puits', 'puits', (0, -1, 0))
    P = [(-13.4, PUITS, B), (-3, PUITS, B), (5, PUITS, B), (12.45, PUITS, B), (14.2, PUITS, 2.5)]
    nappe([[(x, a, LISSE), (x, b, LISSE)] for x, a, b in P], [[(x, a), (x, b)] for x, a, b in P], 'plat-bord',
          'plat-bord',
          (0, 0, 1))
    quad((13.0, PUITS, SOLE), (14.2, PUITS, LISSE), (13.0, PUITS, LISSE), (13.0, PUITS, LISSE), (0, -1, 0), 'puits')
    # Caisson latéral, pavois arrière et pavois avant.
    a, b = CAISSON
    loft([(LISSE, rectangle(a, b, PUITS, B)), (HAUT, rectangle(a, b, PUITS, B))], 'caisson', 'passerelle-sol',
         plan='caisson')
    bloc(AR, AR + 0.12, 2.2, B - 0.12, LISSE, HAUT, 'pavois')
    bloc(2.2, 5.7, B - 0.1, B, LISSE, 3.12, 'pavois')
    for x in (2.6, 3.9, 5.2):
        bloc(x - 0.04, x + 0.04, B - 0.4, B - 0.1, LISSE, 3.0, 'gris', pas=(0, 0), densite=0.4)
    defenses()
    # Garde-corps, radeaux en fûts dans leur râtelier, bittes, bouées.
    garde([(5.75, B - 0.08, LISSE), (12.4, B - 0.08, LISSE), (13.7, 2.72, LISSE)], ecart=1.7, r=0.03)
    garde([(-0.3, B - 0.08, LISSE), (2.15, B - 0.08, LISSE)], ecart=1.3, r=0.03)
    garde([(a, B - 0.06, HAUT), (b, B - 0.06, HAUT), (b, PUITS + 0.05, HAUT)], ecart=1.6, r=0.03)
    for k in range(6):
        x = -5.05 + 0.82 * k
        barre((x, 3.02, LISSE + 0.06), (x, 3.02, LISSE + 1.02), 0.37, 'radeau', 16, pas=(1, 4))
        for z in (0.3, 0.72):
            barre((x, 3.02, LISSE + z), (x, 3.02, LISSE + z + 0.07), 0.385, 'gris', 16)
        barre((x, 3.02, LISSE + 1.02), (x, 3.02, LISSE + 1.08), 0.2, 'noire', 12)
    for z in (0.12, 0.95):
        barre((-5.5, B - 0.05, LISSE + z), (-0.5, B - 0.05, LISSE + z), 0.03, 'barre', 4)
    for x in (12.0, 7.2, 1.0, -12.9):
        bittes(x, 3.05, LISSE)
    bouee((-7.0, B - 0.02, HAUT + 0.62)); bouee((-11.6, B - 0.02, HAUT + 0.62))
    # Coffres, cabestan, manches de ventilation sur le plat-bord.
    for x, l, h in ((8.6, 0.9, 0.5), (10.4, 0.6, 0.65), (6.4, 0.5, 0.8)):
        bloc(x, x + l, PUITS + 0.1, PUITS + 0.6, LISSE, LISSE + h, 'coffre', pas=(0, 0), densite=0.7)
    barre((11.2, 2.9, LISSE), (11.2, 2.9, LISSE + 0.45), 0.17, 'gris', 14)
    barre((11.2, 2.9, LISSE + 0.45), (11.2, 2.9, LISSE + 0.53), 0.24, 'gris', 14)
    for x in (-11.2, -9.6, -8.0):
        bloc(x, x + 0.8, PUITS + 0.12, PUITS + 0.72, HAUT, HAUT + 0.3, 'coffre', pas=(0, 0), densite=0.7)
    # Glènes de cordage pendues au garde-corps arrière.
    for x in (-12.7, -13.3):
        barre((x, B - 0.26, LISSE + 0.35), (x, B - 0.26, LISSE + 1.3), 0.14, 'cordage', 12)
        barre((x, B - 0.26, LISSE + 1.05), (x, B - 0.26, LISSE + 1.12), 0.155, 'noire', 12)
    barre((AR + 0.5, B - 0.35, LISSE), (AR + 0.5, B - 0.35, HAUT + 0.35), 0.05, 'gris', 8)
    # Fanaux de proue.
    barre((13.6, 2.75, LISSE), (13.6, 2.75, LISSE + 1.3), 0.03, 'barre', 6)
    barre((13.52, 2.75, LISSE + 1.35), (13.75, 2.75, LISSE + 1.35), 0.1, 'clair', 12)
    symetriser(n)
    bloc(AR, a, B - 0.12, B, LISSE, HAUT, 'pavois-b'); bloc(AR, a, -B, -B + 0.12, LISSE, HAUT, 'pavois-t')
    bloc(-13.4, 13.4, -PUITS, PUITS, SOLE - 0.2, SOLE, 'puits', 'sole', plan='sole-puits')


def defenses():
    """Défenses noires tubulaires du flanc, en trapèze à l'avant."""
    y = B + 0.02
    lignes = [[(12.35, 1.42), (-5.8, 1.36)], [(9.7, 1.42), (5.5, 0.44), (-0.6, 0.52), (-3.5, 0.9), (-12.4, 0.95),
                                              (AR + 0.1, 0.3)],
              [(-12.1, 1.52), (AR + 0.1, 1.54)], [(3.4, 1.4), (2.0, 0.46)], [(-3.3, 1.37), (-4.6, 0.92)],
              [(-12.7, 1.5), (-13.7, 0.5)]]
    for l in lignes:
        for (x0, z0), (x1, z1) in zip(l, l[1:]):
            barre((x0, y, z0), (x1, y, z1), 0.13, 'defense', 12, pas=(1, 6))
    barre((12.35, y, 1.42), (13.85, 2.52, 1.42), 0.13, 'defense', 12, pas=(1, 6))


def rampes():
    e = np.array([1.15, 0.0, 3.9]) / np.hypot(1.15, 3.9)
    o = np.array([13.45, 0, SOLE - 0.05])
    rampe(o, e, [(0.0, -2.35, 2.35), (3.95, -2.35, 2.35), (4.1, -2.2, 2.2)], 0.14, 'rampe-av')
    n = np.array([e[2], 0, -e[0]])
    for y in np.linspace(-2.15, 2.15, 6):       # raidisseurs de la face avant
        p = o + np.array([0, y, 0]) + n * 0.15
        barre(p + e * 0.15, p + e * 3.95, 0.09, 'nervure', 4, pas=(1, 1))
    for w in (0.6, 2.2, 3.7):
        p = o + n * 0.12
        barre(p + e * w + (0, -2.3, 0), p + e * w + (0, 2.3, 0), 0.06, 'nervure', 4)
    for s in (-1, 1):                           # vérins de la rampe
        barre((11.9, s * 2.28, SOLE + 0.7), o + e * 1.9 + (0, s * 2.28, 0), 0.055, 'clair', 10)
        barre((11.0, s * 2.28, SOLE + 0.5), (11.95, s * 2.28, SOLE + 0.72), 0.085, 'gris', 10)
    e = np.array([-0.3, 0.0, 2.3]) / np.hypot(0.3, 2.3)
    o = np.array([-13.55, 0, SOLE])
    rampe(o, e, [(0.0, -2.1, 2.1), (2.55, -2.1, 2.1), (2.65, -2.0, 2.0)], 0.12, 'rampe-ar')
    rampe(o + (0.2, 0, 0.35), e, [(0.0, -2.0, 2.0), (2.1, -2.0, 2.0)], 0.1, 'rampe-ar2')


# ---------------------------------------------------------------------------
# Timonerie, à tribord, au-dessus du caisson ; mât, armes.


def timonerie():
    def c(xa, xf, xn, yi, d):
        return [(xa, -B + 0.08 + d), (xf, -B + 0.08 + d), (xn, -B + 0.5 + d), (xn, yi - 0.45), (xf, yi), (xa, yi)]
    loft([(2.75, c(-10.3, -6.6, -6.15, -1.5, 0.0)), (3.85, c(-10.3, -6.6, -6.15, -1.5, 0.0)),
          (4.72, c(-10.2, -7.1, -6.72, -1.58, 0.1))], 'timonerie', dessous='gris', plan='timonerie', reel=True)
    loft([(4.72, c(-10.35, -7.0, -6.5, -1.48, 0.0)), (4.82, c(-10.35, -7.0, -6.5, -1.48, 0.0))], 'clair', 'toit',
         dessous='gris')
    # Toit : panneau, projecteurs, antennes.
    bloc(-9.6, -8.7, -2.9, -2.1, 4.82, 4.92, 'coffre', pas=(0, 0), densite=0.7)
    for y in (-3.0, -2.0):
        barre((-7.3, y, 4.82), (-7.3, y, 5.05), 0.04, 'pied', 8)
        barre((-7.4, y, 5.12), (-7.16, y, 5.12), 0.11, 'clair', 12)
    boule((-8.2, -1.95, 5.05), 0.17, n=12)
    barre((-8.2, -1.95, 4.82), (-8.2, -1.95, 4.95), 0.06, 'pied', 8)
    for y in (-2.85, -2.35):
        barre((-6.2, y, 3.95), (-6.62, y + 0.12, 4.55), 0.013, 'noire')
    # Mât : fût, vergue, radar, feux, haubans.
    x, y = -11.45, -3.0
    tronc(HAUT, (x - 0.2, x + 0.2, y - 0.16, y + 0.16), 6.9, (x - 0.1, x + 0.1, y - 0.09, y + 0.09), 'mature')
    barre((x, y, 6.9), (x, y, 8.2), 0.05, 'clair', 10, r2=0.035)
    barre((x, y - 0.75, 7.0), (x, y + 0.75, 7.0), 0.035, 'clair', 8)
    barre((x, y, 6.35), (x + 0.75, y, 6.35), 0.05, 'clair', 8)
    barre((x + 0.72, y, 6.38), (x + 0.72, y, 6.62), 0.33, 'dome', 18, pas=(1, 3))
    for z in (7.45, 7.85, 8.2):
        barre((x, y, z), (x, y, z + 0.13), 0.08, 'noir', 12)
    for a in (-0.7, 0.7):
        barre((x, y + a, 7.0), (x, y + a, 8.3 + 0.4 * a), 0.012, 'noire', r2=0.006)
        barre((x, y + a, 7.0), (x - 0.3, y + a * 0.6, HAUT), 0.008, 'noire')
    bouee((x + 0.9, -B + 0.02, HAUT + 0.62))
    pavillon((x, y + 0.75, 5.5), (x - 0.25, y + 0.75, 7.0), l=1.05)
    # Manche à air devant la timonerie, antennes fouets.
    x, y = -5.86, -2.95
    barre((x, y, HAUT), (x, y, HAUT + 0.55), 0.19, 'gris', 16)
    barre((x, y, HAUT + 0.55), (x, y, HAUT + 0.9), 0.19, 'gris', 16, r2=0.29)
    barre((x, y, HAUT + 0.9), (x, y, HAUT + 1.0), 0.29, 'gris', 16, r2=0.21)
    for px, py, z, h in ((7.9, 3.2, LISSE, 3.2), (7.9, -3.2, LISSE, 3.2), (-6.0, 3.2, HAUT, 2.8),
                         (-10.0, -1.75, 4.82, 2.6)):
        barre((px, py, z), (px, py, z + 0.3), 0.035, 'noire', 6)
        barre((px, py, z + 0.25), (px, py, z + h), 0.013, 'noire', r2=0.006)
    mitrailleuse((3.3, 3.0, LISSE), 70, h=1.35); mitrailleuse((3.3, -3.0, LISSE), -70, h=1.35)
    mitrailleuse((-11.0, 2.95, HAUT), 150, h=1.15); mitrailleuse((-13.2, -2.7, LISSE + 0.4), 190, h=1.35)
    for s in (-1, 1):                           # extincteurs, manches d'incendie
        barre((-3.9, s * 2.52, LISSE), (-3.9, s * 2.52, LISSE + 0.55), 0.09, 'incendie', 12)
        bloc(0.1, 0.6, *sorted((s * 2.45, s * 2.7)), LISSE, LISSE + 0.6, 'incendie', pas=(0, 0), densite=0.6)


# ---------------------------------------------------------------------------
# Peinture.

COQUE = np.array((142, 151, 159)) / 255
CARENE = np.array((128, 44, 36)) / 255
SOL = np.array((66, 69, 73)) / 255


def bosses(t, x, z, graine):
    """Bordé soudé sur ses membrures : léger relief, tôles, cordons."""
    m = (x / 0.62 - np.round(x / 0.62)) * 0.62
    t.eclat(0.028 * np.cos(m * 2 * math.pi / 0.62) + 0.035 * bruit(np.stack([x * 1.4, z * 1.1, 0 * x], 1), graine))
    t.trait((x / 3.1 - np.round(x / 3.1)) * 3.1, l=0.008, force=0.35)
    t.trait(z - 1.12, l=0.008, force=0.25)


def bas_de_coque(t, x, z):
    """Liston noir de flottaison, carène rouge."""
    t.pose(z - 0.24, NOIR, 0.95)
    t.pose(z - 0.06, CARENE)
    k = np.clip(0.5 - z * 0.5 + 0.7 * bruit(np.stack([x * 0.9, z * 2.4, 0 * x], 1), 407), 0, 1) * (z < 0.24) * 0.4
    t.c += (np.array((82, 78, 58), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)


def peindre_flanc(cote):
    def f(q, flou):
        x, z, p = q.T
        a = -x * cote
        t = Toile(len(q), COQUE, flou)
        bosses(t, x, z, 401 + cote)
        vieillir(t, np.stack([x, z, 0 * x], 1), 403 + cote)
        coulures(t, x, z, 411 + cote, 0.8, rouille=0.7)
        fl = p < 0.5
        k = np.exp(-(np.abs(z - 1.2) / 0.5) ** 2) * np.clip(bruit(np.stack([x * 1.1, z * 0.4, 0 * x], 1), 413), 0, 1)
        t.eclat(-0.12 * k)                                                  # frottements autour des défenses
        for x0, x1, b, c in ((-0.2, 0.8, 0.78, 1.04), (-3.6, -2.7, 1.12, 1.26), (-10.6, -9.7, 1.12, 1.3)):
            d = np.where(fl, boite(x, z, x0, x1, b, c, 0.02), 9.0)
            t.pose(d, COQUE * 0.7)
            t.pose(np.where(np.sin(z * 2 * math.pi / 0.1) > 0, d + 0.03, 9.0), NOIR)
        for x0, z0 in ((10.4, 0.42), (-4.6, 0.55), (-13.4, 0.75)):          # repères de propulseur
            d = np.where(fl, np.hypot(x - x0, z - z0), 9.0)
            t.trait(d - 0.13, NOIR, l=0.022, force=0.9)
            u, v = (x - x0 + z - z0) * 0.707, (x - x0 - z + z0) * 0.707
            t.pose(np.maximum(d - 0.13, np.minimum(np.abs(u), np.abs(v)) - 0.02), NOIR)
        for x0 in (-9.2, 3.8):                                             # sorties d'eau et échappement
            t.pose(np.where(fl, np.hypot(x - x0, z - 0.42) - 0.09, 9.0), NOIR * 0.7)
        d = np.where(fl, np.hypot((x + 9.2) * 0.6, z - 0.75), 9.0)
        t.c += (NOIR.astype(np.float32) - t.c) * (0.5 * np.exp(-(d / 0.4) ** 2))[:, None].astype(np.float32)
        for x0 in (9.0, -4.0, -12.6):
            d = np.maximum(np.abs((z - 0.1) / 0.2 - np.round((z - 0.1) / 0.2)) * 0.2 - 0.045, np.abs(x - x0) - 0.05)
            t.pose(np.where(fl & (z < 1.1), d, 9.0), BLANC, 0.85)
        bas_de_coque(t, x, z)
        a0 = -6.05 if cote == BABORD else 3.6
        for c, d in zip('L9100', (0.0, 0.56, 1.08, 1.48, 2.12)):             # chiffres espacés, entre deux défenses
            ecrire(t, c, 0.46, a, z, a0 + d, 0.74, BLANC, ou=fl * 1.0, flou=0.012)
        return t.c
    return f


def peindre_pavois(face=None, a0=0.0):
    """Pavois ; le nom du navire à l'abscisse `a0` du pan `face`."""
    def f(q, flou):
        a, z, k = q.T
        pan = np.floor(k / 1000)
        t = Toile(len(q), COQUE, flou)
        bosses(t, a, z, 421)
        vieillir(t, np.stack([a, z, pan], 1), 423)
        coulures(t, a, z, 425, 0.8, rouille=0.6)
        if face is not None:
            ecrire(t, 'ARBALETE', 0.22, a, z, a0, 2.72, BLANC, ou=(pan == face) * 1.0, flou=0.006)
        return t.c
    return f


def decor_caisson(t, a, z, pan):
    bosses(t, a, z, 431)
    for p, x0 in ((2, 0.9), (2, 3.9), (0, 1.4), (0, 4.6)):
        d = np.where(pan == p, boite(a, z, x0, x0 + 1.0, 2.5, 3.05, 0.05), 9.0)
        if p == 0:
            t.pose(d, COQUE * 0.7)
            t.pose(np.where(np.sin(z * 2 * math.pi / 0.11) > 0, d + 0.04, 9.0), NOIR)
        else:
            t.trait(d, JOINT, l=0.012, force=0.5)


def peindre_carene(q, flou):
    x, y, z = q.T
    t = Toile(len(q), CARENE * 0.9, flou)
    t.eclat(0.1 * bruit(q * 0.5, 441) + 0.05 * bruit(q * 6.0, 442))
    return t.c


def peindre_proue(q, flou):
    x, y, z = q.T
    t = Toile(len(q), COQUE * 0.92, flou)
    vieillir(t, q, 445)
    t.trait((y / 0.8 - np.round(y / 0.8)) * 0.8, l=0.01, force=0.35)
    k = np.clip(bruit(q * np.array((0.4, 4.0, 0.7)), 447) - 0.1, 0, 1) * 0.6         # raclée par les grèves
    t.c += (np.array((118, 96, 78), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    bas_de_coque(t, y * 3, z)
    return t.c


def peindre_sole(q, flou):
    x, y, z = q.T
    t = Toile(len(q), SOL, flou)
    t.eclat(0.12 * bruit(q * 0.5, 451) + 0.08 * bruit(q * 13.0, 452))
    t.trait((x / 1.55 - np.round(x / 1.55)) * 1.55, l=0.01, force=0.4)
    for y0 in (-1.75, 1.75):
        t.trait(y - y0, JAUNE * 0.95, l=0.05, force=0.8)
    i, j = (x / 1.55 - np.round(x / 1.55)) * 1.55, (y / 0.9 - np.round(y / 0.9)) * 0.9
    c = np.where(np.abs(y) < 2.1, np.hypot(i, j), 9.0)
    t.pose(c - 0.085, METAL * 0.55)
    t.pose(c - 0.045, NOIR)
    for y0 in (-1.0, 1.0):                                                    # passages de roues
        k = np.exp(-((y - y0) / 0.33) ** 2) * np.clip(0.55 + bruit(q * np.array((0.35, 2.0, 1)), 453), 0, 1)
        t.c += (np.array((112, 104, 92), np.float32) / 255 - t.c) * (0.55 * k)[:, None].astype(np.float32)
    k = np.clip(bruit(q * 0.9, 454) - 0.15, 0, 1) * 0.55
    t.c += (np.array((150, 134, 104), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_puits(q, flou):
    x, y, z = q.T
    if np.ptp(z) == 0:
        return peindre_sole(q, flou)
    t = Toile(len(q), COQUE * 0.93, flou)
    vieillir(t, np.stack([x, z, 0 * x], 1), 461)
    m = np.abs((x / 0.78) % 1 - 0.5) * 0.78                                   # membrures apparentes
    t.eclat(np.where(m < 0.06, 0.09, 0) - 0.10 * np.exp(-np.clip(m - 0.06, 0, 9) / 0.05))
    t.trait(z - 1.5, JOINT, l=0.02, force=0.5)
    t.pose(z - SOLE - 0.12, SOL * 1.1, 0.8)
    coulures(t, x, z, 463, 1.1)
    return t.c


def regards(t, y, w):
    """Trois regards en caillebotis, pour voir devant depuis la timonerie."""
    for y0 in (-1.35, 0.0, 1.35):
        d = boite(y, w, y0 - 0.52, y0 + 0.52, 1.55, 3.05, 0.1)
        t.pose(d - 0.05, COQUE * 0.8)
        t.pose(d, NOIR * 0.9)
        g = np.minimum(np.abs((y / 0.11) % 1 - 0.5) * 0.11, np.abs((w / 0.11) % 1 - 0.5) * 0.11) - 0.014
        t.pose(np.maximum(d, g), METAL * 0.95)


def peindre_rampe_av(q, flou):
    y, w, s = q.T
    p = np.stack([y, w, 0 * y], 1)
    t, r = Toile(len(q), np.array((70, 75, 80)) / 255, flou), Toile(len(q), COQUE * 0.88, flou)
    t.eclat(0.12 * bruit(p * np.array((4.0, 0.6, 1)), 471) + 0.08 * bruit(p * 1.5, 472))
    k = np.clip(1.0 - w, 0, 1) * np.clip(0.4 + bruit(p * np.array((5.0, 0.8, 1)), 473), 0, 1) * 0.6
    t.c += (np.array((136, 130, 122), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    # Face de roulement : barrettes, usure des roues.
    r.eclat(0.06 * bruit(p * 1.1, 474) + 0.04 * bruit(p * 9.0, 475))
    r.trait((w / 0.24 - np.round(w / 0.24)) * 0.24, COQUE * 1.15, l=0.022, force=0.7)
    for y0 in (-1.0, 1.0):
        k = np.exp(-((y - y0) / 0.36) ** 2) * np.clip(0.5 + bruit(p * np.array((3.0, 0.7, 1)), 476), 0, 1) * 0.55
        r.c += (np.array((92, 84, 74), np.float32) / 255 - r.c) * k[:, None].astype(np.float32)
    for a in (-2.35, 2.17):
        d = np.maximum(a - y, y - a - 0.18)
        r.pose(d, JAUNE, 0.9)
        r.pose(np.maximum(d, np.abs(((w + y) / 0.5) % 1 - 0.5) * 0.35 - 0.0875), NOIR, 0.95)
    regards(t, y, w); regards(r, y, w)
    t.c[s < 0] = r.c[s < 0]
    return t.c


def peindre_rampe_ar(q, flou):
    y, w, s = q.T
    p = np.stack([y, w, 0 * y], 1)
    t = Toile(len(q), COQUE * 0.8, flou)
    t.eclat(0.06 * bruit(p * 1.3, 481) + 0.05 * bruit(p * 10.0, 482))
    for y0 in np.arange(-1.8, 1.9, 0.3):                                       # bandes antidérapantes
        t.pose(np.maximum(np.abs(y - y0) - 0.075, 0.1 - w), NOIR * 1.3, 0.9)
    d = np.abs(y) - 0.42
    t.pose(d, NOIR * 1.3)
    t.pose(np.maximum(d, np.abs(((w - np.abs(y) * 1.3) / 0.62) % 1 - 0.5) * 0.4 - 0.11), JAUNE, 0.95)
    return t.c


def peindre_plat_bord(q, flou):
    x, y, z = q.T
    t = Toile(len(q), COQUE * 0.74, flou)
    t.eclat(0.08 * bruit(q * 0.8, 491) + 0.07 * bruit(q * 14.0, 492))
    t.trait((x / 1.55 - np.round(x / 1.55)) * 1.55, l=0.01, force=0.35)
    return t.c


def decor_timonerie(t, a, z, pan):
    t.eclat(0.03 * bruit(np.stack([a * 1.3, z * 1.3, 0 * a + pan], 1), 495))
    ouverture(t, np.where(pan == 5, boite(a, z, 0.35, 1.15, 2.95, 4.62, 0.16), 9.0), 'porte', a, z)
    ouverture(t, np.where(pan == 4, boite(a, z, 0.9, 1.7, 2.95, 4.62, 0.16), 9.0), 'porte', a, z)


V = [('vitre', p, a, b, 3.98, 4.56) for p, a, b in ((0, 1.2, 2.0), (0, 2.3, 3.3), (1, 0.07, 0.5), (2, 0.06, 0.52),
                                                    (2, 0.6, 1.06),
                                                    (3, 0.07, 0.5), (4, 0.1, 0.8), (4, 1.95, 2.75), (5, 0.5, 1.0))]


PEINTRES = pieces_communes(601) | {
    'flanc-b': peindre_flanc(BABORD), 'flanc-t': peindre_flanc(TRIBORD),
    'carene': peindre_carene, 'proue': peindre_proue,
    'tableau': peindre_proue, 'jambe': peindre_pavois(), 'pavois': peindre_pavois(),
    'pavois-b': peindre_pavois(2, 0.45), 'pavois-t': peindre_pavois(0,
                                                                    0.4), 'puits': peindre_puits, 'sole': peindre_sole,
    'plat-bord': peindre_plat_bord, 'passerelle-sol': peindre_plat_bord, 'caisson': murs(501, base=COQUE, toles_=9.0,
        rouille=0.6, decor=decor_caisson),
    'defense': gris(NOIR * 1.25, 511, 1.8),
    'coffre': gris(COQUE * 0.84, 513, 1.4), 'cordage': gris(np.array((168, 152, 116)) / 255, 515, 2.0),
    'nervure': gris(np.array((84, 89, 94)) / 255, 517, 1.6), 'mature': gris(CLAIR * 0.98,
        519), 'toit': gris(CLAIR * 0.92, 521),
    'rampe-av': peindre_rampe_av, 'rampe-ar': peindre_rampe_ar, 'rampe-ar2': gris(COQUE * 0.7, 523, 1.5),
    'timonerie': murs(531, V, base=COQUE, toles_=9.0, rouille=0.4, decor=decor_timonerie, force=0.7),
}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coque(); rampes(); timonerie()
    modele('eda-s', NAVIRE, (1.0, 0.0, 0.0), PEINTRES, SORTIE, ombre=2.0)


main()

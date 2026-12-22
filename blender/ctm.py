# CTM, chaland de transport de matériel (E-01) -> modeles/vehicules/ctm.p24v, format de
# militaires.py.
#
# Modélisé par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers. Cotes publiques :
# 23,8 m de long, 6,35 m de large ; le reste est relevé sur des photographies (approché, à
# vérifier). Étrave formée par la rampe, relevée ; puits ouvert ; cabine à l'arrière.
# Tirant d'eau de 1,3 m, celui du catalogue (mod base, navires/ctm.toml). Marques du CTM 30,
# communes à tous.
#
# Construction et peinture : nappes.py et navires.py. Repère : mètres, +X avant, +Y
# gauche (bâbord), +Z haut, origine à la flottaison, au milieu de la coque.
#
# blender -b --factory-startup -P blender/ctm.py -- <racine> <sortie>
# (<racine> n'est pas lue.)
import bpy, sys, os, math
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from navires import *

_RACINE, SORTIE = sys.argv[sys.argv.index('--') + 1:][:2]

AR = -11.9                  # tableau arrière
B = 3.175                   # demi-largeur
COIN = 0.32                 # arrondi des coins arrière
PUITS = 2.1                 # demi-largeur du puits
CLOISON = -5.8              # arrière du puits
SOLE = 0.35                 # plancher du puits
ETRAVE = 2.45               # demi-largeur de la coque contre la rampe


def pont(x):
    """Hauteur du pont : tonture qui monte vers l'étrave."""
    return 1.6 + 1.0 * np.clip((x - AR) / 21.9, 0, 2) ** 1.25


def fond(x):
    """Hauteur du fond : relevé à l'arrière sur les hélices, et vers l'étrave."""
    return float(np.interp(x, [AR, -9.5, -6.5, 3.0, 6.1, 7.4], [-0.12, -0.45, -1.3, -1.3, -0.95, -0.72]))


def x_coin(z):
    """Départ du coin avant, plus sombre, sur le flanc."""
    return 7.1 + 2.9 * z / 2.6


def x_etrave(z):
    """Plan de la rampe relevée."""
    return 8.4 + 3.45 * z / 2.7


# ---------------------------------------------------------------------------
# Coque.

# Profil d'un couple, de la quille au pont : (part de la hauteur, décalage en z, retrait en y).
PROFIL = [(0, 0.0, 0.42), (0, 0.10, 0.12), (0, 0.27, 0.0), (0.45, 0.0, 0.0), (1, -0.15, 0.0), (1, -0.045, 0.045),
          (1, 0.0, 0.15)]


def couple(x, y, retrait=1.0, suit=None):
    """Points d'un couple ; `suit` : abscisse donnée par la hauteur (coin avant, étrave)."""
    L = []
    for part, dz, dy in PROFIL:
        X = x
        for _ in range(8 if suit else 1):
            z = fond(X) + part * (pont(X) - fond(X)) + dz
            X = suit(z) if suit else x
        L.append((X, y - dy * retrait, z))
    return L


def flanc():
    """Bordé de bâbord, coin arrière arrondi compris ; q = (x, z, 1 sur le coin avant)."""
    a = np.radians(np.linspace(0, 90, 6))
    C = [(couple(AR + COIN * (1 - math.sin(t)), B - COIN * (1 - math.cos(t)), 1.0), 0) for t in a[::-1]]
    # Au tableau, le retrait se fait vers l'avant.
    for (c, _), t in zip(C, a[::-1]):
        for k, (_, _, dy) in enumerate(PROFIL):
            x, y, z = c[k]
            c[k] = (x + dy * math.sin(t), y + dy * (1 - math.cos(t)), z)
    C += [(couple(x, B), 0) for x in (-9.0, CLOISON, -2.4, 1.0, 4.5)]
    C += [(couple(7.0, B, 1.0, x_coin), 0), (couple(7.0, B, 1.0, x_coin), 1), (couple(8.0, ETRAVE, 1.0, x_etrave), 1)]
    P = np.array([c for c, _ in C]).transpose(1, 0, 2)
    m = np.array([k for _, k in C], float)
    u = cumul(np.linalg.norm(np.diff(P[3, :, :2], axis=0), axis=1))
    dy = np.array([d for _, _, d in PROFIL])[:, None] * np.array([-1, -1, -1, 0, 1, 1, 1])[:, None]
    # Au coin avant, l'abscisse de peinture suit chaque ligne : pas de cisaillement.
    U = np.stack([np.repeat(u[None], len(P), 0), P[..., 2] + dy], 2)
    U[:, -3:, 0] += P[:, -3:, 0] - P[3, -3:, 0]
    U[:, -2:, 0] += 0.3                                     # joint de deux teintes : taches séparées
    Q = np.stack([P[..., 0], P[..., 2], np.repeat(m[None], len(P), 0)], 2)
    for c, nom in ((BABORD, 'flanc-b'), (TRIBORD, 'flanc-t')):
        s = np.array([1, c, 1])
        k = len(m) - 2
        axe = np.array([[-4.0, 0.0, 0.7]])
        nappe(P[:, :k] * s, U[:, :k], nom, nom, np.repeat(axe, len(P), 0), (1, 1), q=Q[:, :k])
        nappe(P[:, k:] * s, U[:, k:], nom + '-coin', nom, (0.3, c, 0), (1, 1), q=Q[:, k:])
    return P


def coque():
    P = flanc()
    s = np.array([1, -1, 1])
    # Tableau arrière, fond, pied d'étrave.
    A = np.stack([P[:, 0], P[:, 0] * s], 1)
    U = np.stack([A[..., 1], A[..., 2] + np.array([-0.4, -0.1, 0, 0, 0, 0.05, 0.15])[:, None]], 2)
    nappe(A, U, 'tableau', 'tableau', (-1, 0, 0.2), (1, 1), q=np.stack([A[..., 1], A[..., 2], 0 * A[..., 0]], 2))
    A = np.stack([P[0], P[0] * s], 1)
    nappe(A, A[..., :2], 'fond', 'carene', (0, 0, -1))
    z = np.array([fond(7.4) - 0.0, 0.0, 0.22])
    A = np.array([[(x_etrave(k), c * ETRAVE, k) for c in (-1, 1)] for k in z])
    nappe(A, A[..., 1:], 'pied', 'pied-etrave', (1, 0, -0.5))
    n = len(NAPPES)
    # Pont : plage arrière, puis passavants de part et d'autre du puits.
    H = P[-1]
    i = next(k for k in range(len(H)) if abs(H[k, 0] - CLOISON) < 1e-6)
    for K, y in ((range(0, i + 1), 0.0), (range(i, len(H)), PUITS)):
        A = np.array([[H[k], (H[k, 0], y, H[k, 2])] for k in K])
        nappe(A, A[..., :2], f'pont-{y}', 'pont', (0, 0, 1))
    # Murs du puits, hiloire.
    t = np.linspace(0, 1, 6)
    bas = [(CLOISON + (x_etrave(SOLE) - CLOISON) * k, PUITS, SOLE) for k in t]
    haut = [(CLOISON + (H[-1, 0] - CLOISON) * k, PUITS, float(pont(CLOISON + (H[-1, 0] - CLOISON) * k))) for k in t]
    A = np.array([bas, haut])
    nappe(A, A[..., ::2], 'puits', 'puits', (0, -1, 0))
    X = np.linspace(-5.2, 8.6, 6)
    Z = pont(X)
    A = np.array([[(x, PUITS + d, z + h) for d, h in ((0.0, -0.02), (0.0, 0.42), (0.09, 0.42), (0.09, 0.0))] for x,
                  z in zip(X, Z)])
    U = np.array([[(x, v) for v in (0, 0.44, 0.53, 0.95)] for x in X])
    nappe(A, U, 'hiloire', 'hiloire', np.array([(x, PUITS + 0.045, z) for x, z in zip(X, Z)]), (1, 1))
    for x in np.arange(-4.6, 8.7, 1.65):                    # goussets de l'hiloire
        z = float(pont(x))
        quad((x, PUITS + 0.09, z), (x, PUITS + 0.3, z), (x, PUITS + 0.09, z + 0.38), (x, PUITS + 0.09, z + 0.38),
             (-1, 0, 0),
             'gris', (0, 0), 0.4, plan='gousset')
        quad((x, PUITS + 0.09, z), (x, PUITS + 0.3, z), (x, PUITS + 0.09, z + 0.38), (x, PUITS + 0.09, z + 0.38),
             (1, 0, 0),
             'gris', (0, 0), 0.4, plan='gousset')
    passavant()
    helices()
    symetriser(n)
    # Plancher et cloison arrière du puits, dessous de la rampe.
    A = np.array([[(x, y, z) for y in (-PUITS, PUITS)] for x, z in ((CLOISON, SOLE), (8.1, SOLE),
                                                                    (x_etrave(0.22), 0.24))])
    nappe(A, A[..., :2], 'sole', 'sole', (0, 0, 1))
    quad((CLOISON, -PUITS, SOLE), (CLOISON, PUITS, SOLE), (CLOISON, PUITS, float(pont(CLOISON))),
         (CLOISON, -PUITS, float(pont(CLOISON))), (1, 0, 0), 'puits', plan='cloison',
         q=[[(-PUITS, 0, SOLE), (PUITS, 0, SOLE)], [(-PUITS, 0, 1.9), (PUITS, 0, 1.9)]])
    rampe_avant()


def passavant():
    """Ce qui est monté sur le pont, à bâbord (doublé à tribord)."""
    def p(x, y, h=0.0):
        return (x, y, float(pont(x)) + h)
    garde([p(x, B - 0.2) for x in (-4.6, 1.0, 6.0, 9.3)] + [p(11.0, 2.62)], h=1.0, ecart=1.45, r=0.026)
    garde([p(-5.6, B - 0.2), p(-8.4, B - 0.2), p(-11.5, B - 0.2), p(-11.68, B - 0.45), p(-11.68, 0.55)], h=1.0,
          ecart=1.3, r=0.026)
    for x in (9.2, 3.2, -10.6):
        bittes(x, B - 0.52, float(pont(x)), ecart=0.4)
    for x in (-3.0, 0.6, 5.6):                              # champignons d'aération
        barre(p(x, 2.66), p(x, 2.66, 0.3), 0.09, 'gris', 12)
        barre(p(x, 2.66, 0.28), p(x, 2.66, 0.4), 0.17, 'gris', 14, r2=0.1)
    for x in (7.4, -8.2):                                   # défenses blanches pendues au bordé
        barre((x, B + 0.17, 0.45), (x, B + 0.17, 1.3), 0.16, 'radeau', 14, pas=(1, 4))
        barre((x, B + 0.17, 1.3), (x, B + 0.17, 1.42), 0.16, 'radeau', 14, r2=0.05)
        barre((x, B + 0.17, 0.33), (x, B + 0.17, 0.45), 0.05, 'radeau', 14, r2=0.16)
        barre((x, B + 0.17, 1.4), p(x, B - 0.12, 0.02), 0.014, 'noire')
    # Chaîne de la rampe, qui pend le long du coin avant.
    a, b = np.array((11.75, ETRAVE + 0.08, 2.55)), np.array((9.75, B - 0.02, 2.48))
    c = [a + (b - a) * k + np.array([0, 0.05, -1.15 * 4 * k * (1 - k)]) for k in np.linspace(0, 1, 11)]
    for u, v in zip(c, c[1:]):
        barre(u, v, 0.03, 'chaine', 4)
    # Vérin et bras de la rampe, sur le passavant.
    barre(p(8.4, 2.32, 0.2), p(9.9, 2.32, 0.24), 0.09, 'gris', 12, pas=(1, 4))
    barre(p(9.9, 2.32, 0.24), (11.55, 2.32, 2.75), 0.045, 'clair', 10)
    bloc(8.1, 8.5, 2.2, 2.46, float(pont(8.2)), float(pont(8.2)) + 0.36, 'gris', pas=(0, 0), densite=0.5)


def helices():
    """Arbres, hélices et safrans sous la voûte arrière : visibles quand le chaland est échoué."""
    y, x, z = 1.25, -10.75, -0.82
    barre((-7.0, y, -1.0), (x, y, z), 0.055, 'acier', 10)
    barre((x + 0.05, y, z), (x - 0.28, y, z), 0.1, 'bronze', 12, r2=0.05)
    bloc(-9.9, -9.7, y - 0.03, y + 0.03, z, -0.35, 'carene', pas=(0, 0), densite=0.4)
    for k in range(4):
        a = math.radians(90 * k + 20)
        d, n = np.array([0, math.cos(a), math.sin(a)]), np.array([0, -math.sin(a), math.cos(a)])
        o, e = np.array([x - 0.1, y, z]), np.array([0.09, 0, 0])
        c = [o + d * 0.08 - n * 0.06 + e * 0.6, o + d * 0.08 + n * 0.06 - e * 0.6, o + d * 0.4 + n * 0.17 - e,
             o + d * 0.4 - n * 0.17 + e]
        for s in (-1, 1):
            quad(*[p + (0.008 * s, 0, 0) for p in c], (s, 0, 0), 'bronze', (0, 0), 0.6, plan='pale')
    bloc(-11.75, -11.2, y - 0.045, y + 0.045, -1.25, -0.18, 'carene', pas=(0, 0), densite=0.5)
    barre((-11.4, y, -0.3), (-11.4, y, -0.05), 0.05, 'acier', 8)


def rampe_avant():
    o = np.array([x_etrave(0.22), 0, 0.22])
    h = np.array([x_etrave(2.72), 0, 2.72])
    l = np.linalg.norm(h - o)
    e = (h - o) / l
    n = np.array([e[2], 0, -e[0]])
    rampe(o + n * 0.09, e, [(0.0, -ETRAVE, ETRAVE), (l - 0.1, -ETRAVE, ETRAVE), (l, -ETRAVE + 0.1, ETRAVE - 0.1)],
          0.18, 'rampe')
    for y in (-1.95, -0.95, 0.95, 1.95):                    # raidisseurs extérieurs
        p = o + n * 0.2 + np.array([0, y, 0])
        barre(p + e * 0.2, p + e * (l - 0.3), 0.06, 'rampe-nervure', 4, pas=(1, 1))
    for y in (-1.5, 1.5):                                   # charnières
        p = o + np.array([0.05, y, -0.02])
        barre(p - (0, 0.22, 0), p + (0, 0.22, 0), 0.09, 'noire', 12)


# ---------------------------------------------------------------------------
# Cabine, mât, plage arrière.

CABINE = (-9.9, -7.3, -1.4, 1.4)


def cabine():
    x0, x1, y0, y1 = CABINE
    z = float(pont(x0)) - 0.05
    loft([(z, rectangle(x0, x1, y0, y1)), (3.85, rectangle(x0, x1, y0, y1))], 'cabine', plan='cabine', reel=True)
    loft([(3.83, rectangle(x0 - 0.1, x1 + 0.14, y0 - 0.1, y1 + 0.1)),
          (3.92, rectangle(x0 - 0.1, x1 + 0.14, y0 - 0.1, y1 + 0.1))],
         'clair', 'toit', dessous='gris')
    # Toit : projecteurs, coffre, antennes, corne.
    bloc(-9.6, -8.9, 0.5, 1.1, 3.92, 4.1, 'coffre', pas=(0, 0), densite=0.7)
    for y in (-1.05, 0.2):
        barre((-7.5, y, 3.92), (-7.5, y, 4.16), 0.04, 'pied', 8)
        barre((-7.62, y, 4.26), (-7.36, y, 4.26), 0.13, 'clair', 14)
    barre((-7.7, 0.75, 4.0), (-7.2, 0.75, 4.0), 0.05, 'clair', 10, r2=0.1)
    boule((-8.4, -0.9, 4.12), 0.16, n=12)
    barre((-8.4, -0.9, 3.92), (-8.4, -0.9, 4.02), 0.06, 'pied', 8)
    # Mât contre la cloison arrière : fût, vergue, radar, feux, haubans.
    x, y = -10.12, 0.1
    b = float(pont(x))
    barre((x, y, b), (x, y, 7.0), 0.1, 'mature', 14, r2=0.075, pas=(1, 2))
    barre((x, y, 7.0), (x, y, 8.35), 0.05, 'mature', 10, r2=0.03)
    barre((x, y - 0.95, 6.9), (x, y + 0.95, 6.9), 0.035, 'mature', 8)
    barre((x, y, 6.75), (x + 0.65, y, 6.95), 0.05, 'mature', 8)
    barre((x + 0.4, y, 7.0), (x + 0.4, y, 7.2), 0.32, 'dome', 18, pas=(1, 3), r2=0.29)
    barre((x - 0.12, y, 6.2), (x - 0.12, y, 6.42), 0.09, 'incendie', 12)
    for h in (7.5, 7.95, 8.3):
        barre((x, y, h), (x, y, h + 0.13), 0.075, 'noir', 12)
    for s in (-1, 1):
        barre((x, y + 0.9 * s, 6.9), (x, y + 0.9 * s, 7.6 + 0.3 * s), 0.013, 'noire', r2=0.007)
        barre((x, y + 0.75 * s, 6.9), (x + 0.5, 1.35 * s, 3.92), 0.009, 'noire')
        barre((x, y, 7.6), (-8.0, 1.2 * s, 3.92), 0.009, 'noire')
    pavillon((x - 0.1, y + 0.8, 5.0), (x - 0.35, y + 0.8, 6.8), l=1.15)
    for px, py, z, h in ((-9.7, 1.3, 3.92, 2.4), (-9.7, -1.3, 3.92, 2.9)):
        barre((px, py, z), (px, py, z + 0.3), 0.035, 'noire', 6)
        barre((px, py, z + 0.25), (px, py, z + h), 0.013, 'noire', r2=0.006)
    for s in (-1, 1):
        bouee((-9.7, s * (B - 0.12), float(pont(-9.7)) + 0.62))
    for s in (-1, 1):                                       # projecteurs de travail aux coins avant
        barre((-7.22, 1.3 * s, 3.55), (-7.05, 1.3 * s, 3.5), 0.09, 'clair', 12)


def plage():
    """Plage arrière et abri des treuils, entre la cabine et le puits."""
    z = float(pont(-10.8))
    # Touret d'aussière à volant, à bâbord.
    c = np.array([-10.8, 2.0, z + 0.62])
    for s in (-1, 1):
        barre(c + (0, 0.33 * s, 0), c + (0, 0.36 * s, 0), 0.5, 'gris', 20)
        barre(c + (0, 0.42 * s, 0), (c[0] - 0.35, c[1] + 0.42 * s, z), 0.035, 'gris', 6)
        barre(c + (0, 0.42 * s, 0), (c[0] + 0.35, c[1] + 0.42 * s, z), 0.035, 'gris', 6)
    barre(c - (0, 0.34, 0), c + (0, 0.34, 0), 0.36, 'cordage', 18)
    # Panneaux des machines, coffres, radeaux.
    for y in (-0.75, 0.75):
        bloc(-11.3, -10.45, y - 0.45, y + 0.45, z - 0.02, z + 0.16, 'coffre', pas=(0, 0), densite=0.8)
    bloc(-11.35, -10.7, -2.5, -1.75, z, z + 0.62, 'coffre', pas=(1, 1), densite=0.8)
    for y in (-2.45, 2.45):
        radeau(-8.3, y, float(pont(-8.3)) + 0.5, 0.3, 1.25)
        for x in (-8.7, -7.9):
            bloc(x - 0.04, x + 0.04, y - 0.3, y + 0.3, float(pont(x)), float(pont(x)) + 0.24, 'gris', pas=(0, 0),
                 densite=0.4)
    # Treuils de la rampe et groupe, devant la cabine.
    z = float(pont(-6.5))
    for y in (-1.5, 1.5):
        bloc(-6.75, -6.2, y - 0.38, y + 0.38, z, z + 0.28, 'gris', pas=(0, 0), densite=0.6)
        barre((-6.48, y - 0.34, z + 0.5), (-6.48, y + 0.34, z + 0.5), 0.17, 'cordage', 16)
        for s in (-1, 1):
            barre((-6.48, y + 0.34 * s, z + 0.5), (-6.48, y + 0.39 * s, z + 0.5), 0.29, 'gris', 18)
        barre((-6.4, y * 1.27, z + 0.55), (-5.9, y * 1.27, z + 0.62), 0.028, 'noire', 6)
    bloc(-6.85, -6.05, -0.6, 0.6, z, z + 0.95, 'coffre', pas=(1, 1), densite=0.8)
    barre((-6.45, 0.35, z + 0.95), (-6.45, 0.35, z + 1.5), 0.07, 'noire', 12)
    bloc(-7.0, -6.5, -2.75, -2.25, z, z + 0.85, 'noir', pas=(0, 0), densite=0.6)
    garde([(-5.72, -1.98, z), (-5.72, 1.98, z)], h=1.0, ecart=1.0, r=0.026)
    # Bouches d'incendie rouges et manches, de chaque bord de la cabine.
    for s in (-1, 1):
        y = 1.62 * s
        barre((-8.0, y, z), (-8.0, y, z + 0.75), 0.05, 'incendie', 10)
        barre((-8.0, y, z + 0.7), (-8.0, y + 0.16 * s, z + 0.7), 0.06, 'incendie', 10)
        barre((-7.75, 1.45 * s, z + 0.5), (-7.75, 1.52 * s, z + 0.5), 0.23, 'incendie', 16)
    # Échelle de puits et extincteurs.
    for y in (-0.22, 0.22):
        barre((CLOISON + 0.07, y, SOLE), (CLOISON + 0.07, y, z + 0.05), 0.022, 'barre', 4)
    for k in range(5):
        barre((CLOISON + 0.07, -0.22, SOLE + 0.25 + 0.27 * k), (CLOISON + 0.07, 0.22, SOLE + 0.25 + 0.27 * k), 0.016,
              'barre')


# ---------------------------------------------------------------------------
# Peinture.

COQUE = np.array((148, 160, 169)) / 255
CARENE = np.array((122, 46, 38)) / 255
SOL = np.array((86, 90, 93)) / 255
RAMPE = np.array((134, 98, 76)) / 255


def bosses(t, a, z, graine):
    """Vieux bordé : tôles enfoncées entre les membrures, cordons, retouches."""
    m = np.cos(a * 2 * math.pi / 0.56)
    k = 0.55 + 0.45 * bruit(np.stack([a * 0.5, z * 0.7, 0 * a], 1), graine)
    t.eclat(0.05 * m * k + 0.06 * bruit(np.stack([a * 1.7, z * 1.5, 0 * a], 1), graine + 1))
    t.trait((a / 2.8 - np.round(a / 2.8)) * 2.8, l=0.008, force=0.4)
    t.trait(z - 1.05, l=0.008, force=0.35)
    k = np.clip(0.5 - (0.62 - bruit(np.stack([a * 0.8, z * 1.3, 0 * a + 3], 1), graine + 2)) / 0.06, 0, 1) * 0.35
    t.c += (COQUE.astype(np.float32) * 1.1 - t.c) * k[:, None].astype(np.float32)


def bas_de_coque(t, a, z, noir=0.24, rouge=0.08):
    monte = 0.17 * np.clip((a + 3.0) / 9.0, 0, 1)            # le chaland lège se cabre : l'avant déjauge
    noir, rouge = noir + monte, rouge + monte
    k = np.clip(0.65 - (z - noir) * 1.6 + 0.8 * bruit(np.stack([a * 1.2, z * 2.0, 0 * a], 1), 709), 0, 1) * 0.35
    t.c += (VERT_MER.astype(np.float32) * 0.95 - t.c) * k[:, None].astype(np.float32)
    t.pose(z - noir, NOIR, 0.92)
    t.pose(z - rouge, CARENE)
    k = np.clip(0.4 - z * 0.6 + 0.8 * bruit(np.stack([a * 0.9, z * 2.4, 0 * a], 1), 707), 0, 1) * (z < noir) * 0.45
    t.c += (np.array((84, 86, 62), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)


def rouille_sous(t, a, z, x0, z0, l, h, graine, force=0.75):
    """Coulure de rouille sous un point ou une ouverture."""
    k = np.exp(-((a - x0) / l) ** 2) * np.clip(1 - (z0 - z) / h, 0, 1) * (z < z0)
    k = k * np.clip(0.7 + 0.9 * bruit(np.stack([a * 9.0, z * 0.7, 0 * a], 1), graine), 0, 1) * force
    t.c += (ROUILLE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)


def eclats_de_rouille(t, a, z, graine, force=1.0):
    """Écailles de peinture, petites et groupées, avec leur auréole."""
    p = np.stack([a, z, 0 * a], 1)
    k = (0.55 * bruit(p * 10.0, graine) + 0.45 * bruit(p * 26.0, graine + 1)
         + 0.55 * bruit(p * np.array((0.8, 0.6, 1)), graine + 2) - 0.79)
    m = np.clip(0.35 + k / 0.3, 0, 1) * 0.22 * force
    t.c += (ROUILLE.astype(np.float32) - t.c) * m[:, None].astype(np.float32)
    m = np.clip(k / 0.09, 0, 1) * 0.8 * force
    t.c += (ROUILLE.astype(np.float32) * 0.72 - t.c) * m[:, None].astype(np.float32)


def peindre_flanc(cote):
    def f(q, flou):
        x, z, p = q.T
        a = -x * cote
        fl = p < 0.5
        t = Toile(len(q), COQUE, flou)
        bosses(t, x, z, 701 + cote)
        vieillir(t, np.stack([x, z, 0 * x], 1), 711 + cote, 1.3)
        coulures(t, x, z, 713 + cote, 1.1, rouille=0.7)
        haut = pont(x)
        k = np.exp(-np.clip(haut - z, 0, 9) / 0.09) * np.clip(0.3 + bruit(np.stack([x * 1.3, z, 0 * x], 1), 715), 0,
                                                              1) * 0.6
        t.c += (METAL.astype(np.float32) * 0.62 - t.c) * k[:, None].astype(np.float32)       # arête du pont frottée
        eclats_de_rouille(t, x, z, 717 + cote)
        t.eclat(np.where(fl, 0.0, -0.36))                                                    # coin avant sombre
        for x0 in (0.5, -5.5):
            rouille_sous(t, x, z, x0, 0.75, 0.13, 0.75, 721)
            d = np.where(fl, boite(x, z, x0 - 0.2, x0 + 0.2, 0.74, 1.08, 0.03), 9.0)
            t.pose(d - 0.05, COQUE * 0.72)
            t.pose(d, NOIR * 0.7)
        for x0, z0 in ((-3.1, 0.62), (4.1, 0.7), (-9.6, 0.55), (-1.0, 1.5)):
            rouille_sous(t, x, z, x0, z0, 0.05, 0.6, 723)
            t.pose(np.where(fl, np.hypot(x - x0, z - z0) - 0.05, 9.0), NOIR)
        d = np.where(fl, np.hypot((x + 8.8) * 0.75, (z - 0.55) * 0.8), 9.0)                   # échappement
        k = 0.8 * np.exp(-(d / 0.42) ** 2) * np.clip(0.8 + 0.5 * bruit(np.stack([x * 3, z * 3, 0 * x], 1), 725), 0, 1)
        t.c += (NOIR.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
        t.pose(np.where(fl, np.hypot(x + 8.8, z - 0.42) - 0.1, 9.0), NOIR * 0.5)
        for x0 in (6.4, -2.2, -11.1):
            d = np.maximum(np.abs((z - 0.1) / 0.2 - np.round((z - 0.1) / 0.2)) * 0.2 - 0.045, np.abs(x - x0) - 0.05)
            t.pose(np.where(fl & (z < 1.1), d, 9.0), BLANC if x0 > 0 else NOIR, 0.85)
        bas_de_coque(t, x, z)
        ecrire(t, '30', 0.95, a, z, -6.05 if cote == BABORD else 4.55, 1.12, NOIR, ou=fl * 1.0, force=0.92, flou=0.01)
        return t.c
    return f


def peindre_tableau(q, flou):
    y, z, _ = q.T
    a = -y
    t = Toile(len(q), COQUE, flou)
    bosses(t, y, z, 731)
    vieillir(t, np.stack([y, z, 0 * y], 1), 733, 1.3)
    coulures(t, y, z, 735, 1.2, rouille=0.6)
    eclats_de_rouille(t, y, z, 737)
    d = boite(a, z, -1.75, -1.35, 1.12, 1.6, 0.04)                                           # chaumard
    rouille_sous(t, a, z, -1.55, 1.12, 0.14, 0.8, 739)
    t.pose(d - 0.04, COQUE * 0.7)
    t.pose(d, NOIR * 0.8)
    bas_de_coque(t, y - 9.0, z)
    ecrire(t, '30', 0.85, a, z, -0.1, 0.5, NOIR, force=0.92, flou=0.01)
    return t.c


def peindre_carene(q, flou):
    t = Toile(len(q), CARENE * 0.92, flou)
    t.eclat(0.12 * bruit(q * 0.5, 741) + 0.06 * bruit(q * 6.0, 742))
    k = np.clip(bruit(q * np.array((0.3, 3.0, 1)), 743) - 0.2, 0, 1) * 0.5
    t.c += (np.array((120, 104, 88), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_pied(q, flou):
    x, y, z = q.T
    t = Toile(len(q), COQUE * 0.62, flou)
    vieillir(t, q, 745)
    bas_de_coque(t, 0 * y + 9.0, z)
    return t.c


def peindre_pont(q, flou):
    x, y, z = q.T
    t = Toile(len(q), SOL, flou)
    t.eclat(0.09 * bruit(q * 0.8, 751) + 0.09 * bruit(q * 14.0, 752))
    t.trait((x / 1.68 - np.round(x / 1.68)) * 1.68, l=0.01, force=0.35)
    k = np.clip(bruit(q * 1.1, 753) - 0.35, 0, 1) * 0.8
    t.c += (ROUILLE.astype(np.float32) * 0.8 - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_sole(q, flou):
    x, y, z = q.T
    t = Toile(len(q), SOL * 0.9, flou)
    t.eclat(0.12 * bruit(q * 0.6, 761) + 0.09 * bruit(q * 13.0, 762))
    for y0 in np.arange(-1.8, 1.9, 0.6):                                                     # lattes de bois usées
        t.trait(y - y0, JOINT * 0.6, l=0.014, force=0.6)
    t.trait((x / 1.4 - np.round(x / 1.4)) * 1.4, l=0.012, force=0.45)
    i, j = (x / 1.4 - np.round(x / 1.4)) * 1.4, (y / 1.2 - np.round(y / 1.2)) * 1.2
    c = np.where(np.abs(y) < 1.9, np.hypot(i, j), 9.0)
    t.pose(c - 0.09, METAL * 0.5)
    t.pose(c - 0.045, NOIR)
    for y0 in (-0.95, 0.95):
        k = np.exp(-((y - y0) / 0.34) ** 2) * np.clip(0.55 + bruit(q * np.array((0.35, 2.0, 1)), 763), 0, 1)
        t.c += (np.array((116, 104, 90), np.float32) / 255 - t.c) * (0.55 * k)[:, None].astype(np.float32)
    k = np.clip(bruit(q * 0.8, 764) - 0.1, 0, 1) * 0.6
    t.c += (ROUILLE.astype(np.float32) * 0.9 - t.c) * k[:, None].astype(np.float32)
    k = np.clip((x - 4.5) / 4.0, 0, 1) * np.clip(0.4 + bruit(q * 1.4, 765), 0, 1) * 0.6       # sable près de la rampe
    t.c += (np.array((158, 142, 112), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_puits(q, flou):
    x, y, z = q.T
    a = np.where(np.abs(x - CLOISON) < 1e-3, y, x)                                           # cloison arrière, ou murs
    t = Toile(len(q), COQUE * 0.93, flou)
    vieillir(t, np.stack([a, z, 0 * a], 1), 771)
    m = np.abs((a / 0.84) % 1 - 0.5) * 0.84                                                  # membrures apparentes
    t.eclat(np.where(m < 0.05, 0.10, 0) - 0.12 * np.exp(-np.clip(m - 0.05, 0, 9) / 0.05))
    t.pose(z - SOLE - 0.14, SOL * 0.9, 0.8)
    coulures(t, a, z, 773, 1.3, rouille=1.6)
    eclats_de_rouille(t, a, z, 775)
    return t.c


def peindre_hiloire(q, flou):
    a, v, _ = q.T
    t = Toile(len(q), COQUE * 1.03, flou)
    vieillir(t, np.stack([a, v, 0 * a], 1), 781)
    t.trait((a / 1.65 - np.round(a / 1.65)) * 1.65, l=0.01, force=0.4)
    for c in np.arange(-3.8, 8.6, 1.65):
        t.pose(np.minimum(np.hypot(a - c, v - 0.24), np.hypot(a - c, v - 0.73)) - 0.05, NOIR)
    eclats_de_rouille(t, a, v, 783)
    return t.c


def peindre_rampe(q, flou):
    y, w, s = q.T
    p = np.stack([y, w, 0 * y], 1)
    t, r = Toile(len(q), COQUE * 0.6, flou), Toile(len(q), RAMPE, flou)
    vieillir(t, p, 791, 1.6)
    t.trait((w / 1.1 - np.round(w / 1.1)) * 1.1, l=0.012, force=0.5)
    k = np.clip(1.3 - w * 0.7, 0, 1) * np.clip(0.3 + bruit(p * np.array((5.0, 0.8, 1)), 793), 0, 1) * 0.6
    t.c += (np.array((132, 122, 112), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    eclats_de_rouille(t, y, w, 795)
    # Face de roulement : tôle rouillée par les passages, restes de peinture, barrettes.
    r.eclat(0.16 * bruit(p * 0.9, 797) + 0.08 * bruit(p * 7.0, 798))
    k = np.clip(0.5 + (bruit(p * np.array((0.9, 0.6, 1)), 799) - 0.05) * 3.0, 0,
                1) * np.clip(np.abs(np.abs(y) - 0.95) * 2.2, 0, 1)
    r.c += (COQUE.astype(np.float32) * 0.8 - r.c) * (0.8 * k)[:, None].astype(np.float32)
    r.trait((w / 0.32 - np.round(w / 0.32)) * 0.32, METAL * 0.62, l=0.022, force=0.7, ou=(np.abs(y) < 2.0) * 1.0)
    r.trait(y, JOINT * 0.6, l=0.03, force=0.7)
    for y0 in (-2.05, 2.05):
        r.trait(y - y0, JAUNE * 0.85, l=0.05, force=0.7)
    t.c[s < 0] = r.c[s < 0]
    return t.c


def decor_cabine(t, a, z, pan):
    t.eclat(0.05 * bruit(np.stack([a * 1.5, z * 1.5, 0 * a + pan], 1), 801))
    b = float(pont(CABINE[0]))
    for p, x0 in ((3, 0.28), (0, 0.5), (2, 1.3)):                                            # portes ovales, à volant
        d = np.where(pan == p, boite(a, z, x0, x0 + 0.86, b + 0.12, b + 1.98, 0.42), 9.0)
        t.pose(d, COQUE * 0.93)
        t.trait(d, JOINT * 0.75, l=0.035, force=0.85)
        t.trait(d + 0.1, COQUE * 1.12, l=0.018, force=0.6)
        c = np.where(pan == p, np.hypot(a - x0 - 0.43, z - b - 1.52), 9.0)
        t.pose(c - 0.17, JOINT)
        t.pose(c - 0.13, VITRE)
        c = np.where(pan == p, np.hypot(a - x0 - 0.43, z - b - 0.98), 9.0)
        t.trait(c - 0.14, NOIR, l=0.018, force=0.9)
        u, v = (a - x0 - 0.43 + z - b - 0.98) * 0.707, (a - x0 - 0.43 - z + b + 0.98) * 0.707
        t.pose(np.maximum(c - 0.14, np.minimum(np.abs(u), np.abs(v)) - 0.016), NOIR)
    eclats_de_rouille(t, a + pan * 7, z, 803, 0.8)


V = [('vitre', p, a, b, 3.1, 3.55) for p, a, b in ((3, 1.55, 1.98), (3, 2.16, 2.59), (0, 1.62, 2.0), (0, 2.12, 2.5),
                                                   (2, 0.1, 0.48),
                                                   (2, 0.6, 0.98), (1, 0.18, 0.72), (1, 0.86, 1.36), (1, 1.46,
                                                       1.96), (1, 2.1, 2.62))]

PEINTRES = pieces_communes(805) | {
    'flanc-b': peindre_flanc(BABORD), 'flanc-t': peindre_flanc(TRIBORD), 'tableau': peindre_tableau,
    'carene': peindre_carene, 'pied-etrave': peindre_pied, 'pont': peindre_pont, 'sole': peindre_sole,
    'puits': peindre_puits, 'hiloire': peindre_hiloire,
    'rampe': peindre_rampe, 'rampe-nervure': gris(COQUE * 0.55, 811, 1.8), 'toit': gris(COQUE * 1.08, 813, 1.5),
    'cabine': murs(815, V, base=COQUE * 1.03, toles_=9.0, rouille=0.9, decor=decor_cabine),
    'coffre': gris(COQUE * 0.88, 817, 1.6), 'cordage': gris(np.array((150, 134, 100)) / 255, 819, 2.0),
    'mature': gris(COQUE * 1.1, 821), 'chaine': gris(np.array((70, 52, 42)) / 255, 823, 2.0),
    'acier': gris(METAL * 0.7, 825, 1.5), 'bronze': gris(np.array((150, 116, 62)) / 255, 827, 2.0),
}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coque(); cabine(); plage()
    modele('ctm', NAVIRE, (1.0, 0.0, 0.0), PEINTRES, SORTIE, ombre=2.0)


main()

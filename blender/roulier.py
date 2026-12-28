# Roulier porte-conteneurs affrété (E-01) -> modeles/vehicules/roulier.p24v.
#
# Modélisé par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers. Gabarit des
# MN Calao et MN Tangara, affrétés par le ministère des Armées : 160 m de long, 27 m de
# large, 8,42 m de tirant d'eau (cotes publiques) ; le reste (château, rampe, grue,
# cheminée, ponts) est relevé sur des photographies (approché, à vérifier). Ni nom, ni
# marque, ni logo : tous les rouliers de la force d'invasion partagent ce modèle. Les
# abris de passagers du pont avant sont une hypothèse du catalogue.
#
# Construction et peinture : nappes.py et navires.py. Repère : mètres, +X avant, +Y gauche
# (bâbord), +Z haut, origine à la flottaison, au milieu de la coque.
#
# blender -b --factory-startup -P blender/roulier.py -- <racine> <sortie>
# (<racine> n'est pas lue.)
import bpy, sys, os, math
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from navires import *

_RACINE, SORTIE = sys.argv[sys.argv.index('--') + 1:][:2]

POUPE, PROUE = -80.0, 80.0
TIRANT = 8.4
B = 13.5                    # demi-largeur
LIGNE = 9.3                 # haut de la coque bleue
LISSE = 11.9                # pavois de l'avant
MURAILLE = 17.2             # muraille de l'arrière
PA, PR = 10.7, 16.1         # pont avant, pont arrière
TEUGUE = 15.2               # haut de la coquille de l'étrave
COUPEE = -73.0              # angle arrière bâbord, plus bas, sous le canot
BAS_COUPEE = 13.0
NIVEAUX = [PR, 19.3, 22.6, 26.4]            # étages du château
ARRIERES = [-43.0, -37.0, -31.0]            # leur mur arrière
ECHELLE = (-9.8, 5.4, 9.6, 11.5)            # niche de l'échelle de coupée
FENTES = [(-70.4, -69.1), (-65.9, -64.6)] + [(-59.5 + 1.82 * i, -58.25 + 1.82 * i) for i in range(9)]
ARCHES = [(-78.7, -77.4), (-76.9, -75.8), (-75.3, -73.4)]
CREUX = (-60.2, -42.6, 10.1, 14.4)
RAMPE = (-10.3, 7.7, 0.9, 17.0)
GRUE = (38.5, -10.6)
JOUE = -14.6                # fin de la muraille, début de la joue du mur avant

BLEU = np.array((38, 60, 98)) / 255
SABLE = np.array((164, 148, 118)) / 255


def avant(z):
    """Mur avant du château, incliné."""
    return -12.4 - 0.395 * (np.asarray(z, float) - PA)


# ---------------------------------------------------------------------------
# Coque.


def etrave(z):
    return pchip([-TIRANT, -3.0, 0.0, 3.0, 6.0, LIGNE, LISSE, TEUGUE],
                 [67.5, 69.6, 70.5, 71.7, 74.2, 78.2, PROUE, PROUE],
                 np.clip(z, -TIRANT, TEUGUE))


def livet(x):
    """Demi-largeur au pavois."""
    return pchip([POUPE, 48, 58, 65, 70, 73.5, 76.2, 78.2, 79.4, PROUE],
                 [B, B, 13.2, 12.0, 10.2, 8.2, 5.9, 3.6, 1.6, 0.0], x)


def flottaison(x):
    """Demi-largeur à la flottaison ; l'étrave y est à 70,5."""
    return pchip([POUPE, -72, -58, 22, 32, 42, 51, 59, 66, 70.5], [12.6, 13.1, B, B, 12.9, 11.0, 8.1, 4.9, 1.8, 0.0], x)


def coque_en(x, z):
    """Point du flanc bâbord à l'abscisse x du pavois (paramètre) et à la hauteur z."""
    t = np.clip((np.asarray(x, float) - 20) / (PROUE - 20), 0, 1)
    w = np.clip(z / LISSE, 0, 1)
    X = np.where(t > 0, 20 + t * (etrave(z) - 20), x)
    yw, yk = flottaison(np.where(t > 0, 20 + t * 50.5, x)), livet(x)
    return np.stack([X, yw + (yk - yw) * w ** (1 + 0.9 * np.clip(t * 1.5, 0, 1)), 0 * t + z], -1)


ETRAVE = [20, 28, 35, 41, 47, 52, 57, 61.5, 65.5, 69, 72, 74.4, 76.4, 77.9, 79, 79.7, PROUE]


def bande(X, Z, plan, cotes=(BABORD, TRIBORD), trous=(), pas=(2, 2)):
    """Bande du flanc : abscisses `X`, hauteurs `Z` (ou une fonction de x qui les rend)."""
    lignes = [Z(x) if callable(Z) else Z for x in X]
    P = np.array([[coque_en(np.array(float(x)), z) for z in l] for x, l in zip(X, lignes)])
    k = len(P[0]) // 2
    u = np.repeat(cumul(np.linalg.norm(np.diff(P[:, k], axis=0), axis=1))[:, None], P.shape[1], 1)
    v = np.concatenate([np.zeros((len(X), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1)
    T = [[any(a < (x + y) / 2 < b and c < (l[j] + l[j + 1]) / 2 < d for a, b, c, d in trous) for j in range(len(l) - 1)]
         for x, y, l in zip(X, X[1:], lignes)]
    cen = np.stack([P[:, 0, 0] - 12, 0 * u[:, 0], 0 * u[:, 0] + 12], 1)
    for c in cotes:
        nappe(P * (1, c, 1), np.stack([u, v], 2), plan, 'coque', cen, pas, trous=T)
    return P


def coque():
    Z = [0.0, 1.5, 3.5, 5.5, 7.5, LIGNE]
    bande([POUPE, -72, -58, -40, -20, 0, 20], Z, 'coque-ar', pas=(1, 5))
    bande(ETRAVE, Z, 'coque-av', pas=(2, 2))
    # Pavois de l'avant, niche de l'échelle de coupée.
    a, b, c, d = ECHELLE
    bande([JOUE, a, b, 20] + ETRAVE[1:], [LIGNE, c, d, LISSE], 'pavois', trous=[ECHELLE], pas=(1, 3))
    # Muraille de l'arrière, ajourée ; l'angle bâbord est plus bas.
    trous = [(*k, CREUX[2] + 0.3, CREUX[3] - 0.3) for k in FENTES] + [(*k, 10.0, 11.7) for k in ARCHES]
    X = sorted({POUPE, COUPEE} | {v for k in FENTES + ARCHES for v in k})
    zs = [LIGNE, 10.0, CREUX[2] + 0.3, 11.7, BAS_COUPEE]
    n = [x for x in X if x <= COUPEE]
    bande(n, zs, 'muraille-ar', trous=trous, pas=(9, 4))
    bande([POUPE, COUPEE], [BAS_COUPEE, MURAILLE], 'muraille-tb', cotes=(TRIBORD,))
    zs = [LIGNE, 10.0, CREUX[2] + 0.3, 11.7, CREUX[3] - 0.3]
    bande([x for x in X if COUPEE <= x < ARRIERES[0]] + [ARRIERES[0]], zs + [MURAILLE], 'muraille', trous=trous,
          pas=(30, 5))
    bande([ARRIERES[0], JOUE], [LIGNE, PR], 'muraille-av')
    n = len(NAPPES)
    renfoncement(*CREUX, 4.0, B - 0.01, 'garage', 'pont')
    renfoncement(-71.0, -64.0, 10.1, 14.4, 4.0, B - 0.01, 'garage', 'pont')
    renfoncement(-79.2, -73.1, 9.8, 12.6, 3.5, B - 0.01, 'garage', 'pont')
    renfoncement(a, b, c, d, 1.3, B - 0.01, 'blanc', 'plancher')
    bloc(a - 0.15, b + 0.15, B - 1.45, B - 0.21, PA, d + 0.12, 'blanc', densite=0.6)      # capot de la niche, côté pont
    escalier((a + 1.2, B - 0.65, c + 0.95), (b - 1.0, B - 0.65, c + 1.0001), 0.8, 'gris')       # échelle repliée
    for x in (a + 2.5, b - 2.5):
        bloc(x - 0.2, x + 0.2, B - 1.2, B - 0.1, c, c + 0.8, 'gris', pas=(0, 0), densite=0.5)
    # Défense de bordé.
    for x0, x1 in ((-54, -20), (-16, 2), (5, 32)):
        liston([coque_en(np.array(float(x)), 1.9) for x in np.linspace(x0, x1, 5)], 0.22, 0.12, 'liston')
    # Ancre à poste.
    p, q = coque_en(np.array(74.6), 5.2) + (0.05, 0.25, 0), coque_en(np.array(74.9), 6.7) + (0.05, 0.12, 0)
    barre(p, q, 0.15, 'ancre', 8)
    d = coque_en(np.array(76.0), 5.2) - coque_en(np.array(73.2), 5.2); d /= np.linalg.norm(d)
    barre(p - d, p + d, 0.19, 'ancre', 8)
    for s in (-1, 1):
        barre(p + d * s * 0.92, p + d * s * 0.68 + (0, 0.12, 1.1), 0.16, 'ancre', 6, r2=0.05)
    symetriser(n)
    # Porte-rampe latérale, à tribord.
    a, b, c, d = -62.0, -55.2, 0.95, 9.0
    bloc(a, b, -B - 0.14, -B + 0.05, c, d, 'porte-bord', dessous='porte-bord')
    for x in np.linspace(a + 0.15, b - 0.15, 6):
        bloc(x - 0.13, x + 0.13, -B - 0.4, -B - 0.14, c, d, 'nervure', pas=(0, 0), densite=0.6)
    for z in (1.1, 2.7, 4.3, 5.9, 7.5, 8.8):
        bloc(a, b, -B - 0.36, -B - 0.14, z - 0.12, z + 0.12, 'nervure', dessous='nervure', pas=(0, 0), densite=0.6)
    carene()


def carene():
    M = np.array([POUPE, -68, -48, 0, 20, 35, 48, 58, 66, 72, 76.5, PROUE])
    t = np.clip((M - 20) / (PROUE - 20), 0, 1)
    P = []
    for z, k in ((0, 1), (-3.5, 0.97), (-6.8, 0.88), (-TIRANT, 0.66)):
        p = coque_en(M, 0)
        zz = np.where(M < -48, z * np.interp(M, [POUPE, -48], [0.1, 1.0]), z)       # voûte arrière
        P.append(np.stack([np.where(t > 0, 20 + t * (etrave(z) - 20), M), p[:, 1] * k, zz], 1))
    P = np.array(P).transpose(1, 0, 2)
    nappe(P, [[(m, w) for w in (0, 3.5, 7.2, 11.0)] for m in M], 'carene', 'carene',
          np.stack([M, 0 * M, 0 * M - 0.5], 1), (2, 1), miroir=True, densite=0.2)
    f = P[:, 3]
    nappe(np.stack([f, f * (1, -1, 1)], 1), np.stack([f[:, :2], f[:, :2] * (1, -1)], 1), 'fond', 'carene', (0, 0, -1),
          (2, 1), densite=0.1)
    A = [anneau(x, 0, r, r, z - r * 1.2, z + r * 1.2, 2.0, 12) for x, r, z in
         ((78.6, 0.0, -2.0), (77.9, 1.0, -2.1), (75.5, 1.7, -2.5), (71.0, 2.0, -3.2), (61.0, 1.8, -4.4))]
    peau(A, 'bulbe', 'carene', (1, 2), densite=0.3)
    bloc(-78.5, -74.0, -0.3, 0.3, -7.6, -0.6, 'carene', dessous='carene', densite=0.2, pas=(0, 0))
    barre((-73.0, 0, -5.0), (-46.0, 0, -5.4), 0.6, 'carene', 12)


def poupe():
    """Tableau, rampe axiale relevée et son volet replié, bras de levage."""
    y0, y1, z0, z1 = RAMPE
    y = float(coque_en(np.array(POUPE), 0.0)[1])
    for a, b, h in ((-B, y0, MURAILLE), (y1, B, BAS_COUPEE)):
        Z = np.array([-1.0, 0.0, 4.0, LIGNE, LISSE, h])
        w = B + (y - B) * np.clip(1 - Z / LISSE, 0, 1)      # demi-largeur du tableau
        P = [[(POUPE, np.clip(k, -v, v), z) for v, z in zip(w, Z)] for k in (a, b)]
        nappe(P, np.array(P)[..., 1:], 'tableau-tb' if a < 0 else 'tableau-bb', 'tableau', (-1, 0, 0), (1, 1))
    quad((POUPE, y0, -1), (POUPE, y1, -1), (POUPE, y1, z0 + 0.3), (POUPE, y0, z0 + 0.3), (-1, 0, 0), 'tableau')
    # Panneau de la rampe : il ferme tout le garage.
    f = POUPE - 0.45
    bloc(f, POUPE + 0.4, y0, y1, z0, 14.6, 'rampe', 'porte-bord', dessous='porte-bord')
    for v in np.linspace(y0 + 0.2, y1 - 0.2, 9):
        bloc(f - 0.38, f, v - 0.15, v + 0.15, z0, 14.6, 'nervure', pas=(0, 0), densite=0.5)
    for z in (1.1, 3.3, 5.5, 7.7, 9.9, 12.1, 14.4):
        bloc(f - 0.3, f, y0, y1, z - 0.14, z + 0.14, 'nervure', dessous='nervure', pas=(0, 0), densite=0.5)
    # Volet d'extrémité, replié et penché vers l'arrière.
    e = np.array([-0.32, 0, 0.947]); e /= np.linalg.norm(e)
    o = np.array([POUPE - 0.3, 0, 14.75])
    rampe(o, e, [(0.0, y0, y1), (4.6, y0, y1)], 0.35, 'volet')
    n = np.array([-e[2], 0, e[0]])
    for v in np.linspace(y0 + 0.3, y1 - 0.3, 19):
        p = o + (0, v, 0) + n * 0.3
        barre(p + e * 0.1, p + e * 4.5, 0.14, 'nervure', 4)
    for w in (0.15, 2.3, 4.45):
        p = o + n * 0.34 + e * w
        barre(p + (0, y0, 0), p + (0, y1, 0), 0.12, 'nervure', 4)
    for v in (y0 - 0.45, y1 + 0.45):                            # bras de levage repliés
        for a, b, r in ((2.0, 8.6, 0.24), (8.4, 15.6, 0.3)):
            barre((POUPE - 0.35, v, a), (POUPE - 0.35, v, b), r, 'bras', 10)
        for z in (1.8, 8.5, 15.7):
            barre((POUPE - 0.35, v - 0.35, z), (POUPE - 0.35, v + 0.35, z), 0.36, 'bras', 12)
    # Joues au-dessus de l'angle bâbord.
    quad((COUPEE, y1, BAS_COUPEE), (COUPEE, B, BAS_COUPEE), (COUPEE, B, MURAILLE), (COUPEE, y1, MURAILLE), (-1, 0, 0),
         'mur')
    quad((POUPE, y1, BAS_COUPEE), (COUPEE, y1, BAS_COUPEE), (COUPEE, y1, MURAILLE), (POUPE, y1, MURAILLE), (0, 1, 0),
         'mur')
    quad((POUPE, y1, BAS_COUPEE), (COUPEE, y1, BAS_COUPEE), (COUPEE, B, BAS_COUPEE), (POUPE, B, BAS_COUPEE), (0, 0, 1),
         'pont')
    garde([(COUPEE, B - 0.08, BAS_COUPEE), (POUPE + 0.1, B - 0.08, BAS_COUPEE), (POUPE + 0.1, y1 + 0.9, BAS_COUPEE)])
    a, b = np.array([POUPE + 0.3, -B + 0.5, MURAILLE]), np.array([POUPE - 1.3, -B + 0.5, MURAILLE + 3.6])
    barre(a, b, 0.05, 'blanc', 6)
    pavillon(a, b, 2.2)


def canot_de_chute():
    """Canot à mise à l'eau par chute, l'avant vers l'arrière du navire, sur sa rampe."""
    a = math.radians(33)
    c = np.array([-75.3, 10.7, 18.6])
    canot(c, 9.4, 3.0, 3.0, 'chute', 33, -1, pas=(2, 2))
    d, h = np.array([-math.cos(a), 0, -math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
    for s in (-1, 1):
        g = np.array([0, s * 1.0, 0])
        barre(c - h * 1.75 + g - d * 5.2, c - h * 1.75 + g + d * 5.0, 0.2, 'blanc', 4)          # glissière
        g = np.array([0, s * 2.1, 0])
        barre(c + g - d * 5.4 + h * 0.4, c + g + d * 5.6 + h * 1.2, 0.17, 'blanc', 4)           # portique
        for k in (-4.6, 0.0, 4.4):
            p = c + g + d * k + h * (0.75 - 0.08 * k)
            q = np.array([p[0] - 0.2, p[1], BAS_COUPEE if p[0] < COUPEE else MURAILLE - 0.2])
            barre(p, q, 0.15, 'blanc', 4)
    for k, w in ((-5.3, 0.4), (5.5, 1.2)):
        p = c + d * k + h * w
        barre(p + (0, -2.1, 0), p + (0, 2.1, 0), 0.15, 'blanc', 4)
    escalier((-73.6, 8.4, BAS_COUPEE), (-72.6, 8.4, MURAILLE), 0.8)


# ---------------------------------------------------------------------------
# Ponts, étrave.


def bords(X, z, marge=0.2):
    """Bord d'un pont, en dedans du bordé tel qu'il est maillé : droit entre LIGNE et LISSE, vu de loin."""
    X = np.asarray(X, float)
    bas, haut = coque_en(X, LIGNE), coque_en(X, LISSE)
    p = np.minimum(coque_en(X, z), bas + (haut - bas) * (z - LIGNE) / (LISSE - LIGNE))[:, :2] - (0, marge)
    return np.maximum(p, [-99, 0.0])


def ponts():
    # Pont avant et face interne du pavois.
    X = np.array([-14, 20, 35, 47, 57, 65.5, 69, 72, 74.4, 76.4, 77.9, 79, 79.7])     # abscisses du bordé
    pied, haut = bords(X, PA, 0.22), bords(X, LISSE, 0.22)
    dalle_pont(pied, PA, 'pont-avant', 'pont-avant', 0.75, (2, 1))
    u = cumul(np.hypot(*np.diff(pied, axis=0).T))
    L = coque_en(X, LISSE)
    nappe([[(*p, PA), (*h, LISSE)] for p, h in zip(pied, haut)], [[(a, 0), (a, 1.2)] for a in u], 'pavois-dedans',
          'dedans', (0, -1, 0), (1, 1), miroir=True, densite=0.6)
    nappe([[(*h, LISSE), l] for h, l in zip(haut, L)], [[(a, 0), (a, 0.22)] for a in u], 'pavois-dessus', 'blanc',
          (0, 0, 1), (1, 1), miroir=True, densite=0.6)
    coquille()
    # Pont arrière, bordé de sa muraille.
    dalle_pont([(-79.6, B - 0.2), (ARRIERES[0], B - 0.2)], PR, 'pont', 'pont-arriere', 0.75)
    for c, x0 in ((BABORD, COUPEE), (TRIBORD, POUPE)):
        k = c * (B - 0.2)
        quad((x0, k, PR), (ARRIERES[0], k, PR), (ARRIERES[0], k, MURAILLE), (x0, k, MURAILLE), (0, -c, 0), 'dedans',
             densite=0.5)
        quad((x0, k, MURAILLE), (ARRIERES[0], k, MURAILLE), (ARRIERES[0], c * B, MURAILLE), (x0, c * B, MURAILLE),
             (0, 0, 1), 'blanc', densite=0.4)
        garde([(x0, c * (B - 0.1), MURAILLE), (ARRIERES[0], c * (B - 0.1), MURAILLE)], h=0.8)
    portique()
    # Apparaux de mouillage.
    n = len(NAPPES)
    barre((68.6, 1.6, PA + 0.9), (68.6, 5.2, PA + 0.9), 0.55, 'apparaux', 16)
    for y in (1.6, 3.4, 5.2):
        barre((68.6, y - 0.08, PA + 0.9), (68.6, y + 0.08, PA + 0.9), 0.85, 'apparaux', 16)
    bloc(67.8, 69.4, 1.2, 1.55, PA, PA + 1.2, 'apparaux', pas=(0, 0), densite=0.6)
    bloc(66.4, 67.7, 2.0, 3.4, PA, PA + 1.0, 'apparaux', pas=(0, 0), densite=0.6)
    barre((69.4, 3.4, PA + 0.7), (74.2, 3.5, PA + 0.25), 0.12, 'ancre', 6)
    for x, y in ((63.5, 10.6), (71.5, 7.4), (75.6, 2.6), (47.0, 12.4), (10.0, 12.4)):
        bittes(x, y, PA, 0.7, 0.18, 0.6)
    for x, y in ((62.0, 8.2), (65.0, 8.8), (61.0, 4.6)):
        champignon(x, y, PA, 0.45, 1.2)
    symetriser(n)
    mat_avant()


def coquille():
    """Haute coquille de l'étrave, ouverte vers l'arrière ; plus courte à tribord, où est la grue."""
    for c, x0, x1 in ((BABORD, 50.0, 57.0), (TRIBORD, 66.0, 71.0)):
        X = sorted({x0, (x0 + x1) / 2, x1} | {x for x in ETRAVE if x > x1})
        s = lambda x: np.clip((x - x0) / (x1 - x0), 0, 1)
        h = lambda x: LISSE + (TEUGUE - LISSE) * float(s(x) ** 2 * (3 - 2 * s(x)))
        nom = 'coquille-bb' if c > 0 else 'coquille-tb'
        P = bande(X, lambda x: [LISSE, (LISSE + h(x)) / 2, h(x)], nom, cotes=(c,), pas=(1, 2))
        q = P.copy()
        q[..., 1] = np.maximum(q[..., 1] - 0.25, 0.0)
        q[..., 0] -= np.clip((P[..., 0] - 74) / 6, 0, 1) * 0.3
        u = np.repeat(cumul(np.linalg.norm(np.diff(P[:, 1], axis=0), axis=1))[:, None], 3, 1)
        nappe(q * (1, c, 1), np.stack([u, P[..., 2] - LISSE], 2), nom + '-dedans', 'membrures', (-0.4, -c, 0), (1, 2))
        nappe(np.stack([q[:, 2], P[:, 2]], 1) * (1, c, 1), [[(a, 0), (a, 0.25)] for a in u[:, 0]], nom + '-chant',
              'blanc', (0, 0, 1), (1, 1), densite=0.6)
        for x in X[1:-3]:           # goussets
            p, r = coque_en(np.array(float(x)), LISSE) * (1, c, 1), coque_en(np.array(float(x)), h(x)) * (1, c, 1)
            for d in (-1, 1):
                quad(p - (0, c * 0.2, 0), p - (0, c * 1.5, 0), r - (0, c * 0.5, 0.1), r - (0, c * 0.25, 0.1), (d, 0, 0),
                     'dedans', (0, 0), plan='gousset')


def mat_avant():
    bloc(70.8, 74.4, -1.8, 1.8, PA, 13.2, 'mur', 'toit', densite=0.8)
    garde([(70.9, -1.7, 13.2), (74.3, -1.7, 13.2), (74.3, 1.7, 13.2), (70.9, 1.7, 13.2)], ferme=True)
    loft([(13.2, octogone(72.6, 0, 0.85)), (20.0, octogone(72.8, 0, 0.55)), (24.2, octogone(72.9, 0, 0.45))], 'mat',
         'blanc', densite=0.8)
    for z, r in ((19.4, 1.4), (23.9, 1.9)):
        loft([(z - 0.5, octogone(72.8, 0, 0.6)), (z, octogone(72.8, 0, r)), (z + 0.12, octogone(72.8, 0, r))], 'blanc',
             'plancher', dessous='blanc', densite=0.6)
        garde([(a, b, z + 0.12) for a, b in octogone(72.8, 0, r - 0.08)], h=0.95, ferme=True)
    barre((72.8, 0, 24), (72.8, 0, 26.6), 0.12, 'blanc', 8)
    barre((72.8, 0, 26.6), (72.8, 0, 26.95), 0.16, 'noire', 10)
    for y in (-1.4, 1.4):
        barre((72.8, y, 23.9), (72.8, y, 25.6), 0.05, 'blanc', 6)
        barre((73.6, y * 0.6, 20.3), (74.0, y * 0.6, 20.2), 0.26, 'clair', 12)


def portique():
    """Portique du volet de rampe, en travers de l'arrière, avec sa passerelle."""
    y0, y1 = -10.6, 6.6
    for y in (y0, y1):
        for x in (-78.6, -75.4):
            loft([(PR, rectangle(x - 0.5, x + 0.5, y - 0.45, y + 0.45)),
                  (19.4, rectangle(x - 0.35, x + 0.35, y - 0.45, y + 0.45)),
                  (20.4, rectangle(x - 0.6, x + 0.6, y - 1.0, y + 1.0))], 'blanc', densite=0.7, pas=(1, 1))
    bloc(-79.2, -74.8, y0 - 0.5, y1 + 0.5, 20.3, 21.0, 'blanc', 'plancher', dessous='blanc', densite=0.7)
    garde([(-79.1, y0 - 0.4, 21), (-74.9, y0 - 0.4, 21), (-74.9, y1 + 0.4, 21), (-79.1, y1 + 0.4, 21)], ferme=True)
    for y in (-7.0, -2.0, 3.0):
        barre((-77.6, y - 0.9, 21.6), (-77.6, y + 0.9, 21.6), 0.45, 'apparaux', 14)


# ---------------------------------------------------------------------------
# Château, passerelle, cheminée, grues.


def chateau():
    # Mur avant sous les étages, et joues qui descendent en courbe vers le pavois.
    A = [(float(avant(z)), z) for z in (PA, PR)]
    nappe([[(x, y, z) for x, z in A] for y in (-B + 0.02, B - 0.02)], [[(y, z) for _, z in A] for y in (-B, B)],
          'front-bas',
          'front', (1, 0, 0), q=np.array([[(y + B, z, 1000.0 + 2 * B) for _, z in A] for y in (-B, B)]))
    J = [(float(avant(PR)), PR), (-13.9, 14.9), (-12.9, 13.8), (-11.2, 12.85), (-8.7, 12.15), (-6.0, LISSE)]
    for c in (BABORD, TRIBORD):
        for y, s in ((c * B, c), (c * (B - 0.24), -c)):
            P = [[(JOUE, y, LISSE + (PR - LISSE) * t), (x, y, z)] for (x, z), t in zip(J, (1, 0.7, 0.42, 0.2, 0.05, 0))]
            nappe(P, np.array(P)[..., ::2], 'joue' if s == c else 'joue-dedans', 'mur' if s == c else 'dedans',
                  (0, s, 0), (1, 1))
        P = [[(x, c * B, z), (x, c * (B - 0.24), z)] for x, z in J]
        nappe(P, [[(k, 0), (k, 0.24)] for k in cumul([math.dist(a, b) for a, b in zip(J, J[1:])])], 'joue-chant',
              'blanc',
              (0.5, 0, 1), (1, 1))
    # Trois étages en retrait vers l'arrière, avec leurs contreforts.
    noms = ('etage-1', 'etage-2', 'etage-3')
    for k, nom in enumerate(noms):
        a, b = NIVEAUX[k], NIVEAUX[k + 1]
        c = lambda z: rectangle(ARRIERES[k], float(avant(z)), -B, B)
        loft([(a, c(a)), (b, c(b))], nom, 'pont' if k < 2 else 'toit', plan=nom, reel=True,
             faces=0.7 if k < 2 else 0.4)
        if k < 2:
            x, x1, h = ARRIERES[k], ARRIERES[k + 1], NIVEAUX[k + 2]
            for s in (BABORD, TRIBORD):
                for y, d in ((s * B, s), (s * (B - 0.2), -s)):
                    P = [[(x1, y, b), (x1, y, h)], [(x, y, b), (x, y, b + 0.9)]]
                    nappe(P, np.array(P)[..., ::2], f'contrefort-{k}', 'mur', (0, d, 0), (1, 1))
                P = [[(x1, s * B, h), (x1, s * (B - 0.2), h)], [(x, s * B, b + 0.9), (x, s * (B - 0.2), b + 0.9)]]
                nappe(P, [[(0, 0), (0, 0.2)], [(7, 0), (7, 0.2)]], 'contrefort-chant', 'blanc', (-0.5, 0, 1), (1, 1))
                P = [[(x, s * B, b), (x, s * (B - 0.2), b)], [(x, s * B, b + 0.9), (x, s * (B - 0.2), b + 0.9)]]
                nappe(P, [[(0, 0), (0, 0.2)], [(0.9, 0), (0.9, 0.2)]], 'contrefort-bout', 'blanc', (-1, 0, 0), (0, 0))
            garde([(x + 0.1, -B + 0.3, b), (x + 0.1, B - 0.3, b)])
    escalier((-45.6, -6.0, PR), (-42.9, -6.0, NIVEAUX[1]), 0.9)
    escalier((-39.8, -3.0, NIVEAUX[1]), (-36.9, -3.0, NIVEAUX[2]), 0.9)
    escalier((-34.2, -6.0, NIVEAUX[2]), (-30.9, -6.0, NIVEAUX[3]), 0.9)
    # Canot de secours et sa grue, à tribord ; grue à vivres.
    canot((-39.8, -11.2, NIVEAUX[1] + 1.35), 5.6, 2.1, 1.7, 'secours')
    for x in (-41.4, -38.2):
        bloc(x - 0.15, x + 0.15, -12.2, -10.2, NIVEAUX[1], NIVEAUX[1] + 0.65, 'gris', pas=(0, 0), densite=0.5)
    barre((-36.6, -11.6, NIVEAUX[1]), (-36.6, -11.6, 23.6), 0.28, 'blanc', 12)
    barre((-36.6, -11.6, 23.5), (-41.0, -11.4, 24.6), 0.2, 'blanc', 8, r2=0.12)
    barre((-40.6, -11.4, 24.5), (-40.6, -11.4, 21.4), 0.03, 'noire')
    barre((-34.0, -11.8, NIVEAUX[2]), (-34.0, -11.8, 25.4), 0.34, 'blanc', 12)
    barre((-34.0, -11.8, 25.2), (-34.4, -3.0, 26.6), 0.24, 'blanc', 8, r2=0.14)
    for x, y, z in ((-36.0, 4.0, 1), (-35.0, 8.4, 2), (-33.4, 1.5, 2), (-41.5, 6.5, 1), (-41.4, 0.5, 1)):
        bloc(x - 0.8, x + 0.8, y - 1.0, y + 1.0, NIVEAUX[z], NIVEAUX[z] + 1.2, 'coffre', pas=(0, 0), densite=0.6)


def passerelle():
    def c(e):
        """Pans : 0 aileron tribord, 1 à 5 le front, 6 aileron bâbord, 7 arrière."""
        return [(-26.4, -14.0 - e), (-20.4, -14.0 - e), (-18.2 + e, -12.4 - e * 0.5), (-17.2 + e, -5.0),
                (-17.2 + e, 5.0),
                (-18.2 + e, 12.4 + e * 0.5), (-20.4, 14.0 + e), (-26.4, 14.0 + e)]
    # Coursive au pied des vitres.
    s = [(-27.4, -14.6), (-19.6, -14.6), (-16.6, -12.2), (-15.9, -5), (-15.9, 5), (-16.6, 12.2), (-19.6, 14.6),
         (-27.4, 14.6)]
    loft([(26.1, s), (26.45, s)], 'blanc', 'pont', dessous='blanc', densite=0.6)
    garde([(x, y, 26.45) for x, y in np.array(s) * (1, 0.995)])
    loft([(26.45, c(-0.1)), (27.4, c(0.0)), (29.25, c(0.6)), (29.4, c(0.95)), (30.3, c(0.95)), (30.55, c(0.7))],
         'passerelle', 'toit', dessous='blanc', plan='passerelle', faces=0.6)
    b = rectangle(-32.6, -26.4, -5.6, 5.6)
    loft([(26.4, b), (30.2, b)], 'timonerie', 'toit', faces=0.6)
    garde([(x, y, 30.55) for x, y in c(0.3)], h=1.0, ferme=True)
    garde([(-30.9, -13.2, 26.4), (-30.9, -5.7, 26.4)]); garde([(-30.9, 13.2, 26.4), (-30.9, 5.7, 26.4)])
    garde([(-30.9, -13.2, 26.4), (-26.6, -13.2, 26.4)]); garde([(-30.9, 13.2, 26.4), (-26.6, 13.2, 26.4)])
    for y in (-1, 1):
        for a in (-29.4, -28.0):
            radeau(a, y * 12.3, 26.95, 0.36, 1.2)
        bouee((-23.0, y * 14.68, 26.95))
        champignon(-21.6, y * 9.0, 30.55, 0.35, 0.8)
        champignon(-30.8, y * 3.6, 30.2, 0.35, 0.8)
    # Grand mât sur le toit, radars, antennes.
    x = -25.4
    loft([(30.4, rectangle(x - 1.5, x + 1.3, -1.0, 1.0)), (37.4, rectangle(x - 0.7, x + 0.6, -0.55, 0.55)),
          (40.4, rectangle(x - 0.5, x + 0.4, -0.45, 0.45))], 'mat', 'blanc', densite=0.8)
    for z, r in ((34.6, 1.9), (37.6, 2.3), (40.4, 1.5)):
        o = octogone(x + 0.5, 0, r)
        loft([(z - 0.45, octogone(x, 0, 0.7)), (z, o), (z + 0.12, o)], 'blanc', 'plancher', dessous='blanc',
             densite=0.6)
        garde([(a, b, z + 0.12) for a, b in octogone(x + 0.5, 0, r - 0.08)], h=0.95, ferme=True)
    for z, l in ((36.0, 1.9), (39.0, 1.4)):
        barre((x + 1.7, 0, z - 1.3), (x + 1.7, 0, z), 0.16, 'blanc', 10)
        bloc(x + 1.5, x + 1.9, -l, l, z, z + 0.28, 'clair', dessous='clair', pas=(0, 0), densite=0.6)
    for z, l in ((38.9, 2.7), (42.0, 1.7)):
        barre((x, -l, z), (x, l, z), 0.07, 'blanc', 6)
        for y in (-l, l):
            barre((x, y, z - 0.3), (x, y, z + 1.4), 0.04, 'blanc', 5)
            barre((x, y * 0.6, z), (x, y * 0.6, z + 0.32), 0.1, 'noire', 8)
    barre((x, 0, 40.4), (x, 0, 44.6), 0.13, 'blanc', 8, r2=0.05)
    for y in (-1, 1):
        for k in (1.0, 2.2):
            barre((x, y * k, 38.9), (x - 3.5, y * (k + 2.6), 30.4), 0.016, 'noire')
    dome(-24.0, 10.6, 32.6, 0.95, 30.55)
    dome(-24.4, -11.0, 32.0, 0.7, 30.55)
    dome(-31.2, 0.0, 32.4, 0.8, 30.2)
    for y in (-13.4, 13.4):
        barre((-21.4, y, 30.5), (-21.4, y, 35.6), 0.05, 'blanc', 4, r2=0.015)
        barre((-19.6, y * 0.82, 30.55), (-19.6, y * 0.82, 31.7), 0.06, 'blanc', 6)
        barre((-19.8, y * 0.82, 31.9), (-19.3, y * 0.82, 31.85), 0.28, 'clair', 12)


def cheminee():
    """Cheminée à bâbord, sur son rouf ; cage et tuyaux noirs."""
    bloc(-57.5, ARRIERES[0], 3.0, B - 0.22, PR, 19.3, 'rouf', 'toit', densite=1.0)
    garde([(-57.4, 3.1, 19.3), (-57.4, B - 0.4, 19.3), (-54.2, B - 0.4, 19.3)])
    garde([(-57.4, 3.1, 19.3), (-43.2, 3.1, 19.3)])

    def c(z):
        k = z - 19.3
        x0, x1 = -53.8 + 0.04 * k, -43.4 - 0.27 * k
        return [(x0, 4.3), (x1 - 1.3, 4.3), (x1, 5.6), (x1, 11.3), (x1 - 1.3, 12.6), (x0, 12.6)]
    loft([(19.3, c(19.3)), (30.0, c(30.0))], 'cheminee', 'suie', plan='cheminee', reel=True)
    h, b = c(30.0), c(33.6)
    for z in (30.05, 31.0, 32.1, 33.6):
        p = c(z)
        for u, v in zip(p, p[1:] + p[:1]):
            barre((*u, z), (*v, z), 0.13 if z > 33 else 0.09, 'suie', 6)
    for u, v in zip(h, b):
        barre((*u, 30.0), (*v, 33.6), 0.13, 'suie', 6)
    for x, y, r, z in ((-51.5, 6.6, 0.34, 35.0), (-51.5, 8.2, 0.34, 35.3), (-51.5, 9.8, 0.34, 35.2),
                       (-48.8, 9.9, 0.26, 34.6),
                       (-47.6, 9.9, 0.16, 35.4), (-47.6, 9.2, 0.16, 35.4)):
        barre((x, y, 30.0), (x, y, z), r, 'suie', 12)
    for x, y in ((-49.4, 7.0), (-47.4, 7.4)):           # échappements principaux, coudés vers l'arrière
        a, b, d = np.array([x, y, 30.0]), np.array([x, y, 34.6]), np.array([x - 0.9, y, 36.1])
        barre(a, b, 0.62, 'suie', 16, pas=(1, 3)); barre(b - (0, 0, 0.1), d, 0.62, 'suie', 16, pas=(1, 3))


def grue():
    """Grue de pont à flèche double, au repos vers l'arrière sur son chevalet."""
    x, y = GRUE
    e = rectangle(x - 2.6, x + 2.6, y - 2.7, y + 2.6)
    a = np.radians(np.arange(4) * 90 - 135)
    o = [(x + 2.3 * math.cos(k), y + 2.3 * math.sin(k)) for k in a]
    loft([(PA, e), (14.2, [(x + (p - x) * 0.72, y + (q - y) * 0.72) for p, q in e]), (16.4, o)], 'socle', 'blanc')
    barre((x, y, 14.6), (x, y, 17.2), 1.75, 'socle-rond', 20, pas=(1, 2))
    barre((x, y, 17.2), (x, y, 17.7), 1.95, 'noire', 20, pas=(1, 2))
    t = lambda k: rectangle(x - 1.7 * k, x + 1.7 * k, y - 1.6 * k, y + 1.6 * k)
    loft([(17.7, t(1.0)), (28.6, t(0.88)), (30.4, t(0.6))], 'tour', 'blanc', dessous='blanc')
    for z in np.arange(18.4, 29.6, 0.5):                # échelle
        barre((x + 1.72, y - 0.25, z), (x + 1.72, y + 0.25, z), 0.03, 'blanc')
    bloc(x + 1.3, x + 2.6, y + 0.4, y + 1.7, 19.4, 21.6, 'cabine', 'blanc', dessous='blanc', densite=0.8)
    pivot, tete = np.array([x - 2.0, y, 18.6]), np.array([4.4, y, 20.3])
    d = (tete - pivot) / np.linalg.norm(tete - pivot)
    for s in (-1, 1):
        P = []
        for k, (l, h) in enumerate(((0.0, 0.35), (4.0, 0.62), (22.0, 0.55), (32.0, 0.34))):
            p = pivot + d * l + (0, s * (1.75 - 0.036 * l), 0)
            P.append([p + (0, a * 0.3, b * h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))])
        P = [np.repeat(np.mean(P[0][:4], axis=0)[None], 5, 0)] + P + [np.repeat(np.mean(P[-1][:4], axis=0)[None], 5, 0)]
        peau(P, 'fleche', 'fleche', (1, 1))
        barre(pivot + (0.4, s * 1.75, -0.2), pivot + (0.4, s * 1.75, 0.2), 0.5, 'noire', 12)
    for l in (6.0, 14.0, 22.0, 31.4):
        w = 1.75 - 0.036 * l
        p = pivot + d * l
        barre(p + (0, -w, 0), p + (0, w, 0), 0.22, 'blanc', 8)
    for s in (-1, 1):
        barre(tete + (0.4, s * 0.5, 0.2), tete + (0.4, s * 0.9, 0.2), 0.5, 'noire', 14)
        for k in (0.25, 0.7):
            barre((x - 0.7, y + s * k, 30.2), tete + (0.6, s * k, 0.5), 0.03, 'noire')
    barre(tete + (0.2, 0, 0), tete + (0.2, 0, -1.6), 0.04, 'noire')
    bloc(tete[0] - 0.2, tete[0] + 0.6, y - 0.35, y + 0.35, tete[2] - 2.6, tete[2] - 1.6, 'crochet', dessous='crochet',
         pas=(0, 0), densite=0.8)
    # Chevalet de la flèche et son feu.
    p = 7.2
    loft([(PA, octogone(p, y, 0.75)), (17.8, octogone(p, y, 0.5))], 'mat', densite=0.7)
    loft([(17.6, octogone(p, y, 0.6)), (18.5, octogone(p, y, 1.5)), (18.7, octogone(p, y, 1.5))], 'blanc', 'plancher',
         dessous='blanc', densite=0.6)
    for s in (-1, 1):
        bloc(p - 0.4, p + 0.4, y + s * 1.9 - 0.12, y + s * 1.9 + 0.12, 18.6, 20.6, 'blanc', pas=(0, 0), densite=0.6)
    for x1, y1 in ((-9.8, 10.8), (18.0, 12.6)):         # mâts d'éclairage du pont
        barre((x1, y1, PA), (x1, y1, 19.0), 0.14, 'blanc', 8)
        bloc(x1 - 0.7, x1 + 0.7, y1 - 0.16, y1 + 0.16, 18.8, 19.3, 'clair', dessous='clair', pas=(0, 0), densite=0.5)


# ---------------------------------------------------------------------------
# Pontée : conteneurs et abris de passagers.

L20, L, H = 6.06, 2.44, 2.59
TEINTES = {'bleu': (42, 66, 104), 'brique': (128, 54, 42), 'gris': (134, 138, 138), 'vert': (60, 82, 62),
           'blanc': (196, 198, 194), 'ocre': (168, 118, 52)}


def conteneur(x, y, z, teinte):
    """Conteneur de 20 pieds, dans l'axe ; portes vers l'arrière (pan 3)."""
    module(x, y, z, 'cont-' + teinte)


def module(x, y, z, sorte):
    """Boîte de 20 pieds : toutes celles d'une sorte partagent leur peinture."""
    a, b, c, d = x - L20 / 2, x + L20 / 2, y - L / 2, y + L / 2
    loft([(z, rectangle(a, b, c, d)), (z + H, rectangle(a, b, c, d))], sorte, plan=sorte)
    quad((a, c, z + H), (b, c, z + H), (b, d, z + H), (a, d, z + H), (0, 0, 1), sorte + '-toit', plan=sorte + '-toit')


def abri(x, y, z):
    """Abri de passagers : module de la taille d'un conteneur, porte et fenêtres vers l'extérieur."""
    module(x, y, z, 'abri')
    bloc(x - 1.0, x + 0.2, y - 0.5, y + 0.5, z + H, z + H + 0.55, 'coffre', pas=(0, 0), densite=0.6)


def pontee():
    # Panneaux de cale, couleur sable, et leur hiloire.
    for a, b in ((-10.6, 7.6), (8.6, 24.8), (25.8, 42.0), (43.0, 57.6)):
        w = 12.0 if b < 40 else 11.6 if b < 50 else 10.4
        t = -7.4 if b > 30 else -12.0
        bloc(a, b, t, w, PA, PA + 0.55, 'hiloire', 'panneau', densite=0.8, pas=(1, 1))
    z = PA + 0.57
    y = lambda j: -3.9 + 2.56 * j
    noms = list(TEINTES)
    # Piles : (abscisse, étages par rangée).
    piles = [(29.0, (1, 2, 2, 2, 1, 2)), (35.2, (0, 2, 2, 1, 2, 2)), (46.4, (2, 1, 2, 2, 2, 1)),
             (52.6, (0, 1, 1, 2, 1, 0))]
    for i, (x, h) in enumerate(piles):
        for j, m in enumerate(h):
            for k in range(m):
                conteneur(x, y(j), z + k * (H + 0.02), noms[(i * 5 + j * 3 + k * 4 + i * j) % 6])
    # Village d'abris, une allée au milieu.
    for x in (-7.2, -0.9, 12.2, 18.5):
        for v in (-6.6, -0.6, 2.2, 8.6):
            abri(x, v, z)
    garde([(-10.4, 11.9, PA + 0.55), (7.4, 11.9, PA + 0.55)]); garde([(8.8, 11.9, PA + 0.55), (24.6, 11.9, PA + 0.55)])
    for a in (-4.0, 15.4):                              # auvent de toile de l'allée
        for x in (a - 5.4, a, a + 5.4):
            barre((x, 5.3, z), (x, 5.3, z + 2.9), 0.05, 'gris', 6)
    for a in (-4.0, 15.4):
        P = np.array([[(x, 3.4, z + 2.62), (x, 5.4, z + 3.15), (x, 7.4, z + 2.62)] for x in (a - 6.0, a + 6.0)])
        for s, loin in ((1, (1, 1)), (-1, (0, 0))):
            nappe(P - (0, 0, 0.02 * (s < 0)), [[(x, v) for v in (0, 2.1, 4.2)] for x in (0, 12)], 'auvent', 'toile',
                  (0, 0, s), loin)
    # Pont arrière : deux travées à côté de la cheminée, une rangée derrière le portique.
    for i, x in enumerate((-48.0, -54.2)):
        for j, m in enumerate((1, 2, 2, 2) if i else (2, 2, 1, 2)):
            for k in range(m):
                conteneur(x, -9.2 + 2.56 * j, PR + 0.12 + k * (H + 0.02), noms[(i * 4 + j * 5 + k + 1) % 6])
    for i, x in enumerate((-64.6, -70.8)):
        for j, m in enumerate((1, 0, 1, 1, 0, 1) if i else (0, 1, 1, 0, 1, 1)):
            for k in range(m):
                conteneur(x, -7.8 + 2.56 * j, PR + 0.12, noms[(i * 3 + j * 4 + 2) % 6])


# ---------------------------------------------------------------------------
# Peinture.


def peindre_coque(q, flou):
    x, y, z = q.T
    t = Toile(len(q), BLANC, flou)
    t.pose(z - LIGNE, BLEU)
    bleu = z < LIGNE
    toles_soudees(t, x, z, 401, 2.7, 8.0)
    vieillir(t, q, 403, 0.9)
    coulures(t, x, z, 411, 0.8, ou=np.clip((78 - x) / 12, 0.2, 1))
    # Éraflures claires des quais et des remorqueurs.
    e = np.clip(bruit(np.stack([x * 0.16, z * 0.9, 0 * x], 1), 415) * 1.5 - 0.75, 0, 1)
    e = e * np.clip(0.5 + bruit(np.stack([x * 1.2, z * 7, 0 * x], 1), 417), 0, 1) * np.clip((6.5 - z) / 3, 0, 1)
    t.c += (np.array((150, 162, 178), np.float32) / 255 - t.c) * (0.45 * e)[:, None].astype(np.float32)
    # Ouvertures de la muraille et du pavois.
    for a, b in FENTES:
        ouverture(t, boite(x, z, a, b, CREUX[2] + 0.3, CREUX[3] - 0.3, 0.45), 'trou', x, z)
    for a, b in ARCHES:
        ouverture(t, boite(x, z, a, b, 10.0, 11.7, 0.5), 'trou', x, z)
    t.pose(boite(x, z, *ECHELLE), SOMBRE * 1.4)
    for a, b, c, d in ((-79.4, -78.2, 15.0, 16.2), (-41.0, -39.4, 10.6, 13.2), (-36.6, -35.0, 10.6, 13.2),
                       (-31, -29.2, 12.8, 15.2),
                       (-28.6, -27.4, 12.8, 14.2), (-20, -18.4, 13.4, 15.4)):
        ouverture(t, boite(x, z, a, b, c, d, 0.05), 'grille', x * 1.6, z)
    for a in np.arange(-76, -16, 6.0):                  # dalots du pont arrière
        t.pose(np.hypot(x - a, z - 16.25) - 0.2, SOMBRE)
        rouiller(t, 0.35 * np.exp(-((x - a) / 0.14) ** 2) * np.clip((16.2 - z) * 3, 0,
                                                                    1) * np.clip(1 - (16.2 - z) / 3, 0, 1))
    for a in np.arange(-6, 66, 5.2):
        t.pose(np.where(z < LISSE, boite(x, z, a, a + 0.45, 9.95, 10.35, 0.15), 9), SOMBRE)
    for a, b in ((61.5, 63.2), (71.8, 73.4)):           # chaumards
        ouverture(t, np.where(z < LISSE, boite(x, z, a, b, 10.5, 11.4, 0.25), 9), 'trou', x, z)
    for a in (64.5, 67.4, 70.3):
        ouverture(t, boite(x, z, a, a + 1.9, 7.7, 8.7, 0.2), 'trou', x, z)
    # Écubier, coulures de rouille, évacuations.
    t.pose(boite(x, z, 68.6, 71.4, 4.0, 6.6, 0.4), SOMBRE)
    rouiller(t, np.exp(-((x - 69.6) / 1.0) ** 2) * np.clip((4.4 - z) * 2, 0, 1)
             * np.clip(0.5 + bruit(np.stack([x * 4, z * 0.35, 0 * x], 1), 17), 0, 1) * 0.75)
    for k, a in enumerate(np.arange(-74, 62, 8.3)):
        b, c = a + 3 * math.sin(k * 2.3), 2.6 + 4.5 * ((k * 0.37) % 1)
        t.pose(np.hypot(x - b, z - c) - 0.15, SOMBRE)
        t.eclat(-0.22 * np.exp(-((x - b) / 0.18) ** 2) * np.clip((c - z) * 3, 0, 1) * np.clip(1 - (c - z) / 4, 0, 1))
        rouiller(t, 0.45 * np.exp(-((x - b) / 0.11) ** 2) * np.clip((c - z) * 3, 0, 1) * np.clip(1 - (c - z) / 2, 0, 1))
    for a, b, c, d in ((-24.4, -22.6, 2.4, 4.6), (12.0, 13.6, 2.4, 4.4)):
        t.trait(boite(x, z, a, b, c, d, 0.15), BLEU * 0.6, l=0.05, force=0.8)
    # Marques : flèches de poussée des remorqueurs, propulseurs, bulbe, franc-bord, tirants d'eau.
    for a in (-46.0, -26.5, 24.0, 47.0):
        t.pose(np.minimum(boite(x, z, a - 0.12, a + 0.12, 3.4, 4.6),
                          poly(x, z, [(a - 0.42, 3.5), (a + 0.42, 3.5), (a, 2.7)])), BLANC, 0.9)
    for a in (57.4, 60.6):
        d = np.hypot(x - a, z - 2.6)
        t.trait(d - 0.5, BLANC, l=0.07, force=0.9)
        t.pose(np.maximum(np.minimum(np.abs(x - a), np.abs(z - 2.6)) - 0.08, d - 0.5), BLANC, 0.9)
    t.trait(np.hypot(x + 2.0, z - 1.35) - 0.3, BLANC, l=0.04, force=0.9)
    t.pose(boite(x, z, -2.55, -1.45, 1.32, 1.38), BLANC, 0.9)
    for a in (-76.5, -4.5, 65.0):
        t.pose(np.maximum(np.abs(x - a) - 0.15, np.abs((z / 0.4) % 1 - 0.5) * 0.4 - 0.09
                          + np.where((z > 1.0) & (z < 6.2), 0, 9)), BLANC, 0.85)
    flotter(t, x, z, 0.75)
    return t.c


def peindre_tableau(q, flou):
    _, y, z = q.T
    t = Toile(len(q), BLANC, flou)
    t.pose(z - LIGNE, BLEU)
    toles_soudees(t, y, z, 471, 2.7, 5.0)
    vieillir(t, q, 473)
    coulures(t, y, z, 477, 1.2)
    ouverture(t, boite(y, z, 9.6, 12.4, 10.6, 11.7, 0.15), 'trou', y, z)
    ouverture(t, boite(y, z, -12.7, -11.4, 10.4, 11.5, 0.15), 'trou', y, z)
    ouverture(t, boite(y, z, -12.7, -11.4, 13.6, 15.6, 0.05), 'grille', y * 1.6, z)
    for a in (9.0, 12.6, -12.4):
        t.pose(np.hypot(y - a, z - 2.6) - 0.3, SOMBRE)
        t.trait(np.hypot(y - a, z - 2.6) - 0.34, BLEU * 1.3, l=0.06)
    flotter(t, y, z, 0.75)
    return t.c


def peindre_rampe(q, flou):
    a, z, k = q.T
    pan, l = np.floor(k / 1000), k % 1000
    t = Toile(len(q), BLEU * 0.9, flou)
    p = np.stack([a, z, pan * 7], 1)
    t.eclat(0.08 * bruit(p * 0.5, 481) + 0.05 * bruit(p * 4, 482))
    t.trait((a / 1.1 - np.round(a / 1.1)) * 1.1, BLEU * 0.6, l=0.03, force=0.5)
    # Regards de la rampe, en haut : panneaux clairs.
    c = (a / (l / 8)) % 1 * (l / 8)
    i = np.floor(a / (l / 8))
    t.pose(np.where((i != 1) & (i != 6), boite(c, z, 0.35, l / 8 - 0.35, 12.5, 14.1, 0.1), 9.0), GRIS * 0.95, 0.9)
    coulures(t, a, z, 483, 1.4)
    rouiller(t, np.clip(bruit(np.stack([a * 1.4, z * 0.4, 0 * a], 1), 485) - 0.45, 0, 1) * 0.9)
    flotter(t, a, z, 0.0)
    return t.c


def peindre_volet(q, flou):
    y, w, s = q.T
    t = Toile(len(q), BLEU * 0.8, flou)
    t.eclat(0.09 * bruit(q * 0.9, 487))
    t.trait((y / 0.92 - np.round(y / 0.92)) * 0.92, NOIR, l=0.06, force=0.5)
    rouiller(t, np.clip(bruit(np.stack([y * 0.9, w * 0.8, s], 1), 489) - 0.25, 0,
                        1) * 1.2 + 0.5 * np.clip((w - 4.2) * 3, 0, 1))
    return t.c


def peindre_front(t, a, z, pan):
    """Consignes peintes sur la face avant du château."""
    ecrire(t, 'NO SMOKING', 1.05, a, z, 8.8, 20.1, ROUGE_FR * 0.95, ou=(pan == 1) * 1.0, flou=0.03)


def fenetres(pans, a0, a1, n, z0, larg=0.75, haut=0.85):
    return [('vitre', p, a, a + larg, z0, z0 + haut) for p in pans for a in np.linspace(a0, a1, n)]


def peindre_mur(q, flou):
    x, y, z = q.T
    t = Toile(len(q), BLANC, flou)
    a = x + y
    toles_soudees(t, a, z, 491, 2.7, 6.0)
    vieillir(t, q, 493, 0.8)
    coulures(t, a, z, 497, 0.8)
    return t.c


def peindre_dedans(q, flou):
    """Face interne du pavois et de la coquille : gris clair, membrures, rouille au pied."""
    x, y, z = q.T
    t = Toile(len(q), GRIS * 0.98, flou)
    a = np.where(np.abs(x) > 40, x + np.abs(y) * 0.7, x)
    t.trait((a / 0.8 - np.round(a / 0.8)) * 0.8, GRIS * 0.6, l=0.05, force=0.6)
    t.trait((a / 2.4 - np.round(a / 2.4)) * 2.4, BLANC, l=0.09, force=0.6)
    t.trait(z - 13.6, BLANC, l=0.1, force=0.5)
    t.eclat(0.07 * bruit(q * 0.6, 501))
    rouiller(t, np.clip(bruit(np.stack([a * 1.3, z * 0.5, 0 * a], 1), 503) - 0.35, 0, 1) * 0.7)
    return t.c


def peindre_panneau(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), 0, flou)
    t.c = peindre_pont(SABLE, 511)(q, flou)
    for v, p in ((x, 6.2), (y, 2.56)):                  # plots et bandes des piles
        t.trait((v / p - np.round(v / p)) * p, BLANC * 0.9, l=0.05, force=0.35)
    d = np.maximum(np.abs((x / 3.1) % 1 - 0.5) * 3.1, np.abs(((y + 0.02) / 2.56) % 1 - 0.5) * 2.56) - 0.12
    t.pose(d, SOMBRE, 0.7)
    rouiller(t, np.clip(bruit(q * 0.35, 515) - 0.3, 0, 1) * 0.8)
    return t.c


def peindre_conteneur(teinte, graine):
    """Tôle ondulée, cadre, portes à l'arrière, rouille."""
    c = np.array(teinte) / 255

    def f(q, flou):
        a, z, k = q.T
        pan, l = np.floor(k / 1000), k % 1000
        z = z - z.min()
        t = Toile(len(q), c, flou)
        onde = np.sin(a * 2 * math.pi / 0.28)
        cadre = np.minimum(np.minimum(a, l - a), np.minimum(z, H - z))
        t.eclat(np.where((pan != 3) & (cadre > 0.14), 0.13 * onde, 0))
        t.trait(cadre - 0.14, c * 0.5, l=0.025, force=0.6)
        # Portes : jointure, barres, poignées.
        p = pan == 3
        t.trait(np.where(p, a - l / 2, 9.0), c * 0.35, l=0.03, force=0.9)
        for b in (0.45, 0.95, 1.5, 2.0):
            t.trait(np.where(p, a - b, 9.0), GRIS, l=0.03, force=0.9)
        t.pose(np.where(p, boite(a, z, 1.4, 2.15, 1.7, 2.1), 9.0), BLANC, 0.6)
        u = np.stack([a, z, pan * 3.7], 1)
        t.eclat(0.08 * bruit(u * 0.8, graine))
        rouiller(t, np.clip(bruit(u * np.array((1.5, 0.7, 1)), graine + 1) - 0.4, 0, 1)
                 + 0.5 * np.clip(0.2 - cadre, 0, 1) * 5 * np.clip(bruit(u * 2.2, graine + 2), 0, 1))
        return t.c
    return f


def peindre_toit_conteneur(teinte, graine):
    c = np.array(teinte) / 255

    def f(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), c * 1.05, flou)
        t.eclat(0.1 * np.sin((x - x.min()) * 2 * math.pi / 0.42))
        t.eclat(0.1 * bruit(q * 0.9, graine))
        rouiller(t, np.clip(bruit(q * 0.8, graine + 1) - 0.25, 0, 1) * 1.1)
        return t.c
    return f


def peindre_abri(q, flou):
    """Module d'habitation : porte et deux fenêtres sur les longs côtés, bande kaki."""
    a, z, k = q.T
    pan, l = np.floor(k / 1000), k % 1000
    z = z - z.min()
    t = Toile(len(q), BLANC * 0.97, flou)
    t.eclat(np.where((a > 0.12) & (l - a > 0.12), 0.05 * np.sin(a * 2 * math.pi / 0.2), 0))
    cadre = np.minimum(np.minimum(a, l - a), np.minimum(z, H - z))
    t.pose(cadre - 0.12, GRIS * 0.8)
    long = l > 4
    t.pose(np.where(long, boite(a, z, 0.6, 1.5, 0.15, 2.2, 0.06), 9.0), np.array((92, 104, 88)) / 255)
    t.trait(np.where(long, boite(a, z, 0.6, 1.5, 0.15, 2.2, 0.06), 9.0), JOINT, l=0.03)
    for b in (2.2, 4.1):
        d = np.where(long, boite(a, z, b, b + 1.2, 1.0, 2.0, 0.06), 9.0)
        t.pose(d - 0.08, GRIS * 0.65); t.pose(d, VITRE)
        t.eclat(np.where(d < 0, 0.5 * np.clip(z - 1.0, 0, 1), 0))
        t.trait(np.where(d < 0, a - b - 0.6, 9.0), GRIS * 0.7, l=0.03, force=0.9)
    t.eclat(0.05 * bruit(np.stack([a, z, pan * 3], 1), 531))
    coulures(t, a + pan * 9, z, 533, 0.7)
    return t.c


def peindre_cheminee(q, flou):
    a, z, k = q.T
    pan, l = np.floor(k / 1000), k % 1000
    t = Toile(len(q), BLEU * 0.82, flou)
    p = np.stack([a + pan * 31.7, z, 0 * a], 1)
    # Bande blanche, couronne et dos noirs, persiennes.
    t.pose(np.abs(z - 25.4) - 1.1, BLANC)
    t.pose(29.0 - z, NOIR * 1.3)
    t.pose(np.where(pan == 5, -1.0, 9.0), NOIR * 1.3)
    for b, c in ((0.8, 3.7), (4.6, 7.5)):
        for d in (21.0, 24.6):
            ouverture(t, np.where(pan == 5, boite(a, z, b, c, d, d + 2.8, 0.05), 9.0), 'grille', a, z)
    t.eclat(0.1 * bruit(p * 0.5, 541) + 0.05 * bruit(p * 4, 542))
    t.trait((z / 2.4 - np.round(z / 2.4)) * 2.4, NOIR, l=0.015, force=0.35)
    coulures(t, p[:, 0], z, 543, 1.2)
    t.eclat(-0.35 * np.clip((z - 27.0) / 3, 0, 1) * np.clip(0.6 + bruit(p * 0.5, 545), 0, 1))
    return t.c


def peindre_crochet(q, flou):
    a, z, _ = q.T
    t = Toile(len(q), JAUNE, flou)
    t.pose(np.where(np.sin((a + z) * 2 * math.pi / 0.35) > 0, -1.0, 9.0), NOIR * 1.3)
    return t.c


def peindre_fleche(q, flou):
    x, y, z = q.T
    t = Toile(len(q), BLANC, flou)
    t.eclat(0.05 * bruit(q * 1.2, 551))
    t.trait((x / 2.7 - np.round(x / 2.7)) * 2.7, JOINT, l=0.03, force=0.4)
    rouiller(t, np.clip(bruit(q * np.array((0.9, 3, 3)), 553) - 0.4, 0, 1))
    return t.c


ORANGE, CREME, VERT_TREUIL, TOILE = (np.array(c) / 255 for c in ((206, 80, 30), (200, 184, 146), (84, 104, 92),
                                                              (112, 116, 88)))
ETAGES = dict(base=BLANC, toles_=2.7, force=0.8)
GRILLES_TOUR = [('grille', p, 0.7, 2.4, 26.4, 28.0) for p in (1, 3)]
PEINTRES = pieces_communes(701) | {
    'coque': peindre_coque, 'carene': gris(CARENE, 703, 2.0), 'tableau': peindre_tableau,
    'rampe': peindre_rampe, 'volet': peindre_volet, 'porte-bord': gris(BLEU * 0.85, 705, 2.0),
    'nervure': gris(BLEU * 0.95, 707, 2.0), 'bras': gris(CREME, 709, 2.0), 'liston': gris(BLEU * 0.8, 711, 1.6),
    'ancre': gris(SOMBRE * 1.6, 713, 2.0), 'garage': peindre_garage(-62.0), 'mur': peindre_mur,
    'dedans': peindre_dedans, 'membrures': peindre_dedans, 'pont': peindre_pont(SABLE * 0.92, 715),
    'pont-avant': peindre_pont(SABLE * 0.8, 717), 'plancher': gris(GRIS * 0.75, 719, 1.6), 'toit': peindre_toit,
    'blanc': gris(BLANC, 721), 'barre': gris(BLANC * 0.96, 722), 'coffre': peindre_coffre,
    'apparaux': gris(VERT_TREUIL, 723, 2.0), 'panneau': peindre_panneau, 'hiloire': gris(SABLE * 0.75, 725, 2.0),
    'toile': gris(TOILE, 727, 2.0), 'chute': peindre_canot(ORANGE), 'secours': peindre_canot(NOIR * 1.6),
    'cheminee': peindre_cheminee, 'suie': gris(NOIR * 1.1, 729, 2.0), 'crochet': peindre_crochet,
    'fleche': peindre_fleche, 'abri': peindre_abri, 'abri-toit': peindre_toit_conteneur((186, 190, 186), 741),
    'mat': murs(733, (), BLANC, force=0.8), 'tour': murs(737, GRILLES_TOUR, BLANC, rouille=1.6),
    'cabine': murs(735, (), BLANC, vitres=[((0, 1, 2, 3), 20.2, 21.3, 0.9)], toles_=9.0),
    'socle': murs(739, (), BLANC, rouille=2.6, force=1.3), 'socle-rond': gris(BLANC * 0.92, 740, 2.0),
    'rouf': murs(743, [('grille', p, a, a + 2.2, 16.9, 18.7) for p in (0, 2) for a in (2.0, 5.2, 10.4)], BLANC,
                 portes=[(0, [(8.6, PR)]), (3, [(4.6, PR)])], toles_=3.2),
    'front': murs(751, fenetres((1,), 1.4, 24.8, 9, 14.0), BLANC, toles_=2.7),
    'etage-1': murs(751, fenetres((1,), 1.4, 24.8, 12, 17.2) + fenetres((0,), 17.0, 22.6, 3, 17.6)
                    + fenetres((2,), 1.6, 7.2, 3, 17.6) + fenetres((3,), 2.0, 12.0, 4, 17.6),
                    portes=[(3, [(15.0, PR), (21.0, PR)])], pente=(2, 0.395, NIVEAUX[0]), **ETAGES),
    'etage-2': murs(751, fenetres((1,), 1.4, 7.2, 3, 20.6) + fenetres((1,), 19.4, 24.8, 3, 20.6)
                    + fenetres((0,), 13.0, 17.4, 2, 20.6) + fenetres((2,), 3.4, 7.8, 2, 20.6)
                    + fenetres((3,), 3.0, 11.0, 3, 20.6), portes=[(3, [(13.6, NIVEAUX[1]), (19.0, NIVEAUX[1])])],
                    pente=(2, 0.395, NIVEAUX[1]), decor=peindre_front, **ETAGES),
    'etage-3': murs(751, fenetres((1,), 1.4, 24.8, 12, 23.9) + fenetres((0,), 7.0, 11.0, 2, 24.0)
                    + fenetres((2,), 2.6, 6.6, 2, 24.0) + fenetres((3,), 2.0, 24.0, 7, 24.0),
                    portes=[(3, [(8.0, NIVEAUX[2]), (18.4, NIVEAUX[2])])], pente=(2, 0.395, NIVEAUX[2]), **ETAGES),
    'passerelle': murs(761, [('vitre', 7, a, a + 4.6, 27.8, 28.9) for a in (1.0, 22.4)], BLANC,
                       vitres=[(tuple(range(7)), 27.6, 29.1, 1.35)], force=0.7, toles_=9.0),
    'timonerie': murs(771, [('vitre', 3, a, a + 3.4, 27.8, 29.0) for a in (1.2, 6.6)]
                      + fenetres((0, 2), 3.4, 4.6, 2, 27.8), BLANC,
                      portes=[(0, [(1.2, 26.4)]), (2, [(1.2, 26.4)])], force=0.7, toles_=9.0),
}
for i, (nom, teinte) in enumerate(TEINTES.items()):
    PEINTRES['cont-' + nom] = peindre_conteneur(teinte, 801 + 10 * i)
    PEINTRES[f'cont-{nom}-toit'] = peindre_toit_conteneur(teinte, 805 + 10 * i)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Passerelle et mât d'abord : les petites pièces y prennent leur ombrage, à découvert.
    passerelle(); chateau(); cheminee(); grue(); pontee(); ponts(); poupe(); canot_de_chute(); coque()
    modele('roulier', NAVIRE, (1.0, 0.0, 0.0), PEINTRES, SORTIE, ombre=4.0)


main()

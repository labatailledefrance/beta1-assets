# Grand ferry de la Manche (E-01) -> modeles/vehicules/ferry.p24v, format de militaires.py.
#
# Modélisé par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers. Gabarit du
# Pont-Aven : 184,6 m de long, 30,9 m de large, 6,8 m de tirant d'eau (cotes publiques) ;
# le reste (ponts, embarcations, passerelle, cheminée, terrasses) est relevé sur des
# photographies (approché, à vérifier). Ni nom, ni marque, ni logo : tous les ferries
# de la force d'invasion partagent ce modèle.
#
# Construction et peinture : nappes.py et navires.py. Repère : mètres, +X avant, +Y gauche
# (bâbord), +Z haut, origine à la flottaison, au milieu de la coque.
#
# blender -b --factory-startup -P blender/ferry.py -- <racine> <sortie>
# (<racine> n'est pas lue.)
import bpy, sys, os, math
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from navires import *

_RACINE, SORTIE = sys.argv[sys.argv.index('--') + 1:][:2]

POUPE, PROUE = -92.3, 92.3
TIRANT = 6.8
B = 15.45                   # demi-largeur
D0, D1, D2, D3, D4 = 14.6, 17.9, 21.4, 25.2, 28.8       # ponts, du franc-bord au pont soleil
PLAGE = 14.0                # plage avant, derrière son pavois
FOND = -84.0                # mur arrière du château
RETRAIT = 13.4              # demi-largeur du château à l'arrière
COURBE = 49.0               # début de l'arrondi du front
CANOTS = (-51.0, -14.0, 14.9, 21.2)
SECOURS = (-13.0, -6.5, 14.9, 21.2)
PROMENADE = (-5.0, 17.5, 15.3, 17.6)
LOGGIA = (-82.5, -57.0, 21.9, 24.4)

BLEU = np.array((36, 48, 104)) / 255
PONT = np.array((66, 96, 106)) / 255
BOIS = np.array((150, 124, 94)) / 255

# ---------------------------------------------------------------------------
# Coque.


def etrave(z):
    return pchip([-6.8, -2.0, 0.0, 3.0, 8.0, D0], [83.0, 84.2, 85.0, 86.0, 88.4, PROUE], np.clip(z, -6.8, D0))


def livet(x):
    """Demi-largeur au pont de franc-bord."""
    return pchip([POUPE, -91.3, -89.8, -60, 48, 58, 66, 74, 80, 85, 89, 91.3, PROUE],
                 [13.9, 14.8, 15.3, B, B, 15.3, 14.4, 12.4, 10.0, 7.1, 4.0, 1.7, 0.0], x)


def flottaison(x):
    """Demi-largeur à la flottaison ; l'étrave y est à 85."""
    return pchip([POUPE, -90, -75, -50, 20, 32, 42, 52, 62, 72, 80, 85],
                 [13.0, 13.7, 15.0, B, B, 15.0, 13.6, 11.3, 8.2, 4.7, 1.9, 0.0], x)


def coque_en(x, z):
    """Point du flanc bâbord à l'abscisse x du pont (paramètre) et à la hauteur z."""
    t = np.clip((np.asarray(x, float) - 20) / (PROUE - 20), 0, 1)
    w = np.clip(z / D0, 0, 1)
    X = np.where(t > 0, 20 + t * (etrave(z) - 20), x)
    yw, yk = flottaison(np.where(t > 0, 20 + t * 65.0, x)), livet(x)
    return np.stack([X, yw + (yk - yw) * w ** (1 + 0.8 * np.clip(t * 1.5, 0, 1)), 0 * t + z], -1)


def coque():
    Z = [0.0, 1.5, 3.0, 5.0, 7.5, 10.0, 12.4, D0]
    M = [POUPE, -91.3, -89.8, -75, -60, -40, -20, 0]
    for nom, X in (('coque-ar', M), ('coque-av', [0, 20, 30, 38, 45, 51, 57, 62, 67, 71.5, 75.5, 79, 82, 84.8, 87.2,
                                                  89.2, 90.8, 91.8, PROUE])):
        P = np.stack([coque_en(np.array(X, float), z) for z in Z], 1)
        u = np.repeat(cumul(np.linalg.norm(np.diff(P[:, 5], axis=0), axis=1))[:, None], len(Z), 1)
        v = np.concatenate([np.zeros((len(X), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1)
        nappe(P, np.stack([u, v], 2), nom, 'coque', np.stack([P[:, 0, 0] - 12, 0 * u[:, 0], 0 * u[:, 0] + 20], 1),
              (1, 2) if 'ar' in nom else (2, 3), miroir=True)
    # Carène, sous l'eau : peinte grossièrement.
    M = np.array([POUPE, -80, -55, 0, 20, 38, 52, 64, 75, 84, 89.5, PROUE])
    t = np.clip((M - 20) / (PROUE - 20), 0, 1)
    P = []
    for z, k in ((0, 1), (-3, 0.97), (-5.4, 0.86), (-TIRANT, 0.62)):
        p = coque_en(M, 0)
        zz = np.where(M < -55, z * np.interp(M, [POUPE, -55], [0.12, 1.0]), z)      # voûte arrière
        P.append(np.stack([np.where(t > 0, 20 + t * (etrave(z) - 20), M), p[:, 1] * k, zz], 1))
    P = np.array(P).transpose(1, 0, 2)
    nappe(P, [[(m, w) for w in (0, 3, 5.8, 9.6)] for m in M], 'carene', 'carene',
          np.stack([0 * M, 0 * M, 0 * M - 0.5], 1) + np.stack([M, 0 * M, 0 * M], 1), (2, 1), miroir=True, densite=0.2)
    f = P[:, 3]
    nappe(np.stack([f, f * (1, -1, 1)], 1), np.stack([f[:, :2], f[:, :2] * (1, -1)], 1), 'fond', 'carene', (0, 0, -1),
          (2, 1), densite=0.1)
    A = [anneau(x, 0, r, r, z - r * 1.15, z + r * 1.15, 2.0, 12) for x, r, z in
         ((91.4, 0.0, -2.9), (90.8, 0.9, -2.9), (89.0, 1.45, -3.1), (85.0, 1.7, -3.5), (76.0, 1.5, -4.0))]
    peau(A, 'bulbe', 'carene', (1, 2), densite=0.3)
    for y in (-5.2, 5.2):       # safrans et arbres
        bloc(-90.5, -87.0, y - 0.22, y + 0.22, -5.6, -0.6, 'carene', dessous='carene', densite=0.2, pas=(0, 0))
        barre((-86.0, y, -4.0), (-66.0, y, -4.6), 0.4, 'carene', 12)
    # Ceinture bleue de l'arrière et du milieu.
    n = len(NAPPES)
    liston([coque_en(x, 3.0) for x in (-89.6, -75, -50, 0, 16.5)], 0.42, 0.28, 'ceinture', pas=(1, 1))
    ancre()
    symetriser(n)


def ancre():
    """Ancre à poste devant son écubier."""
    p = coque_en(71.9, 5.6) + (0.1, 0.22, 0)
    q = coque_en(71.7, 7.2) + (0.1, 0.12, 0)
    barre(p, q, 0.16, 'ancre', 8)
    d = coque_en(73.1, 5.6) - coque_en(70.7, 5.6); d /= np.linalg.norm(d)
    barre(p - d * 1.05, p + d * 1.05, 0.2, 'ancre', 8)
    for s in (-1, 1):
        barre(p + d * s * 0.95, p + d * s * 0.7 + (0, 0.12, 1.15), 0.17, 'ancre', 6, r2=0.05)


def tableau():
    """Tableau arrière, porte-rampe relevée, ouverture sombre au-dessus."""
    a, b, c, d = -6.4, 2.7, 10.2, 13.4
    Y = [-1, a, b, 1]
    Z = [-1.0, 0.0, 1.5, 3.0, 5.0, 7.5, c, 12.4, d, D0]
    y = lambda k, z: k * float(coque_en(POUPE, max(z, 0))[1]) if abs(k) == 1 else k
    P = [[(POUPE, y(k, z), z) for z in Z] for k in Y]
    T = [[i == 1 and c <= z < d for z in Z[:-1]] for i in range(3)]
    nappe(P, np.array(P)[..., 1:], 'tableau', 'tableau', (-1, 0, 0), (1, 2), trous=T)
    f, k = POUPE + 7, dict(pas=(0, 0), densite=0.5)
    quad((f, a, c), (f, b, c), (f, b, d), (f, a, d), (-1, 0, 0), 'garage', **k)
    quad((POUPE, a, c), (f, a, c), (f, b, c), (POUPE, b, c), (0, 0, 1), 'garage', **k)
    quad((POUPE, a, d), (f, a, d), (f, b, d), (POUPE, b, d), (0, 0, -1), 'garage', **k)
    for v, s in ((a, 1), (b, -1)):
        quad((POUPE, v, c), (f, v, c), (f, v, d), (POUPE, v, d), (0, s, 0), 'garage', **k)
    # Porte-rampe, raidisseurs, vérins et charnières.
    a, b = -8.5, 5.1
    bloc(POUPE - 0.35, POUPE, a, b, 1.9, 10.1, 'rampe', 'rampe-bord', dessous='rampe-bord')
    for v in np.linspace(a + 0.15, b - 0.15, 8):
        bloc(POUPE - 0.66, POUPE - 0.35, v - 0.12, v + 0.12, 1.9, 10.1, 'rampe-bord', pas=(0, 0), densite=0.6)
    for z in (2.05, 3.7, 5.3, 6.9, 8.5, 9.95):
        bloc(POUPE - 0.58, POUPE - 0.35, a, b, z - 0.11, z + 0.11, 'rampe-bord', dessous='rampe-bord', pas=(0, 0),
             densite=0.6)
    for v in (a - 0.55, b + 0.55):
        barre((POUPE - 0.3, v, 2.4), (POUPE - 0.3, v, 11.6), 0.17, 'blanc', 10)
        bloc(POUPE - 0.6, POUPE, v - 0.35, v + 0.35, 1.7, 2.5, 'blanc', dessous='blanc', pas=(0, 0), densite=0.6)
        bloc(POUPE - 0.5, POUPE, v - 0.3, v + 0.3, 11.4, 12.2, 'blanc', dessous='blanc', pas=(0, 0), densite=0.6)
    a, b = np.array([POUPE + 0.3, 0.0, D0]), np.array([POUPE - 1.6, 0.0, D0 + 4.6])
    barre(a, b, 0.06, 'blanc', 6)
    pavillon(a, b, 2.6)


# ---------------------------------------------------------------------------
# Château : flancs, arrondi du front.

ANGLES = [0, 13, 25, 36, 46, 55, 63, 70, 76, 82, 90]


def front(z):
    return 79.6 - 0.2 * (np.asarray(z, float) - PLAGE)


def arrondi(a, z):
    """Point de l'arrondi du front : angle (degrés), hauteur."""
    a = math.radians(a)
    return (COURBE + (front(z) - COURBE) * math.sin(a) ** 0.95, B * max(math.cos(a), 0) ** 0.95
            if a < 1.57 else 0.0, z)


ARC = cumul([math.dist(arrondi(a, 20), arrondi(b, 20)) for a, b in zip(ANGLES, ANGLES[1:])])
BOUT = COURBE + ARC[-1]     # abscisse développée de l'axe du navire


def mur(X, Z, plan, trous, courbe, cotes=(BABORD, TRIBORD)):
    """Flanc du château ; peinture : (abscisse développée, z, 0)."""
    C = [(x, lambda z, x=x: (x, B, z)) for x in X]
    if courbe:
        C += [(COURBE + s, lambda z, a=a: arrondi(a, z)) for s, a in zip(ARC[1:], ANGLES[1:])]
    P = np.array([[f(z) for z in Z] for _, f in C], float)
    q = np.array([[(s, z, 0) for z in Z] for s, _ in C], float)
    m = [(s + t) / 2 for (s, _), (t, _) in zip(C, C[1:])]
    n = [(a + b) / 2 for a, b in zip(Z, Z[1:])]
    for c in cotes:
        T = [[any(a < x < b and d < z < e for a, b, d, e in trous[c]) for z in n] for x in m]
        cen = np.stack([np.minimum(P[:, 0, 0], COURBE + 2), 0 * P[:, 0, 0], 0 * P[:, 0, 0] + np.mean(Z)], 1)
        nappe(P * (1, c, 1), q[..., :2], plan, 'flanc', cen, (1, len(Z)), q=q, trous=T)


def chateau():
    trous = {BABORD: [CANOTS, SECOURS, PROMENADE], TRIBORD: [CANOTS, PROMENADE]}
    X = [-54, -51, -14, -13, -6.5, -5, 17.5, 30, 42, COURBE]
    mur(X, [PLAGE, 14.9, 15.3, 17.6, 21.2, D3], 'flanc-bas', trous, True)
    mur([COURBE], [D3, 26.4], 'flanc-front', {1: [], -1: []}, True)
    mur([-14, 20, COURBE], [D3, D4], 'flanc-haut', {1: [], -1: []}, False)
    n = len(NAPPES)
    renfoncement(*CANOTS, 3.6, B, 'cloison', 'pont-bois')
    renfoncement(*PROMENADE, 1.9, B, 'cloison-vitree', 'pont-bois')
    # Canots sous leurs bossoirs, garde-corps de la niche.
    for k, l in ((-45.1, 10.4), (-33.2, 10.4), (-20.8, 10.4)):
        canot((k, 13.95, 17.55), l, 3.5, 3.0)
        for s in (-1, 1):
            x = k + s * l * 0.37
            for a, b, r in (((x, 12.3, 14.9), (x, 12.6, 20.4), 0.2), ((x, 12.6, 20.3), (x, 15.0, 20.75), 0.19),
                            ((x, 12.3, 16.0), (x, 14.6, 15.5), 0.13)):
                barre(a, b, r, 'blanc', 4)
            barre((x, 13.95, 20.5), (x, 13.95, 18.9), 0.05, 'noire')
    for x in (-39.2, -27.2):
        bloc(x - 0.22, x + 0.22, 15.0, B - 0.03, 14.9, 21.2, 'blanc', pas=(0, 0), densite=0.6)
    garde([(-51, 15.38, 14.9), (-14, 15.38, 14.9)])
    garde([(-5, 15.38, 15.3), (17.5, 15.38, 15.3)], h=1.0)
    for x in np.linspace(-5, 17.5, 6)[1:-1]:
        bloc(x - 0.16, x + 0.16, 15.1, B - 0.03, 15.3, 17.6, 'blanc', pas=(0, 0), densite=0.6)
    # Décrochement de l'arrière et château en retrait.
    quad((-54, RETRAIT, D0), (-54, B, D0), (-54, B, D3), (-54, RETRAIT, D3), (-1, 0, 0), 'blanc')
    Z = [D0, D1, LOGGIA[2], LOGGIA[3], D3]
    X = [FOND, LOGGIA[0], LOGGIA[1], -54]
    P = np.array([[(x, RETRAIT, z) for z in Z] for x in X], float)
    nappe(P, P[..., ::2], 'arriere-flanc', 'arriere-flanc', (0, 1, 0), (1, 4), trous=[[False] * 4,
          [False, False, True, False], [False] * 4])
    renfoncement(*LOGGIA, 2.2, RETRAIT, 'cloison-vitree', 'pont-bois')
    garde([(LOGGIA[0], RETRAIT - 0.06, LOGGIA[2]), (LOGGIA[1], RETRAIT - 0.06, LOGGIA[2])], h=1.0)
    for x in np.linspace(LOGGIA[0], LOGGIA[1], 7)[1:-1]:
        barre((x - 0.35, RETRAIT - 0.12, LOGGIA[2]), (x + 0.35, RETRAIT - 0.12, LOGGIA[3]), 0.13, 'blanc', 4)
    # Bossoir du canot de secours, grue à provisions sur le flanc.
    symetriser(n)
    renfoncement(*SECOURS, 3.6, B, 'cloison', 'pont-bois')
    canot((-9.8, 13.8, 16.6), 5.6, 2.2, 1.7, 'secours')
    barre((-12.3, 13.2, 14.9), (-12.3, 13.2, 19.6), 0.2, 'blanc', 10)
    barre((-12.3, 13.2, 19.6), (-9.8, 13.9, 20.4), 0.15, 'blanc', 8)
    barre((-9.8, 13.9, 20.4), (-9.8, 13.9, 17.4), 0.04, 'noire')
    garde([(-13, 15.38, 14.9), (-6.5, 15.38, 14.9)])
    terrasses()


def terrasses():
    """Arrière en terrasses : mur du fond, dalles, joues, escaliers."""
    y = RETRAIT
    P = np.array([[(FOND, a, z) for z in (D0, D1, D2, D3)] for a in (-y, -5.5, 5.5, y)], float)
    nappe(P, P[..., 1:], 'arriere-mur', 'arriere-mur', (-1, 0, 0), (3, 3))
    for z, x in ((D1, -88.9), (D2, -88.0)):
        bloc(x, FOND, -y - 0.4, y + 0.4, z - 0.4, z, 'blanc', 'pont-bois', dessous='blanc', densite=0.7)
        vitrage([(FOND, -y - 0.35, z), (x + 0.05, -y - 0.35, z), (x + 0.05, y + 0.35, z), (FOND, y + 0.35, z)], 1.1)
    n = len(NAPPES)
    for z0, z1, x0, x1 in ((D1, D2 - 0.4, -86.8, -85.9), (D2, D3 - 0.4, -86.2, -85.3)):
        c = lambda x: [(x, y - 0.12), (FOND, y - 0.12), (FOND, y), (x, y)]
        loft([(z0, c(x0)), (z1, c(x1))], 'blanc', pas=(0, 0), densite=0.6)
    for a, b, y0 in ((D0, D1, 9.4), (D1, D2, 7.6), (D2, D3, 9.4)):
        escalier((-86.3 - (b - a) * 0.28, y0 - 2.0, a), (-86.3 + (b - a) * 0.1 - 0.1, y0 + 1.6, b), 0.95)
    # Tables et bancs du pont arrière.
    for x, v in ((-89.5, 11.5), (-87.4, 12.3), (-89.8, 6.4), (-87.0, 3.6), (-90.2, 3.2)):
        meuble(x, v, D0)
    symetriser(n)


def meuble(x, y, z):
    """Table ronde et quatre sièges."""
    barre((x, y, z), (x, y, z + 0.7), 0.05, 'blanc', 6)
    barre((x, y, z + 0.7), (x, y, z + 0.76), 0.5, 'blanc', 12)
    for a in range(4):
        p = np.array([x + 0.85 * math.cos(a * 1.571 + 0.4), y + 0.85 * math.sin(a * 1.571 + 0.4), z])
        bloc(p[0] - 0.2, p[0] + 0.2, p[1] - 0.2, p[1] + 0.2, z, z + 0.44, 'siege', pas=(0, 0), densite=0.4)


# ---------------------------------------------------------------------------
# Ponts.


def ponts():
    # Plage avant : pavois, plat-bord, brise-lames.
    X = np.array([48, 54, 60, 66, 71.5, 75.5, 79, 82, 84.8, 87.2, 89.2, 90.8, 91.8])
    y = livet(X)
    pied = coque_en(X, PLAGE)[:, :2] - (0, 0.22)        # pied du pavois : il suit l'évasement de la coque
    pied[:, 1] = np.maximum(pied[:, 1], 0.0)
    haut = np.stack([X, np.maximum(y - 0.22, 0.0)], 1)
    dalle_pont(pied, PLAGE, 'plage', 'plage', 0.55)
    u = cumul(np.hypot(np.diff(X), np.diff(y)))
    nappe([[(*h, D0), (h[0], v, D0)] for h, v in zip(haut, y)], [[(a, 0), (a, 0.23)] for a in u], 'pavois-dessus',
          'blanc', (0, 0, 1), (2, 1), miroir=True)
    nappe([[(*p, PLAGE), (*h, D0)] for p, h in zip(pied, haut)], [[(a, 0), (a, 0.6)] for a in u],
          'pavois-dedans', 'blanc', (0, -1, 0), (2, 1), miroir=True)
    n = len(NAPPES)
    garde([(x, v - 0.1, D0) for x, v in zip(X[2:], y[2:])], h=0.85)
    barre((86.6, 0.02, PLAGE), (82.6, 7.4, PLAGE), 0.05, 'blanc', 4)
    P = np.array([[(86.8, 0, z), (82.6, 7.6, z)] for z in (PLAGE, PLAGE + 0.95)], float)
    for s in (1, -1):
        nappe(P + (0.04 * s, 0.02 * s, 0), [[(0, z), (8.7, z)] for z in (0, 0.95)], 'brise-lames', 'blanc',
              (0.87 * s, 0.48 * s, 0), (0, 0))
    for x, v, l, b, h in ((79.5, 7.0, 2.2, 1.6, 0.9), (76.5, 9.6, 1.4, 1.2, 0.7), (82.3, 2.6, 1.6, 1.6, 0.5)):
        bloc(x - l / 2, x + l / 2, v - b / 2, v + b / 2, PLAGE, PLAGE + h, 'coffre', pas=(0, 0), densite=0.7)
    for x, v in ((84.4, 4.6), (80.8, 5.0), (78.0, 11.0), (74.0, 12.2)):
        champignon(x, v, PLAGE)
    for x, v in ((88.2, 3.6), (83.0, 7.4), (77.0, 10.6)):
        bittes(x, v, PLAGE)
    # Pont arrière et coursives.
    symetriser(n)
    barre((88.6, 0, PLAGE), (88.6, 0, PLAGE + 5.6), 0.16, 'blanc', 12, pas=(1, 4), r2=0.1)
    barre((88.6, 0, PLAGE + 4.6), (88.6, 0, PLAGE + 4.7), 0.55, 'blanc', 12)
    barre((88.6, 0, PLAGE + 5.6), (88.6, 0, PLAGE + 6.0), 0.14, 'noire', 10)
    dalle_pont([(POUPE, 13.9), (-91.3, 14.8), (-89.8, 15.3), (-75, 15.4), (-54, B)], D0, 'pont-ar', 'pont-ar', 0.55)
    b = [(-54, B - 0.1), (-75, 15.3), (-89.7, 15.15), (-91.2, 14.7), (POUPE + 0.12, 13.8)]
    vitrage([(x, v, D0) for x, v in b] + [(x, -v, D0) for x, v in reversed(b)], 1.15)
    # Pont supérieur arrière (aire d'hélitreuillage), coursives au-dessus des canots.
    bloc(-86.8, -53.9, -14.3, 14.3, D3 - 0.35, D3, 'blanc', dessous='blanc', densite=0.7, faces=0.15)
    dalle_pont([(-86.8, 14.3), (-54, 14.3)], D3 + 0.01, 'helico', 'helico')
    dalle_pont([(-54, B), (-14, B)], D3 + 0.01, 'pont', 'pont-milieu', 0.6)
    vitrage([(-54, -14.2, D3), (-86.7, -14.2, D3), (-86.7, 14.2, D3), (-54, 14.2, D3)], 1.35)
    n = len(NAPPES)
    vitrage([(-54, 14.2, D3), (-53.95, B - 0.08, D3), (-14.1, B - 0.08, D3)], 1.35)
    vitrage([(-14, B - 0.08, D4), (49.8, B - 0.08, D4)], 1.35)
    quad((-14, 10.5, D3), (-14, B, D3), (-14, B, D4), (-14, 10.5, D4), (-1, 0, 0), 'blanc')
    for x in np.arange(-51, -57.1, -3.0):
        banc(x + 1.0, 12.9, D3)
    for x in np.arange(-48.5, -18, 6.0):
        banc(x, 11.6, D3)
    # Radeaux de survie en fûts, sur deux rangs, sous le pont soleil et devant la cheminée.
    for x in np.arange(-46.5, -20, 6.0):
        for k in range(2):
            radeau(x + 1.7 * k, 14.5, D3 + 0.52, 0.4, 1.5)
            barre((x + 1.7 * k, 14.1, D3 + 0.06), (x + 1.7 * k, 14.9, D3 + 0.06), 0.09, 'blanc', 4)
    for x in np.arange(23.0, 47.0, 1.9):
        for z in (0.5, 1.3):
            radeau(x, 13.6, D4 + z, 0.4, 1.5)
    for z in (0.08, 0.9):
        barre((22.0, 13.3, D4 + z), (46.6, 13.3, D4 + z), 0.05, 'blanc', 4)
        barre((22.0, 13.9, D4 + z), (46.6, 13.9, D4 + z), 0.05, 'blanc', 4)
    for x in (-12.0, -8.5, -5.0, 8.0, 11.5, 15.0, 18.5):
        for v in (9.6, 12.6):
            banc(x, v, D4)
    escalier((-15.6, 13.6, D3), (-11.4, 13.6, D4), 1.1)
    symetriser(n)
    dalle_pont([(-14, B), (50.5, B)], D4 + 0.01, 'pont-soleil', 'pont-soleil', 0.6)


def banc(x, y, z):
    bloc(x - 0.9, x + 0.9, y - 0.22, y + 0.22, z + 0.34, z + 0.44, 'bois', dessous='bois', pas=(0, 0), densite=0.5)
    for k in (-0.7, 0.7):
        bloc(x + k - 0.05, x + k + 0.05, y - 0.2, y + 0.2, z, z + 0.34, 'blanc', pas=(0, 0), densite=0.4)
    bloc(x - 0.9, x + 0.9, y - 0.27, y - 0.21, z + 0.5, z + 0.85, 'bois', dessous='bois', pas=(0, 0), densite=0.5)


# ---------------------------------------------------------------------------
# Superstructures : passerelle, roufs, cheminée, mâture.


def contour_passerelle(e, arriere=50.0):
    """Contour direct vu de dessus. Pans : 0 aileron tribord, 1 à 14 le front, 15 aileron bâbord, 16 arrière."""
    a = np.radians(np.linspace(-90, 90, 15))
    f = lambda v: np.sign(v) * np.abs(v) ** 0.95
    return [(arriere, -16.6 - e)] + [(57 + (23.0 + e) * f(math.cos(k)) if abs(k) < 1.57 else 57.0,
                                      (16.6 + e) * f(math.sin(k))) for k in a] + [(arriere, 16.6 + e)]


def passerelle():
    c = contour_passerelle
    loft([(26.0, c(-1.5)), (26.7, c(0.0)), (29.35, c(0.6)), (29.5, c(1.1)), (30.5, c(1.15)), (30.75, c(0.8))],
         'passerelle', dessous='blanc', plan='passerelle', pas=(1, 2), faces=0.15)
    dalle_pont(c(0.8)[:7:-1], 30.75, 'pont', 'pont-passerelle', 0.6)
    garde([(x, y, 30.75) for x, y in c(0.3)[1:-1]], h=1.05)
    n = len(NAPPES)
    garde([(57, 16.8, 30.75), (50.2, 16.8, 30.75), (50.2, 10.6, 30.75)], h=1.05)
    for x, y in ((63.5, 12.6), (66.0, 11.4), (56.5, 14.2)):
        champignon(x, y, 30.75)
    bloc(54.6, 56.4, 12.2, 13.8, 30.75, 31.9, 'coffre', pas=(0, 0), densite=0.7)
    barre((71.0, 9.5, 30.75), (71.0, 9.5, 32.4), 0.07, 'blanc', 8)          # projecteurs
    barre((70.75, 9.5, 32.6), (71.3, 9.5, 32.6), 0.32, 'pied', 12)
    symetriser(n)
    bloc(66.5, 71.5, -2.6, 2.6, 30.75, 31.7, 'coffre', 'toit', densite=0.8)
    barre((74.5, 0, 30.75), (74.5, 0, 34.0), 0.12, 'blanc', 10)             # radar de proue
    bloc(74.3, 74.7, -1.9, 1.9, 34.05, 34.35, 'clair', dessous='clair', pas=(0, 0), densite=0.6)


def roufs():
    # Rouf des cabines et du mât, à l'avant.
    r = [(16, -10.5), (52, -10.5), (56, -7.5), (56, 7.5), (52, 10.5), (16, 10.5)]
    loft([(D4, r), (32.2, r)], 'rouf-av', 'toit', faces=0.65)
    n = len(NAPPES)
    vitrage([(16.1, 0, 32.2), (16.1, 10.4, 32.2), (33.0, 10.4, 32.2)], 1.2)
    garde([(33.0, 10.4, 32.2), (52, 10.4, 32.2), (55.9, 7.4, 32.2), (55.9, 0, 32.2)])
    for x in (20, 24, 28, 32):                          # verrières du toit
        c = lambda e: rectangle(x + e, x + 3.2 - e, 2.0 + e, 8.4 - e)
        loft([(32.2, c(0)), (32.6, c(0)), (33.2, c(0.9))], 'verriere', 'verriere', densite=0.8)
    for x, y in ((50.5, 3.2), (50.5, 7.4), (47.0, 8.2), (36.5, 8.6)):
        champignon(x, y, 32.2, 0.4, 1.1)
    bloc(35.0, 38.6, 4.6, 7.4, 32.2, 34.0, 'clim', 'toit', densite=0.8)
    escalier((12.0, 6.0, D4), (15.9, 6.0, 32.2), 1.1)
    symetriser(n)
    # Salon et locaux techniques sous la cheminée.
    loft([(D3, rectangle(-60, -14, -10.5, 10.5)), (D4, rectangle(-60, -14, -10.5, 10.5))], 'rouf-ar', plan='rouf-ar')
    bloc(-60.6, -13.9, -11.2, 11.2, D4 - 0.3, D4, 'blanc', dessous='blanc', densite=0.7, faces=0.1)
    dalle_pont([(-60.6, 11.2), (-13.9, 11.2)], D4 + 0.01, 'pont', 'terrasse', 0.6)
    vitrage([(-14, -11.1, D4), (-60.5, -11.1, D4), (-60.5, 11.1, D4), (-14, 11.1, D4)], 1.35)
    c = lambda e: [(-15.5, -7.8), (5.6 - e, -7.8), (8.0 - e, -5.4), (8.0 - e, 5.4), (5.6 - e, 7.8), (-15.5, 7.8)]
    loft([(D4, c(0)), (31.4, c(0.6)), (33.6, c(5.2))], 'rouf-milieu', 'toit', reel=True, faces=0.65)
    loft([(D4, rectangle(-55.4, -15.4, -8.9, 8.9)), (32.2, rectangle(-55.4, -15.4, -8.9, 8.9))], 'rouf-cheminee',
         'toit',
         faces=0.4)
    garde([(-55.3, -8.8, 32.2), (-55.3, 8.8, 32.2)])
    n = len(NAPPES)
    garde([(-14.9, 7.6, 33.6), (0.0, 7.6, 33.6), (2.6, 5.2, 33.6), (2.6, 0, 33.6)])
    for x in (-52, -44, -36, -28):
        bloc(x, x + 3.0, 9.0, 10.2, D4, D4 + 1.7, 'clim', 'toit', densite=0.7)
    escalier((-58.4, 6.5, D4), (-55.5, 6.5, 32.2), 1.0)
    escalier((-63.6, 8.5, D3), (-60.6, 8.5, D4), 1.1)
    symetriser(n)
    for x, y, z, r, p in ((-3.0, -3.2, 38.6, 1.35, 33.6), (-3.0, 3.4, 38.6, 1.35, 33.6), (-8.4, 0.0, 36.0, 0.9, 33.6),
                          (-12.6, 4.4, 35.4, 0.8, 33.6), (-12.6, -4.4, 35.4, 0.8, 33.6), (35.4, 0.0, 35.0, 1.0, 32.2),
                          (52.6, 4.6, 34.0, 0.7, 32.2), (52.6, -4.6, 34.0, 0.7, 32.2)):
        dome(x, y, z, r, p)


def cheminee():
    """Cheminée carénée de lames horizontales, noyau sombre, conduits."""
    def c(z, d=0.0):
        k = (z - 32.2)
        x0, x1, y = -53.4 + d, -17.4 - 0.3 * k - d, 8.5 - 0.05 * k - d
        return np.array([(x0 + 1.2, -y), (x1 - 5.0, -y), (x1 - 1.2, -y + 2.6), (x1, -y + 5.4), (x1, y - 5.4),
                         (x1 - 1.2, y - 2.6), (x1 - 5.0, y), (x0 + 1.2, y), (x0, y - 1.2), (x0, -y + 1.2)])
    loft([(32.2, c(32.2)), (34.5, c(34.5))], 'cheminee', 'noir', plan='cheminee', faces=0.1)
    loft([(34.5, c(34.5, 0.75)), (43.9, c(43.9, 0.75))], 'noyau', 'noir', densite=0.4, faces=0.3)
    for z in np.arange(34.75, 44.4, 0.8):
        h = 0.44 if z < 44.1 else 0.8
        a, b = c(z), c(z + h)
        A = []
        for p, w in ((a, 0), (b, 0), (b, 1), (a, 1)):
            m = p.mean(axis=0)
            e = p - m
            A.append(np.c_[m + e * (1 - w * 0.12 / np.abs(e).max(axis=0)), np.full(len(p), z + (h if p is b else 0))])
        A = np.array(A + A[:1])
        A = np.concatenate([A, A[:, :1]], axis=1).transpose(1, 0, 2)
        L = cumul(np.linalg.norm(np.diff(A[:, 0], axis=0), axis=1))
        nappe(A, [[(l, v) for v in (0, h, h + 0.12, 2 * h + 0.12, 2 * h + 0.24)] for l in L], plan_neuf('lame'), 'lame',
              A[:, :4].mean(axis=1), (1, 1), densite=0.55)
    for i in range(10):         # montants, derrière les lames
        for t in (0.0, 0.5):
            p, q = c(34.5, 0.3), c(45.0, 0.3)
            j = (i + 1) % 10
            if np.linalg.norm(p[j] - p[i]) < 5 and t:
                continue
            a, b = p[i] + (p[j] - p[i]) * t, q[i] + (q[j] - q[i]) * t
            barre((*a, 34.5), (*b, 45.0), 0.13, 'blanc', 4)
    for x, y, r, h in ((-28.5, 0.0, 1.15, 46.9), (-41.0, 0.0, 1.15, 46.9), (-34.5, 2.6, 0.5, 46.0),
                       (-34.5, -2.6, 0.5, 46.0),
                       (-46.0, 3.4, 0.4, 45.8)):
        barre((x, y, 43.8), (x, y, h), r, 'conduit', 16, pas=(1, 3))
        barre((x, y, h), (x, y, h + 0.02), r * 0.8, 'suie', 16)


def mature():
    loft([(32.2, rectangle(37.4, 46.4, -2.6, 2.6)), (35.4, rectangle(38.6, 44.8, -1.9, 1.9)),
          (39.0, rectangle(39.4, 43.0, -1.2, 1.2))], 'mat', 'blanc')
    h = [(38.2, -1.6), (41.0, -3.4), (45.0, -3.4), (48.6, -1.2), (48.6, 1.2), (45.0, 3.4), (41.0, 3.4), (38.2, 1.6)]
    loft([(38.4, [(41.2 + (a - 41.2) * 0.55, b * 0.5) for a, b in h]), (38.95, h), (39.15, h)], 'blanc', 'toit',
         dessous='blanc', densite=0.8)
    garde([(a, b, 39.15) for a, b in h], h=1.0, ferme=True)
    # Radars de navigation.
    for x, z, l in ((47.6, 40.3, 2.0), (43.6, 42.2, 1.5)):
        barre((x, 0, 39.15), (x, 0, z), 0.18, 'blanc', 10)
        bloc(x - 0.2, x + 0.2, -l, l, z, z + 0.3, 'clair', dessous='clair', pas=(0, 0), densite=0.6)
    # Mât supérieur en treillis.
    p = [(40.0, -0.7), (41.4, -0.7), (41.4, 0.7), (40.0, 0.7)]
    for a, b in p:
        barre((a, b, 39.1), (a, b, 46.4), 0.07, 'blanc', 4)
    for i, z in enumerate(np.arange(39.6, 46.5, 0.85)):
        for (a, b), (c, d) in zip(p, p[1:] + p[:1]):
            barre((a, b, z), (c, d, z), 0.035, 'blanc')
            barre((a, b, z), (c, d, z + 0.85), 0.03, 'blanc')
    for z, l in ((41.6, 3.2), (44.0, 2.6), (46.0, 1.9)):
        barre((40.7, -l, z), (40.7, l, z), 0.08, 'blanc', 6)
        for s in (-1, 1):
            barre((40.7, s * l, z - 0.5), (40.7, s * l, z + 1.1), 0.045, 'blanc', 6)
            barre((40.7, s * l * 0.6, z), (40.7, s * l * 0.6, z + 0.35), 0.11, 'noire', 8)
    bloc(39.9, 41.5, -0.8, 0.8, 46.4, 46.5, 'blanc', dessous='blanc', pas=(0, 0), densite=0.5)
    barre((40.7, 0, 46.5), (40.7, 0, 48.6), 0.05, 'blanc', 6, r2=0.02)
    for s in (-1, 1):
        for k in (1.4, 2.6):
            barre((40.7, s * k, 44.0), (37.0, s * (k + 3.0), 32.3), 0.018, 'noire')
    for x, y, z, l in ((54.6, 7.0, 32.2, 6.0), (54.6, -7.0, 32.2, 6.0), (17.0, -10.0, 32.2, 5.0),
                       (17.0, 10.0, 32.2, 5.0),
                       (62.0, 15.6, 30.75, 4.0), (62.0, -15.6, 30.75, 4.0)):
        barre((x, y, z), (x, y, z + l), 0.05, 'blanc', 4, r2=0.02)


# ---------------------------------------------------------------------------
# Peinture.


def peindre_coque(q, flou):
    x, y, z = q.T
    t = Toile(len(q), BLANC, flou)
    toles_soudees(t, x, z, 401)
    vieillir(t, q, 403, 0.7)
    coulures(t, x, z, 411, 0.6, ou=np.clip((90 - x) / 14, 0.2, 1))
    # Liserés, rangée de hublots, plages de manœuvre.
    t.trait(np.where((x > 29) | (x < -68), z - 11.1, 9.0), BLEU, l=0.13, force=0.95)
    hublots(t, x, z, -82.0, 55.0, 13.1, 3.0, 0.36)
    for k in np.arange(61.5, 84, 2.75):
        ouverture(t, boite(x, z, k, k + 1.95, 12.5, 13.75, 0.6), 'trou', x, z)
    for k in (-90.9, -88.9):
        ouverture(t, boite(x, z, k, k + 1.5, 12.3, 13.7, 0.6), 'trou', x, z)
    for a, b in ((-86.8, -85.2), (-84.9, -83.3), (-31.5, -29.9), (-29.6, -28.0), (1.2, 2.8), (3.1, 4.7)):
        ouverture(t, boite(x, z, a, b, 12.0, 14.2, 0.05), 'grille', x * 1.7, z)
    # Portes de bordé : pilote, soutage, vivres.
    for a, b, c, d in ((-38.0, -35.4, 3.8, 6.6), (6.0, 7.6, 3.6, 5.9), (22.0, 25.4, 4.2, 7.4),
                       (-62.0, -60.6, 3.6, 5.8)):
        t.pose(boite(x, z, a, b, c, d, 0.15), BLANC * 0.93, 0.8)
        t.trait(boite(x, z, a, b, c, d, 0.15), JOINT, l=0.04, force=0.75)
    # Écubier et sa rouille ; coulures des évacuations.
    t.pose(boite(x, z, 66.1, 69.3, 4.4, 7.3, 0.1), BLEU * 0.7)
    t.trait(boite(x, z, 66.1, 69.3, 4.4, 7.3, 0.1), GRIS * 0.7, l=0.07, force=0.8)
    rouiller(t, np.exp(-((x - 67.7) / 0.9) ** 2) * np.clip((4.6 - z) * 2, 0, 1)
             * np.clip(0.5 + bruit(np.stack([x * 4, z * 0.35, 0 * x], 1), 17), 0, 1) * 0.6)
    for k, a in enumerate(np.arange(-86, 78, 9.7)):
        b, c = a + 3 * math.sin(k * 2.3), 3.8 + 5.5 * ((k * 0.37) % 1)
        t.pose(np.hypot(x - b, z - c) - 0.14, SOMBRE)
        t.eclat(-0.16 * np.exp(-((x - b) / 0.16) ** 2) * np.clip((c - z) * 3, 0, 1) * np.clip(1 - (c - z) / 4, 0, 1))
        rouiller(t, 0.4 * np.exp(-((x - b) / 0.1) ** 2) * np.clip((c - z) * 3, 0, 1) * np.clip(1 - (c - z) / 2, 0, 1))
    t.pose(z - 3.0 + 2.0 * np.clip((x - 16) / 4, 0, 1), BLEU)
    flotter(t, x, z)
    # Symboles : propulseurs d'étrave, bulbe, échelles de tirant d'eau.
    for a in (70.5, 73.6):
        d = np.hypot(x - a, z - 2.2)
        t.trait(d - 0.5, BLEU, l=0.06, force=0.9)
        t.pose(np.maximum(np.minimum(np.abs(x - a), np.abs(z - 2.2)) - 0.07, d - 0.5), BLEU)
    for a in (-80.0, 0.0, 74.8):
        k = np.abs(x - a) - 0.16
        t.pose(np.maximum(k, np.abs((z / 0.4) % 1 - 0.5) * 0.4 - 0.09 + np.where((z > 0.4) & (z < 5.6), 0, 9)),
               BLANC if a < 16 else BLEU, 0.8)
    return t.c


def peindre_flanc(q, flou):
    s, z, _ = q.T
    t = Toile(len(q), BLANC, flou)
    p = np.stack([s, z, 0 * s], 1)
    toles_soudees(t, s, z, 431, 3.6)
    vieillir(t, p, 433, 0.6)
    coulures(t, s, z, 441, 0.45)
    # Bandeau bleu, de l'avant aux embarcations.
    t.pose(np.where(s > -6.4, np.abs(z - 19.8) - 1.5, 9.0), BLEU)
    t.eclat(np.where((s > -6.4) & (np.abs(z - 19.8) < 1.5), 0.12 * bruit(p * 0.7, 435), 0))
    for a, b, c, d, l in ((-4.6, 6.0, 18.95, 20.65, 1.3), (8.4, 19.5, 18.95, 20.65, 1.3), (31, 53, 18.95, 20.65, 1.5),
                          (62, BOUT + 9, 18.95, 20.65, 1.5), (30, 55, 15.3, 17.3, 1.4), (-4.6, 19.5, 22.6, 24.7, 1.4),
                          (-12.6, 19.5, 26.1, 28.2, 1.4), (21.5, 24.8, 15.4, 17.3, 1.1)):
        bandeau(t, s, z, a, b, c, d, l)
    # Façade vitrée de l'atrium.
    bandeau(t, s, z, -12.8, -6.7, 15.0, 24.8, 1.52)
    for k in np.arange(16.6, 24.5, 1.62):
        t.trait(np.where((s > -12.8) & (s < -6.7), z - k, 9.0), CLAIR, l=0.07, force=0.9)
    # Fenêtres au-dessus des canots, hublots des cabines.
    for a in np.arange(-49.2, -15, 4.35):
        bandeau(t, s, z, a, a + 1.7, 22.5, 24.4, 0.9, 0.15)
    hublots(t, s, z, 23.0, BOUT + 9, 24.2, 2.7)
    hublots(t, s, z, 23.0, BOUT + 9, 22.4, 2.7)
    hublots(t, s, z, 22.5, 49.0, 27.2, 2.7)
    hublots(t, s, z, 59.0, BOUT + 9, 16.4, 2.5, 0.32)
    # De loin, les creux sont peints.
    for a, b, c, d in (CANOTS, PROMENADE):
        t.pose(boite(s, z, a, b, c, d), SOMBRE * 1.6)
    for a, l in ((-45.1, 10.4), (-33.2, 10.4), (-20.8, 10.4)):
        t.pose(boite(s, z, a - l / 2, a + l / 2, 16.2, 17.5, 0.6), BLANC)
        t.pose(boite(s, z, a - l / 2, a + l / 2, 17.4, 19.0, 0.6), np.array((214, 84, 30)) / 255)
    return t.c


def peindre_arriere_flanc(q, flou):
    x, _, z = q.T
    t = Toile(len(q), BLANC, flou)
    toles_soudees(t, x, z, 451, 3.6)
    vieillir(t, q, 453, 0.7)
    coulures(t, x, z, 457, 0.5)
    hublots(t, x, z, -81.5, -57.5, 16.5, 2.6)
    bandeau(t, x, z, -81.8, -57.0, 18.6, 20.7, 1.45)
    t.pose(boite(x, z, *LOGGIA), SOMBRE * 1.6)
    return t.c


def peindre_arriere_mur(q, flou):
    _, y, z = q.T
    t = Toile(len(q), BLANC, flou)
    toles_soudees(t, y, z, 461, 3.6)
    vieillir(t, q, 463, 0.7)
    for c in (D0, D1, D2):
        bandeau(t, y, z, -4.9, 4.9, c + 0.25, c + 2.7, 1.2)
        a = np.abs(y)
        if c != D0:
            bandeau(t, a, z, 5.9, 7.7 if c == D2 else 9.0, c + 0.25, c + 2.7, 1.1)
        else:
            hublots(t, a, z, 6.6, 9.4, c + 1.7, 1.4)
        porte_blanche(t, a, z, 11.4, c)
        t.eclat(-0.18 * np.clip((z - c - 2.4) / 0.8, 0, 1) * (z < c + 3.3))
    return t.c


def peindre_tableau(q, flou):
    _, y, z = q.T
    t = Toile(len(q), BLANC, flou)
    toles_soudees(t, y, z, 471)
    vieillir(t, q, 473)
    coulures(t, y, z, 477, 0.8)
    t.trait(np.where((y < -9.6) | (y > 6.2), z - 11.1, 9.0), BLEU, l=0.13, force=0.95)
    for a, b in ((7.0, 8.6), (9.0, 11.6), (12.1, 13.3), (-11.6, -9.6), (-13.4, -12.0)):
        ouverture(t, boite(y, z, a, b, 12.0, 13.5, 0.6), 'trou', y, z)
    e = boite(y, z, -6.4, 2.7, 10.2, 13.4, 0.02)
    t.trait(e - 0.14, GRIS, l=0.12, force=0.7)
    t.pose(e, SOMBRE)
    t.trait(boite(y, z, -8.8, 5.4, 1.7, 10.3, 0.1), JOINT, l=0.12, force=0.8)
    t.pose(z - 2.4, BLEU)
    flotter(t, y, z)
    return t.c


def peindre_rampe(q, flou):
    a, z, k = q.T
    t = Toile(len(q), np.array((206, 200, 184)) / 255, flou)
    p = np.stack([a, z, 0 * a], 1)
    t.eclat(0.06 * bruit(p * 0.6, 481) + 0.04 * bruit(p * 4, 482))
    t.trait((a / 1.94 - np.round(a / 1.94)) * 1.94, l=0.03, force=0.5)
    coulures(t, a, z, 483, 1.6)
    n = np.clip(bruit(np.stack([a * 1.6, z * 0.5, 0 * a], 1), 485) - 0.25, 0, 1)
    rouiller(t, n * 0.9)
    return t.c


def peindre_cloison(vitree):
    """Fond d'un creux du flanc : cloison blanche, portes et hublots, ou baies continues."""
    def f(q, flou):
        x, _, z = q.T
        t = Toile(len(q), BLANC * 0.95, flou)
        toles_soudees(t, x, z, 491, 3.1)
        vieillir(t, q, 493, 0.8)
        z0 = z.min()
        if vitree:
            bandeau(t, x, z, x.min() - 1, x.max() + 1, z0 + 0.35, z0 + 2.05, 1.5)
        else:
            for a in np.arange(-49.5, -7, 6.1):
                porte_blanche(t, x, z, a, z0)
                hublots(t, x, z, a + 2.2, a + 5.0, z0 + 1.75, 1.4, 0.3)
            hublots(t, x, z, -50, -7.5, z0 + 5.0, 3.05, 0.3)
            for a in np.arange(-47, -8, 12.2):
                t.pose(boite(x, z, a, a + 0.6, z0 + 0.9, z0 + 1.7, 0.05), ROUGE_FR * 0.9)
        return t.c
    return f


def peindre_helico(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), 0, flou)
    t.c = peindre_pont(PONT, 501)(q, flou)
    a, b = x + 72.5, y
    d = np.hypot(a, b)
    jaune = np.array((206, 170, 62)) / 255
    g = np.arctan2(b, a) * 180 / math.pi
    u = 0.55 + 0.35 * bruit(q * 2.0, 507)
    t.pose(d - 6.0, np.array((112, 116, 92)) / 255, 0.55)
    t.trait(d - 6.0, jaune, l=0.24, force=0.9)
    t.trait(np.where((g / 15) % 1 < 0.6, d - 9.6, 9.0), BLANC, l=0.14, force=0.85)
    for e in (boite(a, b, -2.0, 2.0, -1.55, -1.0), boite(a, b, -2.0, 2.0, 1.0, 1.55),
              boite(a, b, -0.28, 0.28, -1.2, 1.2)):
        t.pose(e, BLANC, 0.92)
    t.eclat(-0.12 * np.clip(u - 0.5, 0, 1))
    # Bande de rive.
    t.trait(np.maximum(np.abs(y) - 13.5, -86.0 - x), jaune, l=0.07, force=0.7)
    return t.c


def peindre_verriere(q, flou):
    a, z, k = q.T
    t = Toile(len(q), VITRE * 1.5, flou)
    t.eclat(0.35 * bruit(q * 0.5, 531))
    t.pose(np.abs((a / 0.8 + 0.5) % 1 - 0.5) * 0.8 - 0.05, BLANC)
    t.pose(np.abs((np.where(z > 30, z, 0) / 0.8 + 0.5) % 1 - 0.5) * 0.8 - 0.04, BLANC, 0.6)
    return t.c


def peindre_cheminee(q, flou):
    a, z, k = q.T
    t = Toile(len(q), BLEU, flou)
    p = np.stack([a + np.floor(k / 1000) * 31.7, z, 0 * a], 1)
    t.eclat(0.1 * bruit(p * 0.6, 541) + 0.05 * bruit(p * 4, 542))
    t.pose(z - 32.36, BLANC)
    t.pose(34.32 - z, BLANC)
    coulures(t, p[:, 0], z, 543, 0.8)
    return t.c


def peindre_noyau(q, flou):
    a, z, k = q.T
    t = Toile(len(q), np.array((58, 60, 62)) / 255, flou)
    t.eclat(0.2 * bruit(np.stack([a, z, k], 1) * 0.5, 551))
    t.trait((a / 2.4 - np.round(a / 2.4)) * 2.4, NOIR, l=0.1, force=0.7)
    return t.c


def peindre_lame(q, flou):
    x, y, z = q.T
    t = Toile(len(q), BLANC, flou)
    t.eclat(0.05 * bruit(q * 0.8, 561) + 0.03 * bruit(q * 5, 562))
    # Suie : plus dense vers le haut et l'arrière.
    k = np.clip((z - 39) / 7, 0, 1) * np.clip(0.55 + bruit(q * 0.35, 563), 0, 1) + 0.3 * np.clip((z - 44) / 1.5, 0, 1)
    t.c += (np.array((70, 70, 70), np.float32) / 255 - t.c) * np.clip(0.55 * k, 0, 0.7)[:, None].astype(np.float32)
    rouiller(t, np.clip(bruit(q * np.array((1.6, 1.6, 0.4)), 565) - 0.6, 0, 1) * 0.8)
    return t.c


def cote_a_cote(pans, a0, a1, pas, larg, z0, z1, sorte='vitre'):
    """Fenêtres régulières d'un rouf, pour `murs`."""
    return [(sorte, p, a, a + larg, z0, z1) for p in pans for a in np.arange(a0, a1, pas)]


FRONT = tuple(range(16))
PEINTRES = pieces_communes(701) | {
    'coque': peindre_coque, 'carene': gris(CARENE, 703, 2.0), 'flanc': peindre_flanc, 'tableau': peindre_tableau,
    'arriere-flanc': peindre_arriere_flanc, 'arriere-mur': peindre_arriere_mur, 'rampe': peindre_rampe,
    'rampe-bord': gris(np.array((192, 184, 164)) / 255, 705, 2.0), 'garage': peindre_garage(POUPE),
    'ceinture': gris(BLEU * 0.9, 707, 1.6), 'ancre': gris(SOMBRE * 1.5, 709, 2.0),
    'cloison': peindre_cloison(False), 'cloison-vitree': peindre_cloison(True),
    'plage': peindre_pont(PONT * 0.95, 511), 'pont': peindre_pont(PONT, 513), 'pont-ar': peindre_pont(PONT, 515),
    'pont-bois': peindre_pont(BOIS, 517, True), 'pont-soleil': peindre_pont(BOIS * 1.04, 519, True),
    'helico': peindre_helico, 'toit': peindre_toit, 'verriere': peindre_verriere, 'vitrage': peindre_vitrage,
    'blanc': gris(BLANC, 711), 'barre': gris(BLANC * 0.96, 712), 'coffre': peindre_coffre,
    'siege': gris(np.array((70, 96, 120)) / 255, 715),
    'bois': gris(BOIS * 0.95, 717, 1.6), 'canot': peindre_canot(BLANC), 'secours': peindre_canot(NOIR * 1.6),
    'cheminee': peindre_cheminee, 'noyau': peindre_noyau, 'lame': peindre_lame, 'conduit': gris(METAL * 0.95, 719, 2.0),
    'suie': gris(NOIR * 0.6, 721), 'mat': murs(723, [('grille', 0, 2.0, 5.0, 33.0, 34.4)], BLANC, force=0.7),
    'passerelle': murs(601, [('porte', 16, 14.0, 15.0, 26.9, 29.0), ('porte', 16, 20.0, 21.0, 26.9, 29.0)], BLANC,
                       vitres=[(FRONT, 27.15, 29.15, 1.25), ((16,), 27.6, 29.1, 1.6)], force=0.6, toles_=9.0),
    'rouf-av': murs(611, cote_a_cote((0, 4), 4.0, 33.0, 3.0, 1.3, 30.0, 31.3) + cote_a_cote((5,), 2.0, 19.0, 2.6, 1.8,
                                                                                         29.4, 31.4), BLANC,
                    portes=[(0, [(1.2, D4), (17.8, D4)]), (4, [(1.6, D4), (18.4, D4)])], force=0.7, toles_=3.4),
    'rouf-ar': murs(621, cote_a_cote((0, 2), 3.6, 44.0, 3.4, 2.4, 26.1, 28.0) + cote_a_cote((1, 3), 1.0, 20.0, 2.4, 1.9,
                                                                                         25.7, 28.1), BLANC,
                    portes=[(0, [(1.6, D3), (45.0, D3)]), (2, [(1.6, D3), (45.0, D3)])], force=0.7, toles_=3.6),
    'rouf-milieu': murs(631, [('grille', 0, 2.0, 6.0, 29.6, 31.0), ('grille', 4, 13.0, 17.0, 29.6, 31.0)], BLANC,
                        portes=[(0, [(8.0, D4)]), (4, [(8.0, D4)])], vitres=[((1, 2, 3), 29.3, 31.0, 1.5)], force=0.8,
                        toles_=2.6),
    'rouf-cheminee': murs(641, [('grille', p, a, a + 3.2, 29.4, 31.6) for p in (0, 2) for a in (4.0, 12.0, 20.0, 28.0)]
                          + [('grille', 3, 4.0, 7.4, 29.4, 31.6), ('grille', 3, 10.4, 13.8, 29.4, 31.6)], BLANC,
                          portes=[(0, [(9.0, D4), (25.0, D4)]), (2, [(9.0, D4), (25.0, D4)]), (3, [(8.4, D4)])],
                          toles_=3.4),
    'clim': murs(651, [('grille', p, 0.3, 2.6, D4 + 0.3, D4 + 1.4) for p in (0, 2)], BLANC * 0.92, toles_=4.0),
}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Mâture et passerelle d'abord : les petites pièces y prennent leur ombrage, à découvert.
    mature(); passerelle(); roufs(); cheminee(); ponts(); chateau(); tableau(); coque()
    modele('ferry', NAVIRE, (1.0, 0.0, 0.0), PEINTRES, SORTIE, ombre=4.0)


main()

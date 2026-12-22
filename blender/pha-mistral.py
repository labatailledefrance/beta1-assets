# PHA classe Mistral (E-01) -> modeles/vehicules/pha-mistral.p24v, format de militaires.py.
#
# Modélisé par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers. Cotes
# publiques : 199 m de long, 32 m de large, 6,3 m de tirant d'eau ; le reste (pont
# d'envol à 22 m de l'eau, spots, ascenseurs, îlot, ouvertures) est relevé sur un
# profil à l'échelle et sur des photographies (approché, à vérifier). Marques du
# Mistral (L9013), communes aux trois navires.
#
# Construction et peinture : nappes.py. Repère : mètres, +X avant, +Y gauche (bâbord),
# +Z haut, origine à la flottaison, au milieu de la coque. Le pont d'envol est plat :
# sa hauteur et ses spots sont ceux du catalogue (mod base, navires/pha-mistral.toml).
#
# blender -b --factory-startup -P blender/pha-mistral.py -- <racine> <sortie>
# (<racine> n'est pas lue.)
import bpy, sys, os, math
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nappes import *

_RACINE, SORTIE = sys.argv[sys.argv.index('--') + 1:][:2]

PONT = 22.0                 # pont d'envol
POUPE, PROUE = -99.5, 99.5
GENOU = 8.6                 # arête de la coque, au-dessous de laquelle elle se resserre
LISSE = 25.2                # toit du premier niveau de l'îlot
SPOTS = [(84.0, 0.0), (53.0, 7.0), (22.0, 7.0), (-9.0, 7.0), (-40.0, 7.0), (-72.0, 0.0)]
BABORD, TRIBORD = 1, -1

# ---------------------------------------------------------------------------
# Formes simples.

ICI = [0]


def plan_neuf(nom):
    ICI[0] += 1
    return f'{nom}-{ICI[0]}'


def quad(a, b, c, d, sens, sorte, pas=(1, 1), densite=1.0, plan=None, q=None):
    """Rectangle a, b, c, d (tour du bord), vu du côté de `sens`."""
    a, b, c, d = (np.asarray(x, float) for x in (a, b, c, d))
    l, h = np.linalg.norm(b - a), np.linalg.norm(d - a)
    nappe([[a, b], [d, c]], [[(0, 0), (l, 0)], [(0, h), (l, h)]], plan or plan_neuf(sorte), sorte, sens, pas, q=q,
          densite=densite)


def loft(niveaux, sorte, toit=None, dessous=None, pas=(1, 1), densite=1.0, plan=None):
    """Volume à pans : `niveaux` = [(z, contour)], contours convexes de mêmes sommets, dans le
    sens direct vu de dessus. Peinture des murs : q = (abscisse sur le pan, z, 1000 × pan +
    longueur du pan). `toit`, `dessous` : sorte de la face du haut, du bas (aucune : ouverte)."""
    plan = plan or plan_neuf(sorte)
    Z = [z for z, _ in niveaux]
    C = [np.asarray(c, float) for _, c in niveaux]
    n = len(C[0])
    L = np.array([[np.linalg.norm(c[(k + 1) % n] - c[k]) for k in range(n)] for c in C]).max(axis=0)
    A, Q, U = [], [], []
    v = cumul([math.hypot(Z[i + 1] - Z[i], np.abs(C[i + 1] - C[i]).max()) for i in range(len(Z) - 1)])
    depart = cumul(L)
    for i, (z, c) in enumerate(zip(Z, C)):
        a, q, u = [], [], []
        for k in range(n):
            for t, p in ((0, c[k]), (1, c[(k + 1) % n])):
                a.append((p[0], p[1], z)); q.append((t * L[k], z, 1000 * k + L[k])); u.append((depart[k] + t * L[k],
                    v[i]))
        A.append(a); Q.append(q); U.append(u)
    A = np.array(A)
    nappe(A, U, plan, sorte, A.mean(axis=1), pas, q=np.array(Q), densite=densite)
    for face, i, s in ((toit, -1, 1), (dessous, 0, -1)):
        if face:
            c = C[i]
            t = np.concatenate([c, c[:1]])
            P = np.stack([np.concatenate([np.full((n + 1, 1), x) for x in c.mean(axis=0)], axis=1), t])
            z = np.full(P.shape[:2] + (1,), Z[i])
            nappe(np.concatenate([P, z], axis=2), P, plan + f'-{face}{i}', face, (0, 0, s),
                  (1, 1) if pas[0] else (0, 0),
                  densite=densite)


def rectangle(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def bloc(x0, x1, y0, y1, z0, z1, sorte, toit=None, **k):
    """Boîte ; pans : 0 vers -y (tribord), 1 avant, 2 bâbord, 3 arrière."""
    loft([(z0, rectangle(x0, x1, y0, y1)), (z1, rectangle(x0, x1, y0, y1))], sorte, toit or sorte, **k)


def barre(a, b, r, sorte='barre', n=3, pas=(0, 0), r2=None):
    """Tige : toutes celles d'une sorte partagent la même tache de peinture."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    p = np.cross(d, (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)); p /= np.linalg.norm(p)
    q = np.cross(d, p)
    t = np.linspace(0, 2 * math.pi, n + 1)
    c = np.cos(t)[:, None] * p + np.sin(t)[:, None] * q
    A = [a + 0 * c, a + r * c, b + (r if r2 is None else r2) * c, b + 0 * c]
    u = np.stack([np.repeat(np.array([[0.0], [0.05], [0.95], [1.0]]), n + 1, 1),
                  np.repeat(t[None] / (2 * math.pi) * 0.4, 4, 0)], 2)
    nappe(A, u, 'commun-' + sorte, sorte, [a, a, b, b], pas)


def boule(c, r, sorte='dome', n=16, pas=(2, 2), bas=-0.8):
    """Dôme : sphère coupée en bas."""
    a = np.linspace(math.asin(bas), math.pi / 2, n // 2 + 2)
    t = np.linspace(0, 2 * math.pi, n + 1)
    A = [np.stack([c[0] + r * math.cos(x) * np.cos(t), c[1] + r * math.cos(x) * np.sin(t),
                   0 * t + c[2] + r * math.sin(x)], 1)
         for x in a]
    u = np.stack([np.repeat((a / math.pi)[:, None], n + 1, 1), np.repeat(t[None] / math.pi, len(a), 0)], 2)
    nappe(A, u * 1.2, 'commun-' + sorte, sorte, np.repeat([c], len(a), 0), pas)


def garde(points, h=1.1, ecart=2.4, r=0.035, ferme=False):
    """Garde-corps le long d'une ligne brisée : montants et trois lisses, de près seulement."""
    P = [np.asarray(p, float) for p in points]
    if ferme:
        P.append(P[0])
    haut = np.array([0, 0, 1.0])
    for a, b in zip(P, P[1:]):
        l = np.linalg.norm(b - a)
        if l < 0.2:
            continue
        for k in (0.36, 0.7, 1.0):
            barre(a + haut * h * k, b + haut * h * k, r * (1.2 if k == 1 else 0.8))
        m = max(1, round(l / ecart))
        for i in range(m + 1):
            p = a + (b - a) * i / m
            barre(p, p + haut * h, r)


# ---------------------------------------------------------------------------
# Coque.

XE = [-6.3, -3.0, 0.0, 2.5, 7.0, 10.5, 14.0, 17.0]
ETRAVE = [84.0, 86.5, 87.5, 88.4, 90.6, 92.8, 96.0, 99.5]


def etrave(z):
    return pchip(XE, ETRAVE, np.clip(z, -6.3, 17.0))


def bord(x):
    """Demi-largeur de la coque au-dessus du genou."""
    x = np.asarray(x, float)
    t = np.clip((x - 84.0) / 15.5, 0, 1)
    return np.where(x <= 84.0, pchip([-99.5, 66, 76, 84], [16, 16, 15.85, 15.6], np.minimum(x, 84.0)),
                    15.6 * (1 - t ** 2.4) ** (1 / 2.4))


def genou(x):
    return pchip([-99.5, 47, 53, 62, 73, 84, 99.5], [GENOU, GENOU, 9.9, 12.6, 14.9, 16.3, 17.0], x)


def flottaison(x):
    return pchip([-99.5, 0, 10, 20, 30, 40, 50, 60, 70, 80, 87.5],
                 [14.4, 14.4, 14.4, 14.1, 13.3, 12.1, 10.2, 7.9, 5.2, 2.4, 0], x)


def flanc_y(z):
    """Demi-largeur de la coque à l'arrière et au milieu."""
    return 14.4 + 1.6 * np.clip(z / GENOU, 0, 1)


def arc_avant():
    """Abscisses de l'étrave ronde, serrées vers l'avant ; 98,1 : bord du pont (|y| = 8)."""
    a = np.radians([90, 78, 66, 55, 45, 36])
    x = list(84.0 + 15.5 * np.cos(a) ** (2 / 2.4))
    return x + [98.1, 98.7, 99.1, 99.35, 99.5]


# Encoches du pont (x arrière, x avant, y du bord du pont en suivant x, hauteur du plancher).
ENCOCHES = {
    BABORD: [(-99.5, -92.5, [(-99.5, 9.5), (-92.5, 15.4)], 18.2), (-70, -54, [(-70, 12.3), (-54, 12.3)], 20.6),
             (0, 20, [(0, 12.0), (20, 12.0)], 20.6), (61.5, 75.5, [(61.5, 12.0), (75.5, 12.0)], 20.6),
             (85.0, 98.1, [(85.0, 13.6), (90.0, 12.0), (96.5, 8.0), (98.1, 8.0)], 18.0)],
    TRIBORD: [(-99.5, -92.5, [(-99.5, 8.8), (-97.0, 11.8), (-92.5, 11.8)], 18.2),
              (-92.5, -79.4, [(-92.5, 11.8), (-79.4, 11.8)], 20.6),
              (82.0, 98.1, [(82.0, 12.8), (94.5, 12.8), (95.9, 8.0), (98.1, 8.0)], 18.0)],
}

# Ouvertures creusées dans la coque : x arrière, x avant, bas, haut, profondeur.
BAIES = [(-78.3, -69.1, 5.7, 9.4, 4.5), (-68.0, -58.6, 5.7, 9.4, 4.5)]
CREUX = {BABORD: BAIES, TRIBORD: BAIES + [(11.9, 18.8, 16.2, 21.1, 6.0)]
         + [(x, x + 2.5, 19.2, 20.9, 1.6) for x in (20.1, 23.0, 25.8)]}


def dedans(x0, x1, z0, z1, creux):
    x, z = (x0 + x1) / 2, (z0 + z1) / 2
    return any(a < x < b and c < z < d for a, b, c, d, _ in creux)


def coque():
    for c in (BABORD, TRIBORD):
        nom = 'babord' if c > 0 else 'tribord'
        creux = CREUX[c]
        # Bas du flanc, de la poupe à x = 20.
        X = sorted({POUPE, -20.0, 20.0} | {v for a, b, z, _, _ in creux if z < GENOU for v in (a, b)})
        Z = [0.0, 2.6, 5.7, GENOU]
        P = [[(x, c * flanc_y(z) if x < 20 else c * (14.1 + 1.9 * z / GENOU), z) for z in Z] for x in X]
        v = cumul([math.hypot(b - a, 1.6 * (b - a) / GENOU) for a, b in zip(Z, Z[1:])])
        T = [[dedans(a, b, z0, z1, creux) for z0, z1 in zip(Z, Z[1:])] for a, b in zip(X, X[1:])]
        nappe(P, [[(x, w) for w in v] for x in X], 'bas-' + nom, nom, (0, c, 0), (1, 3), trous=T)
        # Bas du flanc à l'avant : lignes d'eau tendues vers l'étrave, évasées jusqu'au genou.
        M = np.array(list(np.linspace(20, 84, 13)) + arc_avant()[1:])
        t = (M - 20) / (PROUE - 20)
        W = np.array([0, 0.1, 0.22, 0.36, 0.5, 0.64, 0.77, 0.89, 1.0])
        zk, yk, yw = genou(M), bord(M), flottaison(20 + t * 67.5)
        P = np.zeros((len(M), len(W), 3))
        for j, w in enumerate(W):
            z = zk * w
            e = 1 + 0.55 * np.clip(t * 1.6, 0, 1)
            P[:, j] = np.stack([20 + t * (etrave(z) - 20), c * (yw + (yk - yw) * w ** e), z], 1)
        u = cumul(np.linalg.norm(np.diff(P[:, 5], axis=0), axis=1))
        v = np.concatenate([np.zeros((len(M), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1)
        nappe(P, np.stack([np.repeat(u[:, None], len(W), 1), v], 2), 'avant-' + nom, nom,
              np.stack([P[:, 0, 0] - 14, 0 * M, 0 * M + 22], 1), (2, 4))
        # Haut du flanc : du genou au pont, ou au plancher des encoches.
        X = {POUPE, 47.0, 53.0, 62.0, 66.0, 71.0, 76.0} | {v for a, b, *_ in creux for v in (a, b)} | set(arc_avant())
        marches = {}
        for a, b, _, z in ENCOCHES[c]:
            X |= {a, b}
            marches[(a, b)] = z
        haut = lambda x: next((z for (a, b), z in marches.items() if a < x < b), PONT)
        S = []
        X = sorted(X)
        for i, x in enumerate(X):
            g = haut((X[i - 1] + x) / 2) if i else None
            d = haut((x + X[i + 1]) / 2) if i + 1 < len(X) else None
            S += [(x, h) for h in dict.fromkeys(h for h in (g, d) if h is not None)]
        Z = sorted({GENOU, 9.4, 12.5, 17.0, PONT} | {v for _, _, a, b, _ in creux for v in (a, b) if v > GENOU})
        P, U, e = [], [], 0.0
        for i, (x, h) in enumerate(S):
            y = float(bord(x))
            if i:
                e += math.hypot(x - S[i - 1][0], y - float(bord(S[i - 1][0])))
            z = np.clip(Z, float(genou(x)), h)
            P.append([(x + 0.004, c * y * 1.0003, k) for k in z]); U.append([(e, k) for k in z])
        T = [[dedans(a[0], b[0], z0, z1, creux) for z0, z1 in zip(Z, Z[1:])] for a, b in zip(S, S[1:])]
        cen = [(x - 12 if x > 84 else x, 0, 15) for x, _ in S]
        nappe(P, U, 'haut-' + nom, nom, cen, (1, len(Z)), trous=T)
        for k in creux:
            niche(c, *k)
        encoches(c, nom)
    # Carène, sous l'eau : peinte grossièrement.
    M = np.array([POUPE, -60, 0, 20, 40, 55, 68, 78, 86, 93, 99.5])
    t = np.clip((M - 20) / 79.5, 0, 1)
    P = []
    for z, k in ((0, 1), (-3, 0.97), (-5.2, 0.88), (-6.3, 0.7)):
        x = np.where(M <= 20, M, 20 + t * (etrave(z) - 20))
        P.append(np.stack([x, flottaison(np.where(M <= 20, M, 20 + t * 67.5)) * k, 0 * M + z], 1))
    P = np.array(P).transpose(1, 0, 2)
    v = [0, 3, 5.6, 8.4]
    nappe(P, [[(m, w) for w in v] for m in M], 'carene', 'carene', np.stack([M * 0, M * 0, 0 * M - 1], 1), (2, 3),
          miroir=True,
          densite=0.2)
    f = P[:, 3]
    nappe(np.stack([f, f * (1, -1, 1)], 1), np.stack([f[:, :2], f[:, :2] * (1, -1)], 1), 'fond', 'carene', (0, 0, -1),
          (2, 1),
          densite=0.1)
    # Bulbe.
    A = [anneau(0, 0, r, r, z - r, z + r, 2.0, 10) for r, z in ((0.0, -3.4), (1.2, -3.4), (1.6, -3.6), (1.6, -4.0),
                                                                (1.4, -4.4))]
    for a, x in zip(A, (92.6, 91.8, 89.5, 85.0, 78.0)):
        a[:, 0] = x
    peau(A, 'bulbe', 'carene', (1, 2), densite=0.3)


def niche(c, x0, x1, z0, z1, p):
    """Creux d'une ouverture du flanc : fond, plancher, plafond, côtés."""
    y0, y1, f = c * float(flanc_y(z0)), c * float(flanc_y(z1)), c * (16 - p)
    k = dict(pas=(0, 0), densite=0.6)
    quad((x0, f, z0), (x1, f, z0), (x1, f, z1), (x0, f, z1), (0, c, 0), 'creux', **k)
    quad((x0, f, z0), (x1, f, z0), (x1, y0, z0), (x0, y0, z0), (0, 0, 1), 'creux', **k)
    quad((x0, f, z1), (x1, f, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, -1), 'creux', **k)
    for x, s in ((x0, 1), (x1, -1)):
        quad((x, f, z0), (x, y0, z0), (x, y1, z1), (x, f, z1), (s, 0, 0), 'creux', **k)
    if z0 < GENOU:          # semi-rigide sur son berceau
        m, y = (x0 + x1) / 2, c * 13.4
        A = [anneau(0, 0, r, r, zb, zh, 2.4, 10) for r, zb, zh in ((0, .9, .9), (.7, .4, 1.3), (1.15, .1, 1.35),
                                                                   (1.2, 0, 1.3), (1.15, 0, 1.3), (0, .6, .6))]
        for a, x in zip(A, (3.7, 3.2, 1.8, -0.5, -3.3, -3.35)):
            a[:, 0] = m + x; a[:, 1] += y; a[:, 2] += z0 + 0.5
        peau(A, 'pneumatique', 'pneumatique', (0, 0))
        bloc(m - 1.2, m + 0.4, y - 0.45, y + 0.45, z0 + 1.7, z0 + 2.6, 'noir', pas=(0, 0), densite=0.5)
        barre((m - 2.8, y, z0 + 1.7), (m - 2.8, y, z0 + 3.1), 0.06)
    elif x1 - x0 < 3:       # radeau de survie dans son conteneur blanc
        radeau((x0 + x1) / 2, c * 15.4, (z0 + z1) / 2 - 0.1, 0.6, 1.9)


def radeau(x, y, z, r=0.36, l=1.4, axe=0):
    d = np.zeros(3); d[axe] = l / 2
    p = np.array([x, y, z], float)
    barre(p - d, p + d, r, 'radeau', 12)


def encoches(c, nom):
    """Planchers et parois des encoches du pont, avec leur matériel."""
    for a, b, bords, z in ENCOCHES[c]:
        X = sorted({x for x, _ in bords} | {x for x in arc_avant() if a < x < b})
        yb = np.interp(X, [x for x, _ in bords], [y for _, y in bords])
        yh = np.maximum(bord(X), yb)
        P = np.array([[(x, c * p, z), (x, c * h, z)] for x, p, h in zip(X, yb, yh)])
        nappe(P, P[..., :2], plan_neuf('plancher'), 'plancher', (0, 0, 1), densite=0.7)
        L = [(a, float(bord(a)))] * (a > POUPE) + list(bords) + [(b, float(bord(b)))]
        L = [p for i, p in enumerate(L) if not i or np.hypot(*np.subtract(p, L[i - 1])) > 0.05]
        u = cumul([math.dist(p, q) for p, q in zip(L, L[1:])])
        m = (a + b) / 2
        nappe([[(x, c * y, k) for k in (z, PONT)] for x, y in L], [[(w, k) for k in (z, PONT)] for w in u],
              plan_neuf('paroi'),
              'paroi', (0, c, 0), densite=0.7)
        # Garde-corps au bord de la coque ; radeaux et coffres contre la paroi.
        G = [(x, c * (float(bord(x)) - 0.12), z) for x in X if bord(x) - np.interp(x, [p[0] for p in bords],
            [p[1] for p in bords]) > 0.3]
        if a == POUPE:
            G = [(POUPE + 0.15, c * (bords[0][1] + 0.3), z), (POUPE + 0.15, c * 15.85, z)] + G[1:]
        garde(G)
        if z == 20.6 and c > 0:
            for i in range(int((b - a - 5) / 1.9)):
                radeau(a + 3.4 + i * 1.9, c * 14.9, z + 0.5, 0.42, 1.5)
            bloc(a + 0.8, a + 2.2, c * 13.2 - 0.6, c * 13.2 + 0.6, z, z + 1.1, 'coffre', pas=(0, 0), densite=0.6)
    # Affûts : un à l'avant bâbord, un à l'arrière tribord.
    x, y, z = (91.5, 13.2, 18.0) if c > 0 else (-96.0, -14.0, 18.2)
    loft([(z, octogone(x, y, 0.75)), (z + 0.7, octogone(x, y, 0.5))], 'gris', 'gris', pas=(0, 0), densite=0.6)
    bloc(x - 0.45, x + 0.45, y - 0.7, y + 0.7, z + 0.7, z + 1.5, 'gris', pas=(0, 0), densite=0.6)
    for k in (-0.5, 0.5):
        barre((x - 0.8, y + k, z + 1.5), (x + 1.2, y + k, z + 1.75), 0.11, 'noire', 6)


def octogone(x, y, r, rx=None):
    a = np.radians(np.arange(8) * 45 + 22.5)
    return np.stack([x + (rx or r) * np.cos(a), y + r * np.sin(a)], 1)


# ---------------------------------------------------------------------------
# Poupe : hangar sous l'ascenseur, porte du radier.


def poupe():
    creux = [(-7.7, 7.7, 14.8, 21.1, 13.0), (-7.7, 7.7, 5.2, 9.3, 24.0)]
    Y = [(-16.0, 18.2), (-8.8, 18.2), (-8.8, PONT), (-7.7, PONT), (7.7, PONT), (9.5, PONT), (9.5, 18.2), (16.0, 18.2)]
    Z = [-2.0, 0.0, 5.2, GENOU, 9.3, 14.8, 18.2, 21.1, PONT]
    P = [[(POUPE, np.clip(y, -flanc_y(z), flanc_y(z)), min(z, h)) for z in Z] for y, h in Y]
    T = [[dedans(a[0], b[0], z0, z1, creux) for z0, z1 in zip(Z, Z[1:])] for a, b in zip(Y, Y[1:])]
    nappe(P, np.array(P)[..., 1:], 'poupe', 'poupe', (-1, 0, 0), (1, 2), trous=T)
    for y0, y1, z0, z1, p in creux:
        f, k = POUPE + p, dict(pas=(0, 0), densite=0.45)
        s = 'hangar' if z0 > 10 else 'radier'
        quad((f, y0, z0), (f, y1, z0), (f, y1, z1), (f, y0, z1), (-1, 0, 0), s, **k)
        quad((POUPE, y0, z0), (f, y0, z0), (f, y1, z0), (POUPE, y1, z0), (0, 0, 1), s, **k)
        quad((POUPE, y0, z1), (f, y0, z1), (f, y1, z1), (POUPE, y1, z1), (0, 0, -1), s, **k)
        for y, n in ((y0, 1), (y1, -1)):
            quad((POUPE, y, z0), (f, y, z0), (f, y, z1), (POUPE, y, z1), (0, n, 0), s, **k)
    # Passerelle au seuil du hangar.
    bloc(POUPE - 1.1, POUPE, -7.7, 7.7, 14.35, 14.8, 'gris', 'plancher', dessous='gris', densite=0.7)
    garde([(POUPE, -7.6, 14.8), (POUPE - 1.05, -7.6, 14.8), (POUPE - 1.05, 7.6, 14.8), (POUPE, 7.6, 14.8)])
    # Porte du radier relevée, ses poutres.
    bloc(POUPE - 0.45, POUPE, -9.0, 9.0, -2.0, 6.7, 'porte', 'gris')
    for z in (4.9, 2.6):
        bloc(POUPE - 0.75, POUPE - 0.45, -8.8, 8.8, z - 0.22, z + 0.22, 'gris', pas=(0, 0), densite=0.6)
    for y in np.linspace(-7.6, 7.6, 7):
        bloc(POUPE - 0.6, POUPE - 0.45, y - 0.1, y + 0.1, 0.0, 6.6, 'gris', pas=(0, 0), densite=0.4)
    # Mât de pavillon.
    a, b = np.array([-98.8, -8.2, PONT]), np.array([-101.2, -8.2, PONT + 6.2])
    barre(a, b, 0.06, n=4)
    u, h = np.linspace(0, 1, 9), np.linspace(0, 1, 3)
    P = np.array([[a + (b - a) * (0.97 - 0.33 * k) + np.array([-3.0 * t, 0.28 * math.sin(t * 7) * t,
                                                               -0.5 * t * t]) for k in h] for t in u])
    q = np.array([[(t, k, 0) for k in h] for t in u])
    for s in (1, -1):
        nappe(P + (0, 0.01 * s, 0), q[..., :2] * (3, 2), 'pavillon', 'pavillon', (0, s, 0), (0, 0), q=q)


# ---------------------------------------------------------------------------
# Pont d'envol.


def bord_pont(c):
    """Bord du pont d'un côté : ligne brisée (x, y), avec les marches des encoches."""
    L, x = [], POUPE
    for a, b, bords, _ in ENCOCHES[c]:
        if a > x or a == POUPE < x:
            L += [(v, float(bord(v))) for v in (x, *[k for k in (66.0, 71.0, 76.0, 84.0) if x < k < a], a)]
        L += list(bords)
        x = b
    return L + [(v, float(bord(v))) for v in arc_avant() if v > 98.2]


# Coupe d'un filet : débord du bord du pont et hauteur ; largeurs dépliées.
FILET = [(0, 21.62), (1.35, 21.95), (1.35, 22.02), (0, 21.7), (0, 21.62)]
FILET_UV = (0, 1.35, 1.42, 2.77, 2.84)


def pont():
    L = {c: bord_pont(c) for c in (BABORD, TRIBORD)}
    X = sorted({x for l in L.values() for x, _ in l})
    S = []

    def au_bord(l, x, avant):
        e = 1e-4 if avant else -1e-4
        return float(np.interp(np.clip(x + e, POUPE, PROUE), *zip(*[(p + 1e-6 * i, y) for i, (p, y) in enumerate(l)])))
    for x in X:
        s = [tuple(au_bord(L[c], x, v) for c in (TRIBORD, BABORD)) for v in (False, True)]
        S += [(x, *s[0])] + ([(x, *s[1])] if np.abs(np.subtract(*s)).max() > 0.02 else [])
    P = np.array([[(x, -t, PONT), (x, b, PONT)] for x, t, b in S])
    nappe(P, P[..., :2], 'pont', 'pont', (0, 0, 1))
    # Filets : châssis inclinés, au bord du pont.
    for c, plages in ((BABORD, [(-92, -70.4), (-53.6, -0.4), (20.4, 61), (76, 84.6)]),
                      (TRIBORD, [(-79, -29.2), (49.5, 81.6)])):
        for a, b in plages:
            A = np.array([[(x, c * (float(bord(x)) + d), z) for d, z in FILET] for x in (a, b)])
            q = np.array([[(x, d, 0) for d in (0, 1, 1, 0, 0)] for x in (a, b)])
            nappe(A, [[(x, w) for w in FILET_UV] for x in (0, b - a)], plan_neuf('filet'), 'filet',
                  A[:, :4].mean(axis=1), q=q,
                  densite=0.7)
    A, Q, w = [], [], 0.0
    F = [(x, y) for y in (-1, 1) for x in (arc_avant()[-5:] if y < 0 else arc_avant()[-2:-6:-1])]
    F = [(x, y * float(bord(x))) for x, y in F]
    for i, (x, y) in enumerate(F):
        w += math.dist((x, y), F[i - 1]) if i else 0
        n = np.array([x - 88, y * 0.35]); n /= np.linalg.norm(n)
        A.append([(x + n[0] * d, y + n[1] * d, z) for d, z in FILET])
        Q.append([(w, d, 0) for d in (0, 1, 1, 0, 0)])
    A = np.array(A)
    nappe(A, [[(q[k][0], v) for k, v in enumerate(FILET_UV)] for q in Q], plan_neuf('filet'), 'filet',
          A[:, :4].mean(axis=1), q=np.array(Q), densite=0.7)
    # Tracteurs d'aéronefs et véhicule d'incendie, à l'abri derrière l'îlot.
    for x, y, s in ((-12.5, -7.4, 'tracteur'), (-16.3, -7.4, 'tracteur'), (-20.6, -7.3, 'incendie')):
        l = 1.5 if s == 'tracteur' else 1.9
        bloc(x - l, x + l, y - 0.8, y + 0.8, PONT + 0.25, PONT + 0.95, s, pas=(0, 0))
        bloc(x - l * 0.75, x - l * 0.1, y - 0.65, y + 0.65, PONT + 0.95, PONT + (1.3 if l < 1.6 else 1.75), s,
             pas=(0, 0))
        for i in (-0.6, 0.6):
            for j in (-0.75, 0.75):
                barre((x + i * l, y + j - 0.14, PONT + 0.36), (x + i * l, y + j + 0.14, PONT + 0.36), 0.36, 'noire', 12)


# ---------------------------------------------------------------------------
# Îlot.


def pans(x0, x1, y0, y1, c, d=0.0):
    """Contour de la passerelle : angles avant coupés ; `d` : débord vers l'avant et les côtés.
    Pans : 0 tribord, 1 angle, 2 avant, 3 angle, 4 bâbord, 5 arrière."""
    return [(x0, y0 - d), (x1 - c, y0 - d), (x1 + d, y0 + c), (x1 + d, y1 - c), (x1 - c, y1 + d), (x0, y1 + d)]


def ilot():
    # Premier niveau, au ras de la coque.
    bloc(-28.8, -8.5, -16.004, -9.2, PONT, LISSE, 'ilot-a', 'toit')
    bloc(-8.5, 3.0, -16.004, -5.6, PONT, LISSE, 'ilot-b', 'toit')
    bloc(3.0, 40.0, -16.004, -7.0, PONT, LISSE, 'ilot-c', 'toit')
    d = [(40.0, -16.004), (46.8, -15.6), (48.5, -13.9), (48.5, -10.0), (46.8, -8.3), (40.0, -7.4)]
    loft([(PONT, d), (LISSE + 0.4, d)], 'ilot-d', 'toit')
    # Corps : la partie arrière en retrait, avec une coursive à tribord.
    bloc(-6.6, 22.2, -13.3, -6.8, LISSE, 33.9, 'corps', 'toit')
    c = [(22.2, -15.9), (38.6, -15.9), (40.0, -14.5), (40.0, -8.2), (38.6, -6.8), (22.2, -6.8)]
    loft([(LISSE, c), (37.3, c)], 'corps-av', 'toit')
    # Passerelle : deux rangs de vitres, l'un penché vers l'extérieur, l'autre vers l'intérieur.
    p = lambda e: pans(30.5, 40.8, -15.9, -6.2, 2.0, e)
    loft([(30.7, p(0.0)), (31.4, p(0.45)), (33.6, p(0.85)), (35.7, p(0.95)), (37.6, p(0.45)), (38.0, p(0.45))],
         'passerelle',
         'toit', dessous='gris')
    # Contrôle aviation, à l'arrière.
    t = lambda e: [(-9.0 + 1.6, -12.6), (-4.4, -12.6), (-4.4, -5.4 + e), (-9.0 + 1.6, -5.4 + e), (-9.0 - e, -7.0),
                   (-9.0 - e, -11.0)]
    loft([(26.6, t(-0.3)), (27.9, t(0.3)), (29.5, t(0.6)), (31.2, t(0.6)), (33.0, t(0.3)), (34.1, t(0.3))],
         'controle', 'toit',
         dessous='gris')
    # Rouf du mât et des échappements.
    bloc(-1.1, 13.5, -13.1, -8.4, 33.9, 37.4, 'rouf', 'toit')
    mats()
    # Balcons et consoles.
    for x0, x1, y0, y1, z in ((40.0, 43.2, -15.6, -13.0, 29.4), (3.0, 7.0, -15.4, -13.3, 33.4),
                              (14.0, 22.2, -15.6, -13.3, 31.6)):
        bloc(x0, x1, y0, y1, z - 0.2, z, 'gris', 'plancher', dessous='gris', densite=0.6, pas=(0, 0))
        garde([(x0, y0 + 0.05, z), (x1 - 0.05, y0 + 0.05, z), (x1 - 0.05, y1, z)] if x0 == 40 else
              [(x0 + 0.05, y1, z), (x0 + 0.05, y0 + 0.05, z), (x1, y0 + 0.05, z)])
    # Garde-corps des toits.
    garde([(-28.7, -9.3, LISSE), (-28.7, -15.9, LISSE), (22.2, -15.9, LISSE)])
    garde([(-28.7, -9.3, LISSE), (-8.6, -9.3, LISSE)])
    garde([(-8.4, -9.3, LISSE), (-8.4, -5.7, LISSE), (2.9, -5.7, LISSE), (2.9, -6.8, LISSE)])
    garde([(a, b + (0.12 if b < -12 else -0.12), LISSE + 0.4) for a,
           b in ((40.2, -15.9), (46.7, -15.5), (48.35, -13.9), (48.35, -10.0), (46.7, -8.3), (40.2, -7.4))])
    garde([(-1.2, -6.9, 33.9), (22.1, -6.9, 33.9)])
    garde([(-1.2, -13.2, 33.9), (-4.5, -13.2, 33.9)])
    garde([(13.6, -13.2, 33.9), (22.1, -13.2, 33.9)])
    garde([(-8.8, -11.0, 34.1), (-7.4, -12.5, 34.1), (-4.5, -12.5, 34.1)])
    garde([(-8.8, -11.0, 34.1), (-8.8, -7.0, 34.1), (-7.4, -5.4, 34.1), (-4.5, -5.4, 34.1), (-1.2, -6.9, 34.1)])
    garde([(-1.0, -13.0, 37.4), (-1.0, -8.5, 37.4), (3.0, -8.5, 37.4)])
    garde([(22.3, -6.9, 37.3), (30.5, -6.9, 37.3)]); garde([(22.3, -15.8, 37.3), (30.5, -15.8, 37.3)])
    garde([(22.3, -15.8, 37.3), (22.3, -6.9, 37.3)])
    garde([(x, y, 38.0) for x, y in p(0.4)])
    # Échelles et tuyauteries du corps.
    for x, y, z0, z1 in ((-2.5, -13.36, LISSE, 33.9), (24.0, -15.96, 31.0, 37.3), (12.0, -6.74, LISSE, 33.9)):
        for k in (-0.22, 0.22):
            barre((x + k, y, z0), (x + k, y, z1), 0.04)
        for z in np.arange(z0 + 0.4, z1, 0.6):
            barre((x - 0.22, y, z), (x + 0.22, y, z), 0.03)
    for z in (27.6, 30.2):
        barre((3.2, -6.72, z), (30.0, -6.72, z), 0.07, n=4)
    # Matériel : armement léger de la coursive, coffres, conteneur de l'arrière.
    bloc(8.5, 10.6, -15.2, -13.9, LISSE, LISSE + 1.0, 'coffre', pas=(0, 0), densite=0.6)
    bloc(16.5, 18.0, -15.2, -14.0, LISSE, LISSE + 1.4, 'coffre', pas=(0, 0), densite=0.6)
    barre((12.5, -14.6, LISSE), (12.5, -14.6, LISSE + 1.5), 0.2, n=6)
    bloc(11.6, 13.4, -15.0, -14.2, LISSE + 1.4, LISSE + 2.1, 'gris', pas=(0, 0), densite=0.6)
    barre((13.0, -14.6, LISSE + 1.8), (15.2, -14.6, LISSE + 2.0), 0.07, 'noire', 5)
    bloc(-13.5, -10.5, -14.6, -11.0, LISSE, LISSE + 2.3, 'coffre', densite=0.6)
    for x, y in ((43.0, -14.6), (44.8, -14.6), (44.0, -9.2)):
        bloc(x - 0.5, x + 0.5, y - 0.4, y + 0.4, LISSE + 0.4, LISSE + 1.3, 'coffre', pas=(0, 0), densite=0.6)
    grue()


def dome(x, y, z, r, pied):
    barre((x, y, pied), (x, y, z - r * 0.6), r * 0.42, 'pied', 12, pas=(1, 3))
    boule((x, y, z), r)


def tronc(z0, r0, z1, r1, sorte, **k):
    """Mât à quatre pans : rectangles r0 et r1 (x0, x1, y0, y1)."""
    loft([(z0, rectangle(*r0)), (z1, rectangle(*r1))], sorte, 'gris', **k)


def mats():
    # Échappements : caisson incliné et quatre pots, à l'arrière du grand mât.
    f = [(3.4, 37.4), (3.4, 38.2), (9.3, 41.9), (11.4, 39.0), (11.4, 37.4)]
    for y, s in ((-12.6, -1), (-9.0, 1)):
        c = np.mean(f, axis=0)
        P = np.array([[(c[0], y, c[1])] * 6, [(x, y, z) for x, z in f + f[:1]]])
        nappe(P, P[..., [0, 2]], plan_neuf('caisson'), 'caisson', (0, s, 0), (1, 1))
    for (a, b), s in zip(zip(f, f[1:]), ((-1, 0, 0), (-0.5, 0, 1), (1, 0, 0.7), (1, 0, 0))):
        quad((a[0], -12.6, a[1]), (b[0], -12.6, b[1]), (b[0], -9.0, b[1]), (a[0], -9.0, a[1]), s, 'gris')
    for k in range(4):
        p = np.array([4.3 + 1.42 * k, 0, 38.75 + 0.89 * k])
        for y in (-11.75, -9.85):
            a = p + (0, y, 0)
            barre(a, a + np.array([-0.95, 0, 1.5]) * 1.15, 0.5, 'pot', 12, pas=(1, 3))
    # Grand mât, hune, mât supérieur.
    y = -10.8
    tronc(33.9, (9.4, 13.4, y - 1.9, y + 1.9), 47.0, (10.7, 12.8, y - 1.1, y + 1.1), 'mat')
    h = [(9.6, y - 2.0), (11.0, y - 4.3), (13.0, y - 4.3), (17.2, y - 1.0), (17.2, y + 1.0), (13.0, y + 4.3),
         (11.0, y + 4.3), (9.6, y + 2.0)]
    loft([(46.6, [(11.75 + (a - 11.75) * 0.5, y + (b - y) * 0.4) for a, b in h]), (47.1, h), (47.35, h)], 'gris',
         'plancher', dessous='gris')
    garde([(a, b, 47.35) for a, b in h], h=1.0, ferme=True)
    barre((11.75, y, 47.3), (11.75, y, 54.9), 0.42, 'mature', 12, pas=(1, 3), r2=0.3)
    loft([(54.7, octogone(11.75, y, 0.5)), (55.0, octogone(11.75, y, 1.15)), (55.15, octogone(11.75, y, 1.15))],
         'gris', 'plancher', dessous='gris')
    garde([(a, b, 55.15) for a, b in octogone(11.75, y, 1.1)], h=0.8, r=0.03, ferme=True)
    boule((11.75, y, 56.0), 0.55, n=12)
    for z, l in ((50.2, 3.1), (52.6, 2.0)):
        barre((11.75, y - l, z), (11.75, y + l, z), 0.09, 'mature', 4, pas=(1, 2))
        for k in (-1, 1):
            barre((11.75, y + k * l, z - 1.4), (11.75, y + k * l, z + 1.6), 0.05, 'mature', 3)
    barre((9.8, y, 50.8), (13.9, y, 50.8), 0.08, 'mature', 4)
    for k in np.arange(47.8, 54.6, 0.7):
        barre((12.25, y - 0.2, k), (12.25, y + 0.2, k), 0.04)
    dome(11.6, y - 3.4, 48.75, 1.1, 47.35)
    for a in ((16.8, y), (13.0, y + 4.1), (11.0, y + 4.1), (13.0, y - 4.1)):
        barre((*a, 47.3), (*a, 50.4), 0.045, 'mature')
    for s in (-1, 1):                           # drisses
        for k in (0.8, 2.0):
            barre((11.75, y + s * k, 52.5), (20.0, y + s * (k + 1.2), 34.0), 0.018, 'noire')
    # Mât avant : veille aérienne et surface.
    y = -11.3
    tronc(37.3, (29.0, 32.6, y - 1.7, y + 1.7), 45.8, (29.9, 31.9, y - 0.95, y + 0.95), 'mat')
    loft([(45.5, octogone(30.9, y, 0.9)), (45.9, octogone(30.9, y, 1.8)), (46.1, octogone(30.9, y, 1.8))], 'gris',
         'plancher', dessous='gris')
    garde([(a, b, 46.1) for a, b in octogone(30.9, y, 1.72)], h=0.9, ferme=True)
    barre((30.9, y, 46.1), (30.9, y, 46.7), 0.35, 'pied', 12)
    loft([(46.7, rectangle(30.4, 31.6, y - 1.35, y + 1.35)), (48.0, rectangle(30.0, 30.9, y - 1.35, y + 1.35))],
         'radar', 'radar')
    for a, b, r in (((31.9, y, 44.4), (36.4, y, 44.9), 0.16), ((30.9, y - 3.6, 43.6), (30.9, y + 3.6, 43.6), 0.12),
                    ((31.8, y, 41.6), (34.0, y, 41.7), 0.12)):
        barre(a, b, r, 'mature', 4, pas=(1, 2))
    bloc(33.4, 33.9, y - 1.2, y + 1.2, 41.7, 41.95, 'clair', pas=(0, 0), densite=0.6)
    bloc(36.1, 36.4, y - 0.9, y + 0.9, 45.0, 45.25, 'clair', pas=(0, 0), densite=0.6)
    for s in (-1, 1):
        barre((30.9, y + s * 3.5, 43.6), (30.9, y + s * 3.5, 45.2), 0.05, 'mature')
    # Dômes des liaisons par satellite.
    dome(35.6, -8.4, 40.3, 1.85, 38.0)
    dome(29.4, -14.6, 40.0, 0.85, 37.3)
    dome(-4.0, -10.9, 37.0, 1.95, 34.1)
    dome(45.2, -11.6, 28.5, 0.75, LISSE + 0.4)
    dome(-24.5, -14.2, 26.7, 0.95, LISSE)
    dome(-21.6, -14.2, 26.6, 0.85, LISSE)
    # Fouets et feux.
    for x, y, z, l in ((39.0, -15.8, 38.0, 6.0), (39.4, -7.0, 38.0, 4.0), (-6.0, -12.2, 34.1, 6.5),
                       (-28.0, -15.4, LISSE, 8.0), (-17.0, -15.6, LISSE, 6.0),
                       (47.6, -14.6, LISSE + 0.4, 5.0), (0.0, -12.8, 37.4, 4.5)):
        barre((x, y, z), (x, y, z + l), 0.05, 'mature', r2=0.02)


def grue():
    x, y = -44.0, -14.3
    A = [(PONT, 1.15), (26.8, 1.05), (27.0, 0.85), (31.4, 0.8)]
    for (a, ra), (b, rb) in zip(A[::2], A[1::2]):
        barre((x, y, a), (x, y, b), ra, 'mature', 16, pas=(1, 2), r2=rb)
    for z in (26.8, 30.4):
        loft([(z, octogone(x, y, 1.75)), (z + 0.15, octogone(x, y, 1.75))], 'gris', 'plancher', dessous='gris',
             densite=0.6, pas=(0, 0))
        garde([(a, b, z + 0.15) for a, b in octogone(x, y, 1.7)], h=1.0, ferme=True)
    f = [((x - 1.3, 31.0), (x + 1.0, 32.6)), ((x + 1.0, 31.2), (x + 6.5, 32.5)), ((x + 6.5, 31.5), (x + 13.0, 32.0))]
    for (a, z0), (b, z1) in f:
        e = 0.55 if a < x + 6 else 0.35
        bloc(a, b, y - e, y + e, z0, z1, 'clair', dessous='clair', densite=0.7)
    barre((x + 0.8, y, 28.6), (x + 5.2, y, 31.4), 0.18, 'mature', 6, pas=(1, 3))
    barre((x + 12.6, y, 31.6), (x + 12.6, y, 29.2), 0.05, 'noire')
    bloc(x + 12.3, x + 12.9, y - 0.25, y + 0.25, 28.5, 29.2, 'noir', pas=(0, 0), densite=0.6)


# ---------------------------------------------------------------------------
# Peinture.

GRIS = np.array((147, 155, 160)) / 255
CLAIR = np.array((178, 184, 187)) / 255
CARENE = np.array((112, 48, 40)) / 255
SOL = np.array((92, 91, 92)) / 255
SOMBRE = np.array((30, 33, 37)) / 255
ROUILLE = np.array((128, 84, 56)) / 255
BLANC = np.array((214, 215, 211)) / 255
VERT_MER = np.array((92, 100, 92)) / 255

# Ouvertures et portes des flancs : sorte, x arrière, x avant, bas, haut.
COMMUN = ([('trou', x, x + 1.9, 7.8, 9.3) for x in (-96.6, -93.8, -91.2, -88.8)]
          + [('trou', a, b, c, d) for a, b, c, d, _ in BAIES] + [('porte', -88.8, -87.0, 10.5, 14.2),
                                                                 ('porte', -83.6, -81.5, 10.5, 14.2)]
          + [('trou', x, x + 2.0, 12.0 + 0.12 * i, 13.2 + 0.12 * i) for i,
             x in enumerate((79.5, 82.3, 85.1))] + [('trou', 82.6, 86.4, 6.2, 8.0)])
OUVERTURES = {
    TRIBORD: COMMUN + [('trou', a, b, c, d) for a, b, c, d, _ in CREUX[TRIBORD][2:]] + [
        ('trou', -81.1, -79.4, 5.6, 7.5), ('porte', -38.2, -36.0, 16.1, 18.8), ('porte', -35.5, -33.5, 16.1,
            18.8), ('porte', -20.6, -18.3, 11.9, 14.6),
        ('porte', -8.2, -6.2, 11.0, 15.0), ('grille', 2.3, 11.2, 18.9, 21.6), ('trou', 12.4, 13.7, 11.7,
            12.3), ('trou', 17.4, 19.4, 11.7, 12.3),
        ('trou', 20.0, 27.9, 6.4, 8.4), ('trou', 38.5, 39.4, 11.7, 12.4), ('porte', 70.3, 71.8, 19.0, 20.4), ('porte',
            72.2, 73.7, 19.0, 20.4)]
    + [('porte', x, x + 1.3, 12.8, 14.2) for x in np.linspace(-35.1, -22.5, 6)],
    BABORD: COMMUN + [
        ('trou', 54.0, 56.2, 20.0, 21.5), ('trou', 57.0, 59.2, 20.0, 21.5), ('trou', 60.0, 61.3, 20.0, 21.4), ('trou',
            27.8, 30.0, 20.0, 21.5), ('trou', 30.9, 33.0, 20.0, 21.5),
        ('trou', -1.2, 0.8, 18.8, 20.3), ('trou', -1.6, 0.4, 16.6, 18.3), ('trou', 1.0, 3.0, 16.6, 18.3), ('porte',
            -9.0, -5.4, 17.9, 20.7), ('porte', -7.8, -5.9, 12.1, 15.5),
        ('trou', -3.7, -2.7, 13.0, 15.0), ('porte', -46.2, -43.0, 16.5, 18.8), ('porte', -50.0, -46.8, 16.5,
            18.8), ('porte', -75.3, -73.3, 16.8, 19.3), ('grille', -82.1, -78.6, 17.5, 20.8),
        ('trou', 21.0, 29.8, 6.4, 8.4)]
    + [('porte', x, x + 1.3, 12.8, 14.2) for x in np.linspace(-35.1, -22.5, 6)],
}


def coulures(t, a, z, graine, force=1.0, ou=1.0):
    """Coulures verticales : sel et suie, puis rouille, plus rare."""
    k = np.clip(bruit(np.stack([a * 2.6, z * 0.16, 0 * a + graine], 1), graine), 0, 1) ** 2
    t.eclat(-0.13 * k * force * ou)
    k = np.clip(bruit(np.stack([a * 3.7, z * 0.21, 0 * a + 7], 1), graine + 3) - 0.7, 0, 1) * 1.6 * force * ou
    t.c += (ROUILLE.astype(np.float32) - t.c) * np.clip(k, 0, 0.32)[:, None].astype(np.float32)


def vieillir(t, q, graine, force=1.0):
    """Grandes nuances, retouches de peinture, grain."""
    k = 0.045 * bruit(q * 0.09, graine) + 0.03 * bruit(q * np.array((0.4, 0.4, 0.8)),
                                                       graine + 1) + 0.02 * bruit(q * 4.5, graine + 2)
    t.eclat(k * force)


def ouverture(t, d, sorte, a, z, force=1.0):
    """Peint une ouverture dont `d` est la distance signée."""
    if sorte == 'trou':
        t.trait(d - 0.12, CLAIR, l=0.09, force=0.55 * force)
        t.pose(d, SOMBRE * 0.8)
        t.pose(d + 0.3, SOMBRE * 0.5, 0.7)
    elif sorte == 'porte':
        t.pose(d, GRIS * 0.86, 0.75)
        t.trait(d, JOINT * 0.8, l=0.05, force=0.8)
    elif sorte == 'grille':
        t.pose(d - 0.1, GRIS * 0.8)
        t.pose(np.where(np.sin(z * 2 * math.pi / 0.42) > -0.3, np.maximum(d,
            0.11 - np.abs((a / 3.0) % 1 - 0.5) * 3.0), 9.0), np.array((74, 66, 58)) / 255)


def ecrire(t, chaine, h, a, z, a0, z0, couleur, ou=1.0, force=0.95):
    """Texte de hauteur `h`, lu dans le sens de `a` croissant, à partir de (a0, z0)."""
    lire, _ = texte(chaine, h, ppm=60, flou=0.02)
    m = lire(a - a0, z - z0) * ou * force
    t.c += (np.asarray(couleur, np.float32) - t.c) * m[:, None].astype(np.float32)


def peindre_flanc(cote):
    def f(q, flou):
        x, y, z = q.T
        t = Toile(len(q), GRIS, flou)
        g = 401 if cote > 0 else 431
        # Tôles soudées : joints fins, nuance de chacune.
        i, j = np.floor(x / 7.4 + 0.37 * np.floor(z / 2.7)), np.floor(z / 2.7)
        h = np.sin(i * 127.1 + j * 311.7 + g) * 43758.5453
        t.eclat((h - np.floor(h) - 0.5) * 0.045)
        t.trait((z / 2.7 - np.round(z / 2.7)) * 2.7, l=0.015, force=0.28)
        r = x / 7.4 + 0.37 * j
        t.trait((r - np.round(r)) * 7.4, l=0.015, force=0.2)
        # Membrures devinées sous la peinture.
        t.eclat(0.012 * np.sin(x * 2 * math.pi / 0.8))
        vieillir(t, q, g)
        coulures(t, x, z, g + 11, ou=np.clip((92 - x) / 14, 0.15, 1))     # l'étrave, très évasée, en garde peu
        # Hublots et évacuations, avec leur coulure.
        for a in ((35, 39, 41.4, 47, 52.9, 58.8, 64.5, 70.1, 78.7) if cote < 0 else (8, 12, 17, 36, 40, 46, 50, 66,
            70, 74)):
            t.pose(np.hypot(x - a, z - 17.9) - 0.17, SOMBRE)
        for k, a in enumerate(np.arange(-94, 84, 11.3)):
            b, c = a + 3 * math.sin(k * 2.3), 3.4 + 7.5 * ((k * 0.37) % 1)
            t.pose(np.hypot(x - b, z - c) - 0.14, SOMBRE)
            t.eclat(-0.2 * np.exp(-((x - b) / 0.16) ** 2) * np.clip((c - z) * 3, 0, 1) * np.clip(1 - (c - z) / 4.0, 0,
                1))
        for s, a, b, c, d in OUVERTURES[cote]:
            e = boite(x, z, a, b, c, d, 0.28 if s == 'trou' else 0.12)
            ouverture(t, e, s, x, z)
            if s != 'grille':           # coulure sous le seuil
                k = (x > a) & (x < b) & (z < c)
                t.eclat(-0.16 * k * np.exp(-(c - z) / 2.2) * np.clip(bruit(np.stack([x * 5, z * 0.3, 0 * x], 1),
                    7) + 0.4, 0, 1))
        # Petites ouvertures de l'avant, de part et d'autre de l'étrave.
        for a in (2.2, 4.4):
            ouverture(t, np.where(x > 88, boite(np.abs(y), z, a, a + 1.4, 13.4, 14.5, 0.2), 9.0), 'trou', x, z)
        # Rouille de l'écubier et de l'étrave.
        k = np.exp(-((x - 84.4) / 1.4) ** 2) * np.clip((6.4 - z) * 2, 0,
                                                       1) * np.clip(0.45 + bruit(np.stack([x * 4, z * 0.35, 0 * x],
                                                           1), 17), 0, 1)
        k = k + np.exp(-(y / 0.5) ** 2) * (x > 86) * np.clip(1 - z / 6, 0, 1) * 0.8
        t.c += (ROUILLE.astype(np.float32) - t.c) * np.clip(k * 0.75, 0, 0.8)[:, None].astype(np.float32)
        # Marques : numéro de coque à l'avant, nom à l'arrière.
        a = x if cote < 0 else -x
        ecrire(t, 'L9013', 2.3, a, z, 55.0 if cote < 0 else -65.0, 13.9, NOIR * 1.2, ou=z > 9)
        ecrire(t, 'MISTRAL', 1.05, a, z, -95.8 if cote < 0 else 88.0, 5.6, BLANC)
        # Symboles des hélices, sur l'arrière.
        for b in (-90.5,):
            d = np.hypot(x - b, z - 3.4)
            t.pose(np.where(np.abs(np.sin(2 * np.arctan2(z - 3.4, x - b))) > 0.55, d - 0.55, 9.0), NOIR, 0.8)
        # Bande de flottaison : humide et verdie, puis antisalissure.
        k = np.clip(1.5 - z + 0.35 * bruit(q * np.array((0.5, 0, 0)), 23), 0, 1.2) / 1.2
        t.c += (VERT_MER.astype(np.float32) * 0.8 - t.c) * (0.5 * k)[:, None].astype(np.float32)
        t.pose(z - 0.28, CARENE * 0.8)
        # Ourlet du pont.
        t.trait(np.where((z > 20) & ((cote > 0) | (x < -28.8) | (x > 48.5)), z - 21.55, 9.0), JOINT, l=0.03, force=0.5)
        return t.c
    return f


def peindre_carene(q, flou):
    t = Toile(len(q), CARENE, flou)
    t.eclat(0.12 * bruit(q * 0.5, 61) + 0.08 * bruit(q * 2.0, 62))
    return t.c


def peindre_poupe(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS, flou)
    t.trait((z / 2.7 - np.round(z / 2.7)) * 2.7, l=0.015, force=0.28)
    t.trait((y / 4.6 - np.round(y / 4.6)) * 4.6, l=0.015, force=0.22)
    vieillir(t, q, 441)
    coulures(t, y, z, 447, 1.3)
    for a, b, c, d, r in ((-7.7, 7.7, 14.8, 21.1, 0.02), (-7.7, 7.7, 5.2, 9.3, 0.02)):
        e = boite(y, z, a, b, c, d, r)
        t.trait(e - 0.14, CLAIR, l=0.1, force=0.5)
        t.pose(e, SOMBRE)
    for s in (-1, 1):
        ouverture(t, boite(s * y, z, 10.4, 14.0, 8.0, 9.3, 0.6), 'trou', y, z)
        for a in (9.9, 13.4):
            t.pose(np.hypot(s * y - a, z - 7.1) - 0.2, SOMBRE)
        d = np.hypot(s * y - 10.6, z - 3.4)
        t.pose(np.where(np.abs(np.sin(2 * np.arctan2(z - 3.4, s * y - 10.6))) > 0.55, d - 0.55, 9.0), NOIR, 0.8)
        t.trait(np.where(np.abs(s * y - 8.4) < 0.25, (z / 0.4 - np.round(z / 0.4)) * 0.4, 9.0), CLAIR, l=0.03,
                force=0.5, ou=z > 9.6)
    k = np.clip(1.5 - z, 0, 1.2) / 1.2
    t.c += (VERT_MER.astype(np.float32) * 0.8 - t.c) * (0.5 * k)[:, None].astype(np.float32)
    t.pose(z - 0.28, CARENE * 0.8)
    return t.c


def peindre_porte(q, flou):
    a, z, k = q.T
    pan = np.floor(k / 1000)
    t = Toile(len(q), GRIS * 0.93, flou)
    # Raidisseurs verticaux serrés : une arête claire, une ombre.
    p = (a / 0.62) % 1
    t.eclat(np.where(pan == 3, 0.1 * np.clip(1 - np.abs(p - 0.25) * 8, 0, 1) - 0.2 * np.clip(1 - np.abs(p - 0.55) * 6,
        0, 1), 0))
    t.trait(np.where(pan == 3, z - 6.35, 9.0), JOINT, l=0.05, force=0.7)
    t.eclat(0.05 * bruit(np.stack([a, z, 0 * a], 1) * 0.8, 451))
    coulures(t, a, z, 453, 1.8)
    k = np.clip(2.2 - z + 0.5 * bruit(np.stack([a, 0 * a, 0 * a], 1), 455), 0, 1.6) / 1.6
    t.c += (VERT_MER.astype(np.float32) * 0.7 - t.c) * (0.65 * k)[:, None].astype(np.float32)
    t.pose(z - 0.28, CARENE * 0.75)
    return t.c


def peindre_creux(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS * 0.85, flou)
    t.trait((x / 1.6 - np.round(x / 1.6)) * 1.6, SOMBRE, l=0.06, force=0.6)
    t.trait((z / 1.7 - np.round(z / 1.7)) * 1.7, SOMBRE, l=0.03, force=0.4)
    t.eclat(0.1 * bruit(q * 1.3, 461))
    return t.c


def peindre_hangar(teinte, lampes):
    def f(q, flou):
        x, y, z = q.T
        t = Toile(len(q), GRIS * teinte, flou)
        t.trait((x / 2.4 - np.round(x / 2.4)) * 2.4, SOMBRE, l=0.12, force=0.55)
        t.trait((y / 2.6 - np.round(y / 2.6)) * 2.6, SOMBRE, l=0.08, force=0.4)
        t.eclat(0.1 * bruit(q * 0.8, 471))
        # Fond : porte coulissante et son seuil jaune ; tubes d'éclairage au plafond.
        fond = x > POUPE + 12.9
        if lampes > 15:
            t.pose(np.where(fond & (x < POUPE + 13.1), boite(y, z, -6.0, 2.0, 14.8, 20.4), 9.0), SOMBRE * 1.2)
            t.trait(np.where(fond & (x < POUPE + 13.1), boite(y, z, -6.0, 2.0, 14.8, 20.4), 9.0), JAUNE, l=0.1,
                    force=0.7)
        d = np.where(z > lampes, boite((x + 100) % 4.0, np.abs(y), 1.4, 2.6, 5.4, 5.75), 9.0)
        t.pose(d, np.array((250, 232, 170)) / 255)
        t.eclat(-0.3 * np.clip((x - POUPE) / 24, 0, 1))
        return t.c
    return f


def hachures(t, d, x, y, pas=0.9):
    """Bande jaune et noire."""
    t.pose(d, JAUNE)
    t.pose(np.where(np.sin((x + y) * 2 * math.pi / pas / 1.414) > 0.25, d, 9.0), NOIR * 1.3)


def peindre_pont(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), SOL, flou)
    # Revêtement antidérapant : usé en brun, repris par plaques gris-bleu.
    n = bruit(q * 0.055, 501) + 0.5 * bruit(q * 0.16, 502)
    t.c += (np.array((112, 102, 94), np.float32) / 255 - t.c) * np.clip(n * 0.8 + 0.25, 0, 0.75)[:,
        None].astype(np.float32)
    for a, b, c, d in ((57, 66, 1, 12.5), (40, 49, 2, 13), (13, 18.5, 9, 15), (-6, 6, -4.4, 1), (-20, -13, 3, 11),
                       (-60, -47, -4, 13), (-90, -77, -7, 12), (72, 80, -9, -3), (-36, -31, 8, 15)):
        t.pose(boite(x, y, a, b, c, d, 0.1), np.array((104, 111, 118)) / 255, 0.42)
    h = np.sin((np.floor(x / 6.0) * 7.1 + np.floor(y / 2.5) * 3.7) * 127.1) * 43758.5453
    t.eclat((h - np.floor(h) - 0.5) * 0.05)
    t.trait((x / 6.0 - np.round(x / 6.0)) * 6.0, l=0.02, force=0.22, couleur=NOIR)
    t.trait((y / 2.5 - np.round(y / 2.5)) * 2.5, l=0.02, force=0.18, couleur=NOIR)
    t.eclat(0.05 * bruit(q * 0.7, 503) + 0.045 * bruit(q * 6.0, 504))
    # Points d'amarrage.
    d = np.hypot((x / 3.0 - np.round(x / 3.0)) * 3.0, (y / 2.5 - np.round(y / 2.5) + 0.0) * 2.5)
    t.pose(d - 0.12, NOIR, 0.55)
    # Traces de pneus et suie autour des spots.
    for a, b in SPOTS:
        k = np.exp(-(((x - a) / 9) ** 2 + ((y - b) / 5) ** 2)) * np.clip(0.5 + bruit(q * np.array((0.25, 1.6, 0)),
            505), 0, 1)
        t.eclat(-0.13 * k)
    # Ligne d'approche, coupée par les cercles ; cercles, traverses, numéros.
    loin = np.minimum.reduce([np.hypot(x - a, y - b) for a, b in SPOTS]) - 4.0
    for a, b, c in ((63.0, 98.6, 0.0), (-61.0, 72.0, 7.0), (-97.8, -49.0, 0.0)):
        t.pose(np.maximum(boite(x, y, a, b, c - 0.23, c + 0.23), -loin), BLANC, 0.92)
    for k, (a, b) in enumerate(SPOTS):
        t.trait(np.hypot(x - a, y - b) - 3.8, BLANC, l=0.23, force=0.92)
        t.pose(boite(x, y, a + 4.0, a + 4.4, b - 7.8, min(b + 7.8, 14.8)), BLANC, 0.9)
        lire, l = texte(str(k + 1), 2.6, ppm=60, flou=0.02)
        m = lire(b - y + l / 2, x - a + 1.3)
        t.c += (BLANC.astype(np.float32) - t.c) * (0.92 * m)[:, None].astype(np.float32)
    t.pose(boite(x, y, 65.3, 65.7, -1.0, 11.5), BLANC, 0.85)
    for a in (37.5, 6.5, -24.5):                # repères du train
        t.pose(np.minimum(boite(x, y, a - 1.8, a + 1.8, -1.2, -0.95),
                          np.minimum(boite(x, y, a - 0.6, a - 0.35, -2.2, 0.05),
                                     boite(x, y, a + 0.35, a + 0.6, -2.2, 0.05))), BLANC, 0.85)
    for s in (-1, 1):
        t.pose(poly(x, y, [(95.4, s * 6.2), (97.3, s * 4.6), (97.6, s * 4.9), (95.7, s * 6.5)]), BLANC, 0.85)
    # Ligne de sécurité rouge et blanche, le long de l'îlot et des bords.
    for a, b, c in ((49.5, 82.0, -12.4), (-28.0, 49.0, -5.1), (-79.0, -56.0, -12.4), (-43.0, -29.0, -12.4)):
        d = boite(x, y, a, b, c - 0.14, c + 0.14)
        t.pose(d, BLANC, 0.9)
        t.pose(np.where((x % 1.6) < 0.8, d, 9.0), ROUGE_FR, 0.9)
    # Ascenseurs : l'un derrière l'îlot, l'autre à la poupe.
    for a, b, c, d, cotes in ((-55.8, -44.0, -11.6, -4.6, (1, 1, 1)), (-99.2, -82.0, -8.2, 8.8, (0, 1, 1))):
        e = boite(x, y, a, b, c, d)
        i = boite(x, y, a + 1.5 * cotes[0] - (0 if cotes[0] else 3), b - 1.5, c + 1.5 * (c < -8.0 and c > -9), d - 1.5)
        hachures(t, np.maximum(e, -i), x, y)
        t.trait(i, NOIR, l=0.05, force=0.9)
        for k, v in enumerate(np.linspace(c + 2.6, d - 2.6, 5 if d > 0 else 3)):
            m = np.maximum(boite(x, y, a + 1.8 * cotes[0], b - 2.0, v - 0.09, v + 0.09), -loin + 0.3)
            t.pose(m, JAUNE if k % 2 else BLANC, 0.85)
    # Cadre jaune en pointillés près de l'étrave, lettres du navire à la poupe.
    d = np.abs(boite(x, y, 77.5, 80.5, -11.6, -8.2)) - 0.12
    t.pose(np.where(((x + y) % 0.9) < 0.55, d, 9.0), JAUNE, 0.9)
    lire, l = texte('MI', 2.2, ppm=60, flou=0.02)
    m = lire(14.6 - y, x + 90.0) * 0.9
    t.c += (BLANC.astype(np.float32) - t.c) * m[:, None].astype(np.float32)
    # Liseré du bord.
    e = np.where(np.abs(y) > 14, np.abs(y) - bord(x) + 0.35, 9.0)
    t.trait(e, BLANC, l=0.06, force=0.35)
    return t.c


def murs(graine, details=(), base=GRIS, portes=(), vitres=(), force=1.0, toles_=2.6):
    """Murs d'un `loft`. `details` : (sorte, pan, début, fin, bas, haut), en mètres sur le pan ;
    `vitres` : (pans, bas, haut, largeur d'une vitre)."""
    def f(q, flou):
        a, z, k = q.T
        pan, l = np.floor(k / 1000), k % 1000
        t = Toile(len(q), base, flou)
        p = np.stack([a + pan * 31.7, z, pan * 5.3], 1)
        i, j = np.floor(a / 4.8), np.floor(z / toles_)
        h = np.sin(i * 127.1 + j * 311.7 + pan * 74.7 + graine) * 43758.5453
        t.eclat((h - np.floor(h) - 0.5) * 0.05)
        t.trait((z / toles_ - np.round(z / toles_)) * toles_, l=0.015, force=0.3)
        t.trait((a / 4.8 - np.round(a / 4.8)) * 4.8, l=0.015, force=0.22)
        vieillir(t, p, graine, force)
        coulures(t, p[:, 0], z, graine + 5, 0.8 * force)
        for n in portes:
            for b, c in n[1]:           # porte étanche : cadre, poignée
                d = np.where(pan == n[0], boite(a, z, b, b + 0.85, c + 0.2, c + 2.05, 0.18), 9.0)
                t.pose(d, GRIS * 0.72, 0.85)
                t.trait(d, JOINT * 0.7, l=0.045, force=0.9)
        for s, n, b, c, d, e in details:
            ouverture(t, np.where(pan == n, boite(a, z, b, c, d, e, 0.2 if s == 'trou' else 0.08), 9.0), s, a, z)
        for ns, b, c, larg in vitres:
            ici = np.isin(pan, ns)
            n = np.maximum(np.round((l - 0.3) / larg), 1)
            pas = (l - 0.3) / n
            u = np.clip((a - 0.15), 0, None) % pas
            dans = (a > 0.15) & (a < l - 0.15)
            d = np.where(ici & dans, boite(u, z, 0.09 + 0 * u, pas - 0.09, b, c, 0.1), 9.0)
            t.pose(np.where(ici, np.maximum(b - 0.16 - z, z - c - 0.16), 9.0), GRIS * 0.8)
            t.pose(d, VITRE)
            ciel = np.clip((z - b) / (c - b), 0, 1)
            m = np.clip(0.5 - (d + 0.05) / flou, 0, 1) * (0.1 + 0.3 * ciel ** 2)
            t.c += (np.array((132, 152, 166), np.float32) / 255 - t.c) * m[:, None].astype(np.float32)
        return t.c
    return f


def gris(couleur, graine, force=1.0, grain=0.04):
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        t.eclat(force * (0.06 * bruit(q * 0.6, graine) + grain * bruit(q * 5.0, graine + 1)))
        return t.c
    return f


def peindre_toit(q, flou):
    x, y, z = q.T
    t = Toile(len(q), np.array((104, 110, 114)) / 255, flou)
    t.eclat(0.08 * bruit(q * 0.35, 521) + 0.05 * bruit(q * 5.0, 522))
    t.trait((x / 3.0 - np.round(x / 3.0)) * 3.0, l=0.02, force=0.3)
    return t.c


def peindre_filet(q, flou):
    x, d, _ = q.T
    t = Toile(len(q), np.array((108, 114, 116)) / 255, flou)
    # Mailles, puis châssis.
    m = np.minimum(np.abs((x / 0.3) % 1 - 0.5), np.abs((d * 1.35 / 0.3) % 1 - 0.5)) * 0.3
    t.pose(m - 0.03, np.array((70, 74, 76)) / 255, 0.55)
    t.pose(np.minimum(np.abs((x / 2.5) % 1 - 0.5) * 2.5, np.minimum(d, 1 - d) * 1.35) - 0.07, CLAIR)
    return t.c


def peindre_caisson(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS * 0.95, flou)
    c = poly(x, z, [(3.4, 37.4), (3.4, 38.2), (9.3, 41.9), (11.4, 39.0), (11.4, 37.4)])
    a = np.abs(((x * 0.85 + z * 0.53) / 2.6) % 1 - 0.5) * 2.6
    t.pose(np.maximum(c + 0.4, 0.2 - a), SOMBRE)       # treillis : barres claires sur le vide
    t.eclat(0.06 * bruit(q * 1.5, 531))
    return t.c


def peindre_pavillon(q, flou):
    u, _, _ = q.T
    t = Toile(len(q), BLEU_FR, flou / 3)
    t.pose(1 / 3 - u, BLANC_FR)
    t.pose(2 / 3 - u, ROUGE_FR)
    t.eclat(0.07 * np.sin(u * 14))
    return t.c


def galerie():
    """Ouvertures de la galerie, au pied de l'îlot, à tribord (pan 0 des trois blocs) : x arrière, x avant."""
    return [(-23.4, -18.8), (-18.4, -13.8), (-13.4, -8.9), (-2.8, 1.9), (3.1, 7.7), (8.4, 10.7), (11.2, 13.5),
            (14.2, 16.5), (17.1, 19.2), (19.8, 22.0), (25.7, 30.5),
            (34.3, 36.6)]


def sur_galerie(x0, x1):
    return [('trou', 0, a - x0, b - x0, 23.4, 24.7) for a, b in galerie() if x0 < a and b < x1]


PEINTRES = {
    'babord': peindre_flanc(BABORD), 'tribord': peindre_flanc(TRIBORD), 'carene': peindre_carene, 'poupe': peindre_poupe,
    'porte': peindre_porte, 'creux': peindre_creux, 'hangar': peindre_hangar(1.0, 21.0), 'radier': peindre_hangar(0.9,
        9.2),
    'pont': peindre_pont, 'plancher': gris(SOL * 1.08, 541), 'paroi': gris(GRIS * 0.92,
        543), 'toit': peindre_toit, 'filet': peindre_filet,
    'ilot-a': murs(601, sur_galerie(-28.8, -8.5), portes=[(2, [(3.0, PONT), (12.0, PONT)]), (3, [(2.4, PONT)])]),
    'ilot-b': murs(611, sur_galerie(-8.5, 3.0), portes=[(2, [(2.0, PONT), (8.2, PONT)]), (3, [(1.2, PONT)])]),
    'ilot-c': murs(621, sur_galerie(3.0, 40.0), portes=[(2, [(4.0, PONT), (13.0, PONT), (22.0, PONT), (31.0, PONT)])]),
    'ilot-d': murs(631, [('trou', 0, 1.0, 5.4, 23.3, 24.8)], portes=[(4, [(3.0, PONT)]), (2, [(1.4, PONT)])]),
    'corps': murs(641, [('trou', 0, 10.6, 12.2, 25.4, 27.6), ('trou', 0, 17.0, 18.6, 25.4, 27.6),
                        ('porte', 0, 22.0, 24.0, 28.8, 30.0)],
                  portes=[(0, [(5.0, LISSE), (20.8, LISSE)]), (2, [(1.5, LISSE), (26.0, LISSE)]), (3, [(2.8, LISSE)])]),
    'corps-av': murs(651, [('trou', 0, 3.6, 4.9, 33.0, 33.7), ('trou', 0, 6.6, 7.9, 33.0, 33.7),
                           ('trou', 0, 10.4, 12.0, 32.9, 33.9), ('grille', 5, 1.0, 4.0, 34.4, 36.6)],
                     portes=[(2, [(0.6, LISSE + 0.4), (4.9, LISSE + 0.4)]), (5, [(6.8, 33.9)])]),
    'passerelle': murs(661, vitres=[((1, 2, 3), 31.75, 33.35, 1.15), ((4,), 31.75, 33.35, 1.15),
                                    ((0,), 31.75, 33.35, 1.15),
                                    ((0, 1, 2, 3, 4), 36.0, 37.35, 1.15)]),
    'controle': murs(671, vitres=[((2, 3, 4, 5), 28.1, 29.3, 1.2), ((2, 3, 4, 5), 31.4, 32.8, 1.2),
                                  ((0,), 31.4, 32.8, 1.2)]),
    'rouf': murs(681, [(s, p, b, c, 34.4, 36.8) for p, m in ((0, False), (2, True)) for s, b, c in
                       [(s, 14.6 - c if m else b, 14.6 - b if m else c) for s, b,
                        c in (('trou', 5.4, 6.7), ('grille', 7.2, 9.6), ('trou', 10.1, 11.7))]]),
    'mat': murs(691, [('trou', 3, 1.2, 2.6, 39.0, 41.0), ('trou', 1, 1.3, 2.4, 42.5, 43.8)], toles_=2.2),
    'gris': gris(GRIS, 701), 'clair': gris(CLAIR, 703), 'noir': gris(NOIR, 705), 'coffre': gris(GRIS * 0.8, 707,
        1.6), 'caisson': peindre_caisson,
    'barre': gris(CLAIR * 0.98, 709), 'noire': gris(NOIR * 1.1, 711), 'mature': gris(GRIS * 1.02,
        713), 'pied': gris(GRIS * 0.95, 715), 'pot': gris(NOIR * 1.3, 717, 2.0),
    'radeau': gris(BLANC, 719), 'dome': gris(np.array((206, 210, 210)) / 255, 721), 'radar': gris(CLAIR * 0.95, 723),
    'pneumatique': gris(np.array((104, 106, 108)) / 255, 725, 2.0), 'tracteur': gris(np.array((206, 150, 34)) / 255,
        727, 2.0),
    'incendie': gris(np.array((172, 40, 34)) / 255, 729, 2.0), 'pavillon': peindre_pavillon,
}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ilot(); pont(); poupe(); coque()
    modele('pha-mistral', NAVIRE, (1.0, 0.0, 0.0), PEINTRES, SORTIE, ombre=5.0)


main()

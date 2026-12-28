# Porte-avions Charles de Gaulle, R91 (E-01) : construction (voir flotte.py) ; peinture : charles_de_gaulle_peinture.py.
#
# Cotes publiques : 261,5 m de long, 64,4 m de large au pont, 31,5 m à la flottaison, 9,4 m de tirant d'eau ; piste oblique
# de 195 m à 8,5 degrés, deux catapultes de 75 m, deux ascenseurs latéraux de 19 × 12,5 m. Le reste (contour et marques du
# pont, îlot, encorbellements, plates-formes) est relevé sur une vue zénithale et des profils photographiés (approché, à
# vérifier). État d'après la refonte de 2018. Le pont est à la hauteur du catalogue (mod base, navires/charles-de-gaulle.toml).
import math
import numpy as np

from ancres import ancre
from coques import *
from charles_de_gaulle_peinture import FIN, peintres

PONT = 17.0
COURSIVE, GALERIE = 15.6, 14.2      # plancher des coursives du bord, bas de leur paroi
SAILLIE = 1.2                       # largeur des coursives
MUR = 16.9                          # demi-largeur de la coque au-dessus de sa souille

# Bord du pont, de l'arrière à l'avant : (x, distance à l'axe).
POUPE_B, POUPE_T = (-129.0, 14.9), (-122.6, 17.2)
ASCENSEURS = [(-76.5, -57.0), (-10.8, 8.2)]
BORD = {
    BABORD: [POUPE_B, (-97.9, 16.0), (-89.0, 16.9), (-79.8, 18.2), (-58.0, 21.4), (-51.8, 22.6), (-34.0, 23.6), (-24.9, 24.2),
             (0.0, 25.3), (11.0, 27.2), (31.8, 31.4), (41.6, 32.6), (55.1, 32.9), (68.2, 15.7), (94.0, 15.0), (127.6, 12.6)],
    TRIBORD: [POUPE_T, (-115.0, 17.6), (-111.4, 24.6), (-108.0, 26.7), (50.5, 26.6), (59.3, 25.6), (67.5, 22.5), (84.6, 17.8),
              (102.3, 15.8), (123.5, 13.4), (127.6, 12.6)],
}

# Coque, symétrique sous les encorbellements.
ETRAVE = [(-9.4, 109.5), (-7.0, 114.2), (-4.0, 115.2), (0, 113.8), (5.0, 115.5), (8.2, 118.2), (11.3, 122.2), (14.2, 127.4)]
ARRIERE = [(-9.4, -88.0), (-5.0, -108.0), (-2.0, -116.5), (0, -119.0), (3.2, -120.8), (14.2, -122.5)]
HAUT_Y = [(-122.5, 15.6), (-112, 16.6), (-100, MUR), (52, MUR), (62, 16.7), (70, 16.2), (80, 15.6), (90, 14.9), (100, 14.1),
          (110, 13.2), (118, 12.5), (124, 12.0), (126, 11.5), (127, 9.8), (127.3, 6.5), (127.4, 0.0)]
HAUT_Z = [(-122.5, 10.4), (45, 10.4), (52, 10.9), (60, 12.4), (68, 13.6), (76, 14.2), (127.4, 14.2)]
FLOT_Y = [(-119, 11.6), (-108, 13.8), (-90, 15.6), (-40, 15.75), (20, 15.75), (38, 15.1), (54, 13.3), (70, 10.4), (85, 6.9),
          (98, 3.7), (107, 1.6), (113.8, 0.0)]


def au_dessus(gain, souille):
    """Demi-largeur un peu au-dessus de la flottaison : la flottaison, l'évasement de l'avant et la souille du milieu."""
    X = [-119, -108, -90, -78, -72, 28, 40, 54, 70, 85, 98, 107, 113.8]
    s = [0, 0, 0, .1, 1, 1, .3, 0, 0, 0, 0, 0, 0]
    e = [.3, .3, .3, .3, .3, .3, .4, .6, .85, 1.1, 1.15, .8, 0]
    return [(x + (1.4 if x > 113 else 0) * gain, float(lire(FLOT_Y, x)) + a * souille + b * gain) for x, a, b in zip(X, s, e)]


X = [-122.5, -117, -108, -98, -86, -78, -75, -53, -42, -30, -9.3, 15, 28, 40, 48, 55, 62, 68, 75, 82, 89, 95, 101, 106, 110.5, 114.5, 118, 121,
     123.3, 125.1, 126.3, 127.0, 127.3, 127.4]


class Navire:
    def __init__(self):
        self.c = Coque(ETRAVE, ARRIERE, [(HAUT_Y, HAUT_Z), (au_dessus(1.0, .65), 3.1), (au_dessus(.85, 1.6), 2.6),
                                         (au_dessus(.4, 1.6), 1.2), (FLOT_Y, 0.0),
                                         ([(-108, 5.0), (-85, 12.5), (-50, 15.4), (15, 15.4), (45, 12.2), (70, 7.6), (90, 3.8),
                                           (104, 1.7), (115.2, 0.0)], -5.0),
                                         ([(-88, .3), (-65, 7.0), (-35, 10.6), (10, 10.6), (40, 7.0), (66, 3.4), (90, 1.4),
                                           (109.5, 0.0)], -9.4)], X, [(5, 2.1), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1)])
        self.c.P[-1, :, 1] = 0          # étrave fermée : les deux flancs s'y rejoignent

    def bord(self, cote, x):
        return float(np.interp(x, *zip(*BORD[cote])))


def paroi(cote, lignes, plan, sorte=None, sens=None, pas=(1, 1), **k):
    """Paroi d'un bord : `lignes` = rangs de points (x, distance à l'axe, z), de l'arrière à l'avant."""
    P = np.array(lignes, float) * (1, cote, 1)
    u = np.repeat(cumul(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))[:, None], P.shape[1], 1)
    v = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1)
    nappe(P, np.stack([u, v], 2), plan_neuf(plan), sorte or ('babord' if cote > 0 else 'tribord'),
          (0, cote, 0) if sens is None else np.asarray(sens, float) * (1, cote, 1), pas, **k)


def coque(n):
    c = n.c
    # Flancs ; à tribord, un trou derrière chaque baie d'ascenseur, plus grand qu'elle (les couples penchent) : cadre et caissons le couvrent.
    trous = [[j < 4 and any(a + .9 < x0 and x1 < b + 7 for a, b in ASCENSEURS) for j in range(c.rang[1] - c.rang[0])] for x0, x1 in zip(X, X[1:])]
    for i in range(4):
        P = c.P[:, c.rang[i]:c.rang[i + 1] + 1]
        k = np.stack([P[:, 0, 0] - 14 * np.clip((c.u - .6) / .4, 0, 1), 0 * c.u, P[:, 0, 2] + .3], 1)
        flanquer(P, f'bande{i}', k, (2, 2), trous=None if i else (None, trous))
    c.carene(4, densite=.1)
    c.tableau(0, 4)
    # Bulbe, safrans.
    A = [anneau(0, 0, r, r, z - r * 1.1, z + r * 1.1, 2.0, 10) for r, z in ((0, -6.6), (1.5, -6.6), (2.1, -6.8), (1.9, -7.0), (.6, -7.4))]
    for a, x in zip(A, (116.6, 115.8, 112.5, 106.0, 97.0)):
        a[:, 0] = x
    peau(A, 'bulbe', 'carene', (1, 2), densite=.1)
    for s in (-1, 1):
        volume([contour_en(-116.5, -112.0, s * 6.5 - .3, s * 6.5 + .3, -8.4), contour_en(-117.0, -111.0, s * 6.5 - .4, s * 6.5 + .4, -.8)],
               'carene', densite=.1, pas=(0, 0))
        ancre(c.demi, 114.4, 8.4, 3.2, s, 'radar', 'gris')


# ---------------------------------------------------------------------------
# Pont d'envol.


def pont():
    B, T = BORD[BABORD], BORD[TRIBORD]
    k = (T[0][1] + B[0][1]) / (T[0][0] - B[0][0])           # bord arrière, d'équerre avec la piste
    t = [(B[0][0], -B[0][1] + 1e-3), T[0]]
    for a, b in ASCENSEURS:
        t += [(a, 26.7), (a, 27.9), (b, 27.9), (b, 26.7)]
    t = sorted(t + T[1:], key=lambda p: p[0])

    def au(l, x, e):
        return float(np.interp(x + e, *zip(*[(p + 1e-7 * i, y) for i, (p, y) in enumerate(l)])))
    lignes = []
    for x in sorted({p for p, _ in t} | {p for p, _ in B} | {20.0}):
        s = [(au(t, x, e), au(B, x, e)) for e in (-1e-4, 1e-4)]
        s = s[1:] if x <= B[0][0] else s[:1] if x >= 127.59 else s
        lignes += [(x, *s[0])] + ([(x, *s[1])] if len(s) > 1 and abs(s[0][0] - s[1][0]) > .05 else [])
    assert k > 0
    P = np.array([[(x, -a, PONT), (x, b, PONT)] for x, a, b in lignes])
    i = next(j for j, l in enumerate(lignes) if l[0] == 20.0)
    for nom, part in (('ar', P[:i + 1]), ('av', P[i:])):    # deux plans : le pont entier ne tiendrait pas à cette finesse
        nappe(part, part[..., :2], 'pont-' + nom, 'pont', (0, 0, 1), densite=1.12)


def levre(points, sorte='levre', r=1.25):
    """Bord arrondi du pont, le long d'une ligne (x, y) parcourue l'extérieur à droite."""
    P = np.array(points, float)
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    a = np.radians([90, 68, 46, 22, 0, -30])
    G = np.array([[(*(p + m * r * math.cos(t)), PONT - r + r * math.sin(t)) for t in a] + [(*(p - m * .05), PONT - 2 * r)]
                  for p, m in zip(P, n)])
    u = cumul(np.linalg.norm(np.diff(P, axis=0), axis=1))
    v = cumul(np.linalg.norm(np.diff(G[0], axis=0), axis=1))
    for i, s in ((0, -1), (-1, 1)):                         # bouts
        F = np.stack([[(*(P[i] - n[i] * .44), z) for z in G[i, :, 2]], G[i]])
        nappe(F, np.stack([(F[..., :2] - P[i]) @ n[i], F[..., 2]], 2), plan_neuf('bout'), 'gris', (*(d[i] * s), 0), densite=.8)
    nappe(G, [[(x, w) for w in v] for x in u], plan_neuf(sorte), sorte, np.array([(*(p - m * 3), PONT - 1.5) for p, m in zip(P, n)]),
          (1, 2), q=np.array([[(x, w, p[1]) for w in v] for x, p in zip(u, P)]))


def coursives(n):
    """Coursives, leur garde-corps et leur paroi, le long des bords droits du pont."""
    plages = {
        BABORD: [(-128.2, 54.4), (69.0, 127.2)],
        TRIBORD: [(-107.95, -76.5), (-57.0, -10.8), (8.2, 68.9), (83.9, 127.2)],
    }
    for c, L in plages.items():
        for a, b in L:
            Xs = [a, *[x for x, _ in BORD[c] if a + .3 < x < b - .3], b]
            E = [(x, n.bord(c, x)) for x in Xs]
            paroi(c, [[(x, y, PONT), (x, y, COURSIVE)] for x, y in E], 'bordure', 'bordure', densite=.6)
            paroi(c, [[(x, y, COURSIVE), (x, y + SAILLIE, COURSIVE)] for x, y in E], 'coursive', 'plancher', (0, 0, 1), densite=.5)
            paroi(c, [[(x, y + SAILLIE, COURSIVE + .12), (x, y + SAILLIE, GALERIE)] for x, y in E], 'galerie', 'galerie',
                  densite=1.0)
            garde([(x, c * (y + SAILLIE - .04), COURSIVE + .1) for x, y in E], h=1.0, ecart=3.4, r=.04)
            for x, y in (E[0], E[-1]):                      # bouts
                s = -1 if x == a else 1
                quad((x, c * y, GALERIE), (x, c * (y + SAILLIE), GALERIE), (x, c * (y + SAILLIE), COURSIVE), (x, c * y, COURSIVE),
                     (s, 0, 0), 'gris', densite=.5)
    # Derrière la plate-forme des lanceurs de tribord : le seul chant du pont.
    paroi(TRIBORD, [[(x, n.bord(TRIBORD, x), PONT), (x, n.bord(TRIBORD, x), COURSIVE)] for x in (68.9, 84.0)], 'bordure', 'bordure', densite=.6)


def encorbellements(n):
    """Dessous des coursives et du pont, jusqu'à la coque ; caissons de l'arrière à tribord."""
    c = n.c

    def dessous(cote, L, plan):
        # L : (x au bord, distance à l'axe, x à la coque, hauteur du raccord).
        G = []
        for x, y, xh, zh in L:
            h = c.demi(xh, zh) - .06
            G.append([(x, y, GALERIE), (x + (xh - x) * .55, y + (h - y) * .55, GALERIE + (zh - GALERIE) * .46), (xh, h, zh)])
        paroi(cote, G, 'dessous', sens=np.array([[(x + xh) / 2, y * .5, 17.5] for x, y, xh, _ in L]), densite=.8)
    e = SAILLIE
    dessous(BABORD, [(-128.2, 14.9 + e, -122.3, 10.2), (-97.9, 16.0 + e, -97.9, 10.2), (-79.8, 18.2 + e, -79.8, 9.2),
                     (-58.0, 21.4 + e, -58.0, 8.2), (-34.0, 23.6 + e, -34.0, 7.6), (0.0, 25.3 + e, 0.0, 7.4), (11.0, 27.2 + e, 11.0, 7.2),
                     (31.8, 31.4 + e, 31.0, 6.8), (41.6, 32.6 + e, 38.0, 6.6), (54.4, 32.9 + e, 45.0, 6.8), (55.6, 32.6, 48.0, 7.2),
                     (62.0, 23.9, 58.0, 9.8), (68.6, 15.8, 67.6, 13.2)], 'babord')
    dessous(BABORD, [(68.6, 15.7 + e, 67.6, 13.2), (94.0, 15.0 + e, 94.0, 14.1), (110, 13.85 + e, 110, 14.1), (127.2, 12.6 + e, 126.2, 14.1)],
            'babord-av')
    dessous(TRIBORD, [(17.4, 26.7 + e, 17.4, 10.0), (50.5, 26.6 + e, 50.5, 10.4), (59.3, 25.6 + e, 59.3, 11.9), (67.6, 22.5 + e, 67.6, 13.4),
                      (84.8, 17.8 + e, 84.8, 14.1), (102.3, 15.8 + e, 102.3, 14.1), (123.5, 13.4 + e, 123.5, 14.1), (127.2, 12.6 + e, 126.2, 14.1)],
            'tribord')
    # Caissons de tribord, coupés par les ascenseurs : une paroi presque droite, au-dessus du vide.
    haut, bas, zb = 26.6, 23.4, 5.4
    for a, b in ((-121.5, -76.5), (-57.0, -10.8), (8.2, 17.4)):
        Xs = [a, *[x for x in (-115.0, -108.0) if a < x], b]
        w = lambda x: float(np.interp(x, [-121.5, -115, -108], [0, .72, 1])) if a < -100 else 1.0    # il s'arrondit vers la poupe
        h = lambda x: 19.4 + (haut - 19.4) * w(x)
        l = lambda x: 18.2 + (bas - 18.2) * w(x)
        paroi(TRIBORD, [[(x, h(x) + (e if x > -108.5 else 0) + .1, GALERIE), (x, h(x), 13.2), (x, l(x), zb)] for x in Xs], 'caisson')
        paroi(TRIBORD, [[(x, l(x), zb), (x, c.demi(x, zb) - .1, zb)] for x in Xs], 'souille', 'dessous', (0, 0, -1), densite=.4)
        for x, s in ((a, -1), (b, 1)):
            T = [(MUR - .3, PONT - .02), (h(x), PONT - .02), (h(x), GALERIE), (h(x) + (e if x > -108.5 else 0) + .1, GALERIE), (h(x), 13.2), (l(x), zb), (c.demi(x, zb) - .1, zb), (c.demi(x, 8.0) - .1, 8.0)]
            P = np.array([[(x, -(MUR - .3 + h(x)) / 2, 11.0)] * (len(T) + 1), [(x, -p, z) for p, z in T + T[:1]]])
            nappe(P, P[..., 1:], plan_neuf('joue'), 'paroi', (s, 0, 0), densite=.6)
    # Muraille au-dessus de la coque, cachée par les caissons, vue dans les cages des ascenseurs : un trou à chacune.
    for a, b in ASCENSEURS:
        m, z0, z1 = MUR - .05, 6.3, 13.2
        Xs, Z = [a - 1.0, a + 1.6, b - 1.6, b + 1.0], [5.2, 10.4, z1, PONT - .3]
        Z = [5.2, z0, z1, PONT - .3]
        trous = [[i == 1 and j == 1 for j in range(3)] for i in range(3)]
        paroi(TRIBORD, [[(x, m + .12, z) for z in Z] for x in Xs], 'cage', 'cage', pas=(1, 3), trous=trous)      # au loin, baie peinte
        f = 5.0
        k = dict(pas=(0, 0), densite=.6)
        x0, x1 = Xs[1], Xs[2]
        for x, s in ((x0, 1), (x1, -1)):                    # angles coupés de la baie
            for z, t in ((z0, 1), (z1, -1)):
                y = -m - .12
                P = np.array([[(x, y, z), (x + s * 1.9, y, z)], [(x, y, z + t * 1.9), (x + s * .62, y, z + t * .62)]])
                nappe(P, P[..., [0, 2]], plan_neuf('angle'), 'cage', (0, -1, 0), (0, 0))
        quad((x0, -f, z0), (x1, -f, z0), (x1, -f, z1), (x0, -f, z1), (0, -1, 0), 'hangar', **k)
        quad((x0, -f, z0), (x1, -f, z0), (x1, -m - .12, z0), (x0, -m - .12, z0), (0, 0, 1), 'hangar', **k)
        quad((x0, -f, z1), (x1, -f, z1), (x1, -m - .12, z1), (x0, -m - .12, z1), (0, 0, -1), 'hangar', **k)
        for x, s in ((x0, 1), (x1, -1)):
            quad((x, -f, z0), (x, -m - .12, z0), (x, -m - .12, z1), (x, -f, z1), (s, 0, 0), 'hangar', **k)
        # Plate-forme : son âme nervurée, ses glissières.
        bloc(a + .04, b - .04, -27.9, -MUR - .3, 14.5, PONT - .03, 'nervures', 'gris', dessous='dessous')
        for x in (a + .55, b - .55):
            bloc(x - .4, x + .4, -MUR - .75, -MUR, 3.4, PONT - 2.4, 'glissiere', 'gris', densite=.6)
    # Plage basse de l'angle arrière, à tribord du pont.
    L = [(-122.4, 17.0, 19.5), (-115, 17.5, 24.68), (-111.4, 24.0, 26.34), (-108.0, 26.5, 27.9)]
    P = np.array([[(x, -a, GALERIE), (x, -b, GALERIE)] for x, a, b in L])
    nappe(P, P[..., :2], plan_neuf('plage'), 'plancher', (0, 0, 1), densite=.6)
    paroi(TRIBORD, [[(x, y, PONT), (x, y, GALERIE)] for x, y in (POUPE_T, (-115.0, 17.6), (-111.4, 24.6), (-108.0, 26.7))], 'bordure', 'bordure',
          densite=.6)
    garde([(-122.3, -17.3, GALERIE), (-122.3, -19.3, GALERIE), (-115, -24.5, GALERIE), (-108.2, -27.4, GALERIE)])


def bouts(n):
    """Lèvres de l'avant, de la piste oblique et de l'arrière ; murs qui les portent, filets."""
    f = [(127.6, 12.6), (127.6, 6), (127.6, 0), (127.6, -6), (127.6, -12.6)]
    levre([(x, y) for x, y in f[::-1]])
    o = [(55.1, 32.9), (59.5, 26.9), (63.8, 21.0), (68.2, 15.05)]
    levre([(x, y) for x, y in o[::-1]])
    a = [POUPE_B, (-127.4, 7.0), (-125.8, -1.1), (-124.2, -9.2), (POUPE_T[0], -POUPE_T[1])]
    levre(a, 'levre-ar')
    # Mur de l'avant, jusqu'à l'évasement de l'étrave.
    P = np.array([[(127.3, y, 14.6), (127.3, y, 13.4 if abs(y) < 9 else 14.0)] for y in (-12.6, -9, 0, 9, 12.6)])
    nappe(P, P[..., 1:], 'mur-avant', 'galerie-front', (1, 0, 0), densite=.8)
    # Mur de l'arrière, sous la lèvre, en retrait.
    P = np.array([[(x + 1.2, y, z) for z in (14.6, 10.3)] for x, y in ((-128.0, 14.8), (-122.0, -17.0))])
    nappe(P, [[(u, z) for z in (14.6, 10.3)] for u in (0, 32.4)], 'mur-arriere', 'arriere', (-1, 0, 0),
          q=np.array([[(-129, y, z) for z in (14.6, 10.3)] for y in (14.8, -17.0)]), densite=.9)
    # Il croise le tableau à y = -10,64 : surplomb à bâbord, vu d'en dessous ; rebord du tableau à tribord, vu d'en haut.
    P = np.array([[(-126.8, 14.8, 10.3), (-122.0, 14.8, 10.3)], [(-122.0, -10.64, 10.3)] * 2])
    nappe(P, P[..., :2], plan_neuf('sous-arriere'), 'dessous', (0, 0, -1), densite=.4)
    P = np.array([[(-122.0, -10.64, 10.4)] * 2, [(-121.05, -15.65, 10.4), (-122.0, -15.65, 10.4)]])
    nappe(P, P[..., :2], plan_neuf('rebord'), 'gris', (0, 0, 1), densite=.8)
    P = np.array([[(-126.8, 14.8, z), (-122.0, 14.8, z)] for z in (14.6, 10.3)])
    nappe(P, P[..., [0, 2]], plan_neuf('joue-arriere'), 'paroi', (0, 1, 0), densite=.5)
    # Filets de l'avant, de la piste et de l'arrière, presque à plat.
    k = dict(h=-.35, ouvert=1.75, larg=2.2)
    filets([(128.7, y, 15.7) for y in (13.0, -13.0)], **k)
    d = np.array([13.1, -17.85]) / math.hypot(13.1, 17.85)
    m = np.array([-d[1], d[0]])
    p, q = np.array([55.1, 32.9]) + m * 1.15, np.array([68.2, 15.05]) + m * 1.15
    filets([(*p, 15.7), (*q, 15.7)], **k)
    p, q = np.array(POUPE_B), np.array([POUPE_T[0], -POUPE_T[1]])
    d = (q - p) / np.linalg.norm(q - p)
    m = np.array([d[1], -d[0]]) * 1.15
    filets([(*(q + m), 15.7), (*(p + m), 15.7)], **k)


# ---------------------------------------------------------------------------
# Îlot. L'axe de ses mâts est à AXE.

AXE = -18.9
NIVEAU, TERRASSE = 24.1, 32.0       # toit du premier niveau, toit du corps
ABRI, SOCLE, HUNE, TETE = 35.0, 37.4, 46.8, 49.9


def pans(x0, x1, y0, y1, c, ca):
    """Contour du corps : 0 tribord, 1 angle, 2 avant, 3 angle, 4 bâbord, 5 angle arrière, 6 arrière."""
    return [(x0, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + ca, y1), (x0, y1 - ca)]


def ilot():
    # Premier niveau : rouf de l'avant, plus étroit, puis la base, en retrait sous le corps.
    volume([[(50.0, -23.3, PONT), (59.3, -23.3, PONT), (59.3, -16.2, PONT), (50.0, -16.2, PONT)],
            [(50.0, -23.3, NIVEAU + .1), (60.2, -23.3, NIVEAU + .1), (60.2, -16.2, NIVEAU + .1), (50.0, -16.2, NIVEAU + .1)]],
           'rouf', 'toit')
    bloc(15.6, 50.0, -23.3, -12.9, PONT, NIVEAU, 'base', 'toit')
    # Corps, évasé vers le haut.
    bas, haut = pans(23.4, 48.5, -24.4, -12.3, 2.5, 2.5), pans(18.6, 50.4, -26.8, -10.8, 2.9, 4.6)
    loft([(NIVEAU - .1, bas), (TERRASSE, haut)], 'corps', 'toit', dessous='dessous')
    for x in np.arange(25.5, 47, 2.4):                      # goussets sous le débord
        for y, s in ((-23.3, -1), (-12.9, 1)):
            poutre((x, y, NIVEAU - .75), (x, y + s * 1.1, NIVEAU - .1), .12, .3, 'gris', densite=.4, pas=(0, 0))
    # Bandeau du toit et ailerons.
    b = lambda e, z: [(p + e * np.sign(p - 34), q + e * np.sign(q - AXE)) for p, q in pans(18.4, 50.6, -26.9, -10.7, 2.9, 4.6)]
    loft([(TERRASSE, b(0, 0)), (TERRASSE + .15, b(.35, 0))], 'gris', 'toit')
    garde([(p, q, TERRASSE + .15) for p, q in b(.3, 0)], ferme=True, ecart=2.6)
    for x0, x1, y0, y1 in ((50.4, 53.4, -25.6, -21.8), (50.4, 53.4, -16.0, -12.2), (14.6, 18.6, -25.8, -20.0)):
        volume([contour_en(min(max(x0, 17.6), 50.2), min(max(x1, 17.8), 50.4), y0 + .8, y1 - .8, TERRASSE - 1.5), contour_en(x0, x1, y0, y1, TERRASSE - .15), contour_en(x0, x1, y0, y1, TERRASSE + .1)],
               'gris', 'plancher', dessous='dessous', densite=.6)
        o = x1 if x0 > 20 else x0
        i = x0 if x0 > 20 else x1
        garde([(i, y0 + .05, TERRASSE + .1), (o, y0 + .05, TERRASSE + .1), (o, y1 - .05, TERRASSE + .1), (i, y1 - .05, TERRASSE + .1)])
    passerelle(); vigie(44.9, -27.0, -1); vigie(24.2, -10.6, 1); mature(); toits(); abords()


def passerelle():
    """Passerelle haute, au vitrage incliné, sur la terrasse."""
    p = lambda e: pans(42.4, 49.6 + e, -25.2 - e * .5, -12.6 + e * .5, 3.0, .8)
    loft([(TERRASSE + .15, p(-.2)), (TERRASSE + 1.05, p(0)), (TERRASSE + 2.25, p(.35)), (TERRASSE + 2.5, p(.5)), (ABRI, p(.2))], 'passerelle',
         'toit')
    garde([(x, y, ABRI) for x, y in p(.1)], h=.9, ferme=True, ecart=2.6)
    # Vigie de veille : dômes des liaisons par satellite, socle et antenne du radar de veille aérienne.
    for y in (AXE - 3.75, AXE + 3.75):
        barre((46.0, y, ABRI), (46.0, y, ABRI + 1.6), 1.45, 'dome', 16, pas=(1, 2), r2=1.7)
        boule((46.0, y, ABRI + 2.4), 1.85, n=20, bas=-.55)
    volume([contour_en(41.6, 47.0, AXE - 2.0, AXE + 2.0, ABRI), contour_en(42.4, 46.4, AXE - 1.45, AXE + 1.45, ABRI + 2.6),
            contour_en(42.9, 46.0, AXE - 1.2, AXE + 1.2, ABRI + 5.8)], 'socle', 'toit')
    z = ABRI + 5.8
    loft([(z - .5, octogone(44.4, AXE, 1.4)), (z, octogone(44.4, AXE, 2.1)), (z + .12, octogone(44.4, AXE, 2.1))], 'gris', 'plancher',
         dessous='dessous', densite=.6)
    garde([(a, b, z + .12) for a, b in octogone(44.4, AXE, 2.0)], h=.95, ferme=True)
    barre((44.4, AXE, z), (44.4, AXE, z + 1.3), .5, 'pied', 12, pas=(1, 3))
    reflecteur(np.array([44.4, AXE, z + 2.7]), 24.0, 6.8, 2.9)


def reflecteur(c, cap, l, h):
    """Réflecteur grillagé courbe et son cornet, tourné vers `cap` (degrés)."""
    a = math.radians(cap)
    d, g = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
    U, V = np.linspace(-1, 1, 9), np.linspace(-1, 1, 5)
    P = np.array([[c + g * u * l / 2 * (1 - .12 * v * v) + (0, 0, v * h / 2 * (1 - .28 * u * u)) + d * (.95 * u * u + .4 * v * v - .5)
                   for v in V] for u in U])
    q = np.array([[(u * l / 2, v * h / 2, 0) for v in V] for u in U])
    for s in (1, -1):
        nappe(P + d * .02 * s, q[..., :2], 'reflecteur', 'reflecteur', d * s, (2, 2), q=q, lisse=True)
    for u in (0, 2, 4, 6, 8):
        for j in range(4):
            barre(P[u, j], P[u, j + 1], .05, 'mature')
    for j in (0, 4):
        for u in range(8):
            barre(P[u, j], P[u + 1, j], .05, 'mature')
    f = c + d * 2.6 - (0, 0, .7)
    barre(c - (0, 0, 1.35), f, .13, 'mature', 6, pas=(1, 2))
    for s in (-1, 1):
        barre(P[4 + s * 3, 0], f, .05, 'mature')
    volume([[tuple(f + d * x + g * y + (0, 0, z)) for x, y in ((-.3, -.7), (.35, -.7), (.35, .7), (-.3, .7))] for z in (-.3, .3)], 'clair', 'clair',
           dessous='clair', densite=.6, pas=(0, 0))
    volume([[tuple(c - d * 1.0 + d * x + g * y + (0, 0, z)) for x, y in ((-.45, -.9), (.3, -.9), (.3, .9), (-.45, .9))] for z in (-1.3, -.1)], 'gris', 'gris',
           dessous='gris', densite=.6)


def vigie(x, y, s):
    """Cabine vitrée en encorbellement, surmontée de son cylindre dans un cadre : aileron de tribord, vigie de bâbord."""
    e = s * 3.2
    k = lambda x0, x1, d, z: contour_en(x0, x1, y - s * 1.2, y + d, z)
    volume([k(x - 2.2, x + 2.2, e * .55, 25.2), k(x - 3.0, x + 3.0, e, 26.1), k(x - 3.1, x + 3.1, e * 1.06, 28.6), k(x - 3.1, x + 3.1, e * 1.06, 29.0)],
           'vigie', 'toit', dessous='dessous')
    for a, b in ((x - 3.1, x - 2.75), (x + 2.75, x + 3.1)):
        volume([k(a, b, e * .95, 29.0), k(a, b, e * .95, 32.0)], 'gris', 'gris', densite=.6)
    volume([k(x - 3.1, x + 3.1, e * .98, 31.8), k(x - 3.1, x + 3.1, e * .98, 32.15)], 'clair', 'toit', dessous='dessous', densite=.6)
    barre((x, y + e * .55, 29.0), (x, y + e * .55, 31.4), .85, 'pied', 16, pas=(1, 3))
    barre((x, y + e * .55, 29.7), (x, y + e * .55, 30.7), .95, 'clair', 16, pas=(1, 3))


def mature():
    y = AXE
    # Socle du mât, fût, hune.
    volume([contour_en(30.6, 43.2, y - 4.8, y + 4.8, TERRASSE), contour_en(31.4, 42.6, y - 3.4, y + 3.4, SOCLE)], 'mat', 'toit')
    garde([(a, b, SOCLE) for a, b, _ in contour_en(31.5, 42.5, y - 3.3, y + 3.3, 0)], ferme=True)
    f = lambda e, l: [(33.6, y - l), (38.0 + e, y - l), (39.0 + e, y - l * .5), (39.0 + e, y + l * .5), (38.0 + e, y + l), (33.6, y + l)]
    loft([(SOCLE, f(.6, 1.55)), (HUNE - 2.6, f(.2, 1.45)), (HUNE, f(1.2, 2.0))], 'fut', dessous=None)
    c = lambda x0, x1, l, z: contour(x0, x1, l, z)
    volume([[(a, b + y, z) for a, b, z in c(*q)] for q in ((32.4, 43.8, 2.3, HUNE), (31.8, 45.4, 3.2, TETE - .9), (31.8, 45.6, 3.3, TETE))],
           'hune', 'plancher', dessous='dessous')
    garde([(31.9, y - 3.2, TETE), (45.5, y - 3.2, TETE), (45.5, y + 3.2, TETE), (31.9, y + 3.2, TETE)], ferme=True)
    barre((41.6, y, TETE), (41.6, y, TETE + 1.2), 1.7, 'pied', 20, pas=(1, 2), r2=1.95)
    boule((41.6, y, TETE + 2.35), 2.2, n=22, bas=-.6)
    boule((37.2, y - 1.4, TETE + .7), .5, n=10)
    for k in (-1, 1):                                       # conduites et échelle du fût
        poutre((36.0, y + k * 1.75, SOCLE - 5.2), (36.0, y + k * 1.75, HUNE), .5, .45, 'gris', haut=(0, 1, 0), densite=.6)
    for z in np.arange(SOCLE + .4, HUNE, .7):
        barre((34.4, y - 1.75, z), (35.0, y - 1.75, z), .035)
    # Balcon en treillis vers l'arrière, radar de veille au bout.
    x0, x1 = 19.8, 32.0
    for s in (-1, 1):
        w = lambda x: s * float(np.interp(x, [x0, x1], [1.1, 2.6]))
        zb = lambda x: float(np.interp(x, [x0, x1], [TETE - .8, HUNE + .1]))
        X_ = np.linspace(x0, x1, 7)
        for a, b in zip(X_, X_[1:]):
            barre((a, y + w(a), TETE - .1), (b, y + w(b), TETE - .1), .12, 'mature', 4, pas=(1, 2))
            barre((a, y + w(a), zb(a)), (b, y + w(b), zb(b)), .11, 'mature', 4, pas=(1, 2))
            barre((a, y + w(a), TETE - .1), (b, y + w(b), zb(b)), .07, 'mature', 3)
            barre((b, y + w(b), TETE - .1), (b, y + w(b), zb(b)), .07, 'mature', 3)
    P = np.array([[(x0, y - 1.1, TETE), (x0, y + 1.1, TETE)], [(x1, y - 2.6, TETE), (x1, y + 2.6, TETE)]])
    for s in (1, -1):
        nappe(P + (0, 0, .03 * s), P[..., :2], 'balcon', 'plancher', (0, 0, s), densite=.6)
    garde([(x1, y - 2.55, TETE), (x0, y - 1.05, TETE), (x0, y + 1.05, TETE), (x1, y + 2.55, TETE)])
    loft([(TETE, octogone(25.4, y, .9)), (TETE + 1.0, octogone(25.4, y, .75)), (TETE + 1.1, octogone(25.4, y, 1.8)), (TETE + 1.25, octogone(25.4, y, 1.8))],
         'gris', 'plancher', dessous='dessous', densite=.6)
    garde([(a, b, TETE + 1.25) for a, b in octogone(25.4, y, 1.7)], h=.9, ferme=True)
    barre((25.4, y, TETE + 1.2), (25.4, y, TETE + 2.7), .42, 'pied', 12, pas=(1, 3))
    bloc(x0, x1, y - 1.3, y + 1.3, TETE - .6, TETE - .05, 'gris', dessous='dessous', densite=.3, loin=True)
    antenne(np.array([25.4, y, TETE + 3.5]), 62.0, 5.2, 1.6, .7)
    # Mât supérieur : couronnes d'antennes, vergue, plateaux.
    x = 32.4
    barre((x, y, TETE), (x, y, 59.5), .3, 'mature', 10, pas=(1, 2), r2=.24)
    barre((x, y, 59.5), (x, y, 66.4), .2, 'mature', 8, pas=(1, 2), r2=.12)
    anneaux(x, y, [51.8, 54.6, 57.0], .62, .8); anneaux(x, y, [61.6], .75, .7)
    for z, r in ((58.4, 1.5), (60.6, .95), (64.6, .8), (65.6, .7)):
        barre((x, y, z), (x, y, z + .14), r, 'mature', 14, pas=(1, 3))
    for k in np.arange(TETE + .5, 58.4, .8):
        barre((x + .75, y - .22, k), (x + .75, y + .22, k), .035)
    for s in (-1, 1):
        barre((x + .75, y + s * .22, TETE), (x + .75, y + s * .22, 58.4), .035)
    garde([(a, b, 58.5) for a, b in octogone(x, y, 1.4)], h=.9, ferme=True, r=.03)
    vergue(x + .4, y, 58.9, 3.4, .08, 1.0)
    barre((x, y, 58.8), (x + 3.3, y, 58.8), .07, 'mature', 4)
    barre((x + 3.2, y, 58.3), (x + 3.2, y, 59.5), .05, 'mature')
    for a in (45, 135, 225, 315):
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0])
        barre((x, y, 62.8), np.array([x, y, 63.5]) + d * 1.1, .045, 'mature')
    barre((x, y, 66.4), (x, y, 67.6), .05, 'mature'); barre((x + .5, y, 65.7), (x + .5, y, 68.0), .03, 'mature')
    # Tourelle de l'arrière : tronc à pans et antenne plate.
    x = 25.4
    loft([(TERRASSE + .1, octogone(x, y, 3.0, 3.4)), (TERRASSE + 2.6, octogone(x, y, 2.75, 3.1)), (SOCLE + .1, octogone(x, y, 1.6, 1.8))], 'socle', 'toit')
    barre((x, y, SOCLE), (x, y, SOCLE + .7), .55, 'noire', 12, pas=(1, 3))
    antenne(np.array([x, y, SOCLE + 1.35]), 200.0, 3.6, 1.5, .8)
    for s in (-1, 1):                                       # projecteurs, drisses et pavillon
        barre((29.4, y + s * 3.6, TERRASSE), (29.4, y + s * 3.6, TERRASSE + 1.7), .08, 'mature', 5)
        barre((29.2, y + s * 3.6, TERRASSE + 2.0), (29.75, y + s * 3.6, TERRASSE + 2.0), .55, 'clair', 12)
        for k in (.4, .9):
            barre((20.0, y + s * k, TETE - .6), (21.5, y + s * (k + 2.0), TERRASSE + 1.0), .022, 'noire')
    pavillon((21.9, y + 2.4, 33.5), (20.0, y + .7, TETE - .8), 3.4)


def antenne(c, cap, l, h, e):
    """Antenne plate inclinée, tournée vers `cap` (degrés) : longueur, hauteur, épaisseur."""
    a = math.radians(cap)
    d, g = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
    C = lambda z, o, k: [tuple(c + d * (x * e / 2 + o) + g * w * l / 2 * k + (0, 0, z)) for x, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    volume([C(-h / 2, .22, .92), C(h * .1, 0, 1), C(h / 2, -.25, .94)], 'radar', 'radar', dessous='radar', densite=.8)


def toits():
    """Matériel du rouf de l'avant et de la terrasse, grue."""
    for x, y, r in ((52.6, -21.2, .95), (55.4, -18.3, 1.1)):
        dome(x, y, NIVEAU + r + 1.0, r, NIVEAU)
    garde([(50.2, -23.2, NIVEAU + .1), (60.1, -23.2, NIVEAU + .1), (60.1, -16.3, NIVEAU + .1), (50.2, -16.3, NIVEAU + .1)])
    barre((58.4, -19.8, NIVEAU), (58.4, -19.8, NIVEAU + 1.2), .3, 'pied', 10)
    bloc(57.7, 59.1, -20.6, -19.0, NIVEAU + 1.2, NIVEAU + 1.9, 'clair', densite=.6, pas=(0, 0))
    radar(56.8, -22.3, NIVEAU + .1, 2.2, 30, .8)
    for y in (-22.0, -16.4):
        fouet(52.6, y, TERRASSE, 6.2, -1.8, .045)
    fouet(52.9, -24.8, TERRASSE, 5.4, -2.0, .045)
    for x, y in ((21.5, -24.8), (28.5, -25.0), (39.5, -25.2), (36.0, -12.6), (30.0, -12.4)):
        bloc(x - .7, x + .7, y - .45, y + .45, TERRASSE + .1, TERRASSE + 1.1, 'coffre', densite=.6, pas=(0, 0))
    dome(20.8, -13.6, TERRASSE + 1.8, .7, TERRASSE)
    radar(16.2, -23.0, TERRASSE + .1, 2.6, -20, .7)
    # Terrasse arrière du premier niveau, et ses échelles.
    garde([(23.0, -23.2, NIVEAU), (15.7, -23.2, NIVEAU), (15.7, -13.0, NIVEAU), (23.0, -13.0, NIVEAU)])
    bloc(18.4, 23.0, -22.0, -15.0, NIVEAU, NIVEAU + 2.6, 'coffret', 'toit', densite=.7)
    dome(17.2, -14.6, NIVEAU + 2.0, .75, NIVEAU)
    escalier((16.6, -11.9, PONT), (22.0, -11.9, NIVEAU - .2), .9, 'gris')
    bloc(22.0, 24.0, -12.9, -11.3, NIVEAU - .35, NIVEAU - .2, 'gris', 'plancher', dessous='dessous', densite=.6, pas=(0, 0))
    # Grue : fût, plate-forme, flèche couchée le long de l'îlot.
    x, y = 13.6, -24.6
    barre((x, y, PONT), (x, y, PONT + 5.4), 1.0, 'mature', 16, pas=(1, 2))
    loft([(PONT + 5.2, octogone(x, y, 1.2)), (PONT + 5.6, octogone(x, y, 2.0)), (PONT + 5.75, octogone(x, y, 2.0))], 'gris', 'plancher', dessous='dessous',
         densite=.6)
    garde([(a, b, PONT + 5.75) for a, b in octogone(x, y, 1.95)], h=1.0, ferme=True)
    barre((x, y, PONT + 5.7), (x, y, PONT + 8.4), .95, 'mature', 16, pas=(1, 2))
    p, q = np.array([x + .3, y - .4, PONT + 8.6]), np.array([x + 17.5, y - 2.6, PONT + 8.3])
    m = p + (q - p) * .55
    poutre(p, m, 1.0, 1.35, 'fleche'); poutre(m, q, .75, 1.0, 'fleche')
    barre((x + .6, y - .4, PONT + 6.8), p + (q - p) * .32 - (0, 0, .5), .22, 'mature', 8, pas=(1, 2))
    barre(q - (.3, 0, .3), q - (.3, 0, 2.6), .05, 'noire')
    bloc(q[0] - .75, q[0] + .15, q[1] - .3, q[1] + .3, q[2] - 3.4, q[2] - 2.5, 'crochet', densite=.6, pas=(0, 0))


def abords():
    """Au pied de l'îlot : tracteurs, groupes, engins d'incendie, caisses ; rien aux places des avions."""
    for i in range(6):
        engin(26.6 - 3.7 * i, -7.6, 'engin-jaune')
    for x, y in ((12.4, -13.4), (12.6, -11.0), (10.8, -15.9)):
        engin(x, y, 'engin-jaune', .9)
    for x, y in ((31.4, -10.2), (29.0, -10.0), (22.6, -5.4)):
        engin(x, y, 'engin-rouge', 1.15)
    for i, x in enumerate(np.arange(37.6, 48.0, 1.75)):     # conteneurs souples et palettes, bâchés
        bloc(x - .72, x + .72, -11.4, -9.7 + .25 * (i % 2), PONT, PONT + 1.15 + .2 * ((i * 5) % 3), 'bache', densite=.9, pas=(0, 0))
    # Coursive de tribord : conteneur, coffres.
    bloc(52.0, 56.2, -25.9, -24.1, PONT, PONT + 2.1, 'atelier', 'toit', pas=(1, 1))
    for x, l, s in ((47.6, 2.4, 'coffre'), (43.0, 1.8, 'bache'), (39.4, 1.6, 'coffre'), (32.0, 2.6, 'grue-pont'), (24.6, 1.8, 'bache')):
        bloc(x - l / 2, x + l / 2, -25.6, -24.4, PONT, PONT + 1.0, s, densite=.6, pas=(0, 0))
    garde([(18.5, -26.4, PONT), (50.0, -26.4, PONT), (58.6, -25.5, PONT), (66.4, -22.8, PONT)], ecart=3.0)
    # Grue de relevage du pont, devant l'îlot.
    x, y = 54.4, -13.2
    bloc(x - 3.0, x + 3.0, y - 1.1, y + 1.1, PONT + .55, PONT + 1.3, 'grue-pont', densite=.8)
    bloc(x + 1.6, x + 2.9, y - 1.05, y + .1, PONT + 1.3, PONT + 2.5, 'cabine', 'grue-pont', densite=.8)
    bloc(x - 2.4, x + .2, y - .85, y + .85, PONT + 1.3, PONT + 2.1, 'grue-pont', densite=.8, pas=(0, 0))
    poutre((x - 1.9, y + .3, PONT + 2.3), (x + 4.2, y + .3, PONT + 3.0), .6, .65, 'grue-pont', densite=.7)
    for i in (-2.1, -.9, 1.9):
        for j in (-1.0, 1.0):
            barre((x + i, y + j - .18, PONT + .5), (x + i, y + j + .18, PONT + .5), .5, 'noire', 12)


# Profil d'un engin de pont, de l'arrière à l'avant : x, dessus, demi-largeur, bas (m, depuis le sol).
PROFIL = [(-1.5, .7, .77, .36), (-1.46, .81, .82, .28), (-1.36, .87, .85, .24), (-1.02, .87, .85, .24), (-.97, .64, .85, .24), (-.08, .62, .85, .24),
          (0, .94, .85, .24), (.12, .99, .85, .24), (1.05, .96, .85, .24), (1.33, .91, .84, .24), (1.44, .87, .81, .28), (1.5, .79, .76, .36)]


def engin(x, y, s, k=1.0):
    """Tracteur ou engin d'incendie de pont : caisse basse arrondie, poste ouvert, roues. Peinture : q = repère de l'engin."""
    def pose(P):
        return np.asarray(P, float) * k + (x, y, PONT)

    def section(X, h, b, z, r=.1):
        a = np.radians([0, 30, 60, 90])
        d = [(X, b, z), *[(X, b - r + r * math.cos(t), h - r + r * math.sin(t)) for t in a]]
        return [(p, -q, w) for p, q, w in d] + d[::-1]
    G = np.array([section(*l) for l in PROFIL])
    u = cumul(np.linalg.norm(np.diff(G[:, 4], axis=0), axis=1))
    v = cumul(np.linalg.norm(np.diff(G[3], axis=0), axis=1))
    o = dict(pas=(0, 0), densite=FIN)
    nappe(pose(G), [[(a, b) for b in v] for a in u], 'caisse-' + s, s, pose([(l[0], 0, .4) for l in PROFIL]), q=G, **o)
    for i, d, nom in ((-1, 1, 'nez-'), (0, -1, 'cul-')):    # faces de l'avant et de l'arrière
        F = np.stack([G[i][:5], G[i][:4:-1]], 1)
        nappe(pose(F), F[..., 1:], nom + s, s, (d, 0, 0), q=F, **o)
    t = np.linspace(0, 2 * math.pi, 11)
    R = [(.34, .6, .6), (.34, .87, .34), (.29, .905, .29), (0, .875, 0)]        # rayon, écart à l'axe, rayon sur la peinture
    for a in (-.92, .92):
        for c in (-1, 1):
            P = [[(a + r * math.cos(p), c * w, .34 + r * math.sin(p)) for p in t] for r, w, _ in R]
            U = np.array([[(m * math.cos(p), m * math.sin(p), 0) for p in t] for _, _, m in R])
            nappe(pose(P), U[..., :2], 'roue', 'roue', pose([(a, c * w, .34) for w in (.5, .6, .7, .7)]), q=U, **o)
    m = dict(pas=(0, 0), densite=2.0)
    b = lambda x0, x1, e, z: [pose(p) for p in contour_en(x0 + e, x1 - e, -.3 + e, .3 - e, z)]
    volume([b(-.84, -.36, 0, .6), b(-.84, -.36, 0, .76), b(-.84, -.36, .05, .81)], 'noir', 'noir', plan='assise', **m)
    volume([b(-.98, -.84, .02, .7), b(-1.02, -.88, 0, 1.18), b(-1.0, -.9, .03, 1.26)], 'noir', 'noir', plan='dossier', **m)
    barre(pose((.05, 0, .9)), pose((-.13, 0, 1.17)), .03 * k, 'noire')
    barre(pose((-.115, 0, 1.15)), pose((-.13, 0, 1.175)), .19 * k, 'noire', 10)
    barre(pose((-1.2, .6, .85)), pose((-1.2, .6, 1.62)), .022 * k, 'noire')
    barre(pose((-1.2, .6, 1.6)), pose((-1.2, .6, 1.74)), .055 * k, 'gyrophare', 8)
    if s == 'engin-rouge':                                  # bouteilles de poudre, en travers
        for a in (-1.33, -1.09):
            barre(pose((a, -.52, .98)), pose((a, .42, .98)), .125 * k, 'clair', 10)


# ---------------------------------------------------------------------------
# Plates-formes du bord et leur matériel.


def silo(L, cote):
    """Plate-forme des lanceurs verticaux : `L` = contour du dessus (x, distance à l'axe), de l'arrière à l'avant."""
    x = [a for a, _ in L]
    m = (min(x) + max(x)) / 2
    haut = [(a, cote * b) for a, b in L]
    bas = [(m + (a - m) * .86, cote * (min(17.5 + (b - 17.5) * .72, b))) for a, b in L]
    if cote < 0:
        haut, bas = haut, bas
    else:
        haut, bas = haut[::-1], bas[::-1]
    volume([[(*p, 7.2) for p in [(m + (a - m) * .6, b * .8) for a, b in bas]], [(*p, 9.2) for p in bas], [(*p, 16.1) for p in haut]], 'silo', 'dessus-silo',
           dessous='dessous')
    garde([(a, b, 16.1) for a, b in haut], h=1.0)


def plateforme(cote, x0, x1, y1, z, h=1.9, y0=None, retrait=.8, sorte='gris'):
    """Plate-forme en saillie du bord : plancher à `z`, caisson dessous, garde-corps."""
    y0 = y0 if y0 is not None else float(np.interp((x0 + x1) / 2, *zip(*BORD[cote]))) - .2
    k = lambda a, b, d, w: contour_en(a, b, cote * y0, cote * d, w)
    volume([k(x0 + retrait, x1 - retrait, y0 + (y1 - y0) * .55, z - h), k(x0, x1, y1, z - .5), k(x0, x1, y1, z)], sorte, 'plancher', dessous='dessous', densite=.7)
    garde([(x0 + .05, cote * (y0 + 1.2), z), (x0 + .05, cote * (y1 - .05), z), (x1 - .05, cote * (y1 - .05), z), (x1 - .05, cote * (y0 + 1.2), z)])


def canon(x, y, z, s):
    """Affût téléopéré de 20 mm."""
    barre((x, y, z), (x, y, z + .8), .5, 'gris', 12, pas=(1, 3), r2=.38)
    bloc(x - .55, x + .55, y - .5, y + .5, z + .8, z + 1.6, 'clair', densite=.7, pas=(0, 0))
    barre((x + .2, y + s * .3, z + 1.25), (x + .5, y + s * 2.9, z + 1.5), .06, 'noire', 6)
    bloc(x - .95, x - .55, y - .3, y + .3, z + .9, z + 1.5, 'noir', densite=.5, pas=(0, 0))


def bords(n):
    silo([(68.4, 22.4), (71.9, 25.6), (79.2, 24.0), (84.4, 18.0)], TRIBORD)
    silo([(-19.6, 24.4), (-18.8, 29.6), (-9.8, 29.8), (-8.8, 24.8)], BABORD)
    # Radeaux de survie, par grappes de deux rangs, le long des coursives.
    grappes = {TRIBORD: [(44.6, 8, 2.05), (13.2, 2, 2.1), (-28.6, 6, 2.2), (-107.0, 3, 2.1), (-46.0, 3, 2.1)],
               BABORD: [(11.6, 10, 2.1), (-61.2, 3, 2.1), (-71.6, 4, 2.1), (-114.0, 3, 2.1)]}
    for c, L in grappes.items():
        for x0, m, e in L:
            for i in range(m):
                x = x0 + e * i
                y = n.bord(c, x) + SAILLIE + .5
                for z in (15.25, 14.3):
                    radeau(x, c * y, z, .44, 1.55)
            for x in (x0 - .9, x0 + e * (m - 1) + .9):
                barre((x, c * (n.bord(c, x) + SAILLIE), 13.9), (x, c * (n.bord(c, x) + SAILLIE + .8), 13.9), .07, 'gris', 4)
    # Bâbord, de l'avant à l'arrière : affût, bras de l'optique d'appontage, plates-formes, dôme de l'angle.
    plateforme(BABORD, 2.0, 7.4, 29.6, 14.8); canon(4.7, 28.2, 14.8, 1)
    plateforme(BABORD, -6.8, -1.6, 31.2, 14.8, 2.6)
    poutre((-4.2, 30.6, 14.9), (-4.2, 34.0, 15.4), .9, .7, 'gris', densite=.7)
    bloc(-5.5, -2.9, 33.4, 34.0, 14.9, 16.9, 'optique', 'gris', densite=.9)
    plateforme(BABORD, -50.8, -44.6, 27.4, 14.6); canon(-47.6, 26.2, 14.6, 1)
    plateforme(BABORD, -78.6, -72.4, 23.6, 14.4); mitrailleuse((-75.4, 22.4, 14.4), 95)
    plateforme(BABORD, -105.0, -99.0, 20.8, 14.6); bloc(-103.4, -100.8, 18.0, 19.6, 14.6, 16.4, 'coffre', densite=.6)
    plateforme(BABORD, -127.6, -124.0, 19.2, 14.4, y0=15.0, retrait=.5); dome(-125.8, 18.0, 16.6, 1.05, 14.4)
    dome(-119.4, -20.6, 16.8, 1.2, GALERIE); dome(-112.8, -24.4, 15.9, .7, GALERIE)
    # Tribord : affût au pied de l'îlot, plates-formes basses, antennes fouets rabattues vers la mer.
    plateforme(TRIBORD, 31.0, 38.0, 30.0, 14.4, 2.4); canon(35.6, -28.8, 14.4, -1)
    mitrailleuse((32.6, -28.9, 14.4), -90)
    for x0, x1, z, y in ((40.0, 61.0, 8.7, 20.2), (19.4, 28.6, 9.0, 20.0), (8.8, 15.6, 6.2, 20.6)):
        P = [n.c.demi(x, z) - .2 for x in (x0, x1)]
        volume([[(x0, -P[0], z - .9), (x0, -P[0] - 1.0, z - .9), (x1, -P[1] - 1.0, z - .9), (x1, -P[1], z - .9)][::-1],
                [(x0, -P[0], z - .25), (x0, -y, z - .25), (x1, -y + .8, z - .25), (x1, -P[1], z - .25)][::-1],
                [(x0, -P[0], z), (x0, -y, z), (x1, -y + .8, z), (x1, -P[1], z)][::-1]], 'gris', 'plancher', dessous='dessous', densite=.6)
        garde([(x0, -P[0], z), (x0 + .05, -y + .06, z), (x1 - .05, -y + .86, z), (x1, -P[1], z)])
    semi_rigide(12.2, -19.0, 6.3, 5.8, 2.2)
    volume([contour_en(-91.0, -85.4, -23.6, -25.4, 8.2), contour_en(-91.6, -84.8, -23.6, -27.0, 9.2), contour_en(-91.6, -84.8, -23.6, -27.0, 9.45)], 'gris', 'plancher',
           dessous='dessous', densite=.6)
    garde([(-91.55, -24.6, 9.45), (-91.55, -26.95, 9.45), (-84.85, -26.95, 9.45), (-84.85, -24.6, 9.45)])
    for x in (19.6, 21.2, 22.8, 24.4):                      # manches du ravitaillement à la mer
        u = np.linspace(0, 1, 13)
        tuyau([(x + 1.3 * t, -28.0 + 10.0 * t, 14.4 - 22.5 * t * (1.24 - t)) for t in u], .13, 'noire', 6, (2, 2), lisse=True)
    for x, l in ((124.4, 9.6), (121.8, 9.6), (110.4, 9.2), (93.6, 10.4), (-38.6, 9.8)):
        y = n.bord(TRIBORD, x) + SAILLIE
        if x != 121.8:
            a, b = (x - 4.0, x + 1.4) if x == 124.4 else (x - 1.8, x + 1.8)
            volume([contour_en(a + .6, b - .6, -y + .4, -y - .9, 14.2), contour_en(a, b, -y + .4, -y - 1.7, 15.3), contour_en(a, b, -y + .4, -y - 1.7, 15.5)],
                   'gris', 'plancher', dessous='dessous', densite=.6)
        barre((x, -y - .9, 15.5), (x, -y - .9, 16.3), .22, 'clair', 8)
        barre((x, -y - .7, 16.2), (x - .3, -y - l * .92, 16.2 + l * .38), .075, 'mature', 5, r2=.03)
    # Bâbord : embarcations sous l'encorbellement, sur leurs berceaux.
    for x in (-66.0, -57.0):
        z = 7.4
        y = n.c.demi(x, z) - .2
        volume([contour_en(x - 3.4, x + 3.4, y, y + 2.0, z - .9), contour_en(x - 4.0, x + 4.0, y, y + 3.4, z - .25), contour_en(x - 4.0, x + 4.0, y, y + 3.4, z)],
               'gris', 'plancher', dessous='dessous', densite=.6)
        garde([(x - 4.0, y, z), (x - 4.0, y + 3.35, z), (x + 4.0, y + 3.35, z), (x + 4.0, y, z)], h=.9)
        semi_rigide(x, y + 1.7, z, 6.6, 2.4)
        for k in (-2.0, 2.0):
            poutre((x + k, y + .2, z + 3.9), (x + k, y + 3.2, z + 4.0), .3, .35, 'gris', densite=.5, pas=(0, 0))
            barre((x + k, y + 2.0, z + 3.8), (x + k, y + 1.8, z + 1.3), .03, 'noire')
    for x0, x1, z in ((-40.0, -22.0, 8.4), (14.0, 30.0, 7.8)):
        y = n.c.demi(x0, z) - .2
        volume([contour_en(x0 + .5, x1 - .5, y, y + 1.0, z - .8), contour_en(x0, x1, y, y + 2.2, z - .2), contour_en(x0, x1, y, y + 2.2, z)], 'gris', 'plancher',
               dessous='dessous', densite=.5)
        garde([(x0, y, z), (x0 + .05, y + 2.15, z), (x1 - .05, y + 2.15, z), (x1, y, z)], ecart=3.0)
    # Tableau : plage des amarres, échelle, mât de pavillon.
    for y in (-11.5, 11.0):
        bloc(-124.0, -122.0, y - 2.6, y + 2.6, 5.9, 6.1, 'gris', 'plancher', dessous='dessous', densite=.6)
        garde([(-122.0, y - 2.55, 6.1), (-123.95, y - 2.55, 6.1), (-123.95, y + 2.55, 6.1), (-122.0, y + 2.55, 6.1)])
    for k in (-.25, .25):
        barre((-121.9, 5.6 + k, .4), (-122.9, 5.6 + k, 10.3), .05)
    for z in np.arange(.8, 10.2, .6):
        barre((-121.95 - z * .1, 5.35, z), (-121.95 - z * .1, 5.85, z), .04)
    a, b = np.array([-126.6, 1.6, PONT - .2]), np.array([-129.6, 1.6, PONT + 6.0])
    barre(a, b, .07, 'mature', 5)
    pavillon(a, b, 3.6)


def porte_avions():
    n = Navire()
    coque(n); pont(); bouts(n); coursives(n); encorbellements(n); ilot(); bords(n)
    return peintres()

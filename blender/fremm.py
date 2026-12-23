# FREMM, classe Aquitaine (E-01) : construction et peinture (voir flotte.py). Deux versions : lutte anti-sous-marine
# (Aquitaine, D650) et défense aérienne renforcée (Lorraine, D657).
#
# Cotes publiques : 142,2 m de long, 20 m de large, 5 m de tirant d'eau ; le reste (ligne de carène, superstructure,
# mâts) est relevé sur un profil et des photographies (approché, à vérifier).
import math
import numpy as np

from coques import *

POUPE, PROUE = -71.1, 71.1
TOIT_AR, TOIT, LISSE, ABRI = 12.6, 12.9, 13.8, 15.4     # toit du hangar, des roufs, leur pavois, toit de la passerelle

ETRAVE = [(-5.0, 55.0), (-2.5, 57.8), (0, 60.3), (2.0, 62.0), (3.8, 64.2), (5.6, 66.7), (6.8, 68.5), (8.0, PROUE)]
ARRIERE = [(-5.0, -58.0), (-1.6, -68.6), (0, -69.9), (3.5, -71.0), (5.5, POUPE)]
GENOU_Z = [(POUPE, 3.5), (-20, 3.6), (5, 3.9), (18, 4.5), (28, 5.35), (37, 6.1), (53, 7.1), (62, 7.55), (PROUE, 7.92)]
GENOU_Y = [(POUPE, 8.2), (-60, 9.0), (-45, 9.65), (-25, 10.0), (0, 10.0), (18, 9.7), (30, 9.1), (40, 8.1), (50, 6.4),
           (58, 4.5), (64, 2.7), (68, 1.3), (70, .5), (PROUE, .03)]
LIVET_Z = [(POUPE, 5.5), (-46, 5.5), (-20, 6.0), (10, 6.8), (30, 7.3), (50, 7.75), (62, 7.95), (PROUE, 8.05)]
FLOT_Y = [(-69.9, 6.7), (-55, 8.5), (-25, 9.3), (0, 9.4), (15, 8.8), (28, 7.3), (38, 5.4), (47, 3.4), (54, 1.8),
          (58.5, .6), (60.3, .03)]


def fruit(x):
    """Pente du flanc au-dessus de l'arête : il rentre de tant par mètre de hauteur."""
    return pchip([POUPE, -55, -40, 20, 45, 60, PROUE], [.46, .32, .26, .26, .16, .02, 0], x)


def livet_y():
    X = np.array([POUPE, -60, -45, -25, 0, 18, 30, 40, 50, 58, 64, 68, 70, PROUE])
    y = lire(GENOU_Y, X) - fruit(X) * (lire(LIVET_Z, X) - lire(GENOU_Z, X))
    return list(zip(X, y))


X = [POUPE, -64, -55, -45.8, -30, -12, 5, 18, 26, 32, 38, 44, 49.5, 54.5, 59, 62.5, 65.5, 67.8, 69.4, 70.4, PROUE]
LIGNES = [(livet_y(), LIVET_Z), (GENOU_Y, GENOU_Z), (FLOT_Y, 0.0),
          ([(-68.6, 5.4), (-50, 7.9), (-20, 8.9), (5, 8.8), (25, 6.2), (40, 3.6), (50, 1.7), (57.8, .03)], -2.5),
          ([(-58, .5), (-45, 3.0), (-20, 5.0), (0, 5.0), (25, 2.6), (42, .9), (55, .03)], -5.0)]

HANGAR = lambda z: -45.8 + 1.6 * (z - 5.5) / 7.1            # murs inclinés de l'arrière et de l'avant
FRONT = lambda z: 29.9 - 2.4 * (z - 7.3) / 8.1


class Navire:
    def __init__(self):
        self.c = Coque(ETRAVE, ARRIERE, LIGNES, X, [(0, 1), (3, 1.55), (0, 1), (0, 1)])

    def arete(self, x):
        """Seconde arête du flanc : basse à l'avant, elle monte jusqu'au toit."""
        return np.maximum(pchip([-46, -6, 8, 25, 30], [12.0, 11.7, 10.0, 7.4, 7.3], x), self.c.livet(x)[1] + .04)

    def y(self, x, z):
        """Demi-largeur de la superstructure."""
        y, bas = self.c.livet(x)
        a = self.arete(x)
        return y - .26 * (np.minimum(z, a) - bas) - .20 * np.maximum(z - a, 0)


def superstructure(n):
    c = n.c
    # Muraille d'un seul tenant, du livet au toit ; plus haute sous la passerelle.
    Xa = [None, -36, -30, -27.8, -27.2, -20, -12, -6, 1, 5, 8, 13]
    Xb = [13, 18, 23, 26, None]
    for nom, Xs, hauts in (('muraille-ar', Xa, lambda x: [TOIT_AR if x < -27.5 else LISSE]),
                           ('muraille-av', Xb, lambda x: [LISSE, ABRI])):
        P = []
        for k, x in enumerate(Xs):
            bord = (HANGAR if k == 0 else FRONT) if x is None else (lambda z, x=x: x)
            x0 = -45 if x is None and k == 0 else 29 if x is None else x
            zs = [float(c.livet(bord(6.0 if x0 < 0 else 7.3))[1]), float(n.arete(x0)), *hauts(x0)]
            P.append([(bord(z), float(n.y(bord(z), z)), z) for z in zs])
        P = np.array(P)
        flanquer(P, nom, np.stack([P[:, 0, 0], 0 * P[:, 0, 0], 0 * P[:, 0, 0] + 8], 1), (1, 1))
    # Mur du hangar, front de la passerelle, son dos.
    for bord, z0, z1, sorte, s in ((HANGAR, 5.5, TOIT_AR, 'hangar', -1), (FRONT, 7.3, ABRI, 'front', 1)):
        P = np.array([[(bord(z), k * float(n.y(bord(z), z)), z) for k in (-1, 1)] for z in (z0, z1)])
        nappe(P, P[..., 1:] - P[..., 1:].min(axis=(0, 1)), sorte, sorte, (s, 0, 0))
    y = [float(n.y(13.0, z)) for z in (TOIT, ABRI)]
    quad((13, -y[0], TOIT), (13, y[0], TOIT), (13, y[1], ABRI), (13, -y[1], ABRI), (-1, 0, 0), 'gris', densite=0.6)
    # Toits, et pavois des roufs.
    for x0, x1, z in ((HANGAR(TOIT_AR), -27.4, TOIT_AR), (-27.4, 13.0, TOIT), (13.0, FRONT(ABRI), ABRI)):
        Xs = np.array([x0, *[x for x in (-36, -20, -12, -6, 1, 8, 18, 23) if x0 < x < x1], x1])
        P = np.array([[(x, s * float(n.y(x, z)), z) for s in (-1, 1)] for x in Xs])
        nappe(P, P[..., :2], plan_neuf('toit'), 'toit', (0, 0, 1), densite=0.75)
    P = np.array([[(x, float(n.y(x, LISSE)) - e, z) for e, z in ((0, LISSE), (.12, LISSE), (.12 - .2 * (LISSE - TOIT),
                                                                                       TOIT))]
                  for x in (-27.2, -20, -12, -6, 1, 8, 13)])
    nappe(P, [[(x[0][0], v) for v in (0, .12, 1.05)] for x in P], 'pavois-roufs', 'pavois', (0, -1, .5), (2, 1),
          miroir=True, densite=0.6)
    quad((-27.3, -6.0, TOIT_AR), (-27.3, 6.0, TOIT_AR), (-27.3, 6.0, TOIT), (-27.3, -6.0, TOIT), (-1, 0, 0), 'gris',
         (0, 0), 0.6)
    # Encorbellements sous la passerelle, étagères des ravitaillements à la mer.
    for s in (-1, 1):
        y = float(n.y(13.0, 12.6))
        k = lambda x0, x1, e: [(x0, s * (y - .7)), (x1, s * (y - .7)), (x1, s * (y + e)), (x0, s * (y + e))][::s]
        volume([[(a, b, z) for a, b in k(*q)] for q, z in (((8.6, 17.6, .1), 11.35), ((9.3, 16.9, 1.95), 12.15),
                                                          ((9.5, 16.7, 1.95), LISSE))],
               'encorbellement', 'plancher', dessous='sombre')
        a, b, d = [(x, *n.c.livet(x)) for x in (26.5, 31.0, 43.0)]
        T = [(a[0], a[1] - .4), (d[0], d[1] - .05), (b[0], b[1] + .85), (a[0], a[1] + 1.25)]
        volume([[(p, s * q, z) for p, q in T[::s]] for z in (6.45, 6.75)], 'gris', 'clair', dessous='sombre',
               densite=0.7)
    garde([(27.0, -6.3, ABRI), (27.0, 6.3, ABRI)], h=.8)
    for s in (-1, 1):
        garde([(13.4, s * 6.9, ABRI), (27.0, s * 6.3, ABRI)], h=.8)
        garde([(HANGAR(TOIT_AR) + .3, s * float(n.y(-44, TOIT_AR)) - .2 * s, TOIT_AR),
               (-28.0, s * float(n.y(-28, TOIT_AR)) - .2 * s, TOIT_AR)], h=1.0)
    garde([(HANGAR(TOIT_AR) + .3, -7.2, TOIT_AR), (HANGAR(TOIT_AR) + .3, 7.2, TOIT_AR)], h=1.0)


def cheminee():
    A, B = contour(-24.6, -11.9, 3.7, TOIT), contour(-24.3, -12.6, 3.15, (17.9, 18.4))
    volume([A, B], 'cheminee', 'noir')
    volume([contour(-24.5, -12.5, 3.25, (17.7, 18.35)), contour(-24.9, -12.7, 3.35, (19.6, 18.75))], 'suie', 'noir')
    for x in (-22.6, -20.0, -17.4, -14.8):          # pots
        barre((x, 0, 18.4), (x, 0, 19.75 - (x + 22.6) * .07), 1.05, 'suie', 16, pas=(1, 4))
        barre((x, 0, 19.70 - (x + 22.6) * .07), (x, 0, 19.76 - (x + 22.6) * .07), .86, 'noire', 16, pas=(0, 0))
    for s in (-1, 1):                               # caissons des flancs
        volume([contour_en(-20.5, -17.2, s * 3.4, s * 4.9, 15.1), contour_en(-20.5, -17.2, s * 3.2, s * 4.9, 16.5)],
               'gris', 'plancher', dessous='sombre', densite=0.6)
        bloc(-15.8, -14.0, s * 4.3 - .5, s * 4.3 + .5, TOIT, 14.4, 'coffre', densite=0.6, pas=(0, 0))
    dome(-26.2, 0, 16.6, 1.45, TOIT_AR)


def pyramide():
    """Bloc du radar Herakles, devant la passerelle haute."""
    volume([contour(5.5, 16.2, 3.9, TOIT), contour(7.5, 14.4, 2.75, 20.6)], 'pyramide', 'toit')
    volume([contour(13.0, 15.0, 2.62, (19.0, 19.3)), contour(13.0, 18.1, 2.62, (20.3, 20.4)),
            contour(13.0, 18.1, 2.62, 20.62)], 'gris', 'toit', dessous='sombre')
    R = lambda x0, x1, y, c: [(x0, -y), (x1 - c, -y), (x1, -y + c), (x1, y - c), (x1 - c, y), (x0, y)]
    loft([(20.6, R(9.9, 15.4, 2.3, .6)), (21.35, R(9.4, 16.0, 2.6, .8))], 'sombre', densite=0.7)
    loft([(21.35, R(9.4, 16.0, 2.6, .8)), (24.95, R(11.2, 13.9, 1.3, .35))], 'radome', 'radome')
    for x, y in ((11.3, 1.2), (13.7, -1.2), (11.3, -1.2)):
        barre((x, y, 24.9), (x, y, 25.5), .04)
    # Socle, antenne de communication par satellite et radars de navigation, sur la passerelle.
    volume([contour(14.6, 22.6, 2.4, ABRI), contour(14.6, 21.6, 1.9, (17.2, 16.5))], 'gris', 'toit')
    dome(18.3, 0, 18.55, 1.55, 16.4)
    dome(21.4, -1.2, 17.6, .62, 16.2)
    radar(22.2, 1.5, ABRI, 2.6, 12, 1.2)
    for s in (-1, 1):
        for z in (17.4, 18.7):
            barre((11.0, s * 3.0, z), (11.0, s * 4.6, z + .05), .06, 'mature', 4)
            barre((11.0, s * 4.6, z), (11.0, s * 4.6, z + .7), .05, 'mature', 4)
        for x in (8.8, 12.4):
            bloc(x - .22, x + .22, s * 3.22 - .2, s * 3.22 + .2, 16.6, 17.05, 'coffre', pas=(0, 0), densite=0.5)
        bloc(24.2, 25.4, s * 4.6 - .4, s * 4.6 + .4, ABRI, 16.2, 'coffre', pas=(0, 0), densite=0.6)
    fouet(19.6, 6.4, ABRI, 9.5, -1.4); fouet(24.2, -6.2, ABRI, 9.5, -1.3)


def mat(da):
    x = -5.1
    volume([contour(-8.2, -.9, 3.5, TOIT), contour(-7.0, -2.4, 1.75, 19.6)], 'mat', 'gris')
    volume([contour(-6.9, -3.0, 1.35, 19.4), contour(-6.4, -3.9, 1.0, 27.9)], 'mat', 'gris')
    for s in (-1, 1):                               # jambes de force
        volume([contour_en(-6.3, -3.9, s * 3.3, s * 5.0, TOIT), contour_en(-6.0, -4.2, s * 1.2, s * 1.75, 19.8)],
               'gris', densite=0.7)
    if da:                                          # antennes d'écoute en couronne
        loft([(26.2, octogone(x, 0, 1.4)), (26.7, octogone(x, 0, 2.3)), (28.2, octogone(x, 0, 2.3)),
              (28.5, octogone(x, 0, 1.6))], 'couronne', 'gris', dessous='sombre')
        for s in (-1, 1):
            bloc(x - .9, x + .9, s * 2.6 - .5, s * 2.6 + .5, 26.8, 28.0, 'coffre', densite=0.6)
        loft([(28.5, octogone(x, 0, 1.25)), (29.5, octogone(x, 0, 1.5)), (29.8, octogone(x, 0, 2.2)),
              (30.0, octogone(x, 0, 2.2)), (31.3, octogone(x, 0, 1.5))], 'couronne', 'gris', dessous='sombre')
        for a in np.radians(np.arange(8) * 45 + 22.5):
            p = np.array([x + 2.1 * math.cos(a), 2.1 * math.sin(a), 29.9])
            barre(p, p + (.75 * math.cos(a), .75 * math.sin(a), 0), .07, 'noire')
        loft([(31.3, octogone(x, 0, 1.9)), (31.45, octogone(x, 0, 1.9)), (31.5, octogone(x, 0, 1.2)),
              (33.0, octogone(x, 0, .95))], 'couronne', 'gris', dessous='sombre')
        vergue(x + .9, 0, 25.6, 6.6, .13, 1.6)
        bas = 33.0
    else:
        volume([contour(-6.6, -3.6, 1.3, 27.9), contour(-7.6, -2.7, 2.3, 28.55), contour(-7.6, -2.7, 2.3, 28.75)],
               'gris', 'plancher', dessous='sombre')
        volume([contour(-6.5, -3.6, 1.45, 28.75), contour(-6.4, -3.8, 1.35, 30.0), contour(-6.0, -4.2, .95, 31.7)],
               'mat', 'gris')
        for s in (-1, 1):
            bloc(-5.8, -4.2, s * 1.75 - .5, s * 1.75 + .5, 26.2, 27.4, 'coffre', dessous='sombre', densite=0.6)
        bloc(-3.7, -3.0, -.55, .55, 25.4, 27.0, 'coffre', dessous='sombre', densite=0.6)
        vergue(x + .6, 0, 25.4, 4.9, .13, 1.4)
        bas = 31.7
    for z, l in ((22.6, 2.9), (20.4, 3.3)):
        vergue(x + .4, 0, z, l, .08, .8)
    # Colonne : trois couronnes d'antennes, plateau, capteurs de vent, dipôles, paratonnerre.
    barre((x, 0, bas), (x, 0, 36.4), .42, 'mature', 12, pas=(1, 3), r2=.34)
    anneaux(x, 0, np.linspace(bas + .8, 35.2, 3), .72, .75)
    barre((x, 0, 36.2), (x, 0, 36.35), 1.1, 'mature', 16, pas=(1, 4))
    for a in (50, 130, 230, 310):
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0])
        p = np.array([x, 0, 36.3]) + d * 3.0
        barre((x, 0, 36.3), p, .06, 'mature', 4)
        barre(p, p + (0, 0, .7), .05, 'mature', 4)
    barre((x, 0, 36.3), (x, 0, 45.3), .26, 'mature', 10, pas=(1, 3), r2=.17)
    barre((x, 0, 38.5), (x - .2, -1.9, 38.6), .06, 'mature', 4); barre((x - .2, -1.9, 38.5), (x - .2, -1.9, 39.6), .12, 'noire', 6)
    anneaux(x, 0, [40.3], .62, .7)
    for a in (0, 90):
        d = np.array([math.cos(math.radians(a + 45)), math.sin(math.radians(a + 45)), 0]) * 1.6
        p = np.array([x, 0, 45.3])
        barre(p - d, p + d, .05, 'mature', 4)
        for s in (-1, 1):
            barre(p + d * s - (0, 0, .85), p + d * s + (0, 0, .85), .035, 'mature')
    barre((x, 0, 45.3), (x, 0, 49.6), .09, 'mature', 6, r2=.03)
    barre((x, 0, 46.9), (x, 0, 47.8), .34, 'mature', 8, r2=.2)
    barre((x, -.8, 48.8), (x, .8, 48.8), .04, 'mature'); barre((x - .8, 0, 48.8), (x + .8, 0, 48.8), .04, 'mature')
    for z in np.arange(20.4, 27.4, .7):             # échelons
        barre((-6.75, -.3, z), (-6.75, .3, z), .035)
    for s in (-1, 1):                               # drisses
        for k in (2.2, 3.6):
            barre((x + .6, s * k, 25.3), (4.5, s * (k + 1.4), TOIT + .6), .018, 'noire')
    pavillon((x + .1, -3.5, TOIT), (x + .1, -3.5, 22.2), 2.6)


def armement(n, da):
    """Tourelle de 76 mm, silos, missiles antinavires, leurres, canons de 20 mm."""
    x, z = 44.2, 7.55
    barre((x, 0, z), (x, 0, z + .4), 1.55, 'gris', 20, pas=(1, 4))
    volume([[(x - 1.75, -1.25, z + .4), (x + 1.5, -1.25, z + .4), (x + 2.1, -.7, z + .4), (x + 2.1, .7, z + .4),
             (x + 1.5, 1.25, z + .4), (x - 1.75, 1.25, z + .4)],
            [(x - 1.4, -.95, z + 2.3), (x + .3, -.95, z + 2.3), (x + .55, -.6, z + 2.3), (x + .55, .6, z + 2.3),
             (x + .3, .95, z + 2.3), (x - 1.4, .95, z + 2.3)]], 'tourelle', 'clair')
    d = np.array([math.cos(.1), 0, math.sin(.1)])
    p = np.array([x + .95, 0, z + 1.45])
    bloc(x + .9, x + 1.75, -.26, .26, z + .9, z + 1.95, 'noir', pas=(0, 0), densite=0.6)
    barre(p, p + d * 1.7, .17, 'noire', 12, pas=(1, 3))
    barre(p + d * 1.6, p + d * 5.0, .1, 'noire', 12, pas=(1, 3), r2=.075)
    barre(p + d * 4.75, p + d * 5.05, .12, 'noire', 12)
    # Brise-lames.
    for s in (-1, 1):
        poutre((41.2, s * 6.7, 8.1), (50.2, s * .02, 8.35), .12, 1.05, 'gris', densite=0.7)
        for k in (.2, .45, .7):
            a = np.array([41.2, s * 6.7, 7.6]) * (1 - k) + np.array([50.2, 0, 7.8]) * k
            poutre(a + (-.75, -s * .55, .02), a + (0, 0, .8), .08, .5, 'gris', densite=0.4, pas=(0, 0))
    # Lanceurs verticaux : quatre modules de huit cellules.
    bloc(30.3, 38.7, -4.6, 4.6, 7.2, 7.85, 'silos', 'dessus-silos')
    # Missiles antinavires, un groupe vers chaque bord, entre le mât et le radar.
    for x0, s in ((.6, 1), (3.0, -1)):
        for i in range(2):
            for j in range(2):
                a = np.array([x0 + .95 * i, -2.3 * s, 13.55 + .85 * j])
                poutre(a, a + np.array([0, 5.6 * s, 1.55]), .78, .74, 'tubes', densite=0.8)
        for y in (-1.2, 1.4):
            bloc(x0 - .5, x0 + 1.45, y - .12, y + .12, TOIT, 13.9 + .28 * (y * s + 2.3), 'gris', pas=(0, 0),
                 densite=0.5)
    # Conduites de tir et leurres, sur leurs socles, de part et d'autre du mât.
    for s in (-1, 1):
        k = lambda x0, x1, a, b, z: contour_en(x0, x1, s * a, s * b, z)
        volume([k(-11.2, -7.6, 4.2, 6.0, TOIT), k(-11.9, -7.0, 4.0, 7.0, 15.5)], 'gris', 'plancher', dessous='sombre')
        haut = 19.4 if da else 18.6
        volume([k(-11.6, -7.3, 4.2, 6.9, 15.5), k(-11.0, -7.7, 4.6, 6.4, haut)], 'boitier', 'toit')
        if da:
            barre((-9.3, s * 6.5, 17.3), (-9.3, s * 7.5, 17.4), .95, 'clair', 16, pas=(1, 4), r2=.75)
            bloc(-10.1, -8.5, s * 5.5 - .7, s * 5.5 + .7, 19.4, 20.3, 'coffre', densite=0.6)
        else:
            barre((-9.3, s * 6.75, 17.2), (-9.3, s * 7.25, 17.2), .5, 'clair', 12, pas=(1, 3))
        barre((-9.4, s * 5.5, haut), (-9.4, s * 5.5, haut + .9), .42, 'clair', 10, pas=(1, 2))
        # Lance-leurres couchés, à l'arrière du bloc.
        for i in range(3):
            barre((-13.6 - .62 * i, s * 5.3, 13.6), (-13.3 - .62 * i, s * 7.0, 14.5), .24, 'noire', 8)
        # Canons de 20 mm téléopérés, aux angles du hangar.
        q = np.array([-42.4, s * 6.4, TOIT_AR])
        barre(q, q + (0, 0, .5), .45, 'gris', 12)
        bloc(q[0] - .6, q[0] + .45, q[1] - .42, q[1] + .42, TOIT_AR + .5, TOIT_AR + 1.35, 'coffre', densite=0.6)
        barre(q + (-.5, s * .2, 1.0), q + (-2.6, s * .75, 1.15), .055, 'noire', 8)
        mitrailleuse((27.4 - 1.2, s * 5.6, ABRI), s * 45)
        mitrailleuse((-.2, s * 6.5, TOIT), s * 80, h=1.25)


def roufs(n):
    """Matériel des toits et de la plateforme."""
    for x, y, r in ((-37.6, 3.6, .55), (-31.4, 4.0, .8), (-28.9, -4.0, .8), (-33.0, -4.8, .5)):
        dome(x, y, TOIT_AR + r * .9 + .25, r, TOIT_AR)
    for x0, x1, y0, y1, h in ((-41, -38.6, -2.2, 2.2, .9), (-36.5, -33.8, -1.6, 1.6, .7), (-32.6, -29.6, -2.4, .8, 1.0),
                              (-41.4, -39.6, 4.4, 5.8, .8)):
        bloc(x0, x1, y0, y1, TOIT_AR, TOIT_AR + h, 'coffre', densite=0.6, pas=(0, 0))
    for s in (-1, 1):
        for x in (-23, -21, 7.8):
            radeau(x, s * 6.1, TOIT + .55, .4, 1.5)
        for x, y in ((-26.6, 5.2), (10.4, 5.6)):
            champignon(x, s * y, TOIT)
    fouet(-39.6, 6.6, TOIT_AR, 11, 2.2); fouet(-33.4, -6.6, TOIT_AR, 11, 2.2)
    # Projecteurs et boîtes du mur du hangar.
    for y, z in ((-5.6, 11.2), (5.6, 11.2), (-2.6, 12.0), (2.6, 12.0)):
        x = HANGAR(z)
        bloc(x - .45, x + .05, y - .3, y + .3, z, z + .35, 'coffre', pas=(0, 0), densite=0.5)
    # Filets de la plateforme.
    b = [(x, float(n.c.livet(x)[0]) - .05, 5.5) for x in (-46.8, -55, -64, POUPE + .15)]
    filets(b[::-1][::-1]); filets([(x, -y, z) for x, y, z in b[::-1]])
    filets([(POUPE + .1, b[-1][1], 5.5), (POUPE + .1, -b[-1][1], 5.5)])
    # Plage avant : cabestans, bittes, garde-corps, mât de pavillon.
    for s in (-1, 1):
        barre((57.5, s * 1.4, 7.8), (57.5, s * 1.4, 8.6), .38, 'noire', 12, r2=.3)
        for x in (54.5, 61.5, 33.5):
            y, z = n.c.livet(x)
            bittes(x, s * (y - .55), z)
        L = [(x, s * (float(n.c.livet(x)[0]) - .08), float(n.c.livet(x)[1])) for x in (31, 38, 44, 49.5, 54.5, 59, 62.5,
                                                                                      65.5, 67.8, 69.4)]
        garde(L, h=1.0)
    barre((70.0, 0, 8.0), (70.6, 0, 10.6), .05, n=4)
    # Ancre dans son écubier d'étrave.
    for s in (-1, 1):
        barre((66.1, s * .75, 4.5), (64.9, s * 1.05, 5.4), .13, 'noire', 8)
        poutre((65.3, s * 1.12, 4.45), (67.2, s * .55, 4.45), .38, .42, 'noire', densite=0.4, pas=(0, 0))
    # Appendices sous l'eau : bulbe du sonar, safrans.
    A = [anneau(x, 0, r, r, z - r * .8, z + r * .8, 2.0, 12) for x, r, z in
         ((63.4, 0, -5.2), (62.8, 1.1, -5.2), (60, 1.75, -5.3), (55, 1.7, -5.4), (48, .9, -5.0))]
    peau(A, 'bulbe', 'carene', (1, 2), densite=0.2)
    for s in (-1, 1):
        volume([contour_en(-66.5, -64.0, s * 4.0 - .15, s * 4.0 + .15, -5.0), contour_en(-67.2, -63.6, s * 4.0 - .2,
                                                                                          s * 4.0 + .2, -1.0)],
               'carene', densite=0.2, pas=(0, 0))


# ---------------------------------------------------------------------------
# Peinture.

MAILLE = np.array((84, 76, 70)) / 255


def decor(da):
    numero, nom = ('D657', 'LORRAINE') if da else ('D650', 'AQUITAINE')

    def f(t, x, y, z, cote):
        t.trait(np.where((x > POUPE) & (z < 9), z - lire(GENOU_Z, x), 9.0), CLAIR, l=.05, force=0.35)
        # Porte des embarcations : rideau maillé, ou porte pleine.
        d = boite(x, z, -22.7, -12.0, 6.7, 11.7, .35)
        if da:
            t.pose(d, GRIS * 1.04, .5)
            t.trait(d, JOINT, l=.08, force=0.75)
            t.trait(d + .22, CLAIR, l=.05, force=0.4)
        else:
            t.trait(d - .14, CLAIR * 1.05, l=.12, force=0.8)
            t.pose(d, MAILLE)
            t.eclat(np.where(d < 0, .1 * np.sin(x * 2.9) * np.sin(z * 1.7) - .1 * np.clip((z - 9.5) / 2, 0, 1), 0))
            t.trait(np.where(d < -.05, (x / .45 - np.round(x / .45)) * .45, 9.0), NOIR, l=.035, force=0.45)
            t.trait(np.where(d < -.05, (z / .45 - np.round(z / .45)) * .45, 9.0), NOIR, l=.035, force=0.45)
        # Ouvertures, prises d'air, portes.
        for s, a, b, c, e in (('trou', -5.1, -3.5, 11.5, 12.3), ('trou', -26.3, -25.2, 6.4, 7.2),
                              ('grille', 20.2, 20.9, 11.5, 12.9), ('grille', 20.2, 20.9, 9.4, 10.9),
                              ('grille', -9.4, -8.7, 9.6, 10.9), ('porte', -31.5, -30.0, 7.6, 9.8),
                              ('porte', 3.6, 5.2, 7.6, 9.8), ('trou', -66.6, -66.1, 3.95, 4.9),
                              ('trou', -63.6, -63.1, 3.95, 4.9)):
            ouverture(t, boite(x, z, a, b, c, e, .12 if s != 'trou' else .2), s, x, z)
        for a, b in ((14.5, 8.2), (17.8, 8.1), (-1.0, 8.4), (-34.0, 9.8), (-39.0, 9.8), (33.5, 4.6), (47.0, 5.8), (53, 6)):
            t.pose(np.hypot(x - a, z - b) - .17, SOMBRE)
        for k, a in enumerate(np.arange(-62, 56, 8.7)):     # décharges et leur coulure
            c = 1.6 + 1.7 * ((k * .37) % 1)
            t.pose(np.hypot(x - a, z - c) - .13, SOMBRE)
            t.eclat(-.18 * np.exp(-((x - a) / .15) ** 2) * np.clip((c - z) * 3, 0, 1))
        # Vitres de la passerelle.
        vitres(t, x, z, 13.7, 27.2, 13.95, 15.05, 8, .4, ou=z > 13.5)
        # Écubier de l'étrave, souillé.
        t.pose(np.where(z > 3, boite(x, z, 63.7, 68.3, 4.1, 5.9, .5), 9.0), SOMBRE)
        rouiller(t, .7 * np.exp(-((x - 63.4 - .5 * (z - 4)) / .7) ** 2) * np.clip((4.4 - z) * 1.5, 0, 1) * (z > 0)
                 * np.clip(.4 + bruit(np.stack([x * 4, z * .4, 0 * x], 1), 17), 0, 1))
        # Marques : numéro, nom, propulseur d'étrave, bulbe, échelles de tirant d'eau.
        inscrire(t, cote, numero, 2.5, x, z, 41.3, 1.5, NOIR * 1.3, ou=z < 6.5)
        inscrire(t, cote, nom, .55, x, z, -66.0, 2.6, BLANC, ou=z < 3.4)
        c = np.hypot(x - 25.3, z - 2.5)
        t.trait(c - .5, NOIR, l=.1, force=0.9)
        t.pose(np.where(c < .5, np.abs(np.abs(x - 25.3) - np.abs(z - 2.5)) - .05, 9.0), NOIR, .9)
        t.trait(np.where((z < 3.1) | (x < 55.4), np.hypot(x - 55.4, z - 2.6) - .45, 9.0), NOIR, l=.1, force=0.9)
        for a in (-58.0, 0.5, 33.6):
            t.pose(np.where((z % .4) < .2, boite(x, z, a, a + .16, .8, 3.0), 9.0), BLANC, .85)
    return f


def peindre_front(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS, flou)
    toles_soudees(t, y + 40, z, 911, 2.7, 4.6)
    vieillir(t, q, 912); coulures(t, y, z, 913, .8)
    vitres(t, y, z, -6.45, 6.45, 13.95, 15.05, 7, .3)
    for s in (-1, 1):
        ouverture(t, boite(s * y, z, 3.1, 4.5, 10.7, 11.25, .06), 'trou', y, z)
        t.pose(np.hypot(s * y - 6.2, z - 8.6) - .14, SOMBRE)
    ouverture(t, boite(y, z, -.6, .6, 9.6, 9.85, .05), 'grille', y, z)
    t.pose(np.where(z < 7.6, z - 7.38, 9.0), NOIR, .4)
    return t.c


def peindre_hangar(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS, flou)
    toles_soudees(t, y + 40, z, 921, 2.4, 4.0)
    vieillir(t, q, 922); coulures(t, y, z, 923, 1.0)
    d = boite(y, z, -3.1, 3.1, 5.5, 11.6, .1)
    t.pose(d, GRIS * .94)
    t.trait(np.where(d < 0, (z / .55 - np.round(z / .55)) * .55, 9.0), JOINT, l=.05, force=0.5)
    t.trait(d, JOINT * .7, l=.1, force=0.8)
    t.pose(boite(y, z, -.13, .13, 5.6, 12.4), BLANC, .9)
    vitres(t, y, z, -7.0, -3.9, 9.4, 10.3, 3, .15)
    for a in (-5.2, 5.0):
        ouverture(t, boite(y, z, a - .45, a + .45, 5.65, 7.65, .15), 'porte', y, z)
    ouverture(t, boite(y, z, 4.2, 6.2, 9.2, 10.4), 'grille', y, z)
    t.eclat(-.16 * np.clip(1 - (z - 5.5) / 1.4, 0, 1) * np.clip(.6 + bruit(q * 1.1, 925), 0, 1))
    return t.c


def peindre_tableau(da):
    def f(q, flou):
        x, y, z = q.T
        t = Toile(len(q), GRIS, flou)
        toles_soudees(t, y + 40, z, 931, 2.4, 4.6)
        vieillir(t, q, 932); coulures(t, y, z, 933, 1.1)
        inscrire_droit(t, 'D657' if da else 'D650', 1.7, -y, z, 1.0, NOIR * 1.3)
        for s in (-1, 1):
            ouverture(t, boite(s * y, z, 2.4, 3.3, 4.2, 5.0, .15), 'trou', y, z)
            t.pose(np.where((z % .4) < .2, boite(s * y, z, 4.9, 5.06, .8, 2.8), 9.0), BLANC, .85)
        t.trait(boite(y, z, -6.2, 6.2, 2.95, 5.1, .1), JOINT, l=.05, force=0.5)       # porte du sonar remorqué
        t.pose(z - .7, NOIR_MER)
        t.pose(z, CARENE)
        return t.c
    return f


def peindre_envol(lettres):
    def f(q, flou):
        x, y, _ = q.T
        t = antiderapant(q, flou, 941)
        r = np.hypot(x + 59.0, y)
        t.eclat(-.12 * np.exp(-(r / 5) ** 2) * np.clip(.5 + bruit(q * np.array((1.6, .3, 0)), 945), 0, 1))
        d = np.hypot((x / 2.4 - np.round(x / 2.4)) * 2.4, (y / 2.4 - np.round(y / 2.4)) * 2.4)
        t.pose(d - .11, NOIR, .5)                   # points d'amarrage
        t.trait(r - 5.2, BLANC, l=.24, force=.92)
        t.trait(r - 1.9, BLANC, l=.16, force=.9)    # grille d'appontage
        t.pose(np.where(r < 1.8, np.minimum(np.abs((x * 2.4) % 1 - .5), np.abs((y * 2.4) % 1 - .5)) / 2.4 - .05, 9.0), NOIR, .6)
        t.pose(np.maximum(boite(x, y, POUPE + .4, -46.2, -.13, .13), 2.0 - r), BLANC, .92)
        for a in (-66.2, -51.4):
            t.pose(np.abs(x - a) - .12 + 9 * (np.abs(y) > 7.2), BLANC, .9)
        for s in (-1, 1):                           # rails du système de manutention
            t.trait(np.where(x > -57, y - s * .9, 9.0), NOIR, l=.05, force=.7)
        ecrire(t, lettres, 2.0, -y, x, 2.4, -50.4, BLANC, force=.9)
        return t.c
    return f


def peindre_plage(q, flou):
    x, y, _ = q.T
    t = antiderapant(q, flou, 951)
    t.trait(np.where(x > 52, np.abs(y) - 1.4, 9.0), ROUILLE, l=.12, force=.45)         # chaînes
    for a in (52.6, 58.8):
        t.trait(boite(x, y, a, a + 1.0, -.5, .5, .1), CLAIR, l=.05, force=.6)
    t.pose(np.hypot(x - 44.2, y) - 2.4, GRIS * .8, .6)
    return t.c


def peindre_silos(q, flou):
    a, z, k = q.T
    t = Toile(len(q), GRIS * .97, flou)
    dessus = np.abs(z - 7.85) < 1e-3
    x, y = a, z
    t.eclat(.06 * bruit(q * .8, 961) + .04 * bruit(q * 5, 962))
    return t.c


def peindre_dessus_silos(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), GRIS * .9, flou)
    t.eclat(.06 * bruit(q * .8, 963) + .05 * bruit(q * 5, 964))
    for x0 in (30.7, 34.7):                         # deux rangs de deux modules
        for s in (-1, 1):
            t.trait(boite(x, s * y, x0, x0 + 3.6, .25, 4.3, .05), JOINT, l=.05, force=.8)
            u, v = (x - x0 - .15) / .82, (s * y - .45) / 1.0
            ici = (x > x0 + .1) & (x < x0 + 3.5) & (s * y > .4) & (s * y < 4.2) & (np.abs(s * y - 2.27) > .1)
            d = np.maximum(np.abs(u % 1 - .5) * .82, np.abs(v % 1 - .5) * 1.0) - .36
            t.pose(np.where(ici, d, 9.0), GRIS * 1.06)
            t.trait(np.where(ici, d, 9.0), NOIR, l=.05, force=.7)
    return t.c


def peindre_boitier(da):
    fond = GRIS * .98 if da else np.array((112, 108, 102)) / 255

    def f(q, flou):
        a, z, k = q.T
        l = k % 1000
        t = Toile(len(q), fond, flou)
        t.eclat(.06 * bruit(np.stack([a, z, k], 1) * .9, 971))
        t.trait(np.minimum(np.minimum(a, l - a), 9.0) - .12, GRIS * .9, l=.18, force=.9)
        t.trait(np.where(np.abs(z - 17) < 1.2, (a / l - .5) * l, 9.0), JOINT, l=.03, force=.4)
        coulures(t, a, z, 973, .8)
        return t.c
    return f


def peindre_tubes(q, flou):
    a, b, g = q.T
    t = Toile(len(q), np.array((108, 116, 116)) / 255, flou)
    t.eclat(.06 * bruit(q * 1.5, 975))
    t.trait((a / 1.2 - np.round(a / 1.2)) * 1.2, JOINT, l=.05, force=.6)
    t.pose(np.minimum(a - .06, 5.75 - a), NOIR, .7)
    return t.c


def peindre_suie(q, flou):
    t = Toile(len(q), NOIR * 1.15, flou)
    t.eclat(.12 * bruit(q * .8, 981) + .06 * bruit(q * 4, 982))
    return t.c


def peintres(da):
    g = 901
    return {
        **peintres_de_bord(g),
        'babord': peindre_flanc(1, 401, GRIS, decor(da)), 'tribord': peindre_flanc(-1, 401, GRIS, decor(da)),
        'front': peindre_front, 'hangar': peindre_hangar, 'tableau': peindre_tableau(da),
        'envol': peindre_envol('LR' if da else 'AQ'), 'plage': peindre_plage,
        'silos': peindre_silos, 'dessus-silos': peindre_dessus_silos,
        'encorbellement': murs(621, rouille=.4), 'tourelle': gris(CLAIR * .94, 623),
        'pyramide': murs(631, [('trou', 0, 2.2, 2.6, 18.0, 18.5), ('trou', 2, 7.2, 7.6, 18.0, 18.5),
                               ('grille', 0, 4.6, 5.0, 17.2, 19.0), ('grille', 2, 5.0, 5.4, 17.2, 19.0)], rouille=.4),
        'radome': gris(np.array((172, 176, 176)) / 255, 633, .6),
        'mat': murs(641, [('trou', 0, 1.6, 2.4, 16.2, 16.9), ('trou', 2, 1.6, 2.4, 16.2, 16.9)], toles_=2.2, rouille=.5),
        'couronne': gris(GRIS * .97, 643), 'boitier': peindre_boitier(da), 'tubes': peindre_tubes,
        'cheminee': murs(651, [(s, p, b, c, d, e) for p in (0, 2) for s, b, c, d, e in
                               (('trou', 2.2, 2.9, 15.6, 17.0), ('trou', 3.3, 4.0, 15.6, 17.0),
                                ('grille', 8.4, 9.4, 15.4, 17.2), ('porte', 6.2, 7.2, 13.0, 15.0))]
                         + [('grille', 3, 1.4, 3.0, 14.8, 16.8), ('grille', 3, 4.4, 6.0, 14.8, 16.8)]),
        'suie': peindre_suie,
    }


def fremm(da):
    def construire():
        n = Navire()
        c = n.c
        c.flancs([(0, 1), (1, 2)])
        c.carene(2)
        c.tableau(0, 3)
        c.pont(POUPE, -44.9, 'envol', densite=1.0)
        c.pont(29.0, PROUE, 'plage', densite=1.0)
        superstructure(n); cheminee(); pyramide(); mat(da); armement(n, da); roufs(n)
        return peintres(da)
    return construire

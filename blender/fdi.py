# FDI, classe Amiral Ronarc'h (E-01) : construction et peinture (voir flotte.py). Marques de l'Amiral Ronarc'h (D660).
#
# Cotes publiques : 122 m de long, 17,7 m de large, 5,4 m de tirant d'eau ; le reste (étrave inversée, mât unique,
# superstructure) est relevé sur un profil et des photographies (approché, à vérifier).
import math
import numpy as np

from coques import *
from fremm import peindre_suie, peindre_tubes

POUPE, PROUE = -60.8, 60.7
ENVOL, TOIT, ABRI, PLAGE = 5.75, 13.2, 15.9, 9.4          # plateforme, toits, toit de la passerelle, plage avant

ETRAVE = [(-5.4, 54.5), (-3, 59.6), (-1, PROUE), (0, 60.6), (4, 59.7), (8.65, 58.6)]
ARRIERE = [(-5.4, -50), (-1.6, -58.4), (0, -59.0), (4.3, -60.75), (ENVOL, POUPE)]
GENOU_Z = [(POUPE, 4.3), (-25, 4.0), (0, 3.8), (13, 4.15), (30, 4.75), (40, 4.8), (46, 4.4), (51, 3.45), (56, 1.9), (PROUE, .15)]
GENOU_Y = [(POUPE, 7.35), (-48, 8.3), (-32, 8.8), (-10, 8.85), (5, 8.75), (18, 8.2), (28, 7.3), (37, 5.9), (45, 4.2), (51, 2.75),
           (56, 1.45), (59.5, .4), (PROUE, .03)]
LIVET_Z = [(POUPE, ENVOL), (-37.2, ENVOL), (-16, 6.0), (-4, 6.15), (6, 7.2), (14, 8.8), (23.5, 9.95), (40, 9.9), (45.5, 9.7), (48.5, 8.72), (PROUE, 8.62)]
FLOT_Y = [(-59.0, 6.0), (-45, 7.2), (-20, 7.8), (0, 7.8), (15, 7.0), (28, 5.5), (38, 3.9), (47, 2.3), (54, 1.15), (59, .27), (PROUE, .02)]


def fruit(x):
    """Pente du flanc au-dessus de l'arête : il rentre de tant par mètre de hauteur."""
    return pchip([POUPE, -45, -25, 12, 28, 40, 50, PROUE], [.24, .22, .2, .2, .1, -.02, -.05, 0], x)


def flanc(x, z):
    return lire(GENOU_Y, x) - fruit(x) * (z - lire(GENOU_Z, x))


def arete(x):
    """Seconde arête : basse au hangar, elle monte jusqu'au toit."""
    return pchip([-38, -30, -17, 0], [9.4, 11.0, TOIT - .05, TOIT - .05], x)


BAIE = (-14.8, -4.5, 6.35, 11.5)                            # ouverture de l'embarcation : x0, x1, z0, z1
CROISE = float(np.interp(BAIE[3], arete(np.linspace(-37, -18, 80)), np.linspace(-37, -18, 80)))
MURAILLE = [-37.6, -30, CROISE, -21, BAIE[0], BAIE[1], 2, 8, 16, 23.5]    # couples communs à la coque et à la muraille
LIVET = [POUPE, -54, -46, *MURAILLE, 27.5, 32, 36, 40, 43.5, 45.8, 48, 50.5, 52.6, 54.6, 56.2, 57.4, 58.2, 58.6]
X = [POUPE + (x - POUPE) * (PROUE - POUPE) / (LIVET[-1] - POUPE) for x in LIVET]
HANGAR = lambda z: -37.6 + 1.3 * (z - ENVOL) / 7.4          # mur arrière, incliné vers l'avant


class Navire:
    def __init__(self):
        Xl = np.linspace(POUPE, PROUE, 60)
        l = [(x, float(flanc(x, lire(LIVET_Z, x)))) for x in Xl if x < 46] + [(50, 3.15), (54, 1.75), (57, .62), (58.6, .03)]
        self.c = Coque(ETRAVE, ARRIERE, [(l, LIVET_Z), (GENOU_Y, GENOU_Z), (FLOT_Y, 0.0),
                                         ([(-58.4, 5.2), (-40, 7.0), (-15, 7.9), (5, 7.6), (22, 5.4), (38, 3.0), (50, 1.4), (59.6, .03)], -2.7),
                                         ([(-50, .5), (-38, 2.6), (-15, 4.6), (5, 4.5), (24, 2.3), (42, .8), (54.5, .03)], -5.4)],
                       X, [(1, 1), (3, 1.4), (0, 1), (0, 1)])

    def y(self, x, z):
        a = arete(x)
        return flanc(x, np.minimum(z, a)) - .5 * np.maximum(z - a, 0)


def superstructure(n):
    c = n.c
    a, _, z0, z1 = BAIE
    Xs = [None, *MURAILLE[1:]]
    P = []
    for x in Xs:
        bord = HANGAR if x is None else (lambda z, x=x: x)
        x0 = -37 if x is None else x
        bas, h = float(c.livet(bord(ENVOL))[1]), float(arete(x0))
        zs = [bas, max(bas, z0), max(min(h, z1), bas), max(h, z1), TOIT]
        P.append([(bord(z), float(n.y(bord(z), z)), z) for z in zs])
    P = np.array(P)
    trous = [[k == 1 and Xs[i] == a for k in range(4)] for i in range(len(Xs) - 1)]
    flanquer(P, 'muraille', np.stack([P[:, 0, 0], 0 * P[:, 0, 0], 0 * P[:, 0, 0] + 8], 1), (1, 4), trous=(trous, trous))
    P = np.array([[(HANGAR(z), k * float(n.y(HANGAR(z), z)), z) for k in (-1, 1)] for z in P[0, :, 2]])
    nappe(P, P[..., 1:] - P[..., 1:].min(axis=(0, 1)), 'hangar', 'hangar', (-1, 0, 0))
    T = np.array([[(x, s * float(n.y(x, TOIT)), TOIT) for s in (-1, 1)] for x in (HANGAR(TOIT), -30, -24, -17, -8, 0, 8, 16, 23.5)])
    nappe(T, T[..., :2], 'toit-long', 'toit', (0, 0, 1), densite=.75)
    y = [float(n.y(23.5, z)) for z in (PLAGE, TOIT)]
    quad((23.5, -y[0], PLAGE), (23.5, y[0], PLAGE), (23.5, y[1], TOIT), (23.5, -y[1], TOIT), (1, 0, 0), 'gris', densite=.7)
    # Bloc sous la passerelle, front incliné ; passerelle et son toit débordant.
    b = lambda x1, y0, y1, z: [(22.0, -y0, z), (x1 - 4.6, -y0, z), (x1, -y1, z), (x1, y1, z), (x1 - 4.6, y0, z), (22.0, y0, z)]
    volume([b(34.4, 5.9, 3.7, PLAGE), b(30.7, 5.7, 3.2, TOIT)], 'front', 'toit')
    q = lambda e: [(13.6, -6.3 - e), (26.6, -6.0 - e), (30.4 + e, -3.1 - e * .5), (30.4 + e, 3.1 + e * .5), (26.6, 6.0 + e), (13.6, 6.3 + e)]
    loft([(TOIT, q(0)), (13.55, q(.05)), (15.2, q(.38)), (ABRI, q(.2))], 'passerelle', 'toit')
    # Encorbellements des ravitaillements à la mer, sous les ailes de la passerelle.
    for s in (-1, 1):
        k = lambda x0, x1, e, z: [(x0, s * (float(n.y(x0, z)) - .3), z), (x1, s * (float(n.y(x1, z)) - .3), z),
                                  (x1 - 1.0, s * (float(n.y(x1, z)) + e), z), (x0 + 5.0, s * (float(n.y(x0, z)) + e), z)][::s]
        volume([k(6.4, 23.4, .02, 10.7), k(6.4, 23.4, 1.15, 12.1), k(6.4, 23.4, .95, TOIT + .02)], 'gris', 'plancher', dessous='sombre')
    L = lambda x: float(n.y(x, TOIT))
    for s in (-1, 1):
        garde([(x, s * (L(x) - .15), TOIT) for x in (-36, -24, -12)], h=1.0)
        garde([(x, s * (L(x) - .15), TOIT) for x in (-3, 6.4)] + [(11.4, s * (L(11.4) + .8), TOIT), (22.3, s * (L(22.3) + .8), TOIT)], h=1.0)
        garde([(14.0, s * 6.2, ABRI), (26.5, s * 5.9, ABRI)], h=.8)
    garde([(26.5, -5.9, ABRI), (30.0, -3.1, ABRI), (30.0, 3.1, ABRI), (26.5, 5.9, ABRI)], h=.8)
    garde([(-36, -5.6, TOIT), (-36, 5.6, TOIT)], h=1.0)


def octo(x0, x1, y, e, z):
    """Octogone étiré : `e` est la part des côtés droits, le reste en pans coupés."""
    m, h = (x0 + x1) / 2, (x1 - x0) / 2
    return [(m - h, -y * e, z), (m - h * e, -y, z), (m + h * e, -y, z), (m + h, -y * e, z), (m + h, y * e, z), (m + h * e, y, z),
            (m - h * e, y, z), (m - h, y * e, z)]


def mat():
    """Mât unique : pyramide aux quatre antennes planes, tambour, cône, colonne."""
    volume([octo(6.2, 19.6, 5.0, .93, TOIT), octo(8.1, 18.7, 4.35, .60, 20.2), octo(9.0, 17.7, 3.75, .16, 25.4)], 'pyramide')
    volume([octo(9.0, 17.7, 3.75, .16, 25.4), octo(8.7, 18.0, 4.0, .3, 25.75), octo(8.7, 18.0, 4.0, .3, 26.2)], 'gris', 'plancher')
    volume([[(18.0, -3.3, ABRI), (23.4, -2.2, ABRI), (23.4, 2.2, ABRI), (18.0, 3.3, ABRI)],
            [(17.6, -2.8, 20.6), (19.2, -1.6, 20.0), (19.2, 1.6, 20.0), (17.6, 2.8, 20.6)]], 'gris', 'gris')
    x = 13.35
    loft([(26.2, octogone(x, 0, 2.9)), (28.1, octogone(x, 0, 2.75)), (29.8, octogone(x, 0, 2.5))], 'tambour', 'gris')
    for a in (45, 135, 225, 315):                   # veille optronique et écoute, dans les angles
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0])
        p = np.array([x, 0, 26.75]) + d * 3.35
        barre(p - d * .9, p + d * .15, .52, 'coffre', 8, pas=(1, 2)); barre(p + d * .12, p + d * .2, .36, 'noire', 8)
    for s in (-1, 1):
        for z, a in ((27.4, 0), (27.4, 180)):
            d = np.array([math.cos(math.radians(a)), 0, 0])
            barre((x + d[0] * 2.4, s * .8, z), (x + d[0] * 3.3, s * .9, z + .1), .07, 'mature', 4)
        vergue(x - .3, s * 3.2, 27.2, .9, .06, .8)
    barre((x, 0, 29.8), (x, 0, 34.3), 2.42, 'tambour-cone', 20, pas=(1, 4), r2=.62)
    # Colonne : consoles des radars de navigation, disques, couronnes d'antennes, dipôles.
    barre((x, 0, 34.2), (x, 0, 46.6), .52, 'mature', 12, pas=(1, 3), r2=.36)
    poutre((x, 0, 34.6), (x + 2.9, 0, 35.0), .5, .3, 'mature'); radar(x + 2.7, 0, 35.1, 2.1, 25, .25)
    poutre((x, 0, 36.6), (x + 2.2, 0, 37.3), .4, .28, 'mature'); radar(x + 2.0, 0, 37.4, 1.7, -30, .2)
    for z, l in ((34.7, 1.9), (36.9, 1.5), (39.6, 1.6)):
        vergue(x, 0, z, l, .055, .7)
    anneaux(x, 0, [38.6, 39.6, 44.6], .68, .7)
    for z, r in ((41.4, 1.25), (43.0, 1.55)):
        loft([(z - .28, octogone(x, 0, r * .55)), (z, octogone(x, 0, r)), (z + .1, octogone(x, 0, r)), (z + .42, octogone(x, 0, r * .6))], 'noire', 'noire', 'noire')
    barre((x, 0, 45.7), (x, 0, 45.85), .95, 'mature', 14, pas=(1, 4))
    barre((x, 0, 46.6), (x, 0, 52.4), .2, 'mature', 8, pas=(1, 3), r2=.09)
    for a in (20, 110):
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]) * 1.5
        p = np.array([x, 0, 48.4])
        barre(p - d, p + d, .05, 'mature', 4)
        for s in (-1, 1):
            barre(p + d * s - (0, 0, .7), p + d * s + (0, 0, .7), .035, 'noire')
    barre((x, 0, 50.0), (x, 0, 50.9), .34, 'mature', 8, r2=.24)
    barre((x - .7, 0, 51.9), (x + .7, 0, 51.9), .035, 'mature'); barre((x, -.7, 51.9), (x, .7, 51.9), .035, 'mature')
    for s in (-1, 1):                               # drisses
        for k in (2.2, 3.2):
            barre((x - .4, s * k, 27.2), (x + 5.5, s * (k + 2.6), ABRI + .7), .018, 'noire')
    pavillon((9.4, -4.2, 19.0), (9.4, -4.2, 26.0), 2.2)
    vergue(9.4, 0, 26.0, 4.4, .08, .8)


def cheminee():
    k = lambda x0, x1, y: contour(x0, x1, y)
    loft([(TOIT, k(-10.4, 1.4, 3.7)), (16.6, k(-10.2, 1.0, 3.4))], 'cheminee', 'toit')
    volume([contour(-11.3, .5, 3.15, 16.6), contour(-10.9, .1, 2.6, (18.8, 19.4))], 'suie', 'noir')
    volume([contour(.5, 2.2, 1.5, 17.6), contour(.3, 2.4, 1.3, 18.9)], 'suie', 'noir', dessous='noir')
    for x in (-9.2, -6.4, -3.6):
        barre((x, 0, 18.6), (x - .3, 0, 19.75), .85, 'suie', 14, pas=(1, 3)); barre((x - .29, 0, 19.7), (x - .31, 0, 19.77), .7, 'noire', 14, pas=(0, 0))
    # Rouf arrière : conduits, antennes de communication, drones et leurres.
    loft([(TOIT, k(-20.2, -10.4, 3.9)), (16.2, k(-19.6, -10.4, 3.6))], 'rouf', 'toit')
    loft([(TOIT, k(-32.5, -20.2, 3.0)), (14.6, k(-32.2, -20.2, 2.8))], 'rouf', 'toit')
    dome(-21.8, -1.2, 17.3, 1.55, 14.6); dome(-21.6, 2.5, 15.9, .75, 14.6)
    dome(-14.9, 1.9, 17.7, .95, 16.2); dome(-12.6, -2.2, 17.2, .62, 16.2)
    dome(24.6, 0, 18.1, 1.72, ABRI)
    for x, y in ((-30, 1.4), (-27, -1.2), (-24.6, 1.5)):
        bloc(x - .8, x + .8, y - .7, y + .7, 14.6, 15.4, 'coffre', densite=.6, pas=(0, 0))
    garde([(-32.0, -2.7, 14.6), (-20.4, -2.7, 14.6)], h=.9); garde([(-20.4, 2.7, 14.6), (-32.0, 2.7, 14.6), (-32.0, -2.7, 14.6)], h=.9)
    garde([(-19.4, -3.5, 16.2), (-10.6, -3.5, 16.2)], h=.9); garde([(-10.6, 3.5, 16.2), (-19.4, 3.5, 16.2), (-19.4, -3.5, 16.2)], h=.9)


def armement(n):
    tourelle_76(42.6, PLAGE)
    # Brise-lames en chevron devant la tourelle.
    for s in (-1, 1):
        poutre((44.2, s * 4.0, 9.75), (48.9, s * .02, 9.65), .12, 1.0, 'gris', densite=.7)
        for k in (.25, .6):
            a = np.array([44.2, s * 4.0, 9.3]) * (1 - k) + np.array([48.9, 0, 9.2]) * k
            poutre(a + (-.7, -s * .5, .02), a + (0, 0, .75), .08, .45, 'gris', densite=.4, pas=(0, 0))
    bloc(35.2, 39.2, -4.4, 4.4, PLAGE - .05, 10.05, 'silos', 'dessus-silos')
    for x0, s in ((3.4, 1), (5.2, -1)):             # entre la cheminée et le mât
        antinavires(x0 - .6, s, TOIT)
    for s in (-1, 1):
        # Lance-leurres, canons de 20 mm téléopérés, mitrailleuses, radeaux.
        for i in range(3):
            barre((26.4 + .6 * i, s * 6.5, PLAGE + .5), (26.7 + .6 * i, s * 7.0, PLAGE + 1.5), .22, 'noire', 8)
        p = np.array([-34.4, s * 5.6, TOIT])
        barre(p, p + (0, 0, .5), .45, 'gris', 12)
        bloc(p[0] - .6, p[0] + .45, p[1] - .42, p[1] + .42, TOIT + .5, TOIT + 1.35, 'coffre', densite=.6)
        barre(p + (-.5, s * .2, 1.0), p + (-2.6, s * .75, 1.15), .055, 'noire', 8)
        mitrailleuse((20.6, s * 7.0, TOIT), s * 70, h=1.2)
        mitrailleuse((28.8, s * 3.2, ABRI), s * 35)
        for x in (-8.8, -7.1, 8.6, 10.3):
            radeau(x, s * 5.6, TOIT + .55, .38, 1.5)
        champignon(-17.0, s * 5.3, TOIT); champignon(-29.0, s * 4.7, TOIT)
        # Embarcation dans sa baie, éclairée par l'ouverture.
        y = [float(n.y(x, 8.5)) for x in (-15, -4.4)]
        for x in (-13.2, -7.2):
            barre((x, s * (y[0] - 1.9), 11.3), (x, s * (y[0] - 1.9), 9.0), .05, 'noire', 4)
    fouet(-10.0, 4.6, TOIT, 10.5, 1.2); fouet(-17.8, -4.7, TOIT, 10.5, 1.4); fouet(-1.8, -4.6, TOIT, 9.5, 1.0)


def baies(n):
    """Baies des embarcations, à travers la muraille : le fond, le berceau et le semi-rigide."""
    for s in (-1, 1):
        a, b, z0, z1 = BAIE
        niche(s, a, b, z0, z1, (float(n.y(a, (z0 + z1) / 2)) - .02, float(n.y(b, (z0 + z1) / 2)) - .02), 3.4, 'cloison', 'plancher')
        semi_rigide((a + b) / 2, s * 5.3, z0 + .5, 7.6, 2.5, True)
        for x in (a + 2.4, b - 2.4):
            bloc(x - .1, x + .1, *sorted((s * 4.2, s * 6.4)), z0, z0 + .6, 'gris', pas=(0, 0), densite=.5)


def bord_de_mer(n):
    b = [(x, float(n.c.livet(x)[0]) - .05, ENVOL) for x in (-38.6, -46, -54, POUPE + .15)]
    filets(b); filets([(x, -y, z) for x, y, z in b[::-1]])
    filets([(POUPE + .1, b[-1][1], ENVOL), (POUPE + .1, -b[-1][1], ENVOL)])
    a, h = np.array([POUPE + .5, 0, ENVOL]), np.array([POUPE - .2, 0, ENVOL + 3.6])
    barre(a, h, .04, n=4); pavillon(a, h, 2.6)
    for y, z in ((-4.6, 11.9), (4.6, 11.9), (-2.6, 12.5), (2.6, 12.5)):
        x = HANGAR(z)
        bloc(x - .45, x + .05, y - .3, y + .3, z, z + .35, 'coffre', pas=(0, 0), densite=.5)
    for s in (-1, 1):
        barre((52.4, s * .9, 8.7), (52.4, s * .9, 9.45), .32, 'noire', 12, r2=.26)
        for x in (50.6, 55.0, 31.0):
            y, z = n.c.livet(x)
            bittes(x, s * (y - .5), z if x > 48 else PLAGE)
    # Bulbe du sonar, safrans, ailerons.
    A = [anneau(x, 0, r, r, z - r * .8, z + r * .8, 2.0, 12) for x, r, z in
         ((57.4, 0, -5.2), (56.8, .95, -5.2), (54, 1.5, -5.4), (49, 1.4, -5.5), (43, .7, -5.2))]
    peau(A, 'bulbe', 'carene', (1, 2), densite=.2)
    for s in (-1, 1):
        volume([contour_en(-56.0, -53.6, s * 3.4 - .15, s * 3.4 + .15, -5.2), contour_en(-56.8, -53.2, s * 3.4 - .2, s * 3.4 + .2, -1.2)],
               'carene', densite=.2, pas=(0, 0))


# ---------------------------------------------------------------------------
# Peinture.


def decor(t, x, y, z, cote):
    t.trait(np.where(z < 8, z - lire(GENOU_Z, x), 9.0), CLAIR, l=.05, force=.35)
    t.eclat(-.13 * np.clip((lire(GENOU_Z, x) - z) / .3 + .5, 0, 1))          # bas du flanc, tourné vers l'eau
    t.trait(np.where((x < -17) & (z > 9), z - arete(x), 9.0), CLAIR, l=.05, force=.3)
    a, b, c, e = BAIE
    d = boite(x, z, a, b, c, e, .25)
    t.trait(d - .05, CLAIR, l=.12, force=.6)
    # Ouvertures, prises d'air, portes, hublots.
    for s, a, b, c, e in (('grille', .5, 2.1, 11.5, 12.1), ('grille', .5, 2.1, 10.6, 11.2), ('grille', -23.0, -22.4, 10.1, 11.5),
                          ('trou', -55.4, -54.9, 4.6, 5.2), ('trou', -57.8, -57.3, 4.6, 5.2), ('trou', 49.6, 50.2, 6.6, 7.4),
                          ('porte', -27.6, -26.3, 7.7, 9.8), ('porte', 4.4, 5.7, 8.3, 10.4), ('grille', 24.6, 26.9, 8.3, 9.1)):
        ouverture(t, boite(x, z, a, b, c, e, .2 if s == 'trou' else .1), s, x, z)
    for a, b in ((2.8, 9.4), (-21.0, 7.6), (46.2, 7.0), (52.6, 6.6), (15.0, 7.3), (-30.6, 7.2)):
        t.pose(np.hypot(x - a, z - b) - .16, SOMBRE)
    for a in (57.7, 57.2):                          # chaumards ronds de l'étrave
        t.pose(np.where(x > 56.5, np.hypot(x - a, z - (6.1 if a > 57.5 else 7.3)) - .3, 9.0), SOMBRE)
    for k, a in enumerate(np.arange(-54, 46, 8.3)):
        c = 1.4 + 1.6 * ((k * .37) % 1)
        t.pose(np.hypot(x - a, z - c) - .12, SOMBRE)
        t.eclat(-.16 * np.exp(-((x - a) / .14) ** 2) * np.clip((c - z) * 3, 0, 1))
    # Écubier rectangulaire de l'ancre, au ras de l'eau.
    d = poly(x, z, [(48.3, 2.5), (51.6, 2.5), (52.4, .55), (49.2, .55)])
    t.trait(d - .06, CLAIR, l=.1, force=.6); t.pose(d, SOMBRE * .8)
    t.pose(np.where(d < -.1, np.minimum(np.abs(z - 1.2) - .18, np.abs(x - 50.6 + (z - 1.5) * .3) - .16), 9.0), NOIR)
    rouiller(t, .5 * np.exp(-((x - 50.8) / .9) ** 2) * np.clip((.6 - z) * 2, 0, 1) * (z > 0))
    # Marques : numéro discret, nom, propulseur, tirants d'eau, sabords d'embarquement.
    inscrire(t, cote, 'D660', 2.2, x, z, 33.0, 1.6, GRIS * .62, ou=z < 4.6)
    inscrire(t, cote, "AMIRAL RONARC'H", .55, x, z, -52.0, 2.5, GRIS * .55, ou=z < 3.6)
    c = np.hypot(x - 41.6, z - 1.9)
    t.trait(c - .45, NOIR, l=.09, force=.9)
    t.pose(np.where(c < .45, np.abs(np.abs(x - 41.6) - np.abs(z - 1.9)) - .05, 9.0), NOIR, .9)
    for a in (-22.5, 13.2):
        t.trait(boite(x, z, a, a + 1.3, 1.5, 3.4, .1), NOIR, l=.07, force=.6)
    for a in (-52.0, -1.0, 45.6):
        t.pose(np.where((z % .4) < .2, boite(x, z, a, a + .16, .6, 2.6), 9.0), BLANC, .8)


def peindre_pyramide(q, flou):
    """Pans du mât : une antenne plane encadrée sur chacun des quatre pans coupés."""
    a, z, k = q.T
    l = k % 1000
    pan = np.round((k - l) / 1000)
    t = Toile(len(q), GRIS * 1.02, flou)
    toles_soudees(t, a + pan * 9, z, 1511, 2.4, 4.0); vieillir(t, np.stack([a, pan * 5, z], 1), 1512, .7)
    u = a - l / 2
    coupe = pan % 2 == 0
    w = u * np.interp(z, [20.2, 25.4], [.57, 1.0])      # le pan s'élargit vers le haut
    b = np.maximum(boite(w, z, -1.42, 1.42, 21.5, 24.6, .1), (np.abs(w) + np.abs(z - 23.05) - 2.6) * .72)
    d = np.where(coupe, b, 9.0)
    t.pose(d - .22, CLAIR * .96); t.trait(d - .22, JOINT, l=.05, force=.7)
    t.trait(d - .02, NOIR, l=.07, force=.7); t.pose(d, np.array((168, 171, 170)) / 255)
    ouverture(t, np.where(coupe, 9.0, boite(u, z, -.5, .5, 14.2, 16.2, .1)), 'porte', u, z)
    ouverture(t, np.where(coupe, 9.0, boite(np.abs(u) - 2.4, z, -.4, .4, 17.4, 18.0, .06)), 'grille', u, z)
    return t.c


def peindre_hangar(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS, flou)
    toles_soudees(t, y + 40, z, 1521, 2.4, 4.0); vieillir(t, q, 1522); coulures(t, y, z, 1523, 1.0)
    d = boite(y, z, -3.0, 3.0, ENVOL, 11.5, .1)
    t.pose(d, GRIS * .93)
    t.trait(np.where(d < 0, (z / .55 - np.round(z / .55)) * .55, 9.0), JOINT, l=.05, force=.5)
    t.trait(d, JOINT * .7, l=.1, force=.8)
    t.pose(boite(y, z, -.12, .12, ENVOL + .1, 12.6), BLANC, .9)
    vitres(t, y, z, 3.6, 5.6, 9.6, 10.5, 2, .15)
    ouverture(t, boite(y, z, -5.2, -4.3, ENVOL + .1, ENVOL + 2.1, .15), 'porte', y, z)
    ouverture(t, boite(y, z, -5.6, -4.0, 9.7, 10.8), 'grille', y, z)
    t.eclat(-.16 * np.clip(1 - (z - ENVOL) / 1.4, 0, 1) * np.clip(.6 + bruit(q * 1.1, 1525), 0, 1))
    return t.c


def peindre_tableau(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS, flou)
    toles_soudees(t, y + 40, z, 1531, 2.4, 4.6); vieillir(t, q, 1532); coulures(t, y, z, 1533, 1.0)
    t.trait(boite(y, z, -2.6, 2.6, .7, 4.9, .15), JOINT, l=.07, force=.7)         # porte du sonar remorqué
    for s in (-1, 1):
        ouverture(t, boite(s * y, z, 4.2, 5.0, 4.3, 5.0, .15), 'trou', y, z)
        t.trait(boite(s * y, z, 3.4, 6.2, 1.0, 3.6, .1), JOINT, l=.05, force=.45)
    inscrire_droit(t, 'D660', 1.2, -y, z, 2.2, GRIS * .62)
    t.pose(z - .45, NOIR_MER); t.pose(z + .3, CARENE)
    return t.c


def peindre_envol(q, flou):
    x, y, _ = q.T
    t = antiderapant(q, flou, 1541)
    r = np.hypot(x + 49.6, y)
    t.eclat(-.1 * np.exp(-(r / 5) ** 2) * np.clip(.5 + bruit(q * np.array((1.6, .3, 0)), 1545), 0, 1))
    d = np.hypot((x / 2.4 - np.round(x / 2.4)) * 2.4, (y / 2.4 - np.round(y / 2.4)) * 2.4)
    t.pose(d - .1, NOIR, .5)
    t.trait(r - 5.0, BLANC, l=.24, force=.92); t.trait(r - 1.8, BLANC, l=.16, force=.9)
    t.pose(np.where(r < 1.7, np.minimum(np.abs((x * 2.4) % 1 - .5), np.abs((y * 2.4) % 1 - .5)) / 2.4 - .05, 9.0), NOIR, .6)
    t.pose(np.maximum(boite(x, y, POUPE + .4, -38.0, -.12, .12), 1.9 - r), BLANC, .92)
    for a in (-57.0, -42.6):
        t.pose(np.abs(x - a) - .11 + 9 * (np.abs(y) > 6.6), BLANC, .9)
    for s in (-1, 1):
        t.trait(np.where(x > -48, y - s * .9, 9.0), NOIR, l=.05, force=.7)
    ecrire(t, 'RH', 1.9, -y, x, 2.4, -41.9, BLANC, force=.9)
    return t.c


def peindre_plage(q, flou):
    x, y, _ = q.T
    t = antiderapant(q, flou, 1551)
    t.pose(np.hypot(x - 42.6, y) - 2.3, GRIS * .8, .6)
    for a in (30.6, ):                              # emplacement de deux modules de silos à venir
        t.trait(np.where(x < 34.9, np.minimum(np.abs(np.abs(y) - 2.2), np.abs(x - a - 2)), 9.0), JOINT, l=.05, force=.5)
    t.trait(np.where(x > 50, np.abs(y) - .9, 9.0), ROUILLE, l=.1, force=.4)
    return t.c


def peindre_dessus_silos(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), GRIS * .9, flou)
    t.eclat(.06 * bruit(q * .8, 1561) + .05 * bruit(q * 5, 1562))
    for s in (-1, 1):
        t.trait(boite(x, s * y, 35.45, 38.95, .25, 4.15, .05), JOINT, l=.05, force=.8)
        ici = (x > 35.55) & (x < 38.85) & (s * y > .4) & (s * y < 4.05) & (np.abs(s * y - 2.2) > .1)
        d = np.maximum(np.abs((x - 35.6) / .81 % 1 - .5) * .81, np.abs((s * y - .4) / .95 % 1 - .5) * .95) - .35
        t.pose(np.where(ici, d, 9.0), GRIS * 1.06); t.trait(np.where(ici, d, 9.0), NOIR, l=.05, force=.7)
    return t.c


def peintres():
    g = 1501
    return {
        **peintres_de_bord(g),
        'babord': peindre_flanc(1, 1571, GRIS * 1.02, decor, noir=.45, rouge=-.3, rouille=.5),
        'tribord': peindre_flanc(-1, 1571, GRIS * 1.02, decor, noir=.45, rouge=-.3, rouille=.5),
        'hangar': peindre_hangar, 'tableau': peindre_tableau, 'envol': peindre_envol, 'plage': peindre_plage,
        'pyramide': peindre_pyramide, 'silos': gris(GRIS * .97, g + 41, 1.4), 'dessus-silos': peindre_dessus_silos,
        'tourelle': gris(CLAIR * .94, g + 43), 'tubes': peindre_tubes, 'suie': peindre_suie,
        'cloison': murs(g + 45, base=GRIS * .8, force=.7, rouille=.3),
        'passerelle': murs(g + 47, vitres=[((0, 1, 2, 3, 4), 13.75, 15.0, 1.7)], portes=[(5, [(2.0, TOIT), (9.4, TOIT)])], rouille=.2),
        'front': murs(g + 49, [('grille', p, 1.2, 2.6, 11.2, 11.9) for p in (0, 4)], portes=[(0, [(3.2, PLAGE)]), (4, [(5.4, PLAGE)])], rouille=.4),
        'tambour': murs(g + 51, [('trou', p, .7, 1.4, 28.3, 28.9) for p in range(0, 8, 2)], toles_=1.8, rouille=.2),
        'tambour-cone': gris(GRIS * 1.0, g + 53, .8),
        'cheminee': murs(g + 55, [(s, p, b, c, d, e) for p in (0, 2) for s, b, c, d, e in
                                  (('grille', 1.0, 2.6, 14.4, 15.8), ('grille', 3.4, 5.0, 14.4, 15.8), ('porte', 6.4, 7.4, 13.25, 15.25), ('grille', 8.6, 10.4, 14.4, 15.8))]),
        'rouf': murs(g + 57, [('grille', p, 1.0, 2.2, 13.6, 14.3) for p in (0, 2)], portes=[(0, [(6.4, TOIT)]), (2, [(5.0, TOIT)]), (3, [(3.0, TOIT)])]),
    }


def fdi():
    n = Navire()
    c = n.c
    c.flancs([(0, 1), (1, 2)])
    c.carene(2)
    c.tableau(0, 3)
    c.pont(POUPE, -36.3, 'envol', densite=1.0)
    c.pont(23.0, 47.0, 'plage', plat=PLAGE, retrait=.1)
    c.pavois(23.5, 47.0, .45)
    c.pont(47.0, PROUE - 2.1, 'plage')
    quad((47.0, -3.7, 8.75), (47.0, 3.7, 8.75), (47.0, 3.7, PLAGE), (47.0, -3.7, PLAGE), (1, 0, 0), 'gris', densite=.7)
    superstructure(n); mat(); cheminee(); armement(n); baies(n); bord_de_mer(n)
    return peintres()

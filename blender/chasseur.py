# Chasseur de mines de la classe Éridan (type tripartite, E-01) : construction et peinture (voir flotte.py). Marques de
# la Croix du Sud (M646).
#
# Cotes publiques : 51,5 m de long, 8,9 m de large, 3,6 m de tirant d'eau ; le reste (tonture, roufs, plage arrière) est
# relevé sur des photographies (approché, à vérifier).
import math
import numpy as np

from coques import *

POUPE, PIED, LIGNE = -25.4, 23.7, 1.5                      # poupe, étrave à la hauteur LIGNE
PLAGE, TOIT1, TOIT2, ABRI = 2.0, 7.3, 9.6, 10.7            # plage arrière, toits du grand rouf, de l'arrière, de la passerelle

ETRAVE = [(-2.5, 20.2), (-1.0, 21.8), (0, 22.8), (LIGNE, PIED)]
ARRIERE = [(-2.5, -13), (-.6, -22.4), (0, -24.0), (LIGNE, POUPE)]
LIGNE_Y = [(POUPE, 3.75), (-15, 4.25), (0, 4.35), (6, 4.2), (11, 3.65), (16, 2.6), (20, 1.4), (22.4, .5), (PIED, .012)]
FLOT_Y = [(-24.0, 2.9), (-15, 3.9), (0, 4.1), (5, 3.85), (10, 3.15), (15, 2.05), (19, 1.0), (21.6, .3), (22.8, .012)]
LIVET_Y = [(POUPE, 3.95), (-15, 4.4), (0, 4.45), (7, 4.4), (12, 4.05), (16.5, 3.3), (20, 2.2), (22.4, 1.05), (PIED, .015)]
CRETE = [(POUPE, 2.4), (-16.0, 2.4), (-14.9, 2.65), (-13.7, 3.35), (-12.7, 4.1), (-11.7, 4.4), (-10.6, 4.5), (0, 4.45), (8, 4.7), (14, 5.15),
         (19, 5.65), (PIED, 6.2)]
X = [POUPE, -22, -18, -14, -8, -2, 4, 8, 11, 13.8, 16.2, 18.2, 19.9, 21.3, 22.3, 23.1, PIED]

crete = lambda x: float(np.interp(x, *zip(*CRETE)))


def elance(x, z):
    """Avance de l'étrave au-dessus de LIGNE."""
    return np.clip((x - 8) / (PIED - 8), 0, 1) ** 1.6 * (z - LIGNE) * .44


def bord(x, z):
    a = lire(LIGNE_Y, x)
    return a + (lire(LIVET_Y, x) - a) * np.clip((z - LIGNE) / 3.4, 0, 1.15)


def le_long(X, z=None, retrait=.15, s=1):
    """Ligne du livet, pour les garde-corps."""
    return [(x + float(elance(x, z or crete(x))), s * (float(bord(x, z or crete(x))) - retrait), z or crete(x)) for x in X]


def roufs():
    pont_entre(POUPE, -9.0, PLAGE, 'plage', bord, maille=3)
    pont_entre(-10.6, 23.0, lambda x: crete(x) - .04, 'pont', bord, elance=elance, maille=2.5)
    # Le pont principal déborde sur la plage arrière, au-dessus de la baie du robot.
    loft([(4.28, [(-15.6, -2.9), (-10.5, -4.2), (-10.5, 4.2), (-15.6, 2.9)]), (4.48, [(-15.6, -2.9), (-10.5, -4.2), (-10.5, 4.2), (-15.6, 2.9)])], 'gris', 'pont', dessous='sombre')
    a, y = [float(bord(-9.0, z)) - .08 for z in (PLAGE, 4.4)]
    quad((-9.0, -a, PLAGE), (-9.0, a, PLAGE), (-9.0, y, 4.4), (-9.0, -y, 4.4), (-1, 0, 0), 'cloison', densite=.8)
    for s in (-1, 1):
        for x in (-15.3, -12.6):
            barre((x, s * 2.8, PLAGE), (x, s * 2.8, 4.3), .09, 'mature', 6)
    # Grand rouf nervuré, local arrière, passerelle et ses cages latérales.
    b = lambda e, z: [(-7.8, -3.35 + e, z), (13.4 - e, -3.25 + e, z), (15.6 - e, -1.9, z), (15.6 - e, 1.9, z), (13.4 - e, 3.25 - e, z), (-7.8, 3.35 - e, z)]
    volume([b(0, 4.3), b(.05, TOIT1)], 'rouf', 'toit')
    bloc(-11.4, -8.4, -2.3, 2.3, 4.4, 7.0, 'local', 'toit')
    q = lambda e: [(6.6, -3.2 - e), (11.6, -3.2 - e), (13.4 + e, -2.0 - e * .6), (13.4 + e, 2.0 + e * .6), (11.6, 3.2 + e), (6.6, 3.2 + e)]
    loft([(TOIT1, q(0)), (8.75, q(0)), (10.25, q(.22)), (10.5, q(.36)), (ABRI, q(.3))], 'passerelle', 'toit')
    for s in (-1, 1):
        k = lambda z, e: [(8.4, s * 3.1, z), (11.4 + e, s * 3.1, z), (11.0 + e, s * 4.3, z), (8.4, s * 4.3, z)][::s]
        volume([k(TOIT1 - .25, -.5), k(7.75, 0), k(8.7, 0)], 'gris', 'plancher', dessous='gris', densite=.8)
        bloc(1.0, 4.4, *sorted((s * 3.3, s * 4.15)), 6.55, 6.65, 'gris', dessous='gris', densite=.6)
        for i in range(3):
            radeau(1.6 + 1.1 * i if s < 0 else 1.6 + 1.1 * i, s * 3.75, 7.0, .34, 1.0)
        garde([(x, s * 3.1, TOIT1) for x in (-7.6, 0, 6.4)], h=1.0, ecart=1.8, r=.03)
        garde([(11.7, s * 3.0, ABRI), (13.2, s * 1.9, ABRI)], h=.6, r=.025)
        garde(le_long((-10.4, -6, 0, 6, 11), s=s), h=1.0, ecart=2.0, r=.03)
        garde(le_long((13, 16, 19, 21, 22.6, 23.5), s=s), h=1.05, ecart=1.7, r=.03)
        garde(le_long((-25.3, -20, -16), 2.4, s=s), h=1.05, ecart=1.7, r=.03)
        tuyau(le_long((-7, 0, 7), crete(0) + 1.25, 1.1, s), .05, 'gris', 6, (1, 2), 'manche', False)          # manche le long du rouf
        bouee((-3.4, s * 3.42, 5.5), 1, .34); bouee((12.4, s * 3.3, 6.0), 1, .34)
    garde([(-25.2, -3.7, 2.4), (-25.2, 3.7, 2.4)], h=1.05, ecart=1.7, r=.03)
    # Bloc arrière du second niveau, cheminée tronquée à lèvre noire.
    volume([contour(-7.2, 1.4, 2.45, TOIT1), contour(-7.2, 1.2, 2.4, TOIT2)], 'local', 'toit')
    volume([contour(-3.9, 1.0, 1.75, TOIT2), contour(-3.3, -.1, 1.25, (11.5, 11.9))], 'cheminee', 'noir')
    volume([contour(-3.4, 0, 1.32, (11.35, 11.75)), contour(-3.4, 0, 1.3, (11.75, 12.15))], 'suie', 'noir')
    for x in (-2.6, -1.4):
        barre((x, 0, 11.7), (x - .2, 0, 12.3), .33, 'suie', 12, pas=(1, 3))


def mature():
    # Mât à pible, longue vergue haubanée, veille optronique et fanaux.
    x = 5.2
    volume([contour(x - .55, x + .55, .42, TOIT1), contour(x - .4, x + .4, .34, 13.6), contour(x - .26, x + .26, .24, 18.4)], 'mat', 'gris')
    barre((x, 0, 18.3), (x, 0, 21.8), .14, 'mature', 8, pas=(1, 2), r2=.08); barre((x, 0, 21.7), (x, 0, 23.0), .03, 'mature')
    poutre((x + .1, -4.2, 18.15), (x + .1, 4.2, 18.15), .32, .3, 'mature')
    for s in (-1, 1):
        tuyau([(x + .1, s * .4, 17.2), (x + .1, s * 2.2, 17.35), (x + .1, s * 3.9, 17.9)], .05, 'mature', 5, (1, 2), bouts=False)
        for y in (1.2, 2.1, 3.0):
            barre((x + .1, s * y, 17.3), (x + .1, s * y, 18.0), .035, 'mature')
        for y, h in ((1.0, .9), (1.7, .55), (2.5, 1.3), (3.3, .7), (4.1, 1.5)):
            barre((x + .1, s * y, 18.3), (x + .1, s * y, 18.3 + h), .04, 'mature', 4)
        tuyau([(x + .1, s * 4.0, 18.3), (x + .1, s * 4.3, 19.0), (x + .1, s * 4.9, 19.3), (x + .5, s * 5.3, 19.2)], .05, 'mature', 5, (1, 2))
        for y in (2.0, 2.8, 3.6):
            barre((x, s * y, 18.0), (x - .4, s * (y * .4 + 2.0), ABRI if y < 2.5 else TOIT1), .013, 'noire')
        fouet(-1.0, s * 2.2, TOIT2, 8.5, .2, .04)
    for z, dx in ((14.6, .6), (16.2, .6), (12.4, .7)):
        barre((x + .3, 0, z), (x + dx, 0, z), .05, 'mature', 4); barre((x + dx, 0, z - .15), (x + dx, 0, z + .2), .12, 'noire', 8)
    barre((x + .3, .5, 20.6), (x + .3, .5, 21.0), .16, 'clair', 10); bloc(x - .25, x + .25, -.6, .6, 20.0, 20.1, 'gris', pas=(0, 0), densite=.5)
    boule((x, -1.6, 14.2), .32, 'noire')                                                              # marques de navire occupé à chasser
    for z in np.arange(8.0, 17.6, .45):
        barre((x - .56 + (z - 7.3) * .025, -.18, z), (x - .56 + (z - 7.3) * .025, .18, z), .02)
    pavillon((x - .6, .9, 13.0), (x - .6, .9, 17.8), 1.5)
    volume([contour(9.0, 10.3, .5, ABRI), contour(9.3, 10.0, .32, 12.2)], 'gris', 'clair'); radar(9.65, 0, 12.1, 2.3, 65, .25)
    barre((11.4, -1.3, ABRI), (11.4, -1.3, 11.8), .06, 'mature', 5); barre((11.25, -1.3, 11.95), (11.6, -1.3, 11.95), .24, 'clair', 12)
    barre((11.4, 1.3, ABRI), (11.4, 1.3, 11.6), .06, 'mature', 5); barre((11.25, 1.3, 11.75), (11.6, 1.3, 11.75), .2, 'clair', 12)
    dome(8.0, 1.8, 11.9, .3, ABRI)
    # Antenne de communication sous son dôme, sur un mât à l'arrière du rouf.
    barre((-6.4, -1.5, TOIT2), (-6.4, -1.5, 12.2), .2, 'clair', 10, pas=(1, 3))
    a = np.linspace(0, 2 * math.pi, 19)
    P = np.array([[(-6.4 + w * math.cos(b), -1.5 + w * math.sin(b), z) for b in a] for z, w in ((12.2, .1), (12.25, .7), (12.5, 1.05), (13.5, 1.08), (14.05, .98), (14.45, .74), (14.72, .38), (14.8, .01))])
    nappe(P, [[(b * w, v) for b in a] for w, v in zip((.1, .7, 1.05, 1.08, .98, .74, .38, .01), (0, .6, 1.0, 2.0, 2.6, 3.1, 3.5, 3.9))], 'dome', 'dome', np.repeat([[-6.4, -1.5, 13.4]], 8, 0), (1, 2))
    treillis([(TOIT2, -6.0, -5.2, .0 + .35), (12.0, -6.0, -5.2, .35)], .03, croix=False)


def materiel():
    # Canon de 20 mm dans son enceinte, guindeau, panneaux de la plage avant.
    z = crete(17.6)
    loft([(z, octogone(17.6, 0, 1.35)), (z + .95, octogone(17.6, 0, 1.35))], 'gris', 'plancher')
    barre((17.6, 0, z + .9), (17.6, 0, z + 1.7), .22, 'gris', 10)
    bloc(17.0, 18.1, -.28, .28, z + 1.6, z + 2.05, 'coffre', densite=.6, pas=(0, 0)); barre((18.0, 0, z + 1.85), (19.9, 0, z + 2.05), .045, 'noire', 8)
    bloc(17.2, 17.35, -.8, .8, z + 1.4, z + 2.3, 'gris', densite=.6, pas=(0, 0))
    z = crete(20.4)
    barre((20.6, -.75, z + .45), (20.6, .75, z + .45), .3, 'noire', 12, pas=(1, 3)); bloc(20.2, 21.0, -.35, .35, z, z + .8, 'coffre', densite=.6)
    for s in (-1, 1):
        bittes(19.0, s * (float(bord(19, 5.5)) - .55), crete(19.0), .5, .1, .4); bittes(9.6, s * 3.85, crete(9.6), .5, .1, .4); bittes(-22.0, s * 3.4, PLAGE, .5, .1, .4)
        champignon(15.9, s * 2.7, crete(16), .2, .6); champignon(-5.8, s * 1.4, TOIT2, .22, .7)
        # Ancre à jas relevée contre l'étrave.
        a = np.array([23.4 + 1.3, s * (float(bord(22.7, 5.6)) + .12), 5.55])
        barre(a, a + (-1.5, s * .55, -.15), .08, 'noire', 6); poutre(a + (-1.6, s * .05, -.6), a + (-1.45, s * .8, .5), .2, .28, 'noire', densite=.4, pas=(0, 0))
    barre((23.0 + 1.9, 0, 6.1), (23.0 + 2.1, 0, 8.0), .03, n=4)
    # Plage arrière : grue repliable, semi-rigide, robots de déminage, bossoir, sacs et tourets.
    barre((-20.4, -1.7, PLAGE), (-20.4, -1.7, 3.7), .42, 'clair', 14, pas=(1, 3))
    A = [(-20.4, -1.7, 3.6), (-22.6, -1.5, 6.6), (-19.6, -1.8, 7.3), (-18.4, -1.9, 6.4)]
    poutre(A[0], A[1], .5, .62, 'clair'); poutre(A[1], A[2], .34, .42, 'clair'); poutre(A[2], A[3], .2, .24, 'clair')
    barre((-20.9, -1.65, 3.7), (-22.0, -1.55, 5.7), .1, 'noire', 8); barre(A[3], np.array(A[3]) - (0, 0, 1.2), .02, 'noire')
    semi_rigide(-20.2, 2.05, PLAGE + .35, 4.6, 1.9, True)
    for x in (-21.4, -19.0):
        bloc(x - .08, x + .08, 1.3, 2.8, PLAGE, PLAGE + .5, 'gris', pas=(0, 0), densite=.5)
    for y, dx in ((3.05, 0), (-3.0, .4)):          # deux robots jaunes, flotteur orange au-dessus
        c = np.array([-13.1 + dx, y, PLAGE + .95])
        L = [(1.35, 0), (1.25, .2), (.9, .34), (.2, .37), (-.7, .34), (-1.2, .2), (-1.35, .05)]
        peau([anneau(c[0] + u, c[1], w, w, c[2] - w, c[2] + w, 2.0, 12) for u, w in L], 'robot', 'jaune', (1, 2))
        peau([anneau(c[0] + u * .5, c[1], w * .55, w * .55, c[2] + .34 - w * .4, c[2] + .42 + w * .5, 2.0, 10) for u, w in L], 'flotteur', 'orange', (1, 2))
        for s in (-1, 1):
            barre(c + (-.9, s * .5, -.05), c + (-.2, s * .5, -.05), .13, 'jaune', 8); bloc(c[0] - .5, c[0] + .5, c[1] + s * .22 - .05, c[1] + s * .22 + .05, PLAGE, PLAGE + .7, 'gris', pas=(0, 0), densite=.5)
    for x, y, r in ((-16.6, -.9, .55), (-17.0, .6, .45), (-10.2, 1.0, .6)):
        barre((x, y - .6, PLAGE + .65), (x, y + .6, PLAGE + .65), r, 'noire', 14, pas=(1, 3))
        for s in (-1, 1):
            barre((x, y + s * .64, PLAGE + .65), (x, y + s * .7, PLAGE + .65), r + .14, 'clair', 14, pas=(1, 3))
    barre((-14.6, -3.1, 4.5), (-14.6, -3.1, 6.6), .11, 'clair', 8); poutre((-14.6, -3.1, 6.5), (-15.6, -4.9, 7.0), .16, .2, 'clair')
    for i in range(5):                              # flotteurs de balisage
        boule((-10.6 + .5 * i, 1.7 - .25 * (i % 2), 7.2), .27, 'orange')
    for x, y in ((-24.3, -2.6), (-24.3, -1.2)):
        bloc(x - .5, x + .5, y - .55, y + .55, PLAGE, PLAGE + .8, 'coffre', densite=.6, pas=(0, 0))
    mitrailleuse((-24.0, 2.4, PLAGE), 150); mitrailleuse((4.8, 2.8, TOIT1), 85); mitrailleuse((4.8, -2.8, TOIT1), -85)
    a, b = np.array([-25.4, 0, 2.4]), np.array([-26.2, 0, 5.0])
    barre(a, b, .03, n=4); pavillon(a, b, 1.5)
    for s in (-1, 1):                               # échelle de pilote, safrans actifs
        volume([contour_en(-23.4, -22.0, s * 1.6 - .08, s * 1.6 + .08, -2.6), contour_en(-23.7, -21.8, s * 1.6 - .1, s * 1.6 + .1, -.6)], 'carene', densite=.2, pas=(0, 0))


# ---------------------------------------------------------------------------
# Peinture.


def decor(t, x, y, z, cote):
    for a in (-7.6, -4.6, 2.4, 4.9, 7.4):           # hublots
        c = np.hypot(x - a, z - 3.1)
        t.trait(c - .2, CLAIR, l=.07, force=.7); t.pose(c - .16, SOMBRE)
    for a in (-9.0, -.6, 8.8, 15.4):                # chaumards du livet
        ouverture(t, boite(x, z, a - .22, a + .22, 4.05, 4.25, .08), 'trou', x, z)
    t.trait(np.where(x > -12, z - np.interp(x, *zip(*CRETE)) + .22, 9.0), CLAIR, l=.05, force=.5)
    t.trait(np.where(x > -12, z - np.interp(x, *zip(*CRETE)) + .3, 9.0), JOINT, l=.03, force=.6)
    for k, a in enumerate(np.arange(-22, 18, 4.7)):
        c = .9 + .8 * ((k * .37) % 1)
        t.pose(np.hypot(x - a, z - c) - .07, SOMBRE)
        t.eclat(-.18 * np.exp(-((x - a) / .1) ** 2) * np.clip((c - z) * 4, 0, 1))
    inscrire(t, cote, 'M646', 1.75, x, z, 11.6, 1.45, NOIR * 1.1, ou=(z < 4.2) & (z > 1))
    inscrire(t, cote, 'CROIX DU SUD', .42, x, z, -21.6, 1.05, BLANC, ou=z < 1.8)
    rouiller(t, .75 * np.exp(-((x - 23.3 + (5.2 - z) * .32) / .3) ** 2) * np.clip((5.6 - z) * 1.2, 0, 1) * np.clip(.35 + bruit(np.stack([x * 5, z * .5, 0 * x], 1), 17), 0, 1))
    for a in (-22.4, 18.6):
        t.pose(np.where((z % .3) < .15, boite(x, z, a, a + .13, .3, 1.5), 9.0), BLANC, .8)


def peindre_rouf(q, flou):
    """Bordé nervuré du grand rouf : nervures verticales, portes étanches, hublots, main courante."""
    a, z, k = q.T
    l = k % 1000
    pan = np.round((k - l) / 1000)
    t = Toile(len(q), GRIS * 1.05, flou)
    vieillir(t, np.stack([a, pan * 5, z], 1), 1711); coulures(t, a + pan * 31, z, 1712, .8)
    n = (a / .36 - np.round(a / .36)) * .36
    cote = (pan == 0) | (pan == 4)
    u = np.where(pan == 0, a, l - a)                # depuis l'arrière
    lisse = (u > 9.6) & (u < 12.8)
    t.trait(np.where(cote & ~lisse & (z > 4.7) & (z < 7.0), n - .04, 9.0), CLAIR, l=.05, force=.55)
    t.trait(np.where(cote & ~lisse & (z > 4.7) & (z < 7.0), n + .03, 9.0), JOINT, l=.05, force=.5)
    for b in (3.6, 13.6):
        ouverture(t, np.where(cote, boite(u, z, b, b + .85, 4.75, 6.65, .3), 9.0), 'porte', u, z)
    for b, c in ((10.0, 11.1), (11.3, 12.4)):
        ouverture(t, np.where(cote, boite(u, z, b, c, 4.8, 6.7, .06), 9.0), 'porte', u, z)
    for b in (7.6, 8.5, 16.2):
        c = np.where(cote, np.hypot(u - b, z - 6.2), 9.0)
        t.trait(c - .2, CLAIR, l=.07, force=.7); t.pose(c - .15, SOMBRE)
    for p, b in ((1, 1.2), (3, 1.2), (2, .8), (2, 3.0)):
        c = np.where(pan == p, np.hypot(a - b, z - 6.3), 9.0)
        t.trait(c - .24, CLAIR, l=.07, force=.7); t.pose(c - .18, SOMBRE)
    m = boite(np.where(pan == 2, a - l / 2, 99), z, -.75, .75, 6.75, 7.05, .03)
    t.pose(m, np.array((70, 44, 30)) / 255)
    t.trait(z - 5.55, CLAIR, l=.05, force=.7); t.trait(z - 5.5, JOINT, l=.03, force=.6)
    return t.c


def peindre_tableau(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS, flou)
    vieillir(t, q, 1722); coulures(t, y, z, 1723, .8)
    _, larg = texte('M646', 1.15, ppm=60, flou=.02)
    ecrire(t, 'M646', 1.15, -y, z, 3.4 - larg, .75, NOIR * 1.1)
    t.trait(boite(y, z, .9, 1.3, .2, 2.2), CLAIR, l=.05, force=.5)
    t.pose(z - .2, NOIR_MER)
    return t.c


def peintres():
    g = 1701
    sol = np.array((86, 90, 94)) / 255
    flanc = lambda c: peindre_flanc(c, 1731, GRIS * 1.03, decor, 9.0, 40.0, noir=.2, rouge=-.6, carene=NOIR_MER, rouille=1.2)   # coque en composite, sans tôles
    return {
        **peintres_de_bord(g, NOIR_MER), 'babord': flanc(1), 'tribord': flanc(-1), 'tableau': peindre_tableau, 'rouf': peindre_rouf,
        'pont': lambda q, flou: antiderapant(q, flou, g + 41, sol).c, 'plage': lambda q, flou: antiderapant(q, flou, g + 43, sol * .9).c,
        'cloison': murs(g + 45, base=GRIS * .6, portes=[(0, [(1.6, PLAGE), (6.0, PLAGE)])], force=.8),
        'local': murs(g + 47, details=[('grille', p, a, a + 1.1, 7.7, 8.9) for p in (0, 2) for a in (.5, 1.9, 4.2, 5.5)], portes=[(0, [(1.0, 4.45)]), (2, [(.8, 4.45)]), (3, [(1.0, 4.45), (3.2, 4.45)])], rouille=.8),
        'passerelle': murs(g + 49, vitres=[(tuple(range(5)), 8.95, 10.05, .95)], portes=[(5, [(2.6, TOIT1)])], rouille=.3),
        'cheminee': murs(g + 51, [('grille', p, 1.0, 2.2, 10.0, 10.7) for p in (0, 2)]), 'mat': murs(g + 53, toles_=1.6, rouille=.5),
        'suie': gris(NOIR * 1.1, g + 55, 2.0), 'dome': gris(np.array((186, 180, 166)) / 255, g + 57, .8),
        'jaune': gris(np.array((226, 178, 30)) / 255, g + 59, 1.4), 'orange': gris(np.array((214, 92, 48)) / 255, g + 61, 1.4),
    }


def chasseur_de_mines():
    c = Coque(ETRAVE, ARRIERE, [(LIGNE_Y, LIGNE), (FLOT_Y, 0.0),
                                ([(-22.4, 1.6), (-14, 3.3), (0, 3.7), (6, 3.2), (13, 1.8), (18, .7), (21.8, .012)], -1.1),
                                ([(-13, .2), (-6, 1.3), (3, 1.4), (10, .7), (20.2, .012)], -2.5)], X, [(1, 1.2), (0, 1), (1, 1)])
    c.flancs([(0, 1)]); c.carene(1); c.tableau(0, 2)
    muraille_percee(CRETE, c.P[:, 0, 0], bord, [LIGNE], (), (1, 1), 3.0, elance)
    y = [float(bord(POUPE, LIGNE)), float(bord(POUPE, 2.4))]
    P = np.array([[(POUPE, s * a, z) for a, z in zip(y, (LIGNE, 2.4))] for s in (-1, 1)])
    nappe(P, P[..., 1:], 'tableau-haut', 'tableau', (-1, 0, 0))
    n = len(NAPPES)
    P = [(x, float(bord(x, 2.4)) - .1, 2.4) for x in (POUPE, -21, -16, -12)]     # face intérieure du pavois de la plage
    nappe([[(x, a, z), (x, a, PLAGE)] for x, a, z in P], [[(x, z), (x, PLAGE)] for x, a, z in P], 'pavois-plage', 'pavois', (0, -1, 0), densite=.6)
    nappe([[(x, a + .1, z), (x, a, z)] for x, a, z in P], [[(x, 0), (x, .1)] for x, a, z in P], 'dessus-plage', 'pavois', (0, 0, 1), densite=.6)
    symetriser(n)
    roufs(); mature(); materiel()
    return peintres()

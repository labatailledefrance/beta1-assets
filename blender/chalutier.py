# Chalutier de pêche arrière de 20 m (E-01) et son épave échouée : construction et peinture (voir flotte.py et
# civils.py). Livrée des chalutiers bretons ; nom et immatriculation inventés.
#
# Gabarit : 20 m de long, 6,5 m de large, 2,8 m de tirant d'eau ; formes relevées sur des photographies de chalutiers de
# Lorient (approchées, à vérifier).
import math
import numpy as np

from coques import *

BLEU_MER = np.array((38, 54, 92)) / 255
ROUGE_BRETON = np.array((186, 44, 40)) / 255
CREME = np.array((206, 178, 116)) / 255
FER = np.array((122, 78, 54)) / 255

PONT, ABRI, PASSERELLE = 1.35, 4.45, 7.0                   # pont de travail, toit de l'abri, toit de la passerelle
ETRAVE = [(-2.5, 6.2), (-1.2, 7.7), (0, 8.5), (2.0, 9.2), (4.9, 10.1)]
ARRIERE = [(-2.0, -8.6), (-.8, -9.6), (0, -9.8), (2.4, -9.9)]
LIVET_Y = [(-9.9, 2.75), (-7, 3.05), (-2, 3.25), (2, 3.2), (5, 2.75), (7.4, 1.75), (9.2, .62), (10.1, .003)]
LIVET_Z = [(-9.9, 2.4), (-5, 2.45), (0, 2.75), (4, 3.3), (7.5, 4.1), (10.1, 4.9)]
X = [-9.9, -8.2, -6.5, -4.8, -3.2, -1.5, 0, 1.8, 3.6, 5.2, 6.6, 7.8, 8.8, 9.6, 10.1]
LIGNES = [(LIVET_Y, LIVET_Z),
          ([(-9.9, 2.7), (-2, 3.2), (2, 3.05), (5, 2.35), (7.4, 1.25), (9.3, .003)], [(-9.9, 1.2), (0, 1.35), (5, 1.75), (9.3, 2.3)]),
          ([(-9.8, 2.55), (-3, 3.05), (1.5, 2.8), (4.5, 2.0), (7, .85), (8.5, .003)], 0.0),
          ([(-9.5, 1.7), (-5, 2.35), (0, 2.3), (4, 1.2), (7.6, .003)], -1.1),
          ([(-8.6, .2), (-4, .3), (2, .3), (6.2, .003)], [(-8.6, -1.9), (-4, -2.4), (6.2, -2.4)])]
MUR = [(-6.4, 0), (-3.3, 1), (-1.5, 1), (0, 1), (1.8, 1), (3.6, 1)]     # flanc de l'abri : abscisse, hauteur relative

haut_abri = lambda x: float(np.interp(x, (-3.3, 3.6), (ABRI, ABRI + .1)))


def abri(c):
    """Abri du pont, dans le prolongement du bordé, et passerelle."""
    P = []
    for x, k in MUR:
        y, z = (float(v) for v in c.livet(x))
        P.append([(x, y - .12 * k * w, z + (haut_abri(x) - z) * k * w) for w in (1, .5, 0)])
    P = np.array(P)
    flanquer(P, 'abri', P[:, 1] * (1, 0, 1), (1, 2))
    y = P[:, 0, 1]
    A = P[1:, 0]
    nappe(np.stack([A * (1, -1, 1), A], 1), np.stack([A[:, :2] * (1, -1), A[:, :2]], 1), 'toit-abri', 'toit', (0, 0, 1))
    e = .11                                         # tranche et face intérieure du mur incliné
    B = P[:2, 0]
    n = len(NAPPES)
    nappe(np.stack([B, B - (0, e, 0)], 1), [[(0, 0), (0, e)], [(3.5, 0), (3.5, e)]], 'tranche', 'blanc', (-.5, 0, 1))
    l = [float(v) for v in c.livet(-6.4)]; m = [float(v) for v in c.livet(-3.3)]
    nappe([[(-6.4, l[0] - e, l[1])] * 2, [(-3.3, y[1] - e, haut_abri(-3.3)), (-3.3, m[0] - e, m[1])]],
          [[(0, 0), (0, 0)], [(3.1, 2), (3.1, 0)]], 'joue', 'blanc', (0, -1, 0))
    symetriser(n)
    for x, k, z0, h, sens, sorte in ((-3.3, 1, PONT, ABRI, -1, 'mur-arriere'), (3.6, -1, 2.3, ABRI + .1, 1, 'mur-avant')):
        b = float(c.livet(x)[0]) - .02              # mur en travers, plus large au livet qu'au toit
        zs = [z0, float(c.livet(x)[1]), h]
        P = np.array([[(x, u * w, z) for u in (-1, 1)] for z, w in zip(zs, (c.demi(x, z0) - .04, b, y[k] - .02))])
        nappe(P, P[..., 1:], sorte, sorte, (sens, 0, 0), q=P[..., [1, 2, 0]])
    q = lambda e, r=0.: [(-1.6 - r, -1.95 - e), (1.5, -1.95 - e), (2.7 + e * 1.4, -1.25 - e), (2.7 + e * 1.4, 1.25 + e), (1.5, 1.95 + e), (-1.6 - r, 1.95 + e)]
    loft([(ABRI - .05, q(0)), (5.45, q(0)), (6.5, q(.2))], 'passerelle')
    loft([(6.5, q(.42, .12)), (6.62, q(.46, .15)), (6.92, q(.34, .1)), (PASSERELLE, q(.2))], 'casquette', 'toit', dessous='blanc')


def pont_de_travail(c, entier):
    c.pont(-9.85, -3.25, 'pont', plat=PONT, retrait=.12)
    c.pont(3.55, 9.5, 'pont', dz=.75, retrait=.1)
    c.pavois(-9.9, -3.3, 1.25); c.pavois(3.6, 9.55, .85)
    y = float(c.livet(-9.9)[0])
    quad((-9.78, -y + .1, PONT), (-9.78, y - .1, PONT), (-9.78, y - .1, 2.4), (-9.78, -y + .1, 2.4), (1, 0, 0), 'pavois')
    quad((-9.9, -y, 2.4), (-9.78, -y, 2.4), (-9.78, y, 2.4), (-9.9, y, 2.4), (0, 0, 1), 'fer', densite=.6)
    n = len(NAPPES)
    # Listons, dalots.
    for dz, h, ep in ((-.06, .14, .08), (-1.15, .12, .07)):
        P = []
        for x in np.linspace(-9.85, 9.6, 15):
            yl, zl = (float(v) for v in c.livet(x)); z = zl + dz
            P.append((x, max(c.demi(x, z), .003), z))
        liston(P, h, ep, 'fer' if dz < -1 else 'blanc')
    symetriser(n)
    # Portique arrière : jambes en caisson, traverse, poulies, contrefiches.
    for s in (-1, 1):
        poutre((-9.35, s * 2.45, PONT), (-9.2, s * 2.2, 6.5), .34, .46, 'fer', haut=(1, 0, 0))
        poutre((-9.15, s * 2.25, 5.6), (-6.3, s * 2.35, 2.5), .16, .2, 'fer')
        poutre((-5.5, s * 2.35, PONT), (-5.5, s * 2.35, 4.7), .24, .3, 'blanc', haut=(1, 0, 0))
        poutre((-5.4, s * 2.35, 4.6), (-3.2, s * 2.35, 4.35), .16, .2, 'blanc')
        poutre((-9.3, s * 2.15, 5.9), (-10.35, s * 2.45, 6.0), .2, .26, 'fer')
        barre((-10.25, s * 2.35, 5.75), (-10.25, s * 2.55, 5.75), .26, 'noire', 12, pas=(1, 3))
    poutre((-9.2, -2.45, 6.55), (-9.2, 2.45, 6.55), .42, .36, 'fer'); poutre((-5.5, -2.5, 4.75), (-5.5, 2.5, 4.75), .26, .26, 'blanc')
    for y in (-1.3, 0, 1.3):
        barre((-9.2, y, 6.2), (-9.2, y, 6.4), .03, 'noire', 4); barre((-9.2, y - .07, 6.02), (-9.2, y + .07, 6.02), .2, 'noire', 10)
    # Deux enrouleurs de filet, en biais derrière l'abri.
    for y0, y1, k in ((-2.05, -.12, 0), (.12, 2.05, 1)):
        x, z = -6.6, 3.05
        R = [(y0, .02), (y0, 1.02), (y0 + .07, 1.02), (y0 + .07, .02)]
        for a, b in ((y0, y0 + .07), (y1 - .07, y1)):
            barre((x, a, z), (x, b, z), 1.02, 'joue-enrouleur', 20, pas=(1, 2))
        if entier:
            t = np.linspace(0, 2 * math.pi, 19)
            Y = np.linspace(y0 + .07, y1 - .07, 7)
            r = .78 + .06 * np.sin(np.arange(7) * 2.4 + k)
            P = np.array([[(x + w * math.cos(a), y, z + w * math.sin(a)) for a in t] for y, w in zip(Y, r)])
            nappe(P, [[(a * .8, y) for a in t] for y in Y], f'filet-{k}', f'filet-{k}', np.repeat([[x, 0, z]], 7, 0) + np.stack([0 * Y, Y, 0 * Y], 1), (3, 2))
        else:
            barre((x, y0, z), (x, y1, z), .22, 'fer', 10, pas=(1, 2))
        for y in (y0 + .03, y1 - .03):
            poutre((x - .5, y, PONT), (x, y, z), .1, .14, 'fer', haut=(1, 0, 0)); poutre((x + .5, y, PONT), (x, y, z), .1, .14, 'fer', haut=(1, 0, 0))
    # Panneaux de chalut pendus au portique.
    for s in (-1, 1) if entier else (1,):
        c0 = np.array([-9.9, s * 2.98, 3.6])
        L = [(-.85, -.72), (.75, -.72), (.95, -.45), (.95, .5), (.7, .75), (-.85, .75)]
        for f in (1, -1):
            p = np.array([[c0 + (0, f * .04, 0)] * 7, [c0 + (u, f * .04 - s * .12 * v, v) for u, v in L + L[:1]]])
            nappe(p, p[..., [0, 2]], 'panneau-chalut', 'fer', (0, f, 0))
        for v in (-.4, .05, .5):
            poutre(c0 + (-.85, s * .07 - s * .12 * v, v), c0 + (.93, s * .07 - s * .12 * v, v), .08, .07, 'fer', densite=.6, pas=(0, 0))
        tuyau([c0 + (0, -s * .1, .7), (-10.2, s * 2.45, 5.6)], .02, 'noire', 4)
        tuyau([c0 + (.5, -s * .1, .7), (-10.2, s * 2.45, 5.6)], .02, 'noire', 4)
    # Treuils contre l'abri, caisses à poisson.
    for s in (-1, 1):
        barre((-3.95, s * .5, PONT + .75), (-3.95, s * 1.9, PONT + .75), .38, 'cable', 14, pas=(1, 3))
        for y in (.45, 1.9):
            barre((-3.95, s * y, PONT + .75), (-3.95, s * (y + .07), PONT + .75), .6, 'fer', 14, pas=(1, 3))
        bloc(-4.3, -3.6, *sorted((s * .3, s * 2.05)), PONT, PONT + .25, 'fer', densite=.6)
    if entier:
        for i, (x, y, k) in enumerate(((-4.9, -1.9, 3), (-4.9, -1.15, 2), (-4.95, 1.6, 4), (-8.4, 1.7, 2), (-8.35, .95, 1))):
            for j in range(k):
                d = .03 * math.sin(i * 7 + j * 5)
                bloc(x - .22 + d, x + .22 + d, y - .35, y + .35, PONT + .27 * j, PONT + .27 * j + .25, 'caisse-bleue' if (i + j) % 3 else 'caisse-jaune', 'fond-caisse', densite=.8, pas=(0, 0))


def avant(c, entier):
    z = lambda x: float(c.livet(x)[1]) - .75
    bloc(6.2, 7.0, -.4, .4, z(6.6), z(6.6) + .6, 'fer', densite=.7); barre((6.6, -.75, z(6.6) + .7), (6.6, .75, z(6.6) + .7), .24, 'cable', 12, pas=(1, 3))
    tuyau([(6.7, .1, z(6.6) + .8), (8.2, .1, z(8) + .95), (9.6, .05, z(9.6) + .8)], .03, 'noire', 4)
    barre((4.6, 1.5, z(4.6)), (4.6, 1.5, 4.9), .19, 'blanc', 12, pas=(1, 3))            # grue de débarquement
    poutre((4.6, 1.5, 4.8), (5.6, 1.0, 6.9), .22, .26, 'blanc'); poutre((5.6, 1.0, 6.85), (7.3, .4, 6.4), .16, .18, 'blanc')
    barre((4.75, 1.4, 4.3), (5.25, 1.2, 6.0), .05, 'noire', 6); barre((7.3, .4, 6.35), (7.3, .4, 5.6), .02, 'noire')
    bloc(4.3, 5.4, -1.5, -.4, z(4.8), z(4.8) + .3, 'pavois', 'toit', densite=.7)
    for s in (-1, 1):
        bittes(7.6, s * 1.05, z(7.6), .4, .07, .4); bittes(-9.0, s * 1.7, PONT, .4, .08, .45)
    garde([(x, s_ * (float(c.livet(x)[0]) - .1), float(c.livet(x)[1])) for s_, x in ((1, 3.7), (1, 5.4), (1, 7.2), (1, 8.8), (1, 9.8))], .75, 1.2, .025)
    garde([(x, -(float(c.livet(x)[0]) - .1), float(c.livet(x)[1])) for x in (3.7, 5.4, 7.2, 8.8, 9.8)], .75, 1.2, .025)
    for s in (-1, 1):                               # ancres au davier
        a = np.array([9.15, s * .74, 3.6])
        barre(a, a + (-1.0, s * .42, -.05), .05, 'noire', 6); poutre(a + (-.02, s * -.02, -.42), a + (.02, s * .02, .38), .13, .2, 'noire', haut=(1, 0, 0), densite=.4, pas=(0, 0))


def mature(entier):
    # Mât tripode sur la passerelle, radars, feux, projecteurs, antennes.
    t = PASSERELLE
    volume([contour(-.95, -.35, .3, t), contour(-.8, -.5, .16, 10.2)], 'mat', 'blanc')
    for s in (-1, 1):
        barre((-1.5, s * 1.3, t), (-.7, s * .15, 9.3), .05, 'blanc', 6, pas=(1, 2))
    for z, l in ((8.5, 1.15), (9.8, .8)):
        vergue(-.65, 0, z, l, .05, .3, 'blanc')
        for y in (-l, -l * .5, l * .5, l):
            barre((-.65, y, z + .05), (-.65, y, z + .25), .07, 'noire', 8)
    barre((-.65, 0, 10.2), (-.65, 0, 12.0), .05, 'blanc', 6, pas=(1, 2)); barre((-.65, 0, 11.2), (-.65, 0, 11.4), .09, 'noire', 8)
    bloc(-.35, .5, -.35, .35, 8.0, 8.08, 'blanc', pas=(0, 0), densite=.6)
    for z in np.arange(7.3, 10, .33):
        barre((-.98 + (z - 7) * .045, -.15, z), (-.98 + (z - 7) * .045, .15, z), .016, 'blanc')
    radar(.8, .7, t, 1.9, 24, .4)
    if entier:
        radar(.1, 0, 8.08, 1.3, -40, .15); dome(1.2, -.95, 7.55, .28, t); dome(-1.35, -.7, 7.5, .22, t)
        for x, y, h, p in ((-1.5, 1.6, 5.2, .3), (-1.5, -1.6, 4.4, .25), (.3, -1.7, 3.0, .1), (-.65, .75, 3.2, .1)):
            fouet(x, y, t if abs(y) > 1 else 9.8, h, p, .022)
        pavillon((-1.0, 0, 8.6), (-1.0, 0, 9.7), .7)
        radeau(-1.0, 1.25, 7.38, .3, 1.0); radeau(-2.4, -1.6, 4.85, .3, 1.0)
    else:
        fouet(-1.5, 1.6, t, 2.1, 1.2, .022)
    for x, y in ((2.3, -1.2), (2.3, 1.2), (-1.45, -.4), (-1.45, .4)):                    # projecteurs de pont
        s = 1 if x > 0 else -1
        barre((x, y, t), (x, y, t + .22), .03, 'blanc', 4); barre((x - .08 * s, y, t + .3), (x + .1 * s, y, t + .26), .12, 'clair', 10)
    barre((1.7, -.2, t + .12), (2.25, -.2, t + .12), .05, 'clair', 8, r2=.12)            # corne de brume
    # Toit de l'abri : échappement, garde-corps, bouées, manche à air.
    barre((-2.5, 1.7, ABRI), (-2.5, 1.7, 6.3), .2, 'suie', 12, pas=(1, 3)); barre((-2.5, 1.7, 6.25), (-2.75, 1.7, 6.6), .14, 'suie', 10)
    for s in (-1, 1):
        garde([(-3.2, s * 2.95, ABRI), (0, s * 3.05, ABRI + .05), (3.5, s * 2.85, ABRI + .1)], .9, 1.3, .025)
        bouee((-.4, s * 2.0, 5.05), 1, .33); champignon(3.1, s * 1.6, ABRI + .08, .17, .45)
        bittes(3.0, s * 2.45, ABRI + .08, .34, .06, .3)
    garde([(-3.25, -2.9, ABRI), (-3.25, -.6, ABRI)], .9, 1.3, .025); garde([(-3.25, .6, ABRI), (-3.25, 2.9, ABRI)], .9, 1.3, .025)
    escalier((-4.15, 0, PONT + .1), (-3.35, 0, ABRI), .6)


def fonds():
    """Quille, hélice sous tuyère, safran : visibles à l'échouage."""
    bloc(-8.4, 5.4, -.16, .16, -2.8, -2.3, 'carene', densite=.3)
    t = np.linspace(0, 2 * math.pi, 17)
    for r, sens in ((.98, 1), (.88, -1)):
        P = np.array([[(x, r * math.cos(a), -1.45 + r * math.sin(a)) for a in t] for x in (-9.5, -8.85)])
        nappe(P, [[(a * .5, x) for a in t] for x in (0, .65)], 'tuyere' if sens > 0 else 'tuyere-dedans', 'fer', np.repeat([[-9.2, 0, -1.45]], 2, 0), (1, 2))
        if sens < 0:
            inverser(1)
    barre((-9.35, 0, -1.45), (-8.0, 0, -1.45), .13, 'bronze', 10, pas=(1, 3))
    for k in range(4):
        a = k * math.pi / 2 + .4
        u, v = np.array([0, math.cos(a), math.sin(a)]), np.array([0, -math.sin(a), math.cos(a)])
        o = np.array([-9.15, 0, -1.45])
        for f in (1, -1):
            nappe([[o + u * .1 - v * .08 + (.06, 0, 0), o + u * .1 + v * .08 - (.06, 0, 0)], [o + u * .82 - v * .26 + (.1, 0, 0), o + u * .82 + v * .26 - (.1, 0, 0)]],
                  [[(0, 0), (.16, 0)], [(0, .75), (.5, .75)]], 'pale', 'bronze', (f, 0, 0), (1, 1))
    volume([contour(-10.15, -9.6, .07, -2.55), contour(-10.1, -9.6, .09, -.4)], 'fer', 'fer', dessous='fer', densite=.5)


# ---------------------------------------------------------------------------
# Peinture.


def livets(x):
    return lire(LIVET_Z, x)


def decor(t, x, y, z, cote):
    l = livets(x)
    t.pose(np.where(x < -6.4, 9.0, l - .02 - z), BLANC)
    # Bande rouge sous le livet, bleu au-dessous, arrière rouillé par les panneaux.
    r = np.where(x > -3, 1.15, 1.15 - .28 * np.clip(-3 - x, 0, 2.4))
    t.pose(np.maximum(z - l + .02, l - r - z), ROUGE_BRETON)
    t.trait(z - l + r, BLANC, l=.05, force=.8)
    inscrire(t, cote, 'BR 731204', .5, x, z - l, 6.3, -.88, BLANC, flou=.006, points=110)
    inscrire(t, cote, 'KORRIGAN', .3, x, z, -1.2, 3.55, BLEU_MER, flou=.006, points=80)
    inscrire(t, cote, 'BREST', .17, x, z, -1.2, 3.28, BLEU_MER, flou=.006, points=80)
    for a in (1.5, 2.3, 3.1):                      # hublots de l'abri
        c = np.hypot(x - a, z - 3.9)
        t.pose(c - .2, CLAIR); t.pose(c - .15, VITRE)
    for a in (-8.6, -7.4, -5.9):                    # sabords de décharge
        ouverture(t, boite(x, z, a, a + .6, 1.4, 1.72, .06), 'trou', x, z, .6)
    for a, b in ((1.2, .95), (-3.4, .8), (4.2, 1.15)):
        t.pose(np.hypot(x - a, z - b) - .07, SOMBRE); t.eclat(-.2 * np.exp(-((x - a) / .09) ** 2) * np.clip((b - z) * 5, 0, 1))
    n = np.clip(.4 + bruit(np.stack([x * .9, z * 2.2, 0 * x], 1), 1801) + .3 * bruit(np.stack([x * 5, z * .8, 0 * x], 1), 1802), 0, 1)
    rouiller(t, .95 * n * np.clip((-7.2 - x) / 1.6, 0, 1) * np.clip((l - z) * 4 + .3, 0, 1))
    rouiller(t, .6 * np.exp(-((x - 8.75 - (z - 3.2) * .35) / .2) ** 2) * np.clip((3.5 - z) * 1.5, 0, 1) * n)
    for k in range(5):                              # échelle de tirant d'eau
        t.pose(boite(x, z, 7.5, 7.62, .15 + .22 * k, .25 + .22 * k), BLANC, .8)


def peindre_tableau(q, flou):
    x, y, z = q.T
    t = Toile(len(q), BLEU_MER, flou)
    vieillir(t, q, 1811, 1.3); coulures(t, y, z, 1812, 1.5, rouille=1.6)
    t.pose(1.75 - z, ROUGE_BRETON)
    n = np.clip(.45 + bruit(q * (1, 1.2, 1.8), 1813) + .35 * bruit(q * (1, 5, 1.2), 1814), 0, 1)
    rouiller(t, .95 * n)
    inscrire_droit(t, 'KORRIGAN', .34, -y, z, 1.0, BLANC); inscrire_droit(t, 'BREST', .2, -y, z, .68, BLANC)
    t.pose(z - .2, NOIR_MER); t.pose(z, CARENE)
    return t.c


def peindre_mur(portes, vitres_, graine):
    """Murs droits de l'abri : q = (y, z, x)."""
    def f(q, flou):
        y, z, _ = q.T
        t = Toile(len(q), BLANC * .98, flou)
        vieillir(t, np.stack([y, 0 * y, z], 1), graine, 1.2); coulures(t, y, z, graine + 1, 1.3, rouille=1.8)
        for a, b, c, d in portes:
            e = boite(y, z, a, b, c, d, .12)
            t.pose(e, BLANC * .86); t.trait(e, JOINT * .6, l=.05, force=.9); t.pose(np.hypot(y - (a + b) / 2, z - d + .45) - .14, VITRE)
        for a, b, c, d in vitres_:
            e = boite(y, z, a, b, c, d, .1)
            t.pose(e - .06, CLAIR); t.pose(e, VITRE)
        rouiller(t, .8 * np.clip(bruit(np.stack([y, z * .6, 0 * y], 1) * 2.4, graine + 2) - .25, 0, 1) * np.clip(1.4 - (z - z.min()), 0, 1))
        return t.c
    return f


def peindre_filet(couleur, graine):
    def f(q, flou):
        x, y, z = q.T
        a = np.arctan2(z - 3.05, x + 6.6)
        t = Toile(len(q), np.asarray(couleur, float), flou)
        t.eclat(.16 * bruit(np.stack([a * 3, y * 7, 0 * a], 1), graine) + .1 * np.sin(y * 34 + 3 * np.sin(a * 2)))
        b = bruit(np.stack([a * 1.3, y * 2.2, 0 * a], 1), graine + 1)
        t.c += (np.array((196, 112, 48), np.float32) / 255 - t.c) * np.clip(b * 1.6 - .55, 0, .85)[:, None].astype(np.float32)
        m = np.minimum(np.abs((a * 9 + y * 6) % 1 - .5), np.abs((a * 9 - y * 6) % 1 - .5))
        t.trait(m * .1 - .012, NOIR, l=.012, force=.45)
        return t.c
    return f


def peindre_joue(q, flou):
    x, y, z = q.T
    r = np.hypot(x + 6.6, z - 3.05)
    t = Toile(len(q), CREME, flou)
    t.eclat(.08 * bruit(q * 2, 1831))
    a = np.arctan2(z - 3.05, x + 6.6)
    t.pose(np.where((r > .3) & (r < .84), .09 - np.abs((a / (math.pi / 3)) % 1 - .5) * r, 9.0) * -1 + .02, CREME * .8, .4)
    t.trait(r - .93, JOINT, l=.05, force=.6)
    rouiller(t, np.clip(.15 + bruit(q * (3, 1, 3), 1832) + (.6 - r) * .4, 0, .9))
    return t.c


def peindre_fer(couleur, graine, k=.4):
    def f(q, flou):
        t = Toile(len(q), np.asarray(couleur, float), flou)
        t.eclat(.08 * bruit(q * 2.0, graine) + .05 * bruit(q * 9.0, graine + 1))
        rouiller(t, np.clip(k + .7 * bruit(q * 1.4, graine + 2), 0, .95))
        return t.c
    return f


def peindre_pont_bois(q, flou):
    """Pont de travail : ciment peint en vert, usé jusqu'à la tôle, traînées de rouille."""
    x, y, _ = q.T
    t = Toile(len(q), np.array((74, 98, 86)) / 255, flou)
    n = bruit(q * .5, 1841) + .5 * bruit(q * 1.7, 1842)
    t.c += (np.array((126, 122, 112), np.float32) / 255 - t.c) * np.clip(n * .8 + .1, 0, .75)[:, None].astype(np.float32)
    t.eclat(.05 * bruit(q * 7.0, 1843))
    rouiller(t, np.clip(bruit(q * (.7, 1.6, 1), 1844) * 1.3 - .15, 0, .85))
    return t.c


def peintres(use=0.0):
    g = 1851
    v = lambda c, k, e=.2: peindre_fer(c, g + k, e + use)
    return {
        **pieces_communes(g), 'mature': gris(BLANC, g + 1), 'carene': peindre_dessous(np.array((120, 52, 42)) / 255, g + 2),
        **{n: peindre_flanc(c, g + 3, BLEU_MER, decor, 1.5, 3.6, noir=.16, rouge=0.0, rouille=1.7, force=1.3) for n, c in (('babord', 1), ('tribord', -1))},
        'tableau': peindre_tableau, 'pont': peindre_pont_bois, 'toit': peindre_pont_bois, 'pavois': v(BLANC * .95, 4, -.05), 'blanc': v(BLANC, 5, -.25), 'fer': v(FER, 6, .35),
        'mur-arriere': peindre_mur([(-1.6, -.85, PONT + .1, PONT + 1.95), (.95, 1.7, PONT + .1, PONT + 1.95)], [(-2.6, -2.0, 2.9, 3.5), (2.0, 2.6, 2.9, 3.5)], g + 7),
        'mur-avant': peindre_mur([(-.4, .35, 3.0, 4.35)], [(-2.0, -1.3, 3.7, 4.15), (1.3, 2.0, 3.7, 4.15)], g + 10),
        'passerelle': murs(g + 13, base=BLANC, vitres=[((0, 1, 2, 3, 4), 5.55, 6.35, .78)], portes=[(5, [(2.6, ABRI - .1)])], details=[('vitre', 5, .5, 1.9, 5.55, 6.3)], rouille=1.2),
        'casquette': gris(ROUGE_BRETON, g + 15), 'mat': murs(g + 16, base=BLANC, toles_=1.6, rouille=1.3), 'joue-enrouleur': peindre_joue,
        'filet-0': peindre_filet((.16, .36, .33), g + 17), 'filet-1': peindre_filet((.22, .42, .26), g + 19), 'cable': v(np.array((96, 92, 86)) / 255, 21),
        'suie': gris(NOIR * 1.2, g + 22, 2.0), 'bronze': gris(np.array((150, 118, 62)) / 255, g + 23, 2.0),
        'caisse-bleue': gris(np.array((52, 92, 148)) / 255, g + 24, 2.0), 'caisse-jaune': gris(np.array((206, 170, 60)) / 255, g + 25, 2.0), 'fond-caisse': gris(np.array((44, 56, 74)) / 255, g + 26, 2.0),
    }


def construire(entier):
    c = Coque(ETRAVE, ARRIERE, LIGNES, X, [(1, 1.2), (1, 1.15), (0, 1), (1, 1)])
    c.flancs([(0, 1), (1, 2)], (2, 1)); c.carene(2, .3 if entier else .6); c.tableau(0)
    pont_de_travail(c, entier); abri(c); avant(c, entier); mature(entier); fonds()
    if entier:                                      # bouées de chalut pendues au bordé
        for s in (-1, 1):
            for x in (-7.4, -2.6, 1.9, 5.4):
                y, z = (float(v) for v in c.livet(x))
                boule((x, s * (c.demi(x, z - 1.1) + .27), z - 1.15), .25, 'rose', 12, (1, 2), -1.0); barre((x, s * (y + .05), z + .05), (x, s * (c.demi(x, z - 1) + .24), z - .92), .015, 'noire')


def bateau_de_peche():
    construire(True)
    return {**peintres(), 'rose': gris(np.array((226, 92, 84)) / 255, 1890)}


def epave_bateau_de_peche():
    """Le chalutier échoué, couché sur son bouchain et enfoncé dans la vase : ni filets, ni antennes."""
    construire(False)
    echouer(25.0, 2.0, 2.35)
    return naufrage(peintres(.25), 1895)

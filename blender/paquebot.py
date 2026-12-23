# Paquebot de croisière (E-01) : construction et peinture (voir flotte.py). Gabarit d'un navire de 290 m sorti des
# chantiers de Saint-Nazaire ; nom inventé, ni marque ni logo.
#
# Cotes publiques arrondies : 290 m de long, 33 m de large, 7,7 m de tirant d'eau ; le reste (ponts, embarcations, terrasses,
# cheminée) est relevé sur des photographies (approché, à vérifier).
import math
import numpy as np

from coques import *

B = 16.5                                                    # demi-largeur
POUPE, PIED, LIGNE = -144.6, 137.0, 11.6                    # poupe, étrave à la hauteur LIGNE (pont des embarcations)
PONTS = (14.75, 17.6, 20.45, 23.3, 26.15)                   # planchers des ponts à balcons
LIDO, SOLEIL, PONT12, PONT13 = 29.0, 32.4, 35.5, 38.4
CREUX = 1.7                                                 # profondeur d'un balcon
CANOTS = (-62.0, 84.0)
MARINE = np.array((34, 48, 92)) / 255
BLANC_NAVIRE = np.array((221, 222, 219)) / 255

ETRAVE = [(-7.7, 126), (-3, 128), (0, 129.5), (LIGNE, PIED)]
ARRIERE = [(-7.7, -118), (-2.5, -138), (0, -143), (3, -144.4), (LIGNE, POUPE)]
LIGNE_Y = [(POUPE, 13.4), (-143, 15.0), (-140, 16.1), (-135, B), (60, B), (80, 16.1), (95, 14.4), (108, 11.4), (118, 8.0), (127, 4.2), (133.5, 1.3), (PIED, .02)]
FLOT_Y = [(-143, 12.8), (-138, 15.0), (-125, B), (45, B), (65, 15.4), (82, 12.4), (97, 8.6), (110, 5.0), (121, 1.9), (129.5, .02)]
HAUT_Y = [(84, B), (106, B), (112, 16.1), (118, 13.9), (126, 9.0), (133, 3.8), (PIED, .02)]     # au premier pont à balcons
CRETE = [(POUPE, PONTS[0]), (-66, PONTS[0]), (-65.9, PONTS[1]), (101, PONTS[1]), (103.5, 20.45), (112, 20.2), (124, 18.9), (PIED, 17.0)]
X = [POUPE, -143, -140, -135, -125, -100, -80, -66, -62, -30, 0, 30, 58, 70, 80, 84, 92, 100, 107, 113, 118.5, 123.5, 128, 131.5, 134.3, 136, PIED]

crete = lambda x: float(np.interp(x, *zip(*CRETE)))


def elance(x, z):
    return np.clip((x - 90) / (PIED - 90), 0, 1) ** 1.5 * np.maximum(z - LIGNE, 0) * 1.35


def bord(x, z):
    """Demi-largeur de la muraille : elle s'évase vers l'étrave."""
    a = lire(LIGNE_Y, x)
    return np.minimum(a + (np.where(np.asarray(x) > 84, lire(HAUT_Y, x), a) - a) * np.clip((z - LIGNE) / 6, 0, 1.25), B)


def coque():
    c = Coque(ETRAVE, ARRIERE, [(LIGNE_Y, LIGNE), (FLOT_Y, 0.0),
                                ([(-140, 10), (-120, 16.2), (40, 16.2), (62, 14.6), (85, 9.6), (108, 3.6), (128, .02)], -3.4),
                                ([(-118, 9), (-60, 14.5), (30, 14.5), (60, 11), (90, 5), (126, .02)], [(-118, -5.4), (-90, -7.7), (126, -7.7)])], X, [(2, 1.3), (0, 1), (1, 1)])
    c.flancs([(0, 1)], (2, 1)); c.carene(1, .06); c.tableau(0, 2)
    muraille_percee(CRETE, X, bord, [LIGNE, 17.3], [(*CANOTS, LIGNE, 17.3, B - 5.2, (1, -1))], (1, 1), 6.0, elance)
    y = [float(bord(POUPE, z)) for z in (LIGNE, PONTS[0])]
    P = np.array([[(POUPE, s * a, z) for a, z in zip(y, (LIGNE, PONTS[0]))] for s in (-1, 1)])
    nappe(P, P[..., 1:], 'tableau-haut', 'tableau', (-1, 0, 0))
    peau([anneau(x, 0, r, r, z - r * 1.2, z + r * 1.2, 2.0, 12) for x, r, z in ((134.5, 0, -3.6), (133.6, 1.2, -3.6), (131, 2.0, -3.9), (126, 2.3, -4.5), (116, 2.0, -5))], 'bulbe', 'carene', (1, 2), densite=.1)
    for s in (-5.5, 5.5):
        bloc(-139.5, -135.5, s - .3, s + .3, -6.9, -1, 'carene', dessous='carene', densite=.1, pas=(0, 0)); barre((-134, s, -4.8), (-108, s, -5.2), .5, 'carene', 8)
    pont_entre(POUPE, -66, PONTS[0] - .02, 'terrasse', bord, .0, None, 9.0, densite=.2)
    # Plage avant, derrière son pavois.
    pont_entre(103.6, PIED - 1.2, lambda x: crete(x) - 1.15, 'plage', bord, .2, elance, 3.5, densite=.5)
    xs = np.array([103.6, 107, 112, 118, 124, 129, 133, PIED - .6])
    n = len(NAPPES)
    p = [(np.array([x + float(elance(x, crete(x))), float(bord(x, crete(x))), crete(x)]), np.array([x + float(elance(x, crete(x) - 1.2)), float(bord(x, crete(x) - 1.2)), crete(x) - 1.2])) for x in xs]
    d = np.array([0, .28, 0])
    nappe([[a, np.maximum(a - d, a * (1, 0, 1)), np.maximum(b - d, b * (1, 0, 1))] for a, b in p], [[(x, 0), (x, .3), (x, 1.5)] for x in xs], 'pavois-avant', 'blanc', np.array([(a[0] - 1, a[1] + 1.5, a[2] - 1.5) for a, _ in p]), (1, 1), densite=.5)
    symetriser(n)
    for x, y, l, w, h in ((125, 3.6, 3.4, 2.2, 1.4), (119, 5.2, 2.6, 2, 1.1), (131.5, 0, 2.2, 2.2, 1.1), (112.5, 0, 3, 6, 1.6)):
        for s in (-1, 1) if y else (1,):
            z = crete(x) - 1.15
            bloc(x - l / 2, x + l / 2, s * y - w / 2, s * y + w / 2, z - .2, z + h, 'coffre', densite=.4)
            if y:
                barre((x + 2.4, s * (y - 1.4), z + .9), (x + 2.4, s * (y + 1.4), z + .9), .75, 'noire', 12, pas=(1, 3)); bittes(x + 4.6, s * y * .8, z, 1.4, .3, .9)
    a = np.array([PIED + 3.6, 0, 16]); barre(a, a + (0, 0, 6.5), .14, 'blanc', 8, pas=(1, 3), r2=.07); boule(a + (0, 0, 6.5), .22, 'clair', 8, (0, 0))
    for s in (-1, 1):                               # ancres
        o = np.array([129.5, s * (float(bord(126.5, 11.6)) + .15), 9.8]); barre(o + (.6, -s * .4, 0), o + (-2.2, s * 1.0, 1.6), .3, 'noire', 6)
        poutre(o + (.8, -s * .5, -1.0), o + (.8, -s * .5, 1.0), .5, 1.6, 'noire', haut=(1, 0, 0), densite=.2, pas=(0, 0))


def embarcations():
    """Canots sous leurs bossoirs, dans la coursive ouverte des deux bords."""
    n = len(NAPPES)
    pas = (CANOTS[1] - CANOTS[0]) / 13
    for i in range(13):
        x = CANOTS[0] + pas * (i + .5)
        if i not in (5, 12):
            canot((x, B - 1.75, 15.0), 9.6, 3.5, 3.1, pas=(2, 4))
        else:                                       # semi-rigide et radeaux
            for k in range(6):
                radeau(x - 3.2 + 1.25 * k, B - 1.6, LIGNE + .55, .45, 1.15, 1); radeau(x - 3.2 + 1.25 * k, B - 1.6, LIGNE + 1.5, .45, 1.15, 1)
        for s in (-1, 1):                           # bossoirs
            a = x + s * 3.5
            poutre((a, B - 5.0, 16.9), (a, B - .3, 16.8), .3, .4, 'blanc', densite=.4, pas=(0, 0)); barre((a, B - 1.75, 16.7), (a, B - 1.75, 16.0), .05, 'noire')
    for i in range(1, 13):                          # montants inclinés entre les canots
        x = CANOTS[0] + pas * i
        volume([contour_en(x - .55, x + .55, B - 5.2, B - .1, LIGNE), contour_en(x - .4, x + .4, B - 2.2, B - .1, 14.6), contour_en(x - .55, x + .55, B - 4.0, B - .1, 17.3)], 'blanc', densite=.5)
    garde([(CANOTS[0], B - .12, LIGNE), (CANOTS[1], B - .12, LIGNE)], 1.1, 4.0, .05)
    symetriser(n)


def anse(xf, xa, r=0.0):
    """Demi-contour d'un pont, du bord avant (xf, B) au milieu de la poupe (xa, 0), rentré de `r`."""
    P = [(xf, B - r), (xa + 9, B - r), (xa + 4.6 + r * .3, B - .9 - r * .95), (xa + 1.7 + r * .7, B - 3.4 - r * .75), (xa + .3 + r * .95, B - 7 - r * .3), (xa + r, B - 11), (xa + r, 0)]
    return np.array(P)


def le_long(P, s):
    """Point du contour P à l'abscisse curviligne relative de la polyligne de référence."""
    return np.stack([np.interp(s, np.arange(len(P)), P[:, k]) for k in (0, 1)], -1)


def balcons():
    """Ponts à balcons : bandeau (rive de dalle et garde-corps vitré), plancher, cloisons des cabines, séparations."""
    xf = (-66.0, 104.0, 104.0, 102.0, 96.0)
    xa = (POUPE, -143.4, -141.8, -140.0, -138.0)
    n = len(NAPPES)
    for k, z in enumerate(PONTS):
        E, I = anse(xf[k], xa[k]), anse(xf[k], xa[k], CREUX)
        s = cumul(np.linalg.norm(np.diff(E, axis=0), axis=1))
        m = np.stack([np.minimum(E[:, 0], 90) * .0 + np.clip(E[:, 0], xa[k] + 14, None), 0 * s, 0 * s + z], 1)
        f = lambda P, zz: np.concatenate([P, np.full((len(P), 1), zz)], 1)
        q = lambda a, b: np.stack([np.stack([s, 0 * s + a, 0 * s + k], 1), np.stack([s, 0 * s + b, 0 * s + k], 1)], 1)
        nappe(np.stack([f(E, z - .3), f(E, z + 1.05)], 1), q(-.3, 1.05)[..., :2], f'bandeau-{k}', 'bandeau', m, q=q(-.3, 1.05), densite=1.1)
        h = PONTS[k + 1] - .3 if k < 4 else LIDO - .1
        nappe(np.stack([f(I, z), f(I, h)], 1), q(0, h - z)[..., :2], f'cabines-{k}', 'cabines', m, q=q(0, h - z), densite=.9)
        for zz, v, d in ((z, 1, .35), (h, -1, .2)):
            nappe(np.stack([f(E, zz), f(I, zz)], 1), [[(a, 0), (a, CREUX)] for a in s], f'dalle-{k}{v}', 'balcon' if v > 0 else 'blanc', (0, 0, v), densite=d)
        if k == 0:                                  # joue avant du pont inférieur
            quad((xf[0], B, z), (xf[0], B - CREUX, z), (xf[0], B - CREUX, h), (xf[0], B, h), (-1, 0, 0), 'blanc', densite=.5)
        # Séparations entre les cabines, d'un balcon à l'autre.
        for t in np.arange(1.45, s[-1], 2.9):
            i = np.interp(t, s, np.arange(len(s)))
            a, b = le_long(E, i), le_long(I, i)
            a = a + (b - a) * .03
            u = np.array([-(b - a)[1], (b - a)[0], 0]) / np.linalg.norm(b - a)
            for v in (1, -1):
                quad((*a, z), (*b, z), (*b, h), (*a, h), u * v, 'cloison-balcon', (0, 0), densite=.3, plan=f'separation-{np.linalg.norm(b - a):.1f}-{h - z:.1f}')
    for x, z0, w in ((-104, PONTS[0], 1.6), (-65, PONTS[1], 1.0), (-22, PONTS[1], .5), (30, PONTS[1], .5), (86, PONTS[1], 1.4)):     # montants blancs toute hauteur
        bloc(x - w, x + w, B - CREUX, B + .05, z0 - .3, LIDO, 'blanc', densite=.5)
    symetriser(n)


def proue_ronde(x0, xf, y, e=16.0, n=11):
    """Contour d'un étage : arrière droit en x0, avant arrondi jusqu'à xf. Pans : 0 tribord, 1 à n l'avant, n + 1 bâbord,
    n + 2 l'arrière."""
    a = np.radians(np.linspace(-90, 90, n + 1))
    f = lambda v: np.sign(v) * np.abs(v) ** .8
    return [(x0, -y)] + [(xf - e + e * abs(math.cos(b)) ** .8, y * float(f(math.sin(b)))) for b in a] + [(x0, y)]


def chateau():
    # Étages avant, en gradins : cloison vitrée, dalle débordante et son garde-corps.
    r = proue_ronde
    for k, (z0, z1, xf) in enumerate(((PONTS[1], PONTS[2], 122.0), (PONTS[2], PONTS[3], 119.6), (PONTS[3], PONTS[4], 117.2))):
        x0 = (103.9, 103.9, 101.9)[k]
        loft([(z0 - .3, r(x0, xf, B)), (z1 - .3, r(x0, xf, B))], 'gradin', densite=.8)
        loft([(z1 - .35, r(x0, xf + .7, B)), (z1, r(x0, xf + .7, B))], 'blanc', 'terrasse', densite=.5, faces=.35)
        garde([(*p, z1) for p in r(x0, xf + .5, B - .2)[1:-1]], 1.1, 3.4, .04)
    # Passerelle de navigation et ses ailerons.
    p = lambda e, w=0.: r(95.9, 115.6 + e, B + w, 13.0)
    loft([(PONTS[4] - .1, p(-.6)), (27.0, p(0)), (28.5, p(.7, .1)), (28.75, p(1.2, .25)), (LIDO + .2, p(1.2, .25))], 'passerelle', 'terrasse', dessous='blanc', faces=.3)
    n = len(NAPPES)
    q = lambda e: [(97.4 - e, B - .5), (102.4 + e, B - .5), (102.4 + e, B + 1.7 + e), (101.0 + e, B + 3.1 + e), (97.4 - e, B + 3.1 + e)]
    loft([(24.9, [(98.2, B - .5), (101.4, B - .5), (101.4, B + .4), (100.6, B + 1.2), (98.2, B + 1.2)]), (26.1, q(0)), (27.0, q(0)), (28.5, q(.25)), (28.75, q(.5)), (29.1, q(.5))], 'aileron', 'terrasse', dessous='blanc')
    symetriser(n)
    # Lido : long bandeau vitré, ses bouts arrondis ; dalle du pont soleil.
    def tour(xa, xf, y, e=14.0):
        h = [(xa + 7, y), (xa + 2.6, y - 1.8), (xa + .6, y - 5), (xa, y - 9)]
        return [(a, -b) for a, b in h[::-1]] + r(xa + 8, xf, y, e)[1:-1] + h
    loft([(LIDO - .3, tour(-137.4, 112.5, B)), (LIDO + .15, tour(-137.4, 112.5, B))], 'blanc', 'terrasse', densite=.6, faces=.25)
    loft([(LIDO, tour(-133.5, 110.5, B - .5)), (SOLEIL - .3, tour(-133.0, 110.0, B - .5))], 'lido')
    loft([(SOLEIL - .35, tour(-135.6, 111.4, B)), (SOLEIL + .1, tour(-135.6, 111.4, B))], 'blanc', 'pont-soleil', densite=.6, faces=.62, plan='dalle-soleil')
    h = [(44, B - .3), (-128.2, B - .3), (-132.6, B - 2.1), (-134.6, B - 5.3), (-135.2, B - 9.3)]
    for L in ([h[4], (h[4][0], -h[4][1])], h[::-1], [(x, -y) for x, y in h[::-1]]):       # la poupe d'abord : sa peinture sert à tous
        vitrage([(x, y, SOLEIL + .1) for x, y in L], 1.35, 4.0, 'vitrage-soleil')
    # Deux étages avant sur le pont soleil, reliés aux bords par de grandes ailes vitrées.
    loft([(SOLEIL + .1, r(46, 107.5, B - 1.2)), (PONT12 - .3, r(46.5, 107, B - 1.2))], 'salon', densite=.8)
    loft([(PONT12 - .35, r(45.2, 108.2, B - .4)), (PONT12, r(45.2, 108.2, B - .4))], 'blanc', 'terrasse', densite=.5, faces=.4)
    loft([(PONT12, r(64, 102.5, B - 2.4)), (PONT13 - .3, r(64.5, 102, B - 2.4))], 'salon', densite=.8)
    loft([(PONT13 - .35, r(63.2, 103.2, B - 1.4)), (PONT13, r(63.2, 103.2, B - 1.4))], 'blanc', 'terrasse', densite=.5, faces=.4)
    garde([(*t, PONT13) for t in r(63.4, 103, B - 1.6)], 1.15, 3.4, .045); garde([(*t, PONT12) for t in r(45.4, 108, B - .6)], 1.15, 3.4, .045)
    n = len(NAPPES)
    A = [(14, SOLEIL + .3), (34, 34.6), (50, 37.2), (66, 39.3), (80, 39.6)]
    for (a, za), (b, zb) in zip(A, A[1:]):
        poutre((a, B - .35, za), (b, B - .35, zb), .5, .75, 'blanc', densite=.5)
    P = np.array([[(x, B - .4, SOLEIL + .1), (x, B - .4, z - .2)] for x, z in A[:4]])
    for v in (1, -1):
        nappe(P - (0, .05 * (1 - v), 0), P[..., [0, 2]], 'aile-vitree', 'aile-vitree', (0, v, 0))
    symetriser(n)


def pont_soleil():
    # Bassins bordés de bois, bains à remous, transats, bar.
    for x0, x1, y in ((-24, -8, 5.2), (14, 30, 5.6)):
        c = lambda e: [(x0 + 2 - e, -y - e), (x1 - 2 + e, -y - e), (x1 + e, -y + 2 - e * .4), (x1 + e, y - 2 + e * .4), (x1 - 2 + e, y + e), (x0 + 2 - e, y + e), (x0 - e, y - 2 + e * .4), (x0 - e, -y + 2 - e * .4)]
        loft([(SOLEIL, c(1.6)), (SOLEIL + .75, c(1.3))], 'bois', 'bois', densite=.6)
        loft([(SOLEIL + .76, c(0)), (SOLEIL + .79, c(0))], 'eau', 'eau', densite=.6)
        for s in (-1, 1):
            barre((x0 - 3.6, s * 3.0, SOLEIL), (x0 - 3.6, s * 3.0, SOLEIL + .85), 1.7, 'bois', 16, pas=(1, 2)); barre((x0 - 3.6, s * 3.0, SOLEIL + .8), (x0 - 3.6, s * 3.0, SOLEIL + .89), 1.3, 'eau', 16, pas=(1, 2))
    n = len(NAPPES)
    for x in np.arange(-34, 40, 1.9):
        for y in (9.6, 12.2) if int(x * 7) % 5 else (12.2,):
            poutre((x, y, SOLEIL + .42), (x, y + 1.25, SOLEIL + .42), .62, .07, 'transat', densite=.4, pas=(0, 0), plan='transat'); poutre((x, y + 1.2, SOLEIL + .42), (x, y + 1.75, SOLEIL + .85), .62, .07, 'transat', densite=.4, pas=(0, 0), plan='transat-dos')
    for x in (-31, -14, 3, 20, 36):                  # parasols
        barre((x, 7.8, SOLEIL), (x, 7.8, SOLEIL + 2.5), .06, 'blanc', 5); barre((x, 7.8, SOLEIL + 2.35), (x, 7.8, SOLEIL + 2.95), 1.7, 'parasol', 10, r2=.05)
    for x in np.arange(-130, 44, 12.0):              # lampadaires
        barre((x, B - .8, SOLEIL), (x, B - .8, SOLEIL + 4.2), .07, 'blanc', 5); boule((x, B - .8, SOLEIL + 4.3), .28, 'clair', 8, (0, 0))
    symetriser(n)
    barre((3, 0, SOLEIL), (3, 0, SOLEIL + 2.6), 2.2, 'salon-rond', 16, pas=(1, 2)); barre((3, 0, SOLEIL + 2.6), (3, 0, SOLEIL + 3.0), 3.6, 'blanc', 20, pas=(1, 2), r2=3.0)
    for y in (-7.5, 7.5):                            # écran géant tourné vers les bassins
        poutre((47, y, PONT12), (47, y, 42.6), .5, .6, 'blanc', haut=(1, 0, 0))
    bloc(46.2, 46.9, -6.6, 6.6, 36.4, 42.4, 'noir', densite=.3)
    # Rouf arrière et terrain de sport.
    c = lambda x0, x1, y: [(x0 + 4, -y), (x1, -y), (x1, y), (x0 + 4, y), (x0, y - 5), (x0, -y + 5)]
    loft([(SOLEIL, c(-129, -90, B - 2.6)), (35.6, c(-128.4, -90, B - 2.6))], 'salon', densite=.8)
    loft([(35.5, c(-130.4, -89, B - 1.4)), (35.9, c(-130.4, -89, B - 1.4))], 'blanc', 'sport', densite=.5, faces=.62)
    garde([(*t, 35.9) for t in c(-130.2, -89.2, B - 1.6)], 1.2, 3.4, .045, ferme=True)
    n = len(NAPPES)
    for x, y0 in ((-125, 11.6), (-101, 11.6)):       # cornes de ventilation, courbées vers l'arrière
        L = [(x + 3.4, y0, 35.9), (x + 1.8, y0, 38.0), (x - .6, y0, 40.0), (x - 2.0, y0, 40.6)]
        for (a, b, w) in zip(L, L[1:], (2.6, 2.2, 1.7)):
            poutre(a, b, 1.5, w, 'blanc', haut=(1, 0, .6), densite=.5)
    for x in np.linspace(-119, -103, 5):             # filet du terrain
        barre((x, 7, 35.9), (x, 7, 39.4), .07, 'noire', 4)
    for z in (37.6, 39.4):
        barre((-119, 7, z), (-103, 7, z), .05, 'noire', 4)
    escalier((-88, 9, SOLEIL + .1), (-85, 9, 35.9), 1.2)
    symetriser(n)


def cheminee():
    """Carénage bleu en forme de vague, conduits inclinés au sommet."""
    loft([(SOLEIL, rectangle(-89, -42, -9.5, 9.5)), (36.0, rectangle(-88.5, -43, -9.5, 9.5))], 'salon', densite=.8)
    loft([(35.9, rectangle(-90, -41.5, -10.4, 10.4)), (36.25, rectangle(-90, -41.5, -10.4, 10.4))], 'blanc', 'terrasse', densite=.5, faces=.5)
    garde([(x, y, 36.25) for x, y in rectangle(-89.8, -41.7, -10.2, 10.2)], 1.15, 3.4, .045, ferme=True)
    xs = np.array([-89, -86, -83, -80, -77.5, -75.5, -73.5, -70, -66, -62, -58, -54, -50, -46, -43.5])
    zt = np.array([37.0, 38.0, 39.8, 42.6, 45.6, 48.2, 49.6, 49.6, 49.0, 47.6, 45.4, 42.6, 39.8, 37.4, 36.4])
    w = lambda x, z: (6.6 - (z - 36.2) * .22) * float(np.interp(x, (-89, -80, -60, -43.5), (.75, 1, 1, .6)))
    for s in (-1, 1):
        P = np.array([[(x, s * w(x, z), z) for z in np.linspace(36.2, t, 4)] for x, t in zip(xs, zt)])
        nappe(P, P[..., [0, 2]], 'cheminee', 'cheminee', (0, s, .1), (2, 3))
    P = np.array([[(x, -w(x, t), t), (x, w(x, t), t)] for x, t in zip(xs, zt)])
    nappe(P, np.stack([np.repeat(cumul(np.hypot(np.diff(xs), np.diff(zt)))[:, None], 2, 1), P[..., 1]], 2), 'dos-cheminee', 'dos-cheminee', np.stack([np.clip(xs, -74, -70), 0 * xs, 0 * xs + 37], 1), (2, 1), densite=.8)
    for i, x in enumerate((-73.4, -71.4, -69.4, -67.4)):
        for s in (-1, 1):
            barre((x + .3, s * 1.25, 48.4), (x - 1.4, s * 1.25, 53.0 - .15 * i), .62, 'conduit', 12, pas=(1, 3))
    for s in (-1, 1):                               # nervures de la crête
        for k in range(1, len(xs) - 1, 2):
            barre((xs[k], s * (w(xs[k], zt[k]) + .02), zt[k] - .1), (xs[k + 1], s * (w(xs[k + 1], zt[k + 1]) + .02), zt[k + 1] - .1), .18, 'clair', 5, pas=(1, 2))


def mature():
    # Mât blanc incliné vers l'arrière, radars, dômes de communication.
    v = lambda x0, x1, y, z: [(x0, -y, z), (x1, -y, z), (x1, y, z), (x0, y, z)]
    volume([v(76, 90, 5.4, PONT13), v(76.5, 87.5, 4.4, 40.8), v(77, 85.5, 3.2, 41.6)], 'mat', 'blanc')
    volume([v(78.2, 82.6, 1.7, 41.5), v(76.6, 79.8, 1.2, 46.0), v(75.4, 78.0, 1.0, 48.4)], 'mat', 'blanc')
    for z, x, l in ((44.0, 81.6, 3.2), (46.6, 79.6, 2.4)):
        bloc(x - 2.4, x + 1.4, -1.4, 1.4, z - .15, z + .1, 'blanc', densite=.4); radar(x + .4, 0, z + .1, l * 1.5, 20 if l > 3 else -35, .5)
    vergue(76.6, 0, 48.6, 4.2, .13, 1.2, 'blanc'); barre((76.6, 0, 48.3), (76.2, 0, 53.0), .16, 'blanc', 8, pas=(1, 3), r2=.06)
    for x, y, h in ((70, 8, 9), (70, -8, 9), (97, 6, 6), (97, -6, 6)):
        fouet(x, y, PONT13, h, .3, .07)
    for x, y, z, r, p in ((97.5, 0, 41.2, 1.7, PONT13), (91.5, 8.6, 39.9, .9, PONT13), (91.5, -8.6, 39.9, .9, PONT13), (72, 5.6, 40.2, 1.1, PONT13), (72, -5.6, 40.2, 1.1, PONT13), (-38.2, 0, 38.0, 2.3, SOLEIL), (-93, 0, 38.6, 1.6, 35.9)):
        barre((x, y, p), (x, y, z - r * .6), r * .45, 'blanc', 12, pas=(1, 3)); boule((x, y, z), r, 'dome', 16, (2, 2))
    a, b = np.array([POUPE + 3, 0, PONTS[1]]), np.array([POUPE - 1.4, 0, PONTS[1] + 5])
    barre(a, b, .09, 'blanc', 5); pavillon(a, b, 3.6)


# ---------------------------------------------------------------------------
# Peinture.


def decor(t, x, y, z, cote):
    rangs = [(-66, -13, 9.4, .5, 2.9), (8, 14, 9.4, .5, 2.9), (44, 50, 9.4, .5, 2.9), (62, 88, 9.4, .5, 2.9), (-108, 98, 6.6, .34, 2.9), (-100, 90, 3.9, .22, 5.8), (-128, -108, 12.9, .5, 2.9), (94, 118, 13.4, .5, 2.9)]
    for a, b, h, r, p in rangs:
        hublots(t, x, z, a, b, h, p, r)
    for a in np.arange(-94, -70, 5.8):
        d = boite(x, z, a, a + 4.2, 12.3, 13.6, .4); t.pose(d - .1, GRIS * .72); t.pose(d, VITRE)
    for a, b, c, d in ((-40, -35, 3.2, 6.4), (20, 26, 3.2, 6.6), (-86, -82, 3.0, 5.6)):     # portes de coque
        t.trait(boite(x, z, a, b, c, d, .1), JOINT, l=.07, force=.55)
    for i in range(8):                              # sabords d'amarrage de l'avant
        a = 119.5 + 2.7 * i
        ouverture(t, boite(x, z, a, a + 1.7, 14.2 - .06 * i, 15.2 - .06 * i, .45), 'trou', x, z)
    for i in range(4):
        ouverture(t, boite(x, z, -143 + 4.4 * i, -141.2 + 4.4 * i, 4.4, 5.3, .4), 'trou', x, z)
    inscrire(t, cote, 'BELLE ETOILE', 1.35, x, z + .1 * (x - 123), 123, 17.0, MARINE, flou=.02, points=60)
    # Étoile et ruban bleus de l'arrière.
    u = (x + 118) * (1 if cote < 0 else -1)
    t.pose(etoile(u, z - 8.0, 3.6), MARINE)
    for k in range(3):
        t.pose(np.where(x > -113.5, np.maximum(np.abs(z - 8.6 + 1.1 * k - 1.2 * np.sin((x + 113.5) / 15)) - .22 + .004 * (x + 113.5), x + 113.5 - 44 + 7 * k), 9.0), MARINE)
    t.trait(z - LIGNE + .05, JOINT, l=.05, force=.4)
    # Coursive des canots, vue de loin.
    n = np.where((z > LIGNE + .15) & (x > CANOTS[0]) & (x < CANOTS[1]) & (z < 17.2), -1.0, 9.0)
    t.pose(n, BLANC_NAVIRE * .42)
    pas = (CANOTS[1] - CANOTS[0]) / 13
    v = (x - CANOTS[0]) / pas
    r = (v - np.floor(v) - .5) * pas
    b = np.where(n < 0, 1.0, 0)
    t.pose(np.where(b > 0, .5 - (pas / 2 - np.abs(r)), 9.0), BLANC_NAVIRE)
    ici = (b > 0) & (np.floor(v) != 5) & (np.floor(v) != 12)
    t.pose(np.where(ici, boite(r, z, -4.7, 4.7, 13.4, 15.1, .8), 9.0), BLANC_NAVIRE); t.pose(np.where(ici, boite(r, z, -4.6, 4.4, 15.0, 16.5, .8), 9.0), np.array((206, 84, 34)) / 255)


def etoile(u, v, r):
    """Distance approchée à une étoile à cinq branches de rayon `r`, pointe en haut."""
    a = np.arctan2(u, v)
    k = math.pi / 5
    b = np.abs((a + k) % (2 * k) - k)
    d = np.hypot(u, v)
    p, q = r, r * .40
    s, c = d * np.sin(b), d * np.cos(b)              # secteur : de la pointe (0, p) au creux (q sin k, q cos k)
    x1, y1 = q * math.sin(k), q * math.cos(k)
    l = math.hypot(x1, y1 - p)
    return ((c - p) * x1 - s * (y1 - p)) / l


def peindre_bandeau(q, flou):
    """Rive de dalle blanche, garde-corps en verre bleuté."""
    a, z, k = q.T
    t = Toile(len(q), BLANC_NAVIRE, flou)
    t.eclat(.03 * bruit(np.stack([a * .3, z, k * 7], 1), 2101))
    coulures(t, a + 37 * k, z, 2102, .5, rouille=.8)
    i = np.floor(a / 1.45)
    h = np.sin(i * 91.7 + k * 13.1) * 43758.5453
    h = h - np.floor(h)
    v = np.where(z > .06, np.maximum(.07 - z, z - .98), 9.0)
    t.pose(v, np.array((70, 88, 104)) / 255)
    m = np.clip(.5 - v / flou, 0, 1) * (.1 + .25 * h * np.clip(z, 0, 1))
    t.c += (np.array((150, 172, 186), np.float32) / 255 - t.c) * m[:, None].astype(np.float32)
    t.pose(np.where(z > .06, np.abs((a / 1.45 - np.round(a / 1.45)) * 1.45) - .04, 9.0), CLAIR)
    return t.c


def peindre_cabines(q, flou):
    """Cloison des cabines au fond des balcons : baie vitrée, rideaux, applique."""
    a, z, k = q.T
    t = Toile(len(q), BLANC_NAVIRE, flou)
    u = (a - 1.45) / 2.9
    i = np.floor(u)
    r = (u - i) * 2.9
    h = np.sin(i * 127.1 + k * 311.7) * 43758.5453
    h = h - np.floor(h)
    d = boite(r, z, .55, 2.15, .08, 2.1, .04)
    t.pose(d - .07, CLAIR * .85); t.pose(d, VITRE)
    m = np.where(d < 0, 1.0, 0) * np.where(r < .55 + 1.1 * h, .7, .14)
    t.c += (np.array((186, 178, 160), np.float32) / 255 - t.c) * m[:, None].astype(np.float32)
    t.pose(np.abs(r - 1.35) - .035, CLAIR * .8, .8)
    return t.c


def bande_vitree(z0, z1, larg, graine, plein=.0, portes=0):
    """Étage à longue bande vitrée sombre, montants minces ; un pan blanc de loin en loin."""
    def f(q, flou):
        a, z, k = q.T
        l = k % 1000
        t = Toile(len(q), BLANC_NAVIRE, flou)
        p = np.round((k - l) / 1000)
        coulures(t, a + 31 * p, z, graine, .5, rouille=.7)
        d = np.maximum(np.maximum(z0 - z, z - z1), np.maximum(.12 - a, a - l + .12))
        if plein:
            m = np.abs((a / plein - np.round(a / plein)) * plein)
            d = np.where(l > plein, np.maximum(d, .7 - m), d)
        t.pose(d - .08, GRIS * .7); t.pose(d, VITRE * 1.05)
        i = np.floor(a / larg)
        h = np.sin(i * 91.7 + p * 13.1) * 43758.5453
        v = np.clip(.5 - d / flou, 0, 1) * (.07 + .12 * (h - np.floor(h)) + .22 * np.clip((z - z0) / (z1 - z0), 0, 1) ** 2)
        t.c += (np.array((128, 152, 172), np.float32) / 255 - t.c) * v[:, None].astype(np.float32)
        t.pose(np.maximum(np.abs((a / larg - np.round(a / larg)) * larg) - .05, d), CLAIR * .8)
        return t.c
    return f


def bandes(liste):
    """Choix de la bande vitrée selon la hauteur, pour une sorte employée à plusieurs étages : [(plafond, peintre)]."""
    def f(q, flou):
        c = np.zeros((len(q), 3), np.float32)
        bas = -99.0
        for haut, p in liste:
            m = (q[:, 1] >= bas) & (q[:, 1] < haut)
            if m.any():
                c[m] = p(q[m], flou if np.isscalar(flou) else flou[m])
            bas = haut
        return c
    return f


def peindre_cheminee(q, flou):
    x, y, z = q.T
    t = Toile(len(q), MARINE, flou)
    t.eclat(.05 * bruit(q * .25, 2131)); coulures(t, x, z, 2132, .7)
    t.trait((x / 3.2 - np.round(x / 3.2)) * 3.2, l=.03, force=.35); t.trait((z / 2.6 - np.round(z / 2.6)) * 2.6, l=.03, force=.3)
    u = (x + 67) * np.where(y > 0, -1, 1)
    t.pose(etoile(u, z - 42.6, 3.7), BLANC_NAVIRE)
    v = np.where((x > -58) | (x < -76), np.maximum(np.maximum(37.4 - z, np.abs((z / .7 - np.round(z / .7)) * .7) - .16), -9), 9.0)
    m = np.where(x > -58, np.maximum(v, x + 47), np.maximum(v, -86 - x))
    t.pose(m, NOIR, .65)
    t.eclat(-.35 * np.clip((z - 47) / 3, 0, 1) * np.clip((-66 - x) / 3, 0, 1))
    return t.c


def peindre_dos(q, flou):
    x, y, z = q.T
    t = Toile(len(q), MARINE * .9, flou)
    t.pose(np.maximum(np.abs(y) - 3.4, .22 - np.abs((x / .9) % 1 - .5) * .9), NOIR, .7)
    t.pose(np.maximum(np.abs(y) - 3.2, np.maximum(-75.2 - x, x + 65.4)), NOIR * 1.1)
    return t.c


def peindre_soleil(q, flou):
    """Pont soleil : bordé de bois clair, allées bleues autour des bassins, piste de marche."""
    x, y, _ = q.T
    t = Toile(len(q), np.array((168, 140, 106)) / 255, flou)
    j = np.floor(y / .3)
    h = np.sin(j * 57.3 + np.floor(x / 5.2 + .43 * j) * 113.7) * 43758.5453
    t.eclat((h - np.floor(h) - .5) * .1 + .05 * bruit(q * .3, 2141))
    t.trait((y / .3 - np.round(y / .3)) * .3, NOIR, l=.03, force=.25)
    b = B - np.abs(y)
    t.pose(np.maximum(np.abs(b - 3.4) - .9, np.maximum(-126 - x, x - 44)), np.array((62, 96, 118)) / 255)
    for d in (2.5, 4.3):
        t.pose(np.maximum(np.abs(b - d) - .05, np.maximum(-126 - x, x - 44)), BLANC, .8)
    return t.c


def peindre_sport(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), np.array((112, 124, 128)) / 255, flou)
    t.eclat(.06 * bruit(q * .4, 2151))
    t.pose(boite(x, y, -119, -103, -7, 7), np.array((52, 112, 78)) / 255); t.pose(boite(x, y, -117, -105, -5.6, 5.6), np.array((44, 92, 132)) / 255)
    for d in (boite(x, y, -117, -105, -5.6, 5.6), np.hypot(x + 111, y) - 1.8, np.where(np.abs(y) < 5.6, x + 111, 9.0)):
        t.trait(d, BLANC, l=.08, force=.9)
    return t.c


def peindre_terrasse(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), np.array((128, 142, 146)) / 255, flou)
    t.eclat(.07 * bruit(q * .3, 2161) + .04 * bruit(q * 3, 2162))
    t.trait((x / 3 - np.round(x / 3)) * 3, l=.03, force=.25); t.trait((y / 3 - np.round(y / 3)) * 3, l=.03, force=.25)
    return t.c


def peindre_eau(q, flou):
    t = Toile(len(q), np.array((58, 158, 176)) / 255, flou)
    t.eclat(.14 * bruit(q * .9, 2171) + .08 * bruit(q * 2.7, 2172))
    return t.c


def peindre_tableau(q, flou):
    x, y, z = q.T
    t = Toile(len(q), BLANC_NAVIRE, flou)
    toles_soudees(t, y, z, 2181); vieillir(t, q, 2182, .6); coulures(t, y, z, 2183, .8)
    d = boite(y, z, -11, 11, 12.0, 14.2, 1.0)
    t.pose(d - .12, GRIS * .7); t.pose(d, VITRE)
    m = np.clip(.5 - d / flou, 0, 1) * .25 * np.clip((z - 12) / 2.2, 0, 1) ** 2
    t.c += (np.array((132, 156, 172), np.float32) / 255 - t.c) * m[:, None].astype(np.float32)
    inscrire_droit(t, 'BELLE ETOILE', 1.5, -y, z, 9.4, MARINE); inscrire_droit(t, 'MARSEILLE', .75, -y, z, 8.2, MARINE)
    for k in range(9):
        ouverture(t, boite(y, z, -11.4 + 2.6 * k, -9.6 + 2.6 * k, 4.0, 4.9, .4), 'trou', y, z)
    t.pose(z - .5, MARINE)
    return t.c


def peintres():
    g = 2201
    blanc = gris(BLANC_NAVIRE, g + 1, .7)
    return {
        **peintres_de_bord(g, MARINE), 'blanc': blanc, 'mature': blanc, 'barre': blanc,
        **{n: peindre_flanc(c, g + 3, BLANC_NAVIRE, decor, 3.0, 11.0, noir=.5, rouge=.5, carene=MARINE, rouille=.7, force=.7) for n, c in (('babord', 1), ('tribord', -1))},
        'tableau': peindre_tableau, 'bandeau': peindre_bandeau, 'cabines': peindre_cabines, 'balcon': gris(np.array((132, 126, 112)) / 255, g + 5), 'cloison-balcon': blanc,
        'cloison': murs(g + 7, base=BLANC_NAVIRE * .82, portes=[(0, [(4.0 + 11.2 * i, LIGNE) for i in range(13)])], force=.6), 'plancher': gris(np.array((112, 124, 126)) / 255, g + 9),
        'plage': lambda q, flou: antiderapant(q, flou, g + 11, np.array((92, 116, 104)) / 255).c, 'terrasse': peindre_terrasse, 'pont-soleil': peindre_soleil, 'sport': peindre_sport,
        'gradin': bandes([(PONTS[2] - .3, bande_vitree(18.5, 19.7, 2.4, g + 13)), (PONTS[3] - .3, bande_vitree(21.3, 22.5, 2.4, g + 14)), (99, bande_vitree(24.1, 25.3, 2.4, g + 15))]),
        'passerelle': bande_vitree(27.1, 28.45, 1.3, g + 16), 'aileron': bande_vitree(27.1, 28.45, 1.1, g + 17), 'lido': bande_vitree(LIDO + .75, SOLEIL - .75, 2.4, g + 18, 36.0),
        'salon': bandes([(PONT12 - .2, bande_vitree(33.1, 34.9, 2.2, g + 19, 18.0)), (99, bande_vitree(36.0, 37.7, 2.2, g + 20, 18.0))]), 'salon-rond': gris(VITRE * 1.4, g + 21),
        'aile-vitree': lambda q, flou: bande_vitree(-9.0, 99.0, 2.4, g + 22)(np.stack([q[:, 0] + 200, q[:, 2], 0 * q[:, 0] + 999], 1), flou), 'cheminee': peindre_cheminee, 'dos-cheminee': peindre_dos,
        'conduit': gris(np.array((62, 70, 88)) / 255, g + 23, 2.0), 'mat': murs(g + 24, base=BLANC_NAVIRE, rouille=.6), 'bois': gris(np.array((158, 128, 92)) / 255, g + 25, 1.5), 'eau': peindre_eau,
        'transat': gris(np.array((66, 104, 150)) / 255, g + 26, 1.5), 'parasol': gris(np.array((226, 214, 186)) / 255, g + 27), 'vitrage': peindre_vitrage, 'canot': peindre_canot(BLANC_NAVIRE),
    }


def paquebot():
    coque(); embarcations(); balcons(); chateau(); pont_soleil(); cheminee(); mature()
    return peintres()

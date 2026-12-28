# Sous-marin nucléaire d'attaque, classe Suffren, en surface (E-01) : importé par flotte.py. Ne se lance pas seul.
#
# Cotes publiques : 99,5 m de long, 8,8 m de diamètre, 7,3 m de tirant d'eau en surface. Formes de la coque, du massif, des
# barres en X et de la pompe-hélice relevées sur un profil au trait et des photographies à quai (approchées, à vérifier).
# L'abri de pont des commandos est monté derrière le massif : sa forme et ses cotes sont à vérifier.
import math
import numpy as np

from coques import *

GRAINE = 2300
AXE, RAYON, PONT = -2.9, 4.4, 2.12
CAOUTCHOUC = np.array((56, 60, 62)) / 255
BOULON = np.array((158, 162, 158)) / 255

# Coque : (x, rayon) et (x, hauteur du dessus), pont compris.
RAYONS = [(-49.75, .0), (-48.4, .95), (-44.5, 1.65), (-42.7, 2.15), (-40.2, 3.1), (-37.3, 4.1), (-34.4, RAYON), (34, RAYON), (38.3, 4.33), (41.4, 4.1),
          (43.5, 3.75), (45.3, 3.28), (46.8, 2.7), (48.1, 1.98), (49.0, 1.2), (49.55, .5), (49.75, 0.0)]
DESSUS = [(-49.75, AXE), (-44.5, -1.2), (-42.7, -.62), (-40.2, .3), (-38.4, .92), (-34, 1.78), (-29.5, PONT), (34, PONT), (38.3, 1.88), (41.4, 1.42), (43.5, .98),
          (45.3, .42), (46.8, -.2), (48.1, -.92), (49.0, -1.7), (49.55, -2.4), (49.75, AXE)]
STATIONS = [-49.75, -48.4, -46.4, -44.5, -42.7, -41.4, -40.2, -38.7, -37.3, -35.8, -34, -31.5, -28, -18, -8, 2, 12, 22, 31, 35, 38.3, 40.2, 42, 43.5, 45, 46.3, 47.4, 48.3,
            49.0, 49.4, 49.65, 49.75]


def section(x, n=32):
    """Tour de la coque en x, depuis la quille : cercle en bas, dos élargi par le pont en haut."""
    r, h = float(lire(RAYONS, x)), float(lire(DESSUS, x)) - AXE
    a = np.linspace(-math.pi / 2, 1.5 * math.pi, n + 1)
    e = np.where(np.sin(a) > 0, 2.0 + .42 * np.clip((h - r) / .62, 0, 1), 2.0)
    c, s = np.cos(a), np.sin(a)
    return np.stack([0 * a + x, r * np.sign(c) * np.abs(c) ** (2 / e), AXE + np.where(s > 0, h, r) * np.sign(s) * np.abs(s) ** (2 / e)], 1)


def au_pont(x, y):
    """Hauteur du pont en (x, y)."""
    r, h = float(lire(RAYONS, x)), float(lire(DESSUS, x)) - AXE
    e = 2.0 + .42 * min(max((h - r) / .62, 0), 1)
    return AXE + h * max(1 - (abs(y) / r) ** e, 0) ** (1 / e)


def coque():
    A = np.array([section(x) for x in STATIONS])
    u = np.array(STATIONS)
    v = np.concatenate([np.zeros((len(A), 1)), np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2), axis=1)], 1)
    c = np.stack([np.clip(u, -44, 40), 0 * u, 0 * u + AXE], 1)
    m = STATIONS.index(2)
    # Le haut, vu, est peint finement, en deux moitiés ; le reste, noyé, grossièrement.
    for nom, i, j, d in (('haut', 9, 23, 1.0), ('bas-g', 0, 9, .45), ('bas-d', 23, 32, .45)):
        for bout, a, b in (('ar', 0, m), ('av', m, len(A) - 1)):
            w = v[a:b + 1, i:j + 1] - v[a:b + 1, 16:17]
            nappe(A[a:b + 1, i:j + 1], np.stack([np.repeat(u[a:b + 1, None], j - i + 1, 1), w], 2), f'coque-{nom}-{bout}', 'tuiles', c[a:b + 1], (2, 3) if nom != 'haut' else (2, 2),
                  densite=d)


# ---------------------------------------------------------------------------
# Massif.

ARRIERE, AVANT = [(1.5, 9.4), (PONT, 9.74), (7.6, 12.43), (8.6, 13.0)], [(1.5, 29.2), (1.95, 28.6), (2.2, 27.4), (2.5, 26.2), (3.1, 25.05), (4.0, 24.45), (7.4, 24.4), (8.6, 24.0)]
CRETE = [(9.4, 7.0), (12.43, 7.62), (15, 8.22), (18.1, 8.5), (20.8, 8.5), (22.8, 8.26), (24.4, 7.7), (29.2, 7.0)]
EPAIS = [(1.5, 1.85), (2.2, 1.6), (3.2, 1.42), (5.0, 1.34), (7.6, 1.24), (8.6, 1.2)]


def massif():
    U = np.array([0, .07, .18, .32, .5, .66, .78, .86, .92, .965, .99, 1.0])
    forme = np.where(U > .74, np.sqrt(np.clip(1 - ((U - .74) / .26) ** 2, 0, 1)), np.interp(U, [0, .18, .36], [.24, .72, 1.0]))
    tour = [(u, f) for u, f in zip(U, forme)] + [(u, -f) for u, f in zip(U[-2::-1], forme[-2::-1])] + [(U[0], forme[0])]
    r = 1.05

    def point(u, f, t, phi):
        z = 5.0
        for _ in range(14):
            x = (1 - u) * float(lire(ARRIERE, z)) + u * float(lire(AVANT, z))
            z = 1.5 + (float(lire(CRETE, x)) - r - 1.5) * t
        k = math.cos(phi)
        x = 17.5 + (x - 17.5) * (1 - .075 * (1 - k))
        return x, f * float(lire(EPAIS, z)) * k, (float(lire(CRETE, x)) - r + r * math.sin(phi)) if phi else z
    N = [(t, 0) for t in (0, .09, .13, .19, .27, .4, .7, 1.0)] + [(1.0, math.radians(a)) for a in (22, 45, 66, 82, 90)]
    A = np.array([[point(u, f, *n) for u, f in tour] for n in N])
    u = cumul(np.linalg.norm(np.diff(A[6], axis=0), axis=1))
    v = cumul(np.linalg.norm(np.diff(A[:, 5], axis=0), axis=1))
    c = np.array([(18.0, 0, min(p[:, 2].mean() - 1.0, 6.0)) for p in A])
    m = len(U) - 1
    for nom, a, b in (('bab', 0, m), ('tri', m, len(tour) - 2)):
        nappe(A[:, a:b + 1], [[(x, y) for x in u[a:b + 1]] for y in v], 'massif-' + nom, 'massif', c, (1, 1), densite=1.15)
    # Bord de fuite, plat.
    P = A[:, [-2, -1]]
    nappe(P, [[(0, y), (.7, y)] for y in v], 'fuite', 'massif', (-1, 0, 0), (1, 1), densite=.8)


def gaine(x, etages, **k):
    """Fût ovale d'un mât : `etages` = [(z, demi-longueur, demi-largeur)]."""
    t = np.linspace(0, 2 * math.pi, 17)
    peau([np.stack([x + a * np.cos(t), b * np.sin(t), 0 * t + z], 1) for z, a, b in etages], plan_neuf('gaine'), 'camoufle', **k)


def mats():
    """Mâts hissés : radar de navigation, antennes, mât optronique ; passerelle de veille et pavillon."""
    x = 15.4
    barre((x, 0, 7.8), (x, 0, 10.6), .24, 'camoufle', 12, pas=(1, 3))
    bloc(x - .22, x + .22, -.2, .2, 10.6, 11.05, 'clair', densite=.6)
    barre((x + .3, -.75, 11.1), (x - .3, .75, 11.1), .1, 'clair', 4, pas=(1, 2))
    barre((x + .55, 0, 7.8), (x + .55, 0, 11.6), .05, 'clair', 5)
    for x, z, l in ((19.25, 11.3, .36), (20.4, 11.75, .4)):
        gaine(x, [(8.0, l, .27), (z - .04, l * .95, .25), (z, l * .84, .2), (z, .01, .01)], densite=1.4, pas=(1, 4))
        gaine(x, [(8.3, l * 1.3, .36), (8.72, l * 1.22, .33), (8.78, l * 1.1, .28), (8.78, l * .9, .22)], densite=1.0, pas=(0, 0))
    barre((19.25, 0, 11.3), (19.25, 0, 13.7), .13, 'camoufle', 10, pas=(1, 2))
    barre((19.25, 0, 13.7), (19.25, 0, 14.4), .17, 'clair', 10, r2=.12)
    barre((20.4, 0, 12.3), (20.4, 0, 12.42), .42, 'noire', 14)
    barre((20.4, 0, 11.7), (20.4, 0, 13.55), .24, 'noire', 12, pas=(1, 3))
    barre((20.4, 0, 13.55), (20.4, 0, 14.25), .14, 'clair', 10, r2=.1)
    # Passerelle de veille, derrière l'arête de l'avant.
    z = 8.42
    garde([(21.5, -.62, z), (22.7, -.62, z - .1), (22.7, .62, z - .1), (21.5, .62, z)], h=1.0, ecart=.7, r=.028, ferme=True)
    volume([contour_en(22.35, 22.75, -.55, .55, z - .3), contour_en(22.4, 22.7, -.5, .5, z + .55)], 'noir', 'noir', densite=.7, pas=(0, 0))
    barre((17.2, .3, 8.4), (17.2, .3, 12.6), .03, 'noire', 4, r2=.012)
    bloc(16.6, 17.0, -.35, .1, 8.35, 8.7, 'noir', densite=.7, pas=(0, 0))
    barre((13.7, 0, 7.8), (12.9, 0, 10.4), .035, 'barre', 5)
    pavillon((13.7, 0, 7.8), (12.9, 0, 10.4), 1.5)


# ---------------------------------------------------------------------------
# Arrière et pont.


def barres_en_x():
    for a in (45, 135, 225, 315):
        d = np.array([0, math.cos(math.radians(a)), math.sin(math.radians(a))])
        n = np.array([0, -d[2], d[1]])
        profil = [(0, 0), (.12, .7), (.32, 1), (.62, .72), (1, .06), (.62, -.72), (.32, -1), (.12, -.7), (0, 0)]
        A = []
        for r, x0, x1, e in ((1.7, -43.0, -39.0, .3), (4.9, -43.45, -40.35, .22), (5.7, -43.6, -40.75, .17), (5.86, -43.5, -41.0, .1), (5.86, -42.4, -42.3, .0)):
            A.append([np.array([x1 - (x1 - x0) * t, 0, AXE]) + d * r + n * e * w for t, w in profil])
        A = np.array(A)
        v = cumul(np.linalg.norm(np.diff(A[0], axis=0), axis=1))
        u = cumul(np.linalg.norm(np.diff(A.mean(1), axis=0), axis=1))
        q = np.array([[(p[0], w, r) for p, w in zip(l, v)] for l, r in zip(A, (1.7, 4.9, 5.7, 5.86, 5.86))])
        nappe(A, [[(x, w) for w in v] for x in u], 'gouverne', 'gouverne', A.mean(1), (1, 2), q=q, densite=.7)


def pompe():
    """Pompe-hélice : tuyère, étais, aubes."""
    X, R = [-44.3, -45.2, -47.0, -48.4], [2.42, 2.4, 2.2, 1.86]
    t = np.linspace(0, 2 * math.pi, 25)
    cercle = lambda x, r: np.stack([0 * t + x, r * np.cos(t), AXE + r * np.sin(t)], 1)
    ext = [cercle(x, r) for x, r in zip(X, R)]
    inte = [cercle(x, r - .16) for x, r in zip(X, R)]
    A = np.array(ext + inte[::-1] + ext[:1])
    u = cumul(np.linalg.norm(np.diff(A[:, 0], axis=0), axis=1))
    centre = np.array([(x, r - .08) for x, r in zip(X, R)] + [(x, r - .08) for x, r in zip(X[::-1], R[::-1])] + [(X[0], R[0] - .08)])
    for k, (a, b, sens) in enumerate(((0, 4, 1), (3, 5, 0), (4, 8, -1), (7, 9, 0))):
        P = A[a:b]
        s = np.stack([0 * centre[a:b, 0] + centre[a:b, 0], 0 * centre[a:b, 0], 0 * centre[a:b, 0] + AXE], 1)
        nappe(P, [[(x, 2.3 * y) for y in t] for x in u[a:b]], f'tuyere-{k}', 'pompe', s if sens else ((-1, 0, 0) if k == 1 else (1, 0, 0)), (1, 2), densite=.4)
        if sens < 0:
            inverser(1)
    for n, x, r0, r1, p in ((9, -45.0, 1.5, 2.3, .12), (11, -46.9, 1.15, 2.05, .5)):
        for i in range(n):
            a = 2 * math.pi * i / n
            d, g = np.array([0, math.cos(a), math.sin(a)]), np.array([0, -math.sin(a), math.cos(a)])
            c = np.array([x, 0, AXE])
            L = [c + d * r + np.array([k * .42, 0, 0]) + g * k * p for r, k in ((r0, -1), (r0, 1), (r1, 1), (r1, -1))]
            for s in (1, -1):
                quad(*L, np.cross(L[1] - L[0], L[3] - L[0]) * s, 'pompe', (0, 0), densite=.4, plan='aube')


def abri():
    """Abri de pont des commandos : un cylindre, son sas à l'avant, sa porte à l'arrière, sur berceaux."""
    z, r = PONT + 1.62, 1.38
    prof = [(-5.0, 0.0), (-4.98, 1.0), (-4.9, 1.3), (-4.7, r), (2.6, r), (3.6, r), (4.5, 1.16), (5.05, .72), (5.25, .3), (5.3, 0.0)]
    t = np.linspace(-math.pi / 2, 1.5 * math.pi, 21)
    A = np.array([np.stack([0 * t + x, a * np.cos(t), z + a * np.sin(t)], 1) for x, a in prof])
    u = cumul([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof, prof[1:])])
    nappe(A, [[(x, r * w) for w in t] for x in u], 'abri', 'abri', np.array([(min(max(x, -3), 3), 0, z) for x, _ in prof]), (1, 2), densite=1.0)
    for x in (-4.0, -1.3, 1.4, 3.6):
        volume([contour_en(x - .16, x + .16, -1.5, 1.5, PONT - .35), contour_en(x - .16, x + .16, -1.2, 1.2, PONT + .85)], 'berceau', densite=.8)
    for s in (-1, 1):                                       # carénage du pied, mains courantes
        volume([contour_en(-4.6, 4.6, s * .7, s * 1.75, PONT - .4), contour_en(-4.4, 4.4, s * .75, s * 1.3, PONT + .55)], 'berceau', 'berceau', densite=.7)
        barre((-4.4, s * .75, z + 1.3), (3.4, s * .75, z + 1.3), .03)
        for x in np.linspace(-4.4, 3.4, 7):
            barre((x, s * .72, z + 1.14), (x, s * .75, z + 1.3), .022)
    barre((-5.05, 0, z), (-5.2, 0, z), .3, 'noire', 12)
    for a in np.arange(8) * math.pi / 4:
        c = np.array([-5.0, 1.12 * math.cos(a), z + 1.12 * math.sin(a)])
        barre(c, c - (.12, 0, 0), .09, 'noire', 6)


def accastillage():
    for x in (35.6, 31.6, -13.5, -30.5):
        for s in (-1, 1):
            y = s * (1.75 if abs(x) < 34 else 1.55)
            z = au_pont(x, y) - .04
            bittes(x, y, z, .55, .13, .34)
    for x, y, r in ((38.4, 0, .42), (30.0, 0, .46), (-9.0, 0, .46), (-18.2, 0, .46), (-24.6, .7, .42), (-31.8, 0, .46)):
        z = au_pont(x, y)
        barre((x, y, z - .1), (x, y, z + .045), r, 'panneau', 20, pas=(1, 4))
    for x, y in ((-21.5, 0), (33.2, 0)):                    # cabestans, bouées de sauvetage au ras du pont
        z = au_pont(x, y)
        barre((x, y, z - .1), (x, y, z + .3), .2, 'noire', 12, r2=.15)
        barre((x, y, z + .3), (x, y, z + .36), .24, 'noire', 12)


# ---------------------------------------------------------------------------
# Peinture.


def boulonner(t, d, s, pas=.32, ou=None, force=.75):
    """Rang de têtes de boulons sur la ligne d = 0, le long de l'abscisse `s`."""
    e = np.hypot(d, (s / pas - np.round(s / pas)) * pas) - .026
    t.pose(e if ou is None else np.where(ou, e, 9.0), BOULON, force)


def tuiler(t, a, b, graine, la=1.0, lb=.75):
    """Tuiles de caoutchouc : joints fins, nuance de chacune."""
    j = np.floor(b / lb)
    r = a / la + .5 * (j % 2)
    h = np.sin(np.floor(r) * 127.1 + j * 311.7 + graine) * 43758.5453
    t.eclat((h - np.floor(h) - .5) * .11)
    t.trait((r - np.round(r)) * la, NOIR * .7, l=.012, force=.5)
    t.trait((b / lb - np.round(b / lb)) * lb, NOIR * .7, l=.012, force=.5)


def user(t, q, graine):
    """Sel, éraflures claires, plaques grises."""
    n = bruit(q * np.array((.5, .5, .9)), graine) + .5 * bruit(q * 1.7, graine + 1)
    t.c += (np.array((104, 108, 106), np.float32) / 255 - t.c) * np.clip(n * .4 - .02, 0, .32)[:, None].astype(np.float32)
    k = np.clip(bruit(q * np.array((5.0, 5.0, .7)), graine + 2) - .45, 0, 1)
    t.c += (np.array((150, 154, 150), np.float32) / 255 - t.c) * (k * .3)[:, None].astype(np.float32)
    t.eclat(.07 * bruit(q * 7.0, graine + 3) + .05 * bruit(q * 20.0, graine + 4))


# Joints des sections de la coque, relevés sur le profil.
JOINTS = [-27.5, -22.0, -16.4, -13.1, -9.9, -.5, 7.8, 12.7, 28.1, 31.4, 35.0, 41.4]


def peindre_tuiles(q, flou):
    x, y, z = q.T
    t = Toile(len(q), CAOUTCHOUC, flou)
    a = np.arctan2(y, z - AXE)          # angle depuis le dessus
    s = a * RAYON
    tuiler(t, x, s, GRAINE)
    # Pont : bande antidérapante, plus mate, entre deux rangs de boulons.
    b = np.interp(x, [-38, -33, 33, 43], [.6, 2.1, 2.1, .7])
    pont = np.maximum(np.abs(y) - b, np.where((x > -38) & (x < 43) & (z > -1), -9.0, 9.0))
    t.pose(pont, CAOUTCHOUC * .8, .6)
    user(t, q, GRAINE + 1)
    boulonner(t, np.abs(y) - b, x, .34, ou=(x > -38) & (x < 43) & (z > -1))
    d = np.min([np.abs(x - j) for j in JOINTS], axis=0)
    t.trait(d, NOIR * .6, l=.02, force=.8)
    boulonner(t, d - .13, s, .34, ou=z > -.6)
    boulonner(t, np.abs(x / 2.6 - np.round(x / 2.6)) * 2.6, s, .68, ou=(z > -.2) & (np.abs(y) > b), force=.5)
    t.trait(np.where(np.abs(y) > 2, z + .16, 9.0), NOIR * .6, l=.025, force=.7)
    # Panneaux et trappes du pont.
    for c, e, l, h in ((25.8, 0, 1.3, .8), (4.0, 1.0, .8, .6), (-12.0, -.9, 1.0, .7), (-27.5, 0, 1.6, .9), (36.9, 0, .9, 1.4), (40.3, 0, 1.0, 1.0)):
        k = np.where(z > 0, boite(x, y, c - l / 2, c + l / 2, e - h / 2, e + h / 2, .08), 9.0)
        t.trait(k, NOIR * .6, l=.03, force=.9)
        boulonner(t, k + .1, x + y, .22)
    # Repères blancs : échelles de tirant d'eau, « T » des lignes d'élingage.
    for c in (-33.8, .4, 34.2, 41.7):
        e = np.maximum(boite(x, z, c - .1, c + .1, -1.4, 1.1), np.abs((z / .3) % 1 - .5) * .3 - .075)
        t.pose(np.where(np.abs(y) > .8, e, 9.0), BLANC, .85)
    for c in (-30.4, 5.2, 35.3):
        e = np.minimum(boite(x, z, c - .035, c + .035, .25, 1.35), boite(x, z, c - .22, c + .22, 1.28, 1.36))
        t.pose(np.where(np.abs(y) > .8, e, 9.0), BLANC, .85)
    # Fenêtre du sonar, au nez.
    n = np.maximum(44.1 + .11 * y ** 2 - x, np.abs(y) - np.interp(x, [44, 47, 49.6], [2.5, 2.1, 1.0]))
    t.pose(np.where(z > -2.0, n, 9.0), np.array((90, 92, 92)) / 255, .85)
    t.trait(np.where(z > -2.0, n, 9.0), NOIR, l=.03, force=.7)
    t.eclat(np.where(n < 0, .07 * bruit(q * 2.4, GRAINE + 6), 0))
    # Flancs noyés : antennes de flanc, barres de l'avant rentrées.
    e = boite(x, z, .8, 34.8, -4.9, -2.4, .4)
    t.trait(e, NOIR * .6, l=.05, force=.8)
    t.trait(np.where(boite(x, z, 2.0, 33.5, -4.3, -3.3) < 0, (x / .55 - np.round(x / .55)) * .55, 9.0), NOIR, l=.05, force=.7)
    t.trait(boite(x, z, 35.5, 40.6, -4.1, -2.4, .15), NOIR * .6, l=.05, force=.8)
    # Limon et algues à la flottaison.
    k = np.exp(-((z + .1) / .42) ** 2) * np.clip(.6 + .6 * bruit(np.stack([x * .8, y, z * 2], 1), GRAINE + 7), 0, 1)
    t.c += (np.array((84, 94, 80), np.float32) / 255 - t.c) * (.42 * k)[:, None].astype(np.float32)
    return t.c


def peindre_massif(q, flou):
    x, y, z = q.T
    t = Toile(len(q), CAOUTCHOUC * .96, flou)
    tuiler(t, x, z, GRAINE + 11, 1.0, .8)
    user(t, q, GRAINE + 12)
    haut = z > np.interp(x, *zip(*CRETE)) - 1.0
    for c in (12.9, 14.3, 16.2, 18.4, 21.1, 23.1):          # viroles et leurs boulons
        t.trait(np.where(haut & (np.abs(y) < .4), 9.0, x - c), NOIR * .6, l=.018, force=.8)
        for e in (-.12, .12):
            boulonner(t, x - c - e, z + y * .7, .3)
    for c in (3.35, 4.5, 5.75, 7.1):
        t.trait(z - c, NOIR * .6, l=.018, force=.8)
        boulonner(t, z - c - .1, x, .3)
        boulonner(t, z - c + .1, x, .6)
    boulonner(t, z - 2.55, x, .3)
    # Bord de fuite souligné, réflecteurs clairs à l'arrière.
    f = x - np.interp(z, *zip(*ARRIERE))
    boulonner(t, f - .35, z, .3)
    for c in (6.55, 5.2):
        t.pose(np.where(np.abs(y) < 1.0, np.maximum(np.abs(z - c) - .24, f - .42), 9.0), np.array((176, 182, 182)) / 255, .9)
    # Hublots de l'avant et feux de route.
    d = boite(x, z, 23.35, 23.85, 4.9, 5.4, .06)
    t.pose(d - .06, NOIR)
    t.pose(d, np.array((62, 84, 96)) / 255)
    d = np.where(np.abs(y) < .95, boite(x, z, 24.0, 24.9, 6.9, 7.3, .05), 9.0)
    t.pose(d - .05, NOIR)
    t.pose(d, np.array((186, 190, 184)) / 255)
    t.trait(np.where(d < 0, (z / .13 - np.round(z / .13)) * .13, 9.0), NOIR, l=.015, force=.6)
    # Échelons en creux, porte de l'arrière, trappes.
    d = boite(x, z, 21.35, 21.85, 2.55, 4.3, .04)
    t.pose(d, NOIR * .7)
    t.trait(np.where(d < -.03, (z / .3 - np.round(z / .3)) * .3, 9.0), BOULON, l=.02, force=.8)
    for a, b, c, e in ((11.35, 12.1, 2.35, 4.15), (22.4, 23.2, 2.4, 3.1), (15.0, 15.9, 3.6, 4.2)):
        d = boite(x, z, a, b, c, e, .1)
        t.trait(d, NOIR * .5, l=.025, force=.9)
        boulonner(t, d - .08, x + z, .24)
    # Dessus : logements des mâts, volets.
    for c, l, h in ((15.5, 1.0, .5), (17.3, .9, .42), (19.25, .75, .5), (20.4, .8, .55), (22.0, 1.2, .55)):
        d = np.where(haut, boite(x, y, c - l, c + l, -h, h, .1), 9.0)
        t.trait(d, NOIR * .5, l=.025, force=.9)
        t.pose(d, NOIR, .25)
    t.trait(np.where(haut & (np.abs(y) < .8), (x / .9 - np.round(x / .9)) * .9, 9.0), NOIR * .6, l=.012, force=.5)
    t.trait(z - 2.95, np.array((140, 144, 142)) / 255, l=.018, force=.55, ou=(np.abs(y) > .5) & (x < 23))
    return t.c


def peindre_gouverne(q, flou):
    x, w, r = q.T
    t = Toile(len(q), CAOUTCHOUC, flou)
    tuiler(t, x, r, GRAINE + 21, .9, .7)
    user(t, np.stack([x, w * 0, r], 1), GRAINE + 22)
    t.trait(x + 42.0 + (r - 3) * .05, NOIR * .5, l=.04, force=.9)
    t.trait(r - 5.4, BOULON, l=.02, force=.5)
    return t.c


def peindre_pompe(q, flou):
    t = Toile(len(q), CAOUTCHOUC * .9, flou)
    user(t, q, GRAINE + 24)
    t.trait(q[:, 0] + 45.2, NOIR, l=.03, force=.7)
    return t.c


def peindre_camouflage(q, flou):
    """Mâts : gris clair taché de gris."""
    t = Toile(len(q), np.array((186, 190, 188)) / 255, flou)
    p = q * np.array((6.0, 6.0, 3.0))
    n = bruit(p, GRAINE + 31)
    t.pose(.18 - n * .5, np.array((132, 138, 138)) / 255, .8)
    t.eclat(.05 * bruit(p * 3.0, GRAINE + 32))
    return t.c


def peindre_abri(q, flou):
    x, y, z = q.T
    t = Toile(len(q), CAOUTCHOUC * 1.02, flou)
    user(t, q, GRAINE + 41)
    for c in (-4.55, -2.0, .6, 2.6, 3.6):
        t.trait(x - c, NOIR * .6, l=.03, force=.85)
        boulonner(t, x - c - .1, np.arctan2(y, z - PONT - 1.62) * 1.38, .24)
    d = boite(x, z, 2.75, 3.45, PONT + 1.2, PONT + 2.1, .3)
    t.trait(np.where(np.abs(y) > .6, d, 9.0), BOULON, l=.03, force=.7)
    k = np.where(np.abs(y) > .9, np.abs(z - PONT - 1.62) - .05, 9.0)
    t.pose(np.where((x > -4) & (x < 2.4), k, 9.0), BLANC, .6)
    return t.c


def suffren():
    coque(); massif(); mats(); barres_en_x(); pompe(); abri(); accastillage()
    g = GRAINE
    return {
        **pieces_communes(g + 51), 'tuiles': peindre_tuiles, 'massif': peindre_massif, 'gouverne': peindre_gouverne, 'pompe': peindre_pompe,
        'camoufle': peindre_camouflage, 'abri': peindre_abri, 'berceau': gris(CAOUTCHOUC * .85, g + 71, 1.6), 'panneau': gris(CAOUTCHOUC * 1.35, g + 73, 1.8),
    }

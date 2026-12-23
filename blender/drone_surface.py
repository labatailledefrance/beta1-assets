# Drone de surface de lutte contre les mines (E-01) : construction et peinture (voir flotte.py).
#
# Gabarit : 12 m de long, 3,5 m de large, 0,8 m de tirant d'eau ; formes relevées sur des photographies d'un engin de ce
# type (deux étraves, cabine vitrée pour la conduite à bord, mât rabattable, chariot de mise à l'eau à l'arrière ;
# approchées, à vérifier).
import numpy as np

from coques import *

COQUE_USV = np.array((150, 166, 172)) / 255
POUPE, PROUE = -5.9, 5.9
PONT, PLATEAU = .98, .62                                    # plat-bord, plateau arrière
LARGE = [(-5.9, 1.62), (-3, 1.7), (1, 1.7), (3, 1.62), (4.4, 1.36), (5.2, 1.0), (5.7, .55), (5.9, .1)]
LIVET = [(-5.9, .98), (0, .98), (3, 1.04), (5.9, 1.22)]
X = [-5.9, -4.4, -2.8, -1.2, .4, 1.8, 3.0, 3.8, 4.5, 5.0, 5.4, 5.7, 5.9]

large = lambda x: lire(LARGE, x)
haut = lambda x: lire(LIVET, x)


def coque():
    x = np.array(X)
    y, z = large(x), haut(x)
    k = np.clip((x - 2.6) / 3.3, 0, 1)                      # montée des étraves
    recul = .5 * k ** 2                                     # l'étrave fuit vers le bas
    P = np.stack([np.stack([x - recul * a, np.maximum(y - .10 * k * a, .06), z + (.42 + .34 * k - z) * a], 1) for a in (0, .5, 1)], 1)
    c = np.stack([x - 6 * np.clip((x - 2) / 4, 0, 1), 0 * x, 0 * x + .8], 1)
    flanquer(P, 'haut', c, (1, 2))
    # Deux coques planantes : flanc, bouchain, quille, face du tunnel.
    n = len(NAPPES)
    q = np.clip((x - 1.5) / 3.6, 0, 1)
    f = [1, .98, .94, .9, .84, .74, .6, .46, .32, .2, .1, .03, 0]
    B = P[:, 2]
    ye = B[:, 1]
    bas = np.array([-.72 * v for v in f])
    C = np.stack([B, np.stack([B[:, 0], ye * .97 - .02, .30 * (1 - q) + (B[:, 2] - .03) * q + (0 - .30) * (1 - q) * .8], 1),
                  np.stack([B[:, 0], np.maximum(ye - .62 * (1 - .25 * q), .05), B[:, 2] + (bas - B[:, 2]) * np.array([1, 1, 1, 1, 1, .97, .88, .74, .56, .38, .2, .06, 0])], 1),
                  np.stack([B[:, 0], np.maximum(ye - 1.12, .0), B[:, 2] - .02], 1)], 1)
    m = C[:, :3].mean(1) + (0, 0, .3)
    v = np.concatenate([np.zeros((len(C), 1)), np.cumsum(np.linalg.norm(np.diff(C, axis=1), axis=2), 1)], 1)
    nappe(C, np.stack([C[..., 0], v], 2), 'fonds', 'fonds', m, (1, 1), densite=.8)
    T = C[:, [3, 3]] * (1, 1, 1); T[:, 1, 1] = 0             # plafond du tunnel
    nappe(T, T[..., :2], 'tunnel', 'fonds', (0, 0, -1), densite=.4)
    A = C[0]
    nappe([[a, (a[0], a[1], .60)] for a in A], [[(a[1], a[2]), (a[1], .6)] for a in A], 'tableau-bas', 'tableau', (-1, 0, 0))
    symetriser(n)
    y0 = float(large(POUPE))
    quad((POUPE, -y0, .42), (POUPE, y0, .42), (POUPE, y0, PLATEAU), (POUPE, -y0, PLATEAU), (-1, 0, 0), 'tableau')
    # Bourrelet et second liston noirs.
    n = len(NAPPES)
    xs = np.linspace(POUPE, 5.88, 22)
    tuyau([(a, float(large(a)) + .03, float(haut(a)) - .13) for a in xs] + [(5.97, 0, 1.09)], .13, 'caoutchouc', 8, (2, 2), 'bourrelet', lisse=True)
    liston([(a, float(np.interp(a, P[:, 1, 0], P[:, 1, 1])), .46 + .04 * max(a - 2, 0)) for a in np.linspace(-5.6, 3.9, 10)], .13, .09, 'caoutchouc')
    symetriser(n)


def ponts():
    # Plage avant bombée, plateau arrière encaissé, plats-bords.
    xs = [x for x in X if x >= 1.8]
    P = np.array([[(x, s * float(large(x)) * w, float(haut(x)) + .07 * (1 - w * w)) for s, w in ((-1, 1), (-1, .55), (1, 0), (1, .55), (1, 1))] for x in xs])
    nappe(P, P[..., :2], 'plage', 'pont', (0, 0, 1))
    xs = [x for x in X if x <= 1.8]
    n = len(NAPPES)
    P = np.array([[(x, 1.28, float(haut(x))), (x, float(large(x)), float(haut(x)))] for x in xs])
    nappe(P, P[..., :2], 'plat-bord', 'pont', (0, 0, 1))
    quad((.2, 1.1, PONT), (1.85, 1.1, PONT), (1.85, 1.28, PONT), (.2, 1.28, PONT), (0, 0, 1), 'pont')
    quad((POUPE, 1.28, PLATEAU), (1.8, 1.28, PLATEAU), (1.8, 1.28, PONT), (POUPE, 1.28, PONT), (0, -1, 0), 'coffrage')
    quad((POUPE, 1.28, PLATEAU), (POUPE, float(large(POUPE)), PLATEAU), (POUPE, float(large(POUPE)), PONT), (POUPE, 1.28, PONT), (-1, 0, 0), 'coffrage')
    # Coffres latéraux, plus hauts vers l'arrière, grilles d'aération noires.
    volume([[(-5.7, 1.2, PONT), (-2.2, 1.2, PONT), (-2.2, 1.6, PONT), (-5.7, 1.6, PONT)], [(-5.35, 1.22, 1.42), (-3.1, 1.22, 1.42), (-3.1, 1.5, 1.42), (-5.35, 1.5, 1.42)]], 'coffre-lateral', 'pont')
    symetriser(n)
    quad((.2, -1.28, PLATEAU), (.2, 1.28, PLATEAU), (.2, 1.28, 1.02), (.2, -1.28, 1.02), (-1, 0, 0), 'coffrage')
    quad((POUPE, -1.28, PLATEAU), (1.8, -1.28, PLATEAU), (1.8, 1.28, PLATEAU), (POUPE, 1.28, PLATEAU), (0, 0, 1), 'plateau')
    for s in (-1, 1):
        for x in (4.6, 2.2, -1.4, -5.75):            # taquets, main courante
            y = s * (float(large(x)) - .2) if x < 4.4 else s * .8
            z = float(haut(x)) + (.03 if x > 2 else 0)
            barre((x - .13, y, z + .06), (x + .13, y, z + .06), .022, 'inox', 6)
            for d in (-.06, .06):
                barre((x + d, y, z), (x + d, y, z + .06), .018, 'inox', 4)
        tuyau([(1.7, s * 1.45, 1.0), (1.7, s * 1.45, 1.25), (.3, s * 1.45, 1.25), (.3, s * 1.45, 1.0)], .018, 'inox', 5)
    poutre((4.1, 0, 1.18), (4.7, 0, 1.21), .7, .07, 'pont', pas=(0, 0))


def cabine():
    """Cabine basse aux vitres très inclinées, ouverte sur l'arrière."""
    z = 1.02
    b = [(.2, -1.16, z), (2.5, -1.16, z), (3.55, -.62, z + .06), (3.55, .62, z + .06), (2.5, 1.16, z), (.2, 1.16, z)]
    h = [(.75, -.66, 2.2), (1.75, -.66, 2.2), (2.1, -.42, 2.2), (2.1, .42, 2.2), (1.75, .66, 2.2), (.75, .66, 2.2)]
    volume([b, h], 'cabine', 'toit')
    bloc(.62, 2.0, -.58, .58, 2.19, 2.27, 'noir', densite=.8)
    # Mât en échelle, incliné vers l'arrière, sur béquilles ; radar, dôme, veille optronique, feux.
    for s in (-1, 1):
        poutre((1.55, s * .2, 2.25), (.75, s * .13, 4.5), .07, .12, 'mat-noir', haut=(1, 0, .3)); barre((.55, s * .5, 2.25), (.95, s * .17, 3.9), .03, 'inox', 6)
    for k in np.linspace(.08, .95, 8):
        barre((1.55 - .8 * k, -.2 + .07 * k, 2.25 + 2.25 * k), (1.55 - .8 * k, .2 - .07 * k, 2.25 + 2.25 * k), .022, 'mat-noir', 4, pas=(1, 2))
    poutre((1.42, 0, 2.62), (1.95, 0, 2.66), .22, .05, 'mat-noir'); barre((1.85, 0, 2.68), (1.85, 0, 2.9), .27, 'clair', 16, pas=(1, 3), r2=.24)
    poutre((1.05, 0, 3.62), (1.5, 0, 3.66), .16, .05, 'mat-noir'); barre((1.42, 0, 3.68), (1.42, 0, 3.86), .09, 'mat-noir', 10); boule((1.42, 0, 3.96), .13, 'mat-noir', 12, (2, 2), -.9)
    barre((1.52, 0, 3.97), (1.565, 0, 3.97), .06, 'optique', 10)
    dome(.78, .42, 2.66, .15, 2.2); vergue(.75, 0, 4.42, .42, .025, .3, 'mat-noir')
    for y in (-.42, 0, .42):
        barre((.74, y, 4.5), (.74, y, 4.62), .035, 'clair', 6)
    fouet(.74, .2, 4.3, 1.5, .1, .012); fouet(-5.2, 1.35, 1.4, 2.4, .1, .014); fouet(-5.2, -1.35, 1.4, 1.7, .05, .012)
    for s in (-1, 1):                               # projecteurs, prises d'air
        barre((2.02, s * .45, 2.33), (2.16, s * .45, 2.32), .07, 'clair', 10); bloc(-.3, .15, *sorted((s * .75, s * 1.15)), PLATEAU, 1.5, 'capot', densite=.8)
    # Barreau, siège sous l'abri : la conduite à bord reste possible.
    bloc(-1.7, -.5, -.6, .6, PLATEAU, 1.28, 'capot', densite=.8)


def missions():
    """Plateau : sonar remorqué sur son chariot, touret de câble, bossoir de mise à l'eau."""
    for s in (-1, 1):
        poutre((-7.0, s * .42, .42), (-3.2, s * .42, .80), .08, .1, 'galva')
        barre((-6.95, s * .42, .4), (-6.95, s * .54, .4), .19, 'caoutchouc', 12, pas=(1, 3))
        poutre((-5.6, s * .72, PLATEAU), (-6.3, s * .72, 1.75), .1, .12, 'mat-noir')
    for x in (-6.3, -5.2, -4.1, -3.3):
        barre((x, -.42, .80 + (x + 3.2) * .1), (x, .42, .80 + (x + 3.2) * .1), .035, 'galva', 5)
    barre((-6.3, -.75, 1.75), (-6.3, .75, 1.75), .05, 'mat-noir', 6, pas=(1, 2)); barre((-6.3, -.09, 1.68), (-6.3, .09, 1.68), .13, 'noire', 10)
    L = [(1.25, .02, 0), (1.18, .11, 0), (.95, .17, 0), (.3, .19, 0), (-.7, .18, 0), (-1.05, .12, 0), (-1.2, .04, 0)]
    a = np.array([-4.55, 0, 1.02])
    peau([anneau(a[0] + u, 0, w, w, a[2] + u * .1 - w, a[2] + u * .1 + w, 2.0, 12) for u, w, _ in L], 'sonar', 'jaune', (1, 2))
    for s in (-1, 1):
        for v in (0, 1):
            b = a + (-.95, 0, -.09)
            e = np.array([0, s, 0]) if v else np.array([0, 0, s])
            quad(b + e * .1 + (.18, 0, 0), b + e * .42 + (-.05, 0, 0), b + e * .42 + (-.22, 0, 0), b + e * .1 + (-.18, 0, 0), np.cross(e, (1, 0, 0)), 'jaune', (0, 0), plan='aileron-sonar')
            quad(b + e * .1 + (.18, 0, 0), b + e * .42 + (-.05, 0, 0), b + e * .42 + (-.22, 0, 0), b + e * .1 + (-.18, 0, 0), -np.cross(e, (1, 0, 0)), 'jaune', (0, 0), plan='aileron-sonar')
    barre((-2.55, -.55, 1.18), (-2.55, .55, 1.18), .3, 'cable', 14, pas=(1, 3))
    for s in (-1, 1):
        barre((-2.55, s * .56, 1.18), (-2.55, s * .62, 1.18), .44, 'mat-noir', 16, pas=(1, 3)); poutre((-2.9, s * .66, PLATEAU), (-2.55, s * .66, 1.2), .06, .08, 'mat-noir'); poutre((-2.2, s * .66, PLATEAU), (-2.55, s * .66, 1.2), .06, .08, 'mat-noir')
    tuyau([(-2.6, 0, 1.48), (-4.4, 0, 1.75), (-6.25, 0, 1.82), (-5.8, 0, 1.2)], .014, 'noire', 4)
    for y in (-.95, .95):
        bloc(-5.0, -3.6, y - .17, y + .17, PLATEAU, .92, 'capot', densite=.8, pas=(0, 0))
    for s in (-1, 1):                               # hydrojets
        barre((-5.85, s * .95, .12), (-6.3, s * .95, .08), .2, 'noire', 12, pas=(1, 3), r2=.15)


# ---------------------------------------------------------------------------
# Peinture.


def decor(t, x, y, z, cote):
    inscrire(t, cote, 'MARINE NATIONALE', .135, x, z, 1.6, .565, NOIR * 1.1, flou=.004, points=60)
    for a in (-4.2, -1.0):
        t.pose(np.hypot(x - a, z - .56) - .04, SOMBRE)


def peindre_cabine(q, flou):
    a, z, k = q.T
    l = k % 1000
    p = np.round((k - l) / 1000)
    t = Toile(len(q), COQUE_USV, flou)
    vieillir(t, np.stack([a, p * 5, z], 1), 2001, .5)
    v = (z - 1.02) / 1.18
    V = []
    for pan in (0, 4):                              # côtés : porte vitrée et glace avant
        u = a if pan == 0 else l - a
        V.append(np.where(p == pan, poly(u, v, [(1.18, .26), (2.06, .26), (1.55, .88), (1.02, .88)]), 9.0))
        t.trait(np.where((p == pan) & (u > .5), np.maximum(np.abs(u - 1.08 + v * .15), v - .92), 9.0), NOIR, l=.016, force=.6)
        e = np.where(p == pan, boite(u, v, .35, .95, .35, .55, .02), 9.0)
        t.pose(e, NOIR, .5)
    for pan in (1, 2, 3):
        g = .52 if pan == 2 else .5
        V.append(np.where(p == pan, poly(a - l / 2, v, [(-g, .2), (g, .2), (g * .72, .9), (-g * .72, .9)]), 9.0))
    for d in V:
        t.pose(d - .035, NOIR); t.pose(d, VITRE)
        t.c += (np.array((126, 150, 162), np.float32) / 255 - t.c) * (np.clip(.5 - d / flou, 0, 1) * (.12 + .3 * np.clip(v, 0, 1) ** 2))[:, None].astype(np.float32)
    f = np.where(p == 5, boite(a - l / 2, v, -.62, .62, .06, .86, .05), 9.0)       # ouverture arrière
    t.pose(f - .03, NOIR); t.pose(f, SOMBRE * .8)
    return t.c


def peindre_lateral(q, flou):
    a, z, k = q.T
    l = k % 1000
    p = np.round((k - l) / 1000)
    t = Toile(len(q), COQUE_USV, flou)
    v = (z - PONT) / .44                            # abscisse réelle sur ce pan en trapèze
    u = .35 * v + np.where(p == 2, l - a, a) / 3.5 * (3.5 - 1.25 * v)
    for i in range(9):
        b = .85 + .17 * i
        t.pose(np.where((p == 2) | (p == 0), poly(u, z, [(b, 1.06), (b + .1, 1.06), (b + .2, 1.24), (b + .1, 1.24)]), 9.0), NOIR)
    vieillir(t, np.stack([a, p * 5, z], 1), 2011, .5)
    return t.c


def peintres():
    g = 2021
    bas = lambda q, flou: np.where((q[:, 2] > -.02)[:, None], peindre_dessous(COQUE_USV * .96, g + 2)(q, flou), peindre_dessous(NOIR * 1.5, g + 2)(q, flou))
    return {
        **peintres_de_bord(g), **{n: peindre_flanc(c, g + 3, COQUE_USV, decor, 9.0, 40.0, noir=-3.0, rouge=-4.0, rouille=.1, force=.5) for n, c in (('babord', 1), ('tribord', -1))},
        'fonds': bas, 'tableau': bas, 'pont': gris(COQUE_USV * 1.03, g + 5), 'toit': gris(COQUE_USV * 1.03, g + 5), 'coffrage': gris(COQUE_USV * .9, g + 6), 'plateau': lambda q, flou: antiderapant(q, flou, g + 7, NOIR * 1.8).c,
        'cabine': peindre_cabine, 'coffre-lateral': peindre_lateral, 'capot': gris(NOIR * 1.5, g + 9, 1.5), 'caoutchouc': gris(NOIR * 1.05, g + 10, 1.5), 'mat-noir': gris(NOIR * 1.2, g + 11), 'optique': gris(VITRE, g + 12),
        'inox': gris(np.array((184, 188, 191)) / 255, g + 13), 'galva': gris(np.array((150, 154, 156)) / 255, g + 14, 1.5), 'jaune': gris(np.array((226, 178, 30)) / 255, g + 15, 1.4), 'cable': gris(np.array((54, 56, 58)) / 255, g + 16, 2.0),
    }


def drone_de_surface():
    coque(); ponts(); cabine(); missions()
    return peintres()

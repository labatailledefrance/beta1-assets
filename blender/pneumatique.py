# Canot pneumatique des commandos (E-01) : construction et peinture (voir flotte.py).
#
# Gabarit d'un canot de débarquement de dix places : 5,9 m de long, 2,5 m de large, boudins de 0,54 m, plancher rigide,
# quille gonflable, un hors-bord ; formes relevées sur des photographies d'engins de ce type (approchées, à vérifier).
import math
import numpy as np

from coques import *
from vedettes import hors_bord

RAYON, TABLEAU = .27, -2.1                                  # boudin, abscisse du tableau arrière
SOLE = .13                                                  # plancher
TOILE_NOIRE = np.array((62, 65, 68)) / 255
# Axe du boudin bâbord, de la pointe arrière à l'étrave relevée : (x, y, z, rayon).
AXE = [(-2.98, .98, .27, .05), (-2.86, .98, .25, .14), (-2.6, .98, .22, .22), (-2.3, .98, .2, RAYON), (-1.2, .98, .2, RAYON),
       (0, .98, .2, RAYON), (.9, .97, .22, RAYON), (1.5, .92, .28, RAYON), (1.95, .8, .37, RAYON), (2.3, .6, .47, RAYON),
       (2.53, .34, .55, RAYON), (2.62, .1, .59, RAYON), (2.63, 0, .595, RAYON)]


def axe(x):
    """(demi-largeur, hauteur) de l'axe du boudin en x."""
    A = np.array(AXE)
    return float(np.interp(x, A[:, 0], A[:, 1])), float(np.interp(x, A[:, 0], A[:, 2]))


def boudins():
    """Les deux boudins, d'une seule peau de la pointe arrière à l'étrave ; q = (longueur, angle depuis le haut, bord)."""
    A = np.array(AXE)
    s = cumul(np.linalg.norm(np.diff(A[:, :3], axis=0), axis=1))
    t = np.linspace(0, s[-1], 27)
    L = np.stack([pchip(s, A[:, k], t) for k in range(4)], 1)
    d = np.gradient(L[:, :3], axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = 18
    a = np.linspace(-math.pi, math.pi, n + 1)
    lat = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1)
    lat /= np.linalg.norm(lat, axis=1, keepdims=True)       # vers l'extérieur du canot
    haut = np.cross(d, lat)
    P = L[:, None, :3] + L[:, None, 3:] * (np.cos(a)[None, :, None] * haut[:, None] + np.sin(a)[None, :, None] * lat[:, None])
    u = np.stack([np.repeat(t[:, None], n + 1, 1), np.repeat((a * RAYON)[None], len(t), 0)], 2)
    for c in (1, -1):
        q = np.stack([u[..., 0], np.repeat(a[None], len(t), 0), 0 * u[..., 0] + c], 2)
        nappe(P * (1, c, 1), u, f'boudin{c}', 'boudin-peint', L[:, :3] * (1, c, 1), (1, 2), q=q, lisse=True, densite=1.4)
    # Liston sur le flanc, filière et ses pattes, poignées, avirons sanglés.
    dehors = lambda k, g, r=0.0: L[k, :3] + (L[k, 3] + r) * (math.cos(g) * haut[k] + math.sin(g) * lat[k])
    miroir = lambda Q, c: [np.asarray(p) * (1, c, 1) for p in Q]
    for c in (1, -1):
        tuyau(miroir([dehors(k, 1.5, .004) for k in range(3, len(L))], c), .032, 'liston', 6, (1, 2), lisse=True)
        for k in range(5, len(L) - 3, 3):
            corde = [dehors(k, .75, .012), (dehors(k + 1, .9, .02) + dehors(k + 2, .9, .02)) / 2 - (0, 0, .05), dehors(k + 3, .75, .012)]
            tuyau(miroir(corde, c), .011, 'filiere', 5)
            for p in miroir([dehors(k, .75, 0)], c):
                boule(p, .035, 'liston', 8, (1, 2), -.5)
        for k in (8, 13, 18):
            g = [dehors(k, -.35, 0) - d[k] * .11, dehors(k, -.35, .05) - d[k] * .08, dehors(k, -.35, .05) + d[k] * .08, dehors(k, -.35, 0) + d[k] * .11]
            tuyau(miroir(g, c), .014, 'liston', 6)
        x0, x1 = -1.75, -.2
        barre((x0, c * .84, .47), (x1, c * .84, .47), .017, 'aviron', 6); poutre((x1, c * .84, .47), (x1 + .42, c * .84, .47), .15, .02, 'aviron', pas=(0, 0))


def fond():
    """Plancher à lattes, tableau, quille gonflable."""
    X = [TABLEAU, -1.2, 0, .9, 1.5, 1.95, 2.25]
    P = np.array([[(x, s * max(axe(x)[0] - RAYON * .8, .05), SOLE + max(0, axe(x)[1] - .3) * .8) for s in (-1, 1)] for x in X])
    nappe(P, P[..., :2], 'sole', 'sole', (0, 0, 1), (1, 1), densite=1.2)
    # Quille et fond en V, sous les boudins.
    F = []
    for x in [TABLEAU, -1.2, 0, .9, 1.5, 1.95, 2.3, 2.5]:
        y, z = axe(x)
        k = float(np.interp(x, [TABLEAU, .5, 2.5], [-.30, -.27, z - .16]))
        F.append([(x, 0, k), (x, .12, k + .03), (x, y * .6, (k + z - RAYON) / 2 + .02), (x, y, z - RAYON * .98)])
    F = np.array(F)
    nappe(F, np.stack([F[..., 0], F[..., 1]], 2), 'fond', 'fond', np.array([(f[0][0], 0, .6) for f in F]), (1, 1), miroir=True, densite=.4)
    bloc(TABLEAU - .05, TABLEAU, -.76, .76, -.22, .5, 'tableau', densite=1.2)
    for s in (-1, 1):                                       # goussets du tableau
        poutre((TABLEAU, s * .5, .15), (TABLEAU + .3, s * .5, .15), .04, .1, 'tableau', pas=(0, 0))
        poutre((TABLEAU, s * .5, .42), (TABLEAU + .26, s * .5, .17), .04, .05, 'tableau', pas=(0, 0))


def bord_du_canot():
    # Moteur et sa barre franche, réservoirs souples sanglés, sacs étanches, coffre, bout d'étrave.
    hors_bord(TABLEAU - .22, 0, .66, .82)
    barre((TABLEAU - .05, .04, .88), (TABLEAU + .55, .12, .95), .022, 'noire', 6); barre((TABLEAU + .5, .115, .945), (TABLEAU + .68, .14, .965), .03, 'liston', 8)
    for y in (-.4, .4):
        peau([anneau(x, y, w, w, SOLE, SOLE + h, 2.8, 12) for x, w, h in ((-1.95, 0, .1), (-1.93, .16, .17), (-1.7, .21, .25), (-1.45, .2, .24), (-1.24, .15, .16), (-1.22, 0, .1))],
             'reservoir', 'reservoir', (1, 2))
        barre((-1.62, y - .22, SOLE + .02), (-1.62, y - .1, SOLE + .26), .012, 'liston'); barre((-1.62, y - .1, SOLE + .26), (-1.62, y + .1, SOLE + .26), .012, 'liston')
        barre((-1.62, y + .1, SOLE + .26), (-1.62, y + .22, SOLE + .02), .012, 'liston')
        tuyau([(-1.95, y, SOLE + .12), (-2.04, y * .7, SOLE + .3), (-2.12, y * .3, .6)], .012, 'noire', 4)
    for x, y, k in ((.95, .3, 1.0), (1.2, -.28, .9), (1.62, .1, .75)):
        z = SOLE + max(0, x - 1.4) * .15
        peau([anneau(x + u * k, y, w * k, w * k, z, z + h * k, 2.3, 12) for u, w, h in ((-.3, 0, .1), (-.28, .13, .24), (-.05, .16, .3), (.2, .14, .27), (.28, .06, .16), (.3, 0, .1))],
             'sac', 'sac', (1, 2))
        for u in (-.12, .1):
            barre((x + u * k, y - .15 * k, z + .1), (x + u * k, y, z + .305 * k), .012, 'liston'); barre((x + u * k, y, z + .305 * k), (x + u * k, y + .15 * k, z + .1), .012, 'liston')
    tuyau([(2.92, 0, .62), (2.84, .01, .79), (2.64, .02, .875), (2.44, .03, .80), (2.3, .04, .55), (2.16, .1, .3), (2.0, .3, .27), (1.85, .1, .24)], .013, 'filiere', 5)
    boule((2.9, 0, .6), .04, 'liston', 8, (1, 2), -.5)
    for x, y in ((.2, .62), (.2, -.62), (-.7, .62), (-.7, -.62)):       # anneaux d'arrimage du plancher
        barre((x - .05, y, SOLE + .012), (x + .05, y, SOLE + .012), .014, 'galva', 5)


# ---------------------------------------------------------------------------
# Peinture.

def peindre_boudin(q, flou):
    s, a, c = q.T
    t = Toile(len(q), TOILE_NOIRE, flou)
    p = np.stack([s, a * RAYON, c], 1)
    t.eclat(.07 * bruit(p * 1.3, 2101) + .05 * bruit(p * 9.0, 2102))
    for b in (.78, 2.35, 3.9, 5.05):                        # cloisons, collées d'une bande
        t.pose(np.abs(s - b) - .045, TOILE_NOIRE * .8); t.trait(np.abs(s - b) - .045, NOIR, l=.004, force=.5)
    t.trait(a - 2.6, NOIR, l=.006 / RAYON, force=.4); t.trait(a + 1.1, NOIR, l=.006 / RAYON, force=.4)
    # Renfort antidérapant sur le dessus, valves.
    d = np.maximum(np.abs(a + .1) - .55, np.maximum(1.0 - s, s - 4.6) / RAYON) * RAYON
    t.pose(d, TOILE_NOIRE * .74); t.trait(d, NOIR, l=.004, force=.5)
    t.eclat(np.where(d < 0, .10 * bruit(p * 45.0, 2103), 0))
    for b in (1.5, 3.1, 4.75):
        r = np.hypot(s - b, (a + .85) * RAYON)
        t.pose(r - .032, NOIR); t.pose(r - .018, CLAIR * .5)
    # Sel et frottement le long de l'eau.
    k = np.clip((np.abs(a) - 1.5) * .8, 0, 1) * np.clip(.35 + .6 * bruit(p * (.8, 5, 1), 2104), 0, 1)
    t.c += (np.array((112, 116, 114), np.float32) / 255 - t.c) * (.35 * k)[:, None].astype(np.float32)
    return t.c


def peindre_sole(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), np.array((74, 77, 78)) / 255, flou)
    t.eclat(.08 * bruit(q * 1.6, 2111) + .10 * bruit(q * 38.0, 2112))
    for a in (-1.35, -.45, .45, 1.35):
        t.trait(x - a, NOIR, l=.008, force=.8)
    t.trait(y, JOINT, l=.006, force=.5)
    k = np.clip(.8 - np.abs(y) * 1.6, 0, 1) * np.clip(.4 + bruit(q * 1.1, 2113), 0, 1)
    t.c += (np.array((118, 112, 98), np.float32) / 255 - t.c) * (.3 * k)[:, None].astype(np.float32)
    return t.c


def pneumatique():
    boudins(); fond(); bord_du_canot()
    g = 2121
    return {
        **peintres_de_bord(g), 'boudin-peint': peindre_boudin, 'sole': peindre_sole, 'fond': gris(TOILE_NOIRE * .8, g + 1, 1.4),
        'tableau': gris(np.array((92, 96, 92)) / 255, g + 2, 1.5), 'liston': gris(NOIR * 1.1, g + 3, 1.4), 'filiere': gris(np.array((88, 90, 74)) / 255, g + 4, 1.6),
        'aviron': gris(np.array((56, 58, 58)) / 255, g + 5), 'moteur': gris(np.array((46, 48, 51)) / 255, g + 6, 1.4), 'galva': gris(np.array((150, 154, 156)) / 255, g + 7),
        'reservoir': gris(np.array((66, 70, 56)) / 255, g + 8, 1.8), 'sac': gris(np.array((78, 80, 62)) / 255, g + 9, 2.0),
    }

# Voilier de croisière de 11 m (E-01) et son épave démâtée : construction et peinture (voir flotte.py et civils.py).
# Au port ou au mouillage : grand-voile ferlée sur la bôme, génois enroulé. Nom et immatriculation inventés, sans marque.
#
# Gabarit : 11 m de long, 3,7 m de large, 1,9 m de tirant d'eau, mât de 15 m ; formes relevées sur des photographies de
# croiseurs de série (approchées, à vérifier).
import math
import numpy as np

from coques import *

MARINE = np.array((34, 46, 82)) / 255
COQUE = np.array((224, 225, 221)) / 255
TECK = np.array((150, 118, 82)) / 255

ETRAVE = [(-.75, 3.9), (-.3, 4.95), (0, 5.15), (1.35, 5.5)]
ARRIERE = [(-.55, -3.6), (-.1, -5.05), (0, -5.1), (.45, -5.25), (1.05, -5.45)]
LIVET_Y = [(-5.45, 1.5), (-3.5, 1.72), (-1, 1.84), (1, 1.72), (2.8, 1.24), (4.2, .66), (5.0, .27), (5.5, .004)]
LIVET_Z = [(-5.45, 1.05), (-1, 1.08), (3, 1.2), (5.5, 1.35)]
X = [-5.45, -4.6, -3.7, -2.7, -1.6, -.5, .7, 1.8, 2.8, 3.6, 4.3, 4.85, 5.25, 5.5]
LIGNES = [(LIVET_Y, LIVET_Z),
          ([(-5.25, 1.42), (-3, 1.68), (-.5, 1.72), (1.4, 1.5), (3, .95), (4.3, .42), (5.28, .004)], .45),
          ([(-5.1, 1.1), (-3, 1.48), (-.5, 1.52), (1.4, 1.22), (3, .68), (4.3, .22), (5.15, .004)], 0.0),
          ([(-4.6, .4), (-2.5, 1.0), (-.3, 1.05), (1.5, .7), (3, .3), (4.6, .004)], -.32),
          ([(-3.6, .04), (3.9, .004)], [(-3.6, -.35), (-.5, -.66), (3.9, -.55)])]
FOND, ASSISE, HILOIRE = .45, .88, 1.38                      # fond du cockpit, bancs, hiloires
COCKPIT, DESCENTE = -5.32, -1.25
MAT = .95

livet = lambda x: float(lire(LIVET_Y, x))
rouf_z = lambda x: float(np.interp(x, (-1.3, .8, 3.3), (1.6, 1.58, 1.34)))


def coque_et_pont():
    c = Coque(ETRAVE, ARRIERE, LIGNES, X, [(1, 1.15), (0, 1), (1, 1), (1, 1)])
    c.flancs([(0, 1), (1, 2)], (2, 1)); c.carene(2, .5); c.tableau(1)
    c.pont(DESCENTE, 5.45, 'pont')
    n = len(NAPPES)
    # Passavants de part et d'autre du cockpit, puis tableau ouvert sur la jupe.
    xs = [-5.45, -4.4, -3.4, -2.3, DESCENTE]
    P = np.array([[(x, .98, float(lire(LIVET_Z, x))), (x, livet(x), float(lire(LIVET_Z, x)))] for x in xs])
    nappe(P, P[..., :2], 'passavant', 'pont', (0, 0, 1))
    P = np.array([[(-5.25, .62, FOND), (-5.25, 1.42, FOND)], [(-5.33, .62, .7), (-5.33, 1.47, .7)], [(-5.45, .62, 1.05), (-5.45, 1.5, 1.05)]])
    nappe(P, P[..., 1:], 'aile', 'tableau', (-1, 0, 0))
    quad((-5.45, .98, 1.05), (-5.45, .62, 1.05), (-5.2, .62, 1.05), (-5.2, .98, 1.05), (0, 0, 1), 'pont', densite=.8)
    quad((-5.3, .62, FOND), (-5.2, .62, FOND), (-5.2, .62, 1.05), (-5.45, .62, 1.05), (0, -1, 0), 'gelcoat', densite=.8)
    quad((-5.2, .62, FOND), (-5.2, .98, FOND), (-5.2, .98, 1.05), (-5.2, .62, 1.05), (1, 0, 0), 'gelcoat', densite=.8)
    # Bancs et hiloires.
    quad((-4.35, .5, ASSISE), (DESCENTE, .5, ASSISE), (DESCENTE, .98, ASSISE), (-4.35, .98, ASSISE), (0, 0, 1), 'teck')
    quad((-4.35, .5, FOND), (DESCENTE, .5, FOND), (DESCENTE, .5, ASSISE), (-4.35, .5, ASSISE), (0, -1, 0), 'gelcoat')
    quad((-4.35, .5, FOND), (-4.35, .98, FOND), (-4.35, .98, ASSISE), (-4.35, .5, ASSISE), (-1, 0, 0), 'gelcoat')
    quad((-5.2, .98, FOND), (-4.35, .98, FOND), (-4.35, .98, 1.05), (-5.2, .98, 1.05), (0, -1, 0), 'gelcoat')
    quad((-4.35, .98, ASSISE), (DESCENTE, .98, ASSISE), (DESCENTE, .98, 1.1), (-4.35, .98, 1.1), (0, -1, 0), 'gelcoat')
    volume([contour_en(-4.4, DESCENTE + .1, .98, 1.3, 1.05), [(-4.1, 1.0, HILOIRE - .12), (DESCENTE + .1, 1.0, HILOIRE + .1), (DESCENTE + .1, 1.2, HILOIRE + .1), (-4.1, 1.2, HILOIRE - .12)]], 'gelcoat', 'gelcoat')
    for x in (-1.75, -2.75):                         # winchs
        barre((x, 1.1, HILOIRE - .02), (x, 1.1, HILOIRE + .2), .09, 'inox', 12, pas=(1, 3), r2=.065)
    barre((-4.6, 1.35, 1.05), (-4.6, 1.35, 1.14), .03, 'inox', 6); barre((-4.75, 1.32, 1.15), (-4.45, 1.36, 1.15), .025, 'inox', 6)
    barre((3.9, .62, 1.2), (3.9, .62, 1.31), .025, 'inox', 6); barre((3.75, .66, 1.32), (4.05, .58, 1.32), .022, 'inox', 6)
    tuyau([(x, livet(x) - .02, float(lire(LIVET_Z, x)) + .03) for x in np.linspace(-5.4, 5.35, 14)], .028, 'inox', 4, (1, 2))      # rail de fargue
    symetriser(n)
    quad((COCKPIT, -.98, FOND), (DESCENTE, -.98, FOND), (DESCENTE, .98, FOND), (COCKPIT, .98, FOND), (0, 0, 1), 'teck')
    quad((-5.3, -.62, .449), (-5.24, -.62, .449), (-5.24, .62, .449), (-5.3, .62, .449), (0, 0, 1), 'gelcoat', densite=.5)
    # Rouf à vitres fumées, cloison de descente, panneaux de pont.
    S = [(-1.25, 1.3, 1.02), (.2, 1.24, .98), (1.6, 1.0, .74), (2.6, .66, .44), (3.3, .3, .16)]
    P = np.array([[(x, a, float(lire(LIVET_Z, x)) - .01), (x, b + .05, rouf_z(x) - .06), (x, b - .03, rouf_z(x))] for x, a, b in S])
    n = len(NAPPES)
    nappe(P, np.stack([P[..., 0], cumul([.42, .1])[None] * np.ones((5, 1))], 2), 'flanc-rouf', 'flanc-rouf', np.stack([P[:, 0, 0] - .6, 0 * P[:, 0, 0], 0 * P[:, 0, 0] + .9], 1))
    symetriser(n)
    T = P[:, 2]
    nappe(np.stack([T * (1, -1, 1), T * (1, 0, 1) + (0, 0, .05), T], 1), np.stack([T[:, :2] * (1, -1), T[:, :2] * (1, 0), T[:, :2]], 1), 'toit-rouf', 'toit-rouf', (0, 0, 1))
    A = P[-1]                                       # nez du rouf, en pente jusqu'au pont
    A = np.concatenate([A * (1, -1, 1), T[-1:] * (1, 0, 1) + (0, 0, .05), A[::-1]])
    N = np.stack([A, np.linspace((3.42, -.24, 1.22), (3.42, .24, 1.22), 7)], 1)
    nappe(N, N[..., 1:] + N[..., :1] * (0, -1), 'nez-rouf', 'gelcoat', (1, 0, .4))
    nappe([[(-1.25, -1.0, FOND), (-1.25, 1.0, FOND)], [(-1.25, -1.3, 1.02), (-1.25, 1.3, 1.02)], [(-1.25, -.98, 1.6), (-1.25, .98, 1.6)]],
          [[(-1, .45), (1, .45)], [(-1.3, 1.02), (1.3, 1.02)], [(-.98, 1.6), (.98, 1.6)]], 'descente', 'descente', (-1, 0, 0), q=np.array([[(-1, .45, 0), (1, .45, 0)], [(-1.3, 1.02, 0), (1.3, 1.02, 0)], [(-.98, 1.6, 0), (.98, 1.6, 0)]]))
    bloc(-1.2, -.3, -.36, .36, 1.6, 1.7, 'gelcoat', densite=.8)
    for x, w in ((1.75, .27), (4.0, .26)):
        z = rouf_z(x) + .03 if x < 3.3 else float(lire(LIVET_Z, x))
        bloc(x - w, x + w, -w, w, z - .04, z + .05, 'inox', 'hublot-pont', densite=.8)
    for s in (-1, 1):                               # mains courantes du rouf
        L = [(x, s * w, rouf_z(x) + .07) for x, w in ((-.2, .78), (.7, .72), (1.6, .55))]
        tuyau(L, .018, 'inox', 4)
        for p in L:
            barre(p, np.array(p) - (0, 0, .08), .015, 'inox')
    return c


def appendices():
    """Voile de quille à bulbe, safran, embase d'hélice."""
    prof = lambda x0, x1, e, z: [(x0, 0, z), (x0 + (x1 - x0) * .45, -e, z), (x0 + (x1 - x0) * .8, -e * .9, z), (x1, 0, z), (x0 + (x1 - x0) * .8, e * .9, z), (x0 + (x1 - x0) * .45, e, z)]
    volume([prof(-.75, 1.05, .1, -.55), prof(-.7, .75, .08, -1.7)], 'carene', densite=.5)
    peau([anneau(x, 0, w, w, -1.74 - w * .75, -1.74 + w * .7, 2.2, 10) for x, w in ((-1.3, .01), (-1.0, .1), (-.3, .19), (.4, .21), (.8, .13), (.95, .01))], 'bulbe', 'carene', (1, 2), densite=.5)
    volume([prof(-4.62, -4.1, .05, -.3), prof(-4.6, -4.25, .035, -1.55)], 'carene', densite=.5, dessous='carene')
    volume([prof(-2.6, -2.25, .05, -.5), prof(-2.6, -2.3, .05, -.95)], 'carene', densite=.3, dessous='carene', pas=(0, 0))
    barre((-2.75, 0, -.85), (-2.3, 0, -.85), .06, 'bronze', 8)
    for k in range(3):
        a = 2 * math.pi * k / 3
        quad((-2.7, .05 * math.cos(a), -.85 + .05 * math.sin(a)), (-2.66, .2 * math.cos(a - .3), -.85 + .2 * math.sin(a - .3)), (-2.7, .22 * math.cos(a), -.85 + .22 * math.sin(a)),
             (-2.74, .2 * math.cos(a + .3), -.85 + .2 * math.sin(a + .3)), (-1, 0, 0), 'bronze', (0, 0), plan='pale-voilier')


def balcons(entier):
    z = lambda x: float(lire(LIVET_Z, x))
    p = lambda x, h, r=.08: np.array([x, livet(x) - r, z(x) + h])
    m = np.array([1, -1, 1])
    H = .62
    for s in (1, m):
        # Balcon avant, chandeliers et filières, balcons arrière.
        av = [p(3.9, H), p(4.6, H + .02), np.array([5.35, .2, z(5.4) + H + .04])]
        tuyau([a * s for a in av], .016, 'inox', 5)
        for a in (3.9, 4.6, 5.2):
            barre(p(a, 0) * s, (p(a, H) if a < 5 else av[-1]) * s, .015, 'inox', 4)
        ch = [p(a, H) for a in (-3.6, -2.1, -.6, .9, 2.4)]
        for k, a in enumerate((-3.6, -2.1, -.6, .9, 2.4)):
            if entier or k not in (2, 3):
                barre(p(a, 0) * s, p(a, H) * s, .014, 'inox', 4)
        if entier:
            for h in (.52, 1.0):
                tuyau([(np.array([*q[:2], q[2] - H * (1 - h)])) * s for q in (p(-3.9, H), *ch, p(3.9, H))], .006, 'inox', 3)
        ar = [p(-3.9, H), p(-4.7, H), np.array([-5.32, 1.36, 1.05 + H]), np.array([-5.38, .68, 1.05 + H])]
        tuyau([a * s for a in ar], .016, 'inox', 5); tuyau([(a - (0, 0, .3)) * s for a in ar], .012, 'inox', 4)
        for a in ar:
            barre(np.array([a[0], a[1], 1.05]) * s, a * s, .015, 'inox', 4)
    for s in (-1, 1):                               # pontet entre les bords du balcon avant
        barre((5.35, s * .2, z(5.4) + H + .04), (5.48, 0, z(5.4) + H + .04), .016, 'inox', 5)
    # Ancre dans son davier, guindeau.
    poutre((5.2, 0, z(5.2) + .05), (5.72, 0, z(5.5) + .05), .14, .06, 'inox'); poutre((5.0, 0, z(5) + .1), (5.72, 0, z(5.5) + .07), .04, .05, 'galva')
    poutre((5.7, 0, z(5.5) + .06), (5.52, 0, z(5.5) - .22), .2, .05, 'galva'); barre((4.6, 0, z(4.6)), (4.6, 0, z(4.6) + .16), .09, 'inox', 10, r2=.07)
    # Barre à roue et pupitre.
    x = -4.0
    volume([contour(x - .1, x + .14, .13, FOND), contour(x - .06, x + .16, .1, 1.35)], 'gelcoat', 'noir')
    t = np.linspace(0, 2 * math.pi, 21)
    o = np.array([x - .22, 0, 1.25])
    tuyau([o + (0, .46 * math.cos(a), .46 * math.sin(a)) for a in t], .016, 'noir', 5, (2, 2), 'roue', False)
    for a in np.arange(6) * math.pi / 3:
        barre(o, o + (0, .46 * math.cos(a), .46 * math.sin(a)), .008, 'inox')
    barre(o, o + (.2, 0, 0), .035, 'inox', 6)
    poutre((-3.6, 0, 1.12), (-2.3, 0, 1.12), .34, .05, 'teck'); bloc(-3.5, -2.4, -.05, .05, FOND, 1.1, 'gelcoat', densite=.6)


def toile_de(arcs, sorte, plan):
    """Toile tendue sur des arceaux : `arcs` = [(x, avance du sommet, demi-largeur, bas, haut)] ; les deux faces."""
    a = np.linspace(0, math.pi, 13)
    P = np.array([[(x + dx * math.sin(b) ** .8, w * np.sign(math.cos(b)) * abs(math.cos(b)) ** .62, z0 + (z1 - z0) * math.sin(b) ** .55) for b in a] for x, dx, w, z0, z1 in arcs])
    v = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
    u = cumul(np.linalg.norm(np.diff(P[:, 6], axis=0), axis=1))
    uv = np.stack([np.repeat(u[:, None], 13, 1), v - v[:, -1:] / 2], 2)
    c = np.array([[x, 0, z0] for x, _, w, z0, z1 in arcs])
    q = np.concatenate([uv, np.zeros(uv.shape[:2] + (1,))], 2)
    nappe(P, uv, plan, sorte, c, (1, 2), q=q)
    nappe(P - (0, 0, .015), uv, plan, sorte, c, (0, 0), q=q); inverser(1)
    return P


def capote():
    P = toile_de([(-.42, 0, 1.02, 1.6, 1.62), (-.75, 0, 1.06, 1.5, 2.12), (-1.45, 0, 1.08, 1.45, 2.2)], 'capote', 'capote')
    tuyau(P[2], .014, 'inox', 4)
    P = toile_de([(-3.35, 0, 1.2, 2.45, 2.6), (-4.0, 0, 1.22, 2.45, 2.72), (-4.75, 0, 1.2, 2.42, 2.58)], 'bimini', 'bimini')
    for s in (-1, 1):
        for x in (-3.35, -4.0, -4.75):
            barre((x, s * 1.2, 2.45), (-4.05, s * 1.42, 1.1), .013, 'inox', 4)


def greement(entier):
    if not entier:                                  # mât brisé à hauteur d'homme, tombé en travers du pont
        barre((MAT, 0, 1.5), (MAT + .03, .02, 3.1), .085, 'alu', 10, pas=(1, 3))
        a, b = np.array([MAT - .1, .15, 2.9]), np.array([-4.9, 3.6, .75])
        barre(a, b, .085, 'alu', 10, pas=(1, 3), r2=.07)
        d = (b - a) / np.linalg.norm(b - a)
        barre(a + d * 3.2 + (0, 0, -.5), a + d * 3.2 + (.3, .2, .75), .022, 'alu', 4)
        for s, q in ((1, .8), (-1, .55)):
            tuyau([(MAT - .15, s * 1.68, 1.12), (0 - q, s * 1.5 + .4, 1.5 + .2 * s), a + d * (3.2 + s)], .008, 'inox', 3)
        barre((MAT - .15, -.1, 2.35), (-2.9, -.75, 1.35), .06, 'alu', 8, pas=(1, 3))
        return
    haut = 16.2
    barre((MAT, 0, 1.5), (MAT - .1, 0, haut), .105, 'alu', 10, pas=(1, 2), r2=.07)
    g = lambda z: MAT - .1 * (z - 1.5) / (haut - 1.5)
    for z, l in ((6.4, 1.12), (11.0, .85)):
        for s in (-1, 1):
            barre((g(z), 0, z), (g(z) - .22, s * l, z + .06), .035, 'alu', 5, pas=(1, 2), r2=.02)
    for s in (-1, 1):                               # haubans, bas-haubans, pataras
        cadene = (MAT - .25, s * 1.7, 1.1)
        L = [cadene, (g(6.4) - .22, s * 1.12, 6.46), (g(11) - .22, s * .85, 11.06), (g(15.2), s * .04, 15.2)]
        for a, b in zip(L, L[1:]):
            barre(a, b, .009, 'inox')
        barre((MAT - .4, s * 1.66, 1.1), (g(6.3), s * .05, 6.3), .008, 'inox'); barre(L[1], (g(10.9), s * .04, 10.9), .007, 'inox')
        barre((-5.35, s * 1.2, 1.05), (-3.7, 0, 5.2), .007, 'inox')
    barre((-3.7, 0, 5.2), (g(16.1) - .12, 0, 16.1), .008, 'inox')
    a, b = np.array([5.35, 0, 1.6]), np.array([g(15.4) + .08, 0, 15.4])        # étai, génois enroulé et sa bande anti-UV
    barre((5.4, 0, 1.35), a, .015, 'inox', 4); barre(a, a + (b - a) * .012, .1, 'noir', 10)
    t = np.linspace(.015, .95, 12)
    tuyau([a + (b - a) * k for k in t], .075, 'genois', 8, (3, 2), 'genois')
    barre(a + (b - a) * .95, b, .012, 'inox')
    # Bôme, grand-voile ferlée dans sa housse, balancine et hale-bas.
    p, q = np.array([MAT - .12, 0, 2.62]), np.array([-3.35, 0, 2.78])
    barre(p, q, .065, 'alu', 8, pas=(1, 2))
    A = []
    for k, h, w in ((0, .62, .1), (.06, .66, .15), (.3, .44, .15), (.65, .32, .13), (.95, .22, .09), (1, .16, .02)):
        c = p + (q - p) * k
        A.append(anneau(c[0], 0, w, w, c[2] - .03, c[2] + h, 1.8, 10, zc=c[2] + .1))
    peau(A, 'housse', 'housse', (1, 2))
    barre(q, (g(16) - .1, 0, 16.0), .006, 'inox'); barre(p + (-1.2, 0, -.02), (MAT - .1, 0, 1.75), .03, 'alu', 6)
    tuyau([(-1.9, 0, 2.66), (-1.6, .1, 1.8), (-1.2, .3, 1.72)], .012, 'cordage', 3, plan='bout'); tuyau([(-2.0, 0, 2.66), (-1.7, -.1, 1.9), (-1.2, -.3, 1.72)], .012, 'cordage', 3, plan='bout')
    for s in (-1, 1):                               # lazy-jacks
        for k in (.35, .75):
            barre(p + (q - p) * k + (0, s * .1, .2), (g(8.5), s * .06, 8.5), .005, 'inox')
    # Tête de mât : feu, girouette, antenne ; radar et réflecteur.
    barre((g(16.2), 0, 16.2), (g(16.2), 0, 16.36), .05, 'clair', 8); fouet(g(16.2) - .1, .05, 15.9, 1.1, 0, .008)
    barre((g(16.2), -.06, 16.2), (g(16.2) + .45, -.06, 16.4), .008, 'noire'); barre((g(16.2) + .45, -.06, 16.3), (g(16.2) + .45, -.06, 16.6), .008, 'noire')
    barre((g(9) + .1, 0, 9.0), (g(9) + .38, 0, 9.0), .03, 'alu', 5); barre((g(9) + .36, 0, 8.98), (g(9) + .36, 0, 9.16), .24, 'clair', 14, pas=(1, 3), r2=.2)
    barre((g(12), .3, 12.6), (g(12), .3, 13.1), .05, 'clair', 8)
    tuyau([(g(z) + .1, .03, z) for z in (2.0, 9.0, 16.0)], .008, 'cordage', 3, plan='bout'); tuyau([(g(z) - .1, .04, z) for z in (2.0, 9.0, 16.0)], .008, 'cordage', 3, plan='bout')
    a = np.array([-5.4, 1.2, 1.7])
    barre(a, a + (-.25, 0, 1.15), .014, 'alu', 4); pavillon(a, a + (-.25, 0, 1.15), .65)


def greement_de_pont(entier):
    if not entier:
        return
    for s in (-1, 1):                               # pare-battages
        for x in (-3.0, -1.0, 1.2):
            y, z = livet(x), float(lire(LIVET_Z, x))
            L = [(0, .01), (.04, .07), (.12, .105), (.48, .105), (.56, .07), (.6, .01)]
            t = np.linspace(0, 2 * math.pi, 11)
            P = np.array([[(x + w * math.cos(a), s * (y + .1) + w * math.sin(a), z - .82 + h) for a in t] for h, w in L])
            nappe(P, [[(a * .1, h * 1.4) for a in t] for h, _ in L], 'pare-battage', 'pare-battage', np.repeat([[x, s * (y + .1), z - .5]], 6, 0), (1, 2))
            barre((x, s * (y + .1), z - .22), (x, s * (y - .06), z + .3), .008, 'cordage')
    c = np.array([-5.3, -1.18, 1.42])               # bouée fer à cheval
    t = np.linspace(-2.3, 2.3, 9)
    tuyau([c + (-.04, .24 * math.sin(a), .24 * math.cos(a) * 1.15) for a in t], .055, 'fer-a-cheval', 6)


# ---------------------------------------------------------------------------
# Peinture.


def decor(t, x, y, z, cote):
    l = lire(LIVET_Z, x)
    t.pose(np.abs(z - l + .16) - .022, MARINE)
    t.pose(np.abs(z - .14 - .012 * np.clip(x, 0, 6)) - .035, MARINE)
    for a, b in ((2.0, 2.75), (.55, 1.3), (-2.9, -2.4)):       # hublots de coque
        d = boite(x, z, a, b, .62, .82, .05)
        t.pose(d - .02, CLAIR * .9); t.pose(d, VITRE)
        t.c += (np.array((120, 146, 160), np.float32) / 255 - t.c) * (.3 * np.clip(.5 - d / t.flou, 0, 1) * np.clip((z - .62) / .2, 0, 1))[:, None].astype(np.float32)
    inscrire(t, cote, 'STERENN', .17, x, z, -4.0, .62, MARINE, flou=.004, points=60)
    inscrire(t, cote, 'BR E47218', .15, x, z, 4.1, .82, NOIR * 1.2, flou=.004, points=60)
    t.pose(np.hypot(x + 3.6, z - .32) - .035, SOMBRE); t.pose(np.hypot(x - .2, z - .3) - .03, SOMBRE)
    t.eclat(-.1 * np.exp(-((x + 3.6) / .05) ** 2) * np.clip((.32 - z) * 8, 0, 1))


def peindre_teck(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), TECK, flou)
    j = np.floor(y / .055)
    h = np.sin(j * 57.3 + np.floor(x / 1.3 + .43 * j) * 113.7) * 43758.5453
    t.eclat((h - np.floor(h) - .5) * .14 + .05 * bruit(q * (4, 40, 1), 1903))
    t.trait((y / .055 - np.round(y / .055)) * .055, NOIR, l=.007, force=.6)
    return t.c


def peindre_plat(q, flou):
    """Pont en gelcoat, plages antidérapantes gris clair."""
    x, y, _ = q.T
    t = Toile(len(q), COQUE * .97, flou)
    b = np.interp(x, *zip(*LIVET_Y))
    d = np.maximum(np.abs((x / 1.15 + .5) % 1 - .5) * 1.15 * -1 + .06, np.abs(y) - b + .14)
    t.pose(d, np.array((188, 190, 188)) / 255, .8)
    t.eclat(.04 * bruit(q * 1.2, 1905) + .025 * bruit(q * 14, 1906))
    return t.c


def peindre_flanc_rouf(q, flou):
    x, y, z = q.T
    t = Toile(len(q), COQUE, flou)
    m = np.interp(x, (-1.3, .8, 3.3), (1.33, 1.34, 1.27))
    d = poly(x, z - m, [(-.95, -.12), (1.95, -.06), (2.25, -.01), (1.7, .07), (-.75, .13)])
    t.pose(d - .015, NOIR, .7); t.pose(d, VITRE * .9)
    t.c += (np.array((110, 136, 152), np.float32) / 255 - t.c) * (.3 * np.clip(.5 - d / flou, 0, 1) * np.clip((z - m + .1) / .2, 0, 1) ** 2)[:, None].astype(np.float32)
    t.trait(x - .55, NOIR, l=.02, force=.8)
    return t.c


def peindre_descente(q, flou):
    y, z, _ = q.T
    t = Toile(len(q), COQUE * .97, flou)
    d = boite(y, z, -.33, .33, .62, 1.72, .04)
    t.pose(d - .03, CLAIR * .8); t.pose(d, np.array((70, 48, 34)) / 255)
    t.trait(np.where(d < 0, (z / .3 - np.round(z / .3)) * .3, 9.0), NOIR, l=.01, force=.7)
    for s in (-1, 1):
        for h in (1.32,):
            c = np.hypot(y - s * .62, z - h)
            t.pose(c - .07, NOIR); t.trait(c - .06, CLAIR, l=.01, force=.6)
        t.pose(boite(y, z, *sorted((s * .5, s * .9)), .6, .8, .03), VITRE)
    return t.c


def peindre_toile(couleur, graine, fenetre=None):
    def f(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), couleur, flou)
        t.eclat(.07 * bruit(q * (3, 1.2, 1), graine) + .05 * np.sin(v * 9) * bruit(q * 2, graine + 1))
        if fenetre:
            for a, b in fenetre:
                d = boite(u, v, .09, .46, a, b, .06)
                t.pose(d - .02, couleur * .7); t.pose(d, np.array((150, 164, 170)) / 255)
        t.trait((v / .9 - np.round(v / .9)) * .9, NOIR, l=.008, force=.35)
        return t.c
    return f


def peindre_genois(q, flou):
    x, y, z = q.T
    t = Toile(len(q), np.array((224, 222, 212)) / 255, flou)
    a = np.arctan2(y, x - np.interp(z, (1.6, 15.4), (5.35, MAT)))
    t.pose(np.abs(((a / (2 * math.pi) + z / .9) % 1) - .5) * .9 - .27, MARINE)
    t.eclat(.08 * bruit(q * (8, 8, 2), 1911))
    return t.c


def peindre_tableau(q, flou):
    x, y, z = q.T
    t = Toile(len(q), COQUE, flou)
    vieillir(t, q, 1921, .5)
    ecrire(t, 'STERENN', .13, -y, z, .7, .78, MARINE, flou=.004, points=60); ecrire(t, 'BREST', .08, -y, z, .7, .66, MARINE, flou=.004, points=60)
    t.pose(z - .08, MARINE)
    return t.c


def peintres():
    g = 1931
    acier = np.array((184, 188, 191)) / 255
    bande = np.array((52, 62, 92)) / 255
    return {
        **pieces_communes(g), 'mature': gris(BLANC, g + 1), 'carene': peindre_dessous(MARINE * .9, g + 2),
        **{n: peindre_flanc(c, g + 3, COQUE, decor, 30.0, 60.0, noir=.05, rouge=.0, carene=MARINE, rouille=.25, force=.45) for n, c in (('babord', 1), ('tribord', -1))},
        'tableau': peindre_tableau, 'pont': peindre_plat, 'toit-rouf': peindre_plat, 'teck': peindre_teck, 'gelcoat': gris(COQUE * .98, g + 5, .7),
        'flanc-rouf': peindre_flanc_rouf, 'descente': peindre_descente, 'inox': gris(acier, g + 7), 'galva': gris(acier * .8, g + 8), 'alu': gris(acier * 1.02, g + 9, .7),
        'bronze': gris(np.array((150, 118, 62)) / 255, g + 10), 'hublot-pont': gris(VITRE * 1.1, g + 11), 'capote': peindre_toile(bande, g + 12, ((-.95, -.35), (-.3, .3), (.35, .95))),
        'bimini': peindre_toile(bande, g + 14), 'housse': peindre_toile(bande, g + 16), 'genois': peindre_genois, 'cordage': gris(np.array((206, 200, 184)) / 255, g + 18, 2.0),
        'pare-battage': gris(BLANC, g + 19, 1.5), 'fer-a-cheval': gris(np.array((222, 170, 40)) / 255, g + 20, 1.5),
    }


def voilier():
    coque_et_pont(); appendices(); balcons(True); capote(); greement(True); greement_de_pont(True)
    return peintres()


def epave_voilier():
    """Le voilier jeté à la côte, couché sur le flanc et démâté."""
    coque_et_pont(); appendices(); balcons(False); greement(False)
    echouer(38.0, 1.0, .88)
    return naufrage(peintres(), 1960, .22)

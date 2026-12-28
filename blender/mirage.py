# Mirage 2000 : construction et peinture (voir avions.py). Une cellule, deux versions :
# `d` : 2000D biplace d'attaque, quatre bombes guidées laser, nacelle de désignation, deux réservoirs de 2 000 l, MICA ;
# `5f` : 2000-5F monoplace de défense aérienne, six MICA et un réservoir ventral.
#
# Cotes publiques (9,13 m d'envergure, 14,6 et 14,4 m de long) ; celles de détail sont relevées sur un plan trois vues
# et des photographies (approchées, à vérifier). Numéros fictifs.
import math
import numpy as np

from nappes import *
from cellule import *
from bombes import gbu
from missiles import mica
from voilure import Surface, aile, derive

CAISSE_, AVANT, GAUCHE, DROITE, LOGE_AVANT, LOGE_GAUCHE, LOGE_DROITE = range(7)     # pièces
ORIGINE = (7.30, 2.50)
TUYERE = 2.14               # hauteur de l'axe du réacteur
POINTE = {'d': -.10, '5f': .10}     # abscisse de la pointe : le radôme du 2000D est plus long

# ---------------------------------------------------------------------------
# Fuselage.

# Demi-coupes, du ventre au dos : nez rond, poste étroit, puis fuselage rond autour du réacteur.
NEZ = [(0.00, ovale(.012, 1.518, 1.542, 1.53)), (.30, ovale(.090, 1.430, 1.655, 1.535)), (.74, ovale(.190, 1.350, 1.810, 1.560)), (1.30, ovale(.300, 1.285, 1.945, 1.590)),
       (1.92, ovale(.385, 1.250, 2.055, 1.630)), (2.46, ovale(.430, 1.245, 2.165, 1.680))]
POSTE = [(3.30, [(0, 1.245), (.23, 1.265), (.39, 1.41), (.460, 1.70), (.455, 1.93), (.40, 2.10), (.30, 2.19), (0, 2.21)]),
         (4.30, [(0, 1.245), (.24, 1.265), (.40, 1.41), (.472, 1.72), (.470, 1.98), (.425, 2.18), (.33, 2.26), (0, 2.28)])]
CORPS = {
    '5f': [(4.86, [(0, 1.25), (.26, 1.265), (.42, 1.41), (.480, 1.74), (.480, 2.02), (.44, 2.25), (.35, 2.38), (0, 2.44)]),
           (5.00, [(0, 1.25), (.27, 1.265), (.43, 1.41), (.490, 1.75), (.495, 2.04), (.46, 2.30), (.36, 2.60), (0, 2.80)]),
           (5.80, [(0, 1.25), (.31, 1.265), (.50, 1.42), (.565, 1.78), (.570, 2.08), (.49, 2.36), (.33, 2.61), (0, 2.745)]),
           (7.40, [(0, 1.25), (.36, 1.27), (.58, 1.46), (.670, 1.82), (.665, 2.12), (.54, 2.40), (.30, 2.605), (0, 2.690)])],
    'd': [(5.00, [(0, 1.25), (.27, 1.265), (.43, 1.41), (.490, 1.75), (.495, 2.04), (.45, 2.26), (.36, 2.36), (0, 2.38)]),
          (5.80, [(0, 1.25), (.31, 1.265), (.50, 1.42), (.565, 1.78), (.570, 2.08), (.49, 2.34), (.36, 2.47), (0, 2.52)]),
          (5.98, [(0, 1.25), (.32, 1.265), (.51, 1.42), (.580, 1.79), (.585, 2.09), (.50, 2.38), (.34, 2.74), (0, 2.950)]),
          (7.40, [(0, 1.25), (.36, 1.27), (.58, 1.46), (.670, 1.82), (.665, 2.12), (.54, 2.42), (.31, 2.68), (0, 2.815)])]}
ARRIERE = [(9.50, [(0, 1.26), (.36, 1.29), (.59, 1.50), (.700, 1.86), (.690, 2.16), (.55, 2.44), (.28, 2.61), (0, 2.668)]),
           (11.0, [(0, 1.32), (.35, 1.35), (.57, 1.55), (.680, 1.90), (.670, 2.18), (.54, 2.46), (.28, 2.62), (0, 2.675)]),
           (12.55, [(0, 1.41), (.34, 1.44), (.55, 1.63), (.650, 1.95), (.645, 2.20), (.52, 2.48), (.28, 2.65), (0, 2.700)]),
           (13.93, ovale(.580, 1.560, 2.720, TUYERE))]

# Verrière : abscisse, demi-largeur et hauteur de sa base, sommet.
VERRIERES = {
    '5f': np.array([(2.50, .03, 2.165, 2.175), (2.70, .17, 2.150, 2.255), (3.00, .255, 2.150, 2.400), (3.35, .325, 2.165, 2.585), (3.64, .360, 2.185, 2.730), (4.05, .385, 2.215, 2.850),
                    (4.50, .390, 2.260, 2.868), (4.92, .378, 2.310, 2.832), (5.04, .360, 2.340, 2.815), (5.14, .28, 2.42, 2.76), (5.18, .10, 2.55, 2.70)]),
    'd': np.array([(2.50, .03, 2.165, 2.175), (2.72, .17, 2.150, 2.260), (3.02, .255, 2.150, 2.410), (3.38, .325, 2.165, 2.600), (3.68, .365, 2.185, 2.760), (4.10, .390, 2.215, 2.905),
                   (4.55, .400, 2.260, 2.985), (5.05, .400, 2.310, 3.060), (5.50, .392, 2.370, 3.060), (5.92, .372, 2.430, 2.995), (6.04, .350, 2.470, 2.970), (6.14, .27, 2.58, 2.91),
                   (6.18, .10, 2.70, 2.84)])}
ARCEAUX = {'5f': (3.60, 5.00), 'd': (3.60, 4.72, 5.98)}
SIEGES = {'5f': ((4.22, 2.70),), 'd': ((4.05, 2.72), (5.30, 2.88))}


def fuselage(v):
    cles = NEZ + POSTE + CORPS[v] + ARRIERE
    # Au loin, une abscisse sur trois : le haut du dos, contre la verrière, doit en être.
    poste = {'5f': [4.3], 'd': [3.8, 4.3, 4.65]}[v]
    s = np.unique(np.round(np.concatenate([[0, .03, .09, .19, .33, .52, .74, 1.0, 1.3, 1.6, 1.92, 2.2, 2.46, 2.75, 3.05, 3.3], poste, [c[0] for c in CORPS[v]],
                                           np.linspace(6.2, 9.5, 8), [10.2, 11.0, 11.8, 12.55, 13.1, 13.55, 13.93]]), 4))
    P = np.array([np.concatenate([np.full((23, 1), x), courbe(c, 23)], axis=1) for x, c in zip(s, stations(cles, s))])
    P[:, [0, -1], 1] = 0.0
    P[..., 0] += POINTE[v] * np.clip((1.92 - P[..., 0]) / 1.92, 0, 1)
    deux_flancs(P, 'corps', 'corps', np.stack([P[:, 0, 0], 0 * s, (P[:, 0, 2] + P[:, -1, 2]) / 2], axis=1), (3, 4))
    V = VERRIERES[v]
    x = np.unique(np.round(np.concatenate([np.linspace(2.50, V[-3, 0], 20), V[:, 0]]), 3))
    w, zb, zh = (pchip(V[:, 0], V[:, k], x) for k in (1, 2, 3))
    a = np.linspace(0, math.pi / 2, 13)
    y = w[:, None] * np.cos(a)[None] ** .86
    z = zb[:, None] - .03 + (zh - zb + .03)[:, None] * np.sin(a)[None] ** .90
    y[:, -1] = 0.0
    deux_flancs(np.stack([np.repeat(x[:, None], 13, 1), y, z], axis=2), 'verriere', 'verriere', np.stack([x, 0 * x, zb - .3], axis=1), (3, 3))


# Entrée d'air gauche et sa gaine, qui se fond dans le fuselage : contour fermé, de l'emplanture basse vers le dehors.
GAINE = [
    (4.82, [(.52, 1.46), (.63, 1.385), (.80, 1.47), (.92, 1.69), (.955, 1.92), (.915, 2.14), (.80, 2.34), (.63, 2.435), (.52, 2.37), (.505, 1.91)]),
    (5.30, [(.47, 1.40), (.65, 1.345), (.83, 1.435), (.945, 1.67), (.975, 1.92), (.93, 2.15), (.80, 2.36), (.62, 2.455), (.47, 2.40), (.455, 1.91)]),
    (5.96, [(.44, 1.35), (.66, 1.310), (.85, 1.410), (.960, 1.66), (.985, 1.92), (.925, 2.16), (.785, 2.37), (.60, 2.465), (.44, 2.42), (.42, 1.91)]),
    (7.40, [(.40, 1.30), (.62, 1.285), (.80, 1.395), (.880, 1.64), (.890, 1.92), (.830, 2.16), (.710, 2.36), (.55, 2.465), (.40, 2.42), (.38, 1.91)]),
    (9.55, [(.36, 1.32), (.52, 1.310), (.65, 1.420), (.710, 1.66), (.715, 1.92), (.670, 2.14), (.570, 2.33), (.45, 2.430), (.36, 2.38), (.34, 1.91)]),
    (11.2, [(.36, 1.44), (.46, 1.430), (.55, 1.530), (.600, 1.70), (.605, 1.92), (.570, 2.09), (.500, 2.24), (.42, 2.310), (.36, 2.28), (.34, 1.91)])]


def reacteur():
    s = np.concatenate([[4.82, 4.88, 5.02, 5.30, 5.62], np.linspace(5.96, 9.55, 8), [10.3, 11.2]])
    A = np.array([np.concatenate([np.full((27, 1), x), courbe(c, 27, True)], axis=1) for x, c in zip(s, stations(GAINE, s))])
    # Lèvre un peu en biseau : le haut avance.
    A[..., 0] -= .10 * np.clip((5.6 - A[..., 0]) / .78, 0, 1) * (A[..., 2] - 1.91) / .5
    peau(A, 'gaine-gauche', 'gaine', (3, 4))
    peau(A * (1, -1, 1), 'gaine-droit', 'gaine', (3, 4))
    c = np.array([0, .70, 1.91])
    dedans = lambda f, r: np.stack([A[0, :, 0] + r, c[1] + (A[0, :, 1] - c[1]) * f, c[2] + (A[0, :, 2] - c[2]) * f], axis=1)
    peau([A[0], dedans(.975, -.010), dedans(.95, .02)], 'levre', 'uni', (0, 0), miroir=True)
    inverser(2)
    peau([dedans(.95, .02), dedans(.90, .50), dedans(.78, 1.10), dedans(0, 1.10)], 'conduit', 'conduit', (3, 4), miroir=True)
    inverser(2)
    # « Souris » : demi-cône mobile de l'entrée d'air, contre le fuselage.
    for k in (1, -1):
        disque((4.12, k * .485, 1.88), 0, [(0, 0), (.035, .10), (.115, .36), (.185, .58), (.235, .76), (.255, .92), (.22, 1.20), (.10, 1.45), (0, 1.5)], 'souris' + ('g' if k > 0 else 'd'), 'souris', 22,
               (2, 4))
    # Moustaches, sur les entrées d'air.
    for k in (1, -1):
        dalle([(5.12, k * .95, 2.10), (6.02, k * .94, 2.10), (6.00, k * 1.10, 2.13), (5.52, k * 1.12, 2.13)], .016, 'moustache', 'uni')
    # Tuyère du M53 : couronne, volets, divergent, chambre.
    f = lambda cles: [anneau(a, 0, r, r, TUYERE - r, TUYERE + r, 2.0, 37) for a, r in cles]
    A = f([(13.90, .585), (13.93, .575), (13.96, .560), (14.10, .556), (14.32, .532), (14.50, .497)])
    peau(A, 'volets', 'volets', (2, 4), q=np.array(A) - (0, 0, TUYERE))
    A = f([(14.50, .497), (14.495, .475), (14.20, .435), (13.85, .400), (13.55, .385), (13.55, 0)])
    peau(A, 'divergent', 'divergent', (1, 4), q=np.array(A) - (0, 0, TUYERE)); inverser(1)
    # Carénages latéraux, dans le prolongement des élevons, et leurs lance-leurres.
    fus = [(9.90, 0, .02), (10.5, .10, .05), (11.4, .17, .075), (12.6, .17, .075), (13.05, .14, .065), (13.26, .12, .06), (13.27, 0, 0)]
    peau([anneau(a, .73, w, w, 1.575 - h, 1.575 + h, 3.0, 14) for a, w, h in fus], 'carenage-lateral', 'uni', (2, 3), miroir=True)
    # Quille et prise d'air du ventre, crosse de barrière.
    peau([anneau(a, 0, w, w, b, h, 2.4, 14) for a, w, b, h in ((11.05, 0, 1.30, 1.36), (11.3, .10, 1.20, 1.42), (11.7, .13, 1.18, 1.46), (12.3, .10, 1.28, 1.50), (12.6, 0, 1.40, 1.48))], 'quille', 'uni', (1, 3))
    tige([(11.9, 0, 1.24), (12.7, 0, 1.33), (13.3, 0, 1.45)], [.030, .026, .028], 'crosse', 'crosse', 7)


# ---------------------------------------------------------------------------
# Voilure et dérive. L'aile est basse, son intrados presque plat ; un apex arrondi rejoint l'entrée d'air.

AILE = Surface([(.55, 5.05, 12.40, 1.565, .030), (.96, 5.14, 12.38, 1.560, .030), (1.07, 5.24, 12.37, 1.558, .030), (1.13, 5.48, 12.365, 1.555, .031), (1.15, 5.93, 12.365, 1.553, .033),
                (2.0, 7.325, 12.31, 1.530, .036), (3.0, 8.965, 12.25, 1.512, .038), (4.27, 11.04, 12.17, 1.492, .046), (4.45, 11.32, 12.158, 1.490, .045), (4.54, 11.62, 12.153, 1.489, .045),
                (4.565, 11.92, 12.15, 1.489, .045)])
DERIVE = Surface([(2.58, 8.60, 13.60, 0, .026), (2.67, 9.05, 13.62, 0, .030), (2.84, 9.90, 13.66, 0, .036), (3.02, 10.36, 13.70, 0, .040), (3.26, 10.80, 13.755, 0, .044), (3.60, 11.31, 13.835, 0, .049),
                  (4.24, 12.20, 13.98, 0, .062), (4.63, 12.74, 14.07, 0, .074), (4.98, 13.23, 14.15, 0, .085), (5.09, 13.40, 14.12, 0, .088), (5.15, 13.60, 13.98, 0, .09)], True)
CHARNIERE = 11.41           # des élevons


def voilure():
    aile(AILE, [.55, .96, 1.03, 1.09, 1.13, 1.15, 1.35, 1.7, 2.1, 2.6, 3.1, 3.6, 4.0, 4.27, 4.4, 4.5], 'aile', 'aile', 15, .004, (4, 4), .02, 'aile-bout')
    for y in (1.62, 2.98, 3.95):    # vérins des élevons, sous l'aile
        z = float(AILE.en(np.array([y]))[2][0])
        peau([anneau(a, y, w, w, z - h, z - .01, 2.2, 10) for a, w, h in ((10.7, 0, .03), (10.85, .035, .09), (11.3, .055, .145), (11.8, .05, .12), (12.2, .02, .06), (12.3, 0, .02))],
             f'verin-{y}', 'uni', (0, 0), miroir=True)
    derive(DERIVE, [2.60, 2.70, 2.80, 2.92, 3.08, 3.28, 3.6, 4.0, 4.4, 4.75, 4.98, 5.08, 5.145], n=15)
    # Parachute de queue, au pied ; détecteurs et antennes au sommet.
    peau([anneau(s, 0, w, w, b, h, 3.0, 16) for s, w, b, h in ((10.2, 0, 2.66, 2.70), (10.5, .07, 2.62, 2.80), (11.0, .115, 2.60, 2.90), (12.0, .13, 2.60, 2.945), (13.7, .13, 2.62, 2.945),
                                                               (14.10, .125, 2.66, 2.94), (14.24, .09, 2.71, 2.90), (14.27, 0, 2.80, 2.82))], 'parachute', 'parachute', (2, 4))
    peau([anneau(s, 0, w, w, 4.49 - h, 4.49 + h, 4.0, 14) for s, w, h in ((13.05, 0, .02), (13.4, .05, .07), (13.9, .075, .10), (14.26, .075, .10), (14.29, .055, .08), (14.29, 0, 0))], 'detecteur-ar', 'fuseau',
         (2, 3))
    peau([anneau(s, 0, w, w, 4.49 - h, 4.49 + h, 4.0, 14) for s, w, h in ((12.33, 0, 0), (12.34, .055, .11), (12.38, .07, .13), (12.50, .07, .13), (12.75, .05, .10), (13.0, 0, .02))], 'detecteur-av', 'fuseau',
         (2, 3))
    for s, z in ((12.12, 4.26), (12.93, 4.84)):
        tige([(s, 0, z), (s + .06, 0, z), (s + .42, 0, z)], [.012, .026, .026], 'fuseau-av', 'fuseau', 7, (0, 0))


def accessoires(v):
    # Perche de ravitaillement, fixe, à droite du pare-brise.
    tige([(2.92, -.27, 1.96), (2.60, -.27, 2.09), (2.30, -.30, 2.30), (1.92, -.34, 2.60), (1.80, -.345, 2.68), (1.66, -.345, 2.715), (1.36, -.345, 2.725)], [.030, .078, .062, .050, .047, .042, .038], 'perche', 'uni')
    tige([(1.40, -.345, 2.724), (1.32, -.345, 2.727), (1.24, -.345, 2.73), (1.19, -.345, 2.73)], [.045, .060, .058, .030], 'perche-bout', 'noir', 10, (1, 3))
    for c in (1, -1):
        tige([(2.62, c * .40, 1.96), (2.58, c * .50, 1.98), (2.44, c * .515, 1.98)], [.016, .014, .008], f'sonde{c}', 'antenne', 6, (0, 0))
        tige([(2.66, c * .425, 1.68), (2.62, c * .52, 1.68), (2.52, c * .53, 1.68)], [.014, .012, .007], f'sonde2{c}', 'antenne', 6, (0, 0))
        # Détecteurs de bout d'aile, dans le bord d'attaque, et feux.
        tige([(10.92, c * 4.36, 1.49), (10.96, c * 4.36, 1.49), (11.10, c * 4.36, 1.49), (11.5, c * 4.36, 1.49)], [.020, .045, .050, .040], f'detecteur-aile{c}', 'fuseau', 8, (1, 3))
        boule(11.46, c * 4.545, 1.49, .030, f'feu{c}', 'feu-gauche' if c > 0 else 'feu-droit', 8)
    haut = {'5f': 2.735, 'd': 2.86}[v]
    lame(6.75, 0, haut - .02, .20, .24, 'lame-dos', ep=.018, fleche=.75)
    lame(3.05, 0, 1.26, .13, .16, 'lame-ventre', bas=True); lame(2.28, 0, 1.26, .10, .10, 'lame-ventre2', bas=True)
    boule(7.9, 0, haut - .11, .06, 'dome-dos', 'antenne', 10)
    if v == '5f':                   # antennes d'identification devant le pare-brise
        for y in (-.075, -.025, .025, .075):
            lame(2.30 + abs(y), y, 2.12, .10, .07, 'antennes-nez', ep=.008)


# ---------------------------------------------------------------------------
# Train : une pièce par jambe.


def trains():
    k = dict(piece=AVANT)
    s, r = 4.47, .19
    jambe_de_train(AVANT, s, 0, r, .115, 1.30, 'avant', diabolo=.10, tire=-.46)
    for y in (.085, -.085):
        tube((s - .10, y, .80), (s - .05, y, .80), .050, .054, 'phare', 'phare', n=12, pas=(0, 0), **k)
    tube((s - .02, 0, .70), (s - .02, 0, .76), .080, .080, 'bague-avant', 'acier', n=12, pas=(0, 0), **k)
    dalle([(4.55, -.20, 1.25), (5.15, -.20, 1.25), (5.12, -.27, .92), (4.60, -.27, .92)], .025, 'trappe-avant', 'trappe', **k)
    dalle([(3.98, .20, 1.25), (4.42, .20, 1.25), (4.40, .25, 1.0), (4.02, .25, 1.0)], .025, 'trappe-avant2', 'trappe', **k)
    for c, piece in ((1, GAUCHE), (-1, DROITE)):
        k = dict(piece=piece)
        s, y, r = 9.45, 1.65, .375
        p = lambda a, b, z: (a, c * b, z)
        jambe_de_train(piece, s, c * y, r, .22, 1.50, 'principal', devers=-.02, tire=-.50)
        tube(p(s + .10, 1.46, .46), p(s + .12, 1.47, 1.0), .018, .018, 'durite', 'gomme', n=5, pas=(0, 0), **k)
        # Trappe de jambe, au dehors, et panneau d'emplanture.
        dalle([p(8.98, 1.70, 1.47), p(9.58, 1.70, 1.47), p(9.52, 1.60 + .20, .82), p(9.06, 1.60 + .20, .72)], .028, 'trappe', 'trappe', **k)
    logement(LOGE_AVANT, 3.98, 5.15, 0, .19, 1.245, 'avant')
    logement(LOGE_GAUCHE, 8.92, 9.95, 1.18, .50, 1.462, 'principal')
    logement(LOGE_DROITE, 8.92, 9.95, -1.18, .50, 1.462, 'principal')


# ---------------------------------------------------------------------------
# Emports.


def pylone(y, s0, s1, haut, bas, nom, ep=.09, fleche=.18, miroir=True):
    """Pylône profilé, de la voilure (ou du ventre) à l'emport."""
    S = Surface([(bas, s0 + fleche, s1 - .10, 0, ep / (s1 - s0)), (haut, s0, s1, 0, ep / (s1 - s0))])
    for c in ((1, -1) if miroir else (1,)):
        derive(S, [bas, (bas + haut) / 2, haut], nom, 'uni', 11, (2, 3), y=c * y, pied=True)


def gbu_repliee():
    """La bombe guidée laser sous l'avion : ses ailes arrière repliées dans leur logement."""
    p = gbu()
    for n in NAPPES:
        if n.plan.startswith('aile'):
            P = np.array(n.P, float)
            r = np.maximum(np.hypot(P[..., 1], P[..., 2]), 1e-6)
            P[..., 1:] *= np.minimum(1, .268 / r)[..., None]
            n.P = P
    return p


def emports_d():
    # Réservoirs de 2 000 l, à dérives.
    x = np.array([0, .02, .08, .22, .50, .95, 1.6, 2.6, 4.0, 4.7, 5.3, 5.75, 6.02, 6.10]) + 6.15
    r = np.array([0, .035, .090, .170, .262, .335, .368, .372, .368, .325, .240, .140, .050, 0])
    y, z = 2.22, 1.00
    A = np.array([anneau(a, y, b, b, z - b, z + b, 2.0, 24) for a, b in zip(x, r)])
    peau(A, 'reservoir', 'reservoir', (2, 4), miroir=True, q=A - (6.15, y, z))
    for a in (35, 145):
        u = np.array([math.cos(math.radians(a)), -math.sin(math.radians(a))])
        L = []
        for d, s0, s1, ep in ((.20, 11.15, 12.05, .05), (.42, 11.55, 12.12, .05), (.52, 11.72, 12.14, .04), (.522, 11.73, 12.14, .0)):
            t, e = profil(9, ep)
            L.append(np.stack([s0 + t * (s1 - s0), y + u[0] * d - u[1] * 0 * t, z + u[1] * d + 0 * t], axis=1))
            L[-1] = np.stack([L[-1], np.stack([0 * t, -u[1] * e, u[0] * e], axis=1) * (s1 - s0)])
        for g in (1, -1):
            P = np.array([b + g * n for b, n in L])
            nappe(P, np.stack([P[..., 0], np.repeat([[.20], [.42], [.52], [.53]], 9, 1)], axis=2), f'ailette-reservoir{a}', 'reservoir-ailette', (0, -u[1] * g, u[0] * g), (1, 8), miroir=True)
    pylone(y, 7.75, 10.70, 1.50, 1.33, 'pylone-reservoir', .10, .30)
    # MICA sous le bout d'aile.
    pylone(3.62, 10.10, 11.55, 1.49, 1.27, 'pylone-mica', .06)
    peau([anneau(s, 3.62, w, w, 1.20, 1.29, 4.0, 10) for s, w in ((9.95, 0), (10.0, .035), (11.75, .045), (11.8, 0))], 'rail-mica', 'uni', (1, 3), miroir=True)
    pe = emport(mica, 'mica-', [(8.95, c * 3.62, 1.12, 0) for c in (1, -1)], 1.2)
    # Deux bombes sous l'axe, sur un adaptateur double, deux aux points arrière.
    peau([anneau(s, 0, w, w, b, 1.28, 4.0, 14) for s, w, b in ((6.15, 0, 1.2), (6.25, .10, 1.10), (6.6, .15, 1.04), (8.6, .15, 1.04), (8.95, .08, 1.12), (9.0, 0, 1.2))], 'adaptateur', 'uni', (1, 3))
    pylone(.60, 8.35, 10.0, 1.42, 1.16, 'pylone-bombe', .08, .10)
    pe.update(emport(gbu_repliee, 'gbu-', [(5.62, .24, .89, 0), (5.62, -.24, .89, 0), (7.75, .74, 1.00, 0), (7.75, -.74, 1.00, 0)], 1.2))
    # Nacelle de désignation laser et caméra thermique, sous l'entrée d'air droite.
    x = np.array([0, .02, .08, .18, .30, .34, .75, 1.6, 2.3, 2.6, 2.8, 2.86]) + 4.75
    r = np.array([0, .06, .115, .155, .170, .178, .178, .178, .170, .140, .085, 0])
    A = np.array([anneau(a, -.76, b, b, .98 - b, .98 + b, 2.0, 20) for a, b in zip(x, r)])
    peau(A, 'nacelle', 'nacelle', (2, 4), q=A - (4.75, -.76, .98))
    S = Surface([(1.10, 5.35, 7.05, 0, .07), (1.40, 5.10, 7.25, 0, .06)])
    derive(S, [1.10, 1.25, 1.40], 'pylone-nacelle', 'uni', 11, (2, 3), y=-.76)
    return pe


def emports_5f():
    x = np.array([0, .02, .08, .22, .50, .90, 1.4, 2.8, 3.5, 4.0, 4.4, 4.62, 4.70]) + 5.55
    r = np.array([0, .03, .075, .145, .220, .272, .290, .290, .258, .190, .105, .040, 0])
    A = np.array([anneau(a, 0, b, b, .86 - b, .86 + b, 2.0, 24) for a, b in zip(x, r)])
    peau(A, 'reservoir', 'reservoir', (2, 4), q=A - (5.55, 0, .86))
    pylone(0, 6.6, 9.2, 1.27, 1.12, 'pylone-reservoir', .12, .20, miroir=False)
    poses = [(s, c * .66, z, 0) for c in (1, -1) for s, z in ((5.05, 1.10), (8.35, 1.13))]
    for s0, s1 in ((6.2, 7.5), (9.5, 10.8)):
        pylone(.66, s0, s1, 1.45, 1.19, f'pylone-{s0}', .07, .06)
    pylone(3.62, 10.10, 11.55, 1.49, 1.27, 'pylone-mica', .06)
    peau([anneau(s, 3.62, w, w, 1.20, 1.29, 4.0, 10) for s, w in ((9.95, 0), (10.0, .035), (11.75, .045), (11.8, 0))], 'rail-mica', 'uni', (1, 3), miroir=True)
    return emport(mica, 'mica-', poses + [(8.95, c * 3.62, 1.12, 0) for c in (1, -1)], 1.2)


# ---------------------------------------------------------------------------
# Peinture.

c_ = lambda *x: np.array(x) / 255
LIVREES = {     # deux tons du dessus, dessous, radôme, marques
    'd': dict(tons=(c_(74, 82, 68), c_(88, 101, 110)), dessous=None, radome=c_(70, 76, 60), marque=c_(28, 32, 34), numero='3-KQ', graine=2901),
    '5f': dict(tons=(c_(134, 149, 160), c_(92, 110, 126)), dessous=c_(150, 163, 172), radome=c_(74, 80, 86), marque=c_(40, 50, 60), numero='2-EV', graine=2911)}


def peindre(v):
    L = LIVREES[v]
    clair, fonce = L['tons']
    marque, graine = L['marque'], L['graine']
    numero, petit = texte(L['numero'], .26, 200), texte(L['numero'], .20, 220)
    armee = texte("ARMÉE DE L'AIR", .10, 300, .003)
    danger, secours = texte('DANGER', .05, 420, .002), texte('SAUVETAGE', .040, 500, .002)
    V = VERRIERES[v]

    def fond(q, dessus=1.0):
        """Deux tons en larges taches, fondus sur quelques centimètres ; le dessous du 2000-5F est clair."""
        o = .5 * np.stack([bruit(q * .7 + k * 13.0, graine + k) for k in range(3)], 1)
        a = bruit((q + o) * np.array((.42, .42, .30)), graine + 5) + .14 * bruit(q * 1.9, graine + 6)
        c = clair + (fonce - clair) * np.clip((a + .02) / .05 + .5, 0, 1)[:, None]
        if L['dessous'] is not None:
            k = np.clip(.5 - np.asarray(dessus) / .05, 0, 1) * np.ones(len(q))
            c = c + (L['dessous'] - c) * k[:, None]
        return c

    def cocarde(t, d, r=.24):
        rond(t, d, r, terne=.10)

    def triangle(t, s, z, x, h, l=.13):
        """Triangle du siège éjectable : rouge, bordé de blanc, pointe en bas."""
        P = lambda k: [(x - l * k, h + l * .62 * k), (x, h - l * 1.05 * k), (x + l * k, h + l * .62 * k)]
        t.pose(poly(s, z, P(1.0)), BLANC_FR * .92, .95); t.pose(poly(s, z, P(.76)), ROUGE_FR, .95); t.pose(poly(s, z, P(.34)), BLANC_FR * .92, .8)

    def corps(q, flou):
        s, y, z = q.T
        a, gauche = np.abs(y), y >= 0
        t = Toile(len(q), clair, flou)
        t.c[:] = fond(q, z - 1.52 + .10 * np.sin(s * 1.3))
        toles(t, s, z, [2.46, 3.05, 4.0, 4.9, 5.6, 6.4, 7.3, 8.2, 9.1, 10.0, 10.9, 11.7, 12.5, 13.3], [1.46, 1.86, 2.18, 2.44], 2921, .5, .020)
        rivets(t, s, z, [2.46, 4.9, 6.4, 8.2, 10.0, 11.7, 13.3], [1.86, 2.44], .08, .005)
        patine(t, q, 2923, (.3, 2, 2), 1.15)
        t.eclat(-.05 * np.clip((1.6 - z) / .35, 0, 1))
        for x0, x1, z0, z1 in ((2.80, 3.25, 1.55, 1.85), (3.55, 4.05, 1.45, 1.70), (5.4, 5.9, 2.50, 2.66), (6.9, 7.4, 2.48, 2.62), (8.6, 9.2, 2.46, 2.60), (10.3, 10.9, 2.20, 2.40), (11.9, 12.4, 1.80, 2.05),
                               (12.7, 13.1, 2.1, 2.32)):
            t.trait(boite(s, z, x0, x1, z0, z1, .03), l=.005, force=.55)
        for x0, x1, z0, z1 in ((5.22, 5.34, 2.44, 2.60), (6.05, 6.35, 2.55, 2.62), (7.6, 7.95, 2.54, 2.60), (12.86, 13.24, 1.92, 2.02), (9.6, 9.9, 2.52, 2.58)):
            d = boite(s, z, x0, x1, z0, z1, .012)
            t.pose(d, NOIR, .9); t.trait(d, l=.005, force=.6)
        # Radôme, plus sombre, au joint net ; pointe métallique.
        x = s - POINTE[v] * np.clip((1.92 - s) / 1.92, 0, 1)
        t.pose(x - 1.94, L['radome']); t.trait(x - 1.94, l=.007, force=.9); t.trait(x - 2.46, l=.006, force=.6)
        t.eclat(np.where(x < 1.94, .05 * bruit(q * np.array((1.0, 9, 9)), 2925), 0)); t.pose(x - .035, METAL * .6)
        # Marques : numéro à l'avant, triangle, consignes.
        ecrire_sur(t, numero, s, z, 2.92, 1.52, gauche, marque, .92, a > .2)
        triangle(t, np.where(a > .2, s, 99.0), z, 3.86, 2.00)
        ecrire_sur(t, secours, s, z, 3.06, 2.04, gauche, JAUNE, .85, a > .2)
        t.pose(np.where(a > .2, poly(s, z, [(3.40, 2.035), (3.48, 2.06), (3.40, 2.085)]), 9.0), JAUNE, .85)
        ecrire_sur(t, armee, s, z, 9.75, 2.14, gauche, marque, .85, a > .3)
        ecrire_sur(t, danger, s, z, 13.02, 1.70, gauche, ROUGE_FR * .9, .85, a > .3)
        # Tôles brûlées autour du réacteur, suie du canon et coulures du ventre.
        k = np.clip((s - 12.75) / .9, 0, 1) * (.7 + .3 * bruit(q * np.array((1.5, 5, 5)), 2927))
        t.c += (c_(92, 88, 84) - t.c) * (k * .55)[:, None]
        t.trait(np.where(s > 13.3, (np.arctan2(z - TUYERE, y) * 9 / math.pi % 1 - .5) * .2, 9.0), l=.005, force=.5)
        t.eclat(-.13 * np.clip(bruit(q * np.array((.5, 12, 12)), 2929), 0, 1) * np.clip((1.55 - z) / .2, 0, 1) * (s > 5) - .16 * np.clip((s - 13.4) / .5, 0, 1))
        return t.c

    def gaine(q, flou):
        s, y, z = q.T
        a, gauche = np.abs(y), y >= 0
        t = Toile(len(q), clair, flou)
        t.c[:] = fond(q, z - 1.52 + .10 * np.sin(s * 1.3))
        toles(t, s, z, [5.62, 6.4, 7.3, 8.2, 9.1, 10.0], [1.55, 1.90, 2.24], 2931, .5, .020)
        rivets(t, s, z, [5.62, 7.3, 9.1], [1.90], .08, .005)
        patine(t, q, 2933, (.3, 2, 2), 1.15)
        dehors = a > .60
        t.trait(np.where(dehors, s - 4.98, 9.0), l=.006, force=.7)
        for x0, x1, z0, z1 in ((5.75, 6.25, 1.62, 1.86), (6.55, 7.15, 1.70, 1.88), (7.5, 8.1, 1.62, 1.84)):
            t.trait(np.where(dehors, boite(s, z, x0, x1, z0, z1, .03), 9.0), l=.005, force=.55)
        t.pose(np.where(dehors, boite(s, z, 6.60, 6.86, 2.18, 2.26, .02), 9.0), NOIR, .85)
        triangle(t, np.where(dehors, s, 99.0), z, 5.30, 1.86, .10)
        ecrire_sur(t, danger, s, z, 5.10, 1.66, gauche, ROUGE_FR * .9, .85, dehors)
        cocarde(t, np.where(a > .45, np.hypot(s - 8.55, (z - 2.10) * 1.04), 9.0), .22)
        t.eclat(-.10 * np.exp(-((s - 4.80) / .05) ** 2) - .08 * np.clip(bruit(q * np.array((.6, 9, 9)), 2935), 0, 1))
        return t.c

    def voilure_(dessus):
        def f(q, flou):
            s, y, z = q.T
            a = np.abs(y)
            ba = AILE.en(a)[0]
            t = Toile(len(q), clair, flou)
            t.c[:] = fond(q, 1.0 if dessus else -1.0)
            toles(t, s, a, [7.2, 8.3, 9.4, 10.4, CHARNIERE], [1.55, 2.29, 2.95, 3.62], 2941 + dessus, .5, .020)
            rivets(t, s, a, [8.3, 9.4, 10.4], [2.29, 3.62], .09, .005)
            patine(t, q, 2943 + dessus, (.35, 1.6, 1), 1.2)
            # Becs, élevons et leur coupure.
            t.trait(np.where(a > 1.2, s - ba - .28 - .10 * (4.5 - a), 9.0), l=.008, force=.9)
            t.trait(np.where(s < ba + .30 + .10 * (4.5 - a), a - 2.75, 9.0), l=.007, force=.8)
            t.trait(np.where(a > .93, s - CHARNIERE, 9.0), NOIR, .013, .85)
            for x in (.93, 2.29):
                t.trait(np.where(s > CHARNIERE, a - x, 9.0), NOIR, .011, .8)
            # Aérofreins : deux tôles et leurs glissières.
            d = poly(s, a, [(8.22, 1.26), (8.22, 1.83), (8.56, 1.83), (8.45, 1.26)])
            t.trait(d, l=.010, force=.95)
            for x in (1.42, 1.66):
                t.pose(np.maximum(np.abs(a - x) - .018, np.abs(s - 8.12) - .11), NOIR, .8)
            # Cocardes, marche des mécaniciens, usure du bord d'attaque.
            cocarde(t, np.hypot(s - 10.45, a - 3.30), .26)
            if dessus:
                t.trait(boite(s, a, 8.8, 11.2, 1.05, 1.62, .06), NOIR, .014, .5)
            else:
                t.trait(boite(s, a, 8.92, 9.95, .70, 1.72, .03), l=.007, force=.8)
                t.eclat(-.14 * np.clip(bruit(q * np.array((.5, 12, 1)), 2947), 0, 1) * (s > 9.4))
            t.eclat(.10 * np.exp(-((s - ba) / .035) ** 2))
            t.eclat(-.10 * np.clip(bruit(np.stack([s * .3, y * 7, 0 * s], 1), 2949), 0, 1) ** 2 * np.clip((s - ba) / 1.5, 0, 1))
            return t.c
        return f

    def derive_(q, flou):
        s, y, z = q.T
        ba = DERIVE.en(z)[0]
        t = Toile(len(q), fonce, flou)
        t.c[:] = fond(q)
        toles(t, s - .72 * (z - 2.7), z, [10.9, 11.8], [3.2, 3.75, 4.34], 2951, .5, .02)
        rivets(t, s, z, [], [3.75, 4.34], .08, .005)
        patine(t, q, 2953, (.8, 1, 1.4), 1.2)
        x = 13.08 + (z - 2.94) * .3846
        t.trait(np.where((z > 2.96) & (z < 4.38), s - x, 9.0), NOIR, .012, .85); t.trait(np.where(s > x, z - 4.38, 9.0), NOIR, .010, .8)
        t.pose(np.where(z > 4.70, -1.0, 4.70 - z) * 1.0, c_(66, 78, 74) if v == 'd' else c_(84, 100, 108), .9); t.trait(z - 4.70, l=.007, force=.8)
        # Drapeau sur la gouverne, bleu vers l'avant, numéro, insigne d'escadron stylisé (fictif).
        for k, col in enumerate((BLEU_FR, BLANC_FR, ROUGE_FR)):
            t.pose(boite(s - x - .04 + (z - 3.9) * .12, z, k * .125, (k + 1) * .125 + .004, 3.72, 4.08), col * .92, .9)
        ecrire_sur(t, petit, s, z, 12.52 - petit[1] / 2, 3.42, y >= 0, marque, .9)
        X = s - 12.25
        t.pose(np.maximum(np.abs(X) - .16, poly(X, z, [(-.16, 3.98), (.16, 3.98), (.16, 3.80), (0, 3.68), (-.16, 3.80)])), c_(38, 52, 92), .85)
        t.pose(poly(X, z, [(-.11, 3.94), (.11, 3.76), (.11, 3.82), (-.05, 3.95)]), JAUNE * .9, .85)
        t.eclat(.08 * np.exp(-((s - ba) / .04) ** 2))
        return t.c

    def verriere(q, flou):
        s, y, z = q.T
        w, zb, zh = (pchip(V[:, 0], V[:, k], s) for k in (1, 2, 3))
        h = np.clip((z - zb) / np.maximum(zh - zb, .01), 0, 1)
        t = Toile(len(q), c_(42, 54, 60), flou)
        t.c *= (.55 + .75 * h ** 1.5)[:, None].astype(np.float32)
        t.pose(-(h - .66) * .4 + .05 * np.sin(s * 5), c_(112, 132, 142), .40)
        for x, haut in SIEGES[v]:
            # Siège éjectable, casque et buste du pilote, planche de bord.
            t.pose(poly(s, z, [(x + .24, haut - .55), (x + .38, haut + .06), (x + .26, haut + .08), (x + .08, haut - .55)]), NOIR, .75)
            t.pose(np.hypot(s - x - .04, z - haut + .06) - .115, c_(158, 162, 156), .60)
            t.pose(np.maximum(np.hypot(s - x, z - haut + .07) - .09, s - x), NOIR, .8)
            t.pose(poly(s, z, [(x - .12, haut - .55), (x - .04, haut - .20), (x + .14, haut - .19), (x + .20, haut - .55)]), c_(74, 82, 62), .6)
            t.pose(poly(s, z, [(x - .92, haut - .62), (x - .78, haut - .22), (x - .50, haut - .20), (x - .42, haut - .62)]), NOIR, .8)
        cadre = fond(np.stack([s * 0 + 4.0, y * 0, z * 0 + 2.4], 1)) * .8
        def pose(d, f=1.0):
            k = np.clip(.5 - d / flou, 0, 1) * f
            t.c[:] += (cadre - t.c) * k[:, None]
        for x in ARCEAUX[v]:
            pose(np.abs(s - x - .16 * (h - .5)) - .034)
        pose(z - zb - .032); pose(-(s - V[-4, 0])); pose(s - 2.60)
        pose(np.where(s < 3.55, np.abs(np.abs(y) - .55 * w) - .014, 9.0))
        for x in ARCEAUX[v]:
            t.trait(np.abs(s - x - .16 * (h - .5)) - .034, NOIR, .006, .6)
        return t.c

    def volets(q, flou):
        s, y, z = q.T
        a = np.arctan2(z, y) / (2 * math.pi) * 24
        t = Toile(len(q), c_(74, 70, 66), flou)
        t.eclat(.16 * np.sin(np.floor(a) * 2.4))
        t.pose(np.where(s > 13.98, .035 - np.abs(a % 1 - .5), 9.0) * .4, NOIR * .8, .9)
        for x in (13.98, 14.22):
            t.trait(s - x, NOIR, .010, .8)
        t.c += (c_(96, 84, 92) - t.c) * (np.exp(-((s - 14.34) / .10) ** 2) * .35)[:, None]
        t.eclat(.12 * bruit(q * 13, 2961) - .10 * np.clip((s - 14.3) / .2, 0, 1))
        return t.c

    def divergent(q, flou):
        s, y, z = q.T
        r, a = np.hypot(y, z), np.arctan2(z, y)
        t = Toile(len(q), c_(64, 58, 52), flou)
        t.eclat(.25 * np.sin(np.floor(a / (2 * math.pi) * 24) * 2.4))
        t.pose(s - 13.60, NOIR * .6)
        for x in (.10, .20, .30):
            t.trait(np.where(s < 13.6, r - x, 9.0), c_(104, 92, 80), .012, .8)
        return t.c

    def fuseau_(q, flou):
        t = Toile(len(q), c_(46, 58, 54), flou)
        patine(t, q, 2963)
        t.trait(q[:, 0] - 13.95, l=.006, force=.7)
        return t.c

    def reservoir(q, flou):
        s, y, z = q.T
        t = Toile(len(q), clair, flou)
        t.c[:] = fonce * .96 if v == 'd' else L['dessous']
        for x in (.95, 1.9, 2.9, 4.0, 5.0):
            t.trait(s - x, l=.007, force=.65)
        t.trait(z - .02, l=.004, force=.4)
        rivets(t, s, z, [.95, 4.0], [], .06, .005)
        patine(t, q, 2965, (.5, 2, 2), 1.5)
        t.pose(np.maximum(1.30 - s, s - 1.34), JAUNE * .85, .7)
        t.pose(np.where(z > .1, np.hypot(s - 2.4, y) - .05, 9.0), METAL * .6, .8)
        t.eclat(-.12 * np.clip(bruit(q * np.array((.6, 9, 9)), 2967), 0, 1))
        return t.c

    def nacelle(q, flou):
        s, y, z = q.T
        t = Toile(len(q), c_(52, 58, 54), flou)
        patine(t, q, 2971, (.6, 2, 2), 1.5)
        for x in (.32, .80, 1.5, 2.2):
            t.trait(s - x, l=.007, force=.8)
        # Tête orientable : fenêtres infrarouge et laser.
        d = np.where(s < .20, np.hypot(y - .02, z - .03) - .075, 9.0)
        t.pose(d - .014, METAL * .45); t.pose(d, c_(66, 44, 52)); t.pose(np.where(s < .2, np.hypot(y - .045, z - .055) - .022, 9.0), c_(176, 136, 130), .5)
        t.pose(np.where(s < .24, np.hypot(y + .06, z + .07) - .026, 9.0), c_(40, 90, 80))
        t.pose(np.maximum(1.10 - s, s - 1.13), JAUNE * .85, .7)
        return t.c

    def camoufle(graine_, force=1.0, dessus=1.0):
        def f(q, flou):
            t = Toile(len(q), clair, flou)
            t.c[:] = fond(q, dessus)
            patine(t, q, graine_, (.7, 2, 2), 1.2 * force)
            t.eclat(.03 * bruit(q * 22.0, graine_ + 5))
            return t.c
        return f

    def souris(q, flou):
        s, y, z = q.T
        t = Toile(len(q), fonce, flou)
        t.c[:] = fond(q)
        patine(t, q, 2973, (1, 2, 2))
        t.trait(s - 4.48, l=.006, force=.8); t.trait(s - 4.88, l=.006, force=.8)
        t.eclat(-.25 * np.clip((s - 4.8) / .3, 0, 1))
        return t.c

    dessous = L['dessous'] if L['dessous'] is not None else fonce * .97
    p = peintres_communs(2981)
    p.update({
        'corps': corps, 'gaine': gaine, 'aile-dessus': voilure_(True), 'aile-dessous': voilure_(False), 'aile-bout': camoufle(2983), 'derive': derive_, 'verriere': verriere, 'volets': volets,
        'divergent': divergent, 'fuseau': fuseau_, 'reservoir': reservoir, 'reservoir-ailette': peindre_uni(dessous * .92, 2985), 'nacelle': nacelle, 'souris': souris, 'parachute': camoufle(2987),
        'uni': peindre_uni(dessous, 2989, 1.2) if v == '5f' else camoufle(2989), 'conduit': peindre_uni(c_(60, 63, 66), 2991), 'crosse': peindre_uni(c_(150, 146, 120), 2993, 1.4),
        'phare': peindre_uni(c_(228, 230, 220), 2995, .3), 'trappe': peindre_uni(c_(178, 182, 182), 2997, 1.4), 'feu-gauche': peindre_uni(c_(190, 44, 38), 2999, .4),
        'feu-droit': peindre_uni(c_(40, 150, 84), 3001, .4)})
    return p


def mirage(v):
    def construire():
        fuselage(v); reacteur(); voilure(); accessoires(v); trains()
        emports = emports_d() if v == 'd' else emports_5f()
        return {**peindre(v), **emports}, [], [
            (TRAIN, 1, CAISSE_, (4.47, 0, 1.28)), (TRAIN, 0, CAISSE_, (9.45, 1.50, 1.48)), (TRAIN, 0, CAISSE_, (9.45, -1.50, 1.48)),
            (TRAIN, 1, CAISSE_, (3.98, 0, 1.245)), (TRAIN, 0, CAISSE_, (9.45, 1.68, 1.462)), (TRAIN, 0, CAISSE_, (9.45, -1.68, 1.462))], ORIGINE
    return construire

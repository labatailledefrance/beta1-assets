# Rafale C, B et M (E-01) -> modeles/vehicules/rafale-{c,b,m}.p24v, format de militaires.py.
#
# Modélisés par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers : des surfaces calculées aux cotes
# publiques (15,27 m de long, 10,90 m d'envergure, 5,3 m de haut) ; les cotes de détail sont relevées sur des
# dessins et des photographies (approchées, à vérifier). Livrées grises, numéros fictifs.
#
# C : monoplace ; B : biplace ; M : Marine, longue jambe avant à barre de catapultage et crosse d'appontage.
# Tous portent six AASM Hammer, deux MICA et un réservoir ventral.
#
# Construction et peinture : nappes.py, dans le repère s (distance au nez), y (gauche), z (hauteur au sol) ;
# armements : bombes.py et missiles.py.
# Pièces : la caisse, puis trois jambes de train et leurs logements (rôle TRAIN), que le client replie en vol.
# Repère de sortie : mètres, +X avant, +Y gauche, +Z haut, origine au centre.
#
# blender -b --factory-startup -P blender/rafale.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue.)
import bpy, sys, os, math
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nappes
from nappes import *
from bombes import aasm
from missiles import mica

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]
NEZ, MILIEU = 7.63, 2.60    # origine : x = NEZ - s, z = hauteur - MILIEU
CAISSE_, AVANT, GAUCHE, DROITE, LOGE_AVANT, LOGE_GAUCHE, LOGE_DROITE = range(7)     # pièces

GRIS = np.array((126, 131, 136)) / 255
RADOME = np.array((108, 113, 119)) / 255
CLAIR = np.array((186, 191, 194)) / 255         # marques à faible visibilité
ORANGE = np.array((196, 106, 58)) / 255         # bandes de vol en formation

# ---------------------------------------------------------------------------
# Courbes.


def courbe(P, n, fermee=False):
    """Courbe lisse par les points P (k, 2), rééchantillonnée en n points ; `fermee` : elle boucle ; sinon ses
    bouts sont sur le plan de symétrie, qu'elle coupe d'équerre."""
    P = np.asarray(P, float)
    k = len(P)
    m = np.array([-1.0, 1.0])
    Q = np.concatenate([P[-3:], P, P[:4]] if fermee else [P[3:0:-1] * m, P, P[-2:-5:-1] * m])
    d = cumul(np.linalg.norm(np.diff(Q, axis=0), axis=1) + 1e-6)
    a, b = d[3], d[3 + k if fermee else 2 + k]
    t = np.linspace(a, b, n)
    return np.stack([pchip(d, Q[:, 0], t), pchip(d, Q[:, 1], t)], axis=1)


def stations(cles, s):
    """Points de contrôle des coupes `cles` (s, points) interpolés aux abscisses `s`."""
    x = np.array([c[0] for c in cles])
    P = np.array([c[1] for c in cles], float)
    return np.stack([np.stack([pchip(x, P[:, i, j], s) for j in range(P.shape[2])], axis=1)
                     for i in range(P.shape[1])], axis=1)


def ovale(w, zb, zh, zc):
    """Demi-coupe du nez, du ventre au dos : huit points."""
    a = np.radians((-90, -58, -30, 0, 30, 55, 74, 90))
    return [(w * math.cos(x) if abs(x) < 1.5 else 0.0, zc + ((zh - zc) if x > 0 else (zc - zb)) * math.sin(x)) for x in a]


# ---------------------------------------------------------------------------
# Fuselage.

NEZ_ = [(0.0, ovale(0.012, 1.738, 1.762, 1.75)), (0.25, ovale(0.088, 1.672, 1.838, 1.752)),
        (0.70, ovale(0.200, 1.578, 1.985, 1.775)), (1.415, ovale(0.350, 1.487, 2.215, 1.83)),
        (1.90, ovale(0.430, 1.440, 2.355, 1.88)), (2.34, ovale(0.505, 1.405, 2.480, 1.93))]
# Du ventre au dos : l'épaule domine l'entrée d'air, puis porte l'emplanture ; le dos suit la verrière.
CORPS = NEZ_ + [
    (3.43, [(0, 1.37), (0.30, 1.40), (0.56, 1.58), (0.70, 1.90), (0.68, 2.22), (0.55, 2.46), (0.42, 2.60), (0, 2.70)]),
    (4.23, [(0, 1.34), (0.30, 1.37), (0.60, 1.62), (0.82, 2.00), (0.86, 2.26), (0.68, 2.48), (0.46, 2.66), (0, 2.80)]),
    (4.95, [(0, 1.31), (0.28, 1.36), (0.52, 1.64), (0.90, 2.04), (1.08, 2.32), (0.82, 2.50), (0.45, 2.69), (0, 2.90)]),
    (5.60, [(0, 1.29), (0.28, 1.34), (0.55, 1.66), (1.04, 2.10), (1.25, 2.36), (0.88, 2.52), (0.41, 2.72), (0, 2.985)]),
    (6.30, [(0, 1.28), (0.28, 1.33), (0.58, 1.70), (1.14, 2.12), (1.33, 2.34), (0.90, 2.50), (0.36, 2.74), (0, 2.945)]),
    (8.00, [(0, 1.27), (0.30, 1.32), (0.70, 1.70), (1.20, 2.00), (1.33, 2.20), (0.92, 2.42), (0.31, 2.63), (0, 2.775)]),
    (10.0, [(0, 1.27), (0.30, 1.31), (0.70, 1.60), (1.15, 1.90), (1.27, 2.12), (0.90, 2.38), (0.28, 2.57), (0, 2.685)]),
    (12.0, [(0, 1.40), (0.30, 1.42), (0.70, 1.60), (1.05, 1.85), (1.16, 2.08), (0.84, 2.36), (0.26, 2.53), (0, 2.620)]),
    (13.3, [(0, 1.60), (0.20, 1.61), (0.60, 1.70), (0.90, 1.85), (1.00, 2.05), (0.76, 2.33), (0.24, 2.46), (0, 2.500)]),
    (13.7, [(0, 1.78), (0.15, 1.76), (0.42, 1.74), (0.66, 1.86), (0.72, 2.04), (0.55, 2.26), (0.19, 2.40), (0, 2.430)])]

# Verrière : abscisse, demi-largeur et hauteur de sa base, sommet.
VERRIERE = np.array([(2.34, 0.03, 2.470, 2.480), (2.48, 0.17, 2.485, 2.575), (2.70, 0.27, 2.505, 2.690),
                     (3.00, 0.350, 2.545, 2.860), (3.43, 0.415, 2.590, 3.060), (3.85, 0.450, 2.625, 3.160),
                     (4.30, 0.465, 2.655, 3.195), (4.89, 0.455, 2.680, 3.130), (5.45, 0.410, 2.710, 3.050),
                     (5.95, 0.345, 2.745, 2.985), (6.30, 0.270, 2.790, 2.952), (6.42, 0.190, 2.850, 2.938),
                     (6.62, 0.040, 2.860, 2.875)])
ARCEAUX = (3.43, 4.89)
# Biplace : le deuxième poste allonge et relève la verrière, et le dos la suit.
VERRIERE_B = np.array([(2.34, 0.03, 2.470, 2.480), (2.48, 0.17, 2.485, 2.575), (2.70, 0.27, 2.505, 2.690),
                       (3.00, 0.350, 2.545, 2.860), (3.43, 0.415, 2.590, 3.050), (3.85, 0.450, 2.625, 3.150),
                       (4.40, 0.470, 2.660, 3.230), (5.00, 0.470, 2.690, 3.290), (5.60, 0.455, 2.720, 3.300),
                       (6.20, 0.415, 2.750, 3.240), (6.80, 0.340, 2.790, 3.145), (7.15, 0.250, 2.860, 3.085),
                       (7.28, 0.180, 2.900, 3.040), (7.52, 0.040, 2.90, 2.915)])
ARCEAUX_B = (3.43, 4.55, 5.00, 6.35)


def deux_flancs(P, plan, sorte, axe, pas):
    """Demi-coupe P (n, m, 3) et son miroir, chacun son plan : les marques ne sont pas symétriques."""
    m = P.shape[1] // 2
    u = cumul(np.linalg.norm(np.diff(P[:, m], axis=0), axis=1))
    v = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], axis=1)
    v -= v[:, m:m + 1]
    uv = np.stack([np.repeat(u[:, None], P.shape[1], 1), v], axis=2)
    nappe(P, uv, plan + '-gauche', sorte, axe, pas)
    nappe(P * np.array([1.0, -1.0, 1.0]), uv, plan + '-droit', sorte, axe, pas)


def fuselage(biplace):
    cles = [(s, list(p)) for s, p in CORPS]
    if biplace:
        dos = {5.60: 3.05, 6.30: 3.12, 8.00: 2.93, 10.0: 2.72}
        cles = [(s, p[:-1] + [(0, dos.get(s, p[-1][1]))]) for s, p in cles]
    s = np.concatenate([[0.0, 0.05, 0.14, 0.28, 0.48, 0.75, 1.07, 1.415, 1.75, 2.05], np.linspace(2.34, 6.3, 15),
                        np.linspace(6.7, 12.0, 13), [12.5, 12.9, 13.3, 13.5, 13.7]])
    C = stations(cles, s)
    P = np.array([np.concatenate([np.full((21, 1), x), courbe(c, 21)], axis=1) for x, c in zip(s, C)])
    P[:, [0, -1], 1] = 0.0
    axe = np.stack([s, 0 * s, (P[:, 0, 2] + P[:, -1, 2]) / 2], axis=1)
    deux_flancs(P, 'corps', 'corps', axe, (3, 4))
    F = P[-1]
    F = np.concatenate([F, F[::-1] * np.array([1.0, -1.0, 1.0])])
    peau([F, F * 0 + np.array([13.72, 0.0, 2.05])], 'cul', 'noir', (1, 4))
    # Verrière et pare-brise.
    V = VERRIERE_B if biplace else VERRIERE
    x = np.unique(np.concatenate([np.linspace(2.34, V[-1, 0], 24), V[:, 0]]))
    w, zb, zh = (pchip(V[:, 0], V[:, k], x) for k in (1, 2, 3))
    a = np.linspace(0, math.pi / 2, 13)
    y = w[:, None] * np.cos(a)[None] ** 0.86
    z = zb[:, None] - 0.02 + (zh - zb + 0.02)[:, None] * np.sin(a)[None] ** 0.92
    y[:, -1] = 0.0
    P = np.stack([np.repeat(x[:, None], len(a), 1), y, z], axis=2)
    deux_flancs(P, 'verriere', 'verriere', np.stack([x, 0 * x, zb - 0.3], axis=1), (3, 3))


# Gaine d'un réacteur : coupe fermée, de l'entrée d'air (en demi-lune sous l'épaule) à la tuyère.
GAINE = [
    (4.95, [(0.26, 1.40), (0.60, 1.29), (0.98, 1.33), (1.29, 1.53), (1.41, 1.80), (1.35, 2.01), (1.15, 2.06), (0.86, 1.90),
            (0.56, 1.66), (0.34, 1.50)]),
    (5.60, [(0.22, 1.36), (0.60, 1.27), (1.00, 1.31), (1.33, 1.53), (1.46, 1.82), (1.40, 2.06), (1.18, 2.15), (0.85, 2.00),
            (0.50, 1.75), (0.25, 1.50)]),
    (7.00, [(0.10, 1.32), (0.55, 1.25), (1.00, 1.28), (1.36, 1.49), (1.54, 1.82), (1.49, 2.09), (1.24, 2.30), (0.82, 2.36),
            (0.40, 2.00), (0.10, 1.50)]),
    (9.00, [(0.05, 1.30), (0.50, 1.23), (1.00, 1.26), (1.33, 1.46), (1.50, 1.80), (1.44, 2.12), (1.18, 2.37), (0.78, 2.47),
            (0.35, 2.25), (0.05, 1.60)]),
    (11.0, [(0.05, 1.36), (0.50, 1.28), (0.96, 1.32), (1.26, 1.50), (1.40, 1.80), (1.35, 2.12), (1.12, 2.37), (0.74, 2.48),
            (0.30, 2.30), (0.05, 1.70)]),
    (12.5, [(0.06, 1.50), (0.45, 1.42), (0.86, 1.44), (1.16, 1.60), (1.28, 1.85), (1.22, 2.14), (1.00, 2.37), (0.64, 2.47),
            (0.25, 2.34), (0.05, 1.85)]),
    (13.6, [(0.54 + 0.49 * math.cos(math.radians(a)), 1.98 + 0.49 * math.sin(math.radians(a)))
            for a in (205, 260, 305, 340, 10, 40, 70, 100, 135, 170)])]
TUYERE = (0.54, 1.98)


def gaine_en(s, n=29):
    """Coupes (s, y, z) de la gaine gauche."""
    return np.array([np.concatenate([np.full((n, 1), x), courbe(c, n, True)], axis=1)
                     for x, c in zip(s, stations(GAINE, np.asarray(s, float)))])


def reacteurs():
    s = np.concatenate([np.linspace(4.95, 7.0, 8), np.linspace(7.5, 11.0, 7), [11.7, 12.3, 12.9, 13.3, 13.6]])
    A = gaine_en(s)
    # Lèvre en biseau : le haut de l'entrée d'air avance sur le bas.
    k = np.clip((6.2 - A[..., 0]) / 1.25, 0, 1)
    A[..., 0] += k * (0.09 - 0.17 * (A[..., 2] - 1.29) / 0.78)
    peau(A, 'gaine-gauche', 'gaine', (3, 4))
    peau(A * np.array([1.0, -1.0, 1.0]), 'gaine-droit', 'gaine', (3, 4))
    c = np.array([0.0, 0.86, 1.70])
    dedans = lambda f, r: np.stack([A[0, :, 0] + r, c[1] + (A[0, :, 1] - c[1]) * f, c[2] + (A[0, :, 2] - c[2]) * f], axis=1)
    peau([A[0], dedans(0.97, -0.012), dedans(0.93, 0.02)], 'levre', 'levre', (0, 0), miroir=True)
    inverser(2)
    peau([dedans(0.93, 0.02), dedans(0.86, 0.50), dedans(0.72, 1.30), dedans(0.0, 1.30)], 'conduit', 'conduit', (3, 7), miroir=True)
    inverser(2)
    # Tuyère du M88 : volets, puis divergent et chambre.
    y, z = TUYERE
    f = lambda cles: [anneau(a, y, r, r, z - r, z + r, 2.0, 28) for a, r in cles]
    A = f([(13.58, 0.488), (13.64, 0.472), (13.80, 0.468), (13.98, 0.448), (14.20, 0.405)])
    q = np.array(A) - np.array([0.0, y, z])
    peau(A, 'volets', 'volets', (2, 4), q=q, miroir=True)
    A = f([(14.20, 0.405), (14.195, 0.385), (13.95, 0.350), (13.65, 0.330), (13.65, 0.0)])
    peau(A, 'divergent', 'divergent', (1, 4), q=np.array(A) - np.array([0.0, y, z]), miroir=True)
    inverser(2)
    # Carénage plat qui prolonge le bord de fuite le long du réacteur.
    peau([anneau(a, 1.02, w, 0.3, 1.94 - h, 1.94 + h, 2.6, 14) for a, w, h in
          ((12.3, 0.20, 0.03), (12.75, 0.36, 0.045), (13.3, 0.33, 0.045), (13.62, 0.28, 0.035), (13.70, 0.20, 0.015), (13.70, 0.0, 0.0))],
         'etagere', 'uni', (0, 0), miroir=True)
    # Carénage du parachute, au pied de la dérive.
    peau([anneau(a, 0, w, w, b, h, 3.2, 14) for a, w, b, h in
          ((11.4, 0.05, 2.50, 2.60), (12.1, 0.12, 2.45, 2.66), (13.0, 0.145, 2.41, 2.68), (14.0, 0.15, 2.39, 2.68), (14.36, 0.15, 2.39, 2.67),
           (14.42, 0.12, 2.42, 2.64), (14.42, 0.0, 2.53, 2.53))], 'parachute', 'uni', (2, 2))


# ---------------------------------------------------------------------------
# Voilure, plans canard, dérive.


def profil(n, ep):
    """Profil symétrique : abscisses (0 à 1), demi-épaisseurs ; bord de fuite presque nul."""
    t = (1 - np.cos(np.linspace(0, math.pi, n))) / 2
    e = 5 * ep * (0.2969 * np.sqrt(t) - 0.126 * t - 0.3516 * t ** 2 + 0.2843 * t ** 3 - 0.1036 * t ** 4)
    return t, np.maximum(e, 0.0)


def surface(ys, attaque, fuite, epaisseur, hauteur, nom, n=13, pas=(3, 4), bout=True):
    """Aile ou plan canard : extrados et intrados en miroir, saumon."""
    haut, bas = [], []
    for y in ys:
        a, b = attaque(y), fuite(y)
        t, e = profil(n, epaisseur(y))
        for L, g in ((haut, 1), (bas, -1)):
            L.append(np.stack([a + t * (b - a), 0 * t + y, hauteur(y) + g * e * (b - a)], axis=1))
    haut, bas = np.array(haut), np.array(bas)
    for P, plan, sens in ((haut, nom + '-dessus', (0, 0, 1)), (bas, nom + '-dessous', (0, 0, -1))):
        nappe(P, P[..., [1, 0]], plan, nom, sens, pas, miroir=True)
    if bout:
        P = np.stack([haut[-1], bas[-1]])
        nappe(P, P[..., [0, 2]], nom + '-saumon', 'uni', (0, 1, 0), (1, pas[1]), miroir=True)


aile_attaque = lambda y: 7.00 + (y - 1.60) * 1.079 - 0.55 * max(0.0, 1 - max(y - 1.42, 0) / 0.42) ** 2
aile_fuite = lambda y: 12.86 - (y - 1.36) * 0.094
aile_z = lambda y: 1.975 - 0.082 * (y - 1.40)


def voilure():
    surface(np.array([1.05, 1.30, 1.45, 1.55, 1.68, 1.85, 2.2, 2.8, 3.5, 4.2, 4.8, 5.15, 5.30]), aile_attaque, aile_fuite,
            lambda y: 0.050 - 0.004 * (y - 1.4), aile_z, 'aile')
    surface(np.array([1.12, 1.24, 1.32, 1.5, 1.8, 2.1, 2.33, 2.45]), lambda y: 5.15 + (y - 1.31) * 1.053 + 0.10 * max(0.0, (y - 2.30) / 0.15) ** 2,
            lambda y: 6.66 + (y - 1.31) * 0.21, lambda y: 0.046, lambda y: 2.445, 'canard', 11, (2, 3))
    # Pied du plan canard : carénage de son axe, contre l'épaule.
    peau([anneau(a, 1.13, w, 0.18, 2.445 - h, 2.445 + h, 2.6, 14) for a, w, h in
          ((4.45, 0.0, 0.0), (4.62, 0.05, 0.035), (4.90, 0.13, 0.055), (5.25, 0.185, 0.066), (5.9, 0.19, 0.070), (6.5, 0.165, 0.060),
           (7.0, 0.09, 0.04), (7.5, 0.0, 0.0))], 'pied-canard', 'uni', (2, 2), miroir=True)
    # Rail de bout d'aile.
    z = aile_z(5.36)
    peau([anneau(a, 5.36, w, w, z - h, z + h, 3.0, 12) for a, w, h in
          ((10.35, 0.0, 0.0), (10.42, 0.035, 0.04), (10.7, 0.055, 0.065), (12.4, 0.055, 0.065), (12.75, 0.035, 0.045),
           (12.80, 0.0, 0.0))], 'rail', 'uni', (2, 2), miroir=True)
    # Carénages des vérins d'élevons.
    for y in (2.05, 3.85):
        z = aile_z(y)
        peau([anneau(a, y, w, w, z - h, z - 0.01, 2.2, 10) for a, w, h in
              ((10.9, 0.0, 0.02), (11.1, 0.05, 0.10), (11.6, 0.075, 0.17), (12.2, 0.07, 0.15), (12.85, 0.03, 0.07), (13.0, 0.0, 0.03))],
             f'verin-{y}', 'uni', (2, 2), miroir=True)


DERIVE_A = [(2.40, 9.30), (2.69, 9.75), (2.81, 10.33), (2.93, 10.70), (3.06, 11.02), (3.30, 11.48), (4.70, 13.60), (5.0, 14.05)]
DERIVE_F = [(2.40, 13.95), (2.69, 14.06), (4.70, 14.91), (5.0, 15.04)]


def derive():
    zs = np.array([2.48, 2.62, 2.72, 2.82, 2.94, 3.06, 3.20, 3.40, 3.7, 4.1, 4.5, 4.78])
    a = pchip(*np.array(DERIVE_A).T, zs)
    b = np.interp(zs, *np.array(DERIVE_F).T)
    L = []
    for z, x0, x1 in zip(zs, a, b):
        t, e = profil(15, 1.0)
        L.append(np.stack([x0 + t * (x1 - x0), e * min(0.042 * (x1 - x0), 0.135), 0 * t + z], axis=1))
    P = np.array(L)
    for c, plan in ((1, 'derive-gauche'), (-1, 'derive-droit')):
        nappe(P * np.array([1.0, c, 1.0]), P[..., [0, 2]], plan, 'derive', (0, c, 0), (3, 4))
    # Fuseau des brouilleurs et des détecteurs, et le sommet qui le coiffe.
    peau([anneau(s, 0, w, w, 4.865 - h, 4.865 + h, 4.0, 16) for s, w, h in
          ((13.36, 0.0, 0.0), (13.365, 0.09, 0.115), (13.42, 0.115, 0.145), (13.8, 0.125, 0.155), (14.9, 0.125, 0.155),
           (15.2, 0.115, 0.145), (15.26, 0.095, 0.12), (15.262, 0.0, 0.0))], 'fuseau', 'fuseau', (2, 4))
    s = np.linspace(13.62, 15.20, 12)
    h = pchip([13.62, 13.95, 14.42, 14.85, 15.20], [4.98, 5.16, 5.285, 5.17, 4.99], s)
    peau([anneau(x, 0, 0.065 * math.sin(math.pi * min(1, 0.12 + k / 11 * 0.88)) + 0.004, 0.065 * math.sin(math.pi * min(1, 0.12 + k / 11 * 0.88)) + 0.004,
                 4.95, y, 2.0, 12) for k, (x, y) in enumerate(zip(s, h))], 'sommet', 'sommet', (2, 3))


# ---------------------------------------------------------------------------
# Accessoires.


def lame(s, y, z, h, c, plan, sorte='antenne', bas=False, ep=0.014, fleche=0.35):
    """Antenne lame."""
    g = -1 if bas else 1
    A = []
    for dz, k, rec in ((-0.05, 1.0, 0.0), (h, 0.62, fleche * h), (h, 0.0, fleche * h)):
        p = anneau(0, 0, 1, 1, -1, 1, 2, 8)[:, 1:] * np.array([[ep * k, 0.5 * c * k]])
        A.append(np.stack([s + rec + p[:, 1], y + p[:, 0], 0 * p[:, 0] + z + g * dz], axis=1))
    peau(A, plan, sorte, (0, 0))


def tige(P, r, plan, sorte, n=10, pas=(1, 2)):
    """Tube coudé fermé, de rayon constant ou par point."""
    P = np.asarray(P, float)
    r = np.broadcast_to(r, len(P))
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    u = np.cross(d, (0.0, 1.0, 0.0)); u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(d, u)
    t = np.linspace(0, 2 * math.pi, n + 1)
    A = [P[k] + r[k] * (np.cos(t)[:, None] * u[k] + np.sin(t)[:, None] * v[k]) for k in range(len(P))]
    peau([0 * A[0] + P[0]] + A + [0 * A[-1] + P[-1]], plan, sorte, pas)


def boule(s, y, z, r, plan, sorte, n=12):
    a = np.linspace(-math.pi / 2, math.pi / 2, 8)
    peau([anneau(s + r * math.sin(x), y, r * math.cos(x), r * math.cos(x), z - r * math.cos(x), z + r * math.cos(x), 2.0, n) for x in a],
         plan, sorte, (2, 3))


def accessoires(marine):
    # Perche de ravitaillement, à droite du pare-brise.
    tige([(2.52, -0.28, 2.36), (2.28, -0.295, 2.50), (1.98, -0.305, 2.73), (1.86, -0.305, 2.80), (1.72, -0.305, 2.825), (1.46, -0.305, 2.825)],
         [0.060, 0.050, 0.042, 0.040, 0.036, 0.034], 'perche', 'perche')
    tige([(1.48, -0.305, 2.825), (1.40, -0.305, 2.825), (1.36, -0.305, 2.825)], [0.046, 0.046, 0.030], 'perche-bout', 'noir')
    # Optronique secteur frontal : une boule et un hublot devant le pare-brise.
    boule(1.93, -0.115, 2.345, 0.095, 'osf-boule', 'optique')
    peau([anneau(a, 0.10, w, w, 2.27, 2.27 + h, 3.0, 12) for a, w, h in
          ((1.78, 0.0, 0.05), (1.785, 0.075, 0.125), (1.95, 0.085, 0.165), (2.2, 0.06, 0.18), (2.36, 0.0, 0.16))], 'osf-bloc', 'optique', (1, 2))
    # Sondes et antennes.
    for c in (1, -1):
        g = 'g' if c > 0 else 'd'
        tige([(2.22, c * 0.44, 1.66), (2.18, c * 0.54, 1.61), (2.05, c * 0.555, 1.60)], [0.016, 0.014, 0.008], 'sonde-' + g, 'antenne', 6, (0, 0))
        tige([(2.50, c * 0.45, 1.56), (2.46, c * 0.54, 1.50), (2.34, c * 0.555, 1.49)], [0.014, 0.012, 0.007], 'sonde2-' + g, 'antenne', 6, (0, 0))
    lame(3.66, 0.0, 1.37, 0.15, 0.13, 'lame-ventre', bas=True)
    lame(2.36, 0.0, 1.41, 0.07, 0.10, 'lame-avant', bas=True)
    lame(7.75, 0.0, 2.79, 0.10, 0.12, 'lame-dos')
    boule(6.05, 0.0, 1.285, 0.07, 'dome-ventre', 'antenne')
    # Détecteurs de départ de missile et de radar, sur les gaines.
    A = gaine_en([5.62])[0]
    _, y, z = A[np.argmin(np.abs(A[:, 2] - 1.52) + (A[:, 1] < 1.1) * 9)]
    for c, g in ((1, 'g'), (-1, 'd')):
        boule(5.62, c * (y - 0.03), z, 0.075, 'detecteur-' + g, 'optique')
    # Crosse : sous les réacteurs, repliée ; longue et forte sur le M.
    if marine:
        peau([anneau(a, 0, w, w, b, h, 2.6, 12) for a, w, b, h in
              ((11.15, 0.0, 1.30, 1.34), (11.35, 0.10, 1.17, 1.40), (11.75, 0.13, 1.12, 1.42), (12.05, 0.10, 1.16, 1.44), (12.25, 0.0, 1.32, 1.42))],
             'crosse-pied', 'uni', (1, 2))
        tige([(11.65, 0, 1.18), (12.3, 0, 1.27), (12.95, 0, 1.38), (13.18, 0, 1.42)], [0.055, 0.050, 0.046, 0.046], 'crosse', 'crosse')
        peau([anneau(a, 0, w, w, b, h, 3.0, 10) for a, w, b, h in
              ((13.10, 0.0, 1.38, 1.44), (13.14, 0.075, 1.32, 1.47), (13.30, 0.085, 1.30, 1.49), (13.42, 0.055, 1.36, 1.50), (13.44, 0.0, 1.42, 1.48))],
             'crosse-bec', 'acier', (1, 2))
    else:
        tige([(11.9, 0, 1.34), (12.6, 0, 1.40), (13.15, 0, 1.52)], [0.030, 0.026, 0.026], 'crosse', 'crosse')


# ---------------------------------------------------------------------------
# Train : une pièce par jambe.


def roue(s, y, r, l, plan, piece):
    """Roue d'axe Y posée au sol : pneu, flanc, jante creuse."""
    p = [(0.0, 0.34), (0.18, 0.34), (0.22, 0.26), (0.50, 0.28), (0.56, 0.42), (0.76, 0.50), (0.95, 0.42), (1.0, 0.16)]
    p = p + [(a, -b) for a, b in p[::-1]]
    t = np.linspace(0, 2 * math.pi, 21)
    A = np.array([np.stack([s + a * r * np.cos(t), 0 * t + y + b * l, r + a * r * np.sin(t)], axis=1) for a, b in p])
    q = np.array([np.stack([0 * t + a, 0 * t + b, t], axis=1) for a, b in p])
    u = cumul([math.hypot((p[i + 1][0] - p[i][0]) * r, (p[i + 1][1] - p[i][1]) * l) for i in range(len(p) - 1)])
    v = np.outer([a for a, _ in p], (t - math.pi) * r)
    centre = np.repeat([[s, y, r]], len(p), 0)
    nappe(A, np.stack([np.repeat(u[:, None], 21, 1), v], axis=2), plan, 'roue', centre, (4, 4), q=q, piece=piece)


def trains(marine):
    # Jambe avant : diabolo ; sur le M, amortisseur long et barre de catapultage.
    k = dict(piece=AVANT)
    s, r = 4.93, 0.275
    e = 1.35 if marine else 1.0
    for y in (0.165, -0.165):
        roue(s, y, r, 0.17, 'roue-avant', AVANT)
    tube((s, -0.17, r), (s, 0.17, r), 0.045, 0.045, 'essieu-avant', 'acier', **k)
    tube((s, 0, r - 0.03), (s + 0.02, 0, 0.72), 0.042 * e, 0.042 * e, 'tige-avant', 'chrome', n=12, **k)
    tube((s + 0.015, 0, 0.62), (s + 0.05, 0, 1.46), 0.066 * e, 0.078 * e, 'fut-avant', 'blanc', n=14, pas=(1, 2), **k)
    for z, w in ((0.66, 0.095), (0.92, 0.100), (1.18, 0.105)):
        tube((s + 0.015 + (z - 0.62) * 0.04, 0, z), (s + 0.018 + (z - 0.62) * 0.04, 0, z + 0.05), w * e, w * e, f'bague-{z}', 'acier', n=12, pas=(0, 0), **k)
    tube((s + 0.05, 0, 0.98), (s + 0.72, 0, 1.44), 0.036, 0.040, 'contrefiche-avant', 'blanc', n=8, **k)
    tube((s + 0.03, 0, 0.36), (s + 0.24, 0, 0.56), 0.026, 0.024, 'compas-bas', 'blanc', n=6, pas=(0, 0), **k)
    tube((s + 0.24, 0, 0.56), (s + 0.07, 0, 0.78), 0.024, 0.026, 'compas-haut', 'blanc', n=6, pas=(0, 0), **k)
    for y in (0.10, -0.10):
        tube((s - 0.10, y, 1.13), (s - 0.05, y, 1.13), 0.055, 0.060, 'phare', 'phare', n=12, pas=(0, 0), **k)
    dalle([(4.62, 0.22, 1.36), (5.62, 0.24, 1.33), (5.60, 0.40, 0.98), (4.72, 0.38, 1.02)], 0.03, 'trappe-avant', 'trappe', **k)
    dalle([(4.62, -0.22, 1.36), (5.62, -0.24, 1.33), (5.60, -0.40, 0.98), (4.72, -0.38, 1.02)], 0.03, 'trappe-avant', 'trappe', **k)
    if marine:
        tige([(s - 0.02, 0, 0.60), (s - 0.32, 0, 0.585), (s - 0.62, 0, 0.575)], [0.030, 0.026, 0.026], 'barre', 'blanc', 8)
        NAPPES[-1].piece = AVANT
        tube((s - 0.66, -0.075, 0.572), (s - 0.66, 0.075, 0.572), 0.034, 0.034, 'barre-bout', 'acier', n=8, **k)
        tube((s + 0.10, 0.05, 0.50), (s + 0.17, 0.05, 0.80), 0.030, 0.030, 'ressort', 'acier', n=8, pas=(0, 0), **k)
    # Jambes principales, ouvertes vers l'extérieur.
    for c, piece in ((1, GAUCHE), (-1, DROITE)):
        k = dict(piece=piece)
        s, y, r = 9.62, 1.36, 0.395
        g = lambda a, b, z: (a, c * b, z)
        roue(s, c * y, r, 0.25, 'roue', piece)
        tube(g(s, y - 0.22, r), g(s, y, r), 0.075, 0.075, 'essieu', 'acier', n=10, **k)
        tube(g(s, y - 0.20, r - 0.05), g(s - 0.05, 1.06, 0.86), 0.058, 0.058, 'tige', 'chrome', n=12, **k)
        tube(g(s - 0.04, 1.09, 0.76), g(s - 0.12, 0.90, 1.46), 0.085, 0.100, 'fut', 'blanc', n=12, **k)
        tube(g(s - 0.06, 1.04, 0.92), g(s - 0.85, 0.80, 1.40), 0.045, 0.050, 'contrefiche', 'blanc', n=8, **k)
        tube(g(s + 0.03, 1.13, 0.42), g(s + 0.26, 1.12, 0.62), 0.030, 0.026, 'compas2-bas', 'blanc', n=6, pas=(0, 0), **k)
        tube(g(s + 0.26, 1.12, 0.62), g(s + 0.02, 1.06, 0.86), 0.026, 0.030, 'compas2-haut', 'blanc', n=6, pas=(0, 0), **k)
        dalle([g(8.75, 1.18, 1.32), g(9.95, 1.18, 1.32), g(9.85, 1.30, 0.70), g(9.0, 1.30, 0.78)], 0.035, 'trappe', 'trappe', **k)
    # Logements : du noir au ras du ventre, qui rentre dans le fuselage quand le train se replie.
    dalle([(4.62, 0.20, 1.300), (5.62, 0.22, 1.268), (5.62, -0.22, 1.268), (4.62, -0.20, 1.300)], 0.03, 'logement-avant', 'noir', piece=LOGE_AVANT)
    for c, piece in ((1, LOGE_GAUCHE), (-1, LOGE_DROITE)):
        dalle([(8.75, c * 0.62, 1.232), (9.95, c * 0.62, 1.238), (9.95, c * 1.10, 1.285), (8.75, c * 1.10, 1.275)], 0.03,
              'logement', 'noir', piece=piece)


# ---------------------------------------------------------------------------
# Emports.


def emport(construire, prefixe, poses, densite):
    """Pose un modèle de munition aux points `poses` (s du nez, y, z, roulis en degrés), allégé : son maillage
    lointain de près, son corps seul au loin. Rend ses peintres, sous des noms à lui."""
    garde = (list(NAPPES), dict(PLANS), list(SORTES))
    vider()
    peintres = construire()
    pieces, plans, sortes = list(NAPPES), dict(PLANS), list(SORTES)
    vider()
    NAPPES.extend(garde[0]); PLANS.update(garde[1]); SORTES.extend(garde[2])
    for n, (u, v, l, h, d) in plans.items():
        PLANS[prefixe + n] = [u, v, l, h, d * densite]
    for o in sortes:
        SORTES.append(prefixe + o)
    gros = max(pieces, key=lambda n: np.ptp(n.P[..., 0]) * np.ptp(n.P[..., 2]))
    for i, (s, y, z, roulis) in enumerate(poses):
        a = math.radians(roulis)
        R = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])
        for n in pieces:
            if not n.pas[0]:
                continue
            pas = (2 * n.pas[0], n.pas[1]) if n is gros else n.pas
            I, J = (np.unique(np.append(np.arange(0, m, p), m - 1)) for m, p in zip(n.P.shape[:2], pas))
            c = np.ix_(I, J)
            sens = n.sens[I] @ R + (s, y, z) if n.sens.ndim == 2 else n.sens @ R
            x = Nappe(n.P[c] @ R + (s, y, z), n.uv[c], prefixe + n.plan, SORTES.index(prefixe + sortes[n.sorte]), sens,
                      (3, 4) if n is gros else (0, 0), n.q[c], n.premiere and i == 0, CAISSE_, None, n.loin, n.lisse)
            if getattr(n, 'interieur', False):
                x.interieur = True
            NAPPES.append(x)
    return {prefixe + k: f for k, f in peintres.items()}


def emports():
    pe = {}
    y0 = 2.55
    z0 = aile_z(y0)
    # Pylônes, poutres triples et leurs six bombes.
    peau([np.stack([np.array([8.55, 8.75, 9.4, 11.2, 11.5, 11.2, 9.4, 8.75, 8.55]) + (0.22 if z < 1.7 else 0) * np.array([1, .8, .3, -.6, -1, -.6, .3, .8, 1]),
                    y0 + np.array([0, .035, .055, .05, 0, -.05, -.055, -.035, 0]), np.full(9, z)], axis=1) for z in (z0, 1.52)],
         'pylone', 'uni', (1, 2), miroir=True)
    peau([anneau(s, y0, r, r, 1.44 - r, 1.44 + r, 3.0, 12) for s, r in
          ((8.75, 0.0), (8.82, 0.05), (9.1, 0.085), (11.2, 0.085), (11.45, 0.05), (11.5, 0.0))], 'poutre', 'poutre', (1, 2), miroir=True)
    poses = [(s, c * y0 + dy, 1.44 + dz, a) for c in (1, -1) for s, dy, dz, a in
             ((8.62, 0.0, -0.265, 0), (8.62, 0.262, -0.02, 90), (8.62, -0.262, -0.02, -90))]
    pe.update(emport(aasm(), 'aasm-', poses, 1.3))
    z = aile_z(5.36)
    pe.update(emport(mica, 'mica-', [(9.86, c * 5.51, z, 0) for c in (1, -1)], 1.3))
    # Réservoir supersonique de 1 250 l et son pylône.
    s = np.array([5.95, 5.99, 6.10, 6.35, 6.8, 7.4, 8.1, 9.6, 10.3, 10.9, 11.35, 11.6, 11.68])
    r = np.array([0.0, 0.035, 0.085, 0.165, 0.250, 0.310, 0.335, 0.335, 0.300, 0.225, 0.130, 0.055, 0.0])
    peau([anneau(a, 0, b, b, 0.80 - b, 0.80 + b, 2.0, 20) for a, b in zip(s, r)], 'reservoir', 'reservoir', (2, 4))
    peau([np.stack([np.array([7.5, 7.8, 8.6, 9.9, 10.3, 9.9, 8.6, 7.8, 7.5]), np.array([0, .06, .09, .08, 0, -.08, -.09, -.06, 0]), np.full(9, z)], axis=1)
          for z in (1.34, 1.06)], 'pylone-ventre', 'uni', (1, 2))
    return pe


# ---------------------------------------------------------------------------
# Peinture.


def cocarde(t, d, marine):
    """Cocarde à faible visibilité ; celle de la Marine porte une ancre."""
    if marine:
        t.pose(d - 0.17, ORANGE * 0.92); t.pose(d - 0.13, CLAIR * 0.86); t.pose(d - 0.075, GRIS * 0.80)
    else:
        t.pose(d - 0.19, JAUNE * 0.9); t.pose(d - 0.17, ROUGE_FR * 0.95); t.pose(d - 0.12, BLANC_FR * 0.92); t.pose(d - 0.062, BLEU_FR)


def ecrire_sur(t, masque, x, z, x0, z0, gauche, couleur=CLAIR, force=0.9):
    """Texte posé sur un flanc : il se lit de gauche à droite des deux côtés (nez à gauche sur le flanc gauche)."""
    f, l = masque
    a = f(np.where(gauche, x - x0, x0 + l - x), z - z0)
    t.c += (np.asarray(couleur, np.float32) - t.c) * (a * force)[:, None].astype(np.float32)


def peintres(v):
    marine, biplace = v['marine'], v['biplace']
    numero = texte(v['numero'], 0.20, 220)
    petit = texte(v['numero'], 0.17, 220)
    arme = texte(v['arme'], v['taille'], 220)
    sauvetage = texte('SAUVETAGE', 0.045, 400, 0.002)
    rafale_ = texte('RAFALE', 0.05, 400, 0.002)
    fin_verriere = 7.28 if biplace else 6.42
    arceaux = ARCEAUX_B if biplace else ARCEAUX

    def peindre_corps(q, flou):
        s, y, z = q.T
        gauche = y >= 0
        t = Toile(len(q), GRIS, flou)
        toles(t, s, z, [1.90, 2.62, 3.30, 4.05, 4.80, 5.62, 6.55, 7.35, 8.30, 9.25, 10.2, 11.1, 12.0, 12.75, 13.35], [1.62, 2.02, 2.38], 31, 0.42, 0.016)
        patine(t, q, 201, (0.3, 2.0, 2.0))
        t.eclat(-0.05 * np.clip((1.75 - z) / 0.4, 0, 1))
        # Trappes : visite, équipement, canon, échelle.
        for a, b, c, d in ((2.0, 2.5, 1.66, 1.90), (2.95, 3.35, 1.62, 1.92), (3.95, 4.35, 1.75, 2.0), (6.9, 7.25, 2.42, 2.56), (8.5, 8.95, 2.42, 2.55),
                           (10.4, 10.9, 2.40, 2.52), (7.6, 8.1, 2.12, 2.30), (11.35, 11.8, 2.12, 2.30)):
            t.trait(boite(s, z, a, b, c, d, 0.03), l=0.004, force=0.5)
        # Grilles sombres : échangeurs derrière le poste, prises du dos.
        for a, b, c, d in ((4.98, 5.20, 2.555, 2.60), (6.55, 6.85, 2.60, 2.67), (12.05, 12.30, 2.44, 2.50), (12.42, 12.70, 2.44, 2.50)):
            t.pose(boite(s, z, a, b, c, d, 0.01), NOIR * 1.2, 0.85)
        # Radôme, plus sombre, et ses bandes de paratonnerre.
        t.pose(s - 1.415, RADOME)
        t.trait(s - 1.415, couleur=JOINT * 0.8, l=0.006, force=0.8)
        t.trait(z - 1.80, couleur=RADOME * 0.75, l=0.006, force=0.6, ou=s < 1.38)
        t.pose(s - 0.045, RADOME * 0.7)
        t.trait(np.where(z < 1.36, boite(s, np.abs(y), 4.60, 5.64, -0.3, 0.23, 0.02), 9.0), l=0.006, force=0.7)
        # Bande de vol en formation.
        t.pose(boite(s, z - (s - 2.76) * 0.05, 2.76, 3.08, 2.045, 2.105, 0.01), ORANGE, 0.9)
        # Flèches de secours sous la verrière.
        d = np.maximum(boite(s, z, 5.40, 5.80, 2.62, 2.67), -9)
        t.pose(d, JAUNE, 0.85)
        t.pose(poly(s, z, [(5.80, 2.60), (5.89, 2.645), (5.80, 2.69)]), JAUNE, 0.85)
        ecrire_sur(t, sauvetage, s, z, 5.43, 2.625, gauche, NOIR)
        for a in (2.42, 4.60):
            t.pose(poly(s, z, [(a, 2.33), (a + 0.09, 2.33), (a + 0.045, 2.25)]), ROUGE_FR * 0.9, 0.8)
        # Marques : numéro, arme, cocarde.
        ecrire_sur(t, numero, s, z, 3.46, 1.74, gauche)
        # Tour de la verrière et suie des réacteurs.
        t.trait(z - 2.60 - 0.02 * (s - 3.4), couleur=JOINT * 0.7, l=0.008, force=0.5, ou=(s > 2.6) & (s < fin_verriere) & (np.abs(y) < 0.55))
        t.eclat(-0.18 * np.clip((s - 12.9) / 0.8, 0, 1))
        return t.c

    def peindre_gaine(q, flou):
        s, y, z = q.T
        t = Toile(len(q), GRIS, flou)
        toles(t, s, z, [5.62, 6.55, 7.4, 8.6, 10.2, 11.3, 12.2, 12.9], [1.50, 1.82], 37, 0.42, 0.016)
        patine(t, q, 211, (0.3, 2.0, 2.0))
        t.eclat(-0.07 * np.clip((1.62 - z) / 0.3, 0, 1) - 0.20 * np.clip((s - 12.6) / 1.0, 0, 1))
        t.pose(s - 5.02 - 0.05 * np.sin(z * 40), GRIS * 0.86, 0.6)
        # Antennes de brouillage : losange vert sombre à l'avant de la gaine.
        dehors = np.abs(y) > 1.02
        t.pose(np.where(dehors, poly(s, z, [(5.24, 1.44), (5.34, 1.54), (5.62, 1.54), (5.95, 1.46), (5.62, 1.38), (5.34, 1.36)]), 9.0), np.array((40, 62, 54)) / 255, 0.95)
        t.trait(np.where(dehors, poly(s, z, [(5.20, 1.44), (5.32, 1.57), (5.62, 1.57), (6.02, 1.46), (5.62, 1.35), (5.32, 1.33)]), 9.0), l=0.005)
        for a, b, c, d in ((6.7, 7.1, 1.46, 1.66), (7.7, 8.4, 1.36, 1.44), (10.4, 11.0, 1.50, 1.72), (11.5, 12.0, 1.62, 1.80)):
            t.trait(boite(s, z, a, b, c, d, 0.03), l=0.004, force=0.5)
        # Marques et bande de vol en formation, sur le flanc.
        gauche = y >= 0
        a = np.arctan2(z - 1.85, np.abs(y) - 0.75)
        h = np.where((a > -0.3) & (a < 1.9), 1.85 + 0.56 * a, 9.0)      # hauteur déroulée le long de l'arrondi
        ecrire_sur(t, arme, s, h, v['ou'], v['bas'], gauche)
        x, zc = v['cocarde']
        n = np.hypot(s - x, h - zc)
        cocarde(t, n, marine)
        if marine:
            t.trait(np.where(np.abs(h - zc) < 0.095, s - x, 9.0), CLAIR, 0.008, 0.9)
            t.trait(np.where((h < zc - 0.03) & (n < 0.12), n - 0.085, 9.0), CLAIR, 0.010, 0.9)
        t.pose(boite(s, h, 12.88, 13.20, 2.18, 2.24, 0.01), ORANGE, 0.9)
        # Soutes du train, fermées au ras du ventre, et coulures d'huile derrière elles.
        t.trait(np.where(z < 1.42, boite(s, np.abs(y), 8.72, 9.98, 0.58, 1.14, 0.03), 9.0), l=0.006, force=0.7)
        t.eclat(-0.10 * np.clip(bruit(q * np.array([0.5, 14, 14]), 217), 0, 1) * np.clip((s - 9.9) / 0.4, 0, 1) * (z < 1.6))
        return t.c

    def peindre_aile(q, flou):
        s, y, z = q.T
        y = np.abs(y)
        t = Toile(len(q), GRIS, flou)
        a = 7.00 + (y - 1.60) * 1.079
        toles(t, s, y, [8.4, 9.6, 10.75, 11.55], [2.1, 2.9, 3.75, 4.55], 41, 0.36, 0.014)
        patine(t, q, 221, (0.35, 1.4, 1.0))
        dessus = z > 1.975 - 0.082 * (y - 1.40)
        # Becs de bord d'attaque et élevons.
        t.trait(s - a - 0.42, l=0.007, force=0.85, ou=y > 1.75)
        t.trait(np.where(s < a + 0.42, y - 3.35, 9.0), l=0.006, force=0.7)
        f = 12.86 - (y - 1.36) * 0.094
        t.trait(s - f + 0.98 - 0.02 * y, couleur=JOINT * 0.75, l=0.010, force=0.9, ou=y > 1.45)
        for c in (3.05, 5.12):
            t.trait(np.where(s > f - 0.98 + 0.02 * y, y - c, 9.0), l=0.007, force=0.85)
        t.pose(np.where(y < 1.95, np.maximum(np.abs(s - a - 0.10 - 0.3 * (y - 1.7)) - 0.02, np.abs(y - 1.8) - 0.12), 9.0), ROUGE_FR * 0.85, 0.8)
        if not marine:
            cocarde(t, np.hypot(s - 10.6, y - 4.15), False)
        # Usure du bord d'attaque, marche des mécaniciens.
        t.eclat(0.07 * np.exp(-((s - a) / 0.05) ** 2))
        t.trait(np.where(dessus, boite(s, y, 9.0, 11.4, 1.55, 2.0, 0.05), 9.0), couleur=GRIS * 0.72, l=0.008, force=0.6)
        t.eclat(np.where(dessus, 0.0, -0.05))
        return t.c

    def peindre_canard(q, flou):
        s, y, z = q.T
        y = np.abs(y)
        t = Toile(len(q), GRIS * 0.98, flou)
        patine(t, q, 231, (0.8, 1.6, 1.0))
        a = 5.15 + (y - 1.31) * 1.053
        t.trait(s - a - 0.16, l=0.006, force=0.7)
        t.trait(s - (6.66 + (y - 1.31) * 0.21) + 0.12, l=0.006, force=0.7)
        t.trait(y - 1.40, l=0.006, force=0.6)
        t.eclat(0.07 * np.exp(-((s - a) / 0.04) ** 2))
        return t.c

    def peindre_derive(q, flou):
        s, y, z = q.T
        t = Toile(len(q), GRIS, flou)
        g = y >= 0
        toles(t, s - (z - 2.7) * 0.75, z, [11.0, 11.9], [3.0, 3.6, 4.2], 43, 0.36, 0.014)
        patine(t, q, 241, (0.8, 1.0, 1.2))
        # Gouverne.
        b = np.interp(z, *np.array(DERIVE_F).T)
        t.trait(s - b + 0.62, couleur=JOINT * 0.75, l=0.010, force=0.9, ou=z > 2.78)
        t.trait(np.where(s > b - 0.62, z - 2.80, 9.0), l=0.007, force=0.8)
        t.pose(boite(s - (z - 4.27) * 1.45, z, 12.98, 13.12, 4.16, 4.38, 0.01), ORANGE, 0.9)
        for a in (11.95, 12.10, 12.25):
            t.pose(boite(s, z, a, a + 0.09, 2.78, 2.92, 0.01), NOIR * 1.3, 0.8)
        ecrire_sur(t, petit, s, z, 13.14 - petit[1] / 2, 3.64, g)
        ecrire_sur(t, rafale_, s, z, 14.25, 4.52, g)
        t.eclat(0.06 * np.exp(-((s - pchip(*np.array(DERIVE_A).T, z)) / 0.05) ** 2))
        return t.c

    def peindre_verriere(q, flou):
        s, y, z = q.T
        V = VERRIERE_B if biplace else VERRIERE
        w, zb, zh = (pchip(V[:, 0], V[:, k], s) for k in (1, 2, 3))
        h = np.clip((z - zb) / np.maximum(zh - zb, 0.01), 0, 1)
        t = Toile(len(q), np.array((44, 56, 62)) / 255, flou)
        # Reflet du ciel vers le haut, poste sombre en bas.
        t.c *= (0.55 + 0.75 * h ** 1.5)[:, None].astype(np.float32)
        t.pose(-(h - 0.62) * 0.4 + 0.05 * np.sin(s * 5), np.array((112, 132, 142)) / 255, 0.40)
        for x in v['sieges']:
            # Siège éjectable, casque et torse du pilote.
            t.pose(poly(s, z, [(x + 0.30, 2.60), (x + 0.42, 3.02), (x + 0.30, 3.04), (x + 0.12, 2.60)]), NOIR, 0.75)
            t.pose(np.hypot(s - x - 0.06, (z - 2.93)) - 0.115, np.array((150, 154, 150)) / 255, 0.60)
            t.pose(np.maximum(np.hypot(s - x - 0.02, z - 2.92) - 0.09, s - x - 0.02), NOIR, 0.8)
            t.pose(poly(s, z, [(x - 0.10, 2.60), (x - 0.02, 2.80), (x + 0.16, 2.80), (x + 0.20, 2.60)]), np.array((74, 82, 62)) / 255, 0.6)
            t.pose(poly(s, z, [(x - 0.85, 2.60), (x - 0.78, 2.76), (x - 0.45, 2.78), (x - 0.40, 2.60)]), NOIR, 0.8)
        # Arrière plein du monoplace, arceaux, encadrement.
        for a in arceaux:
            t.pose(np.abs(s - a - 0.10 * (h - 0.5)) - 0.032, GRIS * 0.72)
        t.pose(z - zb - 0.030, GRIS * 0.85)
        t.pose(-(s - V[-2, 0] + 0.10), GRIS * 0.95)
        t.pose(s - 2.42, GRIS * 0.95)
        return t.c

    def peindre_volets(q, flou):
        s, y, z = q.T
        a = np.arctan2(z, y)
        t = Toile(len(q), np.array((70, 68, 66)) / 255, flou)
        k = np.abs((a / (2 * math.pi) * 20) % 1 - 0.5)
        t.eclat(0.16 * np.sin(np.floor(a / (2 * math.pi) * 20) * 2.4))
        t.pose(np.where(s > 13.66, 0.03 - k, 9.0) * 0.4, NOIR * 0.8, 0.9)
        t.trait(s - 13.66, couleur=NOIR, l=0.010, force=0.8)
        t.trait(s - 13.98, couleur=NOIR, l=0.008, force=0.7)
        t.eclat(0.10 * bruit(q * 14, 251))
        return t.c

    def peindre_divergent(q, flou):
        s, y, z = q.T
        r, a = np.hypot(y, z), np.arctan2(z, y)
        t = Toile(len(q), np.array((62, 56, 50)) / 255, flou)
        t.eclat(0.25 * np.sin(np.floor(a / (2 * math.pi) * 20) * 2.4))
        t.pose(s - 13.70, NOIR * 0.6)
        for x in (0.10, 0.20):
            t.trait(np.where(s < 13.70, r - x, 9.0), couleur=np.array((104, 92, 80)) / 255, l=0.012, force=0.8)
        return t.c

    def peindre_fuseau(q, flou):
        s, _, z = q.T
        t = Toile(len(q), GRIS * 0.95, flou)
        toles(t, s, z, [13.62, 14.3, 14.8], [4.87], 47, 0.5)
        patine(t, q, 261)
        t.pose(s - 13.47, np.array((44, 58, 54)) / 255)
        t.pose(-(s - 15.14), np.array((44, 58, 54)) / 255)
        return t.c

    def peindre_reservoir(q, flou):
        s, _, z = q.T
        t = Toile(len(q), GRIS * 0.97, flou)
        for x in (6.9, 7.9, 8.8, 9.8, 10.8):
            t.trait(s - x, l=0.006, force=0.5)
        patine(t, q, 271, (0.5, 2, 2))
        return t.c

    def peindre_roue(q, flou):
        r, l, a = q.T
        t = Toile(len(q), np.array((36, 36, 37)) / 255, flou)
        t.eclat(0.18 * bruit(np.stack([r * 6, l * 9, a * 6], 1), 141))
        for x in (-0.22, 0.0, 0.22):
            t.pose(np.where(r > 0.97, np.abs(l - x) * 0.25 - 0.006, 9.0), np.array((18, 18, 19)) / 255)
        t.pose((r - 0.56) * 0.35, np.array((184, 187, 188)) / 255)
        t.pose(np.where(r > 0.25, np.abs((a / (2 * math.pi) * 8) % 1 - 0.5) * 0.18 - 0.03, 9.0) + np.maximum(r - 0.47, 0) * 9, np.array((58, 60, 62)) / 255)
        t.pose((r - 0.17) * 0.35, np.array((110, 112, 114)) / 255)
        return t.c

    def peindre_crosse(q, flou):
        s = q[:, 0]
        t = Toile(len(q), np.array((188, 190, 188)) / 255, flou)
        if marine:
            t.pose(np.where((s * 2.6) % 1 < 0.5, -1.0, 1.0), NOIR * 1.3)
        patine(t, q, 281, (0.7, 3, 3))
        return t.c

    c = lambda *x: np.array(x) / 255
    return {
        'corps': peindre_corps, 'gaine': peindre_gaine, 'aile': peindre_aile, 'canard': peindre_canard, 'derive': peindre_derive,
        'verriere': peindre_verriere, 'volets': peindre_volets, 'divergent': peindre_divergent, 'fuseau': peindre_fuseau,
        'reservoir': peindre_reservoir, 'roue': peindre_roue, 'crosse': peindre_crosse,
        'sommet': peindre_uni(GRIS * 0.93, 301), 'uni': peindre_uni(GRIS * 0.98, 303), 'poutre': peindre_uni(GRIS * 0.9, 305),
        'perche': peindre_uni(GRIS * 0.9, 307), 'levre': peindre_uni(GRIS * 0.9, 309), 'conduit': peindre_uni(c(58, 61, 64), 311),
        'antenne': peindre_uni(c(74, 78, 82), 313), 'optique': peindre_uni(c(36, 46, 52), 315, 0.4),
        'noir': peindre_uni(NOIR * 0.7, 317, 0.5), 'acier': peindre_uni(c(96, 98, 100), 319, 2.0),
        'chrome': peindre_uni(c(204, 207, 210), 321), 'blanc': peindre_uni(c(196, 199, 199), 323, 1.6),
        'phare': peindre_uni(c(228, 230, 220), 325, 0.3), 'trappe': peindre_uni(c(176, 180, 181), 327, 1.4),
    }


# ---------------------------------------------------------------------------

VARIANTES = {
    'rafale-c': dict(marine=False, biplace=False, numero='30-GF', arme='ARMÉE DE L\'AIR', taille=0.12, ou=9.75, bas=2.13, cocarde=(12.0, 2.24), sieges=(4.25,)),
    'rafale-b': dict(marine=False, biplace=True, numero='4-FT', arme='ARMÉE DE L\'AIR', taille=0.12, ou=9.75, bas=2.13, cocarde=(12.0, 2.24), sieges=(3.95, 5.55)),
    'rafale-m': dict(marine=True, biplace=False, numero='27', arme='MARINE', taille=0.16, ou=10.78, bas=2.12, cocarde=(12.42, 2.23), sieges=(4.25,)),
}


def main():
    for nom, v in VARIANTES.items():
        if SEULS and nom not in SEULS:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        vider()
        atlas(4096, 2048)
        fuselage(v['biplace']); reacteurs(); voilure(); derive(); accessoires(v['marine']); trains(v['marine'])
        p = emports()
        p.update(peintres(v))
        modele(nom, AVION, (-1.0, NEZ, -MILIEU), p, SORTIE, ombre=1.6, mobiles=[
            (TRAIN, 1, CAISSE_, (4.98, 0.0, 1.40)), (TRAIN, 0, CAISSE_, (9.5, 0.92, 1.36)), (TRAIN, 0, CAISSE_, (9.5, -0.92, 1.36)),
            (TRAIN, 1, CAISSE_, (4.62, 0.0, 1.30)), (TRAIN, 0, CAISSE_, (9.35, 1.10, 1.28)), (TRAIN, 0, CAISSE_, (9.35, -1.10, 1.28))])


main()

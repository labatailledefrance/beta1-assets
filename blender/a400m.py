# A400M Atlas (E-01) -> modeles/vehicules/a400m.p24v, format de militaires.py.
#
# Modélisé par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers : des
# surfaces calculées aux cotes publiques (EASA : 45,09 m de long, 42,36 m
# d'envergure, 14,68 m de haut) ; les cotes de détail sont relevées sur des
# photographies (approchées, à vérifier). Livrée grise de l'armée de l'Air et
# de l'Espace, immatriculation fictive.
#
# Construction et peinture : nappes.py, dans le repère de l'avionneur (s : distance
# au nez, y : gauche, z : hauteur au sol).
#
# Pièces : la caisse, quatre hélices (rotors d'axe X), puis le train et ses logements
# (rôle TRAIN), que le client replie en vol. Les deux hélices d'une même aile tournent
# en sens contraires sur l'avion : leurs pales sont en miroir.
# Repère de sortie : mètres, +X avant, +Y gauche, +Z haut, origine au centre.
#
# blender -b --factory-startup -P blender/a400m.py -- <racine> <sortie>
# (<racine> n'est pas lue.)
import bpy, sys, os, math
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nappes import *

_RACINE, SORTIE = sys.argv[sys.argv.index('--') + 1:][:2]
NEZ, MILIEU = 22.55, 7.34   # origine : x = NEZ - s, z = hauteur - MILIEU
AVANT, GAUCHE, DROITE, LOGE_AVANT, LOGE_GAUCHE, LOGE_DROITE = range(5, 11)      # pièces, après les hélices

# ---------------------------------------------------------------------------
# Fuselage.

# s, demi-largeur, haut, bas.
FUSELAGE = np.array([
    (0.00, 0.00, 3.35, 3.35), (0.12, 0.46, 3.78, 2.95), (0.50, 0.90, 4.18, 2.55), (1.00, 1.23, 4.50, 2.25),
    (1.50, 1.50, 4.80, 2.03), (2.00, 1.74, 5.20, 1.87), (2.50, 1.95, 5.58, 1.74), (3.00, 2.13, 5.86, 1.64),
    (3.50, 2.28, 6.03, 1.56), (4.50, 2.54, 6.20, 1.43), (5.50, 2.71, 6.27, 1.36), (6.50, 2.80, 6.31, 1.33),
    (7.50, 2.82, 6.32, 1.33), (10.50, 2.82, 6.33, 1.33), (12.50, 2.82, 6.60, 1.33), (14.50, 2.82, 6.96, 1.33),
    (16.50, 2.82, 7.08, 1.33), (18.50, 2.82, 7.05, 1.33), (21.00, 2.82, 6.86, 1.33), (23.00, 2.82, 6.62, 1.36),
    (24.00, 2.82, 6.48, 1.47), (25.50, 2.82, 6.41, 1.86), (28.00, 2.79, 6.36, 2.68), (30.00, 2.66, 6.35, 3.36),
    (32.00, 2.42, 6.38, 4.04), (34.00, 2.09, 6.44, 4.71), (36.00, 1.70, 6.53, 5.37), (37.50, 1.36, 6.62, 5.84),
    (38.40, 1.12, 6.68, 6.10), (38.85, 0.90, 6.68, 6.24), (39.00, 0.00, 6.50, 6.45)])


def fuselage_en(s):
    """Demi-largeur, haut, bas, hauteur de la plus grande largeur, exposants haut et bas."""
    t = np.sqrt(np.asarray(s, float))
    w, zh, zb = (pchip(np.sqrt(FUSELAGE[:, 0]), FUSELAGE[:, k], t) for k in (1, 2, 3))
    zc = zb + 0.44 * (np.minimum(zh, 6.33) - zb)
    bosse = np.exp(-((np.asarray(s) - 17.7) / 5.4) ** 4)
    return w, zh, zb, zc, 2.0 + 2.2 * bosse, 2.0 + 0.4 * np.clip(np.asarray(s) / 5, 0, 1)


def fuselage():
    s = np.concatenate([np.linspace(0, 1, 13)[:-1] ** 2 * 1.5, np.linspace(1.5, 5.5, 13)[:-1],
                        np.linspace(5.5, 11.5, 7)[:-1], np.linspace(11.5, 24, 19)[:-1], np.linspace(24, 38, 17),
                        [38.4, 38.65, 38.85, 38.96, 39.0]])
    w, zh, zb, zc, eh, eb = fuselage_en(s)
    a = np.linspace(-math.pi / 2, math.pi / 2, 29)
    c, si = np.cos(a)[None], np.sin(a)[None]
    e = np.where(si > 0, eh[:, None], eb[:, None])
    y = w[:, None] * np.abs(c) ** (2 / e)
    z = zc[:, None] + np.where(si > 0, (zh - zc)[:, None], (zc - zb)[:, None]) * sp(si, e)
    y[:, [0, -1]] = 0.0
    P = np.stack([np.repeat(s[:, None], len(a), 1), y, z], axis=2)
    milieu = len(a) // 2
    u = cumul(np.linalg.norm(np.diff(P[:, milieu], axis=0), axis=1))
    v = np.concatenate([np.zeros((len(s), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], axis=1)
    v -= v[:, milieu:milieu + 1]
    uv = np.stack([np.repeat(u[:, None], len(a), 1), v], axis=2)
    axe = np.stack([s, 0 * s, zc], axis=1)
    m = np.array([1.0, -1.0, 1.0])
    # Deux plans, un par flanc : les marques ne sont pas symétriques.
    nappe(P, uv, 'fuselage-gauche', 'fuselage', axe, (3, 4))
    nappe(P * m, uv, 'fuselage-droit', 'fuselage', axe, (3, 4))


# ---------------------------------------------------------------------------
# Voilure et empennages.


def profil(n, ep, cambrure=0.0):
    """Profil NACA à quatre chiffres : abscisses (0 à 1), extrados, intrados."""
    t = (1 - np.cos(np.linspace(0, math.pi, n))) / 2
    e = 5 * ep * (0.2969 * np.sqrt(t) - 0.126 * t - 0.3516 * t ** 2 + 0.2843 * t ** 3 - 0.1015 * t ** 4)
    c = 4 * cambrure * t * (1 - t)
    e[-1] = max(e[-1], 0.002)
    return t, c + e, c - e


def bord_attaque(y):
    return 19.45 - 0.352 * (21.18 - y)


def bord_fuite(y):
    return 20.65 + 0.079 * (y - 3.8)


def aile_z(y):
    return 6.3 - np.maximum(y - 2.8, 0) * 0.048


def voilure():
    ys = np.array([1.0, 1.5, 1.9, 2.3, 2.6, 2.9, 3.2, 3.6, 4.2, 5.2, 6.4, 7.6, 9.2, 11.0, 12.8, 14.6, 16.4, 18.2, 19.8, 20.7,
                   21.0, 21.18])
    haut, bas = [], []
    for y in ys:
        ba, bf = bord_attaque(y), bord_fuite(y)
        # Emplanture : congé qui avance le bord d'attaque et épaissit le profil.
        conge = max(0.0, 1 - max(y - 2.6, 0) / 1.9) ** 2
        # Vers l'axe, l'aile rentre et plonge dans le dos du fuselage.
        dedans = min(max(2.6 - y, 0) / 1.6, 1.0)
        conge *= (1 - dedans) ** 2
        plonge = 0.75 * dedans ** 1.3
        ba, bf = ba - 0.75 * conge, bf + 0.7 * conge
        ep = (0.148 - 0.0022 * max(y - 2.8, 0)) * (1 + 0.04 * conge)
        bout = max(0.0, (y - 20.7) / 0.48)
        ep *= math.sqrt(max(1 - bout ** 2, 0.02))
        ba += 0.35 * bout ** 2 + 1.6 * dedans ** 1.7
        bf -= 1.2 * dedans
        t, h, b = profil(17, ep, 0.012)
        c = bf - ba
        haut.append(np.stack([ba + t * c, 0 * t + y, aile_z(y) - plonge + h * c], axis=1))
        bas.append(np.stack([ba + t * c, 0 * t + y, aile_z(y) - plonge + b * c], axis=1))
    haut, bas = np.array(haut), np.array(bas)
    for P, plan, sens in ((haut, 'aile-dessus', (0, 0, 1)), (bas, 'aile-dessous', (0, 0, -1))):
        nappe(P, P[..., [1, 0]], plan, plan, sens, (3, 4), miroir=True)
    # Saumon et bord de fuite : fermés par des bandes entre extrados et intrados.
    P = np.stack([haut[-1], bas[-1]])
    nappe(P, P[..., [0, 2]], 'saumon', 'uni', (0, 1, 0), (1, 4), miroir=True)
    P = np.stack([haut[:, -1], bas[:, -1]])
    nappe(P, np.stack([P[..., 1], P[..., 2] * 0 + np.array([[0.0], [0.05]])], axis=2), 'bord-de-fuite', 'uni',
          (1, 0, 0), (1, 3), miroir=True)
    # Nacelle de bout d'aile (brouilleurs, feux).
    peau([anneau(s, 21.05, r, r, 5.47 - r, 5.47 + r, 2.0, 10) for s, r in
          ((19.35, 0.0), (19.42, 0.06), (19.7, 0.11), (20.6, 0.13), (22.0, 0.11), (22.35, 0.05), (22.4, 0.0))],
         'bout', 'bout', (2, 2), miroir=True)
    # Carénages des rails de volets.
    for y in (4.6, 8.5, 11.0, 14.4):
        ba, bf = bord_attaque(y), bord_fuite(y)
        c = bf - ba
        z = aile_z(y)
        cles = [(0.42, 0.0, -0.05, -0.05), (0.5, 0.09, 0.0, -0.17), (0.65, 0.15, 0.0, -0.42), (0.85, 0.15, 0.02, -0.5),
                (1.0, 0.11, 0.0, -0.44), (1.12, 0.05, -0.12, -0.34), (1.18, 0.0, -0.28, -0.28)]
        peau([anneau(ba + a * c, y, w, w, z + b - 0.02, z + h - 0.02, 2.2, 10) for a, w, h, b in cles],
             f'rail-{y}', 'uni', (2, 2), miroir=True)


def derive():
    zs = np.array([6.2, 6.45, 6.6, 6.8, 7.1, 7.6, 8.5, 9.6, 10.8, 12.0, 12.8, 13.5])
    cote = []
    for z in zs:
        ba = 31.7 + (z - 6.9) * 0.665 - 1.5 * math.exp(-max(z - 6.35, 0) / 0.32)
        bf = 38.35 + (z - 6.9) * 0.655
        t, h, _ = profil(17, 0.125 * min(1.0, 6.6 / (bf - ba)))
        cote.append(np.stack([ba + t * (bf - ba), h * (bf - ba), 0 * t + z], axis=1))
    P = np.array(cote)
    nappe(P, P[..., [0, 2]], 'derive', 'derive', (0, 1, 0), (3, 4), miroir=True)
    b = np.stack([P[:, -1], P[:, -1] * np.array([1.0, -1.0, 1.0])])
    nappe(b, np.stack([b[..., 2], b[..., 1]], axis=2), 'derive-fuite', 'uni', (1, 0, 0), (1, 3))
    # Fuseau de jonction, au sommet.
    cles = [(35.98, 0.0, 13.5, 13.5), (36.05, 0.14, 13.86, 13.2), (36.25, 0.26, 14.2, 13.0), (36.6, 0.36, 14.48, 12.92),
            (37.2, 0.43, 14.66, 12.9), (38.2, 0.46, 14.62, 12.95), (39.5, 0.46, 14.42, 13.05), (41.0, 0.39, 14.18, 13.15),
            (42.3, 0.24, 13.97, 13.36), (43.0, 0.1, 13.85, 13.58), (43.25, 0.0, 13.74, 13.72)]
    peau([anneau(s, 0, w, w, b, h, 2.8, 20) for s, w, h, b in cles], 'fuseau', 'fuseau', (2, 4))
    ys = np.array([0.2, 0.7, 1.6, 2.8, 4.2, 5.6, 7.0, 8.0, 8.6, 9.0, 9.25, 9.36])
    haut, bas = [], []
    for y in ys:
        bout = max(0.0, (y - 7.6) / 1.76)
        ba, bf = 36.35 + 0.72 * y + 1.45 * bout ** 2.4, 41.25 + 0.405 * y
        t, h, b = profil(13, 0.115 * math.sqrt(max(1 - bout ** 6, 0.05)))
        z = 13.86 - 0.014 * y
        haut.append(np.stack([ba + t * (bf - ba), 0 * t + y, z + h * (bf - ba)], axis=1))
        bas.append(np.stack([ba + t * (bf - ba), 0 * t + y, z + b * (bf - ba)], axis=1))
    haut, bas = np.array(haut), np.array(bas)
    nappe(haut, haut[..., [1, 0]], 'plan-dessus', 'plan', (0, 0, 1), (3, 3), miroir=True)
    nappe(bas, bas[..., [1, 0]], 'plan-dessous', 'plan', (0, 0, -1), (3, 3), miroir=True)
    P = np.stack([haut[-1], bas[-1]])
    nappe(P, P[..., [0, 2]], 'plan-bout', 'uni', (0, 1, 0), (1, 3), miroir=True)
    P = np.stack([haut[:, -1], bas[:, -1]])
    nappe(P, np.stack([P[..., 1], P[..., 2] * 0 + np.array([[0.0], [0.05]])], axis=2), 'plan-fuite', 'uni', (1, 0, 0),
          (1, 3), miroir=True)


# ---------------------------------------------------------------------------
# Moteurs et hélices.

# y, plan de l'hélice (s), hauteur de l'axe, sens des pales de l'aile gauche.
MOTEURS = [(6.93, 11.6, 5.42, 1), (12.85, 13.15, 5.08, -1)]
RAYON_HELICE = 2.665


def moteur(y, s0, z0):
    A = lambda cles, e, n: [anneau(s0 + d, y, g, g, z0 + b, z0 + h, e, n) for d, g, h, b in cles]
    q = lambda P: np.asarray(P) - np.array([s0, y, z0])
    corps = A([(0.3, 0.0, 0.0, 0.0), (0.3, 0.5, 0.5, -0.5), (0.36, 0.55, 0.55, -0.56), (0.55, 0.61, 0.62, -0.72),
               (1.0, 0.71, 0.75, -0.97), (1.7, 0.79, 0.86, -1.08), (2.6, 0.82, 0.92, -1.1), (3.6, 0.82, 0.95, -1.07),
               (4.5, 0.78, 0.95, -0.96), (5.3, 0.69, 0.93, -0.7), (6.1, 0.55, 0.88, -0.26), (6.9, 0.36, 0.8, 0.2),
               (7.5, 0.15, 0.76, 0.5), (7.7, 0.0, 0.7, 0.68)], 2.35, 28)
    peau(corps, 'nacelle', 'nacelle', (3, 4), q=q(corps), miroir=True)
    # Entrée d'air sous le cône : lèvre, puis conduit sombre.
    levre = A([(1.7, 0.5, -0.6, -1.12), (0.9, 0.48, -0.5, -1.13), (0.5, 0.43, -0.53, -1.07), (0.42, 0.39, -0.57, -1.03),
               (0.46, 0.35, -0.61, -0.99)], 2.5, 20)
    peau(levre, 'levre', 'levre', (2, 4), q=q(levre), miroir=True)
    fond = A([(0.46, 0.35, -0.61, -0.99), (0.9, 0.3, -0.66, -0.94), (0.9, 0.0, -0.8, -0.8)], 2.5, 20)
    peau(fond, 'conduit', 'noir', (1, 4), miroir=True)
    inverser(2)
    # Tuyère d'échappement, sur le flanc extérieur.
    e = [(4.0, 0.0), (4.3, 0.15), (5.0, 0.24), (5.9, 0.23), (6.15, 0.21)]
    ann = [anneau(s0 + d, y + 0.36 + 0.035 * k, r, r, z0 - 0.42 - 1.1 * r - 0.03 * k, z0 - 0.42 + 0.9 * r - 0.03 * k, 2.8, 14)
           for k, (d, r) in enumerate(e)]
    peau(ann, 'tuyere', 'tuyere', (2, 2), q=q(ann), miroir=True)
    k = len(e) - 1
    peau([ann[-1], anneau(s0 + 5.7, y + 0.49, 0.17, 0.17, z0 - 0.74, z0 - 0.4, 2.8, 14),
          anneau(s0 + 5.7, y + 0.49, 0.0, 0.0, z0 - 0.57, z0 - 0.57, 2.8, 14)], 'tuyere-fond', 'noir', (1, 2), miroir=True)
    inverser(2)
    # Prise d'air du refroidisseur, sur le dessus.
    peau([anneau(s0 + d, y, g, g, z0 + b, z0 + h, 2.4, 12) for d, g, h, b in
          ((1.3, 0.0, 0.82, 0.8), (1.32, 0.15, 0.95, 0.72), (1.8, 0.17, 1.01, 0.75), (2.6, 0.12, 0.98, 0.8), (3.0, 0.0, 0.9, 0.88))],
         'ecope', 'ecope', (1, 3), miroir=True)


def helice(piece, y, s0, z0, sens):
    """Cône et huit pales en cimeterre, dans la pièce `piece` ; `sens` : miroir des pales."""
    o = np.array([s0, y, z0])
    d = 1 - np.cos(np.linspace(0, math.pi / 2, 9))
    prof = [(-1.12 + 1.12 * t, 0.56 * math.sqrt(max(1 - (1 - t) ** 2.2, 0))) for t in d] + [(0.27, 0.55), (0.28, 0.0)]
    A = [anneau(s0 + a, y, r, r, z0 - r, z0 + r, 2.0, 24) for a, r in prof]
    peau(A, 'cone', 'cone', (2, 4), piece=piece)
    r = np.array([0.42, 0.62, 0.85, 1.1, 1.4, 1.7, 1.95, 2.15, 2.33, 2.47, 2.57, 2.63, RAYON_HELICE])
    corde = np.interp(r, [0.42, 0.62, 0.9, 1.5, 2.0, 2.33, 2.55, 2.63, RAYON_HELICE],
                      [0.24, 0.34, 0.42, 0.53, 0.52, 0.44, 0.3, 0.2, 0.05])
    fleche = pchip([0.42, 0.9, 1.5, 2.0, 2.4, RAYON_HELICE], [0.0, 0.05, 0.1, 0.05, -0.1, -0.33], r)
    calage = np.radians(np.interp(r, [0.42, 1.0, 1.8, RAYON_HELICE], [70, 60, 48, 38]))
    ep = np.interp(r, [0.42, 0.7, 1.2, 2.0, RAYON_HELICE], [0.42, 0.24, 0.11, 0.06, 0.05])
    n = 7
    faces = [[], []]
    for i in range(len(r)):
        t, h, b = profil(n, ep[i], 0.02)
        for f, e in zip(faces, (h, b)):
            c = (0.5 - t) * corde[i] + fleche[i]        # vers le sens de rotation
            e_ = e * corde[i]                           # épaisseur, vers l'avant
            tang = c * math.cos(calage[i]) - e_ * math.sin(calage[i])
            avant = (0.5 - t) * corde[i] * math.sin(calage[i]) + e_ * math.cos(calage[i])
            f.append(np.stack([-avant - 0.2, tang * sens, 0 * t + r[i]], axis=1))
    normale = np.array([-math.cos(0.9), -math.sin(0.9) * sens, 0.0])
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
        for f, nom, g in zip(faces, ('pale-avant', 'pale-arriere'), (1, -1)):
            L = np.array(f)
            t = np.repeat(np.linspace(0, 1, n)[None], len(r), 0)
            t = (1 - np.cos(t * math.pi)) / 2
            uv = np.stack([np.repeat(r[:, None], n, 1), fleche[:, None] + (0.5 - t) * corde[:, None]], axis=2)
            peinture = np.stack([np.repeat(r[:, None], n, 1), t, 0 * t], axis=2)
            nappe(L @ R.T + o, uv, nom, 'pale', R @ (normale * g), (4, 6), q=peinture, piece=piece, densite=2.0)


# ---------------------------------------------------------------------------
# Train, carénages, accessoires.


def roue(s, y, r, l, plan, miroir=True):
    """Roue d'axe Y posée au sol : pneu, flanc, jante creuse."""
    p = [(0.0, 0.36), (0.17, 0.36), (0.21, 0.3), (0.5, 0.32), (0.56, 0.44), (0.74, 0.5), (0.95, 0.42),
         (1.0, 0.0)]
    p = p + [(a, -b) for a, b in p[-2::-1]]
    t = np.linspace(0, 2 * math.pi, 21)
    A = np.array([np.stack([s + a * r * np.cos(t), 0 * t + y + b * l, r + a * r * np.sin(t)], axis=1) for a, b in p])
    q = np.array([np.stack([0 * t + a, 0 * t + b, t], axis=1) for a, b in p])
    u = cumul([math.hypot((p[i + 1][0] - p[i][0]) * r, (p[i + 1][1] - p[i][1]) * l) for i in range(len(p) - 1)])
    v = np.outer([a for a, _ in p], (t - math.pi) * r)
    centre = np.repeat([[s, y, r]], len(p), 0)
    nappe(A, np.stack([np.repeat(u[:, None], 21, 1), v], axis=2), plan, 'roue', centre, (4, 4), q=q, miroir=miroir)


def en_pieces(debut, gauche, droite):
    """Range les nappes ajoutées depuis `debut` dans la pièce de leur côté."""
    for n in NAPPES[debut:]:
        n.piece = gauche if n.P[..., 1].mean() > 0 else droite


def trains():
    # Carénages latéraux : demi-largeur extérieure, haut, bas.
    cles = [(11.9, 2.2, 1.95, 1.9), (12.05, 2.55, 2.3, 1.6), (12.5, 2.98, 2.62, 1.32), (13.2, 3.4, 2.9, 1.12),
            (14.2, 3.7, 3.08, 1.0), (15.5, 3.84, 3.16, 0.95), (17.5, 3.88, 3.18, 0.94), (19.5, 3.88, 3.18, 0.94),
            (21.0, 3.82, 3.12, 0.97), (22.0, 3.62, 2.95, 1.08), (23.0, 3.2, 2.62, 1.28), (23.9, 2.72, 2.25, 1.5),
            (24.6, 2.3, 1.98, 1.7)]
    peau([anneau(s, 2.3, yo - 2.3 + 1e-3, 0.8, zb, zh, 2.9, 32) for s, yo, zh, zb in cles], 'carenage', 'carenage',
         (2, 4), miroir=True)
    # Trains principaux : trois jambes de deux roues par côté, et leurs trappes ouvertes.
    debut = len(NAPPES)
    for k, s in enumerate((16.35, 17.95, 19.55)):
        for y in (2.62, 3.42):
            roue(s, y, 0.6, 0.42, 'roue')
        tube((s, 2.62, 0.6), (s, 3.42, 0.6), 0.09, 0.09, 'essieu', 'metal', miroir=True)
        tube((s, 3.02, 0.6), (s - 0.55, 3.02, 1.25), 0.13, 0.15, 'balancier', 'metal', miroir=True)
        tube((s, 3.02, 0.72), (s + 0.05, 3.02, 1.3), 0.07, 0.09, 'amortisseur', 'chrome', miroir=True)
    dalle([(15.3, 3.8, 1.05), (20.6, 3.8, 1.05), (20.4, 4.38, 0.72), (15.5, 4.38, 0.72)], 0.05, 'trappe', 'uni', miroir=True)
    dalle([(15.3, 2.2, 1.02), (20.6, 2.2, 1.02), (20.5, 2.12, 0.62), (15.4, 2.12, 0.62)], 0.05, 'trappe-int', 'uni',
          miroir=True)
    en_pieces(debut, GAUCHE, DROITE)
    # Logement sombre au-dessus des roues.
    debut = len(NAPPES)
    dalle([(15.3, 2.25, 0.936), (20.6, 2.25, 0.936), (20.6, 3.74, 0.936), (15.3, 3.74, 0.936)], 0.012, 'logement', 'noir',
          miroir=True)
    en_pieces(debut, LOGE_GAUCHE, LOGE_DROITE)
    # Train avant : jambe, compas, vérin, deux roues, deux trappes.
    debut = len(NAPPES)
    roue(5.2, 0.39, 0.52, 0.36, 'roue-avant')
    tube((5.2, -0.39, 0.52), (5.2, 0.39, 0.52), 0.07, 0.07, 'essieu-avant', 'metal')
    tube((5.2, 0, 0.45), (5.12, 0, 1.05), 0.075, 0.075, 'jambe-avant', 'chrome', n=12)
    tube((5.12, 0, 0.95), (5.0, 0, 1.75), 0.12, 0.13, 'fut-avant', 'metal', n=12)
    tube((5.1, 0, 1.0), (4.2, 0, 1.6), 0.06, 0.06, 'contrefiche', 'metal', n=8)
    tube((5.18, 0, 0.6), (5.45, 0, 0.82), 0.035, 0.03, 'compas-bas', 'metal', n=6, pas=(0, 0))
    tube((5.45, 0, 0.82), (5.1, 0, 1.05), 0.03, 0.035, 'compas-haut', 'metal', n=6, pas=(0, 0))
    tube((5.02, 0.16, 1.12), (4.94, 0.16, 1.12), 0.08, 0.09, 'phare-avant', 'phare', pas=(0, 0), miroir=True)
    dalle([(3.9, 0.6, 1.5), (5.75, 0.6, 1.4), (5.65, 0.98, 0.98), (4.1, 0.98, 1.06)], 0.04, 'trappe-avant', 'uni', miroir=True)
    en_pieces(debut, AVANT, AVANT)
    dalle([(3.9, -0.56, 1.475), (5.75, -0.56, 1.362), (5.75, 0.56, 1.362), (3.9, 0.56, 1.475)], 0.02, 'logement-avant', 'noir', piece=LOGE_AVANT)


def accessoires():
    # Perche de ravitaillement, à gauche du toit, et son carénage.
    ligne = [(9.0, 0.0, 0.0, 6.28), (8.0, 0.10, 0.05, 6.3), (6.5, 0.16, 0.12, 6.32), (5.0, 0.2, 0.17, 6.29),
             (4.0, 0.2, 0.19, 6.22), (3.2, 0.17, 0.17, 6.16), (2.4, 0.13, 0.13, 6.12), (1.0, 0.105, 0.105, 6.04),
             (0.1, 0.09, 0.09, 5.98), (-0.05, 0.065, 0.065, 5.97), (-0.42, 0.055, 0.055, 5.945), (-0.5, 0.0, 0.0, 5.94)]
    A = [anneau(s, 0.55, w, w, z - h, z + h, 2.0, 12) for s, w, h, z in ligne]
    peau(A, 'perche', 'perche', (2, 3))
    # Antennes lames et dômes de l'épine dorsale et du ventre.
    def lame(s, y, z, h, c, plan, bas=False):
        g = -1 if bas else 1
        f = lambda k: anneau(0, 0, 1, 1, -1, 1, 2, 8)[:, 1:] * np.array([[0.025 * k, 0.5 * c * k]])
        A = []
        for dz, k, rec in ((-0.05, 1.0, 0.0), (h, 0.6, 0.3 * h), (h, 0.0, 0.3 * h)):
            p = f(k)
            A.append(np.stack([s + rec + p[:, 1], y + p[:, 0], 0 * p[:, 0] + z + g * dz], axis=1))
        peau(A, plan, 'antenne', (0, 0))
    haut = lambda s: float(fuselage_en(s)[1])
    ventre = lambda s: float(fuselage_en(s)[2])
    for i, (s, h) in enumerate(((7.4, 0.38), (9.6, 0.42), (11.6, 0.3), (24.6, 0.32), (27.2, 0.4), (29.4, 0.25))):
        lame(s, 0.0, haut(s), h, 0.34, f'lame-{i}')
    for i, (s, h) in enumerate(((8.2, 0.3), (10.4, 0.34), (13.0, 0.22), (22.4, 0.3))):
        lame(s, 0.0, ventre(s), h, 0.3, f'lame-v{i}', True)
    for s, r, h, plan in ((13.2, 0.42, 0.16, 'dome-1'), (22.6, 0.5, 0.2, 'dome-2')):
        z = haut(s)
        A = []
        for t in np.linspace(0, math.pi, 9):
            w = r * math.sin(t) ** 0.7 * 0.7
            sx = s - 1.6 * r * math.cos(t)
            zz = haut(sx)
            A.append(anneau(sx, 0, w, w, zz - 0.1, zz + h * math.sin(t), 2.0, 10))
        peau(A, plan, 'uni', (2, 2))
    # Feux anticollision.
    for s, z, g, plan in ((20.6, haut(20.6), 1, 'feu-haut'), (15.0, 1.33, -1, 'feu-bas')):
        tube((s, 0, z - 0.03 * g), (s, 0, z + 0.13 * g), 0.09, 0.06, plan, 'feu', n=8, pas=(0, 0))
    # Sondes de pression, de part et d'autre du nez.
    for k, (s, z) in enumerate(((2.35, 3.55), (2.55, 3.2), (2.3, 2.9))):
        w, zh, zb, zc, eh, eb = (float(x) for x in fuselage_en(s))
        d = (z - zc) / ((zh - zc) if z > zc else (zc - zb))
        y = w * (1 - abs(d) ** (eh if z > zc else eb)) ** (1 / (eh if z > zc else eb))
        tube((s, y - 0.03, z), (s - 0.03, y + 0.13, z), 0.02, 0.016, f'sonde-{k}', 'metal', n=6, pas=(0, 0), miroir=True)
        tube((s + 0.02, y + 0.13, z), (s - 0.24, y + 0.13, z), 0.016, 0.01, f'pitot-{k}', 'metal', n=6, pas=(0, 0), miroir=True)
    # Détecteurs de départ de missile et lance-leurres, à l'arrière des carénages.
    tube((23.3, 3.02, 2.1), (24.5, 3.12, 2.16), 0.17, 0.15, 'detecteur', 'uni', n=12, miroir=True)
    tube((24.5, 3.12, 2.16), (24.72, 3.14, 2.17), 0.15, 0.08, 'detecteur-tete', 'noir', n=12, miroir=True)
    # Essuie-glaces.
    tube((1.62, 0.3, 4.93), (2.2, 0.72, 5.27), 0.014, 0.01, 'essuie', 'noir', n=4, pas=(0, 0), miroir=True)
    # Déflecteurs des portes de saut.
    dalle([(23.1, 2.84, 2.3), (23.1, 2.84, 4.2), (23.5, 2.93, 4.15), (23.5, 2.93, 2.35)], 0.03, 'deflecteur', 'uni', (1, 1),
          miroir=True)


# ---------------------------------------------------------------------------
# Peinture.

GRIS = np.array((126, 133, 139)) / 255
GRIS_DESSOUS = np.array((134, 141, 146)) / 255
RADOME = np.array((48, 50, 54)) / 255
MARQUE = np.array((78, 84, 90)) / 255


def cocarde(t, d, r):
    """Cocarde de l'armée de l'Air : bleu au centre, blanc, rouge, liseré jaune."""
    t.pose(d - r * 1.08, JAUNE)
    t.pose(d - r, ROUGE_FR)
    t.pose(d - r * 0.68, BLANC_FR)
    t.pose(d - r * 0.36, BLEU_FR)


def peindre_fuselage(q, flou):
    s, y, z = q.T
    g = y >= 0          # flanc gauche
    ay = np.abs(y)
    t = Toile(len(q), GRIS, flou)
    # Ventre un peu plus clair, dos un peu plus terne.
    t.pose((z - 2.2) * 0.3, GRIS_DESSOUS, 0.7)
    cadres = [3.2, 4.6, 6.0, 7.7, 9.4, 11.3, 13.2, 15.2, 17.2, 19.2, 21.2, 23.2, 25.6, 27.8, 30.0, 32.2, 34.4, 36.4, 38.0]
    w, zh, zb, zc, _, _ = fuselage_en(np.linspace(0, 39, 400))
    bas, haut = np.interp(s, np.linspace(0, 39, 400), zb), np.interp(s, np.linspace(0, 39, 400), zh)
    hr = (z - bas) / np.maximum(haut - bas, 0.05)       # hauteur relative, 0 au ventre, 1 au dos
    toles(t, s, hr * 5.0, cadres, [0.35, 1.25, 2.2, 3.3, 4.3, 4.85], 1)
    patine(t, q, 11)
    # Rivets : pointillés le long des joints de cadres.
    for x in cadres:
        for c in (-0.05, 0.05):
            t.trait(s - x - c, l=0.004, force=0.16, ou=(np.sin(z * 2 * math.pi / 0.09) > 0))
    # Carénage voilure-fuselage.
    t.trait(poly(s, z, [(11.2, 7.4), (11.2, 6.02), (12.8, 5.62), (15.0, 5.42), (21.5, 5.42), (24.2, 5.75), (25.6, 6.15),
                        (25.6, 7.4)]), force=0.6, l=0.01)
    for x in (13.6, 16.0, 18.6, 21.0, 23.2):
        t.trait(s - x, force=0.35, l=0.006, ou=(z > 5.45))
    # Prises d'air NACA du carénage.
    for x, h in ((12.55, 6.1), (13.35, 6.25), (22.9, 6.0)):
        t.pose(poly(s, z, [(x, h - 0.02), (x, h + 0.02), (x + 0.42, h + 0.14), (x + 0.42, h - 0.14)]), NOIR, 0.9)
    # Rampe et porte arrière.
    ventral = z < bas + 0.42 * (haut - bas)
    t.trait(ay - np.interp(s, [24.7, 30.5, 35.2], [1.95, 1.9, 1.05]), force=0.8, l=0.014,
            ou=ventral & (s > 24.7) & (s < 35.2))
    for x in (24.7, 30.2, 35.2):
        t.trait(s - x, force=0.8, l=0.014, ou=ventral & (ay < np.interp(x, [24.7, 30.5, 35.2], [1.95, 1.9, 1.05])))
    # Traînées sombres : ventre derrière le train, rampe.
    k = np.exp(-((s - 25.5) / 5.0) ** 2) * np.exp(-((ay - 1.2) / 1.1) ** 2) * (z < bas + 1.0)
    t.eclat(-0.16 * k * (0.7 + 0.5 * bruit(q * np.array((0.4, 5, 5)), 31)))
    k = np.clip((s - 5.8) / 1.0, 0, 1) * np.exp(-np.maximum(s - 6, 0) / 5) * np.exp(-(ay / 0.5) ** 2) * (z < 1.9)
    t.eclat(-0.2 * k)
    # Coulures sous les joints.
    k = np.clip(bruit(np.stack([s * 5.0, z * 0.35, ay * 0.1], 1), 41), 0, 1) ** 2 * (hr > 0.15) * (hr < 0.8)
    t.eclat(-0.07 * k)

    def ouverture(x0, x1, z0, z1, r, blanc=True, ou=True):
        d = np.where(ou, boite(s, z, x0, x1, z0, z1, r), 9.0)
        t.trait(d, force=0.95, l=0.013)
        if blanc:
            t.trait(d - 0.07, couleur=BLANC_FR, l=0.016, force=0.55)
        return d
    # Porte d'équipage (gauche) et son hublot ; issue de secours (droite).
    ouverture(6.05, 6.98, 1.75, 3.75, 0.16, ou=g)
    t.pose(np.where(g, boite(s, z, 6.72, 6.85, 2.72, 2.84, 0.03), 9), NOIR)
    ouverture(6.05, 6.85, 3.0, 4.3, 0.14, ou=~g)
    # Portes de saut, une par flanc.
    ouverture(24.0, 24.95, 2.42, 4.35, 0.14)
    t.pose(boite(s, z, 24.3, 24.65, 3.5, 3.86, 0.12), VITRE)
    # Hublots.
    for x, h in ((9.2, 3.95), (11.95, 3.95), (22.2, 3.95), (27.6, 4.55)):
        d = np.hypot(s - x, z - h)
        t.trait(d - 0.2, l=0.012, force=0.7)
        t.pose(d - 0.145, VITRE)
    # Trappes de visite.
    for x0, x1, z0, z1, cote in ((3.7, 4.25, 3.3, 4.25, 0), (4.55, 4.9, 3.9, 4.25, 0), (8.0, 8.7, 2.0, 2.45, 1), (8.1, 8.6, 2.1, 2.6, -1),
                                 (10.0, 10.6, 4.7, 5.05, 0), (26.4, 27.0, 3.2, 3.6, 0), (28.6, 29.1, 4.2, 4.55, 0),
                                 (33.4, 34.2, 5.3, 5.7, 0), (36.6, 37.3, 5.95, 6.25, 0)):
        d = boite(s, z, x0, x1, z0, z1, 0.04)
        if cote:
            d = np.where(g == (cote > 0), d, 9.0)
        t.pose(d, GRIS * 1.03, 0.4)
        t.trait(d, force=0.75, l=0.009)
    # Issues du toit.
    for x in (5.0, 25.2):
        d = boite(s, y, x, x + 0.75, -0.95 if x < 6 else -0.4, -0.2 if x < 6 else 0.4, 0.1)
        d = np.where(z > haut - 0.5, d, 9.0)
        t.trait(d, force=0.85, l=0.012)
        t.trait(d - 0.06, couleur=JAUNE, l=0.012, force=0.5)
    # Prises de pression statique, cerclées de rouge.
    for x, h in ((3.05, 3.05), (3.35, 3.05), (5.0, 2.8)):
        d = np.hypot(s - x, z - h)
        t.trait(d - 0.09, couleur=ROUGE_FR, l=0.014, force=0.8)
        t.pose(d - 0.03, METAL)
    # Bande jaune : plan des hélices intérieures.
    t.pose(np.where((z > 1.75) & (z < 4.7), np.abs(s - 11.6) - 0.085, 9.0), JAUNE, 0.92)
    # Trappe du train avant.
    t.trait(np.where(z < 2.0, boite(s, y, 3.9, 5.75, -0.6, 0.6), 9.0), force=0.9, l=0.013)
    # Radôme, et la bande antireflet qui remonte vers le pare-brise.
    t.pose(s - (1.42 + 0.05 * (z - 3.4)), RADOME)
    t.trait(s - (1.42 + 0.05 * (z - 3.4)), couleur=NOIR, l=0.012, force=0.8)
    rad = s < 1.42
    t.eclat(np.where(rad, 0.1 * bruit(q * 2.2, 5) + 0.05 * bruit(q * 14, 6), 0))
    for a in (-0.95, -0.35, 0.35, 0.95):           # parafoudres
        ang = np.arctan2(z - 3.35, y)
        t.trait(np.where(rad & (s > 0.45), (np.abs(ang - (math.pi / 2 + a * 1.9)) * np.hypot(y, z - 3.35)), 9.0),
                couleur=METAL, l=0.004, force=0.4)
    # Pare-brise (vu de face) et vitres latérales (vues de côté).
    avant = (s > 1.45) & (s < 3.3)
    vitres = [np.where(avant, poly(ay, z, [(0.07, 4.96), (0.9, 4.86), (1.06, 5.02), (0.98, 5.42), (0.9, 5.5), (0.07, 5.66)]), 9.0),
              poly(s, z, [(2.33, 4.9), (2.98, 4.86), (3.06, 5.5), (2.92, 5.56), (2.72, 5.44)]),
              poly(s, z, [(3.2, 4.86), (3.86, 4.86), (3.92, 4.94), (3.92, 5.48), (3.84, 5.58), (3.28, 5.55)])]
    d = np.minimum.reduce(vitres)
    t.pose(d - 0.075, GRIS * 0.72)
    t.trait(d - 0.075, force=0.8, l=0.01)
    t.pose(d - 0.012, NOIR)
    # Verre : reflet du ciel vers le haut de chaque vitre.
    ciel = np.clip((z - 4.85) / 0.8, 0, 1)[:, None]
    verre = VITRE * (1 - ciel) + np.array((86, 104, 118)) / 255 * ciel
    a = np.clip(0.5 - (d + 0.012) / flou, 0, 1)[:, None]
    reflet = (np.sin((s * 1.2 + z * 2.6) * 4.2) > 0.72)[:, None] * 0.12
    t.c += ((verre + reflet) - t.c) * a.astype(np.float32)
    # Marques : texte lu de la gauche vers la droite sur chaque flanc.
    def ecrire(chaine, h, s0, z0, couleur, force, cote):
        lire, l = texte(chaine, h)
        m = lire(s - s0 if cote > 0 else (s0 + l) - s, z - z0) * (g == (cote > 0)) * force
        t.c += (np.asarray(couleur, np.float32) - t.c) * m[:, None].astype(np.float32)
    for c in (1, -1):
        ecrire("ARMÉE DE L'AIR", 0.27, 6.9, 5.12, MARQUE, 0.95, c)
        ecrire("ET DE L'ESPACE", 0.27, 6.9, 4.72, MARQUE, 0.95, c)
        ecrire('F-RBLB', 0.42, 31.0, 4.98, MARQUE, 0.95, c)
    cocarde(t, np.hypot(s - 30.35, z - 5.18), 0.4)
    # Trappes sombres de l'APU et de l'échappement de queue.
    t.pose(np.where(np.abs(z - 6.35) < 0.14, np.abs(s - 37.9) - 0.14, 9.0), NOIR, 0.8)
    return t.c


def peindre_aile(q, flou, dessus):
    s, y, z = q.T
    y = np.abs(y)
    ba, bf = bord_attaque(y), bord_fuite(y)
    c = (s - ba) / (bf - ba)            # corde relative
    t = Toile(len(q), GRIS if dessus else GRIS_DESSOUS, flou)
    long = [0.14, 0.4, 0.58] if dessus else [0.14, 0.32, 0.52, 0.66]
    travees = [3.4, 5.0, 6.9, 8.9, 10.9, 12.85, 14.9, 17.0, 19.0, 20.6]
    for x in long:
        t.trait((c - x) * (bf - ba), force=0.4, l=0.006)
    for x in travees:
        t.trait(y - x, force=0.38, l=0.006, ou=(c < 0.72))
    i, j = np.searchsorted(long, c), np.searchsorted(travees, y)
    h = np.sin(i * 91.7 + j * 47.3 + dessus * 7.7) * 43758.5
    t.eclat((h - np.floor(h) - 0.5) * 0.045)
    patine(t, q, 51 if dessus else 57, (0.35, 2.4, 1.0))
    # Volets, ailerons, déporteurs.
    corde = bf - ba
    ligne = (c - 0.73) * corde
    t.trait(ligne, couleur=NOIR, force=0.8, l=0.016, ou=(y > 3.3) & (y < 20.3))
    for x in (3.3, 9.6, 15.3, 20.3):
        t.trait(y - x, couleur=NOIR, force=0.75, l=0.014, ou=(c > 0.73))
    if dessus:
        t.trait((c - 0.6) * corde, force=0.75, l=0.01, ou=(y > 4.4) & (y < 15.0))
        for x in np.linspace(4.4, 15.0, 6):
            t.trait(y - x, force=0.75, l=0.01, ou=(c > 0.6) & (c < 0.73))
        # Zone de marche, à l'emplanture.
        t.trait(np.where(c < 0.62, y - 4.9, 9), couleur=NOIR, force=0.35, l=0.014, ou=(c > 0.15))
    else:
        # Trappes de réservoir ovales.
        for x in np.arange(4.4, 19.5, 1.25):
            for k in (0.23, 0.44):
                d = (np.hypot((y - x) / 0.34, (c - k) * corde / 0.2) - 1) * 0.2
                t.trait(d, force=0.6, l=0.008)
        # Suie des échappements.
        for ym in (6.93 + 0.55, 12.85 + 0.55):
            k = np.exp(-((y - ym) / 0.5) ** 2) * np.clip((c - 0.35) * 3, 0, 1)
            t.eclat(-0.3 * k * (0.8 + 0.4 * bruit(q * np.array((0.5, 6, 1)), 71)))
    # Bord d'attaque dégivré, plus clair et usé.
    t.pose((c - 0.055) * corde, GRIS * 1.13, 0.75)
    t.trait((c - 0.055) * corde, force=0.6, l=0.008)
    k = np.clip(1 - c / 0.03, 0, 1) * np.clip(bruit(q * 5.0, 77) + 0.2, 0, 1)
    t.eclat(-0.05 * k)
    # Traînées d'huile vers l'arrière.
    k = np.clip(bruit(np.stack([s * 0.3, y * 6.0, z * 0], 1), 81), 0, 1) ** 2 * np.clip(c * 1.5, 0, 1)
    t.eclat(-0.09 * k)
    cocarde(t, np.hypot(y - 18.1, (c - 0.4) * corde), 0.42)
    return t.c


def peindre_derive(q, flou):
    s, y, z = q.T
    ba, bf = 31.7 + (z - 6.9) * 0.665, 38.35 + (z - 6.9) * 0.655
    c = (s - ba) / (bf - ba)
    t = Toile(len(q), GRIS, flou)
    toles(t, c, z, [0.12, 0.42, 0.66], [7.0, 8.3, 9.7, 11.1, 12.4], 5)
    patine(t, q, 91, (0.6, 1.0, 1.4))
    t.trait((c - 0.7) * 6.6, couleur=NOIR, force=0.8, l=0.016, ou=(z > 7.0))
    t.trait(z - 9.9, couleur=NOIR, force=0.75, l=0.014, ou=(c > 0.7))
    t.trait(z - 7.0, force=0.8, l=0.012)
    t.pose((c - 0.045) * 6.6, GRIS * 1.1, 0.6)
    k = np.clip(bruit(np.stack([s * 0.4, y * 0, z * 6.0], 1), 95), 0, 1) ** 2
    t.eclat(-0.07 * k * np.clip(c * 1.5, 0, 1))
    # Drapeau : bleu vers l'avant sur les deux faces.
    x, h = s - 36.75, z - 11.35
    for k, col in enumerate((BLEU_FR, BLANC_FR, ROUGE_FR)):
        t.pose(boite(x, h, k * 0.33, (k + 1) * 0.33 + 0.004, 0, 0.66), col)
    return t.c


def peindre_plan(q, flou):
    s, y, z = q.T
    y = np.abs(y)
    ba, bf = 36.35 + 0.72 * y, 41.25 + 0.405 * y
    c = (s - ba) / (bf - ba)
    t = Toile(len(q), GRIS, flou)
    toles(t, c, y, [0.12, 0.45], [1.6, 3.4, 5.2, 7.0, 8.3], 6)
    patine(t, q, 101, (0.5, 2.0, 1.0))
    t.trait((c - 0.68) * (bf - ba), couleur=NOIR, force=0.8, l=0.015, ou=(y > 0.8) & (y < 8.3))
    t.trait(y - 8.3, couleur=NOIR, force=0.7, l=0.012, ou=(c > 0.68))
    t.pose((c - 0.05) * (bf - ba), GRIS * 1.1, 0.6)
    return t.c


def peindre_nacelle(q, flou):
    d, y, z = q.T
    t = Toile(len(q), GRIS * 0.97, flou)
    toles(t, d, z, [0.62, 1.55, 3.1, 4.6, 5.6], [-0.62, 0.05, 0.55], 7, 0.65, 0.03)
    patine(t, q, 111, (0.7, 2.5, 2.5), 1.4)
    for x, h in ((1.0, 0.3), (2.3, -0.3), (2.3, 0.3), (3.7, -0.35), (3.9, 0.3)):
        t.trait(boite(d, z, x, x + 0.4, h - 0.12, h + 0.12, 0.04), force=0.75, l=0.009)
    for x, h in ((1.9, 0.0), (2.9, -0.05), (3.4, -0.65)):
        t.pose(np.hypot(d - x, z - h) - 0.06, NOIR, 0.85)
    # Grilles d'aération.
    g = boite(d, z, 3.2, 3.75, -0.2, 0.0, 0.02)
    t.pose(np.where(np.sin(d * 2 * math.pi / 0.08) > -0.2, g, 9.0), NOIR, 0.8)
    t.pose(np.abs(d - 1.3) - 0.035, JAUNE, 0.8)
    # Suie et huile à l'arrière, côté tuyère.
    k = np.clip((d - 3.8) / 2.4, 0, 1) * np.clip(0.6 - z, 0, 1)
    t.eclat(-0.5 * k * (0.8 + 0.35 * bruit(q * np.array((0.8, 6, 6)), 115)))
    k = np.clip(-z - 0.5, 0, 0.5) * np.clip(bruit(q * np.array((0.6, 7, 3)), 116) + 0.3, 0, 1)
    t.eclat(-0.4 * k)
    t.pose(d - 0.38, NOIR, 0.8)
    return t.c


def peindre_carenage(q, flou):
    s, y, z = q.T
    y = np.abs(y)
    t = Toile(len(q), GRIS * 0.99, flou)
    toles(t, s, z, [13.2, 14.9, 16.6, 18.3, 20.0, 21.6, 23.0], [1.3, 2.05, 2.75], 8, 0.55)
    patine(t, q, 121, (0.4, 1.5, 2.5), 1.3)
    dehors = y > 2.9
    # Phare d'atterrissage à l'avant du carénage.
    f = np.where(dehors & (s < 13.6), boite(y, z, 2.98, 3.28, 1.75, 1.98, 0.07), 9.0)
    t.pose(f - 0.03, NOIR)
    t.pose(f, np.array((215, 218, 205)) / 255)
    # Trappe du train.
    t.trait(np.where(z < 1.75, boite(s, z, 15.3, 20.6, 0.4, 1.55, 0.03), 9.0), couleur=NOIR, force=0.7, l=0.012, ou=dehors)
    for x, h in ((14.0, 2.2), (17.2, 2.3), (19.0, 2.3), (21.0, 2.1)):
        t.trait(np.where(dehors, boite(s, z, x, x + 0.5, h, h + 0.32, 0.05), 9.0), force=0.7, l=0.009)
    g = np.where(dehors, boite(s, z, 21.7, 22.3, 1.7, 2.05, 0.02), 9.0)
    t.pose(np.where(np.sin(z * 2 * math.pi / 0.07) > -0.2, g, 9.0), NOIR, 0.75)
    # Boue et poussière de piste, en bas et vers l'arrière.
    k = np.clip((1.9 - z) / 0.9, 0, 1) * np.clip((s - 14) / 5, 0.15, 1)
    k = np.clip(k * (0.55 + 0.6 * bruit(q * np.array((0.9, 3, 5)), 125)), 0, 1)
    t.c += (np.array((96, 90, 78), np.float32) / 255 - t.c) * (0.5 * k)[:, None].astype(np.float32)
    return t.c


def peindre_pale(q, flou):
    r, c, _ = q.T
    t = Toile(len(q), np.array((42, 43, 46)) / 255, flou)
    t.eclat(0.12 * bruit(np.stack([r * 5, c * 4, 0 * r], 1), 131))
    # Protection métallique du bord d'attaque, moitié extérieure ; bandes jaunes du bout.
    t.pose(np.where(r > 1.45, (c - 0.1 - 0.05 * (r - 1.45)) * 0.45, 9.0), np.array((128, 130, 132)) / 255, 0.9)
    t.pose(np.where(r > 2.52, -1.0, 9.0), JAUNE)
    t.pose(np.abs(r - 2.35) - 0.06, JAUNE)
    t.eclat(-0.15 * np.clip(bruit(np.stack([r * 14, c * 9, 0 * r], 1), 133), 0, 1))
    return t.c


def peindre_roue(q, flou):
    r, l, a = q.T
    t = Toile(len(q), np.array((34, 34, 35)) / 255, flou)
    t.eclat(0.18 * bruit(np.stack([r * 6, l * 9, a * 6], 1), 141))
    bande = (r > 0.97)
    for x in (-0.24, -0.08, 0.08, 0.24):
        t.pose(np.where(bande, np.abs(l - x) * 0.42 - 0.012, 9.0), np.array((18, 18, 19)) / 255)
    t.pose((r - 0.56) * 0.6, np.array((172, 175, 176)) / 255)
    t.pose(np.where(r > 0.25, np.abs((a / (2 * math.pi) * 9) % 1 - 0.5) * 0.25 - 0.045, 9.0) + np.maximum(r - 0.47, 0) * 9,
           np.array((60, 62, 64)) / 255)
    t.pose((r - 0.17) * 0.6, np.array((104, 106, 108)) / 255)
    t.c += (np.array((112, 102, 86), np.float32) / 255 - t.c) * (0.18 * np.clip(r - 0.4, 0, 1))[:, None].astype(np.float32)
    return t.c


def peindre_perche(q, flou):
    s, _, _ = q.T
    t = Toile(len(q), GRIS * 0.95, flou)
    patine(t, q, 151, (0.7, 3, 3))
    t.pose(s - 2.6, GRIS * 0.62)
    t.trait(s - 2.6, couleur=NOIR, l=0.012)
    t.pose(s + 0.02, METAL * 0.9)
    return t.c


def peindre_bout(q, flou):
    s, _, _ = q.T
    t = Toile(len(q), GRIS * 0.9, flou)
    t.pose(s - 19.62, np.array((176, 184, 188)) / 255)     # verrière incolore : plan commun aux deux ailes
    t.pose(-(s - 22.1), BLANC_FR * 0.9)
    return t.c


def peindre_fuseau(q, flou):
    s, _, z = q.T
    t = Toile(len(q), GRIS, flou)
    toles(t, s, z, [36.6, 37.6, 40.6, 42.0], [13.3, 14.1], 9, 0.55)
    patine(t, q, 161)
    t.pose(-(s - 42.75), RADOME)
    return t.c


PEINTRES = {
    'fuselage': peindre_fuselage, 'aile-dessus': lambda q, f: peindre_aile(q, f, True),
    'aile-dessous': lambda q, f: peindre_aile(q, f, False), 'derive': peindre_derive, 'plan': peindre_plan,
    'fuseau': peindre_fuseau, 'nacelle': peindre_nacelle, 'carenage': peindre_carenage, 'pale': peindre_pale,
    'roue': peindre_roue, 'perche': peindre_perche, 'bout': peindre_bout,
    'uni': peindre_uni(GRIS * 0.97, 171), 'levre': peindre_uni(METAL * 0.88, 173), 'noir': peindre_uni(NOIR * 0.7, 175, 0.5),
    'tuyere': peindre_uni(np.array((88, 82, 76)) / 255, 177, 3.0), 'ecope': peindre_uni(GRIS * 0.9, 179),
    'cone': peindre_uni(np.array((44, 45, 48)) / 255, 181, 1.5), 'metal': peindre_uni(np.array((150, 153, 155)) / 255, 183, 2.0),
    'chrome': peindre_uni(np.array((196, 199, 202)) / 255, 185), 'phare': peindre_uni(np.array((225, 226, 214)) / 255, 187, 0.3),
    'antenne': peindre_uni(GRIS * 0.6, 189), 'feu': peindre_uni(np.array((176, 34, 30)) / 255, 191, 0.5),
}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fuselage(); voilure(); derive(); trains(); accessoires()
    rotors = []
    for y, s0, z0, sens in MOTEURS:
        moteur(y, s0, z0)
        for c in (1, -1):
            rotors.append((s0, c * y, z0))
            helice(len(rotors), c * y, s0, z0, sens * c)
    modele('a400m', AVION, (-1.0, NEZ, -MILIEU), PEINTRES, SORTIE, rotors, mobiles=[
        (TRAIN, 1, 0, (5.0, 0.0, 1.70)), (TRAIN, 0, 0, (17.95, 3.02, 1.30)), (TRAIN, 0, 0, (17.95, -3.02, 1.30)),
        (TRAIN, 1, 0, (3.9, 0.0, 1.475)), (TRAIN, 0, 0, (17.95, 3.74, 0.936)), (TRAIN, 0, 0, (17.95, -3.74, 0.936))])


main()

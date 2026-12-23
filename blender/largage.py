# Largage de fret (E-01) : plateforme de largage lourd pleine et vide, élingues, voile
# ouverte et voile affalée. Importé par constructions.py. Ne se lance pas seul.
#
# La plateforme a les dimensions de son emprise (mod `base`, constructions/*.toml) ; le
# client assemble le reste : en vol, les élingues et trois voiles, tournées d'un tiers de
# tour ; au sol, trois voiles affalées autour d'elle.
import math
import numpy as np

from defenses import hasard, peindre_bois
from formes import *

ALU = np.array((158, 160, 156)) / 255
KRAFT = np.array((172, 130, 84)) / 255
SANGLE = np.array((192, 184, 156)) / 255
VERT_BOIS = np.array((96, 100, 70)) / 255
BACHE = np.array((104, 103, 74)) / 255
VOILE = np.array((112, 120, 78)) / 255
TERRE = np.array((112, 92, 66)) / 255

PONT = 0.11             # dessus du plateau
FOND = 0.44             # dessus du contreplaqué, sous la charge
NOEUD = 5.0             # hauteur du point où se rejoignent élingues et suspentes
ECART, HAUT = 9.0, 25.0     # place d'une voile : écart à l'axe et hauteur du centre de sa jupe (client)


# ---------------------------------------------------------------------------
# Peintures.


def peindre_pont(q, flou):
    """Plateau d'aluminium : panneaux boutonnés, rainures, points d'arrimage."""
    x, y, _ = q.T
    t = Toile(len(q), ALU, flou)
    p = np.stack([x, y, 0 * x], 1)
    k = np.floor((x + 3.05) / 1.22)
    t.eclat((hasard(k, 1.0) - 0.5) * 0.12 + 0.06 * bruit(p * (0.8, 3.0, 1), 801)
            + 0.05 * bruit(p * (2.0, 26.0, 1), 802))
    t.trait((y / 0.11 - np.round(y / 0.11)) * 0.11, JOINT, l=0.006, force=0.35)
    t.trait((x + 3.05) / 1.22 % 1 * 1.22, NOIR, l=0.012, force=0.8)
    for a in (-0.95, -0.32, 0.32, 0.95):
        r = np.hypot((x / 0.61 - np.floor(x / 0.61) - 0.5) * 0.61, y - a)
        t.pose(r - 0.055, ALU * 0.5)
        t.trait(r - 0.032, ALU * 1.15, l=0.008, force=0.9)
    rouiller(t, 0.5 * np.clip(bruit(p * 2.7, 803) - 0.55, 0, 1))
    b = np.clip(bruit(p * 1.3, 804) + 0.5 * bruit(p * 5.0, 805) - 0.1, 0, 1) * 0.6
    t.c += (TERRE.astype(np.float32) - t.c) * b[:, None].astype(np.float32)
    return t.c


def peindre_rail(q, flou):
    """Rail profilé, percé tous les 15 cm sur ses flancs."""
    x, w, _ = q.T
    t = Toile(len(q), ALU * 1.04, flou)
    t.eclat(0.07 * bruit(q * (1.5, 9.0, 1), 811) + 0.05 * bruit(q * (30.0, 6.0, 1), 812))
    for c in (0.10 + 0.06, 0.32 + 0.06):            # milieux des deux flancs sur le tour de la section
        r = np.hypot((x / 0.15 - np.floor(x / 0.15) - 0.5) * 0.15, w - c)
        t.pose(r - 0.034, ALU * 0.75)
        t.pose(r - 0.026, NOIR * 1.2)
    t.trait(x / 1.22 % 1 * 1.22, JOINT, l=0.006, force=0.7)
    t.eclat(-0.18 * np.clip(bruit(q * (2.2, 5.0, 1), 813) - 0.1, 0, 1))
    return t.c


def peindre_carton(ecrase=0.0):
    """Nid d'abeille en carton : couches de 7,5 cm, alvéoles vues par la tranche. q : voir `loft`."""
    def f(q, flou):
        a, z, k = q.T
        t = Toile(len(q), KRAFT, flou)
        p = np.stack([a + 3.1 * np.floor(k / 1000), z, 0 * a], 1)
        e = 0.075 * (1 - 0.55 * ecrase)
        z = z - PONT + (0.004 + 0.012 * ecrase) * bruit(p * (5.0, 9.0, 1), 821)
        i = np.floor(z / e)
        t.eclat((hasard(i + 13 * np.floor(k / 1000), 2.0) - 0.5) * 0.16 + 0.08 * bruit(p * (2.0, 6.0, 1), 822))
        t.eclat(0.13 * np.sin(a * 2 * math.pi / 0.021 + i * 2.1 + ecrase * 3 * bruit(p * 12.0, 823)))
        t.trait((z / e - np.round(z / e)) * e, KRAFT * 0.42, l=0.004, force=0.85)
        t.eclat(-0.22 * np.clip(bruit(p * (1.4, 4.0, 1), 824) - 0.2, 0, 1))
        return t.c
    return f


def peindre_carton_plat(q, flou):
    t = Toile(len(q), KRAFT * 1.08, flou)
    t.eclat(0.08 * bruit(q * 1.4, 826) + 0.05 * bruit(q * 8.0, 827) - 0.2 * np.clip(bruit(q * 2.6, 828) - 0.4, 0, 1))
    return t.c


def peindre_caisse(q, flou, textes=(('FRET AERIEN', 0.07, 0.2, 0.195), ('LOT 07-29', 0.05, 0.2, 0.1)), fond=None,
                   encre=None):
    """Caisse de munitions en bois, vert ou `fond` : planches, tasseaux, marquages au pochoir (texte, hauteur,
    abscisse, z) clairs ou `encre`. q : voir `loft`, le bas d'une caisse en z = FOND."""
    a, z, k = q.T
    pan, l = np.floor(k / 1000), k % 1000
    z = (z - FOND) % 0.355
    t = Toile(len(q), VERT_BOIS if fond is None else fond, flou)
    p = np.stack([a + pan * 3.7, z, 0 * a], 1)
    i = np.floor(z / 0.115)
    t.eclat((hasard(i + 7 * pan, 3.0) - 0.5) * 0.14 + 0.1 * bruit(p * (1.4, 30.0, 1), 831) + 0.05 * bruit(p * 9.0, 832))
    t.trait((z / 0.115 - np.round(z / 0.115)) * 0.115, NOIR, l=0.004, force=0.6)
    d = np.minimum(a, l - a)
    t.trait(d - 0.075, NOIR, l=0.004, force=0.55)
    t.eclat(np.where(d < 0.075, 0.08, 0.0))
    r = np.hypot(np.abs(d - 0.037), (z / 0.115 - np.floor(z / 0.115) - 0.5) * 0.115) - 0.007
    t.pose(r, ACIER_CLOU)
    long = l > 0.7
    for texte_, h, a0, z0 in textes:
        ecrire(t, texte_, h, a, z, a0, z0, SANGLE if encre is None else encre, ou=np.where(long, 1.0, 0.0), force=0.75,
               flou=0.002)
    usure = np.clip(bruit(p * (5.0, 14.0, 1), 834) - 0.62, 0, 1) * 1.8
    t.c += (np.array((150, 126, 92), np.float32) / 255 - t.c) * np.clip(usure, 0, 0.8)[:, None].astype(np.float32)
    return t.c


ACIER_CLOU = np.array((84, 82, 76)) / 255


def peindre_cartons(q, flou):
    """Pile de cartons de rations filmés. q : voir `loft`."""
    a, z, k = q.T
    pan = np.floor(k / 1000)
    r = np.floor((z - FOND) / 0.225)
    u = a / 0.41 + 0.5 * (r % 2)
    i, v = np.floor(u), (z - FOND) / 0.225 - r
    u -= i
    n = i + 17 * r + 5 * pan
    t = Toile(len(q), KRAFT * 1.12, flou)
    p = np.stack([a + pan * 2.3, z, 0 * a], 1)
    t.eclat((hasard(n, 4.0) - 0.5) * 0.2 + 0.05 * bruit(p * 6.0, 841))
    t.trait(np.minimum(np.minimum(u, 1 - u) * 0.41, np.minimum(v, 1 - v) * 0.225), KRAFT * 0.35, l=0.006, force=0.9)
    t.pose(np.where(hasard(n, 5.0) < 0.75, np.abs(v - 0.5) * 0.225 - 0.024, 9.0), KRAFT * 1.35, 0.6)       # adhésif
    e = np.where(hasard(n, 6.0) < 0.6, boite(u * 0.41, v * 0.225, 0.05, 0.19, 0.125, 0.19, 0.0), 9.0)
    t.pose(e, np.array((226, 224, 214)) / 255, 0.9)
    t.pose(np.where(e < -0.012, np.abs((v * 0.225 / 0.013) % 1 - 0.5) * 0.013 - 0.003, 9.0), NOIR * 2.0, 0.6)
    t.eclat(0.1 * np.clip(np.sin(a * 9 + 6 * z + 3 * bruit(p * 2.0, 842)), 0.6, 1) - 0.06)                 # film
    return t.c


def peindre_bache(graine, couleur=BACHE):
    def f(q, flou):
        x, w, _ = q.T
        t = Toile(len(q), couleur, flou)
        p = np.stack([x, w, 0 * x], 1)
        t.eclat(0.09 * bruit(p * 0.9, graine) + 0.07 * bruit(p * (6.0, 1.2, 1), graine + 1)
                + 0.04 * bruit(p * 14.0, graine + 2) + 0.03 * bruit(p * 44.0, graine + 3))
        t.trait(np.abs(w - 1.7) - 0.02, JOINT, l=0.004, force=0.4)
        t.eclat(-0.16 * np.clip(bruit(p * (1.7, 0.7, 1), graine + 4) - 0.15, 0, 1))
        return t.c
    return f


def peindre_sangle(q, flou):
    s, w, _ = q.T
    t = Toile(len(q), SANGLE, flou)
    t.eclat(0.06 * np.sin(w * 2 * math.pi / 0.011) + 0.08 * bruit(q * (3.0, 20.0, 1), 851)
            - 0.25 * np.clip(bruit(q * (2.0, 8.0, 1), 852) - 0.3, 0, 1))
    return t.c


def pieces():
    acier = np.array((120, 122, 118)) / 255
    return {'pont': peindre_pont, 'rail': peindre_rail, 'tranche': gris(ALU * 0.8, 861, 1.8),
            'acier': gris(acier, 863, 1.8), 'sangle': peindre_sangle, 'carton-plat': peindre_carton_plat,
            'contreplaque': peindre_bois(np.array((176, 142, 96)) / 255, 865), 'bache': peindre_bache(871),
            'corde': gris(np.array((176, 156, 112)) / 255, 869, 1.6),
            'elingue': gris(np.array((108, 112, 78)) / 255, 867, 2.0)}


# ---------------------------------------------------------------------------
# Pièces.


def sangle(P, travers, centre=None, larg=0.05, pas=(0, 0)):
    """Sangle plate le long de la ligne `P`, large de `larg` vers `travers`, vue du côté opposé à `centre`
    (par défaut, du dessus)."""
    P = np.asarray(P, float)
    e = np.asarray(travers, float) * larg / 2
    A = np.stack([P - e, P + e], 1)
    s = cumul(np.linalg.norm(np.diff(P, axis=0), axis=1))
    u = np.stack([np.stack([s, 0 * s], 1), np.stack([s, 0 * s + larg], 1)], 1)
    nappe(A, u, plan_neuf('sangle'), 'sangle', (0, 0, 1) if centre is None else np.repeat([centre], len(P), 0), pas,
          q=np.concatenate([u, u[..., :1] * 0], 2))


def cliquet(p, travers):
    """Tendeur à cliquet d'une sangle, sur un flanc de la charge."""
    p, u = np.asarray(p, float), np.asarray(travers, float)
    poutre(p - (0, 0, 0.08), p + (0, 0, 0.08), 0.075, 0.03, 'acier', haut=np.cross(u, (0, 0, 1)), pas=(0, 0),
           plan='cliquet')
    barre(p - u * 0.055 + (0, 0, 0.04), p + u * 0.055 + (0, 0, 0.04), 0.014, 'acier', 5)
    barre(p - u * 0.055 - (0, 0, 0.05), p + u * 0.055 - (0, 0, 0.05), 0.011, 'acier', 5)


def chassis():
    """Plateau, rails, traverses de bout, manilles d'élingue."""
    bloc(-3.0, 3.0, -1.255, 1.255, 0.03, PONT, 'tranche', 'pont', densite=0.1, faces=1.0)
    for s in (-1, 1):
        poutre((-3.05, s * 1.3, 0.06), (3.05, s * 1.3, 0.06), 0.1, 0.12, 'rail', plan=f'rail-{s}')
        poutre((s * 3.015, -1.25, 0.065), (s * 3.015, 1.25, 0.065), 0.07, 0.1, 'tranche', plan=f'bout-{s}')
        for x in (-2.6, -1.45, -0.3, 0.9, 2.05, 2.6):
            tuyau([(x - 0.04, s * 1.3, 0.12), (x - 0.045, s * 1.3, 0.185), (x, s * 1.3, 0.215),
                   (x + 0.045, s * 1.3, 0.185), (x + 0.04, s * 1.3, 0.12)], 0.011, 'acier', 5, plan='manille',
                  lisse=True)
        for x in (-1.9, 0.0, 1.9):
            bloc(x - 0.35, x + 0.35, s * 0.8 - 0.1, s * 0.8 + 0.1, 0.0, 0.03, 'tranche', pas=(0, 0), plan='patin')


def bosse(x, w):
    """Relief de la bâche : ce qu'elle couvre, les plis, les sangles qui la serrent."""
    p = np.stack([x, w, 0 * x], 1)
    d = 0.04 * bruit(p * (1.7, 1.9, 1), 881) + 0.03 * np.abs(bruit(p * (5.0, 1.6, 1), 882)) - 0.01
    for a in SERRAGES:
        d = d - 0.035 * np.exp(-((x - a) / 0.075) ** 2)
    return d


SERRAGES = (-0.62, 0.42)


def section(x, a, r=1.0):
    """Point (y, z) de la bâche, `a` de 0 (flanc droit) à pi (flanc gauche)."""
    c, s = np.cos(a), np.sin(a)
    d = 1 + bosse(x, 1.9 * a / math.pi * 2) * 1.1
    y = 1.09 * np.sign(c) * np.abs(c) ** 0.3 * np.where(s > 0.02, d, 1.02)
    z = 0.68 * np.abs(s) ** 0.32 * (0.97 + 0.05 * np.sin(x * 2.4 + 0.6)) * d
    return y * r, FOND + z * r


def bache():
    X = np.concatenate([[-0.98], np.linspace(-0.98, 0.84, 33), [0.84]])
    a = np.linspace(0, math.pi, 33)
    P = np.zeros((len(X), len(a), 3)); Q = np.zeros_like(P)
    for i, x in enumerate(X):
        bout = i in (0, len(X) - 1)
        y, z = section(0 * a + x, a, 1 - 0.05 * math.exp(-min(x + 0.98, 0.84 - x) / 0.05))
        P[i] = np.stack([0 * a + x, y * (0 if bout else 1), FOND + (z - FOND) * (0.45 if bout else 1)], 1)
        u = -1.0 if i == 0 else 1.0 if bout else 0.0
        Q[i] = np.stack([0 * a + x + u, a / math.pi * 3.4, 0 * a], 1)
    nappe(P, Q[..., :2], 'bache', 'bache', np.stack([np.clip(X, -0.7, 0.55), 0 * X, 0 * X + 0.75], 1), (8, 4),
          q=Q, lisse=True)


def plateforme():
    chassis()
    for x0, x1 in ((-2.78, -1.2), (-0.9, 0.76), (1.08, 2.78)):
        bloc(x0, x1, -1.12, 1.12, PONT, 0.405, 'carton', 'carton-plat', faces=0.15)
    bloc(-2.88, 2.88, -1.17, 1.17, 0.405, FOND, 'contreplaque', 'contreplaque-dessus', plan='plaque',
         densite=0.3, faces=0.15)
    # À l'avant, seize caisses de munitions ; au milieu, un chargement bâché ; à l'arrière, des vivres.
    k = 0
    for r in range(2):
        for i in range(2):
            for j in range(4):
                k += 1
                h = (hasard(np.array([k, k + 0.4]), 9.0) - 0.5) * 0.02
                x, y, z = 1.5 + 0.885 * i + h[0], -0.835 + 0.557 * j + h[1], FOND + 0.355 * r
                if i == (1 if x > 0 else 0) or j in (0, 3) or r == 1:
                    n = f'caisse-{k}'
                    bloc(x - 0.435, x + 0.435, y - 0.272, y + 0.272, z, z + 0.35, 'caisse', 'caisse-dessus', plan=n,
                         faces=1.0 if r else 0.1)
                    if i == 1:              # poignée de corde
                        a = np.array([(0.43, -0.11, 0.2), (0.455, -0.09, 0.16), (0.46, 0, 0.14), (0.455, 0.09, 0.16),
                                      (0.43, 0.11, 0.2)])
                        tuyau(a + (x, y, z), 0.011, 'corde', 5, lisse=True)
    bache()
    bloc(-2.8, -1.16, -1.06, 1.06, FOND, 1.115, 'cartons', 'cartons-dessus')
    C = np.array([0.0, 0.0, 0.6])
    # Sangles en travers.
    for x in (2.62, 1.94, 1.24, -1.42, -1.98, -2.54):
        h, b = (1.145, 1.107) if x > 0 else (1.115, 1.06)
        flanc = [(1.3, 0.2), (1.18, FOND), (b + 0.012, FOND + 0.2), (b + 0.008, h), (b - 0.03, h + 0.012)]
        P = [(x, -y, z) for y, z in flanc] + [(x, 0, h + 0.01)] + [(x, y, z) for y, z in flanc[::-1]]
        sangle(P, (1, 0, 0), C + (x, 0, 0), pas=(1, 1))
        cliquet((x, (-1 if x > 0 else 1) * (b + 0.03), 0.78), (1, 0, 0))
    for x in SERRAGES:
        y, z = section(np.full(15, x), np.linspace(math.pi, 0, 15))
        P = np.stack([0 * y + x, y * 1.012, FOND + (z - FOND) * 1.014 + 0.006], 1)
        sangle(np.concatenate([[(x, -1.3, 0.2)], P, [(x, 1.3, 0.2)]]), (1, 0, 0), C + (x, 0, 0), pas=(1, 1))
        cliquet((x, -1.13, 0.8), (1, 0, 0))
    # En long, d'un bout à l'autre.
    for y in (-0.62, 0.62):
        a = math.acos(np.sign(y) * (abs(y) / 1.09) ** (1 / 0.3))
        X = np.linspace(-0.94, 0.8, 9)
        z = section(X, 0 * X + a)[1] + 0.014
        P = np.concatenate([[(-3.02, y, 0.14), (-2.89, y, FOND), (-2.815, y, 1.1), (-2.78, y, 1.13), (-1.18, y, 1.13)],
                            np.stack([X, 0 * X + y, z], 1),
                            [(1.07, y, 1.16), (2.8, y, 1.16), (2.835, y, 1.13), (2.89, y, FOND), (3.02, y, 0.14)]])
        sangle(P, (0, 1, 0), (0, y, 0.5), pas=(1, 1))
    # Filet des vivres, élingues lovées sur la bâche.
    for y in (-0.88, -0.3, 0.3, 0.88):
        sangle([(-2.815, y, FOND + 0.03), (-2.812, y, 1.11), (-2.78, y, 1.123), (-1.18, y, 1.123)], (0, 1, 0),
               (-1.9, y, 0.5), 0.03)
    for z in (0.66, 0.9):
        for s in (-1, 1):
            sangle([(-2.8, s * 1.069, z), (-1.17, s * 1.069, z)], (0, 0, 1), (-2, 0, z), 0.03)
        sangle([(-2.809, -1.06, z), (-2.809, 1.06, z)], (0, 0, 1), (0, 0, z), 0.03)
    for k in range(3):
        g = np.linspace(0, 4 * math.pi, 34)
        r = 1 + 0.12 * np.sin(g * 1.7 + k)
        x, y = -0.12 + 0.3 * np.cos(g) * r + 0.05 * k, 0.02 + (0.2 + 0.03 * k) * np.sin(g) * r
        tuyau(np.stack([x, y, 1.137 + 0.016 * k + 0.01 * np.sin(g * 2.3)], 1), 0.017, 'elingue', 5, lisse=True)
    return {**pieces(), 'carton': peindre_carton(), 'caisse': peindre_caisse, 'cartons': peindre_cartons,
            'caisse-dessus': gris(VERT_BOIS * 1.08, 891, 2.0, 0.08), 'cartons-dessus': peindre_carton_plat,
            'contreplaque-dessus': gris(np.array((176, 142, 96)) / 255, 893, 2.0, 0.07)}


CARTONS = ((-2.7, -1.2, -1.08, 0.7), (-0.8, 0.8, -0.55, 1.1), (1.2, 2.75, -1.1, 1.0))
PLAQUES = ((-1.6, -0.1, 0.27, 2.0, 1.17, 7), (1.8, 0.12, 0.275, 1.8, 1.17, -11))


def plateforme_vide():
    """Déchargée : nid d'abeille écrasé, contreplaqué de travers, sangles défaites, bâche en tas."""
    chassis()
    for n, (x0, x1, y0, y1) in enumerate(CARTONS):
        X, Y = np.meshgrid(np.linspace(x0, x1, 13), np.linspace(y0, y1, 13), indexing='ij')
        p = np.stack([X.ravel(), Y.ravel(), 0 * X.ravel() + n], 1)
        b = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y))
        X = X + 0.07 * bruit(p * 3.3, 901).reshape(X.shape); Y = Y + 0.07 * bruit(p * 3.3, 902).reshape(X.shape)
        X, Y = np.clip(X, -2.92, 2.92), np.clip(Y, -1.22, 1.22)
        Z = PONT + 0.1 + 0.045 * bruit(p * 2.3, 903).reshape(X.shape) + 0.02 * bruit(p * 6.1, 904).reshape(X.shape)
        P = np.stack([X, Y, Z], 2)
        nappe(P, P[..., :2], f'ecrase-{n}', 'carton-plat', (0, 0, 1), (4, 4))
        c = np.concatenate([P[:-1, 0], P[-1, :-1], P[:0:-1, -1], P[0, :0:-1], P[:1, 0]])
        s = cumul(np.linalg.norm(np.diff(c, axis=0), axis=1))
        A = np.stack([c * (1, 1, 0) + (0, 0, PONT), c], 1)
        q = np.stack([np.stack([s, 0 * s + PONT, 0 * s], 1), np.stack([s, c[:, 2], 0 * s], 1)], 1)
        nappe(A, q[..., :2], f'bord-carton-{n}', 'carton', np.repeat([[(x0 + x1) / 2, (y0 + y1) / 2, 0.15]], len(c), 0),
              (4, 1), q=q)
    # Contreplaqué, une plaque de travers.
    for x, y, z, l, b, cap in PLAQUES:
        r = math.radians(cap)
        R = np.array([[math.cos(r), math.sin(r)], [-math.sin(r), math.cos(r)]])
        C = rectangle(-l / 2, l / 2, -b / 2, b / 2) @ R + (x, y)
        loft([(z, C), (z + 0.03, C)], 'contreplaque', 'contreplaque-dessus', 'contreplaque-dessus')
    # Bâche en tas : plis serrés qui courent d'un bord à l'autre.
    X, Y = np.meshgrid(np.linspace(-1, 1, 37), np.linspace(-1, 1, 31), indexing='ij')
    p = np.stack([X.ravel(), Y.ravel(), 0 * X.ravel()], 1)
    B = lambda f, g: bruit(p * f, g).reshape(X.shape)
    d = np.clip(1 - np.maximum(np.abs(X), np.abs(Y)) ** 3, 0, 1) ** 0.6
    pli = 1 - np.abs(np.sin(5.5 * Y + 2.5 * X + 2.6 * B((1.1, 1.0, 1), 911)))
    Z = 0.285 + d * (0.05 + 0.13 * pli * (0.6 + 0.4 * B((1.7, 1.7, 1), 912))
                     + 0.1 * np.clip(B((1.2, 1.4, 1), 914) + 0.3, 0, 1))
    f = 1 + 0.2 * B((1.5, 1.5, 1), 913)
    tas = np.stack([-0.1 + 0.78 * X * f, 0.4 + 0.56 * Y * f, Z], 2)
    nappe(tas, tas[..., :2] * 1.3, 'tas', 'bache', (0, 0, 1), (6, 5), lisse=True)

    def dessus(x, y):
        """Hauteur de ce qui couvre le plateau en ce point."""
        z = PONT + 0.01 + 0.03 * (abs(y) > 1.25)
        for x0, x1, y0, y1 in CARTONS:
            if x0 - 0.05 < x < x1 + 0.05 and y0 - 0.05 < y < y1 + 0.05:
                z = 0.265
        for cx, cy, h, l, b, cap in PLAQUES:
            r = math.radians(cap)
            u, v = (x - cx) * math.cos(r) + (y - cy) * math.sin(r), (y - cy) * math.cos(r) - (x - cx) * math.sin(r)
            if abs(u) < l / 2 + 0.03 and abs(v) < b / 2 + 0.03:
                z = h + 0.04
        e = np.linalg.norm(tas[..., :2] - (x, y), axis=2)
        return max(z, tas[..., 2].flat[e.argmin()] + 0.02) if e.min() < 0.06 else z

    # Débris de carton.
    k = np.arange(18)
    x, y = hasard(k, 11.0) * 5.4 - 2.7, hasard(k, 12.0) * 2.2 - 1.1
    a, l = hasard(k, 13.0) * 6.28, 0.07 + 0.13 * hasard(k, 14.0)
    u = np.stack([np.cos(a), np.sin(a), (hasard(k, 15.0) - 0.5) * 0.16], 1) * l[:, None]
    l = l * (0.5 + 0.4 * hasard(k, 17.0))
    v = np.stack([-np.sin(a), np.cos(a), (hasard(k, 16.0) - 0.5) * 0.16], 1) * l[:, None]
    c = np.stack([x, y, [dessus(a, b) + 0.012 for a, b in zip(x, y)]], 1)
    F = np.stack([c - u - v, c + u - v * 0.7, c + u * 0.8 + v, c - u * 0.9 + v * 0.8], 1)
    F[..., 0], F[..., 1] = np.clip(F[..., 0], -3.0, 3.0), np.clip(F[..., 1], -1.3, 1.3)
    ij = np.stack([k % 7, k // 7], 1)[:, None] * 0.2
    semis(F, ij + np.array([(0.01, 0.01), (0.19, 0.01), (0.19, 0.19), (0.01, 0.19)]), 'carton-plat', 'debris', q=F)
    # Sangles jetées par-dessus.
    for k in range(7):
        t = np.linspace(0, 1, 30)
        h = hasard(np.array([k, k + 0.2, k + 0.5, k + 0.8]), 18.0)
        x = np.clip(-2.5 + 0.83 * k + (h[0] - 0.5) * 0.7 * t + 0.13 * np.sin(t * (6 + 5 * h[1]) + k), -2.95, 2.95)
        y = (1.3 - (1.2 + 1.3 * h[2]) * t) * (1 if k % 2 else -1)
        z = np.array([dessus(a, b) for a, b in zip(x, y)])
        z = np.maximum(z, np.convolve(np.pad(z, 1, 'edge'), (0.3, 0.4, 0.3), 'valid'))
        P = np.stack([x, y, z], 1)
        d = np.gradient(P[:, :2], axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
        e = np.stack([-d[:, 1], d[:, 0], 0 * x], 1)
        sangle(P, e if e[0] @ (1, 0, 0) > 0 else -e, pas=(3, 1))
    return {**pieces(), 'carton': peindre_carton(0.8),
            'contreplaque-dessus': gris(np.array((176, 142, 96)) / 255, 893, 2.0, 0.07)}


def elingues():
    """Quatre élingues, des rails au point où se rejoignent les suspentes des trois voiles."""
    k = np.array([0, 0, NOEUD])
    for x in (-2.6, 2.6):
        for y in (-1.3, 1.3):
            a = np.array([x, y, 0.18])
            tuyau([a, a * 0.5 + k * 0.5, k], 0.034, 'elingue', 6, pas=(2, 2), lisse=True)
            barre(a - (0, 0, 0.05), a + (k - a) * 0.04, 0.05, 'acier', 6, pas=(1, 2))
    barre(k - (0, 0, 0.16), k + (0, 0, 0.16), 0.13, 'acier', 10, pas=(1, 2))
    barre(k - (0.2, 0, 0), k + (0.2, 0, 0), 0.045, 'acier', 8)
    barre(k - (0, 0.2, 0), k + (0, 0.2, 0), 0.045, 'acier', 8)
    return pieces()


# ---------------------------------------------------------------------------
# Voiles : rondes, 15 m, vingt-huit fuseaux.

FUSEAUX = 28


def peindre_fuseau(q, flou):
    """Toile d'un fuseau : q = (écart au milieu, longueur depuis la cheminée, fuseau) ; galons sur les bords."""
    a, s, k = q.T
    t = Toile(len(q), VOILE, flou)
    p = np.stack([a + 5.3 * k, s, 0 * a], 1)
    i = np.floor(s / 0.95)
    t.eclat((hasard(i + 9 * k, 7.0) - 0.5) * 0.09 + 0.05 * bruit(p * (1.2, 0.5, 1), 921)
            + 0.03 * bruit(p * (9.0, 2.0, 1), 922))
    t.trait((s / 0.95 - np.round(s / 0.95)) * 0.95, VOILE * 0.55, l=0.012, force=0.6)
    d = largeur(s) / 2 - np.abs(a)
    t.pose(d - 0.035, VOILE * 0.62)
    t.eclat(-0.12 * np.exp(-np.clip(d, 0, None) / 0.12))
    t.pose(np.minimum(np.abs(s - 0.1) - 0.09, np.abs(s - LONGUEUR + 0.06) - 0.06), VOILE * 0.66)
    t.eclat(-0.1 * np.clip(bruit(p * (0.9, 0.35, 1), 923) - 0.2, 0, 1))
    return t.c


PHI = np.linspace(math.radians(4), math.radians(105), 12)
MERIDIEN = np.stack([7.5 * np.sin(PHI), 4.3 * (np.cos(PHI) - math.cos(PHI[-1]))], 1)
ABSCISSE = cumul(np.linalg.norm(np.diff(MERIDIEN, axis=0), axis=1))
LONGUEUR = ABSCISSE[-1]


def largeur(s):
    return 2 * math.pi / FUSEAUX * np.interp(s, ABSCISSE, MERIDIEN[:, 0])


def voile():
    """Voile gonflée. Origine : centre de sa jupe ; +X vers le dehors de la grappe : elle penche de ce
    côté, et ses suspentes rejoignent le nœud des élingues."""
    noeud = np.array([-ECART, 0, NOEUD - HAUT])
    c = math.atan2(ECART, HAUT - NOEUD)
    R = np.array([[math.cos(c), 0, math.sin(c)], [0, 1, 0], [-math.sin(c), 0, math.cos(c)]])
    U = np.linspace(-0.5, 0.5, 7)
    for k in range(FUSEAUX):
        P, Q = np.zeros((len(PHI), 7, 3)), np.zeros((len(PHI), 7, 3))
        h = hasard(np.array([k, k + 0.5]), 8.0) - 0.5
        for i, (r, z) in enumerate(MERIDIEN):
            a = 2 * math.pi * (k + 0.5 + U) / FUSEAUX
            g = np.cos(U * math.pi)                         # gonflement entre deux galons
            f = r / 7.5
            n = np.array([math.sin(PHI[i]), math.cos(PHI[i])])
            b = 0.34 * f * g * (1 + 0.4 * h[0])
            jupe = (0.3 + 0.12 * h[1]) * g if i == len(PHI) - 1 else 0
            P[i] = np.stack([(r + b * n[0]) * np.cos(a), (r + b * n[0]) * np.sin(a), z + b * n[1] + jupe], 1)
            Q[i] = np.stack([U * 2 * math.pi * r / FUSEAUX, 0 * U + ABSCISSE[i], 0 * U + k % 4], 1)
        nappe(P @ R.T, Q[..., :2], f'fuseau-{k % 4}', 'fuseau', np.repeat([R @ (0, 0, -2.0)], len(PHI), 0), (4, 6), q=Q)
        a = 2 * math.pi * k / FUSEAUX
        r, z = MERIDIEN[-1]
        p = R @ (r * math.cos(a), r * math.sin(a), z)
        tuyau([p, noeud], 0.016, 'suspente', bouts=False)
        if k % 4 == 0:
            tuyau([p, noeud], 0.03, 'suspente', bouts=False, plan='suspente-loin', loin=True)
    r, z = MERIDIEN[0]
    for k in range(FUSEAUX // 2):                           # galons croisés sur la cheminée
        a = 2 * math.pi * k / FUSEAUX
        d = np.array([r * math.cos(a), r * math.sin(a), 0])
        tuyau([R @ (d + (0, 0, z)), R @ (-d + (0, 0, z))], 0.012, 'suspente', bouts=False)
    return {'fuseau': peindre_fuseau, 'suspente': gris(np.array((150, 152, 124)) / 255, 931, 1.6)}


def voile_affalee():
    """Voile tombée. Origine : la plateforme ; elle gît vers +X, ses suspentes en travers du sol."""
    n, m = 60, 76
    S, V = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(-1, 1, m + 1), indexing='ij')
    p = np.stack([S.ravel() * 9, V.ravel() * 3, 0 * S.ravel()], 1)
    B = lambda f, g: bruit(p * f, g).reshape(S.shape)
    demi = 2.75 * np.interp(S, (0, 0.12, 0.35, 0.6, 0.85, 1), (0.62, 0.9, 1.0, 0.78, 0.45, 0.16)) * (
        1 + 0.3 * B((0.6, 0.0, 1), 941) * np.sign(V) * np.abs(V))
    bord = np.clip(1 - np.abs(V) ** 3, 0, 1) ** 0.7 * np.clip(S / 0.04, 0, 1) ** 0.5
    bord *= np.clip((1 - S) / 0.12, 0, 1) ** 0.6
    # Plis tendus vers le sommet, froissés en travers ; poches d'air prises dessous.
    w = 2.6 * B((0.4, 0.55, 1), 942) + 1.3 * B((1.1, 1.0, 1), 943)
    pli = 1 - np.abs(np.sin(V * 11 + w))
    fronce = 1 - np.abs(np.sin(S * 23 + 3.0 * B((0.5, 0.8, 1), 949) + V * 3))
    air = np.clip(B((0.33, 0.42, 1), 944) + 0.4 * B((0.8, 0.9, 1), 945) + 0.05, 0, 1)
    Z = bord * (0.05 + 0.24 * pli * (0.55 + 0.45 * B((0.7, 1.3, 1), 946)) + 0.09 * fronce * (1 - pli) + 0.6 * air)
    Z -= 0.05 * (1 - np.clip(bord * 6, 0, 1))
    X = 6.2 + 8.4 * S + 0.35 * B((0.8, 0.7, 1), 947) - 0.5 * np.abs(np.sin(V * 9)) * (1 - S) ** 6
    Y = demi * V + 0.25 * B((0.6, 0.9, 1), 948) + 0.6 * np.sin(S * 3.4)
    P = np.stack([X, Y, Z], 2)
    s = np.concatenate([np.zeros((1, m + 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)])
    q = np.stack([s, V * 6 + 0.25 * w, pli * bord], 2)
    nappe(P, np.stack([X, V * 2.9], 2), 'affalee', 'affalee', (0, 0, 1), (6, 7), q=q, lisse=True)
    for k in range(15):
        j = 3 + 5 * k
        a = P[1, min(j, m)] + (0, 0, 0.02)
        h = hasard(np.array([k, k + 0.3, k + 0.6]), 19.0) - 0.5
        t = np.linspace(0, 1, 8)
        x = a[0] + (2.3 + h[0] - a[0]) * t
        y = a[1] * (1 - t) ** 1.2 + (0.55 * h[1] + 0.16 * np.sin(t * 9 + k)) * np.sin(t * math.pi) + 0.1 * h[2]
        tuyau(np.stack([x, y, 0.025 + (a[2] - 0.02) * (1 - t) ** 3 + 0.012 * np.sin(t * 13 + k)], 1), 0.013, 'suspente')
    t = np.linspace(0, 1, 9)
    tuyau(np.stack([2.9 - 2.7 * t, 0.14 * np.sin(t * 6), 0.04 + 0.12 * t ** 4], 1), 0.034, 'suspente', 5, lisse=True)

    def affalee(q, flou):
        s, v, creux = q.T
        t = Toile(len(q), VOILE * 0.97, flou)
        q = np.stack([s, v, 0 * s], 1)
        t.eclat(0.3 * creux - 0.24)
        t.eclat(0.07 * bruit(q * (0.5, 1.1, 1), 951) + 0.05 * bruit(q * (2.0, 5.0, 1), 952)
                + 0.03 * bruit(q * 14.0, 953))
        t.trait((v / 0.8 - np.round(v / 0.8)) * 0.3, VOILE * 0.6, l=0.02, force=0.75)
        t.trait((s / 0.95 - np.round(s / 0.95)) * 0.95, VOILE * 0.6, l=0.012, force=0.45)
        b = np.clip(bruit(q * (0.8, 1.6, 1), 954) - 0.35, 0, 1) * 0.6
        t.c += (TERRE.astype(np.float32) - t.c) * b[:, None].astype(np.float32)
        return t.c

    return {'affalee': affalee, 'suspente': gris(np.array((150, 152, 124)) / 255, 931, 1.6)}

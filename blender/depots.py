# Dépôts d'une base (E-01) : carburant en citernes souples, munitions en conteneurs dans un merlon de
# gabions. Importé par constructions.py. Ne se lance pas seul.
#
# Emprises : 14 × 8 m et 16 × 10 m. Formes relevées sur des photographies (approchées, à vérifier).
import math
import numpy as np

from formes import *
from conteneurs import (ACIER, LARGEUR, LINTEAU, LONGUEUR, ORANGE, POCHOIR, ROUGE, SABLE, SEUIL, VERT_ARMEE,
                        conteneur, ferrures, losange, peindre_cadre, peindre_coin, peindre_toit, peindre_tole,
                        peindre_vantail)
from defenses import hasard, peindre_bois, peindre_sac
from largage import FOND, VERT_BOIS, peindre_bache, peindre_caisse
from toiles import extincteur, jerrican, salir

TERRE = np.array((118, 98, 70)) / 255
GRAVIER = np.array((136, 128, 112)) / 255
CITERNE = np.array((178, 156, 104)) / 255
DOUBLURE = np.array((74, 82, 72)) / 255
GEOTEXTILE = np.array((150, 134, 104)) / 255
OBUS = np.array((86, 90, 60)) / 255
BLANC = np.array((226, 224, 214)) / 255


# ---------------------------------------------------------------------------
# Peintures communes.


def peindre_panneau(lignes, interdit=False, danger=False):
    """Panneau blanc à bord rouge : cigarette barrée ou losange de danger, puis des lignes de texte (chaîne,
    hauteur, abscisse, z)."""
    def f(q, flou):
        a, z, _ = q.T
        t = Toile(len(q), BLANC, flou)
        t.trait(boite(a, z, 0.0, 0.7, 0.0, 0.8), ROUGE, l=0.025, force=1.0)
        for chaine, h, a0, z0 in lignes:
            ecrire(t, chaine, h, a, z, a0, z0, NOIR, flou=0.002)
        if interdit:
            x, y = a - 0.35, z - 0.52
            d = np.hypot(x, y)
            t.pose(boite(x, y, -0.11, 0.07, -0.022, 0.012), NOIR)
            t.pose(boite(x, y, 0.08, 0.11, -0.022, 0.012), ORANGE)
            t.pose(np.where(d < 0.17, np.abs(x + y) / math.sqrt(2) - 0.018, 9.0), ROUGE)
            t.trait(d - 0.175, ROUGE, l=0.02, force=1.0)
        if danger:
            losange(t, a, z, 0.35, 0.52, 0.23)
        t.eclat(0.05 * bruit(q * (5.0, 5.0, 1), 701))
        coulures(t, a * 2, z * 2, 702, 0.9)
        return t.c
    return f


def panneau(x, y, cap, sorte, h=1.55):
    """Panneau de 0,7 × 0,8 m sur deux piquets, tourné vers `cap` (degrés)."""
    c, s = math.cos(math.radians(cap)), math.sin(math.radians(cap))
    p = lambda a, e, z: np.array([x - s * a + c * e, y + c * a + s * e, z])
    for a in (-0.27, 0.27):
        barre(p(a, -0.02, 0), p(a, -0.02, h - 0.03), 0.02, 'galva', 6, pas=(1, 2))
    q = np.array([[(0, 0, 0), (0.7, 0, 0)], [(0, 0.8, 0), (0.7, 0.8, 0)]], float)
    for sens, e in ((1, 0.012), (-1, -0.005)):
        quad(p(-0.35, e, h - 0.8), p(0.35, e, h - 0.8), p(0.35, e, h), p(-0.35, e, h), (sens * c, sens * s, 0),
             sorte if sens > 0 else 'galva', q=q, plan=None if sens > 0 else 'dos-panneau',
             densite=1.0 if sens > 0 else 0.2)


def courbe(P, n=24):
    """Ligne souple passant par les points `P`."""
    P = np.asarray(P, float)
    s = cumul(np.linalg.norm(np.diff(P, axis=0), axis=1))
    T = np.linspace(0, s[-1], n)
    m = np.gradient(P, s, axis=0)               # Hermite cubique, tangentes par différences
    i = np.clip(np.searchsorted(s, T) - 1, 0, len(s) - 2)
    h = (s[i + 1] - s[i])[:, None]
    r = ((T - s[i]) / h[:, 0])[:, None]
    return ((1 + 2 * r) * (1 - r) ** 2 * P[i] + r * (1 - r) ** 2 * h * m[i] + r * r * (3 - 2 * r) * P[i + 1]
            + r * r * (r - 1) * h * m[i + 1])


def anneaux(c, axe, profil, sorte, n=16, pas=(1, 2), plan=None, **k):
    """Pièce de révolution d'axe `axe` passant par `c` : `profil` = [(abscisse, rayon)]."""
    c, d = np.asarray(c, float), np.asarray(axe, float) / np.linalg.norm(axe)
    p = np.cross(d, (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)); p /= np.linalg.norm(p)
    q = np.cross(d, p)
    t = np.linspace(0, 2 * math.pi, n + 1)
    tour = np.cos(t)[:, None] * p + np.sin(t)[:, None] * q
    A = np.array([c + a * d + r * tour for a, r in profil])
    s = cumul([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(profil, profil[1:])])
    R = max(r for _, r in profil)
    uv = np.stack([np.repeat(s[:, None], n + 1, 1), np.repeat(t[None] * R, len(A), 0)], 2)
    z = np.repeat(np.array([a for a, _ in profil])[:, None], n + 1, 1)
    nappe(A, uv, plan or plan_neuf(sorte), sorte, np.array([c + a * d for a, _ in profil]), pas,
          q=np.stack([np.repeat(t[None], len(A), 0), z, 0 * z], 2), **k)


def flexible(P, r, sorte, n, **k):
    """Tuyau ou tube cintré ; sa peinture n'est pas celle des barres droites de la même sorte."""
    tuyau(P, r, sorte, n, plan='flexible-' + sorte, **k)


def volant(c, axe, r):
    """Volant d'une vanne : jante, rayons, tige."""
    c, d = np.asarray(c, float), np.asarray(axe, float)
    p = np.cross(d, (0.0, 1.0, 0.0) if abs(d[1]) < 0.9 else (1.0, 0.0, 0.0)); p /= np.linalg.norm(p)
    q = np.cross(d, p)
    t = np.linspace(0, 2 * math.pi, 11)
    flexible([c + r * (math.cos(a) * p + math.sin(a) * q) for a in t], 0.012, 'rouge', 4, bouts=False, lisse=True)
    for a in (0, math.pi / 2):
        e = r * (math.cos(a) * p + math.sin(a) * q)
        barre(c - e, c + e, 0.007, 'rouge', 4)
    barre(c - d * 0.12, c, 0.011, 'galva', 5)


# ---------------------------------------------------------------------------
# Dépôt de carburant : 14 × 8 × 1,6 m, deux citernes souples dans une cuvette, une aire de distribution.


CUVETTE = (-1.6, 0.0, 5.4, 4.0)         # centre et demi-côtés, au pied de la levée
LEVEE = ((0.0, 0.0), (0.22, 0.24), (0.46, 0.47), (0.62, 0.52), (0.8, 0.5), (1.02, 0.24), (1.2, 0.05))
CITERNES = ((-1.6, -1.39), (-1.6, 1.39))
DEMI = (4.05, 1.27, 1.12)               # demi-longueur, demi-largeur, hauteur d'une citerne pleine


def contour(t, n=100):
    """Tour de la cuvette, à `t` mètres du pied extérieur : rectangle aux angles arrondis, environ `n` points, les
    mêmes à tout `t`."""
    x0, y0, a, b = CUVETTE
    large, haut = (round(c / (a + b) * (n - 20) / 2) + 2 for c in (a, b))
    r, a, b = max(1.1 - t, 0.12), a - t, b - t
    P = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        c, g = np.array([sx * (a - r), sy * (b - r)]), np.linspace(0, math.pi / 2, 5) + k * math.pi / 2
        P += [c + r * np.array([math.cos(x), math.sin(x)]) for x in g]
        suivant = np.array([-sx * (a - r), sy * b]) if k % 2 == 0 else np.array([sx * a, -sy * (b - r)])
        P += [P[-1] + (suivant - P[-1]) * x for x in np.linspace(0, 1, large if k % 2 == 0 else haut)[1:-1]]
    return np.array([*P, P[0]]) + (x0, y0)


def cuvette():
    """Levée de terre et sa bâche d'étanchéité, retenue par des sacs de sable."""
    def rang(t, z, k=1.0):
        c = contour(t)
        p = np.concatenate([c, c[:, :1] * 0 + t], 1)
        d = (bruit(p * (0.9, 0.9, 1.2), 711) * 0.04 + bruit(p * (2.1, 2.1, 2.0), 712) * 0.012) * k
        d[-1] = d[0]
        return np.concatenate([c, np.maximum(z + d, 0.0)[:, None]], 1)
    x0, y0, a, b = CUVETTE
    terre = np.array([rang(t, z, min(z / 0.2, 1)) for t, z in LEVEE[:3]])
    nappe(terre, terre[..., :2], 'levee', 'terre', (0, 0, 1), (2, 3), densite=0.45, lisse=True)
    bache = [rang(t, z + 0.012, min(z / 0.2, 1)) for t, z in ((0.36, 0.38), *LEVEE[2:])]
    fond = np.array([(x0 + max(-a + b, min(a - b, p[0] - x0)), y0, 0.03) for p in bache[-1]])
    bache = np.array([*bache, bache[-1] * (1, 1, 0) + (0, 0, 0.03), fond])
    nappe(bache, bache[..., :2], 'doublure', 'doublure', (0, 0, 1), (1, 3), densite=0.55, lisse=True)
    c = contour(0.42)
    s = cumul(np.linalg.norm(np.diff(c, axis=0), axis=1))
    for k in range(26):
        u = (k + 0.5 + 0.35 * (hasard(k, 7.0) - 0.5)) / 26 * s[-1]
        x, y = np.interp(u, s, c[:, 0]), np.interp(u, s, c[:, 1])
        e = np.array([np.interp(u + 0.1, s, c[:, 0]) - x, np.interp(u + 0.1, s, c[:, 1]) - y])
        if x > 3.0 and abs(abs(y) - 1.39) < 0.5:        # passage des tuyaux
            continue
        sac((x, y, 0.5), 0.5, 0.32, 0.13, math.degrees(math.atan2(e[1], e[0])) + 14 * (hasard(k, 8.0) - 0.5), k,
            pas=(2, 2), densite=0.55, fin=False)


def citerne(n, x, y):
    """Citerne souple pleine : un coussin aux coins pincés, sa couture, ses poignées, son évent."""
    l, b, h = DEMI
    T = np.array([-1.0, -0.992, -0.965, -0.92, -0.85, -0.75, -0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6, 0.75, 0.85, 0.92,
                  0.965, 0.992, 1.0])
    g = np.linspace(math.radians(-62), math.radians(242), 27)
    A = np.zeros((len(T), len(g), 3))
    for i, t in enumerate(T):
        k = max(1 - abs(t) ** 5.0, 0.0) ** 0.42                 # hauteur le long de la citerne
        w = b * (1 - 0.075 * (1 - abs(t) ** 6) * abs(t) ** 2) * (1.0 if abs(t) > 0.9 else 0.985)
        c, s = sp(np.cos(g), 2.9), sp(np.sin(g), 2.5)
        z = 0.40 * h * k + np.where(s > 0, 0.60, 0.40) * h * k * s
        A[i] = np.stack([0 * g + x + t * l, y + w * c * (0.90 + 0.10 * k), 0.035 + z], 1)
    p = A.reshape(-1, 3)
    bout = np.clip((np.abs(p[:, 0] - x) / l - 0.55) / 0.45, 0, 1)
    plis = 0.03 * bout * np.sin((p[:, 1] - y) * 13.0 + 3 * bruit(p * 1.3, 721 + n)) + 0.018 * bruit(p * 2.1, 722 + n)
    A[..., 2] += (plis * np.clip((p[:, 2] - 0.25) / 0.3, 0, 1)).reshape(A.shape[:2])
    u = cumul(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(axis=1))
    v = cumul(np.linalg.norm(np.diff(A[9], axis=0), axis=1))
    uv = np.stack(np.meshgrid(u, v, indexing='ij'), 2)
    q = np.concatenate([A - (x, y, 0), 0 * A[..., :1] + n], 2)
    nappe(A, uv, f'citerne-{n}', 'citerne', np.array([(np.clip(a[0, 0], x - l * 0.9, x + l * 0.9), y, 0.3) for a in A]),
          (3, 3), q=np.stack([q[..., 0], q[..., 1], q[..., 2] + 10 * n], 2), densite=0.8, lisse=True)
    # Poignées le long de la couture, évent, brides.
    for s in (-1, 1):
        for a in np.linspace(-3.2, 3.2, 6):
            c = np.array([x + a, y + s * (b * 0.985 + 0.012), 0.46])
            flexible([c + (-0.12, 0, 0), c + (-0.09, s * 0.02, -0.07), c + (0, s * 0.03, -0.09),
                      c + (0.09, s * 0.02, -0.07), c + (0.12, 0, 0)], 0.012, 'sangle', 4, lisse=True)
    z = 0.035 + h
    for a, r, k in ((-1.7, 0.15, 0), (2.55, 0.17, 1)):
        anneaux((x + a, y, z - 0.03), (0, 0, 1), [(0.0, r), (0.05, r), (0.05, r * 0.55), (0.12, r * 0.5), (0.12, 0.0)],
                'galva', 14, plan=f'bride-{k}', densite=0.5)
    barre((x - 1.7, y, z + 0.08), (x - 1.7, y, z + 0.3), 0.035, 'galva', 8, pas=(1, 2))
    barre((x - 1.7, y, z + 0.29), (x - 1.7, y, z + 0.34), 0.075, 'rouge', 8, r2=0.05, pas=(1, 2))


def peindre_citerne(q, flou):
    """Toile enduite : lés soudés, marquages du dessus, poussière. q : voir `citerne`."""
    x, y, z = q.T
    n = np.floor(z / 10 + 0.05)
    z = z - 10 * n
    t = Toile(len(q), CITERNE, flou)
    p = np.stack([x + 13 * n, y, z], 1)
    t.eclat(0.06 * bruit(p * 0.6, 731) + 0.05 * bruit(p * (1.0, 5.0, 3.0), 732) + 0.03 * bruit(p * 9.0, 733)
            + 0.02 * bruit(p * 40.0, 734))
    for a in np.arange(-3.4, 3.5, 1.36):                    # lés soudés
        t.trait(x - a, CITERNE * 0.72, l=0.022, force=0.45)
        t.trait(np.abs(x - a) - 0.03, CITERNE * 0.5, l=0.004, force=0.5)
    dessus = z > 0.85
    for k, nom in enumerate(('F-34', 'GAZOLE')):
        ou = np.where(dessus & (n == k), 0.82 + 0.2 * bruit(p * 8.0, 735), 0.0)
        ecrire(t, nom, 0.42, x, y, -1.05 if k == 0 else -1.2, -0.05, NOIR * 1.4, ou=ou)
        ecrire(t, '20 M3 MAX', 0.16, x, y, -1.05 if k == 0 else -1.2, -0.42, NOIR * 1.4, ou=ou)
    b = np.clip(bruit(p * 1.1, 736) + 0.4 * bruit(p * 4.0, 737) - 0.05, 0, 1) * np.where(dessus, 0.42, 0.2)
    t.c += (np.array((118, 98, 70), np.float32) / 255 - t.c) * b[:, None].astype(np.float32)
    d = np.hypot(x - 2.55, y)
    t.eclat(-0.35 * np.clip(0.55 - d + 0.2 * bruit(p * 4.0, 738), 0, 0.5))       # égouttures à la bride
    t.trait(np.where(np.abs(y) > 1.1, z - 0.47, 9.0), CITERNE * 0.6, l=0.03, force=0.5)
    salir(t, z, p, 739, 0.3, 0.7)
    return t.c


def vanne(c, axe=(1, 0, 0)):
    """Vanne à volant sur un tuyau d'axe `axe`."""
    c, d = np.asarray(c, float), np.asarray(axe, float)
    anneaux(c - d * 0.15, d, [(0, 0.05), (0, 0.1), (0.03, 0.1), (0.03, 0.06), (0.09, 0.085), (0.21, 0.085),
                              (0.27, 0.06),
                              (0.27, 0.1), (0.3, 0.1), (0.3, 0.05)], 'fonte', 10, plan='vanne', densite=0.7)
    barre(c, c + (0, 0, 0.17), 0.032, 'fonte', 6)
    volant(c + (0, 0, 0.27), (0, 0, 1), 0.1)


def motopompe(x, y):
    """Motopompe sur châssis : moteur sous capot, pompe, réservoir, tableau de bord."""
    for s in (-1, 1):
        poutre((x - 0.8, y + s * 0.36, 0.1), (x + 0.8, y + s * 0.36, 0.1), 0.08, 0.12, 'olive', plan='chassis',
               graine=5)
        flexible(courbe([(x - 0.78, y + s * 0.36, 0.14), (x - 0.78, y + s * 0.36, 1.0), (x - 0.7, y + s * 0.36, 1.12),
                         (x + 0.68, y + s * 0.36, 1.12), (x + 0.78, y + s * 0.36, 1.0), (x + 0.78, y + s * 0.36, 0.14)],
                        14),
                 0.022, 'olive', 6, pas=(2, 2), lisse=True)
    for a in (-0.7, 0.7):
        poutre((x + a, y - 0.36, 0.1), (x + a, y + 0.36, 0.1), 0.08, 0.08, 'olive', plan='traverse', graine=6)
        barre((x + a, y - 0.36, 1.12), (x + a, y + 0.36, 1.12), 0.02, 'olive', 6)
    bloc(x - 0.12, x + 0.7, y - 0.27, y + 0.27, 0.2, 0.92, 'capot', 'olive', plan='capot', densite=1.3)
    bloc(x - 0.3, x - 0.12, y - 0.2, y + 0.2, 0.2, 0.62, 'fonte', plan='bloc-pompe')
    anneaux((x - 0.62, y, 0.42), (1, 0, 0), [(0, 0.0), (0, 0.13), (0.03, 0.2), (0.1, 0.24), (0.2, 0.24), (0.28, 0.17),
                                            (0.33, 0.1)], 'fonte', 16, plan='volute')
    barre((x - 0.74, y, 0.42), (x - 0.6, y, 0.42), 0.075, 'galva', 10, pas=(1, 2))
    barre((x - 0.48, y, 0.6), (x - 0.48, y, 0.86), 0.06, 'galva', 10, pas=(1, 2))
    barre((x + 0.45, y - 0.14, 0.9), (x + 0.45, y - 0.14, 1.28), 0.035, 'noir', 8, pas=(1, 2))
    barre((x + 0.45, y - 0.14, 1.27), (x + 0.6, y - 0.14, 1.36), 0.035, 'noir', 8)
    bloc(x - 0.5, x - 0.2, y + 0.3, y + 0.42, 0.74, 1.06, 'tableau', 'olive', plan='tableau', densite=1.6)


def filtre(x, y):
    """Filtre séparateur d'eau : corps cylindrique bombé, trois pieds, manomètres."""
    r = 0.27
    anneaux((x, y, 0.18), (0, 0, 1), [(0, 0.0), (0.0, 0.12), (0.05, 0.22), (0.12, r), (0.78, r), (0.78, 0.31),
                                      (0.84, 0.31),
                                      (0.84, r), (0.94, 0.22), (1.0, 0.1), (1.01, 0.0)], 'filtre', 18, plan='filtre')
    for a in (30, 150, 270):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        poutre((x + 0.25 * c, y + 0.25 * s, 0.36), (x + 0.33 * c, y + 0.33 * s, 0.0), 0.06, 0.03, 'olive',
               haut=(c, s, 0), pas=(1, 1), plan='pied', graine=7)
    barre((x, y, 1.18), (x, y, 1.3), 0.014, 'galva', 5)
    anneaux((x, y + 0.02, 1.33), (0, -1, 0), [(0, 0.0), (0, 0.055), (0.04, 0.055), (0.04, 0.0)], 'cadran', 12,
            plan='cadran', pas=(0, 0))


def touret(x, y):
    """Touret de distribution : tambour, tuyau enroulé, pistolet à son crochet."""
    profil = [(-0.3, 0.0), (-0.3, 0.4), (-0.27, 0.4), (-0.27, 0.2)]
    for k in range(7):
        c = -0.235 + 0.078 * k
        profil += [(c - 0.036, 0.29), (c, 0.325), (c + 0.036, 0.29)]
    profil += [(0.27, 0.2), (0.27, 0.4), (0.3, 0.4), (0.3, 0.0)]
    anneaux((x, y, 0.52), (0, 1, 0), profil, 'touret', 20, plan='touret', pas=(1, 2))
    for s in (-1, 1):
        for a in (-0.3, 0.3):
            barre((x, y + s * 0.36, 0.54), (x + a, y + s * 0.36, 0.05), 0.022, 'olive', 6)
        barre((x - 0.34, y + s * 0.36, 0.05), (x + 0.34, y + s * 0.36, 0.05), 0.022, 'olive', 6)
    barre((x, y - 0.4, 0.52), (x, y + 0.4, 0.52), 0.03, 'galva', 6)
    barre((x, y + 0.4, 0.52), (x + 0.02, y + 0.4, 0.72), 0.014, 'galva', 5)


def pistolet(c, cap):
    """Pistolet de distribution, posé ou accroché."""
    r = math.radians(cap)
    u, h = np.array([math.cos(r), math.sin(r), 0]), np.array([0, 0, 1.0])
    c = np.asarray(c, float)
    barre(c, c + u * 0.2, 0.03, 'alu', 8, pas=(1, 2))
    flexible([c + u * 0.2, c + u * 0.3 - h * 0.015, c + u * 0.38 - h * 0.07], 0.016, 'galva', 6, lisse=True)
    flexible([c + u * 0.02 - h * 0.02, c + u * 0.05 - h * 0.085, c + u * 0.17 - h * 0.085, c + u * 0.2 - h * 0.02],
             0.009, 'rouge', 4)


def depot_carburant():
    cuvette()
    for n, (x, y) in enumerate(CITERNES):
        citerne(n, x, y)
        # De la bride, par-dessus la levée, à la nourrice.
        z, s = 0.035 + DEMI[2], np.sign(y)
        a = x + 2.55
        flexible(courbe([(a, y, z + 0.04), (a + 0.06, y, z + 0.2), (a + 0.3, y, z + 0.24),
                         (a + 0.95, y - s * 0.05, z - 0.02),
                         (2.55, y - s * 0.12, 0.42), (2.95, y - s * 0.14, 0.44), (3.3, y - s * 0.16, 0.6),
                         (3.62, y - s * 0.2, 0.42), (3.95, y - s * 0.32, 0.17), (4.3, y - s * 0.42, 0.3),
                         (4.5, y - s * 0.45, 0.34)],
                        30), 0.055, 'noir', 8, pas=(2, 2), lisse=True)
        vanne((4.62, y - s * 0.45, 0.34))
    # Tapis de rétention de l'aire de distribution, son boudin.
    X, Y = np.linspace(4.02, 6.95, 7), np.linspace(-3.7, 3.7, 13)
    P = np.array([[(x, y, 0.028) for y in Y] for x in X])
    nappe(P, P[..., :2], 'tapis', 'tapis', (0, 0, 1), (6, 12), densite=0.55)
    c = [(4.05, -3.7), (6.94, -3.7), (6.94, 3.7), (4.05, 3.7), (4.05, -3.7)]
    for (x1, y1), (x2, y2) in zip(c, c[1:]):
        barre((x1, y1, 0.045), (x2, y2, 0.045), 0.05, 'boudin', 8, pas=(1, 2))
    # Nourrice, filtre, motopompe, départ vers le touret.
    barre((4.78, -1.2, 0.34), (4.78, 1.2, 0.34), 0.06, 'galva', 10, pas=(1, 2))
    for y in (-0.75, 0.75):
        poutre((4.78, y, 0.02), (4.78, y, 0.3), 0.06, 0.06, 'olive', haut=(1, 0, 0), plan='support', graine=8)
        bloc(4.63, 4.93, y - 0.12, y + 0.12, 0.028, 0.05, 'olive', pas=(0, 0), plan='semelle')
    filtre(5.62, 0.2)
    motopompe(5.75, 2.2)
    flexible(courbe([(4.82, 0.2, 0.34), (5.1, 0.2, 0.34), (5.38, 0.2, 0.4)], 6), 0.05, 'galva', 8, pas=(2, 2),
             lisse=True)
    flexible(courbe([(5.62, 0.44, 0.42), (5.6, 0.75, 0.32), (5.05, 1.1, 0.12), (4.72, 1.75, 0.16), (4.85, 2.15, 0.38),
                     (5.02, 2.2, 0.42)], 18), 0.05, 'noir', 8, pas=(2, 2), lisse=True)
    flexible(courbe([(5.27, 2.2, 0.84), (5.27, 2.18, 0.98), (5.3, 1.75, 0.92), (6.0, 1.35, 0.2), (6.45, 0.75, 0.08),
                     (6.5, -0.6, 0.08), (6.25, -1.45, 0.1), (5.8, -1.72, 0.3), (5.7, -1.78, 0.5)], 30), 0.042, 'noir',
             8, pas=(2, 2), lisse=True)
    touret(5.7, -2.15)
    g = np.linspace(0, 5.2 * math.pi, 44)
    r = 0.42 + 0.03 * np.sin(g * 1.3)
    L = np.stack([6.2 + r * np.cos(g), -3.02 - r * 0.95 * np.sin(g), 0.06 + 0.045 * np.floor(g / (2 * math.pi)) + 0.01
                  * np.sin(g * 3)], 1)
    flexible(np.concatenate([courbe([(5.72, -2.4, 0.78), (5.95, -2.45, 0.6), (6.2, -2.5, 0.2), (6.55, -2.75, 0.07)], 8),
                             L]),
             0.027, 'noir', 6, pas=(3, 2), lisse=True)
    pistolet((6.24, -3.1, 0.2), 200)
    # Fûts, jerricans, moyens de lutte contre le feu, panneaux.
    for k, (x, y) in enumerate(((4.5, 3.18), (5.12, 3.25))):
        anneaux((x, y, 0.028), (0, 0, 1), [(0, 0.0), (0.0, 0.285), (0.28, 0.285), (0.29, 0.295), (0.3, 0.285),
                                           (0.57, 0.285),
                                           (0.58, 0.295), (0.59, 0.285), (0.88, 0.285), (0.86, 0.26), (0.86, 0.0)],
                'fut', 18, plan='fut')
    for k in range(5):
        jerrican(4.42 + 0.23 * k, -3.3 + 0.03 * (k % 2), z=0.028)
    for y in (-1.02, -0.72):
        extincteur(6.72, y, 0.62)
    panneau(6.72, 3.05, 0, 'panneau-feu')
    panneau(3.98, -3.2, 0, 'panneau-carburant', 1.5)
    # Prise de terre : piquet et câble.
    barre((6.75, 1.45, 0.0), (6.75, 1.45, 0.6), 0.012, 'galva', 5)
    flexible(courbe([(6.75, 1.45, 0.52), (6.65, 1.7, 0.2), (6.6, 2.05, 0.12), (6.5, 2.2, 0.2)], 8), 0.007, 'jaune', 4,
             lisse=True)

    def doublure(q, flou):
        x, y, z = q.T
        p = np.stack([x, y, 0 * x], 1)
        t = Toile(len(q), DOUBLURE, flou)
        t.eclat(0.08 * bruit(p * 0.7, 741) + 0.09 * bruit(p * (6.0, 1.1, 1), 742) + 0.05 * bruit(p * (1.2, 9.0, 1), 743)
                + 0.03 * bruit(p * 30.0, 744))
        t.trait((x / 1.9 - np.round(x / 1.9)) * 1.9, DOUBLURE * 1.35, l=0.02, force=0.35)
        b = np.clip(bruit(p * 0.9, 745) + 0.5 * bruit(p * 3.7, 746) + 0.35, 0, 1) * np.where(z < 0.12, 0.6, 0.3)
        t.c += (TERRE.astype(np.float32) - t.c) * b[:, None].astype(np.float32)
        eau = np.clip((bruit(p * 0.8, 747) + 0.3 * bruit(p * 3.0, 748) - 0.25) * 6, 0, 1) * (z < 0.1)
        t.eclat(-0.42 * eau)
        return t.c

    def terre(q, flou):
        p = q * (1, 1, 1.5)
        t = Toile(len(q), TERRE, flou)
        t.eclat(0.14 * bruit(p * 1.7, 751) + 0.12 * bruit(p * 7.0, 752) + 0.1 * bruit(p * 24.0, 753))
        h = np.clip(bruit(p * 2.3, 754) + 0.6 * bruit(p * 9.0, 755) - 0.35 - q[:, 2], 0, 1) * 1.2
        t.c += (np.array((92, 98, 58), np.float32) / 255 - t.c) * np.clip(h, 0, 0.75)[:, None].astype(np.float32)
        return t.c

    def tapis(q, flou):
        x, y, _ = q.T
        p = np.stack([x, y, 0 * x], 1)
        t = Toile(len(q), np.array((70, 71, 68)) / 255, flou)
        t.eclat(0.06 * np.sign(np.sin(x * 2 * math.pi / 0.08)) * np.sign(np.sin(y * 2 * math.pi / 0.08))
                + 0.09 * bruit(p * 1.1, 761) + 0.05 * bruit(p * 8.0, 762))
        for a, b, r in ((5.0, 2.2, 0.55), (5.62, 0.2, 0.5), (4.75, -0.95, 0.35), (4.75, 0.95, 0.4), (6.2, -3.0, 0.45)):
            d = np.hypot(x - a, y - b) + 0.22 * bruit(p * 2.6, 763)
            t.eclat(-0.5 * np.clip((r - d) * 4, 0, 1))
        b = np.clip(bruit(p * 0.9, 764) + 0.5 * bruit(p * 4.0, 765) + 0.05, 0, 1) * 0.55
        t.c += (TERRE.astype(np.float32) - t.c) * b[:, None].astype(np.float32)
        return t.c

    def capot(q, flou):
        a, z, k = q.T
        l = k % 1000
        t = Toile(len(q), VERT_ARMEE * 1.05, flou)
        p = np.stack([a + k, z, 0 * a], 1)
        t.eclat(0.06 * bruit(p * 3.0, 771) + 0.05 * bruit(p * 13.0, 772))
        d = boite(a, z, 0.08, l - 0.08, 0.3, 0.82, 0.02)
        t.trait(d, VERT_ARMEE * 0.5, l=0.006, force=0.8)
        t.pose(np.where(np.sin(z * 2 * math.pi / 0.04) > -0.1, np.maximum(d + 0.05, 0.45 - z), 9.0), NOIR)
        t.pose(np.where(l > 0.6, boite(a, z, 0.2, 0.6, 0.33, 0.41), 9.0), JAUNE * 0.95, 0.9)
        coulures(t, a + k, z * 2, 773, 1.3)
        salir(t, z - 0.15, p, 774, 0.3, 0.6)
        return t.c

    def tableau(q, flou):
        a, z, k = q.T
        t = Toile(len(q), ACIER * 0.8, flou)
        for b in (0.08, 0.22):
            d = np.where(k % 1000 > 0.2, np.hypot(a - b, z - 0.97) - 0.045, 9.0)
            t.pose(d, BLANC); t.trait(d, NOIR, l=0.006, force=0.9)
            t.pose(np.where(d < 0, np.abs((a - b) - (z - 0.97)) - 0.004, 9.0), ROUGE)
        for b, c in ((0.07, ROUGE), (0.15, np.array((40, 120, 60)) / 255), (0.23, NOIR)):
            t.pose(np.where(k % 1000 > 0.2, np.hypot(a - b, z - 0.83) - 0.018, 9.0), c)
        return t.c

    def filtre_(q, flou):
        a, z, _ = q.T
        t = Toile(len(q), VERT_ARMEE * 1.12, flou)
        p = np.stack([np.cos(a), np.sin(a), z * 3], 1)
        t.eclat(0.06 * bruit(p * 2.0, 781) + 0.05 * bruit(p * 9.0, 782))
        t.pose(np.abs(z - 0.62) - 0.035, JAUNE)
        for k in range(12):                                     # boulons de la bride
            t.pose(np.hypot((np.mod(a - k * math.pi / 6 + math.pi, 2 * math.pi) - math.pi) * 0.3, z - 0.81) - 0.012,
                   ACIER)
        ecrire(t, 'F-34', 0.12, a * 0.27, z, 1.05, 0.33, POCHOIR, flou=0.002)
        rouiller(t, np.clip((bruit(p * 4.0, 783) + 0.4 * bruit(p * 15.0, 784) - 0.8) * 3, 0, 1))
        return t.c

    def touret_(q, flou):
        a, z, _ = q.T
        t = Toile(len(q), VERT_ARMEE, flou)
        p = np.stack([np.cos(a), np.sin(a), z * 4], 1)
        t.eclat(0.1 * bruit(p * 3.0, 787))
        t.pose(np.abs(z) - 0.272, NOIR * 1.35)
        t.eclat(0.12 * bruit(p * 11.0, 788))
        return t.c

    def fut(q, flou):
        a, z, _ = q.T
        t = Toile(len(q), np.array((58, 74, 88)) / 255, flou)
        p = np.stack([np.cos(a), np.sin(a), z * 2], 1)
        t.eclat(0.08 * bruit(p * 2.0, 791) + 0.06 * bruit(p * 9.0, 792))
        ecrire(t, 'HUILE', 0.12, a * 0.285, z, 0.55, 0.38, BLANC, flou=0.002)
        rouiller(t, np.clip((bruit(p * 3.0, 793) + 0.5 * bruit(p * 12.0, 794) - 0.8) * 3.0, 0, 1) * 0.8)
        return t.c

    def cadran(q, flou):
        t = Toile(len(q), BLANC, flou)
        t.eclat(0.1 * bruit(q * 30.0, 795))
        return t.c

    return {'citerne': peindre_citerne, 'doublure': doublure, 'terre': terre, 'tapis': tapis, 'capot': capot,
            'tableau': tableau, 'filtre': filtre_, 'touret': touret_, 'fut': fut, 'cadran': cadran, 'sac': peindre_sac,
            'panneau-feu': peindre_panneau((('DEFENSE DE FUMER', 0.04, 0.12, 0.2), ('ARRET MOTEUR', 0.04, 0.17, 0.11)),
                                           interdit=True),
            'panneau-carburant': peindre_panneau((('DEPOT DE', 0.06, 0.19, 0.64), ('CARBURANT', 0.06, 0.13, 0.53),
                                                  ('F-34  GAZOLE', 0.05, 0.13, 0.36), ('FLAMME NUE', 0.045, 0.16, 0.2),
                                                  ('INTERDITE', 0.045, 0.2, 0.12))),
            'boudin': gris(NOIR * 1.5, 796, 1.6), 'fonte': gris(np.array((92, 96, 92)) / 255, 797, 2.2),
            'olive': gris(VERT_ARMEE, 798, 1.8), 'sangle': gris(CITERNE * 0.6, 799, 1.6),
            'rouge': gris(ROUGE, 800, 1.4), 'jaune': gris(JAUNE, 801, 1.0),
            'metal': gris(ACIER, 802, 1.8), **ferrures()}


# ---------------------------------------------------------------------------
# Dépôt de munitions : 16 × 10 × 3 m, deux conteneurs dans un merlon de gabions en U, ouvert vers +x.


CASE = 16.0 / 15                        # côté d'une case de gabion
NIVEAU = 1.37                           # hauteur d'un rang
MERLON = 2 * NIVEAU
BOIS_BRUT = np.array((172, 144, 104)) / 255
RETRAIT_GABION = 0.075                  # du joint de deux cases à l'emprise du mur : la place du bombé


def face_de_gabions(a, u, n, sens, bouts):
    """Face du merlon, haute de deux rangs, de `n` cases depuis `a` vers `u` ; chaque case bombe. `bouts` : 1 pour
    un angle rentrant, -1 pour un angle saillant. Toutes les faces partagent la peinture de la première, la plus
    longue."""
    a, u, sens = (np.asarray(x, float) for x in (a, u, sens))
    s = np.concatenate([[k, k + 0.1, k + 0.32, k + 0.68, k + 0.9] for k in range(n)] + [[n]])
    creux = 1 - np.abs(2 * (s % 1) - 1) ** 3.2
    long = s * CASE
    long[0] -= RETRAIT_GABION * bouts[0]
    long[-1] += RETRAIT_GABION * bouts[1]
    Z, H = [], []
    for rang in range(2):
        for v, h in ((0.0, 0.35), (0.22, 0.85), (0.55, 1.0), (0.86, 0.7), (1.0, 0.1)):
            Z.append(NIVEAU * (rang + v) + (0.012 if v == 0.0 and rang else 0.0)); H.append(h)
    P = np.zeros((len(Z), len(s), 3))
    for i, (z, h) in enumerate(zip(Z, H)):
        b = bruit(np.stack([np.floor(s) * 3.1 + a[0], 0 * s + z, 0 * s + a[1]], 1), 821)
        d = RETRAIT_GABION * (creux * h * np.clip(0.8 + 0.5 * b, 0.4, 1.0) - 1)
        P[i, :, :2] = a + long[:, None] * u + d[:, None] * sens
        P[i, :, 2] = z
    uv = np.stack(np.meshgrid(Z, s * CASE, indexing='ij')[::-1], 2)
    nappe(P, uv, 'gabions', 'gabion', (*sens, 0), (3, 5), q=np.concatenate([uv, 0 * uv[..., :1]], 2))


def couronne(a, b, plan):
    """Terre tassée au sommet du merlon, de a à b (son axe)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    l = np.linalg.norm(b - a)
    u = (b - a) / l
    n = np.array([-u[1], u[0]])
    S = np.concatenate([[0, 0.1], np.linspace(0.3, l - 0.3, round(l / 0.4)), [l - 0.1, l]])
    W = np.array([-0.48, -0.42, -0.25, 0.0, 0.25, 0.42, 0.48])
    P = np.zeros((len(S), len(W), 3))
    for i, s in enumerate(S):
        xy = a + s * u + W[:, None] * n
        p = np.concatenate([xy, 0 * xy[:, :1]], 1)
        k = min(min(s, l - s) / 0.3, 1) ** 0.6           # les bouts s'éboulent
        z = 0.17 * k * (1 - np.abs(W / 0.48) ** 2.4) * (1 + 0.5 * bruit(p * 1.6, 823) + 0.4 * bruit(p * 4.1, 824))
        z = MERLON - 0.05 + np.where(np.abs(W) == 0.48, 0, z)
        P[i] = np.concatenate([xy, z[:, None]], 1)
    uv = np.stack(np.meshgrid(S, W, indexing='ij'), 2)
    nappe(P, uv, plan, 'terre', (0, 0, 1), (3, 3), densite=0.45, lisse=True)


def merlon():
    """Trois côtés de gabions, sur deux rangs."""
    x0, x1, y1, e = -8.0, 8.0, 5.0, CASE
    for s in (-1, 1):
        u, k = ((1, 0), 1) if s < 0 else ((-1, 0), -1)
        face_de_gabions((x0 if s < 0 else x1, s * y1), u, 15, (0, s), (-1, -1))                 # dehors
        face_de_gabions((x1 if s < 0 else x0 + e, s * (y1 - e)), (-u[0], 0), 14, (0, -s), (-k, k))   # dedans
        face_de_gabions((x1, -y1 if s < 0 else y1 - e), (0, 1), 1, (1, 0), (-1, -1))            # bout
        couronne((x0 + 0.05, s * (y1 - e / 2)), (x1 - RETRAIT_GABION, s * (y1 - e / 2)), 'couronne')
    # Le fond : neuf cases dehors et sept dedans, un peu étirées.
    for a, u, n, sens, k in (((x0, y1), -1, 9, (-1, 0), -1), ((x0 + e, -y1 + e), 1, 7, (1, 0), 1)):
        face_de_gabions(a, (0, u * (10.0 if n == 9 else 10.0 - 2 * e) / (n * CASE)), n, sens, (k, k))
    couronne((x0 + e / 2, -y1 + 0.6 * e), (x0 + e / 2, y1 - 0.6 * e), 'couronne-fond')


def cour():
    """Aire de grave compactée entre les branches du merlon, son bord irrégulier vers l'entrée."""
    X = np.concatenate([np.linspace(-7.0, 7.2, 9), [7.75, 7.97]])
    Y = np.linspace(-3.95, 3.95, 25)
    P = np.zeros((len(X), len(Y), 3))
    for i, x in enumerate(X):
        p = np.stack([0 * Y + x, Y, 0 * Y], 1)
        bord = 0 * Y if i < len(X) - 2 else 0.3 * np.minimum(bruit(p * (0, 1.1, 1), 831) + 0.5 * bruit(p * (0, 3, 1),
                                                                                                       833), 0)
        z = 0.05 + 0.012 * bruit(p * 0.9, 832) if i < len(X) - 1 else 0 * Y
        P[i] = np.stack([x + bord, Y, z], 1)
    nappe(P, P[..., :2], 'cour', 'cour', (0, 0, 1), (2, 4), densite=0.5, lisse=True)


def palette(x, y, cap, z=0.05, l=1.2, b=0.8):
    """Palette de bois ; rend la fonction qui pose un point dessus."""
    c, s = math.cos(math.radians(cap)), math.sin(math.radians(cap))
    p = lambda a, e, h: np.array([x + c * a - s * e, y + s * a + c * e, z + h])
    for e in (-b / 2 + 0.05, 0, b / 2 - 0.05):
        poutre(p(-l / 2, e, 0.05), p(l / 2, e, 0.05), 0.1, 0.1, 'bois', pas=(0, 0), plan=f'longeron-{l}', graine=1)
    n = 7
    for k in range(n):
        a = -l / 2 + 0.05 + (l - 0.1) * k / (n - 1)
        poutre(p(a, -b / 2, 0.111), p(a, b / 2, 0.111), 0.1, 0.022, 'bois', pas=(1, 1) if k == 0 else (0, 0),
               plan=f'planche-{b}-{k % 3}', graine=2 + k % 3)
    return p


PROFIL_OBUS = ((0.0, 0.0), (0.0, 0.07), (0.03, 0.0775), (0.1, 0.0775), (0.13, 0.079), (0.15, 0.0775), (0.42, 0.0775),
               (0.56, 0.066), (0.68, 0.04), (0.72, 0.031), (0.72, 0.0))


def obus_sur_palette(x, y, cap):
    """Huit obus de 155 mm debout, leur bouchon de levage, cerclés."""
    p = palette(x, y, cap, l=0.84, b=0.5)
    for i in range(4):
        for j in range(2):
            c = p(-0.285 + 0.19 * i, -0.095 + 0.19 * j, 0.123)
            anneaux(c, (0, 0, 1), PROFIL_OBUS, 'obus', 10, plan='obus', pas=(0, 0), densite=1.2)
            flexible([c + (-0.03, 0, 0.72), c + (-0.028, 0, 0.78), c + (0, 0, 0.8), c + (0.028, 0, 0.78),
                      c + (0.03, 0, 0.72)],
                     0.008, 'jaune', 4)
    for z in (0.3, 0.5):                        # feuillards
        t = [p(a, e, 0.123 + z) for a, e in ((-0.37, -0.18), (0.37, -0.18), (0.37, 0.18), (-0.37, 0.18),
                                             (-0.37, -0.18))]
        A = np.array([[q - (0, 0, 0.012) for q in t], [q + (0, 0, 0.012) for q in t]])
        L = cumul([0.74, 0.36, 0.74, 0.36])
        nappe(A, np.array([[(a, 0) for a in L], [(a, 0.024) for a in L]]), 'feuillard', 'galva', A.mean(1), (0, 0))
    loft([(z, [(x + a * k, y + e * k) for a, e in ((-0.37, -0.18), (0.37, -0.18), (0.37, 0.18), (-0.37, 0.18))])
          for z, k in ((0.17, 1.0), (0.9, 0.9))], 'obus-loin',
         'obus-loin', plan='obus-loin', densite=0.4, loin=True)


def caisse(c, cap, n, sorte='caisse'):
    """Caisse de munitions, 0,87 × 0,545 × 0,35 m, le milieu de son fond en `c` ; `sorte` : verte ou de bois brut."""
    r = math.radians(cap)
    R = np.array([[math.cos(r), math.sin(r)], [-math.sin(r), math.cos(r)]])
    pied = [np.array(q) @ R + c[:2] for q in ((-0.435, -0.272), (0.435, -0.272), (0.435, 0.272), (-0.435, 0.272))]
    e = c[2] - FOND                             # la peinture compte ses planches depuis FOND
    avant = len(NAPPES)
    loft([(c[2], pied), (c[2] + 0.35, pied)], sorte, plan=f'{sorte}-{n % 5}')
    for x in NAPPES[avant:]:
        x.q = x.q - (0, e, 0)
    quad(*((*p, c[2] + 0.35) for p in pied), (0, 0, 1), sorte + '-dessus', plan=f'{sorte}-dessus-{n % 3}')


def pile(x, y, cap, etages, graine, bachee=False, sorte='caisse'):
    """Caisses empilées sur une palette, deux par rang."""
    p = palette(x, y, cap)
    k = 0
    for h in range(etages):
        for s in (-1, 1):
            k += 1
            d = (hasard(np.array([k, k + 0.4, k + 0.8]), graine) - 0.5) * (0.03, 0.03, 5)
            if h < etages - 1 or s < 0 or graine % 2 == 0:
                caisse(p(d[0], s * 0.283 + d[1], 0.123 + 0.352 * h), cap + d[2], k + graine, sorte)
    if bachee:
        h = 0.123 + 0.352 * etages
        A = []
        for i, (r, z) in enumerate(((0.0, h + 0.035), (0.55, h + 0.035), (0.94, h + 0.02), (1.04, h - 0.06),
                                    (1.09, h * 0.55), (1.16, 0.18))):
            t = np.linspace(0, 2 * math.pi, 33)
            c, s = sp(np.cos(t), 7.0), sp(np.sin(t), 7.0)
            o = 1 + (0.05 * np.sin(t * 9 + graine) + 0.03 * np.sin(t * 17)) * max(i - 2, 0) / 3
            A.append([p(a * 0.64 * r * w, b * 0.6 * r * w, z + 0.02 * math.sin(7 * a + 3 * b) * (i > 0))
                      for a, b, w in zip(c, s, o)])
        peau(A, f'bache-{graine}', 'bache', (1, 2), densite=0.7, lisse=True)


def interieur(x0, x1, y0, y1):
    """Dedans d'un conteneur ouvert : plancher, parois, plafond, fond perdu dans l'ombre."""
    z0, z1 = SEUIL, LINTEAU
    X = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    for a, b, s in ((X[0], X[1], (0, 1, 0)), (X[3], X[2], (0, -1, 0)), (X[0], X[3], (1, 0, 0))):
        quad((*a, z0), (*b, z0), (*b, z1), (*a, z1), s, 'dedans', pas=(1, 1), densite=0.4)
    quad(*((*p, z0) for p in X), (0, 0, 1), 'plancher', densite=0.4)
    quad(*((*p, z1) for p in X), (0, 0, -1), 'dedans', densite=0.3)


def depot_munitions():
    merlon()
    cour()
    x0 = -6.55
    conteneur(x0, -0.24 - LARGEUR)
    conteneur(x0, 0.24, '-sable', ouvert=True)
    x1 = x0 + LONGUEUR
    # Le conteneur ouvert : caisses jusqu'au plafond, le dernier rang entamé.
    interieur(x1 - 1.9, x1 - 0.1, 0.36, 0.24 + LARGEUR - 0.12)
    k = 0
    for i, etages in ((0, 6), (1, 4)):
        for h in range(etages):
            for j in range(4):
                k += 1
                if i == 1 and h == etages - 1 and j > 1:
                    continue
                e = (hasard(np.array([k, k + 0.3]), 12.0) - 0.5) * 0.02
                if i == 1 or h >= 3:
                    caisse((x1 - 1.35 + 0.89 * i + e[0], 0.65 + 0.535 * j + e[1] * 0.4, SEUIL + 0.01 + 0.352 * h), 0, k)
    # La cour : obus sur palettes à gauche, caisses à droite, passage au milieu.
    for i in range(3):
        for j in range(2):
            obus_sur_palette(1.75 + 1.1 * i, 3.45 - 0.72 * j, 2 * (hasard(i + 3 * j, 4.0) - 0.5) * 5)
    pile(5.6, 3.15, 88, 3, 2, sorte='caisse-brute')
    pile(1.6, -3.2, 3, 4, 4)
    pile(3.05, -3.25, -2, 4, 6, bachee=True)
    pile(4.5, -3.2, 5, 3, 7)
    pile(1.75, -2.05, 92, 2, 9, sorte='caisse-brute')
    caisse(np.array([3.6, -1.9, 0.05]), 24, 3, 'caisse-brute')
    # Poste d'incendie : extincteurs, bac à sable, pelle ; panneaux à l'entrée.
    for y in (-3.62, -3.35):
        extincteur(6.55, y, 0.62)
    bloc(5.75, 6.3, -3.8, -3.3, 0.05, 0.5, 'bac', 'sable', plan='bac')
    barre((6.38, -3.78, 0.05), (6.36, -3.9, 1.15), 0.018, 'bois', 6)
    panneau(7.4, -3.25, 0, 'panneau-feu')
    panneau(7.4, 3.25, 0, 'panneau-danger')

    def gabion(q, flou):
        s, z, _ = q.T
        t = Toile(len(q), GEOTEXTILE, flou)
        p = np.stack([s, z, 0 * s], 1)
        c, r = np.floor(s / CASE), np.floor(z / NIVEAU)
        f, h = s - c * CASE, z - r * NIVEAU
        t.eclat((hasard(c + 17 * r, 5.0) - 0.5) * 0.14 + 0.08 * bruit(p * 1.2, 841) + 0.06 * bruit(p * (9.0, 5.0, 1),
                                                                                                   842)
                + 0.05 * bruit(p * 34.0, 843))
        k = np.clip(bruit(p * 1.6, 844) + 0.5 * bruit(p * 6.0, 845) - 0.15, 0, 1) * 0.6     # terre qui suinte
        t.c += (TERRE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
        coulures(t, s, z, 846, 1.1, rouille=0.5)
        m = 0.0763                              # treillis soudé, son ombre
        a, b = (np.abs((x / m) % 1 - 0.5) for x in (f, h))
        g = 0.5 - np.maximum(a, b)
        t.eclat(-0.22 * np.exp(-np.abs(0.5 - np.maximum(np.abs(((f - 0.008) / m) % 1 - 0.5),
                                                        np.abs(((h + 0.01) / m) % 1 - 0.5)))
                               * m / 0.008))
        t.pose(g * m - 0.0032, np.array((128, 128, 120)) / 255, 0.85)
        e = np.minimum(f, CASE - f)             # ressort qui joint deux cases, ourlet du haut
        t.eclat(-0.4 * np.exp(-e / 0.03))
        t.pose(np.abs(e - 0.012 - 0.008 * np.sin(z * 2 * math.pi / 0.05)) - 0.006, np.array((96, 94, 86)) / 255)
        t.eclat(np.where(NIVEAU - h < 0.09, 0.1, 0.0) - 0.35 * np.exp(-h / 0.02) * (r > 0))
        salir(t, z, p, 847, 0.5, 0.8)
        return t.c

    def terre(q, flou):
        t = Toile(len(q), TERRE * 1.08, flou)
        t.eclat(0.14 * bruit(q * 1.9, 851) + 0.12 * bruit(q * 8.0, 852) + 0.1 * bruit(q * 25.0, 853))
        h = np.clip(bruit(q * 1.7, 854) + 0.6 * bruit(q * 7.0, 855) - 0.45, 0, 1) * 1.3
        t.c += (np.array((96, 102, 60), np.float32) / 255 - t.c) * np.clip(h, 0, 0.8)[:, None].astype(np.float32)
        return t.c

    def cour_(q, flou):
        x, y, _ = q.T
        p = np.stack([x, y, 0 * x], 1)
        t = Toile(len(q), GRAVIER, flou)
        t.eclat(0.08 * bruit(p * 0.7, 861) + 0.1 * bruit(p * 9.0, 862) + 0.13 * bruit(p * 24.0, 863))
        for c in (-0.85, 0.85):                 # ornières du chariot
            d = np.abs(y - c - 0.12 * np.sin(x * 0.9)) - 0.16
            m = np.clip(-d / 0.1, 0, 1) * np.clip((x + 0.6) / 0.8, 0, 1) * (0.5 + 0.3 * bruit(p * 3.0, 864))
            t.c += (TERRE.astype(np.float32) * 0.82 - t.c) * m[:, None].astype(np.float32)
        b = np.clip(bruit(p * 0.8, 865) + 0.5 * bruit(p * 3.1, 866) - 0.15, 0, 1) * 0.7
        t.c += (TERRE.astype(np.float32) - t.c) * b[:, None].astype(np.float32)
        t.eclat(-0.3 * np.clip(bruit(p * 1.3, 867) - 0.45, 0, 1))
        return t.c

    def obus(q, flou):
        a, z, _ = q.T
        t = Toile(len(q), OBUS, flou)
        p = np.stack([np.cos(a), np.sin(a), z * 6], 1)
        t.eclat(0.06 * bruit(p * 3.0, 871) + 0.05 * bruit(p * 11.0, 872))
        t.pose(np.abs(z - 0.125) - 0.018, np.array((150, 92, 54)) / 255)
        t.pose(np.abs(z - 0.655) - 0.012, JAUNE)
        ecrire(t, '155 H', 0.045, a * 0.0775, z, 0.05, 0.36, JAUNE, flou=0.001)
        ecrire(t, 'EXPLOSIF', 0.03, a * 0.0775, z, 0.05, 0.3, JAUNE, flou=0.001)
        t.pose(0.7 - z, JAUNE)
        return t.c

    def obus_loin(q, flou):
        a, z, _ = q.T
        t = Toile(len(q), OBUS, flou)
        t.eclat(-0.7 * np.abs((a / 0.187) % 1 - 0.5) * 1.6 + 0.1)
        t.pose(np.abs(z - 0.83) - 0.02, JAUNE)
        return t.c

    def bac(q, flou):
        a, z, k = q.T
        t = Toile(len(q), ROUGE, flou)
        t.eclat(0.1 * bruit(np.stack([a + k, z, 0 * a], 1) * 5.0, 875))
        ecrire(t, 'SABLE', 0.12, a, z, 0.07, 0.22, BLANC, ou=(k % 1000 < 0.53) * 1.0, flou=0.002)
        salir(t, z, q, 876, 0.25, 0.7)
        return t.c

    def bacs_dessus(q, flou):
        t = Toile(len(q), np.array((196, 172, 122)) / 255, flou)
        t.eclat(0.1 * bruit(q * 9.0, 877) + 0.1 * bruit(q * 30.0, 878))
        return t.c

    def plancher(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), np.array((128, 100, 68)) / 255, flou)
        t.eclat(0.12 * bruit(q * (2.0, 30.0, 1), 879))
        return t.c

    munitions = (('155 MM', 0.075, 0.2, 0.2), ('EXPLOSIF 1.1', 0.05, 0.2, 0.09))
    beige, vert = SABLE * 1.02, VERT_ARMEE * 1.1
    return {'gabion': gabion, 'terre': terre, 'cour': cour_, 'obus': obus, 'obus-loin': obus_loin, 'bac': bac,
            'sable': bacs_dessus, 'plancher': plancher, 'dedans': gris(SABLE * 0.7, 881, 1.6),
            'caisse': lambda q, flou: peindre_caisse(q, flou, munitions),
            'caisse-dessus': gris(VERT_BOIS * 1.08, 883, 2.0, 0.08),
            'caisse-brute': lambda q, flou: peindre_caisse(q, flou, munitions, BOIS_BRUT, NOIR * 1.6),
            'caisse-brute-dessus': gris(BOIS_BRUT * 1.05, 884, 2.0, 0.08), 'bache': peindre_bache(885),
            'bois': peindre_bois(np.array((158, 130, 92)) / 255, 887),
            'tole': peindre_tole(vert, 889, ((0, 'MUNITIONS', 0.3, 0.5, 1.6),), ((0, 5.2, 1.55, 0.36),)),
            'cadre': peindre_cadre(VERT_ARMEE, 891), 'coin': peindre_coin(VERT_ARMEE, 893),
            'toit': peindre_toit(VERT_ARMEE, 895),
            'vantail': peindre_vantail(vert, 897, ((0, 0.6, 1.75, 0.22), (1, 0.55, 1.75, 0.22)),
                                       ((0, 'N 4', 0.16, 0.43, 0.42),)),
            'tole-sable': peindre_tole(beige, 901, usure=1.1), 'cadre-sable': peindre_cadre(SABLE, 903),
            'coin-sable': peindre_coin(SABLE, 905), 'toit-sable': peindre_toit(SABLE, 907),
            'vantail-sable': peindre_vantail(beige, 909, ((0, 0.6, 1.75, 0.22), (1, 0.55, 1.75, 0.22))),
            'panneau-feu': peindre_panneau((('DEFENSE DE FUMER', 0.04, 0.12, 0.2),
                                            ('ARMES DECHARGEES', 0.04, 0.12, 0.11)),
                                           interdit=True),
            'panneau-danger': peindre_panneau((('DEPOT DE MUNITIONS', 0.036, 0.12, 0.2),
                                               ('ENTREE INTERDITE', 0.036, 0.15, 0.12)),
                                              danger=True),
            'rouge': gris(ROUGE, 913, 1.4), 'jaune': gris(JAUNE, 915, 1.0), **ferrures()}

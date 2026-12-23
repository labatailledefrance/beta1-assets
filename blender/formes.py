# Formes et peintures simples des modèles faits par le projet (E-01) : importé par
# navires.py et par les scripts des constructions. Ne se lance pas seul.
#
# Repère : mètres, +X avant ou longueur, +Y gauche, +Z haut. Construction et sortie : nappes.py.
import math
import numpy as np

from nappes import *

ROUILLE = np.array((128, 84, 56)) / 255

# ---------------------------------------------------------------------------
# Formes.

ICI = [0]


def plan_neuf(nom):
    ICI[0] += 1
    return f'{nom}-{ICI[0]}'


def quad(a, b, c, d, sens, sorte, pas=(1, 1), densite=1.0, plan=None, q=None):
    """Rectangle a, b, c, d (tour du bord), vu du côté de `sens`."""
    a, b, c, d = (np.asarray(x, float) for x in (a, b, c, d))
    l, h = np.linalg.norm(b - a), np.linalg.norm(d - a)
    nappe([[a, b], [d, c]], [[(0, 0), (l, 0)], [(0, h), (l, h)]], plan or plan_neuf(sorte), sorte, sens, pas, q=q,
          densite=densite)


def loft(niveaux, sorte, toit=None, dessous=None, pas=(1, 1), densite=1.0, plan=None, reel=False, faces=None,
         loin=False):
    """Volume à pans : `niveaux` = [(z, contour)], contours convexes de mêmes sommets, dans le
    sens direct vu de dessus. Peinture des murs : q = (abscisse sur le pan, z, 1000 × pan +
    longueur du pan). `toit`, `dessous` : sorte de la face du haut, du bas (aucune : ouverte).
    `reel` : abscisse comptée sur le pan de chaque niveau, sans l'étirer à la plus grande longueur.
    `faces` : densité de peinture du toit et du dessous (par défaut, `densite`) ; `loin` : absent de près."""
    plan = plan or plan_neuf(sorte)
    Z = [z for z, _ in niveaux]
    C = [np.asarray(c, float) for _, c in niveaux]
    n = len(C[0])
    L = np.array([[np.linalg.norm(c[(k + 1) % n] - c[k]) for k in range(n)] for c in C]).max(axis=0)
    A, Q, U = [], [], []
    v = cumul([math.hypot(Z[i + 1] - Z[i], np.abs(C[i + 1] - C[i]).max()) for i in range(len(Z) - 1)])
    depart = cumul(L)
    for i, (z, c) in enumerate(zip(Z, C)):
        a, q, u = [], [], []
        for k in range(n):
            for t, p in ((0, c[k]), (1, c[(k + 1) % n])):
                a.append((p[0], p[1], z))
                q.append((t * (np.linalg.norm(c[(k + 1) % n] - c[k]) if reel else L[k]), z, 1000 * k + L[k]))
                u.append((depart[k] + t * L[k], v[i]))
        A.append(a); Q.append(q); U.append(u)
    A = np.array(A)
    nappe(A, U, plan, sorte, A.mean(axis=1), pas, q=np.array(Q), densite=densite, loin=loin)
    for face, i, s in ((toit, -1, 1), (dessous, 0, -1)):
        if face:
            c = C[i]
            t = np.concatenate([c, c[:1]])
            P = np.stack([np.concatenate([np.full((n + 1, 1), x) for x in c.mean(axis=0)], axis=1), t])
            z = np.full(P.shape[:2] + (1,), Z[i])
            nappe(np.concatenate([P, z], axis=2), P - t.min(axis=0), plan + f'-{face}{i}', face, (0, 0, s),
                  (1, 1) if pas[0] else (0, 0), densite=densite if faces is None else faces, loin=loin)


def rectangle(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def bloc(x0, x1, y0, y1, z0, z1, sorte, toit=None, **k):
    """Boîte ; pans : 0 vers -y (tribord), 1 avant, 2 bâbord, 3 arrière."""
    loft([(z0, rectangle(x0, x1, y0, y1)), (z1, rectangle(x0, x1, y0, y1))], sorte, toit or sorte, **k)


def barre(a, b, r, sorte='barre', n=3, pas=(0, 0), r2=None):
    """Tige : toutes celles d'une sorte partagent la même tache de peinture."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    p = np.cross(d, (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)); p /= np.linalg.norm(p)
    q = np.cross(d, p)
    t = np.linspace(0, 2 * math.pi, n + 1)
    c = np.cos(t)[:, None] * p + np.sin(t)[:, None] * q
    A = [a + 0 * c, a + r * c, b + (r if r2 is None else r2) * c, b + 0 * c]
    u = np.stack([np.repeat(np.array([[0.0], [0.05], [0.95], [1.0]]), n + 1, 1),
                  np.repeat(t[None] / (2 * math.pi) * 0.4, 4, 0)], 2)
    nappe(A, u, 'commun-' + sorte, sorte, [a, a, b, b], pas)


def boule(c, r, sorte='dome', n=16, pas=(2, 2), bas=-0.8):
    """Dôme : sphère coupée en bas."""
    a = np.linspace(math.asin(bas), math.pi / 2, n // 2 + 2)
    t = np.linspace(0, 2 * math.pi, n + 1)
    A = [np.stack([c[0] + r * math.cos(x) * np.cos(t), c[1] + r * math.cos(x) * np.sin(t),
                   0 * t + c[2] + r * math.sin(x)], 1) for x in a]
    u = np.stack([np.repeat((a / math.pi)[:, None], n + 1, 1), np.repeat(t[None] / math.pi, len(a), 0)], 2)
    nappe(A, u * 1.2, 'boule-' + sorte, sorte, np.repeat([c], len(a), 0), pas)


def tuyau(P, r, sorte, n=3, pas=(0, 0), plan=None, bouts=True, lisse=False, loin=False):
    """Corde, câble ou tuyau le long de la ligne `P` ; tous ceux d'une sorte partagent la même peinture."""
    P = np.asarray(P, float)
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    h = np.array([0.0, 0.0, 1.0]) if abs(d[0][2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    a = np.linspace(0, 2 * math.pi, n + 1)
    A = []
    for p, t in zip(P, d):              # repère transporté le long de la ligne
        h = h - t * (h @ t); h /= np.linalg.norm(h)
        A.append(p + r * (np.cos(a)[:, None] * h + np.sin(a)[:, None] * np.cross(t, h)))
    if bouts:
        A, P = [A[0] * 0 + P[0], *A, A[-1] * 0 + P[-1]], np.concatenate([P[:1], P, P[-1:]])
    u = np.abs((np.arange(len(A)) / 4.0) % 2 - 1)       # la même tache, parcourue en aller et retour
    nappe(A, np.stack([np.repeat(u[:, None] * 0.6, n + 1, 1), np.repeat(a[None] / (2 * math.pi) * 0.2, len(A), 0)], 2),
          plan or 'commun-' + sorte, sorte, P, (1, 1) if loin else pas, lisse=lisse, loin=loin)


def poutre(a, b, l, h, sorte, haut=(0, 0, 1), pas=(1, 1), plan=None, graine=None, densite=1.0):
    """Pièce de section `l` × `h` de a à b ; `h` est du côté de `haut`. Peinture : q = (longueur, tour de
    la section depuis un angle, graine)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    d = (b - a) / L
    y = np.cross(np.asarray(haut, float), d); y /= np.linalg.norm(y)
    z = np.cross(d, y)
    coins = [y * s * l / 2 + z * t * h / 2 for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
    A = [[a] * 5, [a + c for c in coins], [b + c for c in coins], [b] * 5]
    v = cumul([l, h, l, h])
    e = min(l, h) / 2
    U = [[(x, w) for w in v] for x in (0, e, e + L, 2 * e + L)]
    if graine is None:
        ICI[0] += 1
        graine = ICI[0]
    nappe(A, U, plan or plan_neuf(sorte), sorte, [a, a, b, b], pas,
          q=np.array([[(x, w, graine) for w in v] for x in (-e, 0, L, L + e)]), densite=densite)


def semis(quads, uv, sorte, plan, sens=(0, 0, 1), q=None, pas=(0, 0)):
    """Petites plaques séparées (n, 4 coins, 3), vues des deux côtés, en une seule nappe ; `uv` (n, 4, 2)."""
    F, U = np.asarray(quads, float), np.asarray(uv, float)
    n = len(F)
    range_ = lambda X: X[:, [0, 1, 3, 2]].reshape(2 * n, 2, -1)
    trous = np.zeros((2 * n - 1, 1), bool)
    trous[1::2] = True                  # rien entre deux plaques
    nappe(range_(F), range_(U), plan, sorte, sens, pas, q=None if q is None else range_(np.asarray(q, float)),
          trous=trous)


def sac(c, l, b, h, cap, graine, sorte='sac', pas=(3, 2), densite=1.0, fin=True):
    """Sac de sable rempli, posé à plat, son milieu en `c`, sa longueur vers `cap` (degrés) ; `fin` : plus de
    facettes. Peinture : q = repère du sac, x + 10 × graine."""
    T = np.array([-1.0, -0.96, -0.8, 0.0, 0.8, 0.96, 1.0] if fin else [-1.0, -0.92, 0.0, 0.92, 1.0])
    A = []
    for i, t in enumerate(T):
        k = (1 - min(abs(t), 0.999) ** 7) ** 0.45
        a = anneau(t * l / 2, 0, b / 2 * (0.7 + 0.3 * k), b / 2 * (0.7 + 0.3 * k), -h / 2 * k, h / 2 * k, 2.7,
                   8 if fin else 6)
        A.append(a if 0 < i < len(T) - 1 else a * (1, 0, 0) + (0, 0, -h * 0.12))
    A = np.array(A)
    g = A.reshape(-1, 3) * 5.0 + graine * 13.7
    d = np.stack([bruit(g + k * 71.0, 911 + k) for k in range(3)], 1).reshape(A.shape)
    d[:, -1] = d[:, 0]
    B = A + d * np.array([0.02, 0.026, 0.02]) * (b / 0.3)
    B[..., 2] = np.clip(B[..., 2], -h / 2, h / 2)
    r = math.radians(cap)
    R = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    P = B @ R.T + np.asarray(c, float)
    u = cumul(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(axis=1))
    v = np.concatenate([np.zeros((len(A), 1)), np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2), axis=1)], 1)
    nappe(P, np.stack([np.repeat(u[:, None], A.shape[1], 1), v - v[:, -1:] / 2], 2), plan_neuf(sorte), sorte,
          P[:, :-1].mean(1), pas, q=A + (10.0 * graine, 0, 0), densite=densite, lisse=True)


# ---------------------------------------------------------------------------
# Peinture.


def ecrire(t, chaine, h, a, z, a0, z0, couleur, ou=1.0, force=0.95, flou=0.02, points=40):
    """Texte de hauteur `h`, lu dans le sens de `a` croissant, à partir de (a0, z0) ; `points` : finesse de son
    masque, dans la hauteur."""
    lire, _ = texte(chaine, h, ppm=max(60, points / h), flou=flou)
    m = lire(a - a0, z - z0) * ou * force
    t.c += (np.asarray(couleur, np.float32) - t.c) * m[:, None].astype(np.float32)


def gris(couleur, graine, force=1.0, grain=0.04):
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        t.eclat(force * (0.06 * bruit(q * 0.6, graine) + grain * bruit(q * 5.0, graine + 1)))
        return t.c
    return f


def coulures(t, a, z, graine, force=1.0, ou=1.0, rouille=1.0):
    """Coulures verticales : sel et suie, puis rouille, plus rare."""
    k = np.clip(bruit(np.stack([a * 2.6, z * 0.16, 0 * a + graine], 1), graine), 0, 1) ** 2
    t.eclat(-0.13 * k * force * ou)
    k = np.clip(bruit(np.stack([a * 3.7, z * 0.21, 0 * a + 7], 1), graine + 3) - 0.7, 0, 1) * 1.6 * force * ou * rouille
    t.c += (ROUILLE.astype(np.float32) - t.c) * np.clip(k, 0, 0.32)[:, None].astype(np.float32)


def vieillir(t, q, graine, force=1.0):
    """Grandes nuances, retouches de peinture, grain."""
    k = (0.045 * bruit(q * 0.09, graine) + 0.03 * bruit(q * np.array((0.4, 0.4, 0.8)), graine + 1)
         + 0.02 * bruit(q * 4.5, graine + 2))
    t.eclat(k * force)


def rouiller(t, k):
    t.c += (ROUILLE.astype(np.float32) - t.c) * np.clip(k, 0, 0.8)[:, None].astype(np.float32)

# Formes et peintures communes aux navires faits par le projet (E-01) : importé par
# pha-mistral.py, eda-r.py, eda-s.py et ctm.py. Ne se lance pas seul.
#
# Repère : mètres, +X avant, +Y gauche (bâbord), +Z haut, origine à la flottaison, au
# milieu de la coque. Construction et sortie : nappes.py.
import math
import numpy as np

from nappes import *

BABORD, TRIBORD = 1, -1

# ---------------------------------------------------------------------------
# Formes simples.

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


def loft(niveaux, sorte, toit=None, dessous=None, pas=(1, 1), densite=1.0, plan=None, reel=False):
    """Volume à pans : `niveaux` = [(z, contour)], contours convexes de mêmes sommets, dans le
    sens direct vu de dessus. Peinture des murs : q = (abscisse sur le pan, z, 1000 × pan +
    longueur du pan). `toit`, `dessous` : sorte de la face du haut, du bas (aucune : ouverte).
    `reel` : abscisse comptée sur le pan de chaque niveau, sans l'étirer à la plus grande longueur."""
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
    nappe(A, U, plan, sorte, A.mean(axis=1), pas, q=np.array(Q), densite=densite)
    for face, i, s in ((toit, -1, 1), (dessous, 0, -1)):
        if face:
            c = C[i]
            t = np.concatenate([c, c[:1]])
            P = np.stack([np.concatenate([np.full((n + 1, 1), x) for x in c.mean(axis=0)], axis=1), t])
            z = np.full(P.shape[:2] + (1,), Z[i])
            nappe(np.concatenate([P, z], axis=2), P, plan + f'-{face}{i}', face, (0, 0, s),
                  (1, 1) if pas[0] else (0, 0), densite=densite)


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


def garde(points, h=1.1, ecart=2.4, r=0.035, ferme=False):
    """Garde-corps le long d'une ligne brisée : montants et trois lisses, de près seulement."""
    P = [np.asarray(p, float) for p in points]
    if ferme:
        P.append(P[0])
    haut = np.array([0, 0, 1.0])
    for a, b in zip(P, P[1:]):
        l = np.linalg.norm(b - a)
        if l < 0.2:
            continue
        for k in (0.36, 0.7, 1.0):
            barre(a + haut * h * k, b + haut * h * k, r * (1.2 if k == 1 else 0.8))
        m = max(1, round(l / ecart))
        for i in range(m + 1):
            p = a + (b - a) * i / m
            barre(p, p + haut * h, r)


def radeau(x, y, z, r=0.36, l=1.4, axe=0):
    d = np.zeros(3); d[axe] = l / 2
    p = np.array([x, y, z], float)
    barre(p - d, p + d, r, 'radeau', 12)


def octogone(x, y, r, rx=None):
    a = np.radians(np.arange(8) * 45 + 22.5)
    return np.stack([x + (rx or r) * np.cos(a), y + r * np.sin(a)], 1)


def dome(x, y, z, r, pied):
    barre((x, y, pied), (x, y, z - r * 0.6), r * 0.42, 'pied', 12, pas=(1, 3))
    boule((x, y, z), r)


def tronc(z0, r0, z1, r1, sorte, **k):
    """Mât à quatre pans : rectangles r0 et r1 (x0, x1, y0, y1)."""
    loft([(z0, rectangle(*r0)), (z1, rectangle(*r1))], sorte, 'gris', **k)


def pavillon(a, b, l=3.0):
    """Pavillon français de longueur `l`, qui flotte vers l'arrière, en haut du mât de `a` à `b`."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u, h = np.linspace(0, 1, 9), np.linspace(0, 1, 3)
    P = np.array([[a + (b - a) * (0.97 - 0.33 * k)
                   + np.array([-3.0 * t, 0.28 * math.sin(t * 7) * t, -0.5 * t * t]) * (l / 3.0) for k in h] for t in u])
    q = np.array([[(t, k, 0) for k in h] for t in u])
    for s in (1, -1):
        nappe(P + (0, 0.01 * s, 0), q[..., :2] * (3, 2), 'pavillon', 'pavillon', (0, s, 0), (0, 0), q=q)

def symetriser(depuis):
    """Double à tribord les nappes ajoutées à bâbord depuis l'indice `depuis` ; même peinture."""
    m = np.array([1.0, -1.0, 1.0])
    for n in NAPPES[depuis:]:
        s = Nappe(n.P * m, n.uv, n.plan, n.sorte, n.sens * m, n.pas, n.q, False, n.piece, n.trous)
        s.interieur = getattr(n, 'interieur', False)
        NAPPES.append(s)


def liston(points, h, ep, sorte='noire', pas=(1, 1)):
    """Défense de section rectangulaire (hauteur `h`, saillie `ep`) le long d'une ligne de la
    coque parcourue de l'arrière à l'avant, à bâbord."""
    P = np.asarray(points, float)
    d = np.gradient(P[:, :2], axis=0)
    n = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    z = np.array([0, 0, h / 2])
    A = np.stack([P - z - n * 0.05, P - z + n * ep, P + z + n * ep, P + z - n * 0.05], 1)
    bouts = [np.repeat(A[k:k + 1].mean(1, keepdims=True), 4, 1) for k in (0, len(A) - 1)]
    A = np.concatenate([bouts[0], A, bouts[1]])
    u = cumul(np.linalg.norm(np.diff(A.mean(1), axis=0), axis=1))
    v = np.array([0, ep, ep + h, 2 * ep + h])
    nappe(A, np.stack(np.meshgrid(u, v, indexing='ij'), 2), plan_neuf('liston'), sorte, np.repeat(A.mean(1), 1, 0), pas,
          densite=0.6)


def rampe(o, e, bords, ep, sorte):
    """Panneau de rampe : charnière en `o`, montant selon `e` (unitaire), `bords` = [(hauteur, y0, y1)].
    Peinture : q = (y, hauteur, 1 à l'avant, -1 à l'arrière)."""
    o, e = np.asarray(o, float), np.asarray(e, float)
    n = np.array([e[2], 0.0, -e[0]]) * ep / 2
    A, Q, U = [], [], []
    w0 = 0.0
    for k in [0] + list(range(len(bords))) + [len(bords) - 1]:
        w, y0, y1 = bords[k]
        bout = len(A) in (0, len(bords) + 1)
        l = y1 - y0
        c = [(y0, 1), (y1, 1), (y1, -1), (y0, -1), (y0, 1)]
        A.append([o + e * w + np.array([0, y if not bout else y, 0]) + n * (0 if bout else s) for y, s in c])
        Q.append([(y, w, s) for y, s in c])
        w0 = w + (ep / 2 if len(A) > len(bords) + 1 else -ep / 2 if bout else 0)
        U.append([(v, w0) for v in (0, l, l + ep, 2 * l + ep, 2 * (l + ep))])
    A = np.array(A)
    nappe(A, U, plan_neuf(sorte), sorte, A[:, :4].mean(1), (1, 1), q=np.array(Q, float))


def bouee(c, axe=1, r=0.36):
    """Bouée couronne, à plat contre une cloison de normale `axe`."""
    a, b = np.linspace(0, 2 * math.pi, 17), np.linspace(0, 2 * math.pi, 7)
    i, j = [k for k in range(3) if k != axe]
    P, m = np.zeros((17, 7, 3)), np.zeros((17, 3))
    for k, x in enumerate(a):
        R = r - 0.07 + 0.07 * np.cos(b)
        P[k, :, i], P[k, :, j], P[k, :, axe] = R * math.cos(x), R * math.sin(x), 0.07 * np.sin(b)
        m[k, i], m[k, j] = (r - 0.07) * math.cos(x), (r - 0.07) * math.sin(x)
    c = np.asarray(c, float)
    uv = np.stack(np.meshgrid(a * r, b * 0.07, indexing='ij'), 2)
    nappe(P + c, uv, 'commun-bouee', 'bouee', m + c, (0, 0), q=np.concatenate([uv / (r, 0.07), P[..., :1]], 2))


def bittes(x, y, z, ecart=0.34, r=0.085, h=0.36):
    """Paire de bittes d'amarrage, dans l'axe du navire."""
    for s in (-1, 1):
        barre((x + s * ecart / 2, y, z), (x + s * ecart / 2, y, z + h), r, 'noire', 12)
        barre((x + s * ecart / 2, y, z + h), (x + s * ecart / 2, y, z + h + 0.05), r * 1.3, 'noire', 12)


def mitrailleuse(p, cap, site=6.0, h=1.05):
    """Mitrailleuse de 12,7 mm sur affût, tournée vers `cap` (degrés, 0 : avant, 90 : bâbord)."""
    p = np.asarray(p, float)
    a, s = math.radians(cap), math.radians(site)
    d = np.array([math.cos(a) * math.cos(s), math.sin(a) * math.cos(s), math.sin(s)])
    g = np.array([-math.sin(a), math.cos(a), 0.0])
    haut = p + (0, 0, h)
    barre(p, haut, 0.055, 'noire', 8)
    barre(p, p + (0, 0, 0.05), 0.2, 'noire', 12)
    barre(haut - d * 0.35, haut + d * 0.32, 0.075, 'noire', 4)      # boîte de culasse
    barre(haut + d * 0.3, haut + d * 0.62, 0.04, 'noire', 8)        # manchon
    barre(haut + d * 0.6, haut + d * 1.3, 0.022, 'noire', 6)
    for k in (-1, 1):
        barre(haut - d * 0.32 + g * 0.06 * k, haut - d * 0.48 + g * 0.09 * k, 0.018, 'noire', 4)
    b = haut + g * 0.22 - (0, 0, 0.06)                              # caisse à munitions
    barre(b - d * 0.17, b + d * 0.17, 0.12, 'kaki', 4)


# ---------------------------------------------------------------------------
# Peinture.

GRIS = np.array((147, 155, 160)) / 255
CLAIR = np.array((178, 184, 187)) / 255
CARENE = np.array((112, 48, 40)) / 255
SOL = np.array((92, 91, 92)) / 255
SOMBRE = np.array((30, 33, 37)) / 255
ROUILLE = np.array((128, 84, 56)) / 255
BLANC = np.array((214, 215, 211)) / 255
VERT_MER = np.array((92, 100, 92)) / 255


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


def ouverture(t, d, sorte, a, z, force=1.0):
    """Peint une ouverture dont `d` est la distance signée."""
    if sorte == 'trou':
        t.trait(d - 0.12, CLAIR, l=0.09, force=0.55 * force)
        t.pose(d, SOMBRE * 0.8)
        t.pose(d + 0.3, SOMBRE * 0.5, 0.7)
    elif sorte == 'vitre':
        t.pose(d - 0.07, GRIS * 0.62)
        t.pose(d, VITRE)
        t.trait(d - 0.04, NOIR, l=0.02, force=0.7)
        reflet = np.clip(0.5 - (d + 0.03) / t.flou, 0, 1) * (0.16 + 0.12 * np.sin(a * 2.1 + z * 3.3))
        t.c += (np.array((132, 152, 166), np.float32) / 255 - t.c) * reflet[:, None].astype(np.float32)
    elif sorte == 'porte':
        t.pose(d, GRIS * 0.86, 0.75)
        t.trait(d, JOINT * 0.8, l=0.05, force=0.8)
    elif sorte == 'grille':
        t.pose(d - 0.1, GRIS * 0.8)
        lames = np.maximum(d, 0.11 - np.abs((a / 3.0) % 1 - 0.5) * 3.0)
        t.pose(np.where(np.sin(z * 2 * math.pi / 0.42) > -0.3, lames, 9.0), np.array((74, 66, 58)) / 255)


def ecrire(t, chaine, h, a, z, a0, z0, couleur, ou=1.0, force=0.95, flou=0.02):
    """Texte de hauteur `h`, lu dans le sens de `a` croissant, à partir de (a0, z0)."""
    lire, _ = texte(chaine, h, ppm=max(60, 40 / h), flou=flou)
    m = lire(a - a0, z - z0) * ou * force
    t.c += (np.asarray(couleur, np.float32) - t.c) * m[:, None].astype(np.float32)


def murs(graine, details=(), base=GRIS, portes=(), vitres=(), force=1.0, toles_=2.6, decor=None,
         rouille=1.0):
    """Murs d'un `loft`. `details` : (sorte, pan, début, fin, bas, haut), en mètres sur le pan ;
    `vitres` : (pans, bas, haut, largeur d'une vitre) ; `decor` (toile, a, z, pan) : peint avant eux ;
    `rouille` : force des coulures de rouille."""
    def f(q, flou):
        a, z, k = q.T
        pan, l = np.floor(k / 1000), k % 1000
        t = Toile(len(q), base, flou)
        p = np.stack([a + pan * 31.7, z, pan * 5.3], 1)
        i, j = np.floor(a / 4.8), np.floor(z / toles_)
        h = np.sin(i * 127.1 + j * 311.7 + pan * 74.7 + graine) * 43758.5453
        t.eclat((h - np.floor(h) - 0.5) * 0.05)
        t.trait((z / toles_ - np.round(z / toles_)) * toles_, l=0.015, force=0.3)
        t.trait((a / 4.8 - np.round(a / 4.8)) * 4.8, l=0.015, force=0.22)
        vieillir(t, p, graine, force)
        coulures(t, p[:, 0], z, graine + 5, 0.8 * force, rouille=rouille)
        if decor:
            decor(t, a, z, pan)
        for n in portes:
            for b, c in n[1]:           # porte étanche : cadre, poignée
                d = np.where(pan == n[0], boite(a, z, b, b + 0.85, c + 0.2, c + 2.05, 0.18), 9.0)
                t.pose(d, GRIS * 0.72, 0.85)
                t.trait(d, JOINT * 0.7, l=0.045, force=0.9)
        for s, n, b, c, d, e in details:
            ouverture(t, np.where(pan == n, boite(a, z, b, c, d, e, 0.2 if s == 'trou' else 0.08), 9.0), s, a, z)
        for ns, b, c, larg in vitres:
            ici = np.isin(pan, ns)
            n = np.maximum(np.round((l - 0.3) / larg), 1)
            pas = (l - 0.3) / n
            u = np.clip((a - 0.15), 0, None) % pas
            dans = (a > 0.15) & (a < l - 0.15)
            d = np.where(ici & dans, boite(u, z, 0.09 + 0 * u, pas - 0.09, b, c, 0.1), 9.0)
            t.pose(np.where(ici, np.maximum(b - 0.16 - z, z - c - 0.16), 9.0), GRIS * 0.8)
            t.pose(d, VITRE)
            ciel = np.clip((z - b) / (c - b), 0, 1)
            m = np.clip(0.5 - (d + 0.05) / flou, 0, 1) * (0.1 + 0.3 * ciel ** 2)
            t.c += (np.array((132, 152, 166), np.float32) / 255 - t.c) * m[:, None].astype(np.float32)
        return t.c
    return f


def gris(couleur, graine, force=1.0, grain=0.04):
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        t.eclat(force * (0.06 * bruit(q * 0.6, graine) + grain * bruit(q * 5.0, graine + 1)))
        return t.c
    return f


def peindre_pavillon(q, flou):
    u, _, _ = q.T
    t = Toile(len(q), BLEU_FR, flou / 3)
    t.pose(1 / 3 - u, BLANC_FR)
    t.pose(2 / 3 - u, ROUGE_FR)
    t.eclat(0.07 * np.sin(u * 14))
    return t.c


def peindre_bouee(q, flou):
    a, b, _ = q.T
    t = Toile(len(q), np.array((206, 78, 30)) / 255, flou)
    t.pose(np.abs((a / (math.pi / 2) - 0.5) % 1 - 0.5) * 0.55 - 0.07, BLANC)
    t.eclat(0.05 * np.sin(b))
    return t.c


# Petites pièces communes : mêmes noms de sorte dans tous les navires.
def pieces_communes(graine):
    return {
        'gris': gris(GRIS, graine), 'clair': gris(CLAIR, graine + 2), 'noir': gris(NOIR, graine + 4),
        'barre': gris(CLAIR * 0.98, graine + 6), 'noire': gris(NOIR * 1.1, graine + 8),
        'pied': gris(GRIS * 0.95, graine + 10),
        'dome': gris(np.array((206, 210, 210)) / 255, graine + 12), 'radeau': gris(BLANC, graine + 14),
        'incendie': gris(np.array((172, 40, 34)) / 255, graine + 16, 2.0),
        'kaki': gris(np.array((78, 82, 56)) / 255, graine + 18, 2.0),
        'bouee': peindre_bouee, 'pavillon': peindre_pavillon,
    }

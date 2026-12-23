# Coques et superstructures des navires décrits par leurs lignes d'eau (E-01) : importé par fremm.py, patrouilleur.py,
# vedettes.py et cargos.py. Ne se lance pas seul.
#
# Repère de navires.py : mètres, +X avant, +Y gauche (bâbord), +Z haut, origine à la flottaison, au milieu de la
# coque. Peinture des flancs : sortes « babord » et « tribord », q = position.
import math
import numpy as np

from navires import *


def lire(table, x):
    """Valeur en `x` d'une table [(x, valeur)…], ou constante."""
    if np.isscalar(table):
        return np.full(np.shape(x), float(table))
    return pchip(*[list(v) for v in zip(*table)], np.clip(x, table[0][0], table[-1][0]))


class Coque:
    """Coque lue sur ses lignes, du livet à la quille : `lignes` = [(demi-largeur, hauteur)], tables en x ;
    `etrave`, `arriere` = [(z, x)] ; `entre` = [(n, creux)] : lignes ajoutées après chacune, et creux de la section à
    l'avant (1 : plate) ; `X` : abscisses des couples, prises au livet."""

    def __init__(self, etrave, arriere, lignes, X, entre=()):
        u = (np.asarray(X, float) - X[0]) / (X[-1] - X[0])
        colonnes = []

        def poser(z, y=None, haut=None):
            a, b = float(lire(arriere, z[0])), float(lire(etrave, z[-1]))
            colonnes.append(np.stack([a + u * (b - a), y, z], 1))

        def donnee(y, z):
            a, b = X[0], X[-1]
            for _ in range(12):
                a, b = float(lire(arriere, lire(z, a))), float(lire(etrave, lire(z, b)))
            x = a + u * (b - a)
            return lire(y, x), lire(z, x)
        lues = [donnee(*l) for l in lignes]
        self.rang = []                  # colonne de chaque ligne donnée
        for k, (y, z) in enumerate(lues):
            self.rang.append(len(colonnes))
            poser(z, y)
            n, creux = entre[k] if k < len(entre) else (0, 1)
            for i in range(1, n + 1):
                w = i / (n + 1)
                e = 1 + (creux - 1) * np.clip((u - 0.45) / 0.45, 0, 1)
                yb, zb = lues[k + 1]
                poser(z + (zb - z) * w, yb + (y - yb) * (1 - w) ** e)
        self.P = np.stack(colonnes, 1)
        self.u = u

    def livet(self, x, k=0):
        """(demi-largeur, hauteur) de la ligne donnée `k` en x."""
        l = self.P[:, self.rang[k]]
        return np.interp(x, l[:, 0], l[:, 1]), np.interp(x, l[:, 0], l[:, 2])

    def demi(self, x, z):
        """Demi-largeur de la coque en (x, z)."""
        c = [(np.interp(x, l[:, 0], l[:, 2]), np.interp(x, l[:, 0], l[:, 1], right=0)) for l in self.P.transpose(1, 0, 2)]
        return float(np.interp(z, *zip(*sorted(c))))

    def flancs(self, bandes, pas=(2, 2), **k):
        """Flancs, en bandes de lignes données (a, b), jusqu'à la flottaison."""
        for i, (a, b) in enumerate(bandes):
            P = self.P[:, self.rang[a]:self.rang[b] + 1]
            c = np.stack([P[:, 0, 0] - 14 * np.clip((self.u - 0.6) / 0.4, 0, 1), 0 * self.u, P[:, 0, 2] + 0.3], 1)
            flanquer(P, f'bande{i}', c, pas, **k)

    def carene(self, a, densite=0.2, pas=(2, 1)):
        """Sous la ligne donnée `a` : carène et fond, peints grossièrement."""
        P = self.P[:, self.rang[a]:]
        v = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1)
        c = np.stack([P[:, 0, 0] - 8 * np.clip((self.u - 0.6) / 0.4, 0, 1), 0 * self.u, P[:, 0, 2]], 1)
        nappe(P, np.stack([P[..., 0], v], 2), 'carene', 'carene', c, pas, miroir=True, densite=densite)
        f = P[:, -1]
        nappe(np.stack([f * (1, -1, 1), f], 1), np.stack([f[:, :2] * (1, -1), f[:, :2]], 1), 'fond', 'carene',
              (0, 0, -1), (pas[0], 1), densite=densite / 2)

    def tableau(self, a=0, b=None, sorte='tableau', **k):
        """Tableau arrière, de la ligne donnée `a` à la ligne `b`."""
        P = self.P[0, self.rang[a]:(self.rang[b] if b is not None else self.P.shape[1] - 1) + 1]
        nappe(np.stack([P * (1, -1, 1), P], 1), np.stack([P[:, 1:] * (-1, 1), P[:, 1:]], 1), 'tableau', sorte,
              (-1, 0, 0), (2, 1), **k)

    def pont(self, x0, x1, sorte, dz=0.0, retrait=0.0, ligne=0, plat=None, **k):
        """Pont entre les livets, de x0 à x1, `dz` au-dessous et `retrait` en dedans ; `plat` : sa hauteur, constante."""
        l = self.P[:, self.rang[ligne]]
        X = np.array([x0, *[x for x in l[:, 0] if x0 + 0.05 < x < x1 - 0.05], x1])
        y, z = self.livet(X, ligne)
        if dz or plat is not None:
            z = z - dz if plat is None else 0 * z + plat
            y = np.array([self.demi(a, b) for a, b in zip(X, z)])
        y = np.maximum(y - retrait, 0.01)
        P = np.stack([np.stack([X, s * y, z], 1) for s in (-1, 1)], 1)
        k.setdefault('densite', 0.75)
        nappe(P, P[..., :2], plan_neuf(sorte), sorte, (0, 0, 1), k.pop('pas', (2, 1)), **k)

    def pavois(self, x0, x1, h, ep=0.12, interieur='pavois', ligne=0, pas=(2, 1)):
        """Face intérieure et dessus d'un pavois dont la face extérieure est le flanc, haut de `h`."""
        l = self.P[:, self.rang[ligne]]
        X = np.array([x0, *[x for x in l[:, 0] if x0 + 0.05 < x < x1 - 0.05], x1])
        y, z = self.livet(X, ligne)
        yi = np.maximum(y - ep, 0.004)
        yb = np.maximum([self.demi(a, b) - ep for a, b in zip(X, z - h)], 0.004)
        P = np.stack([np.stack([X, y, z], 1), np.stack([X, yi, z], 1), np.stack([X, yb, z - h], 1)], 1)
        u = cumul(np.hypot(np.diff(X), np.diff(y)))
        c = np.stack([X - 0.5 * np.sign(X), y + 3.0, z - 2.0], 1)
        nappe(P, [[(a, b) for b in (0, ep, ep + h)] for a in u], plan_neuf('pavois'), interieur, c, pas, miroir=True,
              densite=0.6)


def flanquer(P, plan, centre, pas=(1, 1), trous=None, **k):
    """Paroi bâbord et sa symétrique, chacune avec sa peinture : grille (n, m, 3), lignes en x croissant ;
    `trous` : mailles absentes de près, par côté (bâbord, tribord)."""
    P = np.asarray(P, float)
    centre = np.asarray(centre, float)
    u = np.repeat(cumul(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))[:, None], P.shape[1], 1)
    v = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1)
    for c, nom in ((1, 'babord'), (-1, 'tribord')):
        nappe(P * (1, c, 1), np.stack([u, v], 2), f'{nom}-{plan}', nom, centre * (1, c, 1), pas,
              trous=None if trous is None else trous[0 if c > 0 else 1], **k)


def niche(cote, x0, x1, z0, z1, ye, yi, fond='cloison', sol='plancher'):
    """Baie ouverte dans un flanc, de la paroi (`ye`, demi-largeur en x0 et x1) au fond (`yi`)."""
    a, b, k = cote * ye[0], cote * ye[1], dict(pas=(0, 0), densite=0.8)
    f = cote * yi
    quad((x0, f, z0), (x1, f, z0), (x1, f, z1), (x0, f, z1), (0, cote, 0), fond, **k)
    quad((x0, f, z0), (x1, f, z0), (x1, b, z0), (x0, a, z0), (0, 0, 1), sol, **k)
    quad((x0, f, z1), (x1, f, z1), (x1, b, z1), (x0, a, z1), (0, 0, -1), fond, **k)
    quad((x0, f, z0), (x0, a, z0), (x0, a, z1), (x0, f, z1), (1, 0, 0), fond, **k)
    quad((x1, f, z0), (x1, b, z0), (x1, b, z1), (x1, f, z1), (-1, 0, 0), fond, **k)


def muraille_percee(crete, X, bord, rangs, baies=(), pas=(1, 4), centre=6.0, elance=None):
    """Muraille au-dessus de la ligne `rangs[0]`, jusqu'à `crete` = [(x, hauteur)], redans compris : `bord(x, z)` est
    sa demi-largeur, `X` ses couples, `rangs` ses lignes. `baies` = [(x0, x1, z0, z1, demi-largeur du fond, bords)],
    aux hauteurs des lignes : ouvertures et leur niche. `elance(x, z)` : avance des points, pour
    une étrave en pente (les abscisses données sont celles de la première ligne)."""
    xs = sorted({x for x, _ in crete} | {float(x) for x in X if min(abs(x - c) for c, _ in crete) > .03}
                | {x for b in baies for x in b[:2]})
    h = np.interp(xs, *zip(*crete))
    P = np.array([[(x + (float(elance(x, z)) if elance else 0), max(float(bord(x, z)), .01), z) for z in [min(r, k) for r in rangs] + [k]]
                  for x, k in zip(xs, h)])
    zs = [*rangs, 99.0]
    T = [[[any(b[0] < (x0 + x1) / 2 < b[1] and b[2] < (u + v) / 2 < b[3] and c in b[5] for b in baies)
           for u, v in zip(zs, zs[1:])] for x0, x1 in zip(xs, xs[1:])] for c in (1, -1)]
    k = np.clip((P[:, 0, 0] - .5 * xs[-1]) / (.5 * xs[-1]), 0, 1)
    flanquer(P, 'haut', np.stack([P[:, 0, 0] - 12 * k, 0 * k, 0 * k + centre], 1), pas, trous=T)
    for x0, x1, z0, z1, yi, cotes in baies:
        for c in cotes:
            niche(c, x0, x1, z0, z1, [float(bord(x, (z0 + z1) / 2)) - .02 for x in (x0, x1)], yi)


def pont_entre(x0, x1, z, sorte, bord, retrait=.05, elance=None, maille=5.0, **k):
    """Pont entre les murailles de `muraille_percee`, à la hauteur `z`, constante ou fonction de x."""
    Xs = np.array([x0, *np.linspace(x0, x1, max(2, round((x1 - x0) / maille)))[1:-1], x1])
    h = z if callable(z) else (lambda x: z)
    P = np.array([[(x + (float(elance(x, h(x))) if elance else 0), s * max(float(bord(x, h(x))) - retrait, .01), float(h(x))) for s in (-1, 1)] for x in Xs])
    nappe(P, P[..., :2], plan_neuf(sorte), sorte, (0, 0, 1), k.pop('pas', (2, 1)), **k)


def treillis(etages, r=0.08, sorte='mature', croix=True):
    """Mât en treillis : `etages` = [(z, x0, x1, demi-largeur)] ; montants, ceintures et croix."""
    C = [[(x0, -y, z), (x1, -y, z), (x1, y, z), (x0, y, z)] for z, x0, x1, y in etages]
    for i, c in enumerate(C):
        for k in range(4):
            if i:
                barre(c[k], c[(k + 1) % 4], r * 0.8, sorte, 5, pas=(1, 2))
            if i + 1 < len(C):
                h, s = C[i + 1], (k + 1) % 4
                barre(c[k], h[k], r, sorte, 6, pas=(1, 3))
                if croix:
                    barre(c[k], h[s], r * 0.6, sorte, 4, pas=(1, 2)); barre(c[s], h[k], r * 0.6, sorte, 4)


def volume(niveaux, sorte, toit=None, dessous=None, pas=(1, 1), densite=1.0, plan=None):
    """`loft` dont les contours sont des points (x, y, z) quelconques : arêtes en pente, faîtes inclinés."""
    plan = plan or plan_neuf(sorte)
    C = [np.asarray(c, float) for c in niveaux]
    n = len(C[0])
    suivant = [np.roll(c, -1, axis=0) for c in C]
    L = np.array([np.linalg.norm(s - c, axis=1) for c, s in zip(C, suivant)]).max(axis=0)
    v = cumul([np.linalg.norm(b - a, axis=1).max() for a, b in zip(C, C[1:])])
    depart = cumul(L)
    A, Q, U = [], [], []
    for i, (c, s) in enumerate(zip(C, suivant)):
        A.append([p for k in range(n) for p in (c[k], s[k])])
        Q.append([(t * L[k], p[2], 1000 * k + L[k]) for k in range(n) for t, p in ((0, c[k]), (1, s[k]))])
        U.append([(depart[k] + t * L[k], v[i]) for k in range(n) for t in (0, 1)])
    A = np.array(A)
    nappe(A, U, plan, sorte, A.mean(axis=1), pas, q=np.array(Q), densite=densite)
    for face, c, s in ((toit, C[-1], 1), (dessous, C[0], -1)):
        if face:
            t = np.concatenate([c, c[:1]])
            P = np.stack([np.repeat(c.mean(axis=0)[None], n + 1, 0), t])
            nappe(P, P[..., :2] - t[:, :2].min(axis=0), f'{plan}-{face}{s}', face, (0, 0, s), pas, densite=densite)


def contour(x0, x1, y, z=None):
    """Rectangle symétrique de demi-largeur `y` ; `z` : (arrière, avant), pour `volume`."""
    if z is None:
        return rectangle(x0, x1, -y, y)
    a, b = (z, z) if np.isscalar(z) else z
    return [(x0, -y, a), (x1, -y, b), (x1, y, b), (x0, y, a)]


def contour_en(x0, x1, ya, yb, z):
    """Rectangle entre deux y donnés dans un ordre quelconque, à la hauteur `z`, pour `volume`."""
    y0, y1 = sorted((ya, yb))
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def fenetres(pans, a0, a1, n, z0, larg=0.8, haut=0.9, sorte='vitre'):
    """Rangée d'ouvertures, pour `murs`."""
    return [(sorte, p, a, a + larg, z0, z0 + haut) for p in pans for a in np.linspace(a0, a1, n)]


def fouet(x, y, z, h, penche=0.0, r=0.05):
    """Antenne fouet, penchée vers l'arrière de `penche` à son sommet."""
    barre((x, y, z), (x, y, z + 0.5), r * 2.4, 'noire', 6)
    barre((x, y, z + 0.4), (x - penche, y, z + h), r, 'mature', 4, r2=r * 0.35)


def vergue(x, y, z, l, r=0.09, pointes=0.0, sorte='mature'):
    """Vergue horizontale en travers, avec des bouts verticaux."""
    barre((x, y - l, z), (x, y + l, z), r, sorte, 4, pas=(1, 2))
    for s in (-1, 1):
        if pointes:
            barre((x, y + s * l, z - pointes * 0.45), (x, y + s * l, z + pointes * 0.55), r * 0.6, sorte)


def anneaux(x, y, Z, r, h, sorte='mature', n=12):
    """Anneaux d'antennes empilés sur un mât."""
    for z in Z:
        barre((x, y, z - h / 2), (x, y, z + h / 2), r, sorte, n, pas=(1, 3))
        for a in np.arange(n // 2) * 4 * math.pi / n:
            d = np.array([math.cos(a), math.sin(a), 0])
            barre(np.array([x, y, z]) + d * r * 0.9, np.array([x, y, z]) + d * r * 1.35, h * 0.32, sorte, 4)


def radar(x, y, z, l, cap=0.0, pied=0.6):
    """Radar de navigation : poutre tournante de longueur `l` sur son boîtier."""
    barre((x, y, z), (x, y, z + pied), 0.16, 'clair', 10)
    bloc(x - 0.28, x + 0.28, y - 0.2, y + 0.2, z + pied, z + pied + 0.32, 'clair', pas=(0, 0), densite=0.6)
    a = math.radians(cap)
    d = np.array([-math.sin(a), math.cos(a), 0]) * l / 2
    c = np.array([x, y, z + pied + 0.45])
    barre(c - d, c + d, 0.13, 'clair', 4)


def filets(points, h=1.3, ouvert=0.35, larg=1.5):
    """Filets de sécurité relevés autour d'une plateforme : panneaux inclinés vers l'extérieur (à gauche du
    parcours). Peinture : q = (abscisse, hauteur relative, 0)."""
    P = [np.asarray(p, float) for p in points]
    for a, b in zip(P, P[1:]):
        l = np.linalg.norm(b - a)
        m = max(1, round(l / larg))
        d = (b - a) / m
        n = np.array([-d[1], d[0], 0]) / np.linalg.norm(d[:2])
        o = np.array([0, 0, h]) + n * ouvert
        for s in (1, -1):
            A = [[a + n * 0.01 * s, a + o + n * 0.01 * s], [b + n * 0.01 * s, b + o + n * 0.01 * s]]
            nappe(A, [[(0, 0), (0, h)], [(l, 0), (l, h)]], 'filets-%d' % round(l * 10), 'filet', n * s, (1, 1),
                  q=np.array([[(0, 0, 0), (0, 1, 0)], [(m, 0, 0), (m, 1, 0)]], float), densite=0.7)
        for i in range(m + 1):
            barre(a + d * i, a + d * i + o, 0.035)


def semi_rigide(x, y, z, l=6.5, b=2.4, moteur=False, boudin='boudin'):
    """Embarcation semi-rigide sur son berceau, l'étrave vers l'avant."""
    k, e = l / 2, b / 2
    A = [anneau(0, y, w, w, z + zb, z + zh, 2.4, 10) for w, zb, zh in
         ((0, .75, .75), (e * .45, .4, 1.0), (e * .8, .12, 1.0), (e * .86, 0, .9), (e * .86, 0, .85), (0, .3, .5))]
    for a, t in zip(A, (.97, .8, .4, -.2, -.93, -.94)):
        a[:, 0] = x + t * k
    peau(A, 'fond-embarcation-%d' % round(l * 10), 'coque-embarcation', (2, 2))
    t = [(-1.0, 1), (-.3, 1), (.35, .97), (.7, .72), (.9, .36), (.98, 0)]
    L = [(x + u * k, y + w * (e - .24), z + .95 + max(0, u) * .22) for u, w in t]
    tuyau(L + [(a, 2 * y - b_, c) for a, b_, c in L[-2::-1]], .24, boudin, 8, (2, 2))
    bloc(x - k * .3, x + k * .02, y - .34, y + .34, z + .85, z + 1.75, 'noir', pas=(0, 0), densite=0.5)
    barre((x - k * .85, y - .6, z + .9), (x - k * .85, y - .6, z + 2.1), .04)
    barre((x - k * .85, y + .6, z + .9), (x - k * .85, y + .6, z + 2.1), .04)
    barre((x - k * .85, y - .6, z + 2.1), (x - k * .85, y + .6, z + 2.1), .05)
    if moteur:
        bloc(x - k * 1.08, x - k * .93, y - .25, y + .25, z + .8, z + 1.65, 'noir', pas=(0, 0), densite=0.5)


def tourelle_76(x, z):
    """Tourelle furtive de 76 mm, canon vers l'avant, sur le pont `z`."""
    barre((x, 0, z), (x, 0, z + .4), 1.55, 'gris', 20, pas=(1, 4))
    volume([[(x - 1.75, -1.25, z + .4), (x + 1.5, -1.25, z + .4), (x + 2.1, -.7, z + .4), (x + 2.1, .7, z + .4),
             (x + 1.5, 1.25, z + .4), (x - 1.75, 1.25, z + .4)],
            [(x - 1.4, -.95, z + 2.3), (x + .3, -.95, z + 2.3), (x + .55, -.6, z + 2.3), (x + .55, .6, z + 2.3),
             (x + .3, .95, z + 2.3), (x - 1.4, .95, z + 2.3)]], 'tourelle', 'clair')
    d = np.array([math.cos(.1), 0, math.sin(.1)])
    p = np.array([x + .95, 0, z + 1.45])
    bloc(x + .9, x + 1.75, -.26, .26, z + .9, z + 1.95, 'noir', pas=(0, 0), densite=0.6)
    barre(p, p + d * 1.7, .17, 'noire', 12, pas=(1, 3))
    barre(p + d * 1.6, p + d * 5.0, .1, 'noire', 12, pas=(1, 3), r2=.075)
    barre(p + d * 4.75, p + d * 5.05, .12, 'noire', 12)


def antinavires(x0, s, z):
    """Quatre conteneurs de missiles antinavires en travers, bouches vers le bord `s`, sur le pont `z`."""
    for i in range(2):
        for j in range(2):
            a = np.array([x0 + .95 * i, -2.3 * s, z + .65 + .85 * j])
            poutre(a, a + np.array([0, 5.6 * s, 1.55]), .78, .74, 'tubes', densite=0.8)
    for y in (-1.2, 1.4):
        bloc(x0 - .5, x0 + 1.45, y - .12, y + .12, z, z + 1.0 + .28 * (y * s + 2.3), 'gris', pas=(0, 0),
             densite=0.5)


def echouer(gite, assiette, z):
    """Couche le navire construit : gîte à tribord et assiette (l'étrave haute) en degrés, puis relevé de `z` ; le sol est à 0."""
    a, b = math.radians(gite), math.radians(assiette)
    R = (np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])
         @ np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]))
    for n in NAPPES:
        n.P = n.P @ R + (0, 0, z)
        n.sens = n.sens @ R + (0, 0, z) if n.sens.ndim > 1 else n.sens @ R


# ---------------------------------------------------------------------------
# Peinture.

NOIR_MER = np.array((36, 38, 41)) / 255


def inscrire(t, cote, chaine, h, x, z, xc, bas, couleur, **k):
    """Inscription d'un flanc, centrée en `xc`, lisible de l'extérieur."""
    _, larg = texte(chaine, h, ppm=max(60, 40 / h), flou=0.02)
    ecrire(t, chaine, h, x if cote < 0 else -x, z, (xc if cote < 0 else -xc) - larg / 2, bas, couleur, **k)


def vitres(t, a, z, a0, a1, z0, z1, n, jour=0.3, cadre=GRIS * 0.72, ou=None):
    """`n` vitres séparées de a0 à a1, écartées de `jour`, cadre et reflet du ciel propres à chacune."""
    e = (a1 - a0) / n
    i = np.clip(np.floor((a - a0) / e), 0, n - 1)
    d = boite(a - a0 - i * e, z, jour / 2, e - jour / 2, z0, z1, 0.08)
    if ou is not None:
        d = np.where(ou, d, 9.0)
    t.pose(d - 0.07, cadre)
    t.pose(d, VITRE)
    h = np.sin(i * 91.7 + a0 * 13.1) * 43758.5453
    k = np.clip(0.5 - (d + 0.03) / t.flou, 0, 1) * (0.1 + 0.16 * (h - np.floor(h))
                                                     + 0.26 * np.clip((z - z0) / (z1 - z0), 0, 1) ** 2)
    t.c += (np.array((128, 158, 170), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)


def peindre_flanc(cote, graine, base, decor=None, haut=2.7, long=7.4, noir=0.7, rouge=0.0, carene=CARENE, rouille=1.0,
                  force=1.0):
    """Flanc peint : tôles soudées, coulures, puis `decor` (toile, x, y, z, côté), bande de flottaison jusqu'à
    `noir`, carène au-dessous de `rouge`."""
    g = graine + (0 if cote > 0 else 31)

    def f(q, flou):
        x, y, z = q.T
        t = Toile(len(q), base, flou)
        toles_soudees(t, x, z, g, haut, long)
        vieillir(t, q, g, force)
        coulures(t, x, z, g + 11, 0.6 * force, rouille=rouille)
        if decor:
            decor(t, x, y, z, cote)
        k = np.clip((noir + 1.3 - z) / 1.3 + 0.25 * bruit(np.stack([x * 0.5, 0 * x, 0 * x], 1), 23), 0, 1)
        t.c += (VERT_MER.astype(np.float32) * 0.75 - t.c) * (0.32 * k)[:, None].astype(np.float32)
        t.pose(z - noir, NOIR_MER)
        t.pose(z - rouge, carene)
        return t.c
    return f


def inscrire_droit(t, chaine, h, a, z, bas, couleur):
    """Inscription centrée sur a = 0."""
    _, larg = texte(chaine, h, ppm=max(60, 40 / h), flou=.02)
    ecrire(t, chaine, h, a, z, -larg / 2, bas, couleur)


def antiderapant(q, flou, graine, teinte=SOL):
    """Toile d'un pont antidérapant, usé par endroits."""
    x, y, _ = q.T
    t = Toile(len(q), teinte, flou)
    n = bruit(q * .07, graine) + .5 * bruit(q * .2, graine + 1)
    t.c += (np.array((116, 114, 110), np.float32) / 255 - t.c) * np.clip(n * .6 + .15, 0, .6)[:, None].astype(np.float32)
    t.trait((x / 6.0 - np.round(x / 6.0)) * 6.0, l=.02, force=.22, couleur=NOIR)
    t.trait((y / 2.5 - np.round(y / 2.5)) * 2.5, l=.02, force=.18, couleur=NOIR)
    t.eclat(.05 * bruit(q * .7, graine + 2) + .05 * bruit(q * 6.0, graine + 3))
    return t


def peindre_dessous(couleur, graine):
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        t.eclat(0.12 * bruit(q * 0.5, graine) + 0.08 * bruit(q * 2.0, graine + 1))
        return t.c
    return f


def peindre_filets(q, flou):
    x, d, _ = q.T
    t = Toile(len(q), np.array((86, 92, 95)) / 255, flou)
    m = np.minimum(np.abs((x * 5) % 1 - 0.5) * 0.3, np.abs((d * 4) % 1 - 0.5) * 0.32)
    t.pose(m - 0.045, np.array((52, 56, 58)) / 255, 0.7)
    t.pose(np.minimum(np.abs((x + 0.5) % 1 - 0.5) * 1.5, np.minimum(d, 1 - d) * 1.3) - 0.06, CLAIR * 0.95)
    return t.c


def peintres_de_bord(graine, carene=CARENE):
    """Sortes communes aux navires de ce module."""
    return {
        **pieces_communes(graine), 'carene': peindre_dessous(carene, graine + 21), 'filet': peindre_filets,
        'mature': gris(GRIS * 1.02, graine + 23), 'toit': peindre_toit_gris, 'plancher': gris(SOL * 1.08, graine + 25),
        'sombre': gris(SOMBRE * 1.2, graine + 27, 1.5), 'pavois': gris(GRIS * 0.96, graine + 29, 1.4),
        'coffre': gris(GRIS * 0.86, graine + 31, 1.5), 'boudin': gris(np.array((70, 73, 76)) / 255, graine + 33, 1.6),
        'coque-embarcation': gris(np.array((120, 126, 130)) / 255, graine + 35, 1.6),
        'blanc': gris(BLANC, graine + 37),
    }


def peindre_toit_gris(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), np.array((116, 122, 126)) / 255, flou)
    t.eclat(0.08 * bruit(q * 0.35, 521) + 0.05 * bruit(q * 5.0, 522))
    t.trait((x / 3.0 - np.round(x / 3.0)) * 3.0, l=0.02, force=0.3)
    t.trait((y / 2.6 - np.round(y / 2.6)) * 2.6, l=0.02, force=0.2)
    return t.c


def naufrage(peintres, graine, rouille=1.0):
    """Peintures d'une épave : couleurs passées, voile vert, vase, rouille en plaques."""
    def passer(peintre, g):
        def f(q, flou):
            t = Toile(len(q), NOIR, flou)
            c = np.asarray(peintre(q, flou), np.float32)
            m = c.mean(1, keepdims=True)
            t.c = (m + (c - m) * .62) * .84 + .035
            n = bruit(q * 1.1, g) + .5 * bruit(q * 4.0, g + 1)
            t.c += (np.array((84, 92, 66), np.float32) / 255 - t.c) * np.clip(bruit(q * .6, g + 2) * .7 + .08, 0, .5)[:, None].astype(np.float32)
            t.c += (np.array((104, 94, 78), np.float32) / 255 - t.c) * (np.clip(bruit(q * 2.3, g + 1) * .8 + .05, 0, .6) * (1 - .7 * min(rouille, 1)))[:, None].astype(np.float32)
            rouiller(t, np.clip(n * .9 + .08, 0, .85) * rouille)
            return t.c
        return f
    return {k: passer(p, graine + 3 * i) for i, (k, p) in enumerate(peintres.items())}

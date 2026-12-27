# Outils des monuments bâtis (B-02, E-01) : murs percés de baies peintes, toits, tours, contreforts. Importé par abbaye.py et
# chambord.py. Ne se lance pas seul.
#
# Repère : mètres, +Z haut. Un mur est un pan déplié à plat : q = (abscisse, altitude, longueur du pan). Ses baies viennent de
# sa sorte : une liste d'étages (voir `peindre_mur`), réparties en nombre entier sur sa longueur.
from formes import *

VERRE = np.array((30, 36, 44)) / 255
ARDOISE = np.array((72, 78, 88)) / 255
PIECE = [0]                     # pièce des nappes à venir (voir `monuments.py`)


def dans(piece):
    """Les nappes qui suivent sont de cette pièce."""
    PIECE[0] = piece


def repere(x0, y0, angle, autre=None):
    """Du repère local d'origine (x0, y0), tourné de `angle` degrés, à celui du modèle (à travers `autre`)."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    def f(x, y, z=None):
        p = (x0 + x * c - y * s, y0 + x * s + y * c)
        p = autre(*p) if autre else p
        return p if z is None else np.array((*p, z), float)
    return f


def pan(P, sens, sorte, plan=None, densite=1.0, pas=(1, 1), part=False):
    """Pan plan à trois ou quatre coins, a-b en bas ; q = (abscisse, altitude, longueur du bas) ; `part` : la part de la hauteur
    au lieu de l'altitude, pour un ornement répété à plusieurs étages."""
    P = [np.asarray(p, float) for p in P]
    a, b, c, d = P if len(P) == 4 else (*P, P[2])
    L = np.linalg.norm(b - a)
    e = (b - a) / L
    f = (d - a) - e * ((d - a) @ e)
    if np.linalg.norm(f) < 1e-6:
        f = (c - a) - e * ((c - a) @ e)
    f /= np.linalg.norm(f)
    u = lambda x: ((x - a) @ e, (x - a) @ f)
    U = [[u(a), u(b)], [u(d), u(c)]]
    v = (lambda x: (x[2] - a[2]) / (c[2] - a[2])) if part else (lambda x: x[2])
    q = np.array([[(u(a)[0], v(a), L), (u(b)[0], v(b), L)], [(u(d)[0], v(d), L), (u(c)[0], v(c), L)]])
    nappe([[a, b], [d, c]], U, plan or plan_neuf(sorte), sorte, sens, pas, q=q, piece=PIECE[0], densite=densite)


def pente(P, sens, sorte, plan=None, densite=1.0, pas=(1, 1)):
    """Pan de toit ou de sol : q = (abscisse le long du bas, distance au bas, longueur)."""
    P = [np.asarray(p, float) for p in P]
    a, b, c, d = P if len(P) == 4 else (*P, P[2])
    L = np.linalg.norm(b - a)
    e = (b - a) / L
    f = (c - a) - e * ((c - a) @ e); f /= np.linalg.norm(f)
    u = lambda x: ((x - a) @ e, (x - a) @ f)
    U = [[u(a), u(b)], [u(d), u(c)]]
    nappe([[a, b], [d, c]], U, plan or plan_neuf(sorte), sorte, sens, pas, q=np.array([[(*v, L) for v in l] for l in U]), piece=PIECE[0], densite=densite)


def direct(C):
    """Le contour, dans le sens direct vu de dessus."""
    C = [tuple(map(float, p[:2])) for p in C]
    s = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(C, C[1:] + C[:1]))
    return C if s > 0 else C[::-1]


def murs(C, z0, z1, sorte, sauf=(), sortes=None, pieds=None, **k):
    """Murs d'un contour, un pan par côté ; `sauf` : côtés laissés ouverts ; `sortes`, `pieds` : côté -> autre sorte, autre pied."""
    C = direct(C)
    for i, (a, b) in enumerate(zip(C, C[1:] + C[:1])):
        if i not in sauf and math.dist(a, b) > 0.05:
            n = (b[1] - a[1], a[0] - b[0], 0.0)
            z = (pieds or {}).get(i, z0)
            d = dict(k, plan=f'{k["plan"]}-{round(math.dist(a, b), 2)}') if k.get('plan') else k
            pan([(*a, z), (*b, z), (*b, z1), (*a, z1)], n, (sortes or {}).get(i, sorte), **d)


def plat(C, z, sorte, **k):
    """Terrasse sur un contour (étoilé depuis son milieu)."""
    C = direct(C)
    m = np.mean(np.array(C), axis=0)
    P = np.array([(*p, z) for p in C + C[:1]])
    M = np.repeat(np.array([[*m, z]]), len(P), 0)
    U = np.stack([M, P], 0)[..., :2] - P[:, :2].min(0)
    nappe(np.stack([M, P], 0), U, plan_neuf(sorte), sorte, (0, 0, 1), (1, 1), q=np.concatenate([U, 0 * U[..., :1]], 2), piece=PIECE[0], **k)


def toit(f, x0, x1, y0, y1, z, h, sorte, murs_=None, axe='x', croupes=(False, False), debord=0.35):
    """Toit à deux pans sur un rectangle du repère `f`, son faîte le long de `axe` ; `croupes` : pan coupé à ces bouts, sinon un
    pignon de la sorte `murs_`."""
    if axe == 'y':
        g = lambda x, y, z_: f(-y, x, z_)
        return toit(g, y0, y1, -x1, -x0, z, h, sorte, murs_, 'x', croupes, debord)
    m, d = (y0 + y1) / 2, debord
    recul = [(y1 - y0) / 2 * 0.75 if c else 0.0 for c in croupes]
    r0, r1 = x0 + recul[0], x1 - recul[1]
    b = h * d / ((y1 - y0) / 2)                                      # l'égout descend avec le débord
    X0, X1 = x0 - (d if croupes[0] else 0.0), x1 + (d if croupes[1] else 0.0)
    haut = np.asarray(f(0, 0, 1.0)) - np.asarray(f(0, 0, 0.0))
    vers = lambda x, y: np.asarray(f(x, y, 0.0)) - np.asarray(f(0, 0, 0.0)) + haut * 0.4
    pente([f(X0, y0 - d, z - b), f(X1, y0 - d, z - b), f(r1, m, z + h), f(r0, m, z + h)], vers(0, -1), sorte)
    pente([f(X1, y1 + d, z - b), f(X0, y1 + d, z - b), f(r0, m, z + h), f(r1, m, z + h)], vers(0, 1), sorte)
    for x, X, r, c, s in ((x0, X0, r0, croupes[0], -1), (x1, X1, r1, croupes[1], 1)):
        if c:
            pente([f(X, y1 + d if s < 0 else y0 - d, z - b), f(X, y0 - d if s < 0 else y1 + d, z - b), f(r, m, z + h)], vers(s, 0), sorte)
        elif murs_:
            pan([f(x, y1 if s < 0 else y0, z), f(x, y0 if s < 0 else y1, z), f(x, m, z + h)], vers(s, 0), murs_)


def corps(f, x0, x1, y0, y1, z0, z1, h, mur, couverture, **k):
    """Corps de bâtiment : murs et toit à deux pans."""
    murs([f(x, y) for x, y in rectangle(x0, x1, y0, y1)], z0, z1, mur)
    toit(f, x0, x1, y0, y1, z1, h, couverture, mur, **k)


def cercle(x, y, r, n, tour=0.0):
    a = np.linspace(0, 2 * math.pi, n + 1)[:-1] + tour
    return [(x + r * math.cos(t), y + r * math.sin(t)) for t in a]


def rond(c, profil, sorte, n=24, plan=None, densite=1.0, pas=(1, 2), sortes=None):
    """Tour ou toit de révolution, d'axe vertical en `c` (x, y) : `profil` = [(rayon, z)], de bas en haut, à arêtes vives.
    q = (abscisse sur le tour, altitude, tour)."""
    for i, ((r0, z0), (r1, z1)) in enumerate(zip(profil[:-1], profil[1:])):
        t = np.linspace(0, 2 * math.pi, n + 1)
        r = max(r0, r1)
        L = 2 * math.pi * r
        A = [np.stack([c[0] + q_ * np.cos(t), c[1] + q_ * np.sin(t), 0 * t + z], 1) for q_, z in ((r0, z0), (r1, z1))]
        h = math.hypot(z1 - z0, r1 - r0)
        U = [np.stack([t * r, 0 * t + v], 1) for v in (0.0, h)]
        q = [np.stack([t * r, 0 * t + z, 0 * t + L], 1) for z in (z0, z1)]
        s = (sortes or {}).get(i, sorte)
        sens = [(c[0], c[1], (z0 + z1) / 2 - (10 * r if abs(z1 - z0) < 0.02 * abs(r1 - r0) + 1e-6 and r1 < r0 else 0))] * 2
        nappe(A, U, f'{plan or plan_neuf(s)}-{i}', s, np.array(sens, float), pas, q=np.array(q), piece=PIECE[0], densite=densite)


def fleche(C, z0, z1, sorte, sommet=0.0, plan=None):
    """Flèche ou toit pointu sur un contour convexe."""
    C = direct(C)
    m = np.mean(np.array(C), axis=0)
    for i, (a, b) in enumerate(zip(C, C[1:] + C[:1])):
        n = np.array((b[1] - a[1], a[0] - b[0], 0.3))
        if sommet > 0:
            t = lambda p: (*(m + (np.array(p) - m) * sommet), z1)
            pente([(*a, z0), (*b, z0), t(b), t(a)], n, sorte, plan and f'{plan}-{i % 2}')
        else:
            pente([(*a, z0), (*b, z0), (*m, z1)], n, sorte, plan and f'{plan}-{i % 2}')


def pinacle(x, y, z, l, h, sorte, cone, plan='pinacle'):
    """Petit pilier carré, coiffé d'une pyramide."""
    C = rectangle(x - l / 2, x + l / 2, y - l / 2, y + l / 2)
    murs(C, z, z + h * 0.45, sorte, plan=f'{plan}-{l}-{h}')
    k = l * 0.62
    fleche(rectangle(x - k, x + k, y - k, y + k), z + h * 0.45, z + h, cone, plan=f'{plan}-pointe-{l}-{h}')


def contrefort(p, d, l, e, z0, z1, sorte, glacis=1.6, plan=None):
    """Contrefort au pied `p` (x, y) d'un mur, vers `d` : large de `l`, saillant de `e`, coiffé d'un glacis."""
    p, d = np.asarray(p, float), np.asarray(d, float) / np.linalg.norm(d)
    t = np.array((-d[1], d[0]))
    a, b, c, g = p - t * l / 2, p + d * e - t * l / 2, p + d * e + t * l / 2, p + t * l / 2
    P = lambda q, z: (*q, z)
    n = lambda v, z=0.0: np.array((*v, z))
    q = plan or f'contrefort-{l}-{e}-{round(z1 - z0)}'
    pan([P(b, z0), P(c, z0), P(c, z1), P(b, z1)], n(d), sorte, q + '-face')
    pan([P(a, z0), P(b, z0), P(b, z1), P(a, z1 + glacis)], n(-t), sorte, q + '-joue')
    pan([P(c, z0), P(g, z0), P(g, z1 + glacis), P(c, z1)], n(t), sorte, q + '-joue2')
    pente([P(b, z1), P(c, z1), P(g, z1 + glacis), P(a, z1 + glacis)], n(d, 0.6), sorte, q + '-glacis')


def arc_boutant(a, b, l, ep, sorte, creux=0.32):
    """Arc-boutant de la culée `a` au mur `b` (points du dessus) : dessous en quart de cercle."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    h = b - a
    plan_ = np.array((h[0], h[1], 0.0)); R = np.linalg.norm(plan_); plan_ /= R
    t = np.array((-plan_[1], plan_[0], 0.0)) * l / 2
    n = 7
    u = np.linspace(0, 1, n)
    dessus = [a + h * x for x in u]
    # Le dessous monte vite, puis rejoint le dessus : un arc plein.
    dessous = [a + h * x - (0, 0, ep + creux * R * (1 - math.sqrt(max(1 - (1 - x) ** 2, 0.0)))) for x in u]
    s = cumul([R / (n - 1)] * (n - 1))
    for k in (1, -1):
        A = [[p + t * k for p in dessous], [p + t * k for p in dessus]]
        U = [[(x, p[2] - a[2] + 10) for x, p in zip(s, A[i])] for i in (0, 1)]
        nappe(A, U, f'arc-{round(R, 1)}-{round(b[2] - a[2], 1)}', sorte, t * k, (1, 2), q=np.array([[(*w, 0.5) for w in x] for x in U]), piece=PIECE[0])
    for L, v in ((dessus, 1), (dessous, -1)):
        A = [[p - t for p in L], [p + t for p in L]]
        U = [[(x, y) for x in s * 1.2] for y in (0, l)]
        nappe(A, U, f'arc-chant-{v}-{round(R, 1)}', sorte, (0, 0, v), (1, 2), q=np.array([[(*w, 0.5) for w in x] for x in U]), piece=PIECE[0])


def balustrade(C, z, h, sorte, ferme=True, plan=None):
    """Garde-corps ajouré, peint sur ses deux faces, le long d'une ligne."""
    C = [tuple(p[:2]) for p in C]
    for i, (a, b) in enumerate(zip(C, C[1:] + (C[:1] if ferme else []))):
        n = np.array((b[1] - a[1], a[0] - b[0], 0.0))
        n /= np.linalg.norm(n)
        for s in (1, -1):
            e = n * 0.12 * s
            pan([(a[0] + e[0], a[1] + e[1], z), (b[0] + e[0], b[1] + e[1], z), (b[0] + e[0], b[1] + e[1], z + h), (a[0] + e[0], a[1] + e[1], z + h)], n * s, sorte,
                f'{plan or "balustrade"}-{round(math.dist(a, b), 2)}-{h}', part=True)
        pente([(a[0] - n[0] * 0.12, a[1] - n[1] * 0.12, z + h), (b[0] - n[0] * 0.12, b[1] - n[1] * 0.12, z + h), (b[0] + n[0] * 0.12, b[1] + n[1] * 0.12, z + h),
               (a[0] + n[0] * 0.12, a[1] + n[1] * 0.12, z + h)], (0, 0, 1), sorte, f'{plan or "balustrade"}-dessus-{round(math.dist(a, b), 2)}')


# ---------------------------------------------------------------------------
# Peinture.


def assises(t, a, z, graine, teinte, h=0.34, l=0.8, force=0.13, joints=0.45):
    """Pierres d'appareil : une nuance par bloc, joints en creux."""
    r = np.floor(z / h)
    b = a / l + 0.5 * (r % 2) + 0.13 * np.sin(r * 5.7)
    n = (np.sin(np.floor(b) * 91.7 + r * 47.3 + graine) * 43758.5453) % 1
    t.eclat((n - 0.5) * force)
    fin = np.clip(1.6 - t.flou / 0.03, 0.15, 1)                       # de loin, les joints se fondent
    t.trait(np.minimum(z % h, h - z % h), teinte * 0.55, 0.006, joints * fin)
    t.trait(np.minimum(b % 1, 1 - b % 1) * l, teinte * 0.55, 0.006, joints * fin)


def baie(u, z, z0, z1, l, forme):
    """Distance signée à une baie centrée en u = 0 : 'droite', 'cintre' (plein cintre), 'brisee' (ogive)."""
    if forme == 'droite':
        return np.maximum(np.abs(u) - l / 2, np.maximum(z0 - z, z - z1))
    if forme == 'cintre':
        n = z1 - l / 2
        return np.maximum(np.where(z > n, np.hypot(u, z - n) - l / 2, np.abs(u) - l / 2), z0 - z)
    n = z1 - l * 0.87                                                 # naissance d'un arc en tiers-point
    return np.maximum(np.where(z > n, np.hypot(np.abs(u) + l / 2, z - n) - l, np.abs(u) - l / 2), z0 - z)


def peindre_mur(teinte, graine, etages=(), bandeaux=(), vieux=1.0, encadre=1.12, taille=(0.34, 0.8), mousse=0.35):
    """Mur de pierre. `etages` : (bas, haut, largeur, pas, forme, meneaux) des baies, altitudes ; autant de baies que le pas
    tient de fois dans le pan, aucune s'il est plus court que lui ; `bandeaux` : altitudes des cordons."""
    teinte = np.asarray(teinte, float)

    def f(q, flou):
        a, z, l = q.T
        t = Toile(len(q), teinte, flou)
        assises(t, a, z, graine, teinte, *taille)
        t.eclat(vieux * (0.10 * bruit(q * (0.12, 0.10, 0) + (0, 0, graine), graine) + 0.07 * bruit(q * (0.9, 0.5, 0), graine + 1)))
        for y in bandeaux:
            t.trait(z - y, teinte * 1.14, 0.14, 0.7)
            t.trait(z - y + 0.22, teinte * 0.55, 0.07, 0.6)
        coulures(t, a * 0.5, z * 0.5, graine + 2, 1.1 * vieux, rouille=0.15)
        k = np.clip(bruit(q * (0.35, 0.22, 0) + 40, graine + 5) - 0.25, 0, 1) * mousse * vieux
        t.c += (np.array((96, 100, 74), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
        for z0, z1, la, pas_, forme, meneaux in etages:
            n = np.maximum(np.floor((l + 0.3) / pas_), 0)
            w = l / np.maximum(n, 1)
            u = np.where(n > 0, a % w - w / 2, 1e3)
            d = baie(u, z, z0, z1, la, forme)
            t.trait(d - 0.13, teinte * encadre, 0.13, 0.75)
            t.trait(d - 0.28, teinte * 0.6, 0.02, 0.6)
            t.pose(d, VERRE)
            i = np.floor(a / w) * 7.3 + z0
            t.eclat(np.where(d < 0, 0.5 * np.sin(i * 17.0) + 0.3 * bruit(q * (1.4, 1.1, 0), graine + 7), 0.0))
            t.trait(np.where(d < 0.05, d + 0.09, 9.0), teinte * 0.42, 0.09, 0.8)        # l'ébrasement
            for m in range(meneaux):
                x = (m + 1) / (meneaux + 1) * la - la / 2
                t.trait(np.where(d < 0, u - x, 9.0), teinte * 0.95, max(0.05, la * 0.022), 0.95)
            if meneaux and forme == 'droite':
                t.trait(np.where(d < 0, z - z0 - (z1 - z0) * 0.62, 9.0), teinte * 0.95, 0.06, 0.95)
            elif meneaux:                                             # remplage : lancettes et rose
                nais = z1 - la * (0.87 if forme == 'brisee' else 0.5)
                t.trait(np.where((d < 0) & (z > nais), np.hypot(u, z - nais - la * 0.30) - la * 0.19, 9.0), teinte * 0.95, max(0.05, la * 0.022), 0.95)
                e = la / (meneaux + 1)
                v = (u + la / 2) % e - e / 2
                t.trait(np.where((d < 0) & (z > nais - e), np.where(z > nais - e / 2, np.hypot(v, z - nais + e / 2) - e / 2, 9.0), 9.0), teinte * 0.95, max(0.045, la * 0.018), 0.95)
            t.trait(np.where(d > 0, np.maximum(np.abs(z - z0 + 0.12), np.abs(u) - la / 2 - 0.2), 9.0), teinte * 1.18, 0.09, 0.8)
        return t.c
    return f


def peindre_ardoise(teinte, graine, h=0.22, l=0.32, mousse=0.5):
    """Couverture de petites ardoises, ou de plaques : une nuance chacune, rangs en ombre."""
    teinte = np.asarray(teinte, float)

    def f(q, flou):
        a, v, _ = q.T
        t = Toile(len(q), teinte, flou)
        r = np.floor(v / h)
        b = np.floor(a / l + 0.5 * (r % 2))
        n = (np.sin(b * 127.1 + r * 311.7 + graine) * 43758.5453) % 1
        fin = np.clip(1.5 - flou / (h * 0.7), 0.1, 1)
        t.eclat((n - 0.5) * 0.24 * fin)
        t.trait(v % h - 0.01, teinte * 0.5, 0.018, 0.55 * fin)
        t.eclat(0.12 * bruit(q * (0.16, 0.12, 0) + (0, 0, graine), graine + 1) + 0.08 * bruit(q * (0.7, 0.35, 0), graine + 2))
        k = np.clip(bruit(q * (0.4, 0.25, 0) + 11, graine + 3) - 0.1, 0, 1) * mousse
        t.c += (np.array((104, 104, 66), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
        return t.c
    return f


def peindre_plomb(teinte, graine, l=0.7):
    """Tables de plomb à joints debout, coulures claires."""
    teinte = np.asarray(teinte, float)

    def f(q, flou):
        a, v, _ = q.T
        t = Toile(len(q), teinte, flou)
        t.trait(np.abs((a / l) % 1 - 0.5) * l, teinte * 1.25, 0.03, 0.6)
        t.trait(np.abs((a / l) % 1 - 0.5) * l - 0.06, teinte * 0.6, 0.02, 0.5)
        t.trait((v / 2.2) % 1 * 2.2, teinte * 0.65, 0.02, 0.6)
        t.eclat(0.12 * bruit(q * (0.5, 0.15, 0), graine) + 0.08 * bruit(q * (2.5, 0.5, 0), graine + 1))
        return t.c
    return f


def peindre_balustrade(teinte, graine, pas_=0.5, motif='balustre'):
    teinte = np.asarray(teinte, float)

    def f(q, flou):
        a, z, _ = q.T
        t = Toile(len(q), teinte, flou)
        H = 1.25
        h = z * H
        u = np.abs((a / pas_) % 1 - 0.5) * pas_
        if motif == 'balustre':
            vide = np.maximum(pas_ * 0.20 + 0.05 * np.sin(h / H * 6.0) - u, np.abs(h - H * 0.52) - H * 0.34)
        else:                                                         # quatre-feuilles gothiques
            vide = np.minimum(np.hypot(u, h - H * 0.63) - pas_ * 0.27, np.hypot(u, h - H * 0.34) - pas_ * 0.27)
        t.pose(vide, teinte * (0.30 if motif == 'balustre' else 0.16))
        t.eclat(0.10 * bruit(q * (0.8, 1.2, 0), graine))
        coulures(t, a, z, graine + 1, 0.8, rouille=0.1)
        return t.c
    return f


def peindre_dalles(teinte, graine, l=0.9):
    """Sol de dalles, ou terrasse."""
    teinte = np.asarray(teinte, float)

    def f(q, flou):
        a, b, _ = q.T
        t = Toile(len(q), teinte, flou)
        n = (np.sin(np.floor(a / l) * 91.7 + np.floor(b / l) * 47.3 + graine) * 43758.5453) % 1
        t.eclat((n - 0.5) * 0.12)
        for x in (a, b):
            t.trait(np.minimum(x % l, l - x % l), teinte * 0.6, 0.01, 0.5)
        t.eclat(0.12 * bruit(q * (0.25, 0.25, 0), graine) + 0.08 * bruit(q * (1.6, 1.6, 0), graine + 1))
        return t.c
    return f

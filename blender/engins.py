# Engins de chantier et leurs épaves (E-01) : pelle, chargeuse, bulldozer, grue mobile ; importé par civils.py, et
# par egame.py et ebg.py pour ses outils (bras, vérins, lames, godets, cabine vitrée). Sans marque ni modèle réel :
# gabarits d'engins courants de 15 à 50 tonnes. Repère : mètres, +X avant, +Y gauche, +Z haut, au sol.
from routiers import *

JAUNE_TP = np.array((212, 156, 40)) / 255
ORANGE_TP = np.array((206, 98, 34)) / 255
SOMBRE = np.array((44, 45, 47)) / 255
LAME = np.array((98, 92, 84)) / 255


# ---------------------------------------------------------------------------
# Formes.


def arrondir(P, n, *autres):
    """Courbe (x, z) adoucie en `n` points, et les valeurs qui la suivent."""
    P = np.asarray(P, float)
    s = cumul(np.linalg.norm(np.diff(P, axis=0), axis=1))
    t = np.linspace(0, s[-1], n)
    C = np.stack([pchip(s, P[:, 0], t), pchip(s, P[:, 1], t)], 1)
    return (C, *[pchip(s, np.asarray(a, float), t) for a in autres]) if autres else C


def carene(niveaux, r, haut, sorte, plan, n=4, pas=(1, 5)):
    """Volume aux coins arrondis de `r` et au dessus arrondi de `haut` : `niveaux` = [(z, (x0, x1, y0, y1))]."""
    def tour(z, g, r):
        x0, x1, y0, y1 = g
        c = []
        for k, (x, y) in enumerate(((x1 - r, y1 - r), (x0 + r, y1 - r), (x0 + r, y0 + r), (x1 - r, y0 + r))):
            c += [(x + r * math.cos(a), y + r * math.sin(a), z) for a in np.linspace(k * math.pi / 2, (k + 1) * math.pi / 2, n + 1)]
        return c + c[:1]
    z, g = niveaux[-1]
    A = [tour(a, b, r) for a, b in niveaux[:-1]]
    for a in np.linspace(0, math.pi / 2, n + 1):
        d = haut * (1 - math.cos(a))
        A.append(tour(z - haut + haut * math.sin(a), (g[0] + d, g[1] - d, g[2] + d, g[3] - d), max(r - d * 0.6, 0.012)))
    A = np.array(A)
    bout = lambda a: a * 0 + a[:-1].mean(0)
    peau(np.concatenate([[bout(A[0])], A, [bout(A[-1])]]), plan, sorte, pas)


def caisson(x0, x1, y0, y1, z0, z1, sorte, dessus=None, dessous=None, plan=None, pas=(1, 1)):
    """Boîte à arêtes vives, peinte dans le repère de l'engin ; `dessus` : autre sorte pour sa face du haut."""
    c = [(x1, y1), (x0, y1), (x0, y0), (x1, y0), (x1, y1)]
    m = [((x0 + x1) / 2, (y0 + y1) / 2)] * 5
    peau([[(*p, z) for p in q] for q, z in ((m, z0), (c, z0), (c, z1), (m, z1))], plan or plan_neuf(sorte), sorte, pas)
    if dessus and dessus != sorte:
        pave(repere(), x0, x1, y0, y1, z1, z1 + 0.004, sorte, dessus, plan=(plan or plan_neuf(sorte)) + '-dessus', murs=())


def axe(x, z, y, l, r=0.09):
    """Articulation : axe et ses rondelles, saillant de part et d'autre de `y` sur `l`."""
    barre((x, y - l / 2, z), (x, y + l / 2, z), r, 'bras', 16, (0, 0))
    barre((x, y - l / 2 - 0.018, z), (x, y + l / 2 + 0.018, z), r * 0.62, 'noir', 12, (0, 0))


def bras(P, H, l, y, sorte, plan, pas=(1, 1), n=0):
    """Bras en caisson le long de `P` = [(x, z)], haut de `H` (un par point), large de `l`, son milieu en `y` ;
    `n` : adouci en autant de points."""
    P = np.asarray(P, float)
    if n:
        P, H = arrondir(P, n, H)
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    A = []
    for (x, z), (u, w), h in zip(P, d, H):
        a, b = (x - w * h / 2, z + u * h / 2), (x + w * h / 2, z - u * h / 2)
        A.append([(b[0], y - l / 2, b[1]), (b[0], y + l / 2, b[1]), (a[0], y + l / 2, a[1]), (a[0], y - l / 2, a[1]), (b[0], y - l / 2, b[1])])
    A = np.array(A)
    bout = lambda a: a * 0 + a[:4].mean(0)
    peau(np.concatenate([[bout(A[0])], A, [bout(A[-1])]]), plan, sorte, pas)


def tole(C, y0, y1, sorte, plan, pas=(1, 1)):
    """Tôle découpée dans le plan (x, z) selon `C`, étoilée depuis son milieu, épaisse de `y0` à `y1`."""
    C = np.asarray(C, float)
    C = np.concatenate([C, C[:1]])
    m = C[:-1].mean(0)
    A = np.array([[(*(m + (p - m) * k), y) for p in C] for y, k in ((y0, 0), (y0, 1), (y1, 1), (y1, 0))])[..., [0, 2, 1]]
    peau(A, plan, sorte, pas)


def profil(av, ar, y0, y1, sorte, plan, n=2, pas=(2, 1)):
    """Tôle cintrée : sa section entre les courbes `av` et `ar` = [(x, z)], tendue de `y0` à `y1`."""
    Y = np.linspace(y0, y1, n)
    av, ar = (np.asarray(c, float) for c in (av, ar))
    m = (av + ar) / 2
    for k, (c, autre) in enumerate(((av, ar), (ar, av))):
        A = np.array([[(x, y, z) for y in Y] for x, z in c])
        s = cumul(np.linalg.norm(np.diff(c, axis=0), axis=1))
        nappe(A, np.stack(np.broadcast_arrays(Y[None] - y0, s[:, None]), 2), f'{plan}-{k}', sorte, np.array([(x, (y0 + y1) / 2, z) for x, z in 2 * m - c]), pas)
    for i, s in ((0, m[0] - m[1]), (-1, m[-1] - m[-2])):        # rives
        A = np.array([[(*c[i], y) for y in Y] for c in (av, ar)])[..., [0, 2, 1]]
        nappe(A, np.stack(np.broadcast_arrays(Y[None] - y0, np.array([[0.0], [0.06]])), 2), plan + '-rive', sorte, (s[0], 0, s[1]), (1, 1))
    for y, s in ((y0, -1), (y1, 1)):                            # chants
        A = np.array([[(x, y, z) for x, z in c] for c in (av, ar)])
        nappe(A, np.stack(np.broadcast_arrays(np.arange(len(av))[None] * 0.1, np.array([[0.0], [0.06]])), 2), plan + '-chant', sorte, (0, s, 0), (0, 0))


def decaler(C, e):
    """Courbe décalée de `e` vers sa droite."""
    C = np.asarray(C, float)
    d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    return C + np.stack([d[:, 1], -d[:, 0]], 1) * e


def verin(a, b, r, k=0.58, corps='bras'):
    """Vérin de a à b : le corps sur la part `k`, la tige chromée, les chapes."""
    a, b = (np.asarray(x, float) for x in (a, b))
    m = a + (b - a) * k
    tube(a, m, r, r, f'verin-{corps}-{r:.3f}-{np.linalg.norm(m - a):.2f}', corps, n=10, pas=(1, 2))
    barre(m - (b - a) * 0.01, m + (b - a) / np.linalg.norm(b - a) * 0.05, r * 1.12, 'noir', 10)
    barre(m, b, r * 0.55, 'chrome', 8, (1, 2))
    for p in (a, b):
        barre(p - (0, r * 1.3, 0), p + (0, r * 1.3, 0), r * 0.9, 'noir', 8)


def galet(x, z, r, y, l, sorte='noir'):
    """Roue pleine d'un train de chenille, des deux côtés ; `y` : milieu de la chenille."""
    for c in (1, -1):
        h = l * 0.62
        tourne((x, c * (y - h / 2), z), (0, c, 0), [(0, 0.0), (0, r), (h, r), (h + 0.004, r - 0.05), (h - 0.05, r - 0.08), (h - 0.03, r * 0.42), (h + 0.03, r * 0.36), (h + 0.03, 0.0)],
               sorte, 20, f'galet-{r:.2f}', (1, 4))


def train_de_chenille(avant, arriere, y, l, maillons, porteurs=(), appuis=6):
    """Chenille tendue sur un barbotin et une roue folle = (x, z, rayon), ses galets d'appui, ses rouleaux et son longeron."""
    xs = np.linspace(arriere[0] + arriere[2] * 0.9, avant[0] - avant[2] * 0.9, appuis)
    chenille([(x, 0.15, 0.10) for x in xs] + [avant, arriere], y, l, maillons, ep=0.045, loin=12)
    galet(*avant, y, l); galet(*arriere, y, l)
    for c in (1, -1):
        for x in xs:
            tourne((x, c * (y - l * 0.34), 0.15), (0, c, 0), [(0, 0.0), (0, 0.10), (l * 0.68, 0.10), (l * 0.68, 0.0)], 'noir', 10, 'galet-appui')
        for x in porteurs:
            tourne((x, c * (y - 0.10), avant[1] + avant[2] - 0.075), (0, c, 0), [(0, 0.0), (0, 0.075), (0.2, 0.075), (0.2, 0.0)], 'noir', 10, 'rouleau')
        caisson(arriere[0] + 0.1, avant[0] - 0.1, *sorted((c * (y - l * 0.26), c * (y + l * 0.30))), 0.24, 0.52, 'noir', 'noir', 'noir', plan='longeron-chenille', pas=(1, 1))


def garde_boue(x, z, r, a0, a1, s, y0, y1, sorte, ep=0.02, joue=0.0):
    """Aile en arc autour de l'essieu (x, z), du côté `s`, de `y0` à `y1` ; `joue` : hauteur de son retour extérieur."""
    a = np.radians(np.linspace(a0, a1, 11))
    c = np.array([(x, s * (y0 + y1) / 2, z)] * 2)
    arc = lambda R, y: [(x + R * math.cos(b), s * y, z + R * math.sin(b)) for b in a]
    for R, k in ((r + ep, 1), (r, -1)):
        P = np.array([arc(R, y0), arc(R, y1)])
        nappe(P, np.stack(np.broadcast_arrays(a[None] * r, np.array([[0.0], [y1 - y0]])), 2), f'garde-boue-{y1 - y0:.2f}-{a1 - a0:.0f}', sorte, c, (1, 2))
        if k < 0:
            inverser(1)
    R1 = r - joue if joue else r
    for y, k in ((y1, 1), (y1 - 0.004, -1)):
        P = np.array([arc(R1, y), arc(r + ep, y)])
        nappe(P, np.stack(np.broadcast_arrays(a[None] * r, np.array([[0.0], [r + ep - R1]])), 2), f'joue-aile-{joue:.2f}-{a1 - a0:.0f}', sorte, (0, s * k, 0), (1, 2))


def vitre(f, C):
    l, h = np.ptp(np.asarray(C, float), axis=0)
    plaque(f, C, 0.020, 'cadre', 'verre', c=0.004, plan=f'vitre-{l:.2f}-{h:.2f}', local=0, creux=(0.030, 0.012), pas=(2, 1))


def cabine_vitree(x0, x1, y0, y1, z0, zv, z1, etat, avance=0.10, toit='tole', bas='cadre', porte=1, montant=0.05, fuite=0.0, haut='cadre'):
    """Cabine d'engin : soubassement, montants, glaces dans leurs cadres, toit débordant, feux de travail, gyrophare. `zv` :
    bas des vitres ; `avance` : le pare-brise se couche d'autant vers l'arrière ; `fuite` : la lunette, vers l'avant."""
    c = 0.03
    carene([(z0, (x0, x1, y0, y1)), (zv + 0.004, (x0, x1, y0, y1))], 0.035, 0.004, bas, 'cabine-bas', 2, (1, 3))
    carene([(zv, (x0, x1, y0, y1)), (z1, (x0 + fuite, x1 - avance, y0 + c, y1 - c))], 0.035, 0.004, haut, 'cabine-haut', 2, (1, 3))
    g = (x0 + fuite - 0.06, x1 - avance + 0.12, y0 - 0.03, y1 + 0.03)
    carene([(z1 - 0.02, g), (z1 + 0.12, g)], 0.10, 0.09, toit, 'cabine-toit')
    carene([(z1 + 0.11, (g[0] + 0.30, g[1] - 0.28, g[2] + 0.18, g[3] - 0.18)), (z1 + 0.145, (g[0] + 0.30, g[1] - 0.28, g[2] + 0.18, g[3] - 0.18))], 0.06, 0.02, toit, 'cabine-trappe', 3, (0, 0))
    h = z1 - zv
    ym, l = (y0 + y1) / 2, (y1 - y0) / 2
    f = face((x1, ym, zv), (0, 1, 0), (-avance, 0, h))
    vitre(f, [(-l + montant, 0.03), (l - montant, 0.03), (l - montant - c, h - 0.05), (-l + montant + c, h - 0.05)])
    f = face((x0, ym, zv), (0, -1, 0), (fuite, 0, h))
    vitre(f, [(-l + montant, 0.06), (l - montant, 0.06), (l - montant - c, h - 0.06), (-l + montant + c, h - 0.06)])
    for s, y in ((1, y1), (-1, y0)):
        xm = x0 + (x1 - x0) * 0.44
        f = face((0, y, zv), (-s, 0, 0), (0, -s * c, h))
        g = lambda P: [(-s * x, v) for x, v in (P if s < 0 else P[::-1])]
        vitre(f, g([(xm + 0.03, 0.03), (x1 - montant, 0.03), (x1 - montant - avance * 0.94, h - 0.05), (xm + 0.03, h - 0.05)]))
        vitre(f, g([(x0 + montant, 0.03), (xm - 0.03, 0.03), (xm - 0.03, h - 0.05), (x0 + montant + fuite, h - 0.05)]))
        if s == porte or porte == 0:            # charnières, poignée, main courante
            anse((xm + 0.10, y + s * 0.01, zv - 0.10), (xm + 0.24, y + s * 0.01, zv - 0.10), 0.035, (0, s, 0), 0.010, 'noir')
            anse((x1 - 0.02, y + s * 0.01, z0 + 0.25), (x1 - 0.02 - avance * 0.4, y + s * 0.01, zv + h * 0.55), 0.07, (0, s, 0), 0.012, 'noir')
    if etat != 'brulee':
        for x, s in ((x1 - avance + 0.13, 1), (x0 + fuite - 0.07, -1)):
            for y in (ym - l * 0.62, ym + l * 0.62):
                pave(repere((x, y, z1 + 0.01)), -0.05, 0.05, -0.075, 0.075, -0.06, 0.06, 'noir', plan='projecteur')
                plaque(face((x + s * 0.05, y, z1 + 0.01), (0, s, 0), (0, 0, 1)), cadre(-0.065, 0.065, -0.05, 0.05, 0.01), 0.008, 'plastique', 'feu-blanc', plan='glace-projecteur', local=0, c=0.002)
        tourne((x0 + fuite + 0.12, ym + l * 0.72, z1 + 0.11), (0, 0, 1), [(0, 0.0), (0, 0.055), (0.03, 0.055), (0.035, 0.048), (0.13, 0.044), (0.15, 0.025), (0.15, 0.0)], 'feu-orange', 12, 'gyrophare')


def echappement(x, y, z0, z1, r=0.055, silencieux=0.45):
    tourne((x, y, z0), (0, 0, 1), [(0, 0.0), (0, r * 1.7), (silencieux, r * 1.7), (silencieux + 0.04, r), (z1 - z0, r)], 'noir', 12, 'pot', (1, 3))
    tuyau([(x, y, z1 - 0.04), (x - 0.02, y, z1 + 0.05), (x - 0.10, y, z1 + 0.14)], r, 'noir', 10, plan='pot-bout')


def dents(x, z, y0, y1, n, l=0.20, e=0.05, pente=-0.15):
    """Dents d'un godet, vers +X (ou -X si `l` < 0)."""
    for y in np.linspace(y0, y1, n):
        s = 1 if l > 0 else -1
        A = [[(x + s * 0.0, y + a * 0.050, z + b * e / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))],
             [(x + l, y + a * 0.022, z + pente * abs(l) + b * 0.008) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]]
        A = np.array(A)
        peau([A[0] * 0 + A[0][:4].mean(0), A[0], A[1], A[1] * 0 + A[1][:4].mean(0)], 'dent', 'dent', (0, 0))


# ---------------------------------------------------------------------------
# Engins.


def pelle(etat):
    """Pelle sur chenilles, une vingtaine de tonnes, flèche levée, godet posé."""
    train_de_chenille((1.83, 0.47, 0.37), (-1.83, 0.47, 0.37), 1.19, 0.60, 46, (-0.7, 0.7), 8)
    for x in (-0.95, 0.95):
        poutre((x, -1.0, 0.56), (x, 1.0, 0.56), 0.34, 0.30, 'noir', pas=(0, 0), plan='traverse-pelle')
    caisson(-0.95, 0.95, -0.62, 0.62, 0.44, 0.86, 'noir', 'noir', 'noir', plan='moyeu-pelle')
    tourne((0, 0, 0.86), (0, 0, 1), [(0, 0.0), (0, 0.72), (0.05, 0.76), (0.13, 0.76), (0.18, 0.70), (0.18, 0.0)], 'acier', 24, 'couronne', (1, 3))
    # Plateforme, capot moteur, contrepoids, réservoirs.
    base = [(-2.30, -1.36), (1.55, -1.36), (1.55, -0.40), (1.10, -0.32), (1.10, 0.24), (1.98, 0.30), (1.98, 1.36), (-2.30, 1.36)]
    x = np.array(base)
    loft([(1.04, rectangle(-2.30, 1.55, -1.36, 1.36)), (1.18, rectangle(-2.30, 1.55, -1.36, 1.36))], 'noir', 'noir', 'noir', plan='plateforme')
    caisson(1.55, 2.02, 0.32, 1.36, 1.04, 1.18, 'noir', 'noir', 'noir', plan='avant-plateforme')
    carene([(1.17, (-2.34, 0.22, -1.36, 1.36)), (1.60, (-2.34, 0.22, -1.36, 1.36)), (2.12, (-2.34, 0.20, -1.35, 1.35))], 0.05, 0.10, 'capot', 'capot')
    g = (-1.95, -0.35, -0.95, 0.45)
    carene([(2.10, g), (2.24, g)], 0.09, 0.06, 'capot', 'capot-moteur')
    for y in (-0.70, 0.20):
        anse((-0.52, y, 2.235), (-0.72, y, 2.235), 0.045, (0, 0, 1), 0.010, 'noir')
    for k in range(6):
        caisson(-1.72 + k * 0.13, -1.66 + k * 0.13, -0.66, 0.16, 2.238, 2.252, 'noir', plan='fente', pas=(0, 0))
    arc = np.linspace(math.pi / 2, 1.5 * math.pi, 21)
    dos = [(-2.12, 1.37), *np.stack([-2.20 + 0.64 * sp(np.cos(arc), 3.2), 1.37 * sp(np.sin(arc), 3.2)], 1), (-2.12, -1.37), (-2.12, 1.37)]
    A = []
    for z, k in ((1.00, 0.90), (1.03, 0.96), (1.10, 1.0), (1.60, 1.0), (2.10, 1.0), (2.17, 0.975), (2.21, 0.92)):
        A.append([(-2.12 + (a + 2.12) * (1 - (1 - k) * 1.6), b * (1 - (1 - k) * 0.6), z) for a, b in dos])
    A = np.array(A); bout = lambda a: a * 0 + a[:-1].mean(0)
    peau(np.concatenate([[bout(A[0])], A, [bout(A[-1])]]), 'contrepoids', 'contrepoids', (3, 4))
    for y in (-0.80, 0.80):
        anse((-2.38, y - 0.09, 2.19), (-2.38, y + 0.09, 2.19), 0.09, (0, 0, 1), 0.018, 'noir')
    carene([(1.17, (0.18, 1.53, -1.36, -0.46)), (1.84, (0.18, 1.52, -1.35, -0.47))], 0.05, 0.09, 'capot', 'reservoirs')
    tourne((0.62, -0.90, 1.83), (0, 0, 1), [(0, 0.0), (0, 0.075), (0.05, 0.075), (0.06, 0.05), (0.06, 0.0)], 'noir', 14, 'bouchon', (0, 0))
    caisson(0.98, 1.38, -1.28, -0.60, 1.835, 1.85, 'caillebotis', plan='antiderapant', pas=(0, 0))
    loft([(1.18, rectangle(0.22, 1.10, -0.44, 0.30)), (1.40, rectangle(0.22, 0.95, -0.44, 0.30))], 'noir', 'noir', plan='pied-fleche')
    for y in (-0.42, 0.24):
        tole([(0.20, 1.18), (1.15, 1.18), (1.10, 1.42), (0.72, 1.92), (0.40, 1.92), (0.20, 1.60)], y - 0.04, y + 0.04, 'bras', 'joue-fleche')
    cabine_vitree(0.24, 1.98, 0.36, 1.36, 1.18, 1.80 if etat != 'neuve' else 1.72, 2.90, etat, 0.22, 'cadre')
    # Flèche, balancier, godet.
    y = -0.09
    F = np.array([(0.55, 1.66), (1.00, 2.40), (1.60, 3.12), (2.40, 3.66), (3.40, 4.00), (4.60, 4.12), (5.72, 3.98)])
    F, HF = arrondir(F, 22, [0.40, 0.56, 0.74, 0.82, 0.72, 0.54, 0.36])
    bras(F, HF, 0.52, y, 'bras', 'fleche', (3, 1))
    B = np.array([(5.38, 4.72), (5.60, 4.30), (5.74, 3.90), (5.92, 3.00), (6.12, 2.00), (6.24, 1.36)])
    bras(B, [0.24, 0.56, 0.64, 0.50, 0.38, 0.30], 0.36, y, 'bras', 'balancier', (3, 1), 14)
    dehors = arrondir([(5.98, 1.46), (6.24, 1.53), (6.44, 1.42), (6.58, 1.10), (6.53, 0.64), (6.25, 0.27), (5.78, 0.08), (5.22, 0.10)], 18)
    profil(decaler(dehors, 0.035), dehors, y - 0.60, y + 0.60, 'acier', 'godet', 3, (3, 2))
    for k in (-0.40, 0.0, 0.40):                # semelles d'usure
        profil(dehors[8:17], decaler(dehors, -0.022)[8:17], y + k - 0.05, y + k + 0.05, 'acier', 'semelle', 2, (0, 0))
    for s in (-1, 1):
        tole(dehors, y + s * 0.60 - 0.022, y + s * 0.60 + 0.022, 'acier', 'joue-godet')
    dents(5.24, 0.09, y - 0.52, y + 0.52, 5, -0.22)
    for s in (-1, 1):
        tole([(6.10, 1.24), (6.38, 1.28), (6.42, 1.62), (6.24, 1.60), (6.10, 1.46)], y + s * 0.23 - 0.025, y + s * 0.23 + 0.025, 'acier', 'oreille-godet')
        verin((1.30, y + s * 0.40, 1.44), (2.55, y + s * 0.40, 3.52), 0.085)
        poutre((6.02, y + s * 0.24, 1.86), (6.52, y + s * 0.24, 2.02), 0.04, 0.12, 'bras', plan='biellette')
    poutre((6.52, y, 2.02), (6.40, y, 1.55), 0.20, 0.12, 'bras', plan='bielle')
    verin((2.70, y, 4.24), (5.40, y, 4.72), 0.085)
    verin((6.00, y, 4.12), (6.52, y, 2.02), 0.070)
    for x, z, l, r in ((0.66, 1.80, 0.72, 0.13), (5.66, 3.96, 0.56, 0.13), (2.55, 3.52, 0.90, 0.09), (6.18, 1.52, 0.50, 0.07), (6.40, 1.55, 0.50, 0.06), (6.02, 1.94, 0.56, 0.06), (6.52, 2.02, 0.56, 0.055)):
        axe(x, z, y, l, r)
    dos = [(a[0], y, a[1]) for a in decaler(F, -(HF / 2 + 0.045)[:, None])[3:20:2]]
    for k in (-0.12, 0.0, 0.12):                # flexibles et leurs brides
        tuyau([(0.60, y + k, 2.12), *[(a, b + k, c) for a, b, c in dos], (5.25, y + k, 4.46)], 0.020, 'plastique', 6, plan='flexible')
    for a, b, c in dos[1::2]:
        pave(repere((a, b, c)), -0.05, 0.05, -0.17, 0.17, -0.035, 0.012, 'noir', plan='bride', pas=(0, 0))
    for s in (1, -1):                           # projecteurs de flèche
        pave(repere((2.02, y + s * 0.33, 3.30), 0, 0), -0.05, 0.05, -0.07, 0.07, -0.055, 0.055, 'noir', plan='projecteur')
        if etat != 'brulee':
            plaque(face((2.07, y + s * 0.33, 3.30), (0, 1, 0), (0, 0, 1)), cadre(-0.06, 0.06, -0.045, 0.045, 0.01), 0.008, 'plastique', 'feu-blanc', plan='glace-projecteur', local=0, c=0.002)
        tuyau([(5.25, y + k, 4.40), (5.62, y + k, 4.68), (6.02, y + k, 4.30), (6.16, y + k, 3.3)], 0.020, 'plastique', 5, plan='flexible')
    # Garde-corps, marches, échappement, rétroviseurs.
    for s, a in ((-1, -1.30),):
        tuyau([(1.42, a, 1.84), (1.42, a, 2.42), (0.60, a, 2.52), (0.10, a, 2.52), (0.10, a, 2.12)], 0.018, 'noir', 6, plan='rambarde')
        barre((0.70, a, 1.84), (0.70, a, 2.50), 0.016, 'noir', 6)
        tuyau([(1.56, a + 0.06, 1.10), (1.62, a + 0.06, 1.10), (1.62, a + 0.06, 0.86), (1.62, a + 0.42, 0.86), (1.56, a + 0.42, 1.10)], 0.016, 'noir', 6, plan='marchepied')
    echappement(-1.55, -1.12, 2.10, 2.55, 0.05, 0.20)
    if etat != 'brulee':
        retroviseur((1.86, 1.36, 2.30), 1, 0.30, 0.16, ((0.10, 0.12, 0.05),))


def chargeuse(etat):
    """Chargeuse sur pneus articulée, une quinzaine de tonnes, godet posé."""
    r, l, rj = 0.745, 0.53, 0.36
    for x in (1.50, -1.50):
        for c in (1, -1):
            roue(x, c * 1.02, r, l, rj, c, n=40, plan='roue', rm=0.16, creux=0.10, moyeu=0.10)
        barre((x, -0.8, r), (x, 0.8, r), 0.13, 'essieu', 10, (0, 0))
        tourne((x - 0.26, 0, r), (1, 0, 0), [(0, 0.0), (0.04, 0.18), (0.18, 0.28), (0.34, 0.28), (0.48, 0.18), (0.52, 0.0)], 'essieu', 14, 'pont-engin')
    # Châssis arrière, capot, contrepoids, ailes.
    caisson(-2.95, -0.15, -0.50, 0.50, 0.62, 1.20, 'noir', 'noir', 'noir', plan='chassis-ar', pas=(1, 1))
    carene([(1.10, (-3.02, -0.70, -0.68, 0.68)), (1.60, (-3.04, -0.70, -0.68, 0.68)), (2.08, (-2.98, -0.70, -0.64, 0.64))], 0.10, 0.16, 'capot', 'capot')
    plaque(face((-3.035, 0, 1.55), (0, -1, 0), (0, 0, 1)), cadre(-0.52, 0.52, -0.34, 0.36, 0.05), 0.03, 'cadre', 'grille', plan='calandre', pas=(2, 1))
    carene([(0.70, (-3.28, -2.64, -1.10, 1.10)), (0.78, (-3.34, -2.62, -1.16, 1.16)), (1.24, (-3.34, -2.62, -1.16, 1.16))], 0.14, 0.07, 'contrepoids', 'contrepoids')
    manille((-3.36, 0, 0.90), (-1, 0, 0), 0.07)
    for s in (1, -1):
        for u, c in ((0.0, 'feu-rouge'), (0.17, 'feu-orange')):
            plaque(face((-3.345, s * (0.98 - u), 0.98), (0, -1, 0), (0, 0, 1)), cadre(-0.065, 0.065, -0.06, 0.06, 0.01), 0.012, 'plastique', c if etat != 'brulee' else 'plastique', plan='feu-ar-' + c,
                   local=0, c=0.003)
    for x, a0, a1 in ((-1.50, 22, 150), (1.50, 30, 165)):
        for s in (1, -1):
            garde_boue(x, r, r + 0.10, a0, a1, s, 0.64, 1.30, 'tole')
    # Poste, plateforme, échelle.
    caisson(-0.92, 0.40, -1.14, 1.14, 1.22, 1.32, 'noir', 'caillebotis', 'noir', plan='passerelle', pas=(1, 1))
    cabine_vitree(-0.86, 0.52, -0.72, 0.72, 1.32, 1.88, 3.12, etat, 0.14, 'tole', 'tole', 0, fuite=0.10)
    for s in (1, -1):
        for z in (0.50, 0.78, 1.05):
            caisson(-0.52, -0.08, *sorted((s * 0.92, s * 1.14)), z - 0.02, z + 0.02, 'noir', 'caillebotis', 'noir', plan='marche-engin')
        for x in (-0.54, -0.06):
            barre((x, s * 1.12, 0.46), (x, s * 1.12, 1.24), 0.022, 'noir', 6)
        tuyau([(-0.62, s * 1.12, 1.32), (-0.62, s * 1.12, 2.10), (-1.35, s * 1.10, 2.10), (-1.35, s * 0.66, 2.02)], 0.018, 'noir', 6, plan='rambarde')
        if etat != 'brulee':
            retroviseur((0.36, s * 0.72, 2.75), s, 0.34, 0.18, ((0.16, 0.34, 0.04),))
    echappement(-1.72, 0.30, 2.04, 2.92, 0.055, 0.42)
    tourne((-1.20, -0.30, 2.05), (0, 0, 1), [(0, 0.0), (0, 0.055), (0.16, 0.055), (0.17, 0.11), (0.26, 0.11), (0.30, 0.06), (0.30, 0.0)], 'noir', 12, 'filtre')
    # Articulation, châssis avant et sa tour, bras, basculeur, vérins.
    barre((-0.02, 0, 0.55), (-0.02, 0, 1.30), 0.10, 'acier', 10)
    caisson(0.02, 2.05, -0.36, 0.36, 0.58, 1.05, 'tole', 'tole', 'noir', plan='chassis-av')
    for s in (1, -1):
        tole([(0.10, 0.95), (1.40, 0.95), (1.38, 1.40), (1.16, 2.02), (0.78, 2.06), (0.30, 1.50)], *sorted((s * 0.28, s * 0.36)), 'tole', 'tour')
        bras([(0.86, 1.90), (1.40, 1.80), (1.90, 1.44), (2.20, 0.94), (2.40, 0.46)], [0.24, 0.40, 0.44, 0.34, 0.20], 0.13, s * 0.50, 'bras', 'bras-levage', (3, 1), 12)
        tole([(2.30, 0.30), (2.54, 0.36), (2.475, 0.70), (2.465, 1.02), (2.36, 1.06), (2.28, 0.60)], *sorted((s * 0.40, s * 0.43)), 'acier', 'oreille-godet')
        tole([(2.30, 0.30), (2.54, 0.36), (2.475, 0.70), (2.465, 1.02), (2.36, 1.06), (2.28, 0.60)], *sorted((s * 0.57, s * 0.60)), 'acier', 'oreille-godet')
        for x, z, l, r_ in ((0.92, 1.88, 0.34, 0.10), (2.38, 0.46, 0.24, 0.075), (1.72, 1.52, 0.24, 0.07)):
            axe(x, z, s * 0.50, l, r_)
        verin((0.62, s * 0.50, 0.92), (1.72, s * 0.50, 1.52), 0.075, 0.55)
        verin((-0.55, s * 0.40, 0.80), (0.45, s * 0.46, 0.80), 0.050, 0.6)
        caisson(0.62, 0.92, *sorted((s * 0.66, s * 0.98)), 1.72, 1.86, 'noir', plan='support-phare')
        plaque(face((0.925, s * 0.82, 1.79), (0, 1, 0), (0, 0, 1)), cadre(-0.13, 0.13, -0.06, 0.06, 0.015), 0.012, 'plastique', 'feu-blanc' if etat != 'brulee' else 'plastique', plan='phare-engin', local=0, c=0.003)
    barre((2.02, -0.46, 1.36), (2.02, 0.46, 1.36), 0.11, 'bras', 10)
    tole([(1.58, 2.26), (1.80, 2.26), (2.08, 1.55), (2.12, 1.20), (2.00, 0.78), (1.82, 0.80), (1.86, 1.30)], -0.09, 0.09, 'bras', 'basculeur')
    verin((0.86, 0, 1.82), (1.68, 0, 2.18), 0.080, 0.6)
    poutre((1.92, 0, 0.84), (2.42, 0, 0.92), 0.10, 0.14, 'bras', plan='biellette')
    for s in (1, -1):
        tole([(2.32, 0.78), (2.465, 0.74), (2.47, 1.10), (2.36, 1.04)], *sorted((s * 0.07, s * 0.10)), 'acier', 'oreille-godet')
    for x, z, l, r_ in ((1.68, 2.18, 0.26, 0.07), (2.02, 1.36, 0.26, 0.10), (1.92, 0.84, 0.26, 0.065), (2.42, 0.92, 0.26, 0.06)):
        axe(x, z, 0, l, r_)
    dehors = arrondir([(2.66, 1.40), (2.48, 1.08), (2.47, 0.66), (2.59, 0.30), (2.86, 0.09), (3.20, 0.045), (3.86, 0.03)], 16)
    profil(decaler(dehors, -0.035), dehors, -1.36, 1.36, 'acier', 'godet', 5, (3, 2))
    for s in (1, -1):
        tole([*dehors[:-1], (3.78, 0.05), (3.42, 0.50), (2.94, 1.12)], s * 1.36 - 0.02, s * 1.36 + 0.02, 'acier', 'joue-godet')
    tole([(3.62, 0.0), (3.99, 0.006), (3.90, 0.072), (3.62, 0.072)], -1.385, 1.385, 'acier', 'lame-godet')


def bulldozer(etat):
    """Bulldozer d'une vingtaine de tonnes, lame droite au sol, défonceuse relevée."""
    train_de_chenille((1.38, 0.49, 0.38), (-1.40, 0.55, 0.44), 0.98, 0.56, 38, (-0.4, 0.5), 7)
    caisson(-1.80, 1.72, -0.60, 0.60, 0.42, 1.12, 'tole', 'tole', 'noir', plan='caisse-bull', pas=(1, 1))
    # Capot, calandre, garde-boue, réservoir.
    carene([(1.10, (-0.05, 1.99, -0.53, 0.53)), (1.86, (-0.05, 1.97, -0.51, 0.51))], 0.06, 0.15, 'capot', 'capot')
    caisson(1.60, 2.02, -0.56, 0.56, 0.52, 1.30, 'tole', 'tole', 'noir', plan='nez-bull')
    plaque(face((2.005, 0, 1.24), (0, 1, 0), (0, 0, 1)), cadre(-0.44, 0.44, -0.58, 0.46, 0.04), 0.035, 'tole', 'grille', plan='calandre', pas=(2, 1), creux=(0.05, 0.02))
    for s in (1, -1):
        loft([(1.10, rectangle(-1.95, 0.35, *sorted((s * 0.58, s * 1.27)))), (1.22, rectangle(-1.95, 0.35, *sorted((s * 0.58, s * 1.27))))], 'tole', 'caillebotis', 'noir', plan='garde-boue-bull')
        caisson(-1.35, 0.02, *sorted((s * 0.74, s * 1.14)), 1.22, 1.52, 'tole', 'tole', plan='coffre-bull')
        tuyau([(0.30, s * 1.20, 1.21), (0.30, s * 1.20, 1.82), (0.24, s * 1.20, 1.92), (0.12, s * 1.20, 1.96), (-0.40, s * 1.20, 1.96), (-0.52, s * 1.20, 1.92), (-0.56, s * 1.20, 1.82), (-0.56, s * 1.20, 1.21)], 0.018,
              'noir', 7, plan='rambarde')
        caisson(0.36, 0.50, *sorted((s * 0.86, s * 1.18)), 0.98, 1.02, 'noir', 'caillebotis', 'noir', plan='marche-engin')
        for a in (-1.18, -0.74, -0.30):
            caisson(a - 0.05, a + 0.05, *sorted((s * 1.135, s * 1.16)), 1.40, 1.45, 'noir', plan='loquet', pas=(0, 0))
    carene([(1.10, (-2.22, -1.40, -0.74, 0.74)), (1.60, (-2.22, -1.40, -0.74, 0.74)), (1.96, (-2.12, -1.40, -0.71, 0.71))], 0.10, 0.18, 'tole', 'reservoir-bull')
    tourne((-1.78, 0.46, 1.95), (0, 0, 1), [(0, 0.0), (0, 0.075), (0.05, 0.075), (0.06, 0.05), (0.06, 0.0)], 'noir', 14, 'bouchon', (0, 0))
    for u in (-0.56, 0.56):
        plaque(face((-2.225, u, 1.42), (0, -1, 0), (0, 0, 1)), cadre(-0.07, 0.07, -0.05, 0.05, 0.01), 0.014, 'plastique', 'feu-rouge' if etat != 'brulee' else 'plastique', plan='feu-ar-feu-rouge', local=0, c=0.003)
    cabine_vitree(-1.44, 0.02, -0.74, 0.74, 1.22, 1.84, 2.92, etat, 0.16, 'tole', 'tole', 0, fuite=0.06)
    echappement(1.02, 0.24, 1.84, 2.72, 0.060, 0.45)
    tourne((0.52, -0.22, 1.84), (0, 0, 1), [(0, 0.0), (0, 0.06), (0.22, 0.06), (0.23, 0.12), (0.36, 0.12), (0.40, 0.07), (0.40, 0.0)], 'noir', 12, 'filtre')
    if etat != 'brulee':
        for s in (1, -1):
            caisson(1.80, 1.98, *sorted((s * 0.56, s * 0.76)), 1.62, 1.78, 'noir', plan='support-phare')
            plaque(face((1.985, s * 0.66, 1.70), (0, 1, 0), (0, 0, 1)), cadre(-0.08, 0.08, -0.065, 0.065, 0.015), 0.012, 'plastique', 'feu-blanc', plan='phare-engin', local=0, c=0.003)
    # Lame, bras de poussée, vérins.
    av = [(2.98, 0.015), (2.78, 0.14), (2.68, 0.36), (2.655, 0.62), (2.69, 0.88), (2.78, 1.10), (2.90, 1.24)]
    ar = [(2.90, 0.0), (2.70, 0.12), (2.60, 0.35), (2.575, 0.62), (2.61, 0.89), (2.71, 1.13), (2.86, 1.29)]
    av, ar = arrondir(av, 15), arrondir(ar, 15)
    profil(av, ar, -1.70, 1.70, 'acier', 'lame-bull', 7, (3, 3))
    tole([(2.985, 0.0), (3.03, 0.0), (2.845, 0.205), (2.80, 0.18)], -1.72, 1.72, 'dent', 'couteau')
    for z in (0.34, 0.86):
        poutre((2.55, -1.55, z), (2.55, 1.55, z), 0.10, 0.12, 'bras', pas=(1, 1), plan='raidisseur-lame')
    for s in (1, -1):
        tole([(2.62, 0.0), (3.02, 0.0), (2.98, 0.40), (2.94, 1.20), (2.72, 1.22), (2.58, 0.80), (2.56, 0.40)], *sorted((s * 1.68, s * 1.72)), 'acier', 'joue-lame')
        poutre((-0.30, s * 1.40, 0.42), (2.54, s * 1.44, 0.30), 0.16, 0.24, 'bras', plan='bras-poussee')
        barre((-0.30, s * 1.10, 0.42), (-0.30, s * 1.48, 0.42), 0.12, 'noir', 10)
        poutre((1.55, s * 1.42, 0.44), (2.56, s * 1.34, 0.94), 0.11, 0.11, 'bras', plan='contrefiche-lame')
        verin((1.30, s * 0.66, 1.62), (2.52, s * 0.52, 0.78), 0.062, 0.62)
        caisson(1.18, 1.42, *sorted((s * 0.50, s * 0.74)), 1.50, 1.74, 'bras', 'bras', plan='chape-verin')
    # Défonceuse.
    caisson(-2.62, -2.44, -0.98, 0.98, 0.70, 0.98, 'bras', 'bras', 'noir', plan='poutre-ripper', pas=(1, 1))
    for s in (1, -1):
        poutre((-1.78, s * 0.42, 0.62), (-2.50, s * 0.42, 0.76), 0.10, 0.18, 'bras', plan='bras-ripper')
        verin((-1.80, s * 0.36, 1.10), (-2.48, s * 0.36, 0.98), 0.050, 0.6)
    for s in (1, -1):
        for x, z, l, r_ in ((-0.30, 0.42, 0.24, 0.12), (2.48, 0.31, 0.22, 0.09)):
            axe(x, z, s * 1.42, l, r_)
    for y in (-0.78, 0.0, 0.78):
        caisson(-2.70, -2.38, y - 0.09, y + 0.09, 0.66, 1.03, 'bras', 'bras', 'noir', plan='chape-ripper')
        tole([(-2.70, 1.18), (-2.52, 1.18), (-2.50, 0.62), (-2.42, 0.42), (-2.28, 0.32), (-2.34, 0.27), (-2.52, 0.34), (-2.66, 0.58)], y - 0.04, y + 0.04, 'acier', 'dent-ripper')


XR = (2.55, -1.55, -3.20)       # essieux de la grue
RG, LG, RJG = 0.66, 0.40, 0.33


def grue_porteur(etat):
    for x in XR:
        for c in (1, -1):
            roue(x, c * 1.06, RG, LG, RJG, c, n=36, plan='roue', rm=0.15, creux=0.04 if x > 0 else 0.12, moyeu=0.08)
        barre((x, -0.9, RG), (x, 0.9, RG), 0.10, 'essieu', 8, (0, 0))
    caisson(-4.85, 3.30, -0.50, 0.50, 0.78, 1.36, 'noir', 'noir', 'noir', plan='chassis-grue', pas=(1, 1))
    caisson(-4.90, 3.42, -1.27, 1.27, 1.46, 1.62, 'tole', 'caillebotis', 'noir', plan='pont-grue', pas=(1, 1))
    for s in (1, -1):
        # Jupes entre les roues, marches, ailes.
        for a, b in ((-0.78, 1.72), (-4.90, -3.98)):
            caisson(a, b, *sorted((s * 0.62, s * 1.265)), 0.72, 1.46, 'jupe', 'tole', 'noir', plan=f'jupe-{a}', pas=(1, 1))
        for z in (0.62, 0.92, 1.22):
            caisson(0.10, 0.62, *sorted((s * 1.20, s * 1.30)), z - 0.02, z + 0.02, 'alu', plan='marche-grue')
        for x in XR:
            aile_de_roue(x, 1.27, 0.44, 25, 155, 'plastique')
        # Stabilisateurs rentrés : poutre et vérin.
        for x in (1.22, -4.45):
            caisson(x - 0.17, x + 0.17, *sorted((s * 0.40, s * 1.29)), 0.94, 1.26, 'contrepoids', plan='stabilisateur')
            barre((x, s * 1.18, 0.46), (x, s * 1.18, 1.42), 0.085, 'contrepoids', 10)
            barre((x, s * 1.18, 0.36), (x, s * 1.18, 0.48), 0.050, 'chrome', 8)
            tourne((x, s * 1.18, 0.32), (0, 0, 1), [(0, 0.0), (0, 0.17), (0.05, 0.17), (0.08, 0.09), (0.08, 0.0)], 'noir', 14, 'patin')
    # Cabine de route.
    carene([(0.50, (3.36, 4.86, -1.22, 1.22)), (0.62, (3.32, 4.93, -1.27, 1.27)), (1.64, (3.32, 4.94, -1.27, 1.27))], 0.09, 0.02, 'tole', 'cabine-route')
    tole([(4.90, 0.50), (5.00, 0.52), (5.03, 0.62), (5.00, 0.92), (4.90, 0.94)], -1.24, 1.24, 'noir', 'pare-chocs')
    cabine_vitree(3.32, 4.94, -1.26, 1.26, 1.60, 1.66, 2.58, etat, 0.16, 'tole', 'tole', 0, 0.07)
    f = face((4.945, 0, 0.12), (0, 1, 0), (0, 0, 1))
    for s in (1, -1):
        for u, c in ((1.04, 'feu-blanc'), (0.82, 'feu-blanc'), (1.19, 'feu-orange')):
            plaque(f, cadre(s * u - (0.085 if c == 'feu-blanc' else 0.045), s * u + (0.085 if c == 'feu-blanc' else 0.045), 0.96, 1.10, 0.02), 0.012, 'plastique', c if etat != 'brulee' else 'plastique',
                   plan='phare-' + c, local=0, c=0.003)
        if etat != 'brulee':
            retroviseur((4.72, s * 1.24, 2.42), s, 0.46, 0.22, ((0.20, 0.16, 0.04), (0.02, 0.03, -0.26)))
    plaque(f, cadre(-0.98, 0.98, 1.16, 1.38, 0.01), 0.02, 'jaune', 'convoi', plan='convoi', local=0, c=0.003, pas=(2, 1))
    if etat != 'brulee':
        plaque_auto((5.03, 0.0, 0.72), 1)
    for u, c in ((-1.02, 'feu-rouge'), (-0.86, 'feu-orange'), (0.86, 'feu-orange'), (1.02, 'feu-rouge')):
        plaque(face((-4.905, u, 1.22), (0, -1, 0), (0, 0, 1)), cadre(-0.065, 0.065, -0.07, 0.07, 0.01), 0.014, 'plastique', c if etat != 'brulee' else 'plastique', plan='feu-ar-' + c, local=0, c=0.003)
    # Capot moteur derrière la cabine.
    carene([(1.60, (1.62, 3.26, -1.22, 1.22)), (2.32, (1.64, 3.26, -1.20, 1.20))], 0.07, 0.12, 'capot', 'capot')
    for s in (1, -1):                           # bois de calage, élingues, échelle
        for k in range(3):
            caisson(0.98, 1.52, *sorted((s * 0.72, s * 1.16)), 1.625 + 0.075 * k, 1.69 + 0.075 * k, 'bois', plan='calage', pas=(1, 1))
        for x in (0.52, 0.86):
            barre((x, s * 1.275, 0.60), (x, s * 1.275, 1.60), 0.018, 'alu', 6, (0, 0))
    tourne((1.25, 0.0, 1.62), (0, 0, 1), [(0, 0.0), (0, 0.24), (0.10, 0.24), (0.10, 0.15), (0.0, 0.15)], 'cable', 20, 'elingue', (1, 3))
    tourne((2.10, -1.02, 2.28), (0, 0, 1), [(0, 0.0), (0, 0.07), (0.26, 0.07)], 'noir', 10, 'pot-court')


def grue_tourelle(etat):
    """Tourelle, sa cabine, le treuil et le contrepoids, la flèche télescopique rentrée, le crochet amarré."""
    x0 = -2.10
    tourne((x0, 0, 1.60), (0, 0, 1), [(0, 0.0), (0, 0.70), (0.14, 0.70), (0.14, 0.0)], 'acier', 24, 'couronne', (1, 3))
    caisson(-3.70, -0.62, -0.98, 0.98, 1.74, 1.94, 'tole', 'tole', 'noir', plan='sole', pas=(1, 1))
    for s in (1, -1):
        tole([(-3.72, 1.90), (-1.10, 1.90), (-1.30, 2.35), (-2.70, 2.75), (-3.05, 3.42), (-3.66, 3.42), (-3.86, 2.80)], *sorted((s * 0.47, s * 0.54)), 'tole', 'flasque')
        axe(-3.34, 3.18, s * 0.50, 0.14, 0.14)
    carene([(1.93, (-3.40, -0.70, -1.25, -0.58)), (2.72, (-3.40, -0.70, -1.25, -0.58))], 0.05, 0.10, 'capot', 'groupe')
    for k in range(3):                          # gueuses empilées
        z = 1.70 + 0.35 * k
        g = (-4.82, -3.80, -1.26, 1.26)
        carene([(z, g), (z + 0.335, g)], 0.12, 0.045, 'contrepoids', 'contrepoids', 4, (2, 5))
    for y in (-1.0, 1.0):
        anse((-4.32, y - 0.09, 2.725), (-4.32, y + 0.09, 2.725), 0.08, (0, 0, 1), 0.018, 'noir')
    tourne((-4.18, -0.42, 3.00), (0, 1, 0), [(0, 0.0), (0, 0.30), (0.05, 0.30), (0.05, 0.22), (0.79, 0.22), (0.79, 0.30), (0.84, 0.30), (0.84, 0.0)], 'treuil', 18, 'treuil', (1, 2))
    cabine_vitree(-1.62, 0.02, 0.58, 1.26, 1.66, 2.30, 3.26, etat, 0.30, 'tole', 'tole', 1, 0.04)
    # Flèche : quatre éléments emboîtés, ventre arrondi.
    zc = 3.20
    def element(x0, x1, w, h, plan, bout, pas=(1, 2)):
        A = [anneau(x, 0, w, w, zc - h, zc + h, 3.6, 24) for x in np.linspace(x0, x1, 5)]
        peau([A[0] * (1, 0, 0) + (0, 0, zc), *A, *([A[-1] * (1, 0, 0) + (0, 0, zc)] if bout else [])], plan, 'fleche', pas)
    element(-3.55, 4.55, 0.40, 0.46, 'fleche', True)
    for k, (a, b) in enumerate(((4.55, 4.76), (4.70, 4.94), (4.88, 5.12))):
        element(a, b, 0.365 - 0.03 * k, 0.425 - 0.035 * k, f'element-{k}', True, (4, 2))
        peau([anneau(b - 0.05 + d, 0, 0.39 - 0.03 * k + e, 0.39 - 0.03 * k + e, zc - 0.45 + 0.035 * k - e, zc + 0.45 - 0.035 * k + e, 3.6, 24) for d, e in ((0, -0.03), (0.0, 0.03), (0.06, 0.03), (0.06, -0.03))],
             'collier', 'bras', (1, 3))
    # Tête et ses poulies, panneaux de gabarit, crochet et ses câbles.
    for s in (1, -1):
        tole([(5.08, 2.78), (5.52, 2.62), (5.74, 2.78), (5.74, 3.16), (5.52, 3.62), (5.08, 3.62)], *sorted((s * 0.27, s * 0.33)), 'bras', 'tete-fleche')
        plaque(face((5.40, s * 0.332, 3.16), (-s, 0, 0), (0, 0, 1)), cadre(-0.24, 0.24, -0.26, 0.26), 0.010, 'plastique', 'gabarit', plan='gabarit', local=0, c=0.002)
    for y in np.linspace(-0.20, 0.20, 5):
        for x, z, r in ((5.52, 2.86, 0.19), (5.40, 3.42, 0.17)):
            tourne((x, y - 0.025, z), (0, 1, 0), [(0, 0.0), (0, r), (0.012, r), (0.025, r - 0.03), (0.038, r), (0.05, r), (0.05, 0.0)], 'galva', 16, 'poulie')
    c = np.array((5.32, 0.0, 1.62))
    for y in (-0.12, -0.04, 0.04, 0.12):
        tuyau([(5.56, y, 2.70), c + (0.02, y * 0.8, 0.30)], 0.011, 'cable', 5, plan='cable')
    for s in (1, -1):
        tole([(c[0] - 0.17, c[2] - 0.16), (c[0] + 0.17, c[2] - 0.16), (c[0] + 0.22, c[2] + 0.12), (c[0] + 0.10, c[2] + 0.34), (c[0] - 0.10, c[2] + 0.34), (c[0] - 0.22, c[2] + 0.12)],
             *sorted((s * 0.10, s * 0.15)), 'moufle', 'moufle')
    barre(c + (0, -0.15, 0.10), c + (0, 0.15, 0.10), 0.13, 'noir', 14)
    a = np.linspace(-0.2, 3.9, 12)
    tuyau([c + (0, 0, -0.14), c + (0, 0, -0.26), *[c + (0.095 * math.sin(k), 0, -0.36 + 0.095 * math.cos(k)) for k in a]], 0.028, 'acier', 8, plan='crochet')
    tuyau([c + (0.0, 0, -0.44), (5.05, 0, 0.98)], 0.012, 'galva', 5, plan='amarre')
    tuyau([(-3.95, 0.05, 3.22), (-3.2, 0.05, 3.70), (4.4, 0.05, 3.72), (5.40, 0.05, 3.60)], 0.011, 'cable', 5, plan='cable-treuil')
    verin((-1.35, 0, 2.05), (0.95, 0, 2.86), 0.13, 0.62)


def grue(etat):
    """Grue mobile à trois essieux, une cinquantaine de tonnes, en ordre de route."""
    grue_porteur(etat)
    grue_tourelle(etat)


# ---------------------------------------------------------------------------
# Peinture.


def dessin_capot(cote, joints, ouies, loquets=()):
    """Côtés d'un capot, au-delà de |y| = `cote` : joints des portes, ouïes = (x0, x1, z0, z1), loquets = (x, z)."""
    def f(t, q):
        x, y, z = q.T
        ou = np.abs(y) > cote
        for a in joints:
            t.trait(x - a, NOIR, 0.006, 0.6)
        for x0, x1, z0, z1 in ouies:
            b = boite(x, z, x0, x1, z0, z1, 0.02)
            t.trait(b - 0.05, NOIR, 0.004, 0.35, ou)
            e = np.abs(((z - z0) / 0.062) % 1 - 0.5) * 0.062
            t.pose(np.where(ou, np.maximum(b, e - 0.017), 9.0), NOIR, 0.9)
            t.pose(np.where(ou, np.maximum(b, np.abs(e - 0.024) - 0.004), 9.0), (1, 1, 1), 0.16)
        for a, c in loquets:
            t.pose(np.where(ou, boite(x, z, a - 0.035, a + 0.035, c - 0.045, c + 0.045, 0.012), 9.0), NOIR, 0.85)
    return f


def dessin_contrepoids(z0, xa, texte_=None):
    """Bandes jaunes et noires en chevrons au-dessus de `z0`, sur l'arrière et les coins (x < `xa`)."""
    def f(t, q):
        x, y, z = q.T
        d = np.abs(((np.abs(y) + z) / 0.26) % 1 - 0.5) * 0.26 - 0.065
        ou = (np.abs(z - z0 - 0.08) < 0.08) & (x < xa)
        t.pose(np.where(ou, -1.0, 9.0), JAUNE)
        t.pose(np.where(ou, d, 9.0), NOIR, 0.95)
    return f


def dessin_fleche(t, q):
    """Flèche de grue : pli de tôle, lettrage sans marque, repères de longueur."""
    x, y, z = q.T
    t.trait(z - 3.20, NOIR, 0.004, 0.30)
    for a in (-2.9, 3.9):
        t.trait(x - a, NOIR, 0.005, 0.35)
    _, l = texte('LEVAGE', 0.36, ppm=300, flou=t.flou / 2)
    for s in (1, -1):
        ecrire(t, 'LEVAGE', 0.36, -s * x, z, -s * 1.3 - l / 2, 3.03, BLANC_FR, y * s > 0.25, flou=t.flou / 2, points=90)


def dessin_jupe(t, q):
    """Coffres du porteur : portes, serrures, bande rétroréfléchissante."""
    x, y, z = q.T
    ou = np.abs(y) > 1.2
    for x0, x1 in ((-0.70, 0.02), (0.70, 1.02), (1.42, 1.66), (-4.24, -4.04), (-4.86, -4.66)):
        t.trait(boite(x, z, x0, x1, 0.78, 1.38, 0.03), NOIR, 0.006, 0.6, ou)
    t.pose(np.where(ou, boite(x, z, -0.40, -0.28, 1.28, 1.34, 0.01), 9.0), NOIR, 0.85)
    d = np.maximum(np.abs(z - 1.425) - 0.022, np.abs((x / 0.30) % 1 - 0.5) * 0.30 - 0.12)
    t.pose(np.where(ou, d, 9.0), BLANC_FR, 0.85)


def peindre_acier_use(etat, graine):
    """Lame ou godet : peinture partie, terre collée, métal poli au ras du sol."""
    def f(q, flou):
        t = Toile(len(q), LAME, flou)
        t.eclat(0.10 * bruit(q * (3, 0.8, 3), graine) + 0.07 * bruit(q * (30, 2.5, 30), graine + 1))
        rouiller(t, np.clip(0.9 * bruit(q * 2.3, graine + 2) + 0.4 * bruit(q * 9, graine + 3) - (0.25 if etat == 'neuve' else -0.25), 0, 0.75))
        k = np.clip((0.22 - q[:, 2]) / 0.16, 0, 1) * (0.75 if etat == 'neuve' else 0.15) * (0.7 + 0.3 * bruit(q * (4, 12, 4), graine + 4))
        t.c += (np.array((168, 168, 166), np.float32) / 255 - t.c) * np.clip(k, 0, 1)[:, None].astype(np.float32)
        k = np.clip(0.5 * bruit(q * 1.7, graine + 5) + 0.3 * bruit(q * 7, graine + 6) + 0.1, 0, 0.6)
        t.c += (BOUE.astype(np.float32) * 0.85 - t.c) * k[:, None].astype(np.float32)
        return t.c
    return f


def peindre_verre(etat, graine):
    """Glace d'une cabine, peinte en (u, v) depuis son bas."""
    def f(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), NOIR, flou)
        verre(t, np.full(len(q), -1.0), u, np.clip(v / 1.1, 0, 1), etat, graine)
        return t.c
    return f


def peindre_grille(q, flou):
    x, y, z = q.T
    t = Toile(len(q), NOIR * 0.7, flou)
    e = np.abs((z / 0.055) % 1 - 0.5) * 0.055
    t.pose(e - 0.010, SOMBRE * 1.5)
    t.pose(np.abs((y / 0.30) % 1 - 0.5) * 0.30 - 0.010, SOMBRE * 1.3)
    return t.c


def peindre_convoi(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), JAUNE * 1.05, flou)
    _, l = texte('CONVOI EXCEPTIONNEL', 0.115, ppm=700, flou=flou / 2)
    ecrire(t, 'CONVOI EXCEPTIONNEL', 0.115, u, v, -l / 2, 1.212, NOIR, flou=flou / 2, points=90)
    return t.c


def peindre_gabarit(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), np.array((206, 206, 200)) / 255, flou)
    t.pose(np.abs(((np.abs(u) + v) / 0.17) % 1 - 0.5) * 0.17 - 0.042, np.array((172, 32, 30)) / 255)
    return t.c


def rouillee(peintre, graine):
    def f(q, flou):
        t = Toile(len(q), NOIR, flou)
        t.c = np.asarray(peintre(q, flou), np.float32)
        rouiller(t, np.clip(0.55 + 0.6 * bruit(q * 5, graine), 0.1, 0.85))
        return t.c
    return f


def peintres_engin(couleur, etat, graine, roue, capot, poids):
    couleur, (r, rj, l, rm) = np.asarray(couleur, float), roue
    v = lambda c, k, d=None, b=0.7: vieux(np.asarray(c, float), etat, graine + k, d, b)
    p = {
        **communs(couleur, graine, r, l, rj, jante=couleur, rm=rm, rb=rm + 0.07, boulons=12), 'chenille': peindre_chenille, 'chenille-dedans': peindre_chenille,
        **sortes_communes(etat, graine),
        'tole': v(couleur, 1), 'capot': v(couleur, 1, capot), 'bras': v(couleur * 0.97, 2), 'contrepoids': v(couleur * 0.82, 3, poids), 'fleche': v(couleur, 4, dessin_fleche, 0.2),
        'jupe': v(couleur, 10, dessin_jupe), 'dent': gris(np.array((0.46, 0.46, 0.45)), graine + 75, 2.0), 'bois': gris(np.array((0.52, 0.42, 0.28)), graine + 76, 2.5),
        'cadre': v(SOMBRE * 0.8, 5), 'noir': v(SOMBRE, 6), 'acier': peindre_acier_use(etat, graine + 60), 'chrome': gris(np.array((0.76, 0.77, 0.78)), graine + 70),
        'verre': peindre_verre(etat, graine + 71), 'grille': peindre_grille, 'jaune': v(JAUNE, 7), 'convoi': peindre_convoi, 'gabarit': peindre_gabarit,
        'feu-orange': gris(np.array((0.82, 0.42, 0.10)), graine + 72), 'treuil': v(SOMBRE * 1.3, 8), 'cable': gris(ACIER * 0.8, graine + 73, 2.0),
        'moufle': v(np.array((176, 44, 36)) / 255, 9), 'plaque': gris(BLANC_FR, graine + 74), 'immat': peindre_immat('FT-371-GV', etat, graine + 77),
    }
    if etat != 'neuve':
        for k in ('chenille', 'chenille-dedans', 'chrome', 'jante', 'galva', 'essieu'):
            p[k] = rouillee(p[k], graine + 80)
    return p


# nom -> (construction, couleur, état de l'épave, roue : rayon, jante, largeur, moyeu, inclinaison de l'épave, dessins du
# capot et du contrepoids)
ENGINS = {
    'pelle-mecanique': (pelle, JAUNE_TP, 'brulee', (0.5, 0.3, 0.3, 0.1), 1.6,
                        dessin_capot(1.30, (-1.50, -0.62, 0.86), ((-2.16, -1.66, 1.42, 1.86), (-1.32, -0.80, 1.42, 1.86)), ((-1.40, 1.32), (-0.52, 1.32), (0.30, 1.32), (0.96, 1.32))), dessin_contrepoids(1.10, -2.30)),
    'chargeuse': (chargeuse, JAUNE_TP, 'abandonnee', (0.745, 0.36, 0.53, 0.16), 2.4,
                  dessin_capot(0.58, (-2.05,), ((-2.86, -2.22, 1.46, 1.86), (-1.86, -1.30, 1.66, 1.86)), ((-2.00, 1.40), (-0.86, 1.40))), dessin_contrepoids(0.98, -3.20)),
    'bulldozer': (bulldozer, JAUNE_TP, 'abandonnee', (0.5, 0.3, 0.3, 0.1), 2.0,
                  dessin_capot(0.45, (0.96,), ((0.18, 0.80, 1.28, 1.64), (1.12, 1.74, 1.28, 1.52)), ((0.90, 1.20), (1.86, 1.20))), None),
    'grue-mobile': (grue, ORANGE_TP, 'accidentee', (RG, RJG, LG, 0.15), 2.2,
                    dessin_capot(1.10, (-2.05, 2.44), ((1.80, 2.30, 1.80, 2.12), (2.58, 3.10, 1.80, 2.12), (-3.20, -2.30, 2.16, 2.52), (-1.80, -0.95, 2.16, 2.52)), ((-2.12, 2.06), (2.38, 1.74))), dessin_contrepoids(1.74, -4.70)),
}


def neuf(nom):
    def f():
        construire, couleur, _, roue_, _, capot, poids = ENGINS[nom]
        construire('neuve')
        return peintres_engin(couleur, 'neuve', 7000 + len(nom) * 41, roue_, capot, poids)
    return f


def carcasse(nom):
    def f():
        construire, couleur, etat, roue_, a, capot, poids = ENGINS[nom]
        construire(etat)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        deplacer(0, np.array([[1, 0, 0], [0, c, s], [0, -s, c]]), np.array((0, 0, -0.05)))
        return peintres_engin(couleur, etat, 7400 + len(nom) * 59, roue_, capot, poids)
    return f

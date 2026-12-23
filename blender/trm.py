# Camions TRM (E-01) : importé par terrestres.py. TRM 10000 bâché et camion-citerne, sur le même châssis
# 6 × 6 à cabine avancée. Cotes publiques, le reste approché (à vérifier).
from camions import L, R, RJ, YR, arriere, des_deux, garde_boue, peindre_chevron, reservoir, secours
from roulants import *

CAMO = lambda q: centre_europe(q, 2342, 1.15)
AV, AR = 3.22, (-1.45, -2.87)
PAROI = [(0.98, 1.20), (1.55, 1.24), (2.86, 1.13)]      # flanc de la cabine : (z, y)


def sections(l=1.86):
    """Cabine avancée, longue de `l` : la face avant est au milieu du pare-chocs, le toit bombé."""
    return [
        (4.62, [(1.06, 1.04), (1.14, 1.20), (1.14, 1.52), (1.10, 1.86), (0.0, 1.88)]),
        (4.56, [(1.17, 1.00), (1.22, 1.20), (1.22, 1.52), (1.19, 1.95), (0.0, 1.98)]),
        (4.36, [(1.19, 0.98), (1.24, 1.20), (1.24, 1.55), (1.12, 2.84), (0.0, 2.89)]),
        (4.12, [(1.19, 0.98), (1.24, 1.20), (1.24, 1.55), (1.12, 2.92), (0.0, 3.00)]),
        (4.62 - l + 0.08, [(1.19, 1.02), (1.24, 1.20), (1.24, 1.55), (1.12, 2.90), (0.0, 2.98)]),
        (4.62 - l, [(1.16, 1.04), (1.20, 1.22), (1.20, 1.55), (1.08, 2.84), (0.0, 2.92)]),
    ]


def details_cabine(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    cote = (x > 2.7) & (a > 1.05) & (z < 2.9)
    # Porte, trappe basse, gouttière ; nervures du toit et de la face arrière.
    t.trait(np.where(cote, poly(x, z, [(4.16, 1.62), (4.16, 1.95), (4.02, 2.80), (3.02, 2.80), (3.02, 1.30), (3.98, 1.30)]), 9.0), NOIR, 0.007, 0.75)
    t.trait(np.where(cote & (z < 1.3), x - 3.98, 9.0), NOIR, 0.006, 0.6)
    t.trait(np.where((x > 2.7) & (a > 1.0), z - 2.86, 9.0), NOIR, 0.008, 0.5)
    for b in (-0.62, 0.0, 0.62):
        t.trait(np.where((x > 2.95) & (x < 4.1) & (z > 2.88), np.abs(y - b) - 0.10, 9.0), NOIR, 0.010, 0.28)
    t.trait(np.where((x > 4.3) & (z > 1.8), z - 1.965, 9.0), NOIR, 0.007, 0.6)


def cabine():
    coque(sections(), [(AV, R + 0.07, 0.80)], sortes=('caisse', 'toit'), bouts=('caisse', 'caisse'), fond=0.60, plan='cabine')
    M = dict(miroir=True)
    f = face((4.10, 1.242, 1.55), (-1, 0, 0), (0, -0.12, 1.31))         # flanc haut, u vers l'arrière
    d = lambda p: f(np.asarray(p, float) + (0, 0, 0.004))
    plaque(d, [(0.06, 0.40), (0.98, 0.40), (0.98, 1.14), (0.19, 1.14), (0.06, 0.56)], 0.020, 'plastique', 'vitre', plan='vitre-porte', local=1,
           creux=(0.035, 0.012), **M)
    plaque(d, cadre(0.80, 0.98, 0.10, 0.17, 0.015), 0.022, 'plastique', plan='poignee', c=0.006, **M)
    for v in (0.02, 0.92):                                              # charnières
        for s, (p, q) in des_deux(d, (-0.02 + 0.10 * (v > 0.5), v, 0.01), (-0.02 + 0.10 * (v > 0.5), v + 0.10, 0.01)):
            barre(p, q, 0.016, 'plastique', 6)
    for s, (p, q) in des_deux(d, (1.14, 0.06, 0.0), (1.14, 0.94, 0.0)):  # montoir derrière la porte
        anse(p, q, 0.07, (0, s, 0), 0.013, 'plastique')
    # Marchepieds, sous la porte, devant la roue.
    for s in (1, -1):
        for z, y in ((0.86, 1.19), (0.52, 1.20)):
            pave(repere(), 4.06, 4.44, s * y - 0.10, s * y + 0.09, z - 0.02, z + 0.012, 'plastique', 'antiderapant', plan='marche', pas=(1, 1))
        for x in (4.08, 4.42):
            barre((x, s * 1.22, 1.02), (x, s * 1.22, 0.50), 0.013, 'plastique', 5)
        k = face((4.34, s * 1.243, 1.36), (-s, 0, 0), (0, 0, 1))
        plaque(k, rond(0.075, 14), 0.004, 'plastique', 'pastille', plan='pastille', local=0, c=0.001)
    # Pare-brise panoramique, essuie-glaces, pare-soleil.
    o, h = np.array((4.568, 0.0, 1.985)), np.array((4.368, 0.0, 2.835))
    l = float(np.linalg.norm(h - o))
    g = face(o, (0, 1, 0), h - o)
    plaque(g, [(-1.06, 0.03), (1.06, 0.03), (1.10, 0.12), (1.03, l - 0.06), (0.97, l), (-0.97, l), (-1.03, l - 0.06), (-1.10, 0.12)], 0.022, 'plastique', 'vitre',
           plan='pare-brise', local=0, creux=(0.045, 0.012), pas=(2, 1))
    for u0, u1 in ((-0.78, -0.10), (-0.05, 0.62)):
        m = ((u0 + u1) / 2, 0.36, 0.05)
        barre(g((u1, 0.02, 0.02)), g(m), 0.012, 'plastique', 5)
        barre(g((u0 + 0.12, 0.14, 0.034)), g((u1 - 0.06, 0.60, 0.034)), 0.013, 'plastique', 4)
    for s in (1, -1):
        retroviseur((4.36, s * 1.16, 2.62), s, 0.40, 0.20, ((0.14, 0.10, 0.02), (0.02, 0.16, -0.18)))
        barre((4.40, s * 1.20, 2.02), (4.50, s * 1.42, 2.28), 0.011, 'plastique', 5)
    # Trappe de toit, et son rail pour une arme.
    tourne((3.55, 0.0, 2.985), (0, 0, 1), [(0, 0.0), (0, 0.40), (0.035, 0.41), (0.06, 0.38), (0.065, 0.0)], 'toit', 20, 'trappe', (1, 2))
    for s in (1, -1):
        barre((3.22, s * 0.25, 3.03), (3.22, s * 0.25, 3.07), 0.03, 'plastique', 6)


def nez():
    """Calandre à lames, pare-chocs d'acier, optiques encastrées sous grille, crochets."""
    f = face((4.625, 0.0, 1.10), (0, 1, 0), (0, 0, 1))
    plaque(f, cadre(-1.00, 1.00, 0.02, 0.68, 0.04), 0.030, 'plastique', 'ouie', plan='calandre', creux=(0.035, 0.024), pas=(2, 1))
    for i in range(5):                          # lames horizontales
        v = 0.115 + 0.118 * i
        p, q = f((-0.955, v, 0.012)), f((0.955, v, 0.012))
        poutre(p, q, 0.055, 0.046, 'plastique', pas=(1, 1), plan='lame')
    plaque(lambda p: f(np.asarray(p, float) + (0, 0.35, 0.040)), cadre(-0.17, 0.17, -0.05, 0.05, 0.012), 0.012, 'caisse', plan='ecusson')
    plaque(lambda p: f(np.asarray(p, float) + (0.76, 0.50, 0.040)), rond(0.10, 16), 0.008, 'plastique', 'tactique', plan='tactique', local=0, c=0.002)
    P = [(4.46, -1.23), (4.70, -1.23), (4.82, -1.06), (4.82, 1.06), (4.70, 1.23), (4.46, 1.23)]
    loft([(0.60, [(x - 0.03, y) for x, y in P]), (0.66, P), (0.98, P), (1.02, [(x - 0.03, y * 0.99) for x, y in P])], 'caisse', 'caisse', 'passage',
         plan='pare-chocs')
    h = face((4.822, 0.0, 0.66), (0, 1, 0), (0, 0, 1))
    for s in (1, -1):
        k = lambda p, s=s: h(np.asarray(p, float) + (s * 0.80, 0.16, 0))
        plaque(k, cadre(-0.20, 0.20, -0.115, 0.115, 0.02), 0.012, 'plastique', 'ouie', plan='boite-phare', local=0, creux=(0.014, 0.009))
        for e, r, c in ((0.075 * s, 0.082, 'optique'), (-0.095 * s, 0.050, 'feu-orange')):
            plaque(lambda p, e=e, k=k: k(np.asarray(p, float) + (e, 0, 0.004)), rond(r, 14), 0.014, 'plastique', c, plan='phare-' + c, local=0, c=0.002)
        for u in (-0.15, -0.05, 0.05, 0.15):    # grille de protection
            tuyau([k((u, -0.12, 0.0)), k((u, -0.10, 0.05)), k((u, 0.10, 0.05)), k((u, 0.12, 0.0))], 0.006, 'plastique', 4, plan='tube-plastique')
        manille(np.array((4.81, s * 0.46, 0.80)), (1, 0, 0), 0.07)
        plaque(lambda p, s=s: h(np.asarray(p, float) + (s * 0.46, 0.16, 0)), cadre(-0.07, 0.07, -0.09, 0.09, 0.02), 0.012, 'chassis', plan='chape')
        plaque(face((4.60, s * 1.232, 0.82), (-s, 0, 0), (0, 0, 1)), cadre(-0.05, 0.05, -0.03, 0.03), 0.012, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)
    immatriculation(lambda p: h(np.asarray(p, float) + (0.0, 0.17, 0.004)), 0.055, 0.24)


def chassis(x0=-4.62):
    """Longerons, trois essieux, réservoirs, batteries, roue de secours et échappement derrière la cabine."""
    for s in (1, -1):
        pave(repere(), x0, 4.50, s * 0.42 - 0.045, s * 0.42 + 0.045, 0.93, 1.22, 'chassis', 'chassis', 'chassis', plan='longeron', pas=(1, 1))
    for x in (x0 + 0.1, -2.16, -0.4, 1.0, 2.3):
        pave(repere(), x - 0.06, x + 0.06, -0.38, 0.38, 0.95, 1.18, 'chassis', 'chassis', 'chassis', plan='traverse')
    pave(repere(), 2.5, 4.3, -0.34, 0.34, 0.70, 1.05, 'passage', 'passage', 'passage', plan='moteur', pas=(1, 1))
    barre((-2.87, 0, 0.70), (2.6, 0, 0.78), 0.05, 'essieu', 8, (0, 2))
    for x in (AV, *AR):
        train(x, YR, R, L, RJ, rm=0.13, moyeu=0.08, creux=0.06 if x > 0 else 0.12)
    for s in (1, -1):                           # ressorts : balancier à l'arrière, lames à l'avant
        tuyau([(-2.16 + u, s * 0.56, 0.70 + 0.22 * (1 - (abs(u) / 0.80) ** 2)) for u in (-0.80, -0.4, 0, 0.4, 0.80)], 0.055, 'essieu', 6, plan='lames')
        tuyau([(AV + u, s * 0.52, 0.80 + 0.14 * (abs(u) / 0.62) ** 2) for u in (-0.62, -0.3, 0, 0.3, 0.62)], 0.045, 'essieu', 6, plan='lames')
        reservoir(-0.35 if s > 0 else 0.45, 1.25, s * 0.86, 0.90, 0.56, 0.50)
        tourne((0.98, s * 0.86, 1.15), (0, 0, 1), [(0, 0.0), (0, 0.06), (0.04, 0.06), (0.04, 0.0)], 'plastique', 10, 'bouchon')
    pave(repere(), -0.35, 0.36, -1.12, -0.62, 0.66, 1.12, 'chassis', 'chassis', 'chassis', plan='batteries', pas=(1, 1))
    plaque(face((0.0, -1.122, 0.89), (1, 0, 0), (0, 0, 1)), cadre(-0.30, 0.30, -0.18, 0.18, 0.02), 0.010, 'chassis', plan='porte-batteries')
    pave(repere(), 1.62, 2.30, -1.12, -0.62, 0.70, 1.10, 'chassis', 'chassis', 'chassis', plan='coffre', pas=(1, 1))
    for x, a0, a1 in ((AR[0], 4, 172), (AR[1], 8, 176)):
        garde_boue(x, a0, a1)
    tuyau([(2.52, -1.02, 1.10), (2.52, -1.02, 2.55), (2.46, -1.02, 2.74), (2.34, -1.06, 2.82)], 0.060, 'echappement', 9, plan='echappement', pas=(1, 2))
    tourne((2.50, 0.98, 1.30), (0, 0, 1), [(0, 0.0), (0, 0.15), (0.95, 0.15), (0.98, 0.11), (1.25, 0.11), (1.27, 0.17), (1.38, 0.17), (1.42, 0.10), (1.42, 0.0)],
           'plastique', 14, 'filtre', (3, 3))
    secours((2.42, -0.10, 1.95))
    barre((2.42, -0.10, 2.62), (2.42, -0.10, 2.86), 0.035, 'chassis', 6)      # potence de la roue de secours
    poutre((2.42, -0.72, 2.88), (2.42, 0.62, 2.88), 0.08, 0.08, 'chassis', plan='potence')
    for y in (-0.70, 0.60):
        poutre((2.42, y, 1.20), (2.42, y, 2.90), 0.07, 0.07, 'chassis', haut=(1, 0, 0), plan='montant-potence')
    arriere(x0 - 0.12, AR[1])


# ---------------------------------------------------------------------------
# Plateau bâché.


def contour_bache(l, z0, z1, creux=0.0):
    """Demi-tour d'arceau, de bâbord à tribord : flancs droits, épaules rondes, dessus un peu bombé."""
    P = [(l, z0), (l, z0 + 0.35 * (z1 - z0)), (l, z0 + 0.72 * (z1 - z0))]
    r = 0.20
    P += [(l - r + r * math.cos(b), z1 - 0.10 - r + r * math.sin(b)) for b in np.radians((8, 35, 62, 86))]
    P += [(l * 0.45, z1 - 0.03)]
    P = np.array(P + [(0.0, z1)] + [(-y, z) for y, z in P[::-1]])
    c = np.array((0.0, (z0 + z1) / 2))
    return c + (P - c) * (1 - creux * np.array([0.2, 0.9, 0.9, 0.5, 0.2, 0.3, 0.8, 1.2, 1.4, 1.2, 0.8, 0.3, 0.2, 0.5, 0.9, 0.9, 0.2]))[:, None]


def plateau_bache(x0, x1, z=1.50, haut=3.34, ridelle=0.62, arceaux=6, l=1.22):
    """Plateau à ridelles sous une bâche tendue sur ses arceaux ; rideau arrière lacé."""
    pave(repere(), x0, x1, -l, l, z - 0.12, z, 'plateau', 'plancher', 'passage', plan='plancher', pas=(1, 1))
    for x in np.linspace(x0 + 0.35, x1 - 0.35, 7):
        pave(repere(), x - 0.05, x + 0.05, -l + 0.06, l - 0.06, z - 0.26, z - 0.12, 'chassis', 'chassis', 'chassis', plan='longrine')
    n = max(2, round((x1 - x0) / 2.1))
    pan = (x1 - x0) / n
    for s in (1, -1):                           # ridelles : panneaux nervurés, charnières, verrous
        for i in range(n):
            f = face((x0 + pan * (i + 0.5), s * (l - 0.02), z - 0.02), (-s, 0, 0), (0, 0, 1))
            plaque(f, cadre(-pan / 2 + 0.03, pan / 2 - 0.03, 0.0, ridelle), 0.030, 'plateau', plan='ridelle', pas=(2, 1))
            for v in (0.10, 0.31, 0.52):
                plaque(lambda p, f=f, v=v: f(np.asarray(p, float) + (0, v * ridelle / 0.62, 0.028)), cadre(-pan / 2 + 0.10, pan / 2 - 0.10, -0.045, 0.045, 0.012), 0.018,
                       'plateau', plan='nervure', c=0.012)
            for u in (-pan / 2 + 0.35, pan / 2 - 0.35):
                barre(f((u, 0.0, 0.03)), f((u, 0.10, 0.03)), 0.022, 'plastique', 6)
        for i in range(n + 1):
            x = min(max(x0 + pan * i, x0 + 0.045), x1 - 0.045)
            pave(repere(), x - 0.045, x + 0.045, s * (l - 0.01) - 0.045, s * (l - 0.01) + 0.045, z - 0.12, z + ridelle + 0.04, 'chassis', 'chassis', plan='ranchet', pas=(1, 1))
    f = face((x0 + 0.01, 0.0, z - 0.02), (0, -1, 0), (0, 0, 1))      # hayon
    plaque(f, cadre(-l + 0.06, l - 0.06, 0.0, ridelle), 0.030, 'plateau', plan='hayon', pas=(2, 1))
    for u in (-0.72, 0.0, 0.72):
        plaque(lambda p, u=u: f(np.asarray(p, float) + (u, ridelle / 2, 0.028)), cadre(-0.30, 0.30, -0.22, 0.22, 0.03), 0.014, 'plateau', plan='nervure-hayon')
    g = face((x1 - 0.01, 0.0, z - 0.02), (0, 1, 0), (0, 0, 1))      # panneau avant
    plaque(g, cadre(-l + 0.06, l - 0.06, 0.0, ridelle + 0.30), 0.030, 'plateau', plan='tete', pas=(2, 1))
    for u in (-0.36, 0.36):                     # échelons
        anse(f((u - 0.14, 0.16, 0.04)), f((u + 0.14, 0.16, 0.04)), 0.06, (-1, 0, 0), 0.012, 'plastique')
    # Bâche : tendue aux arceaux, creusée entre deux.
    zb, m = z + ridelle - 0.10, 4 * (arceaux - 1) + 1
    X = np.linspace(x0 + 0.04, x1 - 0.04, m)
    A = np.array([[(x, a, b) for a, b in contour_bache(l + 0.035, zb, haut, 0.030 * math.sin(math.pi * (i % 4) / 4))] for i, x in enumerate(X)])
    s = cumul(np.linalg.norm(np.diff(A[0], axis=0), axis=1))
    c = np.stack([X * 0 + X.mean(), 0 * X, 0 * X + (zb + haut) / 2 - 0.3], 1) + np.stack([(X - X.mean()) * 0.98, 0 * X, 0 * X], 1)
    q = np.stack(np.broadcast_arrays(X[:, None], s[None] - s[-1] / 2, zb), 2)
    nappe(A, np.stack(np.broadcast_arrays(X[:, None] - X[0], s[None]), 2), 'bache', 'bache', c, (4, 2), q=q, lisse=True)
    for k, sens in ((0, -1), (-1, 1)):          # rideaux avant et arrière
        B = A[k]
        P = np.stack([B[:9], B[:8:-1][:8].tolist() + [B[8].tolist()]])
        P = np.stack([P[0], (P[0] + P[1]) / 2, P[1]])
        P[1][:, 0] += sens * 0.012
        nappe(P, P[..., 1:], f'rideau{k}', 'rideau', (sens, 0, 0), (2, 2), q=P * (0, 1, 1) + (float(sens), 0, 0))
    for sx in (1, -1):                          # sandow du bas, crochets
        W = np.linspace(x0 + 0.08, x1 - 0.08, 31)
        tuyau([(x, sx * (l + 0.058), zb + (0.10 if i % 2 else 0.02)) for i, x in enumerate(W)], 0.007, 'corde', 4, plan='corde')


def peindre_bache(camo, graine, x, arceaux):
    """Toile enduite camouflée : arceaux qui marquent, coutures, plis en travers, crasse du bas. `x` : bouts de la bâche."""
    A = np.linspace(x[0] + 0.04, x[1] - 0.04, arceaux)

    def f(q, flou):
        u, w, z = q.T
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = camo(np.stack([u, w * 0.8, np.abs(w) * 0.3], 1)).astype(np.float32)
        t.c += (np.array((126, 122, 102), np.float32) / 255 - t.c) * 0.13
        p = np.stack([u, w, 0 * u], 1)
        d = np.abs(u[:, None] - A[None]).min(1)
        t.eclat(0.12 * np.exp(-(d / 0.05) ** 2) - 0.10 * np.exp(-((d - 0.12) / 0.07) ** 2))
        t.eclat(0.10 * bruit(p * (5.0, 0.9, 1), graine) * np.clip(np.abs(w) - 0.9, 0, 1) + 0.05 * bruit(p * 7.0, graine + 1) + 0.03 * bruit(p * 38.0, graine + 2))
        for b in (A[1], A[-2]):
            t.trait(np.abs(u - b) - 0.03, NOIR, 0.003, 0.45)
        t.trait(np.abs(w) - 1.14, NOIR, 0.004, 0.35)
        bas = w.max() - np.abs(w)
        t.trait(bas - 0.06, NOIR, 0.004, 0.5)
        k = np.modf((u + 50) / 0.45)[0] - 0.5       # œillets
        t.pose(np.hypot(k * 0.45, bas - 0.035) - 0.012, METAL)
        k = np.clip(0.5 - bas / 0.9 + 0.35 * bruit(p * 2.6, graine + 3), 0, 0.5)
        t.c += (BOUE.astype(np.float32) * 0.9 - t.c) * k[:, None].astype(np.float32)
        return t.c
    return f


def peindre_rideau(camo, graine):
    """Rideau d'un bout de la bâche : deux pans lacés au milieu, sangles."""
    def f(q, flou):
        s, y, z = q.T
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = camo(np.stack([s * 5.0, y, z], 1)).astype(np.float32)
        t.c += (np.array((126, 122, 102), np.float32) / 255 - t.c) * 0.13
        p = np.stack([y, z, s * 3], 1)
        t.eclat(0.13 * bruit(p * (4.5, 0.7, 1), graine) + 0.05 * bruit(p * 7.0, graine + 1) + 0.03 * bruit(p * 38.0, graine + 2))
        t.eclat(-0.22 * np.exp(-(y / 0.03) ** 2))
        t.trait(y, NOIR, 0.005, 0.9)
        k = np.abs(np.modf((z + 0.0) / 0.16)[0] - 0.5) * 0.16
        t.trait(np.where(np.abs(y) < 0.06, np.abs(k - 0.06 + np.abs(y) * 0.5), 9.0), np.array((176, 166, 130)) / 255, 0.004, 0.9)
        for b in (-0.62, 0.62):
            t.pose(np.abs(y - b) - 0.022, VERT_CE * 0.55, 0.9)
        return t.c
    return f


# ---------------------------------------------------------------------------
# Citerne.


X_CUVE = (-4.42, 1.92)
Z_CUVE, B_CUVE, H_CUVE = 2.24, 1.20, 0.76


def section_cuve(x, a, k=1.0):
    x0, x1 = X_CUVE
    e = min(x - x0, x1 - x)
    k = k * (math.sqrt(max(1 - (1 - min(e / 0.26, 1.0)) ** 2, 0.0)) if e < 0.26 else 1.0)
    return (x, B_CUVE * k * sp(math.cos(a), 2.7), Z_CUVE + H_CUVE * k * sp(math.sin(a), 2.7))


def cuve():
    """Cuve ovale à fonds bombés, passerelle, trous d'homme, armoires de pompe et de flexibles, échelle."""
    x0, x1 = X_CUVE
    X = [x0, x0 + 0.015, x0 + 0.06, x0 + 0.14, x0 + 0.26, *np.linspace(x0 + 1.2, x1 - 1.2, 5), x1 - 0.26, x1 - 0.14, x1 - 0.06, x1 - 0.015, x1]
    a = np.linspace(-math.pi / 2, 1.5 * math.pi, 33)
    A = np.array([[section_cuve(x, b) for b in a] for x in X])
    c = np.stack([np.clip(X, x0 + 0.5, x1 - 0.5), 0 * np.array(X), np.full(len(X), Z_CUVE)], 1)
    s = cumul(np.linalg.norm(np.diff(A[7], axis=0), axis=1))
    u = cumul(np.linalg.norm(np.diff(A, axis=0), axis=2).max(1))
    nappe(A, np.stack(np.broadcast_arrays(u[:, None], s[None]), 2), 'cuve', 'cuve', c, (2, 4), lisse=True)
    for x in (x0 + 0.26, x0 + 2.2, x0 + 4.14, x1 - 0.26):       # frettes
        P = np.array([[np.array(section_cuve(x, b)) * (1, 1.012, 1) + (d, 0, 0.010 * np.sign(round(math.sin(b), 6))) for b in a] for d in (-0.045, 0.045)])
        nappe(P, np.stack(np.broadcast_arrays(np.array([[0.0], [0.09]]), s[None]), 2), 'frette', 'chassis', np.array([(x, 0, Z_CUVE)] * 2), (0, 0), lisse=True)
    z = Z_CUVE + H_CUVE - 0.01
    pave(repere((0, 0, z)), x0 + 0.55, x1 - 0.55, -0.46, 0.46, 0.0, 0.05, 'chassis', 'antiderapant', plan='passerelle', pas=(1, 1))
    for x in (x0 + 1.3, x0 + 3.2, x0 + 5.0):
        tourne((x, 0, z + 0.04), (0, 0, 1), [(0, 0.27), (0.09, 0.27), (0.09, 0.31), (0.12, 0.31), (0.15, 0.20), (0.16, 0.0)], 'cuve-acc', 16, 'trou-homme', (1, 2))
        barre((x - 0.28, 0.0, z + 0.19), (x + 0.28, 0.0, z + 0.19), 0.016, 'plastique', 5)
        for b in np.radians((45, 135, 225, 315)):
            tourne((x + 0.29 * math.cos(b), 0.29 * math.sin(b), z + 0.15), (0, 0, 1), [(0, 0.022), (0.04, 0.022), (0.04, 0.0)], 'galva', 6, 'ecrou')
    for s_ in (1, -1):                          # garde-corps rabattu
        barre((x0 + 0.55, s_ * 0.48, z + 0.15), (x1 - 0.55, s_ * 0.48, z + 0.15), 0.016, 'galva', 5, (1, 2))
        for x in np.linspace(x0 + 0.6, x1 - 0.6, 5):
            barre((x, s_ * 0.48, z + 0.04), (x, s_ * 0.48, z + 0.15), 0.013, 'galva', 4)
    for x in (x0 + 0.9, x0 + 2.9, x1 - 0.7):    # berceaux
        pave(repere((x, 0, 1.20)), -0.10, 0.10, -0.86, 0.86, 0.0, 0.42, 'chassis', plan='berceau')
    for y in (0.34, 0.72):                      # échelle arrière, à bâbord
        barre((x0 - 0.12, y, 0.98), (x0 - 0.06, y, 2.72), 0.019, 'galva', 5)
        barre((x0 - 0.06, y, 2.72), (x0 + 0.50, y * 0.9, z + 0.10), 0.019, 'galva', 5)
    for z_ in np.arange(1.12, 2.72, 0.27):
        barre((x0 - 0.10, 0.34, z_), (x0 - 0.10, 0.72, z_), 0.014, 'galva', 5)
    # Marchepied et coffres des deux côtés : pompe à bâbord, flexibles à tribord.
    for s_ in (1, -1):
        for x, l in ((-0.36, 1.30), (1.26, 0.86)):
            pave(repere((x, s_ * 1.00, 1.16)), -l / 2, l / 2, -0.20, 0.22, 0.0, 0.46, 'caisse', 'caisse', 'caisse', plan=f'armoire{l}', pas=(1, 1))
            f = face((x, s_ * 1.222, 1.39), (-s_, 0, 0), (0, 0, 1))
            plaque(f, cadre(-l / 2 + 0.03, l / 2 - 0.03, -0.20, 0.20, 0.02), 0.014, 'caisse', plan=f'porte-armoire{l}')
            for u in (-l / 2 + 0.12, l / 2 - 0.12):
                barre(f((u, -0.10, 0.02)), f((u, 0.02, 0.02)), 0.014, 'plastique', 5)
        for x in (-1.86, 0.62):
            tourne((x, s_ * 1.10, 0.90), (1, 0, 0), [(0, 0.0), (0, 0.05), (0.03, 0.075), (0.46, 0.075), (0.50, 0.03), (0.56, 0.03), (0.56, 0.0)], 'rouge', 12, 'extincteur',
                   (1, 2))
        tuyau([(-0.36, s_ * 0.70, 1.20), (-0.36, s_ * 0.70, 0.92), (-0.62, s_ * 0.72, 0.84), (-1.0, s_ * 0.70, 0.86)], 0.05, 'galva', 8, plan='tube-galva-gros')
    # Coffre arrière : pompe, enrouleur, manomètres, vannes ; volet relevé.
    pave(repere((x0 - 0.02, -0.46, 1.16)), -0.22, 0.20, -0.52, 0.52, 0.0, 0.72, 'caisse', 'caisse', 'caisse', plan='coffre-pompe', pas=(1, 1))
    f = face((x0 - 0.242, -0.46, 1.52), (0, -1, 0), (0, 0, 1))
    plaque(f, cadre(-0.47, 0.47, -0.31, 0.31, 0.02), 0.014, 'caisse', 'pompe', plan='pompe', local=0, creux=(0.03, 0.05))
    for u in (-0.22, 0.02):
        o = f((u, -0.17, -0.02))
        tourne(o, (-1, 0, 0), [(0, 0.0), (0, 0.06), (0.10, 0.06), (0.10, 0.075), (0.13, 0.075), (0.13, 0.0)], 'laiton', 12, 'raccord')
    k = face((x0 - 0.13, 0.0, 2.42), (0, -1, 0), (0, 0, 1))
    plaque(k, cadre(-0.20, 0.20, -0.15, 0.15), 0.01, 'plastique', 'adr', plan='adr', local=0, c=0.002)
    plaque(lambda p: k(np.asarray(p, float) + (0.62, -0.02, 0)), [(0.0, -0.21), (0.21, 0.0), (0.0, 0.21), (-0.21, 0.0)], 0.008, 'plastique', 'losange', plan='losange', local=0,
           c=0.002)
    barre((x0 + 0.12, 0, 2.30), (x0 - 0.13, 0, 2.42), 0.03, 'chassis', 5)
    barre((x0 + 0.12, -0.62, 2.30), (x0 - 0.13, -0.62, 2.42), 0.03, 'chassis', 5)


def peindre_pompe(q, flou):
    """Tableau de la pompe : fond d'aluminium, cadrans, manettes, étiquettes."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((150, 152, 148)) / 255, flou)
    t.eclat(0.06 * bruit(q * (3, 40, 1), 2361) + 0.05 * bruit(q * 12, 2362))
    for a in (-0.30, -0.10, 0.10):
        d = np.hypot(u - a, v - 0.17)
        t.pose(d - 0.062, NOIR); t.pose(d - 0.052, BLANC_FR)
        t.trait(np.where((v > 0.17) & (d < 0.045), (u - a) - (v - 0.17) * (a * 3), 9.0), NOIR, 0.003, 1.0)
    for a in np.arange(-0.34, 0.4, 0.17):
        t.pose(np.hypot(u - a, v - 0.03) - 0.020, ROUGE_FR if a < 0 else NOIR)
        t.pose(boite(u, v, a - 0.05, a + 0.05, -0.045, -0.022), BLANC_FR, 0.8)
    t.pose(boite(u, v, 0.22, 0.38, 0.11, 0.24), JAUNE)
    k = np.clip(0.3 - (v + 0.3) * 0.9 + 0.4 * bruit(q * 6, 2363), 0, 0.55)
    t.c += (BOUE.astype(np.float32) * 0.6 - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_losange(q, flou):
    """Losange du liquide inflammable : flamme blanche sur rouge."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((190, 30, 30)) / 255, flou)
    t.trait((np.abs(u) + np.abs(v)) * 0.7071 - 0.130, BLANC_FR, 0.004, 0.95)
    t.pose(poly(u, v, [(-0.05, -0.02), (0.05, -0.02), (0.055, 0.03), (0.02, 0.06), (0.01, 0.12), (-0.025, 0.07), (-0.05, 0.04)]), BLANC_FR)
    _, l = texte('3', 0.05, ppm=700, flou=flou / 2)
    ecrire(t, '3', 0.05, u, v, -l / 2, -0.125, BLANC_FR, flou=flou / 2)
    return t.c


def peindre_adr(q, flou):
    """Plaque orange : carburant de l'armée (30 / 1202)."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((226, 112, 28)) / 255, flou)
    for c, z in (('30', 0.072), ('1202', -0.072)):
        _, l = texte(c, 0.095, ppm=500, flou=flou / 2)
        ecrire(t, c, 0.095, u, v, -l / 2, z - 0.048, NOIR, flou=flou / 2)
    t.trait(v, NOIR, 0.007, 0.95)
    t.trait(boite(u, v, -0.19, 0.19, -0.14, 0.14), NOIR, 0.007, 0.95)
    return t.c


def details_cuve(t, q, flou):
    x, y, z = q.T
    for b in (X_CUVE[0] + 1.24, X_CUVE[0] + 3.18, X_CUVE[1] - 1.2):
        t.trait(x - b, NOIR, 0.005, 0.4)
    cote = (np.abs(y) > 0.8) * 1.0
    _, l = texte('GAZOLE F-54', 0.16, ppm=500, flou=flou / 2)
    a = np.where(y > 0, -x, x)                  # lu vers l'avant à tribord, vers l'arrière à bâbord
    ecrire(t, 'GAZOLE F-54', 0.16, a, z, np.where(y > 0, 0.45, -1.4) - l / 2, 2.42, BLANC_FR * 0.92, cote, flou=flou / 2)
    ecrire(t, 'DEFENSE DE FUMER', 0.085, a, z, np.where(y > 0, 1.9, -3.4) - 0.0, 2.02, ROUGE_FR, cote, flou=flou / 2)
    for b in (-0.55, 1.05):                     # coulures sous les trous d'homme
        k = np.exp(-((x - b) / 0.18) ** 2) * np.clip((z - 2.0) / 0.9, 0, 1) * (0.5 + 0.5 * bruit(q * (9, 1, 1), 2364))
        t.eclat(-0.35 * np.clip(k, 0, 1))


def peintres(graine, numero, classe):
    c = peindre_caisse(CAMO, graine, details_cabine, boue=(0.6, 1.5))
    P = communs(CAMO, graine + 10, R, L, RJ, numero, jante=VERT_CE * 0.9, boulons=10, rb=0.17, trous=0, rm=0.13)
    P.update({
        'caisse': c, 'toit': c, 'chassis': peindre_caisse(VERT_CE * 0.88, graine + 1, boue=(0.7, 1.6)), 'chevron': peindre_chevron,
        'pastille': pastille(classe, 0.075), 'optique': peindre_optique(0.082), 'ouie': gris(NOIR * 0.7, graine + 2, 2.0),
        'antiderapant': gris(NOIR * 1.4, graine + 3, 3.0), 'echappement': gris(ROUILLE * 0.6, graine + 4, 3.0), 'jaune': gris(JAUNE * 0.95, graine + 5, 1.6),
        'tactique': tactique('L', '3'),
    })
    return P


def tactique(haut, bas):
    """Marque tactique ronde : unité au-dessus, compagnie au-dessous."""
    def f(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), VERT_CE * 0.7, flou)
        t.trait(np.hypot(u, v) - 0.085, BLANC_FR, 0.005, 0.9)
        for c, z in ((haut, 0.014), (bas, -0.058)):
            _, l = texte(c, 0.045, ppm=900, flou=flou / 2)
            ecrire(t, c, 0.045, u, v, -l / 2, z, BLANC_FR, flou=flou / 2)
        return t.c
    return f


def trm_10000():
    x = (-4.60, 1.98)
    chassis(); cabine(); nez(); plateau_bache(*x)
    antenne((2.92, 1.00, 2.86), 1.9)
    P = peintres(2380, '6893 0147', '22')
    P.update({'plateau': peindre_caisse(CAMO, 2391, boue=(1.0, 1.9)), 'plancher': gris(np.array((92, 78, 58)) / 255, 2392, 3.0),
              'bache': peindre_bache(CAMO, 2393, x, 6), 'rideau': peindre_rideau(CAMO, 2396), 'corde': gris(np.array((150, 140, 108)) / 255, 2399, 2.0)})
    return P, ()


def camion_citerne():
    chassis(); cabine(); nez(); cuve()
    antenne((2.92, 1.00, 2.86), 1.9)
    P = peintres(2410, '6894 0322', '24')
    c = peindre_caisse(CAMO, 2421, details_cuve, boue=(0.8, 1.9))
    P.update({'cuve': c, 'cuve-acc': gris(VERT_CE * 0.9, 2422, 2.0), 'rouge': gris(np.array((158, 30, 26)) / 255, 2423, 1.6), 'pompe': peindre_pompe,
              'laiton': gris(np.array((158, 128, 70)) / 255, 2424, 1.8), 'adr': peindre_adr, 'losange': peindre_losange})
    return P, ()

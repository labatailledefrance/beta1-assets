# Incinérateur de campagne à rideau d'air (CONSTRUCTIONS.md, site d'incinération) : importé par constructions.py.
# Chambre ouverte en haut, parois de béton réfractaire dans une ossature d'acier, sur patins ; un moteur diesel et
# sa soufflante alimentent un collecteur dont les buses rabattent la fumée dans le feu. Emprise de 8 m sur 4 m.
from roulants import *

X0, X1 = -3.86, 1.94                            # chambre
Y, E = 1.80, 0.17                               # demi-largeur hors tout, épaisseur des parois
Z0, Z1 = 0.30, 2.12
ZC, RC = 2.31, 0.165                            # collecteur
BETON = np.array((176, 166, 148)) / 255


def chambre():
    # Patins, traverses, fourreaux de levage.
    for s in (1, -1):
        L = [(0.0, [(-3.80, s * 1.45 - 0.09), (3.80, s * 1.45 - 0.09), (3.80, s * 1.45 + 0.09), (-3.80, s * 1.45 + 0.09)]),
             (0.10, [(-3.98, s * 1.45 - 0.09), (3.98, s * 1.45 - 0.09), (3.98, s * 1.45 + 0.09), (-3.98, s * 1.45 + 0.09)]),
             (0.26, [(-3.98, s * 1.45 - 0.09), (3.98, s * 1.45 - 0.09), (3.98, s * 1.45 + 0.09), (-3.98, s * 1.45 + 0.09)])]
        loft(L, 'acier', 'acier', None, plan='patin')
        for x in (3.86, -3.86):
            anse((x, s * 1.45 - 0.06, 0.26), (x, s * 1.45 + 0.06, 0.26), 0.10, (0, 0, 1), 0.018, 'acier')
        for x in (-1.9, 0.2):
            plaque(face((x, s * 1.542, 0.14), (-s, 0, 0), (0, 0, 1)), cadre(-0.17, 0.17, -0.07, 0.07), 0.008, 'suie', 'suie', plan='fourreau', c=0.001)
    pave(repere(), X0, X1, -Y, Y, 0.18, Z0, 'acier', 'sole', 'acier', plan='fond', pas=(1, 1))
    # Parois : dalles réfractaires entre des poteaux d'acier.
    n = 4
    x = np.linspace(X0, X1, n + 1)
    for s in (1, -1):
        f = face((0.0, s * (Y - 0.05), 0.0), (-s, 0, 0), (0, 0, 1))
        for i in range(n):
            a, b = sorted((-s * x[i], -s * x[i + 1]))
            plaque(f, cadre(a + 0.05, b - 0.05, Z0 + 0.10, Z1 - 0.10), 0.012, 'beton', plan=f'dalle{s}{i}', pas=(1, 1))
        for v in x:                             # poteaux en H
            pave(repere(), v - 0.05, v + 0.05, s * Y - (0.10 if s > 0 else 0.0), s * Y + (0.0 if s > 0 else 0.10), Z0, Z1, 'acier', 'acier', plan='poteau',
                 pas=(1, 1))
        for z0, z1 in ((Z0 - 0.01, Z0 + 0.10), (Z1 - 0.10, Z1 + 0.012)):
            y0, y1 = sorted((s * (Y - 0.10), s * (Y + 0.012)))
            pave(repere(), X0 - 0.06, X1 + 0.06, y0, y1, z0, z1, 'acier', 'acier', 'acier', plan='lisse', pas=(1, 1))
        for v in np.linspace(X0 + 0.25, X1 - 0.25, 13):
            plaque(f, rond(0.018, 6, -s * v, Z1 - 0.05), 0.075, 'boulon', plan='boulon')
        # Face intérieure et chant du haut.
        g = face((0.0, s * (Y - E), 0.0), (s, 0, 0), (0, 0, 1))
        nappe([[g((u, z, 0)) for u in (s * X0, s * (X0 + X1) / 2, s * X1)] for z in (Z0, 1.2, Z1)],
              [[(u, z) for u in (0, 2.9, 5.8)] for z in (0, 0.9, 1.82)], f'dedans{s}', 'dedans', (0, -s, 0), (1, 1))
        nappe([[(u, s * (Y - E), Z1 + 0.003) for u in (X0, X1)], [(u, s * (Y - 0.09), Z1 + 0.003) for u in (X0, X1)]], [[(0, 0), (5.8, 0)], [(0, 0.09), (5.8, 0.09)]],
              'chant', 'dedans', (0, 0, 1), (1, 1))
    # Bout avant, contre la soufflante.
    pave(repere(), X1 - 0.02, X1 + 0.05, -Y + 0.10, Y - 0.10, Z0, Z1, 'acier', 'acier', plan='bout', pas=(1, 1))
    f = face((X1 + 0.05, 0.0, 0.0), (0, 1, 0), (0, 0, 1))
    for u in (-1.13, 0.0, 1.13):
        plaque(f, cadre(u - 0.50, u + 0.50, Z0 + 0.12, Z1 - 0.12), 0.012, 'beton', plan=f'bout{u:.0f}')
    g = face((X1 - E, 0.0, 0.0), (0, -1, 0), (0, 0, 1))
    nappe([[g((u, z, 0)) for u in (-Y + E, Y - E)] for z in (Z0, Z1)], [[(u, z) for u in (0, 3.26)] for z in (0, 1.82)], 'dedans-bout', 'dedans', (-1, 0, 0), (1, 1))
    nappe([[(X1 - E, y, Z1 + 0.003) for y in (-Y + E, Y - E)], [(X1 - 0.02, y, Z1 + 0.003) for y in (-Y + E, Y - E)]],
          [[(0, 0), (3.26, 0)], [(0, 0.15), (3.26, 0.15)]], 'chant-bout', 'dedans', (0, 0, 1), (1, 1))


def portes():
    """Deux vantaux à l'arrière : dalles, cadre, pentures, barres de verrouillage."""
    f = face((X0 - 0.03, 0.0, 0.0), (0, -1, 0), (0, 0, 1))
    g = face((X0 + E, 0.0, 0.0), (0, 1, 0), (0, 0, 1))
    nappe([[g((u, z, 0)) for u in (-Y + E, Y - E)] for z in (Z0, Z1)], [[(u, z) for u in (0, 3.26)] for z in (0, 1.82)], 'dedans-porte', 'dedans', (1, 0, 0), (1, 1))
    nappe([[(X0 - 0.03, y, Z1 - 0.03) for y in (-Y + 0.1, Y - 0.1)], [(X0 + E, y, Z1 - 0.03) for y in (-Y + 0.1, Y - 0.1)]],
          [[(0, 0), (3.4, 0)], [(0, 0.2), (3.4, 0.2)]], 'chant-porte', 'dedans', (0, 0, 1), (1, 1))
    for s in (1, -1):
        a, b = (0.015, 1.66) if s > 0 else (-1.66, -0.015)
        plaque(f, cadre(a, b, Z0 + 0.02, Z1 - 0.03), 0.05, 'acier', 'beton', plan=f'vantail{s}', creux=(0.08, 0.018), c=0.006, pas=(1, 1))
        d = lambda p: f(np.asarray(p, float) + (0, 0, 0.05))
        for v in (0.62, 1.20, 1.78):
            u0, u1 = (0.10, 1.66) if s > 0 else (-1.66, -0.10)
            plaque(d, cadre(u0, u1, v - 0.035, v + 0.035), 0.016, 'acier', plan='penture', pas=(2, 1))
            barre(f((s * 1.72, v - 0.09, 0.03)), f((s * 1.72, v + 0.09, 0.03)), 0.034, 'boulon', 8, (1, 2))
        barre(d((s * 0.14, Z0 + 0.0, 0.035)), d((s * 0.14, Z1 + 0.02, 0.035)), 0.018, 'boulon', 8, (1, 2))
        for v in (0.45, 1.05, 1.95):
            plaque(d, cadre(s * 0.14 - 0.045, s * 0.14 + 0.045, v - 0.03, v + 0.03), 0.05, 'acier', plan='guide')
        anse(d((s * 0.14, 1.20, 0.05)), d((s * 0.42, 1.20, 0.05)), 0.06, f((0, 0, 1)) - f((0, 0, 0)), 0.013, 'boulon')
    barre(d((-0.55, 1.42, 0.06)), d((0.55, 1.42, 0.06)), 0.024, 'boulon', 8, (1, 2))


def collecteur():
    """Tube du rideau d'air au-dessus de la paroi gauche, ses buses, ses supports, le conduit souple."""
    y = Y - 0.09
    tourne((X0 + 0.02, y, ZC), (1, 0, 0), [(0, 0.0), (0, RC * 0.9), (0.02, RC), (5.40, RC), (5.40, RC + 0.03), (5.43, RC + 0.03), (5.43, RC), (5.60, RC)],
           'collecteur', 18, 'collecteur', (1, 3))
    d = np.array((0.0, -0.80, -0.60))
    for x in np.linspace(X0 + 0.25, X1 - 0.50, 22):
        o = np.array((x, y, ZC)) + d * RC * 0.9
        tourne(o, d, [(0, 0.036), (0.085, 0.036), (0.085, 0.028), (0.03, 0.026), (0.03, 0.0)], 'collecteur', 8, 'buse')
    for x in np.linspace(X0 + 0.5, X1 - 0.75, 4):
        tuyau([(x, y + 1.05 * RC * math.sin(a), ZC + 1.05 * RC * math.cos(a)) for a in np.linspace(-2.4, 2.4, 11)], 0.013, 'boulon', 4, plan='collier')
        pave(repere(), x - 0.05, x + 0.05, y - 0.06, y + 0.06, Z1, ZC - RC + 0.03, 'acier', 'acier', plan='selle')
    # Conduit : manchon annelé, de la volute au collecteur.
    P = [np.array(p) for p in ((2.92, 0.98, 1.60), (2.92, 1.10, 1.92), (2.78, 1.40, 2.20), (2.45, 1.64, 2.31), (X0 + 5.58, y, ZC))]
    t = np.linspace(0, len(P) - 1, 45)
    C = np.array([[np.interp(k, range(len(P)), [p[i] for p in P]) for i in range(3)] for k in t])
    for _ in range(12):
        C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
    D = np.gradient(C, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]
    a = np.linspace(0, 2 * math.pi, 15)
    A = []
    p = np.array((1.0, 0.0, 0.0))
    for k, (c, e) in enumerate(zip(C, D)):
        p = p - e * (p @ e); p /= np.linalg.norm(p)
        q = np.cross(e, p)
        r = RC * (1.05 if k % 2 else 0.95)
        A.append(c + r * (np.cos(a)[:, None] * p + np.sin(a)[:, None] * q))
    peau(A, 'manchon', 'manchon', (4, 2))


def groupe():
    """Soufflante centrifuge, moteur diesel sous capot, réservoir, pupitre, sur un plancher à claire-voie."""
    pave(repere(), X1 + 0.05, 3.92, -1.55, 1.55, 0.24, 0.36, 'acier', 'caillebotis', 'acier', plan='plancher', pas=(1, 1))
    # Volute : spirale d'axe Y, sortie vers le haut.
    o = np.array((3.12, 1.00, 1.02))
    t = np.linspace(0, 2 * math.pi, 26)
    r = 0.40 + 0.17 * t / (2 * math.pi)
    a = t - math.radians(30)                    # l'aile se referme dans la sortie
    B = np.stack([o[0] + r * np.sin(a), 0 * t, o[2] + r * np.cos(a)], 1)
    B[-1] = B[0]
    A = []
    for y, k in ((0.72, 0.0), (0.72, 0.97), (0.74, 1.0), (1.26, 1.0), (1.28, 0.97), (1.28, 0.0)):
        P = o + (B - o * (1, 0, 1)) * k
        P[:, 1] = y
        A.append(P)
    peau(A, 'volute', 'capot', (1, 3))
    pave(repere(), 2.74, 3.10, 0.80, 1.20, 1.18, 1.56, 'capot', 'capot', plan='sortie', pas=(1, 1))
    pave(repere(), 2.70, 3.14, 0.76, 1.24, 1.55, 1.60, 'boulon', 'boulon', 'boulon', plan='bride')
    tourne(o + (0, 0.28, 0), (0, 1, 0), [(0, 0.27), (0.03, 0.27), (0.09, 0.24), (0.09, 0.21), (0.0, 0.18), (0.0, 0.0)], 'capot', 18, 'ouie', (3, 3))
    f = face(o + (0, 0.375, 0), (-1, 0, 0), (0, 0, 1))
    for k in np.linspace(-0.18, 0.18, 7):
        l = math.sqrt(0.235 ** 2 - k ** 2)
        barre(f((-l, k, 0)), f((l, k, 0)), 0.006, 'boulon', 4)
    for x in (-0.36, 0.36):
        pave(repere(), o[0] + x - 0.05, o[0] + x + 0.05, 0.74, 1.26, 0.36, 0.86, 'acier', 'acier', plan='pied-volute')
    barre((o[0], 0.40, o[2]), (o[0], 0.74, o[2]), 0.055, 'boulon', 10)
    # Capot du moteur.
    L = [(0.40, rectangle(2.34, 3.80, -1.30, 0.40)), (1.42, rectangle(2.34, 3.80, -1.30, 0.40)), (1.54, rectangle(2.44, 3.70, -1.20, 0.30))]
    loft(L, 'capot', 'capot', 'capot', plan='capot')
    for s, y in ((-1, -1.302), (1, 0.402)):
        f = face((3.07, y, 0.44), (-s, 0, 0), (0, 0, 1))
        for u in (-0.36, 0.36):
            plaque(f, cadre(u - 0.33, u + 0.33, 0.04, 0.92, 0.03), 0.014, 'capot', plan='volet', pas=(2, 1))
            persiennes(lambda p, f=f: f(np.asarray(p, float) + (0, 0, 0.013)), u - 0.24, u + 0.24, 0.42, 0.82, 7, 'capot', fond='suie', e=0.022, plan='ouie-capot')
            anse(f((u - 0.05, 0.20, 0.014)), f((u + 0.05, 0.20, 0.014)), 0.025, (0, s, 0), 0.007, 'boulon')
    f = face((3.802, -0.45, 0.44), (0, 1, 0), (0, 0, 1))
    persiennes(f, -0.60, 0.10, 0.10, 0.86, 12, 'capot', fond='suie', e=0.025, plan='radiateur')
    # Pupitre : cadrans, clé, arrêt d'urgence.
    plaque(f, cadre(0.24, 0.74, 0.36, 0.86, 0.02), 0.03, 'capot', 'pupitre', plan='pupitre', local=0, creux=(0.02, 0.008))
    plaque(lambda p: f(np.asarray(p, float) + (0.64, 0.45, 0.02)), rond(0.035, 12), 0.035, 'arret', plan='arret')
    # Échappement, réservoir, batterie, plaque de danger, extincteur.
    tuyau([(2.72, -0.86, 1.50), (2.72, -0.86, 1.98), (2.66, -0.86, 2.10), (2.56, -0.86, 2.16)], 0.045, 'tole-chaude', 9, plan='echappement', pas=(1, 2))
    tourne((2.72, -0.86, 1.58), (0, 0, 1), [(0, 0.045), (0.01, 0.10), (0.30, 0.10), (0.31, 0.045)], 'tole-chaude', 12, 'silencieux', (1, 3))
    pave(repere(), 2.06, 2.30, -1.30, 0.30, 0.38, 0.94, 'capot', 'capot', plan='reservoir', pas=(1, 1))
    tourne((2.18, -1.05, 0.94), (0, 0, 1), [(0, 0.0), (0, 0.045), (0.04, 0.045), (0.04, 0.0)], 'boulon', 10, 'bouchon')
    e = np.array((3.80, 1.36, 0.36))
    tourne(e, (0, 0, 1), [(0, 0.0), (0, 0.075), (0.46, 0.075), (0.52, 0.03), (0.58, 0.03), (0.58, 0.0)], 'arret', 12, 'extincteur')
    tuyau([e + (0, 0, 0.55), e + (0.03, -0.09, 0.50), e + (0.02, -0.10, 0.25)], 0.012, 'suie', 5, plan='tube-suie')
    # Échelle et garde-corps du poste d'où l'on charge le bois.
    for x in (2.10, 2.42):
        barre((x, -1.58, 0.36), (x, -1.58, 2.06), 0.018, 'boulon', 6, (1, 2))
    for z in np.arange(0.62, 2.0, 0.27):
        barre((2.10, -1.58, z), (2.42, -1.58, z), 0.013, 'boulon', 5)
    for s in (1, -1):
        g = face((-1.0, s * (Y + 0.012), 1.55), (-s, 0, 0), (0, 0, 1))
        plaque(g, cadre(-0.36, 0.36, -0.17, 0.17, 0.02), 0.008, 'boulon', 'danger', plan='danger', local=0, c=0.002, pas=(2, 1))


def foyer():
    """Lit de cendres et de braises, bûches à demi brûlées."""
    X = np.linspace(X0 + E, X1 - E, 26); V = np.linspace(-Y + E, Y - E, 14)
    g, h = np.meshgrid(X, V, indexing='ij')
    p = np.stack([g, h, 0 * g], -1).reshape(-1, 3)
    z = Z0 + 0.20 + 0.16 * np.clip(bruit(p * 1.6, 2601) + 0.4 * bruit(p * 4.5, 2602) + 0.25, 0, 1.4) * np.clip(1.25 - (p[:, 1] / 1.7) ** 2, 0, 1)
    P = np.stack([p[:, 0], p[:, 1], z], 1).reshape(len(X), len(V), 3)
    nappe(P, P[..., :2], 'cendres', 'cendres', (0, 0, 1), (5, 13))
    r = np.random.default_rng(2603)
    for t in np.sort(r.random(20))[::-1]:       # la plus grosse d'abord : sa taille est celle du plan
        x, y, a = r.uniform(X0 + 0.7, X1 - 0.7), r.uniform(-1.05, 1.05), r.uniform(0, math.pi)
        l, q, k = 0.35 + 0.30 * t, 0.055 + 0.045 * t, r.uniform(-0.10, 0.16)
        c = np.array((x, y, Z0 + 0.36 + r.uniform(0, 0.14)))
        v = np.array((math.cos(a), math.sin(a), k)) * l
        tourne(c - v, v, [(0, 0.0), (0.0, q * 0.8), (0.06, q), (l, q * 1.05), (2 * l - 0.08, q * 0.8), (2 * l, q * 0.35), (2 * l, 0.0)], 'buche', 9, 'buche', (0, 0))


# ---------------------------------------------------------------------------
# Matières.


def acier(q, flou):
    """Peinture verte cloquée par la chaleur, rouille aux arêtes hautes, suie."""
    t = Toile(len(q), VERT_CE * 0.92, flou)
    z = q[:, 2]
    a = bruit(q * 6, 2611) + 0.6 * bruit(q * 21, 2612) + 0.9 * np.clip((z - 1.6) / 0.55, -0.6, 1)
    t.c += (ROUILLE.astype(np.float32) * 0.85 - t.c) * np.clip(a * 1.1 - 0.15, 0, 0.85)[:, None].astype(np.float32)
    suie(t, q)
    t.eclat(0.10 * bruit(q * 34, 2613))
    k = np.clip((0.7 - z) / 0.7, 0, 1) * (0.5 + 0.5 * bruit(q * 5, 2614))
    t.c += (BOUE.astype(np.float32) * 0.8 - t.c) * np.clip(k * 0.9, 0, 0.7)[:, None].astype(np.float32)
    return t.c


def suie(t, q, force=1.0):
    """Noir de fumée qui déborde du haut des parois, en langues."""
    x, y, z = q.T
    l = 0.30 + 0.28 * bruit(np.stack([x * 2.6, y * 2.6, 0 * x], 1), 2621) + 0.12 * bruit(np.stack([x * 9, y * 9, z * 1.5], 1), 2622)
    k = np.clip(1 - (Z1 - z) / np.maximum(l, 0.04), 0, 1) * (x < 2.2)
    t.eclat(-0.78 * np.clip(k * force, 0, 1))


def beton(q, flou):
    """Dalle réfractaire : béton clair, bullage, faïençage, coulures et suie."""
    t = Toile(len(q), BETON, flou)
    t.eclat(0.12 * bruit(q * 2.2, 2631) + 0.09 * bruit(q * 13, 2632) + 0.06 * bruit(q * 60, 2633))
    f = np.abs(bruit(q * 2.9, 2634) + 0.25 * bruit(q * 9, 2635))
    t.eclat(-0.42 * np.clip(1 - f / 0.016, 0, 1) * np.clip(bruit(q * 1.7 + 7, 2637) * 4, 0, 1))
    c = bruit(np.stack([q[:, 0] * 11, q[:, 1] * 11, q[:, 2] * 0.7], 1), 2636)
    t.c += (ROUILLE.astype(np.float32) * 0.9 - t.c) * np.clip(c * 0.7 - 0.12, 0, 0.35)[:, None].astype(np.float32)
    suie(t, q)
    return t.c


def dedans(q, flou):
    """Intérieur : béton noirci, blanchi là où le feu est le plus vif."""
    z = q[:, 2]
    t = Toile(len(q), np.array((70, 64, 58)) / 255, flou)
    k = np.clip((z - 0.7) / 1.0, 0, 1)
    t.eclat(-0.55 * k + 0.25 * bruit(q * 3.1, 2641) + 0.14 * bruit(q * 14, 2642))
    b = np.clip(bruit(q * 1.8, 2643) * 1.5 + 0.35 - 1.2 * np.abs(z - 0.85), 0, 1)
    t.c += (np.array((168, 152, 134), np.float32) / 255 - t.c) * (0.6 * b)[:, None].astype(np.float32)
    for v in (-2.4, -0.96, 0.49):
        t.trait(np.where(np.abs(q[:, 1]) > 1.5, q[:, 0] - v, 9.0), NOIR * 0.5, 0.012, 0.8)
    return t.c


def cendres(q, flou):
    """Cendre grise, charbon, quelques braises."""
    t = Toile(len(q), np.array((142, 137, 131)) / 255, flou)
    a = bruit(q * 5.5, 2651) + 0.6 * bruit(q * 17, 2652)
    t.eclat(0.22 * bruit(q * 40, 2653))
    t.c += (np.array((26, 24, 23), np.float32) / 255 - t.c) * np.clip(a * 1.6 + 0.10, 0, 0.95)[:, None].astype(np.float32)
    b = np.clip((bruit(q * 11 + 5, 2654) + 0.5 * bruit(q * 33, 2655) - 0.34) * 3.0, 0, 1) * (np.abs(q[:, 1]) < 1.35)
    t.c += (np.array((232, 92, 24), np.float32) / 255 - t.c) * (0.9 * b)[:, None].astype(np.float32)
    return t.c


def buche(q, flou):
    """Bûche charbonnée, craquelée en damier, cendre blanche au bord."""
    t = Toile(len(q), np.array((34, 30, 28)) / 255, flou)
    a = np.abs(bruit(q * 19, 2661))
    t.eclat(0.5 * np.clip(a - 0.25, 0, 1))
    k = np.clip(bruit(q * 7, 2662) * 1.8 - 0.35, 0, 1)
    t.c += (np.array((150, 140, 130), np.float32) / 255 - t.c) * (0.75 * k)[:, None].astype(np.float32)
    b = np.clip(0.10 - a, 0, 0.10) * 10 * np.clip(bruit(q * 5 + 3, 2663) * 2, 0, 1)
    t.c += (np.array((226, 84, 20), np.float32) / 255 - t.c) * (0.8 * b)[:, None].astype(np.float32)
    return t.c


def caillebotis(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), METAL * 0.55, flou)
    m = np.maximum(np.abs(np.modf(x / 0.10 + 40)[0] - 0.5) * 0.10, np.abs(np.modf(y / 0.034 + 80)[0] - 0.5) * 0.034 * 2.2)
    t.pose(m - 0.029, NOIR * 0.7, 0.85)
    t.eclat(0.2 * bruit(q * 6, 2671))
    return t.c


def pupitre(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), NOIR * 1.7, flou)
    for a, b, r in ((-0.13, 0.12, 0.062), (0.02, 0.12, 0.062), (0.15, 0.12, 0.048)):
        d = np.hypot(u - 0.49 - a, v - 0.61 - b)
        t.pose(d - r, BLANC_FR * 0.92)
        t.trait(d - r, METAL * 0.8, 0.008, 1.0)
        t.pose(poly(u - 0.49 - a, v - 0.61 - b, [(-0.004, -0.01), (0.006, -0.012), (0.034, 0.036), (0.028, 0.040)]), (0.75, 0.08, 0.05))
    for i in range(5):
        t.pose(boite(u - 0.49, v - 0.61, -0.18 + i * 0.05, -0.15 + i * 0.05, -0.04, 0.02, 0.004), METAL * 0.75)
    ecrire(t, 'SOUFFLANTE', 0.030, u - 0.49, v - 0.61, -0.18, -0.10, BLANC_FR * 0.9, flou=flou / 2)
    return t.c


def danger(q, flou):
    """Panneau de danger : flamme dans son triangle, consigne."""
    u, v, _ = q.T
    t = Toile(len(q), JAUNE, flou)
    t.trait(boite(u, v, -0.345, 0.345, -0.155, 0.155, 0.012), NOIR, 0.008, 1.0)
    u = u + 0.06
    t.pose(poly(u, v, [(-0.26, -0.10), (-0.06, -0.10), (-0.16, 0.085)]), NOIR)
    t.pose(poly(u, v, [(-0.225, -0.080), (-0.095, -0.080), (-0.16, 0.045)]), JAUNE)
    t.pose(poly(u, v, [(-0.18, -0.07), (-0.14, -0.07), (-0.13, -0.035), (-0.158, 0.018), (-0.19, -0.035)]), NOIR)
    ecrire(t, 'FEU OUVERT', 0.050, u, v, -0.030, 0.045, NOIR, flou=flou / 2)
    ecrire(t, 'DISTANCE 10 M', 0.036, u, v, -0.030, -0.030, NOIR, flou=flou / 2)
    ecrire(t, 'MASQUE ET GANTS', 0.030, u, v, -0.030, -0.095, NOIR, flou=flou / 2)
    t.eclat(0.10 * bruit(q * 13, 2681) - 0.3 * np.clip(bruit(q * 6, 2682) - 0.3, 0, 1))
    return t.c


def collecteur_peint(q, flou):
    t = Toile(len(q), VERT_CE * 0.80, flou)
    a = bruit(q * 5, 2691) + 0.5 * bruit(q * 19, 2692)
    t.c += (ROUILLE.astype(np.float32) * 0.75 - t.c) * np.clip(a * 1.2 + 0.25, 0, 0.9)[:, None].astype(np.float32)
    k = np.clip((Y - 0.09 - q[:, 1]) / 0.2 + 0.2 + 0.5 * bruit(q * 4, 2693), 0, 1) * (q[:, 0] < 2.0)
    t.eclat(-0.55 * k + 0.08 * bruit(q * 40, 2694))
    return t.c


def incinerateur():
    chambre(); portes(); collecteur(); groupe(); foyer()
    return {
        'acier': acier, 'beton': beton, 'dedans': dedans, 'sole': gris(NOIR, 2701, 2.0), 'suie': gris(NOIR * 0.7, 2702, 2.0), 'cendres': cendres, 'buche': buche,
        'boulon': gris(METAL * 0.62, 2703, 2.2), 'collecteur': collecteur_peint, 'manchon': gris(np.array((66, 62, 58)) / 255, 2704, 2.4),
        'capot': peindre_caisse(VERT_CE, 2705, boue=(0.3, 0.9)), 'caillebotis': caillebotis, 'pupitre': pupitre, 'arret': gris(np.array((186, 30, 24)) / 255, 2706, 1.6),
        'tole-chaude': gris(ROUILLE * 0.7, 2707, 3.0), 'danger': danger}

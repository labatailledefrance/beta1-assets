# Buffalo, véhicule d'ouverture d'itinéraire 6 × 6 (E-01) : coque en V, bras d'inspection replié au-dessus du capot ;
# importé par terrestres.py. 8,2 m de long, 2,6 m de large, 4 m de haut ; le reste relevé sur des photographies
# (approché, à vérifier).
from engins import *

R, L, RJ, Y = 0.665, 0.42, 0.29, 1.07
ESSIEUX = (2.52, -1.78, -3.22)
SABLE, BRUN = np.array((184, 150, 110)) / 255, np.array((108, 82, 66)) / 255
TOUR, SITE = np.array((-0.95, 0.0, 3.52)), np.array((-0.80, 0.0, 3.93))
# Demi-section de la coque, du bas du V au milieu du toit.
V = [(0.34, 1.02), (1.18, 2.02), (1.25, 2.30), (1.25, 2.40), (1.13, 3.42), (0.98, 3.50), (0.0, 3.53)]


def camo(p):
    """Grandes taches brunes sur sable."""
    p = np.asarray(p, float)
    o = np.stack([bruit(p * 1.1 + k * 13.0, 8710 + k) for k in range(3)], 1) * 0.35
    a = bruit((p + o) * np.array((0.62, 0.55, 0.80)) + 4.2, 8715) + 0.15 * bruit((p + o) * 2.2, 8716)
    return np.where((a > 0.13)[:, None], BRUN, SABLE)


def face_flanc(s):
    """Haut du flanc, légèrement rentrant : (abscisse vers l'arrière à gauche, vers l'avant à droite)."""
    return face((0, s * 1.25, 2.40), (-s, 0, 0), (0, -s * 0.12, 1.02))


def coque_en_v():
    st = lambda x, dx=0.0, k=1.0, zt=None: (x, [(a * k, z if zt is None else min(z, zt + 0.0 * z)) for a, z in V])
    avant = [(0.34, 1.10), (1.16, 2.02), (1.20, 2.30), (1.20, 2.40), (1.13, 2.60), (0.98, 2.66), (0.0, 2.68)]
    coque([st(-4.02, k=0.985), st(-3.98), st(0.98), (1.74, avant), (1.78, [(a * 0.98, z) for a, z in avant])], epaule=(3, 4), sortes=('caisse', 'haut', 'dessus'), bouts=('caisse', 'caisse'), plan='coque-buffalo', pas=(1, 1))
    # Capot : flancs droits, dessus plongeant, joues évasées vers les ailes.
    nez = lambda x, h, w: (x, [(0.40, 1.22), (w + 0.05, 1.55), (w + 0.05, 1.78), (w, h - 0.12), (w - 0.09, h - 0.02), (0.0, h)])
    coque([nez(1.70, 2.66, 0.86), nez(2.60, 2.60, 0.82), nez(3.60, 2.52, 0.76), nez(3.66, 2.50, 0.745)], epaule=(3, 4), sortes=('caisse', 'haut', 'dessus'), bouts=('caisse', None), plan='capot-buffalo')
    for s in (1, -1):
        for x, l, h in ((3.05, 0.50, 0.24), (2.12, 0.36, 0.22)):    # grilles latérales
            f = face((x, s * (0.822 if x > 2.5 else 0.850), 2.12), (-s, 0, 0), (0, -s * 0.05, 1))
            plaque(f, cadre(-l - 0.04, l + 0.04, -h - 0.04, h + 0.04, 0.03), 0.02, 'caisse', plan='cadre-ouie')
            for u in np.linspace(-l, l, 11 if x > 2.5 else 8):      # lames verticales
                pave(lambda p, u=u, f=f: f(np.asarray(p, float) + (u, 0, 0.02)), -0.014, 0.014, -h, h, 0.0, 0.028, 'caisse', plan='lame-ouie')
            plaque(lambda p, f=f: f(np.asarray(p, float) + (0, 0, 0.019)), cadre(-l, l, -h, h), 0.004, 'ouie', c=0.001, plan='fond-ouie')
        for x in (2.62, 1.86):                                      # loquets et poignées du capot
            anse((x - 0.08, s * 0.72, 2.60 if x < 2.5 else 2.56), (x + 0.08, s * 0.72, 2.60 if x < 2.5 else 2.56), 0.04, (0, 0, 1), 0.010, 'noir')
        for x in np.linspace(1.9, 3.5, 9):                          # tuyères du dessus
            tourne((x, s * 0.40, 2.59), (0, 0, 1), [(0, 0.020), (0.012, 0.018), (0.012, 0.0)], 'ouie', 8, 'trou-capot')
    # Calandre à grosses lames.
    g = face((3.665, 0, 1.96), (0, 1, 0), (0, 0, 1))
    plaque(g, cadre(-0.60, 0.60, -0.56, 0.50, 0.06), 0.05, 'caisse', 'ouie', plan='calandre-buffalo', creux=(0.05, 0.03), pas=(2, 1))
    for k in range(8):
        z = 1.48 + k * 0.122
        poutre((3.72, -0.53, z), (3.72, 0.53, z), 0.10, 0.022, 'caisse', (0.45, 0, 1), (1, 1), plan='lame-calandre')
    # Pare-brise en deux glaces, montant central, essuie-glaces, visière.
    o, h = np.array((1.765, 0, 2.66)), np.array((0.985, 0, 3.50))
    f = face(o, (0, 1, 0), h - o)
    hv = float(np.linalg.norm(h - o))
    for s in (1, -1):
        C = [(s * 0.05, 0.10), (s * 1.06, 0.10), (s * 0.99, hv - 0.10), (s * 0.05, hv - 0.10)]
        plaque(f, C if s > 0 else C[::-1], 0.035, 'caisse', 'vitre', plan='pare-brise-buffalo', local=0, creux=(0.055, 0.02), pas=(2, 1))
        barre(f((s * 0.62, 0.05, 0.03)), f((s * 0.38, 0.62, 0.05)), 0.012, 'noir', 5)
        barre(f((s * 0.10, 0.52, 0.045)), f((s * 0.66, 0.72, 0.045)), 0.012, 'noir', 4)
    # Vitres de côté, à cadre épais.
    for s in (1, -1):
        f = face_flanc(s)
        m = lambda P, s=s: [(-s * x, v) for x, v in (P if s < 0 else P[::-1])]
        plaque(f, m([(0.42, 0.33), (1.36, 0.33), (0.98, 0.84), (0.42, 0.84)]), 0.045, 'caisse', 'vitre', plan=f'vitre-avant{s}', local=0, creux=(0.055, 0.03), pas=(2, 1))
        for x in (-0.38, -1.62):
            plaque(f, cadre(-s * x - 0.50, -s * x + 0.50, 0.31, 0.84, 0.05), 0.045, 'caisse', 'vitre', plan='vitre-cote', local=0, creux=(0.055, 0.03), pas=(2, 1))
        for x in (-0.95, 0.12, -2.40, -3.2):                        # rainures et boulons du flanc
            for v in np.linspace(0.12, 0.92, 5):
                plaque(lambda p, x=x, v=v: f(np.asarray(p, float) + (-s * x, v, 0)), rond(0.018, 6), 0.010, 'caisse', plan='boulon', c=0.003)
        poutre((-3.9, s * 1.262, 2.35), (1.5, s * 1.245, 2.35), 0.05, 0.035, 'caisse', (0, 0, 1), (1, 1), plan='baguette')
    # Toit : trappes, projecteurs, climatiseur, antennes.
    t = face((0, 0, 3.528), (1, 0, 0), (0, 1, 0))
    for x, y in ((0.45, 0.42), (0.45, -0.42), (-2.35, 0.42), (-2.35, -0.42), (-3.30, 0.42), (-3.30, -0.42)):
        plaque(t, cadre(x - 0.30, x + 0.30, y - 0.28, y + 0.28, 0.05), 0.045, 'caisse', plan='trappe-toit', c=0.02, pas=(2, 1))
        anse((x - 0.07, y, 3.57), (x + 0.07, y, 3.57), 0.035, (0, 0, 1), 0.009, 'noir')
    for y in (-0.62, -0.22, 0.22, 0.62):
        pave(repere((0.90, y, 3.60)), -0.05, 0.05, -0.10, 0.10, -0.07, 0.07, 'noir', 'noir', plan='projecteur')
        plaque(face((0.95, y, 3.60), (0, 1, 0), (0, 0, 1)), cadre(-0.085, 0.085, -0.055, 0.055, 0.01), 0.008, 'plastique', 'feu-blanc', plan='glace-projecteur', local=0, c=0.002)
    antenne((-3.75, 0.95, 3.48), 2.2); antenne((-3.75, -0.95, 3.48), 2.2)


def bas_et_roues():
    n = len(NAPPES)
    for x in ESSIEUX:
        train(x, Y, R, L, RJ, n=44, rm=0.15, moyeu=0.08, creux=0.05 if x > 0 else 0.13)
    poutre((-3.9, 0, 0.98), (3.7, 0, 0.98), 0.62, 0.26, 'chassis', pas=(1, 1), plan='poutre-chassis')
    barre((-3.2, 0, 0.72), (2.4, 0, 0.72), 0.06, 'essieu', 8)
    for s in (1, -1):
        for x in ESSIEUX:
            for d in (-0.42, 0.42):
                poutre((x + d, s * 0.34, 0.90), (x, s * 0.60, R), 0.07, 0.09, 'essieu', pas=(0, 0), plan='bras-essieu')
            barre((x + 0.12, s * 0.62, R + 0.05), (x + 0.12, s * 0.62, 1.42), 0.055, 'noir', 8)
            # Aile de caoutchouc, brisée, sur ses deux jambes.
            c = [(x + 0.80, 1.34), (x + 0.40, 1.60), (x - 0.40, 1.60), (x - 0.80, 1.34)]
            profil([(a, z + 0.012) for a, z in c], [(a, z - 0.012) for a, z in c], *sorted((s * 0.80, s * 1.30)), 'aile', 'aile-buffalo', 2, (1, 1))
            for a, z in ((x + 0.40, 1.585), (x - 0.40, 1.585)):
                barre((a, s * 0.78, z), (a, s * 1.29, z), 0.022, 'caisse', 8)
        for x in (ESSIEUX[0] - 0.84, ESSIEUX[2] - 0.80):            # bavettes
            pave(repere((x, s * 1.05, 0.62)), -0.012, 0.012, -0.24, 0.24, 0.0, 0.76, 'aile', plan='bavette-buffalo', pas=(1, 1))
        # Marchepied en échelle, coffre d'aile avant, réservoir.
        for z in (0.78, 1.00):
            poutre((-0.86, s * 1.16, z), (1.42, s * 1.16, z), 0.05, 0.055, 'caisse', pas=(1, 1), plan='marchepied-lisse')
        for x in np.linspace(-0.80, 1.36, 6):
            poutre((x, s * 1.16, 0.78), (x, s * 1.16, 1.00), 0.05, 0.06, 'caisse', (1, 0, 0), plan='marchepied-montant')
        for x in (-0.55, 1.10):
            poutre((x, s * 1.14, 0.95), (x, s * 0.48, 1.18), 0.07, 0.07, 'caisse', plan='marchepied-bras')
        loft([(1.22, [(2.95, s * 0.52), (3.55, s * 0.52), (3.55, s * 0.98), (2.95, s * 0.98)][::s]), (1.70, [(2.95, s * 0.52), (3.62, s * 0.52), (3.62, s * 1.04), (2.95, s * 1.04)][::s]), (1.86, [(3.05, s * 0.52), (3.58, s * 0.52), (3.58, s * 0.94), (3.05, s * 0.94)][::s])],
             'caisse', 'caisse', 'chassis', plan=f'coffre-aile{s}')
        # Roue de secours contre le flanc.
        k = len(NAPPES)
        roue(0.52, s * 1.29, R, 0.40, RJ, s, n=44, plan='roue', rm=0.12, moyeu=0.02, creux=0.12)
        deplacer(k, np.eye(3), np.array((0, 0, 1.92 - R)))
        poutre((0.52, s * 0.95, 1.92), (0.52, s * 1.22, 1.92), 0.20, 0.20, 'caisse', plan='potence-secours')


def avant_et_arriere():
    # Pare-chocs massif, ses embouts rabattus, feux, chapes, attelage, échelons pendus.
    P = [(3.80, -1.30), (4.00, -1.30), (4.10, -1.04), (4.10, 1.04), (4.00, 1.30), (3.80, 1.30)]
    loft([(1.00, [(x - 0.02, y) for x, y in P]), (1.04, P), (1.26, P), (1.30, [(x - 0.03, y * 0.99) for x, y in P])], 'caisse', 'caisse', 'chassis', plan='pare-chocs')
    for s in (1, -1):
        poutre((3.0, s * 0.34, 1.10), (3.85, s * 0.34, 1.14), 0.14, 0.22, 'chassis', plan='longeron-avant')
        f = face((4.104, s * 1.02, 1.15), (0, 1, 0), (0, 0, 1))
        plaque(face((4.055, s * 1.175, 1.15), (-s * 0.36, 1, 0), (0, 0, 1)), rond(0.058, 14), 0.018, 'plastique', 'feu-orange', plan='clignotant-rond', local=0, c=0.003)
        pave(repere((3.86, s * 0.78, 1.30)), -0.13, 0.13, -0.15, 0.15, 0.0, 0.27, 'caisse', 'caisse', 'caisse', plan='boite-phare', pas=(1, 1))
        plaque(face((3.992, s * 0.78, 1.43), (0, 1, 0), (0, 0, 1)), rond(0.095, 16), 0.02, 'plastique', 'optique', plan='phare-buffalo', local=0, c=0.003)
        manille((4.08, s * 0.40, 1.08), (1, 0, 0), 0.065)
        tuyau([(4.02, s * 1.18, 1.02), (4.02, s * 1.18, 0.62), (4.02, s * 0.92, 0.62), (4.02, s * 0.92, 1.02)], 0.022, 'caisse', 6, plan='echelon')
        plaque(face((1.82, s * 1.12, 2.12), (-s * 0.55, s * 0.0 + 1, 0) if s < 0 else (-0.55, 1, 0), (0, 0, 1)), cadre(-0.05, 0.05, -0.11, 0.11, 0.02), 0.05, 'caisse', 'feu-orange', plan='repetiteur-buffalo', local=0, creux=(0.015, 0.006))
    tourne((4.10, 0, 1.13), (1, 0, 0), [(0, 0.0), (0, 0.13), (0.03, 0.13), (0.03, 0.06), (0.14, 0.06), (0.17, 0.09), (0.20, 0.05), (0.20, 0.0)], 'noir', 14, 'attelage-avant')
    immatriculation(face((4.104, -0.68, 1.15), (0, 1, 0), (0, 0, 1)), 0.05, 0.22)
    # Prises d'air rondes devant le pare-brise, rétroviseurs blindés, rampes.
    tourne((1.86, -0.62, 2.60), (0, 0, 1), [(0, 0.10), (0.10, 0.10), (0.10, 0.19), (0.16, 0.20), (0.24, 0.19), (0.27, 0.14), (0.27, 0.0)], 'caisse', 18, 'prise-air', (1, 3))
    for s in (1, -1):
        tuyau([(1.30, s * 1.14, 2.72), (1.62, s * 1.34, 2.80), (1.66, s * 1.42, 2.86)], 0.024, 'caisse', 6, plan='bras-retro')
        carene([(2.76, (1.58, 1.76, *sorted((s * 1.30, s * 1.60)))), (3.22, (1.58, 1.76, *sorted((s * 1.30, s * 1.60))))], 0.04, 0.05, 'caisse', 'retro-blinde', 3, (1, 3))
        plaque(face((1.578, s * 1.45, 2.99), (0, -1, 0), (0, 0, 1)), cadre(-0.12, 0.12, -0.17, 0.17, 0.03), 0.008, 'plastique', 'miroir', plan='glace-retro', local=0, c=0.002)
        for x, z in ((1.40, 2.60), (1.22, 2.60)):
            pave(repere((x + 0.28, s * 1.24, z - 0.02)), -0.05, 0.05, -0.05, 0.05, -0.05, 0.05, 'noir', 'noir', plan='feu-route', pas=(0, 0))
    # Échappement couché sur le flanc droit et sa sortie dressée.
    tourne((1.72, -1.24, 2.16), (-1, 0, 0), [(0, 0.0), (0, 0.07), (0.05, 0.11), (0.86, 0.11), (0.91, 0.07), (1.02, 0.07)], 'echappement', 14, 'silencieux-buffalo', (1, 2))
    tuyau([(0.72, -1.24, 2.16), (0.60, -1.26, 2.20), (0.56, -1.28, 2.34), (0.56, -1.29, 2.84), (0.52, -1.32, 2.92)], 0.055, 'echappement', 9, plan='sortie-buffalo')
    # Arrière : porte, hublot, échelle, corbeilles à rambardes, feux.
    f = face((-4.022, 0, 2.30), (0, -1, 0), (0, 0, 1))
    plaque(f, cadre(-0.46, 0.46, -0.72, 0.98, 0.08), 0.05, 'caisse', plan='porte-arriere', c=0.02, pas=(2, 1))
    plaque(lambda p: f(np.asarray(p, float) + (0, 0.62, 0.05)), cadre(-0.28, 0.28, -0.20, 0.20, 0.04), 0.04, 'caisse', 'vitre', plan='hublot-arriere', local=0, creux=(0.05, 0.025))
    for v in (-0.45, 0.10, 0.75):
        barre(f((0.50, v - 0.07, 0.03)), f((0.50, v + 0.07, 0.03)), 0.030, 'caisse', 8)
    anse(f((-0.36, -0.05, 0.05)), f((-0.36, 0.20, 0.05)), 0.06, (-1, 0, 0), 0.012, 'noir')
    for s in (1, -1):
        for u, c_ in ((0.96, 'feu-rouge'), (0.80, 'feu-orange')):
            feu(lambda p, u=u, s=s: f(np.asarray(p, float) + (s * u, -0.05, 0)), cadre(-0.06, 0.06, -0.06, 0.06, 0.01), c_, 0.03, miroir=False)
        manille((-4.02, s * 0.34, 1.12), (-1, 0, 0), 0.06)
        barre((-4.30, s * 0.26, 0.62), (-4.06, s * 0.26, 1.50), 0.022, 'caisse', 7)
        # Corbeille au-dessus des roues arrière.
        for z in (2.18, 2.34, 2.50, 2.66):
            tuyau([(-4.0, s * 1.27, z), (-4.0, s * 1.46, z), (-2.75, s * 1.46, z), (-2.75, s * 1.27, z)], 0.014, 'caisse', 6, plan='corbeille-buffalo')
        for x in (-4.0, -3.38, -2.75):
            barre((x, s * 1.46, 2.14), (x, s * 1.46, 3.02 if x == -4.0 else 2.68), 0.018, 'caisse', 6)
        pave(repere(), -4.0, -2.75, *sorted((s * 1.20, s * 1.47)), 2.13, 2.16, 'caisse', 'caisse', 'caisse', plan='fond-corbeille', pas=(1, 1))
        carene([(2.16, (-3.92, -3.42, *sorted((s * 1.27, s * 1.44)))), (2.60, (-3.92, -3.42, *sorted((s * 1.27, s * 1.44))))], 0.03, 0.03, 'boite-mun', 'jerrican-buffalo', 2, (1, 3))
        carene([(2.16, (-3.34, -2.84, *sorted((s * 1.27, s * 1.44)))), (2.60, (-3.34, -2.84, *sorted((s * 1.27, s * 1.44))))], 0.03, 0.03, 'boite-mun', 'jerrican-buffalo', 2, (1, 3))
    for k in range(4):
        z = 0.66 + 0.24 * k
        barre((-4.29 + 0.066 * k, -0.26, z), (-4.29 + 0.066 * k, 0.26, z), 0.020, 'caisse', 7)
    immatriculation(lambda p: f(np.asarray(p, float) + (-0.80, -0.26, 0.0)), 0.05, 0.22)


def bras_inspection():
    """Bras articulé : poteau au coin avant droit, flèche couchée vers le pare-brise, avant-bras et râteau au-dessus du capot."""
    y = -0.98
    tourne((3.46, y, 1.26), (0, 0, 1), [(0, 0.0), (0, 0.20), (0.12, 0.20), (0.16, 0.15), (0.40, 0.14), (0.40, 0.0)], 'caisse', 18, 'pied-bras', (1, 3))
    poutre((2.95, y + 0.10, 1.40), (3.46, y, 1.40), 0.20, 0.18, 'caisse', plan='console-bras')
    bras([(3.46, 1.60), (3.46, 2.30), (3.50, 2.95), (3.56, 3.30)], [0.22, 0.20, 0.20, 0.26], 0.17, y, 'caisse', 'poteau-bras', (3, 1), 9)
    bras([(3.62, 3.28), (3.30, 3.46), (2.50, 3.66), (1.50, 3.80), (1.02, 3.78)], [0.22, 0.27, 0.28, 0.22, 0.18], 0.17, y, 'caisse', 'fleche-bras', (3, 1), 14)
    bras([(1.02, 3.72), (1.50, 3.54), (2.20, 3.30), (2.95, 2.98)], [0.18, 0.20, 0.17, 0.13], 0.14, y + 0.20, 'caisse', 'avant-bras', (3, 1), 10)
    for x, z, l, r in ((3.57, 3.30, 0.30, 0.09), (1.02, 3.76, 0.52, 0.08), (2.95, 2.97, 0.36, 0.06)):
        axe(x, z, y + (0.10 if x < 3.2 else 0), l, r)
    verin((3.36, y, 2.35), (2.72, y, 3.46), 0.060, 0.6, 'caisse')
    verin((2.75, y, 3.80), (1.28, y + 0.05, 3.94), 0.055, 0.6, 'caisse')
    verin((1.55, y + 0.20, 3.38), (2.75, y + 0.20, 2.90), 0.040, 0.6, 'caisse')
    tole([(3.46, 3.10), (3.70, 3.10), (3.74, 3.32), (3.62, 3.44), (3.44, 3.40)], y - 0.125, y - 0.090, 'caisse', 'joue-bras')
    tole([(3.46, 3.10), (3.70, 3.10), (3.74, 3.32), (3.62, 3.44), (3.44, 3.40)], y + 0.090, y + 0.125, 'caisse', 'joue-bras')
    for k in (-0.05, 0.0, 0.05):                        # flexibles
        tuyau([(3.62, y + k, 1.75), (3.66, y + k, 2.6), (3.76, y + k, 3.25), (3.62, y + k, 3.56), (3.0, y + k, 3.72), (1.6, y + k, 3.96), (0.98, y + k + 0.06, 3.94), (0.90, y + k + 0.12, 3.72), (1.30, y + k + 0.20, 3.60)], 0.014, 'plastique', 5, plan='flexible')
    # Rotateur, râteau à cinq dents, caméra et projecteur.
    tourne((2.98, y + 0.20, 2.95), (0.82, 0, -0.42), [(0, 0.0), (0, 0.075), (0.14, 0.075), (0.16, 0.05), (0.16, 0.0)], 'noir', 12, 'rotateur-bras')
    poutre((3.14, y - 0.06, 2.86), (3.14, y + 0.46, 2.86), 0.07, 0.07, 'acier', plan='traverse-rateau')
    for k in np.linspace(-0.04, 0.44, 5):
        C = arrondir([(3.12, 2.86), (3.30, 2.82), (3.40, 2.70), (3.38, 2.58)], 6)
        bras(C, np.linspace(0.055, 0.02, 6), 0.022, y + k, 'acier', 'dent-rateau', (2, 1))
    pave(repere((2.72, y + 0.33, 3.10)), -0.10, 0.10, -0.05, 0.05, -0.05, 0.05, 'noir', 'noir', 'noir', plan='camera-bras')
    plaque(face((2.822, y + 0.33, 3.10), (0, 1, 0), (0, 0, 1)), rond(0.035, 10), 0.012, 'noir', 'vitre', plan='oeil-camera', local=0, c=0.002)


def tourelleau():
    with piece(1):
        tourne(TOUR, (0, 0, 1), [(0, 0.0), (0, 0.42), (0.05, 0.43), (0.09, 0.40), (0.09, 0.0)], 'caisse', 24, 'couronne-buffalo', (1, 3))
        plaque(face(TOUR + (-0.02, 0, 0.09), (1, 0, 0), (0, 1, 0)), rond(0.30, 18), 0.04, 'caisse', plan='trappe-tireur', c=0.015, pas=(2, 2))
        for s in (1, -1):
            tole([(TOUR[0] + 0.10, 3.60), (TOUR[0] + 0.34, 3.60), (SITE[0] + 0.05, 3.96), (SITE[0] - 0.05, 3.96)], *sorted((s * 0.075, s * 0.095)), 'noir', 'chape-mitrailleuse')
            P = [(TOUR[0] + 0.36, s * 0.10), (TOUR[0] + 0.30, s * 0.46)]
            f = face((*P[0], 3.61), np.subtract((*P[1], 0), (*P[0], 0)) * s, (0, 0, 1))
            plaque(f, cadre(*((0.0, 0.36) if s > 0 else (-0.36, 0.0)), 0.0, 0.34, 0.03), 0.014, 'caisse', plan='bouclier-buffalo')
    with piece(2):
        mitrailleuse(repere(SITE), '7-62')
    return [(TOURELLE, 2, 0, TOUR), (CANON, 1, 1, SITE)]


def details(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    cote = a > 1.0
    for b in (1.40, 0.36, -1.02, -2.22):
        t.trait(np.where(cote & (z > 2.42), x - b, 9.0), BRUN * 0.5, 0.006, 0.55)
    t.trait(np.where((x > 1.75) & (a > 0.72) & (z > 1.8), x - 2.56, 9.0), BRUN * 0.5, 0.007, 0.7)
    t.trait(np.where((x > 1.80) & (z > 2.4), y, 9.0), BRUN * 0.5, 0.006, 0.6)


def buffalo():
    coque_en_v(); bas_et_roues(); avant_et_arriere(); bras_inspection()
    mobiles = tourelleau()
    g = 8700
    P = communs(camo, g, R, L, RJ, '6054 0217', SABLE, rm=0.15, rb=0.19, boulons=10)
    tole_ = peindre_caisse(camo, g + 1, details, boue=(0.5, 1.6))
    P.update({
        'caisse': tole_, 'haut': tole_, 'dessus': tole_, 'chassis': peindre_caisse(SABLE * 0.72, g + 2, boue=(0.5, 1.6), force=1.3), 'essieu': peindre_caisse(SABLE * 0.6, g + 3, boue=(0.3, 1.3), force=1.4),
        'noir': gris(NOIR * 1.4, g + 4, 2.0), 'bras': gris(NOIR * 1.5, g + 5, 2.0), 'chrome': gris(np.array((0.76, 0.77, 0.78)), g + 6), 'acier': gris(ACIER, g + 7, 3.0), 'ouie': gris(NOIR * 0.8, g + 8, 2.0),
        'echappement': gris(ROUILLE * 0.75, g + 9, 3.0), 'optique': peindre_optique(0.095), 'boite-mun': gris(SABLE * 0.62, g + 10, 2.4),
    })
    return P, mobiles

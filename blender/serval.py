# Serval, VBMR léger (E-01) : importé par terrestres.py. Cotes publiques : 6,50 m de long, 2,53 m de large, 2,46 m
# de haut à la caisse (à vérifier) ; le reste relevé sur des photographies.
from roulants import *

R, L, RJ = 0.575, 0.37, 0.30                    # roue
XF, XA, YR = 2.02, -1.78, 1.03                  # essieux
ZR = R + 0.04
SECTIONS = [
    (3.20, [(0.90, 0.72), (1.02, 0.86), (1.04, 1.16), (0.86, 1.42), (0.0, 1.44)]),
    (2.98, [(0.92, 0.66), (1.08, 0.88), (1.12, 1.22), (0.98, 1.49), (0.0, 1.52)]),
    (1.72, [(0.92, 0.60), (1.16, 0.98), (1.20, 1.36), (1.10, 1.74), (0.0, 1.78)]),
    (1.36, [(0.92, 0.60), (1.16, 0.98), (1.20, 1.36), (1.09, 2.37), (0.0, 2.41)]),
    (0.30, [(0.92, 0.60), (1.16, 0.98), (1.20, 1.36), (1.13, 2.42), (0.0, 2.46)]),
    (-3.10, [(0.92, 0.80), (1.16, 0.98), (1.20, 1.36), (1.13, 2.42), (0.0, 2.45)]),
]
CAMO = lambda q: scorpion(q, 2270)


def details(t, q, flou):
    """Joints, soudures, vis ; vitres peintes sous celles en relief, pour le lointain."""
    x, y, z = q.T
    a = np.abs(y)
    cote = a > 1.03
    g = np.array((62, 74, 80)) / 255
    t.trait(np.where(cote, z - 1.362, 9.0), NOIR, 0.004, 0.5)
    t.pose(np.where(cote, poly(x, z, [(1.16, 1.74), (0.72, 1.74), (0.72, 2.08), (1.05, 2.08)]), 9.0), g)
    p = (x > 1.36) & (x < 1.72) & (z > 1.74)
    t.pose(np.where(p, boite(a, z, 0.05, 0.99, 1.86, 2.31, 0.03), 9.0), g)
    toit = z > 2.40
    for b in (0.28, -1.05, -2.30):
        t.trait(np.where(toit, x - b, 9.0), NOIR, 0.004, 0.45)
    for b in np.arange(-3.0, 1.3, 0.145):
        t.pose(np.where(toit, np.hypot(x - b, a - 1.06), 9.0) - 0.008, NOIR, 0.5)
    capot = (x > 1.80) & (z > 1.40) & (a < 0.98)
    t.trait(np.where(capot, a - 0.62, 9.0), NOIR, 0.005, 0.6)
    t.trait(np.where(capot, x - 1.86, 9.0), NOIR, 0.005, 0.6)


def flanc(x, z):
    """Plan du flanc haut, au point (x, z) : u vers l'arrière, v vers le haut (bâbord)."""
    y = np.interp(z, [1.36, 2.40], [1.20, 1.125])
    return face((x, y, z), (-1, 0, 0), (0, -0.072, 1.04))


def flancs():
    P = dict(miroir=True)
    # Porte avant et sa vitre, son cadre biseauté le long du pare-brise.
    f = flanc(1.50, 1.38)
    plaque(f, [(0.0, 0.0), (1.10, 0.0), (1.10, 0.90), (1.04, 0.96), (0.34, 0.96), (0.0, 0.42)], 0.030, 'caisse', plan='porte', pas=(2, 1), **P)
    d = lambda h: (lambda p: f(np.asarray(p, float) + (0, 0, h)))
    plaque(d(0.028), [(0.28, 0.30), (0.88, 0.30), (0.88, 0.80), (0.82, 0.86), (0.50, 0.86), (0.28, 0.52)], 0.045, 'caisse', 'vitre',
           plan='vitre-porte', local=1, creux=(0.055, 0.028), **P)
    for v in (0.10, 0.20, 0.72):
        for s in (1, -1):
            a, b = f((1.085, v, 0.042)), f((1.17, v, 0.042))
            barre(a * (1, s, 1), b * (1, s, 1), 0.020, 'charniere', 6)
    for s in (1, -1):
        a, b = f((0.12, 0.10, 0.03)), f((0.30, 0.10, 0.03))
        anse(a * (1, s, 1), b * (1, s, 1), 0.045, (0, s, 0), 0.011)
        a, b = f((1.24, 0.16, 0.0)), f((1.24, 0.80, 0.0))
        anse(a * (1, s, 1), b * (1, s, 1), 0.07, (0, s, 0), 0.013)
    # Panneaux de blindage du compartiment arrière, trappe et prises.
    g = flanc(0.14, 1.38)
    plaque(g, cadre(0.0, 2.30, 0.0, 1.00, 0.03), 0.045, 'caisse', plan='panneau', c=0.014, pas=(2, 1), **P)
    h = lambda p: g(np.asarray(p, float) + (0, 0, 0.043))
    plaque(h, cadre(0.16, 0.98, 0.14, 0.90, 0.05), 0.014, 'caisse', plan='panneau-1', **P)
    plaque(h, cadre(1.14, 2.16, 0.14, 0.90, 0.05), 0.014, 'caisse', plan='panneau-2', **P)
    for u in (0.08, 1.06, 2.22):
        for v in (0.08, 0.36, 0.64, 0.92):
            plaque(h, rond(0.017, 6, u, v), 0.012, 'boulon', plan='boulon', **P)
    # Coffres d'angle arrière.
    k = flanc(-2.24, 1.34)
    plaque(k, cadre(0.0, 0.90, 0.0, 1.06, 0.02), 0.085, 'caisse', plan='coffre', c=0.02, pas=(2, 1), **P)
    m = lambda p: k(np.asarray(p, float) + (0, 0, 0.083))
    persiennes(m, 0.50, 0.80, 0.52, 0.94, 7, 'caisse', e=0.022, plan='ouie-coffre', **P)
    plaque(m, cadre(0.08, 0.40, 0.10, 0.94, 0.03), 0.012, 'caisse', plan='coffre-porte', **P)
    # Marchepieds et coffres bas entre les roues.
    b = face((1.22, 1.165, 0.60), (-1, 0, 0), (0, 0.0, 1))
    plaque(b, cadre(0.0, 1.02, 0.0, 0.36, 0.02), 0.075, 'caisse', plan='bas-1', c=0.02, pas=(2, 1), **P)
    plaque(b, cadre(1.06, 2.20, 0.0, 0.36, 0.02), 0.075, 'caisse', plan='bas-2', c=0.02, pas=(2, 1), **P)
    c = lambda p: b(np.asarray(p, float) + (0, 0, 0.073))
    plaque(c, cadre(0.10, 0.50, 0.07, 0.24, 0.02), 0.006, 'ouie', 'ouie', plan='marche', c=0.001, **P)
    plaque(c, cadre(0.56, 0.94, 0.07, 0.29, 0.02), 0.012, 'caisse', plan='bas-3', **P)
    for u in (1.16, 1.70):
        plaque(c, cadre(u, u + 0.42, 0.07, 0.29, 0.02), 0.012, 'caisse', plan='bas-4', **P)
        for s in (1, -1):
            a, e = c((u + 0.14, 0.18, 0.012)), c((u + 0.28, 0.18, 0.012))
            anse(a * (1, s, 1), e * (1, s, 1), 0.02, (0, s, 0), 0.008)


def avant():
    # Calandre : la proue taillée, quatre grosses lames, le bouclier et ses optiques.
    f = face((3.205, 0.0, 0.72), (0, 1, 0), (0, 0, 1))
    persiennes(f, -0.52, 0.52, 0.22, 0.66, 4, 'caisse', e=0.13, plan='calandre', biais=0.42)
    for s in (1, -1):
        barre(f((s * 0.54, 0.20, 0.03)), f((s * 0.54, 0.69, 0.03)), 0.035, 'caisse-barre', 6)
    immatriculation(lambda p: f(np.asarray(p, float) + (0, 0.135, 0.02)), 0.05, 0.225)
    # Pointes de proue, de part et d'autre : elles donnent sa mâchoire au Serval.
    L = [(0.74, [(2.96, 0.56), (3.24, 0.56), (3.05, 1.12), (2.80, 1.16)]), (1.02, [(2.96, 0.56), (3.36, 0.56), (3.12, 1.17), (2.80, 1.21)]),
         (1.20, [(2.96, 0.56), (3.27, 0.56), (3.05, 1.15), (2.80, 1.19)]), (1.40, [(2.90, 0.56), (3.08, 0.56), (2.94, 1.02), (2.76, 1.06)])]
    loft(L, 'caisse', 'caisse', 'caisse', pas=(1, 1), plan='pointe-b')
    M = [(z, [(x, -y) for x, y in reversed(c)]) for z, c in L]
    loft(M, 'caisse', 'caisse', 'caisse', pas=(1, 1), plan='pointe-t')
    for s in (1, -1):
        g = face((3.315, s * 0.80, 0.90), (-0.30 * s, 1, 0) if s > 0 else (0.30 * s * -1, 1, 0), (-0.1, 0, 1))
        n = g((0, 0, 1)) - g((0, 0, 0))
        plaque(lambda p: g(np.asarray(p, float) + (0, 0, -0.045)), cadre(-0.16, 0.16, -0.075, 0.075, 0.02), 0.045, 'plastique', 'ouie',
               plan='optiques', creux=(0.012, 0.02), local=0)
        for u, r, c in ((-0.09, 0.052, 'optique'), (0.02, 0.040, 'optique2')):
            tourne(g((u, 0, -0.03)), n, [(0, 0.0), (0, r), (0.03, r * 1.04), (0.034, r)], 'plastique', 12, 'cuve')
            plaque(lambda p, u=u: g(np.asarray(p, float) + (u, 0, 0.0)), rond(r, 12), 0.003, 'plastique', c, c=0.001, plan='phare-' + c, local=0)
        plaque(g, cadre(0.09, 0.14, -0.045, 0.045, 0.01), 0.012, 'plastique', 'feu-orange', plan='clignotant', local=0, c=0.002)
        manille(np.array((3.21, s * 0.40, 0.86)), (1, 0, 0), 0.05)
    # Pare-chocs bas, crochets.
    pave(repere(), 2.92, 3.16, -0.62, 0.62, 0.56, 0.74, 'passage', 'passage', 'passage', plan='sous-proue', pas=(1, 1))
    # Capot : ses deux grilles, ses poignées.
    c = face((2.96, 0.0, 1.523), (0, 1, 0), (-1.26, 0, 0.258))
    plaque(c, [(-0.58, 0.10), (0.58, 0.10), (0.60, 1.08), (-0.60, 1.08)], 0.028, 'caisse', plan='capot', c=0.01, pas=(2, 1))
    d = lambda p: c(np.asarray(p, float) + (0, 0, 0.026))
    plaque(d, [(-0.48, 0.16), (0.48, 0.16), (0.50, 0.62), (-0.50, 0.62)], 0.012, 'caisse', 'grille', plan='grille-capot', c=0.003)
    plaque(d, [(-0.50, 0.70), (0.50, 0.70), (0.52, 1.00), (-0.52, 1.00)], 0.012, 'caisse', 'grille', plan='grille-capot2', c=0.003)
    e = face((2.90, 0.80, 1.505), (0, 1, -0.04), (-1.15, 0, 0.24))
    plaque(e, [(-0.13, 0.05), (0.14, 0.05), (0.20, 1.02), (-0.13, 1.02)], 0.014, 'caisse', 'grille', plan='grille-aile', c=0.003, miroir=True)
    for s in (1, -1):
        anse(d((s * 0.10, 0.05, 0)), d((s * 0.24, 0.05, 0)), 0.03, (0.2, 0, 1), 0.010)


def pare_brise():
    f = face((1.725, 0.0, 1.785), (0, 1, 0), (-0.36, 0, 0.63))
    plaque(f, [(0.0, 0.02), (1.075, 0.02), (1.07, 0.70), (0.0, 0.71)], 0.045, 'caisse', plan='baie', miroir=True, c=0.012, pas=(2, 1))
    g = lambda p: f(np.asarray(p, float) + (0, 0, 0.043))
    plaque(g, cadre(0.025, 1.01, 0.09, 0.65, 0.04), 0.030, 'caisse', 'vitre', plan='pare-brise', local=0, creux=(0.045, 0.022), miroir=True)
    for s in (1, -1):
        a, b = f((0.50, 0.07, 0.085)), f((0.22, 0.42, 0.075))
        barre(a * (1, s, 1), b * (1, s, 1), 0.010, 'plastique', 5)
        a, b = f((0.12, 0.20, 0.072)), f((0.30, 0.60, 0.072))
        barre(a * (1, s, 1), b * (1, s, 1), 0.012, 'plastique', 4)
        # Projecteurs de toit.
        o = np.array((1.36, s * 0.86, 2.41))
        pave(repere(o), -0.04, 0.05, -0.085, 0.085, 0.0, 0.07, 'plastique', 'plastique', plan='proj')


def arriere():
    r = face((-3.105, 0.0, 0.80), (0, -1, 0), (0, 0, 1))
    # Porte arrière : charnières, volant, vis.
    plaque(r, cadre(-0.47, 0.47, 0.14, 1.60, 0.03), 0.04, 'caisse', plan='porte-ar', c=0.012, pas=(2, 1))
    d = lambda h: (lambda p: r(np.asarray(p, float) + (0, 0, h)))
    plaque(d(0.038), cadre(-0.36, 0.36, 0.30, 1.46, 0.05), 0.012, 'caisse', plan='porte-ar2')
    for v in (0.30, 0.72, 1.02, 1.44):
        barre(r((0.50, v - 0.06, 0.05)), r((0.50, v + 0.06, 0.05)), 0.026, 'charniere', 8)
        plaque(d(0.036), cadre(0.32, 0.50, v - 0.035, v + 0.035), 0.022, 'charniere', plan='patte')
    for v in np.arange(0.22, 1.6, 0.15):
        plaque(d(0.038), rond(0.014, 6, -0.42, v), 0.012, 'boulon', plan='boulon')
    tourne(r((-0.08, 0.86, 0.05)), (-1, 0, 0), [(0, 0.0), (0, 0.045), (0.05, 0.04), (0.055, 0.0)], 'charniere', 10, 'pivot')
    barre(r((-0.24, 0.80, 0.09)), r((0.02, 0.88, 0.09)), 0.014, 'charniere', 6)
    # Armoires d'angle : ventilateur à gauche, outils à droite.
    for s in (1, -1):
        C = [(s * a, b) for a, b in ((0.56, 0.36), (1.17, 0.36), (1.14, 1.58), (0.56, 1.58))]
        plaque(r, C if s > 0 else C[::-1], 0.17, 'caisse', plan=f'armoire{s}', c=0.02, pas=(1, 1))
        o = np.array((-3.24, s * 0.80, 0.74))
        # Bouclier arrière et bloc de feux.
        L = [(0.62, [(-3.30, s * 0.62), (-2.90, s * 0.62), (-2.90, s * 1.10), (-3.18, s * 1.10)]),
             (1.14, [(-3.32, s * 0.60), (-2.90, s * 0.60), (-2.90, s * 1.18), (-3.24, s * 1.18)])]
        loft([(z, c if s > 0 else c[::-1]) for z, c in L], 'caisse', 'caisse', 'caisse', plan=f'bouclier{s}')
        for k, (du, c) in enumerate(((-0.13, 'feu-rouge'), (0.0, 'feu-rouge'), (0.12, 'feu-orange'))):
            g = face((-3.318 + 0.02 * abs(k - 0), s * (0.80 + (du if s > 0 else du)), 1.05), (0, -1, 0), (0, 0, 1))
            plaque(g, cadre(-0.055, 0.055, -0.035, 0.035, 0.012), 0.03, 'plastique', c, plan='bloc-' + c, local=0, c=0.004)
        manille(np.array((-3.12, s * 0.50, 0.90)), (-1, 0, 0), 0.05)
    g = d(0.168)
    tourne(r((0.86, 1.28, 0.16)), (-1, 0, 0), [(0, 0.0), (0, 0.15), (0.02, 0.15), (0.03, 0.13)], 'charniere', 18, 'ventilo')
    plaque(lambda p: r(np.asarray(p, float) + (0.86, 1.28, 0.165)), rond(0.13, 18), 0.006, 'ouie', 'helice', plan='helice', local=0, c=0.001)
    barre(r((-0.92, 0.52, 0.21)), r((-0.92, 1.36, 0.21)), 0.017, 'manche', 6)
    plaque(lambda p: r(np.asarray(p, float) + (-0.92, 0.50, 0.20)), [(-0.085, 0.02), (0.0, -0.06), (0.085, 0.02), (0.085, 0.22), (-0.085, 0.22)],
           0.015, 'arme', plan='pelle')
    for v in (0.80, 1.20):
        barre(r((-1.02, v, 0.215)), r((-0.82, v, 0.215)), 0.014, 'plastique', 4)
    immatriculation(lambda p: r(np.asarray(p, float) + (0.0, 0.075, 0.0)), 0.045, 0.225)
    # Marche rabattue.
    for s in (1, -1):
        tuyau([(-3.10, s * 0.36, 0.74), (-3.34, s * 0.34, 0.50), (-3.40, s * 0.30, 0.47)], 0.016, 'anse', 5, plan='tube-anse')
    pave(repere(), -3.46, -3.26, -0.34, 0.34, 0.455, 0.485, 'anse', 'anse', 'anse', plan='marche-ar')


def canon_30(p):
    """Canon court de 30 mm : manchon, frein de bouche, culasse carénée."""
    pave(p, -0.42, 0.22, -0.075, 0.075, -0.075, 0.075, 'arme', 'arme', 'arme', plan='culasse-30')
    o, d = p(np.zeros(3)), p(np.array((1.0, 0, 0))) - p(np.zeros(3))
    tourne(o, d, [(0.22, 0.0), (0.22, 0.058), (0.34, 0.052), (0.36, 0.034), (1.12, 0.030), (1.13, 0.046), (1.17, 0.048), (1.18, 0.034), (1.22, 0.034),
                  (1.23, 0.048), (1.28, 0.046), (1.29, 0.020), (1.24, 0.0)], 'arme', 12, 'canon-30', (4, 3))


def tube_de_missile(p, l, r, sorte='tube-missile'):
    """Tube lance-missile, son bouchon d'avant, ses colliers."""
    o, d = p(np.zeros(3)), p(np.array((1.0, 0, 0))) - p(np.zeros(3))
    tourne(o - d * l / 2, d, [(0, 0.0), (0, r * 1.12), (0.05, r * 1.12), (0.06, r), (l - 0.09, r), (l - 0.08, r * 1.14), (l - 0.01, r * 1.14), (l, r * 1.02), (l, 0.0)],
           sorte, 14, sorte, (3, 2))
    for k in (-0.22, 0.22):
        tourne(o + d * (k * l - 0.02), d, [(0, r), (0, r * 1.10), (0.04, r * 1.10), (0.04, r)], 'arme', 14, 'collier')


def tourelleau(o, arme='12-7', missiles=False):
    """Tourelleau téléopéré : couronne de fumigènes, viseur à gauche, arme au milieu, munitions à droite.
    `arme` : 12-7, 7-62 ou 30 ; `missiles` : deux Akeron MP au flanc du viseur."""
    o = np.asarray(o, float)
    tourne(o - (0, 0, 0.02), (0, 0, 1), [(0, 0.0), (0, 0.40), (0.05, 0.40), (0.07, 0.37), (0.07, 0.0)], 'toit', 24, 'embase', (1, 3))
    with piece(1):
        tourne(o + (0, 0, 0.05), (0, 0, 1), [(0, 0.0), (0, 0.34), (0.05, 0.36), (0.13, 0.36), (0.17, 0.30), (0.17, 0.0)], 'toit', 20,
               'plateau', (1, 4))
        for a in (-75, -50, -25, 0, 25, 50, 75, 105, -105, 130, -130):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            galix(o + (0.31 * c, 0.31 * s, 0.12), a, 14)
        P = repere(o)
        pave(P, -0.24, 0.20, -0.14, 0.14, 0.21, 0.36, 'toit', 'toit', 'toit', plan='selle', pas=(1, 1))
        for s in (1, -1):               # joues du berceau
            f = face(o + (0, s * 0.145, 0.34), (-s, 0, 0), (0, 0, 1))
            C = [(-0.24, -0.05), (0.24, -0.05), (0.16, 0.26), (-0.10, 0.30)]
            plaque(f, C, 0.035, 'toit', plan='joue', pas=(1, 1))
    pivot = o + (0.02, 0, 0.56)
    with piece(2):
        if arme == '30':
            canon_30(repere(pivot))
        else:
            mitrailleuse(repere(pivot), arme, boite=0)
        if missiles:
            for z in (-0.02, 0.17):
                tube_de_missile(repere(pivot + (0.05, 0.62, z)), 1.30, 0.075)
            pave(repere(pivot), -0.20, 0.20, 0.48, 0.56, -0.08, 0.24, 'toit', 'toit', 'toit', plan='rail-missiles')
        q = repere(pivot)
        # Viseur : caisson taillé, deux optiques sous leur casquette.
        L = [(-0.20, [(-0.24, 0.20), (0.20, 0.20), (0.20, 0.46), (-0.24, 0.46)]), (-0.12, [(-0.28, 0.185), (0.30, 0.185), (0.30, 0.50), (-0.28, 0.50)]),
             (0.10, [(-0.28, 0.185), (0.30, 0.185), (0.30, 0.50), (-0.28, 0.50)]), (0.17, [(-0.22, 0.20), (0.24, 0.20), (0.24, 0.47), (-0.22, 0.47)])]
        loft([(z + pivot[2], [(x + pivot[0], y + pivot[1]) for x, y in c]) for z, c in L], 'toit', 'toit', 'toit', plan='viseur')
        g = face(pivot + (0.302, 0.34, -0.01), (0, 1, 0), (0, 0, 1))
        plaque(g, cadre(-0.13, 0.13, -0.085, 0.085, 0.02), 0.03, 'plastique', 'ouie', plan='face-viseur', creux=(0.012, 0.012), local=0)
        for u, r in ((-0.055, 0.052), (0.07, 0.036)):
            plaque(lambda p, u=u: g(np.asarray(p, float) + (u, 0, 0.018)), rond(r, 12), 0.012, 'plastique', 'lentille', plan=f'lentille{r}', local=0, c=0.003)
        # Caisse à munitions et son couloir.
        L = [(-0.24, [(-0.34, -0.50), (0.16, -0.50), (0.16, -0.20), (-0.34, -0.20)]), (0.10, [(-0.38, -0.53), (0.22, -0.53), (0.22, -0.18), (-0.38, -0.18)]),
             (0.15, [(-0.34, -0.50), (0.18, -0.50), (0.18, -0.20), (-0.34, -0.20)])]
        loft([(z + pivot[2], [(x + pivot[0], y + pivot[1]) for x, y in c]) for z, c in L], 'toit', 'toit', 'toit', plan='coffre-mun')
        pave(q, -0.10, 0.06, -0.20, -0.06, 0.02, 0.085, 'arme', 'arme', 'arme', plan='couloir')
        for s in (1, -1):
            barre(pivot + (0, s * 0.10, 0), pivot + (0, s * 0.20, 0), 0.05, 'arme', 8, (1, 2))
    return [(TOURELLE, 2, 0, o), (CANON, 1, 1, pivot)]


def lance_mistral(o):
    """Affût téléopéré à deux Mistral : colonne, bras, optronique entre les tubes."""
    o = np.asarray(o, float)
    tourne(o - (0, 0, 0.02), (0, 0, 1), [(0, 0.0), (0, 0.42), (0.05, 0.42), (0.08, 0.38), (0.08, 0.0)], 'toit', 24, 'embase', (1, 3))
    with piece(1):
        tourne(o + (0, 0, 0.06), (0, 0, 1), [(0, 0.0), (0, 0.33), (0.10, 0.33), (0.14, 0.26), (0.24, 0.20), (0.24, 0.0)], 'toit', 20, 'plateau', (1, 4))
        for s in (1, -1):
            f = face(o + (0, s * 0.20, 0.28), (-s, 0, 0), (0, 0, 1))
            plaque(f, [(-0.20, -0.02), (0.20, -0.02), (0.11, 0.42), (-0.11, 0.42)], 0.05, 'toit', plan='joue', pas=(1, 1))
        pave(repere(o), -0.42, -0.20, -0.18, 0.18, 0.22, 0.52, 'toit', 'toit', 'toit', plan='electronique', pas=(1, 1))
    pivot = o + (0, 0, 0.62)
    with piece(2):
        q = repere(pivot)
        barre(pivot + (0, -0.52, 0), pivot + (0, 0.52, 0), 0.055, 'arme', 10, (1, 2))
        for s in (1, -1):
            tube_de_missile(repere(pivot + (0.10, s * 0.46, 0.0)), 1.92, 0.100)
            pave(q, -0.30, 0.42, s * 0.46 - 0.05, s * 0.46 + 0.05, -0.16, -0.10, 'toit', 'toit', 'toit', plan='rail')
        L = [(-0.13, rectangle(-0.10, 0.26, -0.15, 0.15)), (-0.08, rectangle(-0.16, 0.32, -0.17, 0.17)), (0.14, rectangle(-0.16, 0.32, -0.17, 0.17)),
             (0.19, rectangle(-0.10, 0.26, -0.15, 0.15))]
        loft([(z + pivot[2], [(x + pivot[0], y + pivot[1]) for x, y in c]) for z, c in L], 'toit', 'toit', 'toit', plan='viseur')
        g = face(pivot + (0.322, 0.0, 0.03), (0, 1, 0), (0, 0, 1))
        for u, r in ((-0.07, 0.060), (0.075, 0.040)):
            plaque(lambda p, u=u: g(np.asarray(p, float) + (u, 0, 0.0)), rond(r, 12), 0.02, 'plastique', 'lentille', plan=f'lentille{r}', local=0, c=0.003)
    return [(TOURELLE, 2, 0, o), (CANON, 1, 1, pivot)]


def radar():
    """Quatre panneaux de veille autour d'un pylône, à l'arrière du toit."""
    o = np.array((-1.95, 0.0, 2.45))
    pave(repere(o), -0.30, 0.30, -0.30, 0.30, 0.0, 0.16, 'toit', 'toit', plan='pied-radar', pas=(1, 1))
    tourne(o + (0, 0, 0.16), (0, 0, 1), [(0, 0.0), (0, 0.13), (0.22, 0.10), (0.22, 0.0)], 'toit', 12, 'col-radar')
    L = [(0.38, rectangle(-0.16, 0.16, -0.16, 0.16)), (0.42, rectangle(-0.30, 0.30, -0.30, 0.30)), (0.92, rectangle(-0.22, 0.22, -0.22, 0.22)),
         (0.95, rectangle(-0.18, 0.18, -0.18, 0.18))]
    loft([(z + o[2], [(x + o[0], y + o[1]) for x, y in c]) for z, c in L], 'toit', 'toit', 'toit', plan='tete-radar')
    for a in range(4):
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[a]
        f = face(o + (0.302 * c, 0.302 * s, 0.42), (-s, c, 0), (-0.08 * c, -0.08 * s, 0.50))
        plaque(f, [(-0.25, 0.04), (0.25, 0.04), (0.195, 0.46), (-0.195, 0.46)], 0.03, 'toit', 'panneau-radar', plan='panneau-radar', local=0, pas=(2, 1))


def mat_guerre_electronique():
    """Mât télescopique, sa couronne d'antennes, deux dômes et des fouets."""
    o = np.array((-1.75, 0.0, 2.45))
    pave(repere(o), -0.26, 0.26, -0.26, 0.26, 0.0, 0.20, 'toit', 'toit', plan='pied-mat', pas=(1, 1))
    profil = [(0, 0.0), (0, 0.115), (0.85, 0.115), (0.86, 0.095), (1.60, 0.095), (1.61, 0.075), (2.30, 0.075), (2.31, 0.055), (2.85, 0.055), (2.85, 0.0)]
    tourne(o + (0, 0, 0.18), (0, 0, 1), profil, 'mat', 14, 'mat-ge', (1, 3))
    h = o + (0, 0, 2.55)
    tourne(h, (0, 0, 1), [(0, 0.06), (0.02, 0.24), (0.08, 0.24), (0.10, 0.06)], 'mat', 16, 'couronne-ge')
    for k in range(5):
        a = 2 * math.pi * k / 5
        d = np.array((math.cos(a), math.sin(a), 0.0))
        barre(h + d * 0.22 + (0, 0, 0.05), h + d * 0.52 + (0, 0, 0.05), 0.014, 'plastique', 5)
        for s in (1, -1):
            barre(h + d * 0.52 + (0, 0, 0.05), h + d * 0.52 + (0, 0, 0.05 + s * 0.24), 0.018, 'plastique', 6)
    tourne(h + (0, 0, 0.50), (0, 0, 1), [(-0.02, 0.0), (0, 0.15), (0.16, 0.15), (0.24, 0.11), (0.28, 0.0)], 'dome', 14, 'dome-ge', (1, 2), lisse=True)
    for s in (1, -1):
        tourne((0.0, s * 0.62, 2.45), (0, 0, 1), [(0, 0.0), (0, 0.21), (0.16, 0.21), (0.27, 0.15), (0.32, 0.0)], 'dome', 16, 'dome', (1, 2), lisse=True)
        antenne((-0.62, s * 0.98, 2.42), 2.6)
        antenne((-2.95, s * 0.60, 2.42), 1.7)


def outillage():
    """Galerie du génie : planches, échelle, rouleaux de concertina, coffres de déminage."""
    z = 2.62
    for x in (-2.75, -1.75, -0.75):
        for s in (1, -1):
            barre((x, s * 0.92, 2.42), (x, s * 0.92, z), 0.018, 'plastique', 6)
        barre((x, -0.95, z), (x, 0.95, z), 0.018, 'plastique', 6)
    for s in (1, -1):
        barre((-2.95, s * 0.92, z + 0.02), (-0.55, s * 0.92, z + 0.02), 0.018, 'plastique', 6, (1, 2))
    for y in (0.72, 0.46):                              # plaques de franchissement
        plaque(face((-1.80, y, z + 0.04), (1, 0, 0), (0, 1, 0)), cadre(-1.05, 1.05, -0.115, 0.115), 0.035, 'anse', 'grille', plan='plaque-ptt', pas=(2, 1))
    for y in (-0.80, -0.44):                            # échelle
        barre((-2.90, y, z + 0.05), (-0.60, y, z + 0.05), 0.022, 'galva', 6, (1, 2))
    for x in np.arange(-2.8, -0.6, 0.28):
        barre((x, -0.80, z + 0.05), (x, -0.44, z + 0.05), 0.013, 'galva', 5)
    for x in (-2.45, -1.85, -1.25):                     # rouleaux de concertina
        t = np.linspace(0, 2 * math.pi * 7, 90)
        tuyau(np.stack([x + 0.24 * np.cos(t), 0.0 + 0.24 * np.sin(t), z + 0.05 + 0.032 * t / (2 * math.pi)], 1), 0.007, 'galva', 3, plan='concertina')
    for s in (1, -1):                                   # coffres de toit
        pave(repere(), -0.40, 0.10, s * 0.70 - 0.22, s * 0.70 + 0.22, 2.43, 2.76, 'coffre-vert', 'coffre-vert', plan='coffre-toit', pas=(1, 1))
        anse((-0.22, s * 0.70 - 0.05, 2.76), (-0.08, s * 0.70 - 0.05, 2.76), 0.04, (0, 0, 1), 0.009)


def detection_nrbc():
    """Tête d'analyse, prise d'air filtrée, station météo, fanions de balisage."""
    o = np.array((-1.15, 0.0, 2.45))
    pave(repere(o), -0.42, 0.42, -0.34, 0.34, 0.0, 0.34, 'toit', 'toit', plan='analyse', pas=(1, 1))
    for s in (1, -1):
        persiennes(face(o + (0, s * 0.342, 0.02), (-s, 0, 0), (0, 0, 1)), -0.32, 0.32, 0.05, 0.28, 6, 'toit', e=0.02, plan='ouie-nrbc')
    tourne(o + (0.18, 0, 0.34), (0, 0, 1), [(0, 0.0), (0, 0.10), (0.05, 0.10), (0.07, 0.05), (0.42, 0.05), (0.43, 0.14), (0.50, 0.15), (0.55, 0.10), (0.57, 0.0)], 'mat', 14, 'preleveur', (1, 2))
    for y in (-0.5, 0.5):                               # filtres
        tourne((-2.45, y, 2.45), (0, 0, 1), [(0, 0.0), (0, 0.19), (0.30, 0.19), (0.33, 0.15), (0.33, 0.0)], 'toit', 16, 'filtre-nrbc', (1, 2))
    m = np.array((-0.45, 0.80, 2.43))
    barre(m, m + (0, 0, 1.15), 0.016, 'mat', 6)
    for a in (0, 120, 240):
        d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        barre(m + (0, 0, 1.12), m + (0, 0, 1.12) + d * 0.13, 0.006, 'plastique', 4)
        boule(m + (0, 0, 1.12) + d * 0.14, 0.032, 'plastique', 8, (0, 0))
    for k in range(6):                                  # fanions jaunes dans leur carquois
        x = -3.02 + 0.05 * k
        barre((x, -0.95, 2.36), (x - 0.03, -0.98, 2.98), 0.006, 'plastique', 4)
        for c in (1, -1):
            plaque(face((x - 0.015, -0.965 - 0.004 * (c < 0), 2.80), (c, 0, 0), (0, 0, 1)), cadre(-0.055, 0.055, 0.0, 0.10), 0.003, 'jaune', plan='fanion', c=0.001)


def toit(trappes=((-0.72, 0.42), (-0.72, -0.42), (-1.70, 0.42), (-1.70, -0.42)), mat=True):
    """Trappes, antennes, mât de capteurs, brouilleur."""
    f = face((0, 0, 2.452), (1, 0, 0), (0, 1, 0))
    for x, y in trappes:
        plaque(f, cadre(x - 0.38, x + 0.38, y - 0.30, y + 0.30, 0.08), 0.045, 'toit', plan='trappe', c=0.012)
        for u in (-0.2, 0.2):
            barre(f((x + u - 0.05, y + 0.28 * np.sign(y), 0.05)), f((x + u + 0.05, y + 0.28 * np.sign(y), 0.05)), 0.018, 'charniere', 6)
        anse(f((x - 0.07, y - 0.1, 0.045)), f((x + 0.07, y - 0.1, 0.045)), 0.03, (0, 0, 1))
    pave(repere(), -2.62, -2.22, -0.34, 0.34, 2.44, 2.60, 'toit', 'toit', plan='clim', pas=(1, 1))
    persiennes(face((-2.625, 0, 2.46), (0, -1, 0), (0, 0, 1)), -0.28, 0.28, 0.02, 0.13, 4, 'toit', e=0.015, plan='ouie-clim')
    # Mât : trois capteurs en étoile, un au sommet.
    o = np.array((-2.75, 0.62, 2.44))
    if mat:
        tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.06), (0.03, 0.06), (0.04, 0.028), (0.50, 0.024), (0.50, 0.0)], 'plastique', 8, 'mat', (1, 2))
        boule(o + (0, 0, 0.535), 0.042, 'plastique', 8, (0, 0))
    for a in (90, 210, 330) if mat else ():
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        barre(o + (0, 0, 0.36), o + (0.17 * c, 0.17 * s, 0.34), 0.012, 'plastique', 5)
        boule(o + (0.17 * c, 0.17 * s, 0.375), 0.038, 'plastique', 8, (0, 0))
    pave(repere((-0.10, -0.90, 2.43)), -0.13, 0.13, -0.10, 0.10, 0, 0.20, 'coffre-vert', 'coffre-vert', plan='brouilleur')
    antenne((-0.12, 0.98, 2.42), 1.9)
    antenne((-2.95, -0.92, 2.42), 2.3)


def chassis():
    coque(SECTIONS, [(XF, ZR, 0.70), (XA, ZR, 0.70)], sortes=('caisse', 'toit'), bouts=('caisse', 'caisse'), fond=0.60)
    loft([(0.50, rectangle(-2.9, 2.9, -0.36, 0.36)), (0.78, rectangle(-3.0, 3.0, -0.72, 0.72))], 'passage', None, 'passage', pas=(1, 1))
    for x in (XF, XA):
        train(x, YR, R, L, RJ, rm=0.10, moyeu=0.075)
        aile(x, ZR, 0.70, 1.15, -2, 182, 0.10, 0.045)
    flancs(); avant(); pare_brise(); arriere()
    for s in (1, -1):
        retroviseur((1.92, s * 1.05, 1.66), s, 0.40, 0.20, ((0.12, 0.20, 0.10), (0.0, 0.03, 0.10)))
        barre((1.98, s * 1.08, 1.60), (2.04, s * 1.27, 1.98), 0.012, 'plastique', 5)
        # Protection de l'antenne et butoirs d'angle de toit.
        anse((1.20, s * 0.98, 2.385), (0.82, s * 1.0, 2.40), 0.06, (0, 0, 1), 0.012)


def peintres(graine=2300, numero='6234 0119'):
    c = peindre_caisse(CAMO, graine + 11, details, boue=(0.35, 1.25))
    P = communs(CAMO, graine, R, L, RJ, numero, jante=TERRE_DE_FRANCE * 0.95, boulons=10, rb=0.155, trous=0, rm=0.10)

    def grille(q, flou):
        t = Toile(len(q), TERRE_DE_FRANCE * 0.72, flou)
        t.eclat(0.45 * bruit(q * 62, graine + 21) + 0.12 * bruit(q * 5, graine + 22))
        return t.c

    def helice(q, flou):
        u, v, _ = q.T
        r, a = np.hypot(u, v), np.arctan2(v, u)
        t = Toile(len(q), NOIR * 0.6, flou)
        t.eclat(0.8 * (np.sin(a * 7 + r * 14) > 0.1))
        for k in (0.045, 0.08, 0.112):
            t.trait(r - k, TERRE_DE_FRANCE * 0.8, 0.004, 0.9)
        return t.c

    def lentille(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), np.array((30, 38, 58)) / 255, flou)
        t.pose(np.hypot(u + 0.012, v - 0.014) - 0.012, (0.55, 0.62, 0.72), 0.8)
        return t.c

    P.update({'caisse': c, 'toit': c, 'optique': peindre_optique(0.052), 'optique2': peindre_optique(0.040), 'ouie': gris(NOIR * 0.85, graine + 23, 2.0),
              'grille': grille, 'helice': helice, 'lentille': lentille, 'charniere': gris(TERRE_DE_FRANCE * 0.82, graine + 24, 2.2),
              'caisse-barre': gris(TERRE_DE_FRANCE * 0.9, graine + 28, 2.0),
              'boulon': gris(TERRE_DE_FRANCE * 0.70, graine + 25, 2.0), 'manche': gris(np.array((150, 118, 78)) / 255, graine + 26, 2.5),
              'coffre-vert': gris(VERT_CE * 0.85, graine + 27, 2.0), 'tube-galix': gris(TERRE_DE_FRANCE * 0.42, graine + 29, 2.0)})
    return P


ANNEAU = (0.62, 0.0, 2.45)                       # place du tourelleau
DEVANT = ((-0.72, 0.42), (-0.72, -0.42))


def variante(numero, mobiles):
    """Peintres et pièces mobiles d'une variante, sous son immatriculation."""
    P = peintres(numero=numero)
    P.update({'mat': gris(TERRE_DE_FRANCE * 0.80, 2341, 1.8), 'dome': gris(np.array((206, 204, 192)) / 255, 2342, 1.6), 'jaune': gris(JAUNE, 2343, 1.4),
              'tube-missile': peindre_tube_missile, 'panneau-radar': peindre_panneau_radar})
    return P, mobiles


def peindre_tube_missile(q, flou):
    t = Toile(len(q), VERT_CE * 0.85, flou)
    t.eclat(0.10 * bruit(q * 8, 2351) + 0.06 * bruit(q * 40, 2352))
    return t.c


def peindre_panneau_radar(q, flou):
    """Radôme plat : cadre vissé, trame à peine visible."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((186, 180, 160)) / 255, flou)
    t.eclat(0.05 * np.sign(np.sin(u * 160) * np.sin(v * 160)) + 0.10 * bruit(q * 7, 2353))
    t.trait(poly(u, v, [(-0.235, 0.055), (0.235, 0.055), (0.183, 0.445), (-0.183, 0.445)]), NOIR, 0.004, 0.6)
    return t.c


def serval_vpb():
    chassis()
    toit()
    return peintres(), tourelleau(ANNEAU)


def serval_mct():
    """Appui antichar : tourelleau à deux Akeron MP."""
    chassis(); toit()
    return variante('6234 0342', tourelleau(ANNEAU, missiles=True))


def serval_lad():
    """Lutte anti-drones : canon de 30 mm, radar de veille à quatre faces."""
    chassis(); toit(DEVANT, mat=False); radar()
    return variante('6234 0417', tourelleau(ANNEAU, arme='30'))


def serval_mistral():
    """Sol-air à très courte portée : deux Mistral sur affût téléopéré."""
    chassis(); toit(((-1.70, 0.42), (-1.70, -0.42)))
    return variante('6234 0508', lance_mistral((-0.35, 0.0, 2.45)))


def serval_genie():
    chassis(); toit((), mat=False); outillage()
    return variante('6234 0633', tourelleau(ANNEAU))


def serval_nrbc():
    chassis(); toit((), mat=False); detection_nrbc()
    return variante('6234 0721', tourelleau(ANNEAU))


def serval_ge():
    """Renseignement et guerre électronique : mât d'antennes, dômes."""
    chassis(); toit(((-0.72, 0.42),), mat=False); mat_guerre_electronique()
    return variante('6234 0805', tourelleau(ANNEAU))

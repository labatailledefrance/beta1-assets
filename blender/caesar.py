# CAESAR Mk II (E-01) : importé par terrestres.py. Camion 6 × 6 à capot et cabine blindée à quatre portes, canon de
# 155 mm en route vers l'avant, bêche relevée. Cotes publiques, le reste relevé sur une photographie du constructeur.
from camions import des_deux, peindre_chevron, reservoir
from roulants import *

R, L, RJ = 0.655, 0.40, 0.295                   # roue
AV, AR = 2.75, (-2.02, -3.42)                   # essieux
YR = 1.03
SECTIONS = [
    (4.24, [(0.62, 1.04), (0.70, 1.22), (0.72, 1.50), (0.66, 1.72), (0.0, 1.76)]),
    (4.12, [(0.80, 1.04), (0.92, 1.24), (0.96, 1.52), (0.84, 1.84), (0.0, 1.88)]),
    (3.60, [(0.98, 1.04), (1.12, 1.28), (1.15, 1.58), (0.95, 1.94), (0.0, 1.98)]),
    (2.86, [(1.02, 1.05), (1.23, 1.30), (1.24, 1.64), (1.08, 2.02), (0.0, 2.05)]),
    (2.40, [(1.02, 1.05), (1.25, 1.30), (1.25, 1.64), (1.10, 2.78), (0.0, 2.81)]),
    (0.56, [(1.02, 1.05), (1.25, 1.30), (1.25, 1.64), (1.11, 2.79), (0.0, 2.82)]),
]
SITE = math.radians(8.0)                         # le canon en route
TOURILLON = np.array((-2.90, 0.0, 2.52))
SOL = 1.46                                       # dessus du châssis arrière


def canon_vers(w):
    """Repère du canon en route : origine au tourillon, +X vers la bouche."""
    c, s = math.cos(SITE), math.sin(SITE)
    return np.asarray(w, float) @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) + TOURILLON


def vers(o, n):
    """Plan vertical en `o`, tourné vers `n` (x, y) ; v vers le haut."""
    return face(o, (-n[1], n[0], 0), (0, 0, 1))


def plus(f, u, v, h=0.0):
    return lambda p: f(np.asarray(p, float) + (u, v, h))


def flanc(x, z=1.64):
    """Plan du flanc haut de la cabine (bâbord), u vers l'arrière."""
    return face((x, np.interp(z, [1.64, 2.79], [1.252, 1.107]), z), (-1, 0, 0), (0, -0.145, 1.15))


def details(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    cab = (x > 0.55) & (x < 2.5)
    toit = cab & (z > 2.76)
    for b in np.arange(0.70, 2.4, 0.19):
        t.pose(np.where(toit, np.hypot(x - b, a - 1.03), 9.0) - 0.011, NOIR, 0.6)
    t.trait(np.where(toit, x - 1.46, 9.0), NOIR, 0.005, 0.5)
    cote = cab & (a > 1.05) & (z > 1.36)
    t.trait(np.where(cote, z - 1.50, 9.0), NOIR, 0.005, 0.45)
    # Glaces peintes sous celles en relief, pour le lointain.
    g = np.array((62, 74, 80)) / 255
    t.pose(np.where(cote, poly(x, z, [(2.22, 2.12), (1.62, 2.12), (1.62, 2.66), (2.14, 2.66), (2.22, 2.54)]), 9.0), g)
    t.pose(np.where((x > 2.38) & (x < 2.88) & (z > 2.04), boite(a, z, -1.0, 0.98, 2.14, 2.70, 0.05), 9.0), g)
    # Joint du capot basculant, vis de la calandre.
    t.trait(np.where((x > 2.9) & (a > 0.7) & (z > 1.2), (z - 1.62) - 0.16 * (x - 3.6), 9.0), NOIR, 0.006, 0.6)


def cabine():
    coque(SECTIONS, [(AV, R + 0.07, 0.80)], sortes=('caisse', 'toit'), bouts=('caisse', 'caisse'), fond=0.60, plan='cabine')
    aile(AV, R + 0.07, 0.80, 1.20, 4, 172, l=0.10, e=0.05, sorte='caisse', plan='aile-av')
    M = dict(miroir=True)
    f = flanc(2.40)
    d = lambda h: plus(f, 0, 0, h)
    # Portes : coins du bas coupés, charnières, poignées, vitre de l'avant.
    for C, nom in (([(0.34, -0.06), (0.74, -0.06), (0.92, 0.14), (0.92, 1.10), (0.18, 1.10), (0.09, 0.98), (0.09, 0.20)], 'porte-av'),
                   ([(1.10, -0.06), (1.58, -0.06), (1.76, 0.14), (1.76, 1.10), (1.00, 1.10), (1.00, 0.06)], 'porte-ar')):
        plaque(f, C, 0.034, 'caisse', plan=nom, c=0.010, pas=(2, 1), **M)
        plaque(d(0.032), retrait(C, 0.07), 0.010, 'caisse', plan=nom + '-2', c=0.006, **M)
    plaque(d(0.040), [(0.20, 0.46), (0.80, 0.46), (0.80, 1.03), (0.28, 1.03), (0.20, 0.92)], 0.040, 'caisse', 'vitre', plan='vitre-porte', local=1,
           creux=(0.050, 0.026), **M)
    for u in (0.92, 1.76):
        for v in (0.16, 0.52, 0.94):
            for s, (a, b) in des_deux(d(0.03), (u + 0.02, v - 0.05, 0), (u + 0.02, v + 0.05, 0)):
                barre(a, b, 0.024, 'charniere', 7)
            plaque(d(0.030), cadre(u - 0.12, u + 0.02, v - 0.022, v + 0.022), 0.022, 'charniere', plan='patte', **M)
    for u in (0.20, 1.10):
        for s, (a, b) in des_deux(d(0.04), (u, 0.20, 0), (u + 0.10, 0.08, 0)):
            anse(a, b, 0.045, (0, s, 0), 0.012)
    for s, (a, b) in des_deux(d(0.0), (0.96, 0.16, 0), (0.96, 1.00, 0)):      # montoir entre les portes
        anse(a, b, 0.09, (0, s, 0), 0.013)
    # Caisson à marches, sous les portes.
    for s in (1, -1):
        y0, y1 = sorted((s * 0.80, s * 1.225))
        L_ = [(0.66, rectangle(0.98, 1.80, *sorted((s * 0.84, s * 1.19)))), (0.80, rectangle(0.92, 1.86, y0, y1)), (1.32, rectangle(0.92, 1.86, y0, y1))]
        loft(L_, 'caisse', 'caisse', 'passage', plan=f'caisson{s}')
        k = face((1.39, s * 1.228, 1.05), (-s, 0, 0), (0, 0, 1))
        for u in (-0.30, 0.0, 0.30):
            for v in (-0.12, 0.13):
                plaque(plus(k, u, v), cadre(-0.12, 0.12, -0.095, 0.095, 0.02), 0.012, 'caisse', 'ouie', plan='niche', c=0.004, creux=(0.012, 0.010))
        for x in (1.12, 1.62):
            pave(repere(), x - 0.17, x + 0.17, s * 1.10 - 0.12, s * 1.10 + 0.12, 0.44, 0.475, 'plastique', 'antiderapant', 'plastique', plan='marche')
            for e in (-0.16, 0.16):
                barre((x + e, s * 1.10, 0.46), (x + e * 0.9, s * 1.08, 0.72), 0.014, 'plastique', 5)
        plaque(face((0.72, s * 1.253, 1.44), (-s, 0, 0), (0, 0, 1)), cadre(-0.05, 0.05, -0.022, 0.022), 0.012, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)


def dos():
    """Face arrière de la cabine : panneau, grille, échelle, échappement et filtre à air."""
    f = face((0.555, 0.0, 1.50), (0, -1, 0), (0, 0, 1))
    plaque(f, cadre(-0.62, 0.62, 0.10, 1.10, 0.06), 0.026, 'caisse', plan='dos', c=0.010, pas=(2, 1))
    persiennes(plus(f, 0, 0, 0.024), -0.42, 0.42, 0.30, 0.62, 6, 'caisse', e=0.022, plan='grille-dos')
    for u in (-0.52, 0.52):
        for v in (0.20, 0.60, 1.00):
            plaque(plus(f, u, v, 0.024), rond(0.018, 6), 0.012, 'charniere', plan='boulon')
    for s in (1, -1):
        pave(repere((0.50, s * 0.78, 2.62)), -0.05, 0.06, -0.08, 0.08, 0.0, 0.11, 'plastique', 'plastique', 'plastique', plan='feu-travail')
        plaque(face((0.449, s * 0.78, 2.675), (0, -1, 0), (0, 0, 1)), cadre(-0.065, 0.065, -0.042, 0.042), 0.006, 'plastique', 'feu-blanc', plan='glace-travail', local=0, c=0.002)
    tuyau([(0.40, -0.86, 1.20), (0.40, -0.86, 2.62), (0.36, -0.86, 2.78), (0.24, -0.88, 2.86)], 0.060, 'echappement', 9, plan='echappement', pas=(1, 2))
    for z in (1.9, 2.4):
        barre((0.40, -0.86, z), (0.56, -0.86, z), 0.016, 'charniere', 5)
    tourne((0.38, 0.86, 2.10), (0, 0, 1), [(0, 0.0), (0, 0.13), (0.50, 0.13), (0.53, 0.10), (0.60, 0.10), (0.62, 0.16), (0.72, 0.16), (0.76, 0.09), (0.76, 0.0)], 'plastique', 14,
           'filtre', (3, 3))


def capot():
    """Pare-brise d'un seul tenant, visière, capot relevé d'un bossage, prises d'air, calandre."""
    o, h = np.array((2.862, 0.0, 2.055)), np.array((2.402, 0.0, 2.815))
    l = float(np.linalg.norm(h - o))
    f = face(o, (0, 1, 0), h - o)
    plaque(f, [(-1.06, 0.01), (1.06, 0.01), (1.075, l - 0.03), (-1.075, l - 0.03)], 0.030, 'caisse', plan='baie', c=0.010, pas=(2, 1))
    plaque(plus(f, 0, 0, 0.028), [(-1.00, 0.08), (1.00, 0.08), (1.02, 0.14), (1.00, l - 0.16), (-1.00, l - 0.16), (-1.02, 0.14)], 0.034, 'plastique', 'vitre', plan='pare-brise',
           local=0, creux=(0.045, 0.022), pas=(2, 1))
    for u in (-0.72, -0.24, 0.24, 0.72):        # essuie-glaces
        barre(f((u + 0.10, 0.06, 0.05)), f((u - 0.02, 0.20, 0.062)), 0.011, 'plastique', 5)
        barre(f((u - 0.22, 0.15, 0.058)), f((u + 0.20, 0.24, 0.058)), 0.012, 'plastique', 4)
    L_ = [(2.70, [(2.30, -1.09), (2.52, -1.07), (2.60, -0.80), (2.60, 0.80), (2.52, 1.07), (2.30, 1.09)]),
          (2.79, [(2.30, -1.09), (2.54, -1.07), (2.63, -0.80), (2.63, 0.80), (2.54, 1.07), (2.30, 1.09)]),
          (2.86, [(2.30, -1.02), (2.46, -1.00), (2.52, -0.78), (2.52, 0.78), (2.46, 1.00), (2.30, 1.02)])]
    loft(L_, 'caisse', 'toit', 'plastique', plan='visiere')
    for y in np.linspace(-0.74, 0.74, 7):       # ajours de la visière
        plaque(vers((2.632, y, 2.745), (1, 0)), cadre(-0.085, 0.085, -0.02, 0.02, 0.008), 0.003, 'ouie', 'ouie', plan='ajour', c=0.0005)
    for s in (1, -1):
        pave(repere((2.40, s * 0.92, 2.86)), -0.05, 0.05, -0.10, 0.10, 0.0, 0.055, 'plastique', 'plastique', plan='feu-toit')
        plaque(vers((2.451, s * 0.92, 2.887), (1, 0)), cadre(-0.08, 0.08, -0.018, 0.018), 0.004, 'plastique', 'feu-blanc', plan='veilleuse', local=0, c=0.001)
    # Bossage du capot, en deux pans, et ses poignées.
    b = face((2.98, 0.0, 2.010), (0, 1, 0), (0.62, 0, -0.062))
    P = np.array([(-0.90, 0.02), (-0.80, 0.62), (0.80, 0.62), (0.90, 0.02)])
    g = lambda p: b(np.asarray(p, float) * (1, 1, -1))
    plaque(g, P, 0.075, 'caisse', plan='bossage', c=0.022, pas=(2, 1))
    c = face((3.60, 0.0, 1.948), (0, 1, 0), (0.52, 0, -0.10))
    g2 = lambda p: c(np.asarray(p, float) * (1, 1, -1))
    plaque(g2, [(-0.80, 0.0), (-0.68, 0.50), (0.68, 0.50), (0.80, 0.0)], 0.075, 'caisse', plan='bossage-2', c=0.022, pas=(2, 1))
    for s in (1, -1):
        # Ouïes de part et d'autre : grille noire au pied du pare-brise, lames en biais au flanc du capot.
        w = face((3.02, s * 1.232, 1.70), (-0.74 * s, 0.10, 0.05 * s), (0, -0.17 * s, 0.37))
        plaque(w, cadre(-0.20, 0.20, 0.04, 0.22, 0.04), 0.022, 'plastique', 'grille', plan='ouie-capot', c=0.004, creux=(0.014, 0.010))
        k = vers((3.60, s * 1.145, 1.42), (0.13, s))
        plaque(k, [(-0.17, -0.20), (0.17, -0.20), (0.17, 0.12), (-0.17, 0.12)], 0.016, 'caisse', 'ouie', plan='flanc-capot', c=0.004, creux=(0.02, 0.012))
        for i in range(5):
            v = -0.18 + 0.065 * i
            poutre(k((-0.15, v, 0.012)), k((0.15, v + 0.05, 0.012)), 0.022, 0.030, 'caisse', haut=k((0, 0, 1)) - k((0, 0, 0)), plan='lamelle')
        retroviseur((2.44, s * 1.16, 2.60), s, 0.44, 0.22, ((0.16, 0.12, 0.04), (0.02, 0.16, -0.20)))
        barre((2.50, s * 1.17, 2.02), (2.62, s * 1.42, 2.24), 0.013, 'plastique', 5)
        plaque(vers((2.66, s * 1.44, 2.12), (1, 0)), cadre(-0.10, 0.10, -0.08, 0.08, 0.03), 0.05, 'plastique', plan='retro-bas')
    # Calandre : quatre lames larges sous la lèvre du capot.
    f = vers((4.242, 0.0, 1.10), (1, 0))
    persiennes(f, -0.60, 0.60, 0.10, 0.58, 4, 'caisse', e=0.09, plan='calandre', biais=0.45)
    for s in (1, -1):
        barre(f((s * 0.62, 0.08, 0.02)), f((s * 0.62, 0.60, 0.02)), 0.030, 'caisse', 6)
    poutre(f((-0.64, 0.61, 0.03)), f((0.64, 0.61, 0.03)), 0.12, 0.05, 'caisse', haut=(0, 0, 1), plan='levre')


def bouclier():
    """Pare-chocs taillé, phares sous treillis, treuil, manilles, marches."""
    P = np.array([(3.66, -1.16), (4.06, -1.24), (4.46, -0.80), (4.50, -0.48), (4.50, 0.48), (4.46, 0.80), (4.06, 1.24), (3.66, 1.16)])
    m = np.array((3.9, 0.0))
    k = lambda e: [tuple(x) for x in m + (P - m) * e]
    loft([(0.70, k(0.90)), (0.80, k(1.0)), (1.14, k(1.0)), (1.22, k(0.94))], 'caisse', 'caisse', 'passage', plan='bouclier', pas=(1, 1))
    f = vers((4.502, 0.0, 0.80), (1, 0))
    plaque(f, cadre(-0.34, 0.34, 0.04, 0.30, 0.03), 0.014, 'caisse', 'ouie', plan='treuil', creux=(0.02, 0.012))
    for v in (0.10, 0.24):
        p, q = f((-0.26, v, 0.03)), f((0.26, v, 0.03))
        barre(p, q, 0.024, 'galva', 8)
    for s in (1, -1):
        barre(f((s * 0.28, 0.06, 0.03)), f((s * 0.28, 0.28, 0.03)), 0.024, 'galva', 8)
        plaque(plus(f, s * 0.41, 0.17), cadre(-0.045, 0.045, -0.14, 0.14, 0.02), 0.030, 'plastique', plan='chape')
        manille(np.array((4.53, s * 0.41, 0.98)), (1, 0, 0), 0.062)
        # Phare et clignotant au fond d'une niche, treillis de tôle découpée devant.
        n = np.array((0.44, 0.40 * s)); n = n / np.linalg.norm(n)
        g = vers((4.262, s * 1.022, 0.97), n)
        plaque(g, cadre(-0.26, 0.26, -0.13, 0.13, 0.03), 0.018, 'caisse', 'ouie', plan='niche-phare', creux=(0.018, 0.016))
        for u, r, c in ((-0.10 * s, 0.088, 'optique'), (0.10 * s, 0.062, 'optique2')):
            plaque(plus(g, u, 0, 0.002), rond(r, 14), 0.010, 'plastique', c, plan='phare-' + c, local=0, c=0.002)
        plaque(plus(g, 0.20 * s, 0.06, 0.002), cadre(-0.035, 0.035, -0.045, 0.045), 0.012, 'plastique', 'feu-orange', plan='clignotant', local=0, c=0.002)
        for i, (a, b) in enumerate((((-0.25, -0.12), (-0.08, 0.12)), ((-0.08, 0.12), (0.06, -0.12)), ((0.06, -0.12), (0.25, 0.10)), ((-0.25, 0.03), (0.25, -0.02)))):
            poutre(g((*a, 0.030)), g((*b, 0.030)), 0.014, 0.026, 'caisse', haut=g((0, 0, 1)) - g((0, 0, 0)), plan=f'treillis{i}')
        # Niches triangulaires des côtés, marche sous le bouclier.
        j = vers((3.86, s * 1.204, 0.97), (-0.19, 0.98 * s))
        plaque(j, [(-0.13, -0.11), (0.13, -0.11), (0.13, 0.11), (-0.13, 0.11)], 0.012, 'caisse', 'ouie', plan='niche-cote', creux=(0.016, 0.010))
        pave(repere(), 3.68, 4.06, s * 1.02 - 0.14, s * 1.02 + 0.14, 0.42, 0.455, 'plastique', 'antiderapant', 'plastique', plan='marche-av')
        for x in (3.70, 4.04):
            barre((x, s * 1.02, 0.44), (x, s * 1.00, 0.76), 0.018, 'plastique', 5)
    immatriculation(plus(f, 0.0, -0.045, 0.002), 0.045, 0.22)
    pave(repere(), 4.10, 4.40, -0.50, 0.50, 0.58, 0.74, 'passage', 'passage', 'passage', plan='sabot')


# ---------------------------------------------------------------------------
# Châssis et plateforme de tir.


def chassis():
    for s in (1, -1):
        pave(repere(), -4.40, 4.10, s * 0.42 - 0.045, s * 0.42 + 0.045, 0.95, 1.24, 'chassis', 'chassis', 'chassis', plan='longeron', pas=(1, 1))
    for x in (-4.3, -2.72, -1.0, 0.4, 2.1):
        pave(repere(), x - 0.06, x + 0.06, -0.38, 0.38, 0.97, 1.20, 'chassis', 'chassis', 'chassis', plan='traverse')
    pave(repere(), 2.0, 3.9, -0.34, 0.34, 0.72, 1.07, 'passage', 'passage', 'passage', plan='moteur', pas=(1, 1))
    barre((AR[1], 0, 0.72), (2.4, 0, 0.80), 0.05, 'essieu', 8, (0, 2))
    for x in (AV, *AR):
        train(x, YR, R, L, RJ, rm=0.13, moyeu=0.09, creux=0.05 if x > 0 else 0.11)
    r = R + 0.115
    for s in (1, -1):
        tuyau([(-2.72 + u, s * 0.56, 0.74 + 0.22 * (1 - (abs(u) / 0.80) ** 2)) for u in (-0.80, -0.4, 0, 0.4, 0.80)], 0.055, 'essieu', 6, plan='lames')
        tuyau([(AV + u, s * 0.52, 0.84 + 0.14 * (abs(u) / 0.62) ** 2) for u in (-0.62, -0.3, 0, 0.3, 0.62)], 0.045, 'essieu', 6, plan='lames')
        # Réservoir noir nervuré, bouteille d'air au bout clair.
        reservoir(-0.86, 0.34, s * 0.92, 0.93, 0.56, 0.62, 'plastique')
        for x in np.linspace(-0.62, 0.10, 4):
            pave(repere(), x - 0.03, x + 0.03, *sorted((s * 1.19, s * 1.222)), 0.70, 1.16, 'plastique', 'plastique', 'plastique', plan='nervure-reservoir')
        tourne((0.42, s * 0.90, 0.95), (1, 0, 0), [(0, 0.0), (0, 0.18), (0.05, 0.25), (0.38, 0.25), (0.43, 0.20), (0.45, 0.0)], 'galva', 18, 'bouteille', (2, 3))
        # Garde-boue des essieux arrière.
        for x, a0, a1 in ((AR[0], 4, 172), (AR[1], 8, 176)):
            A = [np.array([(x + k * math.cos(b), s * y, R + 0.03 + k * math.sin(b)) for y, k in ((0.80, r), (1.21, r), (1.24, r - 0.03), (1.24, r - 0.085),
                                                                                                 (1.215, r - 0.03), (0.80, r - 0.02), (0.80, r))])
                 for b in np.radians(np.linspace(a0, a1, 11))]
            peau(A, 'garde-boue', 'caisse', (2, 3))


def caissons():
    """Munitions de part et d'autre, coffres sur les essieux arrière, lisse et potence, projecteur, feux."""
    pave(repere(), -4.30, 0.48, -0.78, 0.78, 1.24, SOL, 'caisse', 'antiderapant', 'passage', plan='faux-chassis', pas=(1, 1))
    for s in (1, -1):
        y0, y1 = sorted((s * 0.74, s * 1.235))
        pave(repere(), -2.10, 0.30, y0, y1, 1.50, 2.12, 'caisse', 'antiderapant', 'passage', plan='munitions', pas=(1, 1))
        f = face((-0.90, s * 1.237, 1.52), (-s, 0, 0), (0, 0, 1))
        for u in (-0.60, 0.60):
            plaque(plus(f, u, 0), cadre(-0.585, 0.585, 0.02, 0.57, 0.05), 0.034, 'caisse', plan='panneau-mun', c=0.022, pas=(2, 1))
            for w in (-0.44, 0.44):             # verrous
                plaque(plus(f, u + w, 0.10, 0.032), cadre(-0.03, 0.03, -0.05, 0.05), 0.014, 'charniere', plan='verrou')
        g = face((-2.103, s * 0.99, 1.80), (0, -1, 0), (0, 0, 1))       # culots des obus dans leur râtelier
        plaque(g, cadre(-0.21, 0.21, -0.26, 0.26, 0.02), 0.012, 'caisse', 'ouie', plan='ratelier', creux=(0.018, 0.010))
        for u in (-0.10, 0.10):
            for v in (-0.16, 0.0, 0.16):
                tourne(g((u, v, 0.0)), (-1, 0, 0), [(0, 0.0), (0, 0.070), (0.05, 0.066), (0.05, 0.0)], 'obus', 12, 'culot')
        # Lisse au-dessus des munitions, plaque ajourée contre la cabine, projecteur dans son cadre.
        poutre((-2.10, s * 1.18, 2.24), (0.42, s * 1.18, 2.24), 0.06, 0.05, 'caisse', plan='lisse')
        for x in (-2.06, -0.90, 0.26):
            barre((x, s * 1.18, 2.11), (x, s * 1.18, 2.24), 0.022, 'caisse', 5)
        k = face((0.42, s * 1.205, 1.30), (-s, 0, 0), (0, 0, 1))
        plaque(k, [(-0.09, 0.0), (0.09, 0.0), (0.09, 0.98), (-0.09, 0.98)], 0.022, 'caisse', plan='potence', pas=(1, 1))
        for v in (0.12, 0.24, 0.40, 0.52, 0.72, 0.84):
            plaque(plus(k, 0.0, v, 0.021), rond(0.030, 10), 0.002, 'ouie', 'ouie', plan='trou', c=0.0004)
        # Coffres au-dessus des essieux arrière, leur rail de feux.
        pave(repere(), -4.22, -2.16, *sorted((s * 0.80, s * 1.235)), 1.44, 1.72, 'caisse', 'antiderapant', 'passage', plan='coffre-ar', pas=(1, 1))
        h = face((-3.19, s * 1.237, 1.58), (-s, 0, 0), (0, 0, 1))
        for u in (-0.52, 0.52):
            plaque(plus(h, u, 0), cadre(-0.48, 0.48, -0.11, 0.11, 0.02), 0.016, 'caisse', plan='porte-ar-coffre', pas=(2, 1))
            plaque(plus(h, u + 0.30, 0.0, 0.014), cadre(-0.05, 0.05, -0.03, 0.03, 0.01), 0.004, 'ouie', 'ouie', plan='poignee', c=0.001)
        plaque(plus(h, 0.98, -0.02), cadre(-0.045, 0.045, -0.022, 0.022), 0.012, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)
        # Sièges des servants, repliés contre la plateforme.
        pave(repere((-3.95, s * 0.98, 1.72)), -0.20, 0.20, -0.17, 0.17, 0.10, 0.17, 'plastique', 'plastique', 'plastique', plan='assise')
        pave(repere((-4.16, s * 0.98, 1.72)), -0.03, 0.03, -0.17, 0.17, 0.16, 0.56, 'plastique', 'plastique', 'plastique', plan='dossier')
        barre((-3.95, s * 0.98, 1.70), (-3.95, s * 0.98, 1.84), 0.035, 'charniere', 6)
        # Traverse arrière : feux, chevrons.
        t = face((-4.424, s * 0.98, 1.26), (0, -1, 0), (0, 0, 1))
        pave(repere(), -4.42, -4.30, *sorted((s * 0.70, s * 1.24)), 1.08, 1.44, 'caisse', 'caisse', 'caisse', plan='traverse-ar')
        plaque(plus(t, 0, 0.07), cadre(-0.25, 0.25, -0.07, 0.07), 0.010, 'plastique', 'chevron', plan='chevron', local=0, c=0.002)
        for i, c in enumerate(('feu-rouge', 'feu-rouge', 'feu-orange')):
            plaque(plus(t, s * (0.09 * i - 0.09) * -1, -0.10), cadre(-0.038, 0.038, -0.045, 0.045, 0.01), 0.028, 'plastique', c, plan='bloc-' + c, local=0, c=0.004)
        b = face((AR[1] - 0.80, s * YR, 1.02), (0, -1, 0), (0.12, 0, 1))
        for e in (1, -1):
            plaque(lambda p, e=e: b(np.asarray(p, float) * (e, 1, e)), cadre(-0.21, 0.21, -0.60, 0.0), 0.012, 'plastique', plan='bavette', pas=(2, 1))
    o = np.array((-1.50, 1.18, 2.26))           # projecteur, à bâbord
    barre(o, o + (0, 0, 0.12), 0.025, 'caisse', 6)
    g = vers(o + (0.0, 0.0, 0.30), (0.8, 0.6))
    plaque(g, cadre(-0.13, 0.13, -0.19, 0.19, 0.03), 0.05, 'caisse', 'feu-blanc', plan='projecteur', local=0, creux=(0.03, 0.012))
    plaque(lambda p: g(np.asarray(p, float) * (-1, 1, -1)), cadre(-0.13, 0.13, -0.19, 0.19, 0.03), 0.03, 'caisse', plan='dos-projecteur')
    q = np.array((-3.30, 1.02, 1.72))           # boîtier ajouré du calculateur
    pave(repere(q), -0.16, 0.16, -0.14, 0.14, 0.06, 0.38, 'caisse', 'caisse', 'caisse', plan='boitier', pas=(1, 1))
    for u in (-0.08, 0.0, 0.08):
        for v in (0.14, 0.22, 0.30):
            plaque(plus(vers(q + (0.162, 0, 0), (1, 0)), u, v), rond(0.024, 8), 0.002, 'ouie', 'ouie', plan='trou-b', c=0.0004)
    barre(q, q + (0, 0, 0.08), 0.04, 'charniere', 8)


def beche():
    """Bêche relevée : bras, lame nervurée à dents, vérins."""
    for s in (1, -1):
        poutre((-4.24, s * 0.52, 1.10), (-4.86, s * 0.62, 0.98), 0.12, 0.20, 'vert', plan='bras-beche')
        barre((-4.18, s * 0.52, 1.60), (-4.52, s * 0.56, 1.36), 0.055, 'vert', 10, (1, 2))
        barre((-4.52, s * 0.56, 1.36), (-4.84, s * 0.60, 1.14), 0.032, 'galva', 10)
        pave(repere(), -4.28, -4.12, s * 0.52 - 0.09, s * 0.52 + 0.09, 0.95, 1.70, 'vert', 'vert', 'vert', plan='chape-beche', pas=(1, 1))
    f = face((-4.96, 0.0, 0.72), (0, -1, 0), (-0.28, 0, 1.0))
    C = [(-1.08, 0.08), (-0.98, 0.0), (0.98, 0.0), (1.08, 0.08), (1.02, 0.62), (0.88, 0.70), (-0.88, 0.70), (-1.02, 0.62)]
    plaque(f, C, 0.030, 'vert', plan='lame', pas=(2, 1))
    plaque(lambda p: f(np.asarray(p, float) * (-1, 1, -1)), C, 0.030, 'vert', plan='lame-dos', pas=(2, 1))
    for u in (-0.72, -0.24, 0.24, 0.72):
        poutre(f((u, 0.04, 0.045)), f((u, 0.66, 0.045)), 0.05, 0.05, 'vert', haut=(-1, 0, 0), plan='nervure-lame')
    poutre(f((-0.94, 0.62, 0.05)), f((0.94, 0.62, 0.05)), 0.07, 0.06, 'vert', haut=(-1, 0, 0), plan='rive-lame')
    for u in np.linspace(-0.90, 0.90, 7):       # dents
        plaque(f, [(u - 0.07, 0.01), (u - 0.025, -0.12), (u + 0.025, -0.12), (u + 0.07, 0.01)], 0.028, 'vert', plan='dent')
        plaque(lambda p: f(np.asarray(p, float) * (-1, 1, -1)), [(u - 0.07, 0.01), (u - 0.025, -0.12), (u + 0.025, -0.12), (u + 0.07, 0.01)], 0.028, 'vert', plan='dent-dos')
    immatriculation(plus(f, 0.0, 0.34, 0.032), 0.045, 0.22)


def affut():
    """Canon de 155 mm de 52 calibres sur son affût ; rend les pièces mobiles."""
    o = np.array((-2.90, 0.0, SOL))
    with piece(1):
        tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.60), (0.06, 0.62), (0.12, 0.58), (0.14, 0.0)], 'caisse', 26, 'sellette', (1, 2))
        for s in (1, -1):                       # flasques et tourillons
            f = face((-2.90, s * 0.36, 1.58), (-s, 0, 0), (0, 0, 1))
            C = np.array([(-0.46, 0.0), (0.46, 0.0), (0.34, 0.62), (0.20, 1.06), (-0.16, 1.06), (-0.34, 0.62)]) * (s, 1)
            C = C if s > 0 else C[::-1]
            plaque(f, C, 0.07, 'caisse', plan=f'flasque{s}', c=0.014, pas=(1, 1))
            plaque(lambda p, f=f: f(np.asarray(p, float) * (-1, 1, -1)), (C * (-1, 1))[::-1], 0.03, 'caisse', plan=f'flasque-dos{s}', pas=(1, 1))
            tourne((-2.90, s * 0.42, TOURILLON[2]), (0, s, 0), [(0, 0.0), (0, 0.13), (0.05, 0.13), (0.07, 0.10), (0.07, 0.0)], 'charniere', 14, 'tourillon')
            barre((-2.44, s * 0.40, 1.72), canon_vers((1.15, s * 0.24, -0.16)), 0.062, 'vert', 12, (1, 2))    # équilibreurs
            barre(canon_vers((0.75, s * 0.29, -0.24)), canon_vers((1.30, s * 0.23, -0.14)), 0.036, 'galva', 10)
        # Poste du pointeur, à bâbord : écran, volant, lunette.
        pave(repere((-3.18, 0.56, 1.60)), -0.12, 0.12, -0.09, 0.09, 0.0, 0.62, 'caisse', 'caisse', 'caisse', plan='pupitre', pas=(1, 1))
        plaque(face((-3.302, 0.56, 2.08), (0, -1, 0), (0, 0, 1)), cadre(-0.075, 0.075, -0.06, 0.06, 0.01), 0.02, 'plastique', 'vitre', plan='ecran', local=0, creux=(0.012, 0.006))
        tourne((-3.18, 0.655, 1.92), (0, 1, 0), [(0, 0.02), (0.04, 0.02), (0.04, 0.10), (0.06, 0.11), (0.07, 0.10), (0.06, 0.0)], 'charniere', 14, 'volant')
        pave(repere((-2.95, 0.55, 2.52)), -0.09, 0.09, -0.07, 0.07, 0.0, 0.24, 'vert', 'vert', 'vert', plan='lunette')
    p = canon_vers
    with piece(2):
        d = p((1, 0, 0)) - p((0, 0, 0))
        # Berceau, freins et récupérateur au-dessus du tube.
        pave(p, -0.95, 1.55, -0.20, 0.20, -0.30, -0.10, 'caisse', 'caisse', 'caisse', plan='berceau', pas=(1, 1))
        for x in (-0.42, 0.55, 1.42):
            pave(p, x - 0.07, x + 0.07, -0.235, 0.235, -0.28, 0.24, 'caisse', 'caisse', 'caisse', plan='collier', pas=(1, 1))
        for y, z, r, x0, x1 in ((0.10, 0.24, 0.062, -0.75, 1.70), (-0.10, 0.24, 0.062, -0.75, 1.70)):
            tourne(p((x0, y, z)), d, [(0, 0.0), (0, r), (0.04, r * 1.1), (0.10, r * 1.1), (0.12, r), (x1 - x0 - 0.12, r), (x1 - x0 - 0.10, r * 1.1), (x1 - x0, r * 1.1), (x1 - x0, 0.0)],
                   'vert', 14, 'frein', (2, 3))
        tube = [(-0.98, 0.0), (-0.98, 0.135), (0.40, 0.142), (1.60, 0.132), (1.64, 0.118), (3.4, 0.106), (5.2, 0.094), (6.95, 0.086), (6.95, 0.0)]
        tourne(p((0, 0, 0)), d, tube, 'tube', 22, 'tube', (3, 5))
        # Culasse à vis, bloc-culasse, refouloir et son tambour de charges.
        pave(p, -1.36, -0.92, -0.20, 0.20, -0.21, 0.21, 'acier', 'acier', 'acier', plan='culasse', pas=(1, 1))
        tourne(p((-1.36, 0, 0)), -d, [(0, 0.0), (0, 0.13), (0.06, 0.13), (0.08, 0.10), (0.10, 0.10), (0.10, 0.0)], 'acier', 16, 'bouchon-culasse')
        barre(p((-1.18, 0.21, 0.10)), p((-1.42, 0.30, 0.22)), 0.018, 'acier', 7)
        pave(p, -1.95, -0.60, -0.52, -0.38, -0.12, 0.02, 'vert', 'vert', 'vert', plan='refouloir', pas=(1, 1))
        barre(p((-1.90, -0.45, 0.05)), p((-0.70, -0.45, 0.05)), 0.048, 'galva', 10, (1, 2))
        # Radar de vitesse initiale, à cheval sur le berceau.
        pave(p, 1.10, 1.34, -0.17, 0.17, 0.32, 0.50, 'vert', 'vert', 'vert', plan='radar-v0')
        plaque(face(p((1.342, 0, 0.41)), (0, 1, 0), (0, 0, 1)), cadre(-0.14, 0.14, -0.07, 0.07, 0.01), 0.008, 'plastique', plan='face-radar')
        # Frein de bouche sous sa housse, bouchon orange.
        t = np.linspace(0, 2 * math.pi, 17)
        A = []
        for i, (x, r) in enumerate(((6.62, 0.0), (6.62, 0.100), (6.68, 0.112), (6.80, 0.150), (7.02, 0.170), (7.24, 0.160), (7.46, 0.176), (7.70, 0.166), (7.92, 0.172), (8.04, 0.150),
                                    (8.08, 0.110), (8.08, 0.0))):
            g = np.stack([0 * t + x * 6.0, np.cos(t) * 1.7, np.sin(t) * 1.7], 1)
            k = r * (1 + 0.10 * bruit(g, 2717) * (1 < i < 10))
            k[-1] = k[0]
            A.append(p(np.stack([0 * t + x, k * np.cos(t), k * np.sin(t)], 1)))
        peau(A, 'housse', 'housse', (2, 3), lisse=True)
        tuyau([p((6.70, 0.128 * math.cos(b), 0.128 * math.sin(b))) for b in np.linspace(0, 2 * math.pi, 13)], 0.010, 'plastique', 5, plan='tube-plastique')
        tourne(p((8.075, 0, 0)), d, [(0, 0.0), (0, 0.060), (0.03, 0.055), (0.035, 0.0)], 'orange', 14, 'bouchon-bouche')
    return [(TOURELLE, 2, 0, o), (CANON, 1, 1, TOURILLON)]


def peindre_housse(q, flou):
    """Housse de toile enduite : plis, poussière sur les crêtes."""
    t = Toile(len(q), np.array((46, 51, 58)) / 255, flou)
    k = bruit(q * (2.2, 9.0, 9.0), 2721)
    t.eclat(0.30 * k + 0.14 * bruit(q * (6.0, 22.0, 22.0), 2722) + 0.05 * bruit(q * 60, 2723))
    t.c += (np.array((112, 106, 96), np.float32) / 255 - t.c) * np.clip(k * 0.35, 0, 0.3)[:, None].astype(np.float32)
    return t.c


def peindre_antiderapant(q, flou):
    """Tôle striée sablée."""
    t = Toile(len(q), TERRE_DE_FRANCE * 0.72, flou)
    t.eclat(0.10 * bruit(q * 45, 2731) + 0.08 * bruit(q * 5, 2732))
    k = np.clip(0.2 + 0.6 * bruit(q * 2.3, 2733), 0, 0.45)
    t.c += (BOUE.astype(np.float32) * 0.8 - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_grille(q, flou):
    """Nid d'abeille noir des prises d'air."""
    x, y, z = q.T
    t = Toile(len(q), NOIR * 1.25, flou)
    a = np.abs(np.modf((x + z) / 0.034 + 50)[0] - 0.5)
    b = np.abs(np.modf((x - z) / 0.034 + 50)[0] - 0.5)
    t.eclat(-0.65 * ((a < 0.28) & (b < 0.28)))
    return t.c


def caesar_mk2():
    chassis(); cabine(); dos(); capot(); bouclier(); caissons(); beche()
    mobiles = affut()
    antenne((0.72, 0.98, 2.80), 1.9)
    antenne((0.72, -0.98, 2.80), 1.2)
    c = peindre_caisse(TERRE_DE_FRANCE, 2701, details, boue=(0.6, 1.5), fane=0.03)
    P = communs(None, 2700, R, L, RJ, '6244 0032', jante=NOIR * 1.7, boulons=10, rb=0.17, rm=0.13)
    vert = peindre_caisse(np.array((58, 74, 50)) / 255, 2741, boue=(0.6, 1.5), fane=0.02)
    P.update({'caisse': c, 'toit': c, 'chassis': gris(CHASSIS * 1.1, 2742, 2.0), 'vert': vert, 'chevron': peindre_chevron, 'housse': peindre_housse,
              'tube': peindre_caisse(TERRE_DE_FRANCE * 0.96, 2743, boue=(0.0, 0.1), fane=0.02), 'charniere': gris(TERRE_DE_FRANCE * 0.80, 2744, 2.0),
              'antiderapant': peindre_antiderapant, 'grille': peindre_grille, 'ouie': gris(NOIR * 0.85, 2745, 2.0), 'optique': peindre_optique(0.088),
              'optique2': peindre_optique(0.062), 'acier': gris(ACIER * 1.05, 2746, 2.4), 'obus': gris(np.array((94, 98, 74)) / 255, 2747, 2.0),
              'echappement': gris(ROUILLE * 0.6, 2749, 3.0), 'orange': gris(np.array((226, 110, 24)) / 255, 2748)})
    return P, mobiles

# Griffon, VBMR 6 × 6 (E-01) : importé par terrestres.py. Versions sanitaire et génie. Cotes publiques : 7,58 m de
# long, 2,54 m de large, environ 2,80 m au toit (à vérifier) ; le reste relevé sur des photographies.
import serval
from camions import des_deux
from roulants import *
from serval import tourelleau

R, L, RJ = 0.625, 0.385, 0.30                   # roue
AV, AR, YR = 2.38, (-1.34, -2.74), 1.03
ZR = R + 0.05
BAS = [(0.98, 0.98), (1.17, 1.14), (1.265, 1.52)]
SECTIONS = [
    (3.74, [(0.64, 0.98), (0.72, 1.08), (0.74, 1.36), (0.68, 1.60), (0.0, 1.61)]),
    (3.42, [(0.86, 0.98), (1.02, 1.10), (1.09, 1.40), (0.90, 1.68), (0.0, 1.70)]),
    (3.02, [(0.98, 0.98), (1.15, 1.12), (1.22, 1.47), (1.02, 1.78), (0.0, 1.80)]),
    (2.40, [*BAS, (1.12, 1.92), (0.0, 1.94)]),
    (1.98, [*BAS, (1.14, 2.72), (0.0, 2.75)]),
    (1.66, [*BAS, (1.15, 2.77), (0.0, 2.80)]),
    (-3.70, [*BAS, (1.15, 2.77), (0.0, 2.80)]),
]
CAMO = lambda q: scorpion(q, 2811, 0.30)
TOIT = 2.80


def plus(f, u, v, h=0.0):
    return lambda p: f(np.asarray(p, float) + (u, v, h))


def vers(o, n):
    """Plan vertical en `o`, tourné vers `n` (x, y) ; v vers le haut."""
    return face(o, (-n[1], n[0], 0), (0, 0, 1))


def flanc(x, z=1.52):
    """Plan du flanc haut (bâbord), u vers l'arrière."""
    return face((x, np.interp(z, [1.52, 2.77], [1.267, 1.152]), z), (-1, 0, 0), (0, -0.115, 1.25))


def details(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    g = np.array((58, 70, 76)) / 255
    cote = (a > 1.10) & (z > 1.54)
    # Vis des plaques, joints, bande jaune ; glaces peintes sous celles en relief.
    for b in np.arange(-3.5, 1.9, 0.33):
        for c in (1.62, 2.68):
            t.pose(np.where(cote, np.hypot(x - b, z - c), 9.0) - 0.010, NOIR, 0.5)
    for b in (-3.18, 0.62):
        t.trait(np.where(cote, x - b, 9.0), NOIR, 0.005, 0.5)
    toit = z > 2.76
    for b in (1.30, 0.10, -1.60, -3.10):
        t.trait(np.where(toit, x - b, 9.0), NOIR, 0.005, 0.45)
    for b in np.arange(-3.5, 1.8, 0.17):
        t.pose(np.where(toit, np.hypot(x - b, a - 1.08), 9.0) - 0.009, NOIR, 0.5)
    k = (x > -3.66) & (x < 0.58) & (np.abs(np.modf((x + 9.0) / 0.72)[0] - 0.5) < 0.44)
    t.pose(np.where(cote & k, np.abs(z - 1.585) - 0.024, 9.0), JAUNE * 0.92, 0.95)
    t.pose(np.where((x > 1.94) & (x < 2.42) & (z > 1.95), boite(a, z, -1.0, 1.00, 2.04, 2.62, 0.05), 9.0), g)
    t.pose(np.where(cote, poly(x, z, [(1.70, 2.04), (1.22, 2.04), (1.22, 2.60), (1.62, 2.60), (1.70, 2.46)]), 9.0), g)


def flancs():
    M = dict(miroir=True)
    f = flanc(1.86)
    d = lambda h: plus(f, 0, 0, h)
    # Porte : le coin bas avant coupé, vitre à l'avant, verrous et poignée noirs.
    C = [(0.36, 0.02), (1.20, 0.02), (1.20, 1.18), (0.16, 1.18), (0.08, 1.02), (0.08, 0.34)]
    plaque(f, C, 0.030, 'caisse', plan='porte', c=0.010, pas=(2, 1), **M)
    plaque(d(0.028), [(0.16, 0.48), (0.68, 0.48), (0.68, 1.10), (0.24, 1.10), (0.16, 0.96)], 0.036, 'caisse', 'vitre', plan='vitre-porte', local=1, creux=(0.040, 0.022), **M)
    for v in (0.30, 0.76):
        for s, (a, b) in des_deux(d(0.0), (0.02, v, 0.05), (0.26, v, 0.05)):
            barre(a, b, 0.030, 'plastique', 8)
        plaque(d(0.0), cadre(0.0, 0.07, v - 0.06, v + 0.06), 0.045, 'plastique', plan='gond', **M)
    plaque(d(0.028), cadre(0.92, 1.10, 0.20, 0.26, 0.012), 0.024, 'plastique', plan='poignee-porte', **M)
    # Étriers de levage, épiscopes, crochets.
    for u in (1.42, 4.52, 4.80):
        for s, P in des_deux(d(0.0), (u - 0.07, 1.02, 0), (u - 0.075, 0.76, 0.02), (u, 0.70, 0.035), (u + 0.075, 0.76, 0.02), (u + 0.07, 1.02, 0)):
            tuyau(P, 0.014, 'anse', 5, plan='tube-anse')
    for u in (2.12, 3.52):
        plaque(d(0.0), cadre(u - 0.17, u + 0.17, 0.80, 1.00, 0.02), 0.07, 'plastique', 'vitre', plan='episcope', local=1, creux=(0.035, 0.030), **M)
    for u in (1.36, 2.60, 3.90):
        plaque(d(0.0), rond(0.035, 10, u, 0.20), 0.020, 'charniere', plan='ancrage', **M)
    plaque(d(0.0), cadre(5.08, 5.54, 0.10, 1.20, 0.04), 0.020, 'caisse', plan='panneau-angle', pas=(2, 1), **M)
    # Bas de caisse : coffre, marches encastrées, trappe ronde.
    for s in (1, -1):
        y0, y1 = sorted((s * 0.72, s * 1.17))
        L_ = [(0.60, rectangle(-0.46, 1.42, *sorted((s * 0.72, s * 1.12)))), (0.72, rectangle(-0.52, 1.48, y0, y1)), (1.16, rectangle(-0.52, 1.48, y0, y1))]
        loft(L_, 'caisse', 'caisse', 'passage', plan=f'bas{s}')
        k = face((0.48, s * 1.172, 0.94), (-s, 0, 0), (0, 0, 1))
        u = lambda x: (0.48 - x) * s
        for v in (-0.10, 0.12):
            plaque(plus(k, u(1.16), v), cadre(-0.17, 0.17, -0.085, 0.085, 0.015), 0.012, 'caisse', 'ouie', plan='marche', creux=(0.014, 0.010))
        plaque(plus(k, u(0.42), 0.0), cadre(-0.46, 0.46, -0.18, 0.18, 0.03), 0.018, 'caisse', plan='coffre-bas', pas=(2, 1))
        plaque(plus(k, u(-0.28), 0.03), rond(0.055, 14), 0.012, 'galva', plan='bouchon')
        plaque(plus(k, u(0.98), 0.13), cadre(-0.05, 0.05, -0.022, 0.022), 0.014, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)
        # Pointes de blindage entre les passages de roue arrière.
        g = face((-2.04, s * 1.226, 1.30), (-s, 0, 0), (0, 0.095 * s * 0, 1.0))
        plaque(g, rond(0.045, 12), 0.030, 'plastique', plan='oeil-flanc')
        pave(repere(), 1.10, 1.40, *sorted((s * 0.92, s * 1.14)), 0.40, 0.435, 'plastique', 'antiderapant', 'plastique', plan='marche-basse')
        for x in (1.12, 1.38):
            barre((x, s * 1.03, 0.42), (x, s * 1.02, 0.66), 0.016, 'plastique', 5)
        # Rétroviseurs sur potence tubulaire.
        o = np.array((1.86, s * 1.18, 2.60))
        retroviseur(o, s, 0.42, 0.24, ((0.16, 0.16, 0.02), (0.0, 0.06, -0.24)))
        tuyau([o + (0, 0, -0.50), o + (0.12, s * 0.16, -0.46), o + (0.16, s * 0.20, -0.24), o + (0.16, s * 0.16, 0.02)], 0.014, 'plastique', 5, plan='tube-plastique')
        tourne(o + (0.02, s * 0.15, 0.05), (0, s, 0.3), [(0, 0.0), (0, 0.09), (0.03, 0.12), (0.07, 0.10), (0.09, 0.0)], 'plastique', 12, 'retro-rond')


def proue():
    # Calandre à six lames, sa lèvre, le bouclier et son échelon, crochets de remorquage.
    f = vers((3.742, 0.0, 0.98), (1, 0))
    persiennes(f, -0.56, 0.56, 0.24, 0.60, 6, 'caisse', e=0.05, plan='calandre', biais=0.45)
    poutre(f((-0.66, 0.635, 0.03)), f((0.66, 0.635, 0.03)), 0.12, 0.05, 'caisse', haut=(0, 0, 1), plan='levre')
    for s in (1, -1):
        plaque(plus(f, s * 0.62, 0.42), cadre(-0.055, 0.055, -0.19, 0.19, 0.01), 0.060, 'caisse', plan='montant-calandre')
    L_ = [(0.66, [(3.30, -0.62), (3.62, -0.58), (3.62, 0.58), (3.30, 0.62)]), (0.92, [(3.30, -0.74), (3.82, -0.68), (3.82, 0.68), (3.30, 0.74)]),
          (1.18, [(3.30, -0.72), (3.80, -0.64), (3.80, 0.64), (3.30, 0.72)])]
    loft(L_, 'caisse', 'caisse', 'passage', plan='bouclier', pas=(1, 1))
    h = vers((3.815, 0.0, 0.92), (1, 0))
    pave(repere((3.80, 0, 1.13)), 0.0, 0.10, -0.42, 0.42, -0.03, 0.03, 'caisse', 'antiderapant', 'caisse', plan='echelon')
    immatriculation(plus(vers((3.75, 0.0, 0.82), (1, 0)), 0.0, 0.0, 0.02), 0.045, 0.22)
    for s in (1, -1):
        tourne((3.74, s * 0.80, 1.06), (1, 0, 0), [(0, 0.0), (0, 0.095), (0.12, 0.095), (0.13, 0.055), (0.07, 0.05), (0.07, 0.0)], 'caisse', 16, 'crochet')
        manille(np.array((3.80, s * 0.56, 0.98)), (1, 0, 0), 0.055)
        # Joue taillée : arête saillante, puis optiques dans leur niche.
        J = np.array([(3.78, 0.70), (3.46, 1.10), (3.06, 1.25), (3.06, 0.70)])
        n = lambda C, s=s: [(x, s * y) for x, y in (C if s > 0 else C[::-1])]
        loft([(1.08, n(J * (1, 0.93) - (0.06, 0))), (1.33, n(J)), (1.62, n(J * (1, 0.86) - (0.16, 0)))], 'caisse', 'caisse', 'caisse', plan=f'joue{s}', pas=(1, 1))
        e = np.array((0.62, 0.78 * s)); e = e / np.linalg.norm(e)
        g = vers((3.40, s * 1.00, 0.98), e)
        pave(repere((3.28, s * 0.92, 0.84)), -0.16, 0.14, -0.10, 0.10, 0.0, 0.28, 'caisse', 'caisse', 'passage', plan='boite-phare')
        plaque(g, cadre(-0.19, 0.19, -0.13, 0.13, 0.03), 0.030, 'caisse', 'ouie', plan='niche-phare', creux=(0.018, 0.020))
        for u, v, r, c in ((-0.07 * s, 0.045, 0.058, 'optique'), (0.055 * s, 0.050, 0.045, 'optique2'), (-0.02 * s, -0.065, 0.045, 'optique2')):
            plaque(plus(g, u, v, 0.012), rond(r, 12), 0.012, 'plastique', c, plan='phare-' + c, local=0, c=0.002)
        plaque(plus(g, 0.145 * s, 0.0, 0.012), cadre(-0.03, 0.03, -0.06, 0.06), 0.014, 'plastique', 'feu-orange', plan='clignotant', local=0, c=0.002)
        plaque(vers((3.10, s * 1.256, 1.30), (0.10, s)), cadre(-0.045, 0.045, -0.022, 0.022), 0.012, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)


def capot():
    """Deux grandes grilles, trappe centrale, poignées, crochets, garde-corps au pied du pare-brise."""
    o, h = np.array((2.46, 0.0, 1.945)), np.array((3.62, 0.0, 1.64))
    c = face(o, (0, 1, 0), o - h)                       # v vers le pare-brise ; hauteur vers le dehors
    w = lambda p: c(np.asarray(p, float) * (1, -1, 1))
    l = float(np.linalg.norm(h - o))
    m = lambda K: [(u, -v) for u, v in K][::-1]
    q = lambda K, e, sorte, dessus=None, **k: plaque(c, m(K), e, sorte, dessus, **k)
    q([(-0.94, 0.10), (0.94, 0.10), (0.70, l - 0.10), (-0.70, l - 0.10)], 0.040, 'caisse', plan='capot', c=0.012, pas=(2, 1))
    for s in (1, -1):
        K = [(s * a, b) for a, b in ((0.12, 0.18), (0.80, 0.18), (0.70, 0.62), (0.12, 0.62))]
        plaque(plus(c, 0, 0, 0.038), m(K if s > 0 else K[::-1]), 0.016, 'caisse', 'grille', plan=f'grille-capot{s}', c=0.004)
        K = [(s * a, b) for a, b in ((0.12, 0.70), (0.66, 0.70), (0.58, 1.02), (0.12, 1.02))]
        plaque(plus(c, 0, 0, 0.038), m(K if s > 0 else K[::-1]), 0.014, 'caisse', plan=f'trappe-capot{s}', c=0.006)
        for a, b in ((0.90, 0.22), (0.74, 0.90)):
            anse(c((s * a, -b, 0.03)), c((s * a, -b - 0.16, 0.03)), 0.05, (0, 0, 1), 0.012)
        for v in (0.30, 0.80):
            barre(c((s * 0.05, -v, 0.055)), c((s * 0.05, -v - 0.12, 0.055)), 0.018, 'charniere', 6)
    tuyau([(2.52, y, 1.96 + (0.10 if abs(y) < 0.9 else 0.0)) for y in (-0.98, -0.88, -0.3, 0.3, 0.88, 0.98)], 0.013, 'anse', 5, plan='tube-anse')
    # Pare-brise d'un seul tenant, visière, essuie-glaces, feux de gabarit.
    o, h = np.array((2.402, 0.0, 1.945)), np.array((1.982, 0.0, 2.745))
    f = face(o, (0, 1, 0), h - o)
    l = float(np.linalg.norm(h - o))
    plaque(f, [(-1.10, 0.01), (1.10, 0.01), (1.12, l - 0.02), (-1.12, l - 0.02)], 0.030, 'caisse', plan='baie', c=0.010, pas=(2, 1))
    plaque(plus(f, 0, 0, 0.028), [(-1.00, 0.10), (1.00, 0.10), (1.02, 0.18), (0.98, l - 0.12), (-0.98, l - 0.12), (-1.02, 0.18)], 0.034, 'plastique', 'vitre', plan='pare-brise',
           local=0, creux=(0.050, 0.022), pas=(2, 1))
    for u in (-0.60, 0.30):
        barre(f((u + 0.30, 0.07, 0.05)), f((u + 0.02, 0.22, 0.064)), 0.012, 'plastique', 5)
        barre(f((u - 0.24, 0.16, 0.060)), f((u + 0.30, 0.30, 0.060)), 0.013, 'plastique', 4)
    L_ = [(2.70, [(1.90, -1.13), (2.08, -1.10), (2.14, -0.80), (2.14, 0.80), (2.08, 1.10), (1.90, 1.13)]),
          (2.83, [(1.90, -1.06), (2.02, -1.03), (2.07, -0.78), (2.07, 0.78), (2.02, 1.03), (1.90, 1.06)])]
    loft(L_, 'caisse', 'toit', 'plastique', plan='visiere')
    for s in (1, -1):
        pave(repere((1.98, s * 0.92, 2.83)), -0.05, 0.05, -0.09, 0.09, 0.0, 0.055, 'plastique', 'plastique', plan='feu-toit')
        plaque(vers((2.031, s * 0.92, 2.857), (1, 0)), cadre(-0.07, 0.07, -0.018, 0.018), 0.004, 'plastique', 'feu-blanc', plan='veilleuse', local=0, c=0.001)


def poupe():
    """Porte arrière à pans, colonnes de ventilation et de rangement, coffres bas, feux, barre anti-encastrement."""
    r = face((-3.705, 0.0, 0.98), (0, -1, 0), (0, 0, 1))
    C = [(-0.24, 0.02), (0.24, 0.02), (0.56, 0.40), (0.56, 1.66), (0.46, 1.76), (-0.46, 1.76), (-0.56, 1.66), (-0.56, 0.40)]
    plaque(r, C, 0.050, 'caisse', plan='rampe', c=0.016, pas=(2, 1))
    plaque(plus(r, 0, 0, 0.048), [(-0.22, 0.24), (0.22, 0.24), (0.36, 0.42), (0.36, 1.44), (0.26, 1.54), (-0.26, 1.54), (-0.36, 1.44), (-0.36, 0.42)], 0.020, 'caisse', plan='porte-arriere',
           c=0.008, pas=(1, 1))
    plaque(plus(r, 0, 1.26, 0.066), cadre(-0.17, 0.17, -0.12, 0.12, 0.01), 0.030, 'caisse', 'vitre', plan='hublot', local=0, creux=(0.035, 0.020))
    for v in (0.46, 0.86, 1.30):
        barre(r((-0.40, v - 0.05, 0.085)), r((-0.40, v + 0.05, 0.085)), 0.028, 'charniere', 8)
        plaque(plus(r, -0.36, v, 0.050), cadre(-0.12, 0.12, -0.03, 0.03, 0.01), 0.028, 'charniere', plan='patte')
    pave(repere(r((0.40, 0.74, 0.05))), -0.09, 0.0, -0.05, 0.05, 0.0, 0.24, 'charniere', 'charniere', 'charniere', plan='serrure')
    barre(r((0.36, 0.86, 0.14)), r((0.16, 1.02, 0.12)), 0.020, 'charniere', 7)
    for u in (-0.17, 0.17):
        for e in (-0.05, 0.05):
            barre(r((u + e, 0.10, 0.05)), r((u + e, 0.02, 0.16)), 0.020, 'charniere', 6)
    for s in (1, -1):                           # colonnes d'angle : ventilateurs à bâbord, armoire à tribord
        u = lambda y, s=s: -s * y
        K = [(0.60, 0.62), (1.255, 0.62), (1.150, 1.80), (0.60, 1.80)]
        K = [(u(a), b) for a, b in K]
        plaque(r, K if s < 0 else K[::-1], 0.115, 'caisse', plan=f'colonne{s}', c=0.018, pas=(1, 1))
        L_ = [(1.12, [(-3.84, 0.62), (-3.50, 0.62), (-3.50, 1.17), (-3.80, 1.17)]), (1.60, [(-3.92, 0.60), (-3.50, 0.60), (-3.50, 1.275), (-3.88, 1.275)])]
        loft([(z, [(x, s * y) for x, y in (c if s > 0 else c[::-1])]) for z, c in L_], 'caisse', 'caisse', 'caisse', plan=f'coffre-bas-ar{s}', pas=(1, 1))
        g = plus(r, 0, 0, 0.113)
        if s > 0:
            for v in (1.60, 1.22):
                tourne(g((u(0.88), v, -0.01)), (-1, 0, 0), [(0, 0.0), (0, 0.175), (0.022, 0.175), (0.030, 0.158)], 'charniere', 20, 'ventilo')
                plaque(plus(g, u(0.88), v, 0.006), rond(0.156, 20), 0.006, 'ouie', 'helice', plan='helice', local=0, c=0.001)
            plaque(g, cadre(u(1.17), u(0.64), 0.66, 0.98, 0.01), 0.014, 'caisse', plan='trappe-ventilo')
            anse(g((u(0.90), 0.72, 0.012)), g((u(0.90), 0.90, 0.012)), 0.035, (-1, 0, 0), 0.010)
        else:
            plaque(g, cadre(u(-0.64) * -1, u(-1.13) * -1, 0.70, 1.48, 0.02), 0.018, 'caisse', plan='armoire', pas=(1, 1))
            plaque(plus(g, 0.73, 1.16, 0.016), rond(0.055, 14), 0.014, 'plastique', plan='verrou')
            plaque(g, cadre(0.64, 1.14, 1.54, 1.76, 0.01), 0.014, 'caisse', plan='armoire-haute')
        k = face((-3.925, s * 0.93, 1.60), (0, -1, 0), (-0.08, 0, 0.48))
        anse(k((-0.18, -0.03, 0.0)), k((0.18, -0.03, 0.0)), 0.045, (-1, 0, 0), 0.014)
        t = face((-3.845, s * 0.92, 1.06), (0, -1, 0), (0, 0, 1))
        pave(repere((-3.70, s * 0.92, 1.06)), -0.14, 0.14, -0.26, 0.26, -0.08, 0.08, 'caisse', 'caisse', 'caisse', plan='support-feux')
        for e, c, l in ((0.10, 'feu-rouge', 0.09), (-0.10, 'feu-blanc', 0.075)):
            plaque(plus(t, e * s, 0), cadre(-l, l, -0.050, 0.050, 0.012), 0.020, 'plastique', c, plan='bloc-' + c, local=0, c=0.004)
        plaque(plus(t, -0.225 * s, 0), cadre(-0.03, 0.03, -0.035, 0.035), 0.016, 'plastique', 'feu-orange', plan='bloc-orange', local=0, c=0.003)
        plaque(vers((-3.82, s * 1.08, 2.70), (-1, 0)), cadre(-0.05, 0.05, -0.022, 0.022), 0.012, 'plastique', 'feu-rouge', plan='gabarit', local=0, c=0.002)
        barre((-3.62, s * 0.46, 1.02), (-3.80, s * 0.50, 0.70), 0.030, 'plastique', 6)
        manille(np.array((-3.72, s * 0.50, 0.98)), (-1, 0, 0), 0.055)
    pave(repere((-3.82, 0, 0.66)), -0.05, 0.05, -1.10, 1.10, -0.055, 0.055, 'plastique', 'plastique', 'plastique', plan='barre-ar', pas=(1, 1))
    plaque(face((-3.872, 0, 0.66), (0, -1, 0), (0, 0, 1)), cadre(-0.98, 0.98, -0.030, 0.030), 0.006, 'feu-rouge', plan='bande-rouge', c=0.002, pas=(2, 1))
    immatriculation(plus(r, 0.0, -0.06, 0.02), 0.045, 0.22)


def chassis(epaule=-2):
    coque(SECTIONS, [(x, ZR, 0.735) for x in (AV, *AR)], n=6, epaule=epaule, sortes=('caisse', 'toit'), bouts=('caisse', 'caisse'), fond=0.62)
    loft([(0.52, rectangle(-3.5, 3.2, -0.34, 0.34)), (0.80, rectangle(-3.6, 3.4, -0.70, 0.70)), (1.02, rectangle(-3.6, 3.4, -0.70, 0.70))], 'passage', None, 'passage', pas=(1, 1))
    for x in (AV, *AR):
        train(x, YR, R, L, RJ, rm=0.12, moyeu=0.08)
        for s in (1, -1):
            barre((x + 0.20, s * 0.62, 0.55), (x + 0.12, s * 0.66, 1.12), 0.050, 'essieu', 8)
    flancs(); proue(); capot(); poupe()


def toit(trappes, mat=True):
    """Trappes, bastingage de paquetages, antennes, brouilleur, mât de capteurs."""
    f = face((0, 0, TOIT + 0.002), (1, 0, 0), (0, 1, 0))
    for x, y, a, b in trappes:
        plaque(f, cadre(x - a, x + a, y - b, y + b, 0.08), 0.050, 'toit', plan=f'trappe{a}', c=0.014)
        for u in (-0.5 * a, 0.5 * a):
            barre(f((x + u - 0.06, y + (b - 0.02) * np.sign(y or 1), 0.055)), f((x + u + 0.06, y + (b - 0.02) * np.sign(y or 1), 0.055)), 0.020, 'charniere', 6)
        anse(f((x - 0.08, y, 0.05)), f((x + 0.08, y, 0.05)), 0.035, (0, 0, 1))
    if mat:
        o = np.array((-2.30, -0.70, TOIT - 0.02))
        tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.07), (0.04, 0.07), (0.05, 0.030), (0.62, 0.026), (0.62, 0.0)], 'plastique', 8, 'mat', (1, 2))
        boule(o + (0, 0, 0.66), 0.045, 'plastique', 8, (0, 0))
        for a in (90, 210, 330):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            barre(o + (0, 0, 0.44), o + (0.20 * c, 0.20 * s, 0.42), 0.013, 'plastique', 5)
            boule(o + (0.20 * c, 0.20 * s, 0.46), 0.040, 'plastique', 8, (0, 0))
    pave(repere((0.30, -0.92, TOIT - 0.02)), -0.15, 0.15, -0.12, 0.12, 0, 0.24, 'coffre-vert', 'coffre-vert', plan='brouilleur')
    plaque(face((0.30, -1.041, TOIT + 0.10), (1, 0, 0), (0, 0, 1)), cadre(-0.12, 0.12, -0.085, 0.085, 0.015), 0.010, 'coffre-vert', plan='face-brouilleur', c=0.004)
    plaque(face((0.30, -0.92, TOIT + 0.219), (1, 0, 0), (0, 1, 0)), cadre(-0.12, 0.12, -0.09, 0.09, 0.015), 0.010, 'coffre-vert', plan='capot-brouilleur', c=0.004)
    antenne((0.34, 0.98, TOIT - 0.02), 2.2)
    antenne((-3.40, -0.98, TOIT - 0.02), 2.4)
    antenne((-3.40, 0.98, TOIT - 0.02), 1.6)


def paquetage(x0, x1, y, graine):
    """Sacs, bâche roulée et caisses sanglés sur le toit, derrière un bastingage."""
    z = TOIT + 0.24
    for s in (1, -1):
        for x in np.linspace(x0, x1, 4):
            barre((x, y * s, TOIT - 0.02), (x, y * s, z), 0.015, 'anse', 5)
        barre((x0, y * s, z), (x1, y * s, z), 0.015, 'anse', 5, (1, 2))
    for x in (x0, x1):
        barre((x, -y, z), (x, y, z), 0.015, 'anse', 5, (1, 2))
    n = int((x1 - x0) / 0.62)
    for i in range(n):
        x = x0 + 0.34 + i * (x1 - x0 - 0.30) / n
        for j, k in enumerate((-0.46, 0.46)):
            if (i + j + graine) % 4 == 3:
                pave(repere((x, k * y / 0.9, TOIT)), -0.24, 0.24, -0.30, 0.30, 0.0, 0.26, 'coffre-vert', 'coffre-vert', plan='caisse-toit', pas=(1, 1))
            else:
                sac((x, k * y / 0.9, TOIT + 0.15), 0.78, 0.44, 0.30, 80 + 20 * ((i + j) % 2), graine + 7 * i + j, 'sac-toile', (2, 2), fin=False)


def rouge_blanc(q, flou):
    """Croix rouge sur fond blanc, peinte en (u, v, demi-côté)."""
    u, v, r = q.T
    t = Toile(len(q), np.array((224, 222, 214)) / 255, flou)
    a, b = np.abs(u), np.abs(v)
    t.pose(np.minimum(np.maximum(a - 0.76 * r, b - 0.26 * r), np.maximum(a - 0.26 * r, b - 0.76 * r)), ROUGE_FR)
    t.eclat(0.06 * bruit(q * 9, 2841) + 0.05 * bruit(q * 40, 2842))
    k = np.clip(0.25 + 0.5 * bruit(q * 3, 2843) - v, 0, 0.35)
    t.c += (BOUE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_sac(q, flou):
    """Toile de sac roulée : plis et sangles."""
    x, y, z = q.T
    g = np.round((x + 5) / 10)
    x = x - 10 * g
    t = Toile(len(q), np.array((92, 96, 68)) / 255, flou)
    t.eclat(0.10 * np.sin(g * 2.4) + 0.20 * bruit(np.stack([x * 4, y * 14 + g, z * 14], 1), 2845) + 0.05 * bruit(q * 50, 2846))
    for b in (-0.22, 0.22):
        t.pose(np.abs(x - b) - 0.018, NOIR * 1.4, 0.95)
    return t.c


def peintres(graine, numero):
    P = serval.peintres(graine, numero)
    c = peindre_caisse(CAMO, graine + 61, details, boue=(0.4, 1.35))
    P.update({'caisse': c, 'toit': c, 'pneu': peindre_pneu(R, RJ, graine + 62), 'jante': peindre_jante(TERRE_DE_FRANCE * 0.95, RJ, graine + 63, boulons=12, rb=0.175, rm=0.12),
              'optique': peindre_optique(0.058), 'optique2': peindre_optique(0.045), 'antiderapant': gris(TERRE_DE_FRANCE * 0.62, graine + 64, 3.0),
              'sac-toile': peindre_sac})
    return P


def griffon_vss():
    """Sanitaire : croix rouges, climatisation renforcée, trappes de ventilation, pas de tourelleau."""
    chassis()
    toit([(0.95, 0.48, 0.34, 0.30), (0.95, -0.48, 0.34, 0.30), (-2.80, 0.40, 0.40, 0.26)], mat=True)
    P = peintres(2820, '6224 0317')
    P['croix'] = rouge_blanc
    f = flanc(-0.96, 1.52)
    for s in (1, -1):                           # croix sur les flancs, le toit, la proue et la porte
        g = lambda p, s=s: f(np.asarray(p, float) * (s, 1, 1)) * (1, s, 1)
        plaque(plus(g, 0, 0.62), cadre(-0.36, 0.36, -0.36, 0.36), 0.010, 'croix', plan='croix', local=0.36, c=0.002)
    plaque(plus(face((-1.30, 0.0, TOIT + 0.002), (0, -1, 0), (1, 0, 0)), 0, 0), cadre(-0.62, 0.62, -0.62, 0.62), 0.012, 'croix', plan='croix-toit', local=0.62, c=0.002)
    plaque(vers((3.795, 0.0, 1.0), (1, 0)), cadre(-0.10, 0.10, -0.10, 0.10), 0.030, 'croix', plan='croix-proue', local=0.10, c=0.002)
    r = face((-3.705, 0.0, 0.98), (0, -1, 0), (0, 0, 1))
    plaque(plus(r, 0.0, 0.62, 0.066), cadre(-0.14, 0.14, -0.14, 0.14), 0.006, 'croix', plan='croix-porte', local=0.14, c=0.002)
    o = np.array((-0.25, 0.0, TOIT - 0.02))     # bloc de climatisation et ses ouïes
    L_ = [(0.0, rectangle(-0.62, 0.46, -0.62, 0.62)), (0.26, rectangle(-0.62, 0.46, -0.62, 0.62)), (0.36, rectangle(-0.52, 0.26, -0.52, 0.52))]
    loft([(z + o[2], [(x + o[0], y) for x, y in c]) for z, c in L_], 'toit', 'toit', None, plan='clim', pas=(1, 1))
    for s in (1, -1):
        persiennes(face(o + (-0.08, s * 0.622, 0.03), (-s, 0, 0), (0, 0, 1)), -0.42, 0.42, 0.02, 0.20, 5, 'toit', e=0.018, plan='ouie-clim')
        tourne(o + (-0.10, s * 0.26, 0.355), (0, 0, 1), [(0, 0.0), (0, 0.19), (0.03, 0.19), (0.04, 0.17)], 'charniere', 18, 'ventilo-toit')
        plaque(face(o + (-0.10, s * 0.26, 0.385), (1, 0, 0), (0, 1, 0)), rond(0.168, 18), 0.005, 'ouie', 'helice', plan='helice-toit', local=0, c=0.001)
    for s in (1, -1):                           # brancards pliés contre le bastingage
        barre((-3.30, s * 1.00, TOIT + 0.06), (-2.15, s * 1.00, TOIT + 0.06), 0.026, 'galva', 6, (1, 2))
        barre((-3.30, s * 0.90, TOIT + 0.06), (-2.15, s * 0.90, TOIT + 0.06), 0.026, 'galva', 6, (1, 2))
        pave(repere((-2.72, s * 0.95, TOIT)), -0.50, 0.50, -0.07, 0.07, 0.03, 0.10, 'sac-toile', 'sac-toile', plan='toile-brancard')
    return P, ()


def griffon_genie():
    """Génie : tourelleau, cadre de treuil et de barres à la proue, galerie de matériel."""
    chassis()
    toit([(-0.55, 0.48, 0.36, 0.30), (-0.55, -0.48, 0.36, 0.30)], mat=True)
    paquetage(-3.05, -1.10, 0.90, 3)
    # Cadre de la proue : tubes noirs, treuil, poulie, crochet et son câble.
    for s in (1, -1):
        tuyau([(3.78, s * 0.60, 1.16), (3.98, s * 0.64, 1.18), (4.04, s * 0.66, 1.34), (3.96, s * 0.60, 1.58), (3.78, s * 0.56, 1.63)], 0.030, 'plastique', 7, plan='tube-gros')
        barre((4.03, s * 0.65, 1.32), (4.03, 0.0, 1.50), 0.022, 'plastique', 6)
        barre((3.80, s * 0.36, 1.20), (4.02, s * 0.30, 1.24), 0.028, 'plastique', 6)
    for z, x in ((1.20, 4.01), (1.34, 4.04), (1.57, 3.97)):
        barre((x, -0.66, z), (x, 0.66, z), 0.026, 'plastique', 7, (1, 2))
    tourne((3.94, -0.24, 1.26), (0, 1, 0), [(0, 0.0), (0, 0.11), (0.03, 0.11), (0.04, 0.075), (0.44, 0.075), (0.45, 0.11), (0.48, 0.11), (0.48, 0.0)], 'arme', 14, 'treuil', (1, 2))
    a = np.linspace(0, 2 * math.pi * 9, 110)
    tuyau(np.stack([3.94 + 0.080 * np.cos(a), -0.18 + 0.36 * a / a[-1], 1.26 + 0.080 * np.sin(a)], 1), 0.010, 'galva', 3, plan='cable')
    tuyau([(4.02, 0.10, 1.24), (4.08, 0.16, 1.12), (4.09, 0.26, 1.02), (4.06, 0.34, 1.10), (4.05, 0.36, 1.20)], 0.016, 'arme', 6, plan='crochet-treuil')
    # Barres de franchissement et outils sur le flanc du toit, coffre d'explosifs derrière le tourelleau.
    for y in (0.99, -0.99):
        plaque(face((-0.90, y, TOIT + 0.10), (1, 0, 0), (0, 1, 0)), cadre(-1.05, 1.05, -0.10, 0.10), 0.030, 'anse', 'grille', plan='plaque-ptt', pas=(2, 1))
        for x in (-1.7, -0.9, -0.1):
            barre((x, y, TOIT - 0.02), (x, y, TOIT + 0.11), 0.018, 'plastique', 5)
    o = (1.10, 0.0, TOIT + 0.16)
    tourne((1.10, 0.0, TOIT - 0.02), (0, 0, 1), [(0, 0.0), (0, 0.50), (0.04, 0.50), (0.16, 0.42), (0.17, 0.0)], 'toit', 22, 'rehausse', (1, 2))
    return peintres(2830, '6224 0094'), tourelleau(o)

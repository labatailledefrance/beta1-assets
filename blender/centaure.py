# Centaure, blindé 4 × 4 de la gendarmerie (E-01) : importé par terrestres.py. Cotes publiques : 7,50 m de long lame
# comprise, 2,94 m de large, 3,82 m de haut avec ses équipements de toit ; le reste relevé sur le dossier de presse.
from camions import des_deux
from griffon import plus, vers
from roulants import *

R, L, RJ, YR = 0.565, 0.36, 0.28, 1.04          # roue
AV, AR = 1.98, -2.06
ZR = R + 0.05
BLEU = np.array((30, 40, 62)) / 255
BAS = [(1.12, 0.86), (1.245, 1.02)]
SECTIONS = [
    (2.98, [(0.96, 0.96), (1.05, 1.06), (1.04, 1.44), (0.88, 1.70), (0.0, 1.73)]),
    (2.86, [(1.04, 0.90), (1.16, 1.04), (1.13, 1.50), (0.94, 1.76), (0.0, 1.79)]),
    (1.46, [*BAS, (1.22, 1.66), (1.04, 2.02), (0.0, 2.05)]),
    (0.82, [*BAS, (1.25, 1.98), (1.10, 2.90), (0.0, 2.94)]),
    (0.40, [*BAS, (1.25, 1.98), (1.12, 2.96), (0.0, 3.00)]),
    (-3.02, [*BAS, (1.25, 1.98), (1.12, 2.96), (0.0, 3.00)]),
    (-3.16, [(1.10, 0.92), (1.21, 1.06), (1.22, 1.98), (1.08, 2.88), (0.0, 2.92)]),
]
TOIT = 3.00


def flanc(x, z=1.98):
    """Plan du flanc haut (bâbord), u vers l'arrière."""
    return face((x, np.interp(z, [1.98, 2.96], [1.252, 1.122]), z), (-1, 0, 0), (0, -0.13, 0.98))


def details(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    cote = (a > 1.10) & (z > 1.0)
    t.trait(np.where(cote & (x < 1.3), z - 1.34, 9.0), NOIR, 0.006, 0.7)
    for b in (-1.18, 0.30):
        t.trait(np.where(cote & (z < 1.34), x - b, 9.0), NOIR, 0.005, 0.6)
    toit = z > 2.94
    for b in (0.40, -1.10, -2.60):
        t.trait(np.where(toit, x - b, 9.0), NOIR, 0.005, 0.5)
    for b in np.arange(-3.0, 0.8, 0.16):
        t.pose(np.where(toit, np.hypot(x - b, a - 1.05), 9.0) - 0.009, NOIR, 0.5)
    capot = (x > 1.5) & (z > 1.66)
    t.trait(np.where(capot, a - 0.90, 9.0), NOIR, 0.006, 0.6)
    t.trait(np.where((x > 2.0) & (a > 0.98) & (z < 1.7), z - 1.36, 9.0), NOIR, 0.005, 0.5)


def flancs():
    M = dict(miroir=True)
    f = face((0.78, 1.249, 1.38), (-1, 0, 0), (0, -0.075, 1.50))    # un seul plan de porte, du bas au toit
    d = lambda h: plus(f, 0, 0, h)
    for u, C, V, nom in ((0.0, [(0.0, 0.0), (0.92, 0.0), (0.92, 1.44), (0.38, 1.44), (0.0, 0.86)], [(0.16, 0.78), (0.76, 0.78), (0.76, 1.32), (0.46, 1.32), (0.16, 0.90)], 'av'),
                         (1.12, [(0.0, 0.0), (0.98, 0.0), (0.98, 1.36), (0.90, 1.44), (0.08, 1.44), (0.0, 1.36)], [(0.18, 0.86), (0.80, 0.86), (0.80, 1.32), (0.36, 1.32), (0.18, 1.12)],
                          'ar')):
        plaque(plus(f, u, 0), C, 0.055, 'caisse', plan='porte-' + nom, c=0.014, pas=(2, 1), **M)
        plaque(plus(f, u, 0, 0.053), V, 0.050, 'caisse', 'grillage', plan='vitre-' + nom, local=1, creux=(0.055, 0.030), **M)
        for v in (0.22, 0.62):                  # charnières, poignée, meurtrière
            for s, (a, b) in des_deux(d(0.05), (u - 0.02, v - 0.06, 0), (u - 0.02, v + 0.06, 0)):
                barre(a, b, 0.030, 'charniere', 8)
            plaque(plus(f, u + 0.10, v, 0.053), cadre(-0.12, 0.10, -0.035, 0.035, 0.012), 0.026, 'charniere', plan='patte', **M)
        plaque(plus(f, u + 0.76, 0.56, 0.053), cadre(-0.09, 0.09, -0.022, 0.022, 0.01), 0.030, 'charniere', plan='poignee', **M)
    for i in range(3):                          # hublots du compartiment arrière, meurtrières rondes dessous
        g = flanc(-1.72 - 0.42 * i, 2.40)
        plaque(g, cadre(-0.185, 0.185, 0.0, 0.32, 0.02), 0.050, 'caisse', 'grillage', plan='hublot', local=1, creux=(0.035, 0.028), **M)
        h = plus(g, 0, -0.11, 0.0)
        plaque(h, rond(0.075, 16), 0.022, 'caisse', plan='meurtriere', c=0.006, **M)
        plaque(plus(h, 0, 0, 0.020), rond(0.030, 10), 0.014, 'charniere', plan='meurtriere-2', **M)
    for s in (1, -1):                           # inscription, coffres bas, feux de position
        k = face((-2.10, s * 1.2525, 1.80), (-s, 0, 0), (0, 0, 1))
        plaque(k, cadre(-0.62, 0.62, -0.14, 0.14), 0.004, 'caisse', 'inscription', plan='inscription', local=0, c=0.001)
        b = face((0.0, s * 1.249, 1.02), (-s, 0, 0), (0, 0, 1))
        for x, l in ((0.66, 0.30), (-0.16, 0.42), (-0.90, 0.26)):
            plaque(plus(b, -s * x, 0.16), cadre(-l, l, -0.12, 0.12, 0.02), 0.030, 'caisse', plan=f'coffre-bas{l}', c=0.008, pas=(1, 1))
            plaque(plus(b, -s * x, 0.16, 0.028), cadre(-0.05, 0.05, -0.022, 0.022, 0.008), 0.010, 'charniere', plan='loquet')
        for x, z in ((1.20, 1.60), (-0.30, 1.42), (-3.06, 1.52)):
            plaque(face((x, s * 1.250, z), (-s, 0, 0), (0, 0, 1)), cadre(-0.05, 0.05, -0.020, 0.020), 0.012, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)
        pave(repere(), 0.06, 0.72, *sorted((s * 0.98, s * 1.27)), 0.52, 0.555, 'plastique', 'antiderapant', 'plastique', plan='marche', pas=(1, 1))
        pave(repere(), -1.10, -0.44, *sorted((s * 0.98, s * 1.27)), 0.52, 0.555, 'plastique', 'antiderapant', 'plastique', plan='marche', pas=(1, 1))
        for x in (0.12, 0.66, -1.04, -0.50):
            barre((x, s * 1.08, 0.54), (x, s * 1.06, 0.92), 0.018, 'plastique', 5)
        pave(repere(), -3.24, -2.66, *sorted((s * 1.00, s * 1.33)), 1.36, 1.46, 'caisse', 'caisse', 'passage', plan='aileron', pas=(1, 1))
        retroviseur((1.36, s * 1.10, 2.10), s, 0.40, 0.22, ((0.02, 0.20, 0.06), (0.0, 0.04, 0.22)))
        tourne((1.62, s * 0.98, 2.00), (0, 0, 1), [(0, 0.0), (0, 0.10), (0.04, 0.10), (0.05, 0.16), (0.14, 0.16), (0.17, 0.10), (0.17, 0.0)], 'plastique', 14, 'prise-air')
    for x, a0, a1 in ((AV, -4, 184), (AR, -4, 184)):
        aile(x, ZR, 0.70, 1.20, a0, a1, l=0.12, e=0.06, n=6, sorte='caisse', plan='aile')


def avant():
    """Capot, calandre, phares, pare-brise grillagé, gyrophares, lame d'obstacle et ses bras."""
    c = face((1.56, 0.0, 2.040), (0, 1, 0), (-1.26, 0, 0.258))
    q = lambda K, e, sorte, dessus=None, h=0.0, **k: plaque(plus(c, 0, 0, h), [(u, -v) for u, v in K][::-1], e, sorte, dessus, **k)
    q([(-0.86, 0.04), (0.86, 0.04), (0.78, 1.24), (-0.78, 1.24)], 0.050, 'caisse', plan='capot', c=0.018, pas=(2, 1))
    for s in (1, -1):
        K = [(s * a, b) for a, b in ((0.16, 0.22), (0.66, 0.22), (0.60, 0.72), (0.16, 0.72))]
        q(K if s > 0 else K[::-1], 0.014, 'caisse', 'ouie', h=0.048, plan=f'grille-capot{s}', c=0.004)
        for v in np.arange(0.28, 0.70, 0.075):
            poutre(c((s * 0.18, -v, 0.066)), c((s * 0.62, -v, 0.066)), 0.030, 0.016, 'caisse', haut=(0, 0, 1), plan='lamelle')
        anse(c((s * 0.40, -1.02, 0.045)), c((s * 0.60, -1.02, 0.045)), 0.035, (0, 0, 1), 0.011)
    f = vers((2.982, 0.0, 0.98), (1, 0))
    persiennes(f, -0.52, 0.52, 0.16, 0.66, 5, 'caisse', e=0.045, plan='calandre', biais=0.45)
    for s in (1, -1):
        k = plus(f, s * 0.74, 0.40)
        plaque(k, cadre(-0.17, 0.17, -0.15, 0.15, 0.03), 0.045, 'caisse', 'ouie', plan='niche-phare', creux=(0.020, 0.030))
        plaque(plus(k, 0, 0.055, 0.014), rond(0.072, 16), 0.022, 'plastique', 'optique', plan='phare', local=0, c=0.002)
        plaque(plus(k, 0, -0.085, 0.014), cadre(-0.10, 0.10, -0.028, 0.028), 0.018, 'plastique', 'feu-orange', plan='clignotant', local=0, c=0.002)
        for u in (-0.11, 0.0, 0.11):
            barre(k((u, -0.14, 0.055)), k((u, 0.14, 0.055)), 0.007, 'plastique', 4)
    # Pare-brise en deux glaces sous grillage, volet de protection relevé au-dessus.
    o, h = np.array((1.462, 0.0, 2.050)), np.array((0.822, 0.0, 2.935))
    l = float(np.linalg.norm(h - o))
    f = face(o, (0, 1, 0), h - o)
    plaque(f, [(-1.02, 0.02), (1.02, 0.02), (1.06, l - 0.05), (-1.06, l - 0.05)], 0.040, 'caisse', plan='baie', c=0.012, pas=(2, 1))
    for s in (1, -1):
        K = [(s * a, b) for a, b in ((0.04, 0.12), (0.94, 0.12), (0.97, l - 0.20), (0.90, l - 0.12), (0.04, l - 0.12))]
        plaque(plus(f, 0, 0, 0.038), K if s > 0 else K[::-1], 0.055, 'caisse', 'grillage', plan=f'pare-brise{s}', local=1, creux=(0.050, 0.035), pas=(1, 1))
        barre(f((s * 0.52, 0.06, 0.10)), f((s * 0.40, 0.30, 0.10)), 0.011, 'plastique', 5)
        for v in np.linspace(0.18, l - 0.18, 5):         # verrous du grillage
            plaque(plus(f, s * 1.0, v, 0.038), cadre(-0.03, 0.03, -0.03, 0.03), 0.050, 'charniere', plan='verrou')
    for s in (1, -1):                           # feux bleus d'angle, projecteurs
        gyrophare((0.56, s * 0.86, TOIT - 0.03))
        pave(repere((0.78, s * 0.52, TOIT - 0.03)), -0.05, 0.05, -0.12, 0.12, 0.0, 0.10, 'plastique', 'plastique', plan='projecteur')
        plaque(vers((0.832, s * 0.52, TOIT + 0.02), (1, 0)), cadre(-0.10, 0.10, -0.035, 0.035), 0.006, 'plastique', 'feu-blanc', plan='glace-projecteur', local=0, c=0.002)
        gyrophare((-2.72, s * 0.86, TOIT + 0.26))
    # Pare-chocs, treuil, manilles.
    pave(repere(), 2.70, 3.06, -0.98, 0.98, 0.62, 0.92, 'chassis', 'chassis', 'chassis', plan='pare-chocs', pas=(1, 1))
    immatriculation(plus(vers((3.062, 0.0, 0.84), (1, 0)), 0, 0), 0.045, 0.22)
    # Lame : deux faces en étrave, lèvres renforcées, bras de poussée, vérins.
    for s in (1, -1):
        n = np.array((0.965, s * 0.26)); n = n / np.linalg.norm(n)
        m = np.array((3.66, 0.0, 0.30))
        g = vers(m, n)
        l = 1.50
        K = [(s * a, b) for a, b in ((0.0, 0.0), (l, 0.0), (l, 0.62), (l - 0.20, 0.80), (0.0, 0.80))]
        plaque(g, K if s > 0 else K[::-1], 0.035, 'caisse', plan=f'lame{s}', c=0.008, pas=(2, 1))
        back = lambda p, g=g: g(np.asarray(p, float) * (-1, 1, -1))
        J = [(-u, v) for u, v in K]
        plaque(back, J if s < 0 else J[::-1], 0.020, 'chassis', plan=f'lame-dos{s}', pas=(2, 1))
        poutre(g((0.0, 0.015, 0.045)), g((s * l, 0.015, 0.045)), 0.05, 0.09, 'charniere', haut=(0, 0, 1), plan='tranchant')
        poutre(g((0.0, 0.80, 0.03)), g((s * (l - 0.20), 0.80, 0.03)), 0.09, 0.05, 'caisse', haut=(0, 0, 1), plan='levre-lame')
        for u in (0.28, 0.72, 1.16):
            poutre(g((s * u, 0.06, 0.045)), g((s * u, 0.76, 0.045)), 0.05, 0.035, 'caisse', haut=(1, 0, 0), plan='raidisseur')
        plaque(plus(g, s * (l - 0.24), 0.56, 0.034), cadre(-0.10, 0.10, -0.05, 0.05, 0.01), 0.008, 'plastique', 'chevron', plan='chevron-lame', local=0, c=0.001)
        poutre((2.60, s * 0.66, 0.74), (3.46, s * 0.70, 0.56), 0.12, 0.16, 'chassis', plan='bras-lame', pas=(1, 1))
        barre((2.92, s * 0.52, 0.94), (3.24, s * 0.56, 0.86), 0.050, 'chassis', 10)
        barre((3.24, s * 0.56, 0.86), (3.50, s * 0.60, 0.80), 0.030, 'galva', 8)
        manille(np.array((3.06, s * 0.86, 0.74)), (1, 0, 0), 0.055)


def gyrophare(p):
    p = np.asarray(p, float)
    tourne(p, (0, 0, 1), [(0, 0.0), (0, 0.095), (0.035, 0.095), (0.04, 0.082)], 'plastique', 14, 'pied-gyro')
    tourne(p + (0, 0, 0.038), (0, 0, 1), [(0, 0.080), (0.07, 0.078), (0.11, 0.058), (0.125, 0.0)], 'gyro', 14, 'gyro', (1, 3), lisse=True)
    for a in range(6):                          # cage
        b = math.pi / 3 * a
        d = np.array((math.cos(b), math.sin(b), 0))
        tuyau([p + d * 0.108 + (0, 0, 0.01), p + d * 0.108 + (0, 0, 0.11), p + d * 0.05 + (0, 0, 0.185), p + (0, 0, 0.19)], 0.005, 'plastique', 3, plan='cage')


def poupe():
    """Deux battants, échelle, feux, crochet d'attelage."""
    r = face((-3.165, 0.0, 0.92), (0, -1, 0), (0, 0, 1))
    for s in (1, -1):
        K = [(s * a, b) for a, b in ((0.015, 0.12), (0.84, 0.12), (0.84, 1.78), (0.72, 1.88), (0.015, 1.88))]
        plaque(r, K if s > 0 else K[::-1], 0.055, 'caisse', plan=f'battant{s}', c=0.014, pas=(2, 1))
        plaque(plus(r, s * 0.43, 1.42, 0.053), cadre(-0.24, 0.24, -0.17, 0.17, 0.03), 0.045, 'caisse', 'grillage', plan='vitre-battant', local=1, creux=(0.045, 0.028))
        plaque(plus(r, s * 0.43, 0.98, 0.053), rond(0.075, 16), 0.022, 'caisse', plan='meurtriere', c=0.006)
        for v in (0.34, 1.00, 1.66):
            barre(r((s * 0.88, v - 0.07, 0.05)), r((s * 0.88, v + 0.07, 0.05)), 0.030, 'charniere', 8)
        for i, c in enumerate(('feu-rouge', 'feu-orange', 'feu-blanc')):
            plaque(plus(r, s * 1.06, 0.26 + 0.13 * i, 0.0), cadre(-0.055, 0.055, -0.055, 0.055, 0.012), 0.045, 'plastique', c, plan='bloc-' + c, local=0, c=0.004)
        plaque(plus(r, s * 0.43, 0.30, 0.053), cadre(-0.32, 0.32, -0.09, 0.09), 0.008, 'plastique', 'chevron', plan='chevron', local=0, c=0.002)
        manille(np.array((-3.18, s * 0.58, 0.88)), (-1, 0, 0), 0.055)
    barre(r((0.08, 0.86, 0.09)), r((0.08, 1.14, 0.09)), 0.016, 'charniere', 7)
    pave(repere(), -3.44, -3.10, -0.62, 0.62, 0.52, 0.56, 'plastique', 'antiderapant', 'plastique', plan='marche-ar', pas=(1, 1))
    for y in (-0.5, 0.5):
        barre((-3.28, y, 0.55), (-3.10, y, 0.90), 0.022, 'plastique', 6)
    immatriculation(plus(r, -0.52, 0.04, 0.02), 0.045, 0.22)


def tourelleaux():
    """Tourelleau téléopéré à mitrailleuse, à l'avant ; lance-grenades et caméra sur le second. Rend les pièces mobiles."""
    o = np.array((-0.02, -0.34, TOIT - 0.01))
    tourne(o - (0, 0, 0.02), (0, 0, 1), [(0, 0.0), (0, 0.30), (0.04, 0.30), (0.06, 0.26), (0.06, 0.0)], 'caisse', 20, 'embase', (1, 2))
    p = o + (0.02, 0, 0.44)
    with piece(1):
        tourne(o + (0, 0, 0.04), (0, 0, 1), [(0, 0.0), (0, 0.15), (0.03, 0.15), (0.05, 0.11), (0.22, 0.11), (0.23, 0.0)], 'caisse', 16, 'colonne', (1, 2))
        for s in (1, -1):
            plaque(face(o + (0, s * 0.13, 0.25), (-s, 0, 0), (0, 0, 1)), [(-0.13, 0.0), (0.13, 0.0), (0.09, 0.28), (-0.09, 0.28)], 0.030, 'caisse', plan='joue')
            pave(repere(o), -0.13, 0.13, *sorted((s * 0.09, s * 0.15)), 0.21, 0.27, 'caisse', 'caisse', 'caisse', plan='selle')
    with piece(2):
        mitrailleuse(repere(p), '7-62', boite=0)
        pave(repere(p), -0.24, 0.10, -0.42, -0.19, -0.14, 0.12, 'caisse', 'caisse', 'caisse', plan='munitions', pas=(1, 1))
        pave(repere(p), -0.18, 0.16, 0.19, 0.42, -0.12, 0.13, 'caisse', 'caisse', 'caisse', plan='viseur', pas=(1, 1))
        g = vers(p + (0.162, 0.305, 0.0), (1, 0))
        for u, e in ((-0.045, 0.045), (0.055, 0.032)):
            plaque(plus(g, u, 0), rond(e, 12), 0.016, 'plastique', 'lentille', plan=f'lentille{e}', local=0, c=0.003)
        barre(p + (0, -0.21, 0), p + (0, 0.21, 0), 0.030, 'arme', 8)
    # Second tourelleau : rampe de lance-grenades étagée, caméra sur mât court.
    a = np.array((-1.36, -0.40, TOIT - 0.03))
    tourne(a, (0, 0, 1), [(0, 0.0), (0, 0.30), (0.05, 0.30), (0.07, 0.24), (0.16, 0.24), (0.17, 0.0)], 'caisse', 20, 'embase-2', (1, 2))
    pave(repere(a), -0.20, 0.16, -0.28, 0.28, 0.16, 0.24, 'caisse', 'caisse', 'caisse', plan='berceau', pas=(1, 1))
    for i in range(3):
        for j in range(6):
            tourne(a + (-0.10 + 0.03 * i, -0.24 + 0.096 * j, 0.27 + 0.10 * i), (math.cos(0.45), 0, math.sin(0.45)), [(0, 0.0), (0, 0.036), (0.26, 0.036), (0.26, 0.028), (0.18, 0.0)], 'arme', 9, 'tube-lance')
    barre(a + (-0.16, 0, 0.20), a + (-0.16, 0, 0.72), 0.035, 'charniere', 8)
    pave(repere(a + (-0.14, 0, 0.72)), -0.11, 0.13, -0.17, 0.17, 0.0, 0.17, 'caisse', 'caisse', 'caisse', plan='camera', pas=(1, 1))
    g = vers(a + (-0.008, 0, 0.805), (1, 0))
    for u, e in ((-0.08, 0.055), (0.08, 0.040)):
        plaque(plus(g, u, 0), rond(e, 12), 0.016, 'plastique', 'lentille', plan=f'lentille{e}', local=0, c=0.003)
    return [(TOURELLE, 2, 0, o), (CANON, 1, 1, p)]


def toit():
    """Trappes, climatisation, haut-parleurs, mât de capteurs, antennes."""
    f = face((0, 0, TOIT - 0.012), (1, 0, 0), (0, 1, 0))
    for x, y in ((-0.72, 0.48), (-1.55, 0.48)):
        plaque(f, cadre(x - 0.34, x + 0.34, y - 0.30, y + 0.30, 0.08), 0.055, 'caisse', plan='trappe', c=0.014)
        anse(f((x - 0.08, y, 0.055)), f((x + 0.08, y, 0.055)), 0.035, (0, 0, 1))
        for e in (-0.2, 0.2):
            barre(f((x + e - 0.05, y + 0.29, 0.06)), f((x + e + 0.05, y + 0.29, 0.06)), 0.020, 'charniere', 6)
    L_ = [(0.0, rectangle(-3.02, -2.02, -1.02, 1.02)), (0.22, rectangle(-3.02, -2.02, -1.02, 1.02)), (0.28, rectangle(-2.96, -2.12, -0.94, 0.94))]
    loft([(TOIT - 0.03 + z, c) for z, c in L_], 'caisse', 'caisse', None, plan='clim', pas=(1, 1))
    for s in (1, -1):
        persiennes(face((-2.52, s * 1.022, TOIT), (-s, 0, 0), (0, 0, 1)), -0.40, 0.40, 0.02, 0.16, 4, 'caisse', e=0.018, plan='ouie-clim')
        pave(repere((-1.98, s * 0.92, TOIT - 0.02)), -0.10, 0.10, -0.12, 0.12, 0.0, 0.16, 'plastique', 'plastique', plan='haut-parleur')
    o = np.array((-2.92, 0.70, TOIT + 0.25))
    tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.06), (0.03, 0.06), (0.04, 0.030), (0.52, 0.026), (0.52, 0.0)], 'plastique', 8, 'mat', (1, 2))
    boule(o + (0, 0, 0.55), 0.045, 'plastique', 8, (0, 0))
    for a in (90, 210, 330):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        barre(o + (0, 0, 0.36), o + (0.19 * c, 0.19 * s, 0.35), 0.012, 'plastique', 5)
        boule(o + (0.19 * c, 0.19 * s, 0.39), 0.038, 'plastique', 8, (0, 0))
    antenne((-1.86, -1.00, TOIT - 0.03), 1.6)
    antenne((0.30, 1.00, TOIT - 0.05), 1.2)


def chassis():
    coque(SECTIONS, [(x, ZR, 0.70) for x in (AV, AR)], n=6, sortes=('caisse', 'caisse-toit'), bouts=('caisse', 'caisse'), fond=0.62)
    loft([(0.52, rectangle(-2.9, 2.8, -0.40, 0.40)), (0.70, rectangle(-3.0, 2.8, -0.72, 0.72)), (0.92, rectangle(-3.0, 2.8, -0.72, 0.72))], 'passage', None, 'passage', pas=(1, 1))
    for x in (AV, AR):
        train(x, YR, R, L, RJ, rm=0.11, moyeu=0.08)
        for s in (1, -1):
            tuyau([(x + u, s * 0.60, 0.68 + 0.13 * (abs(u) / 0.60) ** 2) for u in (-0.60, -0.3, 0, 0.3, 0.60)], 0.045, 'essieu', 6, plan='lames')
    flancs(); avant(); poupe(); toit()


def peindre_grillage(q, flou):
    """Glace blindée derrière son grillage."""
    t = Toile(len(q), (0, 0, 0), flou)
    t.c = peindre_vitre_blindee(q, flou) * 0.8
    u, v, _ = q.T
    for w in (u, v):
        t.trait((np.abs((w / 0.052) % 1 - 0.5) - 0.5) * 0.052, BLEU * 0.75, 0.0045, 0.95)
    return t.c


def peindre_inscription(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), BLEU, flou)
    _, l = texte('GENDARMERIE', 0.125, ppm=500, flou=flou / 2)
    ecrire(t, 'GENDARMERIE', 0.125, u, v, -l / 2, -0.06, BLANC_FR, flou=flou / 2)
    t.eclat(0.05 * bruit(q * 9, 3031) + 0.03 * bruit(q * 40, 3032))
    return t.c


def peindre_gyro(q, flou):
    t = Toile(len(q), np.array((28, 74, 190)) / 255, flou)
    z = q[:, 2]
    t.eclat(0.5 * (np.sin(z * 260) > 0.3) * 0.5 + 0.25 * np.clip((z - z.min()) / max(np.ptp(z), 1e-6), 0, 1))
    return t.c


def peindre_bande(q, flou):
    """Bande de signalisation rouge et blanche."""
    u, v, _ = q.T
    t = Toile(len(q), (0.80, 0.80, 0.78), flou)
    t.pose(np.abs(np.modf((np.abs(u) + v) / 0.16 + 40)[0] - 0.5) * 0.16 - 0.04, (0.70, 0.08, 0.06))
    return t.c


def centaure():
    chassis()
    mobiles = tourelleaux()
    c = peindre_caisse(BLEU, 3001, details, boue=(0.4, 1.2), force=0.7, fane=0.02)
    P = communs(None, 3000, R, L, RJ, '2211 0074', jante=NOIR * 1.7, boulons=10, rb=0.16, rm=0.11)
    v = lambda k, i, f=2.0: gris(BLEU * k, 3010 + i, f)
    P.update({'caisse': c, 'caisse-toit': c, 'chassis': gris(CHASSIS, 3011, 2.0), 'charniere': v(0.72, 2), 'ouie': gris(NOIR * 0.8, 3013, 2.0),
              'optique': peindre_optique(0.072), 'antiderapant': gris(NOIR * 1.3, 3014, 3.0), 'grillage': peindre_grillage, 'inscription': peindre_inscription,
              'gyro': peindre_gyro, 'chevron': peindre_bande, 'lentille': gris(np.array((34, 42, 62)) / 255, 3015, 1.0)})
    return P, mobiles

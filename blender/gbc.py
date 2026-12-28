# GBC 180 (E-01) : importé par terrestres.py. Camion 6 × 6 à capot, plateau à ridelles basses sous une bâche.
# Longueur et largeur publiques, le reste approché (à vérifier).
from camions import des_deux, peindre_chevron, reservoir
from roulants import *
from trm import contour_bache, peindre_bache, peindre_rideau, tactique

R, L, RJ, YR = 0.60, 0.355, 0.285, 0.985        # roue de 12.00 R 20
AV, AR = 2.48, (-0.94, -2.30)                   # essieux
X0, X1 = -3.56, 0.92                            # plateau
SOL, HAUT, RIDELLE, DEMI = 1.44, 3.26, 0.42, 1.14
ARCEAUX = 5
CAMO = lambda q: centre_europe(q + (7.2, 1.3, 0.4), 2101, 1.05)
CAMO_BACHE = lambda q: centre_europe(q + (1.8, 1.3, 0.4), 2612, 1.10)

CAPOT = [
    (3.565, [(0.79, 1.31), (0.80, 1.56), (0.79, 1.86), (0.72, 1.935), (0.0, 1.955)]),
    (3.500, [(0.83, 1.27), (0.84, 1.56), (0.83, 1.920), (0.75, 1.995), (0.0, 2.020)]),
    (2.200, [(0.92, 1.27), (0.925, 1.58), (0.91, 2.030), (0.825, 2.110), (0.0, 2.140)]),
]
CABINE = [
    (2.36, [(1.00, 1.24), (1.02, 1.32), (1.02, 2.110), (1.00, 2.13), (0.95, 2.140), (0.0, 2.155)]),
    (2.04, [(1.03, 1.24), (1.055, 1.32), (1.055, 2.14), (0.955, 2.78), (0.87, 2.865), (0.0, 2.895)]),
    (1.80, [(1.03, 1.24), (1.055, 1.32), (1.055, 2.14), (0.950, 2.80), (0.88, 2.895), (0.0, 2.935)]),
    (1.16, [(1.03, 1.24), (1.055, 1.32), (1.055, 2.14), (0.950, 2.78), (0.87, 2.870), (0.0, 2.910)]),
    (1.07, [(1.00, 1.26), (1.02, 1.34), (1.02, 2.14), (0.920, 2.74), (0.84, 2.820), (0.0, 2.855)]),
]
AILE = [(3.43, 1.20), (3.34, 1.31), (3.02, 1.52), (2.06, 1.52), (1.88, 1.42), (1.74, 1.05)]


def tole_pliee(P, y0, y1, sorte, rebord=0.07, plan=None, pas=(1, 2)):
    """Aile de tôle le long de `P` (x, z), de `y0` au flanc `y1`, son bord rabattu vers la roue ; des deux côtés."""
    P = np.asarray(P, float)
    d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    n = np.concatenate([n[:1], n[:-1] + n[1:], n[-1:]])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    for i in range(1, len(P) - 1):
        n[i] /= max(n[i] @ np.array([d[i - 1][1], -d[i - 1][0]]), 0.5)
    n *= np.sign(n[len(P) // 2][1])
    S = [(y0, 0.0), (y1 - 0.025, 0.0), (y1 - 0.006, -0.006), (y1, -0.025), (y1, -rebord), (y1 - 0.014, -rebord), (y1 - 0.014, -0.030), (y0, -0.020), (y0, 0.0)]
    for s in (1, -1):
        A = [np.array([(p[0] + m[0] * h, s * y, p[1] + m[1] * h) for y, h in S]) for p, m in zip(P, n)]
        peau([A[0] * 0 + A[0][:-1].mean(0), *A, A[-1] * 0 + A[-1][:-1].mean(0)], plan or 'aile-pliee', sorte, pas)


def details(t, q, flou):
    """Joints de tôle, vis, loquets de la cabine et du capot."""
    x, y, z = q.T
    a = np.abs(y)
    cab, capot = x < 2.352, x > 2.352
    cote = a > 0.78
    # Capot : ligne d'ouverture, charnières, verrous de caoutchouc, vis de la calandre.
    f = capot & cote & (z < 1.99)
    t.trait(np.where(f, z - 1.565, 9.0), NOIR, 0.006, 0.8)
    t.eclat(np.where(f, 0.10 * np.exp(-((z - 1.545) / 0.012) ** 2), 0))
    t.trait(np.where(f & (x < 3.51), x - 3.46, 9.0), NOIR, 0.005, 0.7)
    for b in (2.62, 3.20):
        d = np.where(f, boite(x, z, b - 0.016, b + 0.016, 1.50, 1.63, 0.008), 9.0)
        t.pose(d - 0.006, NOIR, 0.55)
        t.pose(d, NOIR * 1.5)
    dessus = capot & (a < 0.86) & (z > 1.96)
    t.trait(np.where(dessus, a - 0.70, 9.0), NOIR, 0.004, 0.35)
    # Cabine : gouttière, joint du bas de caisse, vis de la face arrière, joints du toit.
    t.trait(np.where(cab & (a > 0.86) & (z > 2.5), z - 2.815, 9.0), NOIR, 0.008, 0.75)
    t.eclat(np.where(cab & (a > 0.86), 0.14 * np.exp(-((z - 2.828) / 0.008) ** 2), 0))
    t.trait(np.where(cab & (a > 1.0), z - 1.345, 9.0), NOIR, 0.005, 0.5)
    for b in (1.215, 2.215):
        t.trait(np.where(cab & (a > 0.9) & (z < 2.12), x - b, 9.0), NOIR, 0.004, 0.4)
    toit = cab & (z > 2.86) & (a < 0.86)
    for b in (0.44, 0.66):
        t.eclat(np.where(toit & (x > 1.2) & (x < 1.98), 0.16 * np.exp(-((a - b - 0.012) / 0.012) ** 2) - 0.20 * np.exp(-((a - b + 0.012) / 0.012) ** 2), 0))
    arr = x < 1.09
    for b in np.arange(-0.9, 1.0, 0.30):
        for c in (1.42, 2.02):
            t.pose(np.where(arr, np.hypot(y - b, z - c), 9.0) - 0.010, NOIR, 0.6)
    t.trait(np.where(arr, z - 2.12, 9.0), NOIR, 0.006, 0.6)
    # Peinture écaillée aux arêtes du capot.
    e = np.where(capot, np.abs(a - 0.83) + np.abs(z - 2.05) * 0.6, 9.0)
    k = np.clip(bruit(q * 14, 2641) + 0.5 * bruit(q * 45, 2642) - 0.42 - e * 6, 0, 1)
    t.pose(np.where(k > 0.02, -0.004, 0.02), METAL * 0.55, 0.7)


def cabine():
    M = dict(miroir=True)
    coque(CAPOT, sortes=('caisse', 'toit'), bouts=('caisse', None), plan='capot', entier=True)
    coque(CABINE, sortes=('caisse', 'toit'), bouts=('caisse', 'caisse'), plan='cabine', entier=True)
    quad((2.30, -0.98, 1.245), (2.30, 0.98, 1.245), (1.07, 0.98, 1.245), (1.07, -0.98, 1.245), (0, 0, -1), 'passage', densite=0.4)
    # Bossage du capot.
    f = face((3.44, 0.0, 1.992), (0, -1, 0), (-1.0, 0, 0.093))
    plaque(f, [(-0.40, 0.0), (0.40, 0.0), (0.58, 0.16), (0.60, 1.04), (-0.60, 1.04), (-0.58, 0.16)], 0.052, 'toit', plan='bossage', c=0.016, pas=(2, 1))
    for s in (1, -1):                           # anneaux de levage du capot
        anse(f((s * 0.30, 0.12, 0.05)), f((s * 0.30, 0.24, 0.05)), 0.035, (0, 0, 1), 0.007, 'plastique')
    # Portes : bas droit, haut incliné, glace en deux parties, custode.
    b = face((2.17, 1.045, 1.30), (-1, 0, 0), (0, 0, 1))
    plaque(b, [(0.0, 0.22), (0.20, 0.0), (0.89, 0.0), (0.89, 0.835), (0.0, 0.835)], 0.024, 'caisse', plan='porte-bas', c=0.010, pas=(2, 1), **M)
    h = face((2.17, 1.043, 2.140), (-1, 0, 0), (0, -0.103, 0.65))
    plaque(h, [(0.0, 0.0), (0.89, 0.0), (0.89, 0.625), (0.215, 0.625)], 0.026, 'caisse', plan='porte-haut', c=0.008, pas=(2, 1), **M)
    v = lambda p: h(np.asarray(p, float) + (0, 0, 0.024))
    plaque(v, [(0.315, 0.045), (0.835, 0.045), (0.835, 0.570), (0.315, 0.570)], 0.018, 'plastique', 'glace', plan='glace-porte', local=1, creux=(0.026, 0.010), pas=(2, 1), **M)
    plaque(v, [(0.085, 0.045), (0.300, 0.045), (0.300, 0.570), (0.262, 0.570)], 0.018, 'plastique', 'glace', plan='deflecteur', local=1, creux=(0.024, 0.010), pas=(2, 1), **M)
    plaque(lambda p: h(np.asarray(p, float) + (0, 0, 0.004)), cadre(0.940, 1.050, 0.06, 0.56, 0.02), 0.022, 'plastique', 'glace', plan='custode', local=1, creux=(0.018, 0.008), **M)
    g = lambda p: b(np.asarray(p, float) + (0, 0, 0.022))
    plaque(g, cadre(0.66, 0.82, 0.70, 0.77, 0.015), 0.006, 'ouie', plan='creux-poignee', c=0.002, **M)
    for s, (p, q) in des_deux(g, (0.68, 0.735, 0.002), (0.80, 0.735, 0.002)):
        anse(p, q, 0.028, (0, s, 0), 0.010, 'plastique')
    for w in (0.30, 0.66):                      # charnières
        for s, (p, q) in des_deux(b, (-0.012, w, 0.014), (-0.012, w + 0.09, 0.014)):
            barre(p, q, 0.017, 'caisse-acc', 6)
    for s, (p, q) in des_deux(b, (0.955, 0.32, 0.008), (0.955, 1.02, -0.02)):       # montoir
        anse(p, q, 0.065, (0, s, 0), 0.013, 'plastique')
    # Pare-brise d'une pièce, essuie-glaces, lave-glace.
    o, w = np.array((2.341, 0.0, 2.167)), np.array((2.033, 0.0, 2.879))
    l = float(np.linalg.norm(w - o))
    k = face(o, (0, 1, 0), w - o)
    plaque(k, [(-0.93, 0.03), (0.93, 0.03), (0.95, 0.07), (0.865, l - 0.09), (0.83, l - 0.05), (-0.83, l - 0.05), (-0.865, l - 0.09), (-0.95, 0.07)], 0.032, 'plastique',
           'pare-brise', plan='pare-brise', local=0, creux=(0.036, 0.012), pas=(2, 1))
    for u in (-0.62, 0.12):
        a, m = np.array((u, 0.0, 0.043)), np.array((u + 0.30, 0.20, 0.053))
        tourne(k((u, 0.0, 0.0)), k((0, 0, 1)) - k((0, 0, 0)), [(0, 0.0), (0, 0.026), (0.043, 0.022), (0.049, 0.0)], 'plastique', 8, 'axe-essuie')
        barre(k(a), k(m), 0.011, 'plastique', 5)
        barre(k((u - 0.02, 0.105, 0.037)), k((u + 0.60, 0.295, 0.037)), 0.013, 'plastique', 4)
    for s in (1, -1):
        # Grand miroir sur ses deux bras, et son rétroviseur d'accostage.
        retroviseur((2.18, s * 1.045, 2.10), s, 0.40, 0.17, ((0.10, 0.20, -0.02), (0.02, 0.03, 0.28)))
        tuyau([(2.06, s * 0.965, 2.76), (2.24, s * 1.20, 2.74), (2.29, s * 1.27, 2.60)], 0.012, 'plastique', 5, plan='tube-plastique')
        tourne((2.36, s * 1.22, 2.09), (-0.4, s * 0.3, 1.0), [(0, 0.0), (0.0, 0.05), (0.03, 0.085), (0.045, 0.085), (0.045, 0.0)], 'plastique', 10, 'accostage')
        # Marchepieds dans leur caisson, sous la porte.
        for z in (0.50, 0.84):
            pave(repere(), 1.22, 1.68, s * 1.045 - 0.125, s * 1.045 + 0.125, z, z + 0.035, 'chassis', 'antiderapant', 'passage', plan='marche', pas=(1, 1))
        for x in (1.205, 1.695):
            pave(repere(), x - 0.014, x + 0.014, s * 1.045 - 0.12, s * 1.045 + 0.12, 0.47, 1.25, 'chassis', 'chassis', 'chassis', plan='joue-marche', pas=(1, 1))
        pave(repere(), 1.21, 1.69, s * 0.90 - 0.012, s * 0.90 + 0.012, 0.52, 1.25, 'chassis', 'chassis', 'chassis', plan='fond-marche', pas=(1, 1))
        pastil = face((1.44, s * 1.0695, 1.62), (-s, 0, 0), (0, 0, 1))
        plaque(pastil, rond(0.082, 16), 0.004, 'caisse', 'tactique', plan='tactique', local=0, c=0.001)
    # Toit : trappe, feux de gabarit, antenne.
    f = face((1.62, 0.0, 2.895), (1, 0, 0), (0, 1, 0))
    plaque(f, cadre(-0.27, 0.27, -0.34, 0.34, 0.05), 0.070, 'toit', plan='trappe', c=0.012, pas=(2, 1))
    for s in (1, -1):
        barre((1.36, s * 0.20, 2.955), (1.36, s * 0.10, 2.955), 0.018, 'caisse-acc', 6)
        plaque(face((2.00, s * 0.70, 2.878), (0, -1, 0), (-1, 0, 0.1)), cadre(-0.05, 0.05, 0.0, 0.06, 0.012), 0.032, 'plastique', 'feu-orange', plan='gabarit', local=0, c=0.008)
    # Lunette arrière sous grillage.
    f = face((1.072, 0.0, 2.44), (0, -1, 0), (0.02, 0, 1))
    plaque(f, cadre(-0.46, 0.46, -0.20, 0.20, 0.04), 0.014, 'plastique', 'glace', plan='lunette', local=1, creux=(0.03, 0.010), pas=(2, 1))
    antenne((1.20, 0.72, 2.875), 1.8)


def nez():
    """Calandre à lames, pare-chocs droit et ses optiques, ailes, prise d'air."""
    f = face((3.566, 0.0, 1.31), (0, 1, 0), (0, 0, 1))
    plaque(f, cadre(-0.735, 0.735, 0.035, 0.585, 0.03), 0.026, 'plastique', 'ouie', plan='calandre', creux=(0.030, 0.022), pas=(2, 1))
    for i in range(8):
        v = 0.098 + 0.0605 * i
        poutre(f((-0.705, v, 0.010)), f((0.705, v, 0.010)), 0.040, 0.020, 'plastique', haut=(0.45, 0, 1), pas=(1, 1), plan='lame')
    for u in (-0.36, 0.36):
        poutre(f((u, 0.07, 0.012)), f((u, 0.55, 0.012)), 0.016, 0.030, 'plastique', haut=(1, 0, 0), plan='raidisseur')
    plaque(lambda p: f(np.asarray(p, float) + (0, 0.31, 0.030)), cadre(-0.13, 0.13, -0.040, 0.040, 0.015), 0.012, 'galva', plan='ecusson')
    P = [(3.40, -1.195), (3.52, -1.195), (3.648, -1.10), (3.648, 1.10), (3.52, 1.195), (3.40, 1.195)]
    r = lambda dx, k: [(x - dx * (x > 3.41), y * k) for x, y in P]
    loft([(0.93, r(0.02, 0.992)), (0.95, P), (1.20, P), (1.225, r(0.025, 0.99))], 'pare-chocs', 'pare-chocs', 'passage', plan='pare-chocs')
    h = face((3.649, 0.0, 1.085), (0, 1, 0), (0, 0, 1))
    en = lambda u, v=0.0, e=0.0: (lambda p: h(np.asarray(p, float) + (u, v, e)))
    for s in (1, -1):
        plaque(en(s * 0.76), rond(0.100, 18), 0.016, 'pare-chocs', 'ouie', plan='cuvelage', local=0, creux=(0.010, 0.006), c=0.005)
        plaque(en(s * 0.76, 0, 0.004), rond(0.084, 18), 0.022, 'galva', 'optique', plan='optique', local=0, c=0.006, pas=(2, 3))
        for u, c in ((0.965, 'feu-blanc'), (1.035, 'feu-orange')):
            plaque(en(s * u), cadre(-0.036, 0.036, -0.040, 0.040, 0.008), 0.018, 'plastique', c, plan='av-' + c, local=0, c=0.005)
        plaque(en(s * 0.46), cadre(-0.060, 0.060, -0.095, 0.095, 0.02), 0.012, 'chassis', plan='chape', c=0.004)
        manille(np.array((3.645, s * 0.46, 1.085)), (1, 0, 0), 0.055)
        plaque(face((3.45, s * 1.196, 1.09), (-s, 0, 0), (0, 0, 1)), cadre(-0.045, 0.045, -0.025, 0.025, 0.008), 0.012, 'plastique', 'feu-orange', plan='repetiteur',
               local=0, c=0.003)
        # Montants du capot au pare-chocs.
        poutre((3.46, s * 0.60, 1.21), (3.46, s * 0.60, 1.33), 0.06, 0.05, 'chassis', haut=(1, 0, 0), plan='support-capot')
    immatriculation(en(0.0, -0.005), 0.058, 0.25)
    n = np.array((0.095, -0.128, 0.0)); n /= np.linalg.norm(n)      # pan coupé de droite : classe de pont
    k = face((3.586, -1.1492, 1.085), (-n[1], n[0], 0), (0, 0, 1))
    plaque(k, rond(0.070, 16), 0.004, 'plastique', 'pastille', plan='pastille', local=0, c=0.001)
    tole_pliee(AILE, 0.80, 1.195, 'caisse')
    for s in (1, -1):                           # joue intérieure des passages de roue
        P = np.array([[(x, s * 0.79, 1.28 if x > 2.3 else 1.245) for x in (3.46, 2.4, 1.80)], [(x, s * 0.70, 0.98) for x in (3.42, 2.4, 1.80)]])
        nappe(P, [[(x, y) for x in (0, 1.0, 1.6)] for y in (0, 0.3)], 'joue-roue', 'passage', (0, s, 0), (1, 2))
        bavette(1.735, s, 0.42, 1.06, 0.36)
    quad((3.44, -0.79, 0.98), (3.44, 0.79, 0.98), (3.44, 0.80, 1.33), (3.44, -0.80, 1.33), (1, 0, 0), 'passage', densite=0.5)
    # Prise d'air et son col, à gauche du capot ; ouïes à droite.
    k = face((2.66, 0.875, 1.74), (-1, 0, 0), (0, 0, 1))
    plaque(k, cadre(-0.17, 0.17, -0.23, 0.20, 0.03), 0.125, 'plastique', 'ouie', plan='prise-air', c=0.018, creux=(0.030, 0.030), pas=(2, 1))
    persiennes(lambda p: k(np.asarray(p, float) + (0, 0, 0.096)), -0.138, 0.138, -0.198, 0.168, 6, 'plastique', e=0.024, plan='volet')
    k = face((2.72, -0.895, 1.76), (1, 0, 0), (0, 0, 1))
    plaque(k, cadre(-0.23, 0.23, -0.14, 0.14, 0.02), 0.034, 'caisse', 'ouie', plan='ouies', creux=(0.018, 0.024))
    persiennes(lambda p: k(np.asarray(p, float) + (0, 0, 0.011)), -0.209, 0.209, -0.118, 0.118, 5, 'caisse-acc', e=0.020, plan='volet-droit')


def bavette(x, s, z0, z1, l):
    """Bavette de caoutchouc derrière une roue, vue des deux côtés."""
    h = face((x, s * YR, z1), (0, -1, 0), (0.10, 0, 1))
    for k in (1, -1):
        plaque(lambda p, k=k: h(np.asarray(p, float) * (k, 1, k)), cadre(-l / 2, l / 2, z0 - z1, 0.0, 0.02), 0.010, 'plastique', plan='bavette', pas=(2, 1), c=0.003)


def chassis():
    p = repere()
    for s in (1, -1):
        pave(p, -3.50, 3.45, s * 0.42 - 0.04, s * 0.42 + 0.04, 0.92, 1.17, 'chassis', 'chassis', 'chassis', plan='longeron', pas=(1, 1))
        pave(p, X0 + 0.05, X1 - 0.02, s * 0.42 - 0.05, s * 0.42 + 0.05, 1.17, 1.262, 'chassis', 'chassis', plan='faux-chassis', pas=(1, 1))
    for x in (-3.40, -1.62, -0.2, 0.95, 1.9):
        pave(p, x - 0.05, x + 0.05, -0.38, 0.38, 0.95, 1.15, 'chassis', 'chassis', 'chassis', plan='traverse')
    pave(p, 1.75, 3.44, -0.36, 0.36, 0.74, 1.32, 'passage', 'passage', 'passage', plan='moteur', pas=(1, 1))
    pave(p, 0.55, 0.98, -0.24, 0.24, 0.62, 1.00, 'essieu', 'essieu', 'essieu', plan='transfert', pas=(1, 1))
    for a, b in (((-0.77, 0, 0.62), (0.55, 0, 0.76)), ((-2.12, 0, 0.62), (-1.10, 0, 0.62)), ((0.98, -0.1, 0.74), (2.31, 0, 0.62))):
        barre(a, b, 0.042, 'essieu', 8, (0, 2))
    for x in (AV, *AR):
        train(x, YR, R, L, RJ, n=40, rm=0.12, moyeu=0.09, creux=0.05 if x > 0 else 0.09)
    m = sum(AR) / 2
    for s in (1, -1):
        tuyau([(m + u, s * 0.56, 0.64 + 0.20 * (1 - (abs(u) / 0.68) ** 2)) for u in (-0.68, -0.35, 0, 0.35, 0.68)], 0.050, 'essieu', 6, plan='lames')
        tourne((m, s * 0.44, 0.84), (0, s, 0), [(0, 0.12), (0.20, 0.10), (0.24, 0.07), (0.24, 0.0)], 'essieu', 10, 'balancier')
        tuyau([(AV + u, s * 0.52, 0.76 + 0.13 * (abs(u) / 0.60) ** 2) for u in (-0.60, -0.3, 0, 0.3, 0.60)], 0.040, 'essieu', 6, plan='lames')
        barre((AV - 0.28, s * 0.62, 0.66), (AV - 0.10, s * 0.66, 1.12), 0.036, 'essieu', 6)          # amortisseur
        # Bavettes, et leurs tôles, devant et derrière le tandem.
        bavette(AR[1] - 0.70, s, 0.34, 1.24, 0.40)
        for x0, x1 in ((AR[1] - 0.72, AR[1] - 0.46), (AR[0] + 0.46, AR[0] + 0.70)):
            pave(p, x0, x1, s * YR - 0.19, s * YR + 0.19, 1.245, 1.262, 'chassis', 'chassis', 'chassis', plan='tole-bavette')
    barre((AV + 0.22, -0.72, 0.62), (AV + 0.22, 0.72, 0.62), 0.022, 'essieu', 6)                       # direction
    # Réservoir à gauche ; batteries, coffre et bouteilles d'air à droite.
    reservoir(0.10, 1.00, 0.90, 0.86, 0.50, 0.50)
    tourne((0.84, 0.98, 1.095), (0, 0, 1), [(0, 0.0), (0, 0.055), (0.035, 0.055), (0.045, 0.045), (0.045, 0.0)], 'plastique', 12, 'bouchon')
    for x0, x1, z0 in ((0.52, 1.00, 0.66), (0.06, 0.48, 0.70)):
        pave(p, x0, x1, -1.14, -0.66, z0, 1.12, 'chassis', 'chassis', 'chassis', plan=f'coffre{x0}', pas=(1, 1))
        f = face(((x0 + x1) / 2, -1.141, (z0 + 1.12) / 2), (1, 0, 0), (0, 0, 1))
        l, h = (x1 - x0) / 2 - 0.025, (1.12 - z0) / 2 - 0.025
        plaque(f, cadre(-l, l, -h, h, 0.02), 0.012, 'chassis', plan=f'porte{x0}')
        for u in (-l + 0.07, l - 0.07):
            barre(f((u, h - 0.03, 0.012)), f((u, h - 0.11, 0.020)), 0.012, 'galva', 5)
    for y in (-0.10, 0.12):
        tourne((-0.36, y, 0.78), (1, 0, 0), [(0, 0.0), (0.02, 0.06), (0.06, 0.085), (0.52, 0.085), (0.56, 0.06), (0.58, 0.0)], 'chassis', 12, 'air', (2, 3))
    pave(p, -3.42, -3.04, 0.70, 1.14, 0.80, 1.22, 'chassis', 'chassis', 'chassis', plan='coffre-ar', pas=(1, 1))
    f = face((-3.23, 1.141, 1.01), (-1, 0, 0), (0, 0, 1))
    plaque(f, cadre(-0.165, 0.165, -0.18, 0.18, 0.02), 0.012, 'chassis', plan='porte-ar')
    barre(f((0.0, 0.12, 0.012)), f((0.0, 0.05, 0.020)), 0.012, 'galva', 5)
    for x in (-3.32, -3.12):                    # jerrycans, à droite
        jerrycan(x, -0.92, 0.80)
    pave(p, -3.42, -3.02, -1.10, -0.74, 0.77, 0.80, 'chassis', 'chassis', 'chassis', plan='support-jerrycan')
    # Silencieux et sortie sur le côté droit.
    tourne((1.10, -0.62, 0.74), (1, 0, 0), [(0, 0.0), (0.0, 0.11), (0.03, 0.125), (0.62, 0.125), (0.65, 0.11), (0.65, 0.0)], 'echappement', 14, 'silencieux', (2, 3))
    tuyau([(1.12, -0.62, 0.74), (0.98, -0.66, 0.68), (0.80, -0.80, 0.60), (0.66, -1.00, 0.58), (0.62, -1.15, 0.57)], 0.045, 'echappement', 9, plan='echappement', pas=(1, 2))


def jerrycan(x, y, z):
    """Jerrycan de vingt litres debout, sa largeur en travers."""
    p = repere((x, y, z))
    pave(p, -0.080, 0.080, -0.165, 0.165, 0.0, 0.40, 'jerrycan', 'jerrycan', 'jerrycan', plan='jerrycan', pas=(1, 1))
    for u in (-0.04, 0.0, 0.04):
        barre(p((u, -0.07, 0.435)), p((u, 0.07, 0.435)), 0.011, 'jerrycan', 5)
    for v in (-0.07, 0.07):
        barre(p((-0.045, v, 0.435)), p((0.045, v, 0.435)), 0.011, 'jerrycan', 5)
        barre(p((0, v, 0.395)), p((0, v, 0.435)), 0.014, 'jerrycan', 5)
    barre(p((0.0, 0.125, 0.39)), p((0.0, 0.140, 0.445)), 0.024, 'jerrycan', 7)
    barre(p((0.088, -0.17, 0.24)), p((0.088, 0.17, 0.24)), 0.007, 'plastique', 4)


def ridelle(f, l, plan):
    """Panneau rabattable de demi-longueur `l`, à trois ondes, ses charnières et ses verrous."""
    plaque(f, cadre(-l, l, 0.0, RIDELLE), 0.026, 'plateau', plan=plan, pas=(2, 1))
    for v in (0.085, 0.210, 0.335):
        plaque(lambda p, v=v: f(np.asarray(p, float) + (0, v, 0.024)), cadre(-l + 0.05, l - 0.05, -0.036, 0.036, 0.010), 0.014, 'plateau', plan=plan + '-onde', c=0.010)
    for u in (-l * 0.62, l * 0.62):
        plaque(lambda p, u=u: f(np.asarray(p, float) + (u, 0.0, 0.026)), cadre(-0.022, 0.022, -0.09, 0.15), 0.018, 'chassis', plan='charniere', c=0.004)
        barre(f((u - 0.032, -0.015, 0.034)), f((u + 0.032, -0.015, 0.034)), 0.018, 'chassis', 6)
    for u in (-l + 0.035, l - 0.035):
        barre(f((u, RIDELLE - 0.12, 0.040)), f((u, RIDELLE - 0.02, 0.040)), 0.011, 'galva', 5)


def plateau():
    p = repere()
    pave(p, X0, X1, -DEMI, DEMI, SOL - 0.09, SOL, 'plateau', 'plateau', 'passage', plan='plancher', pas=(1, 1))
    for x in np.linspace(X0 + 0.25, X1 - 0.25, 9):
        pave(p, x - 0.035, x + 0.035, -DEMI + 0.05, DEMI - 0.05, 1.26, SOL - 0.09, 'chassis', 'chassis', 'chassis', plan='longrine')
    n = 3
    pan = (X1 - X0) / n
    for s in (1, -1):
        for i in range(n):
            ridelle(face((X0 + pan * (i + 0.5), s * DEMI, SOL - 0.01), (-s, 0, 0), (0, 0, 1)), pan / 2 - 0.015, 'ridelle')
        for i in range(n + 1):
            x = min(max(X0 + pan * i, X0 + 0.035), X1 - 0.035)
            pave(p, x - 0.035, x + 0.035, s * (DEMI + 0.012) - 0.035, s * (DEMI + 0.012) + 0.035, SOL - 0.10, SOL + RIDELLE + 0.03, 'chassis', 'chassis', 'chassis',
                 plan='ranchet', pas=(1, 1))
        barre((X0, s * (DEMI + 0.02), SOL - 0.055), (X1, s * (DEMI + 0.02), SOL - 0.055), 0.014, 'chassis', 5, (0, 2))      # barre d'arrimage
    f = face((X0, 0.0, SOL - 0.01), (0, -1, 0), (0, 0, 1))
    ridelle(f, DEMI - 0.015, 'hayon')
    for u in (-0.42, 0.42):                     # marches rabattues du hayon
        for v in (0.12, 0.30):
            anse(f((u - 0.13, v, 0.03)), f((u + 0.13, v, 0.03)), 0.055, (-1, 0, 0), 0.011, 'plastique')
    for s in (1, -1):                           # chaînes
        tuyau([f((s * 1.02, 0.36, 0.045)), f((s * 1.05, 0.22, 0.065)), f((s * 1.08, 0.40, 0.045))], 0.007, 'galva', 4, plan='tube-galva')
    g = face((X1, 0.0, SOL - 0.01), (0, 1, 0), (0, 0, 1))
    plaque(g, cadre(-DEMI + 0.015, DEMI - 0.015, 0.0, RIDELLE + 0.10), 0.024, 'plateau', plan='tete', pas=(2, 1))


def bache():
    """Bâche tendue sur ses arceaux : creusée entre deux, ridée, son bas froncé par le sandow."""
    zb = SOL + 0.27
    m = 6 * (ARCEAUX - 1) + 1
    X = np.linspace(X0 + 0.01, X1 - 0.01, m)
    A = np.array([[(x, a, b) for a, b in contour_bache(DEMI + 0.052, zb, HAUT, 0.034 * abs(math.sin(math.pi * (i % 6) / 6)) ** 0.8)] for i, x in enumerate(X)])
    w = A.reshape(-1, 3)
    r = (0.010 * bruit(w * (3.2, 1.0, 1.1), 2651) + 0.005 * bruit(w * (8.0, 2.0, 2.0), 2652)).reshape(A.shape[:2])
    r[[0, -1]] = 0.0
    c = np.array((0.0, 0.0, (zb + HAUT) / 2))
    v = A * (0, 1, 1) - c * (0, 1, 1)
    A = A + v / np.linalg.norm(v, axis=2, keepdims=True) * r[..., None]
    A[..., 1] = np.clip(A[..., 1], -1.197, 1.197)
    s = cumul(np.linalg.norm(np.diff(A[0], axis=0), axis=1))
    centre = np.stack([X * 0.97 + X.mean() * 0.03, 0 * X, 0 * X + (zb + HAUT) / 2 - 0.3], 1)
    q = np.stack(np.broadcast_arrays(X[:, None], s[None] - s[-1] / 2, zb), 2)
    nappe(A, np.stack(np.broadcast_arrays(X[:, None] - X[0], s[None]), 2), 'bache', 'bache', centre, (6, 2), q=q, lisse=True)
    # Ourlet du bas, décollé de la ridelle.
    for i, sy in ((0, 1), (-1, -1)):
        B = A[:, i]
        P = np.stack([B, B * (1, 0, 1) + (0, sy * (DEMI + 0.030), 0.004)])
        nappe(P, [[(x - X[0], y) for x in X] for y in (0, 0.02)], 'ourlet', 'corde', (0, 0, -1), (1, 6))
    for k, sens in ((0, -1), (-1, 1)):
        B = A[k]
        P = np.stack([B[:9], np.concatenate([B[:8:-1][:8], B[8:9]])])
        P = np.stack([P[0], P[0] * 0.75 + P[1] * 0.25, P[0] * 0.5 + P[1] * 0.5, P[0] * 0.25 + P[1] * 0.75, P[1]])
        P[1:4, :7, 0] += sens * (0.016 + 0.012 * bruit(P[1:4, :7].reshape(-1, 3) * (0, 5, 1.4), 2653)).reshape(3, 7)
        nappe(P, P[..., 1:], f'rideau{k}', 'rideau', (sens, 0, 0), (4, 2), q=P * (0, 1, 1) + (float(sens), 0, 0), lisse=True)
    for sx in (1, -1):
        W = np.linspace(X0 + 0.08, X1 - 0.08, 37)
        tuyau([(x, sx * (DEMI + (0.058 if i % 2 else 0.050)), zb + (0.075 if i % 2 else -0.045)) for i, x in enumerate(W)], 0.0065, 'corde', 4, plan='corde')


def arriere():
    """Traverse arrière : crochet d'attelage, feux, plaque, bandes de signalisation, prises."""
    p = repere()
    x = -3.60
    pave(p, x, x + 0.10, -1.16, 1.16, 0.84, 0.98, 'pare-chocs', 'pare-chocs', 'pare-chocs', plan='traverse-ar', pas=(1, 1))
    for s in (1, -1):
        pave(p, x + 0.08, -3.38, s * 0.42 - 0.05, s * 0.42 + 0.05, 0.86, 1.14, 'chassis', 'chassis', 'chassis', plan='patte-ar')
    f = face((x - 0.002, 0.0, 0.91), (0, -1, 0), (0, 0, 1))
    en = lambda u, v=0.0, e=0.0: (lambda q: f(np.asarray(q, float) + (u, v, e)))
    immatriculation(en(-0.60, 0.002), 0.055, 0.22)
    for s in (1, -1):
        for u, c in ((1.09, 'feu-orange'), (0.99, 'feu-rouge'), (0.89, 'feu-blanc')):
            plaque(en(s * u), cadre(-0.043, 0.043, -0.052, 0.052, 0.010), 0.028, 'plastique', c, plan='bloc-' + c, local=0, c=0.004)
        g = face((x + 0.05, s * 0.93, 1.115), (0, -1, 0), (0, 0, 1))
        plaque(g, cadre(-0.21, 0.21, -0.075, 0.075), 0.010, 'plastique', 'chevron', plan='chevron', local=0, pas=(2, 1), c=0.002)
        for u in (-0.15, 0.15):
            barre((x + 0.045, s * 0.93 + u, 0.96), (x + 0.045, s * 0.93 + u, 1.06), 0.010, 'plastique', 4)
        manille(np.array((x, s * 0.26, 0.91)), (-1, 0, 0), 0.05)
    plaque(en(0.0, 0.03), cadre(-0.14, 0.14, -0.14, 0.12, 0.03), 0.016, 'chassis', plan='platine', c=0.004)
    # Crochet : corps, bec ouvert vers le haut, verrou.
    o = np.array((x - 0.014, 0.0, 0.93))
    tuyau([o, o + (-0.030, 0, 0.0)], 0.045, 'essieu', 9, plan='crochet')
    tuyau([o + (-0.012, 0, -0.045), o + (-0.035, 0, -0.060)], 0.030, 'essieu', 7, plan='crochet')
    tuyau([o + (-0.02, 0, 0.055), o + (-0.036, 0, 0.040), o + (-0.036, 0, -0.03)], 0.018, 'galva', 7, plan='tube-galva')
    for u in (0.44, 0.53):                      # prises de la remorque
        tourne(f((u, 0.02, 0.0)), (-1, 0, 0), [(0, 0.030), (0.022, 0.030), (0.024, 0.026), (0.026, 0.0)], 'plastique', 10, 'prise')


# ---------------------------------------------------------------------------
# Peinture.


def peindre_pare_brise(h, balais, r=0.62, bas=0.0, volant=True):
    """Pare-brise haut de `h`, vu du dehors, en (u, v) à partir de `bas` : poussière hors des secteurs balayés autour
    de `balais`, volant et dossiers dans l'ombre, ciel en haut."""
    def f(q, flou):
        u, v = q[:, 0], q[:, 1] - bas
        t = Toile(len(q), np.array((34, 41, 45)) / 255, flou)
        n = np.clip(v / h, 0, 1)
        t.c += (np.array((112, 130, 138), np.float32) / 255 - t.c) * np.clip(0.05 + 0.60 * n ** 2.0, 0, 1)[:, None].astype(np.float32)
        for c in (-0.46, 0.46):                 # dossiers, volant à gauche
            d = np.maximum(boite(u, v, c - 0.22, c + 0.22, -0.2, 0.36, 0.10), -9)
            t.pose(d, np.array((22, 25, 27)) / 255, 0.55)
            t.pose(boite(u, v, c - 0.11, c + 0.11, 0.38, 0.52, 0.04), np.array((22, 25, 27)) / 255, 0.45)
        if volant:
            t.trait(np.where(v < 0.30, np.hypot((u - 0.46) * 0.95, (v - 0.10) * 1.5) - 0.20, 9.0), np.array((12, 13, 14)) / 255, 0.016, 0.8)
        g = np.sin(u * 2.6 - v * 3.4 + 0.5)     # reflet en biais
        t.eclat(0.22 * np.clip(g - 0.62, 0, 1) * 2.4)
        balaye = np.full(len(q), 9.0)
        for b in balais:
            d = np.hypot(u - b[0], v - b[1])
            balaye = np.minimum(balaye, np.maximum(np.abs(d - r * 0.62) - r * 0.36, b[1] + 0.02 - v))
        p = np.stack([u, v, 0 * u], 1)
        k = np.clip(0.34 + 0.25 * bruit(p * 3.0, 2661) + 0.15 * bruit(p * 17, 2662), 0, 0.6) * np.clip(0.5 + balaye / 0.02, 0.16, 1)
        k = np.maximum(k, 0.5 * np.exp(-(balaye / 0.012) ** 2) * (0.5 + 0.5 * bruit(p * 25, 2663)))
        t.c += (BOUE.astype(np.float32) * 1.12 - t.c) * np.clip(k, 0, 0.62)[:, None].astype(np.float32)
        return t.c
    return f


def peindre_glace_laterale(q, flou):
    """Glace latérale : sombre, reflet du ciel et de l'horizon, poussière du bas. Un `local` par taille de glace."""
    u, v, k = q.T
    t = Toile(len(q), np.array((32, 39, 43)) / 255, flou)
    h = np.zeros(len(q))
    for i in np.unique(np.round(k)):
        g = np.round(k) == i
        h[g] = (v[g] - v[g].min()) / max(np.ptp(v[g]), 1e-6)
    t.c += (np.array((108, 126, 134), np.float32) / 255 - t.c) * np.clip(0.06 + 0.5 * np.clip((h - 0.30) / 0.7, 0, 1) ** 1.3, 0, 1)[:, None].astype(np.float32)
    t.pose(0.30 + 0.03 * np.sin(u * 23) + 0.02 * np.sin(u * 57) - h, np.array((26, 31, 32)) / 255, 0.35)
    t.eclat(0.20 * np.clip(np.sin(u * 5.0 + v * 6.0 + 0.9) - 0.7, 0, 1) * 3)
    p = np.stack([u, v, 0 * u], 1)
    k = np.clip(0.30 - h * 0.35 + 0.16 * bruit(p * 6, 2664), 0, 0.45)
    t.c += (BOUE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
    return t.c


def rideau_a_fenetres(camo, graine):
    """Rideau lacé, percé à l'arrière de deux fenêtres de plastique souple."""
    fond = peindre_rideau(camo, graine)

    def f(q, flou):
        s, y, z = q.T
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = fond(q, flou).astype(np.float32)
        a = np.abs(y)
        d = np.where(s < 0, boite(a, z, 0.24, 0.52, 2.52, 2.86, 0.05), 9.0)
        t.pose(d - 0.035, VERT_CE * 0.62, 0.95)
        t.pose(d, np.array((92, 98, 92)) / 255)
        t.c += (np.array((186, 190, 178), np.float32) / 255 - t.c) * (np.clip(-d / 0.01, 0, 1) * np.clip(0.18 + 0.5 * bruit(np.stack([y * 9, z * 5, 0 * y], 1), graine + 7), 0, 0.6))[
            :, None].astype(np.float32)
        t.trait(d - 0.026, NOIR, 0.003, 0.5)
        bas = z - (SOL + 0.27)
        k = np.clip(0.55 - bas / 0.9 + 0.35 * bruit(q * (0, 2.6, 2.6), graine + 8), 0, 0.5)
        t.c += (BOUE.astype(np.float32) * 0.9 - t.c) * k[:, None].astype(np.float32)
        return t.c
    return f


def peindre_jerrycan(graine):
    """Jerrycan : croix emboutie des deux faces, peinture usée aux arêtes, coulure du bouchon."""
    def f(q, flou):
        t = Toile(len(q), VERT_CE * 0.80, flou)
        u, v, g = q.T
        t.eclat(0.10 * bruit(q * (9, 9, 0.3), graine) + 0.06 * bruit(q * (38, 38, 1), graine + 1))
        large = (np.round(g) % 10 % 2 == 1) & (v > 0.001)        # les deux grandes faces
        a, b = u - 0.165, v - 0.195
        d = np.where(large, np.minimum(np.abs(a * 0.77 - b * 0.64), np.abs(a * 0.77 + b * 0.64)), 9.0)
        d = np.where((np.abs(a) < 0.125) & (np.abs(b) < 0.150), d, 9.0)
        t.eclat(0.22 * np.exp(-(d / 0.007) ** 2) - 0.26 * np.exp(-((d - 0.015) / 0.006) ** 2))
        t.trait(np.where(large, boite(a, b, -0.140, 0.140, -0.170, 0.170, 0.03), 9.0), NOIR, 0.004, 0.45)
        k = np.clip(0.15 + 0.5 * bruit(q * (6, 6, 0.3), graine + 2) + 0.3 * bruit(q * (25, 25, 1), graine + 3), 0, 0.5)
        t.c += (BOUE.astype(np.float32) * 0.9 - t.c) * k[:, None].astype(np.float32)
        e = np.minimum(np.abs(a) - 0.165, np.abs(b) - 0.195) + 0.012
        k = np.where(large, bruit(q * (22, 22, 1), graine + 4) + 0.5 * bruit(q * (70, 70, 1), graine + 5) + np.clip(e * 30, -1, 0.4), 0)
        t.pose(np.where(k > 0.42, -0.003, 0.01), METAL * 0.55, 0.6)
        return t.c
    return f


def peindre_sombre(couleur, graine):
    """Acier peint en noir, râpé, poussiéreux."""
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        t.eclat(0.10 * bruit(q * 2.2, graine) + 0.06 * bruit(q * 17, graine + 1))
        k = np.clip(0.30 + 0.45 * bruit(q * 3.4, graine + 2) + 0.25 * bruit(q * 19, graine + 3), 0, 0.55)
        t.c += (BOUE.astype(np.float32) * 0.85 - t.c) * k[:, None].astype(np.float32)
        e = bruit(q * 11, graine + 4) + 0.6 * bruit(q * 37, graine + 5)
        t.pose(np.where(e > 0.95, -0.003, 0.01), METAL * 0.6, 0.6)
        return t.c
    return f


def gbc_180():
    chassis(); cabine(); nez(); plateau(); bache(); arriere()
    P = communs(CAMO, 2630, R, L, RJ, '6023 0533', jante=VERT_CE * 0.86, boulons=10, rb=0.165, trous=0, rm=0.12)
    c = peindre_caisse(CAMO, 2610, details, boue=(0.7, 1.55))
    x = (X0 - 0.03, X1 + 0.03)
    P.update({
        'caisse': c, 'toit': c, 'caisse-acc': gris(VERT_CE * 0.78, 2631, 2.0), 'chassis': peindre_caisse(VERT_CE * 0.80, 2632, boue=(0.6, 1.5)),
        'plateau': peindre_caisse(CAMO, 2633, boue=(1.0, 2.1)), 'pare-chocs': peindre_sombre(NOIR * 1.7, 2634), 'glace': peindre_glace_laterale,
        'pare-brise': peindre_pare_brise(0.70, ((-0.62, 0.0), (0.12, 0.0))), 'ouie': gris(NOIR * 0.6, 2635, 2.0), 'optique': peindre_optique(0.082),
        'pastille': pastille('13', 0.070), 'tactique': tactique('T', '2'), 'antiderapant': gris(NOIR * 1.5, 2636, 3.0), 'chevron': peindre_chevron,
        'echappement': gris(ROUILLE * 0.62, 2637, 3.0), 'jerrycan': peindre_jerrycan(2638),
        'bache': peindre_bache(CAMO_BACHE, 2643, x, ARCEAUX), 'rideau': rideau_a_fenetres(CAMO_BACHE, 2646), 'corde': gris(np.array((132, 124, 98)) / 255, 2649, 2.0),
    })
    return P, ()

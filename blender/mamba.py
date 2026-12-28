# SAMP/T Mamba (E-01) : importé par terrestres.py. Lanceur en position de route : porteur civil 8 × 8 à cabine avancée,
# grue et mât derrière elle, huit conteneurs d'Aster 30 couchés sur leur berceau. Cotes publiques : environ 12 m de long,
# 2,55 m de large ; le reste relevé sur des photographies (à vérifier).
from camions import arriere, peindre_chevron, reservoir
from griffon import plus, vers
from roulants import *
from vbci_vci import coffre, pans

R, L, RJ = 0.625, 0.385, 0.295                  # roue de 14.00 R 20
AV, AR, YR = (4.42, 2.50), (-2.95, -4.35), 1.055
CAMO = lambda q: centre_europe(q, 3512, 1.25)
X0 = 3.60                                       # dos de la cabine
# Cabine : cote, nez, demi-largeur.
CABINE = [(1.36, 5.67, 1.20), (1.42, 5.72, 1.235), (1.76, 5.765, 1.245), (2.10, 5.745, 1.245), (2.16, 5.715, 1.24),
          (3.00, 5.40, 1.165), (3.08, 5.33, 1.145), (3.15, 5.18, 1.09), (3.19, 4.95, 0.98)]
BOMBE, RAYON = 0.07, 0.22
SOL = 1.54                                      # dessus du plateau
CX, CL = 0.95, 5.30                             # bouche des conteneurs, longueur
GRIS_CONTENEUR = np.array((112, 111, 94)) / 255


def nez(y, z):
    """Abscisse de la face avant de la cabine."""
    Z, X, D = (np.array(c) for c in zip(*CABINE))
    return np.interp(z, Z, X) - BOMBE * (np.asarray(y) / np.interp(z, Z, D)) ** 2


def contour(xf, l, x0, bombe=BOMBE, r=RAYON):
    """Contour vu de dessus : face avant bombée, coins ronds, dos droit."""
    x = lambda y: xf - bombe * (y / l) ** 2
    m = l - r
    a = np.radians(np.linspace(-90, 0, 5))
    C = [(x0, -l + 0.05), (x0 + 0.05, -l)] + [(x(m) - r + r * math.cos(t), -m + r * math.sin(t)) for t in a]
    return C + [(x(0.5), -0.5), (xf, 0.0), (x(0.5), 0.5)] + [(x(m) - r + r * math.cos(t), m - r * math.sin(t)) for t in a[::-1]] + [(x0 + 0.05, l), (x0, l - 0.05)]


def flanc(x, z):
    """Plan du haut de la porte (bâbord), u vers l'arrière."""
    return face((x, np.interp(z, [2.16, 3.00], [1.24, 1.165]), z), (-1, 0, 0), (0, -0.075, 0.84))


PORTE = [(5.30, 1.45), (5.34, 2.16), (5.09, 3.01), (4.08, 3.01), (4.08, 1.60), (4.22, 1.45)]


def details(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    cote = (a > 1.10) & (x > X0) & (z > 1.40)
    t.trait(np.where(cote, poly(x, z, PORTE), 9.0), NOIR, 0.007, 0.85)
    t.trait(np.where(cote & (x < 4.0), z - 2.16, 9.0), NOIR, 0.005, 0.5)
    t.trait(np.where(cote & (x < 4.08) & (x > 3.66), boite(x, z, 3.68, 4.02, 2.24, 2.96, 0.04), 9.0), NOIR, 0.005, 0.4)
    av = (x > 5.35) & (a < 1.12) & (z < 2.2)    # volet de la face avant et son arête
    t.trait(np.where(av, boite(y, z, -1.03, 1.03, 1.72, 2.125, 0.05), 9.0), NOIR, 0.008, 0.8)
    t.eclat(np.where(av & (z < 1.72) & (z > 1.69), -0.25, 0.0))
    toit = (z > 3.12) & (x > X0)
    for b in (3.95, 4.75):
        t.trait(np.where(toit, x - b, 9.0), NOIR, 0.005, 0.4)
    t.trait(np.where(toit, a - 0.80, 9.0), NOIR, 0.004, 0.35)
    # Chant du plateau : trous d'arrimage ; vis des coffres.
    chant = (a > 1.19) & (z > 1.38) & (z < SOL) & (x < 2.2)
    k = np.abs((x / 0.30 + 0.5) % 1 - 0.5) * 0.30
    t.pose(np.where(chant, np.hypot(k, z - 1.47) - 0.026, 9.0), NOIR * 0.5)
    coulures(t, np.where(a > 1.0, x, y), z, 3521, 0.6, 1.0 * (z > 1.3), 0.5)


# ---------------------------------------------------------------------------
# Cabine.


def bande_avant(y0, y1, z0, z1, h, sorte, n=(8, 5), pince=0.0):
    """Surface posée à `h` de la face avant ; `pince` : resserrement en haut. Peinte en (y, z)."""
    Y, Z = np.linspace(y0, y1, n[0] + 1), np.linspace(z0, z1, n[1] + 1)
    k = 1 - pince * (Z - z0) / (z1 - z0)
    A = np.array([[(nez(y * c, z) + h, y * c, z) for y in Y] for z, c in zip(Z, k)])
    nappe(A, A[..., 1:], 'avant-' + sorte, sorte, (1, 0, 0.2), (1, 2), q=np.concatenate([A[..., 1:], 0 * A[..., :1]], 2))


def cabine():
    pans((0, 0, 0), [(z, contour(xf, l, X0)) for z, xf, l in CABINE], 'caisse', 'cabine', pas=(1, 1))
    bande_avant(-1.045, 1.045, 2.150, 2.995, 0.006, 'joint', pince=0.055)
    bande_avant(-1.005, 1.005, 2.185, 2.962, 0.011, 'pare-brise', pince=0.055)
    for y in (0.62, -0.28):                     # essuie-glaces
        g = lambda dy, z, h: np.array((nez(y + dy, z) + h, y + dy, z))
        barre(g(0.10, 2.13, 0.03), g(-0.32, 2.26, 0.045), 0.013, 'plastique', 5)
        barre(g(-0.62, 2.215, 0.035), g(0.16, 2.275, 0.035), 0.012, 'plastique', 4)
        tourne(g(0.10, 2.13, 0.0), (1, 0, 0.2), [(0, 0.028), (0.045, 0.024), (0.05, 0.0)], 'plastique', 8, 'axe-essuie-glace')
    f = vers((nez(0.4, 1.56) + 0.002, 0.0, 1.56), (1, 0))
    plaque(f, [(-0.60, -0.10), (0.60, -0.10), (0.78, 0.115), (-0.78, 0.115)], 0.026, 'caisse', 'ouie', plan='calandre', creux=(0.020, 0.018), c=0.006)
    for v in (-0.055, -0.010, 0.035, 0.080):
        l = 0.62 + (v + 0.10) * 0.80
        poutre(f((-l + 0.03, v, 0.016)), f((l - 0.03, v, 0.016)), 0.014, 0.018, 'plastique', haut=(1, 0, 0), plan='lame-calandre')
    g = face((nez(0.45, 1.99) + 0.006, 0.45, 1.99), (-0.03, 1, 0), (0, 0, 1))
    immatriculation(g, 0.048, 0.24)
    for s in (1, -1):                           # poignées de lavage au coin du pare-brise
        plaque(face((nez(0.98, 2.09) + 0.004, s * 0.98, 2.10), (0, 1, 0), (0, 0, 1)), cadre(-0.035, 0.035, -0.03, 0.03, 0.01), 0.026, 'plastique', plan='butee')
    M = dict(miroir=True)
    o = flanc(5.40, 2.16)
    k = lambda P: [(5.40 - x, (z - 2.16) / 0.996) for x, z in P]
    plaque(plus(o, 0, 0, 0.001), k([(5.27, 2.12), (5.05, 2.93), (4.24, 2.93), (4.24, 2.33), (4.66, 2.12)]), 0.012, 'plastique', 'vitre', plan='vitre-porte', local=1, creux=(0.040, 0.007), c=0.004, pas=(2, 1), **M)
    b = face((4.24, 1.246, 1.86), (-1, 0, 0), (0, 0, 1))
    plaque(b, cadre(-0.055, 0.075, -0.10, 0.10, 0.03), 0.014, 'plastique', 'ouie', plan='poignee', creux=(0.014, 0.010), c=0.004, **M)
    plaque(plus(b, 0.03, 0, 0.004), cadre(-0.018, 0.018, -0.07, 0.07, 0.008), 0.018, 'plastique', plan='levier', **M)
    for s in (1, -1):
        # Deux miroirs de chaque côté, sur leur potence, et la main courante du montant.
        p = np.array((5.24, s * 1.19, 2.96))
        tuyau([p, p + (0.13, s * 0.17, 0.02), p + (0.13, s * 0.22, -0.05), p + (0.13, s * 0.22, -0.82), p + (0.10, s * 0.14, -0.86), p + (0.09, s * 0.05, -0.84)], 0.017, 'plastique', 6, plan='tube-plastique')
        retroviseur(p + (0.12, s * 0.12, -0.13), s, 0.28, 0.24, ((0.03, 0.10, 0.0),))
        retroviseur(p + (0.12, s * 0.12, -0.50), s, 0.42, 0.24, ((0.03, 0.10, 0.0),))
        anse((3.86, s * 1.235, 1.75), (3.86, s * 1.20, 2.55), 0.06, (0, s, 0), 0.013, 'plastique')
        plaque(face((5.02, s * 1.246, 1.52), (-s, 0, 0), (0, 0, 1)), cadre(-0.045, 0.045, -0.022, 0.022), 0.012, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)
    # Miroir d'accostage pendu au toit, feux de gabarit, trappe.
    tuyau([(5.18, -0.10, 3.14), (5.42, -0.10, 3.18), (5.60, -0.10, 3.10), (5.64, -0.10, 2.92)], 0.018, 'plastique', 6, plan='tube-plastique')
    retroviseur((5.64, -0.10, 2.92), 1, 0.17, 0.26, ((0.0, 0.0, -0.06),))
    t = face((0, 0, 3.188), (1, 0, 0), (0, 1, 0))
    plaque(t, cadre(4.10, 4.66, -0.30, 0.30, 0.06), 0.040, 'caisse', plan='trappe-toit', c=0.014, pas=(1, 1))
    for y in (0.86, -0.86):
        pave(repere((5.14, y, 3.13)), -0.07, 0.06, -0.09, 0.09, 0.0, 0.055, 'plastique', 'plastique', plan='feu-toit')
        plaque(vers((5.202, y, 3.157), (1, 0)), cadre(-0.07, 0.07, -0.018, 0.018), 0.004, 'plastique', 'feu-orange', plan='gabarit', local=0, c=0.001)
    # Dos : panneau, prise d'air et filtre, échappement.
    r = face((X0 - 0.001, 0.0, 1.50), (0, -1, 0), (0, 0, 1))
    plaque(r, cadre(-0.98, 0.98, 0.02, 1.52, 0.08), 0.020, 'caisse', plan='dos', c=0.008, pas=(2, 1))
    pans((3.40, 0.90, 0.0), [(1.56, rectangle(-0.15, 0.17, -0.24, 0.24)), (2.86, rectangle(-0.15, 0.17, -0.24, 0.24)), (3.06, rectangle(-0.07, 0.17, -0.20, 0.20))], 'plastique', 'prise-air', pas=(1, 1))
    persiennes(face((3.40, 1.142, 2.62), (-1, 0, 0), (0, 0, 1)), -0.12, 0.10, -0.24, 0.18, 7, 'plastique', e=0.018, plan='grille-air')
    for z in np.linspace(1.72, 2.26, 7):        # soufflet du conduit
        pave(repere(), 3.235, 3.575, 0.648, 1.152, z - 0.022, z + 0.022, 'plastique', 'plastique', 'plastique', plan='soufflet')
    tuyau([(3.36, -0.98, 1.15), (3.36, -0.98, 2.72), (3.30, -0.98, 2.92), (3.16, -1.02, 3.02)], 0.070, 'echappement', 10, plan='echappement', pas=(1, 2))
    tourne((3.36, -0.98, 1.55), (0, 0, 1), [(0, 0.075), (0.03, 0.125), (0.85, 0.125), (0.88, 0.075)], 'echappement', 14, 'silencieux', (1, 2))
    antenne((3.74, 1.00, 3.15), 2.7)
    antenne((3.74, -1.00, 3.15), 1.7)


def pare_chocs():
    """Pare-chocs noir enveloppant, phares, bouche d'aération, marchepied."""
    C = lambda d, l=1.255: contour(5.90 - d, l, 5.10, 0.09, 0.26)
    pans((0, 0, 0), [(0.58, C(0.16, 1.22)), (0.68, C(0.05)), (0.94, C(0.0)), (1.02, C(0.0)), (1.05, C(0.035)), (1.25, C(0.045)), (1.32, C(0.10, 1.24))], 'plastique', 'pare-chocs', pas=(1, 1))
    f = vers((5.892, 0.0, 0.88), (1, 0))
    plaque(f, [(-0.40, -0.20), (0.40, -0.20), (0.52, 0.05), (0.46, 0.10), (-0.46, 0.10), (-0.52, 0.05)], 0.030, 'plastique', 'ouie', plan='bouche', creux=(0.030, 0.024), c=0.008)
    for v in (-0.12, -0.05, 0.02):
        poutre(f((-0.40, v, 0.016)), f((0.40, v, 0.016)), 0.014, 0.020, 'plastique', haut=(1, 0, 0), plan='lame-calandre')
    for u in (-0.20, 0.0, 0.20):
        poutre(f((u, -0.17, 0.018)), f((u, 0.07, 0.018)), 0.014, 0.020, 'plastique', haut=(1, 0, 0), plan='lame-calandre')
    for s in (1, -1):
        g = vers((5.815, s * 0.85, 1.155), (1, 0.14 * s))
        plaque(g, cadre(-0.24, 0.24, -0.085, 0.085, 0.03), 0.034, 'plastique', 'fond-phare', plan='phare', local=0, creux=(0.012, 0.020), c=0.006, pas=(2, 1))
        for u in (-0.135, 0.02):
            plaque(plus(g, u * s, 0.0, 0.015), rond(0.066, 16), 0.010, 'plastique', 'optique', plan='phare-optique', local=0, c=0.002, pas=(1, 2))
        plaque(plus(g, 0.155 * s, 0.0, 0.015), cadre(-0.058, 0.058, -0.066, 0.066, 0.01), 0.010, 'plastique', 'feu-orange', plan='clignotant', local=0, c=0.002, pas=(1, 1))
        plaque(plus(vers((5.858, s * 0.80, 0.80), (1, 0.13 * s)), 0, 0), cadre(-0.075, 0.075, -0.030, 0.030, 0.01), 0.014, 'plastique', 'feu-blanc', plan='brouillard', local=0, c=0.003)
        manille(np.array((5.86, s * 0.60, 0.66)), (1, 0, 0), 0.058)
        pave(repere((5.76, s * 0.60, 0.66)), -0.14, 0.12, -0.05, 0.05, -0.05, 0.05, 'charniere', 'charniere', 'charniere', plan='chape-av')
        # Marchepied creusé dans le coin, derrière le pare-chocs.
        h = face((5.33, s * 1.256, 0.86), (-s, 0, 0), (0, 0, 1))
        plaque(h, cadre(-0.17, 0.17, -0.15, 0.15, 0.04), 0.010, 'plastique', 'ouie', plan='niche', creux=(0.014, 0.008), c=0.003)
        plaque(plus(h, 0, -0.10, 0.004), cadre(-0.15, 0.15, -0.018, 0.018), 0.022, 'plastique', 'antiderapant', plan='marche', c=0.004)
        plaque(plus(h, 0, 0.26), cadre(-0.15, 0.15, -0.030, 0.030, 0.01), 0.018, 'plastique', 'antiderapant', plan='marche-haute', c=0.004)
    plaque(plus(vers((5.852, -0.42, 1.18), (1, -0.05)), 0, 0), rond(0.070, 18), 0.006, 'pastille', plan='pastille', local=0, c=0.001)
    pave(repere(), 4.9, 5.60, -0.56, 0.56, 0.52, 0.80, 'passage', 'passage', 'passage', plan='sabot', pas=(1, 1))


# ---------------------------------------------------------------------------
# Châssis.


def garde_boue(x, a0, a1, r, y0, y1, n, sorte='aile', plan='garde-boue'):
    for s in (1, -1):
        A = [np.array([(x + k * math.cos(b), s * y, R + 0.05 + k * math.sin(b)) for y, k in ((y0, r), (y1 - 0.02, r), (y1, r - 0.025), (y1, r - 0.085), (y1 - 0.02, r - 0.025), (y0, r - 0.02), (y0, r))])
             for b in np.radians(np.linspace(a0, a1, n))]
        peau(A, plan, sorte, (2 if n > 7 else 1, 3))


def chassis():
    for s in (1, -1):
        pave(repere(), -5.82, 5.30, s * 0.42 - 0.045, s * 0.42 + 0.045, 0.93, 1.24, 'chassis', 'chassis', 'chassis', plan='longeron', pas=(1, 1))
    for x in (-5.4, -3.65, -2.0, -0.6, 0.9, 3.4):
        pave(repere(), x - 0.06, x + 0.06, -0.38, 0.38, 0.95, 1.20, 'chassis', 'chassis', 'chassis', plan='traverse')
    pave(repere(), 3.55, 5.25, -0.60, 0.60, 0.78, 1.40, 'passage', 'passage', 'passage', plan='moteur', pas=(1, 1))
    barre((AR[1], 0, 0.72), (3.6, 0, 0.82), 0.05, 'essieu', 8, (0, 2))
    for x in AV + AR:
        train(x, YR, R, L, RJ, rm=0.13, moyeu=0.09, creux=0.06 if x > 0 else 0.11)
    for s in (1, -1):
        for x in AV:
            tuyau([(x + u, s * 0.54, 0.82 + 0.14 * (abs(u) / 0.66) ** 2) for u in (-0.66, -0.3, 0, 0.3, 0.66)], 0.045, 'essieu', 6, plan='lames')
        m = sum(AR) / 2
        tuyau([(m + u, s * 0.56, 0.72 + 0.24 * (1 - (abs(u) / 0.80) ** 2)) for u in (-0.80, -0.4, 0, 0.4, 0.80)], 0.055, 'essieu', 6, plan='lames')
        # Ailes : celle de la cabine, large ; celle du deuxième essieu, à pans, sa bavette ; deux arceaux à l'arrière.
        b = face((AV[1] - 0.80, s * 1.03, 1.10), (0, -1, 0), (0.06, 0, 1))
        c = face((AV[0] - 0.78, s * 1.03, 1.05), (0, -1, 0), (0.05, 0, 1))
        for f in (b, c):
            for e in (1, -1):
                plaque(lambda p, e=e, f=f: f(np.asarray(p, float) * (e, 1, e)), cadre(-0.23, 0.23, -0.66, 0.10), 0.012, 'plastique', plan='bavette', pas=(2, 1))
        plaque(face((2.92, s * 1.283, 1.33), (-s, 0, 0), (0, 0, 1)), cadre(-0.06, 0.06, -0.022, 0.022), 0.010, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)
        plaque(face((2.10, s * 1.283, 1.33), (-s, 0, 0), (0, 0, 1)), cadre(-0.06, 0.06, -0.022, 0.022), 0.010, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)
        barre((-2.10, s * 1.15, 1.34), (-5.10, s * 1.15, 1.34), 0.022, 'plastique', 6)
        for x in AR:
            barre((x, s * 0.45, 1.34), (x, s * 1.20, 1.34), 0.022, 'plastique', 6)
        # Entre les essieux : réservoir, bouteilles d'air, lisses de protection.
        reservoir(0.02, 0.98, s * 0.88, 0.92, 0.58, 0.54, 'plastique')
        tourne((0.72, s * 0.90, 1.18), (0, 0, 1), [(0, 0.0), (0, 0.06), (0.05, 0.06), (0.06, 0.0)], 'charniere', 10, 'bouchon')
        for z, y in ((0.80, 0.98), (1.06, 0.98), (0.93, 0.74)):
            tourne((-0.72, s * y, z), (1, 0, 0), [(0, 0.0), (0.03, 0.115), (0.58, 0.115), (0.61, 0.0)], 'plastique', 12, 'bouteille', (1, 2), lisse=True)
        for z in (0.70, 0.98):
            pave(repere(), -2.02, 1.02, s * 1.225 - 0.018, s * 1.225 + 0.018, z - 0.050, z + 0.050, 'plastique', 'plastique', 'plastique', plan='lisse', pas=(1, 1))
        for x in (-1.90, -0.50, 0.90):
            poutre((x, s * 1.195, 0.62), (x, s * 1.195, 1.42), 0.05, 0.05, 'plastique', haut=(0, 1, 0), plan='support-lisse')
        plaque(face((-0.50, s * 1.244, 0.98), (-s, 0, 0), (0, 0, 1)), cadre(-1.05, 1.05, -0.016, 0.016), 0.003, 'jaune', plan='jaune', c=0.001, pas=(2, 1))
        # Marches et coffre à batteries entre les deux essieux avant.
        pave(repere(), 3.30, 3.62, s * 0.98 - 0.24, s * 0.98 + 0.25, 0.62, 1.20, 'plastique', 'antiderapant', 'plastique', plan='batteries', pas=(1, 1))
        for z in (0.74, 1.00):
            plaque(face((3.46, s * 1.232, z), (-s, 0, 0), (0, 0, 1)), cadre(-0.13, 0.13, -0.08, 0.08, 0.02), 0.004, 'ouie', 'ouie', plan='marche-coffre', c=0.001)
    garde_boue(AV[0], 8, 176, 0.755, 0.62, 1.285, 13, plan='aile-cabine')
    garde_boue(AV[1], 14, 166, 0.80, 0.72, 1.28, 6, plan='aile-pans')
    for x in AR:
        garde_boue(x, 12, 168, 0.715, 0.80, 1.25, 11)
    n = len(NAPPES)                             # roue de secours, à plat sous le plateau
    roue(0.0, 0.0, R, L * 0.9, RJ, 1, n=24, plan='secours')
    for x in NAPPES[n:]:
        x.P = x.P - (0, 0, R)
        x.sens = x.sens - (0, 0, R) if x.sens.ndim > 1 else x.sens
    deplacer(n, np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]]), np.array((-1.38, 0.58, 1.06)))
    arriere(-5.90, AR[1])


def verins():
    """Béquilles relevées : deux derrière le deuxième essieu, deux au bout du plateau."""
    for s in (1, -1):
        for x, y, z0, z1 in ((1.36, 1.10, 1.02, 2.00), (-5.62, 1.08, 1.00, 2.62)):
            coffre(repere((x, s * y, 0.0)), -0.12, 0.12, -0.12, 0.12, z0, z1, 'plastique', 'plastique', 'plastique', plan=f'bequille{z1}', pas=(1, 1))
            coffre(repere((x, s * y, 0.0)), -0.14, 0.14, -0.14, 0.14, z1 - 0.10, z1 - 0.03, 'plastique', 'plastique', 'plastique', plan='collier-bequille')
            tourne((x, s * y, z0 + 0.02), (0, 0, -1), [(0, 0.0), (0, 0.075), (0.16, 0.075), (0.17, 0.050), (0.34, 0.050), (0.35, 0.09), (0.38, 0.09), (0.38, 0.0)], 'galva', 12, 'tige-bequille', (1, 2))
            pave(repere((x, s * y, z0 - 0.38)), -0.17, 0.17, -0.15, 0.15, -0.035, 0.0, 'plastique', 'antiderapant', 'plastique', plan='semelle')
            for z in (z0 + 0.18, (z0 + z1) / 2, z1 - 0.22):
                plaque(face((x, s * (y + 0.121), z), (-s, 0, 0), (0, 0, 1)), cadre(-0.085, 0.085, -0.018, 0.018), 0.008, 'plastique', plan='nervure', c=0.003)
        coffre(repere(), 1.22, 1.50, *sorted((s * 0.40, s * 1.00)), 1.10, 1.36, 'chassis', 'chassis', 'chassis', plan='poutre-bequille', pas=(1, 1))
    coffre(repere(), -5.72, -5.50, -0.98, 0.98, 1.26, 1.50, 'plastique', 'plastique', 'plastique', plan='poutre-ar', pas=(1, 1))
    coffre(repere(), -5.70, -5.54, -0.98, 0.98, 2.40, 2.54, 'plastique', 'plastique', 'plastique', plan='poutre-ar-h', pas=(1, 1))


# ---------------------------------------------------------------------------
# Plateau : coffres, grue, mât.


def verrous(f, *P):
    for u, v in P:
        plaque(plus(f, u, v), cadre(-0.022, 0.022, -0.035, 0.035), 0.014, 'charniere', plan='verrou')


def plateau():
    coffre(repere(), -5.50, 2.02, -1.225, 1.225, 1.40, SOL, 'caisse', 'antiderapant', 'passage', plan='plateau', pas=(1, 1))
    pave(repere(), 2.02, 3.55, -0.95, 0.95, 1.40, 1.50, 'chassis', 'antiderapant', 'passage', plan='plateau-av', pas=(1, 1))
    for s in (1, -1):
        y0, y1 = sorted((s * 0.60, s * 1.19))
        coffre(repere(), 0.10, 0.98, y0, y1, SOL, 1.97, 'caisse', 'caisse', 'caisse', plan=f'coffre-av{s}', pas=(1, 1))
        f = face((0.54, s * 1.191, SOL), (-s, 0, 0), (0, 0, 1))
        plaque(f, cadre(-0.40, 0.40, 0.03, 0.40, 0.03), 0.018, 'caisse', plan=f'porte-coffre{s}', c=0.007, pas=(2, 1))
        verrous(plus(f, 0, 0, 0.016), (-0.32, 0.34), (0.32, 0.34), (-0.32, 0.09), (0.32, 0.09))
        pave(repere(), 0.42, 0.96, *sorted((s * 0.62, s * 1.18)), 1.98, 2.205, 'plastique', 'plastique', 'plastique', plan='amortisseur', pas=(1, 1))
        # Trois armoires de tir, leurs portes de couleurs mêlées ; la centrale hydraulique.
        coffre(repere(), -1.58, 0.04, *sorted((s * 0.62, s * 1.16)), SOL, 1.95, 'vert', 'vert', 'vert', plan='armoires', pas=(1, 1))
        f = face((-0.77, s * 1.161, SOL), (-s, 0, 0), (0, 0, 1))
        for u, c in ((-0.54, 'vert'), (0.0, 'brun'), (0.54, 'brun')):
            plaque(plus(f, u * s, 0.0), cadre(-0.25, 0.25, 0.025, 0.385, 0.02), 0.030, c, plan=f'armoire-{c}', c=0.009, pas=(2, 1))
            verrous(plus(f, u * s, 0.0, 0.028), (-0.20, 0.33), (0.20, 0.33), (-0.20, 0.07), (0.20, 0.07))
            anse(f((u * s - 0.07, 0.21, 0.03)), f((u * s + 0.07, 0.21, 0.03)), 0.030, (0, s, 0), 0.008)
        coffre(repere(), -2.36, -1.74, *sorted((s * 0.66, s * 1.12)), SOL, 1.88, 'vert', 'vert', 'vert', plan='centrale', pas=(1, 1))
        persiennes(face((-2.05, s * 1.122, 1.72), (-s, 0, 0), (0, 0, 1)), -0.22, 0.22, -0.11, 0.11, 5, 'vert', e=0.018, plan='grille-centrale')
        for i, z in enumerate((1.62, 1.70, 1.78)):
            tuyau([(-2.36, s * 0.98, z), (-2.52, s * 0.98, z), (-2.60, s * (0.94 - 0.05 * i), z - 0.02), (-2.68, s * 0.70, 1.60)], 0.018, 'plastique', 5, plan='flexible')
        coffre(repere(), -4.30, -2.86, *sorted((s * 0.72, s * 1.18)), SOL, 1.74, 'caisse', 'antiderapant', 'caisse', plan=f'coffre-ar{s}', pas=(1, 1))
        f = face((-3.58, s * 1.181, 1.64), (-s, 0, 0), (0, 0, 1))
        plaque(f, cadre(-0.66, 0.66, -0.075, 0.075, 0.02), 0.014, 'caisse', plan='porte-basse', c=0.005, pas=(2, 1))
        verrous(plus(f, 0, 0, 0.012), (-0.56, 0.0), (0.56, 0.0))


def grue():
    """Grue hydraulique repliée : colonne à bâbord, flèche vers la cabine, bras rabattu, sa bâche ; mât télescopique."""
    c = np.array((1.82, 0.62, 0.0))
    coffre(repere(c), -0.26, 0.20, -0.36, 0.40, SOL, 1.80, 'vert', 'vert', 'vert', plan='socle-grue', pas=(1, 1))
    tourne(c + (0, 0, 1.80), (0, 0, 1), [(0, 0.0), (0, 0.17), (0.05, 0.17), (0.07, 0.13), (0.62, 0.125), (0.64, 0.15), (0.72, 0.15), (0.73, 0.0)], 'vert', 16, 'colonne', (1, 2))
    a, b, d = c + (0.0, -0.02, 2.44), np.array((3.02, 0.40, 2.92)), np.array((2.06, 0.74, 1.96))
    poutre(a, b, 0.15, 0.19, 'vert', plan='fleche')
    poutre(b + (0.02, 0.17, 0.0), d + (0, 0.17, 0), 0.12, 0.15, 'vert', plan='bras')
    poutre(b * 0.45 + d * 0.55 + (0, 0.17, 0), d + (-0.10, 0.20, -0.10), 0.085, 0.11, 'charniere', plan='rallonge')
    barre(b + (0.02, -0.12, 0), b + (0.02, 0.27, 0), 0.075, 'charniere', 12)
    barre(a + (0, -0.12, 0), a + (0, 0.12, 0), 0.085, 'charniere', 12)
    e = c + (0.16, -0.02, 2.02)                 # vérins de levage et de pliage
    barre(e, e * 0.45 + (b * 0.62 + a * 0.38) * 0.55, 0.062, 'vert', 10); barre(e, b * 0.62 + a * 0.38 - (0, 0, 0.10), 0.036, 'galva', 8)
    barre(a + (0.24, 0.02, 0.24), (a + b) / 2 + (0.18, 0.02, 0.20), 0.045, 'vert', 9)
    barre((a + b) / 2 + (0.16, 0.02, 0.19), b + (0.0, 0.02, 0.14), 0.026, 'galva', 8)
    for i in range(3):
        tuyau([c + (-0.10, 0.10 - 0.05 * i, 1.84), c + (-0.22, 0.12 - 0.05 * i, 2.15), c + (-0.12, 0.08 - 0.05 * i, 2.56), (a + b) / 2 + (0, 0.04 - 0.04 * i, 0.15), b + (-0.06, 0.02 - 0.04 * i, 0.16)], 0.014, 'plastique', 5, plan='flexible')
    # Pupitre de la grue et ses leviers, au bord du plateau ; crochet sous sa bâche.
    coffre(repere((1.62, 1.08, SOL)), -0.16, 0.14, -0.10, 0.11, 0.0, 0.62, 'vert', 'vert', 'vert', plan='pupitre', pas=(1, 1))
    for i in range(5):
        p = np.array((1.52 + 0.05 * i, 1.12, SOL + 0.62))
        barre(p, p + (0.0, 0.035, 0.12), 0.007, 'plastique', 5)
        boule(p + (0.0, 0.037, 0.13), 0.014, 'plastique', 6, (0, 0))
    for s, g, k in ((0, 61, (2.12, 0.92, 1.88)), (1, 62, (2.34, 0.86, 1.72)), (2, 63, (2.02, 0.98, 1.68))):
        sac(k, 0.52, 0.40, 0.34, 25 + 50 * s, g, 'bache-noire', densite=0.8)
    # Coffres noirs, dévidoir de câble.
    pave(repere(), 2.50, 3.16, 0.50, 1.10, 1.50, 1.92, 'plastique', 'plastique', 'plastique', plan='coffre-noir', pas=(1, 1))
    f = face((2.83, 1.102, 1.71), (-1, 0, 0), (0, 0, 1))
    plaque(f, cadre(-0.29, 0.29, -0.17, 0.17, 0.03), 0.018, 'plastique', plan='porte-noire', c=0.006)
    verrous(plus(f, 0, 0, 0.016), (-0.22, 0.13), (0.22, 0.13))
    for y, r in ((1.12, 0.21), (1.24, 0.21)):
        tourne((3.05, y, 1.42), (0, 1, 0), [(0, 0.0), (0, r), (0.018, r), (0.018, 0.0)], 'plastique', 20, 'joue-devidoir', (1, 2))
    tourne((3.05, 1.13, 1.42), (0, 1, 0), [(0, 0.17), (0.11, 0.17)], 'cable', 20, 'cable-enroule', (1, 2), peint=True)
    tourne((3.05, 1.255, 1.42), (0, 1, 0), [(0, 0.055), (0.025, 0.045), (0.03, 0.0)], 'charniere', 10, 'moyeu-devidoir')
    pave(repere(), 2.10, 3.10, -1.08, -0.34, 1.50, 2.02, 'plastique', 'plastique', 'plastique', plan='coffre-noir-d', pas=(1, 1))
    f = face((2.60, -1.082, 1.76), (1, 0, 0), (0, 0, 1))
    for u in (-0.25, 0.25):
        plaque(plus(f, u, 0), cadre(-0.22, 0.22, -0.22, 0.22, 0.03), 0.018, 'plastique', plan='porte-noire-d', c=0.006)
        verrous(plus(f, u, 0, 0.016), (-0.16, 0.18), (0.16, 0.18))
    m = np.array((3.18, -0.06, 0.0))
    tourne(m + (0, 0, 1.50), (0, 0, 1), [(0, 0.0), (0, 0.15), (0.04, 0.15), (0.05, 0.095), (0.95, 0.095), (0.96, 0.11), (1.02, 0.11), (1.03, 0.078), (1.40, 0.078), (1.41, 0.095), (1.47, 0.095), (1.48, 0.060), (1.72, 0.060), (1.73, 0.0)], 'mat', 14, 'mat', (1, 2))
    for i in range(6):                          # câble lové autour de la tête
        z = 3.00 + 0.026 * i
        tuyau([m + ((0.135 - 0.006 * i) * math.cos(t), (0.135 - 0.006 * i) * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 11)], 0.014, 'plastique', 4, plan='flexible')
    for t in np.radians((20, 140, 260)):
        barre(m + (0.05 * math.cos(t), 0.05 * math.sin(t), 3.20), m + (0.17 * math.cos(t), 0.17 * math.sin(t), 3.27), 0.012, 'plastique', 5)


# ---------------------------------------------------------------------------
# Lanceur.


def conteneur(y, z):
    """Conteneur d'Aster 30 : caisson nervuré, brides aux deux bouts, bouchon blanc en pointe de diamant."""
    def carre(h, k=0.035):
        C = [(h, -h + k), (h, h - k), (h - k, h), (-h + k, h), (-h, h - k), (-h, -h + k), (-h + k, -h), (h - k, -h)]
        if abs(y) < 0.6:                        # au milieu, les arêtes ne se voient pas
            C = [(h, -h), (h, h), (-h, h), (-h, -h)]
        return np.array(C + C[:1])
    P = [(0.0, 0.286), (0.075, 0.286), (0.080, 0.262)]
    for i in range(16):
        x = 0.10 + 0.32 * i
        P += [(x, 0.262), (x + 0.014, 0.277), (x + 0.244, 0.277), (x + 0.258, 0.262)]
    P += [(CL - 0.075, 0.262), (CL - 0.070, 0.286), (CL, 0.286)]
    q = np.array([[(x, *c) for c in carre(h)] for x, h in P])
    peau(q * (-1, 1, 1) + (CX, y, z), 'conteneur', 'conteneur', (8, 2 if abs(y) > 0.6 else 1), q=q)
    coin = np.array([(1, -1), (1, 1), (-1, 1), (-1, -1), (1, -1)], float)
    for x, s, sorte in ((CX, 1, 'bouchon'), (CX - CL, -1, 'culot')):
        T = [(0.0, 0.280), (0.0, 0.250), (-0.018, 0.246), (0.040 if s > 0 else 0.0, 0.050), (0.040 if s > 0 else 0.0, 0.0)]
        q = np.array([[(0.0, *(c * h)) for c in coin] for _, h in T])
        A = np.array([[(s * d, *(c * h)) for c in coin] for d, h in T]) + (x, y, z)
        nappe(A, q[..., 1:], f'{sorte}-conteneur', sorte, (s, 0, 0), (1, 1), q=q)
        if s < 0:
            tourne((x, y - 0.10, z + 0.08), (-1, 0, 0), [(0, 0.0), (0, 0.050), (0.05, 0.050), (0.06, 0.036), (0.06, 0.0)], 'charniere', 10, 'prise-conteneur')
    for s in (1, -1):                           # verrous des brides, dehors seulement
        if y * s > 0.6:
            for x in (CX - 0.10, CX - CL + 0.10):
                plaque(face((x, s * (abs(y) + 0.264), z), (-s, 0, 0), (0, 0, 1)), cadre(-0.045, 0.045, -0.030, 0.030, 0.01), 0.032, 'charniere', plan='grenouillere')


def lanceur():
    coffre(repere(), -4.80, 0.88, -0.56, 0.56, 1.98, 2.17, 'caisse', 'caisse', 'caisse', plan='berceau', pas=(1, 1))
    for y in (-0.36, 0.36):
        coffre(repere(), -4.70, 0.95, y - 0.10, y + 0.10, SOL, 1.98, 'caisse', 'caisse', 'caisse', plan='longeron-lanceur', pas=(1, 1))
    for x in (0.20, -1.15, -2.55, -4.00):
        coffre(repere(), x - 0.09, x + 0.09, -1.19, 1.19, 2.08, 2.212, 'vert', 'vert', 'vert', plan='traverse-berceau', pas=(1, 1))
    for x in (0.55, -1.15, -2.55, -3.98):       # entretoises entre les deux étages
        coffre(repere(), x - 0.05, x + 0.05, -1.21, 1.21, 2.772, 2.808, 'charniere', 'charniere', 'charniere', plan='entretoise', pas=(1, 1))
    for y in (0.915, -0.915, -0.305, 0.305):
        for z in (2.498, 3.082):
            conteneur(y, z)
    # Charnière du berceau et vérin de dressage, à l'arrière.
    for s in (1, -1):
        for y, e in ((0.66, 1), (0.60, -1)):
            f = face((-4.72, s * y, SOL), (-e * s, 0, 0), (0, 0, 1))
            C = [(0.42, 0.0), (-0.40, 0.0), (-0.20, 0.52), (-0.02, 0.60), (0.16, 0.52)]
            plaque(f, [(-e * s * u, v) for u, v in (C if e * s > 0 else C[::-1])], 0.03, 'caisse', plan='flasque', c=0.008)
        tourne((-4.70, s * 0.68, 2.00), (0, s, 0), [(0, 0.0), (0, 0.10), (0.05, 0.10), (0.07, 0.07), (0.07, 0.0)], 'charniere', 14, 'axe-berceau')
        barre((-4.55, s * 0.86, 1.66), (-3.30, s * 0.86, 2.02), 0.055, 'vert', 10); barre((-3.40, s * 0.86, 1.99), (-2.70, s * 0.86, 2.14), 0.032, 'galva', 8)
        for x in (-5.36, -5.02):                # rouleaux de câbles et coffret du bout
            tourne((x, s * 0.84, SOL), (0, 0, 1), [(0, 0.0), (0, 0.13), (0.03, 0.13), (0.04, 0.10), (0.20, 0.10), (0.21, 0.13), (0.24, 0.13), (0.24, 0.0)], 'plastique', 14, 'touret', (1, 2))
    coffre(repere(), -5.42, -4.96, -0.52, 0.52, SOL, 2.10, 'caisse', 'caisse', 'caisse', plan='coffret-ar', pas=(1, 1))
    f = face((-5.422, 0.0, 1.82), (0, -1, 0), (0, 0, 1))
    for u in (-0.26, 0.26):
        plaque(plus(f, u, 0), cadre(-0.23, 0.23, -0.24, 0.24, 0.03), 0.018, 'caisse', plan='porte-coffret', c=0.006, pas=(2, 1))
        verrous(plus(f, u, 0, 0.016), (-0.17, 0.18), (0.17, 0.18))


# ---------------------------------------------------------------------------
# Peintures.


def peindre_conteneur(q, flou):
    """Caisson gris-vert, peint en (distance à la bouche, y, z) : creux sombres, bande orange, marquages."""
    x, y, z = q.T
    t = Toile(len(q), GRIS_CONTENEUR, flou)
    a = np.maximum(np.abs(y), np.abs(z))
    t.eclat(np.where((a < 0.274) & (x > 0.078) & (x < CL - 0.072), -0.34, 0.0))
    k = np.floor((x - 0.10) / 0.32)
    t.eclat(0.05 * np.sin(k * 7.3))
    for b, c in ((4.72, (0.80, 0.33, 0.12)), (0.36, (0.78, 0.72, 0.30))):
        t.pose(np.abs(x - b) - 0.024, c, 0.85)
    cote = np.abs(y) > 0.25
    u = np.where(y > 0, x, -x)                  # se lit de chaque côté
    for m, h, x0, z0 in (('ASTER 30', 0.105, 1.10, -0.02), ('MISSILE  1 PLEIN', 0.045, 1.10, -0.10), ('HAUT', 0.045, 2.72, 0.12), ('LEVAGE', 0.045, 3.66, -0.17)):
        _, l = texte(m, h, ppm=700, flou=flou)
        for s in (1, -1):
            ecrire(t, m, h, u, z, x0 if s > 0 else -x0 - l, z0, (0.86, 0.85, 0.74), ou=cote & (y * s > 0), force=0.75, flou=flou)
    f = poly(np.abs(x - 2.80), z, [(0.0, 0.10), (0.05, 0.03), (0.016, 0.03), (0.016, -0.08), (0.0, -0.08)])
    t.pose(np.where(cote, f, 9.0), (0.86, 0.85, 0.74), 0.75)
    patine(t, q, 3531, (0.35, 0.9, 0.9), 1.1)
    coulures(t, x, z, 3532, 0.9, 1.0 * cote, 0.7)
    t.eclat(0.05 * bruit(q * 30, 3533) - 0.12 * np.clip((-0.12 - z) / 0.16, 0, 1))
    return t.c


def peindre_bouchon(q, flou):
    """Bouchon frangible : blanc sale, ses arêtes, le bouton noir au milieu."""
    _, y, z = q.T
    t = Toile(len(q), (0.80, 0.80, 0.75), flou)
    a = np.maximum(np.abs(y), np.abs(z))
    t.pose(0.247 - a, GRIS_CONTENEUR * 0.8)
    t.trait(np.where(a < 0.245, (np.abs(y) - np.abs(z)) * 0.7, 9.0), NOIR, 0.004, 0.35)
    t.eclat(np.where(np.abs(z) > np.abs(y), np.where(z > 0, 0.05, -0.10), 0.0))
    t.pose(np.hypot(y, z) - 0.044, NOIR * 0.7)
    t.trait(np.hypot(y, z) - 0.056, NOIR, 0.004, 0.4)
    k = np.clip(0.35 * bruit(q * 9 + 3, 3541) + 0.25 * bruit(np.stack([y * 14, z * 2, 0 * y], 1), 3542) + 0.9 * np.clip((a - 0.19) / 0.06, 0, 1) * 0.3, 0, 0.45)
    t.c += (BOUE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_culot(q, flou):
    _, y, z = q.T
    t = Toile(len(q), GRIS_CONTENEUR * 0.82, flou)
    t.trait(boite(y, z, -0.20, 0.20, -0.20, 0.20, 0.02), NOIR, 0.005, 0.6)
    for u in (-0.225, 0.0, 0.225):
        for v in (-0.225, 0.0, 0.225):
            if u or v:
                t.pose(np.hypot(y - u, z - v) - 0.010, NOIR, 0.7)
    _, l = texte('ASTER 30', 0.05, ppm=700, flou=flou)
    ecrire(t, 'ASTER 30', 0.05, -y, z, -l / 2, -0.12, (0.86, 0.85, 0.74), force=0.8, flou=flou)
    t.eclat(0.10 * bruit(q * 8, 3543) + 0.05 * bruit(q * 40, 3544))
    return t.c


def peindre_pare_brise(q, flou):
    """Glace de camion : habitacle sombre qu'on devine, ciel en haut, poussière hors du balayage."""
    y, z, _ = q.T
    t = Toile(len(q), np.array((30, 36, 38)) / 255, flou)
    for u in (0.52, -0.52):                     # dossiers et appuie-tête
        t.pose(boite(y, z, u - 0.23, u + 0.23, 2.10, 2.60, 0.08), (0.075, 0.08, 0.08), 0.7)
        t.pose(boite(y, z, u - 0.12, u + 0.12, 2.62, 2.80, 0.05), (0.075, 0.08, 0.08), 0.7)
    t.trait(np.where(z < 2.44, np.hypot((y - 0.52) * 0.9, (z - 2.26) * 1.5) - 0.20, 9.0), (0.05, 0.05, 0.05), 0.020, 0.8)     # volant
    t.pose(z - 2.255 - 0.02 * np.cos(y * 3), (0.10, 0.105, 0.10), 0.85)
    h = np.clip((z - 2.2) / 0.8, 0, 1)
    ciel = np.array((132, 152, 162), np.float32) / 255
    k = 0.10 + 0.42 * h ** 1.5 + 0.18 * np.clip(np.sin(y * 3.1 + z * 4.2 + 0.6) - 0.35, 0, 1)
    t.c += (ciel - t.c) * np.clip(k, 0, 0.75)[:, None].astype(np.float32)
    d = np.minimum(*(np.hypot(y - u, z - 2.13) for u in (0.62, -0.28)))
    k = np.clip((d - 0.74) / 0.05, 0, 1) * (0.26 + 0.18 * bruit(q * 8, 3551)) + 0.05
    t.c += (BOUE.astype(np.float32) - t.c) * np.clip(k, 0, 0.5)[:, None].astype(np.float32)
    l = 1.005 * (1 - 0.055 * (z - 2.185) / 0.777)
    t.pose(np.minimum(l - np.abs(y), np.minimum(z - 2.185, 2.962 - z)) - 0.028, NOIR * 0.7)
    return t.c


def peindre_glace_porte(q, flou):
    """Vitre de portière : habitacle sombre, ciel en haut, un reflet en biais."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((32, 38, 40)) / 255, flou)
    h = np.clip((v - v.min()) / max(np.ptp(v), 1e-6), 0, 1)
    k = 0.14 + 0.44 * h ** 1.4 + 0.16 * np.clip(np.sin(u * 6.0 + v * 7.0) - 0.4, 0, 1)
    t.c += (np.array((132, 152, 162), np.float32) / 255 - t.c) * np.clip(k, 0, 0.7)[:, None].astype(np.float32)
    k = np.clip(0.10 + 0.10 * bruit(q * 6, 3552) + 0.25 * (1 - h) ** 4, 0, 0.35)
    t.c += (BOUE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_plaque(numero):
    """Plaque de l'armée de l'Air et de l'Espace : fond blanc, cocarde, numéro noir."""
    def f(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), (0.84, 0.84, 0.80), flou)
        for r, c in ((0.024, ROUGE_FR), (0.016, BLANC_FR), (0.008, BLEU_FR)):
            t.pose(np.hypot(u + 0.200, v) - r, c)
        _, l = texte(numero, 0.056, ppm=700, flou=flou / 2)
        ecrire(t, numero, 0.056, u, v, 0.024 - l / 2, -0.028, NOIR, flou=flou / 2)
        t.trait(boite(u, v, -0.232, 0.232, -0.041, 0.041, 0.004), NOIR, 0.003, 0.8)
        t.eclat(0.06 * bruit(q * 25, 3561))
        return t.c
    return f


def peindre_bache_noire(q, flou):
    t = Toile(len(q), NOIR * 1.5, flou)
    t.eclat(0.35 * bruit(q * (6, 11, 11), 3562) + 0.18 * bruit(q * 24, 3563))
    return t.c


def peindre_cable(q, flou):
    """Câble enroulé : spires côte à côte."""
    h, _, a = q.T
    t = Toile(len(q), NOIR * 1.6, flou)
    t.eclat(0.5 * np.sin(h * 2 * math.pi / 0.018) + 0.1 * bruit(np.stack([h * 90, a * 3, 0 * a], 1), 3564))
    return t.c


def samp_t_mamba():
    chassis(); verins(); cabine(); pare_chocs(); plateau(); grue(); lanceur()
    P = communs(CAMO, 3570, R, L, RJ, '7114 0023', jante=NOIR * 1.9, boulons=10, rb=0.17, trous=0, rm=0.13)
    c = peindre_caisse(CAMO, 3571, details, boue=(0.6, 1.6), fane=0.05)
    k = lambda f, i, g=2.0: gris(np.asarray(f), 3580 + i, g)
    P.update({
        'caisse': c, 'vert': peindre_caisse(VERT_CE * 1.04, 3572, boue=(0.7, 1.7), fane=0.05), 'brun': peindre_caisse(BRUN_CE, 3573, boue=(0.7, 1.7), fane=0.05),
        'chassis': peindre_caisse(NOIR * 1.5, 3574, boue=(0.6, 1.5), fane=0.04), 'plastique': peindre_caisse(NOIR * 1.25, 3575, boue=(0.4, 1.5), fane=0.03),
        'aile': peindre_caisse(NOIR * 1.35, 3576, boue=(0.4, 1.6), fane=0.03), 'charniere': k(NOIR * 2.0, 1), 'joint': k(NOIR * 0.75, 2, 1.0), 'mat': k(NOIR * 2.1, 3),
        'ouie': k(NOIR * 0.7, 4), 'antiderapant': k(NOIR * 1.6, 5, 3.0), 'echappement': k(ROUILLE * 0.6, 6, 3.0), 'jaune': k(JAUNE * 0.95, 7, 1.6), 'fond-phare': k((0.52, 0.55, 0.56), 8, 1.0),
        'conteneur': peindre_conteneur, 'bouchon': peindre_bouchon, 'culot': peindre_culot, 'pare-brise': peindre_pare_brise, 'vitre': peindre_glace_porte, 'chevron': peindre_chevron,
        'immat': peindre_plaque('7114 0023'), 'optique': peindre_optique(0.064), 'pastille': pastille('32', 0.066), 'bache-noire': peindre_bache_noire, 'cable': peindre_cable,
    })
    return P, ()

# VBL, véhicule blindé léger (E-01) : importé par terrestres.py. Cotes publiques : 3,80 m de long, 2,02 m de
# large, 1,70 m de haut à la caisse, 2,45 m d'empattement ; le reste relevé sur des photographies.
from roulants import *

R, L, RJ = 0.44, 0.27, 0.235                    # roue
XR, YR = 1.225, 0.835
# Sections : bas de caisse, ceinture basse, ceinture, arête du toit, milieu.
SECTIONS = [
    (1.90, [(0.50, 0.62), (0.74, 0.74), (0.80, 0.90), (0.68, 0.985), (0.0, 1.00)]),
    (1.74, [(0.58, 0.56), (0.82, 0.76), (0.87, 0.95), (0.72, 1.035), (0.0, 1.05)]),
    (0.78, [(0.74, 0.48), (0.91, 0.76), (0.94, 1.02), (0.80, 1.215), (0.0, 1.235)]),
    (0.20, [(0.74, 0.46), (0.91, 0.76), (0.95, 1.02), (0.665, 1.655), (0.0, 1.70)]),
    (-1.28, [(0.74, 0.48), (0.91, 0.78), (0.95, 1.03), (0.655, 1.65), (0.0, 1.69)]),
    (-1.90, [(0.62, 0.66), (0.86, 0.84), (0.90, 1.03), (0.76, 1.13), (0.0, 1.14)]),
]
CAMO = lambda q: centre_europe(q + (0.0, 0.0, 0.35), 2220, 0.72)


def details(t, q, flou):
    """Soudures, trappes et rivets de la caisse."""
    x, y, z = q.T
    haut = z > 1.02 + 0.63 * np.clip((0.95 - np.abs(y)) / 0.29, -9, 1.0) - 0.012       # toit et capot
    cote = ~haut
    for a in (0.79, -1.27):
        t.trait(np.where(cote, x - a, 9.0), NOIR, 0.004, 0.5)
    t.trait(np.where(cote, z - 1.022, 9.0), NOIR, 0.004, 0.45)
    # Capot moteur : ses joints, ses vis.
    capot = haut & (x > 0.80) & (z < 1.24)
    t.trait(np.where(capot, boite(x, np.abs(y), 0.92, 1.70, -1, 0.55, 0.03), 9.0), NOIR, 0.005, 0.7)
    for a in np.arange(0.98, 1.7, 0.14):
        t.pose(np.where(capot, np.hypot(x - a, np.abs(y) - 0.59), 9.0) - 0.009, NOIR, 0.6)
    # Sous les vitres en relief : de loin, elles ne sont plus que peintes.
    g = np.array((66, 80, 88)) / 255
    b = haut & (x > 0.2) & (x < 0.79)
    t.pose(np.where(b, poly(np.abs(y), (0.78 - x) / 0.58, [(0.05, 0.16), (0.68, 0.16), (0.60, 0.82), (0.05, 0.86)]), 9.0), g)
    t.pose(np.where(cote, poly(x, z, [(0.17, 1.22), (-0.46, 1.22), (-0.46, 1.52), (-0.02, 1.54)]), 9.0), g)
    ferme = haut & (x < 0.2)
    t.trait(np.where(ferme, x + 1.27, 9.0), NOIR, 0.005, 0.6)


def porte():
    """Porte de bâbord et de tribord : panneau bas, panneau haut et sa vitre, charnières, poignée."""
    bas = face((0.36, 0.912, 0.765), (-1, 0, 0), (0, 0.036, 0.26))
    plaque(bas, [(0.0, 0.0), (0.98, 0.0), (0.98, 0.245), (0.0, 0.245)], 0.022, 'caisse', plan='porte-bas', pas=(2, 1), miroir=True)
    dessous = face((0.36, 0.745, 0.485), (-1, 0, 0), (0, 0.17, 0.28))
    plaque(dessous, [(0.10, 0.03), (0.92, 0.03), (0.98, 0.322), (0.0, 0.322)], 0.018, 'caisse', plan='porte-sous',
           pas=(2, 1), miroir=True)
    h = face((0.36, 0.95, 1.028), (-1, 0, 0), (0, -0.285, 0.632))
    plaque(h, [(0.0, 0.0), (0.98, 0.0), (0.98, 0.60), (0.40, 0.655), (0.30, 0.655)], 0.022, 'caisse', plan='porte-haut',
           pas=(2, 1), miroir=True)
    v = [(0.20, 0.20), (0.82, 0.20), (0.86, 0.26), (0.86, 0.52), (0.80, 0.57), (0.40, 0.57)]
    plaque(lambda p: h(np.asarray(p, float) + (0, 0, 0.02)), v, 0.034, 'caisse', 'vitre', plan='vitre-porte', local=1,
           creux=(0.036, 0.020), miroir=True)
    for z in (0.05, 0.18):
        for s in (1, -1):
            a, b = bas((0.015, z, 0.03)), bas((0.105, z, 0.03))
            barre(a * (1, s, 1), b * (1, s, 1), 0.017, 'anse', 6)
    for s in (1, -1):
        a, b = bas((0.80, 0.13, 0.02)), bas((0.93, 0.13, 0.02))
        anse(a * (1, s, 1), b * (1, s, 1), 0.035, (0, s, 0))


def pare_brise():
    f = face((0.78, 0.0, 1.235), (0, 1, 0), (-0.58, 0, 0.465))
    plaque(f, [(0.02, 0.05), (0.755, 0.035), (0.655, 0.66), (0.02, 0.69)], 0.030, 'caisse', plan='baie', pas=(2, 1), miroir=True)
    g = lambda p: f(np.asarray(p, float) + (0, 0, 0.026))
    plaque(g, [(0.05, 0.115), (0.67, 0.105), (0.695, 0.15), (0.61, 0.575), (0.575, 0.605), (0.05, 0.62)], 0.030, 'caisse',
           'vitre', plan='pare-brise', local=0, creux=(0.034, 0.018), miroir=True)
    for s in (1, -1):                                   # essuie-glace
        a, b = f((0.36, 0.075, 0.062)), f((0.17, 0.44, 0.058))
        barre(a * (1, s, 1), b * (1, s, 1), 0.007, 'plastique', 5)
        a, b = f((0.10, 0.20, 0.055)), f((0.20, 0.60, 0.055))
        barre(a * (1, s, 1), b * (1, s, 1), 0.009, 'plastique', 4)


def avant():
    f = face((1.905, 0.0, 0.62), (0, 1, 0), (0, 0, 1))
    plaque(f, [(0.0, 0.05), (0.30, 0.05), (0.36, 0.09), (0.36, 0.25), (0.31, 0.29), (0.0, 0.29)], 0.03, 'caisse',
           plan='volet', miroir=True)
    immatriculation(lambda p: f(np.asarray(p, float) + (0, 0.17, 0.03)), 0.045, 0.215)
    for s in (1, -1):
        manille(np.array((1.915, s * 0.44, 0.70)), (1, 0, 0), 0.038)
        # Bloc optique : grand phare, veilleuse, clignotant, sous sa casquette.
        o = np.array((1.86, s * 0.60, 0.835))
        tourne(o, (1, 0, 0), [(0, 0.0), (0, 0.082), (0.075, 0.086), (0.085, 0.078), (0.07, 0.074)], 'plastique', 14, 'cuve')
        g = face(o + (0.07, 0, 0), (0, 1, 0), (0, 0, 1))
        plaque(g, rond(0.074, 14), 0.004, 'plastique', 'optique', c=0.001, plan='phare', local=0)
    g = face((1.90, 0.71, 0.76), (0, 1, 0), (-0.02, 0, 1))
    feu(g, cadre(-0.035, 0.035, -0.03, 0.03, 0.008), 'feu-orange', 0.03)
    # Pare-chocs tubulaire et brancards.
    for s in (1, -1):
        barre((1.72, s * 0.30, 0.60), (1.955, s * 0.30, 0.60), 0.03, 'anse', 6)
    tuyau([(1.93, y, 0.60 + 0.0 * y) for y in (-0.62, -0.3, 0, 0.3, 0.62)], 0.032, 'anse', 7, plan='tube-anse')
    # Pastille de classe de pont.
    g = face((1.905, -0.44, 0.93), (0, 1, 0), (0, 0, 1))
    plaque(g, rond(0.055, 14), 0.006, 'plastique', 'pastille', c=0.002, plan='pastille', local=0)


def ouies():
    """Grandes ouïes du compartiment moteur, sur les flancs du capot."""
    a, b, c = np.array((1.58, 0.836, 0.968)), np.array((0.84, 0.940, 1.030)), np.array((0.84, 0.812, 1.205))
    f = face(a, b - a, c - a)
    C = [(0.02, 0.0), (0.735, 0.0), (0.735, 0.185), (0.02, 0.085)]
    plaque(f, C, 0.03, 'caisse', plan='ouies', miroir=True)
    for i in range(6):                          # lames inclinées
        v = 0.022 + i * 0.026
        u0 = 0.05 if v < 0.09 else 0.05 + (v - 0.085) / 0.1 * 0.62
        L = [f((u0, v, 0.028)), f((0.70, v, 0.028)), f((0.70, v + 0.016, 0.052)), f((u0, v + 0.016, 0.052))]
        for s in (1, -1):
            m = np.array((1, s, 1))
            quad(*(x * m for x in L), (f((0, 0, 1)) - f((0, 0, 0))) * m + np.array((0, 0, -0.6)), 'ouie', (0, 0), plan='lame-ouie')
            L2 = [L[3], L[2], f((0.70, v + 0.018, 0.028)), f((u0, v + 0.018, 0.028))]
            quad(*(x * m for x in L2), (f((0, 0, 1)) - f((0, 0, 0))) * m + np.array((0, 0, 0.6)), 'caisse', (0, 0),
                 plan='dos-ouie')


def arriere():
    """Hayon incliné, ses jerricans, ses feux ; pelle et pioche au flanc."""
    a, b = np.array((-1.905, 0.0, 1.145)), np.array((-1.285, 0.0, 1.69))
    f = face(a, (0, -1, 0), b - a)
    plaque(f, [(-0.42, 0.05), (0.42, 0.05), (0.42, 0.66), (0.36, 0.72), (-0.36, 0.72), (-0.42, 0.66)], 0.03, 'caisse',
           plan='hayon', pas=(2, 1))
    g = lambda p: f(np.asarray(p, float) + (0, 0, 0.028))
    plaque(g, cadre(-0.21, 0.21, 0.36, 0.58, 0.04), 0.03, 'caisse', 'vitre', plan='lunette', local=2, creux=(0.035, 0.018))
    for u in (-0.27, 0.27):
        barre(f((u, 0.70, 0.045)), f((u + 0.09, 0.70, 0.045)), 0.018, 'anse', 6)
    anse(f((-0.09, 0.14, 0.03)), f((0.09, 0.14, 0.03)), 0.04, f((0, 0, 1)) - f((0, 0, 0)))
    r = face((-1.905, 0.0, 0.66), (0, -1, 0), (0, 0, 1))
    immatriculation(lambda p: r(np.asarray(p, float) + (0, 0.30, 0.0)), 0.045, 0.215)
    for s in (1, -1):
        o = np.array((-1.905, s * 0.66, 0.90))
        for k, (dz, c) in enumerate(((0.06, 'feu-rouge'), (0.0, 'feu-orange'), (-0.06, 'feu-blanc'))):
            g = face(o + (0, 0, dz), (0, -1, 0), (0, 0, 1))
            plaque(g, rond(0.034, 10), 0.03, 'plastique', c, c=0.005, plan='rond-' + c, local=0)
        manille(np.array((-1.915, s * 0.42, 0.72)), (-1, 0, 0), 0.038)
        barre((-1.72, s * 0.30, 0.60), (-1.955, s * 0.30, 0.60), 0.03, 'anse', 6)
    tuyau([(-1.93, y, 0.60) for y in (-0.62, -0.3, 0, 0.3, 0.62)], 0.032, 'anse', 7, plan='tube-anse')
    # Crochet d'attelage.
    tourne((-1.90, 0, 0.62), (-1, 0, 0), [(0, 0.0), (0, 0.07), (0.02, 0.07), (0.03, 0.04), (0.10, 0.035), (0.10, 0.0)],
           'essieu', 10, 'attelage')
    # Outils de bord sur le flanc arrière gauche, coffre à droite.
    h = face((-0.72, 0.948, 1.035), (-1, 0, 0), (0, -0.29, 0.625))
    plaque(h, cadre(0.02, 0.46, 0.10, 0.44, 0.03), 0.11, 'caisse', plan='coffre-flanc', c=0.02, pas=(2, 1), miroir=True)
    for s in (1, -1):
        m = np.array((1, s, 1))
        plaque_ = [h((0.10, 0.27, 0.112)) * m, h((0.38, 0.27, 0.112)) * m]
        barre(plaque_[0], plaque_[1], 0.010, 'anse', 5)
    barre(h((-0.06, 0.03, 0.035)), h((0.54, 0.03, 0.035)), 0.016, 'manche', 6)
    plaque(lambda p: h(np.asarray(p, float) + (0.50, 0.03, 0.03)), [(0, -0.05), (0.20, -0.09), (0.26, 0.0), (0.20, 0.09),
                                                                    (0, 0.05)], 0.012, 'arme', plan='pelle')


PLACE = np.array((-0.16, -0.27, 1.685))          # circulaire du chef de bord


def circulaire():
    """Couronne fixe, circulaire tournante et panneau du chef de bord, ouvert vers l'arrière."""
    o = PLACE
    tourne(o - (0, 0, 0.02), (0, 0, 1), [(0, 0.0), (0, 0.30), (0.035, 0.30), (0.05, 0.285), (0.05, 0.0)], 'toit', 20,
           'couronne', (1, 2))
    with piece(1):
        tourne(o + (0, 0, 0.03), (0, 0, 1), [(0, 0.0), (0, 0.275), (0.045, 0.275), (0.06, 0.26), (0.06, 0.215), (0.04, 0.21),
                                             (0.04, 0.0)], 'toit', 20, 'circulaire', (2, 2))
        f = face(o + (-0.27, 0.0, 0.06), (0, -1, 0), (-0.35, 0, 1))
        plaque(f, rond(0.215, 14, 0, 0.23), 0.03, 'toit', plan='panneau-chef')


def affut(genre, x=0.29, z=0.27):
    """Mitrailleuse sur son bras, à l'avant de la circulaire."""
    o = PLACE
    with piece(1):
        for s in (-1, 1):
            barre(o + (0.20, s * 0.05, 0.08), o + (x, s * 0.035, z - 0.03), 0.016, 'arme', 6)
        barre(o + (x - 0.05, 0, 0.02), o + (x - 0.01, 0, z), 0.03, 'arme', 6, (1, 2))
    with piece(2):
        mitrailleuse(repere(o + (x, 0, z)), genre)
    return [(TOURELLE, 2, 0, o), (CANON, 1, 1, o + (x, 0, z))]


def bouclier():
    """Protection du tireur : trois plaques devant, deux sur les côtés, une fente pour l'arme."""
    o = PLACE + (0, 0, 0.09)
    B = [(-0.12, -0.33), (0.20, -0.33), (0.33, -0.075), None, (0.33, 0.075), (0.20, 0.33), (-0.12, 0.33)]
    with piece(1):
        for p, q in zip(B, B[1:]):
            if p is None or q is None:
                continue
            p, q = o + (*p, 0), o + (*q, 0)
            l = float(np.linalg.norm(q - p))
            f = face(p, q - p, (0, 0, 1))
            C = [(0.004, 0.0), (l - 0.004, 0.0), (l - 0.004, 0.27), (0.004, 0.27)]
            plaque(lambda w, f=f: f(np.asarray(w, float) + (0, 0, -0.01)), C, 0.012, 'toit', plan='bouclier', pas=(2, 1), c=0.003)
            plaque(lambda w, f=f, l=l: f(np.asarray(w, float) * (-1, 1, -1) + (l, 0, 0.002)), C, 0.012, 'toit', plan='bouclier-dos', pas=(2, 1), c=0.003)


def poste_de_tir():
    """Akeron MP sur son affût : tube prêt au tir, viseur à gauche."""
    o = PLACE
    p = o + (0.16, 0, 0.36)
    with piece(1):
        barre(o + (0.10, 0, 0.03), p + (-0.04, 0, -0.06), 0.035, 'arme', 8, (1, 2))
        barre(o + (0.22, 0, 0.05), p, 0.018, 'arme', 6)
    with piece(2):
        q = repere(p)
        tourne(p + (-0.72, 0, 0.06), (1, 0, 0), [(0, 0.0), (0, 0.088), (0.10, 0.088), (0.12, 0.074), (1.20, 0.074), (1.22, 0.088), (1.32, 0.088), (1.33, 0.07), (1.33, 0.0)],
               'tube-missile', 14, 'tube-missile', (3, 2))
        pave(q, -0.18, 0.16, 0.075, 0.24, -0.09, 0.12, 'arme', 'arme', 'arme', plan='viseur-mp', pas=(1, 1))
        g = face(p + (0.162, 0.157, 0.02), (0, 1, 0), (0, 0, 1))
        for v, r in ((-0.05, 0.030), (0.035, 0.042)):
            plaque(lambda w, v=v: g(np.asarray(w, float) + (0, v, 0)), rond(r, 12), 0.014, 'plastique', 'lentille', plan=f'lentille{r}', local=0, c=0.003)
        pave(q, -0.10, 0.10, -0.05, 0.05, -0.07, 0.0, 'arme', 'arme', 'arme', plan='berceau-mp')
        for s in (0.10, 0.20):
            barre(p + (-0.20, s, -0.06), p + (-0.30, s, -0.12), 0.014, 'plastique', 6)
    # Tubes de réserve sanglés à l'arrière du toit.
    for y in (-0.10, 0.10):
        tourne((-1.55, y + 0.24, 1.70), (1, 0, 0), [(0, 0.0), (0, 0.080), (0.06, 0.070), (1.00, 0.070), (1.06, 0.080), (1.06, 0.0)], 'tube-missile', 12,
               'tube-reserve', (1, 3))
    return [(TOURELLE, 2, 0, o), (CANON, 1, 1, p)]


def trappes():
    """Trappe du pilote, grande trappe arrière, leurs charnières."""
    f = face((-0.10, 0.30, 1.672), (1, 0, 0), (0, 1, -0.045))
    plaque(f, cadre(-0.22, 0.22, -0.20, 0.20, 0.07), 0.04, 'toit', plan='trappe-pilote')
    g = face((-0.86, 0.0, 1.688), (1, 0, 0), (0, 1, 0))
    plaque(g, rond(0.33, 18), 0.042, 'toit', plan='trappe-arriere')
    for h, y in ((f, 0.18), (g, 0.28)):
        for u in (-0.08, 0.08):
            barre(h((u - 0.03, y, 0.05)), h((u + 0.03, y, 0.05)), 0.014, 'anse', 6)
    anse(g((-0.06, -0.12, 0.04)), g((0.06, -0.12, 0.04)), 0.035, (0, 0, 1))


def chargement():
    """Filet roulé et sacs sur le toit arrière, jerricans contre le hayon."""
    y = np.linspace(-0.50, 0.50, 9)
    P = np.array([(-1.22 + 0.012 * math.sin(5 * k), k, 1.765 + 0.012 * math.cos(9 * k)) for k in y])
    a = np.linspace(0, 2 * math.pi, 11)
    r = 0.075 * (1 + 0.10 * np.sin(y * 21))
    A = [np.stack([p[0] + q * np.cos(a), 0 * a + p[1], p[2] + q * np.sin(a)], 1) for p, q in zip(P, r)]
    peau([A[0] * 0 + P[0], *A, A[-1] * 0 + P[-1]], 'filet', 'filet', (2, 2), lisse=True)
    for k in (-0.3, 0.02, 0.32):
        tuyau([(-1.22 + 0.084 * math.cos(b), k, 1.765 + 0.084 * math.sin(b)) for b in np.linspace(-0.6, 3.8, 9)], 0.008,
              'plastique', 4, plan='tube-plastique')


def caisse():
    coque(SECTIONS, [(XR, R + 0.03, 0.53), (-XR, R + 0.03, 0.53)], sortes=('caisse', 'toit'), bouts=('caisse', 'caisse'),
          fond=0.52)
    # Dessous : le fond en V, les ponts.
    loft([(0.40, rectangle(-1.75, 1.75, -0.30, 0.30)), (0.62, rectangle(-1.85, 1.85, -0.53, 0.53))], 'passage', None, 'passage',
         pas=(1, 1))
    for x in (XR, -XR):
        train(x, YR, R, L, RJ, rm=0.075, moyeu=0.05)
        aile(x, R + 0.03, 0.53, 0.90, 4, 176, 0.075, 0.035)
    porte(); pare_brise(); avant(); ouies(); arriere()
    for s in (1, -1):
        retroviseur((0.62, s * 0.90, 1.16), s, 0.22, 0.14, ((0.03, 0.10, 0.10), (0.0, 0.05, 0.08)))
        anse((0.10, s * 0.74, 0.48), (-0.14, s * 0.74, 0.48), 0.09, (0, s * 0.35, -1), 0.011)


def peintres(numero='6094 0164', camo=CAMO):
    c = peindre_caisse(camo, 2111, details)
    P = communs(camo, 2100, R, L, RJ, numero, boulons=6, rb=0.115, trous=10, rm=0.075)
    P.update({'caisse': c, 'toit': c, 'optique': peindre_optique(0.074), 'ouie': gris(NOIR * 1.1, 2121, 2.0),
              'pastille': pastille('4'), 'manche': gris(np.array((150, 118, 78)) / 255, 2123, 2.5), 'filet': filet_roule,
              'tube-missile': gris(VERT_CE * 0.8, 2124, 2.0), 'lentille': gris(np.array((30, 38, 58)) / 255, 2125, 1.0)})
    return P


def antennes(droite=1.5):
    for s in (1, -1):
        antenne((-1.45, s * 0.52, 1.50), 2.0 if s > 0 else droite)


def vbl():
    caisse(); circulaire()
    mobiles = affut('7-62')
    trappes(); chargement(); antennes()
    return peintres(), mobiles


def vbl_ultima():
    """Rénové : mitrailleuse de 12,7 sous bouclier, projecteurs, caméra de recul."""
    caisse(); circulaire(); bouclier()
    mobiles = affut('12-7', x=0.36, z=0.30)
    trappes(); chargement(); antennes(2.0)
    for s in (1, -1):
        tourne((0.80, s * 0.40, 1.235), (1, 0, 0.05), [(0, 0.0), (0, 0.045), (0.05, 0.065), (0.07, 0.065), (0.07, 0.0)], 'plastique', 12, 'projecteur')
    pave(repere((-1.80, 0.0, 1.20)), -0.05, 0.03, -0.05, 0.05, 0.0, 0.08, 'plastique', 'plastique', plan='camera')
    return peintres('6124 0082', lambda q: centre_europe(q + (0.0, 0.0, 0.55), 2101, 0.72)), mobiles


def vbl_porte_missiles():
    """Équipe antichar : Akeron MP prêt au tir, deux missiles de réserve."""
    caisse(); circulaire()
    mobiles = poste_de_tir()
    trappes(); antennes()
    return peintres('6094 0217', lambda q: centre_europe(q + (3.0, 0.0, 0.35), 2220, 0.72)), mobiles


ALLONGE = 0.25


def vb2l():
    """Version longue de commandement : caisse allongée derrière la porte, postes radio et leurs antennes."""
    caisse(); circulaire()
    mobiles = affut('7-62')
    trappes()
    for y, h in ((0.52, 2.6), (-0.52, 2.6), (0.20, 1.2)):
        antenne((-1.45, y, 1.50 + 0.16 * (abs(y) < 0.3)), h)
    pave(repere(), -1.30, -0.98, -0.52, -0.22, 1.66, 1.84, 'plastique', 'plastique', plan='poste-radio')
    # Tout ce qui est derrière la porte recule.
    for x in NAPPES:
        x.P = x.P - np.stack([ALLONGE * np.clip((-0.62 - x.P[..., 0]) / 0.05, 0, 1), 0 * x.P[..., 0], 0 * x.P[..., 0]], -1)
        if x.sens.ndim > 1:
            x.sens = x.sens - np.stack([ALLONGE * np.clip((-0.62 - x.sens[..., 0]) / 0.05, 0, 1), 0 * x.sens[..., 0], 0 * x.sens[..., 0]], -1)
        x.P = x.P + (ALLONGE / 2, 0, 0)
        if x.sens.ndim > 1:
            x.sens = x.sens + (ALLONGE / 2, 0, 0)
    avance = lambda m: [(r, a, p, np.asarray(o) + (ALLONGE / 2, 0, 0)) for r, a, p, o in m]
    return peintres('6094 0333', lambda q: centre_europe(q + (6.0, 0.0, 0.35), 2220, 0.72)), avance(mobiles)


def filet_roule(q, flou):
    t = Toile(len(q), VERT_CE * 0.75, flou)
    k = bruit(q * 26, 2131) + 0.6 * bruit(q * 60, 2132)
    t.c += (BRUN_CE.astype(np.float32) * 0.8 - t.c) * np.clip(k, 0, 0.8)[:, None].astype(np.float32)
    t.eclat(0.35 * bruit(q * 44, 2133))
    return t.c

# DCL, dépanneur du char Leclerc (E-01) : châssis allongé à sept galets, casemate à gauche, grue couchée sur le côté droit,
# lame de bouteur devant ; importé par terrestres.py. 9,6 m de long, 3,7 m de large, 3 m de haut ; le reste relevé sur des
# photographies (approché, à vérifier).
from ebg import *

GALETS_DCL = tuple(np.linspace(2.38, -2.54, 7))
RD, EPD = 0.355, 0.055
YD, LD = 1.39, 0.62                                     # chenille : milieu, largeur
TENDEUR, MENANTE = (3.12, 0.86, 0.33), (-3.34, 0.88, 0.32)
TOUR_DCL, SITE_DCL = np.array((0.55, 0.38, 2.46)), np.array((0.98, 0.38, 2.92))
KAKI = np.array((78, 98, 58)) / 255
JUPES = (3.28, 2.36, 1.40, 0.44, -0.52, -1.48, -2.44, -3.20)


def train_roulant():
    chenille([(x, RD + EPD, RD) for x in GALETS_DCL] + [TENDEUR, MENANTE], YD, LD, 92, ep=EPD, loin=12)
    for x in GALETS_DCL:
        galet_double(x, RD + EPD, RD, yc=YD, dedans=12)
    galet_double(*TENDEUR, yc=YD, dedans=12)
    for c in (1, -1):
        for y in (YD - 0.20, YD + 0.20):
            r = MENANTE[2]
            tourne((MENANTE[0], c * y, MENANTE[1]), (0, c, 0), [(-0.03, 0.10), (-0.03, r + 0.045), (0.03, r + 0.045), (0.03, 0.20), (0.07, 0.17), (0.07, 0.0)], 'galet', 26, 'barbotin-dcl', (2, 2), peint=True,
                   creneaux={1: r - 0.02, 2: r - 0.02})
        # Jupes : blindage en panneaux boulonnés, bavette de caoutchouc dessous.
        f = face((0, c * 1.735, 1.12), (-c, 0, 0), (0, 0, 1))
        g = lambda P, c=c: [(-c * x, v) for x, v in (P if c < 0 else P[::-1])]
        for i, (a, b) in enumerate(zip(JUPES, JUPES[1:])):
            m = (a + b) / 2
            if i == 0:
                plaque(f, g([(b + 0.012, 0.0), (a - 0.10, 0.0), (a + 0.10, 0.22), (a + 0.02, 0.50), (b + 0.012, 0.50)]), 0.075, 'jupe-dcl', plan='jupe-avant', c=0.02, pas=(2, 1))
                plaque(f, g([(b + 0.012, -0.44), (a - 0.55, -0.44), (a - 0.12, -0.02), (b + 0.012, -0.02)]), 0.030, 'bavette', plan='bavette-avant', pas=(2, 1))
                continue
            plaque(f, cadre(-c * m - (a - b) / 2 + 0.012, -c * m + (a - b) / 2 - 0.012, 0.0, 0.50), 0.075, 'jupe-dcl', plan=f'jupe-dcl-{i}', c=0.02, pas=(2, 1))
            plaque(f, cadre(-c * m - (a - b) / 2 + 0.012, -c * m + (a - b) / 2 - 0.012, -0.46 if i < 6 else -0.20, -0.02), 0.030, 'bavette', plan=f'bavette-dcl-{i == 6}', pas=(2, 1))
            anse(f((-c * m - 0.07, 0.25, 0.075)), f((-c * m + 0.07, 0.25, 0.075)), 0.03, (0, c, 0), 0.009, 'noir')


def caisse_dcl():
    loft([(0.48, rectangle(-3.10, 2.70, -1.05, 1.05)), (0.86, rectangle(-3.62, 3.30, -1.07, 1.07)), (1.60, rectangle(-3.66, 3.42, -1.07, 1.07))], 'caisse', None, 'passage', plan='bas-dcl')
    carene([(1.60, (-3.66, 3.42, -1.74, 1.74)), (1.70, (-3.66, 3.42, -1.74, 1.74))], 0.05, 0.02, 'caisse', 'plage', 2, (1, 3))
    # Glacis, du nez au pied de la casemate.
    loft([(1.68, rectangle(1.20, 3.40, -1.60, 1.60)), (1.98, rectangle(1.20, 2.72, -1.46, 1.46))], 'caisse', 'caisse', plan='glacis', pas=(1, 1))
    # Casemate : à gauche et au milieu, tous ses pans inclinés.
    base = [(-0.75, -0.42), (2.50, -0.42), (2.98, 0.02), (2.98, 1.10), (2.55, 1.58), (-0.75, 1.58)]
    haut = [(-0.72, -0.28), (1.45, -0.28), (1.72, -0.06), (1.72, 0.72), (1.44, 1.00), (-0.72, 1.00)]
    mi = [(a[0] + (b[0] - a[0]) * 0.10, a[1] + (b[1] - a[1]) * 0.06) for a, b in zip(base, haut)]
    loft([(1.69, base), (1.80, mi), (2.42, haut), (2.46, [(x * 0.985, 0.36 + (y - 0.36) * 0.96) for x, y in haut])], 'caisse', 'caisse', plan='casemate', pas=(1, 1))
    # Compartiment moteur : flancs inclinés, dessus à grilles.
    loft([(1.69, rectangle(-3.62, -0.73, -0.52, 1.60)), (1.80, rectangle(-3.64, -0.73, -0.52, 1.58)), (2.16, rectangle(-3.50, -0.73, -0.46, 1.22)), (2.22, rectangle(-3.42, -0.73, -0.42, 1.14))], 'caisse', 'caisse', plan='moteur-dcl', pas=(1, 1))
    loft([(1.69, rectangle(-3.60, 0.90, -1.62, -0.50)), (1.86, rectangle(-3.56, 0.86, -1.56, -0.50))], 'caisse', 'caisse', plan='plage-droite', pas=(1, 1))
    t = face((0, 0, 2.218), (0, -1, 0), (1, 0, 0))
    for x0, x1 in ((-3.25, -2.42), (-2.30, -1.47)):
        plaque(t, cadre(-1.02, 0.30, x0, x1, 0.04), 0.035, 'caisse', plan='cadre-moteur-dcl', pas=(2, 1))
        persiennes(lambda p, m=(x0 + x1) / 2: t(np.stack([np.asarray(p, float)[..., 0] - 0.36, np.asarray(p, float)[..., 1] + m, np.asarray(p, float)[..., 2] + 0.034], -1)), -0.60, 0.60, -0.36, 0.36, 9, 'caisse', e=0.02, plan='grille-dcl')
    f = face((-3.18, 1.585, 1.74), (-1, 0, 0), (0, -0.36, 0.36))
    persiennes(f, -0.34, 0.34, 0.06, 0.42, 6, 'caisse', e=0.022, plan='grille-flanc-dcl')
    for x0, x1 in ((-2.78, -1.86), (-1.80, -0.86)):     # portes de visite
        plaque(face((0, 1.565, 1.80), (-1, 0, 0), (0, -0.36, 0.36)), cadre(-x1, -x0, 0.03, 0.46, 0.03), 0.018, 'caisse', plan=f'porte-moteur-dcl{x0}', pas=(2, 1))
        for x in (x0 + 0.12, x1 - 0.12):
            barre((x - 0.05, 1.25, 2.12), (x + 0.05, 1.25, 2.12), 0.020, 'noir', 6)


def casemate():
    # Pare-brise blindé du pilote et du chef, volets relevés, épiscopes.
    b, h = np.array((2.90, 0.36, 1.80)), np.array((1.72, 0.36, 2.42))
    f = face(b, (0, 1, 0), h - b)
    for u, w in ((-0.12, 0.20), (0.36, 0.24)):
        plaque(f, [(u - w, 0.34), (u + w, 0.34), (u + w - 0.04, 0.86), (u - w + 0.04, 0.86)], 0.055, 'caisse', 'vitre-ambree', plan=f'glace-dcl-{w}', local=0, creux=(0.045, 0.03), pas=(2, 1))
        barre(f((u, 0.36, 0.055)), f((u + 0.05, 0.74, 0.065)), 0.011, 'noir', 4)
    # Porte d'équipage et panneau de blindage du flanc gauche.
    g = face((0, 1.56, 1.80), (-1, 0, 0), (0, -0.55, 0.62))
    plaque(g, [(-2.02, 0.05), (-1.16, 0.05), (-1.16, 0.70), (-1.62, 0.70), (-2.02, 0.42)], 0.05, 'caisse', plan='porte-dcl', c=0.02, pas=(2, 1))
    plaque(g, cadre(-1.08, -0.16, 0.05, 0.70, 0.04), 0.05, 'caisse', plan='porte-arriere-dcl', c=0.02, pas=(2, 1))
    plaque(lambda p: g(np.asarray(p, float) + (-0.62, 0.40, 0.05)), cadre(-0.16, 0.16, -0.10, 0.10, 0.03), 0.03, 'caisse', 'vitre', plan='lucarne-dcl', local=0, creux=(0.03, 0.018))
    for u in (-1.90, -1.30, -0.98, -0.28):
        barre(g((u - 0.06, 0.045, 0.04)), g((u + 0.06, 0.045, 0.04)), 0.030, 'noir', 8)
    for u in (-1.42, -0.40):
        anse(g((u - 0.06, 0.52, 0.05)), g((u + 0.06, 0.52, 0.05)), 0.045, g((0, 0, 1)) - g((0, 0, 0)), 0.011, 'kaki')
    # Coupole du chef, ses épiscopes et sa trappe, sur un anneau mobile avec la mitrailleuse.
    with piece(1):
        tourne(TOUR_DCL, (0, 0, 1), [(0, 0.0), (0, 0.52), (0.06, 0.52), (0.20, 0.44), (0.23, 0.40), (0.23, 0.0)], 'caisse', 28, 'coupole-dcl', (1, 4))
        for k in range(9):
            a = 2 * math.pi * k / 9 + 0.35
            d = np.array((math.cos(a), math.sin(a), 0))
            k_ = face(TOUR_DCL + d * 0.475 + (0, 0, 0.135), (-math.sin(a), math.cos(a), 0), (-0.55 * d[0], -0.55 * d[1], 1))
            plaque(k_, cadre(-0.10, 0.10, -0.055, 0.055, 0.015), 0.03, 'caisse', 'vitre', plan='episcope-dcl', local=3, creux=(0.018, 0.012))
        plaque(face(TOUR_DCL + (-0.42, 0, 0.42), (0, 1, 0), (0.42, 0, 1)), rond(0.30, 18), 0.05, 'caisse', plan='trappe-dcl', c=0.02, pas=(2, 2))      # ouverte
        barre(TOUR_DCL + (-0.40, -0.16, 0.18), TOUR_DCL + (-0.40, 0.16, 0.18), 0.03, 'noir', 8)
        for s in (1, -1):
            tole([(TOUR_DCL[0] + 0.24, 2.66), (TOUR_DCL[0] + 0.50, 2.60), (SITE_DCL[0] + 0.06, 2.95), (SITE_DCL[0] - 0.06, 2.95)], *sorted((SITE_DCL[1] + s * 0.075, SITE_DCL[1] + s * 0.095)), 'noir', 'chape-mitrailleuse')
    with piece(2):
        mitrailleuse(repere(SITE_DCL + (0, 0, 0.02)), '12-7')
    tourne((-0.35, 0.05, 2.45), (0, 0, 1), [(0, 0.0), (0, 0.26), (0.05, 0.26), (0.07, 0.23), (0.07, 0.0)], 'caisse', 20, 'trappe-mecano', (1, 3))
    # Antennes, gyrophare, rétroviseurs à cadre vert.
    antenne((-0.55, 0.88, 2.44), 2.5); antenne((-0.55, -0.20, 2.44), 2.5)
    tourne((1.35, -0.12, 2.44), (0, 0, 1), [(0, 0.0), (0, 0.07), (0.10, 0.07), (0.105, 0.055), (0.22, 0.05), (0.25, 0.03), (0.25, 0.0)], 'gyrophare', 12, 'gyrophare')
    for s in (1, -1):
        tuyau([(2.72, s * 1.44, 1.72), (2.76, s * 1.50, 2.10), (2.72, s * 1.52, 2.36), (2.72, s * 1.30, 2.40), (2.74, s * 1.26, 2.10)], 0.018, 'kaki', 6, plan='cadre-retro')
        carene([(2.12, (2.66, 2.74, *sorted((s * 1.28, s * 1.50)))), (2.40, (2.66, 2.74, *sorted((s * 1.28, s * 1.50))))], 0.02, 0.02, 'kaki', 'retro-dcl', 2, (1, 3))
        plaque(face((2.657, s * 1.39, 2.26), (0, -1, 0), (0, 0, 1)), cadre(-0.09, 0.09, -0.12, 0.12, 0.02), 0.006, 'plastique', 'miroir', plan='glace-retro', local=0, c=0.002)


def nez_dcl():
    """Blocs optiques, tubes fumigènes, crochet et sa chaîne, plaque, treuil, lame."""
    f = face((2.90, 0, 1.90), (0, 1, 0), (-0.68, 0, 0.30))
    for s in (1, -1):
        caisson(2.86, 3.14, *sorted((s * 1.02, s * 1.42)), 1.72, 2.02, 'kaki', plan='bloc-optique')
        k = face((3.142, s * 1.22, 1.87), (0, 1, 0), (0, 0, 1))
        plaque(k, cadre(-0.19, 0.19, -0.14, 0.14, 0.02), 0.03, 'noir', 'noir', plan='cuve-optique', creux=(0.02, 0.018))
        plaque(lambda p, s=s: k(np.asarray(p, float) + (-s * 0.05, 0, 0.012)), rond(0.088, 16), 0.014, 'plastique', 'optique', plan='phare-dcl', local=0, c=0.002)
        plaque(lambda p, s=s: k(np.asarray(p, float) + (s * 0.115, 0, 0.012)), cadre(-0.040, 0.040, -0.085, 0.085), 0.014, 'plastique', 'feu-orange', plan='clignotant-dcl', local=0, c=0.002)
        for u in (-0.15, -0.05, 0.05, 0.15):
            tuyau([k((u, -0.14, 0.0)), k((u, -0.13, 0.07)), k((u, 0.13, 0.07)), k((u, 0.14, 0.0))], 0.007, 'kaki', 4, plan='grille-optique')
        manille((3.44, s * 0.70, 1.24), (1, 0, 0), 0.08)
    for a in range(2):                                  # huit tubes, en deux grappes
        for b in range(4):
            galix((3.02 - 0.07 * a, 0.46 + 0.125 * b, 1.96 + 0.12 * a), (b - 1.5) * 7, 24)
    caisson(2.86, 3.00, 0.38, 0.92, 1.78, 2.00, 'noir', plan='berceau-galix')
    o = np.array((3.02, -0.18, 1.94))                  # crochet de levage vert, amarré au glacis
    tuyau([o + (0.13 * math.sin(a), 0, 0.12 * math.cos(a)) for a in np.linspace(-0.6, 4.0, 13)], 0.045, 'kaki', 8, plan='crochet-dcl')
    pave(repere(o + (-0.10, 0, 0.14), 0, 0), -0.10, 0.10, -0.09, 0.09, -0.04, 0.16, 'kaki', 'kaki', 'kaki', plan='moufle-dcl')
    tuyau([o + (0.02, 0.05, -0.10), (3.20, -0.02, 1.76), (3.28, 0.20, 1.72), (3.24, 0.48, 1.74)], 0.022, 'noir', 6, plan='chaine-dcl')
    immatriculation(face((2.98, -0.72, 1.98), (0, 1, 0), (-0.25, 0, 1)), 0.055, 0.25)
    # Lame relevée : large, le bas en avant, ses bras et ses vérins.
    av = arrondir([(4.62, 0.86), (4.36, 0.92), (4.12, 1.06), (3.98, 1.28), (3.92, 1.52), (3.94, 1.72)], 13)
    ar = arrondir([(4.58, 0.82), (4.32, 0.86), (4.05, 1.00), (3.90, 1.26), (3.84, 1.53), (3.88, 1.75)], 13)
    profil(av, ar, -1.72, 1.72, 'lame', 'lame-dcl', 9, (3, 4))
    tole([(4.56, 0.80), (4.76, 0.80), (4.60, 0.92), (4.52, 0.90)], -1.75, 1.75, 'dent', 'couteau-dcl')
    for s in (1, -1):
        tole([(3.86, 1.72), (3.88, 1.24), (4.04, 0.96), (4.34, 0.82), (4.72, 0.80), (4.66, 1.06), (4.34, 1.40), (4.06, 1.76)], *sorted((s * 1.70, s * 1.745)), 'lame', 'joue-dcl')
        poutre((3.05, s * 0.86, 0.82), (3.98, s * 0.92, 1.12), 0.20, 0.28, 'caisse', plan='bras-lame-dcl')
        axe(3.10, 0.84, s * 0.88, 0.32, 0.12); axe(3.94, 1.12, s * 0.92, 0.30, 0.10)
        verin((3.36, s * 0.40, 1.52), (3.92, s * 0.44, 1.30), 0.085, 0.55, 'noir')
        for y in (0.30, 0.80, 1.35):
            tole([(3.90, 0.98), (4.00, 0.94), (3.90, 1.60), (3.80, 1.60)], *sorted((s * y - 0.02, s * y + 0.02)), 'lame', 'nervure-lame')
        for y in (0.62, 1.20):                          # pattes de l'arête haute
            tole([(3.86, 1.70), (4.02, 1.70), (4.02, 1.84), (3.92, 1.88), (3.86, 1.84)], *sorted((s * y - 0.03, s * y + 0.03)), 'lame', 'patte-lame')
    poutre((3.84, -1.64, 1.60), (3.84, 1.64, 1.60), 0.10, 0.12, 'lame', pas=(1, 1), plan='raidisseur-lame')


def grue_dcl():
    """Grue de 30 tonnes : fût au coin avant droit, flèche ajourée couchée vers l'arrière."""
    y = -1.02
    tourne((1.55, y, 1.70), (0, 0, 1), [(0, 0.0), (0, 0.52), (0.10, 0.52), (0.14, 0.44), (0.20, 0.44), (0.20, 0.0)], 'caisse', 28, 'couronne-dcl', (1, 4))
    for s in (1, -1):
        tole([(1.08, 1.88), (1.98, 1.88), (2.02, 2.12), (1.84, 2.42), (1.56, 2.46), (1.16, 2.22)], y + s * 0.34 - 0.035, y + s * 0.34 + 0.035, 'caisse', 'chape-grue')
    axe(1.68, 2.24, y, 0.86, 0.13)
    # Flèche : deux flasques percés d'oblongs, semelles entre eux.
    P = [(2.02, 2.14), (1.68, 2.24), (0.40, 2.36), (-1.8, 2.56), (-3.95, 2.76)]
    bras(P, [0.30, 0.46, 0.60, 0.52, 0.36], 0.52, y, 'fleche-dcl', 'fleche-dcl', (2, 1), 12)
    n = lambda x: np.interp(x, [-3.95, -1.8, 0.40, 1.68], [2.76, 2.56, 2.36, 2.24])
    for x in (1.10, 0.0, -0.78, -1.56, -2.34, -3.12):   # oblongs sombres à rebord
        for s in (1, -1):
            f = face((x, y + s * 0.26, float(n(x))), (-s, 0, s * 0.094), (0, 0, 1))
            a = np.linspace(-math.pi / 2, math.pi / 2, 7)
            C = [(0.12 + 0.070 * math.cos(b), 0.070 * math.sin(b)) for b in a] + [(-0.12 - 0.070 * math.cos(b), -0.070 * math.sin(b)) for b in a]
            plaque(f, C, 0.012, 'noir', 'ouie', plan='oblong', c=0.003, creux=(0.014, 0.009))
    for s in (1, -1):                                   # disque d'articulation et son insigne
        f = face((0.56, y + s * 0.262, 2.345), (-s, 0, 0), (0, 0, 1))
        plaque(f, rond(0.24, 26), 0.035, 'noir', 'noir', plan='disque-grue', c=0.01)
        plaque(lambda p, f=f: f(np.asarray(p, float) + (0, 0, 0.035)), rond(0.150, 22), 0.004, 'insigne', 'insigne', plan='insigne-dcl', local=0, c=0.001)
    # Tête : poulies, crochet, galet ; câble du treuil sur le dessus.
    for s in (1, -1):
        tole([(-3.80, 2.58), (-4.32, 2.52), (-4.46, 2.66), (-4.40, 2.92), (-4.20, 3.02), (-3.80, 2.94)], y + s * 0.22 - 0.03, y + s * 0.22 + 0.03, 'noir', 'tete-grue-dcl')
    for k in (-0.12, -0.04, 0.04, 0.12):
        tourne((-4.20, y + k - 0.028, 2.76), (0, 1, 0), [(0, 0.0), (0, 0.19), (0.014, 0.19), (0.028, 0.155), (0.042, 0.19), (0.056, 0.19), (0.056, 0.0)], 'galva', 16, 'poulie')
    barre((-4.20, y - 0.27, 2.76), (-4.20, y + 0.27, 2.76), 0.05, 'noir', 10)
    for k in (-0.10, 0.10):
        tuyau([(-4.24, y + k, 2.94), (-3.6, y + k, 3.00), (0.2, y + k, 2.70), (1.30, y + k, 2.52)], 0.012, 'cable', 5, plan='cable-dcl')
    tuyau([(-4.36, y, 2.70), (-4.42, y, 2.30), (-4.20, y, 2.06)], 0.014, 'cable', 5, plan='cable-court')
    tuyau([np.array((-4.12, y, 1.96)) + (0.10 * math.sin(a), 0, 0.09 * math.cos(a)) for a in np.linspace(-0.6, 4.0, 11)], 0.034, 'noir', 8, plan='crochet-arriere')
    verin((1.00, y, 1.96), (-0.40, y, 2.18), 0.11, 0.62, 'caisse')
    caisson(-3.55, -3.10, y - 0.24, y + 0.24, 1.86, 2.50, 'noir', plan='repose-fleche')


def arriere_dcl():
    f = face((-3.664, 0, 1.30), (0, -1, 0), (0, 0, 1))
    for s in (1, -1):
        caisson(-3.86, -3.64, *sorted((s * 1.12, s * 1.72)), 1.26, 1.66, 'caisse', plan='coffre-ar-dcl')
        k = face((-3.862, s * 1.42, 1.46), (0, -1, 0), (0, 0, 1))
        for u, c_ in ((0.16, 'feu-rouge'), (0.02, 'feu-orange')):
            feu(lambda p, u=u, s=s, k=k: k(np.asarray(p, float) + (s * u, 0.04, 0)), cadre(-0.055, 0.055, -0.06, 0.06, 0.01), c_, 0.02, miroir=False)
        manille((-3.68, s * 0.72, 0.98), (-1, 0, 0), 0.08)
        persiennes(lambda p, s=s: f(np.asarray(p, float) + (s * 0.62, 0.10, 0)), -0.34, 0.34, -0.20, 0.20, 6, 'caisse', e=0.03, plan='grille-ar-dcl')
        barre((-3.72, s * 0.10, 0.94), (-4.30, s * 0.10, 0.90), 0.045, 'noir', 8)     # barre de remorquage repliée
    immatriculation(face((-3.862, 1.42, 1.34), (0, -1, 0), (0, 0, 1)), 0.05, 0.22)
    tourne((-3.70, 0, 0.92), (-1, 0, 0), [(0, 0.0), (0, 0.16), (0.10, 0.16), (0.12, 0.09), (0.30, 0.09), (0.34, 0.13), (0.42, 0.10), (0.42, 0.0)], 'noir', 16, 'attelage-dcl')
    # Barres d'attelage et outillage sur la plage droite, câbles lovés.
    for k in range(3):
        barre((-3.4, -1.50 + 0.10 * k, 1.90 + 0.02 * k), (0.70, -1.50 + 0.10 * k, 1.90 + 0.02 * k), 0.040, 'tube-perche', 9, (1, 2))
    a = np.linspace(0, 6 * math.pi, 61)
    tuyau([(-2.9 + 0.30 * math.cos(t), 0.36 + 0.42 * math.sin(t), 2.275 + 0.010 * t) for t in a], 0.020, 'cable', 5, plan='cable-love')


def insigne(q, flou):
    """Insigne rond : la France en clair sur fond noir, cerclée."""
    u, v, _ = q.T
    t = Toile(len(q), NOIR, flou)
    t.pose(np.abs(np.hypot(u, v) - 0.132) - 0.008, BLANC_FR)
    hexa = [(-0.075, 0.020), (-0.035, 0.055), (0.005, 0.090), (0.055, 0.050), (0.085, 0.035), (0.062, -0.010), (0.075, -0.060), (0.030, -0.070), (0.005, -0.085), (-0.050, -0.070), (-0.042, -0.015)]
    t.pose(poly(u, v, hexa), BLANC_FR)
    return t.c


def details_dcl(t, q, flou):
    x, y, z = q.T
    plat = (np.abs(z - 2.46) < 0.006) | (np.abs(z - 1.70) < 0.004) | (np.abs(z - 1.86) < 0.006)
    t.eclat(np.where(plat, 0.07 * np.sign(np.sin(x * 150) * np.sin(y * 150)), 0.0))
    t.trait(np.where((z > 1.99) & (y > -0.45), x + 0.72, 9.0), NOIR, 0.008, 0.7)


def boulons(t, q, flou):
    """Têtes de boulons, en haut et en bas de chaque panneau de jupe."""
    x, y, z = q.T
    m = (np.array(JUPES[1:-1]) + np.array(JUPES[2:])) / 2
    u = x - m[np.abs(x[:, None] - m[None]).argmin(1)]
    d = np.hypot(np.abs(np.abs(u) - 0.23) - 0.11, np.abs(z - 1.37) - 0.18)
    ou = np.where(x < JUPES[1], 0.0, 9.0)
    t.pose(d - 0.026 + ou, NOIR, 0.55); t.pose(d - 0.019 + ou, VERT_CE * 1.25); t.pose(np.hypot(np.abs(np.abs(u) - 0.23) - 0.11 + 0.004, np.abs(z - 1.37) - 0.184) - 0.008 + ou, (1, 1, 1), 0.2)


def dcl():
    train_roulant(); caisse_dcl(); casemate(); nez_dcl(); grue_dcl(); arriere_dcl()
    g = 8800
    P = communs(centre_europe, g, 0.3, 0.3, 0.2, '6054 0093')
    c = lambda k, d=None, boue=(0.4, 1.5): peindre_caisse(centre_europe, g + k, d, boue=boue)
    P.update({
        'caisse': c(1, details_dcl), 'jupe-dcl': c(2, boulons), 'fleche-dcl': c(3), 'kaki': peindre_caisse(KAKI * 1.1, g + 4, boue=(0.4, 1.4)), 'bavette': gris(NOIR * 1.35, g + 5, 2.5), 'noir': gris(NOIR * 1.35, g + 6, 2.0),
        'bras': gris(NOIR * 1.4, g + 7, 2.0), 'galet': galet_peint(RD), 'chenille': peindre_chenille, 'chenille-dedans': peindre_chenille, 'lame': c(8, None, (0.7, 1.9)), 'dent': gris(np.array((0.42, 0.42, 0.41)), g + 9, 2.0),
        'chrome': gris(np.array((0.76, 0.77, 0.78)), g + 10), 'cable': gris(ACIER * 0.8, g + 11, 2.0), 'tube-perche': gris(KAKI * 0.8, g + 12, 3.0), 'insigne': insigne, 'gyrophare': gris(np.array((0.82, 0.42, 0.10)), g + 13),
        'optique': peindre_optique(0.088), 'ouie': gris(NOIR * 0.7, g + 14, 2.0), 'vitre-ambree': gris(np.array((74, 56, 36)) / 255, g + 15, 2.0),
    })
    return P, [(TOURELLE, 2, 0, TOUR_DCL), (CANON, 1, 1, SITE_DCL)]

# EBG VT, engin blindé du génie (E-01) : châssis d'AMX-30, lame devant, bras à pince replié sur le côté droit,
# tourelleau, lance-fascines et sa mitrailleuse ; importé par terrestres.py. Proportions relevées sur des photographies
# à partir du galet de 0,81 m : 7,9 m de long lame comprise, 3,5 m de large, 2,9 m de haut.
from engins import *

GALETS = (2.05, 1.03, 0.0, -1.03, -2.06)
RG, EP = 0.405, 0.055
YC, LC = 1.265, 0.57                                    # chenille : milieu, largeur
POULIE, BARBOTIN = (3.02, 0.82, 0.34), (-3.02, 0.84, 0.31)
TOUR = np.array((0.15, -0.22, 2.10))                    # axe du tourelleau
SITE = np.array((0.30, -0.22, 2.66))                    # tourillons de la mitrailleuse


def galet_double(x, z, r, sorte='galet', yc=YC, dedans=24):
    """Galet jumelé, des deux côtés ; `dedans` : facettes de celui qu'on voit à peine."""
    for c in (1, -1):
        for y, n in ((yc - 0.16, dedans), (yc + 0.15, 24)):
            o, d, h = (x, c * y, z), (0, c, 0), 0.085
            tourne(o, d, [(-h, 0.05), (-h, r - 0.012), (-h * 0.8, r), (h * 0.8, r), (h, r - 0.012), (h, r - 0.060), (h - 0.030, r - 0.080), (h - 0.050, 0.17), (h - 0.012, 0.13), (h + 0.020, 0.11),
                          (h + 0.045, 0.075), (h + 0.045, 0.0)], sorte, n, 'galet-ebg', (3, 4), peint=True)
        barre((x, c * 0.90, z), (x, c * (yc + 0.12), z), 0.06, 'essieu', 8)


def roulement():
    chenille([(x, RG + EP, RG) for x in GALETS] + [POULIE, BARBOTIN], YC, LC, 84, ep=EP, loin=12)
    for x in GALETS:
        galet_double(x, RG + EP, RG)
    galet_double(*POULIE)
    for c in (1, -1):                                   # barbotin : deux couronnes dentées
        for y in (YC - 0.19, YC + 0.19):
            r = BARBOTIN[2]
            tourne((BARBOTIN[0], c * y, BARBOTIN[1]), (0, c, 0), [(-0.03, 0.10), (-0.03, r + 0.045), (0.03, r + 0.045), (0.03, 0.20), (0.07, 0.17), (0.07, 0.0)], 'galet', 26, 'barbotin-ebg', (2, 2), peint=True,
                   creneaux={1: r - 0.02, 2: r - 0.02})
        for x in (2.15, 1.10, 0.05, -1.00, -2.00):      # rouleaux porteurs
            tourne((x, c * (YC - 0.16), 1.075), (0, c, 0), [(0, 0.0), (0, 0.115), (0.24, 0.115), (0.24, 0.05), (0.27, 0.05), (0.27, 0.0)], 'galet', 14, 'rouleau-ebg', (0, 0), peint=True)
        for x in GALETS:                                # bras de suspension
            poutre((x + 0.46, c * 0.98, 0.72), (x, c * 1.02, RG + EP), 0.10, 0.14, 'caisse', plan='bras-suspension')


def galet_peint(rg):
    """Galet de roulement de rayon `rg` : bandage, voile, boulons, terre."""
    def f(q, flou):
        h, r, a = q.T
        t = Toile(len(q), VERT_CE * 0.95, flou)
        p = np.stack([np.cos(a) * r, np.sin(a) * r, h], 1)
        t.pose(rg - 0.065 - r, PNEU * 0.95)
        t.trait(r - 0.300, NOIR, 0.006, 0.6); t.trait(r - 0.180, NOIR, 0.006, 0.6)
        e = np.abs((a * 10 / (2 * math.pi)) % 1 - 0.5) * 2 * math.pi / 10 * r
        d = np.hypot(r - 0.235, e)
        t.pose(d - 0.024, NOIR, 0.7); t.pose(d - 0.016, VERT_CE * 1.3)
        d = np.hypot(r - 0.095, e * 1.0)
        t.pose(d - 0.010, NOIR, 0.6)
        k = 0.55 + 0.6 * bruit(p * 6, 7311) + 0.3 * bruit(p * 24, 7312)
        t.c += (BOUE.astype(np.float32) * 0.92 - t.c) * np.clip(k * 0.9, 0.12, 0.82)[:, None].astype(np.float32)
        return t.c
    return f


def flanc(s):
    return face((0, s * 1.535, 1.32), (-s, 0, 0), (0, -s * 0.27, 0.66))      # flanc incliné de la caisse


def coque_blindee():
    # Bas de caisse entre les chenilles, plage et ses garde-boue, superstructure à pans inclinés.
    loft([(0.45, rectangle(-2.75, 2.45, -0.92, 0.92)), (0.80, rectangle(-3.20, 3.05, -0.95, 0.95)), (1.26, rectangle(-3.28, 3.32, -0.95, 0.95))], 'caisse', None, 'passage', plan='bas-caisse')
    carene([(1.24, (-3.36, 3.38, -1.56, 1.56)), (1.33, (-3.36, 3.38, -1.56, 1.56))], 0.06, 0.02, 'caisse', 'plage', 2, (1, 3))
    pan = lambda x0, x1, y: [(x0, -y), (x1 - 0.42, -y), (x1, -y + 0.52), (x1, y - 0.52), (x1 - 0.42, y), (x0, y)]
    loft([(1.32, pan(-0.35, 3.26, 1.51)), (1.42, pan(-0.35, 3.28, 1.49)), (2.08, pan(-0.35, 2.62, 1.22)), (2.13, pan(-0.33, 2.54, 1.18))], 'caisse', 'caisse', plan='superstructure', pas=(1, 1))
    loft([(1.32, rectangle(-3.34, -0.34, -1.51, 1.51)), (1.42, rectangle(-3.36, -0.34, -1.49, 1.49)), (1.78, rectangle(-3.28, -0.34, -1.35, 1.35)), (1.84, rectangle(-3.20, -0.34, -1.28, 1.28))],
         'caisse', 'caisse', plan='arriere', pas=(1, 1))
    for s in (1, -1):
        for x, k in ((3.34, 1), (-3.34, -1)):           # garde-boue relevés et bavettes
            P = np.array([[(x + k * a, s * y, z) for y in (0.97, 1.55)] for a, z in ((0.0, 1.31), (0.10, 1.29), (0.20, 1.22), (0.27, 1.12))])
            for c, inv in ((np.array([(x, s * 1.26, 0.8)] * 4), 0), (np.array([(x, s * 1.26, 0.8)] * 4), 1)):
                nappe(P, [[(y, v) for y in (0, 0.58)] for v in (0, 0.1, 0.2, 0.32)], 'bavolet', 'caisse', c, (1, 1))
                if inv:
                    inverser(1)
        manille((3.30, s * 0.66, 0.98), (1, 0, 0), 0.06); manille((-3.26, s * 0.66, 0.92), (-1, 0, 0), 0.06)
    # Grilles du moteur, sur la plage arrière.
    t = face((0, 0, 1.842), (1, 0, 0), (0, 1, 0))
    for y0, y1 in ((-1.08, -0.38), (0.38, 1.08)):
        plaque(t, cadre(-2.30, -0.62, y0, y1, 0.04), 0.035, 'caisse', plan='cadre-moteur', pas=(2, 1))
        persiennes(lambda p, m=(y0 + y1) / 2: t(np.stack([np.asarray(p, float)[..., 1] - 1.46, m - np.asarray(p, float)[..., 0], np.asarray(p, float)[..., 2] + 0.034], -1)),
                   (y0 - y1) / 2 + 0.05, (y1 - y0) / 2 - 0.05, -0.80, 0.80, 16, 'caisse', e=0.02, plan='grille-moteur')
    # Face avant : trappe du pilote et ses épiscopes, phares, rétroviseurs.
    f = face((2.95, 0, 1.75), (0, 1, 0), (-0.66, 0, 0.66))
    for v in (-0.26, -0.02):
        plaque(f, cadre(-0.80, 0.80, v, v + 0.20, 0.02), 0.045, 'caisse', plan='blindage-avant', pas=(2, 1))
        for u in np.linspace(-0.70, 0.70, 6):
            plaque(lambda p, u=u, v=v: f(np.asarray(p, float) + (u, v + 0.10, 0.045)), rond(0.022, 6), 0.012, 'galva', plan='boulon', c=0.003)
    for y in (0.16, 0.44, 0.72):
        caisson(2.36, 2.50, y - 0.10, y + 0.10, 2.12, 2.22, 'caisse', plan='episcope', pas=(0, 0))
        plaque(face((2.502, y, 2.17), (0, 1, 0), (0, 0, 1)), cadre(-0.08, 0.08, -0.03, 0.03), 0.004, 'plastique', 'vitre', plan='glace-episcope', local=0, c=0.001)
    plaque(face((0, 0, 2.128), (1, 0, 0), (0, 1, 0)), rond(0.30, 20, 2.02, 0.44), 0.06, 'caisse', plan='trappe-pilote', c=0.02, pas=(2, 2))
    for s in (1, -1):
        o = (3.18, s * 1.20, 1.52)
        caisson(3.02, 3.20, *sorted((s * 1.02, s * 1.40)), 1.40, 1.66, 'noir', plan='boite-phare')
        for y, r_, c in ((1.12, 0.085, 'optique'), (1.31, 0.060, 'optique')):
            tourne((3.19, s * y, 1.53), (1, 0, 0), [(0, r_ * 0.9), (0.05, r_ * 1.05), (0.06, r_)], 'plastique', 14, 'cuve')
            plaque(face((3.225, s * y, 1.53), (0, 1, 0), (0, 0, 1)), rond(r_, 14), 0.008, 'plastique', c, plan='phare-ebg', local=0, c=0.002)
        tuyau([(3.02, s * 1.45, 1.36), (3.30, s * 1.45, 1.36), (3.34, s * 1.45, 1.44), (3.34, s * 1.45, 1.70), (3.26, s * 1.42, 1.76), (3.00, s * 1.40, 1.76)], 0.016, 'noir', 6, plan='arceau-phare')
        retroviseur((3.02, s * 1.38, 1.76), s, 0.20, 0.20, ((0.02, 0.10, 0.30),))


def cote_gauche():
    """Ce que porte le flanc gauche : patins de rechange, pots fumigènes, poulies, câble, tubes, caisse à outils."""
    f = flanc(1)
    g = lambda u, v, h=0.0: f((-u, v, h))
    for x in (2.42, 2.14):                              # patins ovales
        plaque(lambda p, x=x: f(np.asarray(p, float) + (-x, 0.28, 0)), [(-0.10, -0.12), (0.10, -0.12), (0.125, 0.0), (0.10, 0.17), (0.0, 0.215), (-0.10, 0.17), (-0.125, 0.0)][::1], 0.07, 'caisse', plan='patin-ovale', c=0.02)
        for v in (0.20, 0.38):
            plaque(lambda p, x=x, v=v: f(np.asarray(p, float) + (-x, v, 0.07)), rond(0.045, 10), 0.006, 'noir', plan='oeil-patin', c=0.002)
    for x in (2.36, 2.05, 1.74):                        # lance-charges fumigènes
        a = g(x - 0.10, 0.60, 0.02)
        tourne(a, (0.80, 0.10, 0.62), [(0, 0.0), (0, 0.075), (0.36, 0.075), (0.37, 0.085), (0.46, 0.085), (0.46, 0.066), (0.38, 0.064), (0.38, 0.0)], 'tube-galix', 14, 'lance-pot', (1, 2))
    plaque(lambda p: f(np.asarray(p, float) + (-1.35, 0.58, 0)), rond(0.115, 20), 0.006, 'cocarde', 'cocarde', plan='cocarde-ebg', local=0, c=0.001)
    plaque(lambda p: f(np.asarray(p, float) + (-1.86, 0.10, 0)), rond(0.080, 18), 0.006, 'numero', 'numero', plan='numero-ebg', local=0, c=0.001)
    for x in (0.98, 0.34, -0.30):                       # maillons de rechange, par trois
        for k in range(3):
            plaque(lambda p, x=x + 0.19 - k * 0.19: f(np.asarray(p, float) + (-x, 0.28, 0)), cadre(-0.088, 0.088, -0.075, 0.075, 0.02), 0.060, 'caisse' if x != 0.34 else 'vert', plan='maillon', c=0.015)
            barre(g(x + 0.19 - k * 0.19, 0.18, 0.045), g(x + 0.19 - k * 0.19, 0.38, 0.045), 0.026, 'noir', 6, (0, 0))
    for x in (0.86, 0.24):                              # poulies de mouflage
        o = g(x, 0.62, 0.015)
        n = f((0, 0, 1)) - f((0, 0, 0))
        tourne(o, n, [(0, 0.0), (0, 0.215), (0.03, 0.225), (0.05, 0.19), (0.09, 0.19), (0.11, 0.225), (0.14, 0.215), (0.145, 0.10), (0.18, 0.08), (0.18, 0.0)], 'vert', 24, 'poulie-ebg', (1, 3))
        for u, v in ((0.12, 0.17), (-0.12, 0.17)):
            barre(o + n * 0.15, g(x + (0.20 if x > 0.5 else -0.20), 0.80, 0.16), 0.045, 'vert', 8)
        tuyau([g(x + (0.20 if x > 0.5 else -0.20) + a * 0.07, 0.80 + b * 0.07, 0.16) for a, b in ((-1, 0), (-0.7, 0.9), (0, 1.3), (0.7, 0.9), (1, 0), (0.7, -0.9), (0, -1.2), (-0.7, -0.9), (-1, 0))], 0.022, 'vert', 6, plan='crochet-poulie')
    # Câble de remorquage le long du flanc, une boucle à chaque bout.
    P = [g(x, 0.115 + 0.02 * math.sin(x * 2.2), 0.035) for x in np.linspace(1.30, -3.0, 16)]
    tuyau(P, 0.020, 'cable', 6, plan='cable-remorquage')
    for x in (1.42, -3.08):
        tuyau([g(x + 0.09 * math.cos(a), 0.115 + 0.055 * math.sin(a), 0.035) for a in np.linspace(0, 2 * math.pi, 11)], 0.022, 'noir', 6, plan='boucle-cable')
    # Tubes de brêlage et leurs brides, sur la plage arrière.
    for k, (y, z, r_) in enumerate(((1.50, 1.60, 0.055), (1.42, 1.76, 0.055), (1.32, 1.93, 0.062))):
        barre((-0.45, y, z), (-2.72 + 0.12 * k, y, z), r_, 'tube-perche', 12, (1, 2))
        for x in (-0.62, -1.55, -2.45):
            tourne((x - 0.02, y, z), (1, 0, 0), [(0, r_), (0, r_ + 0.014), (0.04, r_ + 0.014), (0.04, r_)], 'noir', 12, f'bride-tube-{r_}', (0, 0))
    for x in (-0.62, -1.55, -2.45):
        poutre((x, 1.36, 1.42), (x, 1.24, 1.95), 0.05, 0.03, 'noir', plan='support-tube')
    # Caisse à outils arrière, son échelle, le gyrophare.
    carene([(1.98, (-3.30, -1.62, 0.12, 1.22)), (2.10, (-3.34, -1.60, 0.10, 1.24)), (2.62, (-3.22, -1.62, 0.16, 1.18))], 0.03, 0.03, 'caisse', 'caisse-outils', 2, (1, 3))
    for x in (-3.1, -1.85):
        for y in (0.25, 1.05):
            caisson(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 1.82, 2.02, 'noir', plan='pied-caisse', pas=(0, 0))
    for x in (-1.52, -1.40):
        caisson(x - 0.015, x + 0.015, 1.155, 1.205, 1.84, 2.66, 'vert', plan='montant', pas=(1, 1))
    for z in (2.0, 2.2, 2.4, 2.6):
        barre((-1.52, 1.18, z), (-1.40, 1.18, z), 0.014, 'vert', 6)
    for y in (0.36, 0.98):
        anse((-3.34, y - 0.09, 2.36), (-3.34, y + 0.09, 2.36), 0.04, (-1, 0, 0), 0.010, 'noir')
    tourne((-3.12, 1.04, 2.62), (0, 0, 1), [(0, 0.0), (0, 0.055), (0.03, 0.055), (0.035, 0.048), (0.13, 0.044), (0.15, 0.025), (0.15, 0.0)], 'gyrophare', 12, 'gyrophare')


def bras_a_pince():
    """Bras de manutention replié vers l'arrière sur le flanc droit, sa pince au bout."""
    y = -1.26
    tourne((2.35, y + 0.06, 1.34), (0, 0, 1), [(0, 0.0), (0, 0.30), (0.10, 0.30), (0.14, 0.22), (0.52, 0.20), (0.52, 0.0)], 'caisse', 20, 'pied-bras', (1, 3))
    for s in (1, -1):
        tole([(2.12, 1.78), (2.58, 1.78), (2.56, 2.10), (2.40, 2.38), (2.22, 2.38), (2.10, 2.10)], y + 0.06 + s * 0.20 - 0.03, y + 0.06 + s * 0.20 + 0.03, 'caisse', 'chape-bras')
    axe(2.32, 2.24, y + 0.06, 0.50, 0.085)
    bras([(2.42, 2.24), (1.6, 2.26), (-1.2, 2.22), (-2.86, 2.16)], [0.30, 0.42, 0.40, 0.30], 0.30, y + 0.06, 'caisse', 'bras-ebg', (1, 1), 8)
    bras([(-2.98, 2.14), (-2.92, 1.86), (-2.2, 1.70), (-0.9, 1.70)], [0.26, 0.34, 0.32, 0.24], 0.24, y - 0.24, 'caisse', 'balancier-ebg', (1, 1), 10)
    axe(-2.90, 2.08, y - 0.08, 0.66, 0.09)
    verin((1.95, y + 0.06, 1.92), (0.30, y + 0.06, 2.06), 0.075, 0.6, 'caisse')
    verin((-0.6, y - 0.02, 2.46), (-2.72, y - 0.06, 2.38), 0.065, 0.62, 'caisse')
    for k in (-0.08, 0.0, 0.08):
        tuyau([(2.2, y + 0.06 + k, 2.46), (1.6, y + 0.06 + k, 2.50), (-1.2, y + 0.06 + k, 2.45), (-2.5, y + 0.06 + k, 2.36), (-2.95, y - 0.05 + k, 2.30)], 0.016, 'plastique', 6, plan='flexible')
    # Pince : deux mâchoires courbes et leur rotateur.
    tourne((-0.88, y - 0.24, 1.70), (1, 0, 0), [(0, 0.0), (0, 0.14), (0.16, 0.14), (0.20, 0.10), (0.20, 0.0)], 'noir', 16, 'rotateur')
    for s in (1, -1):
        C = arrondir([(-0.70, 1.70 + s * 0.02), (-0.52, 1.70 + s * 0.20), (-0.24, 1.70 + s * 0.24), (0.02, 1.70 + s * 0.16), (0.16, 1.70 + s * 0.03)], 9)
        for a in (-0.09, 0.09):
            bras(C, np.linspace(0.13, 0.05, 9), 0.035, y - 0.24 + a, 'noir', f'machoire-{s}', (2, 1))
        barre((-0.24, y - 0.36, 1.70 + s * 0.24), (-0.24, y - 0.12, 1.70 + s * 0.24), 0.035, 'noir', 8)
    # Panneaux de blindage du flanc droit.
    f = flanc(-1)
    for x0, x1 in ((0.10, 0.95), (1.05, 1.95)):
        plaque(f, cadre(x0, x1, 0.10, 0.40, 0.03), 0.04, 'caisse', plan=f'blindage-flanc-{x0}', pas=(2, 1))
        for u in np.linspace(x0 + 0.08, x1 - 0.08, 4):
            for v in (0.15, 0.35):
                plaque(lambda p, u=u, v=v: f(np.asarray(p, float) + (u, v, 0.04)), rond(0.020, 6), 0.012, 'galva', plan='boulon', c=0.003)
    persiennes(face((-2.6, -1.50, 1.60), (1, 0, 0), (0, 0.13, 0.36)), -0.55, 0.55, -0.14, 0.14, 5, 'caisse', e=0.02, plan='grille-flanc')


def tourelleaux():
    """Coupole du chef, à demeure ; tourelleau à lance-charges et mitrailleuse, mobile."""
    o = (1.10, 0.42, 2.12)
    tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.60), (0.10, 0.58), (0.30, 0.50), (0.40, 0.46), (0.42, 0.0)], 'caisse', 28, 'coupole', (1, 4))
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.35
        d = np.array((math.cos(a), math.sin(a), 0))
        f = face(np.array(o) + d * 0.535 + (0, 0, 0.21), (-math.sin(a), math.cos(a), 0), (-0.38 * d[0], -0.38 * d[1], 1))
        plaque(f, cadre(-0.13, 0.13, -0.075, 0.075, 0.02), 0.03, 'caisse', 'vitre', plan='episcope-coupole', local=3, creux=(0.02, 0.012))
    tourne((o[0], o[1], 2.53), (0, 0, 1), [(0, 0.0), (0, 0.36), (0.07, 0.36), (0.11, 0.30), (0.13, 0.0)], 'caisse', 24, 'trappe-coupole', (1, 4))
    antenne((-0.20, 1.05, 2.12), 2.4); antenne((-0.20, -0.62, 2.12), 2.4)
    for x, y in ((-0.05, 0.55), (0.0, 0.95)):
        caisson(x - 0.14, x + 0.14, y - 0.16, y + 0.16, 2.12, 2.30, 'caisse', plan='coffret')
    with piece(1):
        tourne(TOUR, (0, 0, 1), [(0, 0.0), (0, 0.56), (0.08, 0.56), (0.10, 0.52), (0.10, 0.0)], 'caisse', 28, 'couronne', (1, 4))
        g = lambda e: [(-0.52 + e, -0.44 + e), (0.30 - e, -0.44 + e), (0.52 - e, -0.20), (0.52 - e, 0.20), (0.30 - e, 0.44 - e), (-0.52 + e, 0.44 - e)]
        c = lambda e: [(TOUR[0] + a, TOUR[1] + b) for a, b in g(e)]
        loft([(2.18, c(0.0)), (2.42, c(0.0)), (2.62, c(0.12)), (2.65, c(0.16))], 'caisse', 'caisse', plan='tourelleau', pas=(1, 1))
        plaque(face((TOUR[0] - 0.12, TOUR[1], 2.648), (1, 0, 0), (0, 1, 0)), rond(0.24, 18), 0.05, 'caisse', plan='trappe-tourelleau', c=0.02, pas=(2, 2))
        f = face((TOUR[0] + 0.52, TOUR[1], 2.34), (0, 1, 0), (0, 0, 1))
        plaque(f, cadre(-0.12, 0.12, -0.06, 0.06, 0.02), 0.02, 'caisse', 'vitre', plan='viseur', local=1, creux=(0.02, 0.01))
        for s in (1, -1):                               # tubes à charges de démolition
            for k in range(2):
                a = np.array((TOUR[0] - 0.10, TOUR[1] + s * (0.54 + 0.17 * k), 2.36))
                tourne(a, (0.86, 0, 0.50), [(-0.16, 0.0), (-0.16, 0.075), (0.38, 0.075), (0.38, 0.060), (0.10, 0.058), (0.10, 0.0)], 'tube-galix', 16, 'lance-charge', (1, 3))
            poutre((TOUR[0] - 0.10, TOUR[1] + s * 0.40, 2.34), (TOUR[0] - 0.10, TOUR[1] + s * 0.76, 2.34), 0.08, 0.06, 'noir', plan='berceau-charge')
        for s in (1, -1):
            tole([(SITE[0] - 0.12, 2.60), (SITE[0] + 0.12, 2.60), (SITE[0] + 0.05, 2.74), (SITE[0] - 0.05, 2.74)], *sorted((SITE[1] + s * 0.07, SITE[1] + s * 0.09)), 'noir', 'chape-mitrailleuse')
    with piece(2):
        mitrailleuse(repere(SITE + (0, 0, 0.02)), '7-62')
    return [(TOURELLE, 2, 0, TOUR), (CANON, 1, 1, SITE)]


def lame_ebg():
    """Lame de 3,5 m sur ses deux bras, relevée pour la route."""
    b = lambda C: arrondir([(x + 0.98, z + 0.24) for x, z in C], 15)
    av = b([(3.02, 0.015), (2.82, 0.13), (2.72, 0.34), (2.69, 0.58), (2.71, 0.80), (2.78, 1.00), (2.90, 1.14)])
    ar = b([(2.95, 0.0), (2.75, 0.115), (2.65, 0.335), (2.62, 0.58), (2.64, 0.81), (2.72, 1.03), (2.86, 1.18)])
    profil(av, ar, -1.75, 1.75, 'lame', 'lame-ebg', 9, (3, 4))
    tole([(4.005, 0.24), (4.05, 0.24), (3.86, 0.44), (3.81, 0.42)], -1.77, 1.77, 'dent', 'couteau')
    for s in (1, -1):
        tole([(3.66, 0.25), (4.05, 0.24), (4.00, 0.64), (3.92, 1.36), (3.72, 1.38), (3.60, 1.02), (3.58, 0.64)], *sorted((s * 1.73, s * 1.77)), 'lame', 'joue-lame')
        poutre((2.70, s * 0.78, 0.72), (3.60, s * 0.92, 0.62), 0.16, 0.24, 'noir', plan='bras-lame')
        axe(2.78, 0.72, s * 0.80, 0.26, 0.11); axe(3.56, 0.62, s * 0.92, 0.26, 0.09)
        verin((3.10, s * 0.44, 1.18), (3.58, s * 0.52, 0.80), 0.075, 0.55, 'noir')
        caisson(3.00, 3.22, *sorted((s * 0.32, s * 0.56)), 1.08, 1.30, 'noir', plan='chape-lame')
        for z in (0.58, 1.12):
            caisson(3.57, 3.67, *sorted((s * 0.06, s * 1.66)), z - 0.06, z + 0.06, 'lame', plan='raidisseur-lame')
        for y in (0.30, 0.92, 1.45):
            tole([(3.60, 0.46), (3.68, 0.46), (3.66, 1.22), (3.56, 1.16)], *sorted((s * y - 0.02, s * y + 0.02)), 'lame', 'nervure-lame')
        tuyau([(3.20, s * 0.30, 1.22), (3.38, s * 0.28, 1.34), (3.52, s * 0.30, 1.18), (3.58, s * 0.34, 0.94)], 0.018, 'plastique', 6, plan='flexible')
    # Treuil dans la proue et son câble.
    tourne((3.34, -0.26, 0.98), (0, 1, 0), [(0, 0.0), (0, 0.15), (0.03, 0.15), (0.03, 0.10), (0.49, 0.10), (0.49, 0.15), (0.52, 0.15), (0.52, 0.0)], 'cable', 16, 'treuil-ebg', (1, 2))


def arriere():
    """Face arrière : feux, plaque, caisse d'échappement, jerricans."""
    f = face((-3.366, 0, 1.42), (0, -1, 0), (0.08, 0, 0.36))
    for s in (1, -1):
        for u, c in ((1.30, 'feu-rouge'), (1.18, 'feu-orange')):
            feu(lambda p, u=u: f(np.asarray(p, float) + (s * u, 0.10, 0)), cadre(-0.05, 0.05, -0.06, 0.06, 0.01), c, miroir=False)
        tourne((-3.30, s * 0.72, 1.60), (-1, 0, 0.12), [(0, 0.0), (0, 0.10), (0.22, 0.10), (0.23, 0.085), (0.12, 0.080), (0.12, 0.0)], 'echappement', 14, 'sortie-moteur')
    immatriculation(lambda p: f(np.asarray(p, float) + (0.0, 0.14, 0.0)), 0.05, 0.225)
    carene([(1.84, (-3.10, -2.52, -1.12, -0.42)), (2.10, (-3.10, -2.52, -1.12, -0.42))], 0.04, 0.03, 'caisse', 'coffre-arriere', 2, (1, 3))


def details(t, q, flou):
    x, y, z = q.T
    t.trait(np.where((z > 1.30) & (z < 1.345) & (np.abs(y) > 1.5), np.abs((x + 3.3) % 0.66 - 0.33), 9.0), NOIR, 0.005, 0.5)
    t.trait(np.where((np.abs(y) < 1.15) & (z > 2.10) & (z < 2.14), x - 0.62, 9.0), NOIR, 0.005, 0.5)
    plat = (np.abs(z - 2.13) < 0.006) | (np.abs(z - 1.84) < 0.006)
    t.eclat(np.where(plat, 0.07 * np.sign(np.sin(x * 150) * np.sin(y * 150)), 0.0))


def cocarde(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), BLANC_FR, flou)
    for x0, x1, c in ((-0.062, -0.021, (38, 62, 128)), (0.021, 0.062, (176, 34, 38))):
        t.pose(boite(u, v, x0, x1, -0.055, 0.055), np.array(c) / 255)
    return t.c


def numero(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), BLANC_FR, flou)
    _, l = texte('5', 0.10, ppm=700, flou=flou / 2)
    ecrire(t, '5', 0.10, u, v, -l / 2, -0.036, NOIR, flou=flou / 2, points=80)
    return t.c


def ebg_vt():
    roulement(); coque_blindee(); cote_gauche(); bras_a_pince(); lame_ebg(); arriere()
    mobiles = tourelleaux()
    g = 7300
    noir = lambda k, c=1.0: vieux(SOMBRE * c, 'neuve', g + k, None, 0.7)
    P = communs(centre_europe, g, 0.3, 0.3, 0.2, '6884 0113')
    P.update({
        'caisse': peindre_caisse(centre_europe, g + 1, details, boue=(0.5, 1.7)), 'vert': peindre_caisse(VERT_CE, g + 2, boue=(0.5, 1.6)), 'noir': noir(3), 'bras': noir(4), 'cadre': noir(5),
        'galet': galet_peint(RG), 'chenille': peindre_chenille, 'chenille-dedans': peindre_chenille, 'lame': peindre_acier_use('neuve', g + 6), 'dent': gris(np.array((0.46, 0.46, 0.45)), g + 7, 2.0),
        'chrome': gris(np.array((0.76, 0.77, 0.78)), g + 8), 'cable': gris(ACIER * 0.8, g + 9, 2.0), 'tube-perche': gris(np.array((74, 88, 66)) / 255, g + 10, 3.0), 'cocarde': cocarde, 'numero': numero,
        'gyrophare': gris(np.array((0.82, 0.42, 0.10)), g + 11), 'optique': peindre_optique(0.085), 'ouie': gris(NOIR * 0.7, g + 12, 2.0), 'echappement': gris(ROUILLE * 0.6, g + 13, 3.0),
    })
    return P, mobiles

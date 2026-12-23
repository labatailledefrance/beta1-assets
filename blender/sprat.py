# SPRAT, poseur de travures 10 × 10 (E-01) : deux demi-cabines de part et d'autre du bras de lancement, poutre de lancement
# au-dessus, deux travures d'assaut empilées, ou aucune. Importé par terrestres.py. Travure de 14 m ; le reste relevé sur
# des photographies (approché, à vérifier).
from engins import *

R, L, RJ, Y = 0.665, 0.42, 0.33, 1.24
ESSIEUX = (3.55, 1.85, 0.15, -3.05, -4.70)
# Flancs d'une travure, vus de côté : le dessous puis le dessus, d'arrière en avant.
DESSOUS = [(-7.10, 2.40), (-4.90, 2.16), (2.60, 2.16), (4.95, 2.60)]
DESSUS = [(-7.10, 2.47), (-5.20, 2.74), (2.30, 2.76), (4.95, 2.70)]


def demi_cabine(s):
    """Une moitié de cabine, du côté `s` : nez brisé, pare-brise couché, pan coupé au coin."""
    def tour(xf, y1, c):
        P = [(3.92, 0.44), (xf, 0.44), (xf, y1 - c), (xf - c, y1), (3.92, y1)]
        return P if s > 0 else [(x, -y) for x, y in P[::-1]]
    niveaux = [(0.98, tour(5.72, 1.56, 0.30)), (1.36, tour(6.02, 1.62, 0.34)), (1.80, tour(5.94, 1.62, 0.36)), (2.68, tour(5.10, 1.52, 0.34)), (2.76, tour(4.98, 1.46, 0.32))]
    loft(niveaux, 'caisse', 'caisse', 'passage', plan=f'cabine-sprat{s}', pas=(1, 1))
    # Pare-brise, glace du coin, vitre de porte.
    b, h = np.array((5.94, 0, 1.80)), np.array((5.10, 0, 2.68))
    f = face(b, (0, 1, 0), h - b)
    lv = float(np.linalg.norm(h - b))
    m = lambda P: P if s > 0 else [(-u, v) for u, v in P[::-1]]
    plaque(f, m([(0.50, 0.05), (1.22, 0.05), (1.14, lv - 0.09), (0.50, lv - 0.09)]), 0.030, 'caisse', 'vitre', plan='pare-brise-sprat', local=0, creux=(0.040, 0.018), pas=(2, 1))
    barre(f((s * 0.62, 0.02, 0.03)), f((s * 0.95, 0.34, 0.045)), 0.012, 'noir', 5)
    barre(f((s * 0.74, 0.18, 0.040)), f((s * 1.10, 0.62, 0.040)), 0.012, 'noir', 4)
    p, q, r_ = np.array((5.94, s * 1.26, 1.80)), np.array((5.58, s * 1.62, 1.80)), np.array((5.10, s * 1.18, 2.68))
    u = (q - p) * s
    k = face((p + q) / 2, u, r_ - p)
    w = float(np.linalg.norm(q - p)) / 2
    plaque(k, cadre(-w + 0.06, w - 0.06, 0.10, lv - 0.16, 0.03), 0.022, 'caisse', 'vitre', plan='glace-coin', local=0, creux=(0.03, 0.014), pas=(2, 1))
    g = face((0, s * 1.622, 1.80), (-s, 0, 0), (0, -s * 0.10, 0.88))
    n = lambda P: [(-s * x, v) for x, v in (P if s < 0 else P[::-1])]
    plaque(g, n([(4.30, 0.06), (5.36, 0.06), (4.78, 0.74), (4.30, 0.74)]), 0.026, 'caisse', 'vitre', plan=f'vitre-porte-sprat{s}', local=0, creux=(0.045, 0.016), pas=(2, 1))
    d = face((0, s * 1.60, 1.36), (-s, 0, 0), (0, 0, 1))
    anse(d((-s * 4.42 - 0.07, 0.30, 0.02)), d((-s * 4.42 + 0.07, 0.30, 0.02)), 0.045, (0, s, 0), 0.011, 'noir')
    for z in (0.72, 1.00):                              # marches
        caisson(4.30, 4.80, *sorted((s * 1.30, s * 1.58)), z - 0.02, z + 0.02, 'noir', 'caillebotis', 'noir', plan='marche-sprat')
    # Bas de caisse noir : pare-chocs, optiques, chape.
    loft([(0.62, [(4.00, s * 0.44), (5.62, s * 0.44), (5.62, s * 1.30), (5.34, s * 1.56), (4.00, s * 1.56)][::s]), (0.99, [(4.00, s * 0.44), (5.78, s * 0.44), (5.78, s * 1.28), (5.46, s * 1.60), (4.00, s * 1.60)][::s])], 'noir', 'noir', 'noir', plan=f'bas-sprat{s}')
    e = face((5.72, 0, 0.81), (0, 1, 0), (-0.16 * -1, 0, 0.37))
    for y, r1, c in ((0.62, 0.070, 'optique'), (0.80, 0.070, 'optique')):
        plaque(lambda v, y=y: e(np.asarray(v, float) + (s * y, 0.0, 0)), rond(r1, 14), 0.03, 'plastique', c, plan='phare-sprat', local=0, c=0.003)
    plaque(lambda v: e(np.asarray(v, float) + (s * 1.02, 0.0, 0)), cadre(-0.10, 0.10, -0.045, 0.045, 0.01), 0.02, 'plastique', 'feu-orange', plan='clignotant-sprat', local=0, c=0.003)
    manille(e((s * 0.52, -0.12, 0.0)), (1, 0, 0), 0.065)
    # Rétroviseurs à grands bras.
    retroviseur((5.02, s * 1.46, 2.66), s, 0.46, 0.22, ((0.62, 0.10, 0.02), (0.10, 0.22, -0.10), (0.0, 0.0, -0.22)))
    # Calandre d'aération derrière la cabine, prise d'air.
    persiennes(face((3.905, s * 1.0, 1.9), (0, -1, 0), (0, 0, 1)), -0.42, 0.42, -0.5, 0.5, 9, 'caisse', e=0.03, plan='dos-cabine')
    tourne((3.72, s * 1.30, 1.50), (0, 0, 1), [(0, 0.0), (0, 0.12), (1.10, 0.12), (1.12, 0.17), (1.28, 0.17), (1.32, 0.10), (1.32, 0.0)], 'noir', 14, 'schnorkel', (1, 2))


def bras_de_lancement():
    """Bras noir entre les deux demi-cabines et sa traverse, qui porte et guide la travure."""
    for s in (1, -1):
        tole([(5.30, 0.70), (5.90, 0.84), (6.05, 1.20), (6.30, 2.30), (6.52, 2.92), (6.20, 2.98), (5.72, 2.40), (5.30, 1.40)], *sorted((s * 0.27, s * 0.34)), 'noir', 'flasque-lancement')
        axe(5.62, 1.02, s * 0.30, 0.14, 0.12)
        verin((4.60, s * 0.14, 1.20), (5.95, s * 0.14, 2.30), 0.085, 0.6, 'noir')
        tuyau([(5.10, s * 0.20, 1.10), (5.55, s * 0.18, 1.70), (5.60, s * 0.10, 2.20), (6.0, s * 0.06, 2.56)], 0.020, 'plastique', 6, plan='flexible-sprat')
    tole([(5.66, 0.90), (5.98, 1.16), (6.26, 2.30), (6.42, 2.84), (6.26, 2.86), (5.98, 2.20), (5.66, 1.40)], -0.27, 0.27, 'noir', 'ame-lancement')
    P = [(5.98, -1.46), (6.60, -1.46), (6.86, -1.20), (6.86, 1.20), (6.60, 1.46), (5.98, 1.46), (5.80, 1.10), (5.80, -1.10)]
    loft([(2.90, [(x * 1.0, y * 0.97) for x, y in P]), (2.93, P), (3.00, P)], 'noir', 'noir', 'noir', plan='traverse-lancement', pas=(1, 1))
    caisson(3.95, 5.30, -0.42, 0.42, 0.90, 1.95, 'noir', plan='tunnel-sprat', pas=(1, 1))
    plaque(face((5.96, 0, 0.98), (0, 1, 0), (0, 0, 1)), cadre(-0.10, 0.10, -0.08, 0.08), 0.02, 'noir', plan='chape-centre')
    immatriculation(face((6.022, -1.0, 1.44), (0, 1, 0), (-0.10, 0, 0.44)), 0.065, 0.28)


def chassis_sprat():
    for x in ESSIEUX:
        train(x, Y, R, L, RJ, n=44, rm=0.17, moyeu=0.09, creux=0.05 if x > 0 else 0.10)
        for s in (1, -1):
            barre((x + 0.18, s * 0.72, R), (x + 0.18, s * 0.66, 1.42), 0.05, 'essieu', 8)
    for s in (1, -1):
        pave(repere(), -6.10, 4.30, *sorted((s * 0.42, s * 0.54)), 0.98, 1.36, 'noir', 'noir', 'noir', plan='longeron-sprat', pas=(1, 1))
        # Pont latéral, coffres, garde-boue brisés.
        caisson(-6.05, 3.88, *sorted((s * 0.60, s * 1.58)), 1.50, 1.56, 'noir', 'caillebotis', 'noir', plan='passerelle-sprat', pas=(1, 1))
        for x0, x1 in ((2.72, 3.66), (1.56, 2.62), (0.40, 1.46), (-0.76, 0.30), (-1.92, -0.86), (-3.08, -2.02), (-4.24, -3.18), (-5.40, -4.34)):
            caisson(x0, x1, *sorted((s * 0.98, s * 1.52)), 1.56, 2.04, 'noir', 'noir', 'noir', plan=f'coffre-sprat-{x1 - x0:.2f}')
            f = face(((x0 + x1) / 2, s * 1.522, 1.80), (-s, 0, 0), (0, 0, 1))
            l = (x1 - x0) / 2
            plaque(f, cadre(-l + 0.04, l - 0.04, -0.20, 0.20, 0.03), 0.014, 'noir', plan=f'porte-coffre-{l:.2f}')
            for u in (-l / 2, l / 2):
                plaque(lambda p, u=u, f=f: f(np.asarray(p, float) + (u, 0, 0.014)), cadre(-0.045, 0.045, -0.03, 0.03, 0.01), 0.012, 'galva', plan='loquet-sprat')
        for xs in (ESSIEUX[0:1], ESSIEUX[1:3], ESSIEUX[3:5]):
            a, b = xs[0] + 0.84, xs[-1] - 0.84
            c = [(a, 1.10), (a - 0.24, 1.46), (b + 0.24, 1.46), (b, 1.10)]
            profil([(x, z + 0.015) for x, z in c], [(x, z - 0.015) for x, z in c], *sorted((s * 0.98, s * 1.56)), 'aile', f'aile-sprat-{len(xs)}{a:.1f}', 2, (1, 1))
        caisson(-1.95, -0.80, *sorted((s * 0.72, s * 1.48)), 0.72, 1.42, 'noir', 'noir', 'noir', plan='reservoir-sprat', pas=(1, 1))
        for x in (-1.70, -1.05):
            caisson(x - 0.03, x + 0.03, *sorted((s * 0.72, s * 1.49)), 0.71, 1.43, 'galva', plan='sangle-reservoir', pas=(0, 0))
        for u, c in ((1.36, 'feu-rouge'), (1.20, 'feu-orange')):
            feu(lambda p, u=u, s=s: face((-6.105, 0, 1.26), (0, -1, 0), (0, 0, 1))(np.asarray(p, float) + (s * u, 0, 0)), cadre(-0.06, 0.06, -0.06, 0.06, 0.01), c, 0.03, miroir=False)
        for x in np.linspace(-5.7, 3.5, 9):             # garde-corps rabattu et pieds
            barre((x, s * 1.55, 1.42), (x, s * 1.55, 1.56), 0.016, 'galva', 5)
    for x in (-6.0, -4.0, -1.4, 1.0, 2.8):
        pave(repere(), x - 0.08, x + 0.08, -0.44, 0.44, 1.02, 1.32, 'noir', 'noir', 'noir', plan='traverse-sprat')
    caisson(-6.10, -5.98, -1.56, 1.56, 1.14, 1.40, 'noir', plan='pare-chocs-ar')
    immatriculation(face((-6.105, -0.80, 1.27), (0, -1, 0), (0, 0, 1)), 0.055, 0.25)
    manille((-6.12, 0.36, 1.10), (-1, 0, 0), 0.07); manille((-6.12, -0.36, 1.10), (-1, 0, 0), 0.07)
    pave(repere(), 2.0, 3.86, -0.52, 0.52, 1.36, 2.05, 'noir', 'noir', 'noir', plan='moteur-sprat', pas=(1, 1))
    persiennes(face((2.9, 0, 2.052), (0, -1, 0), (1, 0, 0)), -0.44, 0.44, -0.80, 0.80, 12, 'noir', e=0.02, plan='grille-sprat')


def poutre_de_lancement():
    """Poutre au-dessus de tout, un peu relevée vers l'avant, sa tête à deux mâchoires, son mât arrière."""
    z = lambda x: 3.62 + (x + 6.4) * 0.030
    P = [(-6.40, z(-6.40)), (-2.0, z(-2.0)), (3.0, z(3.0)), (6.10, z(6.10))]
    bras(P, [0.44, 0.50, 0.50, 0.46], 0.62, 0.0, 'poutre-sprat', 'poutre-sprat', (1, 1))
    for s in (1, -1):                                   # semelles et raidisseurs
        for d in (-0.24, 0.24):
            poutre((-6.40, s * 0.33, z(-6.40) + d * 0.9), (6.10, s * 0.33, z(6.10) + d * 0.92), 0.05, 0.06, 'noir', pas=(1, 1), plan='semelle-poutre')
        for x in np.linspace(-5.9, 5.6, 14):
            poutre((x, s * 0.325, z(x) - 0.22), (x, s * 0.325, z(x) + 0.22), 0.05, 0.03, 'poutre-sprat', (1, 0, 0), (0, 0), plan='raidisseur-poutre')
        tuyau([(-6.0, s * 0.36, z(-6.0) + 0.06), (0.0, s * 0.36, z(0.0) + 0.06), (5.9, s * 0.36, z(5.9) + 0.06)], 0.020, 'plastique', 6, plan='conduite-poutre')
    # Tête : longue mâchoire haute, mâchoire basse plus large.
    loft([(3.74, [(5.10, -0.50), (7.02, -0.50), (7.02, 0.50), (5.10, 0.50)]), (3.96, [(5.05, -0.62), (7.18, -0.62), (7.18, 0.62), (5.05, 0.62)]), (4.16, [(5.05, -0.62), (7.10, -0.62), (7.10, 0.62), (5.05, 0.62)]), (4.24, [(5.20, -0.52), (6.70, -0.52), (6.70, 0.52), (5.20, 0.52)])],
         'gris-sprat', 'gris-sprat', 'gris-sprat', plan='machoire-haute', pas=(1, 1))
    loft([(3.10, [(4.70, -0.66), (6.40, -0.66), (6.40, 0.66), (4.70, 0.66)]), (3.24, [(4.55, -0.80), (6.92, -0.80), (6.92, 0.80), (4.55, 0.80)]), (3.50, [(4.55, -0.80), (6.98, -0.80), (6.98, 0.80), (4.55, 0.80)]), (3.62, [(4.75, -0.66), (6.10, -0.66), (6.10, 0.66), (4.75, 0.66)])],
         'gris-sprat', 'gris-sprat', 'gris-sprat', plan='machoire-basse', pas=(1, 1))
    for s in (1, -1):
        for x in np.linspace(4.9, 6.7, 7):
            for z_ in (3.29, 3.45):
                barre((x, s * 0.795, z_), (x, s * 0.812, z_), 0.018, 'galva', 6, (0, 0))
        for y in (0.34, 0.62):
            tole([(6.86, 3.22), (7.16, 3.26), (7.20, 3.40), (7.08, 3.50), (6.86, 3.48)], *sorted((s * y - 0.05, s * y + 0.05)), 'noir', 'griffe-sprat')
        axe(5.35, 3.68, s * 0.70, 0.18, 0.10)
        # Mâts qui portent la poutre : derrière la cabine et à l'arrière.
        for x, y in ((3.55, 0.36), (-5.75, 0.36)):
            poutre((x, s * y, 1.34), (x, s * y, z(x) - 0.20), 0.16, 0.12, 'noir', (1, 0, 0), (1, 1), plan='mat-sprat')
        verin((2.55, s * 0.36, 1.50), (3.45, s * 0.36, 3.20), 0.07, 0.6, 'noir')
    tourne((4.42, 1.20, 2.76), (0, 0, 1), [(0, 0.0), (0, 0.03), (0.34, 0.03), (0.34, 0.07), (0.42, 0.07), (0.425, 0.055), (0.54, 0.05), (0.57, 0.03), (0.57, 0.0)], 'feu-orange', 12, 'gyrophare-sprat')
    pave(repere((4.60, 0.92, 2.76)), -0.14, 0.14, -0.12, 0.12, 0.0, 0.24, 'poutre-sprat', 'poutre-sprat', plan='viseur-sprat')
    antenne((4.10, -1.20, 2.76), 1.8)


def voie(s, x, zb, zh, y0, y1, plan, raidisseurs, joints=()):
    """Voie d'une travure, du côté `s` : caisson de `y0` à `y1`, dessous `zb` et dessus `zh` aux abscisses `x` ; ses
    raidisseurs et ses ferrures de jonction, à leurs abscisses."""
    l = y1 - y0
    A = np.array([[(a, s * y0, b), (a, s * y1, b), (a, s * y1, h), (a, s * y0, h), (a, s * y0, b)] for a, b, h in zip(x, zb, zh)])
    c = np.stack([x, 0 * x + s * (y0 + y1) / 2, (zb + zh) / 2], 1)
    u = cumul(np.abs(np.diff(x)))
    m = float(np.max(zh - zb)) + 0.06
    for i, (sorte, v) in enumerate((('travure', l), ('travure', m), ('tablier', l), ('travure', m))):
        nappe(A[:, i:i + 2], [[(p, 0.0), (p, v)] for p in u], f'{plan}-{i}', sorte, c, (1, 1))
    for k, e in ((0, -1), (-1, 1)):
        nappe(np.stack([A[k][:2], A[k][3:1:-1]]), [[(0, 0), (l, 0)], [(0, 0.1), (l, 0.1)]], 'chant-travure', 'noir', (e, 0, 0), (1, 1))
    # Raidisseurs du flanc extérieur, membrures, ferrures d'assemblage.
    for a in raidisseurs:
        b, h = np.interp(a, x, zb), np.interp(a, x, zh)
        poutre((a, s * (y1 + 0.022), b + 0.02), (a, s * (y1 + 0.022), h - 0.02), 0.06, 0.045, 'travure', (1, 0, 0), (0, 0), plan=f'raidisseur-travure-{h - b:.2f}')
    for C in (list(zip(x, zb + 0.03)), list(zip(x, zh - 0.03))):
        for (a, b), (c_, d) in zip(C, C[1:]):
            poutre((a, s * (y1 + 0.030), b), (c_, s * (y1 + 0.030), d), 0.06, 0.055, 'travure', pas=(1, 1), plan=f'membrure-travure-{math.hypot(c_ - a, d - b):.2f}')
    for a in joints:
        b, h = np.interp(a, x, zb), np.interp(a, x, zh)
        poutre((a, s * (y1 + 0.055), b), (a, s * (y1 + 0.055), h), 0.055, 0.05, 'noir', (1, 0, 0), plan='joint-travure')


def travure(dz, dx=0.0):
    """Travure d'assaut : deux voies en caisson à parois raidies, liées par des entretoises."""
    bas, haut = np.array(DESSOUS, float), np.array(DESSUS, float)
    x = np.array([-7.10, -6.40, -5.20, -4.90, *np.linspace(-4.2, 1.9, 6), 2.30, 2.60, 3.60, 4.95])
    zb, zh = np.interp(x, bas[:, 0], bas[:, 1]) + dz, np.interp(x, haut[:, 0], haut[:, 1]) + dz
    x = x + dx
    for s in (1, -1):
        voie(s, x, zb, zh, 0.52, 1.80, f'travure-{dz:.1f}', np.arange(-6.3, 4.3, 0.53) + dx, (-1.15 + dx, -1.05 + dx))
        for a in (-3.4, 0.8):                           # barres de manutention le long du flanc
            barre((a - 0.75 + dx, s * 1.885, 2.30 + dz), (a + 0.75 + dx, s * 1.885, 2.30 + dz), 0.016, 'galva', 6, (0, 0))
    for a in np.linspace(-6.0, 3.8, 8) + dx:
        z = (np.interp(a, x, zb) + np.interp(a, x, zh)) / 2
        poutre((a, -0.53, z), (a, 0.53, z), 0.10, 0.16, 'noir', plan='entretoise')


def supports_travures(chargee):
    for x in (-4.6, -1.0, 2.3):
        for s in (1, -1):
            poutre((x, s * 0.62, 1.34), (x, s * 0.86, 2.12), 0.14, 0.12, 'noir', (1, 0, 0), plan='chandelier')
        poutre((x, -1.50, 2.12), (x, 1.50, 2.12), 0.16, 0.08, 'noir', plan='berce')
        if not chargee:
            for s in (1, -1):                           # bras de reprise, vides, rabattus
                poutre((x, s * 1.44, 2.14), (x, s * 1.44, 2.52), 0.10, 0.10, 'noir', (1, 0, 0), plan='doigt')
                tourne((x, s * 1.02 - 0.12, 2.24), (0, 1, 0), [(0, 0.0), (0, 0.08), (0.03, 0.08), (0.03, 0.06), (0.21, 0.06), (0.21, 0.08), (0.24, 0.08), (0.24, 0.0)], 'bras', 12, 'galet-berce')


def peindre_tablier(milieu, graine):
    """Dessus d'une voie : barrettes en travers, bande de guidage à |y| = `milieu`, peinture partie."""
    def f(q, flou):
        x, y, z = q.T
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = (centre_europe(q, graine) * 0.85).astype(np.float32)
        e = np.abs((x / 0.11) % 1 - 0.5) * 0.11
        t.pose(e - 0.013, VERT_CE * 1.25, 0.6); t.trait(e - 0.022, NOIR, 0.005, 0.5)
        t.pose(np.abs(np.abs(y) - milieu) - 0.03, BLANC_FR, 0.6)
        k = np.clip(0.15 + 0.5 * bruit(q * 2.5, graine + 1) + 0.3 * bruit(q * 11, graine + 2), 0, 0.5)
        t.c += (BOUE.astype(np.float32) * 0.8 - t.c) * k[:, None].astype(np.float32)
        return t.c
    return f


def details_travure(flanc, x0, pas=0.53):
    """Parois au-delà de |y| = `flanc` : soudures des panneaux, larges de `pas` depuis `x0`, repères de chargement."""
    def f(t, q, flou):
        x, y, z = q.T
        ou = np.abs(y) > flanc
        e = np.abs(((x - x0) / pas) % 1 - 0.5) * pas    # au milieu d'un panneau
        w = (z - 2.16) % 0.64
        t.trait(np.where(ou, np.maximum(0.225 - e, np.abs(w - 0.30) - 0.21), 9.0), NOIR, 0.006, 0.35)
        t.pose(np.where(ou & (np.floor((x - x0) / pas) % 5 == 2), np.hypot(e, w - 0.30) - 0.05, 9.0), JAUNE * 0.95, 0.85)
    return f


def details_cabine(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    t.trait(np.where((a > 1.45) & (z > 1.0), poly(x, z, [(4.10, 1.02), (5.40, 1.02), (5.55, 1.40), (5.50, 1.80), (4.86, 2.62), (4.10, 2.62)]), 9.0), NOIR, 0.008, 0.8)


def sprat(avec):
    def f():
        for s in (1, -1):
            demi_cabine(s)
        bras_de_lancement(); chassis_sprat(); poutre_de_lancement(); supports_travures(avec)
        if avec:
            travure(0.0); travure(0.66, -0.16)
        g = 9000
        P = communs(centre_europe, g, R, L, RJ, '6113 0102', NOIR * 1.5, rm=0.17, rb=0.22, boulons=12, trous=12)
        c = lambda k, d=None: peindre_caisse(centre_europe, g + k, d, boue=(0.4, 1.5))
        P.update({
            'caisse': c(1, details_cabine), 'poutre-sprat': c(2), 'travure': c(3, details_travure(1.78, -6.3)), 'tablier': peindre_tablier(1.16, 9021), 'noir': peindre_caisse(NOIR * 1.45, g + 4, boue=(0.4, 1.4), fane=0.04), 'gris-sprat': peindre_caisse(np.array((62, 65, 67)) / 255, g + 5, fane=0.04),
            'bras': gris(NOIR * 1.7, g + 6, 2.0), 'chrome': gris(np.array((0.76, 0.77, 0.78)), g + 7), 'optique': peindre_optique(0.070), 'caillebotis': gris(np.array((0.24, 0.25, 0.25)), g + 8, 3.0), 'ouie': gris(NOIR * 0.7, g + 9, 2.0),
        })
        return P, []
    return f

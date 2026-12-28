# PVP, petit véhicule protégé (E-01) : importé par terrestres.py. Cellule blindée à pans droits, capot court entre deux
# ailes plates, mitrailleuse de 7,62 sur la trappe de toit. Longueur et largeur publiques, le reste approché (à vérifier).
from camions import des_deux
from gbc import jerrycan, peindre_glace_laterale, peindre_jerrycan, peindre_pare_brise, peindre_sombre
from roulants import *
from trm import tactique

R, L, RJ, YR = 0.42, 0.27, 0.225, 0.935
AV, AR = 1.40, -1.36
CAMO = lambda q: centre_europe(q + (7.0, 2.9, 0.4), 2220, 0.80)
# Sections : bas de caisse, pli bas, ceinture, arête du toit, milieu.
SECTIONS = [
    (2.10, [(0.88, 0.70), (0.99, 0.79), (1.01, 0.99), (0.94, 1.055), (0.0, 1.065)]),
    (2.02, [(0.92, 0.62), (1.05, 0.76), (1.07, 1.03), (0.99, 1.115), (0.0, 1.125)]),
    (1.02, [(0.92, 0.52), (1.06, 0.72), (1.08, 1.12), (1.00, 1.195), (0.0, 1.205)]),
    (0.94, [(0.92, 0.52), (1.06, 0.72), (1.08, 1.350), (0.98, 1.435), (0.0, 1.450)]),
    (0.30, [(0.92, 0.52), (1.06, 0.72), (1.08, 1.400), (0.91, 2.065), (0.0, 2.095)]),
    (-2.06, [(0.92, 0.56), (1.06, 0.75), (1.08, 1.400), (0.91, 2.065), (0.0, 2.095)]),
    (-2.13, [(0.87, 0.62), (1.01, 0.80), (1.03, 1.400), (0.865, 2.000), (0.0, 2.030)]),
]
CAPOT = [
    (2.150, [(0.455, 0.64), (0.470, 0.90), (0.465, 1.135), (0.420, 1.185), (0.0, 1.195)]),
    (2.100, [(0.485, 0.62), (0.500, 0.90), (0.495, 1.165), (0.440, 1.225), (0.0, 1.235)]),
    (0.920, [(0.700, 0.62), (0.720, 0.90), (0.715, 1.340), (0.645, 1.425), (0.0, 1.440)]),
]
PLACE = np.array((-0.62, 0.0, 2.095))           # circulaire du tireur


def details(t, q, flou):
    """Soudures, boulons des plaques de blindage, joints du capot et des trappes."""
    x, y, z = q.T
    a = np.abs(y)
    toit, flanc = (z > 2.03) & (a < 0.90), (a > 0.86) & (x < 0.95) & (z > 1.30)
    bas = (a > 1.0) & (z < 1.30)
    s = np.where(flanc, z - 1.405, 9.0)
    t.eclat(0.12 * np.exp(-((s - 0.010) / 0.008) ** 2) * flanc)
    t.trait(s, NOIR, 0.005, 0.6)
    t.trait(np.where((a > 0.80) & (x < 0.28), z - 2.045, 9.0), NOIR, 0.006, 0.6)
    for b in (0.58, -0.52, -1.98):
        t.trait(np.where(flanc | bas, x - b, 9.0), NOIR, 0.004, 0.45)
    # Boulons : pourtour du toit et haut des flancs.
    for b in np.arange(-1.96, 0.25, 0.185):
        t.pose(np.where(toit, np.hypot(x - b, a - 0.83), 9.0) - 0.012, NOIR, 0.6)
        t.pose(np.where(toit, np.hypot(x - b - 0.002, a - 0.827), 9.0) - 0.007, METAL * 0.62, 0.5)
        t.pose(np.where(flanc & (x < -0.50), np.hypot(x - b, z - 1.475), 9.0) - 0.011, NOIR, 0.6)
    for b in (0.12, -1.42):
        t.trait(np.where(toit, x - b, 9.0), NOIR, 0.005, 0.55)
    # Capot : joints, attaches de caoutchouc.
    capot = (x > 0.95) & (a < 0.72) & (z > 1.10)
    t.trait(np.where(capot & (z > 1.15), x - 1.02, 9.0), NOIR, 0.006, 0.7)
    t.trait(np.where((x > 0.98) & (a > 0.44) & (a < 0.73), z - 1.07 - 0.17 * np.clip((2.10 - x) / 1.18, 0, 1), 9.0), NOIR, 0.005, 0.7)
    aile = (x > 1.0) & (a > 0.5) & (z > 1.0)
    for b in (1.12, 1.92):
        t.pose(np.where(aile & (z < 1.25), np.hypot(x - b, a - 0.93), 9.0) - 0.012, NOIR, 0.6)
    t.pose(np.where(aile & (z < 1.22) & (a > 0.76), boite(x, a, 1.24, 1.80, 0.79, 0.95, 0.03), 9.0), NOIR * 1.3, 0.55)      # antidérapant
    arr = x < -2.09
    t.trait(np.where(arr, z - 1.405, 9.0), NOIR, 0.004, 0.4)


def flanc(x, z=1.402):
    """Plan incliné du haut de la cellule, à bâbord : u vers l'arrière."""
    return face((x, 1.078, z), (-1, 0, 0), (0, -0.170, 0.665))


def cellule():
    M = dict(miroir=True)
    coque(SECTIONS, [(AV, R + 0.02, 0.53), (AR, R + 0.02, 0.53)], sortes=('caisse', 'toit'), bouts=('caisse', 'caisse'), fond=0.62, entier=True, n=10)
    coque(CAPOT, sortes=('caisse', 'toit'), bouts=('caisse', None), plan='capot', entier=True)
    for x in (AV, AR):
        aile(x, R + 0.02, 0.53, 1.055, 7, 173, 0.075, 0.040, n=14)
        for a in (7, 173):                      # le bas de caisse rentre : l'élargisseur s'y prolonge
            t = np.radians(np.linspace(a, a + (30 if a < 90 else -30), 4))
            c = np.stack([np.cos(t), 0 * t, np.sin(t)], 1)
            o = np.array((x, 0.0, R + 0.02))
            P = np.array([o + c * 0.57 + (0, y, 0) for y in (0.90, 1.035)])
            U = np.stack(np.broadcast_arrays(t[None] * 0.57, np.array([[0.0], [0.13]])), 2)
            nappe(P, U, 'aile-pied', 'aile', np.array([o + (0, 0.97, 0)] * 2), (1, 3), miroir=True)
            nappe(P - c * 0.042, U, 'aile-pied', 'aile', np.array([o + (0, 0.97, 0)] * 2), (1, 3), miroir=True)
            inverser(2)                         # et le dedans, côté roue
            k = 1 if a < 90 else -1             # dos du passage, sous le bas de caisse
            u = x + k * 0.533
            quad((u, -0.92, 0.44), (u, 0.92, 0.44), (u - k * 0.012, 0.92, 0.62), (u - k * 0.012, -0.92, 0.62), (k, 0, 0), 'passage', densite=0.25)
            for s in (1, -1):
                quad(*(o + c[0] * r + (0, s * y, 0) for r, y in ((0.518, 0.90), (0.57, 0.90), (0.57, 1.12), (0.518, 1.12))), (0, 0, -1), 'aile', (0, 0))
    # Portes : bas droit, haut incliné, glace blindée, poignée, trois charnières.
    b = face((0.52, 1.066, 0.74), (-1, 0, 0), (0, 0.018, 0.66))
    plaque(b, [(0.0, 0.0), (1.00, 0.0), (1.00, 0.645), (0.0, 0.645)], 0.026, 'caisse', plan='porte-bas', c=0.010, pas=(2, 1), **M)
    h = flanc(0.52)
    plaque(lambda p: h(np.asarray(p, float) - (0, 0, 0.035)), [(0.0, 0.015), (1.00, 0.015), (1.00, 0.640), (0.36, 0.640), (0.0, 0.32)], 0.063, 'caisse', plan='porte-haut', c=0.010, pas=(2, 1), **M)
    v = lambda p: h(np.asarray(p, float) + (0, 0, 0.026))
    plaque(v, [(0.24, 0.14), (0.86, 0.14), (0.90, 0.19), (0.90, 0.49), (0.86, 0.54), (0.44, 0.54), (0.22, 0.30), (0.20, 0.19)], 0.034, 'caisse', 'vitre', plan='vitre-porte',
           local=1, creux=(0.042, 0.020), pas=(2, 1), **M)
    g = lambda p: b(np.asarray(p, float) + (0, 0, 0.024))
    plaque(g, cadre(0.76, 0.92, 0.50, 0.57, 0.015), 0.006, 'ouie', plan='creux-poignee', c=0.002, **M)
    for s, (p, q) in des_deux(g, (0.78, 0.535, 0.004), (0.90, 0.535, 0.004)):
        anse(p, q, 0.030, (0, s, 0), 0.010, 'plastique')
    for w in (0.10, 0.48):
        for s, (p, q) in des_deux(b, (-0.015, w, 0.022), (-0.015, w + 0.10, 0.022)):
            barre(p, q, 0.020, 'caisse-acc', 6)
        plaque(b, cadre(0.0, 0.12, w + 0.01, w + 0.09, 0.012), 0.038, 'caisse-acc', plan='patte', c=0.006, **M)
    # Hublot du compartiment arrière, meurtrière dessous.
    k = flanc(-0.86)
    plaque(k, cadre(0.0, 0.46, 0.22, 0.52, 0.05), 0.040, 'caisse', 'vitre', plan='hublot', local=2, creux=(0.045, 0.022), pas=(2, 1), **M)
    for s in (1, -1):
        d = face((-0.92, s * 1.076, 1.18), (-s, 0, 0), (0, 0, 1))
        plaque(d, rond(0.080, 16), 0.004, 'caisse', 'tactique', plan='tactique', local=0, c=0.001)
        retroviseur((0.70, s * 1.02, 1.40), s, 0.26, 0.16, ((0.05, 0.12, 0.08), (0.0, 0.03, 0.10)))
        # Marchepied tubulaire sous la porte.
        anse((0.46, s * 0.99, 0.56), (-0.40, s * 0.99, 0.56), 0.17, (0, s * 0.45, -0.9), 0.016, 'plastique')
    # Outils sur le flanc droit, câble de remorquage sur le gauche.
    barre((-0.72, -1.105, 0.92), (-0.72 - 0.20, -1.105, 0.92), 0.018, 'manche', 6)
    barre((-0.60, -1.100, 1.32), (-1.62, -1.100, 1.32), 0.016, 'manche', 6, (1, 2))
    plaque(face((-0.62, -1.090, 1.32), (1, 0, 0), (0, 0, 1)), [(0, -0.05), (0.20, -0.09), (0.27, 0.0), (0.20, 0.09), (0, 0.05)], 0.014, 'arme', plan='pelle')
    tuyau([(-0.66, 1.110, 1.00), (-0.80, 1.112, 0.94), (-1.0, 1.112, 0.98), (-1.60, 1.112, 1.10), (-1.90, 1.112, 1.05), (-1.96, 1.112, 0.92)], 0.014, 'cable', 6, (1, 2), plan='cable',
          lisse=True)
    for x in (-0.80, -1.30, -1.88):
        pave(repere(), x - 0.02, x + 0.02, 1.07, 1.128, 0.99 - 0.0, 1.07, 'caisse-acc', 'caisse-acc', plan='bride')


def pare_brise():
    o, h = np.array((0.932, 0.0, 1.424)), np.array((0.290, 0.0, 2.074))
    l = float(np.linalg.norm(h - o))
    f = face(o, (0, 1, 0), h - o)
    plaque(f, [(-0.94, 0.045), (0.94, 0.045), (0.865, l - 0.05), (-0.865, l - 0.05)], 0.049, 'caisse', plan='baie', c=0.012, pas=(2, 1))
    g = lambda p: f(np.asarray(p, float) + (0, 0, 0.045))
    plaque(g, [(0.030, 0.135), (0.835, 0.135), (0.865, 0.175), (0.80, l - 0.165), (0.76, l - 0.125), (0.030, l - 0.125)], 0.040, 'caisse', 'pare-brise', plan='pare-brise', local=0,
           creux=(0.046, 0.022), pas=(2, 1), miroir=True)
    for s in (1, -1):
        barre(g((0.62, 0.090, 0.030)) * (1, s, 1), g((0.40, 0.215, 0.056)) * (1, s, 1), 0.010, 'plastique', 5)
        barre(g((0.14, 0.190, 0.040)) * (1, s, 1), g((0.66, 0.240, 0.040)) * (1, s, 1), 0.012, 'plastique', 4)
        # Yeux de levage : au pied du pare-brise et aux coins du toit.
        for o_, d in (((0.86, s * 0.985, 1.415), (0.3, 0, 1)), ((0.16, s * 0.83, 2.06), (0, 0, 1)), ((-1.94, s * 0.83, 2.06), (0, 0, 1))):
            o_ = np.array(o_)
            anse(o_ + (-0.045, 0, 0), o_ + (0.045, 0, 0), 0.085, d, 0.013, 'caisse-acc')


def avant():
    """Calandre à lames verticales, blocs optiques sur les ailes, pare-chocs, crochets."""
    f = face((2.151, 0.0, 0.64), (0, 1, 0), (0, 0, 1))
    plaque(f, [(-0.40, 0.045), (0.40, 0.045), (0.405, 0.47), (-0.405, 0.47)], 0.034, 'caisse', 'ouie', plan='calandre', creux=(0.032, 0.028), pas=(2, 1))
    for u in np.linspace(-0.325, 0.325, 9):
        poutre(f((u, 0.075, 0.016)), f((u, 0.440, 0.016)), 0.030, 0.022, 'caisse', haut=(1, 0, 0), pas=(1, 1), plan='lame')
    B = [(2.05, -1.02), (2.16, -0.98), (2.265, -0.60), (2.265, 0.60), (2.16, 0.98), (2.05, 1.02)]
    r = lambda dx, k: [(x - dx * (x > 2.1), y * k) for x, y in B]
    loft([(0.50, r(0.05, 0.98)), (0.54, B), (0.70, B), (0.72, r(0.02, 0.99))], 'pare-chocs', 'pare-chocs', 'passage', plan='pare-chocs')
    h = face((2.266, 0.0, 0.62), (0, 1, 0), (0, 0, 1))
    immatriculation(h, 0.055, 0.23)
    for s in (1, -1):
        plaque(lambda p, s=s: h(np.asarray(p, float) + (s * 0.42, 0, 0)), cadre(-0.05, 0.05, -0.065, 0.065, 0.015), 0.012, 'chassis', plan='chape')
        manille(np.array((2.262, s * 0.42, 0.62)), (1, 0, 0), 0.045)
        # Bloc optique sous sa casquette : phare, veilleuse, clignotant.
        k = face((2.096, s * 0.745, 0.895), (0, 1, 0), (0, 0, 1))
        plaque(k, cadre(-0.205, 0.205, -0.115, 0.125, 0.03), 0.050, 'caisse', 'ouie', plan='bloc-optique', local=0, creux=(0.018, 0.022), pas=(2, 1))
        en = lambda u, k=k: (lambda p: k(np.asarray(p, float) + (u, 0.005, 0.026)))
        plaque(en(-s * 0.075), rond(0.088, 18), 0.022, 'plastique', 'optique', plan='phare', local=0, c=0.005, pas=(2, 3))
        for v, c in ((0.040, 'feu-orange'), (-0.040, 'feu-blanc')):
            plaque(lambda p, v=v, k=k: k(np.asarray(p, float) + (s * 0.105, 0.005 + v, 0.026)), cadre(-0.055, 0.055, -0.032, 0.032, 0.008), 0.018, 'plastique', c, plan='av-' + c, local=0,
                   c=0.004)
    plaque(face((1.86, -0.86, 1.122), (0, 1, 0), (-1, 0, 0.08)), rond(0.068, 16), 0.008, 'plastique', 'pastille', plan='pastille', local=0, c=0.002)
    # Ouïes du compartiment moteur.
    k = face((1.42, 0.610, 1.222), (-0.98, 0.182, 0.150), (0, 0, 1))
    plaque(k, cadre(-0.24, 0.24, -0.044, 0.036, 0.012), 0.048, 'caisse', 'ouie', plan='ouies', creux=(0.012, 0.024), miroir=True)
    persiennes(lambda p: k(np.asarray(p, float) + (0, 0, 0.024)), -0.226, 0.226, -0.030, 0.022, 2, 'caisse', e=0.020, miroir=True, plan='volet')


def arriere():
    """Porte arrière et son hublot, feux, roue de secours, jerrycan, crochet."""
    f = face((-2.128, 0.0, 0.80), (0, -1, 0), (0.0, 0, 1))
    plaque(f, [(-0.52, 0.02), (0.36, 0.02), (0.36, 1.06), (0.28, 1.13), (-0.44, 1.13), (-0.52, 1.06)], 0.034, 'caisse', plan='porte-ar', c=0.012, pas=(2, 1))
    g = lambda p: f(np.asarray(p, float) + (0, 0, 0.032))
    plaque(g, cadre(-0.30, 0.14, 0.76, 1.02, 0.045), 0.036, 'caisse', 'vitre', plan='lunette', local=3, creux=(0.042, 0.020), pas=(2, 1))
    for v in (0.16, 0.92):                      # charnières, à gauche de la porte vue de derrière
        plaque(f, cadre(-0.62, -0.40, v - 0.045, v + 0.045, 0.012), 0.046, 'caisse-acc', plan='patte-ar', c=0.006)
        barre(f((-0.545, v - 0.06, 0.044)), f((-0.545, v + 0.06, 0.044)), 0.022, 'caisse-acc', 7)
    anse(g((0.26, 0.44, 0.0)), g((0.26, 0.64, 0.0)), 0.050, (-1, 0, 0), 0.012, 'plastique')
    barre(g((0.20, 0.36, 0.02)), g((0.30, 0.36, 0.02)), 0.014, 'galva', 6)
    # Roue de secours sur la porte.
    n = len(NAPPES)
    roue(0.0, 0.0, R * 0.93, L * 0.72, RJ, 1, n=28, creux=0.05, moyeu=0.02, plan='secours', rm=0.075)
    for x in NAPPES[n:]:
        if 'jante' in x.plan:
            x.pas = (4, 2)
    deplacer(n, np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]), np.array((-2.262, 0.09, 1.11 - R * 0.93 + 0.05)))
    p = repere()
    pave(p, -2.27, -2.10, -0.98, 0.98, 0.50, 0.64, 'pare-chocs', 'antiderapant', 'passage', plan='pare-chocs-ar', pas=(1, 1))
    h = face((-2.272, 0.0, 0.57), (0, -1, 0), (0, 0, 1))
    immatriculation(lambda q: h(np.asarray(q, float) + (0.36, 0, 0)), 0.050, 0.20)
    tourne((-2.27, 0.0, 0.57), (-1, 0, 0), [(0, 0.0), (0, 0.055), (0.015, 0.055), (0.02, 0.030), (0.07, 0.028), (0.07, 0.0)], 'essieu', 10, 'attelage')
    for s in (1, -1):
        manille(np.array((-2.268, s * 0.68, 0.57)), (-1, 0, 0), 0.042)
        for i, c in enumerate(('feu-orange', 'feu-rouge', 'feu-blanc')):
            k = face((-2.128, s * 0.86, 1.02 - 0.085 * i), (0, -1, 0), (0, 0, 1))
            plaque(k, rond(0.037, 12), 0.032, 'plastique', c, plan='rond-' + c, local=0, c=0.005)
    pave(p, -2.28, -2.13, -0.93, -0.55, 1.18, 1.21, 'caisse-acc', 'caisse-acc', 'caisse-acc', plan='support-jerrycan')
    jerrycan(-2.215, -0.74, 1.21)


def tourelleau():
    """Couronne, circulaire tournante, panneau ouvert dans le dos du tireur, 7,62 sur son bras."""
    o = PLACE
    tourne(o - (0, 0, 0.03), (0, 0, 1), [(0, 0.0), (0, 0.40), (0.045, 0.40), (0.06, 0.38), (0.06, 0.0)], 'toit', 24, 'couronne', (1, 2))
    p = o + (0.42, 0, 0.27)
    with piece(1):
        tourne(o + (0, 0, 0.03), (0, 0, 1), [(0, 0.0), (0, 0.365), (0.050, 0.365), (0.065, 0.345), (0.065, 0.285), (0.045, 0.28), (0.045, 0.0)], 'toit', 24, 'circulaire', (2, 2))
        for sens in (1, -1):                    # panneau : dehors et dedans
            f = face(o + (-0.345, 0.0, 0.07), (0, -1, 0), (-0.62, 0, 1))
            plaque(lambda q, f=f, sens=sens: f(np.asarray(q, float) * (sens, 1, sens)), rond(0.27, 18, 0, 0.27), 0.018, 'toit', plan='panneau', c=0.008)
        for s in (1, -1):
            barre(o + (-0.34, s * 0.10, 0.07), o + (-0.36, s * 0.10, 0.12), 0.020, 'caisse-acc', 6)
            barre(o + (0.30, s * 0.09, 0.08), p + (-0.02, s * 0.035, -0.045), 0.016, 'arme', 6)
        barre(o + (0.34, 0, 0.06), p + (-0.01, 0, -0.02), 0.028, 'arme', 7, (1, 2))
    with piece(2):
        mitrailleuse(repere(p), '7-62')
        C = rectangle(p[0] - 0.27, p[0] + 0.16, -0.028, 0.028)       # de loin, la culasse tient en un bloc
        loft([(p[2] - 0.042, C), (p[2] + 0.046, C)], 'arme', 'arme', loin=True, plan='culasse-loin')
    # Trappe fixe de l'arrière, coffre et filet roulé sur le toit.
    g = face((-1.50, 0.0, 2.085), (1, 0, 0), (0, 1, 0))
    plaque(g, cadre(-0.24, 0.24, -0.34, 0.34, 0.06), 0.045, 'toit', plan='trappe', c=0.012, pas=(2, 1))
    for v in (-0.2, 0.2):
        barre(g((0.25, v - 0.04, 0.03)), g((0.25, v + 0.04, 0.03)), 0.018, 'caisse-acc', 6)
    anse(g((-0.10, 0.0, 0.043)), g((0.02, 0.0, 0.043)), 0.035, (0, 0, 1), 0.009, 'plastique')
    for s in (1, -1):
        antenne((-1.98, s * 0.66, 2.05), 1.9 if s > 0 else 1.4)
    return [(TOURELLE, 2, 0, o), (CANON, 1, 1, p)]


def dessous():
    B = [(2.10, 0.88, 0.70), (2.02, 0.92, 0.62), (1.91, 0.92, 0.609), (0.875, 0.92, 0.52), (0.30, 0.92, 0.52), (-0.84, 0.92, 0.539), (-1.88, 0.92, 0.557),
         (-2.06, 0.92, 0.56), (-2.13, 0.87, 0.62)]
    for i in (0, 1, 3, 4, 6, 7):                # planchers, bord à bord avec les flancs
        (x1, y1, z1), (x0, y0, z0) = B[i], B[i + 1]
        quad((x0, -y0, z0), (x1, -y1, z1), (x1, y1, z1), (x0, y0, z0), (0, 0, -1), 'passage', densite=0.25)
    for x, s in ((2.06, 1), (-2.10, -1)):       # jupes derrière les pare-chocs
        quad((x, -0.92, 0.50), (x, 0.92, 0.50), (x, 0.92, 0.82), (x, -0.92, 0.82), (s, 0, 0), 'passage', densite=0.3)
    loft([(0.40, rectangle(-1.95, 2.0, -0.32, 0.32)), (0.60, rectangle(-2.08, 2.06, -0.62, 0.62))], 'passage', None, 'passage', pas=(1, 1))
    for x in (AV, AR):
        train(x, YR, R, L, RJ, n=40, rm=0.075, moyeu=0.05, creux=0.045)
        for s in (1, -1):
            h = face((x - 0.50, s * YR, 0.56), (0, -1, 0), (0.10, 0, 1))
            for k in (1, -1):
                plaque(lambda p, k=k: h(np.asarray(p, float) * (k, 1, k)), cadre(-0.15, 0.15, -0.30, 0.0, 0.02), 0.008, 'plastique', plan='bavette', c=0.002)
    tuyau([(0.2, -0.70, 0.50), (-0.3, -0.86, 0.47), (-0.75, -0.98, 0.47), (-0.85, -1.06, 0.47)], 0.032, 'echappement', 8, (1, 2), plan='echappement')


def pvp():
    dessous(); cellule(); pare_brise(); avant(); arriere()
    mobiles = tourelleau()
    P = communs(CAMO, 2810, R, L, RJ, '6072 0418', boulons=6, rb=0.115, trous=10, rm=0.075)
    c = peindre_caisse(CAMO, 2811, details, boue=(0.4, 1.25))
    P.update({'caisse': c, 'toit': c, 'caisse-acc': gris(VERT_CE * 0.80, 2821, 2.0), 'chassis': gris(CHASSIS * 1.3, 2822, 2.0), 'optique': peindre_optique(0.086),
              'ouie': gris(NOIR * 0.7, 2823, 2.0), 'vitre': peindre_glace_laterale,
              'pare-brise': peindre_pare_brise(0.64, ((0.62, -0.02),), 0.60, 0.13, volant=False), 'pastille': pastille('6', 0.068), 'tactique': tactique('R', '4'), 'manche': gris(np.array((102, 87, 66)) / 255, 2824, 2.5),
              'cable': gris(METAL * 0.52, 2825, 3.0), 'pare-chocs': peindre_sombre(NOIR * 1.7, 2826), 'antiderapant': gris(NOIR * 1.6, 2827, 3.0),
              'jerrycan': peindre_jerrycan(2828), 'echappement': gris(ROUILLE * 0.6, 2829, 3.0)})
    return P, mobiles

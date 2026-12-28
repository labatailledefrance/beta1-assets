# Griffon, VBMR 6 × 6 (E-01) : importé par terrestres.py. Versions transport de troupes (VTT), poste de commandement
# (EPC), observation d'artillerie (VOA) et mortier embarqué (MEPAC), sur le châssis de griffon.py.
import griffon
import serval
from griffon import TOIT, chassis, face, paquetage, peintres, plus, toit, vers
from roulants import *
from serval import tourelleau

# Baie du mortier, dans le toit : abscisses, demi-largeur, fond.
BAIE = (-3.10, -0.62, 0.80, 1.62)


def siege_de_toit(x, y, l=0.36, b=0.30):
    """Trappe de toit ouverte vers l'arrière, à la verticale, sur sa couronne : un tireur s'y tient."""
    f = face((x, y, TOIT + 0.002), (1, 0, 0), (0, 1, 0))
    plaque(f, cadre(-l, l, -b, b, 0.08), 0.045, 'toit', 'ouie', plan='couronne-trappe', c=0.012, creux=(0.05, 0.030))
    g = face((x - l - 0.03, y, TOIT + 0.03), (0, 1, 0), (-0.25, 0, 1.0))
    for h, sens in ((0.0, 1), (0.0, -1)):
        k = g if sens > 0 else (lambda p, g=g: g(np.asarray(p, float) * (-1, 1, -1)))
        plaque(k, cadre(-b, b, 0.02, 0.62, 0.08), 0.022, 'toit', plan=f'volet-trappe{sens}', c=0.008)
    for u in (-0.16, 0.16):
        barre(g((u, 0.02, -0.03)), g((u, 0.02, 0.04)), 0.026, 'charniere', 6)
    anse(g((-0.07, 0.40, -0.022)), g((0.07, 0.40, -0.022)), 0.035, (1, 0, 0))


def griffon_vtt():
    """Transport de troupes : tourelleau de 12,7, deux trappes de tir à l'arrière, sacs du groupe sur le toit."""
    chassis()
    toit([(-0.55, 0.48, 0.36, 0.30), (-0.55, -0.48, 0.36, 0.30)], mat=True)
    for s in (1, -1):
        siege_de_toit(-3.02, s * 0.44)
    paquetage(-2.42, -1.06, 0.90, 1)
    return peintres(2850, '6214 0562'), tourelleau((1.10, 0.0, TOIT + 0.02))


def dome_satellite(o, r=0.34):
    tourne(o, (0, 0, 1), [(0, 0.0), (0, r * 1.06), (0.05, r * 1.06), (0.07, r), (0.20, r), (0.29, r * 0.78), (0.33, 0.0)], 'dome', 24, 'radome', (1, 2), lisse=True)


def auvent(x0, x1, y, r=0.11):
    """Toile de tente roulée et sanglée, à plat au bord du toit : le poste de commandement s'y prolonge à l'arrêt."""
    z = TOIT + r + 0.03
    tourne((x0, y, z), (1, 0, 0), [(0, 0.0), (0, r * 0.8), (0.03, r), ((x1 - x0) * 0.33, r * 0.95), ((x1 - x0) * 0.66, r * 1.03), (x1 - x0 - 0.03, r), (x1 - x0, r * 0.8), (x1 - x0, 0.0)],
           'toile', 14, 'auvent', (2, 3), lisse=True)
    for x in np.linspace(x0, x1, 5)[1:4]:
        tuyau([(x, y + r * 1.06 * math.cos(b), z + r * 1.06 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 13)], 0.010, 'plastique', 4, plan='sangle')
        barre((x, y, TOIT - 0.01), (x, y, TOIT + 0.05), 0.020, 'anse', 5)


def climatiseur(x, y):
    """Bloc de climatisation renforcée et ses deux hélices."""
    pave(repere((x, y, TOIT - 0.02)), -0.46, 0.46, -0.42, 0.42, 0.0, 0.30, 'toit', 'toit', plan='clim', pas=(1, 1))
    for s in (1, -1):
        persiennes(face((x, y + s * 0.422, TOIT + 0.01), (-s, 0, 0), (0, 0, 1)), -0.36, 0.36, 0.02, 0.22, 5, 'toit', e=0.018, plan='ouie-clim')
        tourne((x + s * 0.21, y, TOIT + 0.275), (0, 0, 1), [(0, 0.0), (0, 0.185), (0.03, 0.185), (0.04, 0.165)], 'charniere', 18, 'ventilo-toit')
        plaque(face((x + s * 0.21, y, TOIT + 0.305), (1, 0, 0), (0, 1, 0)), rond(0.165, 18), 0.005, 'ouie', 'helice', plan='helice-toit', local=0, c=0.001)


def griffon_epc():
    """Poste de commandement : climatisation, liaison satellite, auvents roulés, six antennes, tourelleau de 7,62."""
    chassis()
    toit([(-0.55, 0.48, 0.36, 0.30), (-0.55, -0.48, 0.36, 0.30)], mat=True)
    climatiseur(-1.62, 0.0)
    dome_satellite(np.array((-2.72, 0.30, TOIT - 0.01)))
    pave(repere((-2.95, -0.36, TOIT - 0.02)), -0.34, 0.34, -0.26, 0.26, 0.0, 0.34, 'coffre-vert', 'coffre-vert', plan='groupe-electrogene', pas=(1, 1))
    f = face((-2.95, -0.622, TOIT + 0.15), (1, 0, 0), (0, 0, 1))
    plaque(f, cadre(-0.31, 0.31, -0.13, 0.13, 0.02), 0.014, 'coffre-vert', plan='porte-groupe', c=0.004)
    persiennes(plus(f, 0, 0, 0.012), -0.02, 0.27, -0.09, 0.09, 5, 'coffre-vert', e=0.018, plan='ouie-groupe')
    anse(f((-0.20, -0.05, 0.012)), f((-0.20, 0.05, 0.012)), 0.030, (0, -1, 0))
    persiennes(face((-3.292, -0.36, TOIT + 0.15), (0, -1, 0), (0, 0, 1)), -0.20, 0.20, -0.10, 0.10, 5, 'coffre-vert', e=0.018, plan='ouie-groupe-ar')
    f = face((-2.95, -0.36, TOIT + 0.319), (1, 0, 0), (0, 1, 0))
    plaque(f, cadre(-0.30, 0.30, -0.22, 0.22, 0.03), 0.014, 'coffre-vert', plan='capot-groupe', c=0.005)
    tourne(f((0.20, 0.12, 0.0)), (0, 0, 1), [(0, 0.0), (0, 0.045), (0.10, 0.045), (0.11, 0.055), (0.13, 0.055), (0.13, 0.034), (0.08, 0.0)], 'charniere', 12, 'echappement-groupe')
    for s in (1, -1):
        auvent(-3.40, -0.95, s * 0.98)
        antenne((0.10, s * 0.62, TOIT - 0.02), 2.7)
        antenne((-1.02, s * 0.70, TOIT - 0.02), 2.0)
    P = peintres(2860, '6214 0873')
    P.update({'toile': peindre_toile, 'dome': gris(np.array((158, 152, 128)) / 255, 2866, 1.6)})
    return P, tourelleau((1.10, 0.0, TOIT + 0.02), '7-62')


def peindre_toile(q, flou):
    t = Toile(len(q), np.array((104, 104, 78)) / 255, flou)
    t.eclat(0.22 * bruit(q * (1.6, 14, 14), 2868) + 0.06 * bruit(q * 45, 2869))
    return t.c


def griffon_voa():
    """Observation d'artillerie : mât d'optronique, radar de surveillance du sol, désignateur, tourelleau de 7,62."""
    chassis()
    toit([(-0.45, 0.48, 0.34, 0.30), (-0.45, -0.48, 0.34, 0.30)], mat=True)
    # Mât télescopique au milieu, sa tête optronique stabilisée.
    o = np.array((-1.52, 0.0, TOIT - 0.02))
    pave(repere(o), -0.30, 0.30, -0.30, 0.30, 0.0, 0.22, 'toit', 'toit', plan='pied-mat', pas=(1, 1))
    for s in (1, -1):
        for e in (1, -1):
            barre(o + (0.26 * e, 0.26 * s, 0.22), o + (0.08 * e, 0.08 * s, 0.62), 0.020, 'plastique', 6)
    tourne(o + (0, 0, 0.20), (0, 0, 1), [(0, 0.0), (0, 0.115), (0.62, 0.115), (0.63, 0.095), (1.02, 0.095), (1.03, 0.075), (1.36, 0.075), (1.36, 0.0)], 'mat', 14, 'mat-voa', (1, 3))
    h = o + (0, 0, 1.56)
    tourne(h, (0, 0, 1), [(0, 0.0), (0, 0.17), (0.05, 0.19), (0.09, 0.19), (0.10, 0.0)], 'toit', 18, 'plateau-voa', (1, 3))
    for s in (1, -1):
        plaque(face(h + (0, s * 0.235, 0.10), (-s, 0, 0), (0, 0, 1)), [(-0.11, 0.0), (0.11, 0.0), (0.09, 0.36), (-0.09, 0.36)], 0.035, 'toit', plan='fourche-voa', c=0.008)
    tourne(h + (0, -0.23, 0.30), (0, 1, 0), [(0, 0.0), (0, 0.15), (0.05, 0.205), (0.23, 0.225), (0.41, 0.205), (0.46, 0.15), (0.46, 0.0)], 'toit', 20, 'boule-voa', (2, 2), lisse=True)
    g = face(h + (0.205, 0.0, 0.30), (0, 1, 0), (0, 0, 1))
    plaque(g, cadre(-0.17, 0.17, -0.11, 0.11, 0.03), 0.045, 'plastique', 'ouie', plan='face-voa', local=0, creux=(0.012, 0.014), c=0.006)
    for u, v, r in ((-0.085, 0.015, 0.068), (0.055, 0.045, 0.042), (0.105, -0.045, 0.032)):
        plaque(plus(g, u, v, 0.030), rond(r, 14), 0.012, 'plastique', 'lentille', plan=f'lentille-voa{r}', local=0, c=0.003)
    # Radar de surveillance du sol, plat, sur son pied à l'arrière.
    o = np.array((-2.82, -0.38, TOIT - 0.02))
    tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.20), (0.05, 0.20), (0.07, 0.06), (0.50, 0.05), (0.50, 0.0)], 'plastique', 12, 'pied-radar', (1, 2))
    pave(repere(o), -0.07, 0.07, -0.34, 0.34, 0.46, 0.98, 'toit', 'toit', 'toit', plan='radar-sol', pas=(1, 1))
    plaque(face(o + (0.071, 0, 0.72), (0, 1, 0), (0, 0, 1)), cadre(-0.30, 0.30, -0.22, 0.22, 0.03), 0.018, 'plastique', 'panneau-radar', plan='panneau-radar', local=0, c=0.004)
    dome_satellite(np.array((-2.80, 0.46, TOIT - 0.01)), 0.26)
    for s in (1, -1):
        antenne((-0.92, s * 0.98, TOIT - 0.02), 2.3)
    P = peintres(2870, '6214 1129')
    P.update({'panneau-radar': serval.peindre_panneau_radar, 'dome': gris(np.array((158, 152, 128)) / 255, 2876, 1.6), 'mat': gris(NOIR * 1.6, 2877, 1.6)})
    return P, tourelleau((1.10, 0.0, TOIT + 0.02), '7-62')


def ouvrir_la_baie():
    """Ôte du toit les mailles au-dessus de la baie du mortier ; au loin, le toit reste fermé."""
    x0, x1, b, _ = BAIE
    n = 0
    for x in NAPPES:
        if x.plan == 'coque-toit':
            m = (x.P[1:] + x.P[:-1]) / 2
            c = (m[:, 1:] + m[:, :-1]) / 2
            x.trous = (c[..., 0] > x0) & (c[..., 0] < x1) & (np.abs(c[..., 1]) < b)
            n += int(x.trous.sum())
    if not n:
        raise RuntimeError('baie du mortier : toit introuvable')


def mortier():
    """Mortier de 120 mm rayé sur sa tourelle : circulaire, berceau, lien élastique, tube ; à plat dans sa baie en route."""
    o = np.array((-1.98, 0.0, 1.66))
    p = o + (-0.34, 0.0, 0.92)
    with piece(1):
        tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.66), (0.06, 0.66), (0.08, 0.60), (0.14, 0.58), (0.14, 0.0)], 'acier-mortier', 26, 'circulaire-mortier', (1, 2))
        for s in (1, -1):
            f = face(o + (-0.30, s * 0.235, 0.12), (-s, 0, 0), (0, 0, 1))
            C = [(-0.42, 0.0), (0.34, 0.0), (0.16, 0.86), (-0.08, 0.86)]
            plaque(f, C if s < 0 else [(-u, v) for u, v in C[::-1]], 0.055, 'toit', plan=f'flasque{s}', c=0.010, pas=(1, 1))
            barre(o + (0.22, s * 0.30, 0.14), o + (-0.02, s * 0.28, 0.60), 0.032, 'acier-mortier', 8, (1, 2))
        pave(repere(o), -0.62, -0.46, -0.30, 0.30, 0.12, 0.44, 'coffre-vert', 'coffre-vert', plan='conduite-tir', pas=(1, 1))
        pave(repere(o), 0.30, 0.52, -0.46, -0.22, 0.12, 0.42, 'toit', 'toit', plan='pupitre')
    with piece(2):
        q = repere(p)
        # Culasse, tube rayé et sa tulipe, frein, chargeur semi-automatique au flanc du tube.
        tourne(p + (-0.44, 0, 0), (1, 0, 0), [(0, 0.0), (0, 0.085), (0.05, 0.115), (0.30, 0.115), (0.34, 0.098), (0.95, 0.092), (1.80, 0.084), (1.81, 0.092), (1.92, 0.098), (1.95, 0.090), (1.95, 0.063), (1.70, 0.060), (1.70, 0.0)],
               'tube-mortier', 22, 'tube-mortier', (1, 2))
        pave(q, -0.18, 0.50, -0.15, 0.15, -0.19, -0.10, 'toit', 'toit', 'toit', plan='berceau-mortier', pas=(1, 1))
        for s in (1, -1):
            barre(p + (0, s * 0.10, 0), p + (0, s * 0.27, 0), 0.062, 'acier-mortier', 10, (1, 2))
            tourne(p + (-0.10, s * 0.10, -0.145), (1, 0, 0), [(0, 0.0), (0, 0.036), (0.66, 0.036), (0.67, 0.022), (0.98, 0.022), (0.98, 0.0)], 'acier-mortier', 10, 'frein-mortier', (1, 2))
        for x in (0.10, 0.62, 0.90):
            tourne(p + (x - 0.03, 0, 0), (1, 0, 0), [(0, 0.09), (0, 0.118), (0.06, 0.118), (0.06, 0.09)], 'acier-mortier', 18, 'collier-mortier')
        poutre(p + (0.12, 0.20, 0.06), p + (1.18, 0.20, 0.06), 0.09, 0.10, 'toit', plan='rail-chargeur')
        pave(q, 0.96, 1.22, 0.05, 0.25, 0.02, 0.20, 'toit', 'toit', 'toit', plan='bras-chargeur')
    return [(TOURELLE, 2, 0, o), (CANON, 1, 1, p)]


def baie_du_mortier():
    """Parois et plancher de la baie, coups en casiers, volets du toit rabattus sur les flancs."""
    x0, x1, b, z0 = BAIE
    loft([(z0, rectangle(x0, x1, -b, b)), (TOIT + 0.03, rectangle(x0, x1, -b, b))], 'dedans', None, None, plan='baie-mortier', pas=(1, 1))
    inverser(1)
    P = np.array([[(x0, -b, z0), (x1, -b, z0)], [(x0, b, z0), (x1, b, z0)]])
    nappe(P, P[..., :2] - (x0, -b), 'fond-baie', 'antiderapant', (0, 0, 1), (1, 1))
    for y0, y1 in ((-b - 0.05, -b), (b, b + 0.05)):        # hiloires
        pave(repere(), x0 - 0.05, x1 + 0.05, y0, y1, TOIT - 0.03, TOIT + 0.06, 'toit', 'toit', plan='hiloire', pas=(1, 1))
    for x in (x0 - 0.05, x1):
        pave(repere(), x, x + 0.05, -b, b, TOIT - 0.03, TOIT + 0.06, 'toit', 'toit', plan='hiloire-bout', pas=(1, 1))
    # Casiers : culots des coups de 120 en nid, de chaque côté.
    for s in (1, -1):
        for i in range(4):
            for j in range(2):
                c = np.array((x1 - 0.10 - 0.19 * i, s * (b - 0.12), z0 + 0.16 + 0.20 * j))
                tourne(c, (0, -s, 0), [(0, 0.0), (0, 0.075), (0.06, 0.078), (0.07, 0.060), (0.15, 0.052), (0.15, 0.0)], 'obus', 12, 'obus')
    # Volets : deux par bord, ouverts à plus de cent degrés, leurs vérins.
    l = (x1 - x0) / 2
    for s in (1, -1):
        for k in (0, 1):
            xm = x0 + l * (k + 0.5)
            g = face((xm, s * (b + 0.07), TOIT + 0.06), (-s, 0, 0), (0, s * 0.42, 0.90))
            for sens in (1, -1):
                h = g if sens > 0 else (lambda p, g=g: g(np.asarray(p, float) * (-1, 1, -1)))
                plaque(h, cadre(-l / 2 + 0.03, l / 2 - 0.03, 0.0, 0.76, 0.05), 0.028, 'toit', plan=f'volet-baie{sens}', c=0.010, pas=(1, 1))
            for u in (-0.30, 0.30):
                barre(g((u - 0.06, 0.0, 0.0)), g((u + 0.06, 0.0, 0.0)), 0.032, 'charniere', 8)
                poutre(g((u, 0.08, -0.030)), g((u, 0.70, -0.030)), 0.05, 0.03, 'toit', haut=(0, -s, 0), plan='nervure-volet')
            barre(g((l / 2 - 0.10, 0.46, -0.03)), (xm - s * (l / 2 - 0.10), s * (b - 0.015), TOIT + 0.05), 0.014, 'galva', 6, (1, 2))


def griffon_mepac():
    """Mortier embarqué : baie ouverte dans le toit, mortier de 120 sur tourelle ; tourelleau de 7,62 à l'avant."""
    stations = griffon.SECTIONS
    x0, x1, b, _ = BAIE
    # Deux sections de plus aux bouts de la baie, et une arête du toit à son bord.
    def section(s):
        *flancs, (ye, ze), (_, zh) = s
        return [*flancs, (ye, ze), (min(b, ye * 0.7), ze + (zh - ze) * 0.5), (0.0, zh)]
    try:
        plat = stations[-1][1]
        griffon.SECTIONS = [(x, section(s)) for x, s in [*stations, (x0, plat), (x1, plat)]]
        chassis(epaule=-3)
    finally:
        griffon.SECTIONS = stations
    ouvrir_la_baie()
    toit([], mat=False)
    baie_du_mortier()
    P = peintres(2880, '6214 1406')
    P.update({'dedans': gris(np.array((176, 178, 170)) / 255, 2886, 2.0), 'tube-mortier': peindre_tube, 'acier-mortier': gris(ACIER * 1.05, 2887, 2.2), 'obus': peindre_obus})
    m = mortier()
    n = len(NAPPES)
    t = tourelleau((1.10, 0.0, TOIT + 0.02), '7-62')
    for x in NAPPES[n:]:                        # son arme garde le site nul : elle suit la tourelle, pas le mortier
        x.piece = 3 if x.piece else 0
    return P, [*m, t[0]]


def peindre_tube(q, flou):
    x, y, z = q.T
    t = Toile(len(q), np.array((66, 70, 62)) / 255, flou)
    a = np.arctan2(z - 2.58, y)
    k = (x > -1.62) & (x < -0.95)
    t.pose(np.where(k, np.abs(np.modf(x * 14 + 40)[0] - 0.5) / 14 - 0.010, 9.0), NOIR, 0.5)         # ailettes
    t.eclat(0.10 * bruit(np.stack([x * 3, a * 3, 0 * x], 1), 2888) + 0.05 * bruit(q * 40, 2889))
    return t.c


def peindre_obus(q, flou):
    t = Toile(len(q), np.array((92, 98, 62)) / 255, flou)
    t.eclat(0.10 * bruit(q * 20, 2891))
    return t.c

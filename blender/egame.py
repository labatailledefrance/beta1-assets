# EGAME, engin du génie d'aménagement (E-01) : bouteur à quatre roues motrices, lame devant, attelage trois points
# derrière ; importé par terrestres.py. Cotes relevées sur des photographies : 6,1 m de long, 2,5 m de large, 2,9 m de haut.
from engins import *

XE = (1.385, -1.385)                    # essieux
R4, L4, RJ4 = 0.72, 0.50, 0.40


def crampons(x, y, r, l):
    """Barrettes en chevron d'un pneu agraire."""
    n = 18
    for k in range(n):
        for s in (1, -1):
            A = []
            for i, w in enumerate((0.015, 0.11, 0.20, l / 2 - 0.005)):
                a = 2 * math.pi * (k + (0.5 if s > 0 else 0.0)) / n + w * 1.5
                e, R_ = 0.026 / r, r + (0.030 if i < 3 else -0.012)
                b = r - 0.035
                A.append([((x + q * math.sin(a + d)), y + s * w, r + q * math.cos(a + d)) for q, d in ((b, -e * 1.4), (R_, -e), (R_, e), (b, e * 1.4), (b, -e * 1.4))])
            A = np.array(A)
            m = lambda a: a * 0 + a[:-1].mean(0)
            peau([m(A[0]), *A, m(A[-1])], 'crampon', 'crampon', (0, 0))


def roues():
    for x in XE:
        for c in (1, -1):
            n = len(NAPPES)
            roue(x, c * 1.0, R4 - 0.025, L4, RJ4, c, n=40, plan='roue', rm=0.15, creux=0.14, moyeu=0.16)
            crampons(x, c * 1.0, R4 - 0.030, L4)
            deplacer(n, np.eye(3), np.array((0, 0, 0.025)))
        barre((x, -0.8, R4), (x, 0.8, R4), 0.12, 'essieu', 10, (0, 0))
        tourne((x - 0.25, 0, R4), (1, 0, 0), [(0, 0.0), (0.04, 0.17), (0.17, 0.26), (0.33, 0.26), (0.46, 0.17), (0.50, 0.0)], 'essieu', 14, 'pont-engin')


def capot():
    """Capot plongeant vers l'arrière, sa grille inclinée, ses ailes et leurs boîtes."""
    S = [(0.24, 0.64, 1.10, 2.20), (0.10, 0.64, 1.10, 2.23), (-0.55, 0.66, 1.10, 2.24), (-1.05, 0.66, 1.10, 2.16), (-1.45, 0.63, 1.12, 1.98), (-1.80, 0.58, 1.14, 1.74), (-2.02, 0.53, 1.16, 1.52)]
    A = [anneau(x, 0, l, l, a, b, 7.0, 32) for x, l, a, b in S]
    m = lambda a: a * 0 + a[:-1].mean(0)
    peau([m(A[0]), *A, m(A[-1])], 'capot', 'caisse', (1, 4))
    f = face((-1.63, 0, 1.885), (0, -1, 0), (0.80, 0, 0.55))
    plaque(f, cadre(-0.42, 0.42, -0.36, 0.20, 0.03), 0.03, 'noir', plan='cadre-grille', pas=(2, 1))
    persiennes(lambda p: f(np.asarray(p, float) + (0, 0, 0.030)), -0.38, 0.38, -0.32, 0.16, 12, 'noir', e=0.016, plan='grille-egame')
    for s in (1, -1):
        g = face((-0.42, s * 0.668, 1.74), (-s, 0, 0), (0, 0, 1))
        persiennes(g, -0.10, 0.10, -0.32, 0.26, 10, 'noir', e=0.016, plan='ouie-capot')
        garde_boue(XE[1], R4, R4 + 0.17, 12, 158, s, 0.52, 1.27, 'noir', joue=0.10)
        garde_boue(XE[0], R4, R4 + 0.11, 40, 172, s, 0.66, 1.25, 'noir', joue=0.07)
        caisson(-1.62, -0.98, *sorted((s * 0.70, s * 1.12)), 1.60, 1.90, 'noir', plan='boite-aile')
        anse((-1.44, s * 1.12, 1.82), (-1.16, s * 1.12, 1.82), 0.05, (0, s, 0), 0.012, 'noir')
        for x in (-1.52, -1.08):
            caisson(x - 0.03, x + 0.03, *sorted((s * 1.115, s * 1.135)), 1.70, 1.78, 'galva', plan='loquet', pas=(0, 0))
        b = face((-2.02, s * 1.02, 1.62), (0, -1, 0), (0, 0, 1))
        caisson(-2.02, -1.94, *sorted((s * 0.90, s * 1.16)), 1.52, 1.72, 'noir', plan='support-feu')
        for u, c in ((-0.06, 'feu-rouge'), (0.06, 'feu-orange')):
            feu(lambda p, u=u, b=b: b(np.asarray(p, float) + (u, 0, 0)), cadre(-0.05, 0.05, -0.06, 0.06, 0.01), c, miroir=False)
    tourne((-0.98, 0.20, 2.14), (0, 0, 1), [(0, 0.0), (0, 0.10), (0.14, 0.10), (0.16, 0.19), (0.27, 0.20), (0.31, 0.15), (0.33, 0.0)], 'noir', 18, 'filtre-air', (1, 3))
    tuyau([(-1.35, -0.30, 1.96), (-1.35, -0.30, 2.14), (-1.42, -0.30, 2.24), (-1.60, -0.30, 2.34)], 0.065, 'echappement', 10, plan='echappement-egame')


def poste():
    cabine_vitree(0.20, 1.56, -0.66, 0.66, 1.24, 1.86, 2.74, 'neuve', 0.15, 'noir', 'caisse', 0, 0.075, 0.04, 'caisse')
    for s in (1, -1):
        d = face((0.86, s * 0.662, 1.30), (-s, 0, 0), (0, 0, 1))
        plaque(d, cadre(-0.42, 0.42, 0.0, 0.52, 0.04), 0.018, 'caisse', plan='porte-egame', pas=(2, 1))
        plaque(lambda p, d=d: d(np.asarray(p, float) + (s * 0.02, 0.32, 0.018)), rond(0.085, 18), 0.003, 'cocarde', 'cocarde', plan='cocarde-porte', local=0, c=0.001)
        retroviseur((1.44, s * 0.68, 2.50), s, 0.30, 0.17, ((0.14, 0.22, 0.03),))
        caisson(1.50, 1.60, *sorted((s * 0.74, s * 1.00)), 1.56, 1.74, 'noir', plan='boite-phare')          # phares sur leur console
        poutre((1.50, s * 0.60, 1.62), (1.54, s * 0.80, 1.62), 0.04, 0.05, 'noir', plan='console-phare')
        plaque(face((1.60, s * 0.87, 1.65), (0, 1, 0), (0, 0, 1)), cadre(-0.10, 0.10, -0.07, 0.07, 0.02), 0.012, 'plastique', 'feu-blanc', plan='phare-engin', local=0, c=0.003)
        # Coffre entre les roues, marches, réservoir.
        loft([(0.46, rectangle(-0.42, 0.42, *sorted((s * 0.46, s * 1.00)))), (0.66, rectangle(-0.60, 0.60, *sorted((s * 0.46, s * 1.12)))), (1.22, rectangle(-0.60, 0.60, *sorted((s * 0.46, s * 1.12))))],
             'caisse', 'caillebotis', 'noir', plan='coffre-egame', pas=(1, 1))
        g = face((0, s * 1.122, 0.94), (-s, 0, 0), (0, 0, 1))
        plaque(g, cadre(-0.52, 0.16, -0.22, 0.22, 0.02), 0.014, 'caisse', plan='porte-coffre', pas=(2, 1))
        plaque(g, cadre(0.22, 0.54, -0.22, 0.22, 0.02), 0.014, 'caisse', plan='porte-coffre-2', pas=(0, 0))
        for u in (-0.44, 0.08, 0.38):
            plaque(lambda p, u=u: g(np.asarray(p, float) + (u, 0.14, 0.014)), cadre(-0.035, 0.035, -0.02, 0.02), 0.016, 'noir', plan='loquet-coffre', c=0.004)
        anse((0.50, s * 1.12, 1.18), (0.50, s * 1.12, 0.72), 0.06, (0, s, 0), 0.012, 'noir')
        tuyau([(0.18, s * 0.72, 1.24), (0.18, s * 0.72, 2.05)], 0.014, 'noir', 6, plan='main-courante')
    for y in (-0.42, 0.42):                     # essuie-glace
        barre((1.50, y, 2.02), (1.45, y * 0.35, 2.40), 0.008, 'noir', 5)
    antenne((0.34, -0.50, 2.84), 1.8)


def lame():
    """Lame orientable, son cadre et ses vérins, relevée pour la route."""
    caisson(-2.10, 1.95, -0.40, 0.40, 0.58, 1.16, 'noir', plan='chassis-egame')
    caisson(1.90, 2.12, -0.56, 0.56, 0.52, 1.30, 'noir', plan='tablier')
    b = lambda C: arrondir([(x + 0.30, z + 0.34) for x, z in C], 15)
    av = b([(2.98, 0.015), (2.78, 0.13), (2.69, 0.32), (2.665, 0.54), (2.70, 0.76), (2.79, 0.94), (2.93, 1.05)])
    ar = b([(2.92, 0.0), (2.71, 0.115), (2.62, 0.315), (2.595, 0.54), (2.63, 0.77), (2.73, 0.965), (2.89, 1.09)])
    profil(av, ar, -1.27, 1.27, 'lame', 'lame-egame', 7, (3, 3))
    tole([(3.285, 0.34), (3.33, 0.34), (3.145, 0.53), (3.10, 0.51)], -1.29, 1.29, 'dent', 'couteau')
    for s in (1, -1):
        tole([(2.94, 0.36), (3.34, 0.35), (3.29, 0.72), (3.25, 1.34), (3.02, 1.36), (2.89, 1.02), (2.87, 0.72)], *sorted((s * 1.255, s * 1.29)), 'lame', 'joue-lame')
        poutre((2.02, s * 0.46, 0.68), (2.86, s * 0.40, 0.78), 0.12, 0.20, 'noir', plan='bras-lame')
        axe(2.05, 0.68, s * 0.46, 0.20, 0.085)
        verin((2.02, s * 0.26, 1.24), (2.78, s * 0.26, 0.96), 0.055, 0.6, 'noir')
        verin((2.10, s * 0.50, 0.92), (2.86, s * 0.98, 0.90), 0.048, 0.6, 'noir')
        for z in (0.62, 1.10):
            caisson(2.86, 2.95, *sorted((s * 0.08, s * 1.20)), z - 0.05, z + 0.05, 'lame', plan='raidisseur-lame')
        tuyau([(2.08, s * 0.16, 1.18), (2.32, s * 0.18, 1.34), (2.60, s * 0.20, 1.22), (2.76, s * 0.20, 1.04)], 0.016, 'plastique', 6, plan='flexible')
    tourne((2.72, 0, 0.62), (0, 0, 1), [(0, 0.0), (0, 0.20), (0.06, 0.24), (0.42, 0.24), (0.48, 0.18), (0.48, 0.0)], 'noir', 18, 'pivot-lame', (1, 3))
    caisson(2.72, 2.90, -0.24, 0.24, 0.66, 1.06, 'noir', plan='tete-lame')


def attelage():
    """Attelage trois points et prise de force, plaque d'immatriculation."""
    caisson(-2.36, -2.05, -0.58, 0.58, 0.56, 1.10, 'noir', plan='support-attelage')
    for s in (1, -1):
        tole([(-2.05, 0.60), (-2.05, 1.52), (-2.18, 1.72), (-2.42, 1.72), (-2.50, 1.50), (-2.40, 1.00), (-2.42, 0.60)], *sorted((s * 0.42, s * 0.50)), 'noir', 'flasque-attelage')
        tole([(-2.30 + 0.105 * math.sin(a), 1.76 + 0.115 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]], *sorted((s * 0.44, s * 0.48)), 'jaune', 'oreille-levage')
        barre((-2.30, s * 0.435, 1.80), (-2.30, s * 0.485, 1.80), 0.045, 'noir', 12, (0, 0))
        poutre((-2.34, s * 0.50, 0.66), (-2.98, s * 0.44, 0.58), 0.06, 0.12, 'noir', plan='bras-attelage')
        tourne((-3.00, s * 0.44 - 0.05, 0.58), (0, 1, 0), [(0, 0.03), (0, 0.075), (0.10, 0.075), (0.10, 0.03)], 'galva', 14, 'rotule')
        verin((-2.40, s * 0.46, 1.50), (-2.72, s * 0.46, 0.66), 0.045, 0.6, 'noir')
        manille((-2.40, s * 0.24, 0.80), (-1, 0, 0), 0.05)
    poutre((-2.36, 0, 1.18), (-2.86, 0, 1.02), 0.05, 0.06, 'galva', plan='bielle-troisieme')
    barre((-2.36, 0, 0.78), (-2.52, 0, 0.78), 0.035, 'galva', 10)
    f = face((-2.52, 0.0, 1.40), (0, -1, 0), (0, 0, 1))
    poutre((-2.44, -0.46, 1.40), (-2.44, 0.46, 1.40), 0.03, 0.05, 'noir', plan='traverse-plaque')
    immatriculation(lambda p: f(np.asarray(p, float) + (0.0, 0.0, -0.06)), 0.05, 0.225)


def details(t, q, flou):
    x, y, z = q.T
    cote = np.abs(y) > 0.60
    t.trait(np.where(cote & (x < 0.2), x + 0.95, 9.0), NOIR, 0.005, 0.6)
    t.trait(np.where((np.abs(y) < 0.62) & (z > 1.9), np.abs(y) - 0.34, 9.0), NOIR, 0.004, 0.45)


def cocarde(q, flou):
    """Pastille tricolore des engins de l'armée de Terre."""
    u, v, _ = q.T
    t = Toile(len(q), BLANC_FR, flou)
    for x0, x1, c in ((-0.048, -0.016, (38, 62, 128)), (0.016, 0.048, (176, 34, 38))):
        t.pose(boite(u, v, x0, x1, -0.042, 0.042), np.array(c) / 255)
    return t.c


def egame():
    roues(); capot(); poste(); lame(); attelage()
    g = 7100
    noir = lambda k, c=1.0: vieux(SOMBRE * c, 'neuve', g + k, None, 0.7)
    P = communs(centre_europe, g, R4, L4, RJ4, '6094 0054', jante=SOMBRE, rm=0.15, rb=0.22, boulons=12)
    P.update({
        'caisse': peindre_caisse(centre_europe, g + 1, details, boue=(0.5, 1.5)), 'noir': noir(2), 'cadre': noir(3, 0.8), 'bras': noir(4), 'lame': noir(5, 0.9),
        'dent': gris(np.array((0.46, 0.46, 0.45)), g + 6, 2.0), 'chrome': gris(np.array((0.76, 0.77, 0.78)), g + 7), 'verre': peindre_verre('neuve', g + 8), 'cocarde': cocarde,
        'jaune': gris(JAUNE, g + 9, 1.6), 'echappement': gris(ROUILLE * 0.6, g + 10, 3.0), 'crampon': gris(PNEU * 1.15, g + 11, 2.5), 'caillebotis': sortes_communes('neuve', g)['caillebotis'],
        'ouie': gris(NOIR * 0.7, g + 12, 2.0), 'cuir': noir(13),
    })
    return P, []

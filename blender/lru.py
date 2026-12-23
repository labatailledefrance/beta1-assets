# LRU, lance-roquettes unitaire (E-01) : importé par terrestres.py. Cotes publiques : 6,97 m de long, 2,97 m de
# large, 2,59 m de haut ; le reste relevé sur des photographies. Le lanceur tourne sur sa tourelle et se pointe
# en site : deux pièces mobiles. Deux conteneurs de six roquettes, bouches vers l'avant au repos.
from roulants import *

GALETS = [2.10, 1.24, 0.38, -0.48, -1.34, -2.20]        # abscisses des galets de roulement
RG, EP = 0.300, 0.052
YC, LC = 1.200, 0.535                                   # chenille : milieu, largeur
BARBOTIN, POULIE = (2.92, 0.70, 0.255), (-3.00, 0.60, 0.235)
TETE = np.array((-1.45, 0.0, 1.17))                     # axe de la tourelle
SITE = np.array((-3.02, 0.0, 1.42))                     # axe de pointage
TEINTE = TERRE_DE_FRANCE * np.array((0.96, 0.95, 0.94))


def galet(x, z, r, dents=False):
    """Galet double à bandage de caoutchouc, ou barbotin denté."""
    for c in (1, -1):
        for y in (YC - 0.155, YC + 0.155):
            o, d = (x, c * y, z), (0, c, 0)
            h = 0.075
            if dents:
                tourne(o, d, [(-0.03, 0.10), (-0.03, r + 0.035), (0.03, r + 0.035), (0.03, 0.16), (0.055, 0.14), (0.055, 0.0)], 'barbotin', 26,
                       'barbotin', (2, 2), peint=True, creneaux={1: r - 0.025, 2: r - 0.025})
            else:
                tourne(o, d, [(-h, 0.05), (-h, r - 0.012), (-h * 0.8, r), (h * 0.8, r), (h, r - 0.012), (h, r - 0.055), (h - 0.035, r - 0.075),
                              (h - 0.045, 0.115), (h - 0.01, 0.085), (h + 0.012, 0.070), (h + 0.012, 0.0)], 'galet', 20, f'galet-{r}', (3, 4), peint=True)
        barre((x, c * 0.90, z), (x, c * (YC + 0.13), z), 0.05, 'essieu', 8)


def peindre_galet(q, flou):
    h, r, a = q.T
    t = Toile(len(q), TEINTE * 0.80, flou)
    p = np.stack([np.cos(a) * r, np.sin(a) * r, h], 1)
    t.pose(0.245 - r, PNEU * 0.95)
    t.trait(r - 0.238, NOIR, 0.006, 0.8)
    e = np.abs((a * 8 / (2 * math.pi)) % 1 - 0.5) * 2 * math.pi / 8 * r
    d = np.hypot(r - 0.145, e)
    t.pose(d - 0.016, TEINTE * 0.4); t.pose(d - 0.010, TEINTE * 1.05)
    t.trait(r - 0.09, NOIR, 0.006, 0.7)
    k = 0.45 + 0.6 * bruit(p * 7, 2411) + 0.3 * bruit(p * 26, 2412)
    t.c += (BOUE.astype(np.float32) * 0.72 - t.c) * np.clip(k * 0.6, 0, 0.65)[:, None].astype(np.float32)
    return t.c


def caisse():
    chenille([(x, RG + EP, RG) for x in GALETS] + [BARBOTIN, POULIE], YC, LC, 86, ep=EP, loin=12)
    for x in GALETS:
        galet(x, RG + EP, RG)
    galet(*BARBOTIN, dents=True)
    galet(POULIE[0], POULIE[1], POULIE[2])
    for x in (1.65, 0.0, -1.65):                        # rouleaux porteurs
        for c in (1, -1):
            tourne((x, c * (YC - 0.10), 0.84), (0, c, 0), [(0, 0.0), (0, 0.085), (0.08, 0.085), (0.08, 0.0)], 'essieu', 12, 'rouleau')
    # Bas de caisse à proue relevée, puis la plage et ses garde-boue.
    loft([(0.43, rectangle(-3.05, 2.70, -0.90, 0.90)), (0.72, rectangle(-3.30, 3.18, -0.92, 0.92)), (1.02, rectangle(-3.38, 3.36, -0.92, 0.92))],
         'caisse', None, 'passage', plan='bas-caisse')
    plage = [(-3.44, -1.48), (3.20, -1.48), (3.44, -1.30), (3.44, 1.30), (3.20, 1.48), (-3.44, 1.48)]
    loft([(1.00, plage), (1.12, plage)], 'caisse', 'caisse', 'passage', plan='plage')
    for s in (1, -1):
        for x, k in ((3.32, 1), (-3.44, -1)):           # bavettes
            f = face((x, s * YC, 1.02), (0, k, 0), (0.10 * k, 0, -1))
            C = [(-0.27, 0.0), (0.27, 0.0), (0.25, 0.34), (-0.25, 0.34)]
            plaque(f, C[::-1], 0.018, 'plastique', plan='bavette', pas=(2, 1))
            plaque(lambda p, f=f: f(np.asarray(p, float) * (-1, 1, -1)), C[::-1], 0.012, 'plastique', plan='bavette')
    # Boudin de proue, anneaux de remorquage.
    tuyau([(3.46, y, 1.03) for y in np.linspace(-1.28, 1.28, 7)], 0.055, 'plastique', 8, plan='boudin', pas=(2, 2))
    for s in (1, -1):
        manille(np.array((3.24, s * 0.62, 0.86)), (1, 0, 0), 0.055)
        manille(np.array((-3.36, s * 0.62, 0.86)), (-1, 0, 0), 0.055)
        g = face((-3.445, s * 1.32, 1.06), (0, -1, 0), (0, 0, 1))
        for u, c in ((-0.10, 'feu-rouge'), (0.0, 'feu-orange'), (0.10, 'feu-rouge')):
            plaque(lambda p, u=u: g(np.asarray(p, float) + (u, 0, 0)), rond(0.038, 10), 0.03, 'plastique', c, plan='rond-' + c, local=0, c=0.005)
    f = face((3.27, 0.0, 0.80), (0, 1, 0), (0.16, 0, 0.30))
    immatriculation(lambda p: f(np.asarray(p, float) + (0.0, 0.10, 0.02)), 0.05, 0.225)


def cabine():
    y1, y2 = 1.34, 1.27
    L = [(1.12, [(1.28, -y1), (3.30, -y1), (3.30, y1), (1.28, y1)]), (1.66, [(1.28, -y1), (3.40, -y1), (3.40, y1), (1.28, y1)]),
         (2.46, [(1.28, -y2), (2.66, -y2), (2.66, y2), (1.28, y2)]), (2.53, [(1.34, -y2 + 0.08), (2.56, -y2 + 0.08), (2.56, y2 - 0.08), (1.34, y2 - 0.08)])]
    loft(L, 'caisse', 'caisse', plan='cabine')
    # Volets blindés à lames devant les trois glaces, dans leur encadrement.
    f = face((3.402, 0.0, 1.66), (0, 1, 0), (-0.74, 0, 0.80))
    plaque(f, [(-1.31, 0.03), (1.31, 0.03), (1.22, 1.06), (-1.22, 1.06)], 0.03, 'caisse', plan='encadrement', pas=(2, 1))
    g = lambda p: f(np.asarray(p, float) + (0, 0, 0.028))
    for i, u in enumerate((-0.80, 0.0, 0.80)):
        l = 0.375
        plaque(g, cadre(u - l, u + l, 0.15, 0.98, 0.02), 0.028, 'caisse', 'vitre', plan='glace', local=i, creux=(0.03, 0.02))
        n = 7
        for k in range(n):                              # lames
            v = 0.19 + k * 0.115
            P = [[g((u - l + 0.02, v + a, h)), g((u + l - 0.02, v + a, h))] for a, h in ((0.0, 0.035), (0.085, 0.095), (0.098, 0.085), (0.014, 0.026))]
            nappe(P, [[(x, w) for x in (0, 2 * l)] for w in (0.0, 0.09, 0.105, 0.19)], 'lame', 'lame', np.array([g((u, v + 0.049, 0.060))] * 4), (0, 0))
        for s in (-1, 1):
            barre(g((u + s * (l - 0.02), 0.14, 0.055)), g((u + s * (l - 0.02), 0.99, 0.055)), 0.018, 'lame', 5)
    # Optiques encastrées, pastille, poignées, barre de proue.
    a = face((3.302, 0.0, 1.12), (0, 1, 0), (0.10, 0, 0.54))
    for s in (1, -1):
        b = lambda p, s=s: a(np.asarray(p, float) + (s * 0.98, 0.33, 0.0))
        plaque(b, cadre(-0.25, 0.25, -0.12, 0.12, 0.03), 0.05, 'caisse', 'ouie', plan='boite-optique', creux=(0.018, 0.03), local=0)
        for u, r, c in ((0.13 * s, 0.075, 'optique'), (-0.03 * s, 0.075, 'optique'), (-0.17 * s, 0.05, 'feu-orange')):
            tourne(b((u, 0, 0.0)), a((0, 0, 1)) - a((0, 0, 0)), [(0, r), (0.055, r * 1.04), (0.062, r)], 'plastique', 12, 'cuve')
            plaque(lambda p, u=u: b(np.asarray(p, float) + (u, 0, 0.035)), rond(r, 12), 0.01, 'plastique', c, c=0.002, plan=f'phare-{c}', local=0)
        anse(a((s * 0.42, 0.18, 0.0)), a((s * 0.42, 0.40, 0.0)), 0.05, (1, 0, 0), 0.012)
    plaque(lambda p: a(np.asarray(p, float) + (-0.52, 0.32, 0)), rond(0.085, 16), 0.006, 'plastique', 'pastille', plan='pastille', local=0, c=0.002)
    # Portes : panneau, vitre, charnières, marchepied, rétroviseurs.
    d = face((2.62, 1.337, 1.16), (-1, 0, 0), (0, 0.0, 1))
    plaque(d, [(0.0, 0.0), (1.02, 0.0), (1.02, 0.49), (0.0, 0.49)], 0.035, 'caisse', plan='porte-bas', miroir=True, pas=(2, 1))
    h = face((2.62, 1.338, 1.662), (-1, 0, 0), (0, -0.07, 0.80))
    plaque(h, [(0.0, 0.0), (1.02, 0.0), (1.02, 0.74), (0.20, 0.74), (0.0, 0.52)], 0.035, 'caisse', plan='porte-haut', miroir=True, pas=(2, 1))
    k = lambda p: h(np.asarray(p, float) + (0, 0, 0.033))
    plaque(k, cadre(0.20, 0.66, 0.16, 0.52, 0.05), 0.035, 'caisse', 'vitre', plan='vitre-porte', local=4, creux=(0.045, 0.02), miroir=True)
    for s in (1, -1):
        m = np.array((1, s, 1))
        for q, v in ((d, 0.12), (d, 0.38), (h, 0.10), (h, 0.60)):
            barre(q((1.03, v - 0.05, 0.03)) * m, q((1.03, v + 0.05, 0.03)) * m, 0.024, 'lame', 6)
        anse(d((0.10, 0.36, 0.03)) * m, d((0.26, 0.36, 0.03)) * m, 0.05, (0, s, 0), 0.011)
        anse(h((1.16, 0.10, 0.0)) * m, h((1.16, 0.68, 0.0)) * m, 0.08, (0, s, 0), 0.013)
        retroviseur((3.02, s * 1.30, 1.78), s, 0.30, 0.17, ((0.08, 0.17, 0.12), (0.0, 0.02, 0.10)))
        antenne((1.42, s * 1.12, 2.50), 2.2)
    # Toit : trappe circulaire et mitrailleuse, climatiseur, filtre NRBC.
    t = face((0, 0, 2.53), (1, 0, 0), (0, 1, 0))
    plaque(t, rond(0.34, 18, 1.98, -0.45), 0.07, 'caisse', plan='trappe', pas=(2, 2))
    plaque(t, cadre(1.42, 1.90, 0.10, 0.98, 0.05), 0.16, 'caisse', plan='clim', c=0.02, pas=(2, 1))
    persiennes(face((1.905, 0.54, 2.54), (0, 1, 0), (0, 0, 1)), -0.36, 0.36, 0.03, 0.13, 4, 'caisse', e=0.015, plan='ouie-clim')
    barre((2.30, -0.45, 2.55), (2.30, -0.45, 2.78), 0.03, 'arme', 8)
    mitrailleuse(repere((2.32, -0.45, 2.82)), '7-62')
    # Bloc hydraulique derrière la cabine.
    pave(repere(), 0.72, 1.28, -1.20, 1.20, 1.12, 1.98, 'caisse', 'caisse', plan='bloc', pas=(1, 1))
    for s in (1, -1):
        g = face((1.00, s * 1.202, 1.55), (-s, 0, 0), (0, 0, 1))
        persiennes(g, -0.20, 0.20, -0.30, 0.30, 8, 'caisse', e=0.02, plan=f'ouie-bloc')
        tuyau([(1.12, s * 1.27, 1.14), (1.12, s * 1.27, 1.60), (1.05, s * 1.22, 1.86), (0.86, s * 1.10, 2.02)], 0.022, 'plastique', 6, plan='tube-plastique')
        tourne((0.95, s * 0.55, 1.98), (0, 0, 1), [(0, 0.0), (0, 0.16), (0.10, 0.16), (0.13, 0.13), (0.13, 0.0)], 'caisse', 14, 'champignon')
    tuyau([(0.90, 0.0, 1.95), (0.90, 0.0, 2.10), (0.82, -0.05, 2.17), (0.70, -0.10, 2.18)], 0.06, 'echappement', 9, plan='echappement')


def lanceur():
    """Berceau tournant (pièce 1) et caisson des roquettes (pièce 2)."""
    with piece(1):
        tourne(TETE - (0, 0, 0.05), (0, 0, 1), [(0, 0.0), (0, 1.02), (0.10, 1.02), (0.12, 0.98), (0.12, 0.0)], 'caisse', 28, 'couronne', (2, 4))
        loft([(1.22, rectangle(-3.28, 0.40, -1.16, 1.16)), (1.36, rectangle(-3.28, 0.32, -1.16, 1.16))], 'caisse', 'caisse', 'passage', plan='sole')
        for s in (1, -1):
            f = face((-3.02, s * 1.165, 1.30), (-s, 0, 0), (0, 0, 1))
            plaque(f, [(-0.24, -0.06), (0.24, -0.06), (0.12, 0.24), (-0.12, 0.24)], 0.05, 'caisse', plan='chape')
            barre((-1.20, s * 0.62, 1.36), (-0.35, s * 0.62, 1.50), 0.075, 'verin', 10)
            barre((-0.35, s * 0.62, 1.50), (0.02, s * 0.62, 1.56), 0.048, 'galva', 10)
    with piece(2):
        x0, x1, y, z0, z1 = -3.32, 0.66, 1.44, 1.42, 2.585
        # Flancs : plaques pleines au bas avant coupé en biais, comme la face inférieure.
        C = [(0.10, 0.0), (3.40, 0.0), (3.98, 0.52), (3.98, 1.165), (0.0, 1.165), (0.0, 0.10)]
        for s in (1, -1):
            f = face((x0, s * (y - 0.05), z0), (1, 0, 0), (0, 0, 1))
            g = (lambda p, s=s: f(np.asarray(p, float) * (1, 1, -s)))
            plaque_flanc(g, C, 0.05, s)
        nappe([[(x0, -y, z1), (x1, -y, z1)], [(x0, y, z1), (x1, y, z1)]], [[(0, 0), (3.98, 0)], [(0, 2.88), (3.98, 2.88)]], 'dessus', 'caisson',
              (0, 0, 1), (1, 1))
        P = np.array([[(x, -y, z), (x, y, z)] for x, z in ((x0, z0 + 0.10), (x0 + 0.10, z0), (x0 + 3.40, z0), (x1, z0 + 0.52))])
        nappe(P, [[(v, 0), (v, 2.88)] for v in (0, 0.14, 3.44, 4.2)], 'dessous', 'passage', (0.2, 0, -1), (1, 1))
        # Bouches : cadre avant et arrière, deux conteneurs de six tubes en retrait.
        for sens, x in ((1, x1), (-1, x0)):
            f = face((x, 0.0, z0), (0, sens, 0), (0, 0, 1))
            b, h = (0.52, 1.165) if sens > 0 else (0.10, 1.165)
            for a0, a1, c0, c1 in ((-y, y, h - 0.14, h), (-y, y, b, b + 0.07), (-y, -y + 0.16, b + 0.07, h - 0.14), (y - 0.16, y, b + 0.07, h - 0.14),
                                   (-0.17, 0.17, b + 0.07, h - 0.14)):
                plaque(lambda p: f(np.asarray(p, float) + (0, 0, -0.10)), cadre(a0, a1, c0, c1), 0.10, 'caisson', plan=plan_neuf('montant'), c=0.01, pas=(2, 1))
            for s in (1, -1):
                m = s * (0.17 + (y - 0.33) / 2)
                v0, v1 = (b + 0.075, h - 0.145)
                q = lambda p, m=m: f(np.asarray(p, float) + (m, (v0 + v1) / 2, -0.12))
                plaque(q, cadre(-(y - 0.33) / 2, (y - 0.33) / 2, -(v1 - v0) / 2, (v1 - v0) / 2), 0.015, 'conteneur', plan=f'fond{sens}', c=0.002, pas=(2, 1))
                r = min(0.158, (v1 - v0) / 4.3)
                for i in (-1, 0, 1):
                    for j in (-1, 1):
                        o = q((i * r * 2.16, j * r * 1.06, 0.01))
                        tourne(o, (sens, 0, 0), [(0, r), (0.055, r), (0.062, r * 0.93), (0.046, r * 0.90), (0.046, 0.0)], 'tube', 16, f'tube{sens}', (0, 0), peint=True)
        # Palans repliés au-dessus des bouches, élingues, fil d'Ariane de levage.
        for s in (1, -1):
            pave(repere(), 0.10, 0.78, s * 0.72 - 0.10, s * 0.72 + 0.10, z1 - 0.015, z1 + 0.085, 'caisson', 'caisson', plan='palan', pas=(1, 1))
            tourne((0.70, s * 0.72 - 0.06, z1 + 0.02), (0, 1, 0), [(0, 0.0), (0, 0.075), (0.12, 0.075), (0.12, 0.0)], 'plastique', 10, 'poulie')
            for x in (-2.6, -1.3, 0.0):
                anse((x, s * 1.30, z1), (x + 0.16, s * 1.30, z1), 0.04, (0, 0, 1), 0.010)
    return [(TOURELLE, 2, 0, TETE), (CANON, 1, 1, SITE)]


def plaque_flanc(g, C, e, s):
    """Flanc du caisson : contour non rectangulaire, peint au point du modèle, avec son chant."""
    C = np.asarray(C, float)
    K = np.concatenate([C, C[:1]])
    t = cumul(np.linalg.norm(np.diff(K, axis=0), axis=1))
    P = np.stack([np.concatenate([K, np.full((len(K), 1), h)], 1) for h in (0.0, e)])
    m = C.mean(0)
    nappe(g(P), np.stack(np.broadcast_arrays(t[None], np.array([[0.0], [e]])), 2), 'chant-flanc', 'caisson',
          np.array([g((*m, 0.0)), g((*m, 0.0))]), (1, 1))
    A = np.stack([np.concatenate([np.repeat([m], len(K), 0), np.full((len(K), 1), e)], 1), P[1]])
    nappe(g(A), A[..., :2], f'flanc-caisson{s}', 'caisson', (0, s, 0), (1, 1))


def details(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    cab = (x > 1.28) & (z > 1.13)
    g = np.array((62, 74, 80)) / 255
    t.trait(np.where((z > 1.0) & (z < 1.13) & (a > 1.45), np.abs((x + 3.3) % 0.82 - 0.41), 9.0), NOIR, 0.005, 0.5)
    t.trait(np.where(cab & (a > 1.2), x - 1.36, 9.0), NOIR, 0.004, 0.5)
    plage = (np.abs(z - 1.12) < 0.004)
    t.eclat(np.where(plage, 0.10 * np.sign(np.sin(x * 160) * np.sin(y * 160)), 0.0))


def caisson(t, q, flou):
    """Caisson des roquettes : panneaux rivetés, noir de tir vers les bouches, nom de baptême."""
    x, y, z = q.T
    cote, haut = np.abs(y) > 1.40, z > 2.58
    for a in (-2.55, -1.75, -0.95, -0.15):
        t.trait(np.where(cote | haut, x - a, 9.0), NOIR, 0.004, 0.40)
    for a in np.arange(-3.24, 0.62, 0.133):
        for b in (1.50, 2.52):
            t.pose(np.where(cote, np.hypot(x - a, z - b), 9.0) - 0.0075, NOIR, 0.45)
        t.pose(np.where(haut, np.hypot(x - a, np.abs(y) - 1.36), 9.0) - 0.0075, NOIR, 0.45)
    t.trait(np.where(haut, np.abs(y) - 0.30, 9.0), NOIR, 0.005, 0.45)
    k = np.clip((x - 0.05) / 0.6, 0, 1) * (0.5 + 0.5 * bruit(q * 5, 2421))
    t.eclat(-0.45 * np.clip(k, 0, 1))
    # Le texte se lit dans le bon sens des deux côtés.
    for s in (1, -1):
        ecrire(t, 'WAGRAM - 1809', 0.085, -s * (x + 1.15), z, -0.42, 1.80, BLANC_FR * 0.92, ou=(cote & (np.sign(y) == s)).astype(float), flou=flou / 2)
        for i in range(5):
            t.pose(np.where(cote & (np.sign(y) == s), poly(x + 2.2 + i * 0.09, z - 2.30, [(0, 0), (0.022, 0), (0.05, 0.11), (0.028, 0.11)]), 9.0),
                   BLANC_FR * 0.9)


def peindre_tube(q, flou):
    """Opercule d'un tube : couvercle vert, nervures, étiquette."""
    h, r, a = q.T
    x, y = np.cos(a) * r, np.sin(a) * r
    t = Toile(len(q), np.array((78, 92, 66)) / 255, flou)
    for k in (0.05, 0.10):
        t.trait(r - k, NOIR, 0.003, 0.55)
    t.trait(np.where(r < 0.14, np.abs(((a / (2 * math.pi)) * 6) % 1 - 0.5) * r, 9.0), NOIR, 0.002, 0.4)
    t.pose(r - 0.022, METAL * 0.7)
    p = np.stack([x, y, h], 1)
    t.eclat(0.16 * bruit(p * 9, 2431) + 0.10 * bruit(p * 34, 2432))
    t.eclat(-0.35 * np.clip((r - 0.135) / 0.02, 0, 1))
    return t.c


def lru():
    caisse(); cabine()
    mobiles = lanceur()
    c = peindre_caisse(TEINTE, 2401, details, boue=(0.35, 1.35), fane=0.05)
    P = communs(None, 2400, 0.3, 0.3, 0.2, '6934 0129', jante=TEINTE)
    P.update({'caisse': c, 'caisson': peindre_caisse(TEINTE, 2441, caisson, boue=(0.8, 1.7), fane=0.05), 'galet': peindre_galet,
              'barbotin': peindre_galet, 'chenille': peindre_chenille, 'chenille-dedans': peindre_chenille, 'lame': gris(TEINTE * 0.88, 2451, 2.2),
              'ouie': gris(NOIR * 0.85, 2452, 2.0), 'optique': peindre_optique(0.075), 'pastille': pastille('30', 0.085),
              'verin': gris(TEINTE * 0.8, 2453, 2.0), 'conteneur': gris(np.array((70, 82, 58)) / 255, 2454, 2.4), 'tube': peindre_tube,
              'echappement': gris(ROUILLE * 0.62, 2455, 3.0)})
    return P, mobiles

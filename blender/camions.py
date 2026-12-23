# Camions (E-01) : importé par terrestres.py. PPLOG, porteur polyvalent logistique : châssis 8 × 8, cabine
# blindée, bras à crochet et plateau déposable de 20 pieds. Cotes publiques, le reste relevé sur des photographies.
from roulants import *

R, L, RJ = 0.625, 0.385, 0.295                  # roue de 14.00 R 20
AV, AR = (3.30, 1.50), (-1.95, -3.35)           # essieux
YR = 1.045
CAMO = lambda q: centre_europe(q, 2269, 1.1)
CAMO_PLATEAU = lambda q: centre_europe(q, 2101, 1.0)
CABINE = [
    (4.72, [(0.98, 1.00), (1.12, 1.16), (1.13, 1.52), (1.05, 1.95), (0.0, 1.98)]),
    (4.58, [(1.12, 1.00), (1.23, 1.18), (1.24, 1.56), (1.17, 2.02), (0.0, 2.06)]),
    (4.28, [(1.14, 1.00), (1.25, 1.18), (1.25, 1.60), (1.10, 2.86), (0.0, 2.90)]),
    (3.92, [(1.14, 1.00), (1.25, 1.18), (1.25, 1.60), (1.12, 2.93), (0.0, 3.00)]),
    (2.36, [(1.14, 1.10), (1.25, 1.24), (1.25, 1.60), (1.12, 2.88), (0.0, 2.95)]),
]
SOL = 1.62                                       # dessus du plateau
X0, X1 = -4.68, 1.38                             # plateau


def details(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    g = np.array((62, 74, 80)) / 255
    cab = x > 2.3
    toit = cab & (z > 2.86)
    # Vis des plaques de blindage, joints de toit.
    for b in np.arange(2.45, 4.3, 0.21):
        t.pose(np.where(toit, np.hypot(x - b, a - 1.02), 9.0) - 0.011, NOIR, 0.6)
    for b in (2.95, 3.72):
        t.trait(np.where(toit, x - b, 9.0), NOIR, 0.004, 0.45)
    cote = cab & (a > 1.05) & (z > 1.62)
    for b in np.arange(1.72, 2.85, 0.22):
        for c in (2.42, 2.90):
            t.pose(np.where(cote, np.hypot(x - c, z - b), 9.0) - 0.010, NOIR, 0.55)
    t.trait(np.where(cab & (a > 1.05), x - 2.96, 9.0), NOIR, 0.006, 0.6)
    f = (x > 4.27) & (z > 2.02)
    t.pose(np.where(f, boite(a, z, 0.09, 1.00, 2.12, 2.78, 0.05), 9.0), g)
    t.pose(np.where(cote, poly(x, z, [(4.02, 2.02), (3.30, 2.02), (3.30, 2.62), (3.84, 2.62)]), 9.0), g)


def flanc(x, z):
    """Plan du flanc haut de la cabine (bâbord), u vers l'arrière."""
    y = np.interp(z, [1.60, 2.90], [1.25, 1.115])
    return face((x, y, z), (-1, 0, 0), (0, -0.135, 1.30))


def des_deux(f, *P):
    """Les points `P` du plan `f`, à bâbord puis à tribord."""
    for s in (1, -1):
        yield s, [f(p) * (1, s, 1) for p in P]


def cabine():
    coque(CABINE, [(AV[0], R + 0.06, 0.80)], sortes=('caisse', 'toit'), bouts=('caisse', 'caisse'), fond=0.60, plan='cabine')
    M = dict(miroir=True)
    # Porte : bas peint, haut incliné, vitre, poignée triangulaire, charnières.
    b = face((4.10, 1.252, 1.22), (-1, 0, 0), (0, 0, 1))
    plaque(b, [(0.0, 0.20), (1.12, 0.34), (1.12, 0.385), (0.0, 0.385)], 0.022, 'caisse', plan='porte-bas', pas=(2, 1), **M)
    f = flanc(4.10, 1.61)
    plaque(f, [(0.0, 0.0), (1.12, 0.0), (1.12, 1.16), (0.26, 1.16), (0.0, 0.40)], 0.030, 'caisse', plan='porte', pas=(2, 1), **M)
    d = lambda p: f(np.asarray(p, float) + (0, 0, 0.028))
    plaque(d, [(0.10, 0.42), (0.82, 0.42), (0.82, 1.02), (0.30, 1.02), (0.10, 0.52)], 0.028, 'caisse', 'vitre', plan='vitre-porte',
           local=1, creux=(0.05, 0.02), **M)
    plaque(d, [(0.62, 0.06), (0.80, 0.06), (0.74, 0.27), (0.68, 0.27)], 0.006, 'ouie', 'ouie', plan='poignee', c=0.001, **M)
    for s, (p, q) in des_deux(d, (0.64, 0.10, 0.0), (0.72, 0.24, 0.0)):
        anse(p, q, 0.03, (0, s, 0), 0.010)
    for v in (0.05, 0.58):
        for s, (p, q) in des_deux(d, (0.02, v, 0.01), (0.02, v + 0.11, 0.01)):
            barre(p, q, 0.028, 'plastique', 6)
        plaque(d, cadre(0.03, 0.17, v + 0.01, v + 0.10), 0.018, 'plastique', plan='patte', **M)
    for s, (p, q) in des_deux(f, (-0.09, 0.02, 0.0), (0.06, 0.78, 0.0)):
        anse(p, q, 0.06, (0, s, 0), 0.013, 'plastique')
    # Plaques rapportées à l'arrière de la cabine.
    g = flanc(2.92, 1.63)
    plaque(g, cadre(0.0, 0.52, 0.0, 1.18, 0.04), 0.016, 'caisse', plan='panneau', pas=(2, 1), **M)
    # Pastille de classe et marque de gonflage, sur le flanc bas.
    for s in (1, -1):
        k = face(np.array((4.30, s * 1.254, 1.36)), (-s, 0, 0), (0, 0, 1))
        plaque(k, rond(0.075, 14), 0.004, 'plastique', 'pastille', plan='pastille', local=0, c=0.001)


def pare_brise():
    o = np.array((4.585, 0.0, 2.045)); h = np.array((4.28, 0.0, 2.875))
    f = face(o, (0, 1, 0), h - o)
    l = float(np.linalg.norm(h - o))
    plaque(f, [(0.0, 0.0), (1.13, 0.0), (1.10, 0.52), (0.94, l), (0.0, l)], 0.035, 'caisse', plan='baie', pas=(2, 1), miroir=True, c=0.012)
    g = lambda p: f(np.asarray(p, float) + (0, 0, 0.033))
    plaque(g, [(0.045, 0.06), (1.07, 0.06), (1.05, 0.52), (0.90, l - 0.06), (0.045, l - 0.06)], 0.022, 'plastique', 'vitre', plan='pare-brise',
           local=0, creux=(0.045, 0.018), miroir=True)
    # Cage du grillage anti-projectiles, repliée autour des deux glaces.
    for s in (1, -1):
        m = np.array((1, s, 1))
        C = [(0.075, 0.09), (1.03, 0.09), (1.01, 0.53), (0.87, l - 0.09), (0.075, l - 0.09), (0.075, 0.09)]
        for e in (0.05, 0.11):
            tuyau([g((u, v, e)) * m for u, v in C], 0.008, 'plastique', 4, plan='tube-plastique')
        for i in range(len(C) - 1):
            p, q = np.array(C[i]), np.array(C[i + 1])
            n = max(2, int(np.linalg.norm(q - p) / 0.095))
            for k in range(n):
                w = p + (q - p) * k / n
                barre(g((*w, 0.03)) * m, g((*w, 0.115)) * m, 0.005, 'plastique', 3, (0, 0))
        for u0, u1 in ((0.38, 0.12), (0.72, 0.42)):
            barre(g((u0, 0.02, 0.03)) * m, g(((u0 + u1) / 2, 0.30, 0.055)) * m, 0.011, 'plastique', 5)
            barre(g((u1 - 0.02, 0.10, 0.038)) * m, g((u0 - 0.02, 0.56, 0.038)) * m, 0.013, 'plastique', 4)
        # Rétroviseurs : bras double, grand miroir, rétroviseur d'accostage.
        retroviseur((4.42, s * 1.17, 2.02), s, 0.42, 0.20, ((0.10, 0.22, 0.02), (0.02, 0.08, 0.14)))
        barre((4.42, s * 1.14, 2.55), (4.54, s * 1.44, 2.42), 0.013, 'plastique', 5)
        tourne((4.62, s * 0.98, 2.80), (0.5, 0, -1), [(0, 0.0), (0.0, 0.05), (0.03, 0.10), (0.05, 0.10), (0.05, 0.0)], 'plastique', 12, 'accostage')


def nez():
    """Calandre à barreaux, capot, pare-chocs, optiques, marchepieds."""
    f = face((4.722, 0.0, 1.10), (0, 1, 0), (0, 0, 1))
    P = [(-0.98, 0.10), (0.98, 0.10), (1.04, 0.42), (0.98, 0.76), (-0.98, 0.76), (-1.04, 0.42)]
    plaque(f, P, 0.05, 'caisse', plan='nez', c=0.02, pas=(2, 1))
    g = lambda p: f(np.asarray(p, float) + (0, 0, 0.048))
    plaque(g, [(-0.44, 0.10), (0.44, 0.10), (0.50, 0.68), (-0.50, 0.68)], 0.035, 'caisse', 'ouie', plan='calandre', creux=(0.03, 0.045), c=0.012)
    for u in np.linspace(-0.36, 0.36, 7):
        barre(g((u, 0.13, 0.03)), g((u * 1.12, 0.65, 0.03)), 0.030, 'caisse', 6, (0, 0))
    plaque(lambda p: g(np.asarray(p, float) + (0, 0.38, 0.045)), cadre(-0.15, 0.15, -0.04, 0.04, 0.015), 0.012, 'plastique', plan='marque')
    plaque(f, [(-1.10, 0.80), (1.10, 0.80), (1.08, 0.90), (-1.08, 0.90)], 0.05, 'caisse', plan='capot', c=0.012)
    for s in (1, -1):
        plaque(lambda p, s=s: g(np.asarray(p, float) + (s * 0.76, 0.42, 0)), rond(0.10, 16) if s < 0 else cadre(-0.10, 0.10, -0.12, 0.12, 0.02),
               0.006, 'plastique', 'tactique' if s < 0 else 'ouie', plan=f'marque{s}', local=0, c=0.002)
    # Pare-chocs : poutre peinte au milieu, coins noirs, optiques à lames.
    B = [(0.72, [(4.55, -0.62), (4.86, -0.62), (4.86, 0.62), (4.55, 0.62)]), (0.84, [(4.50, -0.80), (4.92, -0.80), (4.92, 0.80), (4.50, 0.80)]),
         (1.15, [(4.50, -0.80), (4.92, -0.80), (4.92, 0.80), (4.50, 0.80)])]
    loft(B, 'caisse', 'caisse', 'passage', plan='pare-chocs')
    h = face((4.922, 0.0, 0.84), (0, 1, 0), (0, 0, 1))
    for u in np.arange(-0.42, 0.5, 0.105):
        plaque(h, [(u - 0.05, 0.03), (u + 0.01, 0.03), (u + 0.05, 0.12), (u - 0.01, 0.12)], 0.003, 'ouie', 'ouie', plan='fente', c=0.0005)
    plaque(h, cadre(-0.16, 0.16, 0.17, 0.28, 0.01), 0.012, 'plastique', 'ouie', plan='prise', creux=(0.01, 0.01))
    for s in (1, -1):
        C = [(0.80, 4.48), (0.80, 4.90), (1.14, 4.80), (1.25, 4.56), (1.25, 4.10), (0.95, 4.10)]
        L = [(z, [(x + dx, s * y) for y, x in C][::-s]) for z, dx in ((0.72, -0.05), (0.80, 0.0), (1.17, 0.0))]
        loft(L, 'plastique', 'plastique', 'plastique', plan=f'coin{s}')
        n = np.array((0.34, s * 0.10, 0)); n /= np.linalg.norm(n)
        o = np.array((4.855, s * 0.955, 0.985))
        k = face(o, np.array((-n[1], n[0], 0)), (0, 0, 1))
        plaque(k, cadre(-0.13, 0.13, -0.10, 0.10, 0.02), 0.012, 'plastique', 'ouie', plan='boite-phare', local=0, creux=(0.012, 0.008))
        for e, r, c in ((0.045 * s, 0.075, 'optique'), (-0.085 * s, 0.032, 'feu-orange')):
            plaque(lambda p, e=e: k(np.asarray(p, float) + (e, 0, 0.004)), rond(r, 14), 0.014, 'plastique', c, plan='phare-' + c, local=0, c=0.002)
        manille(np.array((4.90, s * 0.52, 0.90)), (1, 0, 0), 0.075)
        # Marchepieds repliables sous la porte.
        for z, y in ((0.80, 1.20), (0.48, 1.22)):
            pave(repere(), 4.20, 4.52, s * y - 0.10, s * y + 0.10, z - 0.02, z + 0.012, 'plastique', 'antiderapant', plan='marche', pas=(1, 1))
        for x in (4.22, 4.50):
            barre((x, s * 1.20, 0.82), (x, s * 1.24, 0.48), 0.011, 'plastique', 5)
    immatriculation(lambda p: h(np.asarray(p, float) + (0.62, 0.17, 0.004)), 0.055, 0.17 * 1.4)


def tourelleau():
    """Circulaire sous bouclier et mitrailleuse de 12,7."""
    o = np.array((3.42, 0.32, 2.99))
    tourne(o - (0, 0, 0.05), (0, 0, 1), [(0, 0.0), (0, 0.44), (0.07, 0.44), (0.09, 0.41), (0.09, 0.0)], 'toit', 22, 'couronne', (1, 2))
    with piece(1):
        tourne(o + (0, 0, 0.04), (0, 0, 1), [(0, 0.0), (0, 0.40), (0.05, 0.40), (0.06, 0.38), (0.06, 0.32), (0.03, 0.31), (0.03, 0.0)], 'toit', 22,
               'circulaire', (3, 2))
        # Bouclier : pans droits, ouvert devant pour l'arme.
        a = [-150, -100, -52, -20, 20, 52, 100, 150]
        r = [0.62, 0.52, 0.56, 0.60, 0.60, 0.56, 0.52, 0.62]
        B = np.array([(q * math.cos(math.radians(k)), q * math.sin(math.radians(k)), 0) for k, q in zip(a, r)])
        for i in range(len(B) - 1):
            p, q = o + B[i], o + B[i + 1]
            l = float(np.linalg.norm(q - p))
            if i == 3:
                continue
            f = face(p + (0, 0, 0.09), q - p, (0, 0, 1))
            g = lambda w, f=f: f(np.asarray(w, float) + (0, 0, -0.012))
            H = 0.34 if i in (2, 4) else 0.27
            for sens in (1, -1):
                m = g if sens > 0 else (lambda w, g=g, l=l: g(np.asarray(w, float) * (-1, 1, -1) + (l, 0, 0.012)))
                plaque(m, cadre(0.004, l - 0.004, 0.0, H, 0.012), 0.012, 'toit', plan=f'bouclier{sens}-{i}', pas=(2, 1), c=0.003)
        for s in (1, -1):
            barre(o + (0.30, s * 0.10, 0.05), o + (0.42, s * 0.05, 0.24), 0.018, 'arme', 6)
        barre(o + (0.40, 0, 0.05), o + (0.44, 0, 0.27), 0.035, 'arme', 6, (1, 2))
    p = o + (0.44, 0, 0.30)
    with piece(2):
        mitrailleuse(repere(p), '12-7')
    return [(TOURELLE, 2, 0, o), (CANON, 1, 1, p)]


def reservoir(x0, x1, y, z, l, h, sorte='chassis'):
    """Réservoir à coins ronds, sanglé contre le longeron."""
    r = 0.07
    C = [(l / 2 - r, -h / 2), (l / 2, -h / 2 + r), (l / 2, h / 2 - r), (l / 2 - r, h / 2), (-l / 2 + r, h / 2), (-l / 2, h / 2 - r), (-l / 2, -h / 2 + r),
         (-l / 2 + r, -h / 2)]
    A = [np.array([(x, y + a * k, z + b * k) for a, b in C + C[:1]]) for x, k in ((x0, 0.0), (x0, 0.93), (x0 + 0.02, 1.0), (x1 - 0.02, 1.0), (x1, 0.93), (x1, 0.0))]
    peau(A, plan_neuf('reservoir'), sorte, (1, 1))
    for x in np.linspace(x0, x1, 4)[1:3]:
        tuyau([(x, y + a * 1.03, z + b * 1.03) for a, b in C + C[:1]], 0.010, 'galva', 4, plan='tube-galva')


def garde_boue(x, a0, a1):
    """Arcs de tôle des deux roues de l'essieu `x`, de l'angle `a0` (vers l'avant) à `a1`."""
    r = 0.745
    for s in (1, -1):
        A = [np.array([(x + k * math.cos(b), s * y, R + 0.05 + k * math.sin(b)) for y, k in ((0.80, r), (1.21, r), (1.235, r - 0.03), (1.235, r - 0.075),
                                                                                     (1.215, r - 0.03), (0.80, r - 0.02), (0.80, r))])
             for b in np.radians(np.linspace(a0, a1, 11))]
        peau(A, 'garde-boue', 'chassis', (2, 3))


def arriere(x, essieu):
    """Bout du châssis en `x` : traverse, feux, plaque, bandes de signalisation, bavettes derrière l'`essieu`."""
    pave(repere(), x, x + 0.12, -1.22, 1.22, 0.66, 0.84, 'plastique', 'plastique', 'plastique', plan='traverse-ar', pas=(1, 1))
    f = face((x - 0.002, 0.0, 0.75), (0, -1, 0), (0, 0, 1))
    plaque(f, cadre(-0.62, 0.62, -0.075, -0.035), 0.003, 'jaune', plan='jaune-ar', c=0.001, pas=(2, 1))
    immatriculation(lambda p: f(np.asarray(p, float) + (0.0, 0.03, 0.0)), 0.055, 0.24)
    for s in (1, -1):
        for u, c in ((1.13, 'feu-orange'), (1.02, 'feu-rouge'), (0.91, 'feu-rouge')):
            plaque(lambda p, u=u: f(np.asarray(p, float) + (s * u, 0.0, 0)), cadre(-0.045, 0.045, -0.055, 0.055, 0.012), 0.03, 'plastique', c, plan='bloc-' + c,
                   local=0, c=0.004)
        g = face((x + 0.06, s * 0.92, 0.98), (0, -1, 0), (0, 0, 1))
        plaque(g, cadre(-0.28, 0.28, -0.11, 0.11), 0.012, 'plastique', 'chevron', plan='chevron', local=0, pas=(2, 1), c=0.002)
        h = face((essieu - 0.80, s * YR, 0.98), (0, -1, 0), (0.12, 0, 1))
        for k in (1, -1):
            plaque(lambda p, k=k: h(np.asarray(p, float) * (k, 1, k)), cadre(-0.22, 0.22, -0.62, 0.0), 0.012, 'plastique', plan='bavette', pas=(2, 1))


def chassis(rouleaux=True):
    for s in (1, -1):                           # longerons en U
        pave(repere(), -4.72, 4.50, s * 0.42 - 0.045, s * 0.42 + 0.045, 0.93, 1.22, 'chassis', 'chassis', 'chassis', plan='longeron', pas=(1, 1))
    for x in (-4.66, -2.65, -0.9, 0.5, 2.2):
        pave(repere(), x - 0.06, x + 0.06, -0.38, 0.38, 0.95, 1.18, 'chassis', 'chassis', 'chassis', plan='traverse')
    pave(repere(), 2.2, 4.4, -0.34, 0.34, 0.70, 1.05, 'passage', 'passage', 'passage', plan='moteur', pas=(1, 1))
    barre((-3.35, 0, 0.70), (2.6, 0, 0.78), 0.05, 'essieu', 8, (0, 2))
    for x in AV + AR:
        train(x, YR, R, L, RJ, rm=0.13, moyeu=0.08, creux=0.06 if x > 0 else 0.12)
        tourne((x, -0.18, R), (0, 1, 0), [(0, 0.0), (0, 0.12), (0.10, 0.21), (0.26, 0.21), (0.36, 0.12), (0.36, 0.0)], 'essieu', 10, 'carter')
        for s in (1, -1):                       # lames de ressort
            tuyau([(x + u, s * 0.52, 0.80 + 0.14 * (abs(u) / 0.62) ** 2) for u in (-0.62, -0.3, 0, 0.3, 0.62)], 0.045, 'essieu', 6, plan='lames')
    for x, a0, a1 in ((AV[1], 2, 178), (AR[0], 8, 176), (AR[1], 4, 172)):
        garde_boue(x, a0, a1)
    for s in (1, -1):
        reservoir(-0.95, 0.55, s * 0.86, 0.90, 0.56, 0.50)
        tourne((0.30, s * 0.86, 1.15), (0, 0, 1), [(0, 0.0), (0, 0.06), (0.04, 0.06), (0.04, 0.0)], 'plastique', 10, 'bouchon')
        # Lisse latérale noire et son catadioptre jaune.
        for z in (0.74, 1.02):
            pave(repere(), -1.08, 0.66, s * 1.20 - 0.02, s * 1.20 + 0.02, z - 0.045, z + 0.045, 'plastique', 'plastique', 'plastique', plan='lisse', pas=(1, 1))
        plaque(face((-0.21, s * 1.221, 0.74), (-s, 0, 0), (0, 0, 1)), cadre(-0.70, 0.70, -0.018, 0.018), 0.003, 'jaune', plan='jaune', c=0.001, pas=(2, 1))
        # Coffre à batteries et marches entre les deux essieux avant.
        pave(repere(), 2.18, 2.52, s * 0.98 - 0.22, s * 0.98 + 0.24, 0.62, 1.12, 'chassis', 'chassis', 'chassis', plan='batteries', pas=(1, 1))
        for z in (0.72, 0.96):
            plaque(face((2.35, s * 1.222, z), (-s, 0, 0), (0, 0, 1)), cadre(-0.13, 0.13, -0.07, 0.07, 0.02), 0.004, 'ouie', 'ouie', plan='marche-coffre', c=0.001)
    # Échappement vertical à droite, filtre à air à gauche, derrière la cabine.
    tuyau([(2.18, -1.02, 1.15), (2.18, -1.02, 2.55), (2.12, -1.02, 2.72), (2.00, -1.06, 2.80)], 0.065, 'echappement', 9, plan='echappement', pas=(1, 2))
    tourne((2.15, 0.98, 1.60), (0, 0, 1), [(0, 0.0), (0, 0.17), (0.85, 0.17), (0.88, 0.13), (0.93, 0.13), (0.95, 0.19), (1.08, 0.19), (1.12, 0.12), (1.12, 0.0)],
           'plastique', 14, 'filtre', (3, 3))
    arriere(-4.86, AR[1])
    for s in (1, -1) if rouleaux else ():       # rouleaux de guidage du plateau
        tourne((-4.60, s * 0.62 - 0.14, 1.30), (0, 1, 0), [(0, 0.0), (0, 0.10), (0.03, 0.12), (0.05, 0.075), (0.23, 0.075), (0.25, 0.12), (0.28, 0.10), (0.28, 0.0)],
               'plastique', 14, 'rouleau', (1, 2))


def secours(o):
    """Roue de secours, debout, l'axe dans la longueur du camion."""
    n = len(NAPPES)
    roue(0.0, 0.0, R, L * 0.88, RJ, 1, n=24, plan='secours')
    tour = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])       # +Y devient +X
    deplacer(n, tour, np.asarray(o) - (0, 0, R))


def bras():
    """Bras à crochet, dressé derrière la cabine, et portique de manutention des conteneurs."""
    pave(repere(), -3.6, 1.85, -0.20, 0.20, 1.20, 1.40, 'chassis', 'chassis', 'chassis', plan='poutre-bras', pas=(1, 1))
    L = [(1.20, rectangle(1.55, 1.98, -0.24, 0.24)), (1.55, rectangle(1.55, 1.92, -0.22, 0.22)), (2.55, rectangle(1.60, 1.84, -0.18, 0.18))]
    loft(L, 'chassis', 'chassis', 'chassis', plan='fleche')
    L = [(2.50, rectangle(1.64, 1.80, -0.13, 0.13)), (2.98, rectangle(1.64, 1.80, -0.12, 0.12))]
    loft(L, 'chassis', 'chassis', 'chassis', plan='fleche-2')
    t = np.radians(np.linspace(-60, 200, 12))
    c = np.array((1.50, 0.0, 2.93))
    tuyau([c + (0.13 * math.cos(b), 0, 0.13 * math.sin(b)) for b in t[::-1]][::-1], 0.042, 'jaune-crochet', 8, plan='crochet')
    for s in (1, -1):
        barre((1.92, s * 0.33, 1.30), (1.90, s * 0.33, 1.95), 0.075, 'chassis', 10)
        barre((1.90, s * 0.33, 1.95), (1.86, s * 0.26, 2.40), 0.045, 'galva', 10)
        # Portique : montants, têtes, bielles.
        pave(repere(), 1.72, 1.96, s * 1.08 - 0.07, s * 1.08 + 0.07, 1.42, 3.12, 'portique', 'portique', 'portique', plan='montant', pas=(1, 1))
        pave(repere(), 1.66, 2.02, s * 1.08 - 0.10, s * 1.08 + 0.10, 3.10, 3.24, 'portique', 'portique', 'portique', plan='tete', pas=(1, 1))
        pave(repere(), 1.62, 2.04, s * 1.08 - 0.10, s * 1.08 + 0.10, 1.34, 1.58, 'portique', 'portique', 'portique', plan='pied', pas=(1, 1))
        tuyau([(1.99, s * 1.02, 1.5), (2.0, s * 1.02, 2.4), (2.0, s * 0.98, 3.05), (1.98, s * 0.7, 3.30)], 0.016, 'plastique', 5, plan='tube-plastique')
        pave(repere(), 1.56, 1.98, s * 0.62 - 0.25, s * 0.62 + 0.20, 1.24, 1.42, 'chassis', 'chassis', 'chassis', plan='support', pas=(1, 1))
    C = [(-1.12, 3.05), (-0.55, 3.34), (0.55, 3.34), (1.12, 3.05), (1.12, 3.24), (0.60, 3.54), (-0.60, 3.54), (-1.12, 3.24)]
    # Poutre du portique, en trois tronçons brisés.
    for i in range(3):
        a, b, c_, d = C[i], C[i + 1], C[6 - i], C[7 - i]
        S = [np.array([(x, a[0], a[1]), (x, b[0], b[1]), (x, c_[0], c_[1]), (x, d[0], d[1]), (x, a[0], a[1])]) for x in (1.76, 1.92)]
        m = [np.repeat(k[:4].mean(0)[None], 5, 0) for k in S]
        peau([m[0], *S, m[1]], f'poutre{i}', 'portique', (1, 1))
    # Roue de secours debout derrière la cabine.
    secours((2.16, -0.30, 2.02))


def plateau():
    """Plateau déposable : cadre, plancher, chandelles rabattues, dosseret en A et sa barre de prise."""
    z0, z1 = 1.40, SOL
    for s in (1, -1):
        pave(repere(), X0, X1, s * 1.17 - 0.05, s * 1.17 + 0.05, z0 + 0.03, z1 + 0.02, 'plateau', 'plateau', 'plateau', plan='rive', pas=(1, 1))
        pave(repere(), X0 + 0.05, X1 - 0.05, s * 0.50 - 0.06, s * 0.50 + 0.06, z0 - 0.02, z1 - 0.04, 'plateau', 'plateau', 'plateau', plan='rail', pas=(1, 1))
        for x in np.linspace(X0 + 0.35, X1 - 0.35, 9):  # anneaux d'arrimage et poches
            plaque(face((x, s * 1.221, z0 + 0.12), (-s, 0, 0), (0, 0, 1)), cadre(-0.10, 0.10, -0.035, 0.035, 0.015), 0.004, 'ouie', 'ouie', plan='poche', c=0.001)
            anse((x - 0.05, s * 1.16, z1 + 0.02), (x + 0.05, s * 1.16, z1 + 0.02), 0.035, (0, 0, 1), 0.008, 'galva')
    for x in (X0, X1 - 0.18):
        pave(repere(), x, x + 0.18, -1.12, 1.12, z0, z1 + 0.02, 'plateau', 'plateau', 'plateau', plan='bout', pas=(1, 1))
        for s in (1, -1):                       # coins de conteneur
            pave(repere(), x - 0.004, x + 0.184, s * 1.13 - 0.092, s * 1.13 + 0.092, z0 - 0.02, z0 + 0.10, 'plateau', 'plateau', 'plateau', plan='coin-iso', pas=(1, 1))
            plaque(face((x + 0.09, s * 1.223, z0 + 0.04), (-s, 0, 0), (0, 0, 1)), cadre(-0.045, 0.045, -0.03, 0.03, 0.012), 0.003, 'ouie', 'ouie', plan='oeil', c=0.0005)
    x, y = X0 + 0.18, 1.12
    nappe([[(x, -y, z1), (X1 - 0.18, -y, z1)], [(x, y, z1), (X1 - 0.18, y, z1)]], [[(0, 0), (5.7, 0)], [(0, 2 * y), (5.7, 2 * y)]], 'plancher', 'plancher',
          (0, 0, 1), (1, 1))
    nappe([[(x, -y, z0 + 0.06), (X1 - 0.18, -y, z0 + 0.06)], [(x, y, z0 + 0.06), (X1 - 0.18, y, z0 + 0.06)]], [[(0, 0), (5.7, 0)], [(0, 2 * y), (5.7, 2 * y)]],
          'dessous', 'passage', (0, 0, -1), (1, 1))
    # Dosseret : panneau bas, montants en A, barre de prise du crochet.
    f = face((X1 - 0.10, 0.0, z1 + 0.02), (0, 1, 0), (0, 0, 1))
    for k, h in ((1, 0.0), (-1, 0.0)):
        plaque(lambda p, k=k: f(np.asarray(p, float) * (k, 1, k)), cadre(-1.12, 1.12, 0.0, 0.92), 0.03, 'plateau', plan=f'dosseret{k}', pas=(2, 1))
        for u in (-0.84, -0.28, 0.28, 0.84):
            plaque(lambda p, k=k: f(np.asarray(p, float) * (k, 1, k) + (0, 0, k * 0.028)), cadre(u - 0.24, u + 0.24, 0.10, 0.82, 0.03), 0.012, 'plateau',
                   plan=f'nervure{k}')
    for s in (1, -1):
        pave(repere(), X1 - 0.17, X1 - 0.03, s * 1.12 - 0.06, s * 1.12 + 0.06, z1 + 0.02, z1 + 0.98, 'plateau', 'plateau', plan='poteau', pas=(1, 1))
        barre((X1 - 0.03, s * 0.62, z1 + 0.03), (X1 + 0.05, s * 0.20, 2.78), 0.05, 'plateau', 8, (1, 2))
        barre((X1 - 0.02, s * 1.05, z1 + 0.98), (X1 + 0.02, s * 0.28, 2.42), 0.030, 'plateau', 6, (1, 2))
    barre((X1 + 0.06, -0.24, 2.80), (X1 + 0.06, 0.24, 2.80), 0.032, 'galva', 10, (1, 2))


def peindre_plancher(q, flou):
    """Plancher de tôle larmée, usé au milieu, taché."""
    x, y, _ = q.T
    t = Toile(len(q), VERT_CE * 0.80, flou)
    u, v = (x + y) / 0.045, (x - y) / 0.045
    a = np.abs(np.modf(u + 100)[0] - 0.5) + 0.35 * np.abs(np.modf(v + 100)[0] - 0.5)
    t.eclat(0.22 * (a < 0.20))
    k = 0.5 + 0.7 * bruit(q * 2.1, 2511) + 0.35 * bruit(q * 11, 2512)
    t.c += (METAL.astype(np.float32) * 0.55 - t.c) * np.clip(k * 0.55, 0, 0.6)[:, None].astype(np.float32)
    t.c += (BOUE.astype(np.float32) * 0.8 - t.c) * np.clip(bruit(q * 1.3, 2513) * 0.8, 0, 0.4)[:, None].astype(np.float32)
    for b in np.linspace(X0 + 0.18, X1 - 0.18, 6)[1:-1]:
        t.trait(x - b, NOIR, 0.006, 0.6)
    return t.c


def peindre_chevron(q, flou):
    """Bande de signalisation rouge et jaune."""
    u, v, _ = q.T
    t = Toile(len(q), (0.86, 0.14, 0.05), flou)
    k = np.modf((np.abs(u) * 1.0 + v) / 0.17 + 40)[0]
    t.pose(np.where(np.abs(k - 0.5) < 0.25, -0.01, 0.01), (0.96, 0.78, 0.10))
    t.eclat(0.10 * bruit(q * 14, 2521))
    return t.c


def tactique(q, flou):
    """Pastille verte du chargement, cerclée."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((62, 104, 60)) / 255, flou)
    t.trait(np.hypot(u, v) - 0.088, NOIR, 0.006, 0.9)
    ecrire(t, 'C', 0.05, u, v, -0.016, 0.018, NOIR, flou=flou / 2)
    ecrire(t, '51', 0.05, u, v, -0.030, -0.060, NOIR, flou=flou / 2)
    return t.c


def peintres(graine, numero):
    """Peintres de la cabine et du châssis, communs aux porteurs du programme."""
    c = peindre_caisse(CAMO, graine, details, boue=(0.6, 1.5))
    P = communs(CAMO, 2500, R, L, RJ, numero, jante=NOIR * 1.9, boulons=10, rb=0.17, trous=0, rm=0.13)
    P.update({'caisse': c, 'toit': c, 'chassis': peindre_caisse(VERT_CE * 0.92, 2531, boue=(0.7, 1.6)),
              'chevron': peindre_chevron, 'tactique': tactique, 'jaune': gris(JAUNE * 0.95, 2534, 1.6), 'pastille': pastille('38', 0.075),
              'optique': peindre_optique(0.075), 'ouie': gris(NOIR * 0.85, 2536, 2.0), 'antiderapant': gris(NOIR * 1.3, 2537, 3.0),
              'echappement': gris(ROUILLE * 0.6, 2538, 3.0)})
    return P


def pplog():
    chassis(); cabine(); pare_brise(); nez()
    mobiles = tourelleau()
    bras(); plateau()
    antenne((2.50, 1.02, 2.90), 1.9)
    P = peintres(2501, '6133 0064')
    P.update({'portique': gris(NOIR * 1.5, 2532, 2.0), 'plateau': peindre_caisse(CAMO_PLATEAU, 2533, boue=(0.9, 1.7)), 'plancher': peindre_plancher,
              'jaune-crochet': gris(VERT_CE * 1.05, 2535, 1.6)})
    return P, mobiles

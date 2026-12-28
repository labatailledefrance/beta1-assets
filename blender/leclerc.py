# Char Leclerc et sa version rénovée XLR (E-01) : importé par terrestres.py. Cotes publiques : caisse de 6,88 m,
# 9,87 m canon devant, 3,71 m de large, 2,53 m au toit de la tourelle ; le reste approché (à vérifier).
import griffon
import serval
from griffon import plus, vers
from roulants import *
from vbci_vci import episcope, pans

GALETS = [2.12, 1.27, 0.42, -0.43, -1.28, -2.13]        # galets de roulement
RG, EP = 0.335, 0.055
YC, LC = 1.375, 0.610                                   # chenille : milieu, largeur
BARBOTIN, POULIE = (-2.98, 0.76, 0.285), (2.94, 0.74, 0.285)
O = np.array((0.35, 0.0, 1.53))                         # centre de la circulaire
P = O + (1.42, 0.0, 0.37)                               # tourillons du canon
TOIT = 0.80                                             # hauteur du toit de la tourelle, depuis `O`

MONTRE = [(1.05, 1.02), (1.64, 1.04), (1.67, 1.36), (1.58, 1.50), (0.0, 1.51)]
SECTIONS = [
    (3.44, [(0.95, 0.96), (1.50, 0.98), (1.53, 1.04), (1.46, 1.09), (0.0, 1.11)]),
    (3.28, [(1.02, 0.97), (1.61, 0.99), (1.65, 1.09), (1.56, 1.17), (0.0, 1.19)]),
    (1.62, MONTRE),
    (-1.10, MONTRE),
    (-3.30, [(1.05, 1.02), (1.64, 1.04), (1.67, 1.38), (1.58, 1.54), (0.0, 1.56)]),
    (-3.44, [(1.05, 1.02), (1.62, 1.04), (1.64, 1.34), (1.55, 1.46), (0.0, 1.48)]),
]


def details(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    dessus = z > 1.44
    for b in (1.62, 0.95, -1.12, -2.20):
        t.trait(np.where(dessus, x - b, 9.0), NOIR, 0.007, 0.6)
    for b in np.arange(-3.3, 1.6, 0.24):
        t.pose(np.where(dessus, np.hypot(x - b, a - 1.50), 9.0) - 0.011, NOIR, 0.55)
    glacis = (x > 1.70) & (z > 1.05)
    t.trait(np.where(glacis, x - 2.62, 9.0), NOIR, 0.006, 0.6)
    for b in np.arange(-1.2, 1.3, 0.30):
        t.pose(np.where(glacis, np.hypot(x - 2.70, y - b), 9.0) - 0.013, NOIR, 0.55)
    # Terre de la chenille sur les garde-boue.
    k = np.clip((a - 1.05) / 0.5, 0, 1) * np.clip(0.35 + 0.6 * bruit(q * 3.4, 3021), 0, 1) * np.where(z > 1.0, 0.45, 0.2)
    t.c += (BOUE.astype(np.float32) * 0.92 - t.c) * np.clip(k, 0, 0.55)[:, None].astype(np.float32)


def details_tourelle(t, q, flou):
    x, y, z = (q - O).T
    a = np.abs(y)
    haut = z > TOIT - 0.03
    for b in (-1.05, 0.38):
        t.trait(np.where(haut, x - b, 9.0), NOIR, 0.007, 0.6)
    for b in np.arange(-2.4, 0.5, 0.22):
        t.pose(np.where(haut, np.hypot(x - b, a - 1.20), 9.0) - 0.012, NOIR, 0.55)
    joue = (x > 0.55) & (a > 0.42) & ~haut
    t.trait(np.where(joue, a - 0.98, 9.0), NOIR, 0.006, 0.5)
    for b in (0.52, 0.70, 0.88, 1.12):
        t.pose(np.where(joue & (z > 0.5), np.hypot(a - b, z - 0.60), 9.0) - 0.013, NOIR, 0.5)


def train_de_roulement():
    chenille([(x, RG + EP, RG) for x in GALETS] + [BARBOTIN, POULIE], YC, LC, 84, ep=EP, loin=12)
    for x, z, r in [(x, RG + EP, RG) for x in GALETS] + [POULIE]:
        for c in (1, -1):
            for y in (YC - 0.165, YC + 0.165):
                h = 0.085
                if y < YC:                      # rang du dedans, presque caché
                    tourne((x, c * y, z), (0, c, 0), [(-h, 0.05), (-h, r), (h, r), (h, r - 0.060), (h - 0.040, r - 0.085), (h - 0.040, 0.05)], 'galet', 18, f'galet-dedans-{r}', (0, 0), peint=True)
                    continue
                tourne((x, c * y, z), (0, c, 0), [(-h, 0.05), (-h, r), (h * 0.85, r), (h, r - 0.012), (h, r - 0.060), (h - 0.040, r - 0.085), (h - 0.050, 0.125),
                                                  (h - 0.01, 0.100), (h + 0.020, 0.080), (h + 0.020, 0.0)], 'galet', 22, f'galet-{r}', (3, 4), peint=True)
            barre((x, c * 0.95, z), (x, c * (YC + 0.14), z), 0.055, 'essieu', 8)
            if r == RG:                         # bras de suspension
                poutre((x, c * (YC - 0.30), z), (x + 0.42, c * (YC - 0.30), z + 0.16), 0.08, 0.13, 'essieu', haut=(0, 0, 1), plan='bras', pas=(0, 0))
    x, z, r = BARBOTIN
    for c in (1, -1):
        for y in (YC - 0.18, YC + 0.18):
            tourne((x, c * y, z), (0, c, 0), [(-0.035, 0.10), (-0.035, r + 0.040), (0.035, r + 0.040), (0.035, 0.19), (0.075, 0.16), (0.075, 0.0)], 'barbotin', 26, 'barbotin', (2, 2), peint=True,
                   creneaux={1: r - 0.025, 2: r - 0.025})
        barre((x, c * 0.95, z), (x, c * (YC + 0.12), z), 0.09, 'essieu', 10)
    for x in (1.70, 0.0, -1.70):                # rouleaux porteurs
        for c in (1, -1):
            tourne((x, c * (YC - 0.12), 0.94), (0, c, 0), [(0, 0.0), (0, 0.085), (0.10, 0.085), (0.10, 0.0)], 'essieu', 12, 'rouleau')


def jupes(xlr):
    """Trois modules épais à l'avant, tôles souples ensuite ; le XLR prolonge les modules et finit en barreaux."""
    M = dict(miroir=True)
    f = face((3.30, 1.672, 0.62), (-1, 0, 0), (0, 0, 1))
    e = 0.150 if xlr else 0.110
    epais = [(0.0, 0.86), (0.90, 0.86), (1.80, 0.86)] + ([(2.70, 0.86), (3.60, 0.86)] if xlr else [])
    for i, (u, l) in enumerate(epais):
        C = [(u, 0.0), (u + l, 0.0), (u + l, 0.80), (u, 0.80)]
        if i == 0:
            C = [(u + 0.34, 0.0), (u + l, 0.0), (u + l, 0.80), (u + 0.30, 0.80), (u + 0.04, 0.52), (u + 0.04, 0.32)]
        plaque(f, C, e, 'jupe', plan=f'module{i}', c=0.018, pas=(1, 1), **M)
        if i == 0:                              # son dos se voit de l'avant
            plaque(lambda p: f(np.asarray(p, float) * (-1, 1, -1)), [(-u, v) for u, v in C[::-1]], 0.006, 'jupe', plan='module0-dos', c=0.002, pas=(1, 1), **M)
        for v in (0.20, 0.62):
            for w in (0.24, 0.62):
                plaque(plus(f, u + w + 0.02, v, e), rond(0.030, 8), 0.018, 'charniere', plan='boulon', **M)
        anse(f((u + 0.30, 0.70, e)), f((u + 0.52, 0.70, e)), 0.030, (0, 1, 0), 0.010)
        anse(f((u + 0.30, 0.70, e)) * (1, -1, 1), f((u + 0.52, 0.70, e)) * (1, -1, 1), 0.030, (0, -1, 0), 0.010)
    n = len(epais)
    debut = epais[-1][0] + 0.90
    k = 3 if xlr else 5
    l = (6.42 - debut) / k
    for i in range(k):
        u = debut + l * i
        plaque(f, [(u, 0.10), (u + 0.10, 0.02), (u + l - 0.12, 0.02), (u + l - 0.02, 0.10), (u + l - 0.02, 0.78), (u, 0.78)], 0.026, 'jupe', plan=f'jupe{n}-{i}', c=0.006, pas=(1, 1), **M)
        for w in (0.12, l - 0.16):
            plaque(plus(f, u + w, 0.70, 0.024), cadre(-0.045, 0.045, -0.055, 0.055, 0.01), 0.018, 'charniere', plan='patte-jupe', **M)


def barreaux(a, b, h, n, montants, dehors, r=0.011):
    """Barreaudage : `n` barres horizontales de a à b sur la hauteur `h`, montants, bras vers la caisse."""
    a, b, d = (np.asarray(x, float) for x in (a, b, dehors))
    for z in np.linspace(0, h, n):
        barre(a + (0, 0, z), b + (0, 0, z), r, 'barreau', 5, (1, 2))
    for t in np.linspace(0.02, 0.98, montants):
        p = a + (b - a) * t
        barre(p - (0, 0, 0.03), p + (0, 0, h + 0.03), r * 1.25, 'barreau', 5, (1, 2))
        for z in (h * 0.2, h * 0.8):
            barre(p + (0, 0, z), p - d * 0.24 + (0, 0, z), r * 1.25, 'barreau', 5)


def bavette(o, sens, h):
    """Bavette de caoutchouc pendue au bord d'un garde-boue, vue des deux côtés ; `sens` : 1 à l'avant, -1 à l'arrière."""
    for k in (sens, -sens):
        f = face(o, (0, k, 0), (-0.08 * sens, 0, 1.0))
        plaque(f, [(-0.25, -h), (0.25, -h), (0.28, 0.0), (-0.28, 0.0)], 0.012, 'plastique', plan='bavette', pas=(1, 1))


def glacis():
    """Trappe du pilote, épiscopes, phares sous arceaux, crochets, câbles, coffrets."""
    o, h = np.array((1.62, 0.0, 1.512)), np.array((3.28, 0.0, 1.192))
    f = face(o, (0, 1, 0), o - h)
    p = lambda x, y, e=0.0: f((y, -x, e))
    q = lambda K, e, sorte, dessus=None, h0=0.0, **k: plaque(plus(f, 0, 0, h0), [(y, -x) for x, y in K], e, sorte, dessus, **k)
    q([(-0.02, 0.24), (-0.02, 0.98), (0.16, 1.06), (0.62, 0.98), (0.74, 0.80), (0.74, 0.42), (0.62, 0.24)], 0.050, 'caisse', plan='trappe-pilote', c=0.016, pas=(1, 1))
    for y in (0.38, 0.62, 0.86):
        c = p(0.66, y, 0.0)
        pave(repere(c), -0.07, 0.07, -0.10, 0.10, -0.02, 0.090, 'plastique', 'plastique', plan='episcope')
        plaque(vers(c + (0.071, 0, 0.048), (1, 0)), cadre(-0.075, 0.075, -0.028, 0.028), 0.004, 'plastique', 'vitre', plan='glace-episcope', local=0, c=0.001)
    q([(0.10, -1.36), (0.10, -0.14), (0.86, -0.14), (0.86, -1.36)], 0.022, 'caisse', plan='plaque-reservoir', c=0.008, pas=(2, 1))
    for y in (-1.10, -0.40):
        tourne(p(0.48, y, 0.018), f((0, 0, 1)) - f((0, 0, 0)), [(0, 0.0), (0, 0.085), (0.020, 0.080), (0.028, 0.0)], 'charniere', 14, 'bouchon')
    for x in (1.02, 1.16):                      # patins de rechange, à plat sur le glacis
        for y in np.arange(-0.80, 0.90, 0.20):
            q([(x, y - 0.085), (x, y + 0.085), (x + 0.12, y + 0.085), (x + 0.12, y - 0.085)], 0.050, 'maillon', plan='maillon', c=0.012)
    for s in (1, -1):
        c = p(1.42, s * 1.24, 0.0)
        pave(repere(c - (0, 0, 0.02)), -0.10, 0.10, -0.15, 0.15, 0.0, 0.17, 'caisse', 'caisse', plan='bloc-phare', pas=(1, 1))
        k = vers(c + (0.101, 0, 0.075), (1, 0))
        plaque(plus(k, s * 0.055, 0), rond(0.060, 14), 0.014, 'plastique', 'optique', plan='phare-optique', local=0, c=0.002)
        plaque(plus(k, -s * 0.075, 0.018), rond(0.036, 10), 0.014, 'plastique', 'optique2', plan='phare-optique2', local=0, c=0.002)
        plaque(plus(k, -s * 0.075, -0.045), cadre(-0.035, 0.035, -0.018, 0.018), 0.010, 'plastique', 'feu-orange', plan='clignotant', local=0, c=0.002)
        tuyau([c + (-0.02, -0.18, 0.0), c + (0.16, -0.18, 0.18), c + (0.16, 0.18, 0.18), c + (-0.02, 0.18, 0.0)], 0.014, 'anse', 5, plan='tube-anse')
        retroviseur(p(0.90, s * 1.40), s, 0.26, 0.16, ((0.02, 0.06, 0.22), (0.0, 0.06, 0.12)))
        manille(np.array((3.36, s * 0.72, 0.84)), (1, 0, -0.2), 0.062)
        bavette((3.40, s * 1.33, 1.02), 1, 0.30)
        # Câble de remorquage couché sur le garde-boue, ses deux cosses.
        c = [np.array((3.02 - 0.10 * k, s * (1.36 + 0.03 * math.sin(k)), 1.262 + 0.0195 * k)) for k in range(14)]
        tuyau(c, 0.018, 'cable', 6, plan='cable')
        for a, b in ((c[1], c[0]), (c[-2], c[-1])):
            d = (b - a) / np.linalg.norm(b - a)
            barre(b - d * 0.10, b + d * 0.02, 0.028, 'charniere', 7)
            plaque(face(b + d * 0.07 - (0, 0, 0.018), d, (0, 1, 0) if d[0] > 0 else (0, -1, 0)), rond(0.052, 10), 0.034, 'charniere', plan='cosse')
    n = face((3.24, 0.0, 0.86), (0, 1, 0), (0.36, 0, 0.30))
    immatriculation(plus(n, 0.0, 0.05, 0.004), 0.055, 0.25)
    for s in (1, -1):
        plaque(plus(n, s * 0.62, 0.0, 0.0), cadre(-0.10, 0.10, -0.12, 0.12, 0.02), 0.045, 'caisse', plan='chape', c=0.010)


def plage_arriere():
    """Grilles du groupe motopropulseur, trappes, poignées, échappement ; coffres et feux à l'arrière."""
    f = face((-1.10, 0.0, 1.513), (2.2, 0, -0.05), (0, 1, 0))
    q = lambda K, e, sorte, dessus=None, h0=0.0, **k: plaque(plus(f, 0, 0, h0), [(x + 1.10, y) for x, y in K], e, sorte, dessus, **k)
    for s in (1, -1):
        K = [(-2.10, 0.12), (-1.24, 0.12), (-1.24, 1.02), (-2.10, 1.02)]
        K = [(x, s * y) for x, y in (K if s > 0 else K[::-1])]
        q(K, 0.045, 'caisse', plan=f'cadre-radiateur{s}', c=0.012, pas=(1, 1))
        tourne(f((-1.67 + 1.10, s * 0.57, 0.040)), (0, 0, 1), [(0, 0.0), (0, 0.385), (0.030, 0.385), (0.040, 0.355)], 'charniere', 30, 'ventilateur')
        plaque(plus(f, -1.67 + 1.10, s * 0.57, 0.046), rond(0.350, 28), 0.006, 'ouie', 'helice', plan='helice', local=0, c=0.001)
        K = [(-3.18, 0.66), (-2.24, 0.66), (-2.24, 1.42), (-3.18, 1.42)]
        q([(x, s * y) for x, y in (K if s > 0 else K[::-1])], 0.030, 'caisse', 'grille', plan=f'grille-ar{s}', c=0.008, pas=(1, 1))
        for x in (-2.95, -2.70, -2.45):
            barre(f((x + 1.10, s * 0.70, 0.034)), f((x + 1.10, s * 1.38, 0.034)), 0.016, 'charniere', 5)
        for x in (-1.40, -1.95, -2.40, -3.05):
            anse(f((x + 1.10 - 0.08, s * 1.10, 0.03)), f((x + 1.10 + 0.08, s * 1.10, 0.03)), 0.05, (0, 0, 1), 0.011)
    q([(-3.18, -0.56), (-2.24, -0.56), (-2.24, 0.56), (-3.18, 0.56)], 0.035, 'caisse', plan='trappe-moteur', c=0.010, pas=(1, 1))
    persiennes(plus(f, -2.70 + 1.10, 0.0, 0.034), -0.34, 0.34, -0.42, 0.42, 9, 'caisse', e=0.020, plan='ouie-moteur')
    # Face arrière : grande grille d'échappement, coffres, feux, crochet, câbles en croix.
    r = face((-3.445, 0.0, 0.58), (0, -1, 0), (0, 0, 1))
    plaque(r, cadre(-0.98, 0.98, 0.04, 0.84, 0.05), 0.040, 'caisse', plan='plaque-ar', c=0.012, pas=(2, 1))
    persiennes(plus(r, 0, 0, 0.038), -0.86, -0.10, 0.36, 0.78, 6, 'echappement', e=0.045, plan='echappement')
    plaque(plus(r, 0, 0, 0.038), cadre(0.06, 0.86, 0.36, 0.78, 0.03), 0.030, 'caisse', plan='porte-ar', c=0.008)
    for u in (0.20, 0.72):
        barre(r((u - 0.06, 0.78, 0.07)), r((u + 0.06, 0.78, 0.07)), 0.024, 'charniere', 6)
    tourne(r((0, 0.16, 0.03)), (-1, 0, 0), [(0, 0.0), (0, 0.13), (0.03, 0.13), (0.05, 0.06), (0.14, 0.05), (0.16, 0.08), (0.20, 0.08), (0.21, 0.0)], 'charniere', 16, 'crochet')
    for s in (1, -1):
        manille(np.array((-3.47, s * 0.62, 0.68)), (-1, 0, -0.1), 0.065)
        g = plus(r, s * 1.32, 0.64)
        pave(repere(g((0, 0, 0))), -0.10, 0.0, -0.20, 0.20, -0.10, 0.16, 'caisse', 'caisse', 'caisse', plan='boite-feux', pas=(1, 1))
        for e, c in ((-0.11, 'feu-rouge'), (0.02, 'feu-orange'), (0.13, 'feu-rouge')):
            plaque(plus(g, e * s, 0.03, 0.098), rond(0.044, 12), 0.022, 'plastique', c, plan='rond-' + c, local=0, c=0.004)
        bavette((-3.43, s * 1.36, 1.02), -1, 0.36)
        tuyau([r((s * (0.62 - 1.2 * a), 0.12 + 0.17 * a, 0.055 + 0.02 * (s > 0))) for a in np.linspace(0, 1, 9)], 0.018, 'cable', 6, plan='cable')
    immatriculation(plus(r, 0.46, 0.27, 0.042), 0.050, 0.24)


def futs():
    """Deux réservoirs largables à l'arrière, sur leurs berceaux."""
    for s in (1, -1):
        c = np.array((-3.78, s * 0.80, 1.22))
        a = [(0, 0.0), (0, 0.255), (0.02, 0.27), (0.30, 0.27), (0.315, 0.285), (0.33, 0.27), (0.66, 0.27), (0.675, 0.285), (0.69, 0.27), (0.98, 0.27), (1.00, 0.255), (1.00, 0.0)]
        tourne(c - (0, 0.50, 0), (0, 1, 0), a, 'fut', 22, 'fut', (1, 2))
        for y in (-0.30, 0.30):
            tuyau([c + (0.29 * math.cos(b), y, 0.29 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 17)], 0.012, 'plastique', 4, plan='sangle')
            poutre((-3.44, c[1] + y, 0.98), (-3.98, c[1] + y, 0.93), 0.06, 0.05, 'caisse', plan='berceau-fut')


def corps(xlr):
    """Caisse de tourelle : joues épaisses de part et d'autre du masque, flancs inclinés, nuque longue."""
    A = np.array([(-2.42, -1.18), (0.45, -1.18), (1.30, -0.84), (1.30, 0.84), (0.45, 1.18), (-2.42, 1.18)])
    B = np.array([(-2.62, -1.42), (0.50, -1.50), (1.50, -1.00), (1.50, 1.00), (0.50, 1.50), (-2.62, 1.42)])
    C = np.array([(-2.60, -1.40), (0.48, -1.47), (1.46, -0.98), (1.46, 0.98), (0.48, 1.47), (-2.60, 1.40)])
    H = np.array([(-2.50, -1.20), (0.24, -1.26), (0.74, -0.90), (0.74, 0.90), (0.24, 1.26), (-2.50, 1.20)])
    pans(O, [(0.02, A), (0.16, B), (0.46, C), (TOIT, H)], 'tourelle', 'corps', pas=(1, 1))
    tourne(O - (0, 0, 0.05), (0, 0, 1), [(0, 0.0), (0, 1.16), (0.08, 1.16), (0.09, 0.0)], 'passage', 32, 'circulaire', (1, 2))
    # Joues : modules rapportés, en saillie sur le corps, un pan rentrant vers le masque.
    for s in (1, -1):
        m = lambda c, s=s: [(x, s * y) for x, y in (c if s > 0 else c[::-1])]
        L_ = [(0.08, m([(1.20, 0.36), (1.86, 0.40), (1.76, 1.00), (0.56, 1.36)])), (0.36, m([(1.20, 0.36), (2.16, 0.42), (1.96, 1.10), (0.56, 1.53)])),
              (0.56, m([(1.00, 0.36), (2.00, 0.42), (1.82, 1.04), (0.50, 1.47)])), (TOIT + 0.012, m([(0.30, 0.36), (1.00, 0.40), (0.94, 0.92), (0.28, 1.285)]))]
        pans(O, L_, 'tourelle', f'joue{s}', pas=(1, 1))
    # Niche du masque, sombre.
    plaque(face(O + (1.42, 0.0, 0.12), (0, 1, 0), (-0.30, 0, 0.66)), cadre(-0.36, 0.36, 0.0, 0.72), 0.012, 'ouie', plan='niche', c=0.002)


def toit_tourelle(xlr):
    z = O[2] + TOIT
    f = face((O[0], 0.0, z), (1, 0, 0), (0, 1, 0))
    # Chef à bâbord, couronne de huit épiscopes ; tireur à tribord.
    c = np.array((O[0] - 0.30, 0.56, z))
    tourne(c - (0, 0, 0.02), (0, 0, 1), [(0, 0.0), (0, 0.40), (0.07, 0.39), (0.11, 0.31), (0.11, 0.0)], 'tourelle', 28, 'couronne-chef', (1, 2))
    tourne(c + (0, 0, 0.08), (0, 0, 1), [(0, 0.0), (0, 0.27), (0.04, 0.265), (0.055, 0.21), (0.065, 0.0)], 'tourelle', 24, 'trappe-chef', (1, 2))
    barre(c + (-0.29, -0.09, 0.09), c + (-0.29, 0.09, 0.09), 0.032, 'charniere', 8)
    for a in range(22, 360, 45):
        r = math.radians(a)
        episcope(c + (0.43 * math.cos(r), 0.43 * math.sin(r), 0.0), a, 0.085)
    g = np.array((O[0] - 0.34, -0.52, z))
    plaque(plus(f, g[0] - O[0], g[1]), cadre(-0.34, 0.34, -0.30, 0.30, 0.12), 0.060, 'tourelle', plan='trappe-tireur', c=0.018, pas=(1, 1))
    barre(g + (-0.32, -0.10, 0.07), g + (-0.32, 0.10, 0.07), 0.030, 'charniere', 8)
    anse(g + (0.10, -0.08, 0.06), g + (0.10, 0.08, 0.06), 0.035, (0, 0, 1))
    for y in (-0.76, -0.52, -0.28):
        episcope(np.array((g[0] + 0.42, y, z)), 0, 0.085)
    # Viseur panoramique du chef : tête haute à glace, sur son embase, à bâbord avant.
    v = np.array((O[0] + 0.42, 0.72, z - 0.02))
    tourne(v, (0, 0, 1), [(0, 0.0), (0, 0.225), (0.07, 0.225), (0.09, 0.175), (0.13, 0.175), (0.13, 0.0)], 'tourelle', 20, 'embase-pano', (1, 2))
    L_ = [(0.12, rectangle(-0.17, 0.15, -0.165, 0.165)), (0.16, rectangle(-0.19, 0.18, -0.18, 0.18)), (0.44, rectangle(-0.17, 0.16, -0.17, 0.17)), (0.49, rectangle(-0.12, 0.10, -0.12, 0.12))]
    pans(v, L_, 'tourelle', 'tete-pano', pas=(1, 1))
    k = vers(v + (0.176, 0.0, 0.30), (1, 0))
    plaque(k, cadre(-0.13, 0.13, -0.11, 0.10, 0.02), 0.020, 'plastique', 'ouie', plan='face-pano', local=0, creux=(0.012, 0.012), c=0.004)
    for u, r in ((-0.050, 0.055), (0.066, 0.036)):
        plaque(plus(k, u, 0, 0.012), rond(r, 14), 0.010, 'plastique', 'lentille', plan=f'lentille{r}', local=0, c=0.003)
    # Viseur du tireur : caisson à volets, à tribord, dans la joue.
    v = np.array((O[0] + 0.98, -0.72, O[2] + 0.60))
    L_ = [(0.0, rectangle(-0.36, 0.20, -0.21, 0.21)), (0.10, rectangle(-0.36, 0.24, -0.22, 0.22)), (0.31, rectangle(-0.34, 0.19, -0.21, 0.21)), (0.35, rectangle(-0.28, 0.12, -0.16, 0.16))]
    pans(v, L_, 'tourelle', 'viseur-tireur', pas=(1, 1))
    k = vers(v + (0.228, 0.0, 0.19), (1, 0))
    plaque(k, cadre(-0.17, 0.17, -0.10, 0.10, 0.015), 0.022, 'plastique', 'ouie', plan='face-tireur', local=0, creux=(0.012, 0.014), c=0.004)
    for u, r in ((-0.080, 0.058), (0.070, 0.046)):
        plaque(plus(k, u, 0, 0.012), rond(r, 14), 0.010, 'plastique', 'lentille', plan=f'lentille{r}', local=0, c=0.003)
    # Nuque : trappe du chargeur automatique, coffres, capteur de vent, antennes.
    plaque(f, cadre(-2.36, -1.24, -0.86, 0.86, 0.06), 0.040, 'tourelle', plan='trappe-chargeur', c=0.012, pas=(2, 1))
    for y in (-0.60, 0.0, 0.60):
        barre(f((-1.27, y - 0.09, 0.045)), f((-1.27, y + 0.09, 0.045)), 0.028, 'charniere', 8)
        anse(f((-1.80, y - 0.08, 0.040)), f((-1.80, y + 0.08, 0.040)), 0.040, (0, 0, 1))
    tourne((O[0] - 1.12, 0.10, z - 0.02), (0, 0, 1), [(0, 0.0), (0, 0.075), (0.06, 0.055), (0.42, 0.020), (0.43, 0.055), (0.52, 0.055), (0.53, 0.0)], 'plastique', 10, 'capteur-vent', (1, 2))
    antenne((O[0] - 2.36, 1.06, z - 0.05), 2.2)
    antenne((O[0] - 2.36, -1.06, z - 0.05), 2.2)
    if not xlr:                                 # mitrailleuse de 7,62 sur la couronne du chef
        m = c + (0.44, -0.16, 0.0)
        barre(m, m + (0, 0, 0.24), 0.028, 'arme', 8, (1, 2))
        mitrailleuse(repere(m + (0, 0, 0.29)), '7-62')


def flancs_tourelle(xlr):
    """Coffres de nuque, lance-fumigènes en batterie, mains courantes ; panier arrière."""
    for s in (1, -1):
        g = face(O + (-0.62, s * 1.452, 0.16), (-s, 0, 0), (0, -0.02 * s, 0.30))
        for i in range(3):
            u0 = (0.14 + 0.62 * i)
            u0, u1 = u0, u0 + 0.58
            C = cadre(*((u0, u1) if s > 0 else (-u1, -u0)), 0.02, 0.50, 0.02)
            plaque(g, C, 0.150, 'tourelle', plan=f'coffre-nuque{s}', c=0.014, pas=(1, 1))
            w = (u0 + u1) / 2 * (1 if s > 0 else -1)
            plaque(plus(g, w, 0.42, 0.148), cadre(-0.05, 0.05, -0.04, 0.05, 0.01), 0.022, 'charniere', plan='grenouillere')
            anse(g((w - 0.09, 0.24, 0.148)), g((w + 0.09, 0.24, 0.148)), 0.035, (0, s, 0), 0.010)
        # Batterie de fumigènes : caisson incliné, neuf tubes.
        b = O + (-0.10, s * 1.40, 0.36)
        pans(b, [(-0.12, [(-0.44, -0.10), (0.44, -0.10), (0.44, 0.10), (-0.44, 0.10)]), (0.10, [(-0.44, -0.10), (0.44, -0.10), (0.44, 0.13), (-0.44, 0.13)]), (0.20, [(-0.44, -0.10), (0.44, -0.10), (0.44, 0.05), (-0.44, 0.05)])], 'tourelle', 'caisson-galix')
        for i in range(5):
            galix(b + (-0.34 + 0.17 * i, s * 0.06, 0.10), s * (100 - 14 * i), 32)
        for i in range(4):
            galix(b + (-0.255 + 0.17 * i, s * 0.10, -0.01), s * (96 - 14 * i), 18)
        tuyau([O + (0.42, s * 1.30, 0.66), O + (0.40, s * 1.36, 0.72), O + (-0.02, s * 1.36, 0.74), O + (-0.04, s * 1.28, 0.72)], 0.013, 'anse', 5, plan='tube-anse')
    # Panier de nuque.
    z0, z1 = O[2] + 0.14, O[2] + 0.66
    x0, x1 = O[0] - 2.62, O[0] - 3.02
    for z in (z0, (z0 + z1) / 2, z1):
        tuyau([(x0, -1.22, z), (x1, -1.16, z), (x1, 1.16, z), (x0, 1.22, z)], 0.015, 'anse', 5, plan='tube-anse')
    for y in np.linspace(-1.14, 1.14, 11):
        barre((x1, y, z0), (x1, y, z1), 0.010, 'anse', 4)
        barre((x1, y, z0), (x0, y, z0), 0.010, 'anse', 4)
    for y, g, l in ((-0.72, 4, 0.74), (0.05, 7, 0.66), (0.78, 9, 0.62)):
        sac(((x0 + x1) / 2, y, z0 + 0.17), l, 0.34, 0.32, 90, g, 'sac-toile', (2, 2), fin=False)
    tourne(((x0 + x1) / 2, -1.00, z0 + 0.44), (0, 1, 0), [(0, 0.0), (0, 0.09), (0.03, 0.115), (0.70, 0.105), (1.30, 0.118), (1.97, 0.112), (2.00, 0.09), (2.00, 0.0)], 'toile', 12, 'bache', (3, 3), lisse=True)


def canon():
    """Canon de 120 mm de 52 calibres : masque étroit, manchon isolant en quatre tronçons, collimateur de bouche."""
    q = repere(P)
    L_ = [(-0.26, [(-0.30, -0.30), (0.20, -0.28), (0.20, 0.28), (-0.30, 0.30)]), (0.0, [(-0.30, -0.32), (0.40, -0.26), (0.40, 0.26), (-0.30, 0.32)]), (0.22, [(-0.30, -0.31), (0.22, -0.27), (0.22, 0.27), (-0.30, 0.31)]),
          (0.40, [(-0.62, -0.28), (-0.26, -0.24), (-0.26, 0.24), (-0.62, 0.28)])]
    pans(P, L_, 'tourelle', 'masque', pas=(1, 1))
    profil = [(0, 0.0), (0, 0.165), (0.26, 0.150), (0.30, 0.128)]
    for x in (1.10, 1.95, 2.80, 3.62):
        profil += [(x - 0.06, 0.112), (x - 0.055, 0.122), (x + 0.0, 0.122), (x + 0.005, 0.110)]
    profil += [(4.34, 0.098), (4.35, 0.112), (4.46, 0.112), (4.47, 0.094), (4.66, 0.092), (4.66, 0.062), (4.40, 0.060), (4.40, 0.0)]
    tourne(P + (0.34, 0, 0), (1, 0, 0), profil, 'canon', 22, 'tube-120', (1, 2))
    pave(repere(P + (4.72, 0, 0.115)), -0.07, 0.07, -0.035, 0.035, -0.02, 0.07, 'plastique', 'plastique', plan='collimateur')
    # Mitrailleuse coaxiale de 12,7 à bâbord du masque.
    tourne(P + (0.24, 0.205, 0.03), (1, 0, 0), [(0, 0.0), (0, 0.045), (0.20, 0.045), (0.21, 0.020), (0.52, 0.018), (0.53, 0.028), (0.62, 0.028), (0.62, 0.0)], 'arme', 12, 'tube-coax', (1, 2))
    pave(q, 0.08, 0.40, -0.29, -0.13, -0.08, 0.10, 'tourelle', 'tourelle', 'tourelle', plan='projecteur')


def surprotection():
    """XLR : barreaux autour de la nuque et de l'arrière, brouilleurs, tourelleau téléopéré sur le toit."""
    with piece(1):
        for s in (1, -1):
            barreaux(O + (-3.10, s * 1.70, 0.12), O + (-0.75, s * 1.76, 0.12), 0.60, 7, 5, (0, s, 0))
        barreaux(O + (-3.24, -1.62, 0.12), O + (-3.24, 1.62, 0.12), 0.60, 7, 6, (-1, 0, 0))
        z = O[2] + TOIT
        for s in (1, -1):
            pave(repere((O[0] - 1.16, s * 1.02, z - 0.02)), -0.16, 0.16, -0.13, 0.13, 0.0, 0.26, 'coffre-vert', 'coffre-vert', plan='brouilleur')
            tourne((O[0] - 1.55, s * 1.04, z - 0.02), (0, 0, 1), [(0, 0.0), (0, 0.09), (0.04, 0.09), (0.05, 0.05), (0.62, 0.045), (0.66, 0.0)], 'plastique', 12, 'antenne-large', (1, 2))
        n = len(NAPPES)
        serval.tourelleau(np.array((O[0] - 0.98, -0.52, z + 0.02)), '7-62')
        for x in NAPPES[n:]:
            x.piece = 1
            # Aux deux tiers de sa taille : il est posé sur le toit d'une tourelle.
            c = np.array((O[0] - 0.98, -0.52, z))
            x.P = c + (x.P - c) * 0.78
            if x.sens.ndim > 1:
                x.sens = c + (x.sens - c) * 0.78
    for s in (1, -1):
        barreaux((-3.42, s * 1.94, 0.66), (-2.10, s * 1.94, 0.66), 0.72, 8, 4, (0, s, 0))
    barreaux((-3.78, -1.80, 0.66), (-3.78, 1.80, 0.66), 0.72, 8, 7, (-1.3, 0, 0))


def peindre_galet_char(teinte, graine):
    def f(q, flou):
        h, r, a = q.T
        t = Toile(len(q), teinte * 0.85, flou)
        p = np.stack([np.cos(a) * r, np.sin(a) * r, h], 1)
        t.pose(0.268 - r, PNEU * 0.95)
        t.trait(r - 0.262, NOIR, 0.007, 0.8)
        e = np.abs((a * 10 / (2 * math.pi)) % 1 - 0.5) * 2 * math.pi / 10 * r
        d = np.hypot(r - 0.155, e)
        t.pose(d - 0.017, teinte * 0.4); t.pose(d - 0.011, teinte * 1.1)
        t.trait(r - 0.100, NOIR, 0.007, 0.7)
        k = 0.45 + 0.6 * bruit(p * 7, graine) + 0.3 * bruit(p * 26, graine + 1)
        t.c += (BOUE.astype(np.float32) * 0.72 - t.c) * np.clip(k * 0.65, 0, 0.7)[:, None].astype(np.float32)
        return t.c
    return f


def peindre_canon(camo):
    def f(q, flou):
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = camo(q).astype(np.float32)
        x = q[:, 0] - P[0]
        for b in (1.34, 2.24, 3.09, 3.93):
            t.trait(x - b, NOIR, 0.006, 0.7)
        t.eclat(0.06 * bruit(q * (3, 12, 12), 3051) + 0.04 * bruit(q * 40, 3052))
        k = np.clip((x - 4.55) / 0.4, 0, 1) * 0.55                      # suie de la bouche
        t.c += (NOIR.astype(np.float32) * 0.8 - t.c) * k[:, None].astype(np.float32)
        return t.c
    return f


def peintres(xlr):
    camo = (lambda q: scorpion(q, 3011, 0.42)) if xlr else (lambda q: centre_europe(q, 3012, 1.35))
    teinte = TERRE_DE_FRANCE * 0.92 if xlr else VERT_CE
    A = serval.peintres(3000 + 40 * xlr, '6124 0518' if xlr else '6914 0077')
    v = lambda k, i, f=2.0: gris(teinte * k, 3060 + i, f)
    c = peindre_caisse(camo, 3021, details, boue=(0.4, 1.3))
    A.update({'caisse': c, 'toit': c, 'jupe': peindre_caisse(camo, 3023, None, boue=(0.55, 1.55), force=1.25), 'tourelle': peindre_caisse(camo, 3024, details_tourelle, boue=(0.2, 0.9)),
              'chenille': peindre_chenille, 'chenille-dedans': gris(ACIER * 0.55, 3031, 2.4), 'galet': peindre_galet_char(teinte, 3032), 'barbotin': gris(ACIER * 0.9, 3034, 2.6), 'canon': peindre_canon(camo),
              'cable': gris(ACIER * 1.0, 3037, 2.6), 'anse': v(0.62, 0), 'charniere': v(0.78, 1), 'grille': v(0.50, 2, 3.0), 'tube-galix': v(0.5, 3), 'barreau': v(0.80, 4), 'maillon': gris(ACIER * 0.80, 3035, 2.6),
              'optique': peindre_optique(0.060), 'optique2': peindre_optique(0.036), 'echappement': gris(ROUILLE * 0.45 + NOIR * 0.7, 3036, 3.0), 'fut': peindre_caisse(camo, 3025, None, boue=(0.2, 0.9)),
              'toile': peindre_toile, 'sac-toile': griffon.peindre_sac, 'passage': peindre_passage})
    return A


def peindre_toile(q, flou):
    t = Toile(len(q), np.array((98, 98, 72)) / 255, flou)
    t.eclat(0.22 * bruit(q * (14, 1.6, 14), 3041) + 0.06 * bruit(q * 45, 3042))
    return t.c


def char(xlr):
    train_de_roulement()
    loft([(0.45, rectangle(-3.00, 2.50, -0.98, 0.98)), (0.72, rectangle(-3.32, 3.10, -1.02, 1.02)), (1.00, rectangle(-3.43, 3.41, -1.02, 1.02))], 'caisse', None, 'passage', plan='bas-caisse', pas=(1, 1))
    coque(SECTIONS, sortes=('caisse', 'toit'), bouts=('caisse', 'caisse'), plan='caisse', entier=True)
    jupes(xlr); glacis(); plage_arriere()
    if not xlr:
        futs()
    with piece(1):
        corps(xlr); toit_tourelle(xlr); flancs_tourelle(xlr)
    with piece(2):
        canon()
    if xlr:
        surprotection()
    return peintres(xlr), [(TOURELLE, 2, 0, O), (CANON, 1, 1, P)]


def leclerc():
    return char(False)


def leclerc_xlr():
    return char(True)

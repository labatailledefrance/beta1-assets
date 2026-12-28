# Tenues des personnages faits par le projet (E-01) : importé par personnages.py. Un corps commun (tronc, bras,
# mains fermées, jambes, tête), des vêtements et un équipement ajoutés par rôle, une arme et sa tenue.
from contextlib import contextmanager
from armes import *

# Bariolage multi-environnement, tenue de l'armée de Terre ; teintes des autres pièces.
BME = [('978a66', 1.0), ('626842', 0.44), ('6f4f34', 0.32), ('38362a', 0.22)]
FEUILLAGE = [('5f663c', 1.0), ('7c7a4c', 0.40), ('5d4a30', 0.32), ('3b4228', 0.34)]
SOMBRE_FS = [('6f6a52', 1.0), ('4f543e', 0.46), ('5d4c38', 0.30), ('35362c', 0.24)]
PEAU, PEAU_MATE = 'b98c6e', '80583f'
GANT = '4a4436'


LEGER = False       # maillage des foules : deux fois moins d'anneaux, moins de côtés (voir `leger`)


@contextmanager
def leger():
    global LEGER
    LEGER = True
    try:
        yield
    finally:
        LEGER = False


def maille(r, n):
    """Anneaux et nombre de côtés d'une pièce, réduits pour une foule."""
    r = list(r)
    return (r[:1] + r[1:-1][::2] + r[-1:], max(6, round(n * 0.64))) if LEGER else (r, n)


def froisser(A, amp, taille=0.07, graine=0):
    """Plis d'un vêtement : écarte ou rapproche de l'axe les points des anneaux A."""
    c = A.mean(1, keepdims=True)
    return c + (A - c) * (1 + amp * (2 * bruit(A, taille, graine) - 1))[..., None]


# ---------------------------------------------------------------------------
# Corps.

TRONC = ((0.86, 0.100, 0.145), (0.91, 0.114, 0.166), (0.97, 0.114, 0.166), (1.03, 0.107, 0.156), (1.09, 0.104, 0.151),
         (1.15, 0.108, 0.155), (1.21, 0.114, 0.164), (1.27, 0.120, 0.174), (1.33, 0.123, 0.183), (1.39, 0.118, 0.186),
         (1.435, 0.106, 0.172), (1.470, 0.094, 0.144), (1.502, 0.078, 0.098), (1.530, 0.064, 0.068))


TRONC_FEMME = ((0.86, 0.104, 0.150), (0.91, 0.120, 0.174), (0.97, 0.116, 0.172), (1.03, 0.098, 0.146), (1.09, 0.088, 0.128),
               (1.15, 0.090, 0.128), (1.21, 0.106, 0.140), (1.27, 0.124, 0.152), (1.33, 0.118, 0.162), (1.39, 0.100, 0.168),
               (1.435, 0.088, 0.160), (1.470, 0.078, 0.128), (1.502, 0.064, 0.082), (1.530, 0.054, 0.056))


def tronc(c, tissu, k=1.0, z0=0.0, n=18, plis=0.05, femme=False, bas=None):
    """Buste et bassin ; `bas` : tissu sous la taille."""
    r = [t for t in (TRONC_FEMME if femme else TRONC) if t[0] >= z0]
    r, n = maille(r, n)
    A = anneaux('z', [(-0.008, 0, z) for z, _, _ in r], [(a * k, b * k) for _, a, b in r], n, 2.3)
    f = tissu if bas is None else lambda P, N: np.where(P[:, 2:3] < 1.0, bas(P, N), tissu(P, N))
    c.ajouter(*tube(froisser(A, plis, 0.09)), f, poids_tronc, 85)


def manche(c, tissu, k=1.0, y1=0.705, n=11, plis=0.10):
    r = ((0.115, 0.066, 0.052), (0.160, 0.072, 0.066), (0.215, 0.069, 0.069), (0.265, 0.064, 0.065), (0.320, 0.060, 0.060),
         (0.375, 0.057, 0.057), (0.425, 0.057, 0.057), (0.462, 0.057, 0.056), (0.500, 0.056, 0.055), (0.545, 0.055, 0.054),
         (0.590, 0.051, 0.050), (0.640, 0.046, 0.045), (0.680, 0.043, 0.042), (0.705, 0.038, 0.037))
    r, n = maille([t for t in r if t[0] <= y1 + 1e-6], n)
    A = anneaux('y', [(-0.010, y, np.interp(y, (0.115, 0.160, 0.215), (1.400, 1.419, 1.432))) for y, _, _ in r], [(a * k, b * k) for _, a, b in r], n)
    c.ajouter(*tube(froisser(A, plis, 0.055, 2)), tissu, poids_bras, 85)


def main_(c, gant, peau=None):
    """Main gauche fermée sur ce qu'elle tient ; les doigts découverts si `peau`."""
    p = np.array((-0.010, 0.722, 1.435))
    A = anneaux('y', p + np.array([(0, d, z) for d, z in ((-0.030, 0), (0.010, 0), (0.045, 0.002), (0.082, 0.002))]),
                [(0.031, 0.027), (0.030, 0.022), (0.040, 0.020), (0.042, 0.016)], 8, 2.6)
    c.ajouter(*tube(A), gant, 'maing')
    for k in range(4):
        x = 0.031 - 0.0205 * k
        l = (1.0, 1.06, 1.0, 0.86)[k]
        q = [(x, 0.078, 0.004), (x, 0.112 * l + 0.002, 0.000), (x, 0.132 * l, -0.024), (x, 0.124 * l, -0.052), (x, 0.098, -0.060)]
        c.ajouter(*fil(p + np.array(q), (0.0112, 0.0112, 0.0105, 0.0100, 0.0085), 5), peau or gant, 'maing', 100)
    q = [(0.026, 0.018, -0.006), (0.046, 0.050, -0.020), (0.044, 0.080, -0.042), (0.036, 0.104, -0.056)]
    c.ajouter(*fil(p + np.array(q), (0.014, 0.0135, 0.012, 0.009), 6), peau or gant, 'maing', 100)


def main_molle(c, peau):
    """Main légère, doigts d'un seul tenant et repliés, pouce écarté."""
    p = np.array((-0.010, 0.722, 1.435))
    A = anneaux('y', p + np.array([(0, -0.030, 0), (0, 0.040, 0), (0, 0.082, -0.004), (0, 0.120, -0.016), (0, 0.146, -0.044)]),
                [(0.028, 0.025), (0.036, 0.018), (0.038, 0.015), (0.034, 0.012), (0.026, 0.008)], 6, 2.8)
    c.ajouter(*tube(A), peau, 'maing', 70)
    c.ajouter(*fil(p + np.array([(0.020, 0.020, 0), (0.054, 0.062, -0.018), (0.062, 0.104, -0.034)]), (0.015, 0.012, 0.007), 4), peau, 'maing', 100)


def main_ouverte(c, peau):
    p = np.array((-0.010, 0.722, 1.435))
    A = anneaux('y', p + np.array([(0, d, z) for d, z in ((-0.030, 0), (0.010, 0), (0.045, -0.002), (0.085, -0.006))]),
                [(0.028, 0.024), (0.028, 0.019), (0.039, 0.016), (0.040, 0.013)], 8, 2.6)
    c.ajouter(*tube(A), peau, 'maing')
    for k in range(4):
        x, l = 0.030 - 0.020 * k, (0.92, 1.0, 0.94, 0.78)[k]
        q = [(x, 0.080, -0.006), (x * 1.05, 0.080 + 0.042 * l, -0.014), (x * 1.05, 0.080 + 0.085 * l, -0.034)]
        c.ajouter(*fil(p + np.array(q), (0.0098, 0.0094, 0.0070), 5), peau, 'maing', 100)
    c.ajouter(*fil(p + np.array([(0.022, 0.012, -0.004), (0.048, 0.048, -0.016), (0.056, 0.082, -0.026)]), (0.013, 0.012, 0.0085), 5), peau, 'maing', 100)


def jambe(c, tissu, k=1.0, n=13, plis=0.085, z1=0.0, blouse=True):
    r = ((0.955, 0.100, 0.084, 0.080), (0.900, 0.106, 0.092, 0.088), (0.840, 0.104, 0.094, 0.094), (0.770, 0.097, 0.088, 0.096),
         (0.700, 0.090, 0.081, 0.097), (0.630, 0.083, 0.076, 0.098), (0.570, 0.078, 0.073, 0.099), (0.520, 0.077, 0.072, 0.100),
         (0.470, 0.075, 0.070, 0.100), (0.410, 0.075, 0.069, 0.100), (0.350, 0.074, 0.067, 0.100), (0.295, 0.071, 0.064, 0.100),
         (0.250, 0.072, 0.065, 0.100), (0.215, 0.070, 0.063, 0.100), (0.190, 0.054, 0.049, 0.100))
    if not blouse:
        r = r[:12] + ((0.230, 0.070, 0.064, 0.100), (0.160, 0.070, 0.066, 0.100), (0.095, 0.074, 0.068, 0.100), (0.055, 0.078, 0.069, 0.100))
    r, n = maille([t for t in r if t[0] >= z1], n)
    x = lambda z: np.interp(z, (0.08, 0.30, 0.50, 0.93), (-0.012, -0.010, 0.006, 0.0))
    A = anneaux('z', [(x(z), y, z) for z, _, _, y in r], [(a * k, b * k) for _, a, b, _ in r], n)
    c.ajouter(*tube(froisser(A, plis, 0.065, 4)), tissu, poids_jambe, 85)


def botte(c, cuir, semelle, haut=0.235):
    r = [(haut, -0.010, 0.056, 0.049), (0.170, -0.012, 0.050, 0.044), (0.120, -0.010, 0.052, 0.042), (0.080, -0.002, 0.062, 0.043)]
    m = 6 if LEGER else 10
    A = anneaux('z', [(x, 0.100, z) for z, x, _, _ in r], [(a, b) for _, _, a, b in r], m)
    c.ajouter(*tube(A, (not LEGER, not LEGER)), cuir, poids_jambe)
    r = [(-0.082, 0.024, 0.060, 0.03), (-0.068, 0.036, 0.084, 0.02), (-0.015, 0.040, 0.112, 0.02), (0.045, 0.043, 0.104, 0.02), (0.095, 0.048, 0.080, 0.02),
         (0.140, 0.049, 0.064, 0.02), (0.172, 0.042, 0.054, 0.02), (0.192, 0.024, 0.042, 0.025)]
    if LEGER:
        r = [r[k] for k in (0, 2, 4, 6, 7)]
    A = anneaux('x', [(x, 0.102, (h + b) / 2) for x, _, h, b in r], [(l, (h - b) / 2) for _, l, h, b in r], m, 2.8)
    c.ajouter(*tube(A), cuir, 'piedg')
    A = anneaux('x', [(x * 1.02, 0.102, 0.0135) for x, *_ in r], [(l * 1.08, 0.0135) for _, l, _, _ in r], 4 if LEGER else 8, 5, np.pi / 4 if LEGER else 0)
    c.ajouter(*tube(A), semelle, 'piedg', 60)
    for z in (0.110, 0.135, 0.160) if haut > 0.2 and not LEGER else ():          # laçage
        c.ajouter(*pave((0.050 - (z - 0.11) * 0.10, 0.100, z), (0.012, 0.050, 0.008)), semelle, 'tibiag' if z > 0.12 else 'piedg')


TETE = ((1.570, 0.040, 0.030, 0.030), (1.586, 0.034, 0.058, 0.047), (1.606, 0.022, 0.076, 0.058), (1.630, 0.013, 0.087, 0.066),
        (1.655, 0.008, 0.093, 0.071), (1.680, 0.005, 0.096, 0.074), (1.705, 0.002, 0.099, 0.076), (1.735, -0.002, 0.098, 0.076),
        (1.765, -0.005, 0.087, 0.067), (1.788, -0.007, 0.062, 0.048), (1.800, -0.008, 0.028, 0.022))


def tete(c, peau, cheveux=None, barbe=None, yeux=True, crane=True):
    """Tête : visage, nez, oreilles, yeux ; chevelure en calotte (`cheveux` : couleur), barbe."""
    p = lin(peau)
    ch, ba = (None if h is None else lin(h) for h in (cheveux, barbe))

    def couleur(P, N):
        x, y, z = P.T
        t = np.tile(p, (len(P), 1)) * (0.94 + 0.12 * bruit(P, 0.03))[:, None]
        bouche = (np.abs(z - 1.612) < 0.007) & (x > 0.07) & (np.abs(y) < 0.03)
        joue = np.exp(-(((np.abs(y) - 0.045) / 0.02) ** 2 + ((z - 1.645) / 0.02) ** 2)) * (x > 0.05)
        t = t * (1 + joue[:, None] * (0.05, -0.04, -0.04))
        t[bouche] = p * (0.62, 0.42, 0.42)
        if ba is not None:
            t[(z < 1.632) & (x > -0.01) & ~bouche] = ba
        if ch is not None:
            t[(z > 1.738 - 0.0 * x) & (x > 0.04) | (z > 1.655) & (x < 0.012) | (z > 1.60) & (x < -0.045)] = ch
        return t
    n = 16
    A = anneaux('z', [(x, 0, z) for z, x, _, _ in TETE], [(a, b, 2.15) for _, _, a, b in TETE], n)
    for k, d in ((3, 0.005), (4, 0.021), (5, 0.012), (6, 0.004)):       # nez, arcades, menton
        A[k, 0, 0] += d
    for k, d in ((5, 0.008), (4, 0.003)):                               # orbites
        A[k, [1, 2, 14, 15], 0] -= d
    A[1, [15, 0, 1], 0] += 0.006
    c.ajouter(*tube(A), couleur, poids_tronc)
    A = anneaux('z', [(-0.010, 0, 1.480), (-0.008, 0, 1.530), (0.0, 0, 1.590)], [(0.063, 0.063), (0.056, 0.055), (0.060, 0.056)], 10)
    c.ajouter(*tube(A, (False, False)), lambda P, N: np.tile(p * 0.92, (len(P), 1)), poids_tronc)
    for s in (1, -1):
        c.ajouter(*pave((-0.005, s * 0.080, 1.668), (0.036, 0.016, 0.056), rot('X', -s * 8), 0.006), lambda P, N: np.tile(p * 0.9, (len(P), 1)), 'tete')
        if yeux:
            if yeux != 'sombres':
                c.ajouter(*pave((0.0868, s * 0.031, 1.683), (0.010, 0.022, 0.008)), uni('a99c8c', 0), 'tete')
            c.ajouter(*pave((0.0895, s * 0.030, 1.683), (0.008, 0.011, 0.009)), uni('1e1a16', 0), 'tete')
            c.ajouter(*pave((0.0920, s * 0.032, 1.698), (0.010, 0.034, 0.007), rot('X', -s * 6)), uni(cheveux or '3a2c20', 0), 'tete')


def calotte(rx, ry, rz, zc, bord, xc=-0.004, n=18, k=6, haut=88):
    """Coiffe : ellipsoïde coupé à la hauteur bord(θ)."""
    t = np.arange(n) * 2 * np.pi / n
    f0 = np.arcsin(np.clip((bord(t) - zc) / rz, -0.95, 0.95))
    A = np.zeros((k + 1, n, 3))
    for i in range(k + 1):
        f = f0 + (np.radians(haut) - f0) * i / k
        A[i] = np.stack((xc + rx * np.cos(t) * np.cos(f), ry * np.sin(t) * np.cos(f), zc + rz * np.sin(f)), 1)
    return A


# ---------------------------------------------------------------------------
# Équipement du combattant.


def casque(c, tissu, rails=True, lunettes=True, jvn=False, coupe_haute=False):
    """Casque composite et son couvre-casque, rails, support de lunettes de vision nocturne, jugulaire."""
    bas = (1.728, 1.712, 1.690) if coupe_haute else (1.726, 1.668, 1.655)
    bord = lambda t: np.interp(np.abs((t + np.pi) % (2 * np.pi) - np.pi), (0.0, 0.75, 1.25, 2.1, np.pi), (bas[0], bas[0] - 0.004, bas[1], bas[1], bas[2]))
    A = calotte(0.128, 0.108, 0.140, 1.700, bord)
    A[0] += (A[0] - A[0].mean(0)) * 0.03 * (1, 1, 0)
    A = np.concatenate((((A[0] - A[0].mean(0)) * (0.90, 0.90, 1) + A[0].mean(0))[None], A))
    c.ajouter(*tube(froisser(A, 0.012, 0.05), (False, True)), tissu, 'tete', 45)
    a = Arme(c, 'tete')
    noir = SORTES[NOIR]
    if rails:
        for s in (1, -1):
            a.pose(pave((-0.010, s * 0.113, 1.722), (0.115, 0.012, 0.022), rot('X', -s * 8), 0.004), noir)
            a.pose(pave((-0.030, s * 0.117, 1.700), (0.030, 0.014, 0.036), rot('X', -s * 8), 0.004), noir)
    a.pose(pave((0.122, 0, 1.748), (0.016, 0.040, 0.046), rot('Y', -24), 0.004), noir)
    if jvn:
        a.pose(pave((0.136, 0, 1.790), (0.030, 0.036, 0.034), rot('Y', -30), 0.005), noir)
        for s in (1, -1):
            a.cyl((0.112, s * 0.032, 1.812), (0.158, s * 0.036, 1.872), 0.019, NOIR, 9)
            a.cyl((0.156, s * 0.036, 1.870), (0.160, s * 0.036, 1.876), 0.015, 'verre', 8)
    a.pose(pave((-0.128, 0, 1.722), (0.030, 0.066, 0.040), rot('Y', 12), 0.006), tissu if not jvn else noir)
    for s in (1, -1):
        c.ajouter(*bande([(0.012, s * 0.104, 1.690), (0.026, s * 0.082, 1.640), (0.050, s * 0.050, 1.584), (0.062, 0, 1.566)],
                         [(0, s, 0), (0.2, s, 0), (0.4, s, -0.6), (0.4, 0, -1)], 0.014, 0.003), noir, 'tete')
    if lunettes:
        t = np.radians(np.linspace(-68, 68, 11))
        g = np.stack([np.stack((0.004 + r * np.cos(t), r * 0.80 * np.sin(t), np.full(11, z) - 0.006 * np.abs(np.sin(t))), 1)
                      for r, z in ((0.098, 1.664), (0.107, 1.668), (0.108, 1.690), (0.106, 1.706), (0.096, 1.708))], 1)
        c.ajouter(*tube(g), uni('1b2226', 0.05), 'tete', 60)


def ecouteurs(c, sorte):
    a = Arme(c, 'tete')
    for s in (1, -1):
        a.cyl((-0.006, s * 0.070, 1.672), (-0.006, s * 0.106, 1.672), 0.036, sorte, 10, 0.028)
    a.fil([(0.030, 0.092, 1.650), (0.075, 0.066, 1.618), (0.104, 0.026, 1.610)], 0.0045, NOIR, 4)


def foulard(c, couleur, k=1.0):
    A = anneaux('z', [(0.0, 0, z) for z in (1.472, 1.492, 1.520, 1.548, 1.562)],
                [(0.086 * k, 0.092 * k), (0.092 * k, 0.090 * k), (0.086 * k, 0.082 * k), (0.078 * k, 0.074 * k), (0.066, 0.064)], 13)
    c.ajouter(*tube(froisser(A, 0.10, 0.035, 9), (False, False)), couleur, poids_tronc)


GILET = {'poitrine': 0.72, 'torse': 0.28}


def poche(c, x, y, z, dim, couleur, os_=GILET, R=None, rabat=True, ch=0.009):
    """Poche cousue : corps, rabat plus sombre, bouton."""
    R = np.eye(3) if R is None else R
    c.ajouter(*pave((x, y, z), dim, R, ch), couleur, os_, 60)
    if rabat:
        h = dim[2]
        q = R @ np.array((0.002, 0, h * 0.34))
        f = lambda P, N: couleur(P, N) * 0.80
        c.ajouter(*pave(np.array((x, y, z)) + q, (dim[0] + 0.010, dim[1] + 0.006, h * 0.34), R, ch * 0.7), f, os_, 60)


def gilet(c, tissu, plaque=0.33, chargeurs=3, radio=True, sac_eau=True, ceinture=True, sangle='4d4835'):
    """Gilet pare-balles modulaire : plaques, bretelles, ceinture ventrale, porte-chargeurs, poches."""
    r = [t for t in TRONC if 1.08 <= t[0] <= 1.36]
    A = anneaux('z', [(-0.008, 0, z) for z, _, _ in r], [(a * 1.12 + 0.006, b * 1.09 + 0.004) for _, a, b in r], 18, 2.7)
    c.ajouter(*tube(froisser(A, 0.015, 0.06)), tissu, GILET, 60)
    z = 1.272
    for x, s in ((0.137, 1), (-0.150, -1)):
        c.ajouter(*pave((x, 0, z), (0.052, 0.292, plaque), rot('Y', -4 * s), 0.018), tissu, GILET, 60)
        c.ajouter(*pave((x, 0, z + plaque / 2 + 0.018), (0.044, 0.215, 0.052), rot('Y', -7 * s), 0.014), tissu, GILET, 60)
        for k in range(4):               # sangles de fixation
            c.ajouter(*pave((x + s * 0.0265, 0, z + 0.02 + 0.036 * k), (0.005, 0.262 - 0.012 * k, 0.012), rot('Y', -4 * s)), lambda P, N: tissu(P, N) * 0.72, GILET)
    for s in (1, -1):
        q = [(0.128, s * 0.092, 1.420), (0.098, s * 0.106, 1.476), (0.030, s * 0.112, 1.508), (-0.050, s * 0.110, 1.505), (-0.118, s * 0.100, 1.468), (-0.146, s * 0.090, 1.420)]
        c.ajouter(*bande(q, [(1, 0, 0.3), (0.7, 0, 0.7), (0.2, 0, 1), (-0.3, 0, 1), (-0.8, 0, 0.6), (-1, 0, 0.3)], 0.056, 0.014), tissu, 'poitrine')
    for k in range(chargeurs):
        y = (k - (chargeurs - 1) / 2) * 0.086
        poche(c, 0.186, y, 1.172, (0.044, 0.078, 0.135), tissu, rabat=False)
        c.ajouter(*pave((0.186, y, 1.250), (0.024, 0.056, 0.040), rot('Y', 6), 0.005), SORTES[POLYMERE], GILET)
    poche(c, 0.178, 0.055, 1.340, (0.030, 0.120, 0.070), tissu)
    c.ajouter(*pave((0.170, -0.078, 1.352), (0.008, 0.080, 0.018)), uni('3a3a2c', 0), GILET)               # bande patronymique
    poche(c, 0.030, 0.196, 1.172, (0.110, 0.050, 0.130), tissu, {'torse': 0.8, 'poitrine': 0.2})
    poche(c, 0.030, -0.196, 1.180, (0.100, 0.046, 0.110), tissu, {'torse': 0.8, 'poitrine': 0.2})
    if radio:
        a = Arme(c, 'poitrine')
        a.pose(pave((-0.080, 0.180, 1.250), (0.060, 0.042, 0.150), None, 0.008), tissu)
        a.pose(pave((-0.080, 0.180, 1.336), (0.046, 0.032, 0.030), None, 0.005), NOIR)
        a.fil([(-0.090, 0.180, 1.345), (-0.100, 0.182, 1.44), (-0.115, 0.180, 1.60)], 0.0045, NOIR, 4)
        a.fil([(-0.070, 0.176, 1.350), (0.030, 0.128, 1.505), (0.130, 0.070, 1.430)], 0.0045, NOIR, 4)
        a.pose(pave((0.150, 0.070, 1.430), (0.022, 0.040, 0.052), None, 0.006), NOIR)
    if sac_eau:
        c.ajouter(*pave((-0.205, 0, 1.290), (0.068, 0.205, 0.330), None, 0.024), tissu, GILET, 60)
        c.ajouter(*pave((-0.246, 0, 1.245), (0.030, 0.150, 0.150), None, 0.012), lambda P, N: tissu(P, N) * 0.9, GILET, 60)
        c.ajouter(*bande([(-0.200, 0.05, 1.455), (0.0, 0.085, 1.522), (0.150, 0.060, 1.400)], [(-0.4, 0, 1), (0, 0, 1), (1, 0, 0.4)], 0.014, 0.010), SORTES[NOIR], 'poitrine')
    if ceinture:
        ceinturon(c, tissu, sangle=sangle)


def ceinturon(c, tissu, etui=True, sangle='4d4835'):
    A = anneaux('z', [(-0.008, 0, z) for z in (0.985, 0.990, 1.030, 1.035)], [(0.122, 0.174), (0.128, 0.180), (0.126, 0.177), (0.120, 0.170)], 16, 2.4)
    c.ajouter(*tube(A), uni(sangle, 0.1), {'bassin': 0.6, 'ventre': 0.4}, 40)
    h = {'bassin': 0.8, 'ventre': 0.2}
    poche(c, -0.040, 0.192, 0.985, (0.115, 0.048, 0.120), tissu, h)                    # sacoche
    poche(c, -0.138, 0.070, 0.990, (0.050, 0.120, 0.105), tissu, h)                     # trousse individuelle
    c.ajouter(*pave((-0.165, 0.070, 1.000), (0.004, 0.036, 0.012)), uni('b02a24', 0), h)
    c.ajouter(*pave((-0.165, 0.070, 1.000), (0.004, 0.012, 0.036)), uni('b02a24', 0), h)
    poche(c, -0.130, -0.085, 0.985, (0.060, 0.090, 0.130), tissu, h)                    # gourde
    if etui:
        a = Arme(c, 'cuissed')
        a.pose(pave((0.010, -0.196, 0.835), (0.082, 0.028, 0.165), None, 0.008), uni(sangle, 0.1))
        a.pose(pave((-0.006, -0.196, 0.935), (0.034, 0.026, 0.075), rot('Y', 18), 0.005), NOIR)
        c.ajouter(*bande([(0.085, -0.150, 0.82), (0.010, -0.215, 0.82), (-0.085, -0.150, 0.82)], [(1, -0.6, 0), (0, -1, 0), (-1, -0.6, 0)], 0.028, 0.005), uni(sangle, 0.1), 'cuissed')


def jambes(c, tissu, genoux=True, cuir=('54402c', '2a2521'), genou='4d4a37'):
    def une(c):
        jambe(c, tissu)
        botte(c, uni(cuir[0], 0.16), uni(cuir[1], 0.1))
        poche(c, -0.005, 0.193, 0.715, (0.130, 0.026, 0.155), tissu, 'cuisseg')
        if genoux:
            A = anneaux('z', [(0.026, 0.100, z) for z in (0.435, 0.455, 0.510, 0.565, 0.585)],
                        [(0.040, 0.040), (0.063, 0.058), (0.068, 0.062), (0.063, 0.058), (0.040, 0.040)], 10)
            c.ajouter(*tube(A), uni(genou, 0.12), poids_jambe)
            c.ajouter(*bande([(0.03, 0.166, 0.50), (-0.055, 0.150, 0.50), (-0.080, 0.100, 0.50), (-0.055, 0.050, 0.50), (0.03, 0.036, 0.50)],
                             [(0, 1, 0), (-1, 1, 0), (-1, 0, 0), (-1, -1, 0), (0, -1, 0)], 0.026, 0.004), lambda P, N: 0.8 * uni(genou, 0.1)(P, N), poids_jambe)
    c.paire(une)


def bras(c, tissu, gant=GANT, coude=True, ecusson=True, peau=None):
    def un(c):
        manche(c, tissu)
        main_(c, uni(gant, 0.12), peau and uni(peau, 0.05))
        A = anneaux('y', [(-0.010, y, 1.435) for y in (0.690, 0.700, 0.722)], [(0.040, 0.038), (0.041, 0.039), (0.036, 0.032)], 9)
        c.ajouter(*tube(A), uni(gant, 0.12), 'maing')
        poche(c, -0.010, 0.300, 1.494, (0.090, 0.105, 0.012), tissu, poids_bras, rabat=False, ch=0.004)
        if coude:
            A = anneaux('y', [(-0.030, y, 1.435) for y in (0.415, 0.430, 0.465, 0.500, 0.515)],
                        [(0.022, 0.030), (0.042, 0.044), (0.047, 0.050), (0.042, 0.044), (0.022, 0.030)], 9)
            c.ajouter(*tube(A), uni('4d4a37', 0.12), poids_bras)
    c.paire(un)
    if ecusson:                 # drapeau de l'épaule gauche
        for k, t in enumerate(('22377f', 'e2e4e2', 'b8262c')):
            c.ajouter(*pave((0.012 - 0.022 * k, 0.285, 1.502), (0.022, 0.044, 0.004)), uni(t, 0), poids_bras)


def sac_a_dos(c, tissu, h=0.46, l=0.30, p=0.17, tapis=True, x=-0.215):
    f = 'poitrine'
    z = 1.075 + h / 2
    c.ajouter(*pave((x - p / 2, 0, z), (p, l, h), rot('Y', 3), 0.035), tissu, f, 60)
    c.ajouter(*pave((x - p / 2 - 0.004, 0, z + h / 2 + 0.018), (p * 1.04, l * 1.02, 0.070), rot('Y', 5), 0.026), lambda P, N: tissu(P, N) * 0.85, f, 60)
    poche(c, x - p - 0.026, 0, z - 0.055, (0.058, l * 0.72, h * 0.46), tissu, f, ch=0.016)
    for s in (1, -1):
        poche(c, x - p / 2, s * (l / 2 + 0.026), z - 0.06, (p * 0.72, 0.056, h * 0.50), tissu, f, ch=0.015)
        c.ajouter(*bande([(x - p - 0.004, s * l * 0.30, z - h / 2 + 0.03), (x - p - 0.006, s * l * 0.30, z + h * 0.30), (x - p * 0.8, s * l * 0.30, z + h / 2 + 0.055), (x + 0.02, s * l * 0.30, z + h / 2 + 0.05)],
                         [(-1, 0, 0), (-1, 0, 0), (-0.6, 0, 1), (0, 0, 1)], 0.022, 0.005), SORTES[NOIR], f)
    if tapis:
        c.ajouter(*fil([(x - p / 2, -l * 0.56, z - h / 2 - 0.045), (x - p / 2, l * 0.56, z - h / 2 - 0.045)], 0.052, 11), uni('5b5a42', 0.12), 'torse', 50)


# ---------------------------------------------------------------------------
# Tenue de l'arme.


def tenir(prises, ou, sens, dessus=(0, 0, 1), balance=0.0, os_='arme'):
    """Arme tenue devant soi : poignée au point `ou` et canon selon `sens`, au repos, dans le repère de la poitrine."""
    d = unite(np.array(sens, float))
    z = unite(np.array(dessus, float) - d * np.dot(d, dessus))
    R0 = np.stack((d, np.cross(z, d), z), 1)

    def f(R, Q, t):
        ip = RANG['poitrine']
        Rp = R[ip]
        s = math.sin(2 * math.pi * t)
        Ra = Rp @ rot('X', balance * s) @ R0
        placer(R, Q, prises, Ra, Q[ip] + Rp @ (np.array(ou) - JOINT['poitrine'] + (0, 0.0008 * balance * s, 0.0012 * balance * abs(s))), os_)
    return f


def epauler(prises, secousses=3, hanche=False):
    """Arme épaulée, canon à l'horizontale vers l'avant ; recul à chaque coup."""
    def f(R, Q, t):
        k = (t * secousses) % 1.0
        r = math.exp(-4.5 * k) if secousses else 0.0
        Ra = rot('Y', -1.6 * r)
        S = Q[RANG['brasd']]
        if hanche:
            o = S + (0.13, 0.02, -0.36)
        else:
            o = S + np.array((0.055, 0.050, 0.048)) - Ra @ np.array(prises['epaule'])
        placer(R, Q, prises, Ra, o - (0.016 * r, 0, 0))
    return f


def placer(R, Q, prises, Ra, o, os_='arme'):
    """Pose l'arme (ou l'objet `os_`) en o, tournée de Ra, puis les deux mains sur ses prises."""
    R[RANG[os_]], Q[RANG[os_]] = Ra, o
    incl = np.array((0, 0, 1.0)) if prises.get('libre') else unite(np.array((0.34, 0, 0.94)))    # poignée droite ou inclinée
    av = np.array((incl[2], 0, -incl[0]))
    Rd = Ra @ rot_main('d', av, incl)
    pd = o + Ra @ np.array((-0.016, 0, -0.042)) - Rd @ (PRISE * (1, -1, 1))
    plier(R, Q, 'd', pd, Rd, np.array((-0.35, -0.55, -0.75)))
    if prises.get('dessous'):
        Rg = Ra @ rot_main('g', (0.62, -0.78, 0.0), (0.78, 0.62, 0.0))
        g = np.array(prises['gauche']) + (0, 0, -0.012)
    else:
        Rg = Ra @ rot_main('g', prises.get('doigts', (1, 0, 0)), (0, 0, 1))
        g = np.array(prises['gauche'])
    e = plier(R, Q, 'g', o + Ra @ g - Rg @ PRISE, Rg, np.array((-0.10, 0.45, -0.88)))
    ECARTS.append(e)


ECARTS = []         # allonges manquantes du bras gauche (m), pour le contrôle


def buste(lacet, penche=6, tete=(0, 0, 0)):
    """Prépare une image : buste tourné de `lacet` degrés et penché vers l'avant, tête droit devant (roulis, tangage, lacet)."""
    def f(R):
        for n, k in (('ventre', 0.35), ('torse', 0.7), ('poitrine', 1.0), ('claviculeg', 1.0), ('claviculed', 1.0)):
            R[RANG[n]] = rot('Z', lacet * k) @ rot('Y', penche * k)
        R[RANG['cou']] = rot('Z', lacet * 0.4) @ rot('Y', penche)
        R[RANG['tete']] = rot('Z', tete[2]) @ rot('Y', tete[1]) @ rot('X', tete[0])
    return f


def lacher(prises, tenue):
    """Chute : l'arme quitte les mains et finit à plat à côté du corps."""
    def f(R, Q, t):
        bras = {n: R[RANG[n]].copy() for n in ('brasg', 'avantbrasg', 'maing', 'brasd', 'avantbrasd', 'maind')}
        tenue(R, Q, 0.0)
        k = float(marche(t, 0.05, 0.45))
        for n in bras:                       # des mains sur l'arme aux bras qui tombent
            a, b = (mathutils.Matrix(m.tolist()).to_quaternion() for m in (R[RANG[n]], bras[n]))
            R[RANG[n]] = np.array(a.slerp(b, k).to_matrix())
        for s in 'gd':
            Q[RANG['avantbras' + s]] = Q[RANG['bras' + s]] + R[RANG['bras' + s]] @ (JOINT['avantbras' + s] - JOINT['bras' + s])
            Q[RANG['main' + s]] = Q[RANG['avantbras' + s]] + R[RANG['avantbras' + s]] @ (JOINT['main' + s] - JOINT['avantbras' + s])
        h = float(marche(t, 0.02, 0.55))
        fin = rot('Z', -38) @ rot('X', 88)
        a, b = (mathutils.Matrix(m.tolist()).to_quaternion() for m in (R[RANG['arme']], fin))
        ia = RANG['arme']
        o = Q[ia].copy()
        if 'o' not in memoire or t == 0:
            memoire['o'] = o
        sol = np.array((0.30, -0.42, 0.035))
        R[ia] = np.array(a.slerp(b, h).to_matrix())
        Q[ia] = memoire['o'] * (1 - h) + sol * h
        Q[ia][2] = memoire['o'][2] * (1 - h * h) + sol[2] * h * h
    memoire = {}
    return f


def pendre(os_, ou, sens, dessus=(0, 0, 1), sur='poitrine'):
    """Objet accroché à `sur` : origine et axe donnés au repos."""
    d = unite(np.array(sens, float))
    z = unite(np.array(dessus, float) - d * np.dot(d, dessus))
    R0 = np.stack((d, np.cross(z, d), z), 1)

    def f(R, Q, t):
        i = RANG[sur]
        R[RANG[os_]], Q[RANG[os_]] = R[i] @ R0, Q[i] + R[i] @ (np.array(ou) - JOINT[sur])
    return f


def ranger(os_):
    """Ce que porte l'os `os_` ne se voit pas : réduit à un point dans la poitrine."""
    def f(R, Q, t):
        R[RANG[os_]], Q[RANG[os_]] = 0, Q[RANG['poitrine']]
    return f


def cacher(mouvements, os_):
    """Les `mouvements`, sans ce que porte l'os `os_`, qui ne sert qu'à un geste."""
    for m in mouvements:
        m.tenue = ensemble(m.tenue, ranger(os_)) if m.tenue else ranger(os_)
    return mouvements


# Occupants d'un véhicule ouvert, dans l'ordre des postures du protocole (`beta1-common`, `affichage::sieges`) : assis, le
# dessous du bassin est à l'origine du personnage, là où est le siège ; le servant d'une arme de bord est debout, l'origine
# à ses pieds.
ASSISE = 0.84
# Posture : bassin et buste penchés, cuisse, écart des genoux et tibia (degrés) ; main gauche depuis le siège, doigts et
# pouce ; la droite en miroir ; coude.
POSTURES = {
    'passager': (-4, 2, -80, 9, 4, (0.36, 0.125, 0.135), (1, 0, -0.30), (0, -1, 0), (-0.30, 0.55, -0.75)),
    'volant': (-6, 2, -78, 8, -22, (0.43, 0.155, 0.32), (1, 0, 0.10), (-0.35, -0.25, 0.90), (-0.30, 0.55, -0.75)),
    'guidon': (6, 20, -58, 27, 24, (0.56, 0.335, 0.265), (1, 0, -0.10), (0, -1, 0), (-0.30, 0.55, -0.75)),
    'servant': (0, 4, -7, 5, 5, (0.40, 0.075, 1.62), (0.60, 0, 0.80), (-0.60, -0.55, 0.60), (-0.10, 0.70, -0.70)),
}


def a_bord(nom, tenue=None):
    """Personnage à bord, selon une des [`POSTURES`] ; `tenue` : celle de sa marche, qui place ce qu'il porte."""
    bassin, penche, cuisse, ecart, tibia, main_, doigts, pouce, coude = POSTURES[nom]
    hanches = np.array((0.0, 0.0, 0.0 if nom == 'servant' else -ASSISE))

    def pose(R, t):
        buste(0, penche, (0, 0, 0))(R)
        R[RANG['bassin']] = rot('Y', bassin)
        for c, s in (('g', 1), ('d', -1)):
            R[RANG['cuisse' + c]] = rot('Z', s * ecart) @ rot('Y', cuisse)
            R[RANG['tibia' + c]] = rot('Z', s * ecart * 0.5) @ rot('Y', tibia)
            R[RANG['pied' + c]] = rot('Z', s * ecart * 0.5)
        return hanches

    def tenir_(R, Q, t):
        if tenue:
            tenue(R, Q, 0.0)
        # L'arme en travers de la poitrine, canon en haut.
        ip = RANG['poitrine']
        d = unite(np.array((0.20, 0.72, 0.66)))
        z = unite(np.array((0.90, -0.40, 0.10)) - d * np.dot(d, (0.90, -0.40, 0.10)))
        R[RANG['arme']] = R[ip] @ np.stack((d, np.cross(z, d), z), 1)
        Q[RANG['arme']] = Q[ip] + R[ip] @ (np.array((0.205, -0.095, 1.150)) - JOINT['poitrine'])
        for c, s in (('g', 1), ('d', -1)):
            m = np.array((1, s, 1))
            Rm = rot_main(c, np.array(doigts, float) * m, np.array(pouce, float) * m)
            plier(R, Q, c, np.array(main_) * m - Rm @ (PRISE * m), Rm, np.array(coude) * m)
    return Mouvement(None, 1, True, tenir_, None, pose, 6.0)


def ensemble(*fs):
    def f(R, Q, t):
        for g in fs:
            g(R, Q, t)
    return f


# ---------------------------------------------------------------------------
# Matériel de rôle.


def beret(c, couleur, insigne='c9b25a'):
    bord = lambda t: 1.722 + 0.006 * np.cos(t)
    A = calotte(0.106, 0.088, 0.085, 1.722, bord, k=5, haut=86)
    A[2:5] = A[2:5] * 1.0 + (A[2:5] - A[2:5].mean(1, keepdims=True)) * 0.14
    A[2:, :, 1] -= 0.022 * np.array((0.6, 1, 1.2, 1.2))[:, None]
    A[2:, :, 2] -= 0.020 * np.clip(-A[2:, :, 1] / 0.09, 0, 1.3)
    c.ajouter(*tube(froisser(A, 0.02, 0.05), (False, True)), uni(couleur, 0.10), 'tete', 80)
    B = anneaux('z', [(-0.004, 0, z) for z in (1.712, 1.728)], [(0.106, 0.086), (0.107, 0.087)], 16)
    c.ajouter(*tube(B), uni('1c1c1a', 0), 'tete')
    c.ajouter(*pave((0.082, -0.050, 1.755), (0.008, 0.026, 0.030), rot('Z', -30)), uni(insigne, 0), 'tete')


def capuche(c, tissu, visage=0.62):
    """Capuche ouverte sur le visage et sa bavette sur les épaules."""
    t = np.linspace(visage, 2 * np.pi - visage, 13)
    A = []
    for z, a, b, x in ((1.560, 0.092, 0.092, -0.004), (1.600, 0.100, 0.090, -0.004), (1.660, 0.114, 0.096, -0.004), (1.720, 0.117, 0.097, -0.006), (1.748, 0.115, 0.095, -0.007), (1.753, 0.114, 0.094, -0.007), (1.780, 0.099, 0.081, -0.008), (1.806, 0.072, 0.058, -0.010), (1.822, 0.026, 0.022, -0.010)):
        u = t if z < 1.75 else np.linspace(0, 2 * np.pi, 13)              # fermée au-dessus du front
        e = np.stack((x + a * np.cos(u), b * np.sin(u), np.full(13, z)), 1)
        i = np.stack((x + 0.90 * a * np.cos(u), 0.90 * b * np.sin(u), np.full(13, z - 0.004)), 1)
        A.append(np.concatenate((e, i[::-1])))
    c.ajouter(*tube(np.array(A)), tissu, 'tete', 80)
    B = anneaux('z', [(-0.006, 0, z) for z in (1.448, 1.490, 1.530, 1.575)], [(0.150, 0.190), (0.120, 0.135), (0.098, 0.098), (0.090, 0.088)], 16)
    c.ajouter(*tube(froisser(B, 0.05, 0.05), (False, False)), tissu, poids_tronc, 80)


def filasse(c, points, normales_, poids, teintes, longueur=(0.07, 0.15), largeur=0.013, graine=1, bas=(0, 0, -1.0)):
    """Lanières d'une tenue de camouflage : une bande effilée par point, qui pend selon `bas`."""
    g = np.random.default_rng(graine)
    for p, n in zip(points, normales_):
        d = unite(np.array(bas) + 0.16 * n + 0.20 * g.normal(size=3))
        u = unite(np.cross(d, n + 0.01))
        v = np.cross(u, d) * (1 if np.cross(u, d) @ n > 0 else -1)
        l, w = g.uniform(*longueur), largeur * g.uniform(0.7, 1.5)
        b = p + 0.004 * n
        P = np.stack((b - u * w, b + u * w, b + v * w * 0.8, b + d * l - u * w * 0.6, b + d * l + u * w * 0.6))
        k = lin(teintes[g.integers(len(teintes))]) * g.uniform(0.75, 1.2)
        c.ajouter(P, orienter(P, np.array([(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3), (0, 3, 4), (0, 4, 1)])), lambda P, N, k=k: np.tile(k, (len(P), 1)), lambda P, p=p: np.repeat(poids(p[None]), len(P), 0), 180)


def croix(c, x, y, z, a, os_, axe='x', fond=True):
    """Croix rouge sur carré blanc, face à `axe`."""
    e = 0.006 * (1 if x >= 0 else -1)
    f = lambda da, db, h, d: ((h, da, db), (x + d, y, z)) if axe == 'x' else ((da, h, db), (x, y + d, z))
    for da, db, t, h in ((a, a, 'e6e6e0', 0.006), (a * 0.72, a * 0.24, 'b3201f', 0.010), (a * 0.24, a * 0.72, 'b3201f', 0.010)):
        if t != 'e6e6e0' or fond:
            dim, o = f(da, db, h, 0)
            c.ajouter(*pave(o, dim), uni(t, 0), os_)


def bouteilles(c):
    """Réservoirs dorsaux du lance-flammes, bouteille de gaz, bâti et tuyau."""
    a = Arme(c, 'poitrine')
    tole = lambda P, N: lin('6d3a26') * (0.75 + 0.5 * bruit(P, 0.05, 4))[:, None]
    for s in (1, -1):
        a.fil([(-0.245, s * 0.092, z) for z in (1.040, 1.062, 1.100, 1.470, 1.508, 1.530)], (0.030, 0.066, 0.084, 0.084, 0.066, 0.028), tole, 12)
        a.cyl((-0.245, s * 0.092, 1.525), (-0.245, s * 0.092, 1.570), 0.016, 'laiton', 7)
        for z in (1.15, 1.42):
            a.cyl((-0.245, s * 0.092, z), (-0.245, s * 0.092, z + 0.022), 0.087, NOIR, 12)
    a.fil([(-0.345, 0, z) for z in (1.10, 1.115, 1.14, 1.38, 1.405, 1.42)], (0.014, 0.036, 0.045, 0.045, 0.036, 0.014), 'gris', 10)
    a.fil([(-0.245, -0.092, 1.565), (-0.245, 0, 1.585), (-0.245, 0.092, 1.565)], 0.009, 'laiton', 5)
    a.pave(-0.185, -0.155, 0.150, 1.06, 1.50, NOIR, 0.006)
    a.fil([(-0.24, -0.10, 1.045), (-0.20, -0.20, 1.00), (-0.06, -0.250, 1.02), (0.05, -0.250, 1.06)], 0.013, NOIR, 6)


# ---------------------------------------------------------------------------
# Vêtements civils.


def gaine(z, femme=False):
    """Demi-profondeur et demi-largeur d'un vêtement long à la hauteur z, cuisses comprises."""
    T = [t for t in (TRONC_FEMME if femme else TRONC) if t[0] > 1.0]
    zs = [0.60, 0.86, 0.93, 0.98] + [t[0] for t in T]
    e = 0.97 if femme else 1.0
    return [np.interp(z, zs, v + [t[i] for t in T]) for i, v in ((1, [0.140, 0.130, 0.122, 0.115]), (2, [0.200 * e, 0.192 * e, 0.186 * e, 0.172]))]


def poids_jupe(P):
    """Vêtement long : il suit le tronc, et les cuisses dans le bas."""
    W = poids_tronc(P)
    k = marche(-P[:, 2], -0.96, -0.66)[:, None] * 0.75
    c = np.zeros_like(W)
    g = marche(P[:, 1], -0.09, 0.09)
    c[:, RANG['cuisseg']], c[:, RANG['cuissed']] = g, 1 - g
    return W * (1 - k) + c * k


def veste(c, tissu, z0=0.86, z1=1.47, k=1.07, col=None, femme=False, n=18, ouverte=None, plis=0.045):
    """Veste ou chemise portée par-dessus le tronc, ourlet en bas ; `ouverte` : couleur de ce qui se voit dessous."""
    zs = [z0, z0 + 0.010] + [z for z in (0.80, 0.86, 0.92, 0.97, 1.03, 1.09, 1.15, 1.21, 1.27, 1.33, 1.39, 1.435, 1.470) if z0 + 0.02 < z < z1 - 0.012] + [z1]
    zs, n = maille(zs, n)
    rr = [(a * k + 0.004, b * k + 0.004) for a, b in (gaine(z, femme) for z in zs)]
    rr[0] = (rr[0][0] - 0.016, rr[0][1] - 0.016)
    A = froisser(anneaux('z', [(-0.008, 0, z) for z in zs], rr, n, 2.3), plis, 0.08, 6)
    c.ajouter(*tube(A, (False, False)), tissu, poids_jupe, 85)
    if ouverte is not None:             # ce qui se voit entre les pans
        x = [A[i][[-1, 0, 1], 0] + 0.004 for i in range(1, len(zs))]
        l = [0.026 + 0.09 * max(0, z - 1.15) for z in zs[1:]]
        g = np.array([[(np.interp(abs(y), (0, abs(A[i + 1][1, 1])), (x[i][1], x[i].min())), y, z) for y in np.linspace(-l[i], l[i], 3 if LEGER else 5)] for i, z in enumerate(zs[1:])])
        c.ajouter(*tube(np.concatenate((g, g[:, ::-1] - (0.012, 0, 0)), 1)), ouverte, poids_jupe, 60)
    if col:
        B = anneaux('z', [(-0.006, 0, z) for z in (1.452, 1.482, 1.512, 1.530)], [(0.112, 0.150), (0.094, 0.106), (0.076, 0.078), (0.070, 0.070)], 14)
        c.ajouter(*tube(B, (False, False)), col, poids_tronc, 80)


def pantalon(c, tissu, chaussure='2c2622', semelle='1a1816', femme=False, botte_=False, plis=0.07):
    def une(c):
        jambe(c, tissu, 0.96 if femme else 1.0, blouse=botte_, plis=plis)
        botte(c, uni(chaussure, 0.12), uni(semelle, 0.1), 0.30 if botte_ else 0.13)
    c.paire(une)


def bras_civils(c, tissu, peau, courtes=False, gant=None, k=1.0, poing=False):
    """Manches longues ou courtes, avant-bras nus au besoin, mains ouvertes (ou fermées)."""
    def un(c):
        if courtes:
            manche(c, uni(peau, 0.04), 0.84 * k, plis=0.02)
            manche(c, tissu, 1.10 * k, 0.375, plis=0.06)
        else:
            manche(c, tissu, k)
        h = uni(gant or peau, 0.05)
        (main_ if poing else main_ouverte)(c, h)
        if gant:
            A = anneaux('y', [(-0.010, y, 1.435) for y in (0.630, 0.640, 0.722)], [(0.040, 0.040), (0.050, 0.049), (0.036, 0.032)], 9)
            c.ajouter(*tube(A), h, poids_bras)
    c.paire(un)


def cheveux(c, couleur, longs=0.0, chignon=False, volume=1.04):
    """Chevelure : calotte dégagée du front ; `longs` : longueur dans le dos (m) ; chignon."""
    ch = lambda P, N: lin(couleur) * (0.75 + 0.5 * bruit(P * (3, 3, 0.7), 0.03, 3))[:, None]
    bas = 1.640 if longs or chignon else 1.665
    bord = lambda t: np.interp(np.abs((t + np.pi) % (2 * np.pi) - np.pi), (0.0, 0.8, 1.25, 1.7, np.pi), (1.752, 1.742, 1.690, bas + 0.02, bas - 0.02)) + 0.010 * np.sin(5 * t + 1) * (np.cos(t) > 0.3)
    A = calotte(0.106 * volume, 0.084 * volume, 0.112, 1.702, bord, -0.004, *((11, 3) if LEGER else (16, 5)))
    A = np.concatenate((((A[0] - A[0].mean(0)) * (0.90, 0.88, 1) + A[0].mean(0))[None], A))
    c.ajouter(*tube(froisser(A, 0.055, 0.028), (False, True)), ch, 'tete', 80)
    if longs:
        zs, m = np.linspace(1.70, 1.70 - longs, 6), 7 if LEGER else 10
        A = np.array([[(-0.060 - 0.034 * math.sin(math.pi * min(1, i / 4 + 0.2)) + 0.03 * math.cos(u), (0.078 - 0.006 * i) * math.sin(u), z) for u in np.arange(m) * 2 * np.pi / m] for i, z in enumerate(zs)])
        c.ajouter(*tube(froisser(A, 0.05, 0.03)), ch, lambda P: melange(len(P), ('tete', marche(P[:, 2], 1.42, 1.58)), ('poitrine', 1 - marche(P[:, 2], 1.42, 1.58))), 80)
    if chignon:
        c.ajouter(*fil([(-0.090, 0, 1.722), (-0.104, 0, 1.724), (-0.130, 0, 1.728), (-0.148, 0, 1.730)], (0.022, 0.040, 0.038, 0.014), 9), ch, 'tete')


def meches(c, couleur, graine=1, n=13):
    """Mèches collées et hérissées, posées sur la chevelure d'une tête en maillage léger."""
    alea = np.random.default_rng(graine)
    ch = lambda P, N: lin(couleur) * (0.55 + 0.9 * bruit(P, 0.025, graine))[:, None]
    for i in range(n):
        t = 2 * math.pi * (i + alea.uniform(-0.3, 0.3)) / n
        f = alea.uniform(0.25, 0.85)
        d = np.array((math.cos(t) * math.cos(f), math.sin(t) * math.cos(f), math.sin(f)))
        p = np.array((-0.004, 0, 1.702)) + d * (0.104, 0.083, 0.108)
        bas = np.array((math.cos(t + alea.uniform(-0.5, 0.5)), math.sin(t), -1.3 if d[0] < 0.5 else -0.35))
        A = np.array([p - bas * 0.016, p + d * 0.007 + bas * 0.014, p + d * 0.004 + bas * alea.uniform(0.036, 0.052)])
        c.ajouter(*fil(A, (0.015, 0.012, 0.001), 4, (True, False)), ch, 'tete', 40)


def masque(c, couleur='7fb0b8'):
    t = np.radians(np.linspace(-78, 78, 9))
    g = np.stack([np.stack((0.006 + r * np.cos(t), r * 0.82 * np.sin(t), np.full(9, z) + 0.010 * np.abs(np.sin(t))), 1) for r, z in ((0.074, 1.588), (0.086, 1.590), (0.106, 1.632), (0.104, 1.664), (0.092, 1.668))], 1)
    c.ajouter(*tube(g), uni(couleur, 0.05), 'tete', 80)


def bandes(c, zs, couleur='d8dc50', k=1.10, l=0.045, os_=None, femme=False, brille='c9ccc8'):
    """Bandes réfléchissantes autour du tronc."""
    for z in zs:
        a, b = (v * k + 0.006 for v in gaine(z, femme))
        for m, q, t in ((1.0, 1.0, couleur), (0.5, 1.012, brille)):
            A = anneaux('z', [(-0.008, 0, z + d * m * l) for d in (-0.5, -0.49, 0.49, 0.5)], [(a * q - 0.012, b * q - 0.012), (a * q, b * q), (a * q, b * q), (a * q - 0.012, b * q - 0.012)], maille((), 18)[1], 2.3)
            c.ajouter(*tube(A[1:3] if LEGER else A, (False, False)), uni(t, 0.03), os_ or poids_tronc, 60)


def bandes_membre(c, axe, vals, couleur='d8dc50', l=0.040, k=1.0):
    """Bandes réfléchissantes sur les manches (axe y) ou les jambes (axe z), des deux côtés."""
    def une(c):
        for v in vals:
            if axe == 'y':
                r = np.interp(v, (0.2, 0.32, 0.5, 0.62), (0.074, 0.062, 0.057, 0.051)) * 1.07 * k
                A = anneaux('y', [(-0.010, v + d * l, 1.435) for d in (-0.5, -0.49, 0.49, 0.5)], [(r - 0.01, r - 0.01), (r, r), (r, r), (r - 0.01, r - 0.01)], 11)
            else:
                r = np.interp(v, (0.10, 0.30, 0.50, 0.70), (0.078, 0.072, 0.078, 0.092)) * 1.05 * k
                A = anneaux('z', [(-0.006, 0.100, v + d * l) for d in (-0.5, -0.49, 0.49, 0.5)], [(r - 0.01, r * 0.92 - 0.01), (r, r * 0.92), (r, r * 0.92), (r - 0.01, r * 0.92 - 0.01)], 12)
            c.ajouter(*tube(A, (False, False)), uni(couleur, 0.03), poids_bras if axe == 'y' else poids_jambe, 60)
    c.paire(une)

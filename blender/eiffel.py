# La tour Eiffel (B-02, E-01) : importée par monuments.py. Ne se lance pas seule.
#
# Repère : mètres, +X vers une face, +Z haut, origine au sol au milieu des quatre piliers. Cotes connues : 125 m de côté au
# sol, étages à 57,6 m, 115,7 m et 276,1 m, 330 m avec les antennes ; profil et treillis relevés sur des photographies
# (approchés, à vérifier).
from formes import *

BRUN = np.array((128, 101, 70)) / 255
PIERRE = np.array((176, 166, 146)) / 255
ETAGES = 57.6, 115.7, 276.1

# Demi-largeur hors tout, et demi-largeur du vide entre les piliers, selon la hauteur.
Z = (0.0, 20.0, 40.0, 57.6, 80.0, 115.7, 150.0, 190.0, 230.0, 276.0)
DEHORS = (62.4, 52.0, 42.0, 34.4, 26.9, 18.9, 13.4, 9.4, 6.9, 5.0)
DEDANS = (37.0, 30.4, 24.0, 19.0, 14.6, 8.6, 4.2, 0.0, 0.0, 0.0)
JONCTION = 190.0

NOMS = (
    'SEGUIN LALANDE TRESCA PONCELET BRESSE LAGRANGE BELANGER CUVIER LAPLACE DULONG CHASLES LAVOISIER AMPERE CHEVREUL FLACHAT '
    'NAVIER LEGENDRE CHAPTAL',
    'JAMIN GAY-LUSSAC FIZEAU SCHNEIDER LE_CHATELIER BERTHIER BARRAL DE_DION GOUIN JOUSSELIN BROCA BECQUEREL CORIOLIS CAIL '
    'TRIGER GIFFARD PERRIER STURM',
    'CAUCHY BELGRAND REGNAULT FRESNEL DE_PRONY VICAT EBELMEN COULOMB POINSOT FOUCAULT DELAUNAY MORIN HAUY COMBES THENARD ARAGO '
    'POISSON MONGE',
    'PETIET DAGUERRE WURTZ LE_VERRIER PERDONNET DELAMBRE MALUS BREGUET POLONCEAU DUMAS CLAPEYRON BORDA FOURIER BICHAT SAUVAGE '
    'PELOUZE CARNOT LAME',
)


def dehors(z):
    return float(pchip(Z, DEHORS, [z])[0])


def dedans(z):
    return max(float(pchip(Z, DEDANS, [z])[0]), 0.0)


def tourner(k, p):
    """Le point `p` de la face +X, ramené sur la face k (quarts de tour)."""
    c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[k % 4]
    return np.array((p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]))


def fer(a, b, l, h=None, haut=(0, 0, 1), sorte='fer', pas=(1, 1), piece=0):
    """Poutrelle de section `l` × `h`, sans bouts ; toutes celles d'une sorte partagent la même peinture : q = (part de la
    longueur, tour de la section en quarts, 0)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    haut = np.asarray(haut, float)
    if abs(d @ haut) > 0.98 * np.linalg.norm(haut):
        haut = np.array((1.0, 0.0, 0.0))
    y = np.cross(haut, d); y /= np.linalg.norm(y)
    z = np.cross(d, y)
    h = l if h is None else h
    coins = [y * s * l / 2 + z * t * h / 2 for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
    U = [[(4.0 * t, 1.0 * k) for k in range(5)] for t in (0, 1)]
    q = [[(4.0 * t, 1.0 * k, 0.0) for k in range(5)] for t in (0, 1)]
    nappe([[a + c for c in coins], [b + c for c in coins]], U, 'fers-' + sorte, sorte, [a, b], pas, q=np.array(q), piece=piece)


def ligne(P, l, h=None, haut=(0, 0, 1), n=1, **k):
    """Poutrelles le long de la ligne `P`, chaque côté en `n` morceaux."""
    P = np.asarray(P, float)
    for a, b in zip(P[:-1], P[1:]):
        for i in range(n):
            fer(a + (b - a) * i / n, a + (b - a) * (i + 1) / n, l, h, haut, **k)


def panneau(a0, b0, a1, b1, dehors_, l, piece, fin=True, traverse=True):
    """Panneau de treillis entre deux montants : croix de Saint-André, traverse du haut, losange intérieur."""
    a0, b0, a1, b1 = (np.asarray(x, float) for x in (a0, b0, a1, b1))
    fer(a0, b1, l, l * 0.6, dehors_, piece=piece)
    fer(b0, a1, l, l * 0.6, dehors_, piece=piece)
    if traverse:
        fer(a1, b1, l * 1.1, l * 0.9, dehors_, piece=piece)
    if fin:
        g, d, h, b = (a0 + a1) / 2, (b0 + b1) / 2, (a1 + b1) / 2, (a0 + b0) / 2
        for p, q in ((g, h), (h, d), (d, b), (b, g), (g, d)):
            fer(p, q, l * 0.42, l * 0.3, dehors_, sorte='ferraille', pas=(0, 0), piece=piece)


def pilier(sx, sy, niveaux, l, piece):
    """Un des quatre pieds entre deux hauteurs : quatre arbalétriers, et leurs treillis sur les quatre faces."""
    def coin(i, j, z):
        return np.array((sx * (dehors if i else dedans)(z), sy * (dehors if j else dedans)(z), z))
    for i in (0, 1):
        for j in (0, 1):
            for z0, z1 in zip(niveaux[:-1], niveaux[1:]):
                ligne([coin(i, j, z0), coin(i, j, z1)], l * 1.5, haut=(sx, 0, 0), n=2, sorte='caisson', piece=piece)
    for z0, z1 in zip(niveaux[:-1], niveaux[1:]):
        for (a, b), n in ((((1, 0), (1, 1)), (sx, 0, 0)), (((0, 0), (0, 1)), (sx, 0, 0)),
                          (((0, 1), (1, 1)), (0, sy, 0)), (((0, 0), (1, 0)), (0, sy, 0))):
            panneau(coin(*a, z0), coin(*b, z0), coin(*a, z1), coin(*b, z1), n, l * 0.75, piece)


def fut(niveaux, piece):
    """Au-dessus de la jonction : un seul pylône carré."""
    for k in range(4):
        for i, (z0, z1) in enumerate(zip(niveaux[:-1], niveaux[1:])):
            w0, w1 = dehors(z0), dehors(z1)
            l = 0.62 - 0.22 * i / len(niveaux)
            fer(tourner(k, (w0, w0, z0)), tourner(k, (w1, w1, z1)), l * 1.4, haut=(1, 0, 0), sorte='caisson', piece=piece)
            m0, m1 = tourner(k, (w0, 0, z0)), tourner(k, (w1, 0, z1))
            fer(m0, m1, l, haut=tourner(k, (1, 0, 0)), piece=piece)
            for s in (1, -1):
                panneau(m0, tourner(k, (w0, s * w0, z0)), m1, tourner(k, (w1, s * w1, z1)), tourner(k, (1, 0, 0)), l * 0.62, piece, fin=False)


def ceinture(z0, z1, pas_, l, piece, saillie=0.0):
    """Poutre en treillis qui relie les quatre piliers sous un étage."""
    for k in range(4):
        n = tourner(k, (1, 0, 0))
        w0, w1 = dehors(z0) + saillie, dehors(z1) + saillie
        m = max(int(round(2 * w1 / pas_)), 2)
        bas = [tourner(k, (w0, -w0 + 2 * w0 * i / m, z0)) for i in range(m + 1)]
        haut = [tourner(k, (w1, -w1 + 2 * w1 * i / m, z1)) for i in range(m + 1)]
        ligne(bas, l * 1.6, l, n, piece=piece)
        ligne(haut, l * 1.6, l, n, piece=piece)
        for i in range(m):
            fer(bas[i], haut[i + 1], l * 0.7, l * 0.5, n, piece=piece)
            fer(bas[i + 1], haut[i], l * 0.7, l * 0.5, n, piece=piece)
            fer(bas[i], haut[i], l * 0.7, l * 0.5, n, sorte='ferraille', pas=(0, 0), piece=piece)


def arche(k, piece):
    """Arc décoratif entre deux piliers, plaqué sur leur face : deux anneaux et leur treillis."""
    n = tourner(k, (1, 0, 0))
    a = np.linspace(-1.50, 1.50, 53)
    def point(r, t, recul=0.9):
        z = 3.2 + r * math.cos(t)
        return tourner(k, (dehors(z) + recul, r * math.sin(t), z))
    dedans_, dehors_ = [point(36.4, t) for t in a], [point(40.6, t) for t in a]
    ligne(dedans_, 0.55, 1.3, n, piece=piece)
    ligne(dehors_, 0.45, 1.0, n, piece=piece)
    ligne([point(37.7, t) for t in a], 0.22, 0.4, n, sorte='ferraille', pas=(0, 0), piece=piece)
    for i in range(len(a) - 1):
        fer(dedans_[i], dehors_[i + 1], 0.3, 0.25, n, piece=piece)
        fer(dedans_[i + 1], dehors_[i], 0.3, 0.25, n, piece=piece)
        fer(dedans_[i], dehors_[i], 0.34, 0.3, n, sorte='ferraille', pas=(0, 0), piece=piece)
    # Tympan : les écoinçons en treillis, de l'arc à la ceinture du premier étage.
    z1 = 50.4
    pieds = [(40.6 * math.sin(t), p) for t, p in zip(a, dehors_) if z1 - p[2] > 1.0 and abs(40.6 * math.sin(t)) < dedans(p[2]) + 1.5]
    tetes = [tourner(k, (dehors(z1) + 0.4, y, z1)) for y, _ in pieds]
    for i, ((y, p), h) in enumerate(zip(pieds, tetes)):
        fer(p, h, 0.24, 0.24, n, piece=piece)
        if i + 1 < len(pieds) and z1 - max(p[2], pieds[i + 1][1][2]) > 2.0:
            fer(p, tetes[i + 1], 0.18, 0.18, n, sorte='ferraille', pas=(0, 0), piece=piece)
            fer(pieds[i + 1][1], h, 0.18, 0.18, n, sorte='ferraille', pas=(0, 0), piece=piece)

def anneau_carre(r0, r1, z0, z1, flanc, dessus, dessous=None, piece=0):
    """Dalle carrée percée : ses chants, son dessus et son dessous."""
    for k in range(4):
        n = tourner(k, (1, 0, 0))
        C = lambda r, s, z: tourner(k, (r, s * r, z))
        mur(C(r1, -1, z0), C(r1, 1, z0), C(r1, 1, z1), C(r1, -1, z1), n, flanc, f'{flanc}-{r1}-{z0}', piece)
        mur(C(r0, 1, z0), C(r0, -1, z0), C(r0, -1, z1), C(r0, 1, z1), -n, flanc, f'{flanc}-{r0}-{z0}', piece)
        mur(C(r0, -1, z1), C(r0, 1, z1), C(r1, 1, z1), C(r1, -1, z1), (0, 0, 1), dessus, f'{dessus}-{r1}-{z1}', piece)
        mur(C(r0, 1, z0), C(r0, -1, z0), C(r1, -1, z0), C(r1, 1, z0), (0, 0, -1), dessous or dessus, f'{dessous or dessus}-{r1}-{z0}', piece)


def mur(a, b, c, d, sens, sorte, plan, piece=0, densite=1.0, pas=(1, 1)):
    """Pan a, b, c, d (a-b en bas), déplié à plat. Peinture : q = (abscisse, hauteur, longueur du pan)."""
    a, b, c, d = (np.asarray(x, float) for x in (a, b, c, d))
    e = (b - a) / np.linalg.norm(b - a)
    f = (d - a) - e * ((d - a) @ e)
    f /= np.linalg.norm(f)
    p = lambda x: ((x - a) @ e, (x - a) @ f)
    U = [[p(a), p(b)], [p(d), p(c)]]
    L = np.linalg.norm(b - a)
    q = np.array([[(*u, L) for u in l] for l in U])
    nappe([[a, b], [d, c]], U, plan, sorte, sens, pas, q=q, piece=piece, densite=densite)


def galerie(r, z, h, sorte, piece, plan):
    """Quatre pans d'un étage fermé ou ajouré, au bord."""
    for k in range(4):
        C = lambda s, z_: tourner(k, (r, s * r, z_))
        mur(C(-1, z), C(1, z), C(1, z + h), C(-1, z + h), tourner(k, (1, 0, 0)), sorte, plan, piece)


def garde_corps(r, z, h, piece, pas_=1.6):
    for k in range(4):
        n = tourner(k, (1, 0, 0))
        for t in (h, h * 0.5):
            fer(tourner(k, (r, -r, z + t)), tourner(k, (r, r, z + t)), 0.10, 0.12, n, piece=piece, sorte='ferraille', pas=(1, 1) if t == h else (0, 0))
        m = int(2 * r / pas_)
        for i in range(m + 1):
            y = -r + 2 * r * i / m
            fer(tourner(k, (r, y, z)), tourner(k, (r, y, z + h)), 0.09, 0.09, n, sorte='ferraille', pas=(0, 0), piece=piece)


def boite(x0, x1, y0, y1, z0, z1, murs, toit, plan, piece=0):
    """Pavillon : quatre murs et un toit plat, débordant."""
    P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        s = np.array((b[1] - a[1], a[0] - b[0], 0.0))
        mur((*a, z0), (*b, z0), (*b, z1), (*a, z1), s, murs, f'{plan}-{i % 2}', piece)
    mur((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, 1), toit, f'{plan}-toit', piece)


def soubassement(sx, sy, piece):
    """Quatre massifs de pierre par pilier, inclinés comme les arbalétriers, sur un socle."""
    e, i = dehors(0) + 1.2, dedans(0) - 1.2
    x, y = sorted((sx * e, sx * i)), sorted((sy * e, sy * i))
    boite(*x, *y, -1.5, 1.4, 'pierre', 'dallage', 'socle', piece)
    for a in (0, 1):
        for b in (0, 1):
            f = lambda z: (sx * (dehors if a else dedans)(z), sy * (dehors if b else dedans)(z))
            C = [rectangle(p[0] - r, p[0] + r, p[1] - r, p[1] + r) for p, r in ((f(1.4), 3.0), (f(4.6), 2.3))]
            loft([(1.4, C[0]), (4.6, C[1])], 'pierre', 'dallage', plan='massif')
            for n in NAPPES[-2:]:
                n.piece = piece


def tour_eiffel():
    with atelier():             # peinture des fers, cuite à l'écart : aucun n'est plus sombre que les autres
        for i, s in enumerate(('fer', 'caisson', 'ferraille')):
            fer((0, 40.0 * i, 400), (4, 40.0 * i, 400), 1.0, sorte=s)
    bas, milieu, haut = [4.4, 17.5, 30.0, 41.0, 50.4], [58.4, 70.0, 81.0, 91.5, 101.0, 109.0], [116.4, 128.0, 139.0, 149.5, 159.5, 169.5, 180.0, JONCTION]
    fut_ = [JONCTION, 199.0, 207.5, 215.5, 223.5, 231.0, 238.5, 245.5, 252.5, 259.0, 265.0, 270.5]
    for n, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        pilier(sx, sy, bas, 1.05, n)
        soubassement(sx, sy, n)
        pilier(sx, sy, milieu, 0.80, 4 + n % 2)
        pilier(sx, sy, haut, 0.58, 6)
    fut(fut_, 7)
    for k in range(4):
        arche(k, 8 + k % 2)
    # Premier étage : ceinture, frise des noms, consoles, promenoir, pavillons autour du vide.
    ceinture(50.4, 55.2, 2.9, 0.55, 10)
    for k in range(4):
        C = lambda s, z: tourner(k, (35.35, s * 35.35, z))
        mur(C(-1, 55.2), C(1, 55.2), C(1, 57.2), C(-1, 57.2), tourner(k, (1, 0, 0)), f'frise{k}', f'frise{k}', 10, densite=2.2)
        for i in range(37):
            y = -35.0 + 70.0 * i / 36
            fer(tourner(k, (dehors(53.0), y * 0.98, 53.0)), tourner(k, (35.2, y, 55.3)), 0.25, 0.35, tourner(k, (0, 1, 0)), sorte='ferraille', pas=(0, 0), piece=10)
    anneau_carre(14.5, 35.35, 57.2, 57.7, 'tole', 'plancher', 'sous-face', 10)
    galerie(35.0, 57.7, 4.4, 'arcade', 10, 'arcade-1')
    anneau_carre(31.6, 35.2, 62.1, 62.45, 'tole', 'tole', 'sous-face', 10)
    garde_corps(14.6, 57.7, 1.3, 10)
    for k in range(4):
        # Pavillons rouge sombre, entre les piliers ; le côté du Champ-de-Mars reste ouvert.
        if k == 2:
            continue
        p = [tourner(k, (x, y, 0)) for x, y in ((18.6, -14.5), (29.6, 14.5))]
        x, y = sorted((p[0][0], p[1][0])), sorted((p[0][1], p[1][1]))
        boite(*x, *y, 57.7, 64.4, 'pavillon', 'toit', f'pavillon-{k % 2}', 10)
    # Deuxième étage : ceinture, balcon double, kiosques.
    ceinture(109.0, 114.0, 2.3, 0.42, 11, 0.3)
    anneau_carre(6.0, 20.5, 115.2, 115.8, 'tole', 'plancher', 'sous-face', 11)
    for k in range(4):
        for i in range(25):
            y = -19.8 + 39.6 * i / 24
            fer(tourner(k, (dehors(112.0) + 0.3, y * 0.93, 112.0)), tourner(k, (20.3, y, 115.2)), 0.22, 0.32, tourner(k, (0, 1, 0)), sorte='ferraille', pas=(0, 0), piece=11)
    garde_corps(20.4, 115.8, 2.4, 11)
    galerie(18.4, 115.8, 3.9, 'arcade', 11, 'arcade-2')
    anneau_carre(5.6, 19.0, 119.7, 120.2, 'tole', 'plancher', 'sous-face', 11)
    garde_corps(18.9, 120.2, 1.8, 11)
    boite(-8.2, 8.2, -8.2, 8.2, 120.2, 124.6, 'pavillon', 'toit', 'kiosque', 11)
    # Plate-forme intermédiaire.
    w = dehors(196.0) + 1.0
    anneau_carre(2.0, w, 195.6, 196.1, 'tole', 'plancher', 'sous-face', 11)
    garde_corps(w - 0.1, 196.1, 1.3, 11)
    # Guides et câbles des ascenseurs, au cœur du pylône.
    for x, y in ((1.8, 1.8), (-1.8, 1.8), (-1.8, -1.8), (1.8, -1.8)):
        ligne([(x, y, 124.6), (x, y, 270.0)], 0.35, n=12, piece=11)
    # Sommet : consoles, cabine vitrée, terrasse grillagée, campanile, mâts.
    for k in range(4):
        n = tourner(k, (1, 0, 0))
        for i in range(9):
            y = -1 + 2 * i / 8
            a, b, c = ((dehors(266.0), y * dehors(266.0), 266.0), (6.6, y * 6.6, 272.6), (8.9, y * 8.9, 275.6))
            ligne([tourner(k, p) for p in (a, b, c)], 0.24, 0.5, tourner(k, (0, 1, 0)), piece=12)
        fer(tourner(k, (6.6, -6.6, 272.6)), tourner(k, (6.6, 6.6, 272.6)), 0.3, 0.4, n, piece=12)
    anneau_carre(0.5, 9.0, 275.6, 276.1, 'tole', 'plancher', 'sous-face', 12)
    galerie(8.9, 276.1, 3.3, 'cabine', 12, 'cabine')
    anneau_carre(0.5, 9.2, 279.4, 279.8, 'tole', 'plancher', 'tole', 12)
    garde_corps(8.3, 279.8, 2.9, 12, 0.9)
    boite(-4.6, 4.6, -4.6, 4.6, 279.8, 284.2, 'pavillon', 'toit', 'cabine-haute', 12)
    anneau_carre(0.5, 5.6, 284.2, 284.6, 'tole', 'plancher', 'tole', 12)
    garde_corps(5.5, 284.6, 1.3, 12)
    for k in range(4):              # arcs du campanile
        t = np.linspace(0, math.pi / 2, 7)
        ligne([tourner(k, (4.4 * math.cos(x) + 0.6, 4.4 * math.cos(x) + 0.6, 284.6 + 9.2 * math.sin(x))) for x in t], 0.5, 0.35, piece=12)
        ligne([tourner(k, (3.1 * math.cos(x) + 0.7, 0, 284.6 + 8.2 * math.sin(x))) for x in t], 0.3, 0.3, (0, 1, 0), piece=12)
    tourner_ = lambda r, z0, z1, r1=None, s='tole', n=12: tube((0, 0, z0), (0, 0, z1), r, r if r1 is None else r1, f'{s}-{z0}', s, n, (1, 1), piece=12)
    tourner_(2.3, 284.6, 293.4); tourner_(3.0, 293.4, 294.0); tourner_(2.1, 294.0, 297.2, s='cabine'); tourner_(2.5, 297.2, 300.4, 1.0)
    for z0, z1, r in ((300.4, 309.0, 1.05), (309.0, 318.0, 0.8)):
        for a in range(4):
            x, y = r * math.cos(a * math.pi / 2 + 0.785), r * math.sin(a * math.pi / 2 + 0.785)
            ligne([(x, y, z0), (x, y, z1)], 0.16, n=2, piece=12)
            x1, y1 = r * math.cos((a + 1) * math.pi / 2 + 0.785), r * math.sin((a + 1) * math.pi / 2 + 0.785)
            for i in range(6):
                u, v = z0 + (z1 - z0) * i / 6, z0 + (z1 - z0) * (i + 1) / 6
                fer((x, y, u), (x1, y1, v), 0.09, sorte='ferraille', pas=(0, 0), piece=12)
                fer((x1, y1, u), (x, y, v), 0.09, sorte='ferraille', pas=(0, 0), piece=12)
        tourner_(r * 0.45, z0, z1, s='antenne')
        for a in range(4):          # panneaux d'antennes
            c, s = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
            for z in np.arange(z0 + 1.0, z1 - 1.4, 1.9):
                p = np.array((c * (r + 0.35), s * (r + 0.35), z))
                fer(p, p + (0, 0, 1.6), 0.62, 0.18, (c, s, 0), sorte='panneau', piece=12)
    tourner_(0.42, 318.0, 325.0, 0.3, 'antenne'); tourner_(0.16, 325.0, 330.0, 0.05, 'antenne')
    return peintres()


# ---------------------------------------------------------------------------
# Peinture.


def patine_fer(t, q, graine, force=1.0):
    t.eclat(force * (0.07 * bruit(q * (0.8, 0.9, 1), graine) + 0.05 * bruit(q * (4, 6, 1), graine + 1)))
    k = np.clip(bruit(q * (2.1, 1.4, 1) + 9, graine + 2) - 0.45, 0, 1) * 0.9 * force
    t.c += (ROUILLE.astype(np.float32) * 0.9 - t.c) * np.clip(k, 0, 0.4)[:, None].astype(np.float32)


def peindre_fer(q, flou):
    """q = (0 à 4 le long de la pièce, tour de la section en quarts)."""
    a, w, _ = q.T
    t = Toile(len(q), BRUN, flou)
    v = np.abs(w % 1 - 0.5)
    t.eclat(np.where(v > 0.36, 0.10, 0.0))                       # cornières des bords
    t.trait(v - 0.36, BRUN * 0.45, 0.02, 0.8)
    t.trait(np.hypot((a * 5 % 1 - 0.5) / 5 * 1.6, v - 0.43) - 0.012, BRUN * 1.25, 0.012, 0.7)    # rivets
    patine_fer(t, q, 9701)
    return t.c


def peindre_caisson(q, flou):
    """Arbalétrier : tôle pleine au dehors, treillis de petites croix entre ses cornières."""
    a, w, _ = q.T
    t = Toile(len(q), BRUN * 1.02, flou)
    v = w % 1 - 0.5
    u = (a % 1) - 0.5
    croix = np.minimum(np.abs(u - v), np.abs(u + v))
    trou = (np.abs(v) < 0.33) & (croix > 0.10)
    t.c = np.where(trou[:, None], (BRUN * 0.30).astype(np.float32), t.c)
    t.trait(np.abs(v) - 0.33, BRUN * 0.5, 0.015, 0.6)
    patine_fer(t, q, 9711)
    return t.c


def peindre_ferraille(q, flou):
    t = Toile(len(q), BRUN * 0.92, flou)
    patine_fer(t, q, 9721)
    return t.c


def peindre_arcade(q, flou):
    """Promenoir : arcades vitrées entre des colonnettes, sous un bandeau ajouré."""
    a, z, _ = q.T
    t = Toile(len(q), BRUN, flou)
    u = (a / 2.0) % 1 - 0.5
    r = 0.42
    dans = np.where(z > 2.6, np.hypot(u * 2.0, z - 2.6) - r * 2.0, np.abs(u * 2.0) - r * 2.0)
    dans = np.maximum(dans, 1.05 - z)
    t.pose(dans, VITRE * 1.3)
    t.trait(dans, BRUN * 0.55, 0.03, 0.7)
    t.trait(np.where(z < 1.0, ((a / 0.25) % 1 - 0.5) * 0.25, 9.0), BRUN * 0.4, 0.05, 0.8)
    t.trait(z - 1.05, BRUN * 1.3, 0.05, 0.8)
    t.eclat(0.10 * bruit(np.stack([a * 0.5, z, 0 * a], 1), 9731))
    # Quelques vitres brisées ou aveuglées de planches.
    i = np.floor(a / 2.0)
    h = (np.sin(i * 127.1 + 3.7) * 43758.5453) % 1
    t.c = np.where(((dans < -0.05) & (h > 0.86))[:, None], (np.array((132, 108, 76)) / 255 * (0.8 + 0.2 * np.sign(np.sin(z * 14)))[:, None]).astype(np.float32), t.c)
    coulures(t, a, z, 9732, 0.8)
    return t.c


def peindre_cabine(q, flou):
    a, z, _ = q.T
    t = Toile(len(q), BRUN * 0.95, flou)
    f = np.maximum(np.abs((a / 1.1) % 1 - 0.5) * 1.1 - 0.46, np.abs(z - 1.9) - 1.0)
    t.pose(f, VITRE * 1.4)
    t.trait(f, BRUN * 0.5, 0.02, 0.6)
    patine_fer(t, q * (1, 1, 0), 9741)
    return t.c


def peindre_pavillon(q, flou):
    """Façade vitrée des pavillons : montants rouge sombre, reflets."""
    a, z, l = q.T
    t = Toile(len(q), np.array((104, 52, 40)) / 255, flou)
    f = np.maximum(np.abs((a / 1.6) % 1 - 0.5) * 1.6 - 0.70, np.abs(z - 2.3) - 1.75)
    t.pose(f, np.array((44, 54, 60)) / 255)
    t.eclat(np.where(f < 0, 0.35 * bruit(np.stack([np.floor(a / 1.6), np.floor(z / 1.7), 0 * a], 1) * 3.3, 9751), 0.0))
    t.trait(np.where(f < 0.1, z - 2.4, 9.0), np.array((80, 40, 32)) / 255, 0.05, 0.9)
    t.eclat(0.06 * bruit(q * (0.7, 1.4, 0), 9752))
    coulures(t, a, z, 9753, 0.8)
    return t.c


def peindre_frise(noms):
    """Frise du premier étage : les noms de savants, dorés, chacun dans sa case."""
    noms = [n.replace('_', ' ') for n in noms.split()]

    def f(q, flou):
        a, z, l = q.T
        t = Toile(len(q), BRUN * 0.98, flou)
        case = l[0] / len(noms) if len(l) else 1.0
        u = np.abs(a / case % 1 - 0.5) * case
        t.pose(case / 2 - 0.16 - u, BRUN * 1.18)
        t.trait(u - (case / 2 - 0.16), BRUN * 0.5, 0.025, 0.8)
        for x in (0.22, 1.80):
            t.trait(z - x, BRUN * 1.35, 0.06, 0.8)
        # Des lettres de même hauteur, à la taille du plus long.
        larges = [texte(n, 0.62, ppm=80)[1] for n in noms]
        h = 0.62 * min(1.0, (case - 0.6) / max(larges))
        for i, (n, l_) in enumerate(zip(noms, larges)):
            ecrire(t, n, h, a, z, (i + 0.5) * case - l_ * h / 0.62 / 2, 1.0 - h / 2, np.array((214, 178, 96)) / 255, flou=flou / 2)
        patine_fer(t, np.stack([a * 0.4, z, 0 * a], 1), 9761, 0.8)
        return t.c
    return f


def peindre_pierre(q, flou):
    """Appareil de pierre de taille : assises de 0,6 m."""
    a, z, l = q.T
    t = Toile(len(q), PIERRE, flou)
    r = np.floor(z / 0.6)
    b = (a / 1.3 + 0.5 * (r % 2))
    n = (np.sin(np.floor(b) * 91.7 + r * 47.3 + l) * 43758.5453) % 1
    t.eclat((n - 0.5) * 0.16)
    t.trait(np.minimum(z % 0.6, 0.6 - z % 0.6), PIERRE * 0.55, 0.012, 0.8)
    t.trait(np.minimum(b % 1, 1 - b % 1) * 1.3, PIERRE * 0.55, 0.012, 0.7)
    t.eclat(0.10 * bruit(q * (0.5, 0.7, 0) + (0, 0, 3), 9771) + 0.05 * bruit(q * (6, 6, 0), 9772))
    coulures(t, a, z, 9773, 1.0, rouille=0.4)
    return t.c


def peindre_plancher(q, flou):
    a, b, _ = q.T
    t = Toile(len(q), np.array((112, 104, 92)) / 255, flou)
    toles(t, a, b, np.arange(0, 80, 2.0), np.arange(0, 40, 2.0), 3, 0.5, 0.05)
    t.eclat(0.10 * bruit(q * (0.3, 0.3, 0), 9781) + 0.05 * bruit(q * (3, 3, 0), 9782))
    return t.c


def peintres():
    p = {
        'fer': peindre_fer, 'caisson': peindre_caisson, 'ferraille': peindre_ferraille, 'arcade': peindre_arcade,
        'cabine': peindre_cabine, 'pavillon': peindre_pavillon, 'pierre': peindre_pierre, 'plancher': peindre_plancher,
        'dallage': gris(PIERRE * 0.9, 9790, 1.6), 'tole': gris(BRUN * 1.02, 9791, 1.8), 'sous-face': gris(BRUN * 0.7, 9792, 1.8),
        'toit': gris(np.array((86, 84, 82)) / 255, 9793, 2.0), 'antenne': gris(np.array((176, 170, 160)) / 255, 9794, 1.6),
        'panneau': gris(np.array((208, 206, 200)) / 255, 9795, 1.4),
    }
    p.update({f'frise{k}': peindre_frise(n) for k, n in enumerate(NOMS)})
    return p

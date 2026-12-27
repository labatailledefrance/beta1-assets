# Le château de Chambord (B-02, E-01) : importé par monuments.py. Ne se lance pas seul.
#
# Repère : mètres, origine au centre du donjon, +X le long de la façade de la rivière (vers le nord-est), +Y vers la rivière,
# z = 0 au sol des cours ; le mod donne le cap. Plan : contours de la BD TOPO (donjon carré à quatre tours, deux ailes, enceinte
# basse) ; élévations, toits, cheminées et lanterne relevés sur des photographies (approchés, à vérifier).
from batisses import *

TUFFEAU = np.array((206, 196, 172)) / 255
CREME = np.array((220, 212, 192)) / 255
BLEUTEE = np.array((82, 86, 93)) / 255

TOUR = 10.7                                   # rayon des tours
DEMI = 23.0                                   # demi-côté du donjon
AXE = 22.3                                    # abscisse et ordonnée de ses tours
CORNICHE = 22.0                               # terrasses du donjon
PIED = -4.0                                   # pied des murs, sous l'eau des douves
AILE = 15.0                                   # corniche des ailes
BASSE = 7.6                                   # terrasse de l'enceinte
OUEST, EST, SUD = (-67.2, -54.6), (52.3, 65.0), (-68.4, -55.6)


def corniche(C, z, e=0.45, h=0.6, plan=None):
    """Corniche saillante tout autour d'un contour convexe."""
    C = [np.array(p[:2], float) for p in direct(C)]
    m = np.mean(C, axis=0)
    D = [p + (p - m) / np.linalg.norm(p - m) * e * 1.4 for p in C]
    murs(D, z - h / 2, z + h / 2, 'moulure', plan=plan)
    for i, (a, b) in enumerate(zip(C, C[1:] + C[:1])):
        c, d = D[i], D[(i + 1) % len(D)]
        for y, s in ((z + h / 2, 1), (z - h / 2, -1)):
            pente([(*c, y), (*d, y), (*b, y), (*a, y)], (0, 0, s), 'moulure', plan and f'{plan}-bord-{round(math.dist(a, b), 2)}')


def lucarne(f, x, y, z, dehors, l=2.0, h=4.6, prof=3.2):
    """Lucarne de pierre à fronton, tournée vers `dehors` (vecteur du repère `f`), et son petit toit."""
    d = np.array(dehors, float) / np.linalg.norm(dehors)
    t = np.array((-d[1], d[0]))
    o = np.array(f(0, 0))
    n = lambda v, w=0.0: np.array((*(np.array(f(*v)) - o), w))
    P = lambda a, b, zz: f(*(np.array((x, y)) + t * a + d * b), z + zz)
    m = l / 2
    pan([P(m, 0, 0), P(-m, 0, 0), P(-m, 0, h), P(m, 0, h)], n(d), 'lucarne', f'lucarne-{l}-{h}', part=True)
    pan([P(m * 0.9, 0.02, h), P(-m * 0.9, 0.02, h), P(0, 0.02, h + l * 0.95)], n(d), 'fronton', f'fronton-{l}', part=True)
    for s in (-1, 1):
        pan([P(s * m, 0, 0), P(s * m, -prof, 0), P(s * m, -prof, h), P(s * m, 0, h)], n(t * s), 'pierre', f'lucarne-joue-{l}-{h}', pas=(0, 0))
        pente([P(s * (m + 0.15), 0, h - 0.1), P(s * (m + 0.15), -prof, h - 0.1), P(0, -prof, h + l * 0.8), P(0, 0, h + l * 0.8)], n(t * s, 0.5), 'ardoise', f'lucarne-toit-{l}')
        q = P(s * m, 0.1, 0)
        pinacle(q[0], q[1], q[2] + h - 0.2, 0.36, 2.2, 'moulure', 'moulure', 'lucarne-pinacle')


def cheminee(f, x, y, z, lx, ly, h):
    """Souche monumentale : panneaux de tuffeau incrustés d'ardoise, corniches, mitrons."""
    C = [f(*p) for p in rectangle(x - lx / 2, x + lx / 2, y - ly / 2, y + ly / 2)]
    n = f'cheminee-{lx}-{ly}-{h}'
    for i in range(4):
        a, b = C[i], C[(i + 1) % 4]
        q = 'cheminee' if h > 5 else 'pierre'
        pan([(*a, z), (*b, z), (*b, z + h), (*a, z + h)], (b[1] - a[1], a[0] - b[0], 0), q, f'{n}-{i % 2}')
    for k in (0.55, 0.97):
        corniche(C, z + h * k, 0.22, 0.4, f'{n}-corniche')
    pente([(*p, z + h) for p in C], (0, 0, 1), 'suie', f'{n}-dessus')
    c = np.mean(np.array(C), axis=0)
    a = np.array(C[1]) - C[0]
    for i in (-0.28, 0.28):
        rond(c + a * i, [(0.28, z + h), (0.22, z + h + 1.0)], 'moulure', 6, 'mitron', pas=(0, 0))


def tourelle(c, r, z0, z1, z2, sorte='pierre'):
    """Tourelle d'escalier, à dôme et lanternon."""
    rond(c, [(r, z0), (r, z1)], sorte, 10)
    rond(c, [(r + 0.3, z1 - 0.2), (r + 0.3, z1 + 0.25), (r, z1 + 0.25)], 'moulure', 10)
    h = z2 - z1
    rond(c, [(r, z1 + 0.2), (r * 0.86, z1 + h * 0.3), (r * 0.5, z1 + h * 0.5), (r * 0.22, z1 + h * 0.58)], 'ardoise', 10)
    rond(c, [(r * 0.22, z1 + h * 0.58), (r * 0.22, z1 + h * 0.78), (0.0, z2)], 'moulure', 6, pas=(1, 1))


def tour_haute(f, x, y, z0, haut, cime, sorte, tour=0.0):
    """Grosse tour ronde du donjon ou des ailes : fût à trois ordres, balustrade, comble conique, lucarnes, souches, lanternon."""
    c = f(x, y)
    rond(c, [(TOUR + 0.5, z0), (TOUR + 0.35, 1.0)], 'pierre', 36)
    rond(c, [(TOUR, 1.0), (TOUR, haut)], sorte, 36, 'fut-' + sorte)
    rond(c, [(TOUR + 0.5, haut - 0.4), (TOUR + 0.5, haut + 0.2), (TOUR - 2.4, haut + 0.2)], 'moulure', 36, 'fut-corniche', sortes={1: 'terrasse'})
    balustrade(cercle(*c, TOUR + 0.15, 24), haut + 0.2, 1.3, 'balustre', plan='balustrade-tour')
    r = TOUR - 2.4
    rond(c, [(r, haut), (r, haut + 2.6)], 'attique', 36, 'attique')
    e = cime - haut - 2.4
    rond(c, [(r + 0.4, haut + 2.4), (r * 0.66, haut + 2.4 + e * 0.46), (1.5, haut + 2.4 + e * 0.80)], 'ardoise', 36, 'cone')
    z = haut + 2.4 + e * 0.80
    rond(c, [(1.7, z - 0.2), (1.7, z + 0.3), (1.2, z + 0.3), (1.2, z + e * 0.09)], 'lanternon', 10, 'lanternon')
    rond(c, [(1.5, z + e * 0.09), (0.9, z + e * 0.13), (0.12, z + e * 0.16), (0.0, z + e * 0.22)], 'plomb', 10, 'lanternon-toit')
    for k in range(6):
        a = tour + k * math.pi / 3
        d = (math.cos(a), math.sin(a))
        lucarne(f, x + d[0] * (r + 0.7), y + d[1] * (r + 0.7), haut + 0.4, d, 2.1, 4.6, 3.4)
    for k in range(3):
        a = tour + math.pi / 6 + k * 2 * math.pi / 3
        g = repere(x, y, math.degrees(a), f)
        cheminee(g, r * 0.70, 0.0, haut + 3.0, 1.5, 3.0, e * 0.62)


def donjon():
    f = repere(0.0, 0.0, 0.0)
    C = rectangle(-DEMI, DEMI, -DEMI, DEMI)
    # Les murs n'ont que leur part visible, entre les tours.
    b = 12.4
    for k in range(4):
        g = repere(0.0, 0.0, 90.0 * k)
        o = np.array((*g(1, 0), 0.0))
        s = 'donjon-porte' if k == 3 else 'donjon'
        pan([g(DEMI, -b, PIED if k == 1 else -1.0), g(DEMI, b, PIED if k == 1 else -1.0), g(DEMI, b, CORNICHE), g(DEMI, -b, CORNICHE)], o, s)
        for z, e in ((CORNICHE, 0.55), (15.2, 0.25), (7.8, 0.25)):
            A = [g(DEMI, -b), g(DEMI + e, -b), g(DEMI + e, b), g(DEMI, b)]
            pan([(*A[1], z - 0.3), (*A[2], z - 0.3), (*A[2], z + 0.3), (*A[1], z + 0.3)], o, 'moulure', f'cordon-{z}')
            for y, t in ((z + 0.3, 1), (z - 0.3, -1)):
                pente([(*A[1], y), (*A[2], y), (*A[3], y), (*A[0], y)], (0, 0, t), 'moulure', 'cordon-bord')
        balustrade([g(DEMI + 0.2, -b), g(DEMI + 0.2, b)], CORNICHE + 0.3, 1.3, 'balustre', ferme=False)
    plat(C, CORNICHE + 0.1, 'terrasse')
    for sx in (-1, 1):
        for sy in (-1, 1):
            tour_haute(f, sx * AXE, sy * AXE, PIED, CORNICHE, 46.0, 'tour-donjon', math.atan2(sy, sx))
            pavillon(f, sx, sy)
    lanterne()


def pavillon(f, sx, sy):
    """Logis carré d'angle, sur les terrasses : combles raides, lucarnes, hautes souches et tourelle d'escalier."""
    x0, x1 = sorted((sx * 5.2, sx * 19.0))
    y0, y1 = sorted((sy * 5.2, sy * 19.0))
    z, h = CORNICHE + 3.6, 11.5
    murs([f(*p) for p in rectangle(x0, x1, y0, y1)], CORNICHE, z, 'attique')
    corniche([f(*p) for p in rectangle(x0, x1, y0, y1)], z, 0.3, 0.5, 'pavillon-corniche')
    toit(f, x0, x1, y0, y1, z, h, 'ardoise', axe='x' if sx * sy > 0 else 'y', croupes=(True, True), debord=0.25)
    for a, c, d in ((x0, None, (-1, 0)), (x1, None, (1, 0)), (None, y0, (0, -1)), (None, y1, (0, 1))):
        for k in (-3.4, 3.4):
            x = a if a is not None else (x0 + x1) / 2 + k
            y = c if c is not None else (y0 + y1) / 2 + k
            lucarne(f, x + d[0] * 0.05, y + d[1] * 0.05, CORNICHE + 1.0, d, 2.2, 5.6, 3.6)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    cheminee(f, mx - 0.2 * sx, my - 4.7 * sy, z + 0.5, 3.4, 1.7, 13.5)
    cheminee(f, mx + 4.7 * sx, my + 0.2 * sy, z + 0.5, 1.7, 3.4, 12.0)
    cheminee(f, mx - 4.6 * sx, my + 3.0 * sy, z + 0.5, 1.7, 2.8, 10.5)
    tourelle(f(sx * 5.4, sy * 5.4), 1.5, CORNICHE, z + 5.5, z + 13.5, 'tourelle')


def lanterne():
    """La tour-lanterne du grand escalier : huit arcs-boutants, deux étages de baies, campanile et fleur de lys."""
    c = (0.0, 0.0)
    z = CORNICHE
    t = math.pi / 8
    rond(c, [(3.3, z), (3.3, z + 11.5)], 'lanterne', 8, 'lanterne-1')
    rond(c, [(3.9, z + 11.2), (3.9, z + 12.0), (2.6, z + 12.0)], 'moulure', 16, 'lanterne-corniche', sortes={1: 'terrasse'})
    for k in range(8):
        a = k * math.pi / 4 + t
        d = np.array((math.cos(a), math.sin(a)))
        p = d * 5.0
        Q = [p + d * i * 0.55 + np.array((-d[1], d[0])) * j * 0.42 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        murs(Q, z, z + 8.2, 'pierre', plan='lanterne-pile')
        corniche(Q, z + 8.2, 0.2, 0.4, 'lanterne-pile-corniche')
        fleche(Q, z + 8.3, z + 11.4, 'moulure', plan='lanterne-pile-pointe')
        arc_boutant(np.array((*(d * 4.6), z + 7.6)), np.array((*(d * 3.2), z + 10.6)), 0.5, 0.6, 'moulure', 0.5)
        pinacle(*(d * 3.55), z + 12.0, 0.5, 2.6, 'moulure', 'moulure', 'lanterne-pinacle')
    balustrade(cercle(*c, 3.7, 8, t), z + 12.0, 1.1, 'balustre', plan='lanterne-balustrade')
    rond(c, [(2.3, z + 12.0), (2.3, z + 18.6)], 'lanterne-haute', 8, 'lanterne-2')
    rond(c, [(2.7, z + 18.4), (2.7, z + 19.0), (1.5, z + 19.0)], 'moulure', 16, 'lanterne-corniche-2')
    for k in range(8):
        a = k * math.pi / 4 + t
        d = np.array((math.cos(a), math.sin(a)))
        arc_boutant(np.array((*(d * 2.45), z + 20.2)), np.array((*(d * 1.05), z + 22.8)), 0.25, 0.3, 'moulure', 0.4)
        pinacle(*(d * 2.35), z + 19.0, 0.34, 2.0, 'moulure', 'moulure', 'lanterne-pinacle-2')
    rond(c, [(1.2, z + 19.0), (1.2, z + 24.6)], 'lanterne-haute', 8, 'lanterne-3')
    rond(c, [(1.5, z + 24.4), (1.5, z + 24.9), (1.35, z + 24.9), (1.0, z + 26.6), (0.4, z + 27.4)], 'moulure', 12, 'lanterne-dome')
    rond(c, [(0.5, z + 27.4), (0.42, z + 29.0), (0.7, z + 29.2), (0.7, z + 29.5), (0.12, z + 30.2)], 'moulure', 8, 'lanterne-pied')
    for k in range(2):                                                 # la fleur de lys, de pierre
        a = k * math.pi / 2
        u = np.array((math.cos(a), math.sin(a), 0.0))
        w = np.array((-u[1], u[0], 0.0))
        o = np.array((0.0, 0.0, z + 30.2))
        for s in (1, -1):
            quad(o - u * 0.2, o + u * 0.2, o + u * 0.5 + (0, 0, 1.4), o - u * 0.5 + (0, 0, 1.4), w * s, 'moulure', plan='lys-pied')
            quad(o - u * 0.35 + (0, 0, 1.3), o + u * 0.35 + (0, 0, 1.3), o + u * 0.05 + (0, 0, 3.0), o - u * 0.05 + (0, 0, 3.0), w * s, 'moulure', plan='lys-haut')
            for m in (-1, 1):
                quad(o + u * m * 0.3 + (0, 0, 1.0), o + u * m * 1.0 + (0, 0, 1.7), o + u * m * 0.9 + (0, 0, 2.3), o + u * m * 0.45 + (0, 0, 1.6), w * s, 'moulure', plan='lys-aile')


def aile(f, x0, x1, y0, y1, axe, faces, croupes=(False, False)):
    """Aile à deux étages sous un grand comble, lucarnes au droit des travées et souches au faîte."""
    C = rectangle(x0, x1, y0, y1)
    murs([f(*p) for p in C], -1.0, AILE, 'aile', pieds={k: PIED for k in faces})
    corniche([f(*p) for p in C], AILE, 0.4, 0.6)
    toit(f, x0, x1, y0, y1, AILE + 0.2, 10.5, 'ardoise', 'pierre', axe=axe, croupes=croupes, debord=0.3)
    long = (x0, x1) if axe == 'x' else (y0, y1)
    n = int((long[1] - long[0]) // 6.5)
    for k in range(n):
        p = long[0] + (k + 0.5) * (long[1] - long[0]) / n
        for s in (-1, 1):
            if axe == 'x':
                lucarne(f, p, y0 - 0.05 if s < 0 else y1 + 0.05, AILE - 0.2, (0, s), 2.2, 4.8, 3.4)
            else:
                lucarne(f, x0 - 0.05 if s < 0 else x1 + 0.05, p, AILE - 0.2, (s, 0), 2.2, 4.8, 3.4)
    for k in range(1, n):
        p = long[0] + k * (long[1] - long[0]) / n
        s = 1.6 if k % 2 else -1.6
        m = ((y0 + y1) if axe == 'x' else (x0 + x1)) / 2 + s
        cheminee(f, *((p, m) if axe == 'x' else (m, p)), AILE + 5.0, *((3.0, 1.5) if axe == 'x' else (1.5, 3.0)), 9.0)


def ailes():
    f = repere(0.0, 0.0, 0.0)
    y0, y1 = 11.7, 24.3
    aile(f, OUEST[0] + 7.0, -31.0, y0, y1, 'x', (2,))
    aile(f, 31.0, EST[1] - 7.0, y0, y1, 'x', (2,))
    aile(f, *OUEST, -18.3, 15.0, 'y', (3,), (True, False))
    aile(f, *EST, -11.3, 15.0, 'y', (1,), (True, False))
    tour_haute(f, -69.0, 22.0, PIED, AILE + 1.0, 40.0, 'tour-aile', math.radians(160))
    tour_haute(f, 66.0, 22.0, PIED, AILE + 1.0, 40.0, 'tour-aile', math.radians(20))
    # Escaliers hors œuvre, dans les angles des cours : loggias, dôme et lanternon.
    for x in (OUEST[1] + 1.2, EST[0] - 1.2):
        tourelle(f(x, y0 - 1.2), 4.2, -1.0, AILE + 3.0, AILE + 12.5, 'loggia')


def enceinte():
    """Bâtiments bas du sud et des côtés, sous leur terrasse, deux tours arasées et la porte Royale."""
    f = repere(0.0, 0.0, 0.0)
    B = [(OUEST[0], OUEST[1], SUD[0], -18.3), (EST[0], EST[1], SUD[0], -11.3), (OUEST[1], EST[0], SUD[0], SUD[1])]
    for k, (x0, x1, y0, y1) in enumerate(B):
        C = rectangle(x0, x1, y0, y1)
        murs(C, PIED if k < 2 else -1.0, BASSE, 'enceinte', sauf=((2,) if k < 2 else (1, 3)), sortes={0: 'porte'} if k == 2 else None)
        plat(C, BASSE + 0.05, 'terrasse')
        G = rectangle(x0, x1, max(y0, SUD[1]), y1) if k < 2 else C     # le garde-corps s'arrête aux tours et à l'angle
        for i, (a, b) in enumerate(zip(G, G[1:] + G[:1])):
            if (k < 2 and i in (1, 3)) or (k == 2 and i in (0, 2)):
                n = np.array((b[1] - a[1], a[0] - b[0])) / math.dist(a, b)
                bandeau_plat(a, b, n, BASSE)
                balustrade([np.array(a) + n * 0.15, np.array(b) + n * 0.15], BASSE + 0.3, 1.2, 'balustre', ferme=False)
    for c in ((-69.2, -70.4), (65.5, -71.0)):
        rond(c, [(TOUR + 0.2, PIED), (TOUR - 0.2, 1.0)], 'pierre', 36)
        rond(c, [(TOUR - 0.2, 1.0), (TOUR - 0.2, BASSE)], 'enceinte', 36, 'fut-bas')
        rond(c, [(TOUR + 0.2, BASSE - 0.3), (TOUR + 0.2, BASSE + 0.3)], 'moulure', 36, 'fut-bas-corniche')
        plat(cercle(*c, TOUR + 0.2, 36), BASSE + 0.3, 'terrasse')
        balustrade(cercle(*c, TOUR - 0.1, 24), BASSE + 0.3, 1.2, 'balustre', plan='balustrade-basse')
    # Porte Royale : un avant-corps à fronton, au milieu.
    C = rectangle(-5.0, 5.0, SUD[0] - 1.4, SUD[0] + 5.0)
    murs(C, -1.0, 10.6, 'pierre', sortes={0: 'portail'})
    corniche(C, 10.6, 0.35, 0.6)
    toit(f, -5.0, 5.0, SUD[0] - 1.4, SUD[0] + 5.0, 10.8, 4.6, 'ardoise', 'pierre', axe='x', croupes=(True, True))
    lucarne(f, 0.0, SUD[0] - 1.5, 10.4, (0, -1), 2.4, 3.4, 2.4)


def bandeau_plat(a, b, n, z, e=0.4, h=0.6):
    a, b = np.array(a, float), np.array(b, float)
    c, d = a + n * e, b + n * e
    pan([(*c, z - h / 2), (*d, z - h / 2), (*d, z + h / 2), (*c, z + h / 2)], (*n, 0.0), 'moulure')
    for y, s in ((z + h / 2, 1), (z - h / 2, -1)):
        pente([(*c, y), (*d, y), (*b, y), (*a, y)], (0, 0, s), 'moulure')


def chambord():
    dans(0)
    donjon()
    dans(1)
    ailes()
    dans(2)
    enceinte()
    return peintres()


# ---------------------------------------------------------------------------
# Peinture.


def ordonnance(graine, etages, pas_, ordres, teinte=TUFFEAU):
    """Façade de la Renaissance : baies de `peindre_mur`, pilastres entre elles, un ordre de `ordres[i]` à `ordres[i + 1]`."""
    fond = peindre_mur(teinte, graine, etages, taille=(0.33, 0.7), mousse=0.12, encadre=1.10, vieux=0.8)

    def f(q, flou):
        a, z, l = q.T
        t = Toile(len(q), teinte, flou)
        t.c = fond(q, flou)
        n = np.maximum(np.floor((l + 0.3) / pas_), 1)
        w = l / n
        u = np.abs((a / w + 0.5) % 1 - 0.5) * w                       # distance au pilastre le plus proche
        dedans = (z > ordres[0]) & (z < ordres[-1])
        d = np.where(dedans, u - 0.36, 9.0)
        c = teinte * 1.09
        t.pose(d, c, 0.8)
        t.trait(np.where(dedans, u - 0.40, 9.0), teinte * 0.62, 0.035, 0.7)
        t.trait(np.where(dedans, u - 0.20, 9.0), teinte * 0.86, 0.025, 0.5)
        for b, h in zip(ordres, ordres[1:]):
            chapiteau = np.maximum(u - 0.48, np.abs(z - h + 0.95) - 0.28)
            t.pose(chapiteau, teinte * 1.14, 0.9)
            t.trait(chapiteau, teinte * 0.6, 0.03, 0.7)
            t.pose(np.maximum(u - 0.46, np.abs(z - b - 0.45) - 0.18), teinte * 1.10, 0.8)
            for y, k, e in ((h - 0.5, 1.12, 0.16), (h - 0.24, 0.62, 0.05), (h, 1.14, 0.16), (h - 0.72, 0.62, 0.04)):
                t.trait(z - y, teinte * k, e, 0.75)
        coulures(t, a, z, graine + 9, 0.8, rouille=0.0)
        return t.c
    return f


def porte(fond, l_, h_, teinte=TUFFEAU):
    """Un portail en plein cintre au milieu d'une façade."""
    def f(q, flou):
        a, z, l = q.T
        t = Toile(len(q), teinte, flou)
        t.c = fond(q, flou)
        u = a - l / 2
        t.pose(np.maximum(np.abs(u) - l_ / 2 - 1.3, np.maximum(z - h_ - 1.2, -1.0 - z)), teinte * 1.08)
        t.trait(np.maximum(np.abs(u) - l_ / 2 - 1.3, z - h_ - 1.2), teinte * 0.6, 0.04, 0.7)
        d = baie(u, z, -2.0, h_, l_, 'cintre')
        t.trait(d - 0.3, teinte * 1.16, 0.24, 0.8)
        t.pose(d, np.array((40, 32, 28)) / 255)
        t.pose(np.where(z < h_ - l_ / 2, d + 0.25, 9.0), np.array((92, 64, 44)) / 255)
        t.trait(np.where((d < 0) & (z < h_ - l_ / 2), u, 9.0), np.array((30, 22, 18)) / 255, 0.04)
        for x in np.arange(-l_ / 2, l_ / 2, 0.6):
            t.trait(np.where((d < -0.25) & (z < h_ - l_ / 2), u - x, 9.0), np.array((58, 40, 28)) / 255, 0.02, 0.7)
        return t.c
    return f


def peindre_cheminee(q, flou):
    """Panneaux de pierre incrustés d'ardoise : ronds, losanges et niches."""
    a, z, l = q.T
    t = Toile(len(q), CREME * 0.97, flou)
    assises(t, a, z, 9871, CREME, 0.33, 0.7, 0.08)
    n = np.maximum(np.round(l / 1.6), 1)
    w = l / n
    u = np.abs(a % w - w / 2)
    v = z % 2.4 - 1.2
    rang = np.floor(z / 2.4) % 3
    rond_ = np.hypot(u, v) - 0.38
    losange = u * 1.2 + np.abs(v) - 0.62
    niche = np.maximum(u - 0.36, np.abs(v) - 0.85)
    d = np.where(rang == 0, rond_, np.where(rang == 1, losange, niche))
    t.trait(d - 0.14, CREME * 1.1, 0.10, 0.8)
    t.pose(d, BLEUTEE * 0.9)
    t.trait(u - w / 2 + 0.16, CREME * 0.68, 0.03, 0.6)
    t.trait(np.abs(v) - 1.12, CREME * 1.12, 0.07, 0.7)
    t.trait(np.abs(v) - 1.03, CREME * 0.62, 0.025, 0.6)
    coulures(t, a, z, 9872, 1.1, rouille=0.0)
    return t.c


def peindre_lucarne(q, flou):
    a, z, l = q.T
    t = Toile(len(q), CREME, flou)
    H = 4.8
    h = z * H
    u = a - l / 2
    assises(t, a, h, 9881, CREME, 0.33, 0.7, 0.06)
    d = np.maximum(np.abs(u) - l * 0.29, np.abs(h - H * 0.52) - H * 0.30)
    t.trait(d - 0.12, CREME * 1.08, 0.09, 0.8)
    t.trait(d - 0.22, CREME * 0.6, 0.025, 0.7)
    t.pose(d, VERRE)
    t.eclat(np.where(d < 0, 0.3 * bruit(q * (1.4, 1.1, 0), 9882), 0.0))
    t.trait(np.where(d < 0, u, 9.0), CREME, 0.07, 0.95)
    t.trait(np.where(d < 0, h - H * 0.60, 9.0), CREME, 0.07, 0.95)
    t.trait(np.abs(u) - l * 0.44, CREME * 0.66, 0.03, 0.7)
    for y in (0.9, 0.97):
        t.trait(h - H * y, CREME * 0.6, 0.03, 0.7)
    return t.c


def peindre_fronton(q, flou):
    a, z, l = q.T
    t = Toile(len(q), CREME * 1.02, flou)
    h = z * l
    u = a - l / 2
    d = np.hypot(u, h - l * 0.32) - l * 0.17
    t.trait(d, CREME * 0.6, 0.04, 0.8)
    t.pose(d + 0.08, CREME * 0.8)
    t.trait(h - 0.08, CREME * 0.6, 0.03, 0.7)
    t.eclat(0.08 * bruit(q * (2.0, 2.0, 0), 9891))
    return t.c


def peintres():
    grille = lambda z0, h, pas_=4.8: (z0, z0 + h, 1.9, pas_, 'droite', 1)
    donjon_ = [grille(2.4, 4.0), grille(9.9, 4.0), grille(17.2, 3.2)]
    ordres = (1.0, 7.8, 15.2, 22.0)
    aile_ = [grille(2.4, 4.0), grille(9.8, 3.8)]
    bas = ordonnance(9853, [grille(2.0, 3.6, 5.4)], 5.4, (0.6, BASSE))
    donj = ordonnance(9851, donjon_, 4.8, ordres)
    return {
        'pierre': peindre_mur(TUFFEAU, 9841, mousse=0.2, taille=(0.33, 0.7)), 'moulure': gris(CREME, 9842, 1.8), 'suie': gris(np.array((70, 64, 58)) / 255, 9843, 1.6),
        'donjon': donj, 'donjon-porte': porte(donj, 2.6, 5.0), 'tour-donjon': donj, 'tour-aile': ordonnance(9852, aile_, 4.8, (1.0, 7.8, 16.0)),
        'aile': ordonnance(9854, aile_, 4.8, (0.6, 7.8, 15.0)), 'enceinte': bas, 'porte': bas, 'portail': porte(ordonnance(9855, [], 5.0, (0.6, 10.4)), 3.4, 6.2),
        'attique': ordonnance(9856, [], 3.4, (CORNICHE - 6.0, CORNICHE + 3.4)), 'tourelle': ordonnance(9857, [(27.0, 29.4, 0.7, 1.6, 'cintre', 0)], 1.6, (22.0, 26.0, 31.0)),
        'loggia': ordonnance(9858, [(1.2, 5.6, 1.9, 2.6, 'cintre', 0), (7.6, 11.6, 1.9, 2.6, 'cintre', 0), (13.4, 16.8, 1.9, 2.6, 'cintre', 0)], 2.6, (0.4, 6.8, 12.7, 18.0)),
        'lanterne': ordonnance(9859, [(23.0, 31.4, 1.7, 2.5, 'cintre', 0)], 2.5, (22.0, 33.4), CREME),
        'lanterne-haute': ordonnance(9860, [(35.0, 39.4, 0.9, 1.75, 'cintre', 0), (42.0, 45.6, 0.45, 0.9, 'cintre', 0)], 1.75, (34.0, 40.6, 46.6), CREME),
        'lanternon': gris(CREME * 0.95, 9861, 1.8), 'cheminee': peindre_cheminee, 'lucarne': peindre_lucarne, 'fronton': peindre_fronton,
        'ardoise': peindre_ardoise(BLEUTEE, 9862, mousse=0.12), 'plomb': peindre_plomb(BLEUTEE * 1.1, 9863), 'terrasse': peindre_dalles(TUFFEAU * 0.86, 9864),
        'balustre': peindre_balustrade(CREME, 9865, 0.42),
    }

# L'abbaye du Mont-Saint-Michel (B-02, E-01) : importée par monuments.py. Ne se lance pas seule.
#
# Repère : mètres, +X vers l'est, +Y vers le nord, origine au milieu de l'emprise de la BD TOPO, z = 0 au niveau du parvis et de
# l'église (80 m NGF environ). Les murs descendent sous le rocher : le relief les coupe. Plan : contours de la BD TOPO ;
# élévations, baies et toits relevés sur des photographies (approchés, à vérifier).
from batisses import *

GRANIT = np.array((168, 156, 136)) / 255
SOMBRE = np.array((142, 131, 114)) / 255
CLAIR = np.array((186, 177, 160)) / 255
SCHISTE = np.array((98, 92, 84)) / 255
PLOMB = np.array((84, 92, 96)) / 255
OR = np.array((214, 170, 74)) / 255

EGLISE = repere(0.0, -2.9, 14.0)              # +x : le chevet
MERVEILLE = repere(-6.0, 42.3, 6.3)           # +x : l'est ; y = 0 : le mur nord
CROISEE = -3.0                                # abscisse du clocher
CHEVET = 15.0                                 # abscisse du centre de l'abside
FOND = -36.0                                  # pied des murs, dans le rocher
CRYPTE = -20.0                                # celui du chevet, caché par les logis


def travees(l, pas):
    """Abscisses des séparations entre les baies d'un pan de longueur `l` (voir `peindre_mur`)."""
    n = max(int((l + 0.3) // pas), 1)
    return [l * k / n for k in range(n + 1)]


def creneaux(C, z, sorte='granit', l=1.1, h=1.1, e=0.5, ferme=True):
    """Merlons le long d'une ligne."""
    C = [np.array(p[:2], float) for p in C]
    for a, b in zip(C, C[1:] + (C[:1] if ferme else [])):
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        n = np.array((-d[1], d[0])) * e
        for x in travees(L, 2 * l)[:-1]:
            p = a + d * (x + l / 2)
            q = p + d * l
            P = [p, q, q + n, p + n]
            for i in range(4):
                u, v = P[i], P[(i + 1) % 4]
                pan([(*u, z), (*v, z), (*v, z + h), (*u, z + h)], (v[1] - u[1], u[0] - v[0], 0), sorte, f'merlon-{i % 2}', pas=(0, 0))
            pente([(*P[0], z + h), (*P[1], z + h), (*P[2], z + h), (*P[3], z + h)], (0, 0, 1), sorte, 'merlon-dessus', pas=(0, 0))


def rangee(f, a, b, pas, dehors, l, e, z0, z1, sorte='granit', bouts=(True, True)):
    """Contreforts le long du mur a-b du repère `f`, un par séparation de travée."""
    L = math.dist(a, b)
    t = travees(L, pas)
    o = np.array(f(0, 0))
    d = np.array(f(*dehors)) - o
    for k, x in enumerate(t):
        if (k == 0 and not bouts[0]) or (k == len(t) - 1 and not bouts[1]):
            continue
        x = min(max(x, l / 2), L - l / 2)
        p = f(a[0] + (b[0] - a[0]) * x / L, a[1] + (b[1] - a[1]) * x / L)
        contrefort(p, d, l, e, z0, z1, sorte)


def nef():
    f = EGLISE
    x0, x1 = -35.0, CROISEE - 6.3
    c, b = 5.2, 10.3
    for s in (-1, 1):
        # Bas-côté, son toit en appentis, puis le mur haut.
        a, d = (f(x0, s * b), f(x1, s * b)) if s < 0 else (f(x1, s * b), f(x0, s * b))
        n = np.array((*(np.array(f(0, s)) - np.array(f(0, 0))), 0.0))
        pan([(*a, FOND / 2), (*d, FOND / 2), (*d, 8.6), (*a, 8.6)], n, 'bas-cote')
        rangee(f, (x0, s * b), (x1, s * b), 8.2, (0, s), 1.3, 1.1, FOND / 2, 7.0, bouts=(True, False))
        pente([f(x0, s * (b + 0.4), 8.5), f(x1, s * (b + 0.4), 8.5), f(x1, s * c, 11.8), f(x0, s * c, 11.8)], n + (0, 0, 1.5), 'schiste')
        a, d = (f(x0, s * c), f(x1, s * c)) if s < 0 else (f(x1, s * c), f(x0, s * c))
        pan([(*a, 11.6), (*d, 11.6), (*d, 17.0), (*a, 17.0)], n, 'nef-haute')
        rangee(f, (x0, s * c), (x1, s * c), 8.2, (0, s), 1.0, 0.5, 11.0, 16.0, bouts=(True, False))
    toit(f, x0, x1, -c, c, 17.0, 6.6, 'schiste')
    # Façade classique de 1780 : ordre à deux étages et fronton.
    o = -np.array((*(np.array(f(1, 0)) - np.array(f(0, 0))), 0.0))
    pan([f(x0, b, FOND / 2), f(x0, -b, FOND / 2), f(x0, -b, 8.6), f(x0, b, 8.6)], o, 'facade')
    pan([f(x0 - 0.02, c, 8.6), f(x0 - 0.02, -c, 8.6), f(x0 - 0.02, -c, 17.0), f(x0 - 0.02, c, 17.0)], o, 'facade-haute')
    pan([f(x0, c + 0.4, 17.0), f(x0, -c - 0.4, 17.0), f(x0, 0, 24.0)], o, 'granit')
    for s in (-1, 1):
        pan([f(x0, s * b, 8.6), f(x0, s * c, 8.6), f(x0, s * c, 12.0)] if s > 0 else [f(x0, -c, 8.6), f(x0, -b, 8.6), f(x0, -c, 12.0)], o, 'granit')
        for y in (b - 0.8, c, 2.0):
            contrefort(f(x0, s * y), o[:2], 0.9, 0.5, -1.0, 8.0, 'granit', 0.3)
        contrefort(f(x0, s * (c - 0.6)), o[:2], 0.9, 0.4, 8.6, 16.6, 'granit', 0.3)
    bandeau(f(x0 - 0.25, b), f(x0 - 0.25, -b), 8.6)
    bandeau(f(x0 - 0.25, c + 0.3), f(x0 - 0.25, -c - 0.3), 17.0)


def bandeau(a, b, z, e=0.5, h=0.45, sorte='clair'):
    """Corniche saillante, d'un point à l'autre."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array((-d[1], d[0]))
    C = [a - n * e / 2, b - n * e / 2, b + n * e / 2, a + n * e / 2]
    murs(C, z - h / 2, z + h / 2, sorte)
    pente([(*C[0], z + h / 2), (*C[1], z + h / 2), (*C[2], z + h / 2), (*C[3], z + h / 2)], (0, 0, 1), sorte)


def transept():
    f = EGLISE
    x0, x1, y = CROISEE - 6.3, CROISEE + 6.3, 20.3
    for s in (-1, 1):
        a, b = sorted((s * 5.2, s * y))
        murs([f(*p) for p in rectangle(x0, x1, a, b)], FOND / 2, 17.0, 'transept')
        toit(f, x0, x1, a, b, 17.0, 7.0, 'schiste', 'transept-pignon', axe='y')
        for x in (x0 + 0.7, x1 - 0.7):
            contrefort(f(x, s * y), np.array(f(0, s)) - np.array(f(0, 0)), 1.4, 1.2, FOND / 2, 14.5, 'granit')
        # Absidiole à l'est de chaque bras.
        c = f(x1, s * 16.4)
        rond(c, [(3.1, FOND / 2), (3.1, 7.5)], 'absidiole', 20)
        rond(c, [(3.5, 7.3), (0.0, 10.8)], 'schiste', 20)


def clocher():
    f = EGLISE
    r = 6.3
    C = [f(*p) for p in rectangle(CROISEE - r, CROISEE + r, -r, r)]
    murs(C, 14.0, 26.0, 'clocher-bas')
    C = [f(*p) for p in rectangle(CROISEE - r + 0.4, CROISEE + r - 0.4, -r + 0.4, r - 0.4)]
    murs(C, 26.0, 40.5, 'clocher')
    for z, e in ((26.0, 0.5), (33.4, 0.1), (40.5, 0.3)):
        K = [f(*p) for p in rectangle(CROISEE - r - e + 0.4, CROISEE + r + e - 0.4, -r - e + 0.4, r + e - 0.4)]
        for a, b in zip(K, K[1:] + K[:1]):
            bandeau(a, b, z)
    plat(C, 40.6, 'terrasse')
    balustrade(C, 40.7, 1.2, 'gothique')
    # Contreforts d'angle, et quatre clochetons.
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = (CROISEE + sx * (r - 0.9), sy * (r - 0.9))
            for d, q in (((sx, 0), (CROISEE + sx * (r - 0.4), p[1])), ((0, sy), (p[0], sy * (r - 0.4)))):
                contrefort(f(*q), np.array(f(*d)) - np.array(f(0, 0)), 1.5, 0.7, 24.0, 38.0, 'granit')
            c = f(CROISEE + sx * (r - 1.6), sy * (r - 1.6))
            rond(c, [(1.05, 40.6), (1.05, 44.2)], 'lanterne', 8, 'lanterne')
            rond(c, [(1.35, 44.2), (0.0, 49.5)], 'plomb', 8, 'lanterne-toit')
    # La flèche : souche carrée à quatre lucarnes, puis huit pans, et l'archange.
    c = np.array(f(CROISEE, 0.0))
    t = math.radians(14.0)
    rond(c, [(4.7, 40.6), (4.7, 44.5)], 'souche', 8, sortes={})
    fleche(cercle(*c, 5.0, 8, t + math.pi / 8), 44.4, 73.0, 'plomb', 0.035, 'fleche')
    for k in range(4):
        g = repere(CROISEE, 0.0, 90.0 * k, EGLISE)
        o = np.array((*(np.array(g(1, 0)) - np.array(g(0, 0))), 0.0))
        pan([g(4.9, -1.5, 41.0), g(4.9, 1.5, 41.0), g(4.9, 1.5, 47.0), g(4.9, -1.5, 47.0)], o, 'lucarne', 'lucarne-face')
        for s in (-1, 1):
            n = np.array((*(np.array(g(0, s)) - np.array(g(0, 0))), 0.0))
            pan([g(4.9, s * 1.5, 41.0), g(2.0, s * 1.5, 41.0), g(2.0, s * 1.5, 47.0), g(4.9, s * 1.5, 47.0)], n, 'granit', 'lucarne-joue')
            pente([g(5.1, s * 1.7, 46.8), g(1.0, s * 1.7, 46.8), g(1.0, 0, 50.8), g(5.1, 0, 50.8)], n + (0, 0, 0.6), 'plomb', 'lucarne-toit')
        pan([g(4.9, -1.5, 47.0), g(4.9, 1.5, 47.0), g(4.9, 0, 50.6)], o, 'granit', 'lucarne-pignon')
    archange(c, 73.0, t)


def archange(c, z, t):
    """Saint Michel terrassant le dragon, bras levé, ailes ouvertes : cuivre doré."""
    c = np.array((*c, 0.0))
    u, v = np.array((math.cos(t), math.sin(t), 0)), np.array((-math.sin(t), math.cos(t), 0))
    rond(c[:2], [(0.55, z - 0.4), (0.45, z + 0.3)], 'plomb', 8)
    rond(c[:2], [(0.55, z + 0.3), (0.35, z + 1.4), (0.42, z + 2.3), (0.16, z + 2.65)], 'or', 8, pas=(1, 2))
    boule(c + (0, 0, z + 2.85), 0.22, 'or', 8, (1, 1))
    for s in (-1, 1):
        for k in (1, -1):
            P = [c - u * 0.25 + v * s * 0.15 + (0, 0, z + 1.5), c - u * 0.7 + v * s * 1.1 + (0, 0, z + 1.2),
                 c - u * 0.8 + v * s * 1.5 + (0, 0, z + 3.4), c - u * 0.35 + v * s * 0.25 + (0, 0, z + 2.5)]
            quad(*P, u * k, 'or', plan='aile')
    barre(c + v * 0.3 + (0, 0, z + 2.3), c + v * 0.75 + (0, 0, z + 3.1), 0.09, 'or', 4)
    barre(c + v * 0.75 + (0, 0, z + 3.0), c + v * 0.55 + u * 0.3 + (0, 0, z + 4.3), 0.045, 'or', 4)


def choeur():
    f = EGLISE
    haut, bas_ = 25.0, 9.0
    x0 = CROISEE + 6.3
    A = [math.radians(a) for a in range(-90, 91, 36)]
    abside = [(CHEVET + 5.8 * math.cos(a), 5.8 * math.sin(a)) for a in A]
    # Vaisseau haut : verrières, garde-corps, toit et sa croupe à cinq pans.
    C = [(x0, -5.8), *abside, (x0, 5.8)]
    murs([f(*p) for p in C], bas_, haut, 'choeur-haut', sauf=(len(C) - 1,))
    balustrade([f(*p) for p in C], haut, 1.3, 'gothique', ferme=False)
    m = 34.0
    for s in (-1, 1):
        n = np.array((*(np.array(f(0, s)) - np.array(f(0, 0))), 0.7))
        pente([f(x0, s * 5.3, haut), f(CHEVET, s * 5.3, haut), f(CHEVET, 0, m), f(x0, 0, m)], n, 'schiste')
    B = [(CHEVET + 5.3 * math.cos(a), 5.3 * math.sin(a)) for a in A]
    for a, b in zip(B, B[1:]):
        n = np.array((*(np.array(f((a[0] + b[0]) / 2 - CHEVET, (a[1] + b[1]) / 2)) - np.array(f(0, 0))), 3.0))
        pente([f(*a, haut), f(*b, haut), f(CHEVET, 0, m)], n, 'schiste')
    # Déambulatoire et chapelles rayonnantes : deux pans par travée, une terrasse en pierre.
    R = 14.0
    A2 = [math.radians(a) for a in range(-90, 91, 18)]
    D = [(x0, -R), *[(CHEVET + (R if k % 2 == 0 else R + 0.9) * math.cos(a), (R if k % 2 == 0 else R + 0.9) * math.sin(a)) for k, a in enumerate(A2)], (x0, R)]
    murs([f(*p) for p in D], CRYPTE, bas_, 'chapelles', sauf=(len(D) - 1,))
    plat([f(*p) for p in D], bas_ - 0.3, 'terrasse')
    balustrade([f(*p) for p in D], bas_, 1.2, 'gothique', ferme=False)
    # Culées à pinacles et doubles volées d'arcs-boutants.
    P = [((x, s * R), (x, s * 5.8), (0, s)) for s in (-1, 1) for x in (x0 + 1.6, x0 + 6.8, CHEVET)]
    P += [((CHEVET + R * math.cos(a), R * math.sin(a)), (CHEVET + 5.8 * math.cos(a), 5.8 * math.sin(a)), (math.cos(a), math.sin(a))) for a in A[1:-1]]
    for (a, b, d) in P:
        a, b, d = np.array(a), np.array(b), np.array(d, float)
        w = np.array(f(*d)) - np.array(f(0, 0))
        contrefort(f(*(a - d * 0.1)), w, 1.3, 1.5, CRYPTE, bas_ + 1.0, 'granit', 1.2)
        k = a - d * 1.0                                                # la pile, au-dessus de la terrasse
        t = np.array((-d[1], d[0]))
        Q = [f(*(k + d * i * 1.2 + t * j * 0.55)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        murs(Q, bas_ - 0.3, 20.0, 'granit')
        fleche(Q, 20.0, 21.4, 'granit')
        for i in (-0.75, 0.75):
            pinacle(*f(*(k + d * i)), 19.6, 0.8, 6.0 if i > 0 else 4.4, 'pinacle', 'pinacle', f'pinacle-{i > 0}')
        arc_boutant(np.array(f(*(k - d * 1.1), 18.2)), np.array(f(*b, 23.0)), 0.6, 0.7, 'granit')
        arc_boutant(np.array(f(*(k - d * 1.1), 12.6)), np.array(f(*b, 16.6)), 0.6, 0.7, 'granit')
        pinacle(*f(*b), haut - 0.5, 0.7, 4.2, 'pinacle', 'pinacle', 'pinacle-haut')


def merveille():
    f = MERVEILLE
    # Bâtiment de l'est : aumônerie, salle des Hôtes, réfectoire.
    x1, y0, z1 = 38.4, -14.5, 13.0
    b = [f(*p) for p in rectangle(0.0, x1, y0, 0.0)]
    murs(b, FOND, z1, 'refectoire', sortes={1: 'refectoire-pignon', 3: 'refectoire-pignon'}, pieds={0: -14.0, 3: -1.0})
    toit(f, 0.0, x1, y0, 0.0, z1, 9.6, 'schiste', 'pignon')
    rangee(f, (0.0, 0.0), (x1, 0.0), 4.7, (0, 1), 1.5, 1.9, FOND, -1.2)
    for y in (0.8 + y0, -4.8, -9.7):
        contrefort(f(x1, y), np.array(f(1, 0)) - np.array(f(0, 0)), 1.4, 1.4, FOND, -3.0, 'granit')
    # Appentis des cuisines, au sud, et la tour des Corbins, à l'angle.
    murs([f(*p) for p in rectangle(0.5, 35.0, -21.8, y0)], FOND / 2, -1.0, 'appentis')
    n = np.array((*(np.array(f(0, -1)) - np.array(f(0, 0))), 2.0))
    pente([f(0.5, -22.1, -1.1), f(35.0, -22.1, -1.1), f(35.0, y0, 2.4), f(0.5, y0, 2.4)], n, 'schiste')
    for x, s in ((0.5, -1), (35.0, 1)):
        pan([f(x, -21.8, -1.0), f(x, y0, -1.0), f(x, y0, 2.4)], np.array((*(np.array(f(s, 0)) - np.array(f(0, 0))), 0.0)), 'granit')
    c = f(x1 + 0.6, -0.4)
    rond(c, [(2.1, FOND), (2.1, 14.5)], 'tourelle', 12)
    rond(c, [(2.4, 14.5), (0.0, 21.5)], 'granit', 12)
    # Bâtiment de l'ouest : cellier, salle des Chevaliers, cloître.
    x0, y1, z1 = -36.3, -25.0, 1.2
    murs([f(*p) for p in rectangle(x0, 0.0, y1, 0.0)], FOND, z1, 'chevaliers', sauf=(1,), pieds={0: -6.0})
    plat([f(*p) for p in rectangle(x0, 0.0, y1, 0.0)], -0.2, 'dallage')
    rangee(f, (x0, 0.0), (0.0, 0.0), 6.0, (0, 1), 1.6, 1.7, FOND, -5.0, bouts=(True, False))
    rangee(f, (x0, y1 + 6.0), (x0, 0.0), 6.0, (-1, 0), 1.6, 1.5, FOND, -5.0)
    cloitre(f)
    # Le chartrier, à l'angle du nord-ouest.
    corps(f, x0 + 0.3, x0 + 6.0, -6.2, -0.3, -1.0, 5.2, 3.6, 'chartrier', 'schiste', axe='y')
    creneaux([f(x0 + 0.1, y1), f(x0 + 0.1, -6.4)][::-1], z1, ferme=False)


def cloitre(f):
    """Galeries à toit double autour du jardin, portées par des colonnettes en quinconce."""
    dehors = rectangle(-28.0, -0.1, -24.8, -0.1)
    dedans = rectangle(-22.8, -4.2, -19.4, -7.2)
    faite = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(dehors, dedans)]
    murs([f(*p) for p in dehors], -0.2, 4.0, 'cloitre-dehors')
    plat([f(*p) for p in dedans], -0.1, 'jardin')
    for i in range(4):
        j = (i + 1) % 4
        a, b = dedans[i], dedans[j]
        n = np.array((b[1] - a[1], a[0] - b[0])) / math.dist(a, b)     # vers la galerie
        o = np.array((*(np.array(f(*n)) - np.array(f(0, 0))), 0.0))
        pan([f(*b, -0.1), f(*a, -0.1), f(*a, 3.5), f(*b, 3.5)], -o, 'arcature')
        pente([f(*b, 3.4), f(*a, 3.4), f(*faite[i], 6.4), f(*faite[j], 6.4)], -o + (0, 0, 1.0), 'schiste')
        pente([f(*dehors[i], 4.0), f(*dehors[j], 4.0), f(*faite[j], 6.4), f(*faite[i], 6.4)], o + (0, 0, 1.0), 'schiste')


def monastere():
    """Dortoir et logis entre le cloître et la nef."""
    f = EGLISE
    corps(f, -37.0, -22.8, 10.4, 27.5, FOND, 5.5, 7.6, 'dortoir', 'schiste', axe='y')
    corps(f, -20.6, CROISEE - 6.0, 12.4, 21.0, FOND / 2, 5.0, 5.0, 'dortoir', 'schiste')
    rangee(f, (-37.0, 10.4), (-37.0, 27.5), 5.6, (-1, 0), 1.4, 1.3, FOND, -2.0)


def logis():
    """Logis abbatiaux, Belle-Chaise, châtelet et bâtiments du sud : les hautes façades au-dessus du village."""
    f = repere(-12.0, -37.6, 0.0)
    corps(f, 0.0, 14.0, 0.0, 7.4, FOND, -6.0, 5.2, 'logis', 'schiste')
    rangee(f, (0.0, 0.0), (14.0, 0.0), 4.6, (0, -1), 1.5, 1.6, FOND, -11.0)
    f = repere(1.4, -36.0, 24.5)
    corps(f, 0.0, 18.0, 0.0, 7.0, FOND, -4.5, 5.0, 'logis', 'schiste')
    rangee(f, (0.0, 0.0), (18.0, 0.0), 4.6, (0, -1), 1.5, 1.6, FOND, -10.0)
    f = repere(20.2, -32.5, 32.5)
    corps(f, 0.0, 15.4, 0.0, 11.8, FOND - 6, -2.5, 7.8, 'logis', 'schiste')
    rangee(f, (0.0, 0.0), (15.4, 0.0), 4.6, (0, -1), 1.6, 1.9, FOND - 6, -9.0)
    f = repere(29.5, -19.8, 59.0)
    corps(f, 0.0, 19.5, 0.0, 6.4, FOND - 6, -5.0, 4.8, 'logis', 'schiste')
    rangee(f, (0.0, 0.0), (19.5, 0.0), 4.6, (0, -1), 1.4, 1.4, FOND - 6, -12.0)
    # Le grand degré, entre les logis et le chevet : une cour en terrasse.
    C = [(7.0, -26.4), (12.0, -23.8), (25.0, -14.7), (32.7, -2.0), (26.6, -2.6), (24.0, -9.0), (16.0, -14.0), (9.0, -17.0)]
    murs(C, FOND, -5.0, 'granit')
    plat(C, -5.4, 'dallage')
    # Belle-Chaise, et le châtelet à deux tourelles en encorbellement.
    f = repere(27.1, -1.4, -6.5)
    corps(f, 0.0, 20.6, 0.0, 10.0, FOND - 6, -5.0, 7.0, 'belle-chaise', 'schiste')
    rangee(f, (20.6, 0.0), (20.6, 10.0), 4.6, (1, 0), 1.3, 1.2, FOND - 6, -13.0)
    C = [(40.3, 10.0), (49.4, 11.6), (48.6, 19.0), (38.6, 19.3)]
    murs(C, FOND - 6, -9.5, 'chatelet')
    plat(C, -10.4, 'dallage')
    creneaux(C, -9.5)
    for x, y in ((40.2, 19.0), (47.2, 18.6)):
        rond((x, y), [(2.2, FOND - 6), (2.2, -11.0), (2.7, -10.2), (2.7, -7.6)], 'tourelle', 14)
        plat(cercle(x, y, 2.7, 14), -8.2, 'dallage')
        creneaux(cercle(x, y, 2.7, 6, 0.3), -7.7, l=0.9)
    C = [(36.2, 34.0), (44.0, 33.7), (44.4, 31.0), (41.7, 25.0), (41.7, 19.0), (36.2, 19.0)]
    murs(C, FOND - 6, -12.0, 'granit')
    plat(C, -12.6, 'dallage')
    creneaux(C[:5], -12.0, ferme=False)
    # Procure, au sud du parvis, et la citerne contre la nef.
    f = repere(-41.3, -25.5, 15.2)
    corps(f, 0.0, 12.0, -7.0, 0.0, FOND, -2.5, 5.0, 'dortoir', 'schiste')
    f = repere(-26.0, -33.0, 105.0)
    corps(f, 0.0, 11.5, 0.0, 5.0, FOND, -1.5, 4.2, 'dortoir', 'schiste')
    f = repere(-12.9, -25.4, 12.0)
    corps(f, 0.0, 5.8, 0.0, 6.6, FOND / 2, 0.2, 2.6, 'granit', 'schiste')


def terrasse():
    """Murs de soutènement du parvis, à l'ouest, et leur parapet."""
    C = [(-41.0, 8.6), (-61.5, 5.0), (-63.5, -8.0), (-61.5, -22.2), (-41.4, -22.0)]
    for a, b in zip(C, C[1:]):
        n = np.array((a[1] - b[1], b[0] - a[0], 0.0)) / -math.dist(a, b)      # C tourne dans le sens direct
        L = math.dist(a, b)
        pan([(*b, FOND), (*a, FOND), (*a, 1.1), (*b, 1.1)], n, 'granit')
        pan([(*(np.array(a) - n[:2] * 0.5), -0.5), (*(np.array(b) - n[:2] * 0.5), -0.5), (*(np.array(b) - n[:2] * 0.5), 1.1), (*(np.array(a) - n[:2] * 0.5), 1.1)], -n, 'granit')
        pente([(*a, 1.1), (*b, 1.1), (*(np.array(b) - n[:2] * 0.5), 1.1), (*(np.array(a) - n[:2] * 0.5), 1.1)], (0, 0, 1), 'granit')
        for x in travees(L, 6.0)[1:-1]:
            contrefort(np.array(a) + (np.array(b) - a) * x / L, n[:2], 1.5, 1.3, FOND, -2.5, 'granit')


def abbaye():
    dans(0)
    nef(); transept(); clocher(); choeur()
    dans(1)
    merveille(); monastere(); logis(); terrasse()
    return peintres()


# ---------------------------------------------------------------------------
# Peinture.


def peindre_facade(q, flou):
    """Bas de la façade : portail en plein cintre entre des colonnes, deux petites portes."""
    a, z, l = q.T
    t = Toile(len(q), CLAIR, flou)
    assises(t, a, z, 9801, CLAIR, 0.45, 1.1, 0.08)
    u = a - l / 2
    for x, w, h in ((0.0, 2.4, 5.2), (-7.4, 1.4, 3.4), (7.4, 1.4, 3.4)):
        d = baie(u - x, z, 0.0, h, w, 'cintre')
        t.trait(d - 0.25, CLAIR * 1.12, 0.22, 0.8)
        t.pose(d, np.array((66, 46, 34)) / 255)
        t.trait(np.where(d < 0, u - x, 9.0), np.array((34, 26, 20)) / 255, 0.03)
        t.trait(np.where(d < 0.05, d + 0.1, 9.0), CLAIR * 0.4, 0.09, 0.8)
    coulures(t, a, z, 9802, 1.0, rouille=0.1)
    return t.c


def peindre_arcature(q, flou):
    """Colonnettes du cloître devant l'ombre des galeries : une rangée devant, une en quinconce derrière."""
    a, z, _ = q.T
    t = Toile(len(q), np.array((52, 46, 40)) / 255, flou)
    p = 0.78
    for decale, ton in ((0.5, 0.55), (0.0, 1.0)):
        u = np.abs((a / p + decale) % 1 - 0.5) * p
        c = CLAIR * ton * (0.9, 0.86, 0.82)
        t.pose(np.maximum(u - 0.07, np.abs(z - 1.35) - 0.75), c)
        t.pose(np.maximum(u - 0.13, np.abs(z - 2.05) - 0.11), c * 1.06)
        arc = np.hypot(p / 2 - u + 0.10, np.maximum(z - 2.15, 0)) - p / 2        # l'arc brisé, entre deux colonnettes
        t.pose(np.maximum(-arc, 2.15 - z) if ton == 1.0 else np.maximum(-arc - 0.05, 2.15 - z), c)
    t.pose(0.6 - z, CLAIR * 0.92)
    t.pose(2.75 - z, CLAIR * 0.98)
    f = np.hypot((a / p % 1 - 0.5) * p, z - 3.0) - 0.16
    t.trait(f, CLAIR * 0.6, 0.03, 0.8)
    t.trait(z - 2.78, CLAIR * 0.6, 0.03, 0.7)
    t.eclat(0.08 * bruit(q * (0.8, 0.9, 0), 9811))
    return t.c


def peindre_jardin(q, flou):
    a, b, _ = q.T
    t = Toile(len(q), np.array((86, 104, 58)) / 255, flou)
    t.eclat(0.18 * bruit(q * (0.9, 0.9, 0), 9821) + 0.12 * bruit(q * (4, 4, 0), 9822))
    return t.c


def peindre_or(q, flou):
    t = Toile(len(q), OR, flou)
    t.eclat(0.16 * bruit(q * 2.0, 9831) + 0.06 * bruit(q * 9.0, 9832))
    return t.c


def peintres():
    m = peindre_mur
    return {
        'granit': m(GRANIT, 9701), 'clair': m(CLAIR, 9702), 'pinacle': m(CLAIR, 9703, mousse=0.6),
        'bas-cote': m(GRANIT, 9704, [(3.0, 6.9, 1.5, 8.2, 'cintre', 0)], [8.2]),
        'nef-haute': m(GRANIT, 9705, [(12.8, 15.8, 1.3, 8.2, 'cintre', 0)], [16.8]),
        'facade': peindre_facade, 'facade-haute': m(CLAIR, 9706, [(10.2, 14.6, 1.6, 3.4, 'cintre', 0)], [16.4], taille=(0.45, 1.1)),
        'transept': m(GRANIT, 9707, [(8.6, 13.4, 1.6, 6.0, 'cintre', 0), (2.0, 5.0, 1.2, 6.0, 'cintre', 0)], [7.4, 16.7]),
        'transept-pignon': m(GRANIT, 9708, [(18.4, 20.4, 1.0, 12.0, 'cintre', 0)]),
        'absidiole': m(GRANIT, 9709, [(2.6, 5.4, 0.9, 4.6, 'cintre', 0)], [7.2]),
        'clocher-bas': m(GRANIT, 9710, [(18.6, 24.2, 1.5, 4.0, 'cintre', 0)], [25.4]),
        'clocher': m(CLAIR, 9711, [(27.2, 32.4, 1.3, 2.3, 'cintre', 0), (34.4, 39.4, 1.5, 3.8, 'cintre', 1)], [33.4]),
        'lanterne': m(CLAIR, 9712, [(41.2, 43.8, 0.5, 0.75, 'cintre', 0)]), 'souche': m(CLAIR, 9713, [(41.2, 44.0, 1.0, 3.6, 'cintre', 0)]),
        'lucarne': m(CLAIR, 9714, [(41.6, 46.4, 1.7, 2.9, 'brisee', 1)]),
        'choeur-haut': m(CLAIR, 9715, [(13.6, 23.8, 2.5, 3.4, 'brisee', 2), (9.6, 12.6, 2.4, 3.4, 'droite', 3)], [13.1, 24.7]),
        'chapelles': m(GRANIT, 9716, [(1.4, 7.6, 2.4, 4.0, 'brisee', 2), (-9.0, -6.0, 0.9, 4.0, 'cintre', 0)], [0.6, 8.7]),
        'refectoire': m(GRANIT, 9717, [(3.4, 10.8, 0.42, 1.2, 'cintre', 0), (-16.5, -8.0, 1.5, 4.7, 'brisee', 1), (-27.0, -24.5, 0.8, 4.7, 'cintre', 0)],
                        [-20.0, 0.6, 12.6]),
        'refectoire-pignon': m(GRANIT, 9718, [(4.0, 11.5, 1.3, 7.0, 'brisee', 0), (-16.0, -9.0, 1.4, 4.7, 'brisee', 1), (-26.0, -24.0, 0.8, 4.7, 'cintre', 0)],
                               [-20.0, 0.6]),
        'pignon': m(GRANIT, 9719, [(14.4, 16.6, 0.9, 9.0, 'cintre', 0)]),
        'chevaliers': m(GRANIT, 9720, [(-7.8, -5.2, 1.7, 6.0, 'cintre', 0), (-15.5, -9.2, 2.1, 6.0, 'brisee', 1), (-27.5, -25.0, 0.8, 6.0, 'cintre', 0)],
                        [-19.0, -3.4, 0.8]),
        'appentis': m(SOMBRE, 9721, [(-5.4, -3.2, 0.9, 4.2, 'droite', 0)]),
        'tourelle': m(GRANIT, 9722, [(-20.0, -18.4, 0.3, 6.0, 'droite', 0), (4.0, 5.8, 0.3, 6.0, 'droite', 0)], [-11.0]),
        'chartrier': m(GRANIT, 9723, [(1.8, 3.8, 0.9, 2.8, 'droite', 0)]),
        'cloitre-dehors': m(GRANIT, 9724, [(1.0, 2.6, 0.6, 3.0, 'cintre', 0)]),
        'dortoir': m(SOMBRE, 9725, [(1.4, 3.8, 0.9, 3.6, 'cintre', 0), (-8.0, -5.8, 0.9, 3.6, 'droite', 0), (-15.0, -13.2, 0.7, 3.6, 'droite', 0)], [0.0]),
        'logis': m(GRANIT, 9726, [(-9.6, -7.0, 1.4, 4.6, 'droite', 1), (-14.4, -11.6, 1.4, 4.6, 'droite', 1), (-19.4, -16.8, 1.3, 4.6, 'droite', 1),
                                  (-24.0, -22.2, 0.9, 4.6, 'droite', 0)], [-10.6, -15.4]),
        'belle-chaise': m(GRANIT, 9727, [(-11.6, -6.8, 1.5, 3.4, 'brisee', 1), (-18.6, -16.0, 1.1, 5.0, 'droite', 0), (-24.6, -23.0, 0.7, 5.0, 'droite', 0)], [-13.0]),
        'chatelet': m(GRANIT, 9728, [(-15.0, -13.2, 0.8, 4.4, 'droite', 0), (-23.0, -21.2, 0.8, 4.4, 'droite', 0)], [-11.0]),
        'schiste': peindre_ardoise(SCHISTE, 9741), 'plomb': peindre_plomb(PLOMB, 9742),
        'gothique': peindre_balustrade(CLAIR, 9743, 0.7, 'quatre-feuilles'), 'terrasse': peindre_dalles(CLAIR * 0.86, 9744),
        'dallage': peindre_dalles(SOMBRE, 9745), 'arcature': peindre_arcature, 'jardin': peindre_jardin, 'or': peindre_or,
    }

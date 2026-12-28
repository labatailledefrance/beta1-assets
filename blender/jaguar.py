# Jaguar, EBRC 6 × 6 (E-01) : importé par terrestres.py. Canon de 40 mm à munitions télescopées, lance-missiles Akeron MP
# à tribord de la tourelle, tourelleau de 7,62 sur le viseur du chef. Cotes publiques : environ 7,80 m canon vers
# l'avant, 2,99 m de large ; le reste relevé sur des photographies (à vérifier).
import griffon
from camions import des_deux
from griffon import plus, vers
from roulants import *
from vbci_vci import coffre, pans

R, L, RJ = 0.625, 0.385, 0.30                   # roue, celle du Griffon
ESSIEUX, YR = (2.31, -0.54, -2.27), 1.26
ZR = R + 0.05
BAS = [(1.16, 1.02), (1.40, 1.30), (1.455, 1.50)]
SECTIONS = [
    (3.35, [(0.74, 0.98), (0.80, 1.24), (0.83, 1.51), (0.80, 1.56), (0.0, 1.57)]),
    (2.74, [(1.10, 1.06), (1.38, 1.27), (1.445, 1.50), (1.38, 1.60), (0.0, 1.62)]),
    (1.86, [*BAS, (1.36, 1.70), (0.0, 1.72)]),
    (1.20, [*BAS, (1.33, 1.99), (0.0, 2.01)]),
    (-3.02, [*BAS, (1.33, 1.99), (0.0, 2.01)]),
    (-3.45, [(0.90, 1.12), (1.06, 1.32), (1.12, 1.50), (1.02, 1.94), (0.0, 1.97)]),
]
CAMO = lambda q: scorpion(q, 3211, 0.30)
O = np.array((0.15, 0.0, 2.01))                 # axe de la tourelle
P = O + (0.92, 0.0, 0.38)                       # tourillons du canon
HAUT = 0.66                                     # toit de la tourelle, au-dessus de `O`
JOINTS = (0.98, -0.36, -1.32, -2.58)            # joints des panneaux du flanc haut


def flanc(x):
    """Plan du flanc haut (bâbord), u vers l'arrière, v depuis la ceinture."""
    return face((x, 1.457, 1.50), (-1, 0, 0), (0, -0.125, 0.49))


def details(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    cote = (a > 1.28) & (z > 1.52) & (x < 1.22) & (x > -3.05)
    for b in np.arange(-2.95, 1.2, 0.24):
        for c in (1.57, 1.93):
            t.pose(np.where(cote, np.hypot(x - b, z - c), 9.0) - 0.011, NOIR, 0.5)
    for b in JOINTS:
        t.trait(np.where(cote, x - b, 9.0), NOIR, 0.006, 0.6)
    t.trait(np.where((a > 1.40) & (x < 1.9) & (x > -3.0), z - 1.508, 9.0), NOIR, 0.006, 0.55)
    # Plage avant et toit : revêtement antidérapant, boulons.
    plage = (z > 1.545) & (x > 1.86) & (a < 1.36) & (z < 1.775 - 0.1 * (x - 1.86))
    toit = (z > 1.96) & (z < 2.03) & (a < 1.31)
    g = bruit(q * 55, 3212)
    t.eclat(np.where(plage | toit, -0.04 + 0.11 * g, 0.0))
    for b in (1.98, 2.34, 2.70, 3.06, 3.28):
        for c in (0.12, 0.46, 0.80, 1.14):
            t.pose(np.where(plage, np.hypot(x - b, a - c), 9.0) - 0.012, NOIR, 0.45)
    for b in (0.1, -1.1, -2.2):
        t.trait(np.where(toit, x - b, 9.0), NOIR, 0.006, 0.5)
    # Tourelle : boulons en rang près des arêtes.
    haut = z > 2.60
    for b in np.arange(-1.4, 1.0, 0.20):
        t.pose(np.where(haut, np.hypot(x - b, a - 0.56), 9.0) - 0.010, NOIR, 0.5)


def pastille_28(q, flou):
    """Pastille verte de la classe de pont."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((38, 116, 88)) / 255, flou)
    _, l = texte('28', 0.085, ppm=900, flou=flou / 2)
    ecrire(t, '28', 0.085, u, v, -l / 2, -0.0425, NOIR, flou=flou / 2)
    t.eclat(0.06 * bruit(q * 30, 3213))
    return t.c


def nid(q, flou):
    """Grille en nid d'abeilles des phares, sur fond noir."""
    u, v, _ = q.T
    m = 0.042
    k = np.stack([u / m, v / m], 1)
    d = np.full(len(q), 9.0)
    for o in ((0.0, 0.0), (0.5, 0.866)):
        w = np.stack([(k[:, 0] - o[0] + 0.5) % 1.0 - 0.5, (k[:, 1] - o[1] + 0.866) % 1.732 - 0.866], 1)
        w = np.abs(w)
        d = np.minimum(d, np.maximum(w[:, 0], w[:, 0] * 0.5 + w[:, 1] * 0.866))
    t = Toile(len(q), NOIR * 0.5, flou)
    t.pose((0.42 - d) * m, TERRE_DE_FRANCE * 0.5, 0.9)
    return t.c


def peindre_fut(q, flou):
    """Manchon du canon : camouflage au point du modèle, rangs de vis, bouts sombres."""
    c = CAMO(q)
    t = Toile(len(q), (0, 0, 0), flou)
    t.c = c.astype(np.float32)
    x, y, z = q.T
    for b in np.arange(P[0] + 0.7, P[0] + 2.9, 0.13):
        t.pose(np.where(z > P[2] + 0.04, np.hypot(x - b, np.abs(y) - 0.055), 9.0) - 0.009, NOIR, 0.6)
    patine(t, q, 3214, (0.9, 0.9, 0.35), 1.0)
    t.eclat(0.04 * bruit(q * 30, 3215))
    return t.c


def nappe_quad(a, b, c, d, plan, sorte, sens):
    """Panneau tendu sur quatre points, peint au point du modèle."""
    A = np.array([[a, b], [d, c]], float)
    A = np.array([[A[0, 0] * (1 - k) + A[0, 1] * k for k in (0, 0.5, 1)], [A[1, 0] * (1 - k) + A[1, 1] * k for k in (0, 0.5, 1)]])
    u = np.concatenate([np.zeros((2, 1)), np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2), 1)], 1)
    u = u - u[:, -1:] / 2
    h = float(np.linalg.norm(A[1, 1] - A[0, 1]))
    nappe(A, np.stack([u, np.array([[0.0] * 3, [h] * 3])], 2), plan, sorte, sens, (1, 1))


def chassis():
    coque(SECTIONS, [(x, ZR, 0.735) for x in ESSIEUX], n=8, sortes=('caisse', 'toit'), bouts=('caisse', 'caisse'), fond=0.72)
    # Ventre en auge, étrave basse, dessous des pointes avant et arrière.
    loft([(0.50, rectangle(-3.05, 2.60, -0.34, 0.34)), (0.76, rectangle(-3.20, 2.86, -0.66, 0.66)), (1.10, rectangle(-3.20, 2.90, -0.72, 0.72))], 'passage', None, 'passage', plan='fond', pas=(1, 1))
    nappe_quad((2.86, -0.62, 0.70), (2.86, 0.62, 0.70), (3.35, 0.74, 0.98), (3.35, -0.74, 0.98), 'etrave', 'caisse', (0.5, 0, -0.8))
    nappe_quad((2.56, -0.50, 0.52), (2.56, 0.50, 0.52), (2.86, 0.62, 0.70), (2.86, -0.62, 0.70), 'etrave-basse', 'caisse', (0.5, 0, -0.8))
    nappe_quad((-3.18, -0.66, 0.78), (-3.18, 0.66, 0.78), (-3.45, 0.90, 1.12), (-3.45, -0.90, 1.12), 'croupe', 'caisse', (-0.8, 0, -0.5))
    for s in (1, -1):
        for A, plan in (((3.35, 0.74, 0.98), 'av'), ((-3.45, 0.90, 1.12), 'ar')):
            x = 2.80 if plan == 'av' else -3.02
            nappe_quad((x, s * 0.66, 0.98), (x, s * 1.12, 1.05), np.array(A) * (1, s, 1), (A[0] * 0.98, s * 0.62, A[2]), f'dessous-{plan}{s}', 'passage', (0, 0, -1))
    for x in ESSIEUX:
        train(x, YR, R, L, RJ, rm=0.13, moyeu=0.08)
        for s in (1, -1):                       # combinés, triangles
            barre((x + 0.22, s * 0.86, 0.50), (x + 0.16, s * 0.80, 1.20), 0.058, 'essieu', 8)
            barre((x + 0.02, s * 1.00, 0.50), (x - 0.30, s * 0.60, 0.62), 0.035, 'essieu', 6)
            barre((x + 0.02, s * 1.00, 0.50), (x + 0.30, s * 0.60, 0.62), 0.035, 'essieu', 6)


def bas_de_flanc():
    """Caisson blindé entre les deux premiers essieux, son étrave au-dessus du pneu, trappes, feux."""
    for s in (1, -1):
        C = lambda x0, x1, xh, a, b: [(x, s * y) for x, y in ([(x0, a), (xh, a), (x1, b), (x0, b)] if s > 0 else [(x0, b), (x1, b), (xh, a), (x0, a)])]
        L_ = [(0.50, C(0.26, 1.34, 1.36, 0.74, 1.40)), (0.58, C(0.22, 1.40, 1.44, 0.74, 1.49)), (1.02, C(0.22, 1.46, 1.48, 0.74, 1.49)), (1.30, C(0.12, 1.66, 1.66, 0.80, 1.49)), (1.46, C(0.12, 1.92, 1.92, 0.90, 1.485)), (1.50, C(0.14, 1.92, 1.92, 0.90, 1.46))]
        pans((0, 0, 0), L_, 'caisse', f'caisson{s}', pas=(1, 1))
        k = face((0.70, s * 1.491, 0.80), (-s, 0, 0), (0, 0, 1))
        u = lambda x, s=s: (0.70 - x) * s
        q = lambda x0, x1, z0, z1, e=0.016, r=0.02, plan=None, **o: plaque(k, cadre(*sorted((u(x0), u(x1))), z0 - 0.80, z1 - 0.80, r), e, 'caisse', plan=plan, **o)
        q(0.28, 1.36, 0.62, 0.98, plan='porte-caisson', pas=(1, 1), c=0.006)
        q(0.78, 1.10, 1.08, 1.40, plan='trappe-caisson', c=0.006)
        for x, z in ((0.44, 1.24), (0.94, 1.24), (0.42, 0.80), (1.24, 0.80)):
            verrou(plus(k, u(x), z - 0.80, 0.014))
        for x in (0.32, 0.66, 1.00, 1.32):      # charnières basses
            barre(k((u(x) - 0.05, 0.18, 0.012)), k((u(x) + 0.05, 0.18, 0.012)), 0.018, 'charniere', 6)
        plaque(plus(k, u(1.58), 1.40 - 0.80), cadre(-0.05, 0.05, -0.022, 0.022), 0.014, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)
        # Bandeau au-dessus des roues arrière : panneaux à étriers.
        f = face((-1.42, s * 1.468, 1.50), (-s, 0, 0), (0, 0, 1))
        plaque(f, cadre(-0.30, 0.30, -0.165, -0.015, 0.02), 0.030, 'caisse', plan='bandeau', pas=(1, 1), c=0.006)
        for e in (-0.14, 0.0, 0.14):
            anse(f((e, -0.05, 0.028)), f((e, -0.13, 0.028)), 0.022, (0, s, 0), 0.008)
        plaque(vers((-2.95, s * 1.448, 1.45), (0, s)), cadre(-0.05, 0.05, -0.022, 0.022), 0.012, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)


def verrou(f, r=0.046):
    """Verrou rond des panneaux : rosace et sa clef enfoncée."""
    plaque(f, rond(r, 12), 0.010, 'charniere', plan='rosace', c=0.004)
    plaque(plus(f, 0, 0, 0.010), cadre(-0.012, 0.012, -r * 0.66, r * 0.66), 0.006, 'ouie', plan='clef', c=0.001)


def flancs():
    """Panneaux de surblindage du flanc haut, leurs verrous, montoirs, caméra d'épaule."""
    M = dict(miroir=True)
    f = flanc(1.20)
    X = [1.16, *JOINTS, -3.0]
    for i, (a, b) in enumerate(zip(X, X[1:])):
        plaque(f, cadre(1.20 - a + 0.014, 1.20 - b - 0.014, 0.022, 0.485, 0.015), 0.024, 'caisse', plan=f'panneau{i}', c=0.008, pas=(1, 1), **M)
    for x, v in ((0.84, 0.30), (-0.22, 0.30), (-0.50, 0.30), (-1.18, 0.30), (-1.50, 0.16), (-2.44, 0.30)):
        for s in (1, -1):
            verrou(lambda p, s=s, x=x, v=v: f(np.asarray(p, float) * (s, 1, 1) + (1.20 - x, v, 0.022)) * (1, s, 1))
    for s in (1, -1):
        # Pan incliné de l'épaule : mains courantes et caméra de côté.
        o, h = np.array((1.86, 0.0, 1.70)), np.array((1.20, 0.0, 2.00))
        g = face(o, (0, 1, 0), h - o)
        tuyau([g((s * 1.05, 0.10, 0.0)), g((s * 1.05, 0.12, 0.09)), g((s * 1.05, 0.50, 0.09)), g((s * 1.05, 0.54, 0.0))], 0.017, 'charniere', 6, plan='tube-main')
        tuyau([g((s * 0.98, -0.10, 0.0)), g((s * 0.98, -0.09, 0.08)), g((s * 1.26, -0.09, 0.08)), g((s * 1.26, -0.10, 0.0))], 0.017, 'charniere', 6, plan='tube-main')
        coffre(repere((1.66, s * 1.40, 1.52)), -0.13, 0.13, -0.05, 0.075, 0.0, 0.13, 'plastique', 'caisse', 'plastique', plan='camera-cote')
        k = vers((1.68, s * 1.476, 1.588), (0, s))
        plaque(k, rond(0.042, 12), 0.006, 'plastique', 'lentille', plan='oeil-cote', local=0, c=0.001)
        plaque(plus(k, 0.085 * s, 0.0), rond(0.026, 10), 0.006, 'plastique', 'lentille', plan='oeil-cote', local=0, c=0.001)


def proue():
    # Plaque avant boulonnée, plaque d'immatriculation, pastille, crochets et chapes.
    f = vers((3.352, 0.0, 1.27), (1, 0))
    plaque(f, [(-0.72, -0.255), (0.72, -0.255), (0.785, -0.03), (0.80, 0.215), (-0.80, 0.215), (-0.785, -0.03)], 0.034, 'caisse', plan='plaque-avant', c=0.012, pas=(1, 1))
    for u in (-0.60, -0.30, 0.0, 0.30, 0.60):
        for v in (0.14, -0.19):
            plaque(plus(f, u, v, 0.033), rond(0.021, 7), 0.012, 'boulon', plan='boulon', c=0.004)
    immatriculation(plus(f, 0.0, -0.085, 0.034), 0.048, 0.24)
    plaque(plus(f, -0.50, 0.055, 0.034), rond(0.085, 18), 0.003, 'pastille-28', plan='pastille-28', local=0, c=0.0005)
    for s in (1, -1):
        C = [(0.02, -0.14), (0.16, -0.16), (0.21, -0.08), (0.17, 0.02), (0.02, 0.06)]
        for e in (-0.045, 0.045):               # chape de remorquage : deux flasques, leur œil
            for sens in (1, -1):
                k = face((3.22, s * 0.50 + e, 0.92), (sens, 0, 0), (0, 0, 1))
                plaque(k, [(sens * u, v) for u, v in (C if sens > 0 else C[::-1])], 0.011, 'caisse', plan='flasque', c=0.003)
        tourne((3.33, s * 0.50 - 0.07, 0.845), (0, 1, 0), [(0, 0.0), (0, 0.026), (0.14, 0.026), (0.14, 0.0)], 'charniere', 8, 'axe-chape')
        # Pointes : fente sombre en nid d'abeilles, deux phares, carénage du bas.
        A, B = np.array((3.355, s * 0.825, 1.36)), np.array((2.80, s * 1.405, 1.385))
        u = (B - A) if s > 0 else (A - B)
        n = float(np.linalg.norm(B - A))
        g = face(A, u, (0.05, 0.07 * s, 1))
        C = [(0.05, -0.075), (0.42, -0.090), (0.70, -0.010), (0.74, 0.080), (0.10, 0.085), (0.05, 0.04)]
        C = [(s * a, b) for a, b in (C if s > 0 else C[::-1])]
        plaque(g, C, 0.040, 'caisse', 'nid', plan=f'fente{s}', local=0, creux=(0.014, 0.022), c=0.008)
        for a in (0.42, 0.56):
            tourne(g((s * a, 0.010 + 0.10 * (a - 0.42), 0.004)), g((0, 0, 1)) - g((0, 0, 0)), [(0, 0.0), (0, 0.042), (0.030, 0.042), (0.033, 0.036)], 'plastique', 12, 'bol-phare')
            plaque(plus(g, s * a, 0.010 + 0.10 * (a - 0.42), 0.030), rond(0.037, 12), 0.003, 'plastique', 'optique', plan='phare-optique', local=0, c=0.0005)
        plaque(vers((2.72, s * 1.425, 1.33), (0.35, s)), cadre(-0.055, 0.055, -0.030, 0.030), 0.018, 'plastique', 'feu-orange', plan='clignotant', local=0, c=0.003)
        verrou(vers((2.60, s * 1.438, 1.42), (0.02, s)), 0.040)
        # Rétroviseurs : potence plantée sur la pointe, deux miroirs l'un sur l'autre.
        o = np.array((3.06, s * 1.10, 1.50))
        tuyau([o, o + (0.06, s * 0.20, 0.0), o + (0.06, s * 0.27, 0.04), o + (0.06, s * 0.27, 0.62)], 0.015, 'plastique', 6, plan='tube-plastique')
        retroviseur(o + (0.06, s * 0.27, 0.46), s, 0.30, 0.19, ((0.02, 0.05, 0.05),))
        retroviseur(o + (0.06, s * 0.27, 0.16), s, 0.18, 0.17, ((0.02, 0.05, 0.03),))


def plage():
    """Plage avant : deux trappes boulonnées et leurs rouleaux, anneaux couchés, coupe-câble, poste du conducteur."""
    o, h = np.array((1.86, 0.0, 1.722)), np.array((3.35, 0.0, 1.572))
    b = face(o, (0, 1, 0), o - h)
    q = lambda K, e, sorte, dessus=None, **k: plaque(b, [(y, -x) for x, y in K], e, sorte, dessus, **k)
    q([(0.06, -1.24), (0.06, 1.24), (0.82, 1.22), (1.40, 0.74), (1.40, -0.74), (0.82, -1.22)], 0.018, 'toit', plan='antiderapant', c=0.006, pas=(1, 1))
    for s in (1, -1):
        K = [(0.62, 0.18), (0.62, 0.86), (1.10, 0.80), (1.10, 0.18)]
        q([(x, s * y) for x, y in (K if s > 0 else K[::-1])], 0.036, 'toit', plan=f'trappe-plage{s}', c=0.008, pas=(1, 1))
        for x, y in ((0.68, 0.25), (0.68, 0.78), (1.04, 0.25), (1.04, 0.72), (0.86, 0.22)):
            plaque(plus(b, s * y, -x, 0.035), rond(0.017, 6), 0.010, 'boulon', plan='boulon', c=0.003)
        for e in (-0.028, 0.028):
            barre(b((s * 0.44 - 0.07, -0.86 + e, 0.055)), b((s * 0.44 + 0.07, -0.86 + e, 0.055)), 0.018, 'plastique', 7)
        for e in (-0.085, 0.085):
            plaque(plus(b, s * 0.44 + e, -0.86, 0.035), cadre(-0.010, 0.010, -0.055, 0.055), 0.030, 'boulon', plan='joue-rouleau', c=0.003)
        a = np.linspace(0, 2 * math.pi, 15)     # anneau couché
        tuyau([b((s * (0.62 + 0.085 * math.cos(t)), -1.26 + 0.055 * math.sin(t), 0.048)) for t in a], 0.020, 'charniere', 6, plan='anneau', bouts=False)
        tourne(b((s * 0.50, -1.26, 0.015)), b((0, 0, 1)) - b((0, 0, 0)), [(0, 0.0), (0, 0.036), (0.06, 0.036), (0.07, 0.0)], 'charniere', 9, 'plot-anneau')
        # Poste du conducteur : jambages et blocs à épiscopes de part et d'autre de sa trappe.
        C = [(1.24, 0.40), (1.86, 0.36), (1.92, 0.78), (1.72, 0.92), (1.24, 0.94)]
        H = [(1.24, 0.42), (1.72, 0.42), (1.74, 0.74), (1.62, 0.84), (1.24, 0.86)]
        pans((0, 0, 0), [(1.68, [(x, s * y) for x, y in (C if s > 0 else C[::-1])]), (1.84, [(x, s * y) for x, y in (C if s > 0 else C[::-1])]), (2.02, [(x, s * y) for x, y in (H if s > 0 else H[::-1])])], 'caisse', f'bloc-pilote{s}', pas=(1, 1))
        k = vers((1.915, s * 0.57, 1.76), (1.0, 0.12 * s))
        barre(k((-0.14, -0.02, 0.05)), k((0.14, 0.02, 0.05)), 0.018, 'charniere', 7)
        k = face((1.83, s * 0.58, 1.925), (-0.03 * s, 1, 0), (-0.13, 0, 0.18))
        plaque(k, cadre(-0.135, 0.135, -0.062, 0.062, 0.015), 0.030, 'caisse', 'vitre', plan='episcope-pilote', local=1, creux=(0.024, 0.018))
        barre((1.86, s * 0.34, 1.70), (1.24, s * 0.30, 2.00), 0.030, 'caisse-barre', 6)
    # Trappe du conducteur, glacis entre les blocs.
    g = face((1.86, 0.0, 1.715), (0, 1, 0), (-0.60, 0, 0.285))
    plaque(g, [(-0.31, 0.02), (0.31, 0.02), (0.27, 0.54), (-0.27, 0.54)], 0.040, 'ouie', plan='trappe-pilote', c=0.012, pas=(1, 1))
    plaque(plus(g, 0, 0.27, 0.038), cadre(-0.21, 0.21, -0.17, 0.17, 0.05), 0.022, 'caisse', plan='volet-pilote', c=0.008)
    plaque(plus(g, 0, 0.20, 0.058), cadre(-0.13, 0.13, -0.035, 0.035), 0.030, 'plastique', 'vitre', plan='episcope-central', local=1, creux=(0.012, 0.010))
    # Coupe-câble ajouré, à bâbord de la plage.
    coupe_cable(np.array((2.44, 0.98, 1.665)), 0.50)


def coupe_cable(o, h):
    """Bras triangulaire denté, plat dans le plan X-Z, sa semelle et sa jambe."""
    pave(repere(o), -0.10, 0.10, -0.045, 0.045, 0.0, 0.018, 'charniere', 'charniere', plan='semelle')
    C = [(0.075, 0.0), (0.075, 0.05), (-0.16, h), (-0.19, h), (-0.075, 0.0)]
    for s in (1, -1):
        k = face(o + (0, 0, 0.01), (s, 0, 0), (0, 0, 1))
        plaque(k, [(s * u, v) for u, v in (C if s > 0 else C[::-1])], 0.010, 'charniere', plan='coupe-cable', c=0.003)
    barre(o + (-0.16, 0, 0.01), o + (-0.09, 0, h * 0.55), 0.012, 'charniere', 5)


def poupe():
    """Panneau arrière et sa porte, écoutille ronde, blocs de feux dans les angles, chapes, jerricans."""
    r = face((-3.452, 0.0, 1.12), (0, -1, 0), (-0.0, 0, 1))
    plaque(r, [(-0.62, 0.06), (0.62, 0.06), (0.62, 0.70), (0.54, 0.78), (-0.54, 0.78), (-0.62, 0.70)], 0.034, 'caisse', plan='porte-ar', c=0.012, pas=(1, 1))
    for v in (0.20, 0.62):
        for s in (1, -1):
            barre(r((s * 0.65, v - 0.05, 0.03)), r((s * 0.65, v + 0.05, 0.03)), 0.024, 'charniere', 7)
            plaque(plus(r, s * 0.55, v, 0.032), cadre(-0.10, 0.10, -0.024, 0.024), 0.016, 'charniere', plan='patte-ar')
    persiennes(plus(r, 0.0, 0.0, 0.032), -0.40, 0.40, 0.42, 0.70, 5, 'caisse', e=0.03, plan='ouie-ar')
    verrou(plus(r, 0.42, 0.30, 0.033), 0.055)
    anse(r((-0.12, 0.14, 0.03)), r((0.12, 0.14, 0.03)), 0.045, (-1, 0, 0), 0.012)
    for s in (1, -1):
        n = np.array((-0.62, 0.72 * s)); n = n / np.linalg.norm(n)
        k = vers((-3.24, s * 1.30, 1.50), n)    # pan d'angle : écoutille et caméra
        plaque(plus(k, 0.0, 0.26), [(-0.10, -0.06), (0.0, -0.10), (0.10, -0.06), (0.10, 0.06), (0.0, 0.10), (-0.10, 0.06)], 0.026, 'caisse', 'ouie', plan='hexagone', creux=(0.022, 0.012), c=0.006)
        k = vers((-3.27, s * 1.235, 1.30), n)
        coffre(repere((-3.28, s * 1.17, 1.24), math.degrees(math.atan2(n[1], n[0]))), -0.05, 0.075, -0.17, 0.17, -0.02, 0.15, 'plastique', 'caisse', 'plastique', plan='boite-feux')
        w = repere((-3.28, s * 1.17, 1.24), math.degrees(math.atan2(n[1], n[0])))
        k = face(w((0.076, 0, 0.065)), w((0, 1, 0)) - w((0, 0, 0)), (0, 0, 1))
        for e, c in ((-0.10, 'feu-rouge'), (0.0, 'feu-rouge'), (0.10, 'feu-orange')):
            plaque(plus(k, e * s, 0.0), cadre(-0.043, 0.043, -0.050, 0.050, 0.008), 0.014, 'plastique', c, plan='bloc-' + c, local=0, c=0.003)
        for e in (-0.05, 0.05):                 # chape arrière
            coffre(repere((-3.40, s * 0.52 + e, 0.96)), -0.10, 0.05, -0.012, 0.012, -0.09, 0.12, 'caisse', 'caisse', 'caisse', plan='chape-ar')
        barre((-3.46, s * 0.52 - 0.075, 0.91), (-3.46, s * 0.52 + 0.075, 0.91), 0.022, 'charniere', 8)
        manille(np.array((-3.48, s * 0.52, 0.93)), (-1, 0, 0), 0.055)
    immatriculation(plus(r, 0.0, 0.345, 0.034), 0.048, 0.24)


def toit():
    """Dessus de la caisse, derrière la tourelle : grilles, trappe, paquetage, antennes."""
    f = face((0, 0, 2.005), (1, 0, 0), (0, 1, 0))
    for s in (1, -1):
        plaque(f, cadre(-2.90, -2.02, *sorted((s * 0.10, s * 0.92)), 0.05), 0.040, 'toit', 'grille', plan='grille-moteur', c=0.010, pas=(1, 1))
        for x in (-2.72, -2.46, -2.20):
            barre(f((x, s * 0.14, 0.048)), f((x, s * 0.88, 0.048)), 0.014, 'charniere', 5)
        anse(f((-1.74, s * 1.10, 0.0)), f((-1.50, s * 1.10, 0.0)), 0.05, (0, 0, 1), 0.012)
    tourne((-3.10, 0.92, 1.98), (0, 0, 1), [(0, 0.0), (0, 0.085), (0.12, 0.085), (0.14, 0.070), (0.10, 0.060), (0.10, 0.0)], 'echappement', 14, 'echappement-toit')
    antenne((-3.05, 1.12, 1.98), 2.7)
    antenne((-3.05, -1.12, 1.98), 2.3)


def tourelle():
    tourne(O - (0, 0, 0.03), (0, 0, 1), [(0, 0.0), (0, 0.90), (0.07, 0.90), (0.09, 0.86), (0.09, 0.0)], 'toit', 30, 'chemin-tourelle', (1, 2))
    with piece(1):
        # Corps soudé, nuque fuyante.
        B = np.array([(-1.42, -0.66), (0.98, -0.66), (0.98, 0.66), (-1.42, 0.66)])
        pans(O, [(0.08, B), (HAUT, B)], 'tourelle', 'corps', pas=(1, 1))
        N = lambda x0, l: [(-x0, -l), (-1.40, -0.70), (-1.40, 0.70), (-x0, l)]
        pans(O, [(0.14, N(1.56, 0.62)), (0.34, N(1.80, 0.60)), (HAUT - 0.04, N(1.52, 0.66))], 'tourelle', 'nuque', pas=(1, 1))
        a, b = O + (-1.80, 0, 0.34), O + (-1.52, 0, HAUT - 0.04)
        persiennes(face(a, (0, -1, 0), b - a), -0.52, 0.52, 0.03, 0.36, 7, 'tourelle', e=0.026, plan='ouie-nuque')
        for s in (1, -1):
            joue(s); flanc_de_tourelle(s)
        # Toit : trappes du chef et du tireur, anneaux de levage, bagages.
        f = face(O + (0, 0, HAUT - 0.002), (1, 0, 0), (0, 1, 0))
        plaque(f, cadre(-1.34, 0.90, -0.60, 0.60, 0.05), 0.012, 'toit', plan='toit-tourelle', c=0.004, pas=(1, 1))
        for x, y in ((-0.62, 0.32), (-0.62, -0.32)):
            plaque(f, cadre(x - 0.29, x + 0.29, y - 0.25, y + 0.25, 0.10), 0.060, 'toit', plan='trappe-tourelle', c=0.016)
            anse(f((x - 0.07, y, 0.06)), f((x + 0.07, y, 0.06)), 0.035, (0, 0, 1))
            for e in (-0.14, 0.14):
                barre(f((x - 0.30, y + e - 0.05, 0.045)), f((x - 0.30, y + e + 0.05, 0.045)), 0.022, 'charniere', 6)
            for e in (-0.17, 0.0, 0.17):        # épiscopes de la trappe
                pave(repere(f((x + 0.36, y + e, 0.0))), -0.035, 0.035, -0.07, 0.07, 0.0, 0.085, 'plastique', 'plastique', plan='episcope-trappe')
        viseur(); accessoires()
    with piece(2):
        canon()
    return [(TOURELLE, 2, 0, O), (CANON, 1, 1, P)]


def joue(s):
    """Joue avant : lunette du tireur sous son capot grillagé à tribord, fenêtre de tir à volet à bâbord."""
    m = lambda C: [(x, s * y) for x, y in (C if s > 0 else C[::-1])]
    C = np.array([(0.90, 0.27), (1.26, 0.27), (1.26, 0.60), (1.12, 0.80), (0.50, 0.86), (0.50, 0.60)])
    H = C - (0.05, 0.0) * (C[:, :1] > 1.0)
    pans(O, [(0.06, m(C * (0.97, 1))), (0.16, m(C)), (0.50, m(C)), (HAUT, m(H))], 'tourelle', f'joue{s}', pas=(1, 1))
    f = vers(O + (1.262, s * 0.435, 0.33), (1, 0))
    if s < 0:                                   # tribord
        D = [(0.94, 0.30), (1.38, 0.32), (1.38, 0.56), (0.94, 0.58)]
        pans(O, [(0.24, m(np.array(D) - (0.02, 0))), (0.34, m(D)), (0.62, m(D)), (0.72, m(np.array(D) - (0.10, 0)))], 'tourelle', 'capot-lunette')
        k = vers(O + (1.382, s * 0.44, 0.48), (1, 0))
        plaque(plus(k, 0.055, 0), cadre(-0.045, 0.045, -0.10, 0.10, 0.01), 0.012, 'tourelle', 'grille-lunette', plan='grille-lunette', local=0, creux=(0.008, 0.008))
        plaque(plus(k, -0.052, 0), cadre(-0.048, 0.048, -0.10, 0.10, 0.02), 0.012, 'tourelle', 'optique-tir', plan='optique-tir', local=0, creux=(0.010, 0.009))
    else:
        plaque(f, cadre(-0.15, 0.15, -0.20, 0.24, 0.0), 0.020, 'tourelle', plan='plaque-joue', c=0.006)
        plaque(plus(f, 0.045, 0.04, 0.018), cadre(-0.060, 0.060, -0.13, 0.13, 0.03), 0.026, 'tourelle', 'optique-tir', plan='fenetre-tir', local=0, creux=(0.020, 0.018))
        k = face(O + (1.285, s * 0.565, 0.37), (0.94, 0.34, 0), (0, 0, 1))
        for w in (k, lambda p, k=k: k(np.asarray(p, float) * (-1, 1, -1))):
            C2 = [(0.0, -0.13), (0.10, -0.15), (0.12, -0.12), (0.12, 0.13), (0.09, 0.16), (0.0, 0.15)]
            plaque(w, C2 if w is k else [(-a, b) for a, b in C2[::-1]], 0.008, 'tourelle', plan='volet-tir', c=0.003)
        for u, v in ((-0.11, 0.19), (0.11, -0.16), (-0.11, -0.16)):
            plaque(plus(f, u, v, 0.019), rond(0.017, 7), 0.012, 'boulon', plan='boulon', c=0.004)
    barre(O + (1.29, s * 0.30, 0.10), O + (1.29, s * 0.62, 0.10), 0.020, 'charniere', 7)


def flanc_de_tourelle(s):
    """Pots fumigènes à la verticale derrière la joue ; à tribord la boîte à missiles, à bâbord la niche et le coffre."""
    m = lambda C: [(x, s * y) for x, y in (C if s > 0 else C[::-1])]
    # Montant des pots : cornière verticale ouverte vers l'avant.
    pans(O, [(0.10, m([(0.34, 0.66), (0.56, 0.66), (0.48, 1.00), (0.34, 1.04)])), (0.60, m([(0.34, 0.66), (0.56, 0.66), (0.48, 1.00), (0.34, 1.04)]))], 'tourelle', f'montant{s}')
    for i in range(4):
        galix(O + (0.50, s * (0.88 + 0.012 * i), 0.17 + 0.115 * i), s * (24 + 4 * i), 6)
    if s < 0:
        # Boîte de l'Akeron MP, rentrée : grandes plaques boulonnées, chanfreinée aux deux bouts.
        C = np.array([(-1.44, 0.68), (0.34, 0.68), (0.34, 1.10), (0.28, 1.18), (-1.10, 1.18), (-1.44, 0.98)])
        pans(O, [(0.10, m(C * (1, 0.985))), (0.16, m(C)), (0.60, m(C)), (0.66, m(C * (1, 0.955)))], 'tourelle', 'boite-mmp', pas=(1, 1))
        k = vers(O + (-0.42, s * 1.182, 0.38), (0, s))
        for u0, u1 in ((-0.68, -0.02), (0.02, 0.66)):
            plaque(k, cadre(u0, u1, -0.20, 0.20, 0.02), 0.014, 'tourelle', plan='plaque-mmp', c=0.005, pas=(1, 1))
            for u in np.linspace(u0 + 0.05, u1 - 0.05, 4):
                for v in (-0.16, 0.16):
                    plaque(plus(k, u, v, 0.013), rond(0.014, 6), 0.009, 'boulon', plan='boulon', c=0.003)
        n = np.array((-0.20, 0.34 * s)); n = n / np.linalg.norm(n)
        k = vers(O + (-1.27, s * 1.082, 0.38), n)
        plaque(k, cadre(-0.15, 0.15, -0.18, 0.18, 0.02), 0.012, 'tourelle', plan='plaque-mmp-ar', c=0.004)
    else:
        # Niche ouverte, son étagère ; coffre arrière en losange, sa trappe.
        pans(O, [(0.08, m([(-0.50, 0.64), (0.36, 0.64), (0.36, 1.06), (-0.50, 1.10)])), (0.12, m([(-0.50, 0.64), (0.36, 0.64), (0.36, 1.06), (-0.50, 1.10)]))], 'tourelle', 'plancher-niche')
        pans(O, [(0.61, m([(-0.50, 0.64), (0.40, 0.64), (0.40, 1.00), (-0.50, 1.06)])), (0.65, m([(-0.50, 0.64), (0.40, 0.64), (0.40, 0.98), (-0.50, 1.04)]))], 'tourelle', 'auvent-niche')
        k = vers(O + (-0.06, s * 0.664, 0.36), (0, s))
        plaque(k, cadre(-0.36, 0.38, -0.22, 0.22, 0.01), 0.010, 'ouie', plan='fond-niche', c=0.003)
        plaque(plus(k, -0.12, -0.02, 0.008), cadre(-0.15, 0.15, -0.14, 0.16, 0.02), 0.12, 'coffre-vert', plan='boite-niche', c=0.010)
        plaque(plus(k, 0.20, -0.06, 0.008), cadre(-0.10, 0.10, -0.12, 0.10, 0.02), 0.16, 'plastique', plan='boitier-niche', c=0.010)
        C = np.array([(-1.44, 0.68), (-0.40, 0.68), (-0.52, 1.10), (-1.20, 1.10), (-1.44, 0.94)])
        D = np.array([(-1.44, 0.68), (-0.40, 0.68), (-0.58, 1.22), (-1.16, 1.22), (-1.44, 1.00)])
        pans(O, [(0.08, m(C * (1, 0.98))), (0.34, m(D)), (0.62, m(C)), (0.66, m(C * (1, 0.95)))], 'tourelle', 'coffre-tourelle', pas=(1, 1))
        a, b = O + (-0.88, s * 1.222, 0.34), O + (-0.88, s * 1.102, 0.62)
        k = face(a, (-1, 0, 0), b - a)
        plaque(k, cadre(-0.22, 0.24, 0.03, 0.27, 0.01), 0.016, 'tourelle', plan='trappe-coffre', c=0.005)
        plaque(plus(k, 0.0, 0.17, 0.015), rond(0.032, 12), 0.008, 'ouie', plan='verrou-coffre', c=0.002)
        a, b = O + (-0.88, s * 1.082, 0.08), O + (-0.88, s * 1.222, 0.34)
        k = face(a, (-1, 0, 0), b - a)
        plaque(k, cadre(-0.24, 0.26, 0.03, 0.26, 0.01), 0.014, 'tourelle', plan='trappe-coffre-bas', c=0.005)


def viseur():
    """Viseur panoramique du chef sur son fût, tourelleau de 7,62 attelé ; petit viseur du tireur à tribord."""
    z = O[2] + HAUT
    c = np.array((0.28 + O[0], 0.30, z - 0.02))
    tourne(c, (0, 0, 1), [(0, 0.0), (0, 0.34), (0.07, 0.34), (0.11, 0.27), (0.15, 0.27), (0.17, 0.30), (0.21, 0.30), (0.22, 0.20), (0.22, 0.0)], 'tourelle', 22, 'fut-viseur', (1, 2))
    a = np.linspace(0, 2 * math.pi, 15)[:-1]
    K = [(max(-0.19, min(0.150, 0.20 * math.cos(t))), 0.20 * math.sin(t)) for t in a]
    pans(c, [(0.22, K), (0.46, K), (0.52, [(x * 0.80, y * 0.80) for x, y in K])], 'tourelle', 'tete-viseur', pas=(1, 2))
    k = vers(c + (0.151, 0.0, 0.345), (1, 0))
    plaque(k, cadre(-0.115, 0.115, -0.095, 0.095, 0.02), 0.030, 'plastique', plan='cadre-viseur', c=0.006)
    plaque(plus(k, -0.035, 0.0, 0.028), cadre(-0.065, 0.065, -0.075, 0.075, 0.01), 0.010, 'plastique', 'optique-tir', plan='glace-viseur', local=0, creux=(0.006, 0.006))
    plaque(plus(k, 0.075, 0.0, 0.028), rond(0.028, 12), 0.008, 'plastique', 'lentille', plan='oeil-cote', local=0, c=0.001)
    # Bras de l'arme, à tribord de la tête ; caisson à munitions en face.
    p = c + (0.02, -0.33, 0.36)
    coffre(repere(c + (0, 0, 0)), -0.10, 0.10, -0.30, -0.18, 0.24, 0.42, 'tourelle', 'tourelle', 'tourelle', plan='bras-arme')
    mitrailleuse(repere(p), '7-62', boite=0)
    coffre(repere(c), -0.26, 0.10, 0.20, 0.40, 0.24, 0.50, 'tourelle', 'tourelle', 'tourelle', plan='caisson-mun', pas=(1, 1))
    coffre(repere(c), 0.10, 0.16, 0.24, 0.36, 0.28, 0.44, 'tourelle', 'tourelle', 'tourelle', plan='nez-caisson')
    tourne(c + (-0.08, 0.10, 0.51), (0, 0, 1), [(0, 0.0), (0, 0.018), (0.12, 0.018), (0.13, 0.065), (0.15, 0.065), (0.16, 0.0)], 'plastique', 12, 'puce')
    # Petit viseur de tribord.
    d = np.array((0.52 + O[0], -0.36, z - 0.02))
    tourne(d, (0, 0, 1), [(0, 0.0), (0, 0.13), (0.05, 0.13), (0.06, 0.105), (0.34, 0.105), (0.40, 0.075), (0.41, 0.0)], 'tourelle', 16, 'petit-viseur', (1, 2))
    k = vers(d + (0.088, 0.0, 0.27), (1, 0))
    plaque(k, cadre(-0.055, 0.055, -0.065, 0.065, 0.01), 0.034, 'plastique', 'optique-tir', plan='glace-petit', local=0, creux=(0.010, 0.008))


def accessoires():
    """Antennes, brouilleur, capteurs acoustiques, coupe-câble, bagages derrière les trappes."""
    z = O[2] + HAUT - 0.01
    tourne((O[0] - 1.18, 0.52, z), (0, 0, 1), [(0, 0.0), (0, 0.070), (0.10, 0.070), (0.11, 0.046), (1.28, 0.044), (1.30, 0.0)], 'plastique', 12, 'antenne-large', (1, 2))
    pave(repere((O[0] - 1.16, -0.44, z)), -0.17, 0.17, -0.15, 0.15, 0.0, 0.22, 'coffre-vert', 'coffre-vert', plan='brouilleur')
    antenne((O[0] - 1.34, -0.18, z), 2.4)
    antenne((O[0] + 0.86, 0.56, z), 1.5)
    o = np.array((O[0] - 0.12, -0.52, z))       # mât de détection acoustique
    tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.06), (0.03, 0.06), (0.04, 0.026), (0.44, 0.024), (0.44, 0.0)], 'plastique', 8, 'mat', (1, 2))
    for t in (90, 210, 330):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        barre(o + (0, 0, 0.34), o + (0.15 * c, 0.15 * s, 0.33), 0.011, 'plastique', 5)
        boule(o + (0.15 * c, 0.15 * s, 0.36), 0.032, 'plastique', 8, (0, 0))
    boule(o + (0, 0, 0.47), 0.036, 'plastique', 8, (0, 0))
    coupe_cable(np.array((O[0] + 0.76, -0.60, z)), 0.62)
    f = face((O[0] - 1.16, 0.12, z), (1, 0, 0), (0, 1, 0))
    sac(f((0, 0, 0.13)), 0.62, 0.40, 0.26, 90, 3221, 'sac-toile', (2, 2), fin=False)


def canon():
    """Masque à pans, manchon caréné, frein de bouche ; grillage de l'extracteur dessous."""
    A = [(-0.16, [(-0.10, -0.23), (0.10, -0.22), (0.10, 0.22), (-0.10, 0.23)]), (-0.02, [(-0.10, -0.24), (0.42, -0.16), (0.42, 0.16), (-0.10, 0.24)]), (0.10, [(-0.10, -0.24), (0.50, -0.13), (0.50, 0.13), (-0.10, 0.24)]),
         (0.22, [(-0.10, -0.20), (0.18, -0.12), (0.18, 0.12), (-0.10, 0.20)])]
    pans(P, A, 'tourelle', 'masque', pas=(1, 1))
    # Manchon : section à six pans, qui s'affine.
    S = []
    for x, l, h, b in ((0.36, 0.125, 0.115, -0.120), (0.70, 0.118, 0.110, -0.115), (1.90, 0.092, 0.088, -0.086), (2.78, 0.074, 0.072, -0.068), (2.80, 0.050, 0.050, -0.050)):
        S.append([(P[0] + x, P[1] + y, P[2] + z) for y, z in ((-l, 0.02), (-l * 0.62, h), (l * 0.62, h), (l, 0.02), (l * 0.42, b), (-l * 0.42, b), (-l, 0.02))])
    S = np.array(S)
    peau(S, 'manchon', 'fut', (1, 1))
    NAPPES[-1].q = NAPPES[-1].P
    tourne(P + (2.74, 0, 0), (1, 0, 0), [(0, 0.0), (0, 0.046), (0.16, 0.044), (0.17, 0.056), (0.24, 0.056), (0.25, 0.044), (0.31, 0.044), (0.32, 0.064), (0.44, 0.064), (0.455, 0.056), (0.455, 0.030), (0.36, 0.028), (0.36, 0.0)],
           'arme', 16, 'bouche', (1, 2))


def peindre_grille_lunette(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), NOIR * 0.5, flou)
    m = 0.020
    d = np.minimum(np.abs((u / m) % 1 - 0.5), np.abs((v / m) % 1 - 0.5)) * m
    t.pose(d - 0.0022, TERRE_DE_FRANCE * 0.8, 0.95)
    return t.c


def peindre_optique_tir(q, flou):
    """Fenêtre d'optronique : verre sombre, deux objectifs superposés."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((24, 28, 40)) / 255, flou)
    t.eclat(0.35 * np.clip(v * 8 + u * 5, -1, 1))
    for c, r in ((0.035, 0.024), (-0.038, 0.030)):
        d = np.hypot(u, v - c)
        t.pose(d - r, np.array((58, 74, 110)) / 255, 0.9)
        t.pose(d - r * 0.62, np.array((16, 20, 34)) / 255, 0.9)
        t.pose(np.hypot(u + r * 0.3, v - c - r * 0.35) - r * 0.16, (0.72, 0.78, 0.86), 0.8)
    return t.c


def jaguar():
    chassis(); bas_de_flanc(); flancs(); proue(); plage(); poupe(); toit()
    mobiles = tourelle()
    A = griffon.peintres(3200, '6234 0271')
    c = peindre_caisse(CAMO, 3231, details, boue=(0.40, 1.35))
    A.update({'caisse': c, 'toit': c, 'tourelle': c, 'fut': peindre_fut, 'nid': nid, 'pastille-28': pastille_28, 'optique': peindre_optique(0.037), 'grille-lunette': peindre_grille_lunette,
              'optique-tir': peindre_optique_tir, 'echappement': gris(ROUILLE * 0.45 + NOIR * 0.6, 3232, 3.0)})
    return A, mobiles

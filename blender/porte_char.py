# Porte-char (E-01) : importé par terrestres.py. Tracteur 6 × 6 de la famille TRM et semi-remorque surbaissée,
# rampes relevées. Longueurs et essieux approchés (à vérifier).
import trm
from trm import CAMO, peintres
from roulants import *

DX, DZ = 5.10, 0.16                     # du repère des camions TRM à celui de l'ensemble
ESSIEUX = (-3.30, -4.55, -5.80, -7.05)
RS, LS, RJS = 0.42, 0.28, 0.235         # roue de la semi-remorque
XA, XB, B = -8.45, 1.30, 1.58           # plateau : arrière, avant, demi-largeur
ZP = 1.12


def tracteur():
    """Cabine, nez et châssis des TRM ; treuils, sellette et réservoirs d'air derrière la cabine."""
    n = len(NAPPES)
    trm.cabine(); trm.nez()
    deplacer(n, np.eye(3), np.array((DX, 0, DZ)))
    n = len(NAPPES)
    trm.chassis(-3.62)
    for s in (1, -1):                   # caisson des treuils, grillagé
        pave(repere(), 0.40, 1.92, *sorted((s * 0.06, s * 1.12)), 1.24, 1.38, 'chassis', 'antiderapant', plan='berceau-treuils', pas=(1, 1))
        tourne((1.18, s * 0.60 - 0.42, 1.80), (0, 1, 0), [(0, 0.0), (0, 0.36), (0.04, 0.36), (0.04, 0.24), (0.80, 0.24), (0.80, 0.36), (0.84, 0.36), (0.84, 0.0)], 'treuil', 20,
               'treuil', (1, 2), peint=True)
        for x in (0.46, 1.86):
            poutre((x, s * 1.10, 1.30), (x, s * 1.10, 2.42), 0.08, 0.08, 'chassis', haut=(1, 0, 0), plan='montant-treuil')
        poutre((0.42, s * 1.10, 2.42), (1.90, s * 1.10, 2.42), 0.08, 0.08, 'chassis', plan='lisse-treuil')
        for z in (1.66, 1.94, 2.20):
            barre((0.46, s * 1.10, z), (1.86, s * 1.10, z), 0.014, 'chassis', 5)
    for x in (0.46, 1.86):
        poutre((x, -1.10, 2.42), (x, 1.10, 2.42), 0.08, 0.08, 'chassis', plan='traverse-treuil')
    tourne((-2.16, 0.0, 1.24), (0, 0, 1), [(0, 0.0), (0, 0.48), (0.10, 0.50), (0.14, 0.46), (0.14, 0.0)], 'graisse', 20, 'sellette', (1, 2))
    pave(repere(), -2.66, -1.66, -0.62, 0.62, 1.16, 1.26, 'chassis', 'chassis', 'chassis', plan='platine', pas=(1, 1))
    deplacer(n, np.eye(3), np.array((DX, 0, 0)))


def col():
    """Col de cygne, béquilles, roues de secours, coffres."""
    L = []
    for x, z0, z1, b in ((4.05, 1.42, 1.66, 1.10), (3.75, 1.40, 1.70, 1.20), (1.95, 1.40, 1.76, 1.24), (1.30, 0.80, 1.62, 1.24), (1.00, 0.72, 1.14, 1.24)):
        L.append([(x, -b, z0), (x, b, z0), (x, b, z1), (x, -b, z1), (x, -b, z0)])
    A = np.array(L)
    peau(np.concatenate([[A[0] * 0 + A[0][:4].mean(0)], A, [A[-1] * 0 + A[-1][:4].mean(0)]]), 'col', 'semi', (1, 1))
    for s in (1, -1):
        poutre((3.95, s * 0.46, 1.36), (1.50, s * 0.46, 1.30), 0.14, 0.16, 'semi', plan='longeron-col')
        # Béquilles.
        pave(repere((1.62, s * 0.86, 0.0)), -0.09, 0.09, -0.09, 0.09, 0.44, 1.40, 'semi', plan='bequille')
        pave(repere((1.62, s * 0.86, 0.0)), -0.06, 0.06, -0.06, 0.06, 0.30, 0.44, 'galva', plan='bequille-bas')
        plaque(face((1.62, s * 0.86, 0.26), (1, 0, 0), (0, 1, 0)), cadre(-0.17, 0.17, -0.14, 0.14), 0.04, 'semi', plan='semelle')
        plaque(face((2.86, s * 1.225, 1.56), (-s, 0, 0), (0, 0, 1)), cadre(-0.72, 0.72, -0.11, 0.11, 0.015), 0.018, 'semi', plan='coffre-col', pas=(2, 1))
        for x in (2.40, 3.32):
            barre((x, s * 1.24, 1.58), (x, s * 1.26, 1.50), 0.018, 'plastique', 5)
    n = len(NAPPES)
    for y in (-0.46, 0.46):                     # roues de secours, à plat
        roue(0.0, 0.0, RS, LS, RJS, 1, n=24, plan='roue-semi', rm=0.10)
        deplacer(n, np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), np.array((2.62, y, 1.92)) - np.array((0, RS, 0)))
        n = len(NAPPES)
    for y in (-0.46, 0.46):
        barre((2.62, y, 1.76), (2.62, y, 2.10), 0.05, 'semi', 8)


def plateau():
    """Plateau surbaissé à longerons apparents, plancher de bois et de tôle, anneaux, ridelles d'élargissement."""
    pave(repere(), XA, XB, -B, B, ZP - 0.10, ZP, 'semi', 'plancher', 'passage', plan='plateau', pas=(1, 1))
    for s in (1, -1):
        pave(repere(), XA, XB, *sorted((s * 0.30, s * 0.48)), 0.62, ZP - 0.10, 'semi', 'semi', 'semi', plan='longeron-semi', pas=(1, 1))
        pave(repere(), XA, XB, *sorted((s * (B - 0.10), s * (B + 0.02))), ZP - 0.22, ZP + 0.05, 'semi', 'semi', 'semi', plan='rive-semi', pas=(1, 1))
        for x in np.arange(XA + 0.55, XB - 0.2, 1.17):
            plaque(face((x, s * (B + 0.022), ZP - 0.09), (-s, 0, 0), (0, 0, 1)), cadre(-0.12, 0.12, -0.05, 0.05, 0.02), 0.006, 'ouie', 'ouie', plan='poche-semi', c=0.001)
            anse((x + 0.50, s * (B - 0.14), ZP), (x + 0.62, s * (B - 0.14), ZP), 0.06, (0, 0, 1), 0.012, 'galva')
            plaque(face((x + 0.56, s * (B + 0.022), ZP - 0.09), (-s, 0, 0), (0, 0, 1)), cadre(-0.045, 0.045, -0.025, 0.025), 0.010, 'plastique', 'feu-orange', plan='repetiteur',
                   local=0, c=0.003)
        barre((-1.9, s * 1.02, 0.72), (0.7, s * 1.02, 0.72), 0.13, 'semi', 12, (1, 2))        # réservoirs d'air
        pave(repere(), -2.70, -2.05, *sorted((s * 0.72, s * 1.40)), 0.52, 1.00, 'semi', 'semi', 'semi', plan='coffre-semi', pas=(1, 1))
        plaque(face((-2.375, s * 1.402, 0.76), (-s, 0, 0), (0, 0, 1)), cadre(-0.28, 0.28, -0.20, 0.20, 0.02), 0.012, 'semi', plan='porte-semi')
    for x in (-1.6, -0.4, 0.8):
        pave(repere(), x - 0.06, x + 0.06, -B + 0.1, B - 0.1, 0.84, ZP - 0.10, 'semi', 'semi', 'semi', plan='traverse-semi')
    for x in ESSIEUX:
        for y in (0.62, 1.29):
            for c in (1, -1):
                roue(x, c * y, RS, LS, RJS, c, n=28 if y > 1 else 16, plan='roue-semi', rm=0.10, moyeu=0.05, creux=0.06)
        barre((x, -1.2, RS), (x, 1.2, RS), 0.075, 'essieu', 8, (0, 0))
        for s in (1, -1):
            poutre((x - 0.05, s * 0.955, RS), (x + 0.36, s * 0.955, 0.86), 0.16, 0.14, 'essieu', plan='balancier')


def arriere():
    """Rampes relevées, vérins, feux, bandes et plaque."""
    for s in (1, -1):
        a = np.array((XA - 0.06, s * 1.02, ZP + 0.02))
        b = a + (-0.42, 0, 2.16)
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array((d[2], 0, -d[0]))
        for e in (-0.42, 0.42):
            poutre(a + (0, e, 0), b + (0, e, 0), 0.10, 0.18, 'semi', haut=n, plan='longeron-rampe')
        f = face(a + n * -0.02, (0, -1, 0), d)
        plaque(f, cadre(-0.38, 0.38, 0.05, 2.12), 0.02, 'antiderapant', plan='rampe', pas=(2, 1))
        plaque(lambda p, f=f: f(np.asarray(p, float) * (-1, 1, -1)), cadre(-0.38, 0.38, 0.05, 2.12), 0.02, 'antiderapant', plan='rampe-dos', pas=(2, 1))
        for k in np.arange(0.18, 2.1, 0.215):   # barreaux
            poutre(a + d * k + n * 0.055 + (0, -0.38, 0), a + d * k + n * 0.055 + (0, 0.38, 0), 0.05, 0.06, 'semi', haut=n, plan='barreau-rampe', pas=(0, 0))
        barre((XA + 0.55, s * 1.02, ZP + 0.06), a + d * 0.95 + n * 0.05, 0.055, 'semi', 10, (1, 2))
        barre((XA + 0.30, s * 1.02, ZP + 0.36), a + d * 1.05 + n * 0.05, 0.034, 'galva', 8, (1, 2))
        f = face((XA - 0.13, s * 1.24, 0.82), (0, -1, 0), (0, 0, 1))
        plaque(f, cadre(-0.30, 0.30, -0.14, 0.14), 0.014, 'plastique', 'chevron', plan='chevron-semi', local=0, pas=(2, 1), c=0.002)
        for u, c in ((-0.20, 'feu-orange'), (-0.09, 'feu-rouge'), (0.02, 'feu-rouge')):
            plaque(lambda p, u=u, f=f: f(np.asarray(p, float) + (u * -s, -0.22, 0)), cadre(-0.045, 0.045, -0.055, 0.055, 0.012), 0.03, 'plastique', c, plan='bloc-' + c, local=0, c=0.004)
    pave(repere(), XA - 0.12, XA + 0.02, -B, B, 0.66, ZP + 0.02, 'semi', 'semi', 'semi', plan='bout-semi', pas=(1, 1))
    f = face((XA - 0.122, 0.0, 0.86), (0, -1, 0), (0, 0, 1))
    immatriculation(f, 0.055, 0.24)
    for s in (1, -1):
        manille(f((s * 0.45, 0.0, 0.0)), (-1, 0, 0), 0.075)


def chaines():
    """Chaînes d'arrimage lovées sur l'avant du plateau, et cales."""
    for y in (-0.7, 0.55):
        a = np.linspace(0, 2 * math.pi * 2.6, 34)
        tuyau([(0.55 + (0.12 + 0.012 * k) * math.cos(k), y + (0.16 + 0.018 * k) * math.sin(k), ZP + 0.025 + 0.004 * k) for k in a], 0.020, 'galva', 5, plan='chaine')
    for y in (-1.15, 1.15):
        loft([(ZP, rectangle(-0.35, 0.05, y - 0.16, y + 0.16)), (ZP + 0.24, rectangle(-0.35, -0.25, y - 0.16, y + 0.16))], 'jaune', 'jaune', plan='cale')


def peindre_plancher(q, flou):
    """Madriers entre deux chemins de tôle larmée, usés par les chenilles."""
    x, y, _ = q.T
    t = Toile(len(q), np.array((104, 86, 62)) / 255, flou)
    n = np.floor(y / 0.20 + 50)
    t.eclat(0.10 * (np.modf(np.sin(n * 12.99) * 437.5)[0]) + 0.12 * bruit(np.stack([x * 1.5, y * 22, n], 1), 2701))
    t.trait(np.abs(np.modf(y / 0.20 + 50)[0] - 0.5) * 0.20 - 0.10, NOIR, 0.006, 0.8)
    a = np.abs(np.abs(y) - 1.02) - 0.38
    k = (np.modf((x + y) / 0.05 + 400)[0] - 0.5) * (np.modf((x - y) / 0.05 + 400)[0] - 0.5)
    m = Toile(len(q), VERT_CE * 0.72, flou)
    m.eclat(0.20 * (k > 0.08))
    u = 0.5 + 0.7 * bruit(q * (0.8, 4.0, 1), 2702)
    m.c += (METAL.astype(np.float32) * 0.6 - m.c) * np.clip(u * 0.65, 0, 0.7)[:, None].astype(np.float32)
    w = np.clip(0.5 - a / flou, 0, 1)[:, None].astype(np.float32)
    t.c += (m.c - t.c) * w
    t.trait(a, NOIR, 0.006, 0.6)
    t.c += (BOUE.astype(np.float32) * 0.8 - t.c) * np.clip(bruit(q * 1.1, 2703) * 0.8, 0, 0.45)[:, None].astype(np.float32)
    return t.c


def peindre_treuil(q, flou):
    """Tambour : joues peintes, câble enroulé."""
    h, r, a = q.T
    t = Toile(len(q), VERT_CE * 0.85, flou)
    k = (r < 0.25) & (h > 0.04) & (h < 0.80)
    t.pose(np.where(k, -1.0, 1.0), ACIER * 0.95)
    t.eclat(np.where(k, 0.35 * np.sin(h * 2 * math.pi / 0.028), 0.0) + 0.08 * bruit(np.stack([h * 40, a * 3, r * 9], 1), 2711))
    return t.c


def porte_char():
    tracteur(); col(); plateau(); arriere(); chaines()
    antenne((2.92 + DX, 1.00, 2.86 + DZ), 1.9)
    P = peintres(2720, '6883 0051', '70')
    # La cabine se peint dans le repère des camions TRM.
    caisse = P['caisse']
    P['caisse'] = P['toit'] = lambda q, flou: caisse(q - (DX, 0, DZ), flou)
    P.update({'semi': peindre_caisse(CAMO, 2731, boue=(0.5, 1.6)), 'plancher': peindre_plancher, 'treuil': peindre_treuil, 'graisse': gris(NOIR * 0.9, 2733, 3.0)})
    return P, ()

# Crotale NG (E-01) : importé par terrestres.py. Shelter de tir de l'armée de l'Air et de l'Espace, sa tourelle à huit
# VT1 et son groupe électrogène. Le vrai est une remorque à trois essieux tirée par un camion ; dans le jeu, un seul
# véhicule qui roule seul : le même shelter est posé sur un porteur 6 × 6 à châssis court (cabine du TRM 10000).
# Dimensions relevées sur des photographies (à vérifier).
import nappes
import trm
from griffon import plus, vers
from roulants import *
from vbci_vci import coffre, pans

KAKI = np.array((86, 85, 67)) / 255
RECUL = -0.48                                   # le milieu du porteur est ramené à l'origine
X0, X1, L2 = -3.72, 0.34, 1.23                  # shelter
Z0, Z1 = 1.36, 2.92
G0, G1, GZ = 0.44, 1.94, 2.42                   # groupe électrogène
O = np.array((-1.92, 0.0, Z1))                  # axe de la tourelle
P = O + (0.0, 0.0, 1.00)                        # tourillons


def details(t, q, flou):
    trm.details_cabine(t, q, flou)
    x, y, z = q.T
    a = np.abs(y)
    cote = (a > 1.20) & (z > Z0) & (x < X1) & (x > X0)
    for b in np.arange(X0 + 0.16, X1, 0.24):    # rangs de vis du shelter
        for c in (Z0 + 0.10, Z1 - 0.09):
            t.pose(np.where(cote, np.hypot(x - b, z - c), 9.0) - 0.011, NOIR, 0.5)
    toit = (z > Z1 - 0.02) & (z < Z1 + 0.05) & (x < X1)
    for b in (-3.0, -0.86):
        t.trait(np.where(toit, x - b, 9.0), NOIR, 0.006, 0.4)
    coulures(t, np.where(a > 1.1, x, y), z, 3411, 0.6, 1.0 * (z > 1.2) * (x < 2.0), 0.5)


def ouies(f, u0, u1, v0, v1, n, plan):
    """Grille d'aération dans son cadre vissé."""
    plaque(f, cadre(u0, u1, v0, v1, 0.01), 0.012, 'caisse', plan='cadre-' + plan, c=0.004)
    persiennes(plus(f, 0, 0, 0.011), u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, n, 'caisse', e=0.020, plan=plan)


def coins(x0, x1, z0, z1):
    """Pièces de coin d'un conteneur, leurs trous oblongs, montants et longerons apparents."""
    for s in (1, -1):
        for x, k in ((x0, -1), (x1, 1)):
            for z in (z0 + 0.06, z1 - 0.06):
                coffre(repere((x - k * 0.075, s * (L2 - 0.070), z)), -0.085, 0.085, -0.082, 0.082, -0.068, 0.068, 'caisse', 'caisse', 'caisse', plan='coin')
                plaque(face((x - k * 0.075, s * (L2 + 0.012), z), (-s, 0, 0), (0, 0, 1)), cadre(-0.036, 0.036, -0.022, 0.022, 0.014), 0.002, 'ouie', plan='trou-coin', c=0.0004)
                plaque(vers((x + k * 0.010, s * (L2 - 0.070), z), (k, 0)), cadre(-0.034, 0.034, -0.022, 0.022, 0.014), 0.002, 'ouie', plan='trou-coin', c=0.0004)
            poutre((x - k * 0.03, s * (L2 - 0.03), z0 + 0.12), (x - k * 0.03, s * (L2 - 0.03), z1 - 0.12), 0.09, 0.09, 'caisse', haut=(1, 0, 0), plan=f'montant{z1}')
        for z in (z0 + 0.03, z1 - 0.03):
            poutre((x0 + 0.15, s * (L2 - 0.02), z), (x1 - 0.15, s * (L2 - 0.02), z), 0.07, 0.07, 'caisse', plan=f'lisse{z1}')


def porte(k, u0, u1, v0, v1, plan, poignee=True):
    """Porte étanche : panneau en relief, charnières au bord `u0`, crémones et poignée au bord `u1`."""
    plaque(k, cadre(*sorted((u0, u1)), v0, v1, 0.02), 0.022, 'caisse', plan=plan, c=0.008, pas=(2, 1))
    for v in (v0 + 0.14, v1 - 0.14):
        barre(k((u0, v - 0.055, 0.020)), k((u0, v + 0.055, 0.020)), 0.020, 'charniere', 7)
        plaque(plus(k, u0 + math.copysign(0.05, u1 - u0), v, 0.021), cadre(-0.055, 0.055, -0.026, 0.026), 0.012, 'charniere', plan='patte')
    if poignee:
        e = 0.05 if u1 > u0 else -0.05
        for v in (v0 + 0.12, v1 - 0.12):
            plaque(plus(k, u1 - e, v, 0.021), cadre(-0.024, 0.024, -0.045, 0.045), 0.020, 'charniere', plan='cremone')
        anse(k((u1 - e, (v0 + v1) / 2 - 0.08, 0.021)), k((u1 - e, (v0 + v1) / 2 + 0.08, 0.021)), 0.045, k((0, 0, 1)) - k((0, 0, 0)), 0.011)


def shelter():
    pave(repere(), X0 + 0.04, G1 - 0.04, -0.56, 0.56, 1.20, Z0 + 0.01, 'chassis', 'chassis', 'chassis', plan='faux-chassis', pas=(1, 1))
    for x in (X0 + 0.3, -1.7, X1 - 0.3, G0 + 0.3, G1 - 0.3):
        pave(repere(), x - 0.07, x + 0.07, -1.16, 1.16, 1.26, Z0 + 0.01, 'chassis', 'chassis', 'chassis', plan='traverse-shelter')
    pans((0, 0, 0), [(Z0, rectangle(X0, X1, -L2, L2)), (Z1, rectangle(X0, X1, -L2, L2))], 'caisse', 'shelter', pas=(1, 1))
    coins(X0, X1, Z0, Z1)
    for s in (1, -1):
        k = face((-1.70, s * (L2 + 0.001), Z0), (-s, 0, 0), (0, 0, 1))
        u = lambda x: (-1.70 - x) * s
        r = lambda a, b: sorted((u(a), u(b)))
        # De l'avant vers l'arrière : porte à grille, trappe sur deux grilles, grand panneau et sa trappe.
        porte(k, u(0.18), u(-0.50), 0.12, 1.44, f'porte{s}')
        ouies(plus(k, u(-0.20), 1.06, 0.022), -0.10, 0.10, -0.13, 0.13, 5, 'ouie-porte')
        porte(k, *(u(-0.58), u(-1.50)), 0.74, 1.44, f'trappe-haute{s}')
        plaque(k, cadre(*r(-0.58, -1.50), 0.12, 0.70, 0.02), 0.020, 'caisse', plan=f'trappe-basse{s}', c=0.006, pas=(1, 1))
        for x in (-0.80, -1.26):
            ouies(plus(k, u(x), 0.40, 0.020), -0.19, 0.19, -0.23, 0.23, 9, 'ouie-basse')
        for v in (0.20, 0.62):
            plaque(plus(k, u(-0.61), v, 0.019), cadre(-0.026, 0.026, -0.05, 0.05), 0.020, 'charniere', plan='cremone')
        plaque(k, cadre(*r(-2.30, -2.74), 0.30, 0.76, 0.02), 0.018, 'caisse', plan='trappe-cables', c=0.006, pas=(1, 1))
        for v in (0.40, 0.66):
            barre(k((u(-2.29), v - 0.05, 0.016)), k((u(-2.29), v + 0.05, 0.016)), 0.017, 'charniere', 6)
        anse(k((u(-2.70), 0.46, 0.018)), k((u(-2.70), 0.60, 0.018)), 0.035, (0, s, 0), 0.010)
        plaque(plus(k, u(-1.86), 1.12), rond(0.030, 10), 0.016, 'charniere', plan='prise')
        if s < 0:
            plaque(plus(k, u(-3.20), 1.10), cadre(-0.17, 0.17, -0.20, 0.20, 0.01), 0.004, 'donnees', plan='donnees', local=0, c=0.001)
        for x in np.linspace(X0 + 0.30, X1 - 0.30, 7):      # anneaux d'arrimage
            plaque(plus(k, u(x), 0.055), rond(0.034, 10), 0.026, 'charniere', plan='anneau-bas')
        # Vérins de calage, relevés ; coffres pendus sous le plancher.
        for x in (X0 + 0.10, 1.46):
            coffre(repere((x, s * 1.06, 1.18)), -0.12, 0.12, -0.13, 0.13, -0.10, 0.16, 'caisse', 'caisse', 'caisse', plan='platine-verin')
            tourne((x, s * 1.08, 1.10), (0, 0, -1), [(0, 0.0), (0, 0.085), (0.30, 0.085), (0.31, 0.070), (0.46, 0.070), (0.47, 0.105), (0.53, 0.115), (0.54, 0.0)], 'caisse', 14, 'verin', (1, 2))
            tourne((x, s * 1.08, 1.34), (0, 0, 1), [(0, 0.0), (0, 0.05), (0.05, 0.05), (0.06, 0.0)], 'charniere', 10, 'tete-verin')
    # Pignon arrière : porte des opérateurs, échelle, feux de travail, passage de câbles.
    r = face((X0 - 0.001, 0.0, Z0), (0, -1, 0), (0, 0, 1))
    porte(r, -0.42, 0.42, 0.08, 1.44, 'porte-operateurs')
    plaque(plus(r, 0.0, 1.10, 0.022), cadre(-0.13, 0.13, -0.09, 0.09, 0.02), 0.022, 'caisse', 'vitre', plan='hublot', local=0, creux=(0.026, 0.014))
    ouies(plus(r, 0.80, 0.92), -0.24, 0.24, -0.34, 0.34, 11, 'ouie-clim')
    plaque(plus(r, -0.80, 0.52), cadre(-0.24, 0.24, -0.30, 0.30, 0.02), 0.020, 'caisse', plan='tableau-cables', c=0.006, pas=(1, 1))
    for a in (-0.13, 0.0, 0.13):
        for b in (-0.12, 0.08):
            tourne(plus(r, -0.80 + a, 0.52 + b, 0.018)((0, 0, 0)), (-1, 0, 0), [(0, 0.0), (0, 0.040), (0.03, 0.040), (0.035, 0.030), (0.035, 0.0)], 'charniere', 10, 'connecteur')
    for u in (-0.17, 0.17):                     # échelle repliée
        barre(r((u - 0.80, 0.90, 0.05)), r((u - 0.80, 1.46, 0.05)), 0.014, 'charniere', 5)
    for v in (0.96, 1.18, 1.40):
        barre(r((-0.97, v, 0.05)), r((-0.63, v, 0.05)), 0.012, 'charniere', 5)
    f = face((0, 0, Z1), (1, 0, 0), (0, 1, 0))
    for x in (X0 + 0.42, X1 - 0.42):            # trappes de toit
        for y in (0.62, -0.62):
            plaque(f, cadre(x - 0.26, x + 0.26, y - 0.36, y + 0.36, 0.04), 0.030, 'toit', plan='trappe-toit', c=0.010, pas=(1, 1))
            anse(f((x - 0.08, y, 0.03)), f((x + 0.08, y, 0.03)), 0.035, (0, 0, 1))
    for s in (1, -1):                           # garde-corps rabattu
        barre((X0 + 0.3, s * 1.14, Z1 + 0.09), (X1 - 0.3, s * 1.14, Z1 + 0.09), 0.014, 'charniere', 5, (1, 2))
        for x in np.linspace(X0 + 0.34, X1 - 0.34, 5):
            barre((x, s * 1.14, Z1), (x, s * 1.14, Z1 + 0.09), 0.012, 'charniere', 4)


def groupe():
    """Groupe électrogène dans son petit conteneur, entre la cabine et le shelter."""
    pans((0, 0, 0), [(Z0, rectangle(G0, G1, -L2, L2)), (GZ, rectangle(G0, G1, -L2, L2))], 'caisse', 'groupe', pas=(1, 1))
    coins(G0, G1, Z0, GZ)
    for s in (1, -1):
        k = face(((G0 + G1) / 2, s * (L2 + 0.001), Z0), (-s, 0, 0), (0, 0, 1))
        porte(k, -0.56, -0.02, 0.14, 0.92, 'porte-groupe', poignee=False)
        porte(k, 0.56, 0.02, 0.14, 0.92, 'porte-groupe-2', poignee=False)
        for u in (-0.30, 0.30):
            ouies(plus(k, u, 0.54, 0.022), -0.13, 0.13, -0.13, 0.13, 6, 'ouie-groupe')
        plaque(plus(k, 0.0, 0.54, 0.020), cadre(-0.055, 0.055, -0.075, 0.075, 0.01), 0.022, 'charniere', plan='serrure')
        plaque(plus(k, 0.0, 0.56, 0.041), rond(0.024, 10), 0.012, 'ouie', plan='bouton', c=0.002)
    f = face(((G0 + G1) / 2, 0.0, GZ), (1, 0, 0), (0, 1, 0))
    ouies(plus(f, 0.0, 0.52), -0.48, 0.48, -0.36, 0.36, 9, 'ouie-toit')
    tourne(f((0.0, -0.52, 0.0)), (0, 0, 1), [(0, 0.0), (0, 0.34), (0.05, 0.34), (0.06, 0.31)], 'charniere', 22, 'virole')
    plaque(plus(f, 0.0, -0.52, 0.045), rond(0.31, 22), 0.005, 'ouie', 'helice', plan='helice', local=0, c=0.001)
    tourne(f((0.56, -0.02, 0.0)), (0, 0, 1), [(0, 0.0), (0, 0.055), (0.20, 0.055), (0.22, 0.065), (0.24, 0.045), (0.14, 0.040), (0.14, 0.0)], 'echappement', 12, 'echappement-groupe')


def tourelle():
    a = np.linspace(0, 2 * math.pi, 13)[:-1] + math.pi / 12
    K = np.stack([O[0] + 1.06 * np.cos(a), 1.06 * np.sin(a)], 1)
    pans((0, 0, 0), [(Z1 - 0.01, K), (Z1 + 0.10, K), (Z1 + 0.13, O[:2] + (K - O[:2]) * 0.96)], 'toit', 'socle-tourelle', pas=(1, 1))
    with piece(1):
        tourne(O + (0, 0, 0.12), (0, 0, 1), [(0, 0.0), (0, 0.72), (0.05, 0.74), (0.10, 0.70), (0.11, 0.36), (0.18, 0.33), (0.40, 0.31), (0.42, 0.37), (0.50, 0.37), (0.52, 0.0)], 'tourelle', 26, 'pivot', (1, 2))
        for t in np.radians(np.arange(0, 360, 30)):
            boule(O + (0.55 * math.cos(t), 0.55 * math.sin(t), 0.222), 0.026, 'charniere', 6, (0, 0))
        # Chaise de la tourelle : deux joues, l'électronique entre elles.
        for s in (1, -1):
            C = [(-0.34, 0.20), (0.36, 0.20), (0.24, 0.86), (0.16, 1.14), (-0.16, 1.14), (-0.30, 0.80)]
            f = face(O + (0, s * 0.46, 0), (-s, 0, 0), (0, 0, 1))
            for g, D, n in ((f, C, 'joue'), (lambda p, f=f: f(np.asarray(p, float) * (-1, 1, -1)), [(-u, v) for u, v in C[::-1]], 'joue-dedans')):
                D = [(s * u, v) for u, v in (D if s > 0 else D[::-1])]
                plaque(g, D, 0.055, 'tourelle', plan=f'{n}{s}', c=0.012, pas=(1, 1))
            tourne(P + (0, s * 0.50, 0), (0, s, 0), [(0, 0.0), (0, 0.17), (0.06, 0.17), (0.08, 0.14), (0.10, 0.14), (0.10, 0.0)], 'tourelle', 18, 'palier', (1, 2))
            coffre(repere(O + (-0.08, s * 0.60, 0.22)), -0.26, 0.22, -0.10, 0.10, 0.0, 0.42, 'tourelle', 'tourelle', 'tourelle', plan='boitier-joue', pas=(1, 1))
            for i in range(3):                  # faisceaux de câbles
                tuyau([O + (0.24 - 0.05 * i, s * (0.40 - 0.04 * i), 0.24), O + (0.38 - 0.04 * i, s * (0.42 - 0.03 * i), 0.44), O + (0.33 - 0.05 * i, s * (0.36 - 0.02 * i), 0.72), O + (0.12, s * 0.30, 0.90)], 0.016, 'plastique', 5, plan='cable')
        coffre(repere(O + (-0.04, 0, 0.62)), -0.26, 0.24, -0.38, 0.38, 0.0, 0.26, 'tourelle', 'tourelle', 'tourelle', plan='coffre-central', pas=(1, 1))
        mat()
    with piece(2):
        lanceurs(); parabole(); optronique()
    return [(TOURELLE, 2, 0, O), (CANON, 1, 1, P)]


def mat():
    """Mât carré du radar de veille, rentré, et son antenne en coin."""
    o = O + (-0.66, 0.0, 0.16)
    coffre(repere(o), -0.17, 0.17, -0.19, 0.19, 0.0, 1.34, 'tourelle', 'tourelle', 'tourelle', plan='mat', pas=(1, 1))
    f = vers(o + (0.171, 0.0, 0.70), (1, 0))
    plaque(f, cadre(-0.15, 0.15, -0.50, 0.58, 0.01), 0.012, 'tourelle', plan='capot-mat', c=0.004, pas=(1, 1))
    f = vers(o + (-0.171, 0.0, 0.70), (-1, 0))
    plaque(f, cadre(-0.15, 0.15, -0.50, 0.58, 0.01), 0.012, 'tourelle', plan='capot-mat', c=0.004, pas=(1, 1))
    poutre(o + (0.0, 0, 0.10), O + (-0.20, 0, 0.30), 0.30, 0.16, 'tourelle', plan='pied-mat')
    tourne(o + (0, 0, 1.34), (0, 0, 1), [(0, 0.0), (0, 0.20), (0.06, 0.20), (0.07, 0.15), (0.13, 0.15), (0.14, 0.19), (0.19, 0.19), (0.20, 0.0)], 'tourelle', 20, 'joint-tournant', (1, 2))
    o = o + (0.0, 0.0, 1.56)
    K = lambda x0, x1, l: [(x0, -l), (x1, -l * 0.96), (x1, l * 0.96), (x0, l)]
    pans(o, [(0.0, K(-0.17, 0.12, 0.66)), (0.50, K(-0.10, 0.15, 0.64)), (0.54, K(-0.07, 0.12, 0.62))], 'tourelle', 'antenne-veille', pas=(1, 1))
    k = face(o + (0.121, 0.0, 0.03), (0, 1, 0), (0.030, 0, 0.47))
    plaque(k, cadre(-0.60, 0.60, 0.0, 0.44, 0.02), 0.014, 'tourelle', 'radome', plan='face-veille', local=0, c=0.005, pas=(1, 1))
    k = face(o + (-0.172, 0.0, 0.02), (0, -1, 0), (0.070, 0, 0.50))
    plaque(plus(k, 0.0, 0.32), cadre(-0.34, 0.34, -0.055, 0.055, 0.01), 0.045, 'galva', plan='antenne-ami', c=0.006)
    for u in (-0.48, 0.48):
        plaque(plus(k, u, 0.18), rond(0.10, 16), 0.012, 'tourelle', plan='regard', c=0.003)
    for u in (-0.16, 0.0, 0.16):
        tuyau([k((u, 0.27, 0.03)), k((u * 0.9, 0.18, 0.07)), k((u * 0.3, 0.06, 0.03)), k((u * 0.2, 0.0, -0.02))], 0.008, 'plastique', 4, plan='cable')


def lanceurs():
    """Quatre VT1 de chaque côté, dans leurs conteneurs, tenus par deux cadres percés."""
    q = repere(P)
    barre(P + (0, -0.92, 0), P + (0, 0.92, 0), 0.085, 'tourelle', 14, (1, 2))
    for s in (1, -1):
        for y in (0.86, 1.085):
            for z in (-0.115, 0.115):
                tourne(P + (-1.22, s * y, z), (1, 0, 0), [(0, 0.0), (0, 0.085), (0.04, 0.100), (0.62, 0.100), (0.625, 0.105), (0.66, 0.105), (0.665, 0.100), (2.48, 0.100), (2.50, 0.094), (2.50, 0.0)], 'conteneur', 18, 'conteneur', (2, 3), peint=True)
                pave(q, -1.32, -1.20, s * y - 0.035, s * y + 0.035, z - 0.035, z + 0.035, 'charniere', 'charniere', 'charniere', plan='prise-missile')
        for x in (-0.22, 0.34):
            for y in (0.735, 1.21):             # cadre : montants, traverses, vis
                pave(q, x - 0.035, x + 0.035, *sorted((s * y - 0.025, s * y + 0.025)), -0.25, 0.25, 'tourelle', 'tourelle', 'tourelle', plan='montant-lanceur')
                for z in (-0.20, 0.0, 0.20):
                    if y > 1:
                        plaque(face(P + (x, s * (y + 0.026), z), (-s, 0, 0), (0, 0, 1)), rond(0.015, 6), 0.012, 'charniere', plan='boulon', c=0.003)
            for z in (-0.238, 0.0, 0.238):
                pave(q, x - 0.030, x + 0.030, *sorted((s * 0.72, s * 1.225)), z - 0.018, z + 0.018, 'tourelle', 'tourelle', 'tourelle', plan='traverse-lanceur')
        for y, z in ((0.735, 0.235), (1.21, 0.235), (0.735, -0.235), (1.21, -0.235)):
            barre(P + (-0.30, s * y, z), P + (0.42, s * y, z), 0.020, 'galva', 7)
        k = face(P + (0.06, s * 0.97, -0.258), (1, 0, 0), (0, -1, 0))   # semelle ajourée
        plaque(k, cadre(-0.32, 0.32, -0.24, 0.24, 0.02), 0.014, 'tourelle', plan='semelle-lanceur', c=0.004)
        for u in (-0.20, 0.0, 0.20):
            for v in (-0.14, 0.14):
                plaque(plus(k, u, v, 0.014), rond(0.034, 10), 0.001, 'ouie', plan='trou-semelle', c=0.0003)
        coffre(q, -0.16, 0.18, *sorted((s * 0.60, s * 0.72)), -0.17, 0.17, 'tourelle', 'tourelle', 'tourelle', plan='bras-lanceur', pas=(1, 1))


def parabole():
    """Radar de poursuite : réflecteur, quatre bras, source au foyer, son fût."""
    o = P + (0.46, 0.0, 0.02)
    r, h = 0.56, 0.17
    n = [(h * (e / r) ** 2, e) for e in np.linspace(0.0, r, 7)]
    tourne(o, (1, 0, 0), n, 'parabole', 26, 'reflecteur', (2, 3), vers=1, lisse=True)
    tourne(o - (0.018, 0, 0), (1, 0, 0), n[::2], 'tourelle', 26, 'dos-reflecteur', (2, 3), vers=-1, lisse=True)
    tourne(o + (h - 0.024, 0, 0), (1, 0, 0), [(0, r - 0.004), (0, r + 0.010), (0.030, r + 0.010), (0.030, r - 0.008)], 'tourelle', 26, 'jonc', (1, 3))
    tourne(o + (0.0, 0, 0), (-1, 0, 0), [(-0.03, 0.30), (0.10, 0.22), (0.24, 0.20), (0.36, 0.20), (0.36, 0.0)], 'tourelle', 18, 'fut-parabole', (1, 2))
    for t in np.radians((35, 145, 235, 305)):   # nervures du dos, bras de la source
        c, s = math.cos(t), math.sin(t)
        barre(o + (h * 0.66, 0.46 * c, 0.46 * s), o + (0.50, 0.035 * c, 0.035 * s), 0.011, 'charniere', 6)
        barre(o + (-0.10, 0.20 * c, 0.20 * s), o + (h * 0.72 - 0.03, 0.48 * c, 0.48 * s), 0.018, 'tourelle', 6)
    pave(repere(o + (0.50, 0, 0)), -0.05, 0.07, -0.055, 0.055, -0.050, 0.050, 'tourelle', 'tourelle', 'tourelle', plan='source')
    tourne(o + (0.0, 0, 0), (1, 0, 0), [(0, 0.05), (0.03, 0.045), (0.05, 0.0)], 'charniere', 12, 'moyeu-parabole')


def optronique():
    """Voie infrarouge et télévision de part et d'autre de la parabole."""
    k = repere(P + (0.10, 0.52, 0.36))
    coffre(k, -0.24, 0.22, -0.13, 0.13, -0.15, 0.17, 'tourelle', 'tourelle', 'tourelle', plan='camera-ir', pas=(1, 1))
    f = vers(k((0.221, 0, 0.01)), (1, 0))
    plaque(f, cadre(-0.12, 0.12, -0.15, 0.15, 0.02), 0.05, 'tourelle', 'ouie', plan='visiere-ir', creux=(0.018, 0.040), c=0.006)
    tourne(f((0, 0, 0.005)), (1, 0, 0), [(0, 0.0), (0, 0.085), (0.03, 0.085), (0.035, 0.074), (0.020, 0.070), (0.020, 0.0)], 'charniere', 18, 'monture-ir')
    plaque(plus(f, 0, 0, 0.022), rond(0.070, 18), 0.003, 'plastique', 'lentille-verte', plan='lentille-verte', local=0, c=0.0006)
    barre(P + (0.02, 0.50, 0.10), P + (0.02, 0.52, 0.24), 0.05, 'charniere', 8)
    tourne(P + (-0.22, -0.50, 0.34), (1, 0, 0), [(0, 0.0), (0, 0.09), (0.03, 0.105), (0.46, 0.105), (0.50, 0.115), (0.52, 0.115), (0.52, 0.09), (0.48, 0.085), (0.48, 0.0)], 'tourelle', 18, 'camera-tv', (1, 2))
    plaque(vers(P + (0.262, -0.50, 0.34), (1, 0)), rond(0.080, 16), 0.003, 'plastique', 'lentille', plan='lentille-tv', local=0, c=0.0006)
    barre(P + (0.02, -0.50, 0.10), P + (0.02, -0.50, 0.26), 0.05, 'charniere', 8)
    coffre(repere(P + (-0.02, -0.36, 0.20)), -0.18, 0.18, -0.08, 0.08, 0.0, 0.22, 'tourelle', 'tourelle', 'tourelle', plan='ecartometre')


# ---------------------------------------------------------------------------
# Peintures.


def peindre_conteneur(q, flou):
    """Conteneur de VT1, peint en (longueur, rayon, angle) : anneaux bleus, marquage, bouchon clair."""
    h, r, a = q.T
    t = Toile(len(q), KAKI * 0.86, flou)
    p = np.stack([h, 0.1 * np.cos(a), 0.1 * np.sin(a)], 1)
    for b in (0.642, 1.86):
        t.pose(np.abs(h - b) - 0.014, np.array((44, 118, 176)) / 255, 0.95)
    # Le tour commence à tribord et descend : le marquage se lit des deux côtés, un peu au-dessus du milieu.
    blanc = np.array((186, 184, 160)) / 255
    ecrire(t, 'VT1  04-117', 0.052, h, (2 * math.pi - 0.35 - a) * 0.1, 1.94, -0.026, blanc, ou=a > math.pi * 1.5, force=0.8, flou=flou / 2)
    ecrire(t, 'VT1  04-117', 0.052, -h, (a - math.pi - 0.35) * 0.1, -2.36, -0.026, blanc, ou=a < math.pi * 1.5, force=0.8, flou=flou / 2)
    t.pose(np.where(h > 2.484, r - 0.094, 9.0), KAKI * 1.12)
    t.trait(np.where(h > 2.49, r - 0.078, 9.0), NOIR, 0.003, 0.4)
    patine(t, p, 3421, (0.9, 0.9, 0.35), 1.0)
    t.eclat(0.07 * bruit(p * 6, 3422) + 0.04 * bruit(p * 40, 3423))
    return t.c


def peindre_parabole(q, flou):
    """Réflecteur : gris-vert lisse, trace des panneaux."""
    x, y, z = q.T
    r, a = np.hypot(y, z - P[2] - 0.02), np.arctan2(z - P[2] - 0.02, y)
    t = Toile(len(q), KAKI * 1.22, flou)
    t.trait(r - 0.30, NOIR, 0.003, 0.25)
    t.eclat(0.05 * bruit(q * 5, 3424) + 0.03 * bruit(q * 30, 3425) - 0.10 * np.clip((r - 0.5) / 0.06, 0, 1))
    k = np.clip(0.5 * bruit(np.stack([y * 9, z * 1.4, 0 * y], 1), 3426), 0, 1) * np.clip((0.3 - (z - P[2])) / 0.6, 0, 1)
    t.eclat(-0.25 * k)
    return t.c


def peindre_radome(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), KAKI * 1.10, flou)
    t.trait(boite(u, v, -0.57, 0.57, 0.03, 0.41, 0.02), NOIR, 0.004, 0.5)
    for b in (-0.55, -0.275, 0.0, 0.275, 0.55):
        for c in (0.015, 0.425):
            t.pose(np.hypot(u - b, v - c) - 0.008, NOIR, 0.6)
    t.eclat(0.06 * bruit(q * 6, 3427) + 0.03 * bruit(q * 40, 3428))
    return t.c


def peindre_donnees(q, flou):
    """Plaque de données du shelter : lignes blanches sur noir."""
    u, v, _ = q.T
    t = Toile(len(q), NOIR, flou)
    t.trait(boite(u, v, -0.155, 0.155, -0.185, 0.185), BLANC_FR, 0.004, 0.8)
    k = np.abs(np.modf((v + 5) / 0.030)[0] - 0.5) * 0.030
    t.pose(np.where((np.abs(u) < 0.13) & (v < 0.10) & (v > -0.16), k - 0.005 + 0.004 * (bruit(np.stack([u * 60, np.round(v / 0.030) * 7, 0 * u], 1), 3429) > 0.2) * 3, 9.0), BLANC_FR, 0.7)
    _, l = texte('CROTALE NG', 0.032, ppm=900, flou=flou / 2)
    ecrire(t, 'CROTALE NG', 0.032, u, v, -l / 2, 0.128, BLANC_FR, flou=flou / 2)
    return t.c


def peindre_lentille(q, flou):
    u, v, _ = q.T
    r = np.hypot(u, v)
    t = Toile(len(q), np.array((30, 112, 88)) / 255, flou)
    t.eclat(0.5 * np.clip((u + v) / 0.07, -1, 1) - 0.4 * np.clip(r / 0.07, 0, 1) ** 3)
    t.pose(np.hypot(u + 0.022, v - 0.026) - 0.014, (0.72, 0.90, 0.84), 0.8)
    return t.c


def crotale_ng():
    trm.chassis(X0 + 0.02); trm.cabine(); trm.nez()
    shelter(); groupe()
    mobiles = tourelle()
    antenne((2.92, 1.00, 2.86), 1.9)
    antenne((X1 - 0.12, 1.06, Z1), 2.0)
    for x in NAPPES:                            # la peinture garde ses repères, seule la forme recule
        x.P = x.P + (RECUL, 0.0, 0.0)
        if x.sens.ndim > 1:
            x.sens = x.sens + (RECUL, 0.0, 0.0)
    mobiles = [(a, b, c, np.asarray(p) + (RECUL, 0.0, 0.0)) for a, b, c, p in mobiles]
    A = trm.peintres(3400, '6912 0047', '19')
    c = peindre_caisse(KAKI, 3431, details, boue=(0.6, 1.5), fane=0.04)
    k = lambda f, i, g=2.0: gris(KAKI * f, 3432 + i, g)
    A.update({'caisse': c, 'toit': c, 'tourelle': c, 'chassis': peindre_caisse(KAKI * 0.72, 3441, boue=(0.7, 1.6), fane=0.02), 'charniere': k(0.80, 0), 'jante': peindre_jante(KAKI * 0.95, trm.RJ, 3442, boulons=10, rb=0.17, rm=0.13),
              'conteneur': peindre_conteneur, 'parabole': peindre_parabole, 'radome': peindre_radome, 'donnees': peindre_donnees, 'lentille-verte': peindre_lentille,
              'lentille': gris(np.array((40, 48, 74)) / 255, 3443), 'helice': peindre_helice})
    return A, mobiles


def peindre_helice(q, flou):
    u, v, _ = q.T
    r, a = np.hypot(u, v), np.arctan2(v, u)
    t = Toile(len(q), NOIR * 0.6, flou)
    t.eclat(0.8 * (np.sin(a * 7 + r * 9) > 0.1))
    for k in (0.08, 0.15, 0.22, 0.285):
        t.trait(r - k, KAKI * 0.7, 0.005, 0.9)
    return t.c

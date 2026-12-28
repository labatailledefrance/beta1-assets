# Véhicule de commandement (VCP du jeu, E-01) : importé par terrestres.py. Véhicule générique, sans équivalent réel
# désigné ; sa forme est celle du VAB en poste de commandement, le blindé à roues français de ce gabarit. Cotes publiques
# du VAB : 5,98 m de long, 2,49 m de large, 2,06 m au toit ; le reste relevé sur des photographies (à vérifier).
import serval
import vbci
from camions import des_deux
from griffon import plus, vers
from roulants import *
from vbci_vci import coffre, pans

R, L, RJ = 0.62, 0.37, 0.30                     # roue
ESSIEUX, YR = (1.38, -1.62), 1.03
ZR = R + 0.03
TOIT = 2.06
CEINTURE = 1.33                                 # arête la plus large
PLEIN = [(0.92, 0.80), (1.19, 1.08), (1.245, CEINTURE), (0.95, 2.03), (0.0, TOIT)]
PROUE = (2.40, 0.62), (2.99, 1.25)               # bas et haut du panneau de proue (x, z)
SECTIONS = [
    (2.99, [(0.70, 1.25), (0.77, 1.27), (0.80, 1.31), (0.77, 1.375), (0.0, 1.38)]),
    (2.40, [(0.80, 0.62), (0.99, 0.98), (1.10, 1.32), (0.985, 1.50), (0.0, 1.515)]),
    (2.12, [(0.86, 0.62), (1.17, 1.02), (1.225, 1.325), (1.10, 1.575), (0.0, 1.59)]),
    (2.04, [(0.89, 0.64), (1.18, 1.04), (1.235, 1.33), (1.10, 1.605), (0.0, 1.62)]),
    (1.78, PLEIN),
    (-2.78, PLEIN),
    (-2.95, [(0.94, 0.86), (1.16, 1.08), (1.215, CEINTURE), (0.93, 1.99), (0.0, 2.02)]),
]
CAMO = lambda q: centre_europe(q, 3112, 1.25)
O = np.array((1.06, -0.40, TOIT))               # circulaire du tireur, à tribord
P = O + (0.36, 0.0, 0.34)                       # tourillon de l'arme


def flanc(x):
    """Plan du flanc haut (bâbord) depuis la ceinture, u vers l'arrière."""
    return face((x, 1.246, CEINTURE), (-1, 0, 0), (0, -0.295, 0.70))


def details(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    haut = (z > CEINTURE + 0.02) & (a > 0.94) & (x < 1.78)
    toit = (z > 2.0) & (x < 1.76)
    g = np.array((54, 64, 68)) / 255
    # Cordons de soudure, rangées de goujons, glaces peintes sous celles en relief.
    t.trait(np.where((a > 1.0) & (x < 2.0), z - CEINTURE - 0.012, 9.0), NOIR, 0.006, 0.55)
    for b in (0.62, -0.42, -1.72):
        t.trait(np.where(toit, x - b, 9.0), NOIR, 0.006, 0.5)
        t.trait(np.where(haut, x - b + 0.10, 9.0), NOIR, 0.004, 0.35)
    for b in np.arange(-2.7, 0.7, 0.42):
        for c in (1.47, 1.72):
            t.pose(np.where(haut, np.hypot(x - b, z - c), 9.0) - 0.013, NOIR, 0.5)
    t.pose(np.where(haut & (x > 0.9), poly(x, z, [(1.68, 1.64), (1.18, 1.64), (1.18, 1.95), (1.50, 1.95)]), 9.0), g)
    t.pose(np.where((x > 1.80) & (x < 2.04) & (z > 1.64), np.abs(a - 0.53) - 0.40, 9.0), g)
    nez = x > 2.46
    t.trait(np.where(nez & (z < 1.22), a - 0.70, 9.0), NOIR, 0.006, 0.5)


def fond():
    """Fond en coque de bateau, entre les roues."""
    C = lambda x0, x1, x2, l: [(x0, -l), (x1, -l), (x2, 0.0), (x1, l), (x0, l)]
    loft([(0.42, C(-2.62, 1.80, 1.98, 0.24)), (0.78, C(-2.90, 2.10, 2.20, 0.60)), (1.02, C(-2.92, 2.12, 2.22, 0.62))], 'passage', None, 'passage', plan='fond', pas=(1, 1))


def chassis():
    coque(SECTIONS, [(x, ZR, 0.665) for x in ESSIEUX], n=9, sortes=('caisse', 'toit'), bouts=('caisse', 'caisse'), fond=0.56)
    # Panneau de proue, en retrait vers le bas, et le dessous jusqu'aux roues ; fond en coque de bateau.
    (xb, zb), (xh, zh) = PROUE
    A = np.array([[(x, y, z) for y in np.linspace(-l, l, 5)] for x, z, l in ((xb, zb, 0.80), ((xb + xh) / 2, (zb + zh) / 2, 0.75), (xh, zh, 0.70))])
    nappe(A, np.stack([A[..., 1], (A[..., 2] - zb) * 1.37], 2), 'proue', 'caisse', (zh - zb, 0, xb - xh), (1, 1))
    A = np.array([[(x, y, z) for y in (-l, l)] for x, z, l in ((2.04, 0.64, 0.89), (xb, zb, 0.80))])
    nappe(A, A[..., :2], 'dessous-proue', 'passage', (0, 0, -1), (1, 1))
    fond()
    for x in ESSIEUX:
        train(x, YR, R, L, RJ, rm=0.13, moyeu=0.10)
        for s in (1, -1):                       # combinés de suspension
            barre((x + 0.18, s * 0.60, 0.56), (x + 0.10, s * 0.62, 1.12), 0.055, 'essieu', 8)
            barre((x - 0.05, s * 0.72, 0.55), (x - 0.55, s * 0.50, 0.66), 0.035, 'essieu', 6)
    # Caissons entre les roues : grilles du moteur et portes de visite.
    for s in (1, -1):
        y0, y1 = sorted((s * 0.60, s * 1.165))
        loft([(0.54, rectangle(-0.86, 0.50, *sorted((s * 0.60, s * 1.13)))), (0.62, rectangle(-0.90, 0.54, y0, y1)), (1.05, rectangle(-0.90, 0.54, y0, y1)), (1.30, rectangle(-0.72, 0.36, y0, y1))],
             'caisse', 'caisse', 'passage', plan=f'caisson{s}', pas=(1, 1))
        k = face((-0.18, s * 1.168, 0.86), (-s, 0, 0), (0, 0, 1))
        u = lambda x, s=s: (-0.18 - x) * s
        for v0, v1 in ((-0.22, -0.02), (0.05, 0.22)):
            persiennes(plus(k, u(0.12), 0), -0.30, 0.30, v0, v1, 5, 'caisse', e=0.028, plan='ouie-moteur')
            for e in np.linspace(-0.26, 0.26, 6):
                barre(k((u(0.12) + e, v0, 0.030)), k((u(0.12) + e, v1, 0.030)), 0.009, 'charniere', 4)
        plaque(plus(k, u(-0.52), 0.0), cadre(-0.25, 0.25, -0.24, 0.24, 0.03), 0.018, 'caisse', plan='visite', pas=(1, 1))
        for v in (-0.15, 0.15):
            barre(k((u(-0.76), v - 0.05, 0.016)), k((u(-0.76), v + 0.05, 0.016)), 0.018, 'charniere', 6)
        # Coffre derrière la roue arrière, marchepied de la porte.
        coffre(repere(), -2.90, -2.36, *sorted((s * 0.60, s * 1.15)), 0.80, 1.28, 'caisse', 'caisse', 'passage', plan='coffre-ar', pas=(1, 1))
        c = face((-2.63, s * 1.152, 1.04), (-s, 0, 0), (0, 0, 1))
        plaque(c, cadre(-0.22, 0.22, -0.19, 0.19, 0.03), 0.018, 'caisse', plan='porte-coffre-ar')
        tuyau([(0.62, s * 1.06, 0.92), (0.62, s * 1.10, 0.50), (0.98, s * 1.10, 0.50), (0.98, s * 1.06, 0.80)], 0.016, 'anse', 5, plan='tube-anse')
        for x in (0.62, 0.20, -0.35, -0.75):    # œillets d'arrimage sous la ceinture
            tuyau([(x - 0.045, s * 1.225, 1.30), (x - 0.040, s * 1.245, 1.235), (x + 0.040, s * 1.245, 1.235), (x + 0.045, s * 1.225, 1.30)], 0.011, 'anse', 5, plan='tube-anse')


def flancs():
    M = dict(miroir=True)
    f = flanc(1.78)
    d = lambda h: plus(f, 0, 0, h)
    # Porte de cabine : pan coupé le long du pare-brise, glace épaisse, charnières, poignée, montoir.
    C = [(0.06, 0.03), (0.80, 0.03), (0.80, 0.735), (0.10, 0.735), (-0.06, 0.42)]
    plaque(f, C, 0.032, 'caisse', plan='porte', c=0.010, pas=(2, 1), **M)
    plaque(d(0.030), [(0.04, 0.36), (0.64, 0.36), (0.64, 0.68), (0.18, 0.68), (0.03, 0.44)], 0.034, 'caisse', 'vitre', plan='vitre-porte', local=1, creux=(0.045, 0.022), **M)
    for v in (0.12, 0.56):
        for s, (a, b) in des_deux(d(0.03), (0.80, v - 0.06, 0), (0.80, v + 0.06, 0)):
            barre(a, b, 0.024, 'charniere', 7)
        plaque(d(0.030), cadre(0.64 if v < 0.3 else 0.70, 0.82, v - 0.025, v + 0.025), 0.018, 'charniere', plan='patte', **M)
    for s, (a, b) in des_deux(d(0.03), (0.14, 0.17, 0), (0.30, 0.17, 0)):
        anse(a, b, 0.045, (0, s, 0.2), 0.011)
    for s, (a, b) in des_deux(d(0.0), (0.92, 0.12, 0), (0.92, 0.50, 0)):
        anse(a, b, 0.07, (0, s, 0.3), 0.012)
    # Volets des postes de tir, leurs charnières et leur verrou.
    for u in (2.30, 3.12, 3.94):
        plaque(d(0.0), cadre(u - 0.21, u + 0.21, 0.40, 0.70, 0.05), 0.022, 'caisse', plan='volet-cadre', c=0.006, **M)
        plaque(d(0.020), cadre(u - 0.16, u + 0.16, 0.43, 0.66, 0.04), 0.022, 'caisse', plan='volet-tir', c=0.007, **M)
        for e in (-0.11, 0.11):
            for s, (a, b) in des_deux(d(0.028), (u + e - 0.045, 0.685, 0), (u + e + 0.045, 0.685, 0)):
                barre(a, b, 0.017, 'charniere', 6)
        plaque(d(0.040), rond(0.024, 8, u, 0.49), 0.016, 'charniere', plan='verrou-volet', **M)
    # Crochets de levage et taquets.
    for u in (1.34, 2.72, 4.36):
        for s, (a, b) in des_deux(d(0.0), (u - 0.05, 0.60, 0), (u + 0.05, 0.60, 0)):
            anse(a, b, 0.055, (0, s, 0.3), 0.013)
    for u in (1.60, 2.30, 3.12, 3.94):
        for s, (a, b) in des_deux(d(0.0), (u, 0.20, 0.0), (u, 0.20, 0.05)):
            barre(a, b, 0.014, 'charniere', 6)
            boule(b, 0.020, 'charniere', 6, (0, 0))
    # Tribord : silencieux dans son berceau, outils de bord dessous. Bâbord : prise d'air, jerricans.
    o = np.array((0.02, -1.115, 1.84))
    tourne(o, (1, 0, 0), [(0, 0.0), (0, 0.10), (0.05, 0.150), (0.78, 0.150), (0.83, 0.10), (0.83, 0.0)], 'echappement', 16, 'silencieux', (1, 2))
    for x in (0.14, 0.40, 0.68):
        tuyau([(x, -0.98, 1.72)] + [o + (x - 0.02, 0.160 * math.cos(b), 0.160 * math.sin(b)) for b in np.radians(np.linspace(-60, -300, 9))], 0.013, 'charniere', 5, plan='sangle-fer')
    tuyau([o + (0.0, 0, 0), o + (-0.12, 0.01, 0.02), o + (-0.18, 0.05, 0.16), o + (-0.18, 0.06, 0.34)], 0.045, 'echappement', 8, plan='tuyau-ech')
    k = plus(face((0.42, -1.246, CEINTURE), (1, 0, 0), (0, 0.295, 0.70)), 0, 0)
    barre(k((-0.52, 0.16, 0.035)), k((0.48, 0.16, 0.035)), 0.020, 'manche', 7, (1, 2))          # pioche, pelle
    barre(k((-0.40, 0.27, 0.035)), k((0.46, 0.27, 0.035)), 0.018, 'manche', 7, (1, 2))
    plaque(plus(k, -0.46, 0.27, 0.02), [(-0.16, -0.05), (-0.04, -0.10), (0.10, -0.08), (0.10, 0.08), (-0.04, 0.10), (-0.16, 0.05)], 0.020, 'fer', plan='pelle')
    poutre(k((0.44, 0.02, 0.04)), k((0.44, 0.30, 0.04)), 0.05, 0.035, 'fer', plan='pioche')
    for u in (-0.20, 0.20):
        plaque(plus(k, u, 0.21), cadre(-0.02, 0.02, -0.10, 0.10), 0.055, 'charniere', plan='bride-outil')
    k = plus(flanc(0.42), 0, 0)
    tourne(k((0.70, 0.36, 0.02)), k((0, 1, 0)) - k((0, 0, 0)), [(0, 0.0), (0, 0.10), (0.36, 0.10), (0.38, 0.075), (0.38, 0.0)], 'plastique', 14, 'prise-air', (1, 2))
    plaque(k, cadre(-0.34, 0.40, 0.10, 0.14), 0.19, 'anse', plan='tablette', c=0.006)
    for u in (-0.22, 0.02, 0.26):               # jerricans
        a = k((u, 0.14, 0.095))
        pave(repere(a), -0.10, 0.10, -0.075, 0.075, 0.0, 0.40, 'coffre-vert', 'coffre-vert', plan='jerrican', pas=(1, 1))
        for e in (-0.04, 0.0, 0.04):
            barre(a + (-0.06, e, 0.43), a + (0.06, e, 0.43), 0.010, 'coffre-vert', 4)
    tuyau([k((-0.36, 0.40, 0.0)), k((-0.36, 0.40, 0.20)), k((0.40, 0.40, 0.20)), k((0.40, 0.40, 0.0))], 0.012, 'plastique', 4, plan='sangle')


def avant():
    """Pare-brise en deux glaces sous leurs volets relevés, glacis et ses trappes, nez, phares en cage, crochets."""
    o, h = np.array((2.042, 0.0, 1.622)), np.array((1.782, 0.0, 2.062))
    l = float(np.linalg.norm(h - o))
    f = face(o, (0, 1, 0), h - o)
    for s in (1, -1):
        C = [(0.07, 0.03), (0.98, 0.03), (0.90, l - 0.03), (0.07, l - 0.03)]
        C = [(s * u, v) for u, v in (C if s > 0 else C[::-1])]
        plaque(f, C, 0.026, 'caisse', plan=f'cadre-pb{s}', c=0.008, pas=(2, 1))
        plaque(plus(f, 0, 0, 0.024), retrait(C, 0.035), 0.022, 'plastique', 'vitre', plan=f'pare-brise{s}', local=0, creux=(0.030, 0.014), pas=(1, 1))
        for u, v in [(0.12, 0.05), (0.40, 0.05), (0.68, 0.05), (0.92, 0.05), (0.12, l - 0.05), (0.40, l - 0.05), (0.68, l - 0.05), (0.86, l - 0.05)]:
            plaque(plus(f, s * u, v, 0.025), rond(0.012, 6), 0.010, 'charniere', plan='boulon')
        barre(f((s * 0.34, 0.02, 0.05)), f((s * 0.60, 0.20, 0.052)), 0.012, 'plastique', 5)      # essuie-glace
        barre(f((s * 0.46, 0.10, 0.050)), f((s * 0.74, 0.30, 0.050)), 0.013, 'plastique', 4)
        # Volet blindé relevé à l'horizontale, ses béquilles.
        g = face(np.array((1.80, s * 0.50, 2.090)), (0, -1, 0), (0.42, 0, 0.035))
        for k in (g, lambda p, g=g: g(np.asarray(p, float) * (-1, 1, -1))):
            plaque(k, [(-0.40, 0.0), (0.40, 0.0), (0.43, 0.36), (0.38, 0.41), (-0.38, 0.41), (-0.43, 0.36)], 0.012, 'caisse', plan='volet-pb', c=0.004, pas=(1, 1))
        for e in (-0.30, 0.30):
            barre((1.80, s * 0.50 + e - 0.05, 2.088), (1.80, s * 0.50 + e + 0.05, 2.088), 0.022, 'charniere', 6)
        barre((1.92, s * 0.94, 1.86), (2.06, s * 0.90, 2.105), 0.012, 'charniere', 5)
        retroviseur((1.92, s * 1.10, 1.78), s, 0.34, 0.20, ((0.12, 0.09, 0.08), (0.05, 0.07, 0.0)))
        # Joues : phare encagé, clignotant, feu de position sur le glacis, crochet.
        n = np.array((0.42, 0.72 * s)); n = n / np.linalg.norm(n)
        c = np.array((2.36, s * 0.92, 0.80))
        coffre(repere(c, math.degrees(math.atan2(n[1], n[0]) * 0.45)), -0.18, 0.10, -0.12, 0.12, -0.14, 0.12, 'plastique', 'caisse', 'plastique', plan='boite-phare')
        w = repere(c, math.degrees(math.atan2(n[1], n[0]) * 0.45))
        k = face(w((0.101, 0, -0.01)), w((0, 1, 0)) - w((0, 0, 0)), (0, 0, 1))
        plaque(k, rond(0.090, 14), 0.014, 'plastique', 'optique', plan='phare-optique', local=0, c=0.003)
        for v in (-0.09, -0.03, 0.03, 0.09):
            tuyau([k((-0.125, v, 0.0)), k((-0.11, v, 0.065)), k((0.11, v, 0.065)), k((0.125, v, 0.0))], 0.008, 'charniere', 4, plan='sangle-fer')
        a = np.array((2.30, s * 0.97, 1.545))
        tourne(a, (1, 0, 0), [(-0.06, 0.0), (-0.06, 0.05), (0.05, 0.06), (0.06, 0.052)], 'plastique', 12, 'veilleuse')
        plaque(vers(a + (0.052, 0, 0), (1, 0)), rond(0.050, 12), 0.008, 'plastique', 'feu-orange', plan='glace-veilleuse', local=0, c=0.002)
        pave(repere(a - (0, 0, 0.09)), -0.03, 0.03, -0.02, 0.02, 0.0, 0.06, 'plastique', 'plastique', plan='pied-veilleuse')
        manille(np.array((2.47, s * 0.60, 0.665)), (1, 0, -0.5), 0.055)
    # Glacis : trappes de visite et grille du ventilateur.
    o, h = np.array((2.12, 0.0, 1.592)), np.array((2.46, 0.0, 1.502))
    b = face(o, (0, 1, 0), o - h)
    q = lambda K, e, sorte, dessus=None, **k: plaque(b, [(y, -x) for x, y in K], e, sorte, dessus, **k)
    q([(0.02, 0.08), (0.02, 0.78), (0.34, 0.72), (0.34, 0.08)], 0.020, 'caisse', plan='trappe-glacis', c=0.006, pas=(1, 1))
    q([(0.02, -0.78), (0.02, -0.08), (0.34, -0.08), (0.34, -0.72)], 0.020, 'caisse', 'grille', plan='grille-glacis', c=0.006, pas=(1, 1))
    for y in (0.24, 0.60):
        anse(b((y - 0.07, -0.18, 0.018)), b((y + 0.07, -0.18, 0.018)), 0.035, (0, 0, 1), 0.010)
    # Face du nez : bandeau de la plaque, trappes, anneaux.
    immatriculation(plus(vers((2.992, 0.0, 1.313), (1, 0)), 0.0, 0.0, 0.002), 0.050, 0.26)
    n = face((2.695, 0.0, 0.935), (0, 1, 0), (0.59, 0, 0.63))
    for s in (1, -1):
        plaque(n, [(s * u, v) for u, v in ([(0.10, 0.02), (0.44, 0.02), (0.40, 0.20), (0.14, 0.20)] if s > 0 else [(0.14, 0.20), (0.40, 0.20), (0.44, 0.02), (0.10, 0.02)])], 0.014, 'caisse', plan=f'trappe-nez{s}', c=0.004)
        plaque(plus(n, s * 0.58, -0.16), [(-0.03, -0.07), (0.03, -0.07), (0.03, 0.07), (-0.03, 0.07)], 0.060, 'charniere', plan='anneau-nez', c=0.012)
    # Classe de pont, à tribord de la joue.
    j = vers((2.27, -1.150, 1.12), (0.45, -1.0))
    plaque(j, rond(0.085, 18), 0.006, 'classe', plan='classe', local=0, c=0.001)


def arriere():
    """Deux portes à glace, projecteur, feux, caissons des hydrojets, marchepied, crochet, roue de secours absente."""
    r = face((-2.955, 0.0, 0.90), (0, -1, 0), (0.0, 0, 1))
    r = face((-2.955, 0.0, 0.90), (0, -1, 0), (0, 0, 1))
    for s in (1, -1):
        C = [(0.02, 0.04), (0.62, 0.04), (0.60, 1.02), (0.02, 1.04)]
        C = [(s * u, v) for u, v in (C if s > 0 else C[::-1])]
        plaque(r, C, 0.036, 'caisse', plan=f'porte-ar{s}', c=0.010, pas=(2, 1))
        plaque(plus(r, s * 0.31, 0.78, 0.034), cadre(-0.17, 0.17, -0.12, 0.12, 0.03), 0.026, 'caisse', 'vitre', plan='hublot-ar', local=0, creux=(0.030, 0.016))
        for v in (0.16, 0.52, 0.92):
            barre(r((s * 0.63, v - 0.05, 0.03)), r((s * 0.63, v + 0.05, 0.03)), 0.026, 'charniere', 7)
            plaque(plus(r, s * 0.54, v, 0.034), cadre(-0.09, 0.09, -0.025, 0.025), 0.016, 'charniere', plan='patte-ar')
        anse(r((s * 0.10, 0.30, 0.036)), r((s * 0.10, 0.52, 0.036)), 0.05, (-1, 0, 0), 0.011)
        # Jerrican et sac sur leurs supports, feux, hydrojets.
        k = plus(r, s * 0.86, 0.0)
        pave(repere(k((0, 0.06, 0.0))), -0.17, 0.0, -0.14, 0.14, 0.0, 0.34, 'coffre-vert', 'coffre-vert', 'coffre-vert', plan='coffret-ar', pas=(1, 1))
        for v, c in ((0.62, 'feu-rouge'), (0.52, 'feu-orange')):
            plaque(plus(k, 0.0, v), cadre(-0.085, 0.085, -0.040, 0.040, 0.012), 0.050, 'plastique', c, plan='bloc-' + c, local=0, c=0.006)
        tourne(r((s * 0.78, -0.12, -0.06)), (-1, 0, 0), [(0, 0.0), (0, 0.19), (0.12, 0.19), (0.14, 0.17), (0.10, 0.15), (0.10, 0.0)], 'plastique', 18, 'hydrojet', (1, 2))
        manille(np.array((-2.97, s * 0.44, 0.78)), (-1, 0, 0), 0.055)
    immatriculation(plus(r, -0.835, 0.78, 0.004), 0.045, 0.22)
    plaque(plus(r, 0.0, -0.04), cadre(-0.34, 0.34, -0.08, 0.06, 0.02), 0.03, 'caisse', plan='seuil')
    tourne(r((0, -0.05, 0.02)), (-1, 0, 0), [(0, 0.0), (0, 0.09), (0.03, 0.09), (0.05, 0.045), (0.13, 0.045), (0.15, 0.07), (0.18, 0.07), (0.19, 0.0)], 'charniere', 14, 'crochet')
    tuyau([(-2.94, -0.30, 0.78), (-3.02, -0.30, 0.46), (-3.02, 0.30, 0.46), (-2.94, 0.30, 0.78)], 0.018, 'anse', 6, plan='tube-anse')


def toit():
    """Équipement du poste de commandement : cabine des opérateurs surhaussée, mâts, radôme, tente roulée, antennes."""
    f = face((0, 0, TOIT - 0.012), (1, 0, 0), (0, 1, 0))
    plaque(f, cadre(0.02, 0.60, 0.10, 0.86, 0.06), 0.030, 'toit', 'grille', plan='grille-moteur', c=0.008, pas=(1, 1))
    x, y = 1.10, 0.42                           # trappe du conducteur
    plaque(f, cadre(x - 0.34, x + 0.34, y - 0.30, y + 0.30, 0.10), 0.045, 'toit', plan='trappe-cond', c=0.012, pas=(1, 1))
    anse(f((x - 0.08, y, 0.045)), f((x + 0.08, y, 0.045)), 0.035, (0, 0, 1))
    for e in (-0.16, 0.16):
        barre(f((x - 0.34, y + e - 0.06, 0.040)), f((x - 0.34, y + e + 0.06, 0.040)), 0.024, 'charniere', 6)
    # Capot surélevé des opérateurs, ses oreilles de levage et sa climatisation.
    L_ = [(0.0, rectangle(-1.60, -0.20, -0.74, 0.74)), (0.26, rectangle(-1.60, -0.20, -0.74, 0.74)), (0.31, rectangle(-1.55, -0.25, -0.69, 0.69))]
    pans((0, 0, TOIT - 0.03), L_, 'toit', 'capot-pc', pas=(1, 1))
    z = TOIT + 0.28
    for s in (1, -1):
        for x in (-1.46, -0.34):
            plaque(face((x, s * 0.742, TOIT + 0.06), (-s, 0, 0), (0, 0, 1)), cadre(-0.07, 0.07, 0.0, 0.18, 0.03), 0.022, 'toit', plan='oreille')
            plaque(face((x, s * 0.764, TOIT + 0.16), (-s, 0, 0), (0, 0, 1)), rond(0.028, 10), 0.002, 'ouie', plan='trou-oreille', c=0.0004)
        persiennes(face((-0.90, s * 0.742, TOIT + 0.02), (-s, 0, 0), (0, 0, 1)), -0.30, 0.30, 0.02, 0.19, 4, 'toit', e=0.018, plan='ouie-pc')
    g = face((-0.62, 0.0, z), (1, 0, 0), (0, 1, 0))
    coffre(repere((-0.62, 0.30, z - 0.01)), -0.30, 0.30, -0.26, 0.26, 0.0, 0.20, 'toit', 'toit', plan='clim', pas=(1, 1))
    tourne((-0.62, 0.30, z + 0.185), (0, 0, 1), [(0, 0.0), (0, 0.20), (0.03, 0.20), (0.04, 0.18)], 'charniere', 18, 'ventilo-toit')
    plaque(face((-0.62, 0.30, z + 0.217), (1, 0, 0), (0, 1, 0)), rond(0.18, 18), 0.005, 'ouie', 'helice', plan='helice-toit', local=0, c=0.001)
    tourne((-1.22, -0.30, z - 0.01), (0, 0, 1), [(0, 0.0), (0, 0.27), (0.04, 0.27), (0.06, 0.25), (0.16, 0.25), (0.24, 0.19), (0.27, 0.0)], 'dome', 22, 'radome', (1, 2), lisse=True)
    pave(repere((-0.50, -0.44, z - 0.01)), -0.16, 0.16, -0.14, 0.14, 0.0, 0.24, 'coffre-vert', 'coffre-vert', plan='brouilleur')
    # Tente du poste, roulée en travers à l'arrière sur sa galerie ; ses arceaux contre le flanc.
    zz = TOIT + 0.06
    for y in (-0.78, 0.0, 0.78):
        barre((-1.80, y, zz + 0.05), (-2.86, y, zz + 0.05), 0.020, 'anse', 6, (1, 2))
        for x in (-1.84, -2.82):
            barre((x, y, TOIT - 0.04), (x, y, zz + 0.05), 0.018, 'anse', 5)
    for x, r, n in ((-2.02, 0.15, 'a'), (-2.36, 0.16, 'b'), (-2.68, 0.13, 'c')):
        tourne((x, -0.86, zz + 0.07 + r), (0, 1, 0), [(0, 0.0), (0, r * 0.75), (0.03, r), (0.55, r * 0.95), (0.90, r * 1.04), (1.25, r * 0.94), (1.69, r), (1.72, r * 0.75), (1.72, 0.0)],
               'toile', 14, 'tente-' + n, (2, 3), lisse=True)
        for y in (-0.50, 0.0, 0.50):
            tuyau([(x + r * 1.06 * math.cos(b), y, zz + 0.07 + r + r * 1.06 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 13)], 0.010, 'plastique', 4, plan='sangle')
    # Mât télescopique replié à bâbord, antennes.
    m = np.array((-1.72, 1.02, 1.98))
    for a, b, r in ((0.0, 1.55, 0.045), (1.55, 1.95, 0.036), (1.95, 2.20, 0.026)):
        barre(m + (a, 0, 0), m + (b, 0, 0), r, 'plastique', 9, (1, 2))
    for x in (0.10, 1.40):
        pave(repere(m + (x, 0, 0)), -0.03, 0.03, -0.06, 0.06, -0.12, 0.055, 'charniere', 'charniere', plan='berceau-mat')
    for x, y, h in ((-0.06, 0.84, 2.6), (-0.06, -0.84, 2.2), (-1.68, -0.84, 2.6), (0.78, 0.86, 1.8), (-1.68, 0.84, 1.8)):
        antenne((x, y, TOIT - 0.03), h)


def tole(C, z0, z1, sorte, plan, e=0.018):
    """Bouclier ouvert en haut : tôle debout le long du contour fermé `C`, dehors et dedans, et sa tranche."""
    m = np.mean(C, 0)
    D = m + (np.asarray(C) - m) * (1 - e / 0.4)
    loft([(z0, C), (z1, C)], sorte, None, None, plan=plan, pas=(1, 1))
    NAPPES[-1].q = NAPPES[-1].P
    loft([(z0, D), (z1, D)], sorte, None, None, plan=plan + '-dedans', pas=(1, 1))
    NAPPES[-1].q = NAPPES[-1].P
    inverser(1)
    F = lambda K: np.concatenate([K, K[:1]])
    A = np.stack([F(np.asarray(C, float)), F(D)])
    A = np.concatenate([A, np.full(A.shape[:2] + (1,), z1)], 2)
    nappe(A, A[..., :2] - A[..., :2].reshape(-1, 2).min(0), plan + '-tranche', sorte, (0, 0, 1), (1, 1))


def tourelle():
    """Tourelleau du tireur : bouclier circulaire ouvert, plaque de front fendue, arme de 7,62 sur son affût."""
    tourne(O - (0, 0, 0.03), (0, 0, 1), [(0, 0.0), (0, 0.48), (0.06, 0.48), (0.08, 0.45), (0.08, 0.0)], 'toit', 26, 'embase-tireur', (1, 2))
    with piece(1):
        a = np.linspace(0, 2 * math.pi, 15)[:-1] + 0.224
        C = np.stack([O[0] - 0.02 + 0.44 * np.cos(a), O[1] + 0.44 * np.sin(a)], 1)
        tole(C, O[2] + 0.05, O[2] + 0.22, 'tourelle', 'jupe-tireur')
        tourne(O + (-0.02, 0, 0.05), (0, 0, 1), [(0, 0.0), (0, 0.43), (0.02, 0.43), (0.02, 0.0)], 'ouie', 20, 'fond-tireur', (1, 2))
        # Bouclier : trois quarts du tour, plus haut vers l'avant, échancré pour l'arme.
        b = np.radians(np.linspace(18, 150, 7))
        for s in (1, -1):
            for k, (i, j) in enumerate(zip(b, b[1:])):
                p, q = (O + (-0.02 + 0.45 * math.cos(t), s * 0.45 * math.sin(t), 0.20) for t in (i, j))
                h = [0.42, 0.42, 0.40, 0.36, 0.30, 0.22][k]
                g = [0.42, 0.40, 0.36, 0.30, 0.22, 0.14][k]
                n = np.linalg.norm(q - p)
                f = face(p, q - p, (0, 0, 1))
                D = [(0.0, 0.0), (n, 0.0), (n, g), (0.0, h)]
                for sens in (1, -1):
                    w = f if sens > 0 else (lambda v, f=f: f(np.asarray(v, float) * (-1, 1, -1)))
                    plaque(w, D if sens > 0 else [(-u, v) for u, v in D[::-1]], 0.010, 'tourelle', plan=f'bouclier{k}{sens}{s}', c=0.003, pas=(1, 1))
        for s in (1, -1):                       # joues du front, inclinées
            f = face(O + (0.42, s * 0.10, 0.18), (0, 1, 0), (0.10, 0, 0.40))
            D = [(0.0, 0.0), (0.10, 0.0), (0.12, 0.34), (0.03, 0.36), (0.0, 0.20)]
            D = [(s * u, v) for u, v in (D if s > 0 else D[::-1])]
            for w, E in ((f, D), (lambda v, f=f: f(np.asarray(v, float) * (-1, 1, -1)), [(-u, v) for u, v in D[::-1]])):
                plaque(w, E, 0.012, 'tourelle', plan=f'front-tireur{s}', c=0.003)
        barre(O + (0.20, 0, 0.06), P - (0, 0, 0.05), 0.030, 'charniere', 8)
        tuyau([O + (-0.36, -0.22, 0.20), O + (-0.42, -0.22, 0.34), O + (-0.42, 0.22, 0.34), O + (-0.36, 0.22, 0.20)], 0.013, 'anse', 5, plan='tube-anse')
        for i in range(3):                      # pots fumigènes
            for s in (1, -1):
                galix(O + (0.10 - 0.15 * i, s * 0.47, 0.13), s * (52 + 14 * i), 25)
    with piece(2):
        mitrailleuse(repere(P), '7-62')
    return [(TOURELLE, 2, 0, O), (CANON, 1, 1, P)]


def vcp():
    chassis(); flancs(); avant(); arriere(); toit()
    mobiles = tourelle()
    A = vbci.peintres(3100, '6924 0148')
    noir = NOIR * 1.55
    c = peindre_caisse(CAMO, 3121, details, boue=(0.35, 1.25))
    A.update({'caisse': c, 'toit': c, 'tourelle': c, 'pneu': peindre_pneu(R, RJ, 3122), 'jante': peindre_jante(noir, RJ, 3123, boulons=10, rb=0.185, rm=0.13), 'optique': peindre_optique(0.090),
              'echappement': gris(ROUILLE * 0.55 + NOIR * 0.5, 3124, 3.0), 'classe': peindre_classe, 'fer': gris(ACIER * 0.9, 3125, 2.4), 'manche': gris(np.array((150, 118, 78)) / 255, 3126, 2.5)})
    return A, mobiles


def peindre_classe(q, flou):
    """Pastille verte de la classe de pont."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((58, 128, 92)) / 255, flou)
    _, l = texte('14', 0.075, ppm=900, flou=flou / 2)
    ecrire(t, '14', 0.075, u, v, -l / 2, -0.0375, NOIR, flou=flou / 2)
    t.eclat(0.06 * bruit(q * 30, 3127))
    return t.c

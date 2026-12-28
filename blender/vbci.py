# VBCI VPC, poste de commandement 8 × 8 (E-01) : importé par terrestres.py. Cotes publiques : 7,60 m de long, 2,98 m
# de large, environ 2,25 m à la caisse ; le reste approché (à vérifier).
import griffon
import serval
from camions import des_deux
from griffon import plus, vers
from roulants import *
from serval import tourelleau

R, L, RJ, YR = 0.61, 0.38, 0.30, 1.16           # roue
AX = (2.54, 0.80, -1.00, -2.74)                 # essieux
ZR = R + 0.05
BAS = [(1.12, 0.82), (1.44, 1.38), (1.47, 1.58)]
SECTIONS = [
    (3.80, [(1.00, 1.36), (1.10, 1.42), (1.12, 1.58), (1.03, 1.65), (0.0, 1.66)]),
    (3.14, [(1.06, 0.82), (1.32, 1.38), (1.35, 1.59), (1.21, 1.84), (0.0, 1.86)]),
    (1.70, [*BAS, (1.36, 2.18), (0.0, 2.21)]),
    (-3.64, [*BAS, (1.36, 2.18), (0.0, 2.21)]),
]
CAMO = lambda q: centre_europe(q, 2904, 1.15)
TOIT = 2.21


def flanc(x, z=1.58):
    """Plan du flanc haut (bâbord), u vers l'arrière."""
    return face((x, np.interp(z, [1.58, 2.18], [1.472, 1.362]), z), (-1, 0, 0), (0, -0.11, 0.60))


def details(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    # Plaques de blindage rapportées : joints verticaux, vis ; toit et glacis.
    haut = (a > 1.15) & (z > 1.42)
    for b in np.arange(-3.0, 3.6, 0.66):
        t.trait(np.where(haut, x - b, 9.0), NOIR, 0.006, 0.7)
        for c in (1.50, 1.92):
            for e in (-0.06, 0.06):
                t.pose(np.where(haut, np.hypot(x - b - e, z - c), 9.0) - 0.011, NOIR, 0.55)
    t.trait(np.where(a > 1.0, z - 1.40, 9.0), NOIR, 0.007, 0.75)
    toit = z > 2.17
    for b in (1.62, 0.10, -1.55, -3.05):
        t.trait(np.where(toit, x - b, 9.0), NOIR, 0.006, 0.55)
    for b in np.arange(-3.5, 1.7, 0.21):
        t.pose(np.where(toit, np.hypot(x - b, a - 1.27), 9.0) - 0.010, NOIR, 0.55)
    glacis = (x > 1.75) & (z > 1.60) & (a < 1.18)
    for b in (2.30, 3.06):
        t.trait(np.where(glacis, x - b, 9.0), NOIR, 0.006, 0.6)
    t.trait(np.where(glacis & (x < 3.06), y - 0.06, 9.0), NOIR, 0.006, 0.6)


def flancs():
    M = dict(miroir=True)
    f = flanc(1.66)
    for i in range(8):                          # plaques de blindage
        u = 0.02 + 0.66 * i
        plaque(f, cadre(u, u + 0.63, -0.02 if i else 0.0, 0.58, 0.02), 0.030, 'caisse', plan=f'plaque{i}', c=0.008, pas=(2, 1), **M)
    for u in (0.35, 2.32, 4.98):                # boîtiers des observateurs et leurs verrous
        plaque(plus(f, u, 0.30, 0.028), cadre(-0.14, 0.14, -0.15, 0.13, 0.025), 0.075, 'caisse', plan='boitier', c=0.012, **M)
        plaque(plus(f, u, 0.30, 0.100), cadre(-0.075, 0.075, -0.035, 0.055, 0.01), 0.010, 'plastique', 'vitre', plan='observateur', local=1, creux=(0.012, 0.006), **M)
    for u in (1.30, 3.30, 4.30):
        for s, P in des_deux(plus(f, 0, 0, 0.028), (u - 0.07, 0.46, 0), (u - 0.07, 0.34, 0.03), (u + 0.07, 0.34, 0.03), (u + 0.07, 0.46, 0)):
            tuyau(P, 0.012, 'anse', 5, plan='tube-anse')
    g = face((3.05, 1.352, 1.60), (-1.35, 0.115, 0), (0, -0.13, 0.25))      # flanc du glacis
    plaque(g, [(0.02, 0.0), (0.62, 0.0), (0.62, 0.24), (0.02, 0.17)], 0.022, 'caisse', plan='plaque-nez', c=0.006, **M)
    plaque(g, [(0.66, 0.0), (1.28, 0.0), (1.28, 0.42), (0.66, 0.27)], 0.022, 'caisse', plan='plaque-nez2', c=0.006, **M)
    for s in (1, -1):                           # échappement à tribord, coffres et marches entre les roues
        for x, l in ((1.67, 0.20), (-0.10, 0.22), (-1.87, 0.20)):
            k = face((x, s * 1.30, 1.10), (-s, 0, 0), (0, 0.32 * s, 0.56))
            plaque(k, [(-l * 0.55, -0.24), (l * 0.55, -0.24), (l * 1.25, 0.20), (-l * 1.25, 0.20)], 0.020, 'caisse', plan=f'jupe{x}{s}', c=0.006)
            plaque(plus(k, 0, 0.02, 0.018), rond(0.040, 10), 0.016, 'charniere', plan='ancrage')
    plaque(flanc(2.36), cadre(0.0, 0.52, 0.10, 0.32, 0.02), 0.045, 'caisse', plan='cadre-ouie', c=0.010, miroir=False)
    k = lambda p: flanc(2.36)(np.asarray(p, float) * (-1, 1, 1) + (0.52, 0, 0)) * (1, -1, 1)
    plaque(k, cadre(0.0, 0.52, 0.02, 0.34, 0.02), 0.045, 'echappement', plan='cadre-echap', c=0.010)
    persiennes(plus(k, 0, 0, 0.043), 0.05, 0.47, 0.06, 0.30, 5, 'echappement', e=0.022, plan='ouie-echap')


def glacis():
    """Trappe du pilote et ses épiscopes, grilles du moteur, câble de remorquage, outils, phares sous arceaux."""
    o, h = np.array((1.78, 0.0, 2.195)), np.array((3.70, 0.0, 1.690))
    f = face(o, (0, 1, 0), o - h)
    p = lambda x, y, e=0.0: f((y, -x, e))
    q = lambda K, e, sorte, dessus=None, h0=0.0, **k: plaque(plus(f, 0, 0, h0), [(y, -x) for x, y in K], e, sorte, dessus, **k)
    q([(0.10, 0.28), (0.10, 1.06), (0.30, 1.12), (0.78, 1.02), (0.78, 0.32)], 0.055, 'caisse', plan='trappe-pilote', c=0.016, pas=(1, 1))
    for y in (0.44, 0.70, 0.96):                # épiscopes du pilote
        pave(repere(p(0.94, y)), -0.07, 0.07, -0.10, 0.10, -0.02, 0.085, 'plastique', 'plastique', plan='episcope')
        plaque(vers(p(0.94, y) + (0.071, 0, 0.045), (1, 0)), cadre(-0.075, 0.075, -0.028, 0.028), 0.004, 'plastique', 'vitre', plan='glace-episcope', local=0, c=0.001)
    q([(0.12, -1.10), (0.12, -0.10), (0.98, -0.10), (0.98, -1.00)], 0.030, 'caisse', plan='capot-moteur', c=0.010, pas=(2, 1))
    for x in (0.20, 0.60):
        q([(x, -1.00), (x, -0.20), (x + 0.32, -0.20), (x + 0.32, -0.96)], 0.012, 'caisse', 'grille', h0=0.028, plan='grille-moteur', c=0.004)
    a = [(1.12, -0.90), (1.10, -0.40), (1.14, 0.20), (1.10, 0.80), (1.26, 0.98), (1.44, 0.84), (1.40, 0.10), (1.44, -0.70), (1.30, -0.94), (1.12, -0.90)]
    tuyau([p(x, y, 0.022) for x, y in a], 0.017, 'galva', 6, plan='cable-remorque', pas=(1, 1))
    barre(p(1.62, -0.75, 0.03), p(1.62, 0.55, 0.03), 0.020, 'manche', 6, (1, 2))        # pelle
    q([(1.52, 0.55), (1.52, 0.86), (1.72, 0.86), (1.72, 0.55)], 0.014, 'arme', h0=0.022, plan='pelle')
    poutre(p(1.86, -0.96, 0.03), p(1.86, 0.96, 0.03), 0.05, 0.07, 'caisse', haut=(0, 0, 1), plan='brise-lames')
    for s in (1, -1):
        c = p(1.72, s * 1.00, 0.0)
        pave(repere(c + (0.06, 0, -0.02)), -0.12, 0.10, -0.13, 0.13, 0.0, 0.17, 'caisse', 'caisse', plan='bloc-phare', pas=(1, 1))
        k = vers(c + (0.162, 0, 0.068), (1, 0))
        plaque(plus(k, s * 0.045, 0), rond(0.058, 14), 0.012, 'plastique', 'optique', plan='phare-optique', local=0, c=0.002)
        plaque(plus(k, -s * 0.070, 0.02), rond(0.036, 10), 0.012, 'plastique', 'optique2', plan='phare-optique2', local=0, c=0.002)
        plaque(plus(k, -s * 0.070, -0.050), cadre(-0.035, 0.035, -0.018, 0.018), 0.010, 'plastique', 'feu-orange', plan='clignotant', local=0, c=0.002)
        tuyau([c + (0.02, -0.15, 0.0), c + (0.15, -0.15, 0.17), c + (0.15, 0.15, 0.17), c + (0.02, 0.15, 0.0)], 0.013, 'anse', 5, plan='tube-anse')
        retroviseur(p(0.62, s * 1.12), s, 0.30, 0.17, ((0.02, 0.10, 0.20), (0.0, 0.10, 0.18)))
        manille(np.array((3.52, s * 0.62, 1.12)), (1, 0, -0.1), 0.062)
    n = face((3.485, 0.0, 1.08), (0, 1, 0), (0.64, 0, 0.54))        # dessous de l'étrave
    plaque(n, cadre(-0.80, 0.80, -0.24, 0.28, 0.05), 0.025, 'caisse', plan='etrave', c=0.010, pas=(2, 1))
    immatriculation(plus(vers((3.802, 0.0, 1.51), (1, 0)), 0.0, 0.0), 0.045, 0.22)


def poupe():
    """Rampe et sa porte, coffres d'angle, feux, attelage, jerricans, galerie en surplomb."""
    r = face((-3.645, 0.0, 0.84), (0, -1, 0), (0, 0, 1))
    plaque(r, [(-0.52, 0.02), (0.52, 0.02), (0.78, 0.30), (0.78, 1.24), (-0.78, 1.24), (-0.78, 0.30)], 0.050, 'caisse', plan='rampe', c=0.014, pas=(2, 1))
    plaque(plus(r, 0.16, 0, 0.048), cadre(-0.36, 0.36, 0.14, 1.16, 0.06), 0.024, 'caisse', plan='porte', c=0.008, pas=(1, 1))
    plaque(plus(r, 0.16, 0.92, 0.070), cadre(-0.14, 0.14, -0.08, 0.08, 0.01), 0.022, 'caisse', 'vitre', plan='hublot', local=0, creux=(0.03, 0.014))
    for v in (0.32, 0.96):
        barre(r((0.55, v - 0.07, 0.075)), r((0.55, v + 0.07, 0.075)), 0.028, 'charniere', 8)
    barre(r((-0.12, 0.58, 0.10)), r((0.08, 0.70, 0.10)), 0.018, 'charniere', 7)
    tourne(r((-0.12, 0.58, 0.07)), (-1, 0, 0), [(0, 0.0), (0, 0.045), (0.04, 0.04), (0.045, 0.0)], 'charniere', 10, 'pivot')
    for u in (-0.40, 0.40):
        for e in (-0.05, 0.05):
            barre(r((u + e, 0.12, 0.05)), r((u + e, 0.0, 0.14)), 0.022, 'charniere', 6)
    for s in (1, -1):
        K = [(-s * a, b) for a, b in ((0.84, 0.10), (1.16, 0.10), (1.42, 0.56), (1.44, 0.74), (1.34, 1.30), (0.84, 1.30))]
        plaque(r, K if s < 0 else K[::-1], 0.130, 'caisse', plan=f'angle{s}', c=0.018, pas=(1, 1))
        g = plus(r, 0, 0, 0.128)
        w = [(-s * a, b) for a, b in ((0.90, 0.20), (1.12, 0.20), (1.32, 0.56), (0.90, 0.56))]
        plaque(g, w if s < 0 else w[::-1], 0.016, 'caisse', plan=f'trappe-bas{s}', c=0.005)
        for v, c in ((1.14, 'feu-orange'), (1.05, 'feu-rouge'), (0.96, 'feu-blanc')):
            plaque(plus(g, -s * 1.12, v), cadre(-0.075, 0.075, -0.036, 0.036, 0.01), 0.030, 'plastique', c, plan='bloc-' + c, local=0, c=0.004)
        tuyau([g((-s * 1.24, 0.90, 0.0)), g((-s * 1.24, 0.90, 0.08)), g((-s * 1.22, 1.20, 0.08)), g((-s * 1.22, 1.20, 0.0))], 0.011, 'anse', 5, plan='tube-anse')
        pave(repere(g((-s * 0.98, 0.64, 0.02))), -0.17, 0.0, -0.09, 0.09, 0.0, 0.46, 'coffre-vert', 'coffre-vert', 'coffre-vert', plan='jerrican', pas=(1, 1))
        for v in (0.72, 0.98):
            tuyau([g((-s * 0.87, v, 0.0)), g((-s * 0.87, v, 0.20)), g((-s * 1.09, v, 0.20)), g((-s * 1.09, v, 0.0))], 0.010, 'anse', 4, plan='tube-anse')
        manille(np.array((-3.66, s * 0.66, 0.92)), (-1, 0, 0), 0.062)
    immatriculation(plus(r, -0.22 - 0.30, 1.18, 0.05), 0.045, 0.22)


def chassis():
    coque(SECTIONS, [(x, ZR, 0.735) for x in AX], n=6, sortes=('caisse', 'toit'), bouts=('caisse', 'caisse'), fond=0.70)
    loft([(0.48, rectangle(-3.2, 2.9, -0.42, 0.42)), (0.66, rectangle(-3.4, 3.0, -0.90, 0.90)), (0.96, rectangle(-3.4, 3.1, -0.90, 0.90))], 'passage', None, 'passage', pas=(1, 1))
    P = np.array([[(3.80, y, 1.36) for y in (-1.00, 1.00)], [(3.14, y, 0.82) for y in (-1.06, 1.06)], [(3.04, y, 0.62) for y in (-0.90, 0.90)]])
    nappe(P, [[(y, z) for y in (-1.0, 1.0)] for z in (0.0, 0.85, 1.08)], 'dessous-proue', 'caisse', (1, 0, -1), (1, 1))      # l'étrave se referme dessous
    for x in AX:
        train(x, YR, R, L, RJ, rm=0.12, moyeu=0.08)
        for s in (1, -1):
            barre((x + 0.18, s * 0.80, 0.52), (x + 0.10, s * 0.84, 1.10), 0.052, 'essieu', 8)
    flancs(); glacis(); poupe()


def toit():
    """Trappes, épiscopes du chef, station satellite, coffres, auvent roulé, galerie, cinq antennes."""
    f = face((0, 0, TOIT - 0.012), (1, 0, 0), (0, 1, 0))
    for x, y in ((-0.62, 0.62), (-0.62, -0.62)):
        plaque(f, cadre(x - 0.36, x + 0.36, y - 0.32, y + 0.32, 0.10), 0.060, 'toit', plan='trappe', c=0.016)
        for e in (-0.18, 0.18):
            barre(f((x + e - 0.06, y + 0.31 * np.sign(y), 0.065)), f((x + e + 0.06, y + 0.31 * np.sign(y), 0.065)), 0.022, 'charniere', 6)
        anse(f((x - 0.08, y, 0.06)), f((x + 0.08, y, 0.06)), 0.035, (0, 0, 1))
        for a in (-0.26, 0.0, 0.26):            # épiscopes devant chaque trappe
            pave(repere((x + 0.47, y + a, TOIT - 0.03)), -0.06, 0.06, -0.09, 0.09, 0.0, 0.10, 'plastique', 'plastique', plan='episcope-toit')
            plaque(vers((x + 0.531, y + a, TOIT + 0.03), (1, 0)), cadre(-0.07, 0.07, -0.028, 0.028), 0.004, 'plastique', 'vitre', plan='glace-toit', local=0, c=0.001)
    o = np.array((-1.75, 0.55, TOIT - 0.02))    # antenne satellite plate sur sa tourelle, sous radôme
    tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.36), (0.05, 0.36), (0.07, 0.31), (0.22, 0.31), (0.31, 0.24), (0.35, 0.0)], 'dome', 24, 'radome', (1, 2), lisse=True)
    for k, (x, y, a, b, h) in enumerate(((-1.75, -0.62, 0.52, 0.40, 0.30), (-2.62, 0.62, 0.28, 0.46, 0.24))):       # groupe électrogène, coffre
        pave(repere((x, y, TOIT - 0.02)), -a, a, -b, b, 0.0, h, 'toit', 'toit', plan=f'coffre-toit{k}', pas=(1, 1))
        for s in (1, -1):
            persiennes(face((x, y + s * (b + 0.002), TOIT), (-s, 0, 0), (0, 0, 1)), -a * 0.7, a * 0.7, 0.03, h - 0.07, 4, 'toit', e=0.016, plan=f'ouie-coffre{k}')
    z = TOIT + 0.12                             # galerie qui déborde à l'arrière, auvent roulé dessus
    for y in (-1.20, -0.40, 0.40, 1.20):
        barre((-3.05, y, z), (-4.02, y, z + 0.05), 0.022, 'anse', 6, (1, 2))
        barre((-3.10, y, TOIT - 0.03), (-3.10, y, z), 0.020, 'anse', 5)
    for x in (-3.05, -3.54, -4.02):
        barre((x, -1.22, z + 0.05 * (-3.05 - x)), (x, 1.22, z + 0.05 * (-3.05 - x)), 0.022, 'anse', 6, (1, 2))
    for x, r_ in ((-3.72, 0.13), (-3.36, 0.11)):
        tourne((x, -1.12, z + 0.05 + r_), (0, 1, 0), [(0, 0.0), (0, r_ * 0.8), (0.03, r_), (0.70, r_ * 0.96), (1.12, r_ * 1.02), (1.55, r_ * 0.97), (2.21, r_), (2.24, r_ * 0.8), (2.24, 0.0)],
               'toile', 14, 'auvent', (3, 3), lisse=True)
        for y in (-0.75, 0.0, 0.75):
            tuyau([(x + r_ * 1.05 * math.cos(b), y, z + 0.05 + r_ + r_ * 1.05 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 13)], 0.010, 'plastique', 4, plan='sangle')
    for x, y, h in ((-2.96, 1.24, 2.7), (-2.96, -1.24, 2.7), (-1.05, 1.26, 1.9), (-1.05, -1.26, 1.9), (0.02, 1.26, 1.3)):
        antenne((x, y, TOIT - 0.04), h)
    pave(repere((0.10, -1.14, TOIT - 0.03)), -0.16, 0.16, -0.12, 0.12, 0, 0.24, 'coffre-vert', 'coffre-vert', plan='brouilleur')


def peindre_toile(q, flou):
    t = Toile(len(q), np.array((104, 104, 78)) / 255, flou)
    t.eclat(0.22 * bruit(q * (14, 1.6, 14), 2921) + 0.06 * bruit(q * 45, 2922))
    return t.c


def peintres(graine, numero):
    P = serval.peintres(graine, numero)
    c = peindre_caisse(CAMO, 2911, details, boue=(0.4, 1.4))
    v = lambda k, i, f=2.0: gris(VERT_CE * k, 2912 + i, f)
    P.update({'caisse': c, 'toit': c, 'pneu': peindre_pneu(R, RJ, 2951), 'jante': peindre_jante(VERT_CE * 0.95, RJ, 2952, boulons=12, rb=0.175, rm=0.12), 'anse': v(0.62, 0),
              'charniere': v(0.78, 1), 'grille': v(0.55, 2, 3.0), 'tube-galix': v(0.5, 3), 'optique': peindre_optique(0.058), 'optique2': peindre_optique(0.036),
              'echappement': gris(ROUILLE * 0.75 + VERT_CE * 0.15, 2920, 3.0), 'toile': peindre_toile, 'sac-toile': griffon.peindre_sac,
              'dome': gris(np.array((150, 150, 124)) / 255, 2923, 1.6)})
    return P


def vbci_vpc():
    chassis(); toit()
    return peintres(2900, '6194 0127'), tourelleau((0.92, 0.0, TOIT))

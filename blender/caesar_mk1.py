# CAESAR Mk I (E-01) : importé par terrestres.py. Camion 6 × 6 à capot, cabine blindée boulonnée, canon de 155 mm de
# 52 calibres couché vers l'avant au-dessus du toit, bêche relevée. Cotes publiques : environ 10 m de long, 2,55 m de
# large ; le reste relevé sur des photographies (à vérifier).
import caesar
from camions import des_deux
from griffon import plus, vers
from roulants import *
from vbci_vci import coffre, pans

R, L, RJ = 0.655, 0.40, 0.295                   # roue
AV, AR, YR = 3.18, (-0.92, -2.30), 1.03
ZR = R + 0.05
TOIT = 2.66
CAB = [(1.02, 1.06), (1.23, 1.26), (1.24, 1.66), (1.12, 2.63), (0.0, TOIT)]
SECTIONS = [
    (3.02, [(1.02, 1.06), (1.21, 1.26), (1.21, 1.66), (1.13, 2.01), (0.0, 2.02)]),
    (2.75, CAB), (0.90, CAB),
]
CAPOT = [
    (2.98, [(1.14, 1.24), (1.15, 1.62), (1.12, 1.88), (0.94, 2.00), (0.0, 2.03)]),
    (3.50, [(1.05, 1.24), (1.07, 1.60), (1.04, 1.85), (0.89, 1.965), (0.0, 1.99)]),
    (4.00, [(0.93, 1.22), (0.95, 1.56), (0.93, 1.78), (0.81, 1.895), (0.0, 1.92)]),
    (4.21, [(0.88, 1.18), (0.90, 1.50), (0.88, 1.69), (0.77, 1.80), (0.0, 1.825)]),
    (4.33, [(0.84, 1.14), (0.86, 1.44), (0.83, 1.59), (0.74, 1.68), (0.0, 1.70)]),
    (4.37, [(0.79, 1.14), (0.80, 1.42), (0.78, 1.55), (0.70, 1.61), (0.0, 1.625)]),
]
CAMO = lambda q: centre_europe(q, 3312, 1.25)
SITE = math.radians(5.0)                        # le canon en route
O = np.array((-2.72, 0.0, 1.46))                # sellette
TOURILLON = np.array((-2.72, 0.0, 2.50))
SABLE = np.array((190, 184, 160)) / 255
NOM = 'WAGRAM'                                  # nom de baptême, peint sur le tube


def au_canon(w):
    """Repère du canon en route : origine au tourillon, +X vers la bouche."""
    c, s = math.cos(SITE), math.sin(SITE)
    return np.asarray(w, float) @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) + TOURILLON


def flanc(x):
    """Plan du flanc haut de la cabine (bâbord), u vers l'arrière, v depuis la ceinture."""
    return face((x, 1.242, 1.66), (-1, 0, 0), (0, -0.12, 0.97))


def details(t, q, flou):
    x, y, z = q.T
    a = np.abs(y)
    cab = (x > 0.90) & (x < 2.74)
    cote = cab & (a > 1.09) & (z > 1.36)
    # Goujons du blindage de la cabine, joints des plaques.
    for b in np.arange(1.00, 2.75, 0.17):
        for c in (1.70, 2.56):
            t.pose(np.where(cote, np.hypot(x - b, z - c), 9.0) - 0.011, NOIR, 0.6)
    toit = cab & (z > 2.62)
    for b in np.arange(1.00, 2.75, 0.17):
        t.pose(np.where(toit, np.hypot(x - b, a - 1.04), 9.0) - 0.011, NOIR, 0.6)
    t.trait(np.where(toit, x - 1.70, 9.0), NOIR, 0.005, 0.5)
    g = np.array((62, 74, 80)) / 255
    t.pose(np.where(cote, poly(x, z, [(2.60, 2.10), (2.16, 2.10), (2.16, 2.54), (2.54, 2.54)]), 9.0), g)
    # Marque du canon sur le second caisson : deux tubes croisés et le nom du système.
    for s in (1, -1):
        u = -(x - 0.23) * s
        ici = (y * s > 1.20) & (z > 1.5) & (z < 2.1) & (np.abs(x - 0.23) < 0.45)
        for k in (1, -1):
            d = np.abs((u - k * (z - 1.88) * 0.55) * 0.876)
            t.pose(np.where(ici & (np.abs(z - 1.88) < 0.10), d, 9.0) - 0.008, SABLE, 0.6)
        _, l = texte('CAESAR', 0.075, ppm=600, flou=flou)
        ecrire(t, 'CAESAR', 0.075, u, z, -l / 2, 1.665, SABLE, ou=ici, force=0.65, flou=flou)


def peindre_tube(q, flou):
    """Tube : camouflage en travers, nom de baptême des deux côtés, suie vers la bouche."""
    x, y, z = q.T
    t = Toile(len(q), (0, 0, 0), flou)
    t.c = CAMO(q).astype(np.float32)
    axe = TOURILLON[2] + (x - TOURILLON[0]) * math.tan(SITE)
    for s in (1, -1):
        u = -(x - 1.75) * s
        _, l = texte(NOM, 0.11, ppm=500, flou=flou)
        ecrire(t, NOM, 0.11, u, z - axe, -l / 2, -0.055, np.array((206, 204, 188)) / 255, ou=y * s > 0.02, force=0.85, flou=flou)
    patine(t, q, 3314, (0.9, 0.9, 0.35), 1.0)
    t.eclat(-0.35 * np.clip((x - 3.9) / 0.7, 0, 1) + 0.04 * bruit(q * 30, 3315))
    return t.c


def peindre_bache(q, flou):
    """Bâche camouflée, plissée : ombres au creux, poussière sur les plis."""
    t = Toile(len(q), (0, 0, 0), flou)
    t.c = (CAMO(q * 1.4 + 5) * 0.80).astype(np.float32)
    k = bruit(q * (5.0, 9.0, 9.0), 3316) + 0.5 * bruit(q * (14.0, 20.0, 20.0), 3317)
    t.eclat(0.24 * k + 0.05 * bruit(q * 60, 3318))
    for b in (0.35, -0.15, -0.65):
        t.pose(np.abs(q[:, 0] - b) - 0.018, VERT_CE * 0.55, 0.95)
    return t.c


def pastille_19(q, flou):
    """Pastille verte de la classe de pont."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((66, 128, 62)) / 255, flou)
    _, l = texte('19', 0.105, ppm=900, flou=flou / 2)
    ecrire(t, '19', 0.105, u, v, -l / 2, -0.0525, NOIR, flou=flou / 2)
    t.eclat(0.06 * bruit(q * 30, 3319))
    return t.c


# ---------------------------------------------------------------------------
# Cabine et capot.


def cabine():
    n = len(NAPPES)
    coque(SECTIONS, [(AV, ZR, 0.78)], n=10, sortes=('caisse', 'toit'), bouts=(None, 'caisse'), fond=0.60, plan='cabine', entier=True)
    x0, C = SECTIONS[0]
    for k in NAPPES[n:]:                        # la caisse s'arrête au tablier ; le passage de roue continue sous le capot
        garde = k.P[:, 0, 0] < x0 + 0.001
        if nappes.SORTES[k.sorte] != 'passage':
            k.P, k.uv, k.q, k.sens = (a[garde] if len(a) == len(garde) and a.ndim > 1 else a for a in (k.P, k.uv, k.q, k.sens))
    A = np.array([[(x0, s * y, z) for s in (1, -1)] for y, z in C])
    nappe(A, A[..., 1:], 'tablier', 'caisse', (1, 0, 0), (1, 1))
    pave(repere(), 0.98, 2.60, -0.60, 0.60, 0.92, 1.10, 'passage', 'passage', 'passage', plan='sous-cabine', pas=(1, 1))
    M = dict(miroir=True)
    f = flanc(2.75)
    d = lambda h: plus(f, 0, 0, h)
    C = [(0.34, -0.36), (1.02, -0.36), (1.02, 0.90), (0.20, 0.90), (0.10, 0.62), (0.10, -0.10)]
    plaque(d(-0.002), C, 0.036, 'caisse', plan='porte', c=0.010, pas=(2, 1), **M)
    plaque(d(0.032), [(0.20, 0.42), (0.62, 0.42), (0.62, 0.84), (0.27, 0.84), (0.20, 0.68)], 0.036, 'caisse', 'vitre', plan='vitre-porte', local=1, creux=(0.042, 0.022), **M)
    for u, v in ((0.16, 0.34), (0.44, 0.34), (0.70, 0.34), (0.94, 0.34), (0.70, 0.60), (0.70, 0.84), (0.94, 0.84), (0.94, 0.60), (0.94, 0.06), (0.94, -0.28), (0.40, -0.28)):
        plaque(d(0.033), rond(0.016, 6, u, v), 0.010, 'charniere', plan='boulon', c=0.003, **M)
    for v in (-0.18, 0.24, 0.74):
        for s, (a, b) in des_deux(d(0.03), (1.045, v - 0.06, 0), (1.045, v + 0.06, 0)):
            barre(a, b, 0.024, 'charniere', 7)
    for s, (a, b) in des_deux(d(0.034), (0.30, 0.10, 0), (0.48, 0.14, 0)):
        anse(a, b, 0.045, (0, s, 0), 0.012)
    # Panneau arrière boulonné, échelle et mains courantes.
    plaque(d(-0.002), cadre(1.10, 1.80, -0.34, 0.92, 0.03), 0.026, 'caisse', plan='panneau-ar', c=0.008, pas=(2, 1), **M)
    for s in (1, -1):
        k = lambda p, s=s: f(np.asarray(p, float)) * (1, s, 1)
        for u in (1.20, 1.46):
            tuyau([k((u, -0.42, 0.03)), k((u, -0.42, 0.14)), k((u, 0.86, 0.14)), k((u, 0.94, 0.09)), k((u, 0.94, 0.02))], 0.017, 'charniere', 6, plan='tube-echelle')
        for v in (-0.30, 0.0, 0.30, 0.60):
            barre(k((1.20, v, 0.14)), k((1.46, v, 0.14)), 0.014, 'charniere', 5)
        anse(k((1.68, -0.20, 0.02)), k((1.68, 0.76, 0.02)), 0.10, (0, s, 0), 0.015)
        # Marches sous la porte, coffre à batteries, crochet, répétiteur.
        for z in (0.52, 0.80):
            pave(repere((2.02, s * 1.06, z)), -0.21, 0.21, -0.13, 0.13, -0.018, 0.018, 'plastique', 'antiderapant', 'plastique', plan='marche')
        for x in (1.83, 2.21):
            barre((x, s * 1.12, 0.50), (x, s * 1.08, 1.08), 0.016, 'plastique', 5)
        plaque(face((1.86, s * 1.238, 1.36), (-s, 0, 0), (0, 0, 1)), cadre(-0.05, 0.05, -0.022, 0.022), 0.014, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)
        tuyau([(1.02, s * 1.20, 1.18), (1.02, s * 1.27, 1.16), (1.02, s * 1.29, 1.09), (1.02, s * 1.24, 1.04), (1.02, s * 1.20, 1.08)], 0.016, 'charniere', 6, plan='crochet-cab')
        # Rétroviseurs : potence tubulaire, un grand et un grand-angle.
        o = np.array((2.62, s * 1.15, 2.40))
        tuyau([o, o + (0.12, s * 0.20, 0.03), o + (0.12, s * 0.30, -0.02), o + (0.12, s * 0.30, -0.52), o + (0.04, s * 0.12, -0.56), o + (0, 0.02 * s, -0.50)], 0.014, 'plastique', 5, plan='tube-plastique')
        retroviseur(o + (0.10, s * 0.24, -0.10), s, 0.40, 0.20, ((0.05, 0.0, -0.06),))
        retroviseur(o + (0.08, s * 0.08, -0.10), s, 0.20, 0.15, ((0.05, 0.0, 0.0),))
    # Face arrière : panneau, grille, feux de travail.
    r = face((0.895, 0.0, 1.50), (0, -1, 0), (0, 0, 1))
    plaque(r, cadre(-0.86, 0.86, -0.10, 1.04, 0.06), 0.024, 'caisse', plan='dos', c=0.010, pas=(2, 1))
    persiennes(plus(r, 0, 0, 0.022), -0.42, 0.42, 0.62, 0.92, 6, 'caisse', e=0.022, plan='grille-dos')
    # Toit : deux trappes, feux de gabarit, antennes.
    t = face((0, 0, TOIT - 0.012), (1, 0, 0), (0, 1, 0))
    for y in (0.46, -0.52):
        plaque(t, cadre(1.90, 2.44, y - 0.27, y + 0.27, 0.08), 0.045, 'toit', plan='trappe-toit', c=0.012)
        anse(t((2.10, y, 0.045)), t((2.24, y, 0.045)), 0.035, (0, 0, 1))
        for e in (-0.14, 0.14):
            barre(t((1.89, y + e - 0.05, 0.035)), t((1.89, y + e + 0.05, 0.035)), 0.020, 'charniere', 6)
    for y in (-0.92, 0.0, 0.92):
        pave(repere((2.66, y, TOIT - 0.02)), -0.05, 0.05, -0.08, 0.08, 0.0, 0.055, 'plastique', 'plastique', plan='feu-toit')
        plaque(vers((2.711, y, TOIT + 0.008), (1, 0)), cadre(-0.06, 0.06, -0.017, 0.017), 0.004, 'plastique', 'feu-blanc', plan='veilleuse', local=0, c=0.001)
    antenne((1.00, 1.02, 2.62), 2.4)
    antenne((1.00, -1.02, 2.62), 1.6)


def pare_brise():
    """Cadre plat boulonné, deux glaces épaisses, essuie-glaces."""
    o, h = np.array((3.022, 0.0, 2.02)), np.array((2.752, 0.0, 2.655))
    l = float(np.linalg.norm(h - o))
    f = face(o, (0, 1, 0), h - o)
    plaque(f, [(-1.10, 0.01), (1.10, 0.01), (1.095, l - 0.01), (-1.095, l - 0.01)], 0.034, 'caisse', plan='baie', c=0.010, pas=(2, 1))
    for u0, u1 in ((-1.00, -0.24), (-0.10, 1.00)):
        plaque(plus(f, 0, 0, 0.032), [(u0, 0.11), (u1, 0.11), (u1, l - 0.11), (u0, l - 0.11)], 0.022, 'plastique', 'vitre', plan=f'glace{u0}', local=0, creux=(0.030, 0.016), pas=(2, 1))
        for a, b in ((u0 + 0.12, u0 + 0.34), (u1 - 0.42, u1 - 0.14)) if u1 > 0 else ((u0 + 0.22, u0 + 0.50),):
            barre(f((a, 0.06, 0.05)), f((b, 0.20, 0.062)), 0.011, 'plastique', 5)
            barre(f((b - 0.20, 0.16, 0.060)), f((b + 0.14, 0.25, 0.060)), 0.011, 'plastique', 4)
    for u in (-1.05, -0.88, -0.70, -0.52, -0.34, -0.17, 0.02, 0.22, 0.42, 0.62, 0.82, 1.05):
        for v in (0.05, l - 0.05):
            plaque(plus(f, u, v, 0.033), rond(0.016, 6), 0.010, 'charniere', plan='boulon', c=0.003)
    for v in (0.22, 0.36, 0.50):
        for u in (-1.05, -0.17, 1.05):
            plaque(plus(f, u, v, 0.033), rond(0.016, 6), 0.010, 'charniere', plan='boulon', c=0.003)


def capot():
    """Capot plongeant aux arêtes rondes, calandre boulonnée à deux colonnes de fentes, ailes, pare-chocs droit."""
    coque(CAPOT, sortes=('caisse', 'toit'), bouts=('caisse', None), plan='capot', pas=(1, 1), entier=True, deux=True)
    f = vers((4.374, 0.0, 1.17), (1, 0))
    plaque(f, [(-0.72, 0.0), (0.72, 0.0), (0.735, 0.24), (0.70, 0.41), (-0.70, 0.41), (-0.735, 0.24)], 0.026, 'caisse', plan='calandre', c=0.010, pas=(1, 1))
    for s in (1, -1):
        for i in range(5):
            plaque(plus(f, s * 0.29, 0.055 + 0.075 * i, 0.027), cadre(-0.21, 0.21, -0.021, 0.021, 0.008), 0.008, 'caisse', 'ouie', plan='fente', c=0.002, creux=(0.007, 0.007))
        for v in (0.04, 0.20, 0.37):
            for u in (0.62, 0.04):
                plaque(plus(f, s * u, v, 0.025), rond(0.015, 6), 0.008, 'charniere', plan='boulon', c=0.003)
        # Flanc du capot : prise d'air grillagée, attaches.
        k = face((3.26, s * 1.115, 1.56), (-s, 0.155, 0), (0, 0, 1))
        plaque(k, cadre(-0.10, 0.10, -0.16, 0.18, 0.02), 0.040, 'plastique', 'grille', plan='prise-air', creux=(0.016, 0.012), c=0.006)
        k = face((3.72, s * 1.022, 1.60), (-s, 0.23, 0), (0, 0, 1))
        plaque(k, cadre(-0.10, 0.10, -0.018, 0.018, 0.006), 0.022, 'plastique', plan='attache-capot')
        # Aile : tablette noire au ras du capot, arc épais autour du pneu.
        C = [(2.98, 0.70), (4.26, 0.70), (4.30, 1.06), (4.10, 1.225), (2.98, 1.235)]
        m = lambda K, s=s: [(x, s * y) for x, y in (K if s > 0 else K[::-1])]
        pans((0, 0, 0), [(1.26, m(C)), (1.38, m(C)), (1.42, m([(2.98, 0.70), (4.20, 0.70), (4.24, 1.03), (4.06, 1.18), (2.98, 1.19)]))], 'aile', f'tablette{s}', pas=(1, 1))
    aile(AV, ZR, 0.78, 1.20, 6, 172, l=0.08, e=0.06, sorte='aile', plan='aile-av', n=12)
    pare_chocs()


def pare_chocs():
    B = lambda y0, y1, c: [(4.18, y0), (4.56 - c * (y0 < -1), y0), (4.56 - c * (y1 > 1), y1), (4.18, y1)]
    for y0, y1, sorte in ((-1.25, -0.42, 'plastique'), (-0.42, 0.72, 'caisse'), (0.72, 1.25, 'plastique')):
        pans((0, 0, 0), [(0.80, B(y0, y1, 0.10)), (0.84, B(y0, y1, 0.08)), (1.10, B(y0, y1, 0.08)), (1.13, [(x - 0.03 * (x > 4.3), y) for x, y in B(y0, y1, 0.08)])], sorte, f'pare-chocs{y0}', pas=(1, 1))
    f = vers((4.562, 0.0, 0.97), (1, 0))
    immatriculation(plus(f, 0.32, 0.0, 0.0), 0.055, 0.27)
    plaque(plus(f, -0.52, 0.0), rond(0.105, 20), 0.006, 'pastille-19', plan='pastille-19', local=0, c=0.001)
    for s in (1, -1):
        g = vers((4.535, s * 0.985, 0.97), (1, 0.075 * s))
        tourne(g((-0.16 * s, 0, -0.03)), g((0, 0, 1)) - g((0, 0, 0)), [(0, 0.0), (0, 0.098), (0.045, 0.098), (0.052, 0.086), (0.040, 0.080), (0.040, 0.0)], 'plastique', 16, 'bol-phare')
        plaque(plus(g, -0.16 * s, 0, 0.012), rond(0.082, 16), 0.004, 'plastique', 'optique', plan='phare-optique', local=0, c=0.0008)
        plaque(plus(g, 0.02 * s, 0, 0.004), cadre(-0.060, 0.060, -0.055, 0.055, 0.01), 0.020, 'plastique', 'feu-orange', plan='clignotant', local=0, c=0.004)
        plaque(plus(g, 0.14 * s, 0, 0.004), cadre(-0.045, 0.045, -0.055, 0.055, 0.01), 0.018, 'plastique', 'feu-blanc', plan='position', local=0, c=0.004)
        for v in (-0.12, 0.12):                 # garde-phare
            tuyau([g((-0.28 * s, v, 0.0)), g((-0.27 * s, v, 0.06)), g((0.19 * s, v, 0.06)), g((0.20 * s, v, 0.0))], 0.011, 'plastique', 5, plan='tube-plastique')
        manille(np.array((4.50, s * 0.44, 0.76)), (1, 0, 0), 0.062)
        pave(repere((4.40, s * 0.44, 0.76)), -0.14, 0.12, -0.05, 0.05, -0.05, 0.06, 'plastique', 'plastique', 'plastique', plan='chape-av')
        barre((4.42, s * 0.98, 1.12), (4.42, s * 0.98, 1.56), 0.007, 'charniere', 5)      # jalon de gabarit
        tourne((4.42, s * 0.98, 1.12), (0, 0, 1), [(0, 0.0), (0, 0.026), (0.16, 0.018), (0.17, 0.0)], 'charniere', 8, 'pied-jalon')
        pave(repere((4.36, s * 0.98, 0.66)), -0.14, 0.14, -0.20, 0.20, -0.015, 0.015, 'plastique', 'antiderapant', 'plastique', plan='marche-av')
        for e in (-0.18, 0.18):
            barre((4.36, s * 0.98 + e, 0.66), (4.36, s * 0.98 + e, 0.84), 0.013, 'plastique', 5)
    pave(repere(), 4.02, 4.36, -0.46, 0.46, 0.58, 0.82, 'passage', 'passage', 'passage', plan='sabot')


# ---------------------------------------------------------------------------
# Châssis, plateforme de tir, bêche.


def chassis():
    for s in (1, -1):
        pave(repere(), -3.40, 4.30, s * 0.42 - 0.045, s * 0.42 + 0.045, 0.93, 1.22, 'chassis', 'chassis', 'chassis', plan='longeron', pas=(1, 1))
    for x in (-3.30, -1.62, -0.10, 0.80, 2.2):
        pave(repere(), x - 0.06, x + 0.06, -0.38, 0.38, 0.95, 1.18, 'chassis', 'chassis', 'chassis', plan='traverse')
    pave(repere(), 2.4, 4.1, -0.34, 0.34, 0.70, 1.05, 'passage', 'passage', 'passage', plan='moteur', pas=(1, 1))
    barre((AR[1], 0, 0.72), (2.6, 0, 0.80), 0.05, 'essieu', 8, (0, 2))
    for x in (AV, *AR):
        train(x, YR, R, L, RJ, rm=0.13, moyeu=0.09, creux=0.05 if x > 0 else 0.10)
        tourne((x, -0.18, R), (0, 1, 0), [(0, 0.0), (0, 0.12), (0.10, 0.21), (0.26, 0.21), (0.36, 0.12), (0.36, 0.0)], 'essieu', 10, 'carter')
    for s in (1, -1):
        m = sum(AR) / 2
        tuyau([(m + u, s * 0.56, 0.74 + 0.22 * (1 - (abs(u) / 0.75) ** 2)) for u in (-0.75, -0.4, 0, 0.4, 0.75)], 0.055, 'essieu', 6, plan='lames')
        tuyau([(AV + u, s * 0.52, 0.84 + 0.14 * (abs(u) / 0.62) ** 2) for u in (-0.62, -0.3, 0, 0.3, 0.62)], 0.045, 'essieu', 6, plan='lames')
        # Réservoir cylindrique noir et ses sangles, bouteilles d'air, bavettes.
        tourne((0.12, s * 0.86, 0.86), (1, 0, 0), [(0, 0.0), (0, 0.24), (0.04, 0.30), (0.98, 0.30), (1.02, 0.24), (1.02, 0.0)], 'plastique', 20, 'reservoir', (1, 2), lisse=True)
        for x in (0.34, 0.92):
            tuyau([(x, s * 0.86 + 0.312 * math.cos(b), 0.86 + 0.312 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 17)], 0.016, 'charniere', 4, plan='sangle-fer')
        tourne((0.30, s * 1.02, 1.10), (0, 0, 1), [(0, 0.0), (0, 0.055), (0.07, 0.055), (0.08, 0.0)], 'charniere', 10, 'bouchon')
        tourne((1.28, s * 0.86, 0.82), (1, 0, 0), [(0, 0.0), (0.03, 0.11), (0.38, 0.11), (0.41, 0.0)], 'plastique', 12, 'bouteille', (1, 2), lisse=True)
        r = R + 0.10
        for x, a0, a1 in ((AR[0], 6, 150), (AR[1], 30, 176)):
            A = [np.array([(x + k * math.cos(b), s * y, ZR + k * math.sin(b)) for y, k in ((0.80, r), (1.21, r), (1.24, r - 0.03), (1.24, r - 0.08), (1.215, r - 0.03), (0.80, r - 0.02), (0.80, r))])
                 for b in np.radians(np.linspace(a0, a1, 11))]
            peau(A, 'garde-boue', 'aile', (2, 3))
        b = face((AR[1] - 0.78, s * YR, 0.92), (0, -1, 0), (0.10, 0, 1))
        for e in (1, -1):
            plaque(lambda p, e=e: b(np.asarray(p, float) * (e, 1, e)), cadre(-0.21, 0.21, -0.56, 0.0), 0.012, 'plastique', plan='bavette', pas=(2, 1))


def plateforme():
    """Caissons à munitions, passerelle repliée devant les pneus, coffres arrière, bâche, support de route du tube."""
    pave(repere(), -3.36, 0.84, -0.78, 0.78, 1.22, O[2], 'caisse', 'antiderapant', 'passage', plan='faux-chassis', pas=(1, 1))
    for s in (1, -1):
        y0, y1 = sorted((s * 0.70, s * 1.205))
        coffre(repere(), -1.42, 0.78, y0, y1, 1.56, 2.06, 'caisse', 'caisse', 'passage', plan=f'munitions{s}', pas=(1, 1))
        f = face((-0.32, s * 1.207, 1.56), (-s, 0, 0), (0, 0, 1))
        for u in (-0.55, 0.55):
            plaque(plus(f, u, 0), cadre(-0.53, 0.53, 0.015, 0.485, 0.05), 0.030, 'caisse', plan=f'panneau-mun{s}{u}', c=0.018, pas=(2, 1))
            for w in (-0.40, 0.40):
                plaque(plus(f, u + w, 0.07, 0.028), cadre(-0.03, 0.03, -0.04, 0.04), 0.014, 'charniere', plan='verrou')
                barre(f((u + w - 0.07, 0.49, 0.026)), f((u + w + 0.07, 0.49, 0.026)), 0.017, 'charniere', 6)
        g = face((-1.423, s * 0.95, 1.81), (0, -1, 0), (0, 0, 1))       # râtelier d'obus, vu de l'arrière
        plaque(g, cadre(-0.21, 0.21, -0.22, 0.22, 0.02), 0.012, 'caisse', 'ouie', plan='ratelier', creux=(0.018, 0.010))
        for u in (-0.10, 0.10):
            for v in (-0.12, 0.05):
                tourne(g((u, v, 0.0)), (-1, 0, 0), [(0, 0.0), (0, 0.072), (0.05, 0.068), (0.05, 0.0)], 'obus', 12, 'culot')
        # Passerelle des servants, relevée à la verticale entre ses deux montants.
        k = face((-1.02, s * 1.225, 1.20), (-s, 0, 0), (0, 0, 1))
        plaque(k, cadre(-0.90, 0.90, 0.0, 0.33, 0.01), 0.036, 'caisse', plan=f'passerelle{s}', c=0.008, pas=(1, 1), creux=(0.030, 0.020))
        for u in (-0.92, 0.92):
            poutre(k((u, -0.16, 0.024)), k((u, 0.35, 0.024)), 0.07, 0.05, 'brun', haut=(0, s, 0), plan='montant')
        barre(k((-0.60, 0.13, 0.05)), k((-0.02, 0.09, 0.05)), 0.018, 'charniere', 6)
        barre(k((0.02, 0.09, 0.05)), k((0.62, 0.13, 0.05)), 0.018, 'charniere', 6)
        # Coffres arrière, tablier, feux.
        coffre(repere(), -3.36, -1.96, *sorted((s * 0.72, s * 1.20)), 1.42, 1.60, 'caisse', 'antiderapant', 'passage', plan='coffre-ar', pas=(1, 1))
        h = face((-2.66, s * 1.202, 1.51), (-s, 0, 0), (0, 0, 1))
        plaque(h, cadre(-0.64, 0.64, -0.075, 0.075, 0.02), 0.014, 'caisse', plan='porte-ar-coffre', pas=(2, 1), c=0.005)
        plaque(plus(h, 0.0, -0.13), cadre(-0.045, 0.045, -0.022, 0.022), 0.012, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)
        pave(repere(), -3.46, -3.34, *sorted((s * 0.72, s * 1.22)), 0.98, 1.44, 'aile', 'aile', 'aile', plan='traverse-ar')
        t = face((-3.462, s * 0.97, 1.14), (0, -1, 0), (0, 0, 1))
        for i, c in enumerate(('feu-rouge', 'feu-rouge', 'feu-orange')):
            plaque(plus(t, (0.10 * i - 0.10) * -s, -0.04), cadre(-0.042, 0.042, -0.050, 0.050, 0.01), 0.028, 'plastique', c, plan='bloc-' + c, local=0, c=0.004)
        # Siège du servant, replié.
        pave(repere((-3.12, s * 0.97, 1.60)), -0.16, 0.16, -0.17, 0.17, 0.06, 0.13, 'plastique', 'plastique', 'plastique', plan='assise')
    # Bâche sanglée entre les caissons.
    X, Y = np.linspace(0.72, -1.20, 11), np.linspace(-1.0, 1.0, 11)
    A = np.array([[(x, 0.68 * y, 1.48 + 0.72 * (1 - abs(y) ** 2.6) * (1 - abs((x + 0.24) / 0.97) ** 4)) for y in Y] for x in X])
    k = 1 - np.maximum(np.abs(np.linspace(-1, 1, 11))[:, None], np.abs(Y)[None]) ** 4
    B = A.reshape(-1, 3)
    A[..., 2] += ((0.10 * bruit(B * (3.4, 4.2, 0.0) + 3, 3321) + 0.05 * bruit(B * (8.0, 9.0, 0.0), 3322)).reshape(k.shape)) * k
    nappe(A, np.stack(np.broadcast_arrays(-X[:, None], 1.5 * Y[None]), 2), 'bache', 'bache', (0, 0, 1), (1, 1), lisse=True)
    # Support de route : deux montants et leurs mâchoires, contre la cabine.
    x = 0.74
    for s in (1, -1):
        poutre((x, s * 0.36, 1.46), (x, s * 0.22, 2.56), 0.08, 0.07, 'aile', haut=(1, 0, 0), plan='support-tube')
        k = face((x + 0.05, s * 0.17, 2.60), (0, 1, 0), (0, 0, 1))
        C = [(0.10, -0.10), (0.10, 0.12), (0.05, 0.32), (0.0, 0.32), (-0.01, -0.10)]
        for e in (1, -1):
            plaque((lambda p, k=k, e=e: k(np.asarray(p, float) * (e, 1, e) + (0, 0, -0.05))), [(e * s * u, v) for u, v in (C if e * s > 0 else C[::-1])], 0.045, 'aile', plan='machoire', c=0.008)
    poutre((x, -0.36, 2.44), (x, 0.36, 2.44), 0.08, 0.08, 'aile', haut=(0, 0, 1), plan='support-tube-h')


def beche():
    """Bêche du Mk II, avancée au bout de ce châssis, ses joues et ses vérins."""
    n = len(NAPPES)
    caesar.beche()
    for x in NAPPES[n:]:
        x.P = x.P + (0.86, 0.0, 0.0)
    for s in (1, -1):
        for e in (1, -1):
            f = face((-3.95, s * 1.02, 0.72), (e, 0, 0), (0, 0, 1))
            C = [(0.16, 0.10), (-0.16, -0.02), (-0.44, 0.62), (-0.36, 0.72), (0.02, 0.60)]
            plaque(f, [(e * u, v) for u, v in (C[::-1] if e > 0 else C)], 0.016, 'vert', plan='joue-beche', c=0.004)


# ---------------------------------------------------------------------------
# Canon.


def affut():
    with piece(1):
        tourne(O, (0, 0, 1), [(0, 0.0), (0, 0.60), (0.06, 0.62), (0.12, 0.58), (0.14, 0.0)], 'caisse', 26, 'sellette', (1, 2))
        for s in (1, -1):                       # flasques, tourillons, moteurs de pointage
            f = face((O[0], s * 0.38, 1.58), (-s, 0, 0), (0, 0, 1))
            C = [(-0.42, 0.0), (0.50, 0.0), (0.46, 0.44), (0.20, 1.08), (-0.18, 1.08), (-0.34, 0.60)]
            C = [(s * u, v) for u, v in (C if s > 0 else C[::-1])]
            for g, K, n in ((f, C, 'flasque'), (lambda p, f=f: f(np.asarray(p, float) * (-1, 1, -1)), [(-u, v) for u, v in C[::-1]], 'flasque-dos')):
                plaque(g, K, 0.05, 'caisse', plan=f'{n}{s}', c=0.012, pas=(1, 1))
            tourne((O[0], s * 0.42, TOURILLON[2]), (0, s, 0), [(0, 0.0), (0, 0.13), (0.05, 0.13), (0.07, 0.10), (0.07, 0.0)], 'charniere', 14, 'tourillon')
            for a in np.linspace(0, 2 * math.pi, 9)[:-1]:
                plaque(plus(face((O[0], s * 0.488, TOURILLON[2]), (-s, 0, 0), (0, 0, 1)), 0.075 * math.cos(a), 0.075 * math.sin(a)), rond(0.013, 6), 0.010, 'charniere', plan='boulon', c=0.003)
            coffre(repere((O[0] - 0.12, s * 0.58, 1.60)), -0.20, 0.22, -0.13, 0.13, 0.0, 0.44, 'caisse', 'caisse', 'caisse', plan='boitier-affut', pas=(1, 1))
        # Poste du pointeur, à bâbord : écran et volant.
        plaque(face((O[0] - 0.322, 0.58, 1.86), (0, -1, 0), (0, 0, 1)), cadre(-0.09, 0.09, -0.07, 0.07, 0.01), 0.02, 'plastique', 'vitre', plan='ecran', local=0, creux=(0.012, 0.006))
        tourne((O[0] - 0.10, 0.712, 1.84), (0, 1, 0), [(0, 0.02), (0.04, 0.02), (0.04, 0.10), (0.06, 0.11), (0.07, 0.10), (0.06, 0.0)], 'charniere', 14, 'volant')
    with piece(2):
        masse_oscillante()
        tube()
    return [(TOURELLE, 2, 0, O), (CANON, 1, 1, TOURILLON)]


def masse_oscillante():
    """Berceau, freins, équilibreurs, miroirs de pointage, culasse et bras de chargement."""
    p = au_canon
    d = p((1, 0, 0)) - p((0, 0, 0))
    coffre(p, -0.95, 1.90, -0.19, 0.19, -0.30, -0.12, 'caisse', 'caisse', 'caisse', plan='berceau', pas=(1, 1))
    for x in (-0.50, 0.50, 1.20, 1.84):
        coffre(p, x - 0.06, x + 0.06, -0.23, 0.23, -0.28, 0.22, 'caisse', 'caisse', 'caisse', plan='collier', pas=(1, 1))
    for y in (0.11, -0.11):                     # frein de recul et récupérateur
        x0, x1, r = -0.80, 1.55, 0.066
        tourne(p((x0, y, 0.24)), d, [(0, 0.0), (0, r), (0.04, r * 1.12), (0.12, r * 1.12), (0.14, r), (x1 - x0 - 0.45, r), (x1 - x0 - 0.43, r * 1.15), (x1 - x0 - 0.32, r * 1.15), (x1 - x0 - 0.30, r * 0.72), (x1 - x0, r * 0.72), (x1 - x0, 0.0)],
               'vert', 14, 'frein', (2, 2))
    for s in (1, -1):
        # Équilibreurs : corps au pied du berceau, tige et chapeau noirs au-dessus du tube.
        a, b, c = p((0.30, s * 0.34, -0.42)), p((1.12, s * 0.33, 0.10)), p((1.72, s * 0.32, 0.50))
        e = (c - a) / np.linalg.norm(c - a)
        barre(a, b, 0.075, 'vert', 12, (1, 2))
        barre(b - e * 0.02, c, 0.052, 'tige', 12, (1, 2))
        tourne(c - e * 0.02, e, [(0, 0.0), (0, 0.074), (0.10, 0.074), (0.12, 0.060), (0.12, 0.0)], 'tige', 12, 'chapeau')
        coffre(p, 1.12, 1.36, *sorted((s * 0.20, s * 0.42)), -0.02, 0.16, 'brun', 'brun', 'brun', plan='bride-equilibreur')
        barre(p((0.30, s * 0.20, -0.42)), p((0.30, s * 0.42, -0.42)), 0.050, 'charniere', 9)
        poutre(p((0.20, s * 0.24, -0.20)), p((0.32, s * 0.30, -0.44)), 0.10, 0.06, 'caisse', haut=(0, s, 0), plan='patte-equilibreur')
        # Miroirs carrés de part et d'autre, face à l'avant.
        g = face(p((0.86, s * 0.56, 0.30)), (0, 1, 0), p((0, 0, 1)) - p((0, 0, 0)))
        plaque(g, cadre(-0.13, 0.13, -0.17, 0.17, 0.04), 0.045, 'brun', 'miroir', plan='cadre-miroir', c=0.010, creux=(0.030, 0.014))
        plaque(lambda q, g=g: g(np.asarray(q, float) * (-1, 1, -1)), cadre(-0.13, 0.13, -0.17, 0.17, 0.04), 0.020, 'brun', plan='dos-miroir', c=0.006)
        barre(p((0.84, s * 0.22, 0.12)), p((0.85, s * 0.46, 0.20)), 0.022, 'charniere', 6)
        # Flexibles hydrauliques.
        for i, k in enumerate((0.0, 0.06, 0.12)):
            tuyau([p((-0.75 - k, s * 0.23, 0.10 - k)), p((-0.95 - k, s * (0.36 + k), 0.02)), p((-0.90 - k, s * (0.42 + k), -0.30)), p((-0.55, s * (0.40 + k), -0.48 - 0.4 * k)), p((-0.25, s * 0.36, -0.52))], 0.017, 'plastique', 5, plan='flexible')
    # Boîtier électronique et sa grille, sur l'arrière du berceau ; radar de vitesse initiale.
    coffre(p, -1.10, -0.66, -0.21, 0.21, 0.30, 0.52, 'caisse', 'caisse', 'caisse', plan='boitier-haut', pas=(1, 1))
    g = face(p((-0.656, 0, 0.41)), (0, 1, 0), p((0, 0, 1)) - p((0, 0, 0)))
    persiennes(g, -0.16, 0.16, -0.08, 0.08, 5, 'caisse', e=0.016, plan='grille-boitier')
    coffre(p, 1.56, 1.78, -0.15, 0.15, 0.24, 0.40, 'vert', 'vert', 'vert', plan='radar-v0')
    plaque(face(p((1.782, 0, 0.32)), (0, 1, 0), p((0, 0, 1)) - p((0, 0, 0))), cadre(-0.12, 0.12, -0.06, 0.06, 0.01), 0.008, 'plastique', plan='face-radar')
    # Culasse, planchette, bras de chargement et son auget.
    pave(p, -1.38, -0.92, -0.20, 0.20, -0.21, 0.21, 'acier', 'acier', 'acier', plan='culasse', pas=(1, 1))
    tourne(p((-1.38, 0, 0)), -d, [(0, 0.0), (0, 0.13), (0.06, 0.13), (0.08, 0.10), (0.10, 0.10), (0.10, 0.0)], 'acier', 16, 'bouchon-culasse')
    barre(p((-1.18, 0.21, 0.10)), p((-1.42, 0.30, 0.22)), 0.018, 'acier', 7)
    coffre(p, -1.95, -0.70, -0.50, -0.34, -0.16, 0.02, 'vert', 'vert', 'vert', plan='bras-chargeur', pas=(1, 1))
    coffre(p, -1.72, -1.30, -0.58, -0.30, -0.22, 0.12, 'brun', 'brun', 'brun', plan='tete-chargeur', pas=(1, 1))
    barre(p((-2.02, -0.42, 0.08)), p((-0.74, -0.42, 0.08)), 0.050, 'galva', 10, (1, 2))
    t = np.linspace(math.radians(200), math.radians(340), 7)            # auget en gouttière
    A = np.array([[p((x, 0.02 + 0.115 * math.cos(b), 0.02 + 0.115 * math.sin(b))) for b in t] for x in (-2.10, -1.52)])
    U = np.stack(np.broadcast_arrays(np.array([[0.0], [0.58]]), 0.115 * t[None]), 2)
    nappe(A, U, 'auget', 'vert', (0, 0, -1), (1, 2))
    nappe(A + (0, 0, 0.012), U, 'auget-dedans', 'vert', (0, 0, 1), (1, 2))
    barre(p((-1.50, -0.32, -0.06)), p((-1.78, -0.06, -0.09)), 0.030, 'charniere', 7)


def tube():
    p = au_canon
    d = p((1, 0, 0)) - p((0, 0, 0))
    tourne(p((0, 0, 0)), d, [(-0.98, 0.0), (-0.98, 0.135), (0.40, 0.142), (1.92, 0.134), (1.96, 0.120), (3.4, 0.110), (5.2, 0.098), (6.66, 0.090)], 'tube', 22, 'tube', (2, 4))
    # Frein de bouche à deux chicanes, ses joues ; l'âme rayée.
    o = p((6.60, 0, 0))
    tourne(o, d, [(0, 0.0), (0, 0.100), (0.03, 0.122), (0.16, 0.132), (0.20, 0.150), (0.24, 0.160), (0.29, 0.160), (0.30, 0.082), (0.40, 0.082), (0.41, 0.166), (0.46, 0.170), (0.52, 0.170), (0.53, 0.082), (0.63, 0.082), (0.64, 0.166),
                  (0.70, 0.168), (0.74, 0.150), (0.75, 0.080), (0.66, 0.078), (0.66, 0.0)], 'bouche', 20, 'frein-bouche', (1, 2))
    for s in (1, -1):
        for x in (6.94, 7.17):
            pave(p, x - 0.07, x + 0.07, -0.075, 0.075, *sorted((s * 0.070, s * 0.155)), 'bouche', 'bouche', 'bouche', plan='chicane', pas=(1, 1))


def caesar_mk1():
    chassis(); cabine(); pare_brise(); capot(); plateforme(); beche()
    mobiles = affut()
    A = communs(CAMO, 3300, R, L, RJ, '6103 0010', jante=NOIR * 1.45, boulons=10, rb=0.17, rm=0.13)
    c = peindre_caisse(CAMO, 3331, details, boue=(0.55, 1.45))
    vert = VERT_CE * 0.82

    def antiderapant(q, flou):
        t = Toile(len(q), vert * 0.8, flou)
        t.eclat(0.12 * bruit(q * 45, 3341) + 0.10 * bruit(q * 5, 3342))
        k = np.clip(0.2 + 0.6 * bruit(q * 2.3, 3343), 0, 0.45)
        t.c += (BOUE.astype(np.float32) * 0.8 - t.c) * k[:, None].astype(np.float32)
        return t.c

    A.update({'caisse': c, 'toit': c, 'chassis': gris(CHASSIS * 1.1, 3332, 2.0), 'vert': peindre_caisse(vert, 3333, boue=(0.6, 1.4), fane=0.03), 'brun': peindre_caisse(BRUN_CE, 3334, boue=(0.4, 1.3), fane=0.03),
              'aile': peindre_caisse(NOIR * 1.35, 3335, boue=(0.5, 1.45), fane=0.0), 'tube': peindre_tube, 'bache': peindre_bache, 'pastille-19': pastille_19, 'antiderapant': antiderapant,
              'charniere': gris(VERT_CE * 0.62, 3336, 2.0), 'grille': caesar.peindre_grille, 'ouie': gris(NOIR * 0.8, 3337, 2.0), 'optique': peindre_optique(0.082), 'acier': gris(ACIER * 1.05, 3338, 2.4),
              'obus': gris(np.array((94, 98, 74)) / 255, 3339, 2.0), 'tige': gris(NOIR * 1.1, 3340, 1.6), 'bouche': gris(NOIR * 1.0, 3344, 2.4)})
    return A, mobiles

# PFM, pont flottant motorisé, sur sa semi-remorque (E-01) : tracteur TRM 10000, module de 10 m replié (caissons côte à
# côte, becs rabattus dessus). Importé par terrestres.py. Proportions relevées sur des photographies (approché, à
# vérifier).
import trm
from camions import L, R, RJ, YR
from engins import *

XM = (1.62, -8.55)                                      # bouts du module
ESSIEUX_SEMI = (-6.85, -8.25)


def prisme(C, x0, x1, sorte, plan, n=2, pas=(1, 1)):
    """Volume de section `C` = [(y, z)], étoilée depuis son milieu, tendu de `x0` à `x1`."""
    C = np.asarray(C, float)
    C = np.concatenate([C, C[:1]])
    m = C[:-1].mean(0)
    X = np.linspace(x0, x1, n)
    peau([[(x, *(m + (p - m) * k)) for p in C] for x, k in ((X[0], 0), *((x, 1) for x in X), (X[-1], 0))], plan, sorte, pas)


def semi():
    """Semi-remorque surbaissée : col de cygne, longerons, tandem, béquilles, coffre."""
    for s in (1, -1):
        bras([(1.40, 1.50), (-2.6, 1.50), (-3.6, 1.40), (-8.75, 1.38)], [0.20, 0.24, 0.42, 0.40], 0.16, s * 0.46, 'chassis', 'longeron-semi', (1, 1))
        poutre((1.55, s * 1.46, 1.56), (-8.70, s * 1.46, 1.56), 0.12, 0.16, 'chassis', pas=(1, 1), plan='rive-semi')
        for x in np.linspace(1.3, -8.5, 9):
            poutre((x, s * 0.46, 1.54), (x, s * 1.42, 1.56), 0.10, 0.12, 'chassis', plan='console-semi')
        for x in ESSIEUX_SEMI:
            roue(x, s * YR, R, L, RJ, s, n=44, plan='roue', rm=0.13, moyeu=0.08, creux=0.12)
        tuyau([(-7.55 + u, s * 0.56, 0.72 + 0.24 * (1 - (abs(u) / 0.85) ** 2)) for u in (-0.85, -0.45, 0, 0.45, 0.85)], 0.055, 'essieu', 6, plan='lames')
        poutre((-7.55, s * 0.50, 0.92), (-7.55, s * 0.50, 1.24), 0.26, 0.16, 'chassis', (1, 0, 0), plan='chape-tandem')
        # Béquille et sa manivelle.
        poutre((-4.05, s * 0.80, 0.52), (-4.05, s * 0.80, 1.50), 0.14, 0.14, 'chassis', (1, 0, 0), plan='bequille')
        tourne((-4.05, s * 0.80, 0.44), (0, 0, 1), [(0, 0.0), (0, 0.16), (0.03, 0.16), (0.08, 0.06), (0.10, 0.0)], 'chassis', 14, 'patin-semi')
        x0, x1 = (-5.55, -4.55)
        caisson(x0, x1, *sorted((s * 0.72, s * 1.40)), 0.66, 1.46, 'vert', plan='coffre-semi', pas=(1, 1))
        f = face(((x0 + x1) / 2, s * 1.402, 1.06), (-s, 0, 0), (0, 0, 1))
        plaque(f, cadre(-0.44, 0.44, -0.34, 0.34, 0.03), 0.014, 'vert', plan='porte-semi')
        for u in (-0.24, 0.24):
            plaque(lambda p, u=u, f=f: f(np.asarray(p, float) + (u, 0.10, 0.014)), cadre(-0.05, 0.05, -0.035, 0.035, 0.01), 0.012, 'galva', plan='loquet-semi')
        for x in ESSIEUX_SEMI:
            garde_boue(x, R + 0.02, R + 0.10, 22, 158, s, YR - 0.24, YR + 0.24, 'chassis', 0.014, 0.03)
        for u, c in ((1.30, 'feu-rouge'), (1.14, 'feu-orange')):
            feu(lambda p, u=u, s=s: face((-8.80, 0, 1.30), (0, -1, 0), (0, 0, 1))(np.asarray(p, float) + (s * u, 0, 0)), cadre(-0.065, 0.065, -0.06, 0.06, 0.01), c, 0.03, miroir=False)
        plaque(face((-8.80, s * 0.78, 1.30), (0, -1, 0), (0, 0, 1)), cadre(-0.24, 0.24, -0.09, 0.09), 0.010, 'plastique', 'chevron', plan='chevron-semi', local=0, c=0.002, pas=(2, 1))
    for x in ESSIEUX_SEMI:
        barre((x, -0.9, R), (x, 0.9, R), 0.075, 'essieu', 10)
    for x in (-3.4, -5.0, -6.2, -7.55, -8.66):
        poutre((x, -0.46, 1.36), (x, 0.46, 1.36), 0.12, 0.24, 'chassis', plan='traverse-semi')
    caisson(-8.80, -8.68, -1.46, 1.46, 1.18, 1.42, 'chassis', plan='bout-semi', pas=(1, 1))
    immatriculation(face((-8.802, 0, 1.30), (0, -1, 0), (0, 0, 1)), 0.055, 0.24)
    # Sellette, tôle d'attelage, flexibles d'air.
    tourne((-2.16, 0, 1.22), (0, 0, 1), [(0, 0.0), (0, 0.46), (0.07, 0.48), (0.10, 0.44), (0.10, 0.0)], 'essieu', 22, 'sellette', (1, 3))
    caisson(-3.1, 0.9, -0.50, 0.50, 1.32, 1.42, 'chassis', plan='tole-attelage', pas=(1, 1))
    for k, y in enumerate((-0.22, 0.0, 0.22)):
        tuyau([(1.42, y, 1.44), (1.72, y, 1.30), (1.95, y * 1.4, 1.36), (2.20, y * 1.4, 1.62)], 0.018, ('rouge', 'plastique', 'jaune')[k], 6, plan='gaine-air')


def module():
    """Module replié : deux caissons jointifs, ferrures d'assemblage aux bouts, charnières à mi-hauteur, becs par-dessus."""
    x1, x0 = XM
    for s in (1, -1):
        p = lambda C, s=s: [(s * y, z) for y, z in (C if s > 0 else C[::-1])]
        prisme(p([(0.03, 1.66), (1.50, 1.66), (1.57, 1.74), (1.57, 2.40), (0.03, 2.40)]), x0, x1, 'module', f'caisson-bas{s}', 2)
        prisme(p([(0.03, 2.42), (1.57, 2.42), (1.57, 3.00), (1.50, 3.05), (0.03, 3.05)]), x0, x1, 'module', f'caisson-haut{s}', 2)
        # Bec : proue rabattue, relevée vers le dehors, bourrelet de caoutchouc au bord.
        prisme(p([(0.10, 3.06), (1.46, 3.06), (1.72, 3.38), (1.62, 3.50), (0.86, 3.30), (0.10, 3.22)]), x0 + 0.12, x1 - 0.12, 'module', f'bec{s}', 2)
        barre((x0 + 0.05, s * 1.70, 3.44), (x1 - 0.05, s * 1.70, 3.44), 0.070, 'caoutchouc', 12, (1, 2))
        for x in np.linspace(x0 + 0.35, x1 - 0.35, 13):
            tourne((x - 0.035, s * 1.70, 3.44), (1, 0, 0), [(0, 0.070), (0, 0.088), (0.07, 0.088), (0.07, 0.070)], 'noir', 12, 'bague-bec', (0, 0))
            poutre((x, s * 0.30, 3.262), (x, s * 1.60, 3.505), 0.035, 0.03, 'noir', plan='nervure-bec')
        # Rail percé à mi-hauteur, ferrures verticales, verrous.
        poutre((x0, s * 1.60, 2.41), (x1, s * 1.60, 2.41), 0.05, 0.13, 'rail', pas=(1, 1), plan='rail-module')
        for x in (0.95, -1.15, -3.45, -5.75, -7.85):
            C = [(x - 0.10, 1.98), (x + 0.10, 1.98), (x + 0.07, 2.30), (x + 0.11, 2.46), (x + 0.07, 2.62), (x + 0.03, 2.84), (x - 0.03, 2.84), (x - 0.07, 2.62), (x - 0.11, 2.46), (x - 0.07, 2.30)]
            tole(C, *sorted((s * 1.60, s * 1.665)), 'noir', 'ferrure-module')
            barre((x, s * 1.58, 2.41), (x, s * 1.70, 2.41), 0.055, 'noir', 10)
        for x in (0.2, -2.3, -4.6, -6.8):               # sangles à cliquet vers la semi
            tuyau([(x, s * 1.585, 2.10), (x - 0.16, s * 1.62, 1.86), (x - 0.30, s * 1.54, 1.62)], 0.022, 'noir', 6, plan='tendeur')
            pave(repere((x - 0.16, s * 1.625, 1.86), 0, 0), -0.10, 0.10, -0.03, 0.03, -0.05, 0.05, 'noir', 'noir', 'noir', plan='cliquet')
            f = face((x + 0.02, s * 1.572, 2.14), (-s, 0, 0), (0, 0, 1))
            plaque(f, cadre(-0.09, 0.09, -0.06, 0.06, 0.015), 0.03, 'brun', plan='patte-module')
        for x in np.linspace(0.9, -8.0, 6):             # poches de manutention, en haut
            plaque(face((x, s * 1.572, 2.86), (-s, 0, 0), (0, 0, 1)), cadre(-0.085, 0.085, -0.065, 0.065), 0.012, 'noir', 'ouie', plan='poche-module', creux=(0.014, 0.008))
        # Bouts : trappes rondes, bras de levage verts, peignes d'assemblage bruns.
        for x, k in ((x1, 1), (x0, -1)):
            f = face((x, s * 0.92, 2.72), (0, k, 0), (0, 0, 1))
            plaque(f, rond(0.255, 24), 0.03, 'brun', plan='trappe-ronde', c=0.012, pas=(1, 2))
            for a, b in (((-0.20, 0.0), (0.20, 0.0)), ((0.0, -0.20), (0.0, 0.20))):
                barre(f((*a, 0.034)), f((*b, 0.034)), 0.014, 'noir', 6, (0, 0))
            for y in np.linspace(0.32, 1.38, 6):
                tole([(x - 0.02 * k, 1.78), (x + 0.11 * k, 1.84), (x + 0.13 * k, 2.02), (x + 0.07 * k, 2.12), (x + 0.12 * k, 2.22), (x + 0.09 * k, 2.32), (x - 0.02 * k, 2.34)], *sorted((s * y - 0.045, s * y + 0.045)), 'brun', 'peigne')
            poutre((x + 0.05 * k, s * 0.12, 3.02), (x + 0.06 * k, s * 0.62, 3.34), 0.06, 0.09, 'vert', (0, 0, 1), plan='bielle-bec')
            verin((x + 0.05 * k, s * 0.20, 2.60), (x + 0.05 * k, s * 0.44, 3.14), 0.035, 0.55, 'vert')
            tourne((x - 0.02 * k, s * 1.24, 3.20), (k, 0, 0), [(0, 0.0), (0, 0.10), (0.16, 0.10), (0.24, 0.05), (0.25, 0.0)], 'noir', 14, 'embout-bec')
    for x in np.linspace(x0 + 0.5, x1 - 0.5, 6):        # charnières du milieu
        barre((x - 0.18, 0, 3.06), (x + 0.18, 0, 3.06), 0.045, 'noir', 8)


def peindre_rail(q, flou):
    x, y, z = q.T
    t = Toile(len(q), NOIR * 1.3, flou)
    e = np.abs((x / 0.13) % 1 - 0.5) * 0.13
    t.pose(np.hypot(e, z - 2.41) - 0.026, NOIR * 0.45); t.trait(np.hypot(e, z - 2.41) - 0.030, METAL * 0.8, 0.004, 0.5)
    t.eclat(0.12 * bruit(q * (4, 4, 12), 9141))
    return t.c


def details_module(t, q, flou):
    """Flancs : joints des panneaux, repère du module, lignes de flottaison."""
    x, y, z = q.T
    ou = (np.abs(y) > 1.55) & (z < 3.02)
    for a in (-1.15, -3.45, -5.75):
        t.trait(np.where(ou, x - a, 9.0), NOIR, 0.007, 0.6)
    t.trait(np.where(ou, z - 2.98, 9.0), NOIR, 0.006, 0.5)
    _, l = texte('240', 0.13, ppm=500, flou=flou / 2)
    for s in (1, -1):
        ecrire(t, '240', 0.13, -s * x, z, s * 0.35 - l / 2, 2.62, BLANC_FR, ou & (y * s > 0), flou=flou / 2, points=90)


def pfm_porteur():
    trm.chassis(-3.55); trm.cabine(); trm.nez(); semi(); module()
    for s in (1, -1):
        tourne((3.05, s * 0.92, 2.90), (0, 0, 1), [(0, 0.0), (0, 0.055), (0.03, 0.055), (0.035, 0.048), (0.13, 0.044), (0.15, 0.025), (0.15, 0.0)], 'gyrophare', 12, 'gyrophare')
    antenne((2.92, 1.02, 2.86), 1.6)
    plaque(face((4.700, 0, 0.42), (0, 1, 0), (0, 0, 1)), cadre(-0.98, 0.98, 1.16, 1.38, 0.01), 0.02, 'jaune-convoi', 'convoi', plan='convoi', local=0, c=0.003, pas=(2, 1))
    a, b = min(n.P[..., 0].min() for n in NAPPES), max(n.P[..., 0].max() for n in NAPPES)
    deplacer(0, np.eye(3), np.array((-(a + b) / 2, 0, 0)))
    g = 9100
    P = trm.peintres(g, '6913 0651', '24')
    P.update({
        'module': peindre_caisse(lambda q: centre_europe(q, g + 1, 1.25), g + 2, details_module, boue=(1.2, 2.2), force=0.8), 'vert': peindre_caisse(VERT_CE, g + 3, boue=(0.5, 1.5)), 'brun': peindre_caisse(BRUN_CE, g + 4, boue=(1.0, 2.2)),
        'noir': gris(NOIR * 1.35, g + 5, 2.0), 'bras': gris(NOIR * 1.6, g + 6, 2.0), 'chrome': gris(np.array((0.76, 0.77, 0.78)), g + 7), 'caoutchouc': gris(NOIR * 1.5, g + 8, 3.0), 'rail': peindre_rail,
        'rouge': gris(np.array((158, 30, 26)) / 255, g + 9), 'jaune-convoi': gris(JAUNE, g + 10), 'convoi': peindre_convoi, 'gyrophare': gris(np.array((0.82, 0.42, 0.10)), g + 11), 'ouie': gris(NOIR * 0.7, g + 12, 2.0),
    })
    return P, ()

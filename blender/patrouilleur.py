# Patrouilleur de 80 m, classe Félix Éboué (E-01) : construction et peinture (voir flotte.py). Marques de l'Auguste
# Techer (P781).
#
# Cotes publiques : 79,9 m de long, 11,8 m de large, 3,5 m de tirant d'eau ; le reste est relevé sur un profil
# photographique et sur des vues aériennes (approché, à vérifier).
import math
import numpy as np

from coques import *

POUPE, PROUE = -39.95, 39.95
PONT_AR, ENVOL, PASSAVANT, TEUGUE, HAUT, TOIT = 1.35, 4.5, 4.7, 7.15, 7.75, 10.7     # ponts, de bas en haut

ETRAVE = [(-3.5, 30.5), (-1.5, 33.0), (0, 34.6), (2.25, 36.9), (4.2, 38.5), (6.2, PROUE)]
ARRIERE = [(-3.5, -31), (-.8, -39.2), (0, -39.6), (1.6, POUPE), (6, POUPE)]
GENOU_Z = [(POUPE, 1.6), (-15, 1.8), (0, 1.95), (10, 2.4), (22, 3.4), (31, 4.5), (36.5, 5.4), (PROUE, 6.1)]
GENOU_Y = [(POUPE, 5.45), (-28, 5.8), (-15, 5.9), (3, 5.9), (12, 5.6), (20, 4.95), (27, 3.9), (33, 2.5), (37, 1.2),
           (39, .4), (PROUE, .01)]
FLOT_Y = [(-39.6, 5.1), (-25, 5.5), (-5, 5.5), (6, 5.05), (15, 3.9), (23, 2.3), (29, 1.05), (33, .3), (34.6, .01)]
X = [POUPE, -34, -27.4, -20, -14.9, -8, 0, 8, 14, 19, 24, 28, 31.5, 34.3, 36.5, 38, 39, 39.6, PROUE]
LIGNES = [(GENOU_Y, GENOU_Z), (FLOT_Y, 0.0),
          ([(-39, 4.4), (-20, 5.1), (0, 4.8), (12, 3.2), (24, 1.2), (33, .01)], -1.5),
          ([(-31, .3), (-20, 1.4), (0, 1.4), (15, .6), (30.5, .01)], -3.5)]
# Haut du flanc, de la poupe à l'étrave.
CRETE = [(POUPE, 3.2), (-38.1, 3.2), (-37.7, 2.35), (-27.5, 2.35), (-27.4, ENVOL), (-22.6, ENVOL), (-14.95, ENVOL),
         (-13.45, 9.3), (-12.5, 9.3), (-10.0, 9.3), (-9.4, 8.7), (1.0, 8.65), (6, 8.6), (13.0, 8.5), (16.2, 5.8), (22, 5.75), (26, 5.75),
         (29.9, 5.75), (32.5, 5.8), (35, 5.9), (37, 6.0), (38.6, 6.08), (39.5, 6.14), (PROUE, 6.16)]
RECESSE = (-27.4, -22.6, 2.0, 4.2)         # sous la plateforme, des deux bords
BAIE = (-9.4, 1.0, 2.0, 6.4)             # baie de l'embarcation, à tribord


def fruit(x):
    return pchip([POUPE, -28, -24, 13, 22, 30, 36, 39.5, PROUE], [0, 0, .09, .09, .02, -.1, -.16, -.1, 0], x)


def bord(x, z):
    """Demi-largeur du flanc au-dessus de l'arête."""
    return lire(GENOU_Y, x) - fruit(x) * (z - lire(GENOU_Z, x))


def etrave(x):
    """Hauteur de l'étrave en x : rien n'existe au-dessous."""
    return float(np.interp(x, [v for _, v in ETRAVE], [z for z, _ in ETRAVE], left=-9))


def flanc(c):
    P, T = [], ([], [])
    # Aux abscisses de la crête s'ajoutent celles des couples : les deux bords se rejoignent sans jour.
    crete = sorted(CRETE + [(x, float(np.interp(x, *zip(*CRETE)))) for x in c.P[:, 0, 0]
                            if min(abs(x - v) for v, _ in CRETE) > .03])
    dedans = lambda x, z: float(bord(x, z)) if z > c.livet(x)[1] else c.demi(x, z)
    for i, (x, h) in enumerate(crete):
        y0, g = c.livet(x)
        z = [float(g)] + [float(np.clip(v, g, h)) for v in (2.0, 4.2, 6.4)] + [h]
        P.append([(x, float(y0) if k == 0 else float(bord(x, v)), v) for k, v in enumerate(z)])
    zs = [0, 2.0, 4.2, 6.4, 9]
    for (a, _), (b, _) in zip(crete, crete[1:]):
        m = (a + b) / 2
        for cote, t in enumerate(T):
            t.append([any(e[0] < m < e[1] and e[2] < (u + v) / 2 < e[3] for e in ([RECESSE] + ([BAIE] if cote else [])))
                      for u, v in zip(zs, zs[1:])])
    P = np.array(P)
    k = np.clip((P[:, 0, 0] - 20) / 20, 0, 1)
    flanquer(P, 'haut', np.stack([P[:, 0, 0] - 8 * k, 0 * k, P[:, -1, 2] + .2], 1), (1, 4), trous=T)
    for s in (1, -1):
        a, b, z0, z1 = RECESSE
        niche(s, a, b, z0 - .65, z1, (float(bord(a, 3)), float(bord(b, 3))), 2.2, 'cloison', 'pont')
    a, b, z0, z1 = BAIE
    niche(-1, a, b, z0 - .05, z1, (float(bord(a, 4)), float(bord(b, 4))), 1.2, 'cloison', 'pont')
    # Face intérieure des pavois : plage arrière, avant.
    for x0, x1, bas in ((POUPE, -27.5, PONT_AR), (15.6, PROUE, PASSAVANT), (-9.4, 14.2, HAUT)):
        L = [(x, h) for x, h in CRETE if x0 - .01 <= x <= x1 + .01]
        if x0 > POUPE:
            L = [(x0, float(np.interp(x0, *zip(*CRETE))))] + [p for p in L if p[0] > x0 + .1]
        if x1 < PROUE:
            L = [p for p in L if p[0] < x1 - .05] + [(x1, float(np.interp(x1 - .02, *zip(*CRETE))))]
        A = np.array([[(x, max(float(bord(x, h)), .005), h), (x, max(float(bord(x, h)) - .1, .004), h),
                       (x, max(dedans(x, z) - .12, .004), z)] for x, h in L for z in [min(max(bas, etrave(x) + .1), h - .02)]])
        u = [x for x, _ in L]
        nappe(A, [[(v, 0), (v, .1), (v, h - bas + .1)] for v, h in L], plan_neuf('pavois'), 'pavois',
              np.stack([np.array(u) - .4 * np.sign(u), A[:, 0, 1] + 3, A[:, 0, 2] - 1], 1), (1, 1), miroir=True, densite=.6)


def plan(x0, x1, z, sorte, retrait=.1, **k):
    """Pont entre les flancs, à la hauteur `z`."""
    Xs = np.array([x0, *[v for v in np.linspace(x0, x1, max(2, round((x1 - x0) / 4)))[1:-1]], x1])
    P = np.array([[(x, s * max(float(bord(x, z)) - retrait, .004), z) for s in (-1, 1)] for x in Xs])
    k.setdefault('densite', .9)
    nappe(P, P[..., :2], plan_neuf(sorte), sorte, (0, 0, 1), k.pop('pas', (2, 1)), **k)


def superstructure(c):
    plan(POUPE, -22.6, PONT_AR, 'pont')
    plan(-27.4, -11.7, ENVOL, 'envol', .02, densite=1.0)
    c.pont(15.0, 38.4, 'pont', plat=PASSAVANT, retrait=.1, densite=.9)
    plan(-12.0, 14.3, HAUT, 'toit')
    y = float(bord(-27.4, ENVOL))
    quad((-27.4, -y, 4.2), (-27.4, y, 4.2), (-27.4, y, ENVOL), (-27.4, -y, ENVOL), (-1, 0, 0), 'gris', densite=.8)
    quad((-27.4, -y, 4.2), (-22.6, -y, 4.2), (-22.6, y, 4.2), (-27.4, y, 4.2), (0, 0, -1), 'cloison', densite=.6)
    quad((-22.6, -y, PONT_AR), (-22.6, y, PONT_AR), (-22.6, y, 4.2), (-22.6, -y, 4.2), (-1, 0, 0), 'cloison', densite=.8)
    # Face arrière : deux caissons d'échappement et le fond, plus en avant.
    for s in (-1, 1):
        k = lambda x0, z: [(x0, s * 3.0, z), (-9.6, s * 3.0, z), (-9.6, s * (float(bord(-12, z)) - .02), z),
                           (x0, s * (float(bord(-14, z)) - .02), z)][::s]
        volume([k(-14.95, ENVOL), k(-13.45, 9.3)], 'caisson', 'plancher')
        for x in (-11.0, -12.4):                    # échappements coudés vers l'arrière
            y0 = s * 4.2
            tuyau([(x, y0, 9.2), (x, y0, 10.6), (x - .25, y0, 11.5), (x - .9, y0, 12.2), (x - 1.5, y0, 12.5)], .34, 'suie', 12,
                  (2, 3), plan='echappement')
        garde([(-13.3, s * 3.1, 9.3), (-13.3, s * 5.2, 9.3), (-9.8, s * 5.2, 9.3), (-9.8, s * 3.1, 9.3)], h=.9, ferme=True)
        for z in (9.75, 10.1, 10.45):
            barre((-13.3, s * 3.1, z), (-9.8, s * 3.1, z), .05, 'suie', 4)
    bloc(-11.8, -9.0, -3.05, 3.05, ENVOL, HAUT, 'fond-plateforme', 'toit')
    # Bloc avant, entre les passavants, qui porte la teugue.
    b = lambda e: [(14.0, -4.35 - e), (24.0, -3.6 - e), (28.9 + e, -2.6 - e), (29.8 + e, -1.6), (29.8 + e, 1.6),
                   (28.9 + e, 2.6 + e), (24.0, 3.6 + e), (14.0, 4.35 + e)]
    loft([(PASSAVANT, b(0)), (TEUGUE - .28, b(0))], 'bloc-avant')
    loft([(TEUGUE - .28, b(.35)), (TEUGUE, b(.35))], 'gris', 'teugue', dessous='gris')
    quad((14.05, -4.4, TEUGUE), (14.05, 4.4, TEUGUE), (14.05, 4.4, HAUT + .02), (14.05, -4.4, HAUT + .02), (1, 0, 0), 'gris', densite=.8)
    garde([(p, q, TEUGUE) for p, q in b(.3)[1:-1]], h=1.0)
    # Passerelle.
    q = lambda e, r=0: [(-9.8 - r, -4.1 - e), (3.6, -4.1 - e), (5.4 + e + r, -2.7 - e * .5), (5.8 + e + r, 0), (5.4 + e + r, 2.7 + e * .5),
                        (3.6, 4.1 + e), (-9.8 - r, 4.1 + e)]
    loft([(HAUT, q(0)), (9.05, q(0)), (10.3, q(-.12))], 'passerelle')
    loft([(10.3, q(.35, .1)), (10.55, q(.55, .3)), (TOIT, q(.55, .3))], 'gris', 'toit-passerelle', dessous='gris')
    garde([(p, r, TOIT) for p, r in q(.45, .2)], h=.9, ferme=True)


def mature():
    treillis([(TOIT, -3.6, 2.6, 2.0), (14.1, -2.9, 2.3, 1.55), (16.9, -2.7, 1.6, 1.25), (19.1, -2.4, .9, 1.0)], .085)
    for z, x0, x1, y in ((14.1, -3.5, 3.9, 1.9), (16.9, -2.9, 2.9, 1.5)):
        bloc(x0, x1, -y, y, z, z + .1, 'gris', 'plancher', dessous='gris', densite=.7)
        garde([(x0 + .05, -y + .05, z + .1), (x1 - .05, -y + .05, z + .1), (x1 - .05, y - .05, z + .1), (x0 + .05, y - .05, z + .1)],
              h=.8, ferme=True, r=.025)
    vergue(-.8, 0, 19.1, 2.6, .07, 1.0)
    barre((-3.2, 0, 19.1), (1.4, 0, 19.1), .07, 'mature', 5)
    barre((-.6, 0, 16.9), (-.6, 0, 21.6), .11, 'mature', 8, r2=.05)
    barre((1.2, 0, 19.1), (1.2, 0, 21.4), .05, 'noire', 5); barre((-3.0, .6, 19.1), (-3.0, .6, 20.9), .04, 'mature', 4)
    for y in (-1.6, 1.6):
        barre((-.8, y, 19.1), (-.8, y, 20.5), .05, 'mature', 4)
        barre((-.4, y * .5, 20.0), (-.4, y * .5, 20.6), .12, 'noire', 8)
    radar(2.4, 0, 17.0, 2.6, 10, .5)
    dome(3.0, .9, 15.05, .5, 14.2); dome(2.2, -1.1, 15.0, .42, 14.2)
    dome(-6.1, 0, 13.3, 1.42, TOIT)
    for s in (-1, 1):                               # trépied du second radar, projecteurs
        barre((5.2, s * .5, TOIT), (4.6, 0, 12.7), .06, 'mature', 5)
        barre((3.9, s * 3.4, TOIT), (3.9, s * 3.4, 11.8), .06, 'mature', 5)
        barre((3.65, s * 3.4, 11.95), (4.1, s * 3.4, 11.9), .24, 'clair', 12)
        fouet(-9.2, s * 3.8, TOIT, 6.8, .2, .035)
    barre((3.4, 0, TOIT), (4.6, 0, 12.7), .06, 'mature', 5)
    radar(4.6, 0, 12.6, 2.0, -20, .3)
    fouet(12.8, 3.4, HAUT, 7.0, 0, .03)
    pavillon((-3.4, 0, 12.5), (-3.9, 0, 18.6), 1.8)
    for s in (-1, 1):
        barre((-2.6, s * .9, 19.0), (-6.4, s * 2.6, TOIT), .015, 'noire')


def materiel():
    # Affût de 20 mm téléopéré, mitrailleuses, grue légère, panneaux de la teugue.
    x = 22.2
    barre((x, 0, TEUGUE), (x, 0, TEUGUE + .35), .75, 'gris', 16, pas=(1, 4))
    bloc(x - .9, x + .5, -.5, .5, TEUGUE + .35, TEUGUE + 1.35, 'coffre', densite=.7)
    barre((x + .3, .12, TEUGUE + 1.0), (x + 2.6, .12, TEUGUE + 1.2), .055, 'noire', 8)
    bloc(x - .4, x + .1, .5, .85, TEUGUE + .8, TEUGUE + 1.3, 'noir', pas=(0, 0), densite=.6)
    for s in (-1, 1):
        mitrailleuse((17.0, s * 3.9, TEUGUE), s * 60)
        mitrailleuse((-8.9 + 1.4, s * 5.0, HAUT), s * 100, h=1.2)
        for i in range(3):
            radeau(-3.0 + 1.7 * i, s * 5.05, HAUT + .5, .33, 1.3)
        bouee((1.0, s * 4.16, 8.55))
        for x, z in ((36.4, PASSAVANT), (31.0, PASSAVANT), (-37.0, PONT_AR), (-29.4, PONT_AR)):
            bittes(x, s * (float(bord(x, z)) - .5), z, .5, .11, .45)
        champignon(16.6, s * 2.0, TEUGUE, .25, .8); champignon(12.4, s * 1.6, HAUT, .25, .8)
    for i in range(3):                              # coffres du pont haut
        for j in range(2):
            bloc(8.4 + 1.7 * i, 9.95 + 1.7 * i, -2.6 + 1.75 * j, -.95 + 1.75 * j, HAUT, HAUT + .95, 'coffre-clair')
    bloc(18.0, 19.6, -1.2, 1.2, TEUGUE, TEUGUE + .5, 'coffre', densite=.6, pas=(0, 0))
    barre((14.8, 2.9, TEUGUE), (14.8, 2.9, TEUGUE + 1.7), .2, 'gris', 10)
    barre((14.8, 2.9, TEUGUE + 1.6), (19.6, 2.5, TEUGUE + 1.2), .15, 'gris', 6)
    bloc(33.0, 34.4, -.7, .7, PASSAVANT, PASSAVANT + .8, 'coffre', densite=.6)
    barre((33.7, -1.1, PASSAVANT + .7), (33.7, 1.1, PASSAVANT + .7), .32, 'noire', 12)
    barre((39.0, 0, 6.1), (39.3, 0, 8.3), .035, n=4)
    # Ancre dans son écubier.
    for s in (-1, 1):
        y = float(bord(34.5, 3.2)) * .8
        poutre((34.1, s * (y - .05), 2.6), (34.2, s * (y + .14), 3.9), .24, .24, 'noire', densite=.4, pas=(0, 0))
        poutre((33.6, s * (y - .02), 2.6), (34.7, s * (y - .28), 2.6), .3, .4, 'noire', densite=.4, pas=(0, 0))
    # Plateforme : garde-corps, escalier vers la plage arrière.
    L = [(x, float(bord(x, ENVOL)) - .12) for x in (-15.2, -21, -26.0)]
    for s in (-1, 1):
        garde([(x, s * y, ENVOL) for x, y in L] + [(-27.2, s * 4.0, ENVOL)], h=1.35, ecart=1.8, r=.045)
        escalier((-29.6, s * 3.3, PONT_AR), (-27.3, s * 3.3, ENVOL), .8, 'gris')
    garde([(-27.2, -2.8, ENVOL), (-27.2, 2.8, ENVOL)], h=1.35, ecart=1.8, r=.045)
    # Embarcations : la principale sous son bossoir, à tribord ; l'autre sur la plage arrière.
    semi_rigide(-4.2, -3.7, 2.6, 8.6, 2.7, True, 'orange')
    for x in (-7.3, -1.3):
        bloc(x - .1, x + .1, -4.7, -2.7, 1.95, 2.75, 'gris', pas=(0, 0), densite=.5)
    barre((-3.9, -1.6, 1.95), (-3.9, -1.6, 6.0), .24, 'gris', 10); barre((-3.9, -1.6, 5.9), (-3.9, -4.4, 6.15), .18, 'gris', 8)
    barre((-3.9, -4.0, 6.1), (-3.9, -4.0, 4.4), .03, 'noire')
    semi_rigide(-32.8, 2.9, PONT_AR + .45, 6.6, 2.3, True)
    for x in (-35.2, -31.0):
        bloc(x - .1, x + .1, 2.0, 3.8, PONT_AR, PONT_AR + .55, 'gris', pas=(0, 0), densite=.5)
    # Grue de la plage arrière, treuils, conteneur, bâche.
    barre((-29.9, -4.0, PONT_AR), (-29.9, -4.0, 3.9), .42, 'gris', 14, pas=(1, 3))
    A = [(-29.9, -4.0, 3.7), (-32.4, -3.7, 5.9), (-36.4, -3.0, 5.0)]
    poutre(A[0], A[1], .4, .5, 'gris'); poutre(A[1], A[2], .3, .38, 'gris')
    barre((-30.6, -3.9, 3.6), (-32.0, -3.75, 5.2), .1, 'clair', 8)
    barre(A[2], np.array(A[2]) - (0, 0, 1.6), .025, 'noire')
    bloc(-26.6, -23.4, -1.6, 1.0, PONT_AR, 3.95, 'conteneur')
    for y in (-1.2, .4):
        barre((-37.2, y - .5, PONT_AR + .75), (-37.2, y + .5, PONT_AR + .75), .42, 'noire', 12)
        bloc(-37.7, -36.7, y - .6, y + .6, PONT_AR, PONT_AR + .4, 'coffre', pas=(0, 0), densite=.6)
    peau([anneau(-33.6, -1.4, w, w, PONT_AR, PONT_AR + h, 2.6, 12) + np.array([d, 0, 0]) for d, w, h in
          ((-1.3, 0, .1), (-1.25, .7, 1.0), (-.5, .95, 1.7), (.6, .9, 1.6), (1.2, .65, 1.0), (1.25, 0, .1))], 'bache', 'bache', (1, 2))
    a, b = np.array([-39.6, 0, 3.2]), np.array([-40.8, 0, 6.2])
    barre(a, b, .035, n=4); pavillon(a, b, 1.7)
    # Défenses du flanc, appendices sous l'eau.
    n = len(NAPPES)
    liston([(x, float(np.interp(1.55, [0, float(lire(GENOU_Z, x))], [float(lire(FLOT_Y, x)), float(lire(GENOU_Y, x))])), 1.55)
            for x in np.linspace(-39.4, -2.0, 8)], .22, .14, 'gris')
    symetriser(n)
    for s in (-1, 1):
        volume([contour_en(-37.4, -35.9, s * 2.4 - .1, s * 2.4 + .1, -3.0), contour_en(-37.8, -35.7, s * 2.4 - .12, s * 2.4 + .12, -.7)],
               'carene', densite=.2, pas=(0, 0))


# ---------------------------------------------------------------------------
# Peinture.

FENETRES = [(12.6, 14.7), (9.9, 12.1), (5.8, 9.3), (1.6, 5.2)]     # ouvertures en biais du passavant couvert


def decor(t, x, y, z, cote):
    t.trait(np.where(z < 6, z - lire(GENOU_Z, x), 9.0), CLAIR, l=.035, force=.35)
    for a, b in FENETRES:
        d = poly(x, z, [(a, 5.72), (b, 5.72), (b - .45, 6.68), (a + .55, 6.68)])
        t.trait(d - .06, CLAIR, l=.07, force=.7)
        t.pose(d, GRIS * .5)
        t.pose(np.where(z > 6.35, d, 9.0), SOMBRE, .7)          # ombre du plafond
        t.trait(np.where(d < 0, z - 6.05, 9.0), CLAIR, l=.035, force=.8)
    for a in (14.2, 9.0, 5.9):                             # hublots
        t.pose(np.hypot(x - a, z - 3.85) - .3, CLAIR, .6)
        t.pose(np.hypot(x - a, z - 3.85) - .22, VITRE)
    for a, b in ((11.6, 1.5), (6.6, 1.4), (19, 2.3)):
        t.pose(np.hypot(x - a, z - b) - .16, VITRE)
    for a in (25.3, 21.7, 18.4, 8.2, 1.7):                      # chaumards et leur fond clair
        ouverture(t, boite(x, z, a - .5, a + .5, 4.75, 5.05, .1), 'trou', x, z)
    for a in (6.2, -1.6):
        d = boite(x, z, a - .6, a + .6, 4.75, 5.45, .06)
        t.trait(d, CLAIR, l=.07, force=.8); t.pose(d, SOMBRE, .8)
    for a in (-5.2, -6.8, -12.1, -12.95):                       # prises d'air peintes en clair
        ou = np.full(len(x), (cote > 0) | (a < -8))
        d = np.where(ou, boite(x, z, a - .55 if a > -8 else a - .38, a + .55 if a > -8 else a + .38, 6.2 if a > -8 else 7.4,
                               7.85 if a > -8 else 9.0, .05), 9.0)
        t.pose(d, np.array((196, 194, 178)) / 255)
        t.trait(np.where(d < 0, (z / .16 - np.round(z / .16)) * .16, 9.0), JOINT, l=.03, force=.5)
        t.trait(d, JOINT, l=.03, force=.5)
    for a, b in ((-13.0, 6.2), (-3.2, 7.9), (.6, 7.9)):
        ouverture(t, boite(x, z, a - .4, a + .4, b, b + .22, .04), 'trou', x, z)
    if cote > 0:
        ouverture(t, boite(x, z, -11.2, -10.0, 7.55, 8.25, .1), 'trou', x, z)
        t.pose(np.hypot(x + 6.8, z - 3.7) - .2, CLAIR)
    t.trait(boite(x, z, 6.4, 7.6, 7.3, 8.1, .1), CLAIR, l=.09, force=.8)
    # Embrasures bordées de sombre, écubier.
    for a, b, c, e, r in ([(*RECESSE, .5)] + ([(*BAIE, 1.4)] if cote < 0 else [])):
        d = boite(x, z, a, b, c, e, .05)
        t.trait(d - .06, CLAIR, l=.1, force=.6); t.pose(d, SOMBRE)
    d = poly(x, z, [(33.0, 2.6), (35.3, 2.6), (34.9, 4.35), (33.4, 4.35)])
    t.pose(d - .12, CLAIR); t.pose(d, SOMBRE)
    rouiller(t, .55 * np.exp(-((x - 34.1) / .5) ** 2) * np.clip((2.7 - z) * 2, 0, 1) * np.clip(.4 + bruit(np.stack([x * 4, z * .5, 0 * x], 1), 17), 0, 1))
    for k, a in enumerate(np.arange(-36, 30, 5.3)):             # décharges
        c = .9 + .5 * ((k * .37) % 1)
        t.pose(np.hypot(x - a, z - c) - .07, SOMBRE)
        t.eclat(-.16 * np.exp(-((x - a) / .1) ** 2) * np.clip((c - z) * 4, 0, 1))
    inscrire(t, cote, 'P781', 1.15, x, z, 22.4, 1.75, NOIR * 1.3, ou=z < 3.2)
    inscrire(t, cote, 'AUGUSTE TECHER', .42, x, z, -36.6, .85, BLANC, ou=z < 1.5)
    c = np.hypot(x + 31.6, z - .85)
    t.trait(c - .24, NOIR, l=.05, force=.9)


def peindre_tableau(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS, flou)
    toles_soudees(t, y + 40, z, 1211, 1.6, 3.0); vieillir(t, q, 1212); coulures(t, y, z, 1213, .8)
    d = boite(y, z, -1.9, 1.9, .35, 4.0, .05)
    t.trait(d, JOINT * .7, l=.06, force=.8)
    inscrire_droit(t, 'P781', .95, -y, z, .55, NOIR * 1.3)
    for s in (-1, 1):
        ouverture(t, boite(s * y, z, 2.7, 3.3, 1.7, 2.1, .1), 'trou', y, z)
    t.pose(z - .28, NOIR_MER); t.pose(z, CARENE)
    return t.c


def peindre_envol(q, flou):
    x, y, _ = q.T
    t = antiderapant(q, flou, 1221, np.array((74, 80, 88)) / 255)
    for a in (-17.6, -20.6, -23.6):
        t.pose(np.maximum(np.abs(x - a) - .11, np.abs(y) - 4.6), BLANC, .85)
    for s in (-1, 1):
        t.pose(np.maximum(np.abs(y - s * 2.4) - .11, np.maximum(-25.6 - x, x + 15.8)), BLANC, .85)
    r = np.hypot(x + 20.6, y)
    t.trait(r - 2.9, BLANC, l=.2, force=.85)
    d = np.hypot((x / 1.6 - np.round(x / 1.6)) * 1.6, (y / 1.6 - np.round(y / 1.6)) * 1.6)
    t.pose(d - .07, NOIR, .5)
    return t.c


def peintres():
    g = 1201
    bleu = np.array((78, 86, 98)) / 255
    return {
        **peintres_de_bord(g),
        **{n: peindre_flanc(c, g, GRIS * 1.03, decor, 2.3, 6.0, noir=.12, rouge=.02) for n, c in (('babord', 1), ('tribord', -1))},
        'tableau': peindre_tableau, 'envol': peindre_envol,
        'pont': lambda q, flou: antiderapant(q, flou, g + 41, bleu).c, 'teugue': lambda q, flou: antiderapant(q, flou, g + 45, bleu).c,
        'toit-passerelle': lambda q, flou: antiderapant(q, flou, g + 49, bleu * .95).c,
        'cloison': murs(g + 51, portes=[(0, [(1.0, PONT_AR)])], force=.8, rouille=.6),
        'fond-plateforme': murs(g + 53, [('vitre', 3, 4.3, 5.2, 5.7, 6.4)], portes=[(3, [(1.2, ENVOL)])]),
        'caisson': murs(g + 55, [('grille', p, .8, 1.9, 7.0, 8.6) for p in (0, 1, 2, 3)], portes=[(3, [(.9, ENVOL)])], rouille=.7),
        'bloc-avant': murs(g + 57, [('trou', p, a, a + .5, 5.6, 6.0) for p in (0, 6) for a in (2.0, 5.5, 8.5)],
                           portes=[(0, [(3.6, PASSAVANT)]), (6, [(3.6, PASSAVANT)]), (7, [(4.0, PASSAVANT)])], rouille=.8),
        'passerelle': murs(g + 59, vitres=[((0, 1, 2, 3, 4, 5), 9.15, 10.18, 1.25)], portes=[(6, [(1.2, HAUT), (6.0, HAUT)]), (0, [(8.2, HAUT)]), (5, [(4.4, HAUT)])]),
        'suie': gris(NOIR * 1.2, g + 61, 2.0), 'orange': gris(np.array((204, 92, 44)) / 255, g + 63, 1.6),
        'bache': gris(BLANC * .95, g + 65, 1.8), 'coffre-clair': peindre_coffre,
        'conteneur': murs(g + 69, base=np.array((198, 108, 46)) / 255, toles_=2.6),
    }


def patrouilleur():
    c = Coque(ETRAVE, ARRIERE, LIGNES, X, [(3, 1.5), (0, 1), (0, 1)])
    c.flancs([(0, 1)])
    c.carene(1)
    c.tableau(0, 2)
    # Haut du tableau, au-dessus de l'arête.
    y, z = c.livet(POUPE)
    h = CRETE[0][1]
    P = np.array([[(POUPE, s * float(y), float(z)), (POUPE, s * float(y), h)] for s in (-1, 1)])
    nappe(P, P[..., 1:], 'tableau-haut', 'tableau', (-1, 0, 0))
    nappe(P + (.12, 0, 0), P[..., 1:], 'tableau-dedans', 'pavois', (1, 0, 0), (0, 0))
    quad((POUPE, -y, h), (POUPE + .12, -y, h), (POUPE + .12, y, h), (POUPE, y, h), (0, 0, 1), 'gris', (0, 0))
    flanc(c); superstructure(c); mature(); materiel()
    return peintres()

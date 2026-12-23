# BRF, classe Jacques Chevallier (E-01) : construction et peinture (voir flotte.py). Marques du Jacques Chevallier (A725).
#
# Cotes publiques : 194 m de long, 27,6 m de large, 9 m de tirant d'eau ; le reste (postes de ravitaillement, baies,
# château) est relevé sur des photographies (approché, à vérifier).
import math
import numpy as np

from coques import *
from fremm import peindre_suie

POUPE, PROUE, LIGNE = -97.0, 97.0, 5.4
PLAGE, PONT, REDAN, HAUT, ENVOL = 12.5, 10.4, 12.9, 15.2, 11.4      # plage avant, pont de charge, pont des conteneurs, pont haut, plateforme
TOIT_AR, TOIT, ABRI = 21.2, 25.0, 28.3                              # toits du château, de la passerelle

ETRAVE = [(-9, 90), (-5, 95), (0, 96.6), (LIGNE, PROUE), (14, PROUE)]
ARRIERE = [(-9, -70), (-3, -88), (0, -94.5), (LIGNE, -96.6), (12, POUPE)]
LIGNE_Y = [(-96.6, 12.7), (-85, 13.5), (-60, 13.8), (30, 13.8), (48, 13.3), (62, 11.7), (74, 9.0), (84, 5.7), (91, 3.0), (95, 1.2), (PROUE, .012)]
FLOT_Y = [(-94.5, 11.6), (-80, 13.0), (-55, 13.7), (25, 13.7), (42, 12.9), (57, 10.6), (70, 7.4), (82, 4.0), (90, 1.7), (96.6, .012)]
LIVET_Y = [(POUPE, 13.2), (-85, 13.7), (-60, 13.8), (40, 13.8), (56, 13.5), (70, 12.3), (80, 10.3), (88, 7.7), (93, 5.0), (96, 2.2), (PROUE, .012)]
CRETE = [(POUPE, ENVOL), (-70.2, ENVOL), (-69.5, HAUT), (-16.6, HAUT), (-15.2, REDAN), (3.0, REDAN), (4.4, PONT), (62.6, PONT), (65.5, 13.0),
         (80, 13.5), (90, 13.9), (PROUE, 14.1)]
RANGS = [LIGNE, 8.6, 11.3, 14.2]
BAIES = [(-12.4, -.2, 8.6, 11.3, 9.6, (1, -1)), (-31.8, -18.4, LIGNE, 11.3, 6.0, (1, -1)), (-41.2, -33.0, 8.6, 14.2, 7.5, (1, -1)),
         (-50.8, -43.6, 8.6, 11.3, 10.4, (1, -1))]
X = [-96.6, -90, -80, -68, -50, -30, -10, 10, 28, 40, 48, 55, 61, 66.5, 71.5, 76, 80.5, 84.5, 88, 91, 93.4, 95.2, 96.3, PROUE]


def bord(x, z):
    a = lire(LIGNE_Y, x)
    return a + (lire(LIVET_Y, x) - a) * np.clip((z - LIGNE) / 8.0, 0, 1.1)


def redan(x0, z0, x1, z1, sens):
    """Cloison d'un bord à l'autre, le long d'un redan de la crête."""
    y = [float(bord(x, z)) - .02 for x, z in ((x0, z0), (x1, z1))]
    quad((x0, -y[0], z0), (x0, y[0], z0), (x1, y[1], z1), (x1, -y[1], z1), (sens, 0, .1), 'gris', densite=.7)


def ponts():
    pont_entre(POUPE, -68.4, ENVOL, 'envol', bord, densite=1.0)
    pont_entre(-69.5, -16.6, HAUT, 'pont', bord); pont_entre(-15.2, 3.0, REDAN, 'pont', bord); pont_entre(4.4, 62.6, PONT, 'pont', bord); pont_entre(64.9, 96.4, PLAGE, 'pont', bord)
    redan(3.0, REDAN, 4.4, PONT, 1); redan(62.6, PONT, 64.9, PLAGE, -1); redan(-16.6, HAUT, -15.2, REDAN, 1);
    for s in (-1, 1):                               # de part et d'autre du mur du hangar
        a, b = [float(bord(x, z)) - .02 for x, z in ((-70.2, ENVOL), (-69.5, HAUT))]
        quad((-70.2, s * 10.6, ENVOL), (-70.2, s * a, ENVOL), (-69.5, s * b, HAUT), (-69.5, s * 10.6, HAUT), (-1, 0, .1), 'gris', densite=.7)
    # Lisse de l'étrave : gouttière claire et arrondie qui coiffe la muraille ; sa face intérieure.
    L = [x for x in np.linspace(65.5, PROUE, 14)]
    P, I = [], []
    for x in L:
        z, y = float(np.interp(x, *zip(*CRETE))), 0
        y = float(bord(x, z)); r = min(1.5, y * .9)
        P.append([(x, y, z), (x - .15, max(y - r * .45, .008), z + .42), (x - .3, max(y - r, .006), z + .5)])
        I.append([(x - .3, max(y - r, .006), z + .5), (x - .3, max(y - r - .05, .004), PLAGE)])
    P = np.array(P)
    u = cumul(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))
    nappe(P, [[(a, b) for b in (0, .8, 1.5)] for a in u], 'lisse-etrave', 'lisse', (0, .2, 1), (1, 1), miroir=True)
    nappe(I, [[(a, b) for b in (0, 1.6)] for a in u], 'lisse-dedans', 'pavois', (-.3, -1, 0), (1, 1), miroir=True)
    for s in (-1, 1):
        garde([(x, s * (float(bord(x, PONT)) - .15), PONT) for x in (5, 20, 35, 50, 62)], h=1.1, ecart=3.2)
        garde([(x, s * (float(bord(x, HAUT)) - .15), HAUT) for x in (-69, -45, -17)], h=1.1, ecart=3.2)
        garde([(x, s * (float(bord(x, REDAN)) - .15), REDAN) for x in (-15, 3)], h=1.1, ecart=3.2)
        bs = [(x, s * (float(bord(x, ENVOL)) - .05), ENVOL) for x in (-70.5, -84, POUPE + .2)]
        filets(bs if s > 0 else bs[::-1], larg=2.2)
    y = float(bord(POUPE + .2, ENVOL)) - .05
    filets([(POUPE + .1, y, ENVOL), (POUPE + .1, -y, ENVOL)], larg=2.2)
    a, h = np.array([POUPE + .4, 0, ENVOL]), np.array([POUPE - .6, 0, ENVOL + 4.6])
    barre(a, h, .05, n=4); pavillon(a, h, 3.4)


def chateau():
    k = lambda x1, y0, e, z, xa=-69.4: [(xa, -y0, z), (x1 - e, -y0, z), (x1, -y0 * .55, z), (x1, y0 * .55, z), (x1 - e, y0, z), (xa, y0, z)]
    volume([k(-14.2, 10.7, 7.5, ENVOL), k(-16.4, 10.2, 8.0, TOIT_AR)], 'chateau', 'toit')
    volume([k(-16.4, 9.0, 7.5, TOIT_AR, -53.0), k(-17.4, 8.6, 7.8, TOIT, -52.4)], 'chateau-haut', 'toit')
    # Passerelle en D, ailes arrondies portées par un encorbellement conique.
    D = [(-18.0, 3.6), (-19.6, 7.0), (-22.6, 9.8), (-26.4, 11.7), (-30.6, 12.6), (-34.6, 12.4), (-37.8, 11.0), (-39.6, 8.7)]
    c = lambda e: [(-39.6 - e, -8.0)] + [(x + e * .9 * (x + 30) / 12, -y - e) for x, y in D[::-1]] + [(x + e * .9 * (x + 30) / 12, y + e) for x, y in D] + [(-39.6 - e, 8.0)]
    loft([(TOIT, c(0)), (25.7, c(.12)), (27.4, c(.42)), (ABRI, c(.3))], 'passerelle', 'toit', dessous='gris')
    for s in (-1, 1):
        t = np.linspace(0, math.pi, 9)
        A = [np.array([[-31.2 + r * math.cos(a) * 7.4, s * (8.5 + b * math.sin(a)), z] for a in t]) for z, r, b in ((21.3, .05, .1), (22.6, .5, 1.7), (24.0, .85, 3.2), (TOIT, 1.0, 4.0))]
        nappe(np.array(A), [[(r * 7.4 * a, z) for a in t] for z, r in ((0, .3), (1.5, .6), (3.2, .9), (4.4, 1.0))], 'cul-de-lampe', 'gris', np.repeat([[-31.2, s * 5.0, 26.5]], 4, 0), (1, 2), densite=.8)
    garde([(x, y, ABRI) for x, y in c(.1)], h=1.0, ecart=3, ferme=True)
    for s in (-1, 1):
        garde([(-69, s * 10.0, TOIT_AR), (-53.6, s * 10.0, TOIT_AR)], h=1.0); garde([(-52, s * 8.4, TOIT), (-40.4, s * 8.4, TOIT)], h=1.0)
        fouet(-46.0, s * 8.0, TOIT, 11.0, .8, .06); fouet(-50.0, s * 6.6, TOIT, 11.0, .8, .06)
        dome(-33.6, s * 11.0, 30.0, .85, ABRI)
        for x in (-20.5, -40.5):
            fouet(x, s * 6.5, ABRI, 7.0, .4, .045)
    garde([(-69, -10.0, TOIT_AR), (-69, 10.0, TOIT_AR)], h=1.0)
    # Bloc de la mâture, cheminées, mât à colonne.
    volume([contour(-37.6, -23.0, 2.95, ABRI), contour(-37.2, -23.3, 2.8, 33.2)], 'bloc-mat', 'toit')
    A = [[(-37.0, 33.2), (-36.6, 34.6), (-35.0, 35.7), (-32.2, 36.0), (-29.0, 36.0), (-29.0, 33.2), (-37.0, 33.2)]]
    P = np.array([[(x, s * 2.2, z) for x, z in A[0]] for s in (-1, 1)])
    for s, face in ((-1, P[0]), (1, P[1])):
        m = np.repeat(face.mean(0)[None], 7, 0)
        nappe(np.stack([m, face]), np.stack([m[:, ::2], face[:, ::2]]), 'joue-cheminee', 'gris', (0, s, 0), (1, 1))
    nappe(P, [[(v, y) for v in cumul(np.linalg.norm(np.diff(P[0], axis=0), axis=1))] for y in (0, 4.4)], 'dos-cheminee', 'gris', np.repeat([[-32.5, 0, 33.5]], 2, 0), (1, 1))
    for i in range(4):
        x = -30.2 - 1.45 * i
        tuyau([(x, .5 * (-1) ** i, 35.5), (x, .5 * (-1) ** i, 36.6), (x - .25, .5 * (-1) ** i, 37.4), (x - .8, .5 * (-1) ** i, 38.0)], .44, 'suie', 12, (1, 3), plan='pot')
    x = -25.4
    volume([contour(-27.6, -23.4, 1.7, 33.2), contour(-26.6, -24.2, 1.05, 37.2)], 'gris', 'plancher')
    bloc(-28.0, -22.8, -2.2, 2.2, 35.4, 35.6, 'gris', 'plancher', dessous='gris', densite=.7)
    garde([(-27.9, -2.1, 35.6), (-22.9, -2.1, 35.6), (-22.9, 2.1, 35.6), (-27.9, 2.1, 35.6)], h=.9, ferme=True, r=.03)
    barre((x, 0, 37.0), (x, 0, 47.2), .5, 'mature', 12, pas=(1, 3), r2=.38)
    anneaux(x, 0, [39.0, 40.6, 42.2, 44.4], .72, .8); vergue(x, 0, 43.4, 2.6, .08, .9); vergue(x, 0, 36.6, 6.0, .1, 1.2)
    bloc(x - 1.0, x + 1.0, -1.0, 1.0, 45.4, 45.6, 'gris', dessous='gris', densite=.6)
    radar(x, 0, 47.1, 4.2, 20, .5); radar(-23.6, -1.4, 35.6, 2.6, -15, .6)
    barre((x - .8, .7, 45.6), (x - .8, .7, 48.4), .04, 'mature', 4)
    for s in (-1, 1):
        for y in (3.2, 4.6):
            barre((x, s * y, 36.5), (-22.0, s * (y + 1.2), ABRI + .4), .018, 'noire')
    pavillon((x, 4.2, 30.4), (x, 4.2, 36.4), 2.8)
    dome(-21.4, 3.9, 31.2, 1.9, ABRI); dome(-40.6, -4.2, 28.0, 1.9, TOIT)
    # Toit arrière : tourelle des antennes, conduite de tir, locaux.
    volume([contour_en(-55.6, -50.8 - 2.4, -2.0, 2.0, TOIT_AR), contour_en(-55.4, -53.4, -1.8, 1.8, 26.6)], 'gris', 'toit')
    dome(-54.4, -1.0, 27.9, .75, 26.6); dome(-54.4, 1.1, 27.7, .55, 26.6)
    loft([(TOIT_AR, rectangle(-64.0, -56.0, -4.6, 4.6)), (24.2, rectangle(-63.7, -56.2, -4.4, 4.4))], 'local', 'toit')
    bloc(-60.6, -58.2, -1.2, 1.2, 24.2, 25.4, 'coffre', densite=.6); barre((-59.4, 0, 25.4), (-59.4, 0, 26.2), .6, 'clair', 12)
    for x0, x1, y0, y1, h in ((-67.6, -65.4, -6.4, -3.2, 1.3), (-67.4, -65.6, 2.8, 6.2, 1.0), (-48.0, -44.4, -3.0, 1.2, 1.4), (-44.2, -42.4, 2.6, 5.0, 1.0)):
        z = TOIT_AR if x0 < -54 else TOIT
        bloc(x0, x1, y0, y1, z, z + h, 'coffre', densite=.6, pas=(0, 0))
    for s in (-1, 1):
        mitrailleuse((-51.0, s * 7.6, TOIT), s * 100)
        for x in (-62, -60.2, -58.4):
            radeau(x, s * 8.6, TOIT_AR + .6, .42, 1.6)
    # Conteneurs et coffres devant le château, grue du pont.
    for i, y in enumerate((-9.6, -6.4, 6.0, 9.2)):
        bloc(-13.4, -7.3, y - 1.2, y + 1.2, REDAN, REDAN + 2.55, 'conteneur')
    barre((-1.6, 9.4, REDAN), (-1.6, 9.4, REDAN + 4.0), .55, 'gris', 14, pas=(1, 3))
    poutre((-1.6, 9.4, REDAN + 3.8), (3.6, 6.0, REDAN + 6.4), .55, .7, 'gris'); poutre((3.6, 6.0, REDAN + 6.4), (-3.0, 3.4, REDAN + 7.0), .4, .5, 'gris')
    barre((-1.2, 9.2, REDAN + 2.8), (1.6, 7.3, REDAN + 5.0), .13, 'clair', 8)


def poste(x, s):
    """Poste de ravitaillement à la mer : trois montants, tête à plateforme, manches noires en guirlandes."""
    y = s * 8.7
    for dx, dy, h in ((-1.7, 0, 27.4), (1.7, 0, 27.4), (0, -2.6 * s, 25.0)):
        barre((x + dx, y + dy, PONT), (x + dx, y + dy, h), .52, 'montant', 12, pas=(1, 3))
    barre((x + 5.0, y - 1.0 * s, PONT), (x + 5.0, y - 1.0 * s, 22.0), .42, 'montant', 10, pas=(1, 3))
    for z in (13.6, 18.2, 22.6):
        barre((x - 1.7, y, z), (x + 1.7, y, z), .2, 'mature', 6, pas=(1, 2))
        for dx in (-1.7, 1.7):
            barre((x + dx, y, z), (x, y - 2.6 * s, z), .13, 'mature', 5)
    bloc(x - 2.9, x + 2.9, *sorted((y - 3.2 * s, y + 1.9 * s)), 24.6, 24.85, 'gris', 'plancher', dessous='gris', densite=.7)
    garde([(x - 2.8, y - 3.1 * s, 24.85), (x + 2.8, y - 3.1 * s, 24.85), (x + 2.8, y + 1.8 * s, 24.85), (x - 2.8, y + 1.8 * s, 24.85)], h=1.0, ferme=True, r=.04)
    bloc(x - 2.2, x + 2.2, *sorted((y - .7 * s, y + .9 * s)), 26.8, 28.0, 'tete', 'plancher', dessous='gris')
    for dx in (-1.6, -.5, .6, 1.7):                 # poulies et manches
        barre((x + dx - .16, y + 1.5 * s, 26.6), (x + dx + .16, y + 1.5 * s, 26.6), .62, 'noire', 12, pas=(1, 3))
        for k, (creux, z1) in enumerate(((12.4, 15.6), (13.4, 17.4))):
            x0 = x + dx + .3 * k
            L = [(x0, y + (1.95 - .1 * k) * s, 26.4), (x0, y + 2.0 * s, 20.0), (x0, y + 1.8 * s, creux + 1.2), (x0 + .1, y + 1.35 * s, creux), (x0 + .15, y + .9 * s, creux + 1.0), (x0 + .15, y + .75 * s, z1), (x0 + .15, y + .6 * s, 24.4)]
            tuyau(L, .15, 'manche', 6, (1, 2), plan='manche')
    barre((x + .4, y, 28.0), (x + .4, y, 30.4), .1, 'mature', 6); bloc(x + .1, x + .7, y - .3, y + .3, 30.3, 30.7, 'clair', pas=(0, 0), densite=.6)
    bloc(x - 3.0, x + 3.0, *sorted((y - 1.8 * s, y - .6 * s)), PONT, PONT + 1.3, 'coffre', densite=.6)


def pont_de_charge():
    """Rouf central, cabines de contrôle, postes, tuyautages, grue de la plage avant."""
    loft([(PONT, rectangle(5.0, 46.0, -5.9, 5.9)), (17.4, rectangle(5.0, 46.0, -5.8, 5.8))], 'rouf', 'toit')
    loft([(PONT, rectangle(2.0, 5.0, -4.6, 4.6)), (15.0, rectangle(2.0, 5.0, -4.6, 4.6))], 'local', 'toit')
    garde([(5.2, -5.6, 17.4), (45.8, -5.6, 17.4), (45.8, 5.6, 17.4), (5.2, 5.6, 17.4)], h=1.0, ecart=3.2, ferme=True)
    for x in (9.6, 38.6):
        for s in (-1, 1):
            poste(x, s)
    for s in (-1, 1):
        k = lambda e, z: [(21.6 - e, s * 5.7, z), (28.4 + e, s * 5.7, z), (27.2 + e, s * (8.2 + e), z), (22.8 - e, s * (8.2 + e), z)][::s]
        volume([k(-.3, 13.2), k(0, 13.9)], 'gris', dessous='gris'); volume([k(0, 13.9), k(0, 17.6)], 'cabine', 'toit')
        for i in range(3):
            tuyau([(48.0 + 1.3 * i, s * 3.2, PONT), (48.0 + 1.3 * i, s * 3.2, PONT + 1.2), (48.0 + 1.3 * i, s * 4.2, PONT + 1.6), (48.0 + 1.3 * i, s * 8.0, PONT + 1.6),
                   (48.0 + 1.3 * i, s * 9.0, PONT + 1.2), (48.0 + 1.3 * i, s * 9.0, PONT)], .2, 'mature', 8, (1, 3), plan='collecteur')
        for x in (17.0, 31.6):
            bloc(x - 1.0, x + 1.0, s * 11.4 - .6, s * 11.4 + .6, PONT, PONT + 1.1, 'coffre', densite=.6, pas=(0, 0))
        for x, z in ((57, PONT), (12, PONT), (30, PONT), (72, PLAGE), (84, PLAGE), (-88, ENVOL)):
            bittes(x, s * (float(bord(x, z)) - (1.0 if x < 60 else 2.6)), z, .9, .2, .7)
    for x, y, h, r in ((14.6, -3.0, 4.6, .4), (18.4, 2.6, 2.0, .8), (32.4, -1.5, 5.4, .45), (35.0, 3.4, 1.8, .7), (43.0, .0, 2.2, .9)):
        barre((x, y, 17.4), (x, y, 17.4 + h), r, 'mature', 12, pas=(1, 3))
    for x0, x1, y0, y1, h in ((20, 24, -2, 2, 1.3), (26.5, 30.0, -4.2, -1.2, 1.6), (12.6, 16.0, .6, 3.8, 1.1), (40.0, 41.6, -4.4, -2.0, 1.0)):
        bloc(x0, x1, y0, y1, 17.4, 17.4 + h, 'coffre', densite=.6, pas=(0, 0))
    bloc(54.4, 60.5, -6.2, -3.75, PONT, PONT + 2.6, 'conteneur-blanc'); bloc(54.4, 60.5, 2.4, 4.85, PONT, PONT + 2.6, 'conteneur')
    # Grue, sur le bord de la plage avant, flèche couchée vers l'arrière.
    barre((66.4, 0, PLAGE), (66.4, 0, 18.0), 1.15, 'gris', 16, pas=(1, 4))
    bloc(64.6, 68.4, -1.7, 1.7, 18.0, 20.6, 'local', 'toit')
    poutre((65.6, 0, 20.2), (46.6, 0, 19.7), 1.1, 1.3, 'gris'); poutre((60.0, 0, 19.2), (66.0, 0, 18.4), .4, .4, 'clair')
    barre((47.0, 0, 19.2), (47.0, 0, 18.3), .06, 'noire'); bloc(46.7, 47.3, -.3, .3, 17.9, 18.4, 'noir', pas=(0, 0), densite=.5)
    # Casemate de la plage avant, tourelle de 40 mm, locaux et mâtereau.
    volume([[(69.0, -6.6, PLAGE), (84.0, -5.0, PLAGE), (88.8, -1.8, PLAGE), (88.8, 1.8, PLAGE), (84.0, 5.0, PLAGE), (69.0, 6.6, PLAGE)],
            [(69.0, -5.0, 15.6), (81.6, -3.8, 15.6), (84.6, -1.2, 15.6), (84.6, 1.2, 15.6), (81.6, 3.8, 15.6), (69.0, 5.0, 15.6)]], 'casemate', 'toit')
    barre((80.6, 0, 15.6), (80.6, 0, 16.1), 1.2, 'gris', 16, pas=(1, 4))
    volume([[(78.8, -1.15, 16.1), (81.8, -1.15, 16.1), (82.4, -.6, 16.1), (82.4, .6, 16.1), (81.8, 1.15, 16.1), (78.8, 1.15, 16.1)],
            [(79.2, -.85, 17.9), (80.9, -.85, 17.9), (81.2, -.5, 17.9), (81.2, .5, 17.9), (80.9, .85, 17.9), (79.2, .85, 17.9)]], 'tourelle', 'clair')
    barre((81.6, 0, 17.0), (84.8, 0, 17.3), .09, 'noire', 10, pas=(1, 3)); barre((79.8, 0, 17.9), (79.8, 0, 18.7), .4, 'clair', 10)
    loft([(15.6, rectangle(69.4, 76.6, -3.4, 3.4)), (18.4, rectangle(69.6, 76.4, -3.2, 3.2))], 'local', 'toit')
    garde([(69.8, -3.0, 18.4), (76.2, -3.0, 18.4), (76.2, 3.0, 18.4), (69.8, 3.0, 18.4)], h=1.0, ferme=True)
    barre((74.6, 1.4, 18.4), (74.6, 1.4, 22.4), .1, 'mature', 6); vergue(74.6, 1.4, 21.2, .8, .05); radar(71.6, -1.0, 18.4, 2.2, 30, .6)
    for s in (-1, 1):
        barre((90.0, s * 1.5, PLAGE), (90.0, s * 1.5, PLAGE + 1.1), .5, 'noire', 12, r2=.4)
        champignon(86.6, s * 3.9, PLAGE, .35, 1.2); champignon(68.0, s * 8.6, PLAGE, .35, 1.2)
    barre((95.4, 0, PLAGE), (95.9, 0, 17.6), .06, n=4)


def baies():
    """Ce que l'on voit par les ouvertures des flancs."""
    for s in (-1, 1):
        semi_rigide(-25.1, s * 9.6, LIGNE + .7, 9.4, 3.0, True)
        for x in (-28.0, -22.2):
            bloc(x - .12, x + .12, s * 9.6 - 1.1, s * 9.6 + 1.1, LIGNE, LIGNE + .8, 'gris', pas=(0, 0), densite=.5)
        semi_rigide(-37.1, s * 10.7, 9.6, 7.0, 2.5, True, 'orange')
        for x in (-39.6, -34.6):
            barre((x, s * 10.7, 10.4), (x, s * 10.7, 14.1), .06, 'noire')
            bloc(x - .1, x + .1, s * 10.7 - 1.0, s * 10.7 + 1.0, 8.6, 9.7, 'gris', pas=(0, 0), densite=.5)
        for i in range(4):
            for z in (9.3, 10.4):
                radeau(-49.6 + 1.75 * i, s * 12.4, z, .5, 1.5)
        barre((-11.8, s * 12.2, 9.6), (-.8, s * 12.2, 9.6), .42, 'clair', 10, pas=(1, 3)); barre((-11.8, s * 12.2, 10.6), (-.8, s * 12.2, 10.6), .3, 'clair', 8, pas=(1, 3))


# ---------------------------------------------------------------------------
# Peinture.


def decor(t, x, y, z, cote):
    for a, b, c, e, _, _ in BAIES:
        t.trait(boite(x, z, a, b, c, e, .1) - .06, CLAIR, l=.12, force=.5)
    for s, a, b, c, e in [('trou', a, a + 1.0, 9.6, 10.2) for a in (-95.0, -92.6, -87.4, -79.6)] + [('trou', -90.4, -88.8, 9.7, 10.3)] \
            + [('trou', a, a + .7, 11.0, 11.6) for a in (73.4, 76.4, 78.0, 81.4)] + [('trou', a, a + 1.0, 9.5, 9.85) for a in (9.6, 17.4, 24.8, 32.2, 45.8, 52.6)] \
            + [('grille', 4.6, 6.4, 6.6, 8.2), ('grille', -66.0, -64.4, 12.6, 14.2), ('porte', -57.6, -56.2, 11.8, 14.0)]:
        ouverture(t, boite(x, z, a, b, c, e, .2 if s == 'trou' else .1), s, x, z)
    for a in (70.4, 51.6, 42.0, 18.2, -4.6, -14.6, -61.6):
        t.pose(np.hypot(x - a, z - 5.9) - .26, SOMBRE)
    for k, a in enumerate(np.arange(-88, 74, 9.7)):
        c = 2.2 + 2.2 * ((k * .37) % 1)
        t.pose(np.hypot(x - a, z - c) - .16, SOMBRE)
        t.eclat(-.16 * np.exp(-((x - a) / .2) ** 2) * np.clip((c - z) * 3, 0, 1))
    for a in (62.2, -52.4):                         # sabords de pilote : porte et échelle peinte
        t.trait(boite(x, z, a, a + 1.3, 1.6, 8.0, .1), JOINT, l=.06, force=.7)
        ouverture(t, boite(x, z, a + .1, a + 1.2, 5.6, 7.8, .1), 'porte', x, z)
    d = poly(x, z, [(87.4, 8.0), (90.4, 8.0), (90.4, 5.2), (87.4, 5.2)])
    t.trait(d - .08, CLAIR, l=.12, force=.6); t.pose(d, SOMBRE * .8)
    rouiller(t, .6 * np.exp(-((x - 88.8) / .9) ** 2) * np.clip((5.4 - z) * 1.5, 0, 1) * np.clip(.4 + bruit(np.stack([x * 3, z * .4, 0 * x], 1), 17), 0, 1))
    inscrire(t, cote, 'A725', 2.6, x, z, 56.0, 4.4, GRIS * .62, ou=(z > 3) & (z < 8.4))
    inscrire(t, cote, 'JACQUES CHEVALLIER', .7, x, z, -80.0, 5.6, GRIS * .5, ou=z < 7)
    for a in (74.6, 78.4):                          # propulseurs d'étrave
        c = np.hypot(x - a, z - 2.6)
        t.trait(c - .6, NOIR, l=.11, force=.9)
        t.pose(np.where(c < .6, np.abs(np.abs(x - a) - np.abs(z - 2.6)) - .06, 9.0), NOIR, .9)
    for a in (-90.0, 1.4, 84.0):
        t.pose(np.where((z % .5) < .25, boite(x, z, a, a + .22, .9, 4.0), 9.0), BLANC, .8)
    vert = np.array((58, 92, 88)) / 255             # voile vert au-dessus de la flottaison
    t.trait(z - .95, vert, l=.35, force=.45)


def peindre_tableau(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS, flou)
    toles_soudees(t, y + 40, z, 1631, 2.7, 6.0); vieillir(t, q, 1632); coulures(t, y, z, 1633, 1.0)
    for a, b in ((-12.4, -11.0), (-9.0, -7.6), (-7.2, -5.8), (-3.2, 0), (3.6, 5.0), (5.4, 6.8), (9.0, 10.4)):
        ouverture(t, boite(y, z, a, b, 9.6, 10.2, .15), 'trou', y, z)
    for a in (-12.0, 9.6):
        ouverture(t, boite(y, z, a, a + 1.2, 8.3, 8.6, .1), 'trou', y, z)
    t.trait(np.hypot(y + 4.6, z - 9.2) - .45, CLAIR, l=.16, force=.7); t.pose(np.hypot(y + 4.6, z - 9.2) - .38, SOMBRE)
    for a in (-6.9, 3.4):                           # avertissement d'hélices
        c = np.hypot(y - a, z - 3.0)
        t.pose(np.where(c < .5, np.minimum(np.abs(y - a), np.abs(z - 3.0)) - .12, 9.0), NOIR, .9)
    inscrire_droit(t, 'A725', 1.5, -y, z, 5.0, GRIS * .6)
    t.pose(z - .9, NOIR_MER); t.pose(z, CARENE)
    return t.c


def peindre_dos(q, flou):
    """Château bas : ses flancs, et le mur du hangar sur le dernier pan."""
    a, z, k = q.T
    l = k % 1000
    pan = np.round((k - l) / 1000)
    t = Toile(len(q), GRIS * 1.02, flou)
    toles_soudees(t, a + pan * 31, z, 1641, 2.8, 6.4); vieillir(t, np.stack([a, pan * 5, z], 1), 1642); coulures(t, a + pan * 31, z, 1643, .7)
    y = np.where(pan == 5, a - l / 2, 99.0)
    for s in (0, 4):
        u = np.where(pan == s, a if s == 0 else l - a, 99.0)      # abscisse depuis l'arrière
        for b in np.arange(4.0, 42, 4.6):
            ouverture(t, boite(u, z, b, b + .9, 18.2, 18.9, .08), 'grille' if int(b) % 3 else 'trou', u, z)
        for b in (7.0, 21.0, 36.0):
            ouverture(t, boite(u, z, b, b + 1.0, HAUT + .1, HAUT + 2.2, .15), 'porte', u, z)
    # Mur arrière : grande porte à rideau, garage, fenêtres, axe blanc.
    d = boite(y, z, -2.9, 3.1, ENVOL, 18.0, .1)
    t.pose(d, GRIS * .94); t.trait(np.where(d < 0, (z / .8 - np.round(z / .8)) * .8, 9.0), JOINT, l=.06, force=.5); t.trait(d, JOINT * .7, l=.12, force=.8)
    t.pose(boite(y, z, -.18, .18, 12.4, 19.6), BLANC, .9)
    g = boite(y, z, 4.4, 8.2, ENVOL, 15.2, .1)
    t.pose(g, SOMBRE); t.trait(g, CLAIR, l=.1, force=.6)
    vitres(t, y, z, -8.6, -4.6, 15.6, 16.9, 3, .3, ou=pan == 5)
    ouverture(t, boite(y, z, -7.2, -6.1, ENVOL + .1, ENVOL + 2.3, .15), 'porte', y, z)
    ouverture(t, boite(y, z, -7.6, -5.8, 18.6, 20.0), 'grille', y, z)
    return t.c


def peindre_envol(q, flou):
    x, y, _ = q.T
    t = antiderapant(q, flou, 1651)
    r = np.hypot(x + 83.8, y)
    t.eclat(-.1 * np.exp(-(r / 6) ** 2) * np.clip(.5 + bruit(q * np.array((1.4, .3, 0)), 1655), 0, 1))
    d = np.hypot((x / 2.6 - np.round(x / 2.6)) * 2.6, (y / 2.6 - np.round(y / 2.6)) * 2.6)
    t.pose(d - .11, NOIR, .5)
    jaune = np.array((206, 170, 52)) / 255
    t.trait(r - 6.4, BLANC, l=.3, force=.92)
    t.pose(np.maximum(np.abs(x + 83.8 + y * 0) - .16, np.abs(y) - 11.6), jaune, .9)
    t.pose(np.where((y % 1.6) < .9, np.maximum(np.abs(np.abs(x + 83.8) - 2.2) - .09, np.abs(y) - 11.6), 9.0), jaune, .85)
    for a in (-74.6, -73.4):
        t.pose(np.maximum(np.abs(x - a) - .12, np.abs(y) - 12.6), BLANC, .9)
    t.trait(boite(x, y, POUPE + .5, -70.4, -13.0, 13.0), BLANC, l=.2, force=.85)
    t.pose(np.maximum(np.abs(y) - .12, np.maximum(-96.0 - x, x + 74.6)), BLANC, .9)
    ecrire(t, 'JV', 2.2, -y, x, 8.0, -78.6, BLANC, force=.9)
    return t.c


def peindre_pont(q, flou):
    return antiderapant(q, flou, 1661, SOL * 1.12).c


def peindre_conteneur(base, graine):
    def f(q, flou):
        a, z, k = q.T
        t = Toile(len(q), base, flou)
        t.trait((a / .28 - np.round(a / .28)) * .28, base * .7, l=.05, force=.5)
        t.eclat(.06 * bruit(q * .9, graine)); coulures(t, a, z, graine + 1, .8)
        return t.c
    return f


def peintres():
    g = 1601
    flanc = lambda c: peindre_flanc(c, 1671, GRIS * 1.04, decor, 2.8, 8.4, noir=.75, rouille=.8)
    mur = lambda k, **a: murs(g + k, base=GRIS * 1.02, **a)
    return {
        **peintres_de_bord(g), 'babord': flanc(1), 'tribord': flanc(-1), 'tableau': peindre_tableau, 'envol': peindre_envol, 'pont': peindre_pont,
        'lisse': gris(BLANC * .97, g + 41, .8), 'chateau': peindre_dos, 'suie': peindre_suie, 'tourelle': gris(CLAIR * .94, g + 43),
        'montant': gris(CLAIR * .98, g + 45, 1.2), 'manche': gris(NOIR * 1.25, g + 47, 2.0), 'tete': gris(GRIS * .9, g + 49, 1.4),
        'cloison': murs(g + 51, base=GRIS * .62, force=.7, rouille=.2),
        'chateau-haut': mur(53, details=[('grille', p, a, a + 1.4, 22.6, 23.8) for p in (0, 4) for a in (3.0, 9.0, 24.0)], portes=[(0, [(14.0, TOIT_AR)]), (4, [(16.0, TOIT_AR)]), (5, [(7.6, TOIT_AR)])]),
        'passerelle': mur(55, vitres=[(tuple(range(17)), 25.9, 27.25, 1.5)], rouille=.2),
        'bloc-mat': mur(57, details=[('grille', p, a, a + 1.6, 30.0, 31.8) for p in (0, 2) for a in (2.0, 5.0, 8.0)], portes=[(0, [(11.6, ABRI)]), (2, [(11.6, ABRI)])]),
        'local': mur(59, portes=[(0, [(1.2, PONT)]), (1, [(1.4, TOIT_AR), (.8, 15.6)]), (3, [(2.4, TOIT_AR), (1.6, 15.6)])], force=.8),
        'rouf': mur(61, details=[('grille', p, a, a + 2.0, 14.6, 16.2) for p in (0, 2) for a in (6.0, 13.0, 26.0, 33.6)],
                    portes=[(0, [(2.0, PONT), (11.0, PONT), (24.0, PONT), (38.0, PONT)]), (2, [(2.0, PONT), (16.0, PONT), (30.0, PONT), (38.0, PONT)]), (1, [(2.0, PONT), (8.6, PONT)])]),
        'cabine': mur(63, vitres=[((0, 1, 2), 15.3, 16.9, 1.1)], rouille=.3), 'casemate': mur(65, details=[('grille', 0, 3.0, 4.6, 13.4, 14.6), ('grille', 4, 9.0, 10.6, 13.4, 14.6)]),
        'conteneur': peindre_conteneur(GRIS * 1.12, g + 67), 'conteneur-blanc': peindre_conteneur(BLANC * .94, g + 69),
        'orange': gris(np.array((204, 92, 44)) / 255, g + 71, 1.6),
    }


def brf():
    c = Coque(ETRAVE, ARRIERE, [(LIGNE_Y, LIGNE), (FLOT_Y, 0.0),
                                ([(-91, 9.5), (-70, 12.6), (-40, 13.6), (15, 13.6), (40, 11.4), (60, 7.4), (80, 2.6), (95, .03)], -4.5),
                                ([(-70, .6), (-50, 7.0), (-25, 11.8), (10, 11.8), (35, 8.0), (60, 3.6), (80, .9), (90, .03)], -9.0)], X, [(2, 1.3), (0, 1), (1, 1)])
    c.flancs([(0, 1)]); c.carene(1); c.tableau(0, 2)
    muraille_percee(CRETE, c.P[:, 0, 0], bord, RANGS, BAIES)
    y = [float(bord(POUPE, z)) for z in (LIGNE, ENVOL)]
    P = np.array([[(x, s * a, z) for x, a, z in ((-96.6, y[0], LIGNE), (POUPE, y[1], ENVOL))] for s in (-1, 1)])
    nappe(P, P[..., 1:], 'tableau-haut', 'tableau', (-1, 0, 0))
    # Bulbe, safrans.
    peau([anneau(x, 0, r, r, z - r, z + r * 1.05, 2.0, 12) for x, r, z in ((99.6, 0, -4.6), (99.0, 1.4, -4.6), (96.5, 2.2, -4.8), (92, 2.5, -5.4), (85, 2.2, -6.0))], 'bulbe', 'carene', (1, 2), densite=.2)
    for s in (-1, 1):
        volume([contour_en(-90.5, -86.0, s * 5.2 - .3, s * 5.2 + .3, -8.0), contour_en(-91.5, -85.5, s * 5.2 - .35, s * 5.2 + .35, -2.4)], 'carene', densite=.2, pas=(0, 0))
    ponts(); chateau(); pont_de_charge(); baies()
    return peintres()

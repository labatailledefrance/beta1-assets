# Patrouilleur Antilles-Guyane de 60 m (E-01) : construction et peinture (voir flotte.py). Marques de La Confiance (P733).
#
# Cotes publiques : 60,8 m de long, 9,5 m de large, 3,2 m de tirant d'eau ; le reste est relevé sur des photographies
# (rouf au milieu, passerelle vitrée tout autour, deux embarcations sur leurs rampes de poupe ; approché, à vérifier).
import numpy as np

from coques import *

GENOU, PLAGE, PASSAVANT, ROUF, HAUT = 2.0, 1.95, 4.7, 7.2, 9.75       # hauteurs, de bas en haut
POUPE, PROUE = -30.4, 28.4                                  # au genou ; l'étrave s'élance de 2 m au-dessus
GENOU_Y = [(-30.4, 4.35), (-20, 4.65), (-5, 4.75), (5, 4.7), (11, 4.3), (16.5, 3.4), (21, 2.25), (24.5, 1.2), (27, .42), (28.4, .01)]
FLOT_Y = [(-29.9, 4.05), (-15, 4.4), (0, 4.35), (8, 3.65), (15, 2.4), (20.5, 1.1), (24.5, .35), (26.9, .01)]
ETRAVE = [(-3.2, 21.5), (-1.3, 25.0), (0, 26.9), (GENOU, 28.4)]
ARRIERE = [(-3.2, -24), (-1.3, -29.3), (0, -29.9), (GENOU, POUPE)]
X = [-30.4, -26, -21, -16, -10, -4, 2, 7, 11, 14.5, 18, 21, 23.5, 25.5, 27, 27.9, 28.4]
LIGNES = [(GENOU_Y, GENOU), (FLOT_Y, 0.0),
          ([(-29.3, 3.3), (-15, 4.0), (0, 3.7), (9, 2.3), (17, .9), (25.0, .01)], -1.3),
          ([(-24, .3), (-12, 1.2), (0, 1.2), (10, .5), (21.5, .01)], -3.2)]
# Haut de la muraille, de la poupe à l'étrave.
CRETE = [(POUPE, 3.05), (-10.2, 3.05), (-8.8, PASSAVANT + .06), (9.0, PASSAVANT + .06), (12.0, 5.2), (17, 5.35), (22, 5.6), (25.5, 5.8), (28.4, 6.0)]


def bord(x, z):
    """Demi-largeur de la muraille au-dessus du genou."""
    return lire(GENOU_Y, x) + pchip([POUPE, 0, 9, 16, 22, 26.5, PROUE], [0, 0, .03, .15, .24, .17, 0], x) * (z - GENOU)


def elance(x, z):
    return .5 * (z - GENOU) * np.clip((x - 12) / (PROUE - 12), 0, 1) ** 1.5


def pont_avant(x):
    return 4.15 + .045 * (max(x, 11.0) - 11)


def coque():
    c = Coque(ETRAVE, ARRIERE, LIGNES, X, [(2, 1.4), (0, 1), (0, 1)])
    c.flancs([(0, 1)])
    c.carene(1)
    c.tableau(0, 1)
    muraille_percee(CRETE, X, bord, [GENOU, 3.05, 4.2], pas=(1, 3), centre=4.0, elance=elance)
    y = float(bord(POUPE, 3))
    # Tableau : trois pans, entre eux les deux rampes des embarcations.
    for a, b in ((-y, -3.75), (-.55, .55), (3.75, y)):
        quad((POUPE, a, GENOU), (POUPE, b, GENOU), (POUPE, b, 3.05), (POUPE, a, 3.05), (-1, 0, 0), 'tableau')
        quad((POUPE + .15, a, PLAGE), (POUPE + .15, b, PLAGE), (POUPE + .15, b, 3.05), (POUPE + .15, a, 3.05), (1, 0, 0), 'pavois', (0, 0))
        quad((POUPE, a, 3.05), (POUPE + .15, a, 3.05), (POUPE + .15, b, 3.05), (POUPE, b, 3.05), (0, 0, 1), 'gris', (0, 0))
    # Face intérieure des pavois : plage arrière, plage avant.
    n = len(NAPPES)
    for x0, x1, bas in ((POUPE, -9.0, lambda x: PLAGE), (11.0, PROUE - .1, pont_avant)):
        A, u = [], []
        for x in [x0, *[v for v in np.linspace(x0, x1, 9)[1:-1]], x1]:
            h, z = float(np.interp(x, *zip(*CRETE))), bas(x)
            b = lambda k, e: (x + float(elance(x, k)) - (.1 if e and x > 24 else 0), max(float(bord(x, k)) - e, .005), k)
            A.append([b(h, 0), b(h, .11), b(z, .11)]); u.append([(x, 0), (x, .11), (x, .11 + h - z)])
        A = np.array(A)
        nappe(A, u, plan_neuf('pavois'), 'pavois', A.mean(1) * (1, 1, 1) + (0, 3, -1), (1, 1), densite=.7)
    symetriser(n)
    pont_entre(POUPE + .1, -8.6, PLAGE, 'pont', bord, densite=.9)
    pont_entre(-8.7, 12.4, PASSAVANT, 'pont', bord, .02, densite=.9)
    pont_entre(11.0, 28.2, pont_avant, 'pont', bord, .08, elance, 3.0, densite=.9)
    quad((-8.7, -4.72, PLAGE), (-8.7, 4.72, PLAGE), (-8.7, 4.72, PASSAVANT), (-8.7, -4.72, PASSAVANT), (-1, 0, 0), 'fronton')
    quad((12.35, -4.2, 4.1), (12.35, 4.2, 4.1), (12.35, 4.2, PASSAVANT), (12.35, -4.2, PASSAVANT), (1, 0, 0), 'gris')
    n = len(NAPPES)
    liston([(x, float(bord(x, GENOU)), GENOU) for x in np.linspace(POUPE, 14, 14)], .2, .12, 'gris')
    symetriser(n)
    for s in (-1, 1):                               # quilles de roulis, safrans
        volume([contour_en(-28.6, -27.3, s * 2.1 - .1, s * 2.1 + .1, -2.7), contour_en(-28.9, -27.1, s * 2.1 - .12, s * 2.1 + .12, -.8)], 'carene', densite=.2, pas=(0, 0))


def superstructures():
    # Rouf sur toute la longueur du milieu, front incliné ; passerelle vitrée tout autour, en surplomb.
    r = lambda e, f: [(-7.4 + e, -3.65 + e), (9.6 - f, -3.65 + e), (12.0 - f, -2.1 + e), (12.0 - f, 2.1 - e), (9.6 - f, 3.65 - e), (-7.4 + e, 3.65 - e)]
    loft([(PASSAVANT, r(0, 0)), (ROUF, r(.06, .75))], 'rouf', 'toit')
    p = lambda e, f: [(1.6 - e, -3.95 - e), (7.6 + f, -3.95 - e), (10.0 + f, -2.3 - e * .5), (10.0 + f, 2.3 + e * .5), (7.6 + f, 3.95 + e), (1.6 - e, 3.95 + e)]
    loft([(ROUF - .12, p(-.05, 0)), (8.3, p(0, .15)), (HAUT - .1, p(-.12, .55))], 'passerelle', dessous='gris')
    loft([(HAUT - .1, p(.2, .85)), (HAUT + .12, p(.28, .95))], 'gris', 'toit-passerelle', dessous='gris')
    garde([(a, b, HAUT + .12) for a, b in p(.1, .75)], h=.85, ferme=True, r=.03)
    garde([(1.4, -3.45, ROUF), (-7.2, -3.45, ROUF), (-7.2, 3.45, ROUF), (1.4, 3.45, ROUF)], h=1.0, r=.03)
    for s in (-1, 1):
        # Cheminées latérales, à l'arrière du rouf.
        k = lambda x0, x1, y0, y1: [(x0, *[s * y0]), (x1, s * y0), (x1, s * y1), (x0, s * y1)][::s]
        loft([(ROUF, k(-6.7, -3.2, 1.6, 3.35)), (9.3, k(-6.5, -4.0, 1.75, 3.2))], 'cheminee', 'suie')
        for x in (-5.9, -4.9):
            tuyau([(x, s * 2.45, 9.1), (x - .1, s * 2.45, 9.8), (x - .55, s * 2.45, 10.3)], .27, 'suie', 10, (2, 2))
        garde([(9.0, s * 4.5, PASSAVANT), (3, s * 4.65, PASSAVANT), (-3, s * 4.65, PASSAVANT), (-8.4, s * 4.62, PASSAVANT)], h=1.05, r=.035)
        for i in range(3):
            radeau(-1.6 + 1.5 * i, s * 2.9, ROUF + .5, .33, 1.2)
        bouee((3.4, s * 3.7, 5.85)); bouee((-6.4, s * 3.7, 5.85))
        mitrailleuse((-2.0 - .9, s * 4.15, PASSAVANT), s * 90, h=1.35)
        escalier((-10.9, s * 3.9, PLAGE), (-8.75, s * 3.9, PASSAVANT), .75, 'gris')
        fouet(-7.0, s * 3.2, ROUF, 6.5, .3, .03); fouet(2.2, s * 3.7, HAUT + .1, 5.0, .15, .028)
    garde([(-8.5, -3.4, PASSAVANT), (-8.5, 3.4, PASSAVANT)], h=1.05, r=.035)
    bloc(-1.9, .3, -.9, .9, ROUF, ROUF + 1.0, 'coffre', densite=.7); champignon(-2.9, .4, ROUF, .28, .75)


def mature():
    z0 = HAUT + .12
    treillis([(z0, 1.9, 5.0, 1.45), (12.9, 2.4, 4.6, 1.05), (15.2, 2.8, 4.2, .7)], .08)
    for z, x0, x1, y in ((12.9, 1.9, 6.2, 1.35), (15.2, 2.2, 5.0, 1.0)):
        bloc(x0, x1, -y, y, z, z + .08, 'gris', 'plancher', dessous='gris', densite=.7)
        garde([(x0 + .05, -y + .05, z + .08), (x1 - .05, -y + .05, z + .08), (x1 - .05, y - .05, z + .08), (x0 + .05, y - .05, z + .08)], h=.75, ferme=True, r=.022)
    radar(5.3, 0, 12.98, 2.2, 14, .45); radar(4.3, 0, 15.28, 1.5, -25, .35)
    barre((3.4, 0, 15.2), (3.4, 0, 19.6), .1, 'mature', 8, r2=.045)
    vergue(3.4, 0, 16.6, 2.2, .06, .9); vergue(3.4, 0, 18.1, 1.1, .045, .6)
    for y, s in ((1.9, 'noire'), (-1.9, 'noire'), (.8, 'clair'), (-.8, 'clair')):
        barre((3.4, y, 16.6), (3.4, y, 16.95), .1, s, 8)
    dome(-.6, 0, 9.35, .95, ROUF + 1.0); dome(2.6, -.75, 13.6, .34, 12.98); dome(2.6, .75, 13.55, .28, 12.98)
    # Conduite de tir et veille optronique, projecteurs.
    barre((7.2, 0, z0), (7.2, 0, z0 + .7), .16, 'mature', 10); boule((7.2, 0, z0 + 1.0), .36, 'clair', 14, (2, 2), -.9)
    barre((7.45, .12, z0 + 1.02), (7.6, .12, z0 + 1.02), .1, 'noire', 10)
    for s in (-1, 1):
        barre((7.0, s * 3.1, z0), (7.0, s * 3.1, z0 + .6), .05, 'mature', 6); barre((6.85, s * 3.1, z0 + .8), (7.25, s * 3.1, z0 + .78), .2, 'clair', 12)
        barre((3.4, s * 2.1, 16.6), (-3.0, s * 2.0, ROUF + .1), .014, 'noire')
    pavillon((2.9, 0, 13.6), (2.2, 0, 17.4), 1.5)


def armement():
    # Affût de 20 mm téléopéré sur sa plateforme, devant le rouf.
    x, z = 15.6, 5.75
    loft([(pont_avant(x) - .05, octogone(x, 0, 1.25)), (z, octogone(x, 0, 1.05))], 'rouf-avant', 'plancher')
    barre((x, 0, z), (x, 0, z + .4), .62, 'gris', 16, pas=(1, 4))
    volume([[(x - .85, -.45, z + .4), (x + .5, -.45, z + .4), (x + .5, .45, z + .4), (x - .85, .45, z + .4)],
            [(x - .7, -.36, z + 1.35), (x + .25, -.36, z + 1.35), (x + .25, .36, z + 1.35), (x - .7, .36, z + 1.35)]], 'coffre', 'coffre', densite=.8)
    barre((x + .2, 0, z + 1.0), (x + 1.0, 0, z + 1.07), .085, 'noire', 10); barre((x + .95, 0, z + 1.065), (x + 2.6, 0, z + 1.2), .042, 'noire', 8)
    bloc(x - .35, x + .15, .45, .8, z + .75, z + 1.25, 'noir', pas=(0, 0), densite=.6)
    garde([(a, b, z) for a, b in octogone(x, 0, 1.0)[1:-1]], h=.6, r=.025)


def materiel():
    z = pont_avant
    # Plage avant : guindeau, bittes, ancres dans leurs écubiers, mât de pavillon.
    bloc(21.0, 22.2, -.6, .6, z(21), z(21) + .75, 'coffre', densite=.7); barre((21.6, -1.0, z(21) + .65), (21.6, 1.0, z(21) + .65), .28, 'noire', 12)
    barre((21.9, 0, z(22) + .5), (26.6, 0, z(26) + .1), .035, 'noire', 4)
    bloc(18.2, 19.2, -.55, .55, z(18), z(18) + .4, 'coffre', pas=(0, 0), densite=.7)
    a = np.array([29.3, 0, 5.75]); barre(a, a + (.25, 0, 2.0), .03, n=4); pavillon(a, a + (.25, 0, 2.0), .9)
    for s in (-1, 1):
        for x in (24.0, 19.5):
            bittes(x, s * (float(bord(x, z(x))) - .55), z(x), .45, .1, .4)
        for x in (-28.6, -12.0):
            bittes(x, s * (float(bord(x, 2)) - .5), PLAGE, .45, .1, .4)
        x = 23.4
        y, e = float(bord(x, 3.7)), float(elance(x, 3.7))
        poutre((x + e - .1, s * (y - .02), 3.0), (x + e + .1, s * (y + .13), 4.0), .2, .2, 'noire', densite=.4, pas=(0, 0))
        poutre((x + e - .55, s * (y + .05), 3.05), (x + e + .4, s * (y - .15), 3.05), .24, .34, 'noire', densite=.4, pas=(0, 0))
    # Plage arrière : deux embarcations sur leurs rampes, qui descendent vers la poupe.
    for s in (-1, 1):
        n = len(NAPPES)
        semi_rigide(-25.6, s * 2.15, 2.35, 7.6, 2.5, True, 'boudin')
        pente(n, -25.6, .055)
        for y in (.95, 3.35):
            poutre((-30.6, s * y, 1.75), (-21.4, s * y, 2.35), .16, .3, 'gris')
        quad((-30.55, s * 2.15 - 1.1, 1.72), (-21.6, s * 2.15 - 1.1, 2.2), (-21.6, s * 2.15 + 1.1, 2.2), (-30.55, s * 2.15 + 1.1, 1.72), (0, 0, 1), 'sombre')
        bloc(-21.3, -20.5, s * 2.15 - .45, s * 2.15 + .45, PLAGE, 2.75, 'coffre', densite=.7); barre((-20.9, s * 2.15 - .5, 2.95), (-20.9, s * 2.15 + .5, 2.95), .22, 'noire', 12)
    # Grue, conteneur, coffres, pavillon de poupe.
    barre((-18.6, 0, PLAGE), (-18.6, 0, 4.6), .4, 'gris', 14, pas=(1, 3))
    A = [(-18.6, 0, 4.4), (-16.2, .5, 6.6), (-12.4, 1.2, 5.6)]
    poutre(A[0], A[1], .38, .46, 'gris'); poutre(A[1], A[2], .3, .36, 'gris'); barre((-18.0, .15, 4.2), (-16.5, .4, 6.0), .1, 'clair', 8)
    barre(A[2], np.array(A[2]) - (0, 0, 1.0), .025, 'noire')
    bloc(-16.2, -10.4, -2.7, -.3, PLAGE + .12, 4.5, 'conteneur')
    for i in range(3):
        bloc(-15.8 + 1.5 * i, -14.6 + 1.5 * i, 2.2, 3.3, PLAGE, PLAGE + .85, 'coffre-clair')
    a, b = np.array([-30.2, 0, 3.05]), np.array([-31.0, 0, 5.7])
    barre(a, b, .03, n=4); pavillon(a, b, 1.5)


def pente(n, x0, k):
    """Incline les nappes posées depuis `n` : la poupe plus basse, de `k` par mètre."""
    for x in NAPPES[n:]:
        x.P = x.P + np.stack([0 * x.P[..., 0], 0 * x.P[..., 0], (x.P[..., 0] - x0) * k], -1)
        if x.sens.ndim > 1:
            x.sens = x.sens + np.stack([0 * x.sens[..., 0], 0 * x.sens[..., 0], (x.sens[..., 0] - x0) * k], -1)


# ---------------------------------------------------------------------------
# Peinture.

def decor(t, x, y, z, cote):
    t.trait(z - GENOU, CLAIR, l=.03, force=.3)
    for a in (13.6, 10.2, 7.4, 4.2, 1.0, -2.4, -5.8):           # hublots de l'entrepont
        t.pose(np.hypot(x - a, z - 3.55) - .27, CLAIR, .7); t.pose(np.hypot(x - a, z - 3.55) - .19, VITRE)
    for a in (-27.2, -22.0, -17.0, -12.4, 14.8, 20.2):          # sabords de décharge et chaumards
        ouverture(t, boite(x, z, a - .5, a + .5, 2.12, 2.4, .08) if a < 0 else boite(x, z, a - .4, a + .4, 4.55, 4.85, .1), 'trou', x, z)
    d = boite(x, z, -7.6, -5.4, 3.95, 4.5, .05)                 # prises d'air des machines
    t.pose(d - .06, CLAIR, .7); t.pose(np.where(np.sin(z * 2 * np.pi / .16) > -.2, d, 9.0), SOMBRE)
    d = poly(x, z, [(24.0, 3.1), (25.4, 3.1), (25.2, 4.35), (24.2, 4.35)])
    t.pose(d - .1, CLAIR, .8); t.pose(d, SOMBRE)
    rouiller(t, .45 * np.exp(-((x - 24.6) / .4) ** 2) * np.clip((3.1 - z) * 2, 0, 1) * np.clip(.4 + bruit(np.stack([x * 4, z * .5, 0 * x], 1), 27), 0, 1))
    for k, a in enumerate(np.arange(-27, 22, 4.7)):             # décharges
        c = .8 + .5 * ((k * .37) % 1)
        t.pose(np.hypot(x - a, z - c) - .06, SOMBRE)
        t.eclat(-.15 * np.exp(-((x - a) / .1) ** 2) * np.clip((c - z) * 4, 0, 1))
    inscrire(t, cote, 'P733', 1.1, x, z, 18.4, 1.75, NOIR * 1.3)
    inscrire(t, cote, 'LA CONFIANCE', .38, x, z, -26.6, 1.2, BLANC, ou=z < 1.9)


def peindre_tableau(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS, flou)
    toles_soudees(t, y + 40, z, 2211, 1.6, 3.0); vieillir(t, q, 2212); coulures(t, y, z, 2213, .8)
    inscrire_droit(t, 'LA CONFIANCE', .42, -y, z, 1.2, NOIR * 1.3)
    for s in (-1, 1):
        ouverture(t, np.hypot(s * y - 2.9, z - .75) - .2, 'trou', y, z)
        t.eclat(-.35 * np.exp(-((s * y - 2.9) / .5) ** 2 - ((z - 1.1) / .5) ** 2))
    t.pose(z - .22, NOIR_MER); t.pose(z, CARENE)
    return t.c


def peintres():
    g = 2201
    pont = np.array((82, 90, 98)) / 255
    return {
        **peintres_de_bord(g),
        **{n: peindre_flanc(c, g, GRIS * 1.04, decor, 2.2, 5.5, noir=.12, rouge=.0, rouille=.7, force=.9) for n, c in (('babord', 1), ('tribord', -1))},
        'tableau': peindre_tableau, 'pont': lambda q, flou: antiderapant(q, flou, g + 41, pont).c,
        'toit-passerelle': lambda q, flou: antiderapant(q, flou, g + 43, pont * .95).c,
        'fronton': murs(g + 45, portes=[(0, [(2.4, PLAGE), (6.6, PLAGE)])], rouille=.6),
        'rouf': murs(g + 47, [('vitre', p, a, a + .75, 5.75, 6.45) for p, L in ((0, 17.0), (4, 17.0)) for a in (3.6, 6.3, 9.0, 11.7)] + [('grille', p, .6, 1.8, 5.4, 6.6) for p in (0, 4)],
                     portes=[(0, [(14.6, PASSAVANT)]), (4, [(1.6, PASSAVANT)]), (5, [(3.2, PASSAVANT)])], rouille=.6),
        'passerelle': murs(g + 49, vitres=[((0, 1, 2, 3, 4, 5), 8.35, 9.5, 1.15)], force=.7, rouille=.3),
        'cheminee': murs(g + 51, [('grille', p, .5, 1.6, 7.6, 8.7) for p in (0, 1, 2, 3)], rouille=.7),
        'rouf-avant': murs(g + 53, rouille=.8), 'suie': gris(NOIR * 1.2, g + 55, 2.0), 'coffre-clair': peindre_coffre,
        'conteneur': murs(g + 57, base=np.array((108, 116, 104)) / 255, toles_=2.6),
    }


def patrouilleur_de_60():
    coque(); superstructures(); mature(); armement(); materiel()
    return peintres()

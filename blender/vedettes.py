# Vedettes (E-01) : construction et peinture (voir flotte.py). Vedette côtière de 32 m aux marques du Géranium (P720),
# vedette de gendarmerie maritime de 20 m aux marques de la Maroni (P692), vedette fluviale de 12 m de la
# Gendarmerie nationale.
#
# Longueurs, largeurs et tirants d'eau publics ou arrondis ; le reste est relevé sur des photographies (approché, à
# vérifier).
import math
import numpy as np

from coques import *

MARQUE = np.array((44, 66, 116)) / 255              # bleu des inscriptions
ROUGE_MER = np.array((176, 36, 40)) / 255
SECOURS = np.array((196, 44, 36)) / 255
TOILE = np.array((44, 54, 84)) / 255


def bande(t, x, z, xc, bas, l, pente=.55):
    """Bande inclinée des embarcations de l'État : bleu vers l'étrave, blanc, rouge ; `l` : sa largeur."""
    s = (x - xc - pente * (z - bas)) / l
    for a, b, c in ((-.5, .12, ROUGE_MER), (.12, .24, BLANC), (.24, .5, MARQUE)):
        t.pose(np.maximum(a - s, s - b) * l, c)


def bord(c, X, retrait=.12, dz=0.0):
    """Points du livet, en dedans de `retrait`, à bâbord."""
    return [(x, max(float(c.livet(x)[0]) - retrait, 0.0), float(c.livet(x)[1]) + dz) for x in X]


def rambarde(c, X, h, r=.022, ecart=1.6, retrait=.12):
    """Garde-corps des deux bords, le long du livet."""
    L = bord(c, X, retrait)
    garde(L, h, ecart, r)
    garde([(x, -y, z) for x, y, z in L], h, ecart, r)


def deux(points, r, sorte, n=4):
    """Barre brisée et sa symétrique."""
    for s in (-1, 1):
        for a, b in zip(points, points[1:]):
            barre((a[0], s * a[1], a[2]), (b[0], s * b[1], b[2]), r, sorte, n)


def defenses(c, X, z, h, ep, sorte='noire'):
    """Liston des deux bords ; `z` : hauteur, ou écart au livet s'il est négatif."""
    n = len(NAPPES)
    P = []
    for x in X:
        y, zl = (float(v) for v in c.livet(x))
        zz = zl + z if z <= 0 else z
        P.append((x, max(c.demi(x, zz), .005), zz))
    liston(P, h, ep, sorte)
    symetriser(n)


def rouf(niveaux, sorte, toit):
    """Volume à six pans : `niveaux` = [(x arrière, x du coin, x du front, demi-largeur, demi-front, z arrière,
    z avant)]. Pans : 0 tribord, 1 à 3 avant, 4 bâbord, 5 arrière."""
    volume([[(a, -y, za), (b, -y, zb), (f, -yf, zb), (f, yf, zb), (b, y, zb), (a, y, za)]
            for a, b, f, y, yf, za, zb in niveaux], sorte, toit)


def hors_bord(x, y, z, k=1.0):
    """Moteur hors-bord : capot, fût, embase et hélice."""
    p = lambda l, b, zz, d=0.0: [(x - l + d, y - b, zz), (x + l * .7 + d, y - b, zz), (x + l * .7 + d, y + b, zz), (x - l + d, y + b, zz)]
    volume([p(.2 * k, .12 * k, z - .35 * k), p(.34 * k, .2 * k, z), p(.38 * k, .23 * k, z + .3 * k), p(.33 * k, .2 * k, z + .52 * k),
            p(.2 * k, .12 * k, z + .6 * k)], 'moteur', 'moteur', pas=(1, 1))
    volume([p(.16 * k, .05 * k, z - 1.15 * k, -.05), p(.17 * k, .08 * k, z - .3 * k)], 'moteur', pas=(0, 0))
    barre((x - .45 * k, y, z - 1.05 * k), (x + .15 * k, y, z - 1.05 * k), .07 * k, 'moteur', 8)
    bloc(x + .15 * k, x + .42 * k, y - .12 * k, y + .12 * k, z - .3 * k, z + .1 * k, 'noir', pas=(0, 0), densite=.6)


def ligne_vitres(t, a, z, pan, fenetres, cadre=GRIS * .72):
    """Vitres trapézoïdales : `fenetres` = [(pan, (a0, a1) en bas, (a0, a1) en haut, z0, z1)]."""
    for i, (p, (a0, a1), (b0, b1), z0, z1) in enumerate(fenetres):
        d = np.where(pan == p, poly(a, z, [(a0, z0), (a1, z0), (b1, z1), (b0, z1)]), 9.0)
        t.pose(d - .06, cadre)
        t.trait(d - .06, CLAIR, l=.025, force=.6)
        t.pose(d, VITRE)
        h = math.sin(i * 91.7 + a0 * 13.1) * 43758.5453
        k = np.clip(.5 - (d + .02) / t.flou, 0, 1) * (.1 + .14 * (h - math.floor(h)) + .28 * np.clip((z - z0) / (z1 - z0), 0, 1) ** 2)
        t.c += (np.array((128, 158, 166), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)


def legende(t, a, z, chaine, h, centre, bas, ou, couleur=MARQUE * .85):
    """Inscription centrée sur l'abscisse `centre` d'un pan de rouf."""
    _, l = texte(chaine, h, ppm=max(60, 40 / h), flou=.01)
    ecrire(t, chaine, h, a, z, centre - l / 2, bas, couleur, ou=ou * 1.0, flou=.01)


def peindre_vedette(q, flou):
    """Pont peint d'antidérapant gris clair, usé aux passages."""
    x, y, _ = q.T
    t = Toile(len(q), np.array((122, 126, 128)) / 255, flou)
    t.eclat(.07 * bruit(q * .5, 1401) + .05 * bruit(q * 7.0, 1402))
    t.trait((x / 1.8 - np.round(x / 1.8)) * 1.8, JOINT, l=.02, force=.3)
    return t.c


# ---------------------------------------------------------------------------
# Vedette côtière de 32 m.

class Cotiere:
    POUPE, PROUE = -14.6, 16.0
    ETRAVE = [(-1.9, 9.6), (-1.0, 12.4), (0, 13.9), (1.5, 15.0), (3.05, 16.0)]
    ARRIERE = [(-1.9, -13.4), (0, -14.5), (2.0, -14.6)]
    LIVET_Y = [(-14.6, 2.65), (-8, 2.95), (0, 3.1), (5, 2.95), (9, 2.45), (12, 1.7), (14.3, .85), (15.5, .28), (16, .01)]
    LIVET_Z = [(-14.6, 1.8), (-5, 1.8), (3, 1.98), (9, 2.4), (16, 3.05)]
    X = [-14.6, -11, -7, -3, 1, 4.5, 7.5, 10, 12, 13.5, 14.7, 15.5, 16]
    LIGNES = [(LIVET_Y, LIVET_Z),
              ([(-14.6, 2.6), (0, 2.85), (5, 2.55), (9, 1.85), (12, 1.05), (14.5, .3), (15.3, .01)],
               [(-14.6, .8), (0, .9), (9, 1.25), (15.3, 1.9)]),
              ([(-14.5, 2.5), (-3, 2.65), (3, 2.3), (7, 1.55), (10.5, .75), (13, .2), (13.9, .01)], 0.0),
              ([(-13.8, 2.2), (-3, 2.2), (3, 1.7), (8, .7), (12.4, .01)], -.8),
              ([(-13.4, .2), (0, .3), (6, .15), (9.6, .01)], -1.9)]
    PONT = 1.8

    def construire(self):
        c = self.c = Coque(self.ETRAVE, self.ARRIERE, self.LIGNES, self.X, [(1, 1.2), (0, 1), (0, 1)])
        c.flancs([(0, 1), (1, 2)], (1, 1))
        c.carene(2)
        c.tableau(0)
        c.pont(self.POUPE, 15.9, 'pont')
        defenses(c, np.linspace(self.POUPE, 15.7, 16), -.08, .16, .1)
        defenses(c, np.linspace(-14.2, -3.0, 6), .75, .12, .08)
        self.superstructure(); self.mature(); self.plage(); self.avant()
        return self.peintres()

    def superstructure(self):
        # Rouf : corps, puis passerelle dont le front descend jusqu'au pont.
        rouf([(-5.7, 1.6, 1.61, 2.3, 2.2, 1.75, 1.8), (-5.7, 1.6, 1.61, 2.12, 2.0, 4.6, 4.7), (-5.7, 1.6, 1.61, 1.95, 1.9, 5.9, 6.0)],
             'rouf', 'toit')
        rouf([(1.5, 7.6, 10.2, 2.3, 1.1, 1.8, 2.2), (1.5, 5.4, 6.9, 2.12, 1.15, 4.7, 4.75), (1.5, 4.3, 5.5, 1.93, 1.1, 6.15, 6.2),
              (1.5, 3.2, 4.1, 1.5, .95, 6.75, 6.75)], 'passerelle', 'toit')
        vitrage([(1.8, 1.65, 6.6), (3.4, 1.55, 6.7), (4.2, .95, 6.7), (4.2, -.95, 6.7), (3.4, -1.55, 6.7), (1.8, -1.65, 6.6)], .42, 1.6)
        L = [(-5.5, y, 5.93) for y in (-1.85, 1.85)]
        garde([(1.3, -1.85, 5.98), L[0], L[1], (1.3, 1.85, 5.98)], .95, 1.5, .022)
        for s in (-1, 1):
            for i in range(3):
                radeau(-4.6 + 1.5 * i, s * 1.35, 6.4, .33, 1.15)
                bloc(-4.9 + 1.5 * i, -4.3 + 1.5 * i, s * 1.35 - .3, s * 1.35 + .3, 5.92, 6.12, 'gris', pas=(0, 0), densite=.5)
            bouee((-.6, s * 2.16, 4.05)); bouee((3.6, s * 2.18, 4.0))
            for x in (-3.6, .9):                    # projecteurs du flanc
                barre((x, s * 1.9, 5.74), (x, s * 2.15, 5.74), .035, 'gris', 4)
                barre((x + .12, s * 2.15, 5.74), (x - .12, s * 2.15, 5.74), .09, 'clair', 8)
        bloc(-3.2, -1.6, -.6, .6, 5.92, 6.7, 'coffre', densite=.7); champignon(-.2, .5, 5.95, .22, .6)
        # Portiques de la grue, derrière le rouf.
        for y0, y1 in ((-1.75, -1.2), (1.2, 1.75)):
            volume([contour_en(-7.2, -6.0, y0, y1, 1.8), contour_en(-6.9, -6.0, y0, y1, 6.7)], 'portique', 'gris')
        barre((-6.4, 1.47, 6.7), (-6.4, 1.47, 7.1), .22, 'gris', 12)
        poutre((-6.4, 1.47, 7.0), (-9.6, .5, 7.5), .22, .3, 'gris'); barre((-9.6, .5, 7.5), (-9.6, .5, 6.2), .02, 'noire')
        bloc(-6.0, -5.68, -.45, .45, 1.8, 3.7, 'porte-arriere', pas=(0, 0))

    def mature(self):
        # Arceau, trépied, vergues.
        for x in (1.0, 2.2):
            deux([(x, 1.65, 6.0), (x - .35, 1.35, 7.9), (x - .45, 1.0, 8.2), (x - .45, 0, 8.25)], .06, 'mature', 8)
        for z, y in ((6.9, 1.5), (7.6, 1.4)):
            deux([(1.0 - (z - 6) * .18, y, z), (2.2 - (z - 6) * .18, y, z)], .04, 'mature')
        bloc(.4, 2.0, -.6, .6, 8.22, 8.3, 'gris', pas=(0, 0), densite=.7)
        radar(1.5, 0, 8.3, 2.0, 12, .35); radar(.7, .3, 8.3, 1.3, -30, .1)
        deux([(.1, 1.0, 8.2), (.2, .06, 10.4)], .05, 'mature', 6); barre((1.2, 0, 8.3), (.25, 0, 10.4), .05, 'mature', 6)
        barre((.2, 0, 8.2), (.2, 0, 13.4), .075, 'mature', 8, r2=.035)
        dome(.75, 0, 10.55, .34, 10.1); barre((.2, 0, 10.15), (.8, 0, 10.15), .05, 'mature', 5)
        vergue(.2, 0, 10.9, 1.35, .045, .5); vergue(.2, 0, 12.2, .8, .035, .7)
        for y, z, s in ((1.35, 11.2, 'feu-rouge'), (-1.35, 11.2, 'feu-vert'), (.6, 12.45, 'noire'), (-.6, 12.45, 'noire')):
            barre((.2, y, z), (.2, y, z + .2), .08, s, 8)
        for s in (-1, 1):
            barre((.2, s * 1.3, 10.9), (-1.5, s * 1.8, 6.0), .01, 'noire')
            fouet(-5.4, s * 1.75, 5.95, 8.4, .5, .028)
        fouet(1.0, -1.7, 6.0, 7.0, .2, .024)
        pavillon((-.2, 0, 9.2), (-.55, 0, 12.0), .9)
        # Projecteur et corne de brume, sur le toit de la passerelle.
        barre((3.0, .7, 6.75), (3.0, .7, 7.05), .06, 'mature', 6); barre((2.85, .7, 7.18), (3.2, .7, 7.18), .16, 'clair', 12)
        barre((2.7, -.7, 6.9), (3.3, -.7, 6.95), .05, 'clair', 8, r2=.13); dome(2.4, 0, 7.25, .16, 6.75)

    def plage(self):
        c = self.c
        semi_rigide(-10.4, 0, 2.05, 5.0, 2.05, True)
        for x in (-11.9, -9.0):
            bloc(x - .08, x + .08, -.75, .75, 1.8, 2.35, 'gris', pas=(0, 0), densite=.5)
        bloc(-13.9, -13.1, -.7, .7, 1.8, 2.5, 'coffre', densite=.7)
        for s in (-1, 1):
            bittes(-13.4, s * 2.2, 1.8, .4, .07, .28); bittes(-6.6, s * 2.5, 1.8, .4, .07, .28)
            barre((-8.0, s * 2.1, 1.8), (-8.0, s * 2.1, 2.5), .28, 'secours', 10)
        mitrailleuse((-7.6, -.6, 1.8), 200, h=1.25)
        # Plateforme basse et son échelle.
        for s in (-1, 1):
            volume([contour_en(-16.0, -14.5, s * 1.3, s * 2.45, -.2), contour_en(-16.0, -14.5, s * 1.3, s * 2.55, .5)], 'gris', 'pont')
            barre((-14.75, s * .9, .3), (-14.75, s * .9, 2.7), .03, 'clair', 6)
        bloc(-15.5, -14.5, -1.3, 1.3, .32, .45, 'gris', 'pont', densite=.7)
        for i in range(5):
            barre((-14.72, -.35, .5 + .27 * i), (-14.72, .35, .5 + .27 * i), .025, 'clair', 4)
        a, b = np.array([-14.4, 1.0, 1.8]), np.array([-15.0, 1.0, 4.1])
        barre(a, b, .025, n=4); pavillon(a, b, 1.1)
        rambarde(c, [-14.4, -10.5, -6.5, -3.5, 0, 3, 6, 8.5, 11, 12.8, 14.4], .95)
        garde([(-14.45, 2.5, 1.8), (-14.45, 1.0, 1.8)], .95, .8, .022); garde([(-14.45, -2.5, 1.8), (-14.45, -1.0, 1.8)], .95, .8, .022)

    def avant(self):
        z = lambda x: float(self.c.livet(x)[1])
        # Mitrailleuse de 12,7 mm sur son socle, guindeau, ancre au davier.
        barre((11.3, 0, z(11.3)), (11.3, 0, z(11.3) + .5), .3, 'gris', 12, pas=(1, 3)); mitrailleuse((11.3, 0, z(11.3) + .5), 0, h=.85)
        bloc(12.6, 13.4, -.35, .35, z(13), z(13) + .45, 'coffre', densite=.7); barre((13.0, -.55, z(13) + .55), (13.0, .55, z(13) + .55), .17, 'clair', 10)
        barre((13.3, 0, z(13) + .5), (15.6, 0, z(15.6) + .12), .03, 'noire', 4)
        poutre((15.2, 0, z(15.2) + .1), (16.35, 0, z(16) + .1), .26, .1, 'gris'); poutre((15.9, 0, 3.0), (16.45, 0, 2.55), .12, .16, 'noire')
        poutre((16.3, -.32, 2.55), (16.3, .32, 2.55), .14, .2, 'noire')
        for s in (-1, 1):
            bittes(13.0, s * .95, z(13), .36, .06, .25)
            deux([(14.4, float(self.c.livet(14.4)[0]) - .12, z(14.4) + .95), (15.7, .05, z(15.7) + 1.0)], .024, 'barre')
        bloc(9.9, 10.7, .5, 1.1, z(10), z(10) + .22, 'coffre', pas=(0, 0), densite=.7)
        a = np.array([15.6, 0, z(15.6)]); barre(a, a + (.15, 0, 1.7), .022, n=4); pavillon(a, a + (.15, 0, 1.7), .8)

    def decor(self, t, x, y, z, cote):
        t.trait(z - lire(self.LIGNES[1][1], x), CLAIR, l=.03, force=.35)
        bande(t, x, z, 6.6, 1.0, 1.75)
        inscrire(t, cote, 'P720', .95, x, z, 11.4, 1.0, NOIR * 1.2)
        inscrire(t, cote, 'GERANIUM', .26, x, z, -12.2, 1.2, BLANC)
        for a in (9.2, 7.95, 4.4, 2.8, .2, -2.0):
            t.pose(np.hypot(x - a, z - 1.35) - .17, CLAIR * .9); t.pose(np.hypot(x - a, z - 1.35) - .12, VITRE)
        for a in np.arange(-13, 8, 3.1):
            t.pose(np.hypot(x - a, z - .45) - .04, SOMBRE)
            t.eclat(-.14 * np.exp(-((x - a) / .07) ** 2) * np.clip((.45 - z) * 6, 0, 1))

    def peintres(self):
        g = 1301
        fr = GRIS * 1.08

        def tableau(q, flou):
            x, y, z = q.T
            t = Toile(len(q), fr, flou)
            vieillir(t, q, g + 3); coulures(t, y, z, g + 4, .9)
            inscrire_droit(t, 'GERANIUM', .3, -y, z, 1.25, BLANC)
            t.pose(z - .15, NOIR_MER); t.pose(z, CARENE)
            return t.c

        def cotes(t, a, z, pan):
            for p, s in ((0, 1), (4, -1)):              # abscisse le long du bord : x = a - 5.7 à tribord
                u = a - 5.7 if s > 0 else 1.6 - a
                ici = pan == p
                legende(t, a, z, 'GENDARMERIE MARITIME', .34, -2.0 + 5.7 if s > 0 else 1.6 + 2.0, 5.12, ici)
                for b, c, z0, z1 in ((-4.3, -3.2, 3.95, 4.3), (-2.7, -1.6, 3.95, 4.3), (-2.0, -1.55, 4.5, 4.8), (.45, 1.05, 3.9, 4.35)):
                    ouverture(t, np.where(ici, boite(u, z, b, c, z0, z1, .06), 9.0), 'vitre', u, z)
                d = np.where(ici, boite(u, z, -5.4, -4.75, 2.6, 4.3, .04), 9.0)
                t.pose(d - .05, GRIS * .8); t.pose(np.where(np.sin(z * 2 * math.pi / .16) > -.2, d, 9.0), np.array((74, 72, 68)) / 255)

        def front(t, a, z, pan):
            # Marches de l'accès au toit, panneau de cale.
            for i in range(7):
                t.pose(np.where(pan == 2, boite(a, z, .72, 1.5, 2.35 + .33 * i, 2.43 + .33 * i, .02), 9.0), GRIS * .62)
            t.pose(np.where(pan == 2, boite(a, z, 1.7, 2.12, 3.5, 4.3, .04), 9.0), VITRE)
            ligne_vitres(t, a, z, pan, [(2, (.1, 2.2), (.1, 2.2), 4.92, 5.98)])
            for p in (1, 3):
                L = float(np.hypot(2.6, 1.2))
                ligne_vitres(t, a, z, pan, [(p, (.2, L - .2), (.2, L - .2), 4.92, 5.98)])
            for p, s in ((0, 1), (4, -1)):
                u = lambda k: k * 6.1 if s > 0 else (1 - k) * 6.1
                for k0, k1, z0, z1 in ((.62, .95, 4.95, 5.95), (.22, .52, 5.0, 5.9)):
                    b = sorted((u(k0), u(k1)))
                    ligne_vitres(t, a, z, pan, [(p, b, b, z0, z1)])
                b = sorted((u(.05), u(.2)))
                d = np.where(pan == p, boite(a, z, b[0], b[1], 2.0, 4.1, .1), 9.0)
                t.pose(d, GRIS * .9); t.trait(d, JOINT * .7, l=.04, force=.9)
        return {
            **peintres_de_bord(g), 'tableau': tableau, 'pont': peindre_vedette, 'toit': peindre_vedette,
            **{n: peindre_flanc(c, g, fr, self.decor, 2.4, 5.0, noir=.12, rouge=.0, rouille=.6, force=.8) for n, c in (('babord', 1), ('tribord', -1))},
            'rouf': murs(g + 41, base=fr, decor=cotes, force=.7, rouille=.5),
            'passerelle': murs(g + 43, base=fr, decor=front, force=.6, rouille=.3),
            'portique': murs(g + 45, base=fr, rouille=.6), 'porte-arriere': murs(g + 47, base=fr, portes=[(3, [(.02, 1.8)])]),
            'secours': gris(SECOURS, g + 49, 1.5), 'feu-rouge': gris(SECOURS * .8, g + 51), 'feu-vert': gris(np.array((30, 104, 70)) / 255, g + 52),
            'vitrage': peindre_vitrage,
        }


# ---------------------------------------------------------------------------
# Vedette de gendarmerie maritime de 20 m.

class Maritime:
    POUPE, PROUE = -10.0, 10.0
    ETRAVE = [(-1.55, 5.4), (-.8, 7.4), (0, 8.55), (1.2, 9.35), (2.65, 10.0)]
    ARRIERE = [(-1.55, -9.4), (0, -9.95), (1.2, -10.0)]
    LIVET_Y = [(-10, 2.35), (-5, 2.6), (0, 2.68), (3.5, 2.4), (6, 1.8), (8, 1.02), (9.3, .4), (10, .01)]
    LIVET_Z = [(-10, 1.2), (-4, 1.25), (0, 1.5), (5, 2.0), (10, 2.7)]
    X = [-10, -7.5, -5, -2.5, 0, 2, 4, 5.7, 7, 8.2, 9.1, 9.7, 10]
    LIGNES = [(LIVET_Y, LIVET_Z),
              ([(-9.95, 2.2), (-3, 2.35), (1, 2.1), (4, 1.35), (6.5, .6), (8, .15), (8.55, .01)], 0.0),
              ([(-9.7, 1.9), (-2, 1.9), (2, 1.35), (5, .55), (7.4, .01)], -.6),
              ([(-9.4, .15), (0, .22), (3.5, .12), (5.4, .01)], -1.55)]

    def construire(self):
        c = self.c = Coque(self.ETRAVE, self.ARRIERE, self.LIGNES, self.X, [(2, 1.35), (0, 1), (0, 1)])
        c.flancs([(0, 1)], (1, 1), trous=None)
        c.carene(1); c.tableau(0)
        c.pont(self.POUPE, 9.93, 'pont')
        defenses(c, np.linspace(self.POUPE, 9.8, 14), -.1, .17, .1)
        defenses(c, np.linspace(-9.8, -6.6, 3), .42, .12, .08)
        self.cabine(); self.superieur(); self.plage(); self.avant()
        return self.peintres()

    def cabine(self):
        # Vitres penchées vers l'avant, sous un capot bombé qui forme le parapet du poste supérieur.
        rouf([(-2.4, 3.9, 5.7, 2.05, .95, 1.3, 1.95), (-2.2, 3.9, 5.15, 2.0, 1.0, 2.9, 3.0), (-1.9, 3.9, 5.4, 1.95, 1.05, 3.85, 3.95)],
             'cabine', 'toit')
        rouf([(-2.1, 3.95, 5.5, 2.05, 1.1, 3.83, 3.93), (-2.1, 3.9, 5.4, 2.05, 1.08, 4.0, 4.1), (.7, 2.2, 2.6, 1.55, .85, 4.75, 4.7)],
             'capot', 'capot-toit')
        quad((-2.1, -1.9, 4.02), (.8, -1.9, 4.05), (.8, 1.9, 4.05), (-2.1, 1.9, 4.02), (0, 0, 1), 'pont', densite=.8)

    def superieur(self):
        # Poste supérieur : toit rigide sur montants, sièges, pupitre.
        for x, y, x1 in ((1.9, 1.35, 1.6), (-.6, 1.6, -.6), (-1.9, 1.6, -1.9)):
            deux([(x, y, 4.05), (x1, 1.5, 6.0)], .045, 'gris', 6)
        volume([contour(-2.3, 2.1, 1.7, (5.98, 5.98)), contour(-2.4, 2.2, 1.78, (6.06, 6.06)), contour(-2.2, 1.9, 1.5, (6.16, 6.16))],
               'gris', 'toit', dessous='gris')
        bloc(.9, 1.5, -.9, .9, 4.05, 5.05, 'pupitre', 'noir', densite=.8)
        for y in (-.55, .55):
            barre((.1, y, 4.05), (.1, y, 4.75), .05, 'noire', 6); bloc(-.15, .35, y - .25, y + .25, 4.75, 4.88, 'noir', pas=(0, 0), densite=.6)
            bloc(-.25, -.12, y - .25, y + .25, 4.85, 5.45, 'noir', pas=(0, 0), densite=.6)
        for s in (-1, 1):
            radeau(.0, s * 1.75, 4.55, .3, 1.1)
            garde([(-2.0, s * 1.85, 4.03), (.6, s * 1.85, 4.05)], .95, 1.2, .02)
        garde([(-2.05, -1.8, 4.03), (-2.05, .3, 4.03)], .95, 1.0, .02)
        # Mât, derrière le poste.
        barre((-1.9, 0, 4.0), (-1.9, 0, 9.0), .13, 'mature', 10, pas=(1, 3), r2=.09); barre((-1.9, 0, 9.0), (-1.9, 0, 11.6), .06, 'mature', 8, r2=.03)
        for z in np.arange(6.4, 9.0, .32):
            barre((-2.04, -.16, z), (-2.04, .16, z), .016, 'mature')
        vergue(-1.9, 0, 9.0, .95, .04, .7); vergue(-1.9, 0, 10.4, .5, .03, .5)
        barre((-1.9, 0, 7.1), (-1.0, 0, 7.1), .05, 'mature', 5); dome(-.95, 0, 7.5, .3, 7.1)
        radar(-.2, 0, 6.15, 1.5, 15, .25)
        for y, z, s in ((.95, 9.3, 'feu-rouge'), (-.95, 9.3, 'feu-vert'), (0, 11.55, 'clair')):
            barre((-1.9, y, z), (-1.9, y, z + .16), .06, s, 8)
        for x, y, h in ((.9, 1.35, 5.2), (.9, -1.35, 4.6), (-2.2, 1.5, 3.6)):
            fouet(x, y, 6.1, h, .15, .022)
        for x, y in ((1.4, .6), (1.4, -.6), (.6, .9)):
            dome(x, y, 6.42, .11, 6.14)
        for s in (-1, 1):
            barre((-1.9, s * .9, 9.0), (-2.2, s * 1.7, 6.1), .01, 'noire')
        pavillon((-2.05, 0, 7.6), (-2.3, 0, 10.0), .8)
        escalier((-3.6, .9, 1.35), (-2.35, .9, 4.0), .6, 'gris')

    def plage(self):
        # Capot des moteurs, embarcation dans sa rampe, arceaux, bouées.
        bloc(-5.7, -4.5, -.85, .85, 1.2, 2.35, 'moteurs', 'toit', densite=.9)
        semi_rigide(-7.7, 0, .98, 3.9, 1.65, True)
        for s in (-1, 1):
            bloc(-9.7, -6.0, s * 1.05 - .05, s * 1.05 + .05, 1.18, 1.62, 'gris', pas=(1, 1), densite=.7)
            boule((-8.9, s * 1.75, 1.6), .3, 'secours', 12); boule((-6.6, s * 1.75, 1.6), .3, 'secours', 12)
            bittes(-9.4, s * 1.9, 1.22, .3, .05, .22); bittes(-4.0, s * 2.2, 1.27, .3, .05, .22)
            deux([(-9.6, 1.15, 1.2), (-9.6, 1.15, 2.6), (-8.9, 1.15, 2.7), (-6.4, 1.15, 2.7), (-6.0, 1.15, 1.25)], .032, 'barre', 6)
        barre((-9.6, -1.15, 2.6), (-9.6, 1.15, 2.6), .032, 'barre', 6); barre((-6.4, -1.15, 2.7), (-6.4, 1.15, 2.7), .032, 'barre', 6)
        bloc(-2.42, -2.25, 1.25, 1.75, 2.0, 3.3, 'secours', pas=(0, 0), densite=.7)
        a, b = np.array([-9.8, 1.5, 1.2]), np.array([-10.3, 1.5, 3.1])
        barre(a, b, .022, n=4); pavillon(a, b, .85)
        rambarde(self.c, [-9.8, -6.5, -4, -1.5, 1, 3.4, 5.6, 7.3, 8.8], .85, .02, 1.3, .1)
        bloc(-10.7, -9.95, -2.0, 2.0, .12, .24, 'gris', 'pont', densite=.7)

    def avant(self):
        z = lambda x: float(self.c.livet(x)[1])
        barre((6.6, 0, z(6.6)), (6.6, 0, z(6.6) + .45), .22, 'gris', 12, pas=(1, 3)); mitrailleuse((6.6, 0, z(6.6) + .45), 0, h=.7)
        bloc(7.7, 8.2, -.25, .25, z(8), z(8) + .3, 'coffre', pas=(0, 0), densite=.7); barre((8.0, -.35, z(8) + .36), (8.0, .35, z(8) + .36), .12, 'clair', 10)
        poutre((9.3, 0, z(9.3) + .08), (10.3, 0, 2.78), .2, .08, 'gris'); poutre((9.9, 0, 2.72), (10.35, 0, 2.35), .09, .12, 'noire')
        poutre((10.2, -.25, 2.34), (10.2, .25, 2.34), .11, .16, 'noire')
        boule((5.7, .75, z(5.7) + .22), .24, 'secours', 12)
        for s in (-1, 1):
            bittes(7.8, s * .8, z(7.8), .3, .05, .22)
        y = float(self.c.livet(8.8)[0]) - .1
        deux([(8.8, y, z(8.8) + .85), (9.8, .05, z(9.8) + .85)], .022, 'barre')
        a = np.array([9.6, 0, z(9.6)]); barre(a, a + (.12, 0, 1.4), .018, n=4); pavillon(a, a + (.12, 0, 1.4), .6)

    def decor(self, t, x, y, z, cote):
        bande(t, x, z, 3.7, .6, 1.5)
        inscrire(t, cote, 'P692', .72, x, z, 7.0, .95, NOIR * 1.2)
        inscrire(t, cote, 'MARONI', .24, x, z, -5.2, .72, BLANC)
        for a in np.arange(-8, 5, 2.6):
            t.pose(np.hypot(x - a, z - .35) - .035, SOMBRE)
            t.eclat(-.14 * np.exp(-((x - a) / .06) ** 2) * np.clip((.35 - z) * 6, 0, 1))
        c = np.hypot(x + 8.4, z - .24)
        t.trait(c - .13, NOIR, l=.035, force=.9)

    def peintres(self):
        g = 1351
        fr = GRIS * 1.1

        def tableau(q, flou):
            x, y, z = q.T
            t = Toile(len(q), fr, flou)
            vieillir(t, q, g + 3); coulures(t, y, z, g + 4, .8)
            for s in (-1, 1):
                ouverture(t, np.hypot(y - s * 1.6, z - .55) - .14, 'trou', y, z)
            inscrire_droit(t, 'MARONI', .26, -y, z, .62, BLANC)
            t.pose(z - .1, NOIR_MER); t.pose(z, ROUGE_MER * .8)
            return t.c

        def cabine(t, a, z, pan):
            L = [6.3, float(np.hypot(1.8, 1.1)), 2.1, float(np.hypot(1.8, 1.1)), 6.3]
            cadre = GRIS * .4
            for p in (1, 2, 3):
                ligne_vitres(t, a, z, pan, [(p, (.1, L[p] - .1), (.08, L[p] - .08), 3.04, 3.84)], cadre)
            for p, s in ((0, 1), (4, -1)):
                u = a if s > 0 else 6.3 - a                 # de l'arrière à l'avant
                ici = np.where(pan == p, -9.0, 9.0)
                for a0, a1 in ((1.45, 2.35), (2.45, 3.35), (3.45, 4.35), (4.45, 5.3)):
                    ligne_vitres(t, u, z, pan, [(p, (a0, a1), (a0, a1), 3.04, 3.8)], cadre)
                d = np.maximum(boite(u, z, 5.45, 6.15, 1.8, 3.8, .1), ici)
                t.pose(d, fr * .94); t.trait(d, JOINT * .7, l=.035, force=.9)
                t.pose(np.maximum(boite(u, z, 5.6, 6.0, 3.15, 3.65, .05), ici), VITRE)
                legende(t, a, z, 'GENDARMERIE MARITIME', .25, 3.35 if s > 0 else 6.3 - 3.35, 2.5, pan == p)
                d = np.maximum(boite(u, z, .35, 1.2, 1.7, 3.3, .04), ici)       # prise d'air des moteurs
                t.pose(d - .04, GRIS * .8); t.pose(np.where(np.sin(z * 2 * math.pi / .15) > -.2, d, 9.0), np.array((92, 88, 80)) / 255)
        return {
            **peintres_de_bord(g, ROUGE_MER * .8), 'tableau': tableau, 'pont': peindre_vedette, 'toit': peindre_vedette,
            **{n: peindre_flanc(c, g, fr, self.decor, 2.4, 4.0, noir=.1, rouge=.02, carene=ROUGE_MER * .8, rouille=.5, force=.8)
               for n, c in (('babord', 1), ('tribord', -1))},
            'cabine': murs(g + 41, base=fr, decor=cabine, force=.6, rouille=.4, portes=[(5, [(1.6, 1.3)])]),
            'capot': murs(g + 43, base=fr * 1.03, force=.4, rouille=.1), 'capot-toit': gris(fr * 1.03, g + 44, 1.4),
            'pupitre': murs(g + 45, base=fr * .9), 'moteurs': murs(g + 47, [('grille', p, .15, 1.0, 1.4, 2.1) for p in (0, 1, 2, 3)], base=fr, rouille=.4),
            'secours': gris(SECOURS, g + 49, 1.5), 'feu-rouge': gris(SECOURS * .8, g + 51), 'feu-vert': gris(np.array((30, 104, 70)) / 255, g + 52),
        }


# ---------------------------------------------------------------------------
# Vedette fluviale de 12 m.

COQUE_BLANCHE = np.array((222, 223, 218)) / 255


class Fluviale:
    POUPE, PROUE = -5.4, 6.0
    ETRAVE = [(-.65, 2.9), (-.3, 4.1), (0, 4.75), (.8, 5.5), (1.6, 6.0)]
    ARRIERE = [(-.65, -5.2), (0, -5.32), (1.2, -5.4)]
    LIVET_Y = [(-5.4, 1.6), (-2, 1.78), (1, 1.76), (3, 1.42), (4.6, .85), (5.6, .28), (6, .01)]
    LIVET_Z = [(-5.4, .98), (-1, 1.0), (2.5, 1.22), (6, 1.62)]
    X = [-5.4, -3.6, -1.8, 0, 1.4, 2.6, 3.7, 4.6, 5.3, 5.75, 6]
    LIGNES = [(LIVET_Y, LIVET_Z),
              ([(-5.38, 1.5), (0, 1.6), (2, 1.3), (3.8, .65), (5, .12), (5.35, .01)], [(-5.38, .28), (0, .32), (5.35, .7)]),
              ([(-5.32, 1.38), (-1, 1.42), (1.5, 1.05), (3.3, .5), (4.4, .1), (4.75, .01)], 0.0),
              ([(-5.2, .08), (0, .12), (2, .08), (2.9, .01)], -.65)]
    SOLE = .38                                      # plancher du cockpit

    def construire(self):
        c = self.c = Coque(self.ETRAVE, self.ARRIERE, self.LIGNES, self.X, [(1, 1.3), (0, 1), (0, 1)])
        c.flancs([(0, 1), (1, 2)], (1, 1))
        c.carene(2, densite=.4); c.tableau(0)
        defenses(c, np.linspace(self.POUPE, 5.85, 12), -.06, .09, .05, 'defense')
        self.cockpit(); self.timonerie(); self.accastillage()
        return self.peintres()

    def cockpit(self):
        # Plat-bord, hiloires et plancher de l'arrière ; pont et rouf bas de l'avant.
        c = self.c
        X = np.array([-5.4, -3.6, -1.8, -.4])
        y, z = c.livet(X)
        yi = y - .3
        A = np.stack([np.stack([X, y, z], 1), np.stack([X, yi, z + .02], 1), np.stack([X, yi - .03, 0 * X + self.SOLE], 1)], 1)
        nappe(A, [[(a, 0), (a, .3), (a, .95)] for a in X], 'hiloire', 'coque-claire', np.stack([X, y + 3, z - 3], 1), (1, 1), miroir=True)
        P = np.stack([np.stack([X, s * (yi - .03), 0 * X + self.SOLE], 1) for s in (-1, 1)], 1)
        nappe(P, P[..., :2], 'sole', 'sole', (0, 0, 1), (3, 1))
        Y = float(yi[0])
        bloc(-5.4, -4.95, -Y, Y, self.SOLE, 1.0, 'coque-claire', densite=.9)
        c.pont(-.4, 5.95, 'coque-claire', densite=1.0, pas=(1, 1))
        quad((-.4, -1.45, self.SOLE), (-.4, 1.45, self.SOLE), (-.4, 1.45, 1.05), (-.4, -1.45, 1.05), (-1, 0, 0), 'coque-claire')
        rouf([(-.4, 3.4, 4.75, 1.32, .42, .95, 1.3), (-.4, 3.1, 4.3, 1.2, .36, 1.42, 1.58), (-.4, 2.9, 4.0, 1.02, .28, 1.5, 1.66)],
             'rouf', 'rouf-toit')
        bloc(3.0, 3.6, -.3, .3, 1.6, 1.71, 'verriere', pas=(0, 0))

    def timonerie(self):
        x = lambda z: 1.75 - (z - 1.5) * .85            # pare-brise incliné
        P = lambda z, y, e=0: [(-1.2, -y, z), (x(z) - .55, -y, z), (x(z), -y * .62, z), (x(z), y * .62, z), (x(z) - .55, y, z), (-1.2, y, z)]
        bloc(-1.2, 1.0, -1.25, 1.25, self.SOLE, 1.43, 'coque-claire', densite=.6)
        volume([P(1.42, 1.24), P(1.72, 1.22), P(2.72, 1.05)], 'timonerie')
        volume([[(u - .06 * (u < 0), v * 1.1, w) for u, v, w in P(2.7, 1.05)], [(u + (.22 if u > 0 else -.55), v * 1.14, 2.76) for u, v, w in P(2.7, 1.05)],
                [(u + (.12 if u > 0 else -.45), v * 1.0, 2.88) for u, v, w in P(2.7, 1.05)]], 'coque-claire', 'coque-claire', dessous='coque-claire')
        # Fond, ouvert sur le cockpit : rideau relevé d'un côté.
        for a, b, sorte in ((-1.05, -.4, 'toile'), (.62, 1.05, 'toile'), (-.4, .62, 'dedans')):
            quad((-1.22, a, .5), (-1.22, b, .5), (-1.22, b, 2.72), (-1.22, a, 2.72), (-1, 0, 0), sorte)
        for s in (-1, 1):
            barre((-1.5, s * 1.12, 1.0), (-1.45, s * 1.05, 2.75), .025, 'chrome', 6)
        # Radar, gyrophare, projecteurs, antennes.
        barre((-.5, 0, 2.86), (-.5, 0, 3.05), .12, 'coque-claire', 10); barre((-.5, 0, 3.05), (-.5, 0, 3.24), .29, 'coque-claire', 16, r2=.24)
        deux([(-1.2, .85, 2.85), (-1.25, .7, 3.3), (-1.25, 0, 3.34)], .024, 'chrome', 6)
        barre((-1.25, .35, 3.34), (-1.25, .35, 3.5), .07, 'gyrophare', 10); barre((-1.25, -.35, 3.34), (-1.25, -.35, 3.52), .035, 'coque-claire', 8)
        fouet(-1.3, .8, 2.85, 2.6, .5, .014); fouet(-1.3, -.8, 2.85, 2.0, .4, .014)
        for y in (-.45, .45):
            barre((.58, y, 2.93), (.74, y, 2.93), .07, 'chrome', 10)
        a, b = np.array([-1.3, 0, 3.3]), np.array([-1.55, 0, 4.3]); barre(a, b, .012, n=4)

    def accastillage(self):
        c = self.c
        hors_bord(-5.72, .52, 1.0, .95); hors_bord(-5.72, -.52, 1.0, .95)
        # Balcon avant, mains courantes, taquets, défenses, banquette et coffre.
        L = bord(c, [.8, 2.2, 3.5, 4.7, 5.6], .1)
        for s in (-1, 1):
            G = [(x + .12 * i, s * y, z + (.12 if i == 0 else .5)) for i, (x, y, z) in enumerate(L)]
            for a, b in zip(G, G[1:]):
                barre(a, b, .018, 'chrome', 5)
            for (x, y, z), g in zip(L[1:], G[1:]):
                barre((x, s * y, z), g, .015, 'chrome', 5)
            barre(G[-1], (6.15, 0, 2.12), .018, 'chrome', 5)
            for x in (-4.9, 1.2, 4.4):
                y, z = (float(v) for v in c.livet(x))
                barre((x - .1, s * (y - .15), z + .06), (x + .1, s * (y - .15), z + .06), .02, 'chrome', 5)
            for x in (-5.1, .95, 3.2):
                y, z = (float(v) for v in c.livet(x))
                boudin = [(0, .03), (.05, .1), (.12, .125), (.5, .125), (.57, .1), (.62, .03)]
                for (h0, r0), (h1, r1) in zip(boudin, boudin[1:]):
                    barre((x, s * (y + .16), z - .28 - h0), (x, s * (y + .16), z - .28 - h1), r0, 'coque-claire', 10, r2=r1)
                barre((x, s * (y - .1), z + .03), (x, s * (y + .16), z - .28), .012, 'noire', 4)
            barre((-1.1, s * 1.18, 1.95), (.9, s * 1.2, 1.7), .014, 'chrome', 4)
        bloc(-4.9, -4.3, -.9, .9, self.SOLE, .82, 'sellerie', densite=.8)
        for y in (-.55, .55):
            barre((-1.75, y, self.SOLE), (-1.75, y, .95), .06, 'chrome', 8); bloc(-2.0, -1.5, y - .24, y + .24, .95, 1.07, 'sellerie', densite=.7)
            bloc(-2.06, -1.94, y - .24, y + .24, 1.05, 1.6, 'sellerie', densite=.7)
        barre((-3.1, 0, self.SOLE), (-3.1, 0, .75), .07, 'noire', 8); mitrailleuse((-3.1, 0, self.SOLE + .35), 180, h=1.0)
        bouee((-1.27, .85, 1.95), 0, .27)
        # Ancre au davier, pavillon.
        poutre((5.5, 0, 1.63), (6.2, 0, 1.68), .14, .05, 'chrome'); poutre((5.95, 0, 1.62), (6.22, 0, 1.38), .05, .08, 'chrome'); poutre((6.12, -.14, 1.36), (6.12, .14, 1.36), .06, .1, 'chrome')
        a, b = np.array([-5.2, 1.2, 1.0]), np.array([-5.55, 1.2, 2.1])
        barre(a, b, .014, n=4); pavillon(a, b, .6)

    def decor(self, t, x, y, z, cote):
        t.trait(z - lire(self.LIGNES[1][1], x), JOINT, l=.02, force=.35)
        bande(t, x, z, 1.9, .5, 1.15, .75)
        inscrire(t, cote, 'GENDARMERIE NATIONALE', .3, x, z, -2.0, .48, MARQUE * .8, flou=.008)

    def peintres(self):
        g = 1391

        def tableau(q, flou):
            x, y, z = q.T
            t = Toile(len(q), COQUE_BLANCHE, flou)
            vieillir(t, q, g + 3, .5)
            inscrire_droit(t, 'GENDARMERIE', .15, -y, z, .72, MARQUE * .8)
            t.pose(z - .04, MARQUE * .6)
            return t.c

        def coque(q, flou):
            t = Toile(len(q), COQUE_BLANCHE, flou)
            t.eclat(.035 * bruit(q * 1.2, g + 5) + .02 * bruit(q * 6.0, g + 6))
            return t.c

        def sole(q, flou):
            x, y, _ = q.T
            t = Toile(len(q), np.array((150, 152, 150)) / 255, flou)
            t.eclat(.06 * bruit(q * 1.5, g + 7) + .05 * bruit(q * 14, g + 8))
            t.trait(boite(x, y, -4.2, -2.4, -.6, .6, .05), JOINT, l=.02, force=.7)
            return t.c

        def rouf_(t, a, z, pan):
            for p, s in ((0, 1), (4, -1)):
                u = a if s > 0 else 3.8 - a
                t.pose(np.where(pan == p, boite(u, z, 1.9, 2.9, 1.18, 1.36, .07), 9.0), VITRE)

        def timonerie(t, a, z, pan):
            Lc = 2.4
            cadre = np.array((92, 96, 98)) / 255
            for p in (1, 2, 3):
                l = {1: .72, 2: 1.54, 3: .72}[p]
                ligne_vitres(t, a, z, pan, [(p, (.05, l - .05), (.05, l - .05), 1.78, 2.66)], cadre)
            for p, s in ((0, 1), (4, -1)):
                u = a if s > 0 else Lc - a
                ligne_vitres(t, u, z, pan, [(p, (.1, 1.12), (.1, 1.12), 1.78, 2.62), (p, (1.2, 2.32), (1.2, 2.32), 1.78, 2.62)], cadre)

        def toile(q, flou):
            t = Toile(len(q), TOILE, flou)
            t.eclat(.16 * np.sin(q[:, 1] * 38 + 2 * bruit(q * .8, g + 9)) + .06 * bruit(q * 5, g + 10))
            return t.c
        propre = {'force': .35, 'rouille': 0.0, 'base': COQUE_BLANCHE}
        blanche = lambda c: peindre_flanc(c, g, COQUE_BLANCHE, self.decor, 9.0, 60.0, noir=.05, rouge=.02, carene=MARQUE * .6, rouille=0.0, force=.35)
        return {
            **peintres_de_bord(g, MARQUE * .6), 'tableau': tableau, 'coque-claire': coque, 'rouf-toit': coque, 'sole': sole,
            'babord': blanche(1), 'tribord': blanche(-1),
            'rouf': murs(g + 41, decor=rouf_, **propre), 'timonerie': murs(g + 43, decor=timonerie, **propre),
            'dedans': gris(SOMBRE * 1.1, g + 45, 1.2), 'toile': toile, 'verriere': gris(VITRE * 1.3, g + 46), 'defense': gris(TOILE, g + 47, 1.2),
            'chrome': gris(np.array((172, 176, 178)) / 255, g + 48), 'moteur': gris(np.array((168, 171, 173)) / 255, g + 49, 1.2),
            'gyrophare': gris(np.array((40, 84, 190)) / 255, g + 50), 'sellerie': gris(np.array((66, 72, 88)) / 255, g + 51, 1.2),
        }


def vedette(genre):
    return lambda: genre().construire()

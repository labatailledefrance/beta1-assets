# Navires de commerce (E-01) : construction et peinture (voir flotte.py).
#
# Vraquier de 190 m (type « supramax ») : 32 m de large, 11 m de tirant d'eau, cinq cales, quatre grues de pont.
# Pétrolier de 250 m (type « aframax ») : 44 m de large, 15 m de tirant d'eau, rampe de chargement au milieu.
# Navires d'invention, sans modèle précis : proportions et détails relevés sur des photographies de navires de ces
# types.
import math
import numpy as np

from ancres import ancre
from coques import *

# `ancre` : l'écubier (recul depuis l'étrave, hauteur au-dessus du livet) et la hauteur de l'ancre.
VERSIONS = {
    'vraquier': dict(
        L=190.0, B=32.2, T=11.0, F=6.8, G=2.9, coque_=(128, 36, 38), pont=(84, 98, 90), nom='PENMARCH', marque=(236, 232, 222),
        bande=(36, 72, 128), logis=(-81.0, -67.0, 10.6), etages=5, ancre=(8.0, .3, 3.0)),
    'petrolier': dict(
        L=250.0, B=44.0, T=15.0, F=7.4, G=3.0, coque_=(44, 47, 52), pont=(118, 50, 40), nom='CHASSIRON', marque=(226, 228, 224),
        bande=(176, 40, 36), logis=(-108.0, -91.0, 14.5), etages=5, ancre=(10.5, .3, 3.5)),
}
PORT = 'MARSEILLE'
ETAGE = 2.8
CREME = np.array((206, 190, 150)) / 255


def treuil(x, y, z, k, s):
    """Treuil d'amarrage posé en z, à l'échelle `k` : deux tambours, dont un garni de son aussière, poupée du côté `s`."""
    def tour(profil, sorte, n=20, pas=(1, 3)):
        t = np.linspace(0, 2 * math.pi, n + 1)
        peau([np.stack([x + k * r * np.cos(t), 0 * t + y + s * k * a, z + k * (1.3 + r * np.sin(t))], 1) for a, r in profil],
             plan_neuf('treuil'), sorte, pas, densite=.8)
    bloc(x - 1.0 * k, x + 1.0 * k, y - 1.95 * k, y + 1.95 * k, z, z + .5 * k, 'apparaux', densite=.6)
    tour([(-1.88, .002), (-1.88, .95), (-1.72, .95), (-1.72, .5), (-.08, .5), (-.08, .95), (.08, .95), (.08, .5), (1.72, .5), (1.72, .95),
          (1.88, .95), (1.88, .002)], 'apparaux')
    tour([(.09, .5), (.09, .76), (1.71, .76), (1.71, .5)], 'aussiere')
    tour([(1.88, .2), (1.98, .22), (2.04, .42), (2.1, .42), (2.22, .28), (2.42, .28), (2.54, .42), (2.6, .42), (2.62, .002)], 'apparaux', 14, (0, 0))


class Cargo:
    def __init__(self, v):
        self.__dict__.update(VERSIONS[v], genre=v)
        h, b, F, T = self.L / 2, self.B / 2, self.F, self.T
        self.h, self.b, self.haut = h, b, F + self.G
        k = self.L / 190                                # les formes des extrémités suivent la longueur
        x = lambda l: [(-h + a * k if s < 0 else h - a * k, y * b) for s, a, y in l]
        self.gaillard = h - 20 * k                      # début du gaillard d'avant
        etrave = [(-T, h - 12 * k), (-T * .5, h - 9 * k), (0, h - 6.5 * k), (F * .5, h - 5.2 * k), (F, h - 2.6 * k),
                  (self.haut, h)]
        arriere = [(-T, -h + 19 * k), (-T * .55, -h + 14 * k), (-2.5, -h + 7 * k), (0, -h + 2.2 * k), (2.0, -h + .3),
                   (self.haut, -h)]
        livet_y = x([(-1, 0, .78), (-1, 6, .90), (-1, 15, .985), (-1, 24, 1), (1, 30, 1), (1, 21, .985), (1, 14, .90),
                     (1, 8.5, .74), (1, 5, .57), (1, 2.4, .38), (1, .8, .2), (1, 0, .001)])
        livet_z = [(-h, F), (self.gaillard - 5.5, F), (self.gaillard - .3, self.haut - .15), (self.gaillard + 2, self.haut),
                   (h, self.haut + .3)]
        flot = x([(-1, 2.2, .42), (-1, 14, .80), (-1, 32, 1), (1, 42, 1), (1, 28, .90), (1, 18, .67), (1, 11.5, .38),
                  (1, 8, .15), (1, 6.5, .001)])
        bouchain = x([(-1, 14, .08), (-1, 26, .45), (-1, 48, .97), (1, 52, .97), (1, 34, .70), (1, 20, .34), (1, 9, .001)])
        quille = x([(-1, 19, .01), (-1, 34, .3), (-1, 58, .86), (1, 60, .86), (1, 40, .5), (1, 24, .15), (1, 12, .001)])
        X = [-h, -h + 4 * k, -h + 9 * k, -h + 16 * k, -h + 25 * k, -h + 45 * k, 0, h - 45 * k, h - 33 * k,
             self.gaillard - 5.5, self.gaillard - 2.8, self.gaillard - .3]
        X += [h - a * k for a in (17, 14, 11, 8.5, 6.5, 4.8, 3.4, 2.2, 1.3, .6, .2)] + [h]
        self.c = Coque(etrave, arriere, [(livet_y, livet_z), (flot, 0.0), (bouchain, -T * .6), (quille, -T)], X,
                       [(3, 1.7), (0, 1), (0, 1)])
        self.c.P[-1, :, 1] = 0          # étrave fermée : les deux flancs s'y rejoignent

    def coque(self):
        c, h, F = self.c, self.h, self.F
        c.flancs([(0, 1)], (1, 1))      # le ressaut du gaillard se voit de loin
        c.carene(1, densite=.12)
        c.tableau(0, 2)
        c.pont(-h, self.gaillard, 'pont', plat=F, densite=.8)
        i = len(NAPPES)
        c.pont(self.gaillard, h, 'gaillard', dz=1.05, retrait=.15, densite=.8, pas=(1, 1))
        c.pavois(self.gaillard + .1, h, 1.05, .15, 'interieur', pas=(1, 1))
        c.pavois(self.gaillard - 5.4, self.gaillard + .1, self.G * .5, .15, 'interieur', pas=(1, 1))
        self.rentrer(NAPPES[i:])
        z = float(c.livet(self.gaillard)[1])
        y = c.demi(self.gaillard, F)
        quad((self.gaillard, -y, F), (self.gaillard, y, F), (self.gaillard, y, z - 1.05), (self.gaillard, -y, z - 1.05),
             (-1, 0, 0), 'cloison')
        # Garde-corps du pont, écubiers et ancres, bulbe, gouvernail et hélice.
        for s in (-1, 1):
            L = [(x, s * (float(c.livet(x)[0]) - .15), F) for x in
                 [p for p in c.P[:, 0, 0] if p < self.gaillard - 6] + [self.gaillard - 5.6]]
            garde(L[1:], ecart=3.0, r=.045)
            recul, haut, taille = self.ancre
            ancre(c.demi, h - recul, F + haut, taille, s, 'ancre', 'interieur')
        garde([(-h + .15, -.76 * self.b, F), (-h + .15, .76 * self.b, F)], ecart=3.0, r=.045)
        k = self.L / 190
        A = [anneau(0, 0, r, r, z * self.T - r * 1.25, z * self.T + r * 1.25, 2.0, 12) for r, z in
             ((r * self.T / 11, z) for r, z in ((0, -.48), (1.6, -.49), (2.7, -.52), (3.2, -.55), (2.8, -.6)))]
        for a, x in zip(A, (.8, 1.6, 5, 12, 24)):
            a[:, 0] = h - x * k
        peau(A, 'bulbe', 'carene', (1, 2), densite=.12)
        bloc(-h + 2.5 * k, -h + 7.5 * k, -.4, .4, -self.T + .6, -1.6, 'carene', dessous='carene', densite=.12,
             pas=(0, 0))
        barre((-h + 10 * k, 0, -self.T * .62), (-h + 20 * k, 0, -self.T * .62), 1.0, 'carene', 10)

    def rentrer(self, nappes):
        """Ramène sous le livet, dans l'étrave très évasée, ce que `Coque.demi` y laisse dépasser : pont du gaillard, pavois."""
        for n in nappes:
            for i in np.ndindex(n.P.shape[:2]):
                x, y, z = n.P[i]
                if z < float(self.c.livet(x)[1]) - .5:
                    X, Y = np.array([[np.interp(z, l[::-1, 2], l[::-1, k]) for k in (0, 1)] for l in self.c.P]).T
                    x = min(x, X[-1] - .1)
                    b = max(np.interp(x, X, Y) - .1, .004)
                    n.P[i] = x, np.clip(y, -b, b), z

    # -----------------------------------------------------------------------
    # Château, à l'arrière.

    def chateau(self):
        F, (x0, x1, y) = self.F, self.logis
        n, e = self.etages, ETAGE
        z = [F + e * k for k in range(n + 1)]
        # Rouf de la machine et premier étage, plus large ; étages ; timonerie et ses ailerons.
        bloc(x0 - 7.0, x1, -y - 1.6, y + 1.6, F, z[1], 'logis-bas', 'pont-blanc', densite=.9)
        bloc(x0, x1, -y, y, z[1], z[n], 'logis', 'pont-blanc', densite=1.0)
        a, b = x0 + 2.5, x1
        q = lambda d: [(a, -y - d), (b - 1.0, -y - d), (b + d, -y + 1.2), (b + d, y - 1.2), (b - 1.0, y + d), (a, y + d)]
        loft([(z[n], q(0)), (z[n] + 1.1, q(.1)), (z[n] + 2.35, q(.45)), (z[n] + 3.0, q(.5)), (z[n] + 3.2, q(.2))],
             'timonerie', 'toit', dessous='blanc')
        B = self.b - .2
        for s in (-1, 1):
            k = lambda p, r, zz: contour_en(p, r, s * (y - .2), s * B, zz)
            volume([k(b - 4.6, b - .3, z[n] - .35), k(b - 4.6, b - .3, z[n])], 'blanc', 'pont-blanc', dessous='blanc',
                   densite=.8)
            for yy in (B - .06,):
                poutre((b - 4.6, s * yy, z[n] + .6), (b - .3, s * yy, z[n] + .6), .12, 1.2, 'blanc', densite=.7)
            for xx in (b - .36,):
                poutre((xx, s * (y + .5), z[n] + .6), (xx, s * B, z[n] + .6), .12, 1.2, 'blanc', densite=.7)
            garde([(b - 4.5, s * (y + .5), z[n]), (b - 4.5, s * B, z[n])], h=1.2)
            # Console de l'aileron.
            A = [(b - 2.4, s * y, z[n] - .3), (b - 2.4, s * (B - .6), z[n] - .3), (b - 2.4, s * y, z[n] - .72 * (B - y))]
            for d in (1, -1):
                P = [[A[0], A[1]], [A[2], A[2]]]
                nappe(np.array(P) + (d * .15, 0, 0), np.abs(np.array(P)[..., 1:]), 'console', 'blanc', (d, 0, 0))
            poutre(np.array(A[2]) + (0, -s * .05, 0), np.array(A[1]) + (0, -s * .05, 0), .34, .12, 'blanc', densite=.7)
            bouee((b - 1.2, s * (B + .07), z[n] + .6))
        # Balcons arrière, escaliers.
        for k in range(1, n):
            bloc(x0 - 1.8, x0, -y, y, z[k] - .15 if k > 1 else z[1], z[k] + (.0 if k > 1 else .02), 'blanc', 'pont-blanc',
                 dessous='blanc', densite=.6)
            if k > 1:
                garde([(x0 - .1, -y + .05, z[k]), (x0 - 1.75, -y + .05, z[k]), (x0 - 1.75, y - .05, z[k]),
                       (x0 - .1, y - .05, z[k])])
            for s in (-1, 1):
                d = 1 if k % 2 else -1
                escalier((x0 - .95, s * (y - 2.4 - 1.9 * d), z[k]), (x0 - .95, s * (y - 2.4 + 1.7 * d), z[k + 1]), .8)
        garde([(x0 - 6.9, -y - 1.5, z[1]), (x0 - 6.9, y + 1.5, z[1])])
        for s in (-1, 1):
            garde([(x0 - 6.9, s * (y + 1.5), z[1]), (x1, s * (y + 1.5), z[1])])
            for x in np.arange(x0 + 2, x1 - 1.5, 3.2):
                radeau(x, s * (y + .9), z[1] + .55, .36, 1.4)
            garde([(a, s * (y + .1), z[n] + 3.2), (b - .9, s * (y + .1), z[n] + 3.2)])
        garde([(b + .1, -y + 1.2, z[n] + 3.2), (b + .1, y - 1.2, z[n] + 3.2)])
        self.toit = z[n] + 3.2
        self.cheminee(x0, z)
        self.mature(a, b, y)
        # Canot de chute libre sur sa rampe, grue à vivres.
        for s in (-1, 1):
            poutre((-self.h + 1.2, s * .95, F + 3.2), (x0 - 8.4, s * .95, F + 8.6), .22, .4, 'blanc')
            barre((-self.h + 1.6, s * 1.2, F), (-self.h + 1.6, s * .95, F + 3.4), .16, 'blanc', 6, pas=(1, 2))
            barre((x0 - 8.4, s * 1.2, F), (x0 - 8.4, s * .95, F + 8.6), .18, 'blanc', 6, pas=(1, 2))
        t = np.array([(-self.h + x0 - 7.2) / 2, 0, F + 7.35])
        canot(t, 7.6, 2.5, 2.5, 'canot', 30.0, -1)
        barre((x0 - 3.5, -y + .5, z[1]), (x0 - 3.5, -y + .5, z[1] + 5.4), .3, 'blanc', 10)
        barre((x0 - 3.5, -y + .5, z[1] + 5.2), (x0 - 4.4, -y - 5.4, z[1] + 6.4), .2, 'blanc', 8, r2=.12)

    def cheminee(self, x0, z):
        n = self.etages
        a, b, y = x0 - 6.4, x0 - 1.9, 3.1 if self.genre == 'vraquier' else 3.8
        h = z[n] + 3.6
        c = lambda d, zz: [(a - d, -y + .9, zz), (a - d + .9, -y, zz), (b, -y, zz), (b, y, zz), (a - d + .9, y, zz), (a - d, y - .9, zz)]
        volume([c(0, z[1]), c(.1, h)], 'cheminee', 'suie')
        loft([(h, [(p, q) for p, q, _ in c(.12, h)]), (h + .9, [(p, q) for p, q, _ in c(.12, h)])], 'suie', 'suie')
        for x, yy, r, l in ((a + 1.5, -.9, .62, 2.6), (a + 1.5, 1.0, .3, 1.9), (a + 2.9, .9, .24, 2.1), (a + 3.0, -1.0, .24, 1.7)):
            barre((x, yy, h + .8), (x, yy, h + .8 + l), r, 'suie', 14, pas=(1, 3))
            barre((x, yy, h + .7 + l), (x - r * 1.6, yy, h + .8 + l + r * 1.5), r, 'suie', 14, pas=(1, 3))
        for zz in np.arange(z[1] + .5, h, .5):
            barre((b + .05, y - .9, zz), (b + .05, y - .45, zz), .03, 'blanc')

    def mature(self, a, b, y):
        z, x = self.toit, a + 2.6
        volume([contour(x - 1.0, x + 1.0, .9, z), contour(x - .5, x + .5, .45, z + 8.4)], 'blanc', 'blanc')
        for h, l in ((4.6, 1.5), (7.4, 1.9)):
            loft([(z + h - .5, octogone(x, 0, .6)), (z + h, octogone(x + .4, 0, l)), (z + h + .1, octogone(x + .4, 0, l))],
                 'blanc', 'pont-blanc', dessous='blanc', densite=.6)
            garde([(p, q, z + h + .1) for p, q in octogone(x + .4, 0, l - .08)], h=.95, ferme=True)
        radar(x + 1.4, 0, z + 4.7, 3.4, 20, .5); radar(x + 1.5, 0, z + 7.5, 2.4, -35, .5)
        barre((x, 0, z + 8.4), (x, 0, z + 12.4), .13, 'blanc', 8, r2=.06)
        for h, l in ((9.4, 2.4), (11.0, 1.5)):
            vergue(x, 0, z + h, l, .06, .9, 'blanc')
        for s in (-1, 1):
            barre((x, s * 2.0, z + 9.4), (x - 2.0, s * 5.0, z), .016, 'noire')
            fouet(a + .8, s * (y - 1.0), z, 5.5, 0, .04)
        dome(b - 3.0, y - 2.4, z + 2.0, .75, z); dome(b - 3.6, -y + 2.6, z + 1.6, .55, z)
        for yy in (-3.0, 3.0):
            barre((b - 1.0, yy, z), (b - 1.0, yy, z + 1.3), .06, 'blanc', 6)
            barre((b - 1.2, yy, z + 1.45), (b - .75, yy, z + 1.4), .3, 'clair', 12)

    def plage_avant(self):
        c, h = self.c, self.h
        g = self.gaillard
        z = self.haut - 1.0
        for s in (-1, 1):                               # treuils, bittes, manches à air
            x, y = g + 6.5, s * 3.4
            treuil(x, y, z, 1.0, s)
            treuil(-h + 4.6, s * self.b * .45, self.F, .8, s)
            barre((x + 1.6, y * .8, z + .35), (h - 9.0, y * .7, z + .3), .16, 'ancre', 6)
            for x in (g + 2.0, g + 9.5, g + 12.5):
                bittes(x, s * (c.demi(x, z) - 1.4), z, .9, .22, .75)
            champignon(g + 2.2, s * 3.2, z, .45, 1.4)
            for x in (-h + 3.0, -h + 7.0):
                bittes(x, s * (float(c.livet(x)[0]) - 1.6), self.F, .9, .22, .75)
        x = g + 3.4
        volume([contour(x - .7, x + .7, .7, z), contour(x - .35, x + .35, .35, z + 11.0)], 'mat', 'blanc')
        barre((x, 0, z + 11.0), (x, 0, z + 13.0), .09, 'blanc', 6)
        for h_ in (7.2, 10.6):
            loft([(z + h_ - .4, octogone(x, 0, .5)), (z + h_, octogone(x, 0, 1.2)), (z + h_ + .1, octogone(x, 0, 1.2))],
                 'blanc', 'pont-blanc', dessous='blanc', densite=.6)
            garde([(p, q, z + h_ + .1) for p, q in octogone(x, 0, 1.12)], h=.9, ferme=True)
        barre((-h + .6, 0, self.F), (-h - 1.2, 0, self.F + 5.2), .06, 'blanc', 5)
        pavillon((-h + .6, 0, self.F), (-h - 1.2, 0, self.F + 5.2), 3.0)

    # -----------------------------------------------------------------------
    # Pontées.

    def cales(self):
        """Cinq panneaux de cale repliables, quatre grues entre eux."""
        F = self.F
        a, b = self.logis[1] + 5.5, self.gaillard - 4.0
        larg, trou = 19.6, (b - a - 5 * 19.6) / 4
        for i in range(5):
            x0 = a + i * (larg + trou)
            y = 9.4 if i < 4 else 8.4
            bloc(x0, x0 + larg, -y, y, F, F + 1.7, 'hiloire', 'pont', densite=.8)
            for k in range(4):
                p = larg / 4
                u, v = x0 + k * p + .05, x0 + (k + 1) * p - .05
                m, zc, s = (u + v) / 2, F + 1.75, F + 2.55
                A = [(u, -y - .3), (v, -y - .3), (v, y + .3), (u, y + .3)]
                volume([[(p_, q_, zc) for p_, q_ in A], [(p_, q_, s) for p_, q_ in A],
                        [(m + (p_ - m) * .86, q_ * .97, s + .28) for p_, q_ in A]], 'panneau', 'panneau-dessus',
                       densite=.8, plan=f'panneau-{y}')
            for s in (-1, 1):                           # vérins et chemins de roulement
                for k in (.1, .5, .9):
                    bloc(x0 + larg * k - .3, x0 + larg * k + .3, s * (y + .5) - .25, s * (y + .5) + .25, F, F + 1.5,
                         'apparaux', densite=.4, pas=(0, 0))
        for i in range(4):
            x = a + (i + 1) * larg + (i + .5) * trou
            self.grue(x, 1, larg + trou)
        for s in (-1, 1):                               # tuyaux du bord, manches à air
            for k in range(2):
                tuyau([(a - 3, s * (12.4 + .5 * k), F + .45), (b, s * (12.4 + .5 * k), F + .45)], .13, 'tube', 6, (1, 2))
            for i in range(5):
                x = a + i * (larg + trou) - 1.4
                champignon(x, s * 6.0, F, .4, 1.3)
                bloc(x - .6, x + .9, s * 11.0 - .7, s * 11.0 + .7, F, F + .9, 'coffre', densite=.5, pas=(0, 0))

    def grue(self, x, sens, portee):
        F = self.F
        barre((x, 0, F), (x, 0, F + 9.4), 1.35, 'grue', 20, pas=(1, 3))
        barre((x, 0, F + 9.3), (x, 0, F + 9.8), 1.75, 'noire', 20, pas=(1, 3))
        k = lambda d, w: [(x + sens * p, q) for p, q in ((-2.0 * d, -w), (1.9 * d, -w), (1.9 * d, w), (-2.0 * d, w))][::sens]
        loft([(F + 9.8, k(1, 1.8)), (F + 13.6, k(1, 1.8)), (F + 17.6, k(.6, 1.15))], 'grue-corps', 'grue', dessous='grue')
        c = x + sens * 2.0
        bloc(min(c, c + sens * 1.7), max(c, c + sens * 1.7), .3, 2.1, F + 11.4, F + 13.7, 'cabine', 'grue', dessous='grue')
        p, t = np.array([x + sens * 1.9, 0, F + 10.4]), np.array([x + sens * (portee - 2.6), 0, F + 11.6])
        d = (t - p) / np.linalg.norm(t - p)
        for s in (-1, 1):
            poutre(p + (0, s * 1.35, 0), t + (0, s * .55, 0), .42, .85, 'fleche', densite=.8)
            for y in (.35, .8):
                barre((x - sens * .3, s * y, F + 17.5), t + (0, s * y * .7, .5), .03, 'noire')
        for l in np.linspace(3, portee - 6, 5):
            w = 1.35 - .8 * l / (portee - 4.5)
            m = p + d * l
            barre(m + (0, -w, 0), m + (0, w, 0), .16, 'grue', 6)
        barre(t + (0, -.6, 0), t + (0, .6, 0), .5, 'noire', 12)
        barre(t, t - (0, 0, 2.0), .04, 'noire')
        bloc(t[0] - .4, t[0] + .4, -.3, .3, t[2] - 2.9, t[2] - 1.9, 'crochet', densite=.5, pas=(0, 0))
        # Chevalet de la flèche.
        m = p + d * (portee - 7.0)
        for s in (-1, 1):
            barre((m[0], s * 1.6, F), (m[0], s * 1.0, m[2] - .4), .16, 'grue', 6)
        barre((m[0], -1.3, m[2] - .5), (m[0], 1.3, m[2] - .5), .2, 'grue', 6)

    def citernes(self):
        """Tuyautages de la cargaison, rampe de chargement au milieu, grues à flexibles, events."""
        F = self.F
        a, b = self.logis[1] + 5, self.gaillard - 6
        for i, y in enumerate((-2.7, -1.6, -.5, .7, 1.7, 2.6)):
            r = (.36, .36, .36, .36, .2, .2)[i]
            tuyau([(a, y, F + 1.5), (b - 6 * (i % 3), y, F + 1.5)], r, 'tube', 10, (1, 2))
        for x in np.arange(a + 3, b, 9.0):              # berceaux
            bloc(x - .14, x + .14, -3.3, 3.3, F, F + 1.12, 'cloison', densite=.4, pas=(0, 0))
        # Passerelle surélevée.
        bloc(a, b + 4, 3.6, 4.7, F + 2.3, F + 2.42, 'cloison', 'pont-blanc', dessous='cloison', densite=.5)
        for y in (3.65, 4.65):
            garde([(a, y, F + 2.42), (b + 4, y, F + 2.42)], ecart=4.5)
        for x in np.arange(a + 1, b + 4, 9.0):
            for y in (3.7, 4.6):
                barre((x, y, F), (x, y, F + 2.3), .08, 'cloison', 4)
        # Rampe : quatre collecteurs en travers, avec leurs brides, sur un bac de rétention.
        W = self.b - 4.4
        for i in range(4):
            x = -4.5 + 3.0 * i
            tuyau([(x, -W, F + 1.9), (x, W, F + 1.9)], .34, 'tube', 10, (1, 2))
            for s in (-1, 1):
                barre((x, s * W, F + 1.9), (x, s * (W + .5), F + 1.9), .55, 'apparaux', 12)
                barre((x, s * (W - 2.0), F + 1.9), (x, s * (W - 2.0), F + 3.1), .1, 'apparaux', 6)
                barre((x, s * (W - 2.0), F + 3.05), (x, s * (W - 2.0), F + 3.15), .42, 'incendie', 12)
        for s in (-1, 1):
            bloc(-6.4, 6.4, s * (W + .2) - 1.4, s * (W + .2) + 1.4, F, F + .9, 'cloison', 'grille', densite=.6)
            self.grue_flexibles(8.6, s * (self.b - 8.5), s)
        # Events des citernes, trous d'homme, postes d'incendie.
        for i, x in enumerate(np.linspace(a + 9, b - 6, 7)):
            for s in (-1, 1):
                y = s * (self.b * .42)
                barre((x, y, F), (x, y, F + 2.6), .16, 'blanc', 8)
                barre((x, y, F + 2.5), (x, y, F + 3.0), .3, 'incendie', 10)
                barre((x + 3.2, s * self.b * .62, F), (x + 3.2, s * self.b * .62, F + .75), .55, 'cloison', 14, pas=(1, 3))
                barre((x - 4.0, s * self.b * .7, F), (x - 4.0, s * self.b * .7, F + .75), .55, 'cloison', 14, pas=(1, 3))
            if i % 2:
                bloc(x + 5.2, x + 6.4, -6.4, -5.2, F, F + 3.0, 'cloison', 'grille', densite=.6)
                barre((x + 5.8, -5.8, F + 3.0), (x + 5.8, -5.8, F + 3.9), .14, 'incendie', 8)
                barre((x + 5.8, -5.8, F + 3.9), (x + 7.3, -5.8, F + 4.4), .1, 'incendie', 8)
        for x in (a + 26, b - 30):                      # mâts d'éclairage et d'évent
            volume([contour(x - .5, x + .5, .5, F), contour(x - .25, x + .25, .25, F + 12)], 'mat', 'blanc')
            vergue(x, 0, F + 11.2, 1.6, .08, 0, 'blanc')
        for s in (-1, 1):
            for x in np.arange(a, b - 4, 24.0):         # lisses des amarres
                bittes(x, s * (self.b - 2.0), F, .9, .22, .75)

    def grue_flexibles(self, x, y, s):
        F = self.F
        barre((x, y, F), (x, y, F + 8.6), .8, 'grue', 16, pas=(1, 3))
        barre((x, y, F + 8.6), (x, y, F + 10.4), 1.0, 'grue', 16, pas=(1, 3))
        p, t = np.array([x - .4, y, F + 9.6]), np.array([x - 17.5, y, F + 9.2])
        poutre(p, t, .75, .95, 'fleche', densite=.8)
        barre((x - .8, y, F + 8.3), (x - 6.0, y, F + 9.1), .2, 'clair', 8)
        barre(t, t - (0, 0, 2.2), .04, 'noire')
        bloc(t[0] - .3, t[0] + .3, y - .25, y + .25, F + 6.2, F + 7.0, 'crochet', densite=.5, pas=(0, 0))
        barre((t[0] + 3, y, F), (t[0] + 3, y, F + 8.7), .2, 'grue', 6)

    # -----------------------------------------------------------------------
    # Peinture.

    def peintres(self):
        couleur, pont = np.array(self.coque_) / 255, np.array(self.pont) / 255
        F, h = self.F, self.h
        marque = np.array(self.marque) / 255
        bas = 1.5

        def decor(t, x, y, z, cote):
            inscrire(t, cote, self.nom, 1.5, x, z, h - 15.6 * self.L / 190, F + .3, marque, ou=(z > F * .8) * 1.0)
            for a in np.arange(-h + 24, h - 40, 31.0):  # marques de remorqueur et échelles
                t.pose(np.where((z % .5) < .24, boite(x, z, a, a + .24, bas + .3, F - 2.6), 9.0), marque, .8)
                t.pose(np.minimum(boite(x, z, a + 5, a + 6.6, F - 1.9, F - 1.6), boite(x, z, a + 5.65, a + 5.95, F - 3.2, F - 1.6)),
                       marque, .8)
            # Franc-bord : disque et lignes de charge.
            t.trait(np.hypot(x - 2, z - bas - 1.8) - .55, marque, l=.12, force=.9)
            t.pose(boite(x, z, 1.0, 3.0, bas + 1.74, bas + 1.86), marque, .9)
            for k in range(4):
                t.pose(boite(x, z, 4.2, 5.2, bas + .9 + .4 * k, bas + 1.0 + .4 * k), marque, .9)
            for k, a in enumerate(np.arange(-h + 9, h - 30, 6.3)):      # dalots et leur coulure
                e = .16 + .1 * ((k * .37) % 1)
                t.pose(boite(x, z, a, a + .5, F - .5, F - .3), SOMBRE)
                rouiller(t, .75 * np.exp(-((x - a - .25) / e) ** 2) * np.clip((F - .3 - z) * 3, 0, 1)
                         * np.clip(1 - (F - z) / (2.2 + 3 * ((k * .61) % 1)), 0, 1))
            n = bruit(np.stack([x * .22, z * .7, 0 * x], 1), 55) + .6 * bruit(np.stack([x * 1.1, z * 2.2, 0 * x], 1), 56)
            rouiller(t, np.clip(n - 1.05, 0, 1) * 1.5)                  # éraflures des accostages
            k = np.clip(bruit(np.stack([x * .5, z * 3.0, 0 * x], 1), 57) - .55, 0, 1) * np.exp(-((z - 3.6) / 1.6) ** 2)
            t.eclat(-.5 * k)
            recul, haut, taille = self.ancre                            # coulure de l'ancre
            rouiller(t, .8 * np.exp(-((x - h + recul) / (.32 * taille)) ** 2) * np.clip((F + haut - .8 * taille - z) * 2, 0, 1)
                     * np.clip(.35 + bruit(np.stack([x * 3, z * .4, 0 * x], 1), 58), 0, 1))
        g = 1001 if self.genre == 'vraquier' else 1101
        rouge = CARENE * 1.25
        logis = self.logis
        lx, ly, n, e = logis[1] - logis[0], 2 * logis[2], self.etages, ETAGE
        baies = [q for k in range(1, n) for q in fenetres((1,), 1.2, ly - 2.0, 7 if ly < 25 else 9, F + e * k + .95)
                 + fenetres((0, 2), 1.4, lx - 2.2, 5, F + e * k + .95)
                 + fenetres((3,), 3.0, ly - 3.8, 4, F + e * k + .95)]
        portes = [(3, [(1.2, F + e * k) for k in range(1, n)] + [(ly - 2.0, F + e * k) for k in range(1, n)])]

        def front(t, a, z, pan):
            if self.genre == 'petrolier':
                ecrire(t, 'NO SMOKING', 1.3, a, z, ly / 2 - 5.6, F + e * 2 - .55 + e, ROUGE_FR, ou=(pan == 1) * 1.0, flou=.03)
        P = peintres_de_bord(g, rouge)
        P.update({
            'babord': peindre_flanc(1, g, couleur, decor, 3.2, 11.0, bas, bas, rouge, force=1.0),
            'tribord': peindre_flanc(-1, g, couleur, decor, 3.2, 11.0, bas, bas, rouge, force=1.0),
            'tableau': self.peindre_tableau(couleur, marque, bas, rouge, g),
            'pont': peindre_tole(pont, g + 41), 'gaillard': peindre_tole(pont * 1.02, g + 45),
            'interieur': gris(couleur * .9 + .06, g + 47, 1.6), 'cloison': peindre_tole(pont * 1.05, g + 49),
            'ancre': gris(np.array((58, 50, 46)) / 255, g + 51, 2.0), 'pont-blanc': peindre_tole(np.array((98, 116, 108)) / 255, g + 53),
            'blanc': gris(BLANC, g + 55), 'toit': peindre_tole(np.array((150, 158, 156)) / 255, g + 57),
            'logis': murs(g + 61, baies, BLANC, portes=portes, decor=front, rouille=.9),
            'logis-bas': murs(g + 63, fenetres((1,), 2.0, ly + 1.0, 6, F + 1.1) + fenetres((0, 2), 9.0, lx + 4.5, 5, F + 1.1, .6, .6)
                              + fenetres((0, 2), 2.0, 5.0, 2, F + .7, 1.3, 1.5, 'grille'), BLANC,
                              portes=[(p, [(7.4, F), (lx + 5.8, F)]) for p in (0, 2)] + [(3, [(3.0, F), (ly - 1.0, F)])], rouille=1.2),
            'timonerie': murs(g + 65, vitres=[((0, 1, 2, 3, 4), F + e * n + 1.15, F + e * n + 2.3, 1.45), ((5,), F + e * n + 1.15,
                                              F + e * n + 2.1, 2.4)], base=BLANC),
            'cheminee': self.peindre_cheminee(g + 67), 'suie': gris(NOIR * 1.2, g + 69, 2.0),
            'canot': peindre_canot(np.array((206, 86, 34)) / 255), 'mat': gris(CREME if self.genre == 'vraquier' else BLANC, g + 71),
            'apparaux': gris(np.array((58, 84, 70)) / 255, g + 73, 2.4), 'aussiere': peindre_aussiere,
            'tube': gris(pont * 1.18 + .02, g + 75, 2.2),
            'grille': gris(np.array((92, 96, 94)) / 255, g + 77, 2.0), 'coffre': gris(BLANC * .9, g + 79, 2.0),
            'grue': gris(CREME, g + 81, 1.6), 'grue-corps': murs(g + 83, [('grille', p, .7, 2.1, F + 10.6, F + 12.0) for p in (0, 2)],
                                                                 CREME, rouille=1.4),
            'cabine': murs(g + 85, vitres=[((0, 1, 2, 3), F + 12.2, F + 13.4, .9)], base=CREME),
            'fleche': self.peindre_fleche(g + 87), 'crochet': peindre_chevrons,
            'hiloire': peindre_hiloire(pont, g + 89), 'panneau': gris(pont * 1.12, g + 91, 2.0),
            'panneau-dessus': peindre_panneau(pont * 1.12, g + 93),
        })
        return P

    def peindre_tableau(self, couleur, marque, bas, rouge, g):
        def f(q, flou):
            x, y, z = q.T
            t = Toile(len(q), couleur, flou)
            toles_soudees(t, y + 60, z, g + 3, 3.2, 9.0)
            vieillir(t, q, g + 4); coulures(t, y, z, g + 5, 1.0, rouille=1.8)
            F = self.F
            for chaine, h, b in ((self.nom, 1.25, F - 2.2), (PORT, .95, F - 3.9)):
                _, larg = texte(chaine, h, ppm=max(60, 40 / h), flou=.02)
                ecrire(t, chaine, h, -y, z, -larg / 2, b, marque)
            for s in (-1, 1):
                ouverture(t, boite(s * y, z, self.b * .55, self.b * .55 + 1.1, F - 1.3, F - .6, .2), 'trou', y, z)
            t.pose(z - bas, rouge)
            return t.c
        return f

    def peindre_cheminee(self, g):
        haut = self.F + ETAGE * self.etages + 3.6
        c = np.array(self.bande) / 255

        def f(q, flou):
            a, z, k = q.T
            pan, l = np.floor(k / 1000), k % 1000
            t = Toile(len(q), CREME if self.genre == 'vraquier' else BLANC, flou)
            p = np.stack([a + pan * 9, z, pan], 1)
            toles_soudees(t, p[:, 0], z, g, 2.8, 5.0); vieillir(t, p, g); coulures(t, p[:, 0], z, g + 2, 1.0, rouille=1.2)
            t.pose(np.abs(z - haut + 2.7) - 1.35, c)
            for d in (-1, 1):
                t.trait(z - haut + 2.7 + d * 1.6, BLANC, l=.22, force=.9)
            cote = (l > 3.0) & (l < 4.6)
            d = (np.abs(a - l / 2) + np.abs(z - haut + 2.7)) * .7       # emblème : un losange
            t.pose(np.where(cote, d - .75, 9.0), BLANC)
            t.pose(np.where(cote, d - .3, 9.0), c)
            ouverture(t, np.where(cote, boite(a, z, l / 2 - 1.1, l / 2 + 1.1, haut - 8.2, haut - 5.6), 9.0), 'grille', a, z)
            t.eclat(-.35 * np.clip((z - haut + 1.2) / 1.2, 0, 1) * np.clip(.6 + bruit(p, g + 5), 0, 1))
            return t.c
        return f

    def peindre_fleche(self, g):
        def f(q, flou):
            a, b, _ = q.T
            t = Toile(len(q), CREME, flou)
            t.eclat(.06 * bruit(q * .7, g) + .04 * bruit(q * 4, g + 1))
            rouiller(t, np.clip(bruit(q * np.array((.6, 2, 1)), g + 2) - .5, 0, 1))
            t.trait((a / 2.4 - np.round(a / 2.4)) * 2.4, JOINT, l=.03, force=.4)
            return t.c
        return f


def peindre_tole(couleur, graine):
    """Pont de cargo : tôles soudées, peinture usée, rouille."""
    def f(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), couleur, flou)
        n = bruit(q * .08, graine) + .5 * bruit(q * .3, graine + 1)
        t.eclat(.12 * n + .05 * bruit(q * 4.0, graine + 2))
        i, j = np.floor(x / 8.0), np.floor(y / 2.8)
        h = np.sin(i * 127.1 + j * 311.7 + graine) * 43758.5453
        t.eclat((h - np.floor(h) - .5) * .06)
        t.trait((x / 8.0 - np.round(x / 8.0)) * 8.0, l=.03, force=.3, couleur=NOIR)
        t.trait((y / 2.8 - np.round(y / 2.8)) * 2.8, l=.03, force=.25, couleur=NOIR)
        rouiller(t, np.clip(bruit(q * .5, graine + 4) - .55, 0, 1) * 1.1)
        return t.c
    return f


def peindre_hiloire(couleur, graine):
    def f(q, flou):
        a, z, k = q.T
        t = Toile(len(q), couleur * 1.05, flou)
        t.eclat(.08 * bruit(np.stack([a, z, k], 1) * .5, graine))
        p = (a / .98) % 1
        t.eclat(.12 * np.clip(1 - np.abs(p - .3) * 9, 0, 1) - .2 * np.clip(1 - np.abs(p - .5) * 7, 0, 1))      # raidisseurs
        rouiller(t, np.clip(bruit(np.stack([a * 1.2, z * .4, k], 1), graine + 1) - .4, 0, 1))
        return t.c
    return f


def peindre_panneau(couleur, graine):
    def f(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), couleur, flou)
        t.eclat(.08 * bruit(q * .4, graine) + .05 * bruit(q * 4, graine + 1))
        t.trait((y / 2.35 - np.round(y / 2.35)) * 2.35, NOIR, l=.07, force=.35)
        rouiller(t, np.clip(bruit(q * .8, graine + 2) - .5, 0, 1))
        return t.c
    return f


def peindre_aussiere(q, flou):
    """Cordage lové sur son tambour, tour contre tour."""
    t = Toile(len(q), NOIR, flou)
    tours = np.abs((q[:, 1] / .13) % 1 - .5) * 2
    t.c[:] = (np.array((176, 160, 122), np.float32) / 255) * (1.0 - .5 * tours ** 3 + .12 * bruit(q * 5.0, 1231))[:, None]
    return t.c


def peindre_chevrons(q, flou):
    a, z, k = q.T
    t = Toile(len(q), JAUNE, flou)
    t.pose(np.abs(((a + z) / .5) % 1 - .5) * .5 - .12, NOIR * 1.3)
    return t.c


def cargo(genre):
    def construire():
        n = Cargo(genre)
        n.coque(); n.chateau(); n.plage_avant()
        n.cales() if genre == 'vraquier' else n.citernes()
        return n.peintres()
    return construire

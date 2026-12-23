# C-130 (E-01) : construction et peinture (voir avions.py). C-130H, C-130J-30 allongé et ravitailleur KC-130J.
#
# Cotes publiques : 29,8 m de long (34,4 m allongé), 40,4 m d'envergure, 11,7 m de haut, hélices de 4,11 m ; le reste
# est relevé sur un profil et des photographies (approché, à vérifier).
import math
import numpy as np

from voilure import *

SOL_ = 0.42                 # le profil relevé est donné du bas de la cellule
STATIONS = [(0.00, 0.00, 1.62, 1.62), (0.08, 0.36, 1.98, 1.24), (0.30, 0.72, 2.22, 0.99), (0.70, 1.02, 2.44, 0.81), (1.20, 1.27, 2.58, 0.66),
            (1.55, 1.42, 2.80, 0.58), (1.95, 1.58, 3.34, 0.49), (2.30, 1.71, 3.74, 0.42), (2.80, 1.88, 4.08, 0.34), (3.50, 2.05, 4.28, 0.28),
            (4.50, 2.15, 4.39, 0.25), (5.50, 2.17, 4.42, 0.25), (6.45, 2.17, 4.42, 0.25), (6.60, 2.17, 4.42, 0.25), (12.0, 2.17, 4.42, 0.25),
            (16.70, 2.17, 4.42, 0.25), (16.80, 2.17, 4.42, 0.25), (17.70, 2.17, 4.42, 0.27), (18.60, 2.16, 4.42, 0.47), (20.0, 2.12, 4.42, 1.05), (22.0, 1.95, 4.42, 2.00),
            (24.0, 1.60, 4.42, 2.98), (25.2, 1.28, 4.42, 3.42), (26.5, 0.92, 4.42, 3.56), (28.0, 0.52, 4.42, 3.84), (29.2, 0.22, 4.42, 4.10),
            (29.70, 0.06, 4.38, 4.24), (29.79, 0.0, 4.32, 4.32)]
AXE = [(5.03, 3.72), (10.2, 3.95)]       # moteurs : y, hauteur de l'axe
HELICE = 8.72


class Hercules:
    def __init__(self, version):
        self.version = version
        self.long, self.J, self.kc = version == 'j', version != 'h', version == 'kc'
        self.gris = np.array((104, 108, 112) if self.J else (118, 122, 124)) / 255
        Z = SOL_
        self.F = Fuselage([(self.a(s), w, h + Z, b + Z) for s, w, h, b in STATIONS], milieu=0.5)
        b = self.b = self.a(12.0) - 12.0
        self.A = Surface([(0, 11.2 + b, 16.05 + b, 4.18 + Z, 0.16), (2.0, 11.2 + b, 16.05 + b, 4.22 + Z, 0.175),
                          (20.2, 11.80 + b, 14.35 + b, 5.02 + Z, 0.12)])
        q = self.q = self.a(24.0) - 24.0
        self.D = Surface([(4.3 + (z - 4.3) * .975 + Z, s + q, f + q, 0, e) for z, s, f, e in
                          ((4.3, 18.5, 29.72, .045), (4.7, 20.3, 29.68, .05), (5.0, 21.9, 29.62, .06), (5.2, 22.9, 29.58, .075), (5.5, 23.5, 29.52, .088),
                           (5.85, 23.92, 29.46, .10), (7.0, 24.5, 29.24, .11), (8.0, 25.04, 29.05, .115), (9.0, 25.55, 28.86, .12), (10.0, 26.05, 28.66, .12),
                           (11.0, 26.55, 28.46, .12), (11.35, 26.85, 28.25, .11), (11.5, 27.15, 28.05, .08), (11.56, 27.4, 27.9, .05))], lisse=True)
        self.H = Surface([(0, 24.9 + q, 29.62 + q, 4.18 + Z, .10), (0.5, 24.95 + q, 29.62 + q, 4.18 + Z, .11), (8.02, 27.15 + q, 29.35 + q, 4.18 + Z, .10)])

    def a(self, s):
        """Abscisse sur la version allongée, qui a deux tronçons de plus."""
        return s + (2.54 * (s > 6.5) + 2.03 * (s > 16.75) if self.long else 0.0)

    def construire(self):
        a, b, q, Z = self.a, self.b, self.q, SOL_
        self.F.tendre([np.linspace(0, 1, 12) ** 2 * 1.2, np.linspace(1.2, 4.5, 15), [5.5, 6.4], [a(6.6)], np.linspace(a(8), a(16.7), 6),
                       np.linspace(a(17.7), a(29.2), 18), [a(29.5), a(29.7), a(29.79)]])
        ys = [1.2, 2.0, 2.5, 3.4, 4.4, 5.6, 7.6, 9.6, 10.8, 13.0, 15.4, 17.8]
        aile(self.A, ys, 'aile', 'aile', 15, 0.018, arrondi=0.5)
        # Raccord de l'aile sur le dos du fuselage.
        fuseau([(10.7 + b, 0.0, 4.45, 4.3), (10.95 + b, 1.0, 4.62, 4.1), (11.4 + b, 1.75, 4.80, 4.0), (12.4 + b, 1.98, 4.88, 3.9), (14.0 + b, 1.98, 4.84, 3.9),
                (15.6 + b, 1.85, 4.70, 3.95), (17.0 + b, 1.5, 4.56, 4.1), (18.4 + b, 0.7, 4.46, 4.3), (19.0 + b, 0.0, 4.43, 4.4)], 0.0, 'raccord', 'raccord', Z, 3.2, 24, miroir=False)
        derive(self.D, [4.3 + (z - 4.3) * .975 + Z for z in (4.35, 4.7, 4.95, 5.2, 5.5, 5.85, 6.4, 7.4, 8.4, 9.4, 10.4, 11.0, 11.35, 11.5, 11.56)])
        aile(self.H, [0.3, 1.5, 3.0, 4.6, 6.2, 7.2], 'plan', 'plan', 13, 0.0, arrondi=0.4)
        rotors = self.moteurs()
        mobiles = self.trains()
        self.accessoires()
        return self.peintres(), rotors, mobiles, (12.6 + b, 2.33 + SOL_)

    def moteurs(self):
        rotors = []
        s0 = HELICE + self.b
        for y, zc in AXE:
            z = zc + SOL_
            c = (s0, y, z)
            haut = [(0.28, .44, .44, -.44), (0.34, .50, .50, -.62), (0.6, .54, .53, -.78), (1.2, .58, .58, -.90), (2.0, .60, .66, -.92), (2.9, .60, .70, -.80),
                    (3.9, .56, .62, -.56), (4.9, .47, .50, -.30), (5.8, .33, .38, -.08), (6.5, .15, .28, .10), (6.75, 0, .2, .18)]
            fuseau([(s0 + d, w, h, g) for d, w, h, g in haut], y, 'nacelle', 'nacelle', z, 2.35, 24, centre=c)
            # Entrée d'air sous le cône.
            fuseau([(s0 + d, w, h, g) for d, w, h, g in ((1.2, .46, -.42, -.95), (.6, .44, -.38, -.92), (.30, .38, -.42, -.86), (.24, .34, -.46, -.82), (.30, .30, -.49, -.79))],
                   y, 'levre', 'levre', z, 2.6, 18, (2, 3))
            fuseau([(s0 + d, w, h, g) for d, w, h, g in ((.30, .30, -.49, -.79), (.75, .26, -.52, -.76), (.76, 0, -.64, -.64))], y, 'conduit', 'noir', z, 2.6, 18, (1, 3))
            inverser(2)
            # Tuyère, sous le bord de fuite de la nacelle.
            fuseau([(s0 + d, w, h, g) for d, w, h, g in ((4.0, 0, -.35, -.36), (4.1, .20, -.18, -.56), (4.9, .27, -.10, -.62), (5.5, .27, -.08, -.60), (5.5, .22, -.13, -.55), (5.2, .20, -.15, -.53), (5.2, 0, -.34, -.34))],
                   y, 'tuyere', 'tuyere', z, 2.0, 14, (2, 2))
            for g in (1, -1):
                rotors.append((s0, g * y, z))
                if self.J:
                    helice(len(rotors), (s0, g * y, z), 2.055, 6, 1, [(.19, .11), (.3, .16), (.5, .20), (.7, .20), (.88, .16), (.96, .11), (1, .08)], cone_rond(0.86, 0.42), 0.17)
                else:
                    helice(len(rotors), (s0, g * y, z), 2.055, 4, 1, [(.19, .13), (.3, .19), (.5, .23), (.8, .235), (.97, .23), (1, .22)], cone_rond(0.92, 0.40, bout=.28), 0.0, calage=(60, 30))
        # Réservoirs entre les moteurs, nacelles de ravitaillement en bout d'aile.
        if self.version != 'j':
            y, z = 7.6, 2.92 + SOL_
            r = [(9.35, 0), (9.45, .12), (9.8, .29), (10.5, .47), (11.4, .58), (12.6, .62), (14.4, .60), (15.8, .48), (17.0, .27), (17.7, .09), (17.85, 0)]
            fuseau([(s + self.b, w, w, -w) for s, w in r], y, 'reservoir', 'reservoir', z, 2.0, 20, centre=(13.0 + self.b, y, z))
            fuseau([(s + self.b, w, 1.25, .45) for s, w in ((11.3, 0), (11.5, .10), (12.4, .16), (14.4, .12), (15.1, 0))], y, 'pylone', 'uni', z, 2.0, 10, (1, 2))
        if self.kc:
            y, z = 14.1, 3.86 + SOL_
            r = [(10.75, .17), (10.9, .24), (11.4, .33), (12.2, .37), (13.6, .37), (14.6, .30), (15.2, .22), (15.21, .15), (15.0, .13), (15.0, 0)]
            fuseau([(10.6, 0, 0, 0), (10.63, .10, .10, -.10)] + [(s, w, w, -w) for s, w in r], y, 'nacelle-kc', 'reservoir', z, 2.0, 16, centre=(13.0, y, z))
            fuseau([(s, w, .95, .22) for s, w in ((11.7, 0), (11.85, .09), (12.6, .13), (13.7, .09), (14.1, 0))], y, 'pylone-kc', 'uni', z, 2.0, 10, (1, 2))
            for g in (1, -1):                   # petite turbine à air du treuil
                for k in range(4):
                    t = k * math.pi / 2 + .4
                    d = np.array([0, math.cos(t), math.sin(t)])
                    o = np.array([10.66, g * y, z])
                    tube(o, o + d * .36, .03, .02, 'aube', 'metal', n=4, pas=(0, 0))
        return rotors

    def trains(self):
        b, Z = self.b, SOL_
        # Carénages du train principal.
        cles = [(8.45, 1.95, 1.2, 1.15), (8.6, 2.32, 1.62, .82), (9.0, 2.62, 1.92, .52), (9.8, 2.86, 2.08, .32), (11.0, 2.96, 2.14, .25), (15.0, 2.96, 2.14, .25), (15.7, 2.84, 2.10, .32),
                (16.2, 2.58, 2.00, .52), (16.55, 2.28, 1.82, .80), (16.68, 1.98, 1.4, 1.2)]
        peau([anneau(s + b, 1.75, yo - 1.75, .5, zb + Z, zh + Z, 2.9, 26) for s, yo, zh, zb in cles], 'carenage', 'carenage', (2, 4), miroir=True)
        n0 = len(NAPPES)
        for s in (12.35, 13.95):
            for g, p in ((1, 1), (-1, 2)):
                roue(s + b, g * 2.18, .70, .50, 'roue', p)
                tube((s + b, g * 1.8, .70), (s + b, g * 2.18, .70), .10, .10, 'essieu', 'acier', n=8, piece=p)
                tube((s + b, g * 1.86, .62), (s + b, g * 1.86, 1.6), .11, .13, 'jambe', 'chrome', n=10, piece=p)
        for g, p in ((1, 1), (-1, 2)):
            logement(p + 3, 11.45 + b, 14.85 + b, g * 2.2, .52, .25 + SOL_ - .008, 'train')
        for g in (.21, -.21):
            roue(3.05, g, .49, .30, 'roue-avant', 3)
        tube((3.05, -.21, .49), (3.05, .21, .49), .06, .06, 'essieu-avant', 'acier', n=8, piece=3)
        tube((3.05, 0, .44), (3.02, 0, .95), .065, .065, 'tige-avant', 'chrome', n=10, piece=3)
        tube((3.03, 0, .82), (2.98, 0, 1.4), .11, .12, 'fut-avant', 'train', n=12, piece=3)
        tube((3.03, 0, .84), (3.75, 0, 1.1), .05, .05, 'contrefiche', 'train', n=6, piece=3)
        for g in (1, -1):
            dalle([(2.3, g * .42, .42 + SOL_), (3.9, g * .42, .28 + SOL_), (3.9, g * .58, SOL_), (2.35, g * .58, .10 + SOL_)], .03, 'trappe-avant', 'uni', piece=3)
        self.F.ouvrir(6, 2.3, 3.9, 0.0, .40, 'avant')
        # Pièces 1 à 4 : hélices ; le train vient après.
        for n in NAPPES[n0:]:
            n.piece += 4
        c = 13.15 + b
        return [(TRAIN, 0, 0, (c, 2.3, 1.25)), (TRAIN, 0, 0, (c, -2.3, 1.25)), (TRAIN, 1, 0, (2.98, 0.0, 1.35)),
                (TRAIN, 0, 0, (c, 2.72, .25 + SOL_)), (TRAIN, 0, 0, (c, -2.72, .25 + SOL_)), (TRAIN, 1, 0, (2.3, 0.0, .425 + SOL_))]

    def accessoires(self):
        F, a, b, q = self.F, self.a, self.b, self.q
        for i, (s, h) in enumerate(((5.0, .34), (7.8, .30), (9.6, .22), (19.4, .28))):
            lame(a(s), 0, F.haut(a(s)), h, .30, f'lame-{i}')
        for i, (s, h) in enumerate(((5.6, .22), (7.4, .26), (18.4, .2))):
            lame(a(s), 0, F.bas(a(s)), h, .28, f'lame-v{i}', bas=True)
        for s, g in ((12.6 + b, 1), (7.0 + (b and 2.54), -1)):
            z = (4.88 + SOL_) if g > 0 else F.bas(s)
            tube((s, 0, z - .03 * g), (s, 0, z + .13 * g), .09, .06, f'feu-{g}', 'feu', n=8, pas=(0, 0))
        if self.J:                              # bosse satellite, détecteurs de départ de missile
            fuseau([(a(s), w, h + F.haut(a(s)) - .06, F.haut(a(s)) - .1) for s, w, h in ((7.0, 0, .05), (7.15, .22, .16), (7.8, .34, .27), (8.6, .32, .24), (9.3, .16, .12), (9.5, 0, .05))],
                   0, 'bosse', 'uni', 0, 2.4, 12, (2, 2), miroir=False)
        for g in (1, -1):
            for s, z in ((2.15, 1.60 + SOL_), (2.25, 1.30 + SOL_)):    # sondes de pression
                y = F.flanc(s, z)
                tube((s, g * (y - .03), z), (s - .02, g * (y + .13), z), .018, .014, 'sonde', 'metal', n=6, pas=(0, 0))
                tube((s, g * (y + .13), z), (s - .24, g * (y + .13), z), .015, .010, 'pitot', 'metal', n=6, pas=(0, 0))
            # Déflecteur des portes de saut.
            tube((a(17.85), g * 2.16, 2.15 + SOL_), (a(18.35), g * 2.2, 2.2 + SOL_), .13, .10, 'detecteur', 'uni', n=10)
        # Quilles sous la queue.
        aileron([((22.2 + q, 1.22, 2.28 + SOL_), (24.4 + q, .98, 3.18 + SOL_), .02), ((23.0 + q, 1.45, 2.25 + SOL_), (24.4 + q, 1.2, 2.82 + SOL_), .02)], 'quille', 'uni', (0.2, 1, -.3), 5, (1, 2), miroir=True)
        # Antennes en fil, de la dérive au fuselage.
        for g in (1, -1):
            tube((a(5.3), g * .5, F.haut(a(5.3)) - .02), (self.D.en(np.array([9.4]))[0][0], g * .05, 9.4), .008, .008, 'fil', 'noir', n=3, pas=(0, 0))

    # -----------------------------------------------------------------------
    # Peinture.

    def peindre_fuselage(self, q, flou):
        s, y, z = q.T
        g = y >= 0
        ay = np.abs(y)
        a, F, Z = self.a, self.F, SOL_
        c = self.gris
        t = Toile(len(q), c, flou)
        L = np.linspace(0, a(29.79), 500)
        w, zh, zb, _, _, _ = F.en(L)
        haut, bas = np.interp(s, L, zh), np.interp(s, L, zb)
        hr = (z - bas) / np.maximum(haut - bas, .05)
        t.pose((z - 1.5) * .3, c * 1.05, .7)
        cadres = [a(x) for x in (3.45, 4.6, 5.9, 7.2, 8.4, 9.7, 11.0, 12.4, 13.8, 15.2, 16.6, 18.0, 19.6, 21.2, 22.8, 24.4, 26.0, 27.6)] + ([6.5, a(16.76)] if self.long else [])
        toles(t, s, hr * 5, sorted(cadres), [.45, 1.3, 2.25, 3.2, 4.2, 4.8], 41)
        patine(t, q, 811)
        for x in cadres:
            t.trait(s - x - .05, l=.004, force=.16, ou=(np.sin(z * 2 * math.pi / .09) > 0))
        # Rampe et porte arrière.
        r = [a(x) for x in (18.3, 21.3, 25.6)]
        vb = z < bas + .45 * (haut - bas)
        t.trait(ay - np.interp(s, r, [1.55, 1.55, .85]), force=.8, l=.014, ou=vb & (s > r[0]) & (s < r[2]))
        for x in r:
            t.trait(s - x, force=.8, l=.014, ou=vb & (ay < np.interp(x, r, [1.55, 1.55, .85])))
        # Suie sur les flancs derrière les moteurs, boue du train.
        k = np.exp(-((s - a(18.6)) / 3.5) ** 2) * np.exp(-((ay - 1.4) / .9) ** 2) * (z < bas + 1.0)
        t.eclat(-.16 * k * (.7 + .5 * bruit(q * np.array((.4, 5, 5)), 831)))
        k = np.clip(bruit(np.stack([s * 5.0, z * .35, ay * .1], 1), 841), 0, 1) ** 2 * (hr > .15) * (hr < .8)
        t.eclat(-.07 * k)

        def porte(x0, x1, z0, z1, ou=True, rr=.14):
            d = np.where(ou, boite(s, z, a(x0), a(x0) + x1 - x0, z0 + Z, z1 + Z, rr), 9.0)
            t.trait(d, force=.95, l=.013)
            t.trait(d - .06, FR_CLAIR, l=.014, force=.4)
            return d
        porte(4.75, 5.6, .55, 1.95, g)                      # porte de l'équipage
        porte(7.15, 7.75, 1.2, 2.35, ~g)                    # issue de secours
        porte(16.82, 17.7, 1.05, 2.75)                      # portes de saut
        t.pose(boite(s, z, a(17.1), a(17.1) + .3, 2.0 + Z, 2.3 + Z, .1), VITRE)
        for x, h in ((6.25, 2.3), (10.05, 2.55), (15.9, 2.6), (19.0, 2.7)):    # hublots
            d = np.hypot(s - a(x), z - h - Z)
            t.trait(d - .20, l=.012, force=.7); t.pose(d - .145, VITRE)
        for x0, x1, z0, z1 in ((3.6, 4.05, 2.2, 2.75), (5.9, 6.3, .8, 1.2), (8.0, 8.3, 2.9, 3.3), (20.2, 20.9, 2.6, 3.0), (22.6, 23.1, 3.3, 3.7), (25.3, 25.9, 3.75, 4.05)):
            d = boite(s, z, a(x0), a(x0) + x1 - x0, z0 + Z, z1 + Z, .04)
            t.pose(d, c * 1.04, .4); t.trait(d, force=.7, l=.009)
        # Bandes lumineuses du vol en formation, plan des hélices.
        for x0, x1, h in ((7.0, 7.9, 1.35), (12.0, 12.9, 2.95), (18.9, 19.8, 1.95)):
            t.pose(boite(s, z, a(x0), a(x0) + x1 - x0, h + Z, h + .09 + Z), np.array((196, 200, 178)) / 255, .85)
        t.pose(np.where((z > .9 + Z) & (z < 3.0 + Z), np.abs(s - a(HELICE)) - .05, 9.0), FR_CLAIR, .9)
        for x in (HELICE - .75, HELICE + .25):
            for h in (1.05, 2.15):
                inscription(t, 'DANGER', .10, s, z, a(x), h + Z, g, FR_CLAIR)
        # Radôme noir, trappe du train avant.
        t.trait(np.where(z < .6 + Z, boite(s, y, 2.3, 3.9, -.42, .42), 9.0), force=.9, l=.013)
        d = s - (1.32 + .10 * (z - 1.7))
        t.pose(d, NOIR * 1.35); t.trait(d, NOIR, l=.012, force=.8)
        t.eclat(np.where(d < 0, .10 * bruit(q * 2.2, 805) + .05 * bruit(q * 14, 806), 0))
        # Vitrages : pare-brise vu de face, puis vitres latérales, et celles du bas.
        av = (s > 1.4) & (s < 2.62)
        V = [np.where(av, poly(ay, z - Z, P), 9.0) for P in ([(.05, 2.98), (.56, 2.96), (.54, 3.60), (.05, 3.63)], [(.64, 2.95), (1.16, 2.90), (1.06, 3.50), (.62, 3.58)])]
        V += [np.where(s > 2.0, poly(s, z - Z, P), 9.0) for P in
              ([(2.12, 2.90), (2.60, 2.92), (2.64, 3.62), (2.50, 3.60)], [(2.70, 2.92), (3.18, 2.92), (3.20, 3.70), (2.74, 3.68)], [(2.62, 3.72), (3.10, 3.77), (3.0, 3.96), (2.72, 3.90)],
               [(2.05, 2.05), (2.36, 2.03), (2.36, 2.55), (2.14, 2.50)], [(2.44, 2.03), (2.80, 2.03), (2.80, 2.58), (2.44, 2.56)])]
        vitre(t, np.minimum.reduce(V), q, 861, cadre=.045, joint=c * .55)
        # Marques.
        m = FR_CLAIR if self.J else NOIR * 1.6
        code = {'h': '61-PC', 'j': '61-PO', 'kc': '61-PQ'}[self.version]
        inscription(t, "ARMÉE DE L'AIR", .21, s, z, 4.15, 3.52 + Z, g, m, .8)
        inscription(t, "ET DE L'ESPACE", .21, s, z, 4.15, 3.22 + Z, g, m, .8)
        inscription(t, code, .40, s, z, a(18.0) + .1, 2.95 + Z, g, m, .85)
        rond(t, np.hypot(s - a(21.9), z - 3.0 - Z), .30)
        return t.c

    def peintres(self):
        c, A, b, q = self.gris, self.A, self.b, self.q
        u = lambda k, g, f=1.0: peindre_uni(c * k, g, f)
        cocarde = lambda t, s, a, z, k, l: rond(t, np.hypot(a - 17.2, (k - .38) * l), .42)
        nerv = (2.6, 4.3, 5.8, 7.6, 9.4, 11.0, 12.8, 14.6, 16.4, 18.2, 19.7)
        voil = lambda d, g: peindre_voilure(A, d, c * (1.0 if d else 1.05), g, (2.7, 7.6, 12.6, 19.6), .76, (.14, .36, .60), nerv,
                                            () if d else ((5.03, .30), (10.2, .30)), c * 1.12, cocarde, 3.6)

        def queue(t, s, y, z, k, l):
            drapeau(t, s, z, 27.05 + q, 9.7, .42)
            inscription(t, 'C-130' + {'h': 'H', 'j': 'J', 'kc': 'J'}[self.version], .15, s, z, 26.95 + q, 10.95, y >= 0, NOIR * 1.6)
            t.pose(boite(s, z, 26.6 + q, 26.69 + q, 7.6, 8.9), np.array((196, 200, 178)) / 255, .8)

        def nacelle(t, d, y, z):
            t.pose(np.abs(d - .95) - .02, FR_CLAIR, .5)
            for x, h in ((1.5, .25), (2.4, -.3), (2.6, .25), (3.4, -.25)):
                t.trait(boite(d, z, x, x + .45, h - .12, h + .12, .04), force=.75, l=.009)
            k = boite(d, z, 1.7, 2.2, -.55, -.38, .02)
            t.pose(np.where(np.sin(d * 2 * math.pi / .08) > -.2, k, 9.0), NOIR, .8)

        def carenage(p, flou):
            s, y, z = p.T
            t = Toile(len(p), c * .99, flou)
            toles(t, s - b, z - SOL_, [9.8, 11.4, 13.1, 14.9], [.9, 1.6], 43, .55)
            patine(t, p, 871, (.4, 1.5, 2.5), 1.3)
            ou = np.abs(y) > 2.2
            for x, h, l in ((9.6, 1.05, .6), (10.6, 1.1, .75), (15.2, 1.2, .5)):
                t.trait(np.where(ou, boite(s - b, z - SOL_, x, x + l, h, h + .42, .05), 9.0), force=.7, l=.009)
            t.pose(np.where(ou, np.hypot(s - b - 11.4, z - 1.6 - SOL_) - .14, 9.0), NOIR, .9)
            f = np.where(ou & (s - b < 9.2), np.hypot(np.abs(y) - 2.36, z - 1.18 - SOL_) - .13, 9.0)
            t.pose(f - .03, NOIR); t.pose(f, np.array((215, 218, 205)) / 255)
            k = np.clip((1.45 - z) / .9, 0, 1) * np.clip((s - b - 10) / 5, .15, 1)
            k = np.clip(k * (.55 + .6 * bruit(p * np.array((.9, 3, 5)), 875)), 0, 1)
            t.c += (np.array((96, 90, 78), np.float32) / 255 - t.c) * (.45 * k)[:, None].astype(np.float32)
            return t.c
        noir = np.array((40, 41, 44)) / 255
        orange = np.array((222, 132, 40)) / 255
        return {
            **peintres_communs(881), 'fuselage': self.peindre_fuselage, 'aile-dessus': voil(True, 851), 'aile-dessous': voil(False, 857),
            'derive': peindre_derive(self.D, c, 861, .72, 5.4, (5.6, 6.9, 8.2, 9.5, 10.8), queue, c * 1.1, (5.4, 7.6)),
            **{f'plan-{k}': peindre_voilure(self.H, d, c * (1 if d else 1.04), 865, (.9, 7.4), .70, (.12, .45), (1.6, 3.2, 4.8, 6.4), degivrage=c * 1.1)
               for k, d in (('dessus', True), ('dessous', False))},
            'nacelle': peindre_fuseau(c * .97, 47, (.62, 1.35, 2.9, 4.2), nacelle, (3.6, 2.2)), 'reservoir': peindre_fuseau(c * 1.02, 49, (-2.2, 0, 2.2)),
            'carenage': carenage, 'raccord': u(1.0, 883), 'uni': u(.97, 885), 'levre': peindre_uni(METAL * .7, 887), 'tuyere': peindre_uni(np.array((82, 76, 70)) / 255, 889, 3.0),
            'cone': peindre_uni(noir if self.J else c * .62, 891, 1.5), 'metal': peindre_uni(METAL * .9, 893, 2.0), 'feu': peindre_uni(np.array((176, 34, 30)) / 255, 895, .5),
            'pale': peindre_pale_avion(noir, JAUNE, ((.945, 2.0),)) if self.J else peindre_pale_avion(np.array((92, 94, 96)) / 255, orange, ((.93, 2.0),)),
        }


def hercules(version):
    return lambda: Hercules(version).construire()

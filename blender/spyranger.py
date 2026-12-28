# Spy'Ranger, petit drone de reconnaissance à voilure fixe : construction et peinture (voir avions.py).
#
# 3,9 m d'envergure pour 1,5 m de long ; le reste est relevé sur des photographies (approché, à vérifier). Nacelle en
# goutte posée sur son patin noir, aile haute d'un seul tenant, hélice propulsive, empennage au bout d'une poutre.
import math
import numpy as np

from voilure import *

GRIS = np.array((168, 173, 175)) / 255
CARBONE = np.array((40, 41, 43)) / 255
TERRE = np.array((132, 116, 88)) / 255
HELICE = (.815, 0.0, .272)      # centre de l'hélice

NACELLE = Fuselage([(0, 0, .218, .218), (.004, .024, .236, .200), (.018, .043, .254, .182), (.045, .061, .272, .166), (.09, .080, .292, .154), (.16, .096, .310, .148), (.22, .102, .318, .128), (.28, .106, .323, .090),
                    (.36, .108, .325, .068), (.48, .108, .325, .062), (.60, .101, .323, .062), (.70, .085, .318, .065), (.77, .064, .310, .074), (.790, .056, .306, .082), (.792, 0, .20, .19)],
                   milieu=[(0, .5), (.1, .46), (.4, .50), (.8, .5)], haut=[(0, 2.0), (.3, 2.5), (.8, 2.2)], bas=[(0, 2.0), (.3, 3.0), (.8, 2.4)])
AILE = Surface([(0, .378, .700, .312, .105), (.12, .378, .698, .312, .105), (.5, .385, .672, .316, .100), (1.0, .408, .628, .327, .092), (1.45, .446, .588, .345, .085), (1.75, .488, .564, .366, .080),
                (1.90, .528, .556, .381, .075), (1.95, .548, .554, .388, .070)], True)
DERIVE = Surface([(.040, 1.345, 1.485, 0, .10), (.055, 1.328, 1.500, 0, .11), (.10, 1.322, 1.492, 0, .12), (.15, 1.325, 1.470, 0, .12), (.26, 1.336, 1.460, 0, .11), (.33, 1.348, 1.452, 0, .10), (.358, 1.366, 1.438, 0, .09)], True)
PLAN = Surface([(0, 1.336, 1.468, .142, .10), (.12, 1.338, 1.466, .142, .10), (.24, 1.350, 1.456, .142, .09), (.33, 1.372, 1.440, .142, .08), (.37, 1.396, 1.424, .142, .07)], True)


def cellule():
    F = NACELLE
    F.tendre([[0, .004, .012, .025, .045, .07, .10, .14, .18, .22, .25, .28, .32], np.linspace(.36, .70, 7), [.74, .77, .790, .792]], 'nacelle', 'nacelle', 25, (3, 4))
    # Patin de carbone, sous la nacelle ; il porte la poutre.
    fuseau([(.245, 0, .092, .085), (.262, .040, .094, .058), (.31, .074, .090, .024), (.39, .094, .086, .005), (.50, .099, .082, .0), (.62, .090, .080, .004), (.72, .062, .078, .020), (.79, .028, .076, .038),
            (.81, 0, .06, .055)], 0, 'patin', 'patin', 0, 2.6, 20, (2, 3), miroir=False)
    tube((.74, 0, .057), (1.42, 0, .074), .0135, .0115, 'poutre', 'poutre', n=12, pas=(1, 3))
    tube((.80, 0, .0585), (.86, 0, .060), .0175, .0165, 'manchon', 'metal', n=12, pas=(0, 0))
    aile(AILE, [.0, .12, .3, .5, .75, 1.0, 1.25, 1.45, 1.62, 1.75, 1.85, 1.91], 'aile', 'aile', 15, .022, (4, 5), .03, 'gris')
    # Selle de l'aile, sur le dos de la nacelle.
    fuseau([(.325, 0, .322, .315), (.345, .048, .335, .30), (.40, .088, .347, .295), (.52, .092, .350, .295), (.64, .070, .342, .295), (.71, .034, .326, .295), (.745, 0, .310, .305)], 0, 'selle', 'gris', 0, 2.4, 16, (2, 3), miroir=False)
    derive(DERIVE, [.041, .055, .08, .12, .17, .22, .27, .31, .335, .350, .357], n=13, pas=(5, 4), fuite='gris', pied=True)
    aile(PLAN, [0, .06, .15, .24, .29, .33], 'plan', 'plan', 11, 0.0, (4, 5), .03, 'gris')


def equipement():
    # Boule optronique, à demi rentrée sous le nez.
    boule(.128, 0, .118, .058, 'boule', 'boule', 18)
    disque((.0755, 0, .100), 0, [(0, -.004), (.017, -.003), (.020, .002), (.020, .010)], 'hublot', 'verre', 14, (0, 0))
    disque((.082, .028, .128), 0, [(0, -.004), (.008, -.003), (.009, .008)], 'hublot2', 'verre', 10, (0, 0))
    # Dos : antenne de positionnement, sonde de vitesse, feu, crochet de catapulte sous le patin.
    disque((.245, 0, .318), 2, [(.022, 0), (.021, .008), (.012, .012), (0, .013)], 'antenne-dos', 'gris', 14, (0, 0))
    tige([(.268, .018, .318), (.264, .018, .345), (.250, .018, .352), (.205, .018, .353)], [.0035, .0032, .0030, .0022], 'sonde', 'metal', 6, (0, 0))
    tige([(.60, 0, .334), (.602, 0, .372), (.603, 0, .400)], [.0030, .0026, .0016], 'fouet', 'noir', 5, (0, 0))
    boule(.30, 0, .325, .008, 'feu', 'feu', 8)
    peau([anneau(s, 0, w, w, -.004, .012, 4.0, 8) for s, w in ((.40, 0), (.405, .010), (.46, .012), (.47, 0))], 'crochet', 'metal', (0, 0))
    # Moteur électrique et hélice bipale repliable.
    disque((.765, 0, HELICE[2]), 0, [(.036, -.02), (.034, .020), (.030, .030), (.012, .034), (0, .034)], 'moteur', 'metal', 18, (1, 4))
    helice(1, HELICE, .185, 2, 1, [(.15, .11), (.3, .17), (.5, .18), (.75, .14), (.95, .08), (1, .05)], cone_rond(.030, .024, bout=.012), .10, pied=.12, calage=(52, 22), recul=0.0, arriere=True)


# ---------------------------------------------------------------------------
# Peinture : les outils communs comptent en mètres d'avion ; celui-ci est dix fois plus petit.


def peindre():
    numero = texte('SR 07', .030, 1100, .0008)
    armee = texte('ARMÉE DE TERRE', .0115, 2000, .0005)
    attention = texte('NE PAS MARCHER', .008, 2600, .0004)
    encre = np.array((62, 68, 70)) / 255

    def sale(t, q, graine, force=1.0):
        patine(t, q * 8, graine, (.5, 2, 2), force)
        t.eclat(.02 * bruit(q * 160.0, graine + 3))
        k = np.clip(bruit(q * np.array((9, 40, 40)), graine + 4) - .25, 0, 1) * .22 * force
        t.eclat(-k)

    def nacelle(q, flou):
        s, y, z = q.T
        a, gauche = np.abs(y), y >= 0
        t = Toile(len(q), GRIS, flou)
        sale(t, q, 3101)
        for x in (.215, .395, .665):
            t.trait(s - x, l=.0014, force=.75)
        # Trappes de la batterie et de la radio, vis, prises d'air, puits de la boule.
        flanc = a > .05
        for x0, x1, z0, z1 in ((.405, .52, .10, .26), (.535, .64, .10, .26)):
            d = np.where(flanc, boite(s, z, x0, x1, z0, z1, .012), 9.0)
            t.trait(d, l=.0014, force=.8)
            for x in (x0 + .010, x1 - .010):
                for h in (z0 + .010, z1 - .010):
                    t.pose(np.where(flanc, np.hypot(s - x, z - h) - .0026, 9.0), METAL * .5, .9)
        t.pose(np.where(flanc, poly(s, z, [(.448, .185), (.478, .200), (.478, .170)]), 9.0), CARBONE * .7)
        t.pose(np.where(a > .03, np.hypot(s - .165, z - .245) - .0055, 9.0), CARBONE * .5)
        for k in range(4):
            t.pose(np.where(a > .03, boite(s, z, .715 + k * .013, .721 + k * .013, .17, .23, .002), 9.0), CARBONE * .6, .9)
        d = np.where(z < .20, np.hypot(s - .128, y) - .064, 9.0)
        t.pose(np.where(z < .172, d, 9.0), CARBONE * .6); t.trait(np.where(z < .185, d - .005, 9.0), l=.0016, force=.6)
        ecrire_sur(t, numero, s, z, .245, .215, gauche, encre, .9, flanc)
        t.pose(np.where(flanc, boite(s, z, .225, .235, .15, .29, .001), 9.0), JAUNE * .9, .5)
        # Herbe et terre du dernier atterrissage.
        k = np.clip((.150 - z) / .08, 0, 1) * np.clip(.35 + bruit(q * 26, 3107), 0, 1) * .55
        t.c += (TERRE - t.c) * k[:, None]
        return t.c

    def patin(q, flou):
        s, y, z = q.T
        t = Toile(len(q), CARBONE, flou)
        # Trame du carbone, usure du dessous.
        t.eclat(.10 * np.sign(np.sin(s * 520) * np.sin((y + z) * 520)))
        sale(t, q, 3111, 1.3)
        k = np.clip((.030 - z) / .02, 0, 1) * np.clip(.4 + bruit(q * np.array((14, 60, 60)), 3113), 0, 1)
        t.c += (np.array((118, 114, 104)) / 255 - t.c) * (k * .6)[:, None]
        t.trait(z - .066, l=.0014, force=.7)
        return t.c

    def voilure_(S, dessus, graine):
        fin = S.c[-1, 0]
        def f(q, flou):
            s, y, z = q.T
            a = np.abs(y)
            c, l = S.corde(s, a)
            t = Toile(len(q), GRIS * (1.03 if dessus else .95), flou)
            sale(t, q, graine, .45)
            t.trait((c - .32) * l, l=.0010, force=.35)
            if fin > 1:
                # Jonction des panneaux, volets, ruban de bord d'attaque.
                t.trait(a - .62 - .03 * np.sin(c * math.pi), l=.0018, force=.85)
                t.trait(np.where((a > .66) & (a < 1.50), (c - .76) * l, 9.0), CARBONE, .0022, .85)
                for x in (.66, 1.50):
                    t.trait(np.where(c > .76, a - x, 9.0), CARBONE, .0018, .85)
                t.pose((c - .035) * l, GRIS * .72, .7)
                rond(t, np.hypot(a - 1.22, (c - .42) * l), .045, terne=.10)
                if dessus:
                    ecrire_sur(t, attention, np.where(y > 0, .52 - (s - .52), s), a, .47, .30, True, encre, .8)
                for x in (.60, .64):
                    t.pose(np.hypot(a - x, (c - .30) * l) - .003, METAL * .5, .9)
            else:
                t.trait((c - .66) * l, CARBONE, .0018, .8)
            t.eclat(-.05 * np.clip(bruit(np.stack([s * 6, y * 70, 0 * s], 1), graine + 7), 0, 1) ** 2)
            return t.c
        return f

    def derive_(q, flou):
        s, y, z = q.T
        c, l = DERIVE.corde(s, z)
        t = Toile(len(q), GRIS, flou)
        sale(t, q, 3131)
        t.trait(np.where(z > .165, (c - .66) * l, 9.0), CARBONE, .0018, .85); t.trait(np.where(c > .66, z - .165, 9.0), CARBONE, .0016, .8)
        t.trait(z - .105, l=.0014, force=.6)
        rond(t, np.hypot(s - 1.383, z - .275), .021, terne=.05)
        t.pose(.340 - z, np.array((206, 112, 52)) / 255, .8)
        ecrire_sur(t, armee, s, z, 1.337, .113, y >= 0, encre, .85)
        return t.c

    def boule_(q, flou):
        s, y, z = q.T
        t = Toile(len(q), np.array((188, 190, 184)) / 255, flou)
        sale(t, q, 3141, .8)
        t.trait(np.abs(y) - .040, CARBONE, .0018, .8)
        t.pose(np.where((s < .11), np.hypot(y, z - .100) - .024, 9.0), CARBONE * .9)
        return t.c

    u = lambda c, g, f=.8: peindre_uni(np.asarray(c), g, f)
    return {'nacelle': nacelle, 'patin': patin, 'poutre': u(CARBONE * 1.05, 3151), 'aile-dessus': voilure_(AILE, True, 3121), 'aile-dessous': voilure_(AILE, False, 3123),
            'plan-dessus': voilure_(PLAN, True, 3125), 'plan-dessous': voilure_(PLAN, False, 3127), 'derive': derive_, 'boule': boule_, 'gris': u(GRIS, 3153), 'metal': u(METAL * .55, 3155),
            'noir': u(CARBONE, 3157), 'verre': u(np.array((34, 26, 48)) / 255, 3159, .3), 'feu': u(np.array((196, 52, 40)) / 255, 3161, .3), 'cone': u(CARBONE * .9, 3163),
            'pale': peindre_pale_avion(CARBONE * 1.05, np.array((214, 122, 48)) / 255, ((.86, 2.0),), blindage=2.0)}


def spyranger():
    cellule(); equipement()
    return peindre(), [HELICE], [], (.54, 0.0)

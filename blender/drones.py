# Drones à longue endurance (E-01) : construction et peinture (voir avions.py). MQ-9 Reaper et Patroller.
#
# Cotes publiques : MQ-9 de 11,0 m pour 20,1 m d'envergure et 3,8 m de haut ; Patroller de 8,5 m, 18 m et 2,5 m. Le
# reste est relevé sur des photographies (approché, à vérifier).
import math
import numpy as np

from bombes import gbu
from missiles import hellfire
from voilure import *

GRIS_ = np.array((146, 152, 158)) / 255
SOMBRE = np.array((112, 119, 127)) / 255
CLAIR = np.array((190, 194, 196)) / 255
NOIR_ = np.array((30, 31, 34)) / 255


def tourelle_optique(s, z, r, haut, nom):
    """Boule optronique sous le ventre : col, boule, et sa fenêtre tournée vers l'avant."""
    tube((s, 0, haut), (s, 0, z + r * .55), r * .92, r * .98, 'col-' + nom, 'uni', n=18)
    boule(s, 0, z, r, 'boule-' + nom, 'boule', 18)
    for y, l, sorte in ((0.0, .52, 'verre'), (r * .62, .22, 'verre2'), (-r * .62, .22, 'verre2')):
        a = math.sqrt(max(r * r - y * y, 0)) * .9
        disque((s - a, y, z - r * .08), 0, [(r * l * 1.18, .06), (r * l * 1.18, -.012), (r * l, -.02), (0.0, -.024)], f'fenetre-{nom}{y:.2f}', sorte, 16)


def peindre_boule(couleur, graine):
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        t.trait(np.abs(q[:, 1]) - np.abs(q[:, 1]).max() * .72, NOIR_, force=.7, l=.008)
        patine(t, q, graine, (3, 3, 3))
        return t.c
    return f


# ---------------------------------------------------------------------------
# MQ-9 Reaper.

R_FUS = Fuselage([(0.00, 0.00, 1.78, 1.78), (0.05, 0.13, 1.89, 1.67), (0.20, 0.27, 2.03, 1.57), (0.50, 0.40, 2.21, 1.47), (0.90, 0.50, 2.40, 1.40), (1.30, 0.56, 2.54, 1.36), (1.70, 0.58, 2.59, 1.33),
                  (2.20, 0.575, 2.55, 1.31), (3.00, 0.54, 2.38, 1.30), (3.80, 0.50, 2.20, 1.30), (4.60, 0.48, 2.11, 1.30), (6.00, 0.47, 2.09, 1.30), (7.50, 0.45, 2.09, 1.33), (8.50, 0.41, 2.09, 1.42),
                  (9.30, 0.35, 2.09, 1.55), (10.0, 0.28, 2.09, 1.68), (10.60, 0.20, 2.10, 1.80), (10.78, 0.17, 2.10, 1.84), (10.79, 0.0, 1.98, 1.96)],
                 milieu=[(0, .5), (.6, .40), (1.6, .30), (4.6, .36), (8, .40), (10.8, .5)], haut=[(0, 2.0), (1.6, 1.75), (4.6, 2.3), (9, 2.2), (10.8, 2.0)], bas=[(0, 2.0), (1.2, 1.5), (9, 1.6), (10.8, 2.0)])
R_AILE = Surface([(0, 6.05, 7.50, 1.92, .16), (0.5, 6.05, 7.50, 1.92, .16), (10.05, 6.62, 7.28, 2.16, .13)])
R_VENTRALE = Surface([(.76, 9.58, 10.16, 0, .09), (1.70, 8.95, 10.2, 0, .09)])
CHARNIERE = .70


def reaper():
    F = R_FUS
    F.tendre([np.linspace(0, 1, 9) ** 2 * .9, np.linspace(1.1, 5.0, 14), [6.0, 7.0, 7.9], np.linspace(8.5, 10.6, 7), [10.78, 10.79]], n=29)
    aile(R_AILE, [.35, .7, 1.5, 2.6, 4.0, 5.6, 7.2, 8.8], 'aile', 'aile', 15, .02, arrondi=.25, bout='uni')
    # Emplanture : carénage au ras du flanc.
    fuseau([(5.7, 0, .03, -.03), (5.9, .10, .12, -.10), (6.4, .16, .17, -.15), (7.1, .15, .13, -.12), (7.7, .08, .06, -.06), (7.95, 0, 0, -.01)], .42, 'emplanture', 'uni', 1.93, 2.0, 12)
    aileron([((8.72, .20, 1.98), (10.12, .20, 1.98), .10), ((9.35, 1.35, 2.90), (10.47, 1.35, 2.90), .10), ((9.93, 2.48, 3.80), (10.80, 2.48, 3.80), .09)], 'empennage', 'empennage', (0, -.63, .78), 13, (3, 4), miroir=True)
    derive(R_VENTRALE, [.76, 1.1, 1.4, 1.66], 'ventrale', 'ventrale', 11, pied=True)
    # Capot du moteur et sa prise d'air dorsale, tuyère.
    fuseau([(8.62, .15, .15, -.12), (8.56, .185, .185, -.14), (8.62, .215, .21, -.17), (8.9, .27, .25, -.22), (9.4, .32, .27, -.28), (9.9, .31, .23, -.32), (10.3, .27, .15, -.34), (10.5, .245, .09, -.36)], 0.0, 'capot', 'capot', 2.27, 2.1, 22, miroir=False)
    fuseau([(8.62, .15, .15, -.12), (8.95, .13, .12, -.10), (8.96, 0, .01, 0)], 0.0, 'conduit', 'noir', 2.27, 2.1, 16, miroir=False)
    inverser(1)
    fuseau([(10.46, .235, .235, -.235), (10.5, .25, .25, -.25), (10.74, .225, .225, -.225), (10.80, .20, .20, -.20), (10.80, 0, 0, 0)], 0.0, 'tuyere', 'tuyere', 2.03, 2.0, 20, miroir=False)
    o = (10.98, 0.0, 2.03)
    helice(1, o, 1.42, 3, 1, [(.15, .10), (.3, .13), (.5, .15), (.75, .135), (.95, .09), (1, .07)], cone_rond(.34, .165, bout=.16), 0.0, pied=.13, calage=(58, 24), recul=.0, arriere=True)
    # Pylônes, bombes guidées à l'intérieur, missiles par deux à l'extérieur.
    for i, (y, s0, s1, bas) in enumerate(((1.45, 6.0, 7.3, 1.58), (2.45, 6.05, 7.25, 1.60))):
        zz = float(R_AILE.en(np.array([y]))[2][0])
        derive(Surface([(bas, s0 + .12, s1, 0, .07), (zz, s0, s1 - .1, 0, .07)]), [bas, (bas + zz) / 2, zz - .03], f'pylone{i}', 'uni', 9, (2, 2), y=y, pied=True)
        derive(Surface([(bas, s0 + .12, s1, 0, .07), (zz, s0, s1 - .1, 0, .07)]), [bas, (bas + zz) / 2, zz - .03], f'pylone{i}', 'uni', 9, (2, 2), y=-y, pied=True)
    pe = emport(gbu, 'gbu-', [(5.25, c * 1.45, 1.41, 0) for c in (1, -1)], 1.2)
    pe.update(emport(hellfire, 'agm-', [(5.95, c * 2.45 + d, 1.39, 0) for c in (1, -1) for d in (-.19, .19)], 1.2))
    for c in (1, -1):
        dalle([(6.15, c * 2.45 - .24, 1.60), (7.35, c * 2.45 - .24, 1.60), (7.35, c * 2.45 + .24, 1.60), (6.15, c * 2.45 + .24, 1.60)], .07, 'rail', 'noir')
        for d in (-.19, .19):
            tube((6.05, c * 2.45 + d, 1.515), (7.5, c * 2.45 + d, 1.515), .035, .035, 'rail-tube', 'noir', n=6, pas=(0, 0))
    tourelle_optique(1.30, 1.09, .285, 1.42, 'nez')
    # Antenne satellite, antennes, perche anémométrique.
    tube((3.95, 0, 2.12), (3.95, 0, 2.34), .085, .06, 'mat-satellite', 'uni', n=12)
    disque((3.95, 0, 2.34), 2, [(0, -.03), (.11, -.025), (.175, .03), (.18, .07), (.13, .12), (.05, .145), (0, .147)], 'champignon', 'uni', 18, (1, 2))
    lame(4.75, 0, F.haut(4.75), .34, .13, 'mat-t', 'uni')
    dalle([(4.72, -.24, 2.47), (4.95, -.24, 2.47), (4.95, .24, 2.47), (4.72, .24, 2.47)], .025, 'antenne-t', 'uni')
    for i, (s, h) in enumerate(((5.6, .10), (6.5, .14), (7.6, .12))):
        lame(s, 0, F.haut(s), h, .12, f'lame{i}', 'uni')
    lame(4.2, 0, F.bas(4.2), .20, .16, 'lame-v', 'uni', bas=True)
    tube((.10, .06, 1.90), (-.30, .06, 1.93), .016, .010, 'perche', 'metal', n=6, pas=(0, 0))
    tube((.35, -.10, 2.10), (.35, -.10, 2.28), .012, .008, 'sonde', 'noir', n=5, pas=(0, 0))
    for c in (1, -1):
        disque((.62, c * .10, 1.50), 0, [(.05, .05), (.05, -.01), (0, -.012)], 'phare', 'verre2', 10)
    # Train : jambes fines, écartées.
    n0 = len(NAPPES)
    for g, p in ((1, 1), (-1, 2)):
        roue(6.85, g * 1.80, .24, .15, 'roue', p)
        tube((6.85, g * 1.66, .24), (6.85, g * 1.80, .24), .035, .035, 'essieu', 'acier', n=8, piece=p)
        tube((6.85, g * 1.66, .22), (6.72, g * 1.45, .48), .05, .045, 'pied', 'noir', n=8, piece=p)
        tube((6.76, g * 1.51, .40), (6.35, g * .36, 1.42), .042, .05, 'jambe', 'uni', n=8, piece=p)
        F.ouvrir(p + 3, 6.0, 7.2, g * .22, .13, 'principal')
    roue(2.98, 0, .20, .13, 'roue-avant', 3)
    for c in (1, -1):
        tube((2.98, c * .09, .20), (3.02, c * .07, .52), .022, .025, 'fourche', 'laiton', n=6, piece=3)
    tube((3.02, 0, .48), (3.10, 0, .72), .06, .055, 'pivot-avant', 'laiton', n=10, piece=3)
    tube((3.06, 0, .60), (3.62, 0, 1.38), .055, .065, 'jambe-avant', 'noir', n=10, piece=3)
    tube((3.16, 0, .72), (3.30, 0, 1.40), .03, .03, 'verin-avant', 'noir', n=6, piece=3)
    F.ouvrir(6, 2.75, 3.95, 0.0, .15, 'avant')
    for n in NAPPES[n0:]:
        n.piece += 1

    def fuselage(q, flou):
        s, y, z = q.T
        w, zh, zb, zc, _, _ = F.en(np.linspace(0, 10.79, 300))
        ligne = np.interp(s, np.linspace(0, 10.79, 300), zc)
        g = y >= 0
        t = Toile(len(q), GRIS_, flou)
        t.pose(z - ligne, SOMBRE)
        toles(t, s, z, [.95, 2.35, 3.3, 4.4, 5.6, 7.9, 9.0], [], 301, .5, .015)
        patine(t, q, 303)
        t.trait(z - ligne, force=.35, l=.008)
        # Capot de l'antenne, trappes de visite.
        t.trait(np.where((s > .9) & (s < 3.35), z - (ligne + .10), 9.0), force=.6, l=.008)
        for a, b, c, d in ((7.5, 8.2, 1.66, 1.92), (2.5, 3.1, 1.42, 1.55), (4.6, 5.2, 1.40, 1.52)):
            t.trait(boite(s, z, a, b, c, d, .03), force=.65, l=.007)
        t.pose(boite(s, z, 4.35, 4.52, 1.44, 1.50), JAUNE)
        rond(t, np.hypot(s - 8.35, z - 1.83), .13)
        inscription(t, "ARMÉE DE L'AIR ET DE L'ESPACE", .10, s, z, 3.45, 1.75, g, SOMBRE * .55)
        inscription(t, 'REAPER', .10, s, z, 2.0, 1.86, g, SOMBRE * .55)
        return t.c

    def empennage(q, flou):
        s, y, z = q.T
        t = Toile(len(q), GRIS_ * 1.02, flou)
        k = (z - 1.98) / 1.82
        bf, ba = 10.12 + .68 * k, 8.72 + 1.21 * k
        c = (s - ba) / (bf - ba)
        patine(t, q, 311, (.8, 1.5, 1.5))
        t.trait((c - CHARNIERE) * (bf - ba), NOIR_, force=.75, l=.01, ou=(k > .1) & (k < .96))
        for x in (.1, .52, .96):
            t.trait((k - x) * 1.8, NOIR_, force=.7, l=.01, ou=(c > CHARNIERE))
        t.pose((c - .05) * (bf - ba), GRIS_ * .72, .8)
        drapeau(t, s, z, 9.72, 3.12, .17)
        return t.c

    def ventrale(q, flou):
        s, y, z = q.T
        t = Toile(len(q), SOMBRE, flou)
        patine(t, q, 315)
        c, l = R_VENTRALE.corde(s, z)
        t.trait((c - .68) * l, NOIR_, force=.75, l=.01, ou=z < 1.45)
        inscription(t, '33', .22, s, z, 9.55, 1.12, y >= 0, NOIR_)
        return t.c
    voil = lambda d: peindre_voilure(R_AILE, d, GRIS_ * (1.02 if d else .93), 321 + d, (.8, 3.6, 6.9, 9.7), .72, (.14, .48), (2.0, 3.4, 5.0, 6.6, 8.2, 9.4), degivrage=GRIS_ * .72,
                                     decor=lambda t, s, a, z, k, l: rond(t, np.hypot(a - 8.6, (k - .40) * l), .17))
    u = lambda c, g, f=.8: peindre_uni(c, g, f)
    return ({**peintres_communs(331, (70, 72, 76)), **pe, 'fuselage': fuselage, 'aile-dessus': voil(True), 'aile-dessous': voil(False), 'empennage': empennage, 'ventrale': ventrale,
             'capot': peindre_fuseau(GRIS_ * 1.02, 335, (9.0, 9.6, 10.25)), 'uni': u(GRIS_, 337), 'boule': peindre_boule(GRIS_ * .92, 339), 'verre': u(np.array((22, 25, 38)) / 255, 341, .3), 'verre2': u(np.array((36, 38, 54)) / 255, 343, .3),
             'tuyere': u(np.array((142, 134, 122)) / 255, 345, 2.0), 'cone': u(GRIS_ * .9, 347), 'metal': u(METAL, 349), 'laiton': u(np.array((140, 122, 78)) / 255, 351),
             'pale': peindre_pale_avion(NOIR_, JAUNE, ((.96, 2.0), (.86, .90)), blindage=2.0)},
            [o], [(TRAIN, 0, 0, (6.35, .36, 1.42)), (TRAIN, 0, 0, (6.35, -.36, 1.42)), (TRAIN, 1, 0, (3.62, 0.0, 1.36)),
                  (TRAIN, 0, 0, (6.6, .30, 1.30)), (TRAIN, 0, 0, (6.6, -.30, 1.30)), (TRAIN, 1, 0, (2.75, 0.0, 1.30))], (6.2, 0.0))


# ---------------------------------------------------------------------------
# Patroller.

P_FUS = Fuselage([(.34, 0.0, 1.32, 1.32), (.345, .23, 1.55, 1.09), (.50, .30, 1.62, 1.00), (.80, .40, 1.72, .87), (1.20, .50, 1.82, .77), (1.70, .57, 1.88, .71), (2.20, .58, 1.89, .70), (2.80, .54, 1.83, .73),
                  (3.40, .43, 1.72, .84), (4.00, .30, 1.62, 1.00), (4.60, .20, 1.56, 1.12), (5.40, .15, 1.51, 1.20), (6.50, .125, 1.48, 1.23), (7.60, .11, 1.46, 1.24), (8.20, .07, 1.43, 1.28), (8.40, .03, 1.39, 1.32), (8.42, 0, 1.36, 1.35)],
                 milieu=[(.3, .5), (1.7, .48), (4.6, .5), (8.5, .5)], haut=[(.3, 2.0), (2, 2.15), (9, 2.0)], bas=[(.3, 2.0), (2, 2.1), (9, 2.0)])
P_AILE = Surface([(0, 2.35, 3.45, 1.56, .16), (1.8, 2.35, 3.42, 1.60, .16), (5.5, 2.50, 3.30, 1.75, .14), (8.75, 2.88, 3.42, 1.90, .12)])
P_DERIVE = Surface([(1.38, 7.0, 8.30, 0, .10), (1.7, 7.28, 8.34, 0, .10), (2.36, 7.62, 8.42, 0, .10)])
P_PLAN = Surface([(0, 7.66, 8.42, 2.36, .10), (1.42, 7.86, 8.38, 2.36, .10)])
P_AILETTE = Surface([(1.86, 2.95, 3.45, 0, .10), (2.1, 3.08, 3.48, 0, .09), (2.55, 3.32, 3.60, 0, .08)])


def patroller():
    F = P_FUS
    F.tendre([.34 + np.linspace(0, 1, 4) ** 2 * .05, np.linspace(.5, 4.6, 15), [5.4, 6.5, 7.6, 8.2, 8.4, 8.42]], n=27)
    aile(P_AILE, [.35, .7, 1.8, 3.2, 4.6, 5.5, 6.8, 7.9], 'aile', 'aile', 15, .02, arrondi=0.0, bout='uni')
    fuseau([(1.95, 0, .02, -.02), (2.15, .10, .10, -.10), (2.6, .15, .16, -.15), (3.3, .13, .12, -.11), (3.75, .05, .05, -.05), (3.95, 0, 0, 0)], .50, 'emplanture', 'uni', 1.57, 2.0, 12)
    derive(P_DERIVE, [1.38, 1.6, 1.85, 2.1, 2.34], 'derive', 'derive', 13)
    aile(P_PLAN, [.08, .5, .95], 'plan', 'plan', 11, 0.0, arrondi=.12, bout='uni')
    fuseau([(7.52, 0, .02, -.02), (7.6, .05, .05, -.05), (7.9, .075, .07, -.07), (8.4, .05, .05, -.05), (8.55, 0, 0, 0)], 0.0, 'bulbe', 'uni', 2.37, 2.0, 12, miroir=False)
    tube((8.0, 0, 2.42), (8.0, 0, 2.50), .05, .045, 'camera', 'noir', n=10)
    for g in (1, -1):
        derive(P_AILETTE, [1.86, 1.98, 2.15, 2.35, 2.55], f'ailette{g}', 'uni', 9, (2, 2), y=g * 8.75, pied=True)
    # Nacelles sous l'aile.
    fuseau([(1.55, 0, .01, -.01), (1.60, .07, .07, -.07), (1.8, .14, .14, -.14), (2.2, .20, .20, -.20), (2.8, .21, .21, -.21), (3.3, .17, .17, -.17), (3.8, .08, .08, -.08), (4.0, 0, 0, 0)], 1.8, 'nacelle', 'nacelle', 1.24, 2.0, 16)
    fuseau([(2.3, 0, 1.55, 1.38), (2.36, .035, 1.55, 1.38), (2.8, .05, 1.55, 1.38), (3.2, .03, 1.55, 1.38), (3.3, 0, 1.55, 1.38)], 1.8, 'pylone', 'uni', 0.0, 3.0, 10, (1, 2))
    tourelle_optique(1.72, .56, .20, .76, 'ventre')
    o = (.22, 0.0, 1.32)
    helice(1, o, .92, 3, 1, [(.24, .13), (.35, .17), (.55, .17), (.8, .13), (.95, .09), (1, .06)], cone_rond(.36, .225, bout=.13, pointe=1.45), .12, pied=.22, calage=(56, 26), recul=.0)
    for i, (s, h) in enumerate(((3.3, .28), (4.3, .16), (5.2, .10))):
        lame(s, 0, F.haut(s), h, .09, f'lame{i}', 'uni')
    lame(3.2, 0, F.bas(3.2), .16, .12, 'lame-v', 'uni', bas=True)
    tube((2.9, 5.2, 1.70), (2.12, 5.2, 1.72), .014, .010, 'perche', 'metal', n=6, pas=(0, 0))
    n0 = len(NAPPES)
    for g, p in ((1, 1), (-1, 2)):
        roue(3.25, g * 1.02, .19, .13, 'roue', p)
        tube((3.25, g * .90, .19), (3.25, g * 1.02, .19), .03, .03, 'essieu', 'acier', n=8, piece=p)
        tube((3.25, g * .90, .17), (3.12, g * .84, .46), .035, .035, 'pied', 'uni', n=8, piece=p)
        tube((3.12, g * .84, .43), (2.95, g * .36, .86), .045, .05, 'jambe', 'uni', n=8, piece=p)
        tube((3.2, g * .87, .28), (2.95, g * .70, .58), .02, .022, 'amortisseur', 'chrome', n=6, piece=p)
        F.ouvrir(p + 3, 2.75, 3.3, g * .26, .11, 'principal')
    roue(.95, 0, .18, .11, 'roue-avant', 3)
    for c in (1, -1):
        tube((.95, c * .075, .18), (.98, c * .055, .42), .018, .02, 'fourche', 'uni', n=6, piece=3)
    tube((.98, 0, .38), (1.02, 0, .84), .04, .045, 'jambe-avant', 'uni', n=10, piece=3)
    disque((.93, 0, .60), 0, [(.04, .05), (.045, 0), (.04, -.01), (0, -.012)], 'phare', 'verre2', 10, piece=3)
    F.ouvrir(6, .82, 1.4, 0.0, .11, 'avant')
    for n in NAPPES[n0:]:
        n.piece += 1
    encre = np.array((58, 66, 60)) / 255

    def fuselage(q, flou):
        s, y, z = q.T
        g = y >= 0
        t = Toile(len(q), CLAIR, flou)
        toles(t, s, z, [.62, 1.28, 2.05, 4.55, 6.4], [], 361, .5, .012)
        patine(t, q, 363, force=.7)
        # Capot du moteur, prises d'air, échappement.
        t.trait(np.where(s < 1.28, z - (1.20 + .10 * (s - .6)), 9.0), force=.5, l=.008)
        for h in (1.50, 1.12):
            t.pose(np.where(s < .48, np.hypot((np.abs(y) - .15) * 1.0, (z - h) * 1.6) - .07, 9.0), NOIR_)
        t.pose(boite(s, z, .82, 1.12, 1.00, 1.07, .02), NOIR_, .85)
        t.eclat(-.22 * np.exp(-((z - .90) / .14) ** 2) * np.clip((s - 1.0) * 2, 0, 1) * np.clip((2.6 - s) / 1.4, 0, 1) * (.8 + .4 * bruit(q * 5, 367)))
        for a, b, c, d in ((1.45, 1.95, 1.42, 1.70), (2.3, 2.75, .92, 1.15), (3.5, 3.9, 1.28, 1.45)):
            t.trait(boite(s, z, a, b, c, d, .03), force=.6, l=.007)
        inscription(t, 'ARMÉE DE TERRE', .115, s, z, 4.55, 1.31, g, encre)
        rond(t, np.hypot(s - 6.35, z - 1.355), .085)
        inscription(t, 'PATROLLER', .13, s, z, 1.42, 1.22, g, encre)
        return t.c

    def queue(t, s, y, z, k, l):
        drapeau(t, s, z, 7.72, 2.05, .13)
        inscription(t, '61 RA', .12, s, z, 7.44, 1.72, y >= 0, encre)
    voil = lambda d: peindre_voilure(P_AILE, d, CLAIR * (1.0 if d else .97), 371 + d, (.9, 3.6, 6.2, 8.4), .74, (.30,), (1.8, 5.5, 8.4), decor=lambda t, s, a, z, k, l: rond(t, np.hypot(a - 7.2, (k - .40) * l), .16))
    u = lambda c, g, f=.7: peindre_uni(c, g, f)
    plan = lambda d: peindre_voilure(P_PLAN, d, CLAIR, 375 + d, (.12, 1.36), .66, (.3,), ())
    return ({**peintres_communs(381, (176, 180, 182)), 'fuselage': fuselage, 'aile-dessus': voil(True), 'aile-dessous': voil(False), 'derive': peindre_derive(P_DERIVE, CLAIR, 383, .66, 1.52, (), queue),
             'plan-dessus': plan(True), 'plan-dessous': plan(False), 'nacelle': peindre_fuseau(CLAIR, 385, (2.0, 2.6, 3.2)), 'uni': u(CLAIR, 387), 'boule': peindre_boule(CLAIR * .8, 389),
             'verre': u(np.array((30, 32, 44)) / 255, 391, .3), 'verre2': u(np.array((52, 52, 66)) / 255, 393, .3), 'cone': u(CLAIR * .92, 395), 'metal': u(METAL, 397),
             'pale': peindre_pale_avion(CLAIR * .93, NOIR_, ((.90, .925), (.95, .975)), blindage=.35, usure=.3)},
            [o], [(TRAIN, 0, 0, (2.95, .36, .86)), (TRAIN, 0, 0, (2.95, -.36, .86)), (TRAIN, 1, 0, (1.02, 0.0, .84)),
                  (TRAIN, 0, 0, (3.0, .30, .77)), (TRAIN, 0, 0, (3.0, -.30, .77)), (TRAIN, 1, 0, (.85, 0.0, .80))], (2.9, 0.0))

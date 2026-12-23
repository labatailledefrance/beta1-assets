# NH90 NFH Caïman Marine : construction et peinture (voir helicos.py).
import math
import numpy as np

from nappes import *
from cellule import *

ROTOR_, QUEUE, AVANT, GAUCHE, DROITE, LOGE = range(1, 7)     # pièces
GRIS = np.array((142, 151, 156)) / 255
SOMBRE = np.array((112, 121, 127)) / 255
TETE = (5.80, 0.0, 4.42)        # centre du rotor
ANTICOUPLE = (15.60, 0.40, 3.74)
R, RQ = 8.15, 1.60

# Demi-coupes, du ventre au dos : fond, bord du fond, bas du flanc, arête la plus large, haut du flanc, bord du toit,
# épaule du capotage, dos.
CORPS = [
    (0.00, ovale(0.015, 1.46, 1.49, 1.475)), (0.08, ovale(0.20, 1.30, 1.67, 1.48)), (0.30, ovale(0.40, 1.12, 1.84, 1.49)),
    (0.75, ovale(0.66, 0.96, 2.00, 1.52)),
    (1.25, [(0, .84), (.48, .87), (.80, 1.14), (.94, 1.56), (.87, 1.88), (.66, 2.10), (.36, 2.19), (0, 2.21)]),
    (1.90, [(0, .74), (.64, .77), (.99, 1.13), (1.13, 1.62), (1.04, 2.06), (.84, 2.40), (.46, 2.58), (0, 2.62)]),
    (2.65, [(0, .70), (.78, .72), (1.12, 1.13), (1.27, 1.66), (1.14, 2.24), (.94, 2.68), (.54, 2.92), (0, 2.97)]),
    (3.30, [(0, .70), (.84, .715), (1.17, 1.14), (1.32, 1.68), (1.16, 2.30), (.99, 2.78), (.64, 3.10), (0, 3.18)]),
    (4.30, [(0, .70), (.86, .715), (1.19, 1.14), (1.34, 1.68), (1.16, 2.30), (1.01, 2.80), (.76, 3.36), (0, 3.56)]),
    (5.60, [(0, .70), (.86, .715), (1.19, 1.14), (1.34, 1.68), (1.16, 2.30), (1.01, 2.80), (.78, 3.56), (0, 3.80)]),
    (7.00, [(0, .70), (.86, .715), (1.19, 1.14), (1.34, 1.68), (1.16, 2.30), (1.00, 2.78), (.76, 3.46), (0, 3.70)]),
    (8.00, [(0, .75), (.84, .78), (1.17, 1.19), (1.31, 1.72), (1.12, 2.30), (.93, 2.76), (.64, 3.22), (0, 3.38)]),
    (9.10, [(0, 1.08), (.68, 1.13), (.95, 1.48), (1.08, 1.90), (.92, 2.34), (.73, 2.70), (.42, 2.93), (0, 2.99)]),
    (10.3, [(0, 1.62), (.44, 1.66), (.63, 1.92), (.72, 2.20), (.63, 2.50), (.48, 2.72), (.24, 2.84), (0, 2.87)]),
    (11.6, [(0, 1.94), (.30, 1.96), (.44, 2.13), (.50, 2.33), (.44, 2.54), (.34, 2.71), (.17, 2.81), (0, 2.83)]),
    (13.6, [(0, 2.12), (.23, 2.14), (.33, 2.26), (.37, 2.42), (.33, 2.58), (.25, 2.71), (.13, 2.78), (0, 2.80)]),
    (15.0, [(0, 2.24), (.16, 2.25), (.23, 2.34), (.26, 2.46), (.23, 2.59), (.17, 2.69), (.09, 2.74), (0, 2.75)]),
    (15.42, [(0, 2.38), (.05, 2.385), (.08, 2.42), (.09, 2.48), (.08, 2.55), (.05, 2.59), (.02, 2.61), (0, 2.615)])]


def cellule():
    s = np.concatenate([[0, .03, .08, .17, .30, .50, .75, 1.0], np.linspace(1.25, 4.3, 13), np.linspace(4.7, 7.6, 8),
                        np.linspace(8.0, 11.6, 11), [12.4, 13.2, 14.0, 14.7, 15.0, 15.25, 15.42]])
    coque(CORPS, s, 25, 'corps', 'corps', vif=.6)
    # Dérive et ses rotors ; empennage à droite seulement, haubané sur la dérive.
    aileron([((13.75, 0, 2.45), (15.38, 0, 2.38), .13), ((14.15, 0, 2.80), (15.44, 0, 2.70), .16), ((14.62, 0, 3.20), (15.64, 0, 3.10), .19),
             ((15.12, 0, 3.66), (15.90, 0, 3.58), .24), ((15.24, 0, 3.86), (15.96, 0, 3.80), .22), ((15.36, 0, 3.94), (15.92, 0, 3.90), .12)],
            'derive', 'derive', (0, 1, 0), 13, (2, 4))
    ogive([(15.18, 0, 3.68, 3.80), (15.24, .10, 3.60, 3.88), (15.45, .15, 3.56, 3.93), (15.80, .14, 3.57, 3.92), (16.02, .08, 3.64, 3.86),
           (16.08, 0, 3.72, 3.78)], 0.02, 'boite-arriere', 'uni')
    tube((15.60, 0.10, 3.74), (15.60, 0.30, 3.74), .13, .10, 'arbre-arriere', 'titane', n=12)
    aileron([((14.12, -.18, 2.47), (15.18, -.18, 2.45), .11), ((14.60, -2.10, 2.52), (15.36, -2.10, 2.50), .10),
             ((14.76, -2.36, 2.53), (15.34, -2.36, 2.51), .07)], 'empennage', 'uni', (0, 0, 1), 11, (1, 4))
    tube((15.05, -.04, 3.16), (14.98, -1.12, 2.54), .028, .028, 'hauban', 'uni', n=6)


def capotage():
    # Filtres des entrées d'air, tuyères et leurs carénages.
    for c in (1, -1):
        g = 'g' if c > 0 else 'd'
        peau([anneau(s, c * y, w, w, 3.17 - h, 3.17 + h, 2.1, 16) for s, y, w, h in
              ((4.02, .95, 0, .02), (4.06, .98, .10, .12), (4.25, 1.02, .19, .20), (4.65, 1.03, .23, .235), (5.05, 1.00, .20, .20), (5.32, .94, .10, .12),
               (5.38, .92, 0, .02))], 'filtre-' + g, 'filtre', (2, 2))
        peau([anneau(s, c * y, w, w, 3.14 - h, 3.14 + h, 2.4, 16) for s, y, w, h in
              ((6.75, .62, .02, .05), (6.95, .72, .20, .18), (7.35, .80, .24, .21), (7.85, .86, .22, .20), (8.00, .88, .20, .18))],
             'carenage-tuyere-' + g, 'uni', (2, 2))
        tige([(7.80, c * .82, 3.14), (8.00, c * .87, 3.14), (8.16, c * .95, 3.15), (8.27, c * 1.04, 3.16)], [.165, .165, .165, .17], 'tuyere-' + g, 'suie', 14)
        disque((8.30, c * 1.065, 3.162), 0, [(0, -.05), (.14, -.04), (.145, 0.0), (0, .0)], 'fond-tuyere', 'noir', 14, (0, 0))
        # Sabots du train, sur l'arrière du flanc.
        peau([anneau(s, c * y, w, w, b, h, 2.6, 18) for s, y, w, b, h in
              ((5.95, 1.16, 0, 1.12, 1.16), (6.02, 1.20, .12, 1.02, 1.28), (6.30, 1.30, .26, .92, 1.42), (6.90, 1.38, .34, .86, 1.50), (7.70, 1.38, .34, .88, 1.50),
               (8.30, 1.28, .26, .98, 1.46), (8.70, 1.16, .12, 1.12, 1.38), (8.80, 1.12, 0, 1.22, 1.28))], 'sabot-' + g, 'sabot', (2, 3))
        # Flotteurs de secours, repliés sous le plancher de la cabine.
        ogive([(3.95, 0, .84, .88), (4.0, .09, .78, .98), (4.6, .11, .77, 1.0), (5.5, .11, .77, 1.0), (5.72, .08, .80, .97), (5.76, 0, .86, .90)],
              c * 1.06, 'flotteur-' + g, 'sabot', 3.0, 12)
        # Coffret de détection et bulle d'observation, au bout de la cabine.
        boule(8.62, c * 1.10, 2.02, .16, 'detecteur-' + g, 'optique')
    # Pied du mât.
    ogive([(4.55, 0, 3.55, 3.60), (4.75, .34, 3.45, 3.80), (5.25, .52, 3.40, 3.98), (5.85, .56, 3.40, 4.02), (6.45, .48, 3.40, 3.94), (7.05, .28, 3.45, 3.80),
           (7.35, 0, 3.55, 3.62)], 0, 'pied-du-mat', 'uni', 2.4, 20)


def equipement():
    # Radar ventral, dans son radôme plat.
    disque((3.05, 0, .58), 2, [(0, -.26), (.55, -.255), (.84, -.21), (.94, -.12), (.95, .02), (.90, .16), (0, .17)], 'radar', 'radar', 32, (1, 4))
    # Boule optronique, sous la pointe du nez.
    tube((.22, 0, 1.24), (.22, 0, 1.12), .12, .15, 'pied-boule', 'uni', n=14)
    boule(.20, 0, 1.00, .205, 'boule', 'boule', 18)
    for y in (.075, -.075):
        disque((.012, y, 1.02), 0, [(0, -.012), (.055, -.010), (.060, .02), (.0, .03)], f'hublot-{y}', 'verre-optique', 12, (0, 0))
    # Treuil de sauvetage, à droite au-dessus de la porte.
    tige([(4.45, -.95, 3.02), (4.45, -1.30, 3.10), (4.45, -1.58, 3.06)], [.06, .055, .05], 'potence', 'uni', 8)
    ogive([(4.15, 0, 2.90, 2.96), (4.18, .10, 2.84, 3.06), (4.70, .11, 2.83, 3.07), (4.80, 0, 2.90, 2.98)], -1.56, 'treuil', 'gomme', 3.4, 12)
    # Antennes, coupe-câbles, sondes.
    lame(3.15, .45, 3.06, .34, .26, 'lame-toit', ep=.022)
    lame(1.55, 0, 2.36, .20, .14, 'coupe-cable-haut', 'antenne', ep=.012)
    lame(1.05, 0, .90, .22, .14, 'coupe-cable-bas', 'antenne', bas=True, ep=.012)
    lame(9.3, 0, 1.18, .26, .22, 'lame-ventre', bas=True)
    lame(13.3, 0, 2.12, .24, .20, 'lame-queue', bas=True)
    lame(10.9, 0, 2.83, .16, .16, 'lame-dos')
    boule(12.3, 0, 2.80, .10, 'dome-dos', 'antenne', 10)
    for c in (1, -1):
        tige([(.42, c * .42, 1.62), (.36, c * .54, 1.64), (.10, c * .56, 1.64)], [.020, .018, .010], f'sonde{c}', 'antenne', 6, (0, 0))
        # Antenne filaire le long de la poutre.
        tube((9.6, c * .92, 2.62), (13.4, c * .43, 2.64), .010, .010, f'fil{c}', 'antenne', n=4, pas=(0, 0))
        for s in (9.62, 11.5, 13.38):
            y = float(np.interp(s, (9.6, 13.4), (.92, .43)))
            tube((s, c * (y - .16), 2.60), (s, c * y, 2.63), .012, .012, f'plot{c}', 'antenne', n=4, pas=(0, 0))
        # Essuie-glaces et marchepied.
        tube((1.36, c * .16, 2.235), (1.98, c * .48, 2.590), .012, .010, f'essuie{c}', 'gomme', n=4, pas=(0, 0))
        tube((3.4, c * 1.16, .80), (5.6, c * 1.16, .80), .025, .025, f'rail{c}', 'antenne', n=6, pas=(0, 0))
    # Harpon d'appontage, sous le ventre.
    disque((6.35, 0, .70), 2, [(0, -.10), (.16, -.09), (.18, .02), (0, .03)], 'harpon', 'acier', 14, (1, 2))


def rotors():
    n0 = len(NAPPES)
    pale(TETE, [(.95, .09, .13, 0, .55), (1.30, .13, .20, 0, .34), (1.75, .23, .41, -.005, .15), (3.0, .23, .41, -.02, .12), (4.6, .23, .41, -.05, .11),
                (6.2, .23, .41, -.09, .10), (7.35, .23, .41, -.125, .09), (7.75, .16, .42, -.14, .09), (7.98, .03, .44, -.15, .09), (8.10, -.12, .455, -.155, .09),
                (8.15, -.28, .46, -.16, .08)], 'pale', ROTOR_, calage=5.0)
    repeter(n0, 4, TETE, 2)
    moyeu(TETE, .62, 4, 3.92, ROTOR_, 1.05)
    disque(TETE, 2, [(.30, .09), (.62, .10), (.66, .15), (.50, .21), (0, .24)], 'coiffe', 'gomme', 24, (1, 4), ROTOR_)
    n0 = len(NAPPES)
    pale(ANTICOUPLE, [(.20, .05, .07, 0, .5), (.36, .10, .16, 0, .2), (.9, .10, .19, 0, .12), (1.45, .10, .19, 0, .10), (1.60, .04, .18, 0, .09)], 'pale-queue', QUEUE, 1,
         7, (2, 3), 12.0)
    repeter(n0, 4, ANTICOUPLE, 1)
    disque(ANTICOUPLE, 1, [(0, -.10), (.13, -.09), (.20, -.04), (.21, .05), (.12, .11), (0, .13)], 'moyeu-queue', 'titane', 16, (1, 4), QUEUE)


def trains():
    jambe_de_train(AVANT, 1.62, 0.0, .24, .15, .92, 'avant', diabolo=.17, tire=.55)
    for c, piece in ((1, GAUCHE), (-1, DROITE)):
        jambe_de_train(piece, 7.62, c * 1.60, .33, .24, 1.10, 'principal', devers=.10, tire=-.55)
    logement(LOGE, 1.30, 2.30, 0, .24, .745, 'avant')


# ---------------------------------------------------------------------------
# Peinture.


def peindre():
    marine = texte('MARINE', .22, 220)
    numero = texte('NFH 14', .13, 260, .004)
    danger = texte('DANGER', .07, 400, .003)

    def corps(q, flou):
        s, y, z = q.T
        a, gauche = np.abs(y), y >= 0
        t = Toile(len(q), GRIS, flou)
        toles(t, s, z, [.75, 1.45, 2.30, 3.12, 4.10, 5.25, 6.30, 7.35, 8.15, 9.2, 10.35, 11.6, 12.8, 14.0, 14.9], [1.10, 1.66, 2.30, 2.78, 3.22], 41, .42, .018)
        rivets(t, s, z, [3.12, 6.30, 8.15, 10.35, 12.8], [1.66, 2.78])
        patine(t, q, 301, (.3, 2, 2))
        t.eclat(-.09 * np.clip((1.15 - z) / .5, 0, 1))
        # Nez : radôme, puis tablier antireflet devant le pare-brise.
        t.pose(s - .34, SOMBRE * .95); t.trait(s - .34, l=.006, force=.8)
        # Pare-brise : deux glaces, un montant au milieu ; il suit le toit.
        front = z > 1.86
        d = np.where(front & (z > 2.02 + (a - .5) * .10), poly(s, a, [(1.20, .055), (1.27, .60), (1.58, .86), (2.42, .955), (2.48, .70), (2.44, .055)]), 9.0)
        vitre(t, d, q, 311)
        # Portes du poste et leurs glaces ; hublots bas du nez.
        flanc = a > .60
        d = np.where(flanc, poly(s, z, [(1.78, 1.78), (1.98, 2.18), (2.36, 2.60), (2.95, 2.68), (3.00, 1.80)]), 9.0)
        vitre(t, d, q, 312)
        t.trait(np.where(flanc, poly(s, z, [(1.66, .98), (1.66, 1.78), (1.92, 2.26), (2.33, 2.72), (3.06, 2.76), (3.08, .98)]), 9.0), l=.007, force=.75)
        d = np.where(a > .35, poly(s, z, [(.62, 1.18), (.60, 1.52), (.78, 1.66), (1.38, 1.60), (1.46, 1.18), (1.10, 1.06)]), 9.0)
        vitre(t, d, q, 313)
        # Portes de cabine coulissantes, leurs glaces éjectables et les hublots.
        for x0, x1 in ((3.18, 4.42), (4.46, 5.98)):
            t.trait(np.where(flanc, boite(s, z, x0, x1, .94, 2.72, .08), 9.0), l=.008, force=.8)
        t.trait(np.where(flanc & (s > 3.2) & (s < 7.6), z - 2.76, 9.0), NOIR, .014, .7)
        for x0, x1, z0, z1 in ((3.44, 4.10, 1.78, 2.44), (4.98, 5.62, 1.78, 2.44)):
            d = np.where(flanc, boite(s, z, x0, x1, z0, z1, .10), 9.0)
            u = np.maximum(np.abs(s - (x0 + x1) / 2) - (x1 - x0) / 2, 0) + np.maximum(np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2, 0)
            dents = np.where(((s + z) / .15) % 1 < .55, d - .075, 9.0)
            t.pose(np.where(d > .02, dents, 9.0), NOIR * 1.3, .85)
            vitre(t, d, q, 314, .035)
        for x0, x1 in ((6.42, 6.72), (7.28, 7.55)):
            vitre(t, np.where(flanc, boite(s, z, x0, x1, 1.82, 2.36, .07), 9.0), q, 315)
        # Grilles et trappes du capotage.
        for x0, x1, z0, z1 in ((3.62, 3.90, 2.92, 3.14), (5.55, 5.85, 3.20, 3.42), (6.12, 6.50, 3.22, 3.46)):
            d = np.where(a > .3, boite(s, z, x0, x1, z0, z1, .03), 9.0)
            t.pose(d, NOIR * 1.3, .9)
            t.trait(np.where(d < 0, (z * 24 % 1 - .5) / 24, 9.0), SOMBRE * .7, .006, .7)
        for x0, x1, z0, z1 in ((4.35, 5.35, 2.88, 3.36), (6.62, 7.45, 2.86, 3.36), (7.62, 8.3, 2.40, 2.62), (6.42, 7.0, 1.30, 1.55), (8.55, 9.05, 1.60, 1.95), (9.5, 9.95, 2.1, 2.5),
                               (3.35, 3.7, 1.08, 1.4), (11.9, 12.4, 2.3, 2.6)):
            t.trait(np.where(a > .25, boite(s, z, x0, x1, z0, z1, .04), 9.0), l=.005, force=.55)
        # Rampe arrière, sous la queue.
        t.trait(np.where(z < 1.78, boite(s, a, 7.95, 10.1, -.5, .60, .05), 9.0), l=.008, force=.7)
        # Marques : cocarde à l'ancre, MARINE sur la poutre, numéro, consignes.
        d = np.hypot(s - 8.92, z - 2.36)
        rond(t, np.where(flanc | (s > 8), d, 9.0), .20, terne=.12)
        ancre(t, s - 8.92, z - 2.36, .19, a > .4)
        ecrire_sur(t, marine, s, z, 10.75, 2.26, gauche, SOMBRE * .62, .8, a > .2)
        ecrire_sur(t, numero, s, z, 2.32, 1.42, gauche, SOMBRE * .55, .8, flanc)
        ecrire_sur(t, danger, s, z, 14.15, 2.52, gauche, ROUGE_FR * .9, .85)
        t.pose(np.where(flanc, poly(s, z, [(3.24, 1.02), (3.34, 1.02), (3.29, 1.10)]), 9.0), JAUNE, .8)
        # Suie derrière les tuyères, huile sous le capotage, usure du seuil.
        t.eclat(-.42 * np.exp(-((z - 3.0 + (s - 8.2) * .16) / .24) ** 2) * np.clip((s - 8.1) / .3, 0, 1) * np.clip((11.6 - s) / 3.2, 0, 1) * (a > .12))
        t.eclat(-.14 * np.clip(bruit(q * np.array([7, 7, .7]), 321), 0, 1) * np.clip((3.0 - z) / .3, 0, 1) * np.clip((z - 1.9) / .8, 0, 1) * (s > 4.2) * (s < 8.2))
        t.eclat(-.12 * np.clip(bruit(q * np.array([2.0, 2.0, 9.0]), 322), 0, 1) * np.clip((1.25 - z) / .3, 0, 1))
        return t.c

    def derive(q, flou):
        s, y, z = q.T
        t = Toile(len(q), GRIS, flou)
        toles(t, s - .8 * (z - 2.6), z, [14.1, 14.75, 15.1], [2.85, 3.25, 3.60], 43, .4, .016)
        patine(t, q, 331, (1, 2, .6))
        t.trait(s - .66 * (z - 2.6) - 14.95, l=.006, force=.6)
        t.pose(3.90 - z, np.array((60, 118, 150)) / 255, .8)
        return t.c

    def sabot(q, flou):
        s, y, z = q.T
        t = Toile(len(q), GRIS * 1.03, flou)
        toles(t, s, z, [4.6, 5.2, 6.5, 7.1, 7.9, 8.4], [1.20], 47, .4, .02)
        patine(t, q, 341, (.5, 2, 2), 1.3)
        t.pose(np.where(np.abs(y) > 1.4, np.hypot(s - 6.35, z - 1.24) - .05, 9.0), np.array((60, 150, 110)) / 255 , .8)
        t.eclat(-.14 * np.clip((1.05 - z) / .25, 0, 1))
        return t.c

    def filtre(q, flou):
        s, y, z = q.T
        t = Toile(len(q), NOIR * 1.35, flou)
        t.trait((z * 17 % 1 - .5) / 17, NOIR * .7, .007, .7); t.trait((s * 17 % 1 - .5) / 17, NOIR * .7, .007, .7)
        t.trait(s - 4.17, SOMBRE, .02, .8); t.trait(s - 5.14, SOMBRE, .02, .8)
        return t.c

    def radar(q, flou):
        s, y, z = q.T
        t = Toile(len(q), SOMBRE * 1.08, flou)
        patine(t, q, 351, (1, 1, 3))
        t.trait(z - .60, l=.008, force=.8)
        n = (np.arctan2(y, s - 3.05) * 18 / math.pi % 1 - .5) * .16
        t.pose(np.where(z > .60, np.hypot(n, z - .66) - .012, 9.0), JOINT, .6)
        t.eclat(-.10 * np.clip(bruit(q * 5.0, 352), 0, 1))
        return t.c

    def boule_(q, flou):
        t = Toile(len(q), SOMBRE * 1.1, flou)
        patine(t, q, 361)
        t.trait(np.abs(q[:, 1]) - .135, NOIR, .008, .8)
        t.pose(np.where(q[:, 0] < .1, boite(q[:, 1], q[:, 2], -.115, .115, .93, 1.11, .04), 9.0), NOIR * 1.2, .9)
        return t.c

    p = peintres_communs(401)
    p.update({'corps': corps, 'uni': peindre_uni(GRIS, 371), 'derive': derive, 'sabot': sabot, 'filtre': filtre, 'radar': radar, 'boule': boule_,
              'verre-optique': peindre_metal(np.array((38, 26, 52)) / 255, 373, .3),
              'pale': peindre_pale(NOIR * 1.75, None, R, 381, .23, 2, TETE),
              'pale-queue': peindre_pale(NOIR * 1.7, ROUGE_FR * .95, RQ * .93, 383, .10, 1, ANTICOUPLE)})
    return p


def nh90():
    cellule(); capotage(); equipement(); rotors(); trains()
    return peindre(), TETE[0], [(ROTOR, 2, 0, TETE), (ROTOR, 1, 0, ANTICOUPLE), (TRAIN, 1, 0, (1.62, 0, .92)), (TRAIN, 1, 0, (7.62, 1.5, 1.10)),
                                (TRAIN, 1, 0, (7.62, -1.5, 1.10)), (TRAIN, 1, 0, (1.30, 0, .745))]

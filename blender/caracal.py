# Caracal (H225M) : construction et peinture (voir helicos.py).
import math
import numpy as np

from nappes import *
from cellule import *

ROTOR_, QUEUE, AVANT, GAUCHE, DROITE, LOGE = range(1, 7)     # pièces
GRIS = np.array((101, 110, 106)) / 255
SOMBRE = np.array((74, 81, 79)) / 255
TETE = (5.90, 0.0, 4.42)        # centre du rotor
ANTICOUPLE = (15.72, -0.42, 3.40)
R, RQ = 8.10, 1.575

PLEIN = [(0, .60), (.72, .62), (1.03, .92), (1.09, 1.50), (1.04, 2.12), (.87, 2.48), (.48, 2.61), (0, 2.63)]
CORPS = [
    (0.00, ovale(.015, 1.35, 1.38, 1.365)), (.07, ovale(.21, 1.17, 1.56, 1.365)), (.30, ovale(.44, .95, 1.74, 1.36)),
    (.70, [(0, .82), (.40, .85), (.64, 1.03), (.76, 1.38), (.70, 1.66), (.54, 1.81), (.28, 1.88), (0, 1.90)]),
    (1.20, [(0, .69), (.55, .72), (.84, .97), (.95, 1.44), (.87, 1.78), (.69, 1.98), (.37, 2.07), (0, 2.09)]),
    (1.90, [(0, .62), (.66, .64), (.96, .93), (1.05, 1.49), (.98, 1.98), (.80, 2.31), (.44, 2.44), (0, 2.47)]),
    (2.50, [(0, .60), (.71, .62), (1.02, .92), (1.09, 1.50), (1.03, 2.09), (.86, 2.45), (.48, 2.58), (0, 2.60)]),
    (3.20, PLEIN), (9.10, PLEIN),
    (9.70, [(0, .74), (.68, .78), (.97, 1.08), (1.03, 1.60), (.98, 2.12), (.81, 2.46), (.45, 2.59), (0, 2.61)]),
    (10.35, [(0, 1.20), (.54, 1.24), (.78, 1.50), (.86, 1.84), (.81, 2.16), (.65, 2.43), (.35, 2.55), (0, 2.57)]),
    (11.05, [(0, 1.62), (.36, 1.65), (.55, 1.81), (.62, 2.04), (.58, 2.26), (.46, 2.44), (.24, 2.52), (0, 2.54)]),
    (13.0, [(0, 1.80), (.25, 1.82), (.38, 1.93), (.43, 2.11), (.39, 2.28), (.31, 2.41), (.16, 2.47), (0, 2.48)]),
    (15.0, [(0, 1.93), (.16, 1.94), (.24, 2.02), (.27, 2.15), (.24, 2.27), (.18, 2.36), (.09, 2.41), (0, 2.42)]),
    (15.65, [(0, 2.06), (.05, 2.065), (.08, 2.11), (.09, 2.18), (.08, 2.25), (.06, 2.29), (.03, 2.31), (0, 2.315)])]
# Capotage des turbines et de la boîte, posé sur le toit.
CAPOT = [
    (3.55, [(.02, 2.50), (.03, 2.56), (.04, 2.62), (.04, 2.70), (.03, 2.74), (0, 2.75)]),
    (3.70, [(.60, 2.42), (.66, 2.62), (.62, 2.88), (.50, 3.06), (.26, 3.14), (0, 3.15)]),
    (4.40, [(.68, 2.42), (.74, 2.70), (.70, 3.06), (.56, 3.30), (.30, 3.40), (0, 3.42)]),
    (6.00, [(.72, 2.42), (.78, 2.72), (.74, 3.10), (.58, 3.36), (.30, 3.46), (0, 3.48)]),
    (7.60, [(.68, 2.42), (.73, 2.70), (.68, 3.02), (.54, 3.24), (.28, 3.34), (0, 3.36)]),
    (9.00, [(.52, 2.42), (.56, 2.62), (.52, 2.82), (.41, 2.96), (.22, 3.03), (0, 3.04)]),
    (10.4, [(.30, 2.40), (.33, 2.52), (.31, 2.62), (.24, 2.70), (.13, 2.74), (0, 2.75)]),
    (11.4, [(.10, 2.40), (.11, 2.45), (.10, 2.50), (.08, 2.53), (.04, 2.55), (0, 2.56)])]


def cellule():
    s = np.concatenate([[0, .025, .07, .16, .30, .50, .70, .95], np.linspace(1.2, 3.2, 9), [4.0, 5.0, 6.0, 7.0, 8.0, 8.7], np.linspace(9.1, 11.3, 10),
                        [12.0, 13.0, 14.0, 14.8, 15.1, 15.4, 15.65]])
    coque(CORPS, s, 23, 'corps', 'corps', vif=.35)
    # Capotage : la coupe est ouverte en bas, dans le toit.
    s = np.concatenate([[3.55, 3.60, 3.70, 3.95], np.linspace(4.4, 9.0, 11), [9.6, 10.4, 11.0, 11.4]])
    P = []
    for x, c in zip(s, stations(CAPOT, s)):
        d = cumul(np.linalg.norm(np.diff(c, axis=0), axis=1))
        t = np.linspace(0, d[-1], 13)
        P.append(np.stack([0 * t + x, pchip(d, c[:, 0], t), pchip(d, c[:, 1], t)], axis=1))
    P = np.array(P); P[:, -1, 1] = 0.0
    deux_flancs(P, 'capot', 'capot', np.stack([s, 0 * s, P[:, 0, 2] - .3], axis=1), (3, 3))
    # Dérive ; empennage à gauche, à la base ; patin de queue.
    aileron([((13.55, 0, 2.20), (15.55, 0, 1.95), .10), ((14.10, 0, 2.45), (15.62, 0, 2.20), .13), ((14.75, 0, 2.90), (15.92, 0, 2.62), .17),
             ((15.36, 0, 3.42), (16.30, 0, 3.12), .20), ((15.62, 0, 3.72), (16.50, 0, 3.40), .18), ((15.76, 0, 3.84), (16.52, 0, 3.52), .10)],
            'derive', 'derive', (0, 1, 0), 13, (2, 4))
    ogive([(15.30, 0, 3.32, 3.42), (15.36, .10, 3.24, 3.54), (15.60, .16, 3.20, 3.60), (15.92, .14, 3.21, 3.57), (16.10, .07, 3.28, 3.48), (16.15, 0, 3.36, 3.40)],
          -.13, 'boite-arriere', 'uni')
    tube((15.72, -.12, 3.40), (15.72, -.33, 3.40), .13, .10, 'arbre-arriere', 'titane', n=12)
    aileron([((13.85, .16, 2.06), (15.10, .16, 2.04), .13), ((14.20, 1.95, 2.06), (15.12, 1.95, 2.04), .12), ((14.34, 2.18, 2.06), (15.08, 2.18, 2.04), .08)],
            'empennage', 'uni', (0, 0, 1), 11, (1, 4))
    tige([(14.35, 0, 1.92), (15.05, 0, 1.42), (15.70, 0, 1.22), (15.95, 0, 1.24)], .022, 'patin-queue', 'antenne', 6)
    tube((15.62, 0, 1.24), (15.40, 0, 1.98), .016, .016, 'patin-jambe', 'antenne', n=5, pas=(0, 0))


def capotage():
    for c in (1, -1):
        g = 'g' if c > 0 else 'd'
        # Filtres à sable : deux tambours face à la route.
        n0 = len(NAPPES)
        peau([anneau(s, c * .35, w, w, 2.99 - w, 2.99 + w, 2.0, 22) for s, w in
              ((2.86, 0), (2.87, .10), (2.94, .17), (3.02, .20), (3.03, .28), (3.10, .325), (3.30, .34), (3.80, .335), (4.10, .32), (4.40, .28))],
             'tambour-' + g, 'tambour', (2, 3))
        # Diluteurs infrarouges des tuyères.
        peau([anneau(s, c * y, w, w, b, h, 2.8, 18) for s, y, w, b, h in
              ((4.75, .70, 0, 2.94, 3.0), (4.82, .74, .14, 2.80, 3.14), (5.10, .84, .24, 2.72, 3.24), (6.00, .92, .28, 2.70, 3.28), (6.80, .96, .28, 2.72, 3.28),
               (7.18, .96, .22, 2.78, 3.22), (7.30, .95, .12, 2.88, 3.12), (7.32, .95, 0, 2.98, 3.02))], 'diluteur-' + g, 'diluteur', (2, 3))
        tube((6.72, c * 1.10, 3.0), (6.86, c * 1.36, 3.0), .20, .215, 'tuyere-' + g, 'suie', n=16)
        disque((6.862, c * 1.362, 3.0), 1, [(0, 0), (.175, 0), (.18, .008), (0, .012)] if c > 0 else [(0, 0), (.175, 0), (.18, -.008), (0, -.012)],
               'fond-tuyere', 'noir', 16, (0, 0))
        # Nageoires : réservoirs, train et flotteurs.
        peau([anneau(s, c * y, w, w, b, h, 3.4, 20) for s, y, w, b, h in
              ((5.45, 1.20, 0, .98, 1.02), (5.50, 1.28, .22, .84, 1.16), (5.72, 1.38, .46, .66, 1.28), (6.20, 1.43, .53, .56, 1.34), (7.50, 1.43, .53, .56, 1.34),
               (8.10, 1.38, .47, .64, 1.28), (8.45, 1.26, .28, .78, 1.18), (8.55, 1.18, 0, .92, 1.02))], 'nageoire-' + g, 'nageoire', (2, 3))
    # Pied du mât, haut et profilé.
    ogive([(4.35, 0, 3.36, 3.42), (4.45, .26, 3.28, 3.60), (4.80, .46, 3.24, 3.84), (5.40, .58, 3.24, 3.99), (6.10, .60, 3.24, 4.02), (6.80, .50, 3.22, 3.96),
           (7.50, .32, 3.20, 3.78), (8.05, .16, 3.18, 3.56), (8.30, 0, 3.22, 3.36)], 0, 'pied-du-mat', 'mat', 3.0, 22)
    ogive([(2.92, 0, 2.60, 2.62), (2.95, .11, 2.55, 2.74), (3.25, .12, 2.55, 2.76), (3.5, .12, 2.55, 2.76)], 0, 'prise-air', 'antenne', 4.0, 12, (1, 2))


def equipement():
    # Boule optronique sous le nez.
    tube((.24, 0, 1.12), (.24, 0, .98), .13, .16, 'pied-boule', 'uni', n=14)
    boule(.22, 0, .86, .205, 'boule', 'boule', 18)
    for y in (.075, -.075):
        disque((.032, y, .88), 0, [(0, -.012), (.055, -.010), (.060, .02), (0, .03)], f'hublot-{y}', 'verre-optique', 12, (0, 0))
    # Perche de ravitaillement, à droite.
    ogive([(2.70, 0, .92, .96), (2.74, .10, .84, 1.04), (3.2, .13, .80, 1.08), (4.6, .13, .80, 1.08), (5.1, .08, .85, 1.02), (5.2, 0, .92, .96)], -1.13, 'perche-pied', 'uni', 2.4, 12)
    tige([(2.80, -1.15, .94), (.60, -1.15, .94), (-.55, -1.15, .94)], [.075, .070, .062], 'perche', 'perche', 12)
    tige([(-.53, -1.15, .94), (-.72, -1.15, .94), (-.82, -1.15, .94)], [.062, .058, .030], 'perche-bout', 'noir', 10)
    # Treuil, à droite au-dessus de la porte.
    tige([(4.20, -.72, 2.76), (4.20, -1.16, 2.86), (4.20, -1.50, 2.80)], [.06, .055, .05], 'potence', 'uni', 8)
    ogive([(3.86, 0, 2.62, 2.68), (3.89, .11, 2.55, 2.78), (4.46, .12, 2.54, 2.79), (4.56, 0, 2.62, 2.70)], -1.48, 'treuil', 'gomme', 3.4, 12)
    for c in (1, -1):
        mitrailleuse(2.98, c * 1.02, 1.62, c)
        tige([(.50, c * .50, 1.58), (.42, c * .64, 1.60), (.14, c * .66, 1.60)], [.020, .018, .010], f'sonde{c}', 'antenne', 6, (0, 0))
        tube((1.30, c * .14, 2.13), (1.86, c * .44, 2.43), .012, .010, f'essuie{c}', 'gomme', n=4, pas=(0, 0))
        tube((3.5, c * 1.12, .70), (5.3, c * 1.12, .70), .025, .025, f'marche{c}', 'antenne', n=6, pas=(0, 0))
        for s in (3.6, 5.2):
            tube((s, c * .90, .80), (s, c * 1.12, .70), .018, .018, f'marche-bras{c}', 'antenne', n=5, pas=(0, 0))
        # Lance-leurres, sur la poutre.
        peau([anneau(s, c * y, .11, .11, 1.98, 2.24, 5.0, 12) for s, y in ((11.55, .53), (11.98, .51))], f'leurres{c}', 'leurres', (1, 3))
        P = np.stack([anneau(s, c * .52, w, w, 2.11 - w * 1.18, 2.11 + w * 1.18, 5.0, 12) for s, w in ((11.55, .11), (11.55, 0))])
        peau(P, f'leurres-bout{c}', 'leurres', (1, 3))
    lame(7.95, 0, 3.55, .40, .30, 'lame-mat', ep=.024)
    lame(2.55, 0, 2.60, .22, .15, 'coupe-cable', ep=.012, fleche=-.4)
    lame(1.05, 0, .74, .20, .14, 'coupe-cable-bas', bas=True, ep=.012)
    lame(12.4, 0, 1.76, .34, .30, 'lame-ventre', bas=True, ep=.022)
    lame(4.6, .35, .62, .22, .22, 'lame-ventre2', bas=True)
    for s in (11.6, 12.7, 13.6):
        lame(s, 0, 2.52 - .05 * (s - 11.6), .10, .12, 'lame-dos')


def rotors():
    n0 = len(NAPPES)
    pale(TETE, [(.95, .08, .10, 0, .55), (1.45, .10, .14, 0, .34), (1.85, .13, .17, -.005, .26), (2.05, .20, .40, -.01, .14), (3.4, .20, .40, -.04, .12),
                (5.0, .20, .40, -.09, .11), (6.6, .20, .40, -.15, .10), (7.45, .20, .40, -.19, .09), (7.78, .12, .41, -.20, .09), (7.98, -.03, .43, -.21, .09),
                (8.10, -.24, .44, -.215, .08)], 'pale', ROTOR_, calage=5.0)
    repeter(n0, 5, TETE, 2)
    moyeu(TETE, .52, 5, 3.98, ROTOR_, 1.05)
    disque(TETE, 2, [(0, .10), (.20, .12), (.62, .19), (.66, .20), (.60, .27), (.44, .35), (.22, .40), (0, .415)], 'dome', 'dome', 28, (1, 4), ROTOR_)
    n0 = len(NAPPES)
    pale(ANTICOUPLE, [(.20, .05, .07, 0, .5), (.38, .09, .13, 0, .2), (.9, .09, .17, 0, .12), (1.42, .09, .17, 0, .10), (1.575, .03, .16, 0, .09)], 'pale-queue', QUEUE,
         1, 7, (2, 3), 12.0)
    repeter(n0, 4, ANTICOUPLE, 1)
    disque(ANTICOUPLE, 1, [(0, .10), (.13, .09), (.19, .04), (.20, -.05), (.12, -.11), (0, -.13)], 'moyeu-queue', 'titane', 16, (1, 4), QUEUE)


def trains():
    jambe_de_train(AVANT, 1.88, 0.0, .23, .15, .82, 'avant', diabolo=.17, tire=.50)
    for c, piece in ((1, GAUCHE), (-1, DROITE)):
        jambe_de_train(piece, 7.10, c * 1.50, .34, .25, 1.0, 'principal', devers=.06, tire=-.50)
    logement(LOGE, 1.58, 2.50, 0, .24, .655, 'avant')


# ---------------------------------------------------------------------------
# Peinture.


def peindre():
    terre1, terre2 = texte('armée de', .15, 260, .004), texte('TERRE', .21, 220)
    lettres = texte('CAX', .20, 220)
    issue = texte('SORTIE DE SECOURS', .045, 500, .002)

    def corps(q, flou):
        s, y, z = q.T
        a, gauche = np.abs(y), y >= 0
        t = Toile(len(q), GRIS, flou)
        toles(t, s, z, [.55, 1.20, 2.0, 2.72, 3.34, 4.20, 5.55, 6.30, 7.25, 8.05, 8.9, 9.75, 10.7, 11.5, 12.6, 13.7, 14.7], [.95, 1.40, 1.86, 2.40], 51, .45, .020)
        rivets(t, s, z, [2.72, 5.55, 7.25, 8.9, 10.7, 12.6], [.95, 1.40, 2.40])
        patine(t, q, 501, (.3, 2, 2), 1.15)
        t.eclat(-.10 * np.clip((1.05 - z) / .5, 0, 1))
        t.pose(s - .36, SOMBRE * 1.05); t.trait(s - .36, l=.006, force=.8)
        flanc = a > .55
        # Pare-brise en trois glaces, montants étroits.
        haut = z > 1.92
        d = np.where(haut, poly(s, a, [(1.10, .36), (1.16, .66), (1.42, .80), (2.02, .80), (2.10, .52), (2.10, .36)]), 9.0)
        vitre(t, d, q, 511)
        d = np.where(haut, poly(s, y, [(1.08, -.30), (1.08, .30), (2.10, .30), (2.10, -.30)]), 9.0)
        vitre(t, d, q, 512)
        # Glaces hautes du toit, portes du poste, hublots bas.
        vitre(t, np.where(z > 2.3, boite(s, a, 2.22, 2.58, .12, .60, .05), 9.0), q, 513, .02)
        d = np.where(flanc, poly(s, z, [(1.42, 1.52), (1.56, 1.88), (1.92, 2.22), (2.58, 2.26), (2.62, 1.52)]), 9.0)
        vitre(t, d, q, 514)
        t.trait(np.where(flanc & (d < 0), s - 2.12, 9.0), GOMME, .018, .95)
        t.trait(np.where(flanc, poly(s, z, [(1.50, .92), (1.34, 1.46), (1.52, 1.95), (1.90, 2.32), (2.68, 2.34), (2.70, .92)]), 9.0), l=.007, force=.75)
        d = np.where(a > .32, poly(s, z, [(.66, 1.02), (.58, 1.40), (.78, 1.56), (1.24, 1.50), (1.32, 1.06), (1.0, .96)]), 9.0)
        vitre(t, d, q, 515)
        # Hublots de la cabine, portes coulissantes.
        for x0, x1 in ((3.44, 4.62), (4.66, 5.50)):
            t.trait(np.where(flanc, boite(s, z, x0, x1, .82, 2.36, .07), 9.0), l=.008, force=.8)
        t.trait(np.where(flanc & (s > 3.0) & (s < 7.0), z - 2.39, 9.0), NOIR, .012, .7)
        for x0, x1 in ((2.80, 3.24), (3.62, 4.10), (4.78, 5.30), (5.82, 6.30), (6.88, 7.36), (8.28, 8.74)):
            d = np.where(flanc, boite(s, z, x0, x1, 1.52, 2.14, .11), 9.0)
            vitre(t, d, q, 516, .034)
            t.trait(np.where(flanc, boite(s, z, x0 - .07, x1 + .07, 1.45, 2.21, .15), 9.0), l=.004, force=.55)
        for x in (3.62, 4.78):
            ecrire_sur(t, issue, s, z, x - .02, 1.30, gauche, NOIR, .6, flanc)
        # Trappes, prises, grilles.
        for x0, x1, z0, z1 in ((8.95, 9.5, 1.1, 1.75), (9.7, 10.2, 1.75, 2.2), (5.7, 6.2, 1.42, 1.48), (12.1, 12.5, 1.98, 2.24), (13.2, 13.5, 2.0, 2.24), (2.85, 3.2, .80, 1.10)):
            t.trait(np.where(a > .2, boite(s, z, x0, x1, z0, z1, .04), 9.0), l=.005, force=.6)
        t.trait(np.where(z < 1.55, boite(s, a, 9.15, 10.7, -.5, .55, .05), 9.0), l=.008, force=.7)
        # Marques.
        d = np.hypot(s - 9.42, z - 1.98)
        rond(t, np.where(a > .4, d, 9.0), .17, terne=.20)
        L1, L2 = terre1[1], terre2[1]
        ou = a > .15
        debut = 12.14
        ecrire_sur(t, terre1, s, z, np.where(gauche, debut, debut + L2 + .10), 2.09, gauche, NOIR * 1.6, .85, ou)
        ecrire_sur(t, terre2, s, z, np.where(gauche, debut + L1 + .10, debut), 2.09, gauche, NOIR * 1.6, .85, ou)
        ecrire_sur(t, lettres, s, z, 1.78, 1.18, gauche, NOIR * 1.6, .85, flanc)
        # Suie, huile, poussière du bas de caisse.
        t.eclat(-.40 * np.exp(-((z - 2.50 + (s - 7) * .05) / .26) ** 2) * np.clip((s - 7.0) / .6, 0, 1) * np.clip((12.0 - s) / 4.0, 0, 1) * (a > .10))
        t.eclat(-.14 * np.clip(bruit(q * np.array([7, 7, .7]), 521), 0, 1) * np.clip((z - 1.6) / .9, 0, 1) * (s > 3.6) * (s < 9))
        k = np.clip((.98 - z) / .35, 0, 1) * np.clip(.6 + bruit(q * 2.4, 522), 0, 1) * .30
        t.c += (np.array((132, 118, 94)) / 255 - t.c) * k[:, None]
        return t.c

    def capot(q, flou):
        s, y, z = q.T
        a = np.abs(y)
        t = Toile(len(q), GRIS, flou)
        toles(t, s, z, [4.4, 5.3, 6.2, 7.2, 8.1, 9.1, 10.2], [2.78, 3.20], 53, .5, .022)
        rivets(t, s, z, [5.3, 7.2, 9.1], [2.78])
        patine(t, q, 531, (.4, 2, 2), 1.3)
        for x0, x1, z0, z1 in ((7.70, 8.05, 2.74, 2.98), (8.35, 8.72, 2.66, 2.84), (4.0, 4.3, 2.72, 2.92)):
            d = np.where(a > .2, boite(s, z, x0, x1, z0, z1, .03), 9.0)
            t.pose(d, NOIR * 1.2, .9)
            t.trait(np.where(d < 0, (z * 26 % 1 - .5) / 26, 9.0), SOMBRE, .005, .8)
        t.eclat(-.34 * np.exp(-((z - 2.95) / .26) ** 2) * np.clip((s - 7.0) / .4, 0, 1) * np.clip((11.4 - s) / 3.5, 0, 1))
        return t.c

    def mat(q, flou):
        s, y, z = q.T
        t = Toile(len(q), GRIS, flou)
        toles(t, s, z, [5.0, 6.3, 7.2], [3.62], 57, .5, .02)
        patine(t, q, 541, (.5, 2, 2), 1.2)
        for x in (5.35, 6.55):
            d = np.where(np.abs(y) > .2, boite(s, z, x, x + .24, 3.66, 3.92, .02), 9.0)
            t.pose(d, NOIR * 1.1, .9); t.trait(d, METAL * .7, .010, .7)
        t.pose(np.where(np.abs(y) > .1, np.hypot(s - 4.92, z - 3.62) - .055, 9.0), NOIR, .9)
        return t.c

    def tambour(q, flou):
        s, y, z = q.T
        t = Toile(len(q), GRIS * 1.02, flou)
        patine(t, q, 551)
        r = np.hypot(np.abs(y) - .35, z - 2.99)
        t.pose(np.where(s < 3.04, np.abs(r - .235) - .035, 9.0), NOIR, .95)
        for x in (3.36, 3.86):
            t.trait(s - x, l=.010, force=.8)
        t.trait(np.where(s > 3.4, (np.arctan2(z - 2.99, np.abs(y) - .35) * 14 / math.pi % 1 - .5) * .07, 9.0), JOINT, .003, .3)
        return t.c

    def diluteur(q, flou):
        s, y, z = q.T
        t = Toile(len(q), NOIR * 1.75, flou)
        toles(t, s, z, [5.2, 6.1, 6.9], [3.0], 59, .8, .05)
        patine(t, q, 561, (.5, 2, 2), 2.0)
        d = boite(s, z, 5.30, 5.95, 2.82, 3.16, .03)
        t.trait(np.where(d < 0, (s * 12 % 1 - .5) / 12, 9.0), NOIR * .6, .012, .8)
        return t.c

    def nageoire(q, flou):
        s, y, z = q.T
        a = np.abs(y)
        t = Toile(len(q), GRIS * 1.02, flou)
        toles(t, s, a, [6.05, 6.75, 7.45, 8.0], [1.55], 61, .5, .02)
        patine(t, q, 571, (.4, 2, 2), 1.3)
        t.trait(np.where(z > 1.1, boite(s, a, 6.15, 7.35, 1.18, 1.80, .06), 9.0), NOIR, .010, .6)
        t.pose(np.where(z > 1.1, np.where(boite(s, a, 6.22, 7.28, 1.24, 1.74, .04) < 0, (s * 9 % 1 - .5) / 9, 9.0), 9.0), GRIS * .8, .5)
        t.pose(np.where(a > 1.6, np.hypot(s - 5.80, z - 1.02) - .05, 9.0), np.array((60, 150, 110)) / 255, .8)
        t.eclat(-.16 * np.clip((.85 - z) / .3, 0, 1))
        return t.c

    def derive(q, flou):
        s, y, z = q.T
        t = Toile(len(q), GRIS, flou)
        toles(t, s - 1.05 * (z - 2.3), z, [14.2, 14.9, 15.3], [2.62, 3.05], 63, .45, .018)
        patine(t, q, 581, (1, 2, .6))
        return t.c

    def leurres(q, flou):
        s, y, z = q.T
        t = Toile(len(q), SOMBRE, flou)
        m = np.maximum(np.abs((z * 18 % 1 - .5) / 18), np.abs((y * 18 % 1 - .5) / 18)) - .021
        t.pose(np.where(s < 11.56, m, 9.0), NOIR, .9)
        return t.c

    def boule_(q, flou):
        t = Toile(len(q), SOMBRE * .9, flou)
        patine(t, q, 591)
        t.trait(np.abs(q[:, 1]) - .135, NOIR, .008, .8)
        t.pose(np.where(q[:, 0] < .12, boite(q[:, 1], q[:, 2], -.115, .115, .79, .97, .04), 9.0), NOIR * 1.2, .9)
        return t.c

    p = peintres_communs(601)
    p.update({'corps': corps, 'capot': capot, 'uni': peindre_uni(GRIS, 611), 'derive': derive, 'mat': mat, 'tambour': tambour, 'diluteur': diluteur, 'nageoire': nageoire,
              'leurres': leurres, 'boule': boule_, 'dome': peindre_uni(GRIS * .95, 613, 1.3), 'perche': peindre_uni(GRIS * 1.12, 615),
              'verre-optique': peindre_metal(np.array((38, 26, 52)) / 255, 617, .3),
              'pale': peindre_pale(np.array((74, 75, 70)) / 255, None, R, 621, .20, 2, TETE),
              'pale-queue': peindre_pale(np.array((66, 67, 64)) / 255, JAUNE * .8, RQ * .96, 623, .09, 1, ANTICOUPLE)})
    return p


def caracal():
    cellule(); capotage(); equipement(); rotors(); trains()
    return peindre(), TETE[0], [(ROTOR, 2, 0, TETE), (ROTOR, 1, 0, ANTICOUPLE), (TRAIN, 1, 0, (1.88, 0, .82)), (TRAIN, 1, 0, (7.10, 1.45, 1.0)),
                                (TRAIN, 1, 0, (7.10, -1.45, 1.0)), (TRAIN, 1, 0, (1.58, 0, .655))]

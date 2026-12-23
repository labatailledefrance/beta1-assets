# Guépard (H160M) des trois armées : construction et peinture (voir helicos.py).
import math
import numpy as np

from nappes import *
from cellule import *

ROTOR_, QUEUE, AVANT, GAUCHE, DROITE, LOGE = range(1, 7)     # pièces
TETE = (5.0, 0.0, 3.86)         # centre du rotor
CARENE = (12.55, 0.0, 2.04)     # centre du fenestron
R, RQ = 6.70, 0.60

# teinte, bandes sombres, bandes claires, marques, arme, équipement
VERSIONS = {
    'terre': dict(fond=(82, 87, 78), sombre=(52, 56, 54), clair=(103, 106, 92), marque=(172, 172, 154), arme=('armée de', 'TERRE'), lettres='GPA', equipement='armes'),
    'air': dict(fond=(112, 120, 126), sombre=(82, 89, 96), clair=(128, 136, 141), marque=(44, 48, 53), arme=("armée de l'AIR", "et de l'ESPACE"), lettres='HGA', equipement='sabords'),
    'marine': dict(fond=(146, 154, 158), sombre=(116, 125, 131), clair=(152, 160, 164), marque=(66, 74, 80), arme=('', 'MARINE'), lettres='21', equipement='marine')}

CORPS = [
    (0.00, ovale(.015, 1.15, 1.18, 1.165)), (.06, ovale(.14, 1.04, 1.29, 1.165)), (.25, ovale(.29, .90, 1.42, 1.165)), (.55, ovale(.44, .78, 1.56, 1.18)),
    (.95, [(0, .66), (.36, .69), (.58, .90), (.68, 1.22), (.61, 1.48), (.45, 1.63), (.23, 1.69), (0, 1.71)]),
    (1.55, [(0, .57), (.54, .60), (.82, .89), (.92, 1.32), (.84, 1.69), (.65, 1.92), (.35, 2.02), (0, 2.04)]),
    (2.25, [(0, .53), (.65, .56), (.95, .89), (1.03, 1.39), (.96, 1.88), (.77, 2.21), (.43, 2.37), (0, 2.40)]),
    (2.95, [(0, .52), (.70, .55), (.99, .89), (1.07, 1.42), (1.0, 1.98), (.82, 2.36), (.48, 2.59), (0, 2.65)]),
    (3.80, [(0, .52), (.70, .55), (1.0, .89), (1.08, 1.42), (1.01, 2.0), (.84, 2.43), (.55, 2.80), (0, 2.96)]),
    (5.00, [(0, .52), (.70, .55), (1.0, .89), (1.08, 1.42), (1.01, 2.0), (.85, 2.46), (.62, 3.02), (0, 3.24)]),
    (6.20, [(0, .56), (.68, .59), (.96, .95), (1.04, 1.47), (.98, 2.02), (.83, 2.44), (.61, 2.93), (0, 3.12)]),
    (7.15, [(0, .78), (.55, .82), (.79, 1.16), (.88, 1.64), (.83, 2.08), (.71, 2.42), (.47, 2.74), (0, 2.85)]),
    (8.10, [(0, 1.28), (.36, 1.32), (.53, 1.58), (.60, 1.91), (.56, 2.20), (.45, 2.42), (.26, 2.56), (0, 2.60)]),
    (9.20, [(0, 1.70), (.21, 1.72), (.32, 1.87), (.37, 2.08), (.34, 2.26), (.27, 2.39), (.14, 2.46), (0, 2.475)]),
    (11.0, [(0, 1.84), (.16, 1.85), (.24, 1.96), (.275, 2.10), (.25, 2.24), (.19, 2.33), (.10, 2.38), (0, 2.39)]),
    (11.62, [(0, 1.86), (.14, 1.87), (.21, 1.97), (.24, 2.09), (.21, 2.21), (.16, 2.29), (.08, 2.33), (0, 2.34)]),
    (11.88, [(0, 1.95), (.05, 1.955), (.08, 2.0), (.09, 2.08), (.08, 2.15), (.05, 2.19), (.02, 2.21), (0, 2.215)])]


def cellule():
    s = np.concatenate([[0, .02, .06, .14, .25, .40, .55, .75], np.linspace(.95, 3.8, 14), np.linspace(4.2, 6.2, 6), np.linspace(6.6, 9.2, 10), [10.0, 10.8, 11.3, 11.62, 11.75, 11.88]])
    coque(CORPS, s, 23, 'corps', 'corps', vif=.2)
    fenestron(CARENE, .62, [(0, 1.02), (45, .99), (90, 1.02), (135, .97), (180, .96), (225, .97), (262, 1.06), (285, 1.10), (320, 1.03)], .235, 'fenestron', 'derive', .11)
    turbine(CARENE, .62, 10, 10, QUEUE, .13, .11, .32)
    # Dérive penchée, au-dessus du fenestron.
    aileron([((11.92, 0, 2.73), (13.42, 0, 2.73), .21), ((12.02, 0, 2.92), (13.42, 0, 2.86), .20), ((12.34, 0, 3.34), (13.52, 0, 3.26), .155),
             ((12.76, 0, 4.02), (13.78, 0, 3.94), .125), ((13.18, 0, 4.66), (14.03, 0, 4.58), .11), ((13.30, 0, 4.76), (14.06, 0, 4.70), .06)], 'derive', 'derive', (0, 1, 0), 13, (2, 4))
    # Empennage biplan, fermé par des cloisons.
    aileron([((10.28, .12, 2.24), (10.86, .12, 2.22), .12), ((10.44, 1.36, 2.26), (10.98, 1.36, 2.24), .11), ((10.50, 1.44, 2.25), (10.98, 1.44, 2.23), .06)],
            'biplan-haut', 'uni', (0, 0, 1), 9, (1, 4), miroir=True)
    aileron([((10.62, .10, 1.86), (11.18, .10, 1.84), .12), ((10.80, 1.36, 1.74), (11.30, 1.36, 1.72), .11), ((10.86, 1.44, 1.73), (11.30, 1.44, 1.71), .06)],
            'biplan-bas', 'uni', (0, 0, 1), 9, (1, 4), miroir=True)
    aileron([((10.42, 1.42, 2.29), (10.98, 1.42, 2.27), .10), ((10.70, 1.44, 1.90), (11.24, 1.44, 1.88), .10), ((10.98, 1.47, 1.46), (11.44, 1.47, 1.44), .10),
             ((11.08, 1.47, 1.38), (11.44, 1.47, 1.37), .06)], 'cloison', 'uni', (0, 1, 0), 9, (1, 4), miroir=True, pied=True)


def capotage(v):
    for c in (1, -1):
        g = 'g' if c > 0 else 'd'
        peau([anneau(s, c * y, w, w, b, h, 2.3, 18) for s, y, w, b, h in
              ((3.70, .60, 0, 2.70, 2.74), (3.76, .64, .12, 2.58, 2.88), (4.05, .74, .22, 2.50, 3.06), (4.55, .82, .27, 2.48, 3.12), (5.05, .82, .27, 2.48, 3.10), (5.40, .76, .20, 2.54, 3.0),
               (5.56, .70, 0, 2.70, 2.80))], 'filtre-' + g, 'filtre', (2, 3))
        tige([(5.75, c * .50, 2.72), (6.25, c * .62, 2.74), (6.70, c * .78, 2.77), (7.02, c * .96, 2.80)], [.20, .235, .22, .215], 'tuyere-' + g, 'suie', 16)
        disque((7.035, c * .965, 2.80), 0, [(0, .02), (.175, .015), (.18, -.02), (0, -.03)], 'fond-tuyere', 'noir', 14, (0, 0))
        tige([(.62, c * .46, 1.30), (.55, c * .58, 1.31), (.30, c * .60, 1.31)], [.018, .016, .009], f'sonde{c}', 'antenne', 6, (0, 0))
        tube((1.42, c * .12, 1.975), (2.02, c * .38, 2.275), .011, .009, f'essuie{c}', 'gomme', n=4, pas=(0, 0))
        # Patins d'accès le long des portes.
        tube((3.0, c * 1.10, .60), (4.9, c * 1.10, .60), .022, .022, f'marche{c}', 'antenne', n=6, pas=(0, 0))
        for s in (3.15, 4.75):
            tube((s, c * .86, .68), (s, c * 1.10, .60), .016, .016, f'marche-bras{c}', 'antenne', n=5, pas=(0, 0))
        lame(8.9, c * .28, 1.80, .10, .14, f'lame{c}', bas=True)
    ogive([(3.95, 0, 2.86, 2.90), (4.10, .22, 2.82, 3.10), (4.55, .38, 2.86, 3.36), (5.05, .42, 2.90, 3.44), (5.55, .36, 2.88, 3.38), (6.10, .20, 2.84, 3.20), (6.45, 0, 2.90, 3.02)],
          0, 'pied-du-mat', 'mat', 2.6, 20)
    lame(2.75, 0, 2.62, .20, .14, 'coupe-cable', ep=.011, fleche=-.4)
    lame(1.15, 0, .64, .18, .13, 'coupe-cable-bas', bas=True, ep=.011)
    lame(8.6, 0, 2.52, .20, .18, 'lame-dos'); lame(7.6, 0, 1.02, .22, .20, 'lame-ventre', bas=True)
    boule(9.6, 0, 2.46, .08, 'dome-dos', 'antenne', 10)
    # Boule optronique sous le nez.
    tube((.62, 0, .84), (.62, 0, .70), .11, .14, 'pied-boule', 'uni', n=14)
    boule(.60, 0, .60, .175, 'boule', 'boule', 18)
    for y in (.065, -.065):
        disque((.438, y, .62), 0, [(0, -.010), (.046, -.008), (.050, .02), (0, .03)], f'hublot-{y}', 'verre-optique', 12, (0, 0))


def equipement(v):
    e = v['equipement']
    if e == 'armes':
        # Poutres latérales : mitrailleuse en nacelle à gauche, roquettes de 68 mm à droite.
        for c in (1, -1):
            aileron([((3.72, c * .90, 1.06), (4.16, c * .90, 1.06), .22), ((3.76, c * 1.72, 1.20), (4.12, c * 1.72, 1.20), .20)], f'poutre{c}', 'uni', (0, 0, 1), 9, (1, 3))
            ogive([(3.55, 0, 1.08, 1.12), (3.60, .05, 1.04, 1.18), (4.30, .05, 1.04, 1.18), (4.36, 0, 1.08, 1.12)], c * 1.62, 'pylone', 'antenne', 4.0, 10, (1, 2))
        ogive([(2.90, 0, .84, .86), (2.93, .07, .77, .93), (3.10, .13, .71, 1.0), (4.30, .14, .70, 1.0), (4.65, .10, .75, .96), (4.80, 0, .84, .86)], 1.62, 'nacelle', 'nacelle', 2.4, 16)
        tube((2.92, 1.62, .82), (2.02, 1.62, .82), .024, .021, 'nacelle-canon', 'arme', n=8)
        tube((2.10, 1.62, .82), (1.98, 1.62, .82), .032, .036, 'nacelle-bouche', 'arme', n=8, pas=(0, 0))
        tube((2.92, 1.62, .82), (2.55, 1.62, .82), .046, .042, 'nacelle-manchon', 'arme', n=8)
        disque((3.55, -1.62, .84), 0, [(0, -.72), (.17, -.72), (.185, -.68), (.185, .62), (.15, .70), (0, .70)], 'panier', 'panier', 20, (1, 4))
    elif e == 'sabords':
        for c in (1, -1):
            mitrailleuse(2.92, c * .98, 1.55, c)
    if e in ('sabords', 'marine'):
        tige([(3.90, -.84, 2.50), (3.90, -1.16, 2.58), (3.90, -1.42, 2.53)], [.05, .046, .042], 'potence', 'uni', 8)
        ogive([(3.60, 0, 2.38, 2.42), (3.63, .10, 2.31, 2.52), (4.12, .105, 2.30, 2.53), (4.20, 0, 2.38, 2.44)], -1.40, 'treuil', 'gomme', 3.4, 12)
    if e == 'marine':
        # Flotteurs de secours et radôme agrandi, sous le ventre.
        for c in (1, -1):
            ogive([(1.70, 0, .66, .70), (1.74, .08, .60, .78), (2.2, .10, .58, .80), (2.65, .08, .60, .78), (2.69, 0, .66, .70)], c * .80, f'flotteur-av{c}', 'flotteur', 3.0, 12)
            ogive([(5.0, 0, .68, .72), (5.04, .09, .60, .80), (5.6, .11, .58, .82), (6.2, .09, .60, .80), (6.24, 0, .68, .72)], c * .98, f'flotteur-ar{c}', 'flotteur', 3.0, 12)
        disque((3.75, 0, .46), 2, [(0, -.20), (.36, -.19), (.55, -.13), (.60, -.03), (.58, .09), (0, .10)], 'radar', 'flotteur', 28, (1, 4))


def rotors():
    n0 = len(NAPPES)
    # Pale Blue Edge : elle avance, puis recule en forte flèche.
    pale(TETE, [(.72, .07, .09, 0, .5), (1.15, .08, .12, 0, .32), (1.55, .15, .30, -.005, .15), (2.6, .16, .32, -.02, .12), (3.8, .17, .32, -.05, .11), (4.6, .20, .29, -.075, .10),
                (5.25, .29, .20, -.10, .10), (5.70, .32, .15, -.12, .09), (6.05, .23, .19, -.14, .09), (6.38, .04, .28, -.165, .09), (6.60, -.13, .36, -.19, .09), (6.70, -.26, .40, -.205, .08)],
         'pale', ROTOR_, calage=5.0)
    repeter(n0, 5, TETE, 2)
    moyeu(TETE, .44, 5, 3.42, ROTOR_, .85)
    disque(TETE, 2, [(0, .08), (.16, .09), (.40, .13), (.43, .16), (.36, .23), (.18, .27), (0, .28)], 'dome', 'dome', 24, (1, 4), ROTOR_)


def trains():
    jambe_de_train(AVANT, 1.62, 0.0, .20, .12, .74, 'avant', diabolo=.14, tire=.45)
    for c, piece in ((1, GAUCHE), (-1, DROITE)):
        jambe_de_train(piece, 6.35, c * 1.02, .28, .20, .86, 'principal', devers=.12, tire=-.42)
    logement(LOGE, 1.35, 2.10, 0, .20, .565, 'avant')


# ---------------------------------------------------------------------------
# Peinture.


def peindre(v, marine):
    fond, sombre, clair, marque = (np.array(v[k]) / 255 for k in ('fond', 'sombre', 'clair', 'marque'))
    t1, t2 = v['arme']
    air = v['equipement'] == 'sabords'
    h1, h2 = (.12, .12) if air else (.13, .19)
    m1 = texte(t1, h1, 260, .004) if t1 else None
    m2 = texte(t2, h2, 260, .004)
    lettres = texte(v['lettres'], .19, 220)

    def livree(q, t):
        """Bandes larges en biais, aux bords francs et ondulés."""
        s, y, z = q.T
        u = s + .85 * z + .40 * bruit(q * np.array([.55, .8, .8]), 711) + .10 * bruit(q * 1.8, 712)
        k = u % 4.6
        t.pose(np.maximum(1.15 - k, k - 2.35), sombre)
        t.pose(np.maximum(3.2 - k, k - 3.95), clair)

    def corps(q, flou):
        s, y, z = q.T
        a, gauche = np.abs(y), y >= 0
        t = Toile(len(q), fond, flou)
        livree(q, t)
        toles(t, s, z, [.95, 1.62, 2.36, 3.10, 4.05, 5.0, 5.9, 6.8, 7.6, 8.5, 9.6, 10.9], [1.16, 1.80, 2.42, 2.78], 71, .40, .016)
        patine(t, q, 701, (.3, 2, 2))
        t.eclat(-.08 * np.clip((1.0 - z) / .5, 0, 1))
        nez = .62 if marine else .40
        t.pose(s - nez, sombre * .95); t.trait(s - nez, l=.005, force=.8)
        flanc = a > .50
        # Pare-brise : deux grandes glaces fuyantes qui montent jusqu'au toit.
        d = np.where(z > 1.62 + (a - .4) * .15, poly(s, a, [(1.04, .045), (1.10, .40), (1.40, .62), (2.38, .80), (2.62, .66), (2.62, .045)]), 9.0)
        vitre(t, d, q, 721)
        # Porte du poste, glace basse, portes de cabine et leurs grands hublots.
        d = np.where(flanc, poly(s, z, [(1.62, 1.36), (1.78, 1.66), (2.32, 2.08), (2.86, 2.16), (2.90, 1.36)]), 9.0)
        vitre(t, d, q, 722)
        t.trait(np.where(flanc, poly(s, z, [(1.62, .80), (1.48, 1.32), (1.70, 1.72), (2.26, 2.17), (2.98, 2.26), (3.0, .80)]), 9.0), l=.007, force=.75)
        d = np.where(a > .30, poly(s, z, [(.92, .86), (.84, 1.12), (1.08, 1.30), (1.42, 1.24), (1.48, .92), (1.2, .80)]), 9.0)
        vitre(t, d, q, 723, .024)
        t.trait(np.where(flanc, boite(s, z, 3.06, 4.62, .74, 2.28, .08), 9.0), l=.008, force=.8)
        t.trait(np.where(flanc & (s > 3.0) & (s < 6.1), z - 2.31, 9.0), NOIR, .012, .7)
        for x0, x1 in ((3.18, 3.72), (3.84, 4.52)):
            vitre(t, np.where(flanc, boite(s, z, x0, x1, 1.36, 2.12, .10), 9.0), q, 724, .034)
        vitre(t, np.where(flanc, boite(s, z, 4.82, 5.42, 1.46, 2.08, .10), 9.0), q, 725, .034)
        for x0, x1, z0, z1 in ((5.65, 6.15, 1.45, 2.02), (6.4, 6.9, 1.7, 2.1), (4.8, 5.3, .84, 1.16), (7.4, 7.9, 1.9, 2.2), (9.9, 10.2, 1.98, 2.22)):
            t.trait(np.where(a > .2, boite(s, z, x0, x1, z0, z1, .04), 9.0), l=.005, force=.6)
        # Marques.
        d = np.hypot(s - 7.02, z - 1.72)
        rond(t, np.where(a > .4, d, 9.0), .16, terne=.15)
        if marine:
            ancre(t, s - 7.02, z - 1.72, .15, a > .4)
        ou = a > .1
        L1, L2 = (m1[1] if m1 else 0), m2[1]
        if air:
            ecrire_sur(t, m1, s, z, 8.55, 2.13, gauche, marque, .9, ou)
            ecrire_sur(t, m2, s, z, 8.55, 1.93, gauche, marque, .9, ou)
        else:
            e = .08 if m1 else 0
            if m1:
                ecrire_sur(t, m1, s, z, np.where(gauche, 8.55, 8.55 + L2 + e), 2.03, gauche, marque, .9, ou)
            ecrire_sur(t, m2, s, z, np.where(gauche, 8.55 + L1 + e, 8.55), 2.03, gauche, marque, .9, ou)
        ecrire_sur(t, lettres, s, z, 1.86, 1.0, gauche, marque, .9, flanc)
        t.eclat(-.40 * np.exp(-((z - 2.60 + (s - 7) * .12) / .20) ** 2) * np.clip((s - 7.0) / .3, 0, 1) * np.clip((9.8 - s) / 2.6, 0, 1) * (a > .10))
        t.eclat(-.12 * np.clip(bruit(q * np.array([7, 7, .7]), 731), 0, 1) * np.clip((z - 1.6) / .8, 0, 1) * (s > 3.6) * (s < 8))
        return t.c

    def derive(q, flou):
        s, y, z = q.T
        t = Toile(len(q), fond, flou)
        livree(q, t)
        patine(t, q, 741, (1, 2, .6))
        r = np.hypot(s - CARENE[0], z - CARENE[2])
        t.trait(r - .74, l=.005, force=.7)
        n = (np.arctan2(z - CARENE[2], s - CARENE[0]) * 24 / math.pi % 1 - .5) * .097
        t.pose(np.hypot(n, r - .77) - .007, JOINT, .6)
        t.pose(np.where(np.abs(y) < .16, r - .635, 9.0), NOIR * 1.6, .9)
        t.trait(np.where(z > 2.9, s - 13.10 - .39 * (z - 3.0), 9.0), l=.006, force=.6, ou=(z > 3.05) & (z < 4.55))
        for h in (3.05, 3.8, 4.55):
            t.trait(z - h, l=.005, force=.5)
        t.pose(np.where(z < 2.2, np.hypot(s - 13.50, z - 2.0) - .045, 9.0), BLANC_FR, .9)
        return t.c

    def filtre(q, flou):
        s, y, z = q.T
        t = Toile(len(q), NOIR * 1.45, flou)
        t.trait((z * 19 % 1 - .5) / 19, NOIR * .75, .006, .7); t.trait((s * 19 % 1 - .5) / 19, NOIR * .75, .006, .7)
        t.trait(s - 3.88, sombre, .018, .8); t.trait(s - 5.28, sombre, .018, .8)
        return t.c

    def panier(q, flou):
        s, y, z = q.T
        t = Toile(len(q), sombre * 1.05, flou)
        patine(t, q, 751)
        r, an = np.hypot(y + 1.62, z - .84), np.arctan2(z - .84, y + 1.62)
        for n, rr in ((9, .125), (3, .05)):
            d = np.hypot(r - rr, ((an * n / (2 * math.pi)) % 1 - .5) * 2 * math.pi / n * rr)
            t.pose(np.where(s < 2.86, d - .034, 9.0), NOIR * .7, .95)
        for x in (3.1, 3.9):
            t.trait(s - x, l=.010, force=.7)
        t.pose(np.maximum(3.98 - s, s - 4.04), JAUNE, .7)
        return t.c

    def boule_(q, flou):
        t = Toile(len(q), sombre, flou)
        patine(t, q, 761)
        t.trait(np.abs(q[:, 1]) - .115, NOIR, .007, .8)
        t.pose(np.where(q[:, 0] < .52, boite(q[:, 1], q[:, 2], -.10, .10, .54, .70, .035), 9.0), NOIR * 1.2, .9)
        return t.c

    def flotteur(q, flou):
        t = Toile(len(q), clair, flou)
        patine(t, q, 771, (.5, 2, 2), 1.3)
        for x in (1.95, 2.45, 5.3, 5.95):
            t.trait(q[:, 0] - x, l=.008, force=.6)
        return t.c

    p = peintres_communs(801)
    p.update({'corps': corps, 'derive': derive, 'filtre': filtre, 'panier': panier, 'boule': boule_, 'flotteur': flotteur, 'uni': peindre_uni(fond, 811),
              'mat': peindre_uni(sombre, 812), 'dome': peindre_uni(NOIR * 1.7, 813), 'nacelle': peindre_uni(sombre * 1.1, 814), 'bulbe': peindre_uni(sombre, 815),
              'verre-optique': peindre_metal(np.array((38, 26, 52)) / 255, 816, .3),
              'pale': peindre_pale(NOIR * 1.9, np.array((128, 122, 62)) / 255, R, 821, .15, 2, TETE),
              'pale-queue': peindre_pale(np.array((150, 153, 152)) / 255, None, RQ, 823, .05, 1, CARENE)})
    return p


def guepard(version):
    def construire():
        v = VERSIONS[version]
        cellule(); capotage(v); equipement(v); rotors(); trains()
        return peindre(v, version == 'marine'), TETE[0], [(ROTOR, 2, 0, TETE), (ROTOR, 1, 0, CARENE), (TRAIN, 1, 0, (1.62, 0, .74)), (TRAIN, 1, 0, (6.35, .98, .86)),
                                                          (TRAIN, 1, 0, (6.35, -.98, .86)), (TRAIN, 1, 0, (1.35, 0, .565))]
    return construire

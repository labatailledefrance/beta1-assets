# Gazelle SA341 et SA342 de l'aviation légère de l'armée de Terre : construction et peinture (voir helicos.py).
#
# Les cotes de la cellule sont prises poutre à l'horizontale ; posée sur ses patins, la Gazelle a la queue haute :
# `sol` relève chaque point selon son abscisse.
import math
import numpy as np

import nappes
from nappes import *
from cellule import *
from roulants import centre_europe

ROTOR_, QUEUE = 1, 2            # pièces
PENTE, PIVOT, BAS = .10, 2.2, .07
sol = lambda s, z: z - BAS + PENTE * (s - PIVOT)
TETE = (2.95, 0.0, sol(2.95, 2.68))         # centre du rotor
CARENE = (8.69, 0.0, sol(8.69, 1.03))       # centre du fenestron
R, RQ, VEINE = 5.25, .345, .36
BRUN = np.array((98, 72, 50)) / 255
DECALAGE = np.array((-17.53, -44.15, -51.92))    # camouflage : cabine brune, poutre noire, dérive verte

CORPS = [
    (0.00, ovale(.012, .94, .96, .95)), (.05, ovale(.20, .77, 1.12, .95)), (.20, ovale(.39, .63, 1.34, .96)), (.48, ovale(.56, .52, 1.59, 1.0)), (.85, ovale(.69, .45, 1.79, 1.04)),
    (1.35, [(0, .40), (.40, .425), (.67, .65), (.76, 1.05), (.72, 1.46), (.56, 1.79), (.30, 1.92), (0, 1.95)]),
    (2.10, [(0, .37), (.46, .395), (.71, .63), (.77, 1.05), (.74, 1.49), (.60, 1.83), (.33, 1.95), (0, 1.98)]),
    (2.50, [(0, .37), (.46, .395), (.71, .63), (.77, 1.05), (.735, 1.46), (.60, 1.77), (.33, 1.88), (0, 1.91)]),
    (3.00, [(0, .37), (.45, .40), (.70, .63), (.765, 1.04), (.71, 1.38), (.57, 1.60), (.31, 1.68), (0, 1.70)]),
    (3.60, [(0, .41), (.40, .44), (.62, .66), (.69, .99), (.64, 1.26), (.50, 1.43), (.27, 1.49), (0, 1.51)]),
    (4.15, [(0, .52), (.31, .55), (.48, .73), (.54, .96), (.50, 1.14), (.39, 1.26), (.21, 1.31), (0, 1.32)]),
    (4.80, [(0, .60), (.22, .62), (.34, .74), (.385, .91), (.35, 1.06), (.28, 1.15), (.15, 1.19), (0, 1.20)]),
    (6.50, [(0, .65), (.17, .66), (.26, .76), (.29, .90), (.27, 1.03), (.21, 1.10), (.11, 1.13), (0, 1.135)]),
    (8.10, [(0, .72), (.12, .73), (.18, .80), (.20, .90), (.18, .99), (.14, 1.045), (.07, 1.065), (0, 1.07)]),
    (8.30, [(0, .78), (.05, .785), (.07, .83), (.08, .90), (.07, .96), (.05, .99), (.02, 1.0), (0, 1.0)])]


def relever(n0):
    """Pose sur ses patins ce qui a été construit poutre à l'horizontale depuis la nappe `n0`. La peinture garde le
    repère de la cellule."""
    for n in NAPPES[n0:]:
        n.q = n.P
        n.P = n.P + np.stack([0 * n.P[..., 0], 0 * n.P[..., 0], sol(n.P[..., 0], 0.0)], axis=-1)
        if n.sens.ndim == 2:
            n.sens = n.sens + np.stack([0 * n.sens[:, 0], 0 * n.sens[:, 0], sol(n.sens[:, 0], 0.0)], axis=-1)


def cellule():
    s = np.concatenate([[0, .018, .05, .11, .20, .33, .48, .66], np.linspace(.85, 4.15, 17), [4.45, 4.8, 5.4, 6.1, 6.9, 7.6, 8.1, 8.2, 8.3]])
    coque(CORPS, s, 25, 'corps', 'corps')
    # Carénage du mât, prise de la turbine, turbine et sa tuyère relevée.
    peau([anneau(a, 0, w, w, b, h, 3.2, 22) for a, w, b, h in
          ((2.40, 0, 1.80, 1.84), (2.42, .20, 1.60, 1.98), (2.52, .33, 1.50, 2.06), (2.85, .40, 1.40, 2.10), (3.30, .40, 1.30, 2.08), (3.58, .35, 1.28, 2.03), (3.66, .22, 1.40, 1.92),
           (3.67, 0, 1.6, 1.66))], 'carene', 'capot', (2, 3))
    tube((3.58, 0, 1.70), (4.14, 0, 1.70), .20, .22, 'prise', 'prise', n=20, pas=(1, 3))
    peau([anneau(a, 0, w, w, b, h, 2.5, 22) for a, w, b, h in
          ((4.06, 0, 1.60, 1.70), (4.07, .24, 1.42, 1.94), (4.18, .33, 1.24, 2.02), (4.55, .35, 1.14, 2.03), (4.80, .30, 1.10, 1.99), (4.94, .20, 1.20, 1.90), (4.97, 0, 1.5, 1.70))],
         'turbine', 'capot', (2, 3))
    tige([(4.86, 0, 1.68), (5.02, 0, 1.69), (5.18, 0, 1.73), (5.36, 0, 1.80)], [.145, .150, .150, .155], 'tuyere', 'tuyere', 18, (1, 3))
    # Arbre de transmission, sur le dos de la poutre.
    tube((4.60, 0, 1.275), (8.12, 0, 1.115), .035, .035, 'transmission', 'uni', n=8, pas=(1, 2))
    for a in np.linspace(5.0, 7.9, 6):
        z = float(np.interp(a, (4.6, 8.12), (1.275, 1.115)))
        ogive([(a - .05, 0, z - .06, z - .05), (a - .045, .05, z - .10, z + .045), (a + .045, .05, z - .10, z + .045), (a + .05, 0, z - .06, z - .05)], 0, 'palier', 'uni', 4.0, 8, (0, 0))
    # Empennage et ses cloisons, antennes sous la poutre.
    aileron([((7.62, .12, .93), (8.02, .12, .92), .12), ((7.66, .92, .94), (8.02, .92, .93), .12)], 'empennage', 'uni', (0, 0, 1), 9, (1, 4), miroir=True)
    aileron([((7.84, .95, .50), (8.12, .95, .48), .08), ((7.72, .95, .92), (8.14, .95, .90), .08), ((7.92, .95, 1.27), (8.20, .95, 1.27), .08)], 'cloison', 'uni', (0, 1, 0), 9,
            (1, 4), miroir=True, pied=True)
    for a, h, c in ((4.72, .26, .20), (6.52, .30, .22), (7.42, .28, .26)):
        lame(a, 0, float(np.interp(a, (4.8, 8.1), (.62, .74))), h, c, f'lame-{a}', 'uni', bas=True, ep=.022, fleche=.2)
    lame(1.10, .0, 1.90, .16, .16, 'coupe-cable', 'antenne', ep=.012, fleche=-.7)
    lame(.42, 0, .55, .13, .12, 'coupe-cable-bas', 'antenne', bas=True, ep=.012, fleche=-.4)
    # Phares, sonde, prises d'air des flancs, poignées.
    ogive([(1.10, 0, .36, .38), (1.12, .10, .28, .42), (1.30, .11, .28, .42), (1.36, 0, .34, .40)], 0, 'phare', 'antenne', 2.4, 12)
    tige([(.22, .16, .62), (.05, .16, .60), (-.32, .16, .60)], [.014, .012, .009], 'sonde', 'antenne', 6, (0, 0))
    for c in (1, -1):
        ogive([(3.05, 0, .80, .84), (3.08, .07, .74, .92), (3.45, .08, .73, .93), (3.62, 0, .80, .88)], c * .72, f'prise-flanc{c}', 'uni', 2.6, 12)
        tube((1.12, c * .735, .86), (1.12, c * .60, 1.70), .012, .012, f'montant{c}', 'uni', n=5, pas=(0, 0))


def patins():
    for c in (1, -1):
        tige([(.42, c * 1.0, .26), (.52, c * 1.0, .14), (.68, c * 1.0, .055), (.95, c * 1.0, .045), (2.4, c * 1.0, .045), (3.62, c * 1.0, .045)], .042, 'patin', 'patin', 10, (1, 2))
        for s in (1.32, 2.98):
            tige([(s, 0, sol(s, .42)), (s, c * .42, sol(s, .40)), (s, c * .74, sol(s, .30)), (s, c * .92, .20), (s, c * 1.0, .06)], .036, f'arceau-{s}-{c}', 'patin', 8, (1, 2))
            tube((s - .10, c * 1.0, .05), (s + .10, c * 1.0, .05), .056, .056, 'collier', 'antenne', n=8, pas=(0, 0))


def queue():
    fenestron(CARENE, VEINE, [(0, .80), (30, .60), (70, .53), (110, .52), (150, .52), (180, .52), (228, .66), (262, .82), (292, .80), (325, .66), (348, .82)], .15, 'fenestron', 'derive', .06, 40)
    turbine(CARENE, VEINE, 13, 3, QUEUE, .07, .045, .34)
    g = lambda s, z: (s, 0, sol(s, z))
    aileron([(g(8.27, 1.41), g(9.18, 1.41), .16), (g(8.40, 1.62), g(9.30, 1.60), .125), (g(8.72, 2.06), g(9.42, 2.04), .10), (g(9.00, 2.44), g(9.53, 2.46), .085)], 'derive', 'derive', (0, 1, 0), 11, (2, 4))
    boule(9.30, 0, sol(9.30, 2.50), .045, 'feu-haut', 'feu', 8)
    ogive([(9.30, 0, 1.62, 1.66), (9.34, .05, 1.58, 1.72), (9.56, .055, 1.57, 1.73), (9.60, 0, 1.63, 1.67)], 0, 'feu-queue', 'antenne', 3.0, 10, (1, 2))


def armement(version):
    if version == 'canon':
        # Canon de 20 mm à droite, sur son berceau.
        tube((3.0, -.60, .62), (3.0, -1.22, .70), .05, .045, 'berceau', 'antenne', n=8)
        tube((2.2, -.66, .60), (2.2, -1.20, .70), .035, .035, 'berceau2', 'antenne', n=8)
        ogive([(1.92, 0, .72, .76), (1.95, .09, .63, .84), (2.2, .11, .61, .87), (3.15, .11, .61, .87), (3.42, .07, .66, .82), (3.46, 0, .72, .76)], -1.22, 'canon-boite', 'arme', 3.4, 14)
        tube((1.98, -1.22, .76), (1.30, -1.22, .76), .050, .040, 'canon-manchon', 'arme', n=10)
        tube((1.34, -1.22, .76), (.18, -1.22, .76), .026, .022, 'canon-tube', 'arme', n=10)
        tube((.24, -1.22, .76), (.06, -1.22, .76), .036, .040, 'canon-frein', 'arme', n=10)
        tige([(2.62, -1.14, .84), (2.62, -.98, .98), (2.62, -.70, 1.02)], .075, 'couloir', 'gomme', 6, (1, 2))
        ogive([(1.62, 0, 1.98, 2.0), (1.65, .07, 1.93, 2.08), (1.80, .07, 1.93, 2.08), (1.83, 0, 1.98, 2.02)], .30, 'viseur-canon', 'optique', 4.0, 10, (1, 2))
        return
    mistral = version == 'mistral'
    r, s0, s1 = (.062, 1.55, 3.42) if mistral else (.092, 1.72, 3.06)
    for c in (1, -1):
        for a in ((2.05, 2.95) if mistral else (2.05, 2.75)):
            tube((a, c * .66, .86), (a, c * 1.26, .92), .034, .034, f'mat-arme-{a}', 'antenne', n=8)
            tube((a, c * 1.26, .70), (a, c * 1.26, 1.14), .030, .030, f'mat-arme2-{a}', 'antenne', n=8, pas=(0, 0))
        for h in ((.80, 1.04) if mistral else (.78, 1.06)):
            y = c * (1.36 if mistral else 1.38)
            disque(((s0 + s1) / 2, y, h), 0, [(0, -(s1 - s0) / 2), (r * .82, -(s1 - s0) / 2), (r * 1.10, -(s1 - s0) / 2 + .02), (r * 1.10, -(s1 - s0) / 2 + .12), (r, -(s1 - s0) / 2 + .13),
                                              (r, (s1 - s0) / 2 - .16), (r * 1.10, (s1 - s0) / 2 - .15), (r * 1.10, (s1 - s0) / 2 - .02), (r * .82, (s1 - s0) / 2), (0, (s1 - s0) / 2)],
                   'tube-arme', 'missile', 16, (1, 4))
            if mistral:
                ogive([(s0 + .25, 0, h - .12, h - .11), (s0 + .28, .035, h - .13, h - .05), (s0 + .75, .035, h - .13, h - .05), (s0 + .78, 0, h - .12, h - .11)], y, 'bouteille', 'antenne', 3.0, 8, (0, 0))
    # Viseur, sur le toit à gauche.
    y = .28
    if version == 'viviane':
        disque((1.72, y, 1.97), 2, [(0, -.06), (.25, -.05), (.25, .03), (.19, .06), (0, .07)], 'viseur-pied', 'antenne', 18, (1, 3))
        peau([anneau(a, y, w, w, b, h, 5.0, 18) for a, w, b, h in ((1.44, 0, 2.18, 2.20), (1.445, .20, 2.04, 2.36), (1.52, .23, 2.02, 2.39), (1.88, .23, 2.02, 2.39), (1.99, .19, 2.05, 2.34),
                                                                 (1.995, 0, 2.18, 2.20))], 'viseur', 'viviane', (1, 3))
    elif version == 'hot':
        disque((1.72, y, 1.97), 2, [(0, -.06), (.21, -.05), (.21, .04), (.17, .07), (.17, .20), (.155, .30), (.09, .35), (0, .36)], 'viseur', 'viseur', 20, (1, 3))
        ogive([(1.53, 0, 2.12, 2.14), (1.532, .09, 2.06, 2.20), (1.66, .09, 2.06, 2.20), (1.70, 0, 2.12, 2.14)], y, 'viseur-tete', 'optique', 4.0, 12, (1, 2))
    else:
        disque((1.72, y, 1.97), 2, [(0, -.05), (.12, -.04), (.12, .05), (0, .06)], 'viseur-pied', 'antenne', 14, (1, 3))
        boule(1.72, y, 2.11, .115, 'viseur', 'optique', 14)


def rotors():
    n0 = len(NAPPES)
    pale(TETE, [(.58, .06, .07, 0, .5), (.88, .05, .06, 0, .36), (1.10, .10, .20, -.005, .16), (2.2, .10, .20, -.02, .12), (3.6, .10, .20, -.055, .11), (4.8, .10, .20, -.10, .10),
                (5.25, .095, .20, -.12, .09)], 'pale', ROTOR_, calage=5.0, n=7)
    repeter(n0, 3, TETE, 2)
    n0 = len(NAPPES)
    moyeu(TETE, .30, 3, sol(2.95, 2.08), ROTOR_, .66)
    disque(TETE, 2, [(0, .04), (.09, .05), (.10, .09), (.06, .12), (0, .125)], 'coiffe', 'titane', 14, (1, 3), ROTOR_)


# ---------------------------------------------------------------------------
# Peinture.


def peindre(version):
    terre1, terre2 = texte('armée de', .17, 260, .004), texte('TERRE', .20, 220)
    lettres = texte({'canon': 'GAX', 'hot': 'GBY', 'viviane': 'GCQ', 'mistral': 'GDW'}[version], .17, 240)
    danger = texte('DANGER', .05, 500, .002)
    camo = lambda q: centre_europe(q + DECALAGE, 2917, 1.15)

    def corps(q, flou):
        s, y, z = q.T
        a, gauche = np.abs(y), y >= 0
        t = Toile(len(q), VITRE, flou)
        t.c[:] = camo(q)
        toles(t, s, z, [2.30, 2.92, 3.45, 4.12, 4.80, 5.7, 6.6, 7.5], [.62, 1.05, 1.42], 81, .5, .020)
        rivets(t, s, z, [2.92, 4.12, 5.7, 7.5], [1.05], .07, .005)
        patine(t, q, 901, (.3, 2, 2), 1.1)
        t.eclat(-.10 * np.clip((.75 - z) / .4, 0, 1))
        # Bulle : tout l'avant est vitré, sauf le plancher et la bande du milieu.
        bas = np.interp(s, (0, .3, .75, 1.10), (.60, .60, .66, .84))
        d = np.maximum(np.maximum(s - 1.06, bas - z), .085 - a + np.clip((s - .25) * .02, 0, 1))
        d = np.where((z > 1.0) & (s > .10), np.maximum(np.maximum(s - 1.06, bas - z), .022 - a), d)
        vitre(t, d, q, 911, .022, BRUN * .8, 1.35)
        flanc = a > .42
        # Portes : grande glace avant, petite glace arrière.
        d = np.where(flanc, poly(s, z, [(1.18, .98), (1.18, 1.62), (1.36, 1.80), (2.04, 1.80), (2.10, .98)]), 9.0)
        vitre(t, d, q, 912, .026, NOIR, 1.2)
        t.trait(np.where(flanc & (d < 0), np.abs(z - 1.36), 9.0), NOIR, .010, .9)
        t.trait(np.where(flanc & (d < 0) & (z > 1.36), s - 1.66, 9.0), NOIR, .010, .9)
        t.trait(np.where(flanc, poly(s, z, [(1.12, .52), (1.12, 1.68), (1.32, 1.87), (2.12, 1.87), (2.18, .52)]), 9.0), l=.006, force=.8)
        d = np.where(flanc, poly(s, z, [(2.26, 1.08), (2.26, 1.72), (2.44, 1.70), (2.62, 1.52), (2.66, 1.08)]), 9.0)
        vitre(t, d, q, 913, .024, NOIR, 1.1)
        # Glaces du toit.
        vitre(t, np.where(z > 1.80, boite(s, a, 1.18, 1.98, .08, .44, .05), 9.0), q, 914, .018, NOIR, 1.2)
        # Trappes, plaque d'usure, poignées.
        for x0, x1, z0, z1 in ((2.98, 3.4, .98, 1.26), (3.55, 3.95, .60, .92), (2.42, 2.82, .55, .86), (5.05, 5.4, .80, 1.0)):
            t.trait(np.where(a > .2, boite(s, z, x0, x1, z0, z1, .03), 9.0), l=.005, force=.6)
        t.pose(np.where(flanc, boite(s, z, 3.60, 3.76, 1.04, 1.18, .01), 9.0), NOIR, .85)
        t.pose(np.where(flanc, boite(s, z, 2.02, 2.12, .82, .85, .005), 9.0), NOIR, .9)
        # Marques : cocarde, « armée de TERRE » en blanc, lettres au bas des portes.
        rond(t, np.where(a > .15, np.hypot(s - 4.86, z - .90), 9.0), .135)
        L1, L2 = terre1[1], terre2[1]
        blanc, ou = BLANC_FR * .96, a > .08
        bas_t = .825 + .02 * (s - 5.2)
        ecrire_sur(t, terre1, s, z - bas_t, np.where(gauche, 5.12, 5.12 + L2 + .09), 0, gauche, blanc, .92, ou)
        ecrire_sur(t, terre2, s, z - bas_t, np.where(gauche, 5.12 + L1 + .09, 5.12), 0, gauche, blanc, .92, ou)
        ecrire_sur(t, lettres, s, z, 1.34, .62, gauche, blanc, .92, flanc)
        ecrire_sur(t, danger, s, z, 7.62, .97, gauche, blanc, .8, ou)
        # Suie sous la tuyère, huile, poussière.
        t.eclat(-.38 * np.clip((z - .95) / .2, 0, 1) * np.clip((s - 4.9) / .4, 0, 1) * np.clip((7.8 - s) / 2.0, 0, 1) * np.clip(.7 + .5 * bruit(q * np.array([1.2, 6, 6]), 921), 0, 1))
        k = np.clip((.62 - z) / .25, 0, 1) * np.clip(.5 + bruit(q * 2.6, 922), 0, 1) * .28 * (s > .8)
        t.c += (np.array((136, 120, 94)) / 255 - t.c) * k[:, None]
        return t.c

    def capot(q, flou):
        s, y, z = q.T
        t = Toile(len(q), VITRE, flou)
        t.c[:] = camo(q)
        toles(t, s, z, [2.74, 3.18, 4.34, 4.72], [1.74], 83, .6, .03)
        patine(t, q, 931, (.5, 2, 2), 1.4)
        a = np.abs(y)
        t.trait(np.where(a > .2, s - 3.18 + .1, 9.0), np.array((150, 60, 40)) / 255, .006, .6)
        t.pose(np.where(s < 2.6, np.hypot(a - .20, z - 1.84) - .075, 9.0), NOIR, .95)
        for x in (2.86, 4.42):
            t.pose(np.where((a > .25), boite(s, z, x, x + .16, 1.52, 1.66, .02), 9.0), NOIR * 1.1, .85)
        t.eclat(-.45 * np.clip((s - 4.72) / .2, 0, 1))
        return t.c

    def prise(q, flou):
        s, y, z = q.T
        t = Toile(len(q), METAL * .80, flou)
        t.eclat(.08 * bruit(q * 9.0, 941))
        for x in (3.72, 3.84, 3.98):
            t.trait(s - x, NOIR, .010, .8)
        t.pose(np.maximum(3.86 - s, s - 3.96), NOIR * 1.2, .85)
        t.trait(np.where((s > 3.86) & (s < 3.96), (np.arctan2(z - 1.70, y) * 16 / math.pi % 1 - .5) * .04, 9.0), METAL, .006, .8)
        return t.c

    def camoufler(graine, force=1.0):
        def f(q, flou):
            t = Toile(len(q), VITRE, flou)
            t.c[:] = camo(q)
            patine(t, q, graine, (.7, 2, 2), force)
            return t.c
        return f

    def derive(q, flou):
        s, y, z = q.T
        t = Toile(len(q), VITRE, flou)
        t.c[:] = camo(q)
        patine(t, q, 951, (1, 2, .6))
        r = np.hypot(s - CARENE[0], z - CARENE[2])
        t.trait(np.where(z < 2.4, r - .435, 9.0), l=.005, force=.7)
        n = (np.arctan2(z - CARENE[2], s - CARENE[0]) * 16 / math.pi % 1 - .5) * .09
        t.pose(np.hypot(n, r - .455) - .006, JOINT, .6)
        t.pose(np.where(np.abs(y) < .10, r - VEINE - .012, 9.0), METAL * .85, .9)
        for h in (2.35, 2.75):
            t.trait(z - h, l=.005, force=.5)
        t.trait(np.where(z > 2.1, s - 8.97 - .52 * (z - 2.2), 9.0), l=.006, force=.6)
        return t.c

    def missile(q, flou):
        s = q[:, 0]
        t = Toile(len(q), np.array((86, 92, 70)) / 255 if version != 'mistral' else np.array((96, 100, 88)) / 255, flou)
        patine(t, q, 961, (.8, 3, 3), 1.5)
        t.pose(np.maximum(1.98 - s, s - 2.04), JAUNE, .85); t.pose(np.maximum(2.10 - s, s - 2.13), BRUN * .8, .9)
        t.pose(np.maximum(2.42 - s, s - 2.70) + 0 * s, NOIR * 1.4, .25)
        t.pose(1.725 - s if version != 'mistral' else s - 1.556, NOIR * 1.2, 0.0 if version != 'mistral' else .9)
        t.eclat(-.4 * np.clip((s - (3.28 if version == 'mistral' else 2.95)) / .1, 0, 1))
        return t.c

    def viviane(q, flou):
        s, y, z = q.T
        t = Toile(len(q), BRUN * 1.05, flou)
        patine(t, q, 971, (2, 2, 2), 1.3)
        t.trait(z - 2.09, l=.005, force=.8)
        t.pose(np.where(s < 1.49, boite(y, z, .10, .27, 2.10, 2.32, .02), 9.0), np.array((58, 40, 70)) / 255, .95)
        t.pose(np.where(s < 1.49, np.hypot(y - .37, z - 2.21) - .055, 9.0), VITRE * .8, .95)
        t.trait(np.where(s < 1.49, boite(y, z, .10, .27, 2.10, 2.32, .02), 9.0), NOIR, .010, .9)
        return t.c

    def tuyere(q, flou):
        s = q[:, 0]
        t = Toile(len(q), np.array((122, 88, 60)) / 255, flou)
        t.eclat(.16 * bruit(q * np.array([3, 7, 7]), 981) + .10 * bruit(q * 20.0, 982))
        t.eclat(-.45 * np.clip((s - 5.2) / .16, 0, 1) - .3 * np.clip((4.98 - s) / .1, 0, 1))
        t.trait(s - 5.05, NOIR, .008, .7)
        # Le fond, au bout du coude.
        u, w = (s - 5.36) * .932 + (q[:, 2] - 1.80) * .362, (q[:, 2] - 1.80) * .932 - (s - 5.36) * .362
        t.pose(np.where(u > -.004, np.hypot(q[:, 1], w) - .135, 9.0), NOIR * .5)
        return t.c

    p = peintres_communs(1001)
    p.update({'corps': corps, 'capot': capot, 'prise': prise, 'tuyere': tuyere, 'uni': camoufler(991), 'derive': derive, 'missile': missile, 'viviane': viviane,
              'viseur': peindre_uni(BRUN, 993, 1.5), 'patin': peindre_metal(BRUN * .62, 995, .8), 'bulbe': camoufler(997), 'feu': peindre_uni(np.array((196, 70, 40)) / 255, 999),
              'pale': peindre_pale(NOIR * 1.55, None, R, 1011, .10, 2, TETE), 'pale-queue': peindre_pale(METAL * .8, None, RQ, 1013, .02, 1, CARENE)})
    return p


def gazelle(version):
    def construire():
        n0 = len(NAPPES)
        cellule(); armement(version)
        relever(n0)
        patins(); queue(); rotors()
        return peindre(version), TETE[0], [(ROTOR, 2, 0, TETE), (ROTOR, 1, 0, CARENE)]
    return construire

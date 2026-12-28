# Tigre HAP et HAD de l'aviation légère de l'armée de Terre : construction et peinture (voir helicos.py).
#
# Même cellule pour les trois : `emports` seul change (roquettes de 68 mm et Mistral, Mistral, ou huit Hellfire), et
# le manchon du canon de 30 mm du HAD. Le canon est en deux pièces, sa tourelle (axe Z) et son berceau (axe Y).
# Cotes relevées de profil, posé sur ses roues : 14,1 m de long, rotor de 13 m, voie de 2,4 m.
import numpy as np

from nappes import *
from cellule import *
from missiles import hellfire
from roulants import BRUN_CE, CANON, NOIR_CE, TOURELLE, VERT_CE
from voilure import Surface, aile, derive, fuseau

ROTOR_, QUEUE, AFFUT, TUBE = 1, 2, 3, 4      # pièces
TETE = (5.10, 0.0, 3.64)                     # centre du rotor
ANTICOUPLE = (13.15, -.50, 2.90)
R, RQ = 6.50, 1.35
PIVOT, BERCEAU = (.62, 0, 1.06), (.60, 0, .74)

VERT, BRUN, NUIT = VERT_CE * 1.08, BRUN_CE * np.array((.90, .94, .96)), NOIR_CE * 1.0
MARQUE = NOIR_CE * .62

# Demi-coupes, du ventre au dos. Nez en bec, deux postes en gradins, caisse haute et étroite, poutre.
CORPS = [
    (0.00, ovale(.03, 1.20, 1.26, 1.23)), (.03, ovale(.13, 1.13, 1.33, 1.23)), (.14, ovale(.225, 1.06, 1.40, 1.235)), (.42, ovale(.32, .96, 1.51, 1.235)),
    (.85, [(0, .81), (.26, .83), (.38, .98), (.425, 1.22), (.40, 1.42), (.32, 1.56), (.17, 1.635), (0, 1.65)]),
    (1.38, [(0, .66), (.33, .68), (.46, .86), (.51, 1.26), (.49, 1.52), (.43, 1.70), (.27, 1.82), (0, 1.85)]),
    (1.90, [(0, .61), (.38, .62), (.50, .80), (.545, 1.32), (.50, 1.80), (.40, 2.20), (.31, 2.325), (0, 2.345)]),
    (2.76, [(0, .58), (.40, .59), (.52, .78), (.565, 1.36), (.52, 1.90), (.40, 2.34), (.30, 2.44), (0, 2.46)]),
    (2.84, [(0, .58), (.40, .59), (.52, .78), (.565, 1.36), (.52, 1.92), (.40, 2.38), (.30, 2.475), (0, 2.495)]),
    (3.74, [(0, .565), (.44, .575), (.55, .76), (.59, 1.40), (.55, 2.10), (.42, 2.80), (.32, 2.92), (0, 2.94)]),
    (3.86, [(0, .56), (.44, .57), (.55, .76), (.59, 1.40), (.55, 2.10), (.42, 2.82), (.32, 2.945), (0, 2.965)]),
    (4.60, [(0, .54), (.45, .55), (.56, .74), (.60, 1.40), (.57, 2.06), (.45, 2.80), (.33, 2.94), (0, 2.96)]),
    (5.80, [(0, .50), (.46, .51), (.56, .70), (.60, 1.36), (.58, 1.92), (.46, 2.56), (.30, 2.69), (0, 2.71)]),
    (7.00, [(0, .54), (.45, .55), (.55, .74), (.59, 1.30), (.55, 1.74), (.44, 2.12), (.28, 2.26), (0, 2.29)]),
    (8.10, [(0, .63), (.40, .64), (.49, .83), (.52, 1.25), (.47, 1.60), (.36, 1.86), (.21, 1.97), (0, 1.99)]),
    (9.20, [(0, .68), (.31, .69), (.40, .87), (.43, 1.22), (.39, 1.51), (.29, 1.71), (.15, 1.80), (0, 1.82)]),
    (10.2, [(0, .70), (.24, .71), (.32, .88), (.345, 1.18), (.31, 1.43), (.23, 1.60), (.12, 1.68), (0, 1.70)]),
    (11.0, [(0, .72), (.18, .73), (.25, .90), (.275, 1.18), (.245, 1.41), (.18, 1.55), (.09, 1.62), (0, 1.64)]),
    (12.0, [(0, .78), (.11, .79), (.16, .93), (.18, 1.18), (.16, 1.38), (.12, 1.50), (.06, 1.56), (0, 1.57)]),
    (12.6, [(0, .92), (.03, .925), (.045, .99), (.05, 1.18), (.045, 1.32), (.03, 1.40), (.015, 1.43), (0, 1.44)]),
    (12.68, [(0, 1.10), (.001, 1.101), (.002, 1.13), (.002, 1.18), (.002, 1.22), (.001, 1.24), (.0005, 1.249), (0, 1.25)])]


def cellule():
    s = np.concatenate([[0, .012, .03, .07, .14, .26, .42, .62, .85, 1.12, 1.38, 1.56, 1.73, 1.90], [2.18, 2.47, 2.76, 2.84], np.linspace(3.06, 3.74, 4), [3.86, 4.25],
                        np.linspace(4.6, 9.2, 13), [9.7, 10.2, 10.6, 11.0, 11.5, 12.0, 12.35, 12.6, 12.68]])
    coque(CORPS, s, 29, 'corps', 'corps', vif=.75)
    # Dérive, dérive ventrale au-dessus de la roulette, et la tête qui porte le feu.
    aileron([((10.70, 0, .95), (12.42, 0, .84), .15), ((10.85, 0, 1.45), (12.82, 0, 1.45), .13), ((11.42, 0, 1.66), (12.92, 0, 1.64), .15), ((11.72, 0, 1.92), (13.04, 0, 1.92), .16),
             ((12.18, 0, 2.32), (13.27, 0, 2.32), .16), ((12.62, 0, 2.72), (13.50, 0, 2.72), .16)], 'derive', 'derive', (0, 1, 0), 13, (2, 4))
    aileron([((12.86, 0, 2.60), (13.74, 0, 2.56), .15), ((13.02, 0, 2.90), (13.76, 0, 2.90), .15), ((13.16, 0, 3.20), (13.78, 0, 3.22), .15), ((13.24, 0, 3.25), (13.76, 0, 3.26), .09)],
            'derive-haut', 'derive', (0, 1, 0), 11, (1, 4))
    aileron([((10.72, 0, .34), (11.76, 0, .40), .17), ((10.44, 0, .50), (11.86, 0, .54), .19), ((10.12, 0, .72), (12.02, 0, .76), .19), ((10.05, 0, 1.0), (12.2, 0, 1.0), .19)],
            'ventrale', 'derive', (0, 1, 0), 13, (2, 4), pied=True)
    ogive([(12.34, 0, 2.86, 2.88), (12.48, .035, 2.83, 2.91), (12.62, .075, 2.79, 2.95), (12.63, .125, 2.73, 3.01), (12.74, .165, 2.69, 3.05), (13.0, .19, 2.67, 3.08), (13.30, .175, 2.69, 3.06),
           (13.42, .11, 2.75, 3.0), (13.45, 0, 2.86, 2.90)], -.06, 'boite-arriere', 'nuit', 2.2, 18, (2, 4))
    tube((13.15, -.20, 2.90), (13.15, -.42, 2.90), .15, .115, 'arbre-arriere', 'titane', n=14)
    ogive([(13.38, 0, 3.24, 3.25), (13.40, .04, 3.24, 3.33), (13.48, .04, 3.24, 3.33), (13.50, 0, 3.24, 3.25)], 0, 'feu-queue', 'feu', 2.4, 10, (1, 2))
    # Empennage et ses deux cloisons en flèche.
    aileron([((12.28, .06, 1.40), (12.92, .06, 1.39), .13), ((12.34, 1.34, 1.40), (12.90, 1.34, 1.39), .12)], 'empennage', 'brun', (0, 0, 1), 11, (1, 4), miroir=True)
    aileron([((12.92, 1.36, 1.00), (13.12, 1.36, .99), .06), ((12.56, 1.36, 1.06), (13.17, 1.36, 1.03), .09), ((12.44, 1.36, 1.24), (13.30, 1.36, 1.20), .10),
             ((12.58, 1.36, 1.48), (13.48, 1.36, 1.44), .10), ((12.96, 1.37, 1.80), (13.74, 1.37, 1.80), .10), ((13.38, 1.38, 2.10), (13.98, 1.38, 2.06), .09), ((13.42, 1.38, 2.12), (13.96, 1.38, 2.09), .05)],
            'cloison', 'cloison', (0, 1, 0), 11, (2, 4), miroir=True, pied=True)


def capotage():
    # Carénage du mât, haut et étroit, coupé net à l'arrière.
    peau([anneau(s, 0, w, w, b, h, 3.4, 26) for s, w, b, h in
          ((4.40, 0, 3.0, 3.1), (4.41, .24, 2.88, 3.34), (4.48, .33, 2.86, 3.42), (4.70, .42, 2.80, 3.46), (5.15, .47, 2.70, 3.46), (5.65, .475, 2.62, 3.44), (6.10, .47, 2.50, 3.38),
           (6.60, .45, 2.34, 3.25), (7.00, .425, 2.20, 3.06), (7.27, .40, 2.12, 2.88), (7.275, .36, 2.16, 2.83), (7.22, .34, 2.18, 2.80), (7.20, 0, 2.5, 2.6))], 'mat', 'mat', (2, 3))
    for c in (1, -1):
        g = 'g' if c > 0 else 'd'
        # Filtre à sable de la turbine, biseauté vers l'avant.
        A = np.array([anneau(s, c * y, w, w, b, h, 3.6, 22) for s, y, w, b, h in
                      ((5.30, .56, 0, 2.38, 2.44), (5.31, .58, .15, 2.18, 2.64), (5.40, .60, .20, 2.12, 2.71), (5.62, .62, .235, 2.08, 2.76), (6.10, .63, .24, 2.06, 2.78), (6.60, .62, .24, 2.05, 2.77),
                       (6.86, .60, .20, 2.10, 2.70))])
        A[..., 0] += .52 * (A[..., 2] - 2.42) * np.clip((6.6 - A[..., 0]) / 1.2, 0, 1)
        peau(A, 'filtre-' + g, 'filtre', (2, 3))
        # Turbine et sa tuyère, sous un auvent qui regarde vers le haut.
        peau([anneau(s, c * y, w, w, b, h, 2.5, 22) for s, y, w, b, h in
              ((6.72, .49, 0, 2.2, 2.4), (6.72, .49, .27, 2.04, 2.62), (6.66, .49, .34, 1.97, 2.69), (6.68, .49, .37, 1.94, 2.725), (7.00, .485, .385, 1.86, 2.72), (7.55, .465, .385, 1.76, 2.62),
               (8.15, .42, .355, 1.68, 2.42), (8.65, .345, .29, 1.64, 2.16), (9.00, .26, .19, 1.64, 1.92), (9.24, .18, .07, 1.66, 1.78), (9.28, .16, 0, 1.70, 1.74))], 'turbine-' + g, 'turbine', (2, 3))
        P = [anneau(s, c * y, w, w, b, h, 2.7, 18) for s, y, w, b, h in
             ((7.15, .47, .06, 2.46, 2.60), (7.50, .47, .24, 2.34, 2.67), (7.95, .465, .285, 2.24, 2.655), (8.36, .46, .30, 2.14, 2.56))]
        P = np.array(P); P[..., 0] += np.linspace(0, .15, 4)[:, None] * (P[..., 2] - 2.35) / .2
        peau(P, 'tuyere-' + g, 'tuyere', (1, 3))
        m = P[-1].mean(axis=0)
        peau([P[-1], m + (P[-1] - m) * .90 - (.04, 0, 0), m + (P[-1] - m) * .84 - (.30, 0, 0), 0 * P[-1] + m - (.32, 0, 0)], 'fond-tuyere', 'noir', (2, 4))
        inverser(1)
        ogive([(7.55, 0, 2.02, 2.06), (7.60, .05, 1.96, 2.12), (7.80, .05, 1.96, 2.12), (7.90, 0, 2.02, 2.06)], c * .86, 'prise-turbine' + g, 'uni', 2.6, 10, (0, 0))
        # Marchepieds, sondes, essuie-glaces, poignées.
        tige([(1.32, c * .49, 1.25), (1.28, c * .62, 1.26), (1.06, c * .64, 1.26)], [.018, .016, .010], f'sonde{c}', 'antenne', 6, (0, 0))
        dalle([(3.30, c * .56, 1.44), (3.50, c * .56, 1.44), (3.50, c * .66, 1.44), (3.30, c * .66, 1.44)], .02, f'marche{c}', 'antenne', pas=(0, 0))
        tube((1.42, c * .10, 1.885), (1.72, c * .24, 2.175), .012, .009, f'essuie{c}', 'gomme', n=4, pas=(0, 0))
        tube((3.0, c * .10, 2.60), (3.42, c * .20, 2.815), .012, .009, f'essuie-haut{c}', 'gomme', n=4, pas=(0, 0))
        # Coffret de détection et de leurres, sous la poutre.
        peau([anneau(s, c * y, w, w, b, .74, 5.0, 12) for s, y, w, b in ((7.82, .27, 0, .6), (7.83, .27, .13, .50), (7.95, .27, .16, .44), (8.42, .26, .16, .45), (8.62, .25, .12, .58), (8.66, .25, 0, .66))],
             'leurres-' + g, 'leurres', (1, 3))
        # Barre de manutention, sur la poutre.
        tige([(9.62, c * .36, 1.24), (9.60, c * .43, 1.25), (9.98, c * .42, 1.25), (9.96, c * .34, 1.24)], .012, f'barre{c}', 'chrome', 5, (0, 0))


def viseur():
    # Viseur gyrostabilisé STRIX, sur le toit : tambour à deux fenêtres.
    disque((4.10, 0, 2.98), 2, [(0, -.06), (.33, -.05), (.33, .05), (.28, .08), (0, .09)], 'viseur-pied', 'nuit', 22, (1, 3))
    peau([anneau(s, 0, w, w, b, h, 3.0, 26) for s, w, b, h in
          ((3.70, 0, 3.17, 3.22), (3.705, .26, 3.08, 3.33), (3.71, .315, 3.045, 3.375), (3.69, .345, 3.02, 3.40), (3.72, .365, 3.0, 3.42), (3.85, .385, 2.985, 3.44), (4.15, .385, 2.98, 3.44),
           (4.36, .345, 3.0, 3.42), (4.46, .26, 3.05, 3.36), (4.48, 0, 3.17, 3.22))], 'viseur', 'viseur', (2, 3))
    lame(3.52, .13, 2.80, .38, .10, 'coupe-cable', 'antenne', ep=.014, fleche=-.75)
    lame(1.20, 0, .72, .16, .12, 'coupe-cable-bas', 'antenne', bas=True, ep=.012)
    lame(6.35, 0, 3.32, .16, .18, 'lame-mat'); lame(9.95, 0, 1.70, .22, .20, 'lame-dos'); lame(9.55, .0, .70, .20, .20, 'lame-ventre', bas=True)
    lame(6.6, 0, .52, .14, .18, 'lame-ventre2', bas=True)
    boule(10.55, 0, 1.68, .07, 'dome-dos', 'antenne', 10)
    # Phare et crochet, sous la caisse ; plancher de la caisse, un peu en saillie.
    ogive([(1.75, 0, .58, .62), (1.80, .30, .545, .66), (2.6, .34, .515, .66), (5.4, .36, .455, .62), (5.75, .30, .47, .60), (5.8, 0, .52, .56)], 0, 'plancher', 'uni', 4.5, 14)


AILETTE = Surface([(.42, 4.24, 5.72, 1.86, .15), (1.42, 4.46, 5.68, 1.88, .145), (1.60, 4.52, 5.68, 1.82, .145), (2.14, 4.72, 5.66, 1.55, .13), (2.24, 4.78, 5.64, 1.53, .10)])


def pylone(y, s0, s1, bas, nom):
    haut = float(AILETTE.en(np.array([y]))[2][0])
    for c in (1, -1):
        derive(Surface([(bas, s0 + .10, s1 - .06, 0, .13), (haut, s0, s1, 0, .13)]), [bas, (bas + haut) / 2, haut - .02], nom, 'vert', 11, (2, 3), y=c * y, fuite='vert', pied=True)


def roquettes(y, z):
    """Panier de vingt-deux roquettes de 68 mm, à pans arrondis ; sa face avant est peinte de ses tubes."""
    for c in (1, -1):
        A = np.array([anneau(s, c * y, .245 * k, .245 * k, z - .185 * k, z + .185 * k, 3.0, 18) for s, k in
                      ((3.98, 0), (3.98, .90), (4.0, 1), (5.42, 1), (5.62, .86), (5.62, .80), (5.50, .76), (5.50, 0))])
        peau(A, 'panier', 'panier', (1, 3), q=(A - (0, c * y, z)) * (1, c, 1))


def mistrals(y, z):
    """Deux Mistral côte à côte dans leurs tubes, sur leur poutre."""
    for c in (1, -1):
        peau([anneau(s, c * y, w, w, z - .12, z - .03, 5.0, 10) for s, w in ((4.18, 0), (4.20, .07), (5.55, .09), (5.58, 0))], 'poutre-mistral', 'poutre', (1, 2))
        for d in (-.13, .13):
            disque((3.70, c * (y + d), z), 0, [(0, -.02), (.028, -.015), (.052, .05), (.060, .14), (.060, .21), (.050, .24), (.050, .62), (.056, .625), (.056, .66), (.050, .665), (.050, 1.22),
                                               (.056, 1.225), (.056, 1.26), (.050, 1.265), (.050, 1.72), (.062, 1.74), (.062, 1.84), (.045, 1.90), (.040, 1.90), (0, 1.86)], 'tube-mistral', 'mistral', 14, (3, 5))
            ogive([(4.05, 0, z - .10, z - .09), (4.08, .026, z - .115, z - .055), (4.42, .026, z - .115, z - .055), (4.45, 0, z - .10, z - .09)], c * (y + d * 1.5), 'bouteille', 'poutre', 2.4, 8, (0, 0))


def hellfires(y, z):
    """Huit Hellfire sur deux lanceurs à quatre rails."""
    for c in (1, -1):
        peau([anneau(s, c * y, w, w, z - .30, z + .16, 5.0, 12) for s, w in ((4.42, 0), (4.44, .045), (5.42, .055), (5.45, 0))], 'lanceur', 'poutre', (1, 3))
        for h in (.13, -.215):
            peau([anneau(s, c * y, w, w, z + h - .02, z + h + .04, 5.0, 10) for s, w in ((4.30, 0), (4.32, .23), (5.44, .25), (5.46, 0))], 'traverse', 'poutre', (1, 2))
            for d in (-.185, .185):
                tube((4.12, c * y + d, z + h - .035), (5.55, c * y + d, z + h - .035), .030, .030, 'rail', 'poutre', n=6, pas=(0, 0))
    return emport(hellfire, 'agm-', [(3.92, c * y + d, z + h - .155, 0) for c in (1, -1) for d in (-.185, .185) for h in (.13, -.215)], 1.2)


def armement(version):
    aile(AILETTE, [.42, .7, 1.0, 1.3, 1.42, 1.60, 1.9, 2.14], 'ailette', 'ailette', 13, .008, (2, 4), .06, 'vert')
    # Emplanture carénée et coffrets de bout d'ailette.
    fuseau([(4.05, 0, .02, -.02), (4.18, .10, .11, -.10), (4.6, .17, .16, -.15), (5.4, .16, .14, -.14), (5.9, .08, .08, -.08), (6.05, 0, .01, -.01)], .52, 'emplanture', 'vert', 1.86, 2.4, 14, (2, 3))
    for c in (1, -1):
        peau([anneau(s, c * 2.24, w, w, 1.53 - h, 1.53 + h, 5.0, 10) for s, w, h in ((5.04, 0, 0), (5.05, .055, .065), (5.30, .06, .07), (5.31, 0, 0))], 'bout-ailette', 'nuit', (1, 2))
        boule(4.90, c * 2.25, 1.52, .035, 'feu-ailette', 'feu', 8)
    pylone(1.40, 4.62, 5.52, 1.50, 'pylone')
    pylone(2.0, 4.72, 5.50, 1.36, 'pylone2')
    if version == 'hap':
        roquettes(1.40, 1.30); mistrals(2.0, 1.24)
    elif version == 'mistral':
        mistrals(2.0, 1.24)
        for c in (1, -1):       # pylône intérieur vide : ses crochets
            for s in (4.86, 5.26):
                tube((s, c * 1.36, 1.49), (s, c * 1.44, 1.49), .03, .03, 'crochet', 'acier', n=6, pas=(0, 0))
    else:
        return hellfires(1.40, 1.28)
    return {}


def canon(version):
    # Tourelle : couronne, flasques et caisson.
    disque((PIVOT[0], 0, 1.0), 2, [(0, .10), (.27, .10), (.29, .02), (.29, -.05), (.24, -.08), (0, -.08)], 'couronne', 'arme', 24, (0, 0), AFFUT)
    for y in (.17, -.17):
        A = np.array([[(s, y + d, z) for s, z in ((.34, .94), (.98, .94), (1.04, .52), (.92, .42), (.66, .44), (.46, .62), (.34, .94))] for d in (-.03, .03)])
        m = A.mean(axis=1, keepdims=True)
        peau([m[0] + 0 * A[0], A[0], A[1], m[1] + 0 * A[1]], 'flasque', 'affut', (1, 1), piece=AFFUT)
    ogive([(.70, 0, .60, .64), (.72, .13, .46, .92), (.98, .13, .46, .92), (1.06, .10, .52, .86), (1.08, 0, .66, .70)], 0, 'caisson', 'affut', 5.0, 12, (1, 3), piece=AFFUT)
    tige([(.95, .10, .90), (1.10, .16, .74), (.98, .19, .56), (.80, .17, .54)], .035, 'couloir', 'gomme', 6, (0, 0), piece=AFFUT)
    # Canon de 30 mm : boîte de culasse carénée, tube et frein de bouche.
    ogive([(.10, 0, .73, .77), (.12, .05, .69, .80), (.22, .085, .64, .84), (.45, .11, .60, .86), (.86, .11, .60, .86), (.94, .07, .66, .82), (.95, 0, .72, .76)], 0, 'culasse', 'arme', 3.2, 14, (1, 3), piece=TUBE)
    disque((0, 0, .74), 0, [(.050, .14), (.050, -.06), (.034, -.10), (.030, -.80), (.029, -.80)] if version != 'hap' else [(.040, .14), (.036, -.02), (.028, -.04), (.026, -.80), (.025, -.80)],
           'tube-canon', 'arme', 12, (1, 3), TUBE)
    disque((-.80, 0, .74), 0, [(.026, .02), (.042, 0), (.042, -.10), (.034, -.11), (.034, -.13), (.042, -.14), (.042, -.17), (.020, -.17), (0, -.12)], 'frein', 'arme', 12, (1, 3), TUBE)
    for y in (.13, -.13):
        tube((BERCEAU[0], y * .8, .74), (BERCEAU[0], y * 1.4, .74), .06, .06, 'tourillon', 'acier', n=10, pas=(0, 0), piece=TUBE)
    if version != 'hap':        # carénage du canon amélioré
        ogive([(.02, 0, .67, .69), (.05, .045, .61, .72), (.30, .06, .57, .72), (.62, .04, .58, .70), (.66, 0, .64, .66)], 0, 'carene-canon', 'arme', 2.8, 12, (1, 3), piece=TUBE)


def trains():
    for c in (1, -1):
        roue(3.46, c * 1.19, .30, .22, 'roue', 0)
        p = lambda s, y, z: (s, c * y, z)
        tube(p(3.46, .98, .30), p(3.46, 1.19, .30), .06, .06, 'essieu', 'acier', n=10)
        # Bras oscillant, amortisseur au flanc et leurs attaches carénées.
        tube(p(2.62, .50, .60), p(3.44, 1.02, .32), .075, .055, 'bras', 'bequille', n=10)
        tube(p(2.82, .60, 1.38), p(3.05, .74, 1.02), .036, .036, 'tige', 'chrome', n=10)
        tube(p(3.02, .725, 1.06), p(3.36, .95, .42), .055, .060, 'amortisseur', 'bequille', n=10)
        tube(p(3.06, .82, .46), p(3.40, 1.14, .16), .014, .014, 'garde', 'antenne', n=5, pas=(0, 0))
        ogive([(2.52, 0, 1.36, 1.40), (2.60, .05, 1.32, 1.44), (2.80, .075, 1.30, 1.46), (2.95, .04, 1.33, 1.43), (3.0, 0, 1.36, 1.40)], c * .575, 'attache-haute', 'brun', 2.2, 10, (2, 4))
        ogive([(2.20, 0, .58, .62), (2.32, .07, .53, .67), (2.62, .11, .50, .70), (2.95, .06, .53, .66), (3.08, 0, .57, .61)], c * .50, 'attache-basse', 'brun', 2.2, 12, (2, 4))
    roue(11.34, 0, .19, .13, 'roulette', 0)
    for y in (.095, -.095):
        tube((11.34, y, .19), (11.26, y * .7, .40), .022, .026, 'fourche', 'bequille', n=6, pas=(1, 2))
    tube((11.26, 0, .36), (11.24, 0, .56), .055, .06, 'pivot-roulette', 'bequille', n=10)
    tube((11.34, -.10, .19), (11.34, .10, .19), .03, .03, 'essieu-roulette', 'acier', n=6, pas=(0, 0))


def rotors():
    n0 = len(NAPPES)
    # Pale effilée au pied, à saumon en flèche et tombant.
    pale(TETE, [(.52, .06, .07, 0, .55), (.95, .055, .065, 0, .50), (1.25, .10, .18, -.005, .22), (1.62, .20, .30, -.01, .13), (3.2, .20, .30, -.03, .11), (4.8, .20, .30, -.07, .10),
                (5.85, .20, .30, -.105, .09), (6.15, .15, .31, -.12, .085), (6.36, .03, .315, -.14, .08), (6.47, -.12, .32, -.16, .08), (6.50, -.22, .32, -.17, .07)], 'pale', ROTOR_, calage=5.0)
    repeter(n0, 4, TETE, 2)
    moyeu(TETE, .46, 4, 3.42, ROTOR_, .92)
    disque(TETE, 2, [(0, .06), (.30, .07), (.44, .10), (.49, .135), (.485, .16), (.42, .19), (.26, .225), (0, .24)], 'coiffe', 'coiffe', 30, (2, 4), ROTOR_)
    n0 = len(NAPPES)
    pale(ANTICOUPLE, [(.16, .05, .06, 0, .5), (.34, .055, .09, 0, .28), (.46, .10, .17, 0, .13), (1.20, .10, .17, 0, .10), (1.33, .08, .17, 0, .09), (1.35, .05, .15, 0, .06)], 'pale-queue', QUEUE, 1,
         7, (2, 3), 12.0)
    repeter(n0, 3, ANTICOUPLE, 1)
    disque(ANTICOUPLE, 1, [(0, .12), (.10, .11), (.14, .04), (.20, .02), (.21, -.03), (.13, -.06), (.10, -.12), (0, -.13)], 'moyeu-queue', 'titane', 18, (1, 3), QUEUE)


# ---------------------------------------------------------------------------
# Peinture.


# Bandes du camouflage, du nez à la queue : abscisse du début, penché (vers l'arrière avec la hauteur), couleur.
BANDES = ((1.28, -.35, BRUN), (3.98, .25, VERT), (5.72, -.10, NUIT), (7.05, -.38, BRUN), (8.42, -.62, VERT), (10.30, .20, NUIT), (11.10, .75, BRUN))


def camouflage(q, graine=2611):
    """Les taches larges du Tigre : des bandes en travers aux bords ondulés, vert, brun et noir."""
    s, y, z = q.T
    x = s + .42 * bruit(q * np.array((.75, .5, .95)), graine) + .16 * bruit(q * 2.1, graine + 1) + np.where(y > 0, .12, -.08)
    c = np.repeat(NUIT[None], len(q), 0)
    for s0, pente, couleur in BANDES:
        k = np.clip((x - s0 - pente * (z - 1.3)) / .05 + .5, 0, 1)
        c += (couleur - c) * k[:, None]
    return c


def peindre(version):
    lettres = texte({'hap': 'BHT', 'mistral': 'BJT', 'hellfire': 'BJW'}[version], .24, 220)
    terre = texte('ARMÉE DE TERRE', .105, 300, .003)
    danger = texte('DANGER', .06, 420, .002)
    secours = texte('SECOURS', .035, 600, .0015)

    def peau_camo(graine, force=1.0, fond=None):
        def f(q, flou):
            t = Toile(len(q), VERT, flou)
            t.c[:] = camouflage(q) if fond is None else fond
            patine(t, q, graine, (.7, 2, 2), 1.2 * force)
            t.eclat(.03 * bruit(q * 20.0, graine + 5))
            return t.c
        return f

    def corps(q, flou):
        s, y, z = q.T
        a, gauche = np.abs(y), y >= 0
        t = Toile(len(q), VERT, flou)
        t.c[:] = camouflage(q)
        toles(t, s, z, [.62, 1.36, 3.42, 4.36, 5.45, 6.35, 7.15, 8.02, 8.95, 10.05, 10.95, 11.8], [.86, 1.34, 1.62], 2621, .5, .022)
        rivets(t, s, z, [3.42, 4.36, 5.45, 7.15, 8.95, 10.05], [1.34], .075, .005)
        patine(t, q, 2623, (.3, 2, 2), 1.15)
        t.eclat(-.10 * np.clip((.95 - z) / .4, 0, 1))
        flanc = a > .24
        # Verrière à facettes : deux glaces de côté, deux pare-brise, une glace de toit.
        def glace(d, graine, siege=None):
            d = np.where(z > 1.36, d, 9.0)
            vitre(t, d, q, graine, .030, BRUN * .72, 1.15)
            if siege:       # dossier, buste et casque du pilote, dans l'ombre du poste
                x, h = siege
                dans = d < -.02
                t.pose(np.where(dans, poly(s, z, [(x + .16, h - .62), (x + .30, h - .02), (x + .44, h - .02), (x + .40, h - .62)]), 9.0), np.array((92, 84, 68)) / 255, .55)
                t.pose(np.where(dans, poly(s, z, [(x - .10, h - .62), (x - .02, h - .27), (x + .20, h - .24), (x + .24, h - .62)]), 9.0), np.array((70, 78, 58)) / 255, .55)
                t.pose(np.where(dans, np.hypot(s - x - .10, z - h + .10) - .125, 9.0), np.array((104, 108, 88)) / 255, .60)
                t.pose(np.where(dans, np.maximum(np.hypot(s - x - .06, z - h + .11) - .095, s - x - .06), 9.0), NOIR, .75)

        glace(np.where(flanc, poly(s, z, [(1.62, 1.80), (1.94, 2.24), (2.68, 2.33), (2.70, 1.98), (2.12, 1.44), (1.76, 1.44)]), 9.0), 2631, (2.18, 2.18))
        glace(np.where(flanc, poly(s, z, [(2.90, 1.98), (2.90, 2.33), (3.62, 2.73), (4.20, 2.78), (4.20, 2.44), (3.74, 1.98)]), 9.0), 2632, (3.52, 2.62))
        for P in ([(1.55, 1.79), (1.90, 2.29), (2.73, 2.38), (2.76, 1.95), (2.14, 1.38), (1.73, 1.38)], [(2.84, 1.92), (2.84, 2.37), (3.60, 2.78), (4.26, 2.83), (4.26, 2.41), (3.77, 1.92)]):
            t.trait(np.where(flanc & (z > 1.3), poly(s, z, P), 9.0), l=.006, force=.8)
        haut = z > 1.80
        for P, g in (([(1.44, .015), (1.44, .30), (1.86, .27), (1.86, .015)], 2633), ([(1.98, .0), (1.98, .23), (2.68, .23), (2.68, .0)], 2634), ([(2.90, .0), (2.90, .24), (3.62, .26), (3.62, .0)], 2635)):
            d = np.where(haut, poly(s, a, P), 9.0)
            vitre(t, np.where((g == 2633) & (a < .015), d + .02, d), q, g, .026, BRUN * .72, 1.25)
        # Projecteur du nez, capteurs, trappes, poignées.
        t.pose(np.where(a > .08, np.hypot(s - .20, z - 1.28) - .050, 9.0), METAL * .85); t.pose(np.where(a > .08, np.hypot(s - .20, z - 1.28) - .034, 9.0), VITRE * 1.5)
        t.pose(np.where(a > .2, np.hypot(s - .40, z - 1.10) - .022, 9.0), np.array((60, 140, 110)) / 255, .9)
        for x0, x1, z0, z1 in ((.50, 1.0, 1.06, 1.36), (3.72, 4.20, .72, 1.28), (4.48, 5.30, .74, 1.60), (5.62, 6.18, 1.02, 1.52), (6.48, 7.06, .70, 1.10), (7.24, 7.86, 1.10, 1.52), (8.22, 8.76, 1.30, 1.58),
                               (9.12, 9.42, 1.10, 1.42), (4.52, 4.92, 2.18, 2.54), (10.36, 10.70, 1.12, 1.40)):
            t.trait(np.where(flanc | (s > 8), boite(s, z, x0, x1, z0, z1, .03), 9.0), l=.005, force=.7)
        d = np.where(flanc, boite(s, z, 6.52, 7.02, .72, .86, .01), 9.0)
        t.pose(d, NOIR * 1.1, .9); t.trait(np.where(d < 0, (s * 22 % 1 - .5) / 22, 9.0), NUIT * 1.3, .006, .8)
        d = np.where(flanc, boite(s, z, 3.80, 3.96, .92, 1.0, .02), 9.0)
        t.pose(d, NOIR, .85)
        for x, h in ((3.60, .84), (4.36, 1.86)):
            t.pose(np.where(flanc, boite(s, z, x, x + .13, h, h + .03, .01), 9.0), NOIR, .85)
        # Fentes de ventilation du pied de dérive.
        for k in range(4):
            t.pose(np.where(s > 10, poly(s, z, [(10.88 + k * .02, 1.30 + k * .05), (11.06 - k * .01, 1.30 + k * .05), (11.05 - k * .01, 1.325 + k * .05), (10.89 + k * .02, 1.325 + k * .05)]), 9.0), NOIR, .9)
        # Marques sombres à faible visibilité, cocarde ternie, consignes.
        ecrire_sur(t, lettres, s, z, 2.22, .86, gauche, MARQUE, .88, a > .4)
        ecrire_sur(t, terre, s, z, 9.02, .98, gauche, MARQUE, .85, a > .2)
        rond(t, np.where(a > .2, np.hypot(s - 8.62, z - 1.12), 9.0), .125, terne=.18)
        ecrire_sur(t, danger, s, z, 11.36, 1.24, gauche, ROUGE_FR * .85, .8, a > .08)
        ecrire_sur(t, secours, s, z, 1.62, 1.26, gauche, JAUNE * .9, .85, flanc)
        t.pose(np.where(flanc, poly(s, z, [(1.90, 1.25), (1.98, 1.275), (1.90, 1.30)]), 9.0), JAUNE, .8)
        # Suie derrière les tuyères, huile sous la boîte, boue du bas de caisse.
        t.eclat(-.34 * np.clip((z - 1.35) / .35, 0, 1) * np.clip((s - 8.4) / .6, 0, 1) * np.clip((12.0 - s) / 2.6, 0, 1) * np.clip(.75 + .5 * bruit(q * np.array([1.2, 6, 6]), 2641), 0, 1))
        t.eclat(-.12 * np.clip(bruit(q * np.array([7, 7, .7]), 2642), 0, 1) * (s > 4.4) * (s < 8.5) * (z > 1.0))
        k = np.clip((.80 - z) / .28, 0, 1) * np.clip(.5 + bruit(q * 2.6, 2643), 0, 1) * .30 * (s > .9)
        t.c += (np.array((136, 120, 94)) / 255 - t.c) * k[:, None]
        return t.c

    def mat(q, flou):
        s, y, z = q.T
        a = np.abs(y)
        t = Toile(len(q), VERT, flou)
        t.c[:] = camouflage(q + (0, 0, -.6), 2613)
        toles(t, s, z, [4.72, 5.55, 6.12, 6.72], [2.96], 2651, .55, .022)
        rivets(t, s, z, [5.55, 6.72], [2.96], .07, .005)
        patine(t, q, 2653, (.5, 2, 2), 1.2)
        d = np.where(a > .25, boite(s, z, 5.30, 5.50, 3.06, 3.30, .015), 9.0)
        t.pose(d, NOIR * .9); t.trait(d, l=.006, force=.6)
        t.pose(np.where((s > 7.15), boite(y, z, -.30, .30, 2.24, 2.74, .05), 9.0), NOIR * .8)
        t.trait(np.where((s > 7.15) & (a < .30), (z * 14 % 1 - .5) / 14, 9.0), NUIT * 1.4, .008, .8)
        return t.c

    def turbine_(q, flou):
        s, y, z = q.T
        a = np.abs(y)
        t = Toile(len(q), VERT, flou)
        t.c[:] = camouflage(q + (0, 0, -.55))
        toles(t, s, z, [7.18, 7.88, 8.55], [2.16], 2661, .6, .025)
        rivets(t, s, z, [7.18, 7.88], [2.16], .07, .005)
        patine(t, q, 2663, (.5, 2, 2), 1.4)
        r = np.hypot((a - .49) / .36, (z - 2.33) / .37)
        t.pose(np.where(s < 6.735, (r - .84) * .3, 9.0), NOIR * .7)
        d = np.where(a > .4, boite(s, z, 8.20, 8.45, 1.94, 2.12, .01), 9.0)
        t.pose(d, NOIR * 1.2, .9); t.trait(d, l=.006, force=.7)
        for k in range(4):
            t.pose(np.where(a > .3, boite(s, z, 8.02, 8.16, 1.76 + k * .04, 1.78 + k * .04, .005), 9.0), NOIR, .8)
        # Suie : sous et derrière la tuyère.
        t.eclat(-.55 * np.clip((s - 8.15) / .35, 0, 1) * np.clip((z - 1.74) / .25, 0, 1))
        return t.c

    def filtre(q, flou):
        s, y, z = q.T
        a = np.abs(y)
        t = Toile(len(q), NUIT * .95, flou)
        patine(t, q, 2671, (.6, 2, 2), 1.4)
        # Grille en biais de l'entrée d'air.
        x = s - .52 * (z - 2.42)
        d = np.where(a > .60, boite(x, z, 5.33, 5.66, 2.16, 2.70, .06), boite(x, y * 0, 5.0, 5.34, -1, 1))
        t.pose(d - .022, METAL * .42); t.pose(d, NOIR * 1.6)
        t.trait(np.where(d < 0, (z * 26 % 1 - .5) / 26, 9.0), NOIR * .8, .005, .9); t.trait(np.where(d < 0, (x * 26 % 1 - .5) / 26, 9.0), NOIR * .8, .005, .9)
        t.trait(np.where(d < .02, z - 2.43, 9.0), METAL * .7, .008, .7)
        t.trait(np.where(a > .5, s - 6.05, 9.0), l=.005, force=.7)
        t.pose(np.where(a > .5, boite(s, z, 6.22, 6.27, 2.30, 2.35, .003), 9.0), np.array((160, 110, 60)) / 255, .8)
        return t.c

    def tuyere(q, flou):
        s, y, z = q.T
        t = Toile(len(q), VERT, flou)
        t.c[:] = camouflage(q + (0, 0, -.55))
        patine(t, q, 2681, (.6, 2, 2), 1.5)
        t.eclat(-.62 * np.clip((s - 8.10) / .40, 0, 1))
        t.trait(s - 7.9, l=.006, force=.6)
        return t.c

    def viseur_(q, flou):
        s, y, z = q.T
        a = np.abs(y)
        t = Toile(len(q), BRUN, flou)
        patine(t, q, 2691, (2, 2, 2), 1.2)
        face = s < 3.80
        t.pose(np.where(face, boite(y, z, -.335, .335, 3.03, 3.395, .10), 9.0), NOIR * 1.1)
        d = np.where(face, np.hypot(y - .15, z - 3.21) - .115, 9.0)
        t.pose(d - .02, NUIT * 1.3); t.pose(d, np.array((28, 74, 58)) / 255); t.pose(np.where(face, np.hypot(y - .19, z - 3.255) - .035, 9.0), np.array((120, 190, 160)) / 255, .55)
        d = np.where(face, boite(y, z, -.29, -.03, 3.10, 3.33, .05), 9.0)
        t.pose(d - .015, NUIT * 1.3); t.pose(d, np.array((58, 36, 44)) / 255); t.pose(np.where(face, boite(y, z, -.26, -.20, 3.20, 3.31, .02), 9.0), np.array((168, 120, 120)) / 255, .45)
        t.trait(np.where(~face, z - 3.05, 9.0), l=.005, force=.7); t.trait(s - 4.0, l=.005, force=.7)
        return t.c

    def derive_(q, flou):
        s, y, z = q.T
        t = Toile(len(q), NUIT, flou)
        # Bande verte au bord d'attaque, brune à la gouverne, noire entre les deux.
        av = np.interp(z, (1.6, 1.92, 2.32, 2.72, 3.2), (11.4, 11.72, 12.18, 12.62, 13.2))
        o = .10 * bruit(q * np.array((1.6, 1, 1.6)), 2701)
        t.pose(np.where(z > 1.62, s - av - .34 + 2 * o + .25 * np.clip(z - 2.3, 0, 1), 9.0) * .5, VERT)
        t.pose((av + .62 + 1.6 * o - s - .1 * (z - 2)) * .5, BRUN)
        t.pose(np.where(z < 1.2, (11.15 + 2 * o - s), 9.0) * .5, NUIT); t.pose(np.where(z < 1.2, (s - 11.15 - 2 * o) * -.5, 9.0), BRUN)
        toles(t, s - .9 * (z - 1.6), z, [12.12, 12.5], [.80, 1.62, 2.1, 2.58], 2703, .5, .02)
        patine(t, q, 2705, (1, 2, .7), 1.2)
        t.trait(np.where(z > 1.62, s - av - .16, 9.0), l=.005, force=.6)
        for x, h in ((11.90, .62), (12.05, 1.02)):
            t.pose(np.where(np.abs(y) > .02, boite(s, z, x - .06, x + .06, h - .055, h + .055, .01), 9.0), NOIR, .85)
        return t.c

    def cloison(q, flou):
        s, y, z = q.T
        t = Toile(len(q), BRUN, flou)
        patine(t, q, 2711, (1, 1, 1), 1.2)
        t.trait(np.where((s > 12.86) & (s < 13.05), boite(s, z, 12.90, 13.0, 1.24, 1.52, .03), 9.0), l=.006, force=.7)
        t.trait(s - .95 * (z - 1.2) - 12.82, l=.005, force=.5)
        return t.c

    def ailette(graine):
        def f(q, flou):
            s, y, z = q.T
            a = np.abs(y)
            t = Toile(len(q), VERT, flou)
            o = .12 * bruit(q * 1.4, 2721)
            t.pose(a - .82 + 2 * o, BRUN)
            for x in (.86, 1.42, 1.92):
                t.trait(a - x, l=.005, force=.6)
            t.trait(s - 5.42, l=.006, force=.6)
            patine(t, q, graine, (.6, 2, 2), 1.2)
            return t.c
        return f

    def leurres(q, flou):
        s, y, z = q.T
        t = Toile(len(q), VERT, flou)
        t.c[:] = camouflage(q)
        patine(t, q, 2731, (1, 2, 2), 1.3)
        d = np.where(np.abs(y) > .36, boite(s, z, 8.02, 8.34, .49, .66, .01), 9.0)
        t.pose(d, METAL * .55); t.trait(np.where(d < 0, (s * 18 % 1 - .5) / 18, 9.0), NOIR, .008, .9); t.trait(np.where(d < 0, (z * 18 % 1 - .5) / 18, 9.0), NOIR, .008, .9)
        return t.c

    def panier(q, flou):
        s, y, z = q.T
        t = Toile(len(q), VERT * .72, flou)
        patine(t, q, 2741, (.8, 3, 3), 1.5)
        for x in (4.10, 5.40):
            t.trait(s - x, l=.006, force=.8)
        t.pose(np.maximum(4.52 - s, s - 4.56), JAUNE * .9, .8)
        # Vingt-deux tubes sur la face avant, en quinconce.
        face = s < 4.0
        t.pose(np.where(face, -1.0, 9.0), VERT * .62)
        rangs = ((.126, 4), (.063, 5), (0.0, 4), (-.063, 5), (-.126, 4))
        d = np.full(len(q), 9.0)
        for h, n in rangs:
            for k in range(n):
                d = np.minimum(d, np.hypot(y - (k - (n - 1) / 2) * .088, z - h))
        t.pose(np.where(face, d - .037, 9.0), METAL * .55); t.pose(np.where(face, d - .031, 9.0), NOIR * .7); t.pose(np.where(face, d - .016, 9.0), np.array((104, 106, 74)) / 255, .9)
        t.pose(np.where(s > 5.44, -1.0, 9.0), NOIR * 1.3, .7)
        return t.c

    def mistral_(q, flou):
        s, y, z = q.T
        t = Toile(len(q), np.array((84, 88, 72)) / 255, flou)
        patine(t, q, 2751, (.8, 3, 3), 1.5)
        t.pose(s - 3.93, NUIT * 1.15)
        t.pose(np.maximum(4.98 - s, s - 5.04), np.array((196, 96, 44)) / 255); t.pose(np.maximum(4.66 - s, s - 4.69), JAUNE * .9)
        for x in (4.34, 4.94):
            t.pose(np.abs(s - x) - .020, METAL * .75, .7)
        t.pose(5.44 - s, NOIR * 1.3, .9)
        return t.c

    def affut(q, flou):
        s, y, z = q.T
        t = Toile(len(q), NOIR * 1.5, flou)
        patine(t, q, 2755, (2, 2, 2), 1.4)
        plat = np.abs(y) > .125
        d = np.where(plat, poly(s, z, [(.40, .90), (.93, .90), (.98, .55), (.90, .47), (.68, .48), (.50, .64)]), 9.0)
        t.trait(d, METAL * .55, .006, .6)
        t.pose(np.where(plat, np.hypot(s - BERCEAU[0], z - BERCEAU[2]) - .055, 9.0), METAL * .5); t.trait(np.where(plat, np.hypot(s - BERCEAU[0], z - BERCEAU[2]) - .075, 9.0), NOIR, .008, .8)
        for x, h in ((.44, .86), (.66, .86), (.88, .86), (.92, .66), (.86, .52), (.70, .53)):
            t.pose(np.where(plat, np.hypot(s - x, z - h) - .012, 9.0), METAL * .7, .8)
        t.eclat(.10 * np.clip(bruit(q * 14.0, 2757) - .3, 0, 1))
        return t.c

    p = peintres_communs(2761)
    p.update({
        'corps': corps, 'mat': mat, 'turbine': turbine_, 'filtre': filtre, 'tuyere': tuyere, 'viseur': viseur_, 'derive': derive_, 'cloison': cloison, 'leurres': leurres,
        'panier': panier, 'mistral': mistral_, 'affut': affut, 'ailette-dessus': ailette(2771), 'ailette-dessous': ailette(2772), 'uni': peau_camo(2773), 'vert': peindre_uni(VERT, 2775, 1.4),
        'brun': peindre_uni(BRUN, 2777, 1.4), 'nuit': peindre_uni(NUIT, 2779, 1.4), 'poutre': peindre_metal(NUIT * .95, 2781), 'bequille': peindre_metal(NOIR * 1.35, 2783, .8),
        'coiffe': peindre_uni(VERT * 1.02, 2785, 1.4), 'feu': peindre_uni(np.array((190, 44, 38)) / 255, 2787),
        'pale': peindre_pale(NOIR * 1.7, None, R, 2791, .20, 2, TETE), 'pale-queue': peindre_pale(VERT * .72, None, RQ, 2793, .10, 1, ANTICOUPLE)})
    return p


def tigre(version):
    def construire():
        cellule(); capotage(); viseur()
        emports = armement(version)
        canon(version); trains(); rotors()
        return {**peindre(version), **emports}, TETE[0], [(ROTOR, 2, 0, TETE), (ROTOR, 1, 0, ANTICOUPLE), (TOURELLE, 2, 0, PIVOT), (CANON, 1, AFFUT, BERCEAU)]
    return construire

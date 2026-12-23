# Avions bombardiers d'eau (E-01) : construction et peinture (voir avions.py). Canadair CL-415 et Dash 8 Q400-MR.
#
# Cotes publiques : CL-415 de 19,8 m pour 28,6 m d'envergure et 9,0 m de haut ; Dash 8 de 32,8 m, 28,4 m et 8,3 m. Le
# reste est relevé sur des photographies et un profil (approché, à vérifier).
import math
import numpy as np

from voilure import *

JAUNE_ = np.array((236, 182, 18)) / 255
ROUGE_ = np.array((168, 24, 30)) / 255
BLANC_ = np.array((226, 228, 228)) / 255
NOIR_ = np.array((30, 31, 34)) / 255


# ---------------------------------------------------------------------------
# Canadair CL-415 : coque à redan, aile haute rectangulaire, moteurs au-dessus.

C_FUS = Fuselage([(0.00, 0.00, 2.30, 2.30), (0.06, 0.20, 2.50, 2.05), (0.30, 0.46, 2.72, 1.72), (0.70, 0.74, 2.93, 1.42), (1.10, 0.90, 3.08, 1.24),
                  (1.42, 0.99, 3.21, 1.13), (1.80, 1.08, 3.50, 1.04), (2.20, 1.15, 3.73, 0.97), (2.70, 1.22, 3.85, 0.91), (3.50, 1.28, 3.87, 0.86),
                  (4.50, 1.30, 3.87, 0.82), (6.50, 1.30, 3.86, 0.80), (8.74, 1.30, 3.86, 0.80), (8.80, 1.30, 3.86, 1.07), (11.0, 1.29, 3.86, 1.30),
                  (13.0, 1.22, 3.86, 1.50), (15.0, 1.05, 3.86, 1.72), (17.0, 0.74, 3.86, 1.94), (18.6, 0.40, 3.86, 2.10), (19.5, 0.14, 3.86, 2.19),
                  (19.70, 0.08, 3.82, 2.22), (19.72, 0.0, 3.78, 2.26)],
                 milieu=[(0, .48), (.5, .40), (1.5, .30), (3.0, .23), (8.74, .20), (8.80, .15), (13, .09), (19.8, .06)],
                 haut=[(0, 2.0), (1.4, 2.2), (2.5, 2.8), (4.5, 4.5), (15, 5.0), (19.8, 4.0)],
                 bas=[(0, 1.9), (1.0, 1.5), (2.5, 1.22), (8.74, 1.15), (19.8, 1.15)])
C_AILE = Surface([(0, 7.4, 10.93, 4.36, .165), (14.3, 7.4, 10.93, 4.36, .165)])
C_DERIVE = Surface([(3.7, 14.6, 19.72, 0, .05), (4.0, 14.88, 19.72, 0, .09), (8.8, 17.8, 19.66, 0, .11), (8.95, 18.05, 19.6, 0, .07), (8.98, 18.4, 19.4, 0, .03)])
C_PLAN = Surface([(0, 16.45, 19.10, 5.6, .12), (5.48, 17.0, 19.10, 5.6, .11)])
C_AUX = Surface([(4.42, 17.25, 18.75, 0, .08), (5.6, 16.55, 18.85, 0, .09), (6.78, 17.25, 18.75, 0, .08)])
C_AILETTE = Surface([(4.02, 7.75, 10.95, 0, .05), (4.36, 7.4, 11.0, 0, .07), (5.95, 8.15, 9.85, 0, .06)])
C_MOTEUR = (4.5, 3.4, 4.93)
C_LISERE = np.array([(0.0, 2.27), (0.9, 2.30), (2.5, 2.42), (4.5, 2.54), (8.0, 2.63), (11.6, 2.69), (14.0, 2.75), (15.9, 2.83), (16.4, 2.98), (16.9, 3.33), (17.3, 3.9),
                     (17.55, 4.5), (17.72, 5.1), (18.05, 6.3), (18.25, 7.3), (18.5, 8.1), (18.9, 8.7), (19.7, 8.92)])


def ligne(C, n=240, pas=0.02, marge=1.2):
    """Distance signée à une ligne (s, z) qui court le long de l'avion, positive au-dessus ou devant : lue dans une
    grille calculée une fois, sinon chaque texel serait comparé à toute la ligne."""
    l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))]); l /= l[-1]
    P = np.stack([pchip(l, C[:, k], np.linspace(0, 1, n)) for k in (0, 1)], axis=1)
    T = np.gradient(P, axis=0)
    T /= np.hypot(*T.T)[:, None]
    a, b = P.min(0) - marge, P.max(0) + marge
    X, Z = (np.arange(a[k], b[k], pas) for k in (0, 1))
    D = np.empty((len(X), len(Z)))
    for i, x in enumerate(X):
        dx, dz = x - P[None, :, 0], Z[:, None] - P[None, :, 1]
        r = dx * dx + dz * dz
        k = np.argmin(r, axis=1)
        j = np.arange(len(Z))
        d = T[k, 0] * dz[j, k] - T[k, 1] * dx[0, k]
        r = np.sqrt(r[j, k])
        # Au-delà d'un bout de la ligne, la distance est celle de ce bout.
        D[i] = np.where(((k == 0) | (k == n - 1)) & (r > np.abs(d) + 0.02), np.copysign(r, d), d)

    def lire(s, z):
        u, v = (np.clip((w - o) / pas, 0, m - 1.001) for w, o, m in ((s, a[0], len(X)), (z, a[1], len(Z))))
        i, j = u.astype(int), v.astype(int)
        u, v = u - i, v - j
        return (D[i, j] * (1 - u) + D[i + 1, j] * u) * (1 - v) + (D[i, j + 1] * (1 - u) + D[i + 1, j + 1] * u) * v
    return lire


C_DISTANCE = ligne(C_LISERE)


def livree_canadair(t, s, y, z, g):
    """Bande rouge à liseré blanc, du nez au sommet de la dérive ; inscriptions."""
    d = C_DISTANCE(s, z)
    # Bande : pleine au nez, coupée en biais ; elle reprend derrière l'inscription et monte en s'affinant.
    haut = np.interp(s, [0, .4, 2.0, 4.7], [2.32, 2.46, 2.66, 2.76]); bas = np.interp(s, [0, .4, 1.9, 4.7], [2.18, 2.08, 1.74, 1.78])
    t.pose(np.where(s < 6, np.maximum.reduce([z - haut, bas - z, s - 4.75 + .28 * (z - 2.3), -s]), 9.0), ROUGE_)
    l = np.interp(z, [2.6, 3.2, 4.5, 6.0, 7.4, 8.6], [.60, .52, .40, .32, .26, .16])
    t.pose(np.where((s > 15.3) & (z > 2.0), np.maximum(np.abs(d + .06) - l, 15.75 - s - .28 * (z - 2.4)), 9.0), ROUGE_)
    # Le même mot des deux côtés : « SECURITE » vers l'avant à gauche, vers l'arrière à droite.
    for cote, x0, mot in ((True, 4.95, 'SECURITE'), (True, 11.35, 'CIVILE'), (False, 10.0, 'SECURITE'), (False, 4.95, 'CIVILE')):
        f, larg = texte(mot, 1.0, ppm=140, flou=.008)
        cible = 5.55 if mot == 'SECURITE' else 3.75
        zz = z - (1.86 + .017 * (s - 5))
        a = np.where(cote, s - x0, x0 + cible - s) - .24 * (zz - .5) * 1.0
        ou = (g == cote) & (np.abs(s - 10) < 6.2)
        # Lettres grasses : trois passes décalées.
        m = np.maximum.reduce([f((a + k) * larg / cible, zz) for k in (-.045, -.02, 0, .02, .045)]) * ou
        t.c += (ROUGE_ - t.c) * (m * .95)[:, None].astype(np.float32)
    t.pose(np.abs(d) - np.interp(s, [0, 1.5, 4, 16, 19.7], [.02, .035, .05, .06, .05]), BLANC_)
    t.pose(np.where(z < 9, np.hypot(s - 16.25, z - 2.88) - .36, 9.0), ROUGE_)
    rond(t, np.hypot(s - 16.25, z - 2.88), .27)
    inscription(t, 'F-ZBFX', .22, s, z, 14.35, 3.36, g, NOIR_)
    inscription(t, '34', 1.15, s, z, 18.68, 2.52, g, NOIR_, centre=True)


def peindre_fuselage_canadair(q, flou):
    s, y, z = q.T
    g, ay = y >= 0, np.abs(y)
    t = Toile(len(q), JAUNE_, flou)
    cadres = [2.05, 3.6, 4.7, 5.9, 7.1, 8.75, 10.0, 11.3, 12.6, 13.9, 15.2, 16.6, 18.0]
    toles(t, s, z * 1.3, cadres, [2.0, 2.7, 3.45, 4.2, 4.75], 141, .45)
    patine(t, q, 143)
    # Ventre rouge, jusqu'au bouchain.
    bouchain = np.interp(s, [0, .35, 1.0, 1.9, 3.0, 4.5, 8.75, 9.0, 11, 14, 19.7], [2.16, 2.08, 1.86, 1.58, 1.38, 1.27, 1.22, 1.52, 1.64, 1.88, 2.26])
    t.pose(z - bouchain, ROUGE_)
    t.trait(z - bouchain + .03, NOIR_, force=.35, l=.01)
    livree_canadair(t, s, y, z, g)
    # Antireflet, devant le pare-brise.
    f = np.interp(s, [.02, .3, .9, 1.4, 2.1, 2.3], [.10, .34, .62, .78, .86, .80])
    t.pose(np.where((s > .05) & (s < 2.3) & (z > 2.4), np.maximum(ay - f, 2.52 + .30 * np.clip(s, 0, 2) - z), 9.0), NOIR_ * 1.2)

    def panneau(x0, x1, z0, z1, ou=True, cadre=None, rr=.06):
        d = np.where(ou, boite(s, z, x0, x1, z0, z1, rr), 9.0)
        t.trait(d, force=.85, l=.011)
        if cadre is not None:
            t.pose(np.abs(d - .03) - .022, cadre)
        return d
    panneau(3.9, 4.85, 1.95, 3.35, g)                       # portes
    panneau(11.95, 13.05, 2.05, 3.42, g, NOIR_)
    panneau(12.2, 12.85, 2.2, 3.3, ~g, NOIR_)
    for x, h, a, b in ((4.55, 2.98, .19, .15), (8.35, 3.22, .19, .27), (10.75, 3.12, .19, .20), (12.52, 3.05, .17, .16)):
        d = boite(s, z, x - a, x + a, h - b, h + b, .09)
        t.trait(d - .035, force=.8, l=.012)
        vitre(t, d, q, 151, cadre=.03, joint=NOIR_)
    for x, h in ((7.05, 3.12), (7.6, 1.55), (6.1, 1.6)):
        t.pose(np.hypot(s - x, z - h) - .085, NOIR_ * 1.3)
    # Écopes et trappes du largage, sous la coque.
    for x0, x1 in ((6.3, 7.35), (7.45, 8.55)):
        t.trait(np.where(z < 1.2, boite(s, ay, x0, x1, .12, .72), 9.0), NOIR_, force=.8, l=.014)
    t.pose(np.where(z < 1.1, boite(s, ay, 8.35, 8.6, .32, .52), 9.0), NOIR_)
    # Coulures et salissures sous le redan.
    k = np.clip(bruit(np.stack([s * 4.0, z * .3, ay * .1], 1), 153), 0, 1) ** 2 * (z < 3.4)
    t.eclat(-.08 * k)
    # Vitrages du poste.
    av = (s > 1.3) & (s < 2.35)
    V = [np.where(av, poly(ay, z, P), 9.0) for P in ([(.035, 3.27), (.60, 3.25), (.55, 3.66), (.035, 3.68)],)]
    V += [np.where(s > 1.5, poly(s, z, P), 9.0) for P in ([(1.66, 3.17), (2.18, 3.17), (2.36, 3.68), (2.20, 3.62)], [(2.26, 3.17), (2.84, 3.17), (2.90, 3.70), (2.44, 3.70)],
                                                         [(2.92, 3.17), (3.52, 3.17), (3.40, 3.70), (2.98, 3.70)])]
    vitre(t, np.minimum.reduce(V), q, 161, cadre=.04, joint=NOIR_ * 1.4)
    return t.c


def canadair():
    s0, ym, zm = C_MOTEUR
    F = C_FUS
    F.tendre([np.linspace(0, 1, 9) ** 2 * 1.1, np.linspace(1.42, 3.5, 9), [4.5, 5.6, 7.1, 8.74, 8.8], np.linspace(10, 19.5, 11), [19.7, 19.72]], n=33)
    aile(C_AILE, [0.9, 1.4, 2.8, 4.2, 6.0, 8.0, 10.0, 12.0], 'aile', 'aile', 17, .01, arrondi=0.0, bout='rouge')
    fuseau([(5.7, 0, 3.86, 3.8), (6.0, .75, 3.98, 3.7), (6.6, 1.08, 4.16, 3.6), (7.3, 1.16, 4.44, 3.6), (8.2, 1.16, 4.70, 3.6), (9.4, 1.16, 4.68, 3.6), (10.6, 1.08, 4.48, 3.6),
            (11.4, .8, 4.12, 3.7), (12.0, 0, 3.88, 3.8)], 0.0, 'raccord', 'raccord', 0.0, 3.6, 24, miroir=False)
    derive(C_DERIVE, [3.75, 4.0, 4.6, 5.3, 6.2, 7.2, 8.2, 8.8, 8.95, 8.98], sorte='derive')
    aile(C_PLAN, [.15, 1.6, 3.2, 4.6], 'plan', 'plan', 13, 0.0, arrondi=.3, bout='rouge')
    fuseau([(15.0, 0, .03, -.03), (15.1, .11, .11, -.11), (15.5, .22, .22, -.22), (16.2, .30, .30, -.30), (17.2, .31, .31, -.31), (18.3, .25, .26, -.26), (19.2, .15, .16, -.16), (19.8, .05, .07, -.07), (19.86, 0, 0, 0)],
           0.0, 'bulbe', 'rouge', 5.6, 2.0, 18, miroir=False)
    for g in (1, -1):
        derive(C_AUX, [4.42, 5.0, 5.6, 6.2, 6.78], f'aux{g}', 'aux', 11, y=g * 3.2, fuite='rouge', pied=True)
        derive(C_AILETTE, [4.02, 4.36, 4.9, 5.5, 5.95], f'ailette{g}', 'aux', 11, y=g * 14.32, fuite='rouge', pied=True)
        derive(Surface([(3.1, 8.1, 9.45, 0, .16), (4.3, 7.9, 9.5, 0, .16)]), [3.1, 3.7, 4.25], f'mat{g}', 'uni', 9, y=g * 12.9)
    fuseau([(7.35, 0, .02, -.02), (7.42, .09, .08, -.10), (7.7, .19, .16, -.22), (8.3, .27, .23, -.33), (9.0, .29, .24, -.36), (9.7, .24, .22, -.27), (10.3, .14, .18, -.10), (10.75, 0, .13, .08)],
           12.9, 'flotteur', 'flotteur', 3.08, 2.0, 16)
    # Moteurs, au-dessus de l'aile.
    fuseau([(s0 + d, w, h, b) for d, w, h, b in ((.24, .30, .32, -.40), (.30, .36, .38, -.50), (.7, .45, .47, -.64), (1.4, .52, .60, -.70), (2.2, .56, .70, -.72), (3.1, .57, .75, -.72), (4.0, .56, .71, -.66),
                                                (4.9, .51, .57, -.62), (5.8, .42, .32, -.58), (6.5, .28, .02, -.50), (6.95, .12, -.20, -.42), (7.05, 0, -.30, -.32))],
           ym, 'nacelle', 'nacelle', zm, 2.3, 24, centre=(s0, ym, zm))
    fuseau([(s0 + d, w, h, b) for d, w, h, b in ((5.2, 0, -.44, -.46), (5.3, .15, -.30, -.60), (6.5, .17, -.30, -.64), (6.75, .17, -.32, -.66), (6.75, .14, -.35, -.63), (6.3, .13, -.36, -.62), (6.3, 0, -.49, -.49))],
           ym + .22, 'tuyere', 'tuyere', zm, 2.0, 14, (2, 2))
    rotors = []
    for g in (1, -1):
        rotors.append((s0, g * ym, zm))
        helice(len(rotors), (s0, g * ym, zm), 1.985, 4, 1, [(.19, .11), (.3, .15), (.5, .20), (.75, .20), (.93, .17), (1, .13)], cone_rond(.72, .30, bout=.22), .05, calage=(60, 32), recul=.1)
        for k, y in enumerate((2.2, 5.0, 7.4)):         # carénages des volets
            fuseau([(9.6, 0, -.24, -.26), (9.75, .06, -.16, -.34), (10.4, .07, -.12, -.38), (11.2, .04, -.05, -.22), (11.35, 0, -.08, -.1)], g * y, f'volet{k}{g}', 'uni', 4.36, 2.0, 8, (1, 2), miroir=False)
        # Virures d'étrave, contre les embruns.
        P = [(s, g * (F.flanc(s, z) - .02), z) for s, z in ((.75, 1.98), (1.6, 1.66), (2.6, 1.46), (3.8, 1.34), (5.0, 1.27))]
        nappe(np.array([P, [(s + .02, y + g * .13, z - .07) for s, y, z in P]]), np.array([[(p[0], k) for p in P] for k in (0, .15)]), f'virure{g}', 'rouge', (0, 0, 1), (1, 1))
        nappe(np.array([P, [(s + .02, y + g * .13, z - .07) for s, y, z in P]]) - (0, 0, .012), np.array([[(p[0], k) for p in P] for k in (0, .15)]), f'virureb{g}', 'rouge', (0, 0, -1), (1, 1))
    n0 = len(NAPPES)
    for g, p in ((1, 1), (-1, 2)):
        roue(9.1, g * 2.62, .54, .34, 'roue', p)
        tube((9.1, g * 2.62, .54), (9.1, g * 2.3, .58), .07, .08, 'essieu', 'acier', n=8, piece=p)
        tube((9.1, g * 2.33, .50), (9.14, g * 2.22, 1.35), .075, .075, 'tige', 'chrome', n=10, piece=p)
        tube((9.13, g * 2.24, 1.2), (9.3, g * 1.28, 3.25), .11, .12, 'fut', 'train', n=12, piece=p)
        tube((9.13, g * 2.25, 1.12), (9.45, g * 1.24, 1.72), .07, .08, 'bras', 'train', n=8, piece=p)
        tube((9.13, g * 2.25, 1.25), (9.75, g * 1.24, 2.7), .045, .045, 'contrefiche', 'train', n=8, piece=p)
        dalle([(9.02, g * 1.318, 1.66), (9.74, g * 1.316, 1.66), (9.74, g * 1.292, 3.36), (9.02, g * 1.296, 3.36)], .012, 'puits', 'noir', piece=p + 3)
        roue(1.72, g * .17, .30, .17, 'roue-avant', 3)
        dalle([(1.35, g * .33, 1.10), (2.55, g * .33, .95), (2.55, g * .40, .50), (1.5, g * .40, .58)], .025, 'trappe-avant', 'rouge', piece=3)
    tube((1.72, -.17, .30), (1.72, .17, .30), .04, .04, 'essieu-avant', 'acier', n=8, piece=3)
    tube((1.72, 0, .27), (1.72, 0, .75), .05, .05, 'tige-avant', 'chrome', n=10, piece=3)
    tube((1.72, 0, .62), (1.74, 0, 1.2), .08, .09, 'fut-avant', 'train', n=12, piece=3)
    tube((1.72, 0, .68), (2.4, 0, 1.0), .035, .035, 'contrefiche-avant', 'train', n=6, piece=3)
    for n in NAPPES[n0:]:
        n.piece += 2
    # Antennes, feu, sondes.
    for i, (s, h, c) in enumerate(((3.7, .26, .26), (13.3, .42, .28))):
        lame(s, 0, 3.86, h, c, f'lame{i}', 'blanc')
    tube((18.4, 0, 8.95), (18.4, 0, 9.12), .07, .04, 'feu', 'feu', n=8, pas=(0, 0))
    for g in (1, -1):
        y = F.flanc(.9, 2.5)
        tube((.9, g * (y - .03), 2.5), (.88, g * (y + .14), 2.5), .018, .014, 'sonde', 'metal', n=6, pas=(0, 0))
        tube((.88, g * (y + .14), 2.5), (.66, g * (y + .14), 2.5), .014, .010, 'pitot', 'metal', n=6, pas=(0, 0))
    c = JAUNE_

    def aile_(dessus):
        def decor(t, s, a, z, k, l):
            x = a + .16 * (k - .5) * l
            for u, v, col in ((8.35, 8.85, ROUGE_), (8.85, 9.2, BLANC_), (9.2, 9.7, ROUGE_)):
                t.pose(np.maximum(u - x, x - v), col)
            t.pose(12.55 - a, ROUGE_)
            rond(t, np.hypot(a - 11.2, (k - .42) * l), .48)
        return peindre_voilure(C_AILE, dessus, c * (1 if dessus else .98), 171 + dessus, (1.4, 5.0, 8.1, 12.9), .74, (.13, .40, .60), (2.8, 4.2, 6.0, 7.2, 10.2, 11.9),
                               ((3.6, .35),), None, decor)

    def nacelle(t, d, y, z):
        protection_civile(t, d - 3.0, z - .10, .40, np.abs(y) > .2)
        for x, h, a in ((.9, .22, .4), (1.5, -.22, .5), (2.2, .32, .3), (1.9, .05, .25), (4.3, .1, .4)):
            t.trait(boite(d, z, x, x + a, h - .1, h + .1, .03), force=.7, l=.009)
        t.pose(np.where(d < .75, np.hypot((d - .28) * .6, (z + .32) * 1.0) - .13, 9.0), NOIR_)
        t.pose(np.where(np.sin(d * 2 * math.pi / .09) > -.2, boite(d, z, 1.0, 1.5, -.50, -.36, .02), 9.0), NOIR_, .8)

    def flotteur(q, flou):
        t = Toile(len(q), c, flou)
        t.pose(q[:, 2] - 3.02 - .02 * (q[:, 0] - 9), ROUGE_)
        toles(t, q[:, 0], q[:, 2], [8.1, 9.0, 9.8], [], 175)
        patine(t, q, 177)
        return t.c

    def queue(t, s, y, z, k, l):
        g = y >= 0
        livree_canadair(t, s, y, z, g)
        inscription(t, '34', .44, s, z, 17.72, 7.35, g, NOIR_, centre=True)
        inscription(t, 'CANADAIR CL-415', .085, s, z, 18.36, 4.22, g, NOIR_)
    r = ROUGE_
    return ({**peintres_communs(181, (176, 180, 182)), 'fuselage': peindre_fuselage_canadair, 'aile-dessus': aile_(True), 'aile-dessous': aile_(False),
             'derive': peindre_derive(C_DERIVE, c, 183, .66, 4.05, (4.9, 6.4, 7.6, 8.5), queue, None, (5.3, 6.9)),
             'plan-dessus': peindre_voilure(C_PLAN, True, r, 185, (.4, 5.2), .62, (.14, .42), (1.7, 3.2, 4.5)), 'plan-dessous': peindre_voilure(C_PLAN, False, r, 187, (.4, 5.2), .62, (.14, .42), (1.7, 3.2, 4.5)),
             'aux': peindre_uni(r, 189), 'nacelle': peindre_fuseau(c, 191, (.55, 1.3, 2.3, 3.7, 5.0), nacelle, (4.6, 2.0)), 'flotteur': flotteur, 'raccord': peindre_uni(c, 193), 'uni': peindre_uni(c, 195),
             'rouge': peindre_uni(r, 197), 'blanc': peindre_uni(BLANC_, 199), 'tuyere': peindre_uni(np.array((74, 68, 62)) / 255, 201, 2.5), 'cone': peindre_uni(np.array((190, 192, 190)) / 255, 203),
             'metal': peindre_uni(METAL * .9, 205, 2.0), 'feu': peindre_uni(np.array((186, 30, 26)) / 255, 207, .5), 'pale': peindre_pale_avion(NOIR_, BLANC_ * .8, ((.955, 2.0),), blindage=.55)},
            rotors, [(TRAIN, 0, 0, (9.3, 1.25, 3.2)), (TRAIN, 0, 0, (9.3, -1.25, 3.2)), (TRAIN, 1, 0, (1.74, 0.0, 1.15)),
                     (TRAIN, 0, 0, (9.3, 1.28, 3.3)), (TRAIN, 0, 0, (9.3, -1.28, 3.3))], (9.17, 2.5))


# ---------------------------------------------------------------------------
# Dash 8 Q400-MR : réservoir de largage sous le ventre, empennage en T, train long dans les nacelles.

D_SOL = 0.80                # le profil relevé est donné du bas de la cellule
D_FUS = Fuselage([(s, w, h + D_SOL, b + D_SOL) for s, w, h, b in (
    (0.00, 0.00, 0.50, 0.50), (0.06, 0.17, 0.67, 0.38), (0.25, 0.35, 0.86, 0.30), (0.50, 0.50, 1.04, 0.26), (1.00, 0.74, 1.38, 0.22), (1.65, 0.96, 1.76, 0.20), (2.10, 1.07, 2.02, 0.20),
    (2.60, 1.16, 2.30, 0.20), (3.20, 1.25, 2.50, 0.20), (4.50, 1.33, 2.68, 0.20), (5.60, 1.345, 2.74, 0.20), (7.00, 1.345, 2.76, 0.20), (14.0, 1.345, 2.76, 0.20), (20.0, 1.345, 2.76, 0.23),
    (22.0, 1.33, 2.76, 0.36), (24.0, 1.24, 2.76, 0.64), (26.0, 1.04, 2.76, 1.06), (28.0, 0.74, 2.78, 1.50), (29.8, 0.44, 2.84, 1.92), (31.0, 0.22, 2.90, 2.30), (31.45, 0.12, 2.90, 2.52), (31.47, 0.0, 2.80, 2.62))])
D_AILE = Surface([(0, 13.95, 17.0, 2.86 + D_SOL, .16), (4.4, 13.95, 17.0, 2.90 + D_SOL, .165), (14.21, 14.75, 16.2, 3.28 + D_SOL, .125)])
D_DERIVE = Surface([(z + D_SOL, a, b, 0, e) for z, a, b, e in ((2.72, 22.2, 30.9, .02), (3.0, 22.9, 31.02, .028), (3.3, 24.2, 31.12, .035), (3.6, 25.7, 31.24, .045), (3.9, 27.0, 31.35, .058), (4.15, 27.75, 31.44, .07), (4.45, 28.05, 31.55, .085),
                                                              (4.75, 28.25, 31.66, .095), (6.0, 29.02, 32.12, .10), (7.1, 29.7, 32.5, .10))], lisse=True)
D_PLAN = Surface([(0, 29.75, 32.35, 7.33 + D_SOL, .11), (4.63, 30.35, 32.0, 7.33 + D_SOL, .10)])
D_MOTEUR = (11.45, 4.4, 2.42 + D_SOL)
D_BANDE = np.array([(0.8, .06), (1.18, .32), (2.3, .98), (3.36, 1.46), (4.6, 1.79), (5.7, 1.86), (6.9, 1.79), (8.55, 1.63), (10.2, 1.44), (11.5, 1.27), (13.75, 1.19), (17.5, 1.19), (19.4, 1.38), (21.3, 1.67),
                    (23.0, 1.93), (24.6, 2.08), (26.0, 2.06), (27.9, 2.03), (28.9, 2.15), (29.8, 2.52), (30.8, 3.16), (31.6, 3.8)]) + (0, D_SOL)
GRIS_NOIR = np.array((52, 54, 58)) / 255
ROUGE_D = np.array((186, 24, 36)) / 255


D_DISTANCE = ligne(D_BANDE)


def bandes_dash8(t, s, z):
    """Trois bandes, rouge, noire et rouge, du nez à la dérive ; ventre rouge à l'avant et sous la queue."""
    d = D_DISTANCE(s, z)
    zg = z - D_SOL
    # Ventre rouge à l'avant, échancré derrière pour l'inscription.
    b = np.maximum(d + .24, .55 - np.where(s < 7.75, np.hypot((7.75 - s) * .75, zg - .62), zg - .62))
    t.pose(np.where(s < 11.0, b, 9.0), ROUGE_D)
    t.pose(np.where(s > 24.4, np.maximum(d + .24, np.interp(s, [24.4, 25.4, 26.3, 27.2, 32], [1.75, 1.70, 1.52, 1.0, .5]) - zg), 9.0), ROUGE_D)
    for k, l, col in ((.31, .075, ROUGE_D), (0.0, .085, NOIR_), (-.31, .075, ROUGE_D)):
        t.pose(np.abs(d - k) - l, col)


def peindre_fuselage_dash8(q, flou):
    s, y, z = q.T
    g, ay, zg = y >= 0, np.abs(y), z - D_SOL
    t = Toile(len(q), BLANC_, flou)
    toles(t, s, zg * 1.5, [1.5, 4.2, 5.6, 7.4, 9.2, 11.0, 12.8, 14.6, 16.4, 18.2, 20.0, 21.7, 23.1, 25.0, 26.8, 28.6, 30.2], [.9, 1.9, 3.0, 3.9], 211, .35, .012)
    patine(t, q, 213, force=.8)
    bandes_dash8(t, s, z)
    t.pose(30.95 - s + .3 * (zg - 2.6), ROUGE_D)
    t.trait(s - 1.05 - .1 * zg, force=.6, l=.01)
    for x in range(10):
        s_ = 6.07 + .527 * x
        d = boite(s, zg, s_ - .12, s_ + .12, 1.57, 1.95, .10)
        t.pose(d - .035, BLANC_ * .92); vitre(t, d, q, 221, cadre=.015, joint=GRIS_NOIR)
    for x in range(5):
        s_ = 19.5 + .512 * x
        d = boite(s, zg, s_ - .12, s_ + .12, 1.57, 1.95, .10)
        t.pose(d - .035, BLANC_ * .92); vitre(t, d, q, 223, cadre=.015, joint=GRIS_NOIR)
    for x0, x1, z0, z1, ou in ((4.5, 5.26, .65, 2.38, g), (4.55, 5.2, .9, 2.3, ~g), (21.9, 22.6, 1.05, 2.6, True), (23.4, 24.8, 1.06, 2.5, g)):
        d = np.where(ou, boite(s, zg, x0, x1, z0, z1, .12), 9.0)
        t.trait(d, GRIS_NOIR, force=.75, l=.014); t.trait(d - .05, np.array((150, 152, 154)) / 255, force=.5, l=.016)
    d = np.hypot(s - 23.02, zg - 1.93)
    t.pose(d - .34, BLANC_); rond(t, d, .28)
    protection_civile(t, s - 3.92, zg - 2.2, .19)
    inscription(t, 'SECURITE  CIVILE', .30, s, z, 5.93, 2.26 + D_SOL, g, GRIS_NOIR)
    inscription(t, 'Q400-MR', .25, s, z, 7.95, .60 + D_SOL, g, NOIR_)
    for x in (1.75, 2.0):
        t.pose(np.hypot(s - x, zg - 1.28) - .035, NOIR_)
    k = np.clip(bruit(np.stack([s * 4.0, z * .3, ay * .1], 1), 225), 0, 1) ** 2 * (zg < 2.2)
    t.eclat(-.05 * k)
    t.trait(np.where(zg < .4, boite(s, y, 2.55, 4.1, -.33, .33), 9.0), force=.8, l=.012)
    # Vitrages.
    av = (s > 1.6) & (s < 2.75)
    V = [np.where(av, poly(ay, zg, P), 9.0) for P in ([(.03, 1.84), (.66, 1.80), (.56, 2.19), (.03, 2.24)],)]
    V += [np.where(s > 1.9, poly(s, zg, P), 9.0) for P in ([(2.02, 1.80), (2.58, 1.80), (2.80, 2.18), (2.56, 2.18)], [(2.68, 1.80), (3.34, 1.82), (3.36, 2.18), (2.90, 2.19)])]
    vitre(t, np.minimum.reduce(V), q, 231, cadre=.035, joint=GRIS_NOIR)
    return t.c


def dash8():
    s0, ym, zm = D_MOTEUR
    F, Z = D_FUS, D_SOL
    F.tendre([np.linspace(0, 1, 9) ** 2 * 1.0, np.linspace(1.35, 3.2, 8), [3.8, 4.5, 5.6, 7.0, 10.0, 13.0, 16.0, 18.5], np.linspace(20, 31, 12), [31.45, 31.47]])
    # Réservoir de largage.
    fuseau([(9.1, 0, .6, .4), (9.2, .55, .86, .22), (9.6, 1.05, 1.02, .06), (10.3, 1.33, 1.12, -.04), (11.5, 1.45, 1.18, -.08), (15.0, 1.45, 1.18, -.08), (18.4, 1.45, 1.18, -.08), (19.4, 1.33, 1.1, .0), (20.1, 1.02, .98, .12),
            (20.6, .5, .8, .28), (20.7, 0, .6, .42)], 0.0, 'reservoir', 'reservoir', Z, 2.9, 30, miroir=False)
    fuseau([(10.8, 0, 2.76, 2.7), (11.2, .55, 2.88, 2.5), (12.2, .98, 3.08, 2.4), (13.6, 1.14, 3.20, 2.35), (15.5, 1.16, 3.22, 2.35), (17.6, 1.14, 3.20, 2.35), (19.4, .98, 3.12, 2.4), (21.4, .6, 2.98, 2.5), (23.2, 0, 2.86, 2.7)],
           0.0, 'raccord', 'raccord', Z, 2.7, 24, miroir=False)
    aile(D_AILE, [.8, 1.6, 2.8, 4.0, 5.0, 7.0, 9.0, 11.0, 12.8], 'aile', 'aile', 15, .015, arrondi=.35, bout='rouge')
    derive(D_DERIVE, [z + Z for z in (2.75, 3.0, 3.3, 3.6, 3.9, 4.15, 4.45, 4.75, 5.5, 6.3, 7.1)])
    aile(D_PLAN, [.1, 1.3, 2.7, 3.9], 'plan', 'plan', 13, 0.0, arrondi=.25, bout='uni')
    fuseau([(29.15, 0, .02, -.02), (29.2, .10, .11, -.12), (29.5, .20, .21, -.23), (30.1, .27, .26, -.30), (31.2, .28, .26, -.31), (32.2, .22, .24, -.30), (32.83, .15, .22, -.28), (32.84, 0, -.02, -.04)],
           0.0, 'bulbe', 'uni', 7.33 + Z, 2.4, 18, miroir=False)
    fuseau([(s0 + d, w, h, b) for d, w, h, b in ((.22, .36, .36, -.38), (.30, .42, .44, -.46), (.8, .47, .50, -.56), (1.8, .51, .50, -.80), (3.0, .53, .52, -.86), (4.8, .53, .54, -.86), (6.2, .48, .50, -.80), (7.1, .36, .40, -.62), (7.7, .20, .12, -.40), (8.05, .06, -.10, -.24),
                                                (8.1, 0, -.16, -.18))], ym, 'nacelle', 'nacelle', zm, 2.5, 24, centre=(s0, ym, zm))
    fuseau([(s0 + d, w, h, b) for d, w, h, b in ((1.5, .30, -.50, -.86), (.6, .30, -.50, -.84), (.44, .27, -.52, -.81), (.40, .24, -.55, -.78), (.46, .22, -.57, -.76))], ym, 'levre', 'levre', zm, 2.6, 16, (2, 2))
    fuseau([(s0 + d, w, h, b) for d, w, h, b in ((.46, .22, -.57, -.76), (.8, .2, -.58, -.75), (.81, 0, -.66, -.67))], ym, 'conduit', 'noir', zm, 2.6, 16, (1, 2))
    inverser(2)
    fuseau([(s0 + d, w, h, b) for d, w, h, b in ((3.4, 0, -.2, -.22), (3.55, .10, -.08, -.34), (4.3, .13, -.05, -.37), (4.5, .13, -.05, -.37), (4.5, .10, -.08, -.34), (4.1, .10, -.09, -.33), (4.1, 0, -.21, -.22))],
           ym + .50, 'tuyere', 'tuyere', zm, 2.0, 12, (2, 2))
    rotors = []
    for g in (1, -1):
        rotors.append((s0, g * ym, zm))
        helice(len(rotors), (s0, g * ym, zm), 2.055, 6, 1, [(.19, .10), (.3, .15), (.5, .19), (.7, .19), (.88, .15), (.96, .11), (1, .08)], cone_rond(.86, .37), .12)
        for k, y in enumerate((2.6, 6.6, 8.8, 11.0)):
            zz = float(D_AILE.en(np.array([y]))[2][0])
            fuseau([(15.6, 0, -.20, -.22), (15.75, .05, -.12, -.30), (16.4, .06, -.08, -.32), (17.1, .035, -.03, -.17), (17.25, 0, -.05, -.07)], g * y, f'volet{k}{g}', 'uni', zz, 2.0, 8, (1, 2), miroir=False)
    n0 = len(NAPPES)
    for g, p in ((1, 1), (-1, 2)):
        jambe_de_train(p, 15.95, g * ym, .50, .32, 2.75, 'principal', .26, 0.0, -1.3)
        for h in (1, -1):
            dalle([(14.3, g * ym + h * .36, 2.40), (17.2, g * ym + h * .36, 2.46), (17.2, g * ym + h * .50, 2.02), (14.4, g * ym + h * .50, 1.96)], .025, f'trappe{h}', 'uni', piece=p)
        logement(p + 3, 14.3, 17.2, g * ym, .34, zm - .868, 'principal')
    jambe_de_train(3, 3.05, 0.0, .33, .19, 1.35, 'avant', .19, 0.0, .8)
    for h in (1, -1):
        dalle([(2.6, h * .34, 1.03), (3.9, h * .34, 1.01), (3.9, h * .44, .62), (2.7, h * .44, .66)], .02, f'trappe-avant{h}', 'uni', piece=3)
    F.ouvrir(6, 2.6, 4.0, 0.0, .32, 'avant')
    for n in NAPPES[n0:]:
        n.piece += 2
    for i, (s, h) in enumerate(((9.7, .34), (6.4, .10), (24.6, .30))):
        lame(s, 0, F.haut(s), h, .30, f'lame{i}', 'blanc')
    for i, (s, h) in enumerate(((2.35, .30), (6.6, .26))):
        lame(s, 0, F.bas(s), h, .20, f'lame-v{i}', 'blanc', bas=True)
    tube((31.0, 0, 7.58 + Z), (31.0, 0, 7.70 + Z), .07, .04, 'feu', 'feu', n=8, pas=(0, 0))
    c = BLANC_

    def aile_(dessus):
        def decor(t, s, a, z, k, l):
            t.pose(13.1 - a, ROUGE_D)
            rond(t, np.hypot(a - 11.6, (k - .45) * l), .34)
        return peindre_voilure(D_AILE, dessus, c * (.97 if dessus else 1.0), 241 + dessus, (1.6, 7.9, 10.6, 13.6), .74, (.16, .42, .62), (2.8, 5.6, 7.0, 8.4, 9.8, 11.2, 12.6), ((4.9, .25),), NOIR_, decor)

    def nacelle(t, d, y, z):
        s = d + s0
        zg = z + zm - D_SOL
        h = np.interp(s, [11.6, 12.4, 13.75, 15.6, 17.5, 18.6], [2.88, 2.68, 2.50, 2.55, 2.73, 2.92])
        ou = np.where((np.abs(y) > .06) & (s < 18.6), 0.0, 9.0)
        t.pose(np.abs(zg - h) - .07 + ou, NOIR_); t.pose(np.abs(zg - h + .25) - .045 + ou, ROUGE_D)
        for x, a in ((1.4, .5), (2.4, .6), (3.6, .5)):
            t.trait(boite(d, z, x, x + a, -.42, -.18, .03), force=.55, l=.009)

    def reservoir(q, flou):
        s, y, z = q.T
        zg = z - D_SOL
        t = Toile(len(q), c, flou)
        toles(t, s, zg, [10.2, 11.9, 13.6, 15.3, 17.0, 18.7], [.5], 243, .6, .016)
        patine(t, q, 245, (.5, 2, 2), 1.3)
        for k, l, col in ((0.0, .085, NOIR_), (-.31, .075, ROUGE_D)):
            t.pose(np.where(np.abs(y) > .9, np.abs(z - np.interp(s, *D_BANDE.T) - k) - l, 9.0), col)
        for x0, x1 in ((12.0, 14.9), (15.1, 18.0)):         # portes du largage
            t.trait(np.where(zg < .3, boite(s, np.abs(y), x0, x1, .05, .62), 9.0), NOIR_, force=.85, l=.016)
        k = np.clip((.5 - zg) / .5, 0, 1) * np.clip((s - 14) / 5, 0, 1)
        t.eclat(-.18 * k * (.6 + .6 * bruit(q * np.array((.5, 6, 3)), 247)))
        t.pose(np.where(np.abs(y) > 1.0, boite(s, zg, 11.42, 11.5, -.1, .5), 9.0), JAUNE)
        for x in (10.75, 11.75):
            inscription(t, 'DANGER', .09, s, z, x, .2 + D_SOL, y > 0, JAUNE, ou=np.abs(y) > 1.0)
        return t.c

    def queue(t, s, y, z, k, l):
        zg, g = z - D_SOL, y >= 0
        bandes_dash8(t, s, z)
        a = np.interp(s, [28.9, 29.4, 30.2, 31.2, 32.6], [5.95, 6.12, 6.42, 6.66, 6.80])
        t.pose(np.where(zg > 4.9, a - zg, 9.0), ROUGE_D)
        t.pose(np.where(zg > 4.9, np.abs(zg - a + .32) - .15, 9.0), GRIS_NOIR)
        t.pose(np.where(zg > 4.65, (k - .075) * l, 9.0), GRIS_NOIR)
        inscription(t, '73', 1.10, s, z, 30.25, 4.03 + D_SOL, g, GRIS_NOIR, centre=True)
        inscription(t, 'F-ZBMC', .25, s, z, 26.2, 3.05 + D_SOL, g, GRIS_NOIR)
    u = lambda col, gr, f=.8: peindre_uni(col, gr, f)
    plan = lambda d, gr: peindre_voilure(D_PLAN, d, c, gr, (.3, 4.4), .66, (.15, .42), (1.3, 2.6, 3.6), degivrage=NOIR_)
    return ({**peintres_communs(251, (196, 199, 200)), 'fuselage': peindre_fuselage_dash8, 'reservoir': reservoir, 'aile-dessus': aile_(True), 'aile-dessous': aile_(False),
             'derive': peindre_derive(D_DERIVE, c, 253, .72, 3.6, (4.9, 5.9), queue, None, ()), 'plan-dessus': plan(True, 255), 'plan-dessous': plan(False, 257),
             'nacelle': peindre_fuseau(c, 259, (.7, 2.2, 4.6, 6.3), nacelle, (4.4, 3.0)), 'raccord': u(c, 261), 'uni': u(c * .99, 263), 'blanc': u(c, 265), 'rouge': u(ROUGE_D, 267), 'levre': u(METAL, 269),
             'tuyere': u(np.array((84, 78, 72)) / 255, 271, 2.5), 'cone': u(NOIR_ * 1.1, 273), 'metal': u(METAL * .9, 275), 'feu': u(np.array((186, 30, 26)) / 255, 277),
             'pale': peindre_pale_avion(NOIR_ * 1.1, np.array((226, 196, 40)) / 255, ((.93, 2.0),))},
            rotors, [(TRAIN, 1, 0, (15.95, ym, 2.7)), (TRAIN, 1, 0, (15.95, -ym, 2.7)), (TRAIN, 1, 0, (3.05, 0.0, 1.3)),
                     (TRAIN, 1, 0, (14.3, ym, zm - .868)), (TRAIN, 1, 0, (14.3, -ym, zm - .868)), (TRAIN, 1, 0, (2.6, 0.0, Z + .195))], (15.4, 1.48 + Z))

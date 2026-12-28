# Peintures du porte-avions Charles de Gaulle (E-01) : importé par charles_de_gaulle.py. Ne se lance pas seul.
#
# Marques du pont relevées sur une vue zénithale (approchées, à vérifier). Repère de navires.py ; q = position sur le pont et
# les flancs, (abscisse sur le pan, hauteur, 1000 × pan + longueur) sur les volumes.
import math
import numpy as np

from coques import *

GRAINE = 1700
BLANC_PONT = np.array((206, 207, 202)) / 255
ROUGE_PONT = np.array((168, 44, 40)) / 255
JAUNE_PONT = np.array((206, 160, 44)) / 255

# ---------------------------------------------------------------------------
# Pont d'envol.

# Piste oblique : origine sur son axe, au seuil de l'avant ; `s` vers l'avant, `w` vers bâbord.
PISTE = (55.6, 19.5)
COS, SIN = math.cos(math.atan(.1495)), math.sin(math.atan(.1495))
BRINS = (-115.4, -127.5, -140.1)
CATAPULTES = [((30.8, 5.7), (120.0, 6.3)), ((-34.0, 17.3), (53.0, 24.2))]
DEFLECTEURS = [(12.6, 18.0, 1.5, 9.0), (-52.4, -47.4, 12.5, 19.8)]
SECURITE = [(120, 12.9), (81.5, 7.4), (18.3, -1.5), (0, -5.1), (-20.7, -8.8), (-53, -12.5), (-104.6, -20)]
# Ascenseurs : cadre hachuré (x0, x1, y du bord intérieur), plate-forme (x0, x1, y).
CADRES = [((-12.5, 9.8, -14.8), (-10.2, 7.4, -16.9)), ((-77.9, -53.4, -15.1), (-76.0, -57.4, -17.2))]
COULOIR = [(83.9, -13.5), (79.5, -9.6), (74.0, -8.6), (68.0, -10.8), (63.4, -15.2), (61.4, -20.4)]    # voie des tracteurs devant l'îlot


def piste(x, y):
    u, v = x - PISTE[0], y - PISTE[1]
    return u * COS + v * SIN, v * COS - u * SIN


def le_long(x, y, P):
    """Distance à une ligne brisée, et abscisse sur elle."""
    d, s, l0 = np.full(x.shape, 1e9), np.zeros(x.shape), 0.0
    for (ax, ay), (bx, by) in zip(P, P[1:]):
        l = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / l, (by - ay) / l
        t = np.clip((x - ax) * ux + (y - ay) * uy, 0, l)
        e = np.hypot(x - ax - ux * t, y - ay - uy * t)
        s = np.where(e < d, l0 + t, s)
        d = np.minimum(d, e)
        l0 += l
    return d, s


def hachurer(t, d, x, y, a=JAUNE_PONT, b=NOIR * 1.3, pas=1.1, force=.92, part=.1):
    t.pose(d, a, force)
    t.pose(np.where(np.sin((x + y) * 2 * math.pi / pas / 1.414) > part, d, 9.0), b, force)


def damier(t, d, s, a=BLANC_PONT, b=ROUGE_PONT, pas=1.5, force=.9):
    """Ligne de segments alternés, le long de l'abscisse `s`."""
    t.pose(d, a, force)
    t.pose(np.where((s % pas) < pas / 2, d, 9.0), b, force)


def fond_du_pont(q, flou):
    x, y, _ = q.T
    s, w = piste(x, y)
    t = Toile(len(q), np.array((86, 85, 85)) / 255, flou)
    # Revêtement usé en brun, repris par plaques plus bleues ; la piste, refaite d'un tenant.
    n = bruit(q * .05, GRAINE) + .5 * bruit(q * .15, GRAINE + 1)
    t.c += (np.array((108, 101, 95), np.float32) / 255 - t.c) * np.clip(n * .85 + .2, 0, .75)[:, None].astype(np.float32)
    t.pose(np.maximum(np.abs(w) - 11.2, s), np.array((80, 86, 92)) / 255, .5)
    t.pose(np.maximum(np.maximum(np.abs(w) - 11.2, s + 49.0), -128 - x), np.array((66, 71, 78)) / 255, .55)
    t.pose(poly(x, y, [(16, 1.4), (11, 9.5), (-14, 5), (-20, -8.5), (-6, -6.5), (16, -2.5)]), np.array((112, 112, 110)) / 255, .4)
    for a, b, c, d in ((84, 101, -9, -2), (24, 37, 9, 15), (62, 74, 1, 12), (-33, -21, -21, -12), (-70, -58, -9, -1), (-103, -94, -22, -14),
                       (36, 44, 22, 31), (106, 118, -8, -1), (-49, -42, -10, -2), (-120, -110, -12, -4), (-14, -5, -11, -5)):
        t.pose(boite(x, y, a, b, c, d, .1), np.array((98, 105, 112)) / 255, .38)
    h = np.sin((np.floor(x / 6.0) * 7.1 + np.floor(y / 2.5) * 3.7) * 127.1) * 43758.5453
    t.eclat((h - np.floor(h) - .5) * .045)
    t.trait((x / 6.0 - np.round(x / 6.0)) * 6.0, l=.02, force=.2, couleur=NOIR)
    t.trait((y / 2.5 - np.round(y / 2.5)) * 2.5, l=.02, force=.16, couleur=NOIR)
    t.eclat(.05 * bruit(q * .7, GRAINE + 2) + .045 * bruit(q * 6.0, GRAINE + 3))
    # Points de saisine.
    for a in (0, .5):
        t.pose(np.hypot((x / 3.0 + a - np.round(x / 3.0 + a)) * 3.0, (y / 2.5 + a - np.round(y / 2.5 + a)) * 2.5) - .1, NOIR, .6)
    # Gomme des appontages, suie des catapultages.
    p = np.stack([s * .05, w * 1.3, 0 * s], 1)
    k = np.exp(-(((s + 122) / 34) ** 2 + (w / 4.6) ** 2)) * np.clip(.62 + bruit(p, GRAINE + 4), 0, 1)
    for (ax, ay), _ in CATAPULTES:
        k = k + .8 * np.exp(-(((x - ax + 6) / 13) ** 2 + ((y - ay) / 3.2) ** 2)) * np.clip(.6 + bruit(q * np.array((.2, 1.1, 0)), GRAINE + 5), 0, 1)
    for a, b, l in ((108, -7, 7), (92, -6, 6), (30, -8, 9), (58, -6, 6), (-34, -17, 9), (-88, -14, 9)):     # points fixes des réacteurs
        k = k + .7 * np.exp(-(((x - a) / l) ** 2 + ((y - b) / 2.6) ** 2)) * np.clip(.35 + 1.2 * bruit(q * np.array((.3, .8, 0)), GRAINE + 9), 0, 1)
    t.eclat(-.34 * np.clip(k, 0, 1))
    # Coulures d'huile et de kérosène aux places.
    t.eclat(-.3 * np.clip(bruit(q * .38, GRAINE + 6) + .5 * bruit(q * 1.4, GRAINE + 15) - .45, 0, 1) * (np.abs(w) > 11))
    return t


def peindre_pont(q, flou):
    x, y, _ = q.T
    s, w = piste(x, y)
    t = fond_du_pont(q, flou)
    B = BLANC_PONT
    # Catapultes : piste sombre, fente et ses lèvres claires, trappes de visite.
    for (ax, ay), (bx, by) in CATAPULTES:
        l = math.hypot(bx - ax, by - ay)
        a, b = ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l, ((y - ay) * (bx - ax) - (x - ax) * (by - ay)) / l
        d = boite(a, b, 0, l, -1.05, 1.05)
        t.pose(d, np.array((58, 57, 57)) / 255, .75)
        t.trait(np.where((a > 0) & (a < l), np.abs(b) - 1.05, 9.0), NOIR, l=.04, force=.6)
        t.trait(np.where((a > 1) & (a < l), (a / 3.6 - np.round(a / 3.6)) * 3.6, 9.0), NOIR, l=.02, force=.45, ou=np.abs(b) < 1.05)
        t.pose(boite(a, b, .5, l - .3, -.2, .2), METAL * .72, .7)
        t.pose(boite(a, b, .5, l - .3, -.055, .055), NOIR * .8)
        for c in (0, l):
            t.pose(boite(a, b, c - .5, c + .5, -1.3, 1.3), NOIR * 1.4, .7)
    # Piste : bords doubles et leurs repères, seuil, axe interrompu, deux triangles hachurés.
    dans = np.maximum(s, np.where(x < -128.6, 9.0, -9.0))
    usure = .95 - .4 * np.clip(np.exp(-((s + 122) / 30) ** 2) * (.9 + bruit(q * np.array((.12, .9, 0)), GRAINE + 10)), 0, 1)
    for e in (-1, 1):
        for a in (10.05, 8.35):
            t.pose(np.maximum(np.abs(e * w - a) - .24, dans), B, usure)
        for c in (-25.1, -45.1, -92.1, -114.9, -137.1, -157.3):
            if c < -26 or e > 0:
                t.pose(boite(s, e * w, c - .8, c + .8, 8.35, 10.05), B, .92)
        T = poly(s, e * w, [(-9.7, 1.3), (-47.5, 1.3), (-47.5, 9.2)])
        t.pose(np.where((((s + 47.5) % 2.3) < .95) | (s > -22), T, 9.0), B, .9)
        t.pose(np.abs(T + .2) - .22, B, .92)
    t.pose(boite(s, w, -1.6, 0, -10.29, 10.29), B, .95)
    t.pose(boite(s, w, -49.6, -47.5, -10.29, 10.29), B, .95)
    t.pose(np.maximum(np.abs(w) - .24, np.maximum(s + 49, dans)), B, usure * np.where((s % 16.0) < 13.6, 1, 0))
    t.pose(boite(s, w, -47.0, -1.0, -.24, .24), B, .92)
    for a in (-155.0, -161.0, -7.0):                        # repères en travers de l'axe
        t.pose(boite(s, w, a - .16, a + .16, -1.9, 1.9), B, .85)
    # Brins d'arrêt : rainure et poulies.
    for c in BRINS:
        t.pose(boite(s, w, c - .2, c + .2, -11.0, 11.0), NOIR * 1.6, .55)
        for e in (-11.2, 11.2):
            t.pose(boite(s, w, c - .7, c + .7, e - .6, e + .6, .1), METAL * .6, .8)
            t.trait(boite(s, w, c - .7, c + .7, e - .6, e + .6, .1), JAUNE_PONT, l=.06, force=.8)
    # Déflecteurs de jet, abaissés : trois panneaux et leur cadre.
    for x0, x1, y0, y1 in DEFLECTEURS:
        d = boite(x, y, x0, x1, y0, y1)
        damier(t, np.abs(d) - .16, x + y, pas=1.2)
        t.pose(d + .16, np.array((98, 98, 96)) / 255, .85)
        e = (y1 - y0) / 3
        t.trait(np.where(d < -.16, ((y - y0) / e - np.round((y - y0) / e)) * e, 9.0), NOIR, l=.05, force=.8)
        t.trait(np.where(d < -.16, ((x - x0) / .45 - np.round((x - x0) / .45)) * .45, 9.0), NOIR, l=.02, force=.3)
        t.eclat(-.3 * np.clip(-d * 1.5, 0, 1) * np.clip(.5 + bruit(q * .8, GRAINE + 7), 0, 1))
    # Lignes de sécurité.
    d, a = le_long(x, y, SECURITE)
    damier(t, d - .17, a, pas=2.0)
    d, a = le_long(x, y, [(127.0, .2), (18.0, -.5)])
    damier(t, d - .07, a, pas=1.6, force=.8)
    d, a = le_long(x, y, [(127.6, -5.2), (0, -6.2)])
    t.pose(np.where((a % 2.4) < 1.5, d - .1, 9.0), JAUNE_PONT, .85)
    d, _ = le_long(x, y, [(94, 14.4), (58, 9.5)])
    t.pose(d - .09, B, .8)
    d, _ = le_long(x, y, [(-108, -16.5), (-79, -13.2)])
    t.pose(d - .09, B, .7)
    d, _ = le_long(x, y, [(-13.4, -.9), (-51.7, -12.4)])
    t.pose(d - .1, B, .8)
    d, a = le_long(x, y, COULOIR)
    t.pose(np.where((a % 1.5) < .95, d - .13, 9.0), JAUNE_PONT, .85)
    for x0, x1, y0, y1 in ((37.0, 40.3, -3.8, -1.2), (-29.0, -25.4, 20.9, 23.2)):
        hachurer(t, boite(x, y, x0, x1, y0, y1), x, y, B, ROUGE_PONT, .9)
    for x0, x1, y0, y1 in ((49.6, 57.5, -11.9, -8.3), (-45.6, -38.3, -14.3, -11.3)):
        d = boite(x, y, x0, x1, y0, y1)
        hachurer(t, np.abs(d) - .3, x, y)
    # Soutes et trappes à munitions, bouches de carburant.
    for x0, x1, y0, y1 in ((66.0, 69.2, -8.2, -5.2), (-20.0, -17.4, -15.0, -12.6), (88.0, 90.6, 9.6, 12.0), (-90.5, -87.5, -4.8, -2.0)):
        t.trait(boite(x, y, x0, x1, y0, y1, .15), NOIR, l=.05, force=.7)
        t.trait(boite(x, y, x0 + .25, x1 - .25, y0 + .25, y1 - .25, .1), JAUNE_PONT, l=.05, force=.6)
    # Ascenseurs : cadre hachuré, liseré, jeu de la plate-forme.
    for (a0, a1, yc), (p0, p1, yp) in CADRES:
        e, i = boite(x, y, a0, a1, -40.0, yc), boite(x, y, p0, p1, -40.0, yp)
        hachurer(t, np.maximum(e, -i), x, y, part=.45)
        damier(t, np.abs(i + .22) - .1, x + y, pas=1.0)
        t.trait(i, NOIR, l=.07, force=.95)
        t.pose(i + .4, np.array((92, 95, 98)) / 255, .35)
        for v in (yp - 3.2, yp - 7.0):
            t.pose(np.maximum(np.abs(y - v) - .08, i + 1.2), JAUNE_PONT, .6)
    # Lettre du navire, lue de l'arrière.
    ecrire(t, 'G', 5.0, -y, x, -13.6, -126.4, B, force=.9)
    # Bord : liseré usé.
    rouiller(t, np.clip(bruit(q * .9, GRAINE + 8) - .72, 0, 1) * .9)
    return t.c


def peindre_levre(jaune):
    def f(q, flou):
        u, v, y = q.T
        t = Toile(len(q), BLANC_PONT * .97, flou)
        if jaune:
            t.pose(y, JAUNE_PONT)
        p = np.stack([u, v, 0 * u], 1)
        t.eclat(.07 * bruit(p * .8, GRAINE + 11) + .05 * bruit(p * 4.0, GRAINE + 12))
        t.trait((u / 4.0 - np.round(u / 4.0)) * 4.0, l=.02, force=.35)
        t.pose(1.75 - v, GRIS * .85)
        coulures(t, u, -v * 2, GRAINE + 13, 1.2)
        rouiller(t, np.clip(bruit(p * 1.7, GRAINE + 14) - .55, 0, 1) * .9)
        return t.c
    return f


# ---------------------------------------------------------------------------
# Coque.

# Ouvertures des flancs : sorte, x arrière, x avant, bas, haut.
OUVERTURES = {
    BABORD: [('trou', x, x + 2.2, 7.0, 8.7) for x in (-118.4, -115.2, -112.0)]
    + [('trou', a, b, c, d) for a, b, c, d in ((-104, -101.4, 7.2, 8.8), (-92, -88, 6.4, 8.0), (-70, -67.8, 8.8, 10.2), (-49, -45.4, 8.8, 10.6),
                                               (-31, -27.6, 9.4, 11.2), (-13, -10.6, 9.0, 10.4), (3.6, 6.0, 9.0, 10.4), (20.4, 23.6, 9.0, 10.8),
                                               (63.5, 65.9, 7.6, 9.0), (74.0, 76.2, 9.4, 10.8), (84.0, 86.0, 10.0, 11.2))]
    + [('porte', x, x + 1.3, 4.6, 6.7) for x in (-84.0, -20.0, 36.0)] + [('grille', -58.6, -53.0, 9.2, 11.4), ('grille', 33.6, 38.8, 9.4, 11.4)],
    TRIBORD: [('trou', x, x + 2.2, 8.4, 10.0) for x in (-98.4, -95.0, -91.6)]
    + [('trou', a, b, c, d) for a, b, c, d in ((-54.0, -51.2, 7.4, 9.2), (-49.0, -46.2, 7.4, 9.2), (-41.0, -34.4, 9.6, 11.6),
                                               (-31.0, -28.2, 7.4, 9.2), (-24.0, -17.4, 9.6, 11.6), (24.0, 26.6, 9.2, 11.0), (36.4, 39.0, 5.2, 7.0),
                                               (42.4, 45.6, 9.0, 11.2), (48.0, 51.2, 9.0, 11.2), (54.0, 57.2, 9.0, 11.0), (66.4, 68.8, 7.6, 9.0),
                                               (75.0, 77.2, 9.4, 10.8), (85.0, 87.0, 10.0, 11.2))]
    + [('porte', x, x + 1.3, 4.6, 6.7) for x in (20.0, 60.0)] + [('porte', -84.4, -80.6, .9, 4.6), ('trou', -90.6, -86.0, 9.6, 11.8)] + [('grille', -69.0, -63.0, 2.4, 4.0), ('grille', -15.6, -11.8, 6.6, 9.0)],
}


def decor_du_flanc(t, x, y, z, cote):
    # Raidisseurs des encorbellements, au-dessus de la coque.
    k = np.clip((np.abs(y) - 17.2) * 2, 0, 1)
    t.eclat(-.05 * k * (np.abs((x / 2.4) % 1 - .5) < .05))
    for k, a in enumerate(np.arange(-112, 104, 9.7)):       # évacuations et leur coulure
        b, c = a + 3 * math.sin(k * 2.3 + cote), 2.6 + 5.5 * ((k * .37) % 1)
        t.pose(np.hypot(x - b, z - c) - .15, SOMBRE)
        t.eclat(-.22 * np.exp(-((x - b) / .17) ** 2) * np.clip((c - z) * 3, 0, 1) * np.clip(1 - (c - z) / 3.4, 0, 1))
    for s, a, b, c, d in OUVERTURES[cote]:
        ouverture(t, boite(x, z, a, b, c, d, .28 if s == 'trou' else .12), s, x, z)
        if s != 'grille':
            k = (x > a) & (x < b) & (z < c)
            t.eclat(-.17 * k * np.exp(-(c - z) / 2.0) * np.clip(bruit(np.stack([x * 5, z * .3, 0 * x], 1), 7) + .4, 0, 1))
    # Rouille des écubiers et de l'étrave.
    k = np.exp(-((x - 113.8) / 1.1) ** 2) * np.clip((7.0 - z) * 2, 0, 1) * np.clip(.4 + bruit(np.stack([x * 4, z * .35, 0 * x], 1), 17), 0, 1)
    k = k + np.exp(-(y / .4) ** 2) * (x > 112) * np.clip(1 - z / 5, 0, 1) * .7
    rouiller(t, k * .7)
    # Échelles de tirant d'eau, nom à l'arrière.
    for a in (-104.5, 104.6):
        e = (z / .5) % 1
        t.pose(np.maximum(boite(x, z, a, a + .3, .9, 5.0), np.abs(e - .5) * .5 - .12), BLANC, .85)
    inscrire(t, cote, 'CHARLES DE GAULLE', 1.25, x, z, -100.5, 11.1 if cote < 0 else 5.3, BLANC)
    inscrire(t, cote, 'T', 1.1, x, z, 86.5, 3.2, BLANC)
    d = np.hypot(x + 107.5, z - 3.6)                        # repère d'hélice
    t.pose(np.where(np.abs(np.sin(2 * np.arctan2(z - 3.6, x + 107.5))) > .55, d - .55, 9.0), BLANC, .8)


def peindre_tableau(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS, flou)
    toles_soudees(t, y, z, GRAINE + 21, 2.7, 5.2)
    vieillir(t, q, GRAINE + 22)
    coulures(t, y, z, GRAINE + 23, 1.2)
    for s in (-1, 1):
        for a, b, c, d in ((8.6, 13.8, 6.4, 8.9), (4.2, 6.6, 7.0, 8.6), (9.6, 11.0, 10.6, 12.4), (12.0, 13.8, 10.8, 12.2)):
            ouverture(t, boite(s * y, z, a, b, c, d, .3), 'trou', y, z)
        d = np.hypot(s * y - 9.4, z - 3.0)
        t.pose(np.where(np.abs(np.sin(2 * np.arctan2(z - 3.0, s * y - 9.4))) > .55, d - .5, 9.0), BLANC, .8)
    ouverture(t, boite(y, z, -2.6, 2.6, 7.0, 9.8, .3), 'trou', y, z)
    ouverture(t, boite(y, z, -1.4, .2, 3.4, 5.6, .15), 'porte', y, z)
    inscrire_droit(t, 'CHARLES DE GAULLE', .9, -y, z, 11.2, BLANC)
    k = np.clip(1.9 - z, 0, 1.3) / 1.3
    t.c += (VERT_MER.astype(np.float32) * .75 - t.c) * (.4 * k)[:, None].astype(np.float32)
    t.pose(z - .7, NOIR_MER)
    t.pose(z, CARENE)
    return t.c


def peindre_arriere(q, flou):
    """Mur de la poupe, sous le pont."""
    _, y, z = q.T
    t = Toile(len(q), GRIS * .94, flou)
    toles_soudees(t, y, z, GRAINE + 25, 2.2, 4.0)
    coulures(t, y, z, GRAINE + 26, 1.1)
    for a, b in ((-15.2, -10.6), (-8.8, -4.2), (4.0, 8.6), (10.4, 13.4)):
        ouverture(t, boite(y, z, a, b, 11.3, 13.5, .3), 'trou', y, z)
    ouverture(t, boite(y, z, -2.2, 1.6, 11.6, 13.4, .2), 'grille', y, z)
    return t.c


def peindre_galerie(front):
    """Paroi extérieure des coursives : raidisseurs, dalots, prises et coffrets."""
    def f(q, flou):
        x, y, z = q.T
        a = y if front else x
        t = Toile(len(q), GRIS * 1.03, flou)
        t.eclat(np.where(np.abs((a / 1.6) % 1 - .5) < .05, -.14, 0) + .05 * bruit(q * .5, GRAINE + 31) + .04 * bruit(q * 4.0, GRAINE + 32))
        coulures(t, a, z, GRAINE + 33, .9)
        i = np.floor(a / 3.2)
        h = np.sin(i * 91.7 + (y > 0) * 17.0) * 43758.5453
        h = h - np.floor(h)
        u = a - i * 3.2
        for lo, hi, l, b, e, s in ((0, .28, 1.3, 14.45, 15.3, 'trou'), (.28, .44, .8, 14.35, 15.4, 'porte'), (.44, .5, 1.7, 14.6, 15.2, 'grille')):
            ouverture(t, np.where((h >= lo) & (h < hi), boite(u, z, 1.75 - l / 2, 1.75 + l / 2, b, e, .08), 9.0), s, a, z)
        t.pose(np.hypot(u - .8, z - 14.7) - .12, SOMBRE, .8)
        return t.c
    return f


def peindre_bordure(q, flou):
    x, y, z = q.T
    t = Toile(len(q), GRIS * .9, flou)
    t.eclat(.06 * bruit(q * .7, GRAINE + 35) + np.where(np.abs((x / 1.2) % 1 - .5) < .06, -.2, 0))
    t.pose(16.78 - z, BLANC_PONT * .9, .8)
    return t.c


def peindre_cage(q, flou):
    """Muraille des baies d'ascenseur ; de loin, la baie y est peinte."""
    x, y, z = q.T
    t = Toile(len(q), GRIS, flou)
    toles_soudees(t, x, z, GRAINE + 41, 2.7, 5.0)
    coulures(t, x, z, GRAINE + 42)
    d = np.minimum(boite(x, z, -74.9, -58.6, 6.3, 13.2, 1.9), boite(x, z, -9.2, 6.6, 6.3, 13.2, 1.9))
    rouiller(t, np.clip(1 - np.abs(d - .3) / .5, 0, 1) * np.clip(.35 + bruit(q * np.array((1.4, 0, .5)), GRAINE + 44), 0, 1) * .8)
    t.trait(d - .16, CLAIR, l=.1, force=.6)
    t.pose(d, SOMBRE * .9)
    return t.c


def peindre_hangar(q, flou):
    x, y, z = q.T
    t = Toile(len(q), np.array((128, 132, 130)) / 255, flou)
    t.trait((x / 2.4 - np.round(x / 2.4)) * 2.4, SOMBRE, l=.13, force=.5)
    t.trait((z / 2.2 - np.round(z / 2.2)) * 2.2, SOMBRE, l=.05, force=.4)
    t.pose(np.where(z < 6.31, 0 * x - 1, 9.0), np.array((92, 98, 94)) / 255)
    t.pose(np.where(z > 13.1, boite(x % 3.0, y, 1.1, 1.9, -20, 0), 9.0), np.array((236, 226, 186)) / 255, .8)
    t.eclat(.08 * bruit(q * .9, GRAINE + 43))
    t.c *= (.5 - .38 * np.clip((y + 16) / 9, 0, 1))[:, None].astype(np.float32)
    return t.c


def peindre_nervures(q, flou):
    """Tranche d'une plate-forme d'ascenseur."""
    a, z, _ = q.T
    t = Toile(len(q), GRIS * .92, flou)
    t.pose(np.abs((a / 1.5) % 1 - .5) * 1.5 - .09, CLAIR)
    t.eclat(-.32 * np.clip(1 - np.abs((a / 1.5) % 1 - .62) * 9, 0, 1))
    hachurer(t, 16.55 - z, a, z)
    coulures(t, a, z, GRAINE + 45)
    return t.c


def peindre_glissiere(q, flou):
    a, z, k = q.T
    t = Toile(len(q), GRIS * .8, flou)
    t.trait((z / .8 - np.round(z / .8)) * .8, SOMBRE, l=.05, force=.6)
    t.pose(np.where(k < 1000, np.abs(a - .4) - .12, 9.0), METAL * .7, .8)
    coulures(t, a, z, GRAINE + 47, 1.3)
    return t.c


def peindre_dessus_silo(q, flou):
    """Dessus des lanceurs verticaux : deux modules de huit cellules, trappes et cheminées."""
    x, y, _ = q.T
    t = antiderapant(q, flou, GRAINE + 51)
    for cx, cy, e in ((73.4, -21.6, 1), (78.6, -20.8, 1), (-16.9, 27.2, 1), (-12.1, 27.2, 1)):
        u, v = x - cx, y - cy
        t.pose(boite(u, v, -2.15, 2.15, -1.75, 1.75, .1), GRIS * .82)
        t.trait(boite(u, v, -2.15, 2.15, -1.75, 1.75, .1), NOIR, l=.05, force=.8)
        t.pose(boite(u, v, -2.0, 2.0, -.28, .28), SOMBRE * 1.4)
        for i in (-1.5, -.5, .5, 1.5):
            for j in (-1.0, 1.0):
                d = boite(u, v, i - .43, i + .43, j - .58, j + .58, .08)
                t.pose(d, CLAIR)
                t.trait(d, NOIR, l=.035, force=.9)
                t.trait(np.where(d < 0, u - i, 9.0), JOINT, l=.02, force=.5)
        damier(t, np.abs(boite(u, v, -2.4, 2.4, -2.0, 2.0)) - .07, x + y, pas=.8)
    return t.c


# ---------------------------------------------------------------------------
# Îlot.


def decor_du_corps(t, a, z, pan):
    """Vitres de la passerelle et des centres du corps, numéro du navire. Pan 0 : x = 18,6 + a ; pan 4 : x = 47,5 - a."""
    face = np.isin(pan, (1, 2, 3))
    t.pose(np.where(face, boite(a, z, -9, 99, 26.35, 28.95), 9.0), GRIS * .84)
    for p, l, n in ((1, 4.1, 3), (2, 10.2, 7), (3, 4.1, 3)):
        vitres(t, a, z, .15, l - .15, 26.7, 28.65, n, .26, ou=pan == p)
    vitres(t, a, z, 17.4, 28.6, 26.7, 28.65, 8, .28, ou=pan == 0)
    vitres(t, a, z, .3, 8.4, 26.7, 28.65, 6, .28, ou=pan == 4)
    vitres(t, a, z, 19.6, 23.8, 26.9, 28.3, 3, .3, ou=pan == 4)
    vitres(t, a, z, .5, 6.0, 26.9, 28.3, 4, .3, ou=pan == 5)
    ecrire(t, 'R91', 2.0, a, z, 14.6, 29.3, NOIR * 1.3, ou=pan == 0)
    ecrire(t, 'R91', 2.0, a, z, 10.2, 29.3, NOIR * 1.3, ou=pan == 4)
    for p, b in ((0, 24.0), (4, 3.4)):                      # croix de Lorraine
        ici = pan == p
        d = np.minimum.reduce([boite(a, z, b - .1, b + .1, 29.3, 31.3), boite(a, z, b - .42, b + .42, 30.72, 30.9), boite(a, z, b - .62, b + .62, 30.2, 30.38)])
        t.pose(np.where(ici, d, 9.0), ROUGE_FR * .9, .85)


def peindre_reflecteur(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), np.array((104, 110, 114)) / 255, flou)
    m = np.minimum(np.abs((u / .32) % 1 - .5), np.abs((v / .24) % 1 - .5)) * .3
    t.pose(m - .035, np.array((66, 72, 76)) / 255, .7)
    t.trait((u / .85 - np.round(u / .85)) * .85, CLAIR, l=.05, force=.8)
    t.trait((v / .72 - np.round(v / .72)) * .72, CLAIR, l=.04, force=.7)
    return t.c


def peindre_optique(q, flou):
    """Optique d'appontage : rangée de feux verts, colonne ambre, feux rouges."""
    a, z, k = q.T
    t = Toile(len(q), NOIR * 1.3, flou)
    m = k // 1000 == 3
    for c in (-1, 1):
        for i in range(3):
            t.pose(np.where(m, np.hypot(a - .3 - c * (.12 + .05 * i), z - 15.9) - .05, 9.0), np.array((70, 200, 110)) / 255)
    t.pose(np.where(m, boite(a, z, .22, .38, 15.2, 16.6), 9.0), np.array((236, 170, 60)) / 255, .85)
    return t.c


def peindre_bache(q, flou):
    a, z, k = q.T
    t = Toile(len(q), np.array((104, 108, 98)) / 255, flou)
    p = np.stack([a, z, k], 1)
    t.eclat(.14 * bruit(p * 1.6, GRAINE + 61) + .06 * bruit(p * 6.0, GRAINE + 62))
    t.trait((a / .8 - np.round(a / .8)) * .8, np.array((190, 150, 60)) / 255, l=.03, force=.6)
    t.trait(z - 17.45, np.array((190, 150, 60)) / 255, l=.03, force=.6)
    return t.c


def peindre_fleche(q, flou):
    a, w, _ = q.T
    t = Toile(len(q), GRIS * 1.03, flou)
    t.eclat(.06 * bruit(q * 1.5, GRAINE + 63))
    t.trait((a / 1.2 - np.round(a / 1.2)) * 1.2, JOINT, l=.025, force=.5)
    return t.c


def peindre_cabine(q, flou):
    a, z, k = q.T
    t = Toile(len(q), JAUNE_PONT, flou)
    t.eclat(.06 * bruit(q * 2.0, GRAINE + 65))
    t.pose(boite(a, z, .15, k % 1000 - .15, 18.7, 19.35, .06), VITRE)
    return t.c


def silos(q, flou):
    a, z, k = q.T
    t = Toile(len(q), GRIS, flou)
    p = np.stack([a + 7 * np.floor(k / 1000), z, 0 * a], 1)
    toles_soudees(t, p[:, 0], z, GRAINE + 67, 2.3, 3.2)
    vieillir(t, p, GRAINE + 68)
    coulures(t, p[:, 0], z, GRAINE + 69)
    ouverture(t, np.where(k % 1000 > 4, boite(a, z, 1.2, 2.0, 11.4, 13.4, .12), 9.0), 'porte', a, z)
    ouverture(t, np.where(k % 1000 > 6, boite(a, z, 3.4, 5.4, 12.2, 13.4, .2), 9.0), 'trou', a, z)
    return t.c


FIN = 6.0               # densité de peinture des engins de pont, vus de près


def peindre_engin(couleur, graine):
    """Engin de pont ; q = son repère (m) : x vers l'avant, z depuis le sol."""
    couleur = np.array(couleur) / 255
    blanc = np.array((222, 220, 210)) / 255

    def f(q, flou):
        x, y, z = q.T
        a = np.abs(y)
        t = Toile(len(q), couleur, flou / FIN)
        t.eclat(.07 * bruit(q * 1.3, graine) + .05 * bruit(q * 7.0, graine + 1) + .025 * bruit(q * 30.0, graine + 2))
        ou = lambda k, d: np.where(k, d, 9.0)
        nez, cul = x > 1.498, x < -1.498
        flanc, dessus = (a > .74) & ~nez & ~cul, (a < .77) & (z > .6) & ~nez & ~cul
        # Capot : contour, charnières, ouïes ; portillons des flancs.
        capot = dessus & (x > .02)
        t.trait(ou(capot, boite(x, y, .15, 1.24, -.62, .62, .07)), NOIR, l=.009, force=.75)
        for s in (-1, 1):
            t.pose(ou(capot, boite(x, y * s, .56, 1.02, .2, .5, .03)), couleur * .5, .8)
            t.pose(ou(capot & (boite(x, y * s, .58, 1.0, .22, .48) < 0) & (x * 12 % 1 < .45), 0 * x - 1), couleur * 1.05, .9)
            t.pose(ou(capot, boite(x, y * s, .1, .2, .3, .42, .02)), NOIR * 1.6, .8)
        t.pose(ou(capot, boite(x, y, .24, .46, -.4, .4, .02)), NOIR * 1.5, .55)                 # plaque antidérapante
        t.trait(ou(flanc, boite(x, z, -.52, -.06, .3, .54, .03)), NOIR, l=.008, force=.6)
        t.trait(ou(flanc | dessus, x + .995), NOIR, l=.008, force=.5)
        # Plancher du poste, usé au milieu.
        t.pose(ou(dessus & (z < .72), boite(x, y, -.95, -.04, -.74, .74, .04)), NOIR * 1.5 + .05 * (1 + bruit(q * 6.0, graine + 3))[:, None], .92)
        # Bas de caisse, passages de roue.
        t.eclat(-.4 * np.clip((.46 - z) / .22, 0, 1) * (.7 + .5 * bruit(q * 5.0, graine + 4)) * ~(nez | cul))
        for c in (-.92, .92):
            t.pose(ou(flanc, np.hypot(x - c, z - .34) - .42), NOIR * .75)
            t.trait(ou(flanc, np.hypot(x - c, z - .34) - .435), couleur * .6, l=.012, force=.7)
        # Bandes de danger, immatriculation de la coque.
        for k, b in ((cul, boite(y, z, -.5, .5, .5, .66, .01)), (flanc, boite(x, z, -1.44, -1.04, .74, .84, .01))):
            u = np.where(cul, y, x)
            t.pose(ou(k, b), blanc, .9)
            t.pose(ou(k & (((u + z) * 6.2) % 1 < .5), b), NOIR if couleur[1] > .4 else ROUGE_PONT * .8, .9)
        ecrire(t, 'R91', .15, np.where(y > 0, -x, x), z, np.where(y > 0, -.44, .1), .66, NOIR if couleur[1] > .4 else blanc, ou=flanc * 1.0, flou=.008)
        # Calandre, phares, pare-chocs de caoutchouc ; feux et crochet de l'arrière.
        t.pose(ou(nez, boite(y, z, -.36, .36, .51, .72, .03)), NOIR * .7)
        t.pose(ou(nez & (boite(y, z, -.34, .34, .52, .71) < 0) & (z * 30 % 1 < .4), 0 * x - 1), METAL * .75, .9)
        t.trait(ou(nez, boite(y, z, -.36, .36, .51, .72, .03)), couleur * .55, l=.012, force=.8)
        d = np.hypot(a - .55, z - .63)
        t.pose(ou(nez, d - .1), NOIR * 1.2); t.pose(ou(nez, d - .085), METAL * 1.1)
        t.pose(ou(nez, d - .068), np.array((236, 234, 214)) / 255); t.pose(ou(nez, np.hypot(a - .53, z - .655) - .022), (1.0, 1.0, .98), .9)
        t.pose(ou(nez | (x > 1.42), z - .46), NOIR * 1.3)
        t.pose(ou(cul, np.hypot(a - .62, z - .6) - .05), np.array((150, 26, 22)) / 255)
        t.pose(ou(cul, boite(y, z, -.13, .13, .36, .48, .01)), NOIR)
        # Éclats sur les arêtes, rouille, graisse.
        arete = np.exp(-(np.abs(a - .81) / .035) ** 2) * (z > .56) + np.exp(-(np.abs(x - 1.46) / .035) ** 2) + np.exp(-(np.abs(x) / .03) ** 2) * dessus + .5 * (cul | nez)
        n = bruit(q * 19.0, graine + 5) + .5 * bruit(q * 43.0, graine + 6)
        t.c += (METAL.astype(np.float32) * .62 - t.c) * (np.clip((n + .75 * arete - 1.12) * 5, 0, 1) * .8 * ~nez)[:, None].astype(np.float32)
        rouiller(t, np.clip((bruit(q * 9.0, graine + 7) + .4 * arete - 1.0) * 3, 0, 1) * .6 * ~nez)
        coulures(t, x * 2.2, z * 2.2, graine + 8, .9, ou=flanc * 1.0)
        t.eclat(-.3 * np.clip(bruit(q * 3.1, graine + 9) - .35, 0, 1) * dessus)
        return t.c
    return f


def peindre_roue(q, flou):
    """Roue ; q = (vers l'avant, vers le haut, 0), la bande de roulement rabattue autour du flanc."""
    x, z, _ = q.T
    r, a = np.hypot(x, z), np.arctan2(z, x)
    t = Toile(len(q), NOIR * 1.25, flou / FIN)
    t.eclat(.16 * bruit(q * 14.0, GRAINE + 121))
    t.pose(np.where((r > .345) & (np.sin(a * 26) > .5), -1.0, 9.0), NOIR * .7, .8)
    t.trait(r - .25, NOIR * 2.0, l=.008, force=.5)
    t.pose(r - .195, NOIR * .6)
    t.pose(r - .18, np.array((196, 192, 178)) / 255 * (1 + .12 * bruit(q * 16.0, GRAINE + 122))[:, None])
    t.trait(r - .13, NOIR, l=.007, force=.5)
    b = (a / (2 * math.pi / 5) - np.round(a / (2 * math.pi / 5))) * 2 * math.pi / 5
    t.pose(np.hypot(r * np.cos(b) - .09, r * np.sin(b)) - .016, METAL * .55)
    t.pose(r - .042, METAL * .7)
    rouiller(t, np.clip(bruit(q * 17.0, GRAINE + 123) - .25, 0, 1) * .8 * (r < .18))
    t.c += (np.array((112, 106, 96), np.float32) / 255 - t.c) * (.25 * np.clip(.6 + bruit(q * 8.0, GRAINE + 124), 0, 1))[:, None].astype(np.float32)
    return t.c


def peintres():
    g, P = GRAINE, 17.0
    flanc = lambda c: peindre_flanc(c, g + 71, GRIS, decor_du_flanc)
    # Premier niveau, à tribord et à bâbord : portes, prises d'air, panneaux.
    base = ([('grille', 0, a, a + 2.8, 20.4, 23.0) for a in (2.0, 11.0, 23.4)] + [('trou', 0, a, a + 1.5, 21.0, 22.4) for a in (6.6, 8.8, 16.4, 28.4, 31.2)]
            + [('trou', 2, a, a + 1.5, 21.0, 22.4) for a in (4.4, 13.0, 24.6)] + [('grille', 2, a, a + 2.6, 20.6, 22.9) for a in (8.2, 17.0)]
            + [('porte', 2, 28.4, 31.4, 17.2, 20.6), ('trou', 3, 2.0, 3.6, 21.0, 22.4)])
    return {
        **peintres_de_bord(g), 'babord': flanc(BABORD), 'tribord': flanc(TRIBORD), 'tableau': peindre_tableau, 'arriere': peindre_arriere,
        'pont': peindre_pont, 'levre': peindre_levre(False), 'levre-ar': peindre_levre(True), 'bordure': peindre_bordure,
        'galerie': peindre_galerie(False), 'galerie-front': peindre_galerie(True), 'dessous': peindre_dessous(GRIS * .74, g + 73), 'paroi': gris(GRIS * .94, g + 75),
        'cage': peindre_cage, 'hangar': peindre_hangar, 'nervures': peindre_nervures, 'glissiere': peindre_glissiere,
        'silo': silos, 'dessus-silo': peindre_dessus_silo,
        'base': murs(g + 81, base, portes=[(0, [(5.0, P), (14.6, P), (20.6, P), (30.0, P)]), (2, [(2.6, P), (11.6, P), (20.4, P), (26.6, P)]), (3, [(1.2, P), (7.4, P)])]),
        'rouf': murs(g + 83, [('trou', 1, 1.6, 2.9, 21.2, 22.5), ('trou', 1, 4.2, 5.5, 21.2, 22.5), ('trou', 0, 2.0, 3.4, 21.2, 22.4), ('grille', 2, 5.6, 8.6, 20.6, 22.8)],
                     portes=[(1, [(3.0, P)]), (0, [(6.4, P)]), (2, [(3.0, P)])]),
        'corps': murs(g + 85, [('grille', 0, 4.4, 8.4, 25.0, 27.4), ('trou', 0, 10.4, 11.9, 26.8, 28.2), ('trou', 0, 13.0, 14.5, 26.8, 28.2), ('grille', 4, 14.0, 17.6, 25.2, 27.6),
                               ('trou', 6, 2.6, 4.1, 26.8, 28.2), ('trou', 6, 6.6, 8.1, 26.8, 28.2)], decor=decor_du_corps),
        'passerelle': murs(g + 87, vitres=[((0, 1, 2, 3, 4, 5), 33.2, 34.12, 1.05)]),
        'vigie': murs(g + 89, vitres=[((0, 1, 2, 3), 26.35, 28.4, 1.15)]),
        'mat': murs(g + 91, [('trou', 0, 3.0, 4.4, 33.6, 35.0), ('grille', 0, 6.2, 9.0, 33.2, 35.6), ('trou', 2, 4.0, 5.4, 33.6, 35.0), ('grille', 2, 7.4, 10.4, 33.2, 35.6)],
                    portes=[(3, [(2.2, 32.1)]), (1, [(6.4, 32.1)])]),
        'socle': murs(g + 93, portes=[(3, [(1.4, 32.1)])]), 'fut': murs(g + 95, [('trou', 0, 1.6, 2.6, 41.0, 42.4)], portes=[(0, [(.4, 37.4)])], toles_=2.2),
        'hune': murs(g + 97, [('trou', 0, 2.4, 3.8, 48.0, 48.8), ('trou', 2, 2.4, 3.8, 48.0, 48.8)], toles_=1.6),
        'coffret': murs(g + 99, [('grille', 0, .8, 2.6, 24.6, 26.0)], portes=[(3, [(1.0, 24.1)])]), 'atelier': murs(g + 101, base=CLAIR, portes=[(0, [(1.6, P)])]),
        'reflecteur': peindre_reflecteur, 'radar': gris(np.array((96, 102, 106)) / 255, g + 103), 'optique': peindre_optique,
        'fleche': peindre_fleche, 'crochet': gris(JAUNE_PONT, g + 105, 1.6), 'grue-pont': gris(JAUNE_PONT, g + 107, 1.8), 'cabine': peindre_cabine,
        'engin-jaune': peindre_engin((214, 160, 40), g + 109), 'engin-rouge': peindre_engin((158, 38, 34), g + 113), 'roue': peindre_roue,
        'gyrophare': gris(np.array((226, 120, 30)) / 255, g + 117), 'bache': peindre_bache,
    }

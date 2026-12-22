# Aires au sol d'une base (E-01) : zone de poser des hélicoptères, emplacements d'avion.
# Importé par constructions.py. Ne se lance pas seul.
#
# Chaque fonction construit un modèle dans l'emprise de son type (mod `base`,
# constructions/*.toml) et rend ses peintres. On roule et on se pose dessus : tout ce qui
# dépasse du sol est aux coins.
import math
import numpy as np

from defenses import hasard, peindre_sac
from formes import *

TERRE = np.array((132, 112, 84)) / 255
TAPIS = np.array((128, 121, 92)) / 255
BETON = np.array((152, 146, 130)) / 255
BITUME = np.array((46, 45, 43)) / 255
JAUNE = np.array((206, 162, 34)) / 255
ROUGE = np.array((170, 44, 36)) / 255
CRAIE = np.array((214, 212, 202)) / 255
ORANGE = np.array((222, 92, 28)) / 255


# ---------------------------------------------------------------------------
# Zone de poser : 25 × 25 m, tapis d'aire déroulé en lés sur la terre damée.

TAPIS_DEMI = 11.0       # demi-côté du tapis, en mètres
LE = 2.2                # largeur d'un lé, en mètres


def bord_du_tapis(x, y):
    """Distance au bord du tapis (négative dessus) : les bouts des lés ne tombent pas tous à la même place."""
    k = np.floor((y + TAPIS_DEMI) / LE)
    bout = (hasard(k, 2.0) - 0.5) * 0.5
    return np.maximum(np.abs(x - bout) - TAPIS_DEMI, np.abs(y) - TAPIS_DEMI)


def peindre_aire(q, flou):
    x, y, _ = q.T
    p = np.stack([x, y, 0 * x], 1)
    # Terre damée, cailloux, ornières.
    t = Toile(len(q), TERRE, flou)
    t.eclat(0.14 * bruit(p * 0.5, 601) + 0.1 * bruit(p * 2.3, 602) + 0.09 * bruit(p * 9.0, 603))
    c = np.clip(bruit(p * 5.3, 604) + 0.7 * bruit(p[:, [1, 0, 2]] * 9.7 + p * 3.1, 605) - 0.75, 0, 1) * 1.1
    t.c += (np.array((158, 146, 124), np.float32) / 255 - t.c) * np.clip(c, 0, 0.6)[:, None].astype(np.float32)
    d = bord_du_tapis(x, y)
    t.eclat(-0.3 * np.exp(-np.clip(d, 0, None) / 0.07))
    # Tapis : un ton par lé, trame, plis en travers, recouvrements cousus.
    k = np.floor((y + TAPIS_DEMI) / LE)
    v = (y + TAPIS_DEMI) - k * LE
    m = Toile(len(q), TAPIS, flou)
    m.eclat((hasard(k, 1.0) - 0.5) * 0.12 + 0.07 * bruit(p * 0.45, 611) + 0.05 * bruit(p * (3.0, 0.6, 1), 612)
            + 0.04 * bruit(p * 7.0, 613))
    m.eclat(-0.12 * np.exp(-((bruit(p * (0.7, 0.25, 1) + k[:, None] * 3.7, 614)) / 0.035) ** 2))
    # Marques : cercle, H, repère de l'axe.
    r = np.hypot(x, y)
    usure = 0.95 - 0.5 * np.clip(bruit(p * 1.7, 615) + 0.5 * bruit(p * 6.0, 616) - 0.15, 0, 1)
    h = np.minimum(np.maximum(np.abs(np.abs(y) - 1.6) - 0.4, np.abs(x) - 3.0),
                   np.maximum(np.abs(x) - 0.4, np.abs(y) - 1.6))
    for f in (np.abs(r - 8.0) - 0.3, h):
        m.pose(f, CRAIE, usure)
    f = np.maximum(np.abs(y) - (10.2 - x) * 0.55, np.maximum(9.0 - x, x - 10.2))
    m.pose(f, ORANGE, usure)
    m.trait(np.minimum(v, LE - v) - 0.02, JOINT * 0.6, l=0.012, force=0.7)
    m.eclat(-0.16 * np.exp(-v / 0.05))
    m.trait(v - 0.14, JOINT * 0.8, l=0.006, force=0.35)
    m.trait(d + 0.12, JOINT * 0.8, l=0.01, force=0.5)
    # Boue des patins et des roues, poussière chassée vers les bords par le souffle.
    boue = np.clip(bruit(p * 0.35, 621) + 0.6 * bruit(p * 1.3, 622) + 0.35 * bruit(p * 5.0, 623) - 0.35, 0, 1) * 0.55
    boue += 0.55 * np.clip((r - 9.5) / 6.0 + 0.35 * bruit(p * 0.9, 624), 0, 1)
    for e in (-1.6, 1.6):
        w = np.abs(y - e - 0.25 * np.sin(x * 0.21 + e))
        boue += np.where(w < 0.16, 0.3, 0.0) * np.clip(bruit(p * (0.5, 1, 1), 625) + 0.35, 0, 1)
    m.c += (TERRE.astype(np.float32) * 0.94 - m.c) * np.clip(boue, 0, 0.8)[:, None].astype(np.float32)
    s = np.hypot(x + 0.4, y - 0.3) + 0.25 * bruit(p * 3.0, 626)
    m.eclat(-0.35 * np.clip(1 - s / 0.55, 0, 1))                                        # huile
    a = np.clip(0.5 - d / flou, 0, 1)[:, None].astype(np.float32)
    return t.c * (1 - a) + m.c * a


def panneau_au_sol(x, y, cap, graine):
    """Panneau orange tendu au sol, lesté d'un sac à chaque bout."""
    c, s = math.cos(math.radians(cap)), math.sin(math.radians(cap))
    f = lambda a, b, z: (x + a * c - b * s, y + a * s + b * c, z)
    a, b = np.linspace(-0.9, 0.9, 9), (-0.34, 0.0, 0.34)
    nappe([[f(i, j, 0.075 + 0.012 * math.sin(i * 7 + j * 3)) for j in b] for i in a],
          np.stack(np.meshgrid(a, b, indexing='ij'), 2), 'panneau', 'orange', (0, 0, 1), (8, 2), lisse=True)
    for k, a in enumerate((-0.82, 0.82)):
        sac(f(a, 0.02, 0.135), 0.52, 0.3, 0.13, cap + 90 + 7 * (k - 0.5), graine + k, fin=False)


def manche_a_air(x, y):
    """Mât haubané et manche à air rayée, qui flotte vers l'intérieur de l'aire."""
    barre((x, y, 0), (x, y, 2.9), 0.03, 'mat', 8, pas=(1, 4))
    barre((x, y, 0), (x, y, 0.06), 0.14, 'mat', 10)
    for k in range(3):
        a = math.radians(30 + 120 * k)
        b = (min(x + 0.75 * math.cos(a), 12.45), min(y + 0.75 * math.sin(a), 12.45), 0.05)
        tuyau([(x, y, 1.9), b], 0.007, 'cable')
        barre((b[0], b[1], 0.0), (b[0], b[1], 0.16), 0.014, 'mat', 5)
    T = np.linspace(0, 1, 9)
    A = []
    for t in T:
        r = 0.2 - 0.09 * t + 0.008 * math.sin(t * 19)
        g = np.linspace(0, 2 * math.pi, 11)
        o = np.array([x - 0.08 - 1.5 * t, y - 0.35 * t, 2.78 - 0.34 * t ** 1.7])
        A.append(o + np.stack([0.25 * r * np.sin(g), r * np.cos(g), r * np.sin(g)], 1))
    A = np.array(A)
    u = np.stack(np.meshgrid(T * 1.6, np.linspace(0, 1.0, 11), indexing='ij'), 2)
    nappe(A, u, 'manche', 'manche', A[:, :-1].mean(1), (2, 2), q=np.concatenate([u, u[..., :1] * 0], 2), lisse=True)


def lampe(x, y):
    barre((x, y, 0.03), (x, y, 0.09), 0.13, 'socle', 10, r2=0.1)
    barre((x, y, 0.09), (x, y, 0.2), 0.05, 'verre', 8, r2=0.04)
    barre((x, y, 0.2), (x, y, 0.22), 0.055, 'socle', 8)


def zone_de_poser():
    n = 50
    G = np.linspace(-12.5, 12.5, n + 1)
    X, Y = np.meshgrid(G, G, indexing='ij')
    p = np.stack([X.ravel(), Y.ravel(), 0 * X.ravel()], 1)
    e = 12.5 - np.maximum(np.abs(X), np.abs(Y))
    Z = 0.05 * np.clip(e / 0.5, 0, 1) + np.where((e > 1.6) & (e < 11), 0.012 * bruit(p * 0.8, 631).reshape(X.shape), 0)
    Z = Z + np.where(e > 1.2, 0.012, 0)
    P = np.stack([X, Y, Z], 2)
    nappe(P, P[..., :2], 'aire', 'aire', (0, 0, 1), (0, 0), lisse=True)
    P = np.array([[(x, y, 0.05) for y in (-12.5, 12.5)] for x in (-12.5, 12.5)])
    nappe(P, P[..., :2], 'aire', 'aire', (0, 0, 1), loin=True)
    for k, (x, y, c) in enumerate(((11.75, 0, 90), (-11.75, 0, 90), (0, 11.75, 0), (0, -11.75, 0))):
        panneau_au_sol(x, y, c, 10 * k + 1)
    for k, (x, y) in enumerate((a, b) for a in (-1, 1) for b in (-1, 1)):
        for i, (a, b, c) in enumerate(((10.75, 10.7, 40), (10.2, 11.0, 5), (11.0, 10.1, 95))):
            sac((x * a, y * b, 0.125), 0.52, 0.31, 0.13, x * y * c, 60 + 4 * k + i, fin=False)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        r = 11.4 / max(abs(math.cos(a)), abs(math.sin(a)))
        lampe(r * math.cos(a), r * math.sin(a))
    for x in (-11.15, 11.15):                                   # piquets du tapis
        for y in np.arange(-9.9, 10, LE):
            barre((x, y, 0.02), (x, y, 0.1), 0.02, 'mat', 5)
    manche_a_air(11.8, 11.8)

    def manche(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), ORANGE, flou)
        t.pose(np.where(np.floor(u / 0.32) % 2 == 1, -1.0, 1.0), CRAIE)
        t.eclat(0.1 * bruit(np.stack([u * 4, v * 9, 0 * u], 1), 641) - 0.12 * u / 1.6)
        return t.c

    return {'aire': peindre_aire, 'sac': peindre_sac, 'orange': gris(ORANGE, 651, 2.2), 'manche': manche,
            'mat': gris(np.array((150, 150, 144)) / 255, 653, 2.0), 'cable': gris(np.array((120, 120, 116)) / 255, 655),
            'socle': gris(np.array((88, 90, 70)) / 255, 657, 1.6),
            'verre': gris(np.array((92, 168, 120)) / 255, 659, 1.0)}


# ---------------------------------------------------------------------------
# Emplacements d'avion : dalles de béton coulées, marques au sol.


class Dalles:
    """Aire de `L` × `B` mètres en `n` × `m` dalles ; `voies` : traces de roues (y, demi-largeur, force) ;
    `suie` : (x, y, longueur, largeur) noircis par les réacteurs ; `taches` : fuites (x, y, rayon)."""

    def __init__(self, L, B, n, m, graine, voies, suie, taches, arret, ancres):
        self.L, self.B, self.n, self.m, self.graine = L, B, n, m, graine
        self.voies, self.suie, self.taches, self.arret, self.ancres = voies, suie, taches, arret, ancres

    def __call__(self, q, flou):
        x, y, _ = q.T
        L, B, g = self.L, self.B, self.graine
        p = np.stack([x + g, y, 0 * x], 1)
        a, b = L / self.n, B / self.m
        i, j = np.floor((x + L / 2) / a), np.floor((y + B / 2) / b)
        t = Toile(len(q), BETON, flou)
        t.eclat((hasard(i * 7 + j * 31, g) - 0.5) * 0.13)
        t.eclat(0.07 * bruit(p * 0.35, g) + 0.05 * bruit(p * 1.7, g + 1) + 0.05 * bruit(p * 7.0, g + 2)
                + 0.05 * bruit(p * 21.0, g + 3))
        t.eclat(0.02 * np.sin(y * 2 * math.pi / 0.13 + bruit(p * 2.0, g + 4)))              # talochage
        # Fissures dans une dalle sur trois, colmatées ou non.
        k = hasard(i * 13 + j * 5, g + 0.5)
        f = bruit(p * 0.42 + np.stack([k, k, 0 * k], 1) * 50, g + 5) + 0.22 * bruit(p * 2.4, g + 6)
        t.trait(np.where(k < 0.34, f, 9.0) * 1.6, BITUME * 1.3, l=0.012, force=np.where(k < 0.17, 0.8, 0.45))
        # Joints de bitume, épaufrures, saleté qui s'y tient.
        u = np.minimum(np.abs(x + L / 2 - np.round((x + L / 2) / a) * a) + 9.0 * ((np.abs(x) > L / 2 - 0.3)),
                       np.abs(y + B / 2 - np.round((y + B / 2) / b) * b) + 9.0 * ((np.abs(y) > B / 2 - 0.3)))
        t.eclat(-0.12 * np.exp(-u / 0.16))
        e = u - 0.03 - 0.05 * np.clip(bruit(p * 3.1, g + 7) - 0.45, 0, 1)
        t.pose(e - 0.012, BETON * 0.72)
        t.pose(e, BITUME)
        # Marques : axe, barre d'arrêt, périmètre de sécurité ; peinture usée.
        use = 0.93 - 0.75 * np.clip(bruit(p * 2.1, g + 8) + 0.6 * bruit(p * 9.0, g + 9) - 0.25, 0, 1)
        axe = np.maximum(np.abs(y) - 0.075, np.abs(x) - L / 2 + 0.3)
        barre_ = np.maximum(np.abs(x - self.arret) - 0.15, np.abs(y) - 1.1)
        t.pose(np.minimum(axe, barre_) - 0.06, BITUME * 1.2, use * 0.8)
        t.pose(np.minimum(axe, barre_), JAUNE, use)
        c = np.maximum(np.abs(x) - L / 2 + 0.55, np.abs(y) - B / 2 + 0.55)
        t.pose(np.abs(c) - 0.075, ROUGE, use * 0.9)
        # Anneaux d'arrimage dans leur cuvette, prises de terre.
        for n, (ax, ay) in enumerate(self.ancres):
            r = np.hypot(x - ax, y - ay)
            t.pose(r - 0.2, JAUNE, use * 0.85)
            t.pose(r - 0.13, BITUME * 0.8)
            t.pose(np.abs(np.hypot(x - ax - 0.02, y - ay) - 0.075) - 0.014, np.array((142, 140, 134)) / 255)
        # Gomme, suie des réacteurs, huile et carburant.
        for v, w, k in self.voies:
            d = np.abs(np.abs(y) - v - 0.1 * np.sin(x * 0.35 + v))
            t.eclat(-k * np.clip(1.15 - d / w, 0, 1) * np.clip(0.65 + 0.6 * bruit(p * (0.35, 2.0, 1), g + 10), 0, 1.2))
        for sx, sy, sl, sb in self.suie:
            d = np.hypot((x - sx) / sl, (y - sy) / sb)
            t.eclat(-0.5 * np.clip(1 - d, 0, 1) ** 1.2 * (1 + 0.35 * bruit(p * (0.6, 3.0, 1), g + 11)))
        for n, (sx, sy, sr) in enumerate(self.taches):
            d = np.hypot(x - sx, y - sy) / sr + 0.4 * bruit(p * 1.6 / sr, g + 12) + 0.15 * bruit(p * 7.0, g + 13)
            t.eclat(-0.42 * np.clip((1 - d) * 2.2, 0, 1))
            t.eclat(-0.1 * np.exp(-((d - 1.05) / 0.1) ** 2))
        # Terre et herbe rase qui mangent le bord.
        d = np.minimum(L / 2 - np.abs(x), B / 2 - np.abs(y))
        l = 0.22 + 0.3 * np.clip(bruit(p * 1.1, g + 14), 0, 1)
        k = np.clip(1 - d / l + 0.4 * bruit(p * 5.0, g + 15), 0, 1) * 0.75
        t.c += (np.array((116, 106, 78), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
        return t.c


def coin_servi(x, y, cap):
    """Extincteur sur roues, cales et cônes rangés dans un coin, hors du passage des ailes."""
    u, v = math.cos(math.radians(cap)), math.sin(math.radians(cap))
    f = lambda a, b, z: np.array([x + a * u - b * v, y + a * v + b * u, z + SOL])
    barre(f(0, 0, 0.2), f(-0.12, 0, 0.82), 0.14, 'rouge', 12, pas=(1, 3))
    barre(f(-0.12, 0, 0.82), f(-0.14, 0, 0.92), 0.138, 'rouge', 12, r2=0.05)
    barre(f(-0.14, 0, 0.9), f(-0.16, 0, 1.0), 0.03, 'noir', 6)
    for s in (-1, 1):
        barre(f(0.02, s * 0.2, 0.16), f(0.02, s * 0.26, 0.16), 0.16, 'noir', 14)
        barre(f(0.02, s * 0.255, 0.16), f(0.02, s * 0.27, 0.16), 0.08, 'metal', 10)
        barre(f(0.02, s * 0.17, 0.16), f(-0.26, s * 0.17, 1.02), 0.014, 'metal', 5)
    barre(f(0.02, -0.2, 0.16), f(0.02, 0.2, 0.16), 0.016, 'metal', 5)
    barre(f(-0.26, -0.18, 1.02), f(-0.26, 0.18, 1.02), 0.016, 'noir', 5)
    tuyau([f(-0.16, 0, 0.98), f(0.05, 0.1, 0.9), f(0.1, 0.16, 0.5), f(0.02, 0.12, 0.3)], 0.017, 'noir', 5, lisse=True)
    for k in (0, 1):                                            # cales, une corde entre les deux
        a = f(-0.1 + 0.34 * k, -0.75, 0)
        b = f(-0.1 + 0.34 * k, -0.4, 0)
        d = f(1, 0, 0) - f(0, 0, 0)
        A = [[p + d * s + (0, 0, h) for s, h in ((-0.09, 0), (-0.035, 0.13), (0.035, 0.13), (0.09, 0), (-0.09, 0))]
             for p in (a, b)]
        A = [[A[0][0] * 0.5 + A[0][2] * 0.5] * 5, *A, [A[1][0] * 0.5 + A[1][2] * 0.5] * 5]
        nappe(A, [[(u, v) for v in (0, 0.14, 0.21, 0.35, 0.5)] for u in (0, 0.05, 0.4, 0.45)], 'cale', 'jaune',
              [a + (0, 0, 0.05), a + (0, 0, 0.05), b + (0, 0, 0.05), b + (0, 0, 0.05)], (0, 0))
    tuyau([f(-0.1, -0.42, 0.06), f(0.07, -0.3, 0.012), f(0.24, -0.42, 0.06)], 0.01, 'corde', 4)


def cone(x, y):
    barre((x, y, SOL), (x, y, SOL + 0.03), 0.17, 'noir', 4)
    barre((x, y, SOL + 0.03), (x, y, SOL + 0.5), 0.115, 'orange', 10, r2=0.025)
    barre((x, y, SOL + 0.24), (x, y, SOL + 0.35), 0.077, 'blanc', 10, r2=0.055)


SOL = 0.05              # dessus des dalles : les roues ne s'y enfoncent pas de façon visible


def aire_betonnee(L, B):
    r = rectangle(-L / 2, L / 2, -B / 2, B / 2)
    loft([(0.0, r), (SOL, r)], 'tranche', densite=0.2)
    P = np.array([[(-L / 2, -B / 2, SOL), (-L / 2, B / 2, SOL)], [(L / 2, -B / 2, SOL), (L / 2, B / 2, SOL)]])
    nappe(P, P[..., :2], 'dalles', 'dalles', (0, 0, 1))


def pieces_au_sol():
    return {'tranche': gris(BETON * 0.8, 701, 2.0), 'rouge': gris(np.array((176, 34, 30)) / 255, 703, 1.6),
            'noir': gris(NOIR * 1.6, 705, 1.6), 'metal': gris(np.array((140, 142, 140)) / 255, 707, 1.8),
            'jaune': gris(JAUNE, 709, 2.4), 'corde': gris(np.array((176, 164, 132)) / 255, 711, 1.6),
            'orange': gris(ORANGE, 713, 1.6), 'blanc': gris(CRAIE, 715, 1.2)}


def emplacement_chasseur():
    aire_betonnee(17.0, 11.0)
    coin_servi(7.7, 4.75, 200)
    ancres = [(x, s * y) for x, y in ((-3.6, 2.4), (2.2, 2.4), (-6.8, 3.6)) for s in (-1, 1)]
    suie = ((-7.6, 0.55, 3.6, 0.9), (-7.6, -0.55, 3.6, 0.9))
    taches = ((-2.6, 0.5, 0.55), (0.4, -0.9, 0.35), (-1.4, -1.7, 0.25), (3.9, 0.3, 0.2))
    return {**pieces_au_sol(), 'dalles': Dalles(17.0, 11.0, 3, 2, 721, ((1.33, 0.2, 0.3), (0.0, 0.14, 0.14)), suie,
                                                taches, 5.6, ancres)}


def emplacement_gros_porteur():
    aire_betonnee(48.0, 46.0)
    for s in (-1, 1):
        coin_servi(22.4, s * 21.4, 200 * s)
        for x in (-22.8, 22.8):
            cone(x, s * 22.3 if x < 0 else s * 19.6)
    ancres = [(x, s * y) for x, y in ((-12.0, 6.0), (0.0, 7.0), (9.0, 5.0)) for s in (-1, 1)]
    moteurs = [(x, s * y, r) for s in (-1, 1) for x, y, r in ((3.4, 6.1, 0.6), (1.7, 12.0, 0.5))]
    suie = [(x - 5.5, y, 6.0, 1.5) for x, y, _ in moteurs]
    taches = moteurs + [(-1.0, 0.8, 0.9), (-6.0, -2.0, 0.5), (12.5, 0.2, 0.4), (-14.0, 1.5, 0.7)]
    return {**pieces_au_sol(), 'dalles': Dalles(48.0, 46.0, 8, 8, 741, ((2.9, 0.5, 0.22), (0.0, 0.3, 0.12)), suie,
                                                taches, 15.0, ancres)}

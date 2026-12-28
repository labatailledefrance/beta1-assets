# Voitures et utilitaires civils, et leurs épaves (E-01) : importé par civils.py. Aucune marque, aucun modèle
# réel : des gabarits de la voiture française moyenne, chacun décrit par ses sections.
#
# Une carrosserie est une coque tendue sur neuf rangs : bas de caisse, flanc, pli, ceinture (4), vitres
# latérales (4 à 6), arête du toit (6), milieu du toit (8). L'avant et l'arrière sont deux masques bombés.
from copy import copy

from roulants import *

VERRE = np.array((30, 38, 44)) / 255
CIEL = np.array((112, 134, 148)) / 255
PLASTIQUE = np.array((40, 41, 43)) / 255
CHROME = np.array((178, 182, 186)) / 255
ALU = np.array((172, 175, 178)) / 255
SUIE = np.array((38, 34, 32)) / 255
FER_BRULE = np.array((122, 86, 66)) / 255
MOUSSE = np.array((84, 92, 48)) / 255
CHAMPS = ('w', 'zb', 'zc', 'yr', 'za', 'zm')


class Gabarit:
    """Une voiture : `stations` = [(x, w, zb, zc, yr, za, zm)] de l'avant vers l'arrière, soit demi-largeur, bas de
    caisse, ceinture, demi-largeur, bord et milieu du toit. `rond` : rayon des plis entre deux sections."""

    def __init__(self, stations, avant, arriere, roue, l=0.20, rj=0.21, rond=0.07, voie=None, coin=4, **k):
        self.T = np.array(sorted(stations), float)
        self.avant, self.arriere = avant, arriere           # saillie des boucliers au-delà des masques
        self.r, self.l, self.rj, self.rond, self.coin = roue, l, rj, rond, coin
        self.x0, self.x1 = self.T[0, 0], self.T[-1, 0]
        self.voie = voie
        self.__dict__.update({**COMMUN, **k})

    def variante(self, **k):
        g = copy(self)
        g.__dict__.update(k)
        return g

    def lire(self, x, champ):
        """Valeur d'un champ en `x`, plis adoucis."""
        i = 1 + CHAMPS.index(champ)
        x = np.asarray(x, float)
        t = np.linspace(-1, 1, 9)
        r = np.minimum(self.rond, np.minimum(x - self.x0, self.x1 - x).clip(0))
        return sum(np.interp(x + r * k, self.T[:, 0], self.T[:, i]) for k in t) / len(t)

    def section(self, x):
        w, zb, zc, yr, za, zm = (float(self.lire(x, c)) for c in CHAMPS)
        h = zc - zb
        bombe = 0.018 * min(1.0, (za - zc) / 0.3)
        return [(w - 0.055, zb), (w - 0.012, zb + 0.16 * h), (w, zb + 0.55 * h), (w - 0.012, zb + 0.86 * h),
                (w - 0.045, zc), ((w - 0.045 + yr) / 2 + bombe, (zc + za) / 2), (yr, za),
                (yr * 0.60, za + 0.72 * (zm - za)), (0.0, zm)]

    def abscisses(self):
        X = {self.x0, self.x1}
        for x in self.T[1:-1, 0]:
            X |= {round(x - self.rond, 4), round(x, 4), round(x + self.rond, 4)}
        X = sorted(x for x in X if self.x0 <= x <= self.x1)
        Y = [X[0]]
        for x in X[1:]:
            if x - Y[-1] < 0.02 and x != self.x1:
                continue
            n = int((x - Y[-1]) / 0.42)
            Y += [Y[-1] + (x - Y[-1]) * k / (n + 1) for k in range(1, n + 1)] + [x]
        return Y


def masque(S, x, s, saillie, sorte, coin, n=12, m=9):
    """Bouclier tendu dans l'ouverture d'un bout de coque : `S` = sa demi-section, `coin` : rang de l'angle entre le
    côté et le dessus ; `s` : +1 devant, -1 derrière ; `saillie` : [(hauteur relative, avancée)]."""
    S = np.asarray(S, float)
    F, T = S[:coin + 1], S[coin:]
    v = np.unique(np.concatenate([np.linspace(0, 1, m), (F[:, 1] - F[0, 1]) / np.ptp(F[:, 1])]))
    u = np.unique(np.round(np.concatenate([np.linspace(0, 1, n // 2 + 1), T[:, 0] / T[0, 0], [0.93]]), 4))
    u = np.concatenate([-u[:0:-1], u])
    zb = F[0, 1]
    y = np.interp(v, (F[:, 1] - zb) / np.ptp(F[:, 1]), F[:, 0])
    haut = np.interp(np.abs(u), (T[:, 0] / T[0, 0])[::-1], T[::-1, 1])
    Y = y[:, None] * u[None]
    Z = zb + v[:, None] * (haut[None] - zb)
    e = np.interp(v, *np.array(saillie, float).T)
    X = x + s * e[:, None] * (1 - np.abs(u)[None] ** 5) ** 0.6
    P = np.stack([X, Y, Z], 2)
    a = np.concatenate([np.zeros((len(v), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
    b = cumul(np.linalg.norm(np.diff(P[:, len(u) // 2], axis=0), axis=1))
    nappe(P, np.stack(np.broadcast_arrays(a - a[:, -1:] / 2, b[:, None]), 2), 'masque-' + sorte, sorte, (s, 0, 0.05),
          (2, 2), densite=1.25)


def roue_civile(x, y, r, l, rj, cote, creve=False, brulee=False):
    """Roue de voiture d'axe Y. `creve` : pneu à plat, écrasé au sol ; `brulee` : il ne reste que la jante."""
    n, k = len(NAPPES), round(l * 100)
    o, d, h, g = np.array((x, y, r)), (0, cote, 0), l / 2, r - rj
    if not brulee:
        P = [(-h * 0.75, rj), (-h, rj + 0.5 * g), (-h * 0.80, r * 0.985), (0.0, r), (h * 0.80, r * 0.985), (h, rj + 0.5 * g),
             (h * 0.75, rj)]
        tourne(o, d, P, 'pneu', 28, f'pneu-{k}', (2, 4), peint=True, lisse=True)
    b = h * 0.75
    tourne(o, d, [(b, rj), (b + 0.008, rj - 0.012), (b - 0.022, rj - 0.026), (b - 0.030, rj * 0.45), (b - 0.012, rj * 0.24),
                  (b - 0.004, rj * 0.16), (b - 0.004, 0.0)], 'jante', 20, 'jante', (3, 4), peint=True, vers=1)
    if brulee:
        tourne(o, d, [(-b, rj), (-b * 0.9, rj * 0.86), (b * 0.9, rj * 0.86), (b, rj)], 'fer', 20, f'tambour-{k}', (1, 4))
    tourne(o, d, [(-b, rj), (-b + 0.05, rj - 0.02), (-b + 0.05, 0.0)], 'passage', 10, 'dos-roue', (0, 0), vers=-1)
    if not creve and not brulee:
        rattacher(n, Roue(o, r, h, cote))
    e = r - rj if brulee else 0.075 if creve else 0.0
    if e:
        for w in NAPPES[n:]:
            Q = w.P - (0, 0, e)
            bas = np.clip(0.004 - Q[..., 2], 0, None)
            if not brulee:
                Q[..., 1] += np.sign(Q[..., 1] - y) * bas * 0.55
                Q[..., 2] = np.maximum(Q[..., 2], 0.004)
            if w.sens.ndim > 1:
                w.sens = w.sens - (0, 0, e)
            w.P = Q
    return e


def plaque_auto(p, sens, h=0.055, l=0.26):
    """Plaque d'immatriculation, posée debout en `p`."""
    f = face(p, (0, sens, 0), (0, 0, 1))
    plaque(f, cadre(-l, l, -h, h, 0.006), 0.012, 'plastique', 'immat', c=0.002, plan='immat', local=0)


# ---------------------------------------------------------------------------
# Peintures.


def peindre_immat(numero, etat, graine):
    """Plaque civile, peinte en (u, v) depuis son milieu."""
    def f(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), np.array((0.90, 0.90, 0.87)), flou)
        t.pose(0.222 - np.abs(u), np.array((30, 62, 140)) / 255)
        _, l = texte(numero, 0.060, ppm=700, flou=flou / 2)
        ecrire(t, numero, 0.060, u, v, -l / 2, -0.030, NOIR, flou=flou / 2)
        if etat != 'neuve':
            t.c *= 0.62 if etat != 'brulee' else 0.25
            t.eclat(0.25 * bruit(q * 40, graine))
        return t.c
    return f


def usure(t, q, etat, graine, bas=0.34, clair=0.3):
    """Ce que le temps ou le feu a fait de la tôle, selon l'état de la voiture."""
    b = lambda e, k: bruit(q * e, graine + k)
    if etat == 'neuve':
        z = np.clip((bas + 0.25 - q[:, 2]) / 0.45, 0, 1) ** 1.6 * (0.30 + 0.22 * b(3.5, 1) + 0.12 * b(15, 2))
        t.c += (BOUE.astype(np.float32) * 0.95 - t.c) * np.clip(z, 0, 0.45)[:, None].astype(np.float32)
        t.eclat(0.020 * b(1.3, 3) + 0.012 * b(28, 4))
        return
    if etat == 'brulee':
        # Tôle recuite : rouille claire, suie autour des ouvertures, cendre blanche sur le dessus.
        c = np.repeat(FER_BRULE[None], len(q), 0)
        k = np.clip(0.5 + 0.8 * b(1.1, 5) + 0.45 * b(4.5, 6), 0, 1)[:, None]
        c = c * (1 - k) + np.array((88, 62, 52)) / 255 * k
        k = np.clip(0.9 * b(0.9, 7) + 0.4 * b(6, 8) - 0.05, 0, 0.85)[:, None]
        c = c * (1 - k) + SUIE * k
        k = np.clip((q[:, 2] - 0.6) * 0.5 + 0.7 * b(1.7, 9) + 0.3 * b(9, 10) - 0.35, 0, 0.55)[:, None]
        c = c * (1 - k) + np.array((158, 148, 138)) / 255 * k
        # Les joints et les ouvertures restent sombres : on garde leur contraste avec la caisse.
        lum = t.c.mean(1, keepdims=True) / clair
        t.c = (c * (0.12 + 0.88 * np.clip(lum, 0, 1.0))).astype(np.float32)
        t.eclat(0.10 * b(34, 11))
        return
    # Des mois dehors : peinture passée, coulures, poussière, rouille aux arêtes, mousse dans les creux.
    t.c += (np.array((150, 142, 126), np.float32) / 255 - t.c) * np.clip(0.22 + 0.14 * b(0.8, 12), 0, 0.5)[:, None].astype(np.float32)
    coulures(t, q[:, 0] + q[:, 1], q[:, 2], graine + 13, 1.3)
    rouiller(t, np.clip(1.5 * b(2.1, 16) + 0.9 * b(8, 17) - 0.95, 0, 0.8))
    z = np.clip((bas + 0.35 - q[:, 2]) / 0.5, 0, 1) ** 1.3 * (0.60 + 0.35 * b(3.5, 1) + 0.2 * b(15, 2))
    t.c += (BOUE.astype(np.float32) * 0.82 - t.c) * np.clip(z, 0, 0.75)[:, None].astype(np.float32)
    k = np.clip(0.9 * b(2.6, 18) + 0.6 * b(11, 19) - 0.62, 0, 0.7) * (q[:, 2] > bas + 0.3)
    t.c += (MOUSSE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
    t.eclat(0.05 * b(30, 20))


def verre(t, d, a, h, etat, graine):
    """Vitre là où `d` < 0 : `a` abscisse (m), `h` hauteur relative. Vue du dehors : habitacle sombre, ciel en haut."""
    bord = np.clip(0.5 - d / t.flou, 0, 1)
    c = np.repeat(VERRE[None].astype(np.float32), len(d), 0)
    if etat == 'neuve':
        c += (CIEL.astype(np.float32) - c) * np.clip(0.10 + 0.62 * np.clip(h, 0, 1) ** 1.8, 0, 1)[:, None].astype(np.float32)
        c *= (1 + 0.16 * np.clip(np.sin(a * 5.5 + h * 3.2 + graine) - 0.35, 0, 1) * 1.6)[:, None].astype(np.float32)
    else:
        c *= 0.42
        # Ce qui reste du vitrage, en dents, au bord de la baie.
        q = np.stack([a, h, 0 * a], 1)
        reste = 0.030 + 0.075 * np.clip(bruit(q * (9, 5, 1), graine) + 0.5 * bruit(q * (31, 17, 1), graine + 1), 0, 1)
        if etat != 'brulee':
            k = np.clip(0.5 + (d + reste) / t.flou, 0, 1)
            f = np.abs(np.sin(a * 60 + 5 * bruit(q * (14, 9, 1), graine + 2)))
            c += ((CIEL * (0.72 + 0.3 * f[:, None])).astype(np.float32) - c) * (k * 0.85)[:, None].astype(np.float32)
    t.c += (c - t.c) * bord[:, None].astype(np.float32)


def peintres_voiture(g, couleur, etat='neuve', graine=5000, numero='FV-318-KD'):
    """Peintres d'un gabarit ; `couleur` de la caisse. Du gabarit : `decor(t, q, ou)`, bandes et inscriptions ; `bas`,
    hauteur sous laquelle la caisse est en plastique brut (tout-terrain)."""
    couleur, decor, bas = np.asarray(couleur, float), g.decor, g.bas
    zb = float(g.T[len(g.T) // 2, 2])
    PORTE = [np.array(p, float) for p in g.portes]

    def fin(t, q, k):
        usure(t, q, etat, graine + 100 * k, zb, couleur.mean())
        return t.c

    def flanc(q, flou):
        x, y, z = q.T
        t = Toile(len(q), couleur, flou)
        for xa in g.essieux:                    # contour des ailes
            r = np.hypot(x - xa, z - g.r)
            if bas:
                t.pose(np.where(z > 0.15, r - g.r - 0.125, 9.0), PLASTIQUE)
            t.trait(r - g.r - 0.062, NOIR, 0.007, 0.55)
        t.pose(z - (bas or zb + 0.075), PLASTIQUE)
        if decor:
            decor(t, q, 'flanc')
        for p in PORTE:
            t.trait(poly(x, z, p), NOIR, 0.0045, 0.85)
        zc = g.lire(x, 'zc')
        for a, b in g.vitrees:                  # joint de vitre
            t.trait(np.where((x > a) & (x < b), z - zc + 0.012, 9.0), NOIR, 0.012, 0.9)
        t.trait(np.where((x > g.x0 + 0.1) & (x < g.x1 - 0.1), z - zb - 0.62 * (zc - zb), 9.0), couleur * 0.6, 0.006, 0.35)
        if g.trappe:
            t.trait(np.where(y * g.trappe[2] > 0, boite(x, z, g.trappe[0] - 0.08, g.trappe[0] + 0.08, g.trappe[1] - 0.07, g.trappe[1] + 0.07, 0.03), 9.0),
                    NOIR, 0.004, 0.7)
        for p in g.panneaux:
            t.trait(poly(x, z, p), couleur * 0.55, 0.009, 0.5)
        if g.finition:
            g.finition(t, q, etat)
        feux(t, x, y, z, 1)
        feux(t, x, y, z, -1)
        return fin(t, q, 1)

    def cote(q, flou):
        x, y, z = q.T
        t = Toile(len(q), couleur, flou)
        zc, za = g.lire(x, 'zc'), g.lire(x, 'za')
        h = np.clip((z - zc) / np.maximum(za - zc, 0.05), 0, 1)
        if decor:
            decor(t, q, 'cote')
        for p in PORTE:
            t.trait(np.where((za - zc > 0.25) & (z < za - 0.03), poly(x, z, p), 9.0), NOIR, 0.0045, 0.85)
        for p in g.panneaux:
            t.trait(poly(x, z, p), couleur * 0.55, 0.009, 0.5)
        zl = np.minimum(za, g.linteau)
        noir = np.maximum(np.maximum(z - zl + 0.030, zc + 0.004 - z), -1.0)
        for a, b in g.vitrees:
            e = np.maximum(noir, np.maximum(a - x, x - b))
            t.pose(e, NOIR)
            for c, d in g.glaces:
                if c >= a - 0.01 and d <= b + 0.01:
                    v = np.maximum(np.maximum(z - zl + 0.052, zc + 0.022 - z), np.maximum(c + 0.012 - x, x - d + 0.012))
                    verre(t, v, x, h, etat, graine + 31)
        if g.finition:
            g.finition(t, q, etat)
        capot(t, x, y, z)
        feux(t, x, y, z, 1)
        feux(t, x, y, z, -1)
        return fin(t, q, 1)

    def capot(t, x, y, z):
        """Joints du capot et du hayon, visibles des deux côtés de l'arête."""
        a = np.abs(y)
        yr = g.lire(x, 'yr')
        t.trait(np.where((x > g.baie[1] + 0.02), a - yr - 0.005, 9.0), NOIR, 0.0045, 0.85)
        t.trait(np.where((x < g.lunette[0] - 0.02) & g.hayon, a - yr - 0.005, 9.0), NOIR, 0.0045, 0.8)

    def toit(q, flou):
        x, y, z = q.T
        t = Toile(len(q), couleur, flou)
        a, yr = np.abs(y), g.lire(x, 'yr')
        if decor:
            decor(t, q, 'toit')
        capot(t, x, y, z)
        for k in g.nervures:                    # plis du capot
            t.trait(np.where(x > g.baie[1] + 0.05, a - k - 0.10 * (g.x1 - x), 9.0), couleur * 0.55, 0.010, 0.4)
        t.trait(np.where(a < yr, x - g.baie[1] - 0.05, 9.0), NOIR, 0.010, 0.8)          # auvent
        for (x0, x1), k in ((g.baie, 1), (g.lunette, 2)):
            if x1 - x0 < 0.05:
                continue
            e = np.maximum(np.maximum(x0 - x, x - x1), a - yr + 0.035)
            t.pose(e, NOIR)
            h = (z - z[(x > x0) & (x < x1)].min(initial=9)) / max(np.ptp(z[(x > x0) & (x < x1)]) if ((x > x0) & (x < x1)).any() else 1, 0.1)
            verre(t, e + 0.022, y, h, etat, graine + 40 + k)
            if etat == 'neuve' and k == 1:      # volant, dossiers et appuie-tête devinés
                for s in (0.36, -0.36):
                    t.pose(np.where(h < 0.85, boite(y - s, h, -0.16, 0.16, 0.30, 0.62, 0.08), 9.0), VERRE * 0.55, 0.6)
                    t.pose(boite(y - s, h, -0.09, 0.09, 0.62, 0.80, 0.05), VERRE * 0.55, 0.6)
            if k == 2 and etat != 'brulee':     # dégivrage
                t.trait(np.where(e < -0.05, np.abs((h * 11) % 1 - 0.5) * 0.05, 9.0), NOIR, 0.001, 0.25)
        if g.toit_vitre:
            c, d = g.toit_vitre
            t.pose(boite(x, y, c, d, -0.40, 0.40, 0.05), NOIR)
        for k in g.pavillon:                    # gouttières de toit
            t.trait(np.where((x < g.baie[0]) & (x > g.lunette[1]), a - k, 9.0), couleur * 0.5, 0.010, 0.55)
        return fin(t, q, 2)

    def feux(t, x, y, z, s):
        a = np.abs(y)
        for P, c, coeur in (g.phares if s > 0 else g.arrieres):
            d = np.where(s * x > (g.x1 - g.debord if s > 0 else -g.x0 - g.debord_ar), poly(a, z, P), 9.0)
            if etat == 'brulee':
                t.pose(d, SUIE * 0.7)
                continue
            casse = 0.45 if etat != 'neuve' else 1.0
            t.pose(d - 0.006, NOIR)
            t.pose(d, np.array(c) * casse)
            m = np.array(P)[:, 1]
            t.c *= np.where(d < 0, 0.72 + 0.4 * np.clip((z - m.min()) / np.ptp(m), 0, 1), 1.0)[:, None].astype(np.float32)
            if coeur:
                m = np.mean(P, 0)
                r = np.hypot(a - m[0], z - m[1])
                t.pose(np.maximum(d + 0.006, r - 0.042), np.array((0.95, 0.95, 0.90)) * casse)
                t.trait(np.maximum(d + 0.006, np.abs(r - 0.046)), NOIR, 0.004, 0.6)
            t.trait(np.where(d < -0.008, np.abs((a * 40) % 1 - 0.5) / 40, 9.0), NOIR, 0.001, 0.18)

    def baies(t, D, y, z, k):
        """Ce que porte une face, du fond vers le dessus : (distance, couleur), None pour une vitre, (-1,) pour un joint."""
        for d, c in D:
            if c is None:
                b = z[d < 0]
                verre(t, d, y, (z - b.min(initial=9)) / max(np.ptp(b), 0.1) if len(b) else 0 * z, etat, graine + k)
            elif c[0] >= 0:
                t.pose(d, c)
            else:
                t.trait(d, NOIR, 0.005, 0.85)

    def avant(q, flou):
        x, y, z = q.T
        a = np.abs(y)
        t = Toile(len(q), couleur, flou)
        if bas:
            t.pose(z - bas - 0.05, PLASTIQUE)
        for P, c in g.calandre:
            d = poly(a, z, P)
            t.pose(d - 0.012, c)
            t.pose(d, NOIR * 0.8)
            t.trait(np.where(d < -0.01, np.abs((z / 0.034) % 1 - 0.5) * 0.034, 9.0), PLASTIQUE * 1.5, 0.004, 0.8)
        if g.devant:
            baies(t, g.devant(a, y, z), y, z, 48)
        if decor:
            decor(t, q, 'avant')
        t.trait(np.where(a < 0.9, z - g.bouclier[0], 9.0), NOIR, 0.004, 0.6)
        feux(t, x, y, z, 1)
        return fin(t, q, 3)

    def arriere(q, flou):
        x, y, z = q.T
        a = np.abs(y)
        t = Toile(len(q), couleur, flou)
        t.pose(z - (bas or zb) - 0.13, PLASTIQUE)
        if decor:
            decor(t, q, 'arriere')
        baies(t, g.derriere(a, y, z), y, z, 47)
        t.trait(np.where(a < 0.95, z - g.bouclier[1], 9.0), NOIR, 0.005, 0.8)
        feux(t, x, y, z, -1)
        return fin(t, q, 4)

    def jante(q, flou):
        h, r, a = q.T
        fond = FER_BRULE * 0.8 if etat == 'brulee' else NOIR
        t = Toile(len(q), fond, flou)
        if etat == 'brulee':
            t.eclat(0.4 * bruit(np.stack([np.cos(a) * r, np.sin(a) * r, h], 1) * 14, graine + 60))
            return t.c
        c = ALU * (1.0 if etat == 'neuve' else 0.72)
        n = g.branches
        e = np.abs((a * n / (2 * math.pi)) % 1 - 0.5) * 2 * math.pi / n * r
        t.pose(np.maximum(e - 0.020 - 0.10 * r, r - g.rj + 0.02), c)
        t.pose(np.abs(r - g.rj + 0.010) - 0.013, c * 1.08)
        t.pose(r - g.rj * 0.27, c * 0.9)
        t.pose(r - g.rj * 0.13, PLASTIQUE)
        p = np.stack([np.cos(a) * r, np.sin(a) * r, h], 1)
        k = np.clip(0.18 + 0.4 * bruit(p * 8, graine + 61), 0, 1) * (0.5 if etat == 'neuve' else 1.1)
        t.c += (BOUE.astype(np.float32) * 0.7 - t.c) * np.clip(k, 0, 0.7)[:, None].astype(np.float32)
        return t.c

    def pneu(q, flou):
        h, r, a = q.T
        t = Toile(len(q), PNEU * 0.95, flou)
        t.trait(r - g.rj - 0.012, PNEU * 0.5, 0.004, 0.8)
        s = a * g.r
        roul = np.abs(h) < g.l * 0.38
        t.pose(np.where(roul & (r > g.r * 0.97), np.abs(np.abs(h) - 0.035) - 0.005, 9.0), PNEU * 0.4)
        t.pose(np.where(roul & (r > g.r * 0.97), np.abs((s / 0.05 + h * 6) % 1 - 0.5) * 0.05 - 0.004, 9.0), PNEU * 0.5, 0.7)
        p = np.stack([np.cos(a) * r, np.sin(a) * r, h], 1)
        k = np.clip((0.12 if etat == 'neuve' else 0.35) + 0.35 * bruit(p * 6, graine + 62), 0, 0.5)
        t.c += (BOUE.astype(np.float32) * 0.8 - t.c) * k[:, None].astype(np.float32)
        return t.c

    if g.poids_lourd:
        jante = peindre_jante(np.array((150, 152, 150)) / 255 * (1 if etat == 'neuve' else 0.6), g.rj, graine + 63, boulons=10, rb=g.rj * 0.56,
                              trous=8, boue=0.4 if etat == 'neuve' else 0.9, rm=g.rj * 0.40)
    noir = gris(PLASTIQUE, graine + 71, 1.4)
    if etat == 'brulee':
        noir = gris(SUIE * 1.3, graine + 72, 3.0)
    return {
        **(g.sortes(etat, graine) if g.sortes else {}),
        'flanc': flanc, 'cote': cote, 'toit': toit, 'avant': avant, 'arriere': arriere, 'jante': jante, 'pneu': pneu,
        'immat': peindre_immat(numero, etat, graine + 70), 'plastique': noir, 'passage': peindre_passage, 'chrome': gris(CHROME * (1 if etat == 'neuve' else 0.6), graine + 73, 1.5),
        'fer': gris(FER_BRULE * 0.7, graine + 74, 4.0), 'caisse': lambda q, flou: fin(Toile(len(q), couleur, flou), q, 5),
        'miroir': gris(np.array((120, 136, 146)) / 255 * (1 if etat == 'neuve' else 0.4), graine + 75),
        'bleu': gris(np.array((24, 60, 170)) / 255, graine + 76), 'feu-orange': peindre_glace(np.array((214, 118, 24)) / 255),
        'verre': lambda q, flou: verre_seul(q, flou, etat, graine), 'debris': gris(SUIE * 1.6, graine + 77, 4.0, 0.12),
    }


def verre_seul(q, flou, etat, graine):
    t = Toile(len(q), VERRE, flou)
    verre(t, np.full(len(q), -1.0), q[:, 0] + q[:, 1], (q[:, 2] - 1.0) / 0.6, 'neuve' if etat == 'neuve' else 'brulee', graine)
    return t.c


# ---------------------------------------------------------------------------
# Construction.


def retro(g, x, z):
    """Rétroviseurs, au pied du montant de pare-brise."""
    y = float(g.lire(x, 'w')) - 0.05
    r = getattr(g, 'retro', 1.0)
    for s in (1, -1):
        c = np.array((x, s * (y + 0.13 * r), z + 0.05 * r))
        t = np.radians(np.linspace(0, 360, 11))
        A = np.array([[(c[0] + d, c[1] + 0.105 * r * k * sp(math.cos(w), 3.4), c[2] + 0.075 * r ** 1.6 * k * sp(math.sin(w), 3.4)) for w in t]
                      for d, k in ((-0.03, 0.0), (-0.03, 1.0), (0.02, 1.0), (0.075, 0.72), (0.09, 0.0))])
        peau(A[1:], 'retro', g.sorte_retro, (1, 5), lisse=False)
        P = np.stack([A[0], A[1]])
        nappe(P, P[..., 1:] - c[1:], 'miroir', 'miroir', (-1, 0, 0), (0, 0), q=P - c)
        barre((x + 0.02, s * (y - 0.03), z), (x + 0.02, s * (y + 0.07 * r), z + 0.02), 0.018, 'plastique', 5)


def essuie_glaces(g):
    x1, x0 = g.baie[1] - 0.02, g.baie[0]
    z = lambda x, y: float(np.interp(abs(y), *np.array(g.section(x))[:3:-1].T)) + 0.016
    for y0, y1 in ((0.05, 0.62), (-0.62, 0.02)):
        k = float(g.lire(x1, 'yr')) / 0.72
        p = [(x1 - 0.05 * i - 0.02, (y0 + (y1 - y0) * i / 3) * k) for i in range(4)]
        tuyau([(x, y, z(x, y)) for x, y in p], 0.007, 'plastique', 4, plan='tube-plastique')


def carrosserie(g):
    essieux = [(xa, g.r, g.r + 0.055) for xa in g.essieux]
    X, y, z = coque([(x, g.section(x)) for x in g.abscisses()], essieux, n=8, epaule=(4, 6), sortes=('flanc', 'cote', 'toit'),
                    bouts=(None, None), plan='caisse', fond=0.52, pas=(3, 2), entier=True, deux=g.deux)
    for i, s, e, sorte, coin in ((-1, 1, g.avant, 'avant', g.coin_avant), (0, -1, g.arriere, 'arriere', g.coin)):
        masque(np.stack([y[i], z[i]], 1), X[i], s, e, sorte, coin)
    zb = float(g.T[:, 2].min()) + 0.03
    w = float(g.T[:, 1].max()) - 0.12
    quad((g.x0 + 0.1, -w, zb), (g.x1 - 0.1, -w, zb), (g.x1 - 0.1, w, zb), (g.x0 + 0.1, w, zb), (0, 0, -1), 'passage', densite=0.15)


def poignees(g):
    for x, z in g.poignees:
        y = float(np.interp(z, *np.array(g.section(x))[:5, ::-1].T))
        for s in (1, -1):
            a, b = np.array((x - 0.08, s * (y + 0.012), z)), np.array((x + 0.08, s * (y + 0.012), z))
            poutre(a, b, 0.024, 0.030, g.sorte_poignee, pas=(0, 0), plan='poignee')


def froisser(n0, f):
    """Déforme les nappes ajoutées depuis la `n0`-ième ; leur peinture suit la tôle."""
    for w in NAPPES[n0:]:
        w.P = f(w.P.reshape(-1, 3)).reshape(w.P.shape)
        if w.sens.ndim > 1:
            w.sens = f(w.sens)


def choc(etat, g, graine):
    """Déformation d'une épave : avant enfoncé ou toit affaissé, bosses partout."""
    def f(P):
        P = P.copy()
        x, y, z = P.T
        b = lambda e, k: bruit(P * e, graine + k)
        haut = np.clip((z - 0.35) / 0.4, 0, 1)
        d = np.stack([0.02 * b(2.4, 1), 0.028 * b(2.8, 2), 0.022 * b(2.6, 3) * haut], 1)
        if etat == 'accidentee':
            k = np.clip((x - (g.essieux[-1] + 0.15)) / (g.x1 - g.essieux[-1] - 0.15), 0, 1.4)   # avant, enfoncé à gauche
            c = 0.55 + 0.45 * np.clip(y / 0.7, -1, 1)
            d[:, 0] -= 0.42 * k ** 1.3 * c
            m = g.hayon * np.clip((x - g.baie[1]) / 0.35, 0, 1) * np.clip((g.x1 + 0.1 - x) / 0.35, 0, 1) * np.clip((z - 0.65) / 0.15, 0, 1)
            d[:, 2] += m * (0.13 * c + 0.05 * b(5.5, 4))
        else:
            m = np.clip((z - g.zt + 0.35) / 0.35, 0, 1) * np.clip(1 - np.abs(x - g.milieu) / 1.3, 0, 1)
            d[:, 2] -= m * (0.085 if etat == 'brulee' else 0.03) * (1 - 0.6 * np.abs(y) / 0.7)
        return P + d
    return f


def voiture(g, etat='neuve', graine=5000):
    """Construit le gabarit `g` dans l'état donné ; les peintres sont ceux de `peintres_voiture`."""
    n0 = len(NAPPES)
    carrosserie(g)
    if etat != 'brulee':
        if g.miroirs:
            retro(g, *g.miroirs)
        if g.baie[1] > g.baie[0]:
            essuie_glaces(g)
        poignees(g)
        plaque_auto((g.x1 + g.plaques[0], 0, g.plaques[1]), 1)
        if len(g.plaques) > 2:
            plaque_auto((g.x0 - g.plaques[2], 0, g.plaques[3]), -1)
    for f in g.extras:
        f(g, etat)
    e = 0.0
    if etat != 'neuve':
        froisser(n0, choc(etat, g, graine + 200))
    n1 = len(NAPPES)
    # Roues : celles de la coque, et celles que le gabarit ajoute (abscisse, bord extérieur, largeur).
    for i, (xa, w, l) in enumerate([(xa, float(g.lire(xa, 'w')) - 0.015, g.l) for xa in g.essieux] + list(g.trains)):
        for s in (1, -1):
            creve = etat != 'neuve' and (i, s) != (0, -1)
            e = max(e, roue_civile(xa, s * (w - l / 2), g.r, l, g.rj, s, creve, etat == 'brulee'))
    if e:                               # la caisse descend avec ses jantes, un peu de travers
        k = 0.012 if etat != 'brulee' else 0.0
        for w in NAPPES[n0:n1]:
            for A in ('P', 'sens'):
                P = getattr(w, A)
                if P.ndim > 1:
                    setattr(w, A, P - np.stack([0 * P[..., 0], 0 * P[..., 0], e - 0.02 + k * (P[..., 1] + 0.4 * P[..., 0])], -1))


# ---------------------------------------------------------------------------
# Gabarits.

BLANC_AUTO, GRIS_AUTO, NOIR_AUTO, BLEU_AUTO, ROUGE_AUTO, VERT_AUTO, SABLE_AUTO = (np.array(c) / 255 for c in (
    (204, 204, 198), (104, 108, 112), (44, 46, 50), (48, 78, 122), (142, 34, 32), (58, 74, 62), (164, 150, 128)))
ROUGE_FEU, BLANC_FEU, ORANGE_FEU = (0.62, 0.07, 0.07), (0.72, 0.75, 0.76), (0.82, 0.42, 0.08)


def porte_avant(x0, x1, zb, zt=2.6):
    return [(x0, zb), (x1, zb), (x1 + 0.02, zb + 0.35), (x1 + 0.02, zt), (x0, zt)]


def porte_arriere(x0, x1, xr, r, zb, zt=2.6):
    """Porte arrière, échancrée par l'aile."""
    a = np.radians(np.linspace(35, 85, 5))
    return [(x1, zb), (x1, zt), (x0, zt), (x0, 0.72)] + [(xr + (r + 0.10) * math.cos(b), r + (r + 0.10) * math.sin(b)) for b in a[::-1]] + [
        (xr + r + 0.12, zb)]


def hayon_simple(z0, z1, w):
    """Lignes d'un hayon sur le masque arrière."""
    def f(a, y, z):
        return [(np.where(z > z0, np.abs(a - w), 9.0), (-1,)), (np.where(a < w, z - z0, 9.0), (-1,)),
                (boite(y, z, -0.30, 0.30, z0 + 0.04, z0 + 0.20, 0.01), np.array((60, 61, 63)) / 255)]
    return f


def portes_arriere(z0, z1, w, vitres=True, l=0.10):
    """Deux battants : milieu, bords, charnières, vitres."""
    def f(a, y, z):
        d = [(np.where((z > z0) & (z < z1), a - 0.004, 9.0), (-1,)), (np.where((z > z0) & (z < z1), a - w, 9.0), (-1,)),
             (np.where(a < w, z - z1, 9.0), (-1,)), (boite(y, z, 0.03, 0.09, z0 + 0.42, z0 + 0.58, 0.01), PLASTIQUE)]
        for k in (0.16, 0.5, 0.84):
            d.append((boite(a, z, w - 0.09, w + 0.03, z0 + k * (z1 - z0) - 0.025, z0 + k * (z1 - z0) + 0.025, 0.01), PLASTIQUE))
        if vitres:
            v = boite(a, z, l, w - 0.13, z1 - 0.62, z1 - 0.12, 0.05)
            d += [(v - 0.02, NOIR), (v, None)]
        return d
    return f


# ---------------------------------------------------------------------------
# Accessoires.


def barres_de_toit(g, etat):
    x0, x1 = g.lunette[1] + 0.12, g.baie[0] - 0.12
    y = float(g.lire(0, 'yr')) - 0.015
    P = [(x, y, float(g.lire(x, 'za')) + (0.045 if x0 < x < x1 else 0.0)) for x in np.linspace(x0, x1, 7)]
    for s in (1, -1):
        tuyau(np.array(P) * (1, s, 1), 0.014, 'plastique', 5, plan='tube-plastique')


def antenne_de_toit(g, etat):
    x = g.lunette[1] + 0.16 if g.hayon else g.x0 + 0.5
    z = float(g.lire(x, 'zm'))
    if etat == 'neuve':
        barre((x, 0, z - 0.01), (x - 0.12, 0, z + 0.19), 0.006, 'plastique', 4)
    tourne((x, 0, z - 0.01), (0, 0, 1), [(0, 0.035), (0.025, 0.022), (0.03, 0.0)], 'plastique', 8, 'embase')


def echappement(g, etat):
    x = g.x0 - 0.05
    tourne((x + 0.25, -0.45, float(g.lire(g.x0, 'zb')) + 0.02), (-1, 0, 0), [(0, 0.0), (0, 0.030), (0.30, 0.030), (0.30, 0.024), (0.2, 0.0)], 'fer', 8, 'pot')


def rampe(l, x):
    """Rampe de feux bleus, au-dessus du pare-brise."""
    def f(g, etat):
        z = float(g.lire(x, 'zm')) + 0.015
        p = repere((x, 0, z))
        pave(p, -0.10, 0.10, -l, l, 0.0, 0.03, 'plastique', plan='rampe-bas')
        for a, b, sorte in ((-l, -l * 0.42, 'bleu'), (-l * 0.40, l * 0.40, 'plastique'), (l * 0.42, l, 'bleu')):
            loft([(z + 0.03, rectangle(x - 0.10, x + 0.10, a, b)), (z + 0.09, rectangle(x - 0.09, x + 0.09, a + 0.01, b - 0.01)),
                  (z + 0.115, rectangle(x - 0.05, x + 0.05, a + 0.03, b - 0.03))], sorte, sorte, plan='rampe-' + sorte)
        for s in (1, -1):
            barre((x, s * l * 0.8, z - 0.06), (x, s * l * 0.8, z + 0.01), 0.02, 'plastique', 5)
    return f


def galerie(g, etat):
    """Galerie d'artisan et son échelle."""
    x0, x1 = g.x0 + 0.25, 0.15
    y, z = 0.66, float(g.lire(-1.0, 'zm')) + 0.10
    for x in np.linspace(x0, x1, 4):
        barre((x, -y, z), (x, y, z), 0.016, 'chrome', 5)
        for s in (1, -1):
            barre((x, s * y, z), (x, s * (y + 0.03), z - 0.16), 0.014, 'chrome', 5)
    for s in (1, -1):
        barre((x0 - 0.05, s * y, z), (x1 + 0.05, s * y, z), 0.016, 'chrome', 5)
    if etat == 'neuve':
        for v in (-0.10, 0.26):
            poutre((x0 - 0.2, v, z + 0.045), (x1 + 0.1, v, z + 0.045), 0.024, 0.06, 'chrome', pas=(0, 0), plan='montant')
        for x in np.arange(x0 - 0.05, x1, 0.28):
            barre((x, -0.10, z + 0.045), (x, 0.26, z + 0.045), 0.014, 'chrome', 5)


# ---------------------------------------------------------------------------
# Livrées.

BLEU_GEND = np.array((22, 52, 98)) / 255
BLEU_AMB = np.array((26, 74, 160)) / 255


def flancs(x, y):
    """Abscisse de lecture d'une inscription sur le flanc : vers l'arrière à gauche, vers l'avant à droite."""
    return np.where(y > 0, -x, x)


def livree_gendarmerie(z0, h, x0):
    """Bandes blanche et rouge au flanc, inscription blanche, chevrons à l'arrière."""
    def f(t, q, ou):
        x, y, z = q.T
        if ou in ('flanc', 'cote'):
            a = flancs(x, y)
            t.pose(np.abs(z - z0 + 0.105 * h / 0.1) - 0.018, BLANC_FR)
            t.pose(np.abs(z - z0 + 0.145 * h / 0.1) - 0.010, ROUGE_FR)
            _, l = texte('GENDARMERIE', h, ppm=300, flou=t.flou / 2)
            m = flancs(np.array([x0]), np.array([1.0]))[0]
            ecrire(t, 'GENDARMERIE', h, a, z, np.where(y > 0, m, -m) - l / 2, z0 - h / 2, BLANC_FR, flou=t.flou / 2)
        elif ou == 'arriere':
            _, l = texte('GENDARMERIE', h * 0.8, ppm=300, flou=t.flou / 2)
            ecrire(t, 'GENDARMERIE', h * 0.8, -y, z, -l / 2, z0 + 0.02, BLANC_FR, flou=t.flou / 2)
        elif ou == 'avant':
            t.pose(np.abs(z - 0.52) - 0.012, BLANC_FR)
        elif ou == 'toit':
            t.pose(np.where(x > 1.2, np.abs(np.abs(y) - 0.40) - 0.05, 9.0), BLANC_FR)
    return f


def livree_ambulance(t, q, ou):
    """Blanche, bande bleue, croix à six branches."""
    x, y, z = q.T
    if ou in ('flanc', 'cote'):
        a = flancs(x, y)
        t.pose(np.abs(z - 1.02) - 0.085, BLEU_AMB)
        t.pose(np.abs(z - 0.885) - 0.014, (0.80, 0.42, 0.08))
        u, v = x + 1.0, z - 1.76
        d = np.min([np.maximum(np.abs(u * math.cos(k) + v * math.sin(k)) - 0.052, np.abs(-u * math.sin(k) + v * math.cos(k)) - 0.21)
                    for k in np.radians((0, 60, 120))], axis=0)
        t.pose(d, BLEU_AMB)
        _, l = texte('AMBULANCE', 0.20, ppm=300, flou=t.flou / 2)
        ecrire(t, 'AMBULANCE', 0.20, a, z, np.where(y > 0, 1.05, -1.05) - l / 2, 1.30, BLEU_AMB, flou=t.flou / 2)
    elif ou == 'toit':
        t.pose(np.where(x > 2.0, np.abs(y) - 0.30, 9.0), BLEU_AMB)
    elif ou == 'arriere':
        t.pose(np.abs(z - 1.02) - 0.085, BLEU_AMB)


# ---------------------------------------------------------------------------
# Gabarits.

COMMUN = dict(nervures=(0.30,), pavillon=(), toit_vitre=None, hayon=True, sorte_retro='caisse', sorte_poignee='caisse',
              branches=5, poids_lourd=False, linteau=9.0, panneaux=(), trappe=None, deux=False, coin_avant=4, trains=(), finition=None, devant=None, sortes=None, debord=0.24, debord_ar=0.16,
              extras=(antenne_de_toit, echappement), decor=None, bas=None)

CITADINE = Gabarit([
    (1.78, 0.800, 0.21, 0.665, 0.60, 0.715, 0.735),
    (1.45, 0.850, 0.19, 0.760, 0.64, 0.815, 0.840),
    (1.02, 0.865, 0.18, 0.880, 0.69, 0.935, 0.970),
    (0.30, 0.870, 0.18, 0.905, 0.575, 1.360, 1.410),
    (-0.40, 0.870, 0.18, 0.935, 0.585, 1.405, 1.455),
    (-1.20, 0.862, 0.19, 0.970, 0.560, 1.370, 1.420),
    (-1.46, 0.850, 0.21, 0.985, 0.545, 1.320, 1.370),
    (-1.80, 0.815, 0.25, 0.960, 0.640, 0.985, 1.010)],
    [(0, 0.10), (0.18, 0.21), (0.45, 0.235), (0.62, 0.20), (0.82, 0.13), (1, 0.0)],
    [(0, 0.06), (0.15, 0.17), (0.38, 0.19), (0.44, 0.13), (0.80, 0.08), (1, 0.0)], 0.31, 0.20, 0.205,
    essieux=(-1.25, 1.24), portes=[porte_avant(0.0, 0.94, 0.27), porte_arriere(-0.98, 0.0, -1.25, 0.31, 0.27)],
    vitrees=[(-1.36, 0.96)], glaces=[(-1.33, -0.94), (-0.90, -0.05), (0.03, 0.94)], baie=(0.30, 1.00), lunette=(-1.80, -1.46),
    phares=[([(0.40, 0.60), (0.80, 0.665), (0.86, 0.70), (0.86, 0.60), (0.72, 0.555), (0.46, 0.545)], BLANC_FEU, True),
            ([(0.62, 0.30), (0.70, 0.30), (0.70, 0.36), (0.62, 0.36)], BLANC_FEU, False)],
    arrieres=[([(0.60, 0.70), (0.87, 0.68), (0.87, 0.92), (0.66, 0.93)], ROUGE_FEU, True)],
    calandre=[([(-0.1, 0.27), (0.46, 0.27), (0.54, 0.40), (-0.1, 0.40)], PLASTIQUE), ([(-0.1, 0.56), (0.36, 0.565), (0.38, 0.60), (-0.1, 0.60)], CHROME)],
    bouclier=(0.50, 0.555), derriere=hayon_simple(0.555, 1.0, 0.58), poignees=[(0.12, 0.80), (-0.84, 0.82)], miroirs=(0.80, 0.93),
    plaques=(0.245, 0.46, 0.135, 0.68), zt=1.45, milieu=-0.4, trappe=(-1.42, 0.78, -1))

BERLINE = Gabarit([
    (2.10, 0.840, 0.20, 0.670, 0.64, 0.715, 0.735),
    (1.70, 0.900, 0.18, 0.775, 0.68, 0.825, 0.850),
    (1.15, 0.915, 0.17, 0.900, 0.72, 0.945, 0.980),
    (0.35, 0.920, 0.17, 0.925, 0.585, 1.335, 1.385),
    (-0.35, 0.920, 0.17, 0.950, 0.590, 1.385, 1.435),
    (-1.05, 0.915, 0.18, 0.975, 0.565, 1.340, 1.390),
    (-1.78, 0.900, 0.20, 1.000, 0.690, 1.030, 1.060),
    (-2.12, 0.850, 0.24, 0.960, 0.660, 0.985, 1.005)],
    [(0, 0.10), (0.18, 0.20), (0.45, 0.225), (0.62, 0.20), (0.82, 0.13), (1, 0.0)],
    [(0, 0.06), (0.15, 0.17), (0.38, 0.19), (0.46, 0.14), (0.80, 0.09), (1, 0.0)], 0.33, 0.215, 0.225,
    essieux=(-1.42, 1.42), portes=[porte_avant(0.02, 1.06, 0.27), porte_arriere(-0.97, 0.02, -1.42, 0.33, 0.27)],
    vitrees=[(-1.22, 1.08)], glaces=[(-1.19, -0.94), (-0.90, -0.03), (0.05, 1.06)], baie=(0.35, 1.13), lunette=(-1.78, -1.05),
    phares=[([(0.42, 0.61), (0.82, 0.665), (0.91, 0.69), (0.91, 0.61), (0.74, 0.555), (0.44, 0.555)], BLANC_FEU, True),
            ([(0.58, 0.28), (0.72, 0.29), (0.72, 0.34), (0.58, 0.34)], BLANC_FEU, False)],
    arrieres=[([(0.50, 0.74), (0.92, 0.72), (0.92, 0.88), (0.50, 0.86)], ROUGE_FEU, False),
              ([(0.60, 0.77), (0.74, 0.77), (0.74, 0.84), (0.60, 0.84)], BLANC_FEU, False)],
    calandre=[([(-0.1, 0.25), (0.50, 0.25), (0.56, 0.36), (-0.1, 0.36)], PLASTIQUE),
              ([(-0.1, 0.53), (0.34, 0.53), (0.38, 0.655), (-0.1, 0.67)], CHROME)],
    bouclier=(0.50, 0.57), derriere=hayon_simple(0.575, 1.0, 0.64), poignees=[(0.16, 0.81), (-0.82, 0.83)], miroirs=(0.92, 0.95),
    plaques=(0.235, 0.44, 0.145, 0.68), zt=1.43, milieu=-0.35, trappe=(-1.72, 0.80, -1), branches=7)

BREAK = BERLINE.variante(
    arriere=[(0, 0.06), (0.15, 0.16), (0.38, 0.18), (0.46, 0.13), (0.80, 0.08), (1, 0.0)],
    vitrees=[(-1.93, 1.08)], glaces=[(-1.90, -0.98), (-0.94, -0.03), (0.05, 1.06)], lunette=(-2.16, -1.96),
    arrieres=[([(0.62, 0.70), (0.92, 0.70), (0.92, 0.98), (0.70, 0.98)], ROUGE_FEU, True)],
    plaques=(0.235, 0.44, 0.125, 0.70), milieu=-0.7, trappe=(-1.80, 0.80, -1),
    extras=(barres_de_toit, antenne_de_toit, echappement), branches=5)
BREAK.T = np.array(sorted([tuple(r) for r in BERLINE.T if r[0] > -1.0] + [
    (-1.05, 0.915, 0.18, 0.970, 0.585, 1.375, 1.425),
    (-1.72, 0.908, 0.19, 0.990, 0.570, 1.350, 1.400),
    (-1.96, 0.898, 0.20, 1.000, 0.555, 1.310, 1.360),
    (-2.16, 0.860, 0.25, 0.985, 0.640, 1.010, 1.035)]))
BREAK.x0 = -2.16

SUV = Gabarit([
    (2.00, 0.860, 0.29, 0.800, 0.66, 0.870, 0.895),
    (1.62, 0.920, 0.25, 0.930, 0.70, 0.995, 1.025),
    (1.12, 0.935, 0.24, 1.030, 0.74, 1.090, 1.130),
    (0.46, 0.940, 0.24, 1.055, 0.615, 1.530, 1.580),
    (-0.35, 0.940, 0.24, 1.080, 0.625, 1.595, 1.650),
    (-1.30, 0.935, 0.24, 1.110, 0.605, 1.560, 1.615),
    (-1.74, 0.925, 0.26, 1.130, 0.590, 1.500, 1.550),
    (-2.02, 0.885, 0.31, 1.110, 0.680, 1.140, 1.170)],
    [(0, 0.09), (0.15, 0.20), (0.45, 0.225), (0.65, 0.21), (0.85, 0.15), (1, 0.0)],
    [(0, 0.07), (0.15, 0.17), (0.36, 0.19), (0.44, 0.13), (0.80, 0.08), (1, 0.0)], 0.365, 0.235, 0.24,
    essieux=(-1.34, 1.33), portes=[porte_avant(0.03, 1.04, 0.34), porte_arriere(-0.95, 0.03, -1.34, 0.365, 0.34)],
    vitrees=[(-1.70, 1.06)], glaces=[(-1.66, -0.96), (-0.92, -0.02), (0.06, 1.04)], baie=(0.46, 1.10), lunette=(-2.02, -1.74),
    phares=[([(0.40, 0.735), (0.84, 0.79), (0.93, 0.80), (0.93, 0.74), (0.72, 0.69), (0.42, 0.69)], BLANC_FEU, False),
            ([(0.60, 0.50), (0.78, 0.50), (0.78, 0.62), (0.60, 0.62)], BLANC_FEU, True)],
    arrieres=[([(0.52, 0.86), (0.95, 0.84), (0.95, 1.05), (0.60, 1.05)], ROUGE_FEU, True)],
    calandre=[([(-0.1, 0.34), (0.50, 0.34), (0.54, 0.46), (-0.1, 0.46)], PLASTIQUE), ([(-0.1, 0.64), (0.34, 0.64), (0.38, 0.79), (-0.1, 0.80)], CHROME)],
    bouclier=(0.60, 0.64), derriere=hayon_simple(0.65, 1.15, 0.64), poignees=[(0.17, 0.93), (-0.80, 0.95)], miroirs=(0.92, 1.08),
    plaques=(0.235, 0.55, 0.135, 0.78), zt=1.64, milieu=-0.4, trappe=(-1.62, 0.90, -1), bas=0.40,
    extras=(barres_de_toit, antenne_de_toit, echappement))

FOURGONNETTE = Gabarit([
    (1.92, 0.840, 0.25, 0.780, 0.66, 0.850, 0.875),
    (1.60, 0.900, 0.21, 0.930, 0.70, 1.000, 1.030),
    (1.25, 0.915, 0.20, 1.050, 0.75, 1.120, 1.160),
    (0.62, 0.920, 0.20, 1.075, 0.685, 1.660, 1.710),
    (0.20, 0.920, 0.20, 1.085, 0.715, 1.745, 1.800),
    (-1.80, 0.920, 0.21, 1.100, 0.730, 1.745, 1.800),
    (-2.10, 0.905, 0.25, 1.100, 0.715, 1.705, 1.760)],
    [(0, 0.10), (0.15, 0.19), (0.45, 0.215), (0.65, 0.19), (0.85, 0.12), (1, 0.0)],
    [(0, 0.08), (0.05, 0.12), (0.17, 0.12), (0.19, 0.04), (0.9, 0.035), (1, 0.0)], 0.325, 0.205, 0.205, coin=6,
    essieux=(-1.33, 1.33), portes=[porte_avant(0.10, 1.10, 0.29), [(-0.92, 0.29), (0.10, 0.29), (0.10, 1.66), (-0.92, 1.66)]],
    vitrees=[(0.14, 1.14)], glaces=[(0.17, 1.12)], baie=(0.62, 1.22), lunette=(-3.0, -3.0),
    phares=[([(0.42, 0.66), (0.80, 0.70), (0.92, 0.78), (0.92, 0.66), (0.72, 0.58), (0.46, 0.58)], BLANC_FEU, True)],
    arrieres=[([(0.80, 0.72), (1.0, 0.72), (1.0, 1.24), (0.80, 1.24)], ROUGE_FEU, True)],
    calandre=[([(-0.1, 0.31), (0.50, 0.31), (0.54, 0.43), (-0.1, 0.43)], PLASTIQUE), ([(-0.1, 0.60), (0.34, 0.60), (0.36, 0.68), (-0.1, 0.68)], PLASTIQUE)],
    bouclier=(0.53, 0.50), derriere=portes_arriere(0.50, 1.68, 0.77), poignees=[(0.24, 0.92), (-0.80, 0.94)], miroirs=(1.02, 1.09),
    plaques=(0.225, 0.50, 0.125, 0.40), zt=1.78, milieu=-0.6, trappe=(-1.72, 0.92, -1),
    panneaux=[[(-1.95, 1.20), (-1.02, 1.20), (-1.02, 1.60), (-1.95, 1.60)], [(-0.84, 1.20), (0.02, 1.20), (0.02, 1.58), (-0.84, 1.58)]],
    hayon=False, linteau=1.62, pavillon=(0.60,), sorte_retro='plastique', sorte_poignee='plastique', debord_ar=0.05,
    branches=8, extras=(galerie, echappement))

FOURGON = Gabarit([
    (2.50, 0.920, 0.31, 0.930, 0.74, 1.010, 1.045),
    (2.26, 0.980, 0.29, 1.110, 0.80, 1.195, 1.235),
    (1.98, 1.000, 0.28, 1.240, 0.86, 1.330, 1.380),
    (1.22, 1.020, 0.28, 1.280, 0.80, 2.180, 2.250),
    (0.75, 1.020, 0.28, 1.300, 0.82, 2.420, 2.490),
    (-2.45, 1.020, 0.29, 1.320, 0.83, 2.430, 2.500),
    (-2.74, 1.005, 0.33, 1.320, 0.82, 2.395, 2.460)],
    [(0, 0.12), (0.15, 0.22), (0.45, 0.245), (0.62, 0.21), (0.85, 0.12), (1, 0.0)],
    [(0, 0.09), (0.04, 0.13), (0.115, 0.13), (0.13, 0.04), (0.93, 0.035), (1, 0.0)], 0.35, 0.225, 0.215, rond=0.08, coin=6,
    essieux=(-1.62, 1.70), portes=[porte_avant(0.86, 1.92, 0.40, 2.02), [(-0.52, 0.40), (0.78, 0.40), (0.78, 2.22), (-0.52, 2.22)]],
    vitrees=[(0.90, 1.96)], glaces=[(0.94, 1.94)], baie=(1.22, 1.96), lunette=(-3.5, -3.5),
    phares=[([(0.46, 0.80), (0.84, 0.86), (1.0, 0.98), (1.0, 0.82), (0.78, 0.68), (0.50, 0.68)], BLANC_FEU, True)],
    arrieres=[([(0.885, 0.70), (1.1, 0.70), (1.1, 1.30), (0.885, 1.30)], ROUGE_FEU, True)],
    calandre=[([(-0.1, 0.38), (0.54, 0.38), (0.58, 0.54), (-0.1, 0.54)], PLASTIQUE), ([(-0.1, 0.70), (0.38, 0.70), (0.42, 0.86), (-0.1, 0.86)], PLASTIQUE)],
    bouclier=(0.62, 0.56), derriere=portes_arriere(0.57, 2.28, 0.85), poignees=[(1.0, 1.10), (0.62, 1.12)], miroirs=(1.70, 1.32), retro=1.55,
    plaques=(0.255, 0.60, 0.135, 0.46), zt=2.48, milieu=-0.8, trappe=(0.80, 0.80, 1),
    panneaux=[[(-2.55, 1.45), (-1.50, 1.45), (-1.50, 2.22), (-2.55, 2.22)], [(-1.38, 1.45), (-0.62, 1.45), (-0.62, 2.22), (-1.38, 2.22)],
              [(-0.42, 1.45), (0.68, 1.45), (0.68, 2.12), (-0.42, 2.12)], [(-1.10, 0.60), (-0.62, 0.60), (-0.62, 1.22), (-1.10, 1.22)]],
    hayon=False, linteau=1.94, pavillon=(0.25, 0.65), sorte_retro='plastique', sorte_poignee='plastique',
    debord_ar=0.05, branches=8, extras=(echappement,))

PATROUILLE = BREAK.variante(deux=True, decor=livree_gendarmerie(0.70, 0.115, 0.05), extras=(rampe(0.52, 0.12), antenne_de_toit, echappement))
FOURGON_GEND = FOURGON.variante(deux=True, decor=livree_gendarmerie(1.02, 0.17, -0.25), extras=(rampe(0.62, 0.92), echappement),
                                vitrees=[(0.90, 1.96), (-0.42, 0.68), (-1.38, -0.62)], glaces=[(0.94, 1.94), (-0.38, 0.64), (-1.34, -0.66)],
                                panneaux=FOURGON.panneaux[:1])
AMBULANCE = FOURGON.variante(deux=True, decor=livree_ambulance, extras=(rampe(0.62, 0.92), rampe(0.62, -2.35), echappement),
                             vitrees=[(0.90, 1.96), (0.02, 0.68)], glaces=[(0.94, 1.94), (0.06, 0.64)], panneaux=())

# nom -> (gabarit, couleur, état de l'épave, sa couleur, immatriculation)
GABARITS = {
    'citadine': (CITADINE, BLEU_AUTO, 'brulee', BLEU_AUTO, 'DK-428-LM'),
    'berline': (BERLINE, GRIS_AUTO, 'abandonnee', NOIR_AUTO, 'EW-706-QB'),
    'break': (BREAK, BLANC_AUTO, 'accidentee', ROUGE_AUTO, 'FV-318-KD'),
    'suv': (SUV, VERT_AUTO, 'abandonnee', BLANC_AUTO, 'GH-592-TR'),
    'fourgonnette': (FOURGONNETTE, BLANC_AUTO, 'accidentee', SABLE_AUTO, 'CS-247-VN'),
    'fourgon': (FOURGON, BLANC_AUTO, 'brulee', BLANC_AUTO, 'FB-863-JX'),
    'voiture-gendarmerie': (PATROUILLE, BLEU_GEND, None, None, 'GN-117-AB'),
    'fourgon-gendarmerie': (FOURGON_GEND, BLEU_GEND, None, None, 'GN-204-CD'),
    'ambulance': (AMBULANCE, BLANC_AUTO, 'abandonnee', BLANC_AUTO, 'EL-015-SM'),
}


def neuve(nom, table=GABARITS):
    def f():
        g, c, _, _, n = table[nom]
        voiture(g)
        return peintres_voiture(g, c, 'neuve', 5000 + len(nom) * 37, n)
    return f


def epave(nom, table=GABARITS):
    def f():
        g, _, etat, c, n = table[nom]
        graine = 5400 + len(nom) * 53
        voiture(g, etat, graine)
        return peintres_voiture(g, c, etat, graine, n)
    return f

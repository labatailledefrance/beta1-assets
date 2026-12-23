# Toiles d'une base (E-01) : tente, hôpital de campagne, filet de camouflage. Importé par
# constructions.py. Ne se lance pas seul.
#
# Chaque fonction construit un modèle dans l'emprise de son type (mod `base`,
# constructions/*.toml), cordes et piquets compris, et rend ses peintres.
import math
import numpy as np

from formes import *

TOILE = np.array((112, 105, 78)) / 255
TOIT = np.array((134, 127, 98)) / 255
CORDE = np.array((186, 174, 142)) / 255
TERRE = np.array((112, 92, 66)) / 255
ABRI = np.array((152, 138, 108)) / 255      # beige des véhicules récents de l'armée de Terre
CROIX = np.array((186, 30, 36)) / 255
BLANC = np.array((222, 221, 214)) / 255
OLIVE = np.array((82, 86, 60)) / 255


# ---------------------------------------------------------------------------
# Peintures.


def salir(t, z, p, graine, haut=0.5, force=0.8):
    """Boue et poussière remontées du sol jusqu'à `haut`, par éclaboussures."""
    k = np.clip(1 - z / (haut * (1 + 0.6 * bruit(p * 2.2, graine))), 0, 1) ** 1.4
    k = k * (0.75 + 0.35 * bruit(p * 9.0, graine + 1))
    t.c += (TERRE.astype(np.float32) - t.c) * np.clip(k * force, 0, 0.85)[:, None].astype(np.float32)


def croix(t, a, b, a0, b0, cote):
    """Croix rouge sur un carré blanc de `cote`, centrée en (a0, b0)."""
    a, b = np.abs(a - a0), np.abs(b - b0)
    t.pose(np.maximum(a, b) - cote / 2, BLANC, 0.94)
    l, e = cote * 0.37, cote * 0.125
    t.pose(np.minimum(np.maximum(a - l, b - e), np.maximum(b - l, a - e)), CROIX, 0.94)


def peindre_paroi(graine, travee, fenetres=(), signes=(), couleur=TOILE):
    """Paroi de toile : q = (abscisse, hauteur, pan). `fenetres`, `signes` : (pan, abscisse, hauteur, …)."""
    def f(q, flou):
        x, z, k = q.T
        k = np.round(k)
        t = Toile(len(q), couleur, flou)
        p = np.stack([x + 17.3 * k, z, 0 * x + k * 3.7], 1)
        # Lés cousus, plis pendus aux attaches, trame.
        t.eclat(0.10 * bruit(p * (0.5, 0.5, 1), graine) + 0.05 * bruit(p * (5.5, 0.7, 1), graine + 1)
                + 0.04 * bruit(p * (14, 2.2, 1), graine + 2) + 0.03 * bruit(p * 40.0, graine + 3))
        u = x / travee - np.round(x / travee)
        t.eclat(0.07 * np.sin(u * 2 * math.pi * 3 + 5 * np.abs(u) * z) * np.clip(z - 0.8, 0, 1))
        v = (x / 1.32 - np.round(x / 1.32)) * 1.32
        t.trait(np.abs(v) - 0.014, JOINT * 0.7, l=0.004, force=0.35)
        t.eclat(np.where(np.abs(v) < 0.014, 0.05, 0.0))
        t.trait(z - 0.34, JOINT * 0.7, l=0.006, force=0.35)
        t.eclat(np.where(z < 0.34, -0.07, 0.0))
        coulures(t, p[:, 0], z, graine + 5, 0.9, rouille=0.0)
        for n, a, b, l, h in fenetres:
            d = np.where(k == n, boite(x, z, a - l / 2, a + l / 2, b - h / 2, b + h / 2, 0.05), 9.0)
            t.pose(d - 0.075, couleur * 1.16)
            t.trait(d - 0.07, JOINT * 0.7, l=0.005, force=0.5)
            t.pose(d, np.array((46, 50, 48)) / 255)
            c = np.clip(0.5 - (d + 0.02) / flou, 0, 1) * np.clip(0.1 + 0.32 * (z - b + h / 2) / h
                                                                + 0.1 * np.sin((x + z) * 5), 0, 1)
            t.c += (np.array((146, 158, 160), np.float32) / 255 - t.c) * c[:, None].astype(np.float32)
            m = np.minimum(np.abs(x - a), np.abs(z - b)) - 0.011
            t.pose(np.maximum(m, d), couleur * 0.92)
        for n, a, b, cote in signes:
            croix(t, np.where(k == n, x, 99.0), z, a, b, cote)
        salir(t, z, p, graine + 7)
        return t.c
    return f


def peindre_toile_toit(graine, travee, plaque=None, signes=(), couleur=TOIT):
    """Toit de toile enduite, lustré par la pluie : q = (abscisse, descente depuis le faîte, pan)."""
    def f(q, flou):
        x, s, k = q.T
        t = Toile(len(q), couleur, flou)
        p = np.stack([x + 9.1 * k, s, 0 * x + k * 5.1], 1)
        t.eclat(0.09 * bruit(p * 0.55, graine) + 0.06 * bruit(p * (5.0, 0.8, 1), graine + 1)
                + 0.03 * bruit(p * (16, 3.0, 1), graine + 2) + 0.025 * bruit(p * 42.0, graine + 3))
        u = np.abs(x / travee - np.round(x / travee)) * travee
        t.eclat(0.1 * np.exp(-(u / 0.05) ** 2) - 0.07 * np.exp(-((u - 0.16) / 0.09) ** 2))      # arceau sous la toile
        v = (x / 1.32 - np.round(x / 1.32)) * 1.32
        t.trait(np.abs(v) - 0.016, JOINT * 0.8, l=0.004, force=0.35)
        t.trait(s - 0.16, JOINT * 0.8, l=0.005, force=0.4)
        t.eclat(np.where(s < 0.16, 0.05, 0.0))
        # Eau qui a séché en auréoles, mousse et poussière vers l'égout.
        t.eclat(-0.12 * np.clip(bruit(p * (1.1, 0.5, 1), graine + 4) - 0.2, 0, 1))
        c = np.clip(bruit(p * (2.0, 0.9, 1), graine + 5) - 0.15, 0, 1) * np.clip(s - 0.7, 0, 1) * 0.55
        t.c += (np.array((92, 96, 66), np.float32) / 255 - t.c) * c[:, None].astype(np.float32)
        for a, b, n in ((1.05, 0.9, 0), (-1.75, 0.55, 1)):                                      # rustines
            d = np.where(np.round(k) == n, boite(x, s, a, a + 0.34, b, b + 0.24, 0.03), 9.0)
            t.pose(d, couleur * 0.86, 0.8)
            t.trait(d + 0.012, JOINT * 0.7, l=0.004, force=0.5)
        if plaque:
            d = np.where(np.round(k) == plaque[2], boite(x, s, plaque[0] - 0.2, plaque[0] + 0.2, plaque[1] - 0.2,
                                                         plaque[1] + 0.2, 0.02), 9.0)
            t.pose(d, np.array((132, 134, 132)) / 255)
            t.eclat(np.where(d < 0.25, -0.35 * np.exp(-np.hypot(x - plaque[0], s - plaque[1]) / 0.14), 0))
        for a, b, cote in signes:
            croix(t, x, s, a, b, cote)
            t.eclat(np.where(np.abs(x - a) < cote, 0.05 * bruit(p * (5.0, 0.9, 1), graine + 6), 0))
        return t.c
    return f


def peindre_interieur(q, flou):
    """Intérieur vu par la porte : la nuit gagne en trois pas."""
    d, y, z = q.T
    t = Toile(len(q), TOILE * 0.62, flou)
    t.trait((y / 0.24 - np.round(y / 0.24)) * 0.24, NOIR, l=0.008, force=np.where(z < 0.03, 0.6, 0.0))
    t.eclat(0.12 * bruit(q * 6.0, 301))
    t.eclat(-0.88 * np.clip(d / 1.3, 0, 1) ** 0.7)
    return t.c


def peindre_terre(q, flou):
    t = Toile(len(q), TERRE, flou)
    t.eclat(0.22 * bruit(q * 3.0, 311) + 0.16 * bruit(q * 11.0, 312) + 0.1 * bruit(q * 36.0, 313))
    c = np.clip(bruit(q * 14.0, 314) - 0.5, 0, 1) * 1.6                                         # cailloux
    t.c += (np.array((160, 152, 136), np.float32) / 255 - t.c) * np.clip(c, 0, 0.8)[:, None].astype(np.float32)
    return t.c


def pieces_de_toile(graine):
    return {'corde': gris(CORDE, graine, 1.6), 'rouleau': gris(TOILE * 1.04, graine + 2, 2.0),
            'piquet': gris(np.array((112, 112, 106)) / 255, graine + 4, 1.8), 'terre': peindre_terre,
            'interieur': peindre_interieur, 'planche': gris(np.array((138, 116, 84)) / 255, graine + 6, 2.4, 0.09),
            'metal': gris(np.array((120, 122, 120)) / 255, graine + 8, 2.0),
            'rouge': gris(np.array((170, 34, 30)) / 255, graine + 10, 1.4),
            'olive': gris(OLIVE, graine + 12, 1.8), 'noir': gris(NOIR * 1.5, graine + 14, 1.4)}


# ---------------------------------------------------------------------------
# Tente à deux pans, faîte le long de X.


class Tente:
    """De x0 à x1, axe en `yc` ; `b` : demi-largeur au sol ; `egout` : (demi-largeur, hauteur) au bas du
    toit ; `faite` : hauteur du faîte ; `n` travées."""

    def __init__(self, x0, x1, yc, b, egout, faite, n):
        self.x0, self.x1, self.yc, self.b, self.faite, self.n = x0, x1, yc, b, faite, n
        self.ye, self.ze = egout
        self.travee = (x1 - x0) / n

    def creux(self, x):
        """0 sur un arceau, 1 au milieu de la travée."""
        return np.abs(np.sin((np.asarray(x, float) - self.x0) * math.pi / self.travee))

    def toit(self, x, t):
        """(y, z) du toit, `t` de 0 (faîte) à 1 (égout), et au-delà pour le débord."""
        c = self.creux(x)
        z = self.faite + (self.ze - self.faite) * t - 0.03 * c - 0.055 * c * np.sin(math.pi * np.clip(t, 0, 1))
        return self.ye * t + 0 * c, z - 0.02 * c * t

    def paroi(self, x, t):
        """(y, z) de la paroi, `t` de 0 (égout) à 1 (sol)."""
        c = self.creux(x)
        return self.ye + (self.b - self.ye) * t - 0.055 * c * math.sin(math.pi * t), (self.ze - 0.02 * c) * (1 - t)

    def batir(self, portes, debord=0.09):
        """Toits, parois, pignons ; `portes` : largeur et hauteur de l'ouverture du pignon avant, arrière (ou None)."""
        m = 6 * self.n
        X = np.linspace(self.x0, self.x1, m + 1)
        l = math.hypot(self.ye, self.faite - self.ze)
        for k, s in enumerate((1, -1)):
            T = np.append(np.linspace(0, 1, 7), 1 + debord / l)
            P, Q = np.zeros((m + 1, len(T) + 1, 3)), np.zeros((m + 1, len(T) + 1, 3))
            Xt = X + np.where(X == X[0], -debord, np.where(X == X[-1], debord, 0))
            for j, t in enumerate(T):
                y, z = self.toit(X, t)
                P[:, j] = np.stack([Xt, self.yc + s * y, z], 1)
                Q[:, j] = np.stack([Xt, 0 * Xt + t * l, 0 * Xt + k], 1)
            P[:, 1:-1, 2] += 0.012 * bruit(P[:, 1:-1].reshape(-1, 3) * 2.6, 331 + k).reshape(m + 1, -1)
            P[:, -1] = P[:, -2] + np.stack([0 * X, 0 * X + 0.012 * s, -0.12 - 0.025 * np.cos(X * 9)], 1)    # lambrequin
            Q[:, -1] = Q[:, -2] + (0, 0.12, 0)
            nappe(P, Q[..., :2], f'toit-{k}', 'toit', (0, 0.3 * s, 1), (6, 3), q=Q, lisse=True)
            P, Q = np.zeros((m + 1, 6, 3)), np.zeros((m + 1, 6, 3))
            for j, t in enumerate(np.linspace(0, 1, 6)):
                y, z = self.paroi(X, t)
                P[:, j] = np.stack([X, self.yc + s * y, z], 1)
                Q[:, j] = np.stack([X, z, 0 * X + k], 1)
            P[:, 1:-1, 1] += 0.016 * bruit(P[:, 1:-1].reshape(-1, 3) * 3.1, 341 + k).reshape(m + 1, -1)
            nappe(P, Q[..., :2], f'paroi-{k}', 'paroi', (0, s, 0), (6, 5), q=Q, lisse=True)
        for k, (x, s, porte) in enumerate(((self.x1, 1, portes[0]), (self.x0, -1, portes[1]))):
            self.pignon(x, s, 2 + k, porte)

    def haut(self, y):
        """Hauteur du pignon à la distance `y` de l'axe, et sa demi-largeur au sol rapportée à l'égout."""
        return self.faite + (self.ze - self.faite) * abs(y) / self.ye - 0.01

    def pignon(self, x, s, k, porte):
        larg, haut = porte or (0.0, 0.0)
        morceaux = [(-self.ye, -larg / 2, 0.0), (larg / 2, self.ye, 0.0)]
        if porte:
            morceaux.append((-larg / 2, larg / 2, haut))
        for i, (a, b, bas) in enumerate(morceaux):
            Y, V = np.linspace(a, b, 7), np.linspace(0, 1, 7)
            P = np.zeros((7, 7, 3))
            for m, y in enumerate(Y):
                e = 1 + (self.b / self.ye - 1) * np.clip(1 - (bas + (self.haut(y) - bas) * V) / self.ze, 0, 1)
                z = bas + (self.haut(y) - bas) * V
                bombe = 0.05 * np.sin(math.pi * V) * math.sin(math.pi * m / 6)
                P[m] = np.stack([x - s * bombe, self.yc + y * np.where(abs(y) > self.ye * 0.99, e, 1), z], 1)
            q = np.stack([P[..., 1] - self.yc, P[..., 2], 0 * P[..., 0] + k], 2)
            nappe(P, q[..., :2], f'pignon-{k}-{i}', 'paroi', (s, 0, 0), (3, 3), q=q, lisse=True)
        if porte:
            self.porte(x, s, larg, haut)

    def porte(self, x, s, l, h, p=1.5):
        """Entrée : intérieur sombre de profondeur `p`, rabats roulés de part et d'autre, caillebotis."""
        y0, y1, f = self.yc - l / 2, self.yc + l / 2, x - s * p
        def face(a, b, c, d, n):
            A = np.array([[a, b], [d, c]], float)
            q = np.stack([np.abs(A[..., 0] - x), A[..., 1], A[..., 2]], 2)
            quad(a, b, c, d, n, 'interieur', q=q, densite=0.5, pas=(1, 1))
        face((x, y0, 0.015), (f, y0, 0.015), (f, y1, 0.015), (x, y1, 0.015), (0, 0, 1))
        face((x, y0, h), (f, y0, h), (f, y1, h), (x, y1, h), (0, 0, -1))
        face((x, y0, 0), (f, y0, 0), (f, y0, h), (x, y0, h), (0, 1, 0))
        face((x, y1, 0), (f, y1, 0), (f, y1, h), (x, y1, h), (0, -1, 0))
        face((f, y0, 0), (f, y1, 0), (f, y1, h), (f, y0, h), (s, 0, 0))
        for y, t in ((y0, -1), (y1, 1)):
            c = np.array([x + s * 0.045, y + t * 0.055, 0])
            H = np.linspace(0.05, h + 0.02, 7)
            tour = np.array([[math.cos(a), math.sin(a), 0] for a in np.linspace(0, 2 * math.pi, 9)])
            peau([c + (0, 0, z) + tour * r
                  for z, r in zip(H, (0.05, 0.075, 0.068, 0.076, 0.062, 0.074, 0.045))], f'rouleau-{t}-{s}', 'rouleau',
                 (3, 2), lisse=True)
            for z in (0.62, 1.42):
                barre(c + (0, 0, z), c + (0, 0, z + 0.03), 0.082, 'corde', 8)

    def rabats(self, fenetres):
        """Rabats roulés au-dessus des fenêtres (pan, abscisse, hauteur, largeur, hauteur)."""
        for k, a, b, l, h in fenetres:
            z = b + h / 2 + 0.09
            s = 1 if k == 0 else -1
            if k < 2:
                y, _ = self.paroi(a, 1 - z / self.ze)
                c, d = np.array([a, self.yc + s * (y + 0.035), z]), np.array([l / 2 + 0.05, 0, 0])
            else:
                x, s = (self.x1, 1) if k == 2 else (self.x0, -1)
                c, d = np.array([x + s * 0.03, self.yc + a, z]), np.array([0, l / 2 + 0.05, 0])
            barre(c - d, c + d, 0.045, 'rouleau', 8)
            for u in (-0.55, 0.55):
                barre(c + d * (u - 0.03), c + d * (u + 0.03), 0.051, 'corde', 8)

    def haubans(self, y_sol, x_sol=None, arceaux=None):
        """Cordes de l'égout au sol, à `y_sol` de l'axe (négatif : aucun de ce côté), piquets compris."""
        X = np.linspace(self.x0, self.x1, self.n + 1)
        for s, ys in zip((1, -1), y_sol):
            if ys is None:
                continue
            for x in X if arceaux is None else X[arceaux]:
                a = np.array([x, self.yc + s * (self.ye + 0.02), self.ze - 0.03])
                self.hauban(a, np.array([x, self.yc + s * ys, 0.03]))
        if x_sol:
            for x, s, xs in ((self.x1, 1, x_sol[0]), (self.x0, -1, x_sol[1])):
                for t in (-1, 1):
                    if xs is not None:
                        y = self.ye * 0.62
                        self.hauban(np.array([x + s * 0.03, self.yc + t * y, self.haut(y) - 0.05]),
                                    np.array([xs, self.yc + t * self.ye * 0.78, 0.03]))

    def hauban(self, a, b):
        tuyau([a, a * 0.5 + b * 0.5 - (0, 0, 0.02), b], 0.008, 'corde')
        c = a * 0.35 + b * 0.65
        barre(c - (b - a) * 0.02, c + (b - a) * 0.02, 0.017, 'planche', 4)     # tendeur
        d = np.array([b[0] - a[0], b[1] - a[1], 0.0]); d /= np.linalg.norm(d)
        barre(b - (0, 0, 0.03) - d * 0.02, b + (0, 0, 0.13) + d * 0.02, 0.014, 'piquet', 5)

    def bourrelet(self, vides=(), larg=0.17):
        """Terre rejetée au pied des parois ; `vides` : (pan, début, fin) sans terre."""
        b, e = self.b - 0.02, 0.03
        tour = [((self.x0 + e, self.yc + b), (self.x1 - e, self.yc + b), (0, 1), 0),
                ((self.x0 + e, self.yc - b), (self.x1 - e, self.yc - b), (0, -1), 1),
                ((self.x1 - e, self.yc - b), (self.x1 - e, self.yc + b), (1, 0), 2),
                ((self.x0 + e, self.yc - b), (self.x0 + e, self.yc + b), (-1, 0), 3)]
        for a, c, n, k in tour:
            a, c, n = np.array(a), np.array(c), np.array(n)
            L = np.linalg.norm(c - a)
            coupes = [(u0, u1) for m, u0, u1 in vides if m == k]
            morceaux = [(0.0, L)] if not coupes else [(0.0, coupes[0][0]), (coupes[0][1], L)]
            for u0, u1 in morceaux:
                if u1 - u0 < 0.3:
                    continue
                U = np.linspace(u0, u1, max(4, int((u1 - u0) / 0.22)))
                P = np.zeros((len(U), 5, 3))
                for i, u in enumerate(U):
                    p = a + (c - a) * u / L
                    f = 1.0 + 0.35 * float(bruit(np.array([[u * 2.1, k * 7.0, 0.0]]), 351)[0])
                    if i in (0, len(U) - 1):
                        f *= 0.35
                    for j, (w, z) in enumerate(((-0.03, 0.03), (0.02, 0.085), (0.07, 0.1), (0.125, 0.05),
                                                (larg, -0.01))):
                        P[i, j] = (*(p + n * w * (0.7 + 0.3 * f)), z * f if z > 0 else z)
                P += 0.012 * bruit(P.reshape(-1, 3) * 7.0, 352).reshape(P.shape[:2])[..., None] * (0, 0, 1)
                v = cumul(np.linalg.norm(np.diff(P[1], axis=0), axis=1))
                nappe(P, np.stack(np.meshgrid(U, v, indexing='ij'), 2), plan_neuf('terre'), 'terre',
                      (n[0] * 0.5, n[1] * 0.5, 1), (0, 0), lisse=True)


def caillebotis(x0, x1, y0, y1, longeron='latte'):
    n = round((x1 - x0) / 0.1)
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        poutre((x, y0, 0.055), (x, y1, 0.055), 0.078, 0.022, 'planche', pas=(0, 0), plan='latte', graine=2)
    for y in (y0 + 0.15, y1 - 0.15):
        poutre((x0, y, 0.022), (x1, y, 0.022), 0.06, 0.044, 'planche', pas=(0, 0), plan=longeron, graine=2)


def jerrican(x, y, sorte='olive', z=0.0):
    bloc(x - 0.085, x + 0.085, y - 0.17, y + 0.17, z, z + 0.4, sorte, pas=(0, 0), plan='jerrican-' + sorte)
    for s in (-1, 0, 1):
        barre((x + s * 0.045, y - 0.1, z + 0.44), (x + s * 0.045, y + 0.06, z + 0.44), 0.011, sorte, 4)
    for t in (-0.1, 0.06):
        barre((x, y + t, z + 0.39), (x, y + t, z + 0.45), 0.02, sorte, 4)
    barre((x, y + 0.125, z + 0.38), (x, y + 0.14, z + 0.46), 0.03, 'metal', 8)


def extincteur(x, y, h=0.5):
    barre((x, y, 0.0), (x, y, h * 0.8), 0.075, 'rouge', 10)
    barre((x, y, h * 0.8), (x, y, h * 0.9), 0.072, 'rouge', 10, r2=0.03)
    barre((x, y, h * 0.88), (x, y, h), 0.022, 'noir', 6)
    tuyau([(x, y, h * 0.93), (x + 0.09, y, h * 0.88), (x + 0.1, y, h * 0.45)], 0.012, 'noir', 4)


# ---------------------------------------------------------------------------
# Tente : 6 × 5 × 3 m, douze couchages.


def tente():
    F = [(k, a, 1.12, 0.62, 0.4) for k in (0, 1) for a in (-1.74, 0.0, 1.74)] + [(3, 0.0, 1.35, 0.6, 0.4)]
    t = Tente(-2.6, 2.58, 0.0, 2.1, (1.98, 1.72), 2.84, 3)
    t.batir(((1.3, 1.95), None))
    t.rabats(F)
    t.haubans((2.45, 2.45), (2.96, -2.96))
    t.bourrelet([(2, 1.35, 2.8)])
    caillebotis(2.62, 2.98, -0.6, 0.6)
    for x, s in ((2.7, 1), (-2.72, -1)):                        # bout de la faîtière
        barre((x - s * 0.1, 0, 2.86), (x, 0, 2.86), 0.03, 'planche', 6)
    # Tuyau du poêle, sur sa plaque de traversée.
    y, z = t.toit(-1.0, 0.45)
    c = np.array([-1.0, y, z])
    barre(c - (0, 0, 0.05), (c[0], c[1], 2.9), 0.055, 'noir', 10, pas=(1, 2))
    barre((c[0], c[1], 2.93), (c[0], c[1], 3.0), 0.1, 'metal', 10, r2=0.015)
    jerrican(2.82, 1.0); jerrican(2.82, 1.42)
    extincteur(2.78, -0.98)
    l = math.hypot(1.98, 2.84 - 1.72)
    return {**pieces_de_toile(361), 'toit': peindre_toile_toit(371, t.travee, (-1.0, 0.45 * l, 0)),
            'paroi': peindre_paroi(381, t.travee, F)}


# ---------------------------------------------------------------------------
# Hôpital de campagne : 12 × 6 × 3 m, deux abris (bloc opératoire) et une tente de soins.


def peindre_abri(q, flou):
    """Parois d'un abri : panneaux lisses rivetés, porte, grilles, croix. q : voir `loft`."""
    a, z, k = q.T
    pan, l = np.floor(k / 1000), k % 1000
    t = Toile(len(q), ABRI, flou)
    p = np.stack([a + pan * 21.7, z, pan * 3.1], 1)
    t.eclat(0.06 * bruit(p * 0.6, 401) + 0.035 * bruit(p * 5.0, 402) + 0.02 * bruit(p * 30.0, 403))
    v = (a / 1.18 - np.round(a / 1.18)) * 1.18
    t.trait(v, JOINT, l=0.008, force=0.45)
    e = np.minimum(np.abs(np.abs(v) - 0.04), 9.0)
    r = np.hypot(e, (z / 0.12 - np.round(z / 0.12)) * 0.12) - 0.007
    t.pose(r, ABRI * 0.8, 0.8)
    coulures(t, p[:, 0], z, 405, 1.0, rouille=0.8)
    flanc = np.isin(pan, (0,))
    croix(t, np.where(flanc, a, 99.0), z, 2.95, 1.5, 1.35)
    for x, b, c, d in ((0.9, 0.75, 1.0, 0.36), (4.75, 0.75, 1.0, 0.36)):       # grilles de ventilation
        g = np.where(flanc, boite(a, z, x - c / 2, x + c / 2, b - d / 2, b + d / 2, 0.02), 9.0)
        t.pose(g - 0.03, ABRI * 0.85)
        t.pose(np.where(np.sin(z * 2 * math.pi / 0.06) > -0.2, g, 9.0), NOIR * 1.3)
    bout = np.isin(pan, (1, 3))
    d = np.where(bout, boite(a, z, 0.72, 1.62, 0.32, 2.3, 0.08), 9.0)           # porte étanche
    t.pose(d - 0.05, ABRI * 0.78)
    t.pose(d, ABRI * 1.05)
    t.trait(d, JOINT * 0.8, l=0.012, force=0.8)
    t.pose(np.where(bout, np.hypot(a - 1.17, z - 1.75) - 0.15, 9.0), VITRE)
    t.pose(np.where(bout, boite(a, z, 1.42, 1.56, 1.2, 1.26, 0.02), 9.0), NOIR * 1.4)
    salir(t, z - 0.12, p, 407, 0.35, 0.6)
    return t.c


def abri(x0, x1, y0, y1, n):
    """Abri aux dimensions d'un conteneur : panneaux, longerons et coins d'acier, vérins."""
    h = 2.56
    bloc(x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.03, 0.16, h - 0.03, 'abri', 'abri-toit', plan=f'abri-{n}')
    for z in (0.2, h - 0.06):
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            a, b = np.array([*a, z]), np.array([*b, z])
            m = np.array([(x0 + x1) / 2, (y0 + y1) / 2, z])
            u = (b - a) / np.linalg.norm(b - a)
            e = np.cross((0, 0, 1), u) * 0.05
            poutre(a + e, b + e, 0.1, 0.12, 'cadre', plan='longeron' if np.linalg.norm(b - a) > 3 else 'traverse',
                   graine=1, densite=0.7)
    for x in (x0 + 0.06, x1 - 0.06):
        for y in (y0 + 0.06, y1 - 0.06):
            poutre((x, y, 0.2), (x, y, h - 0.05), 0.12, 0.12, 'cadre', haut=(1, 0, 0), plan='montant', graine=2)
            for z in (0.2, h - 0.06):
                bloc(x - 0.085, x + 0.085, y - 0.08, y + 0.08, z - 0.07, z + 0.07, 'coin', pas=(0, 0), plan='coin-iso')
            barre((x, y, 0), (x, y, 0.14), 0.05, 'metal', 8)
            barre((x, y, 0), (x, y, 0.03), 0.12, 'metal', 10)


def groupe_electrogene(x0, x1, y0, y1, h):
    bloc(x0, x1, y0, y1, 0.12, h, 'groupe', 'olive', densite=1.0)
    for y in (y0 + 0.2, y1 - 0.2):
        bloc(x0 + 0.03, x1 - 0.03, y - 0.05, y + 0.05, 0.0, 0.12, 'metal', pas=(0, 0), plan='patin')
    x, y = (x0 + x1) / 2, y1 - 0.3
    barre((x, y, h), (x, y, h + 0.3), 0.045, 'noir', 8)
    barre((x, y, h + 0.3), (x - 0.12, y, h + 0.36), 0.045, 'noir', 8)


def peindre_groupe(q, flou):
    a, z, k = q.T
    pan, l = np.floor(k / 1000), k % 1000
    t = Toile(len(q), OLIVE, flou)
    p = np.stack([a + pan * 5.7, z, pan], 1)
    t.eclat(0.08 * bruit(p * 2.0, 421) + 0.05 * bruit(p * 9.0, 422))
    long = l > 1.0
    for c in (0.27, 0.73):
        d = np.where(long, boite(a, z, l * c - 0.3, l * c + 0.3, 0.2, 1.0, 0.03), 9.0)
        t.trait(d, JOINT * 0.6, l=0.008, force=0.8)
        g = np.maximum(d + 0.09, 0.62 - z)
        t.pose(np.where(np.sin(z * 2 * math.pi / 0.055) > -0.2, g, 9.0), NOIR * 1.3)
        t.pose(np.where(long, boite(a, z, l * c + 0.2, l * c + 0.25, 0.4, 0.5, 0.01), 9.0), NOIR * 1.6)
    d = np.where(long, 9.0, boite(a, z, 0.12, l - 0.12, 0.45, 0.95, 0.02))
    t.pose(d, NOIR * 1.5)
    t.pose(np.where(d < 0, np.abs(z - 0.75) - 0.09, 9.0), np.array((176, 178, 170)) / 255, 0.7)
    coulures(t, p[:, 0], z, 425, 1.0)
    salir(t, z - 0.1, p, 427, 0.3, 0.6)
    return t.c


def hopital():
    y0, y1 = -2.94, -0.5
    for n, (x0, x1) in enumerate(((-5.95, -0.03), (0.03, 5.95))):
        abri(x0, x1, y0, y1, n)
        # Climatiseur sur le toit, sa gaine vers la tente.
        x = (x0 + x1) / 2 + (1.9 if n else -1.9)
        bloc(x - 0.5, x + 0.5, y0 + 0.75, y0 + 1.55, 2.55, 2.93, 'clim', 'clim-toit', plan='clim')
    F = [(0, a, 1.2, 0.72, 0.46) for a in (-4.02, -1.34, 1.34, 4.02)] + [(3, 0.0, 1.42, 0.6, 0.4)]
    t = Tente(-5.18, 5.12, 1.2, 1.62, (1.52, 1.82), 2.9, 4)
    F = [(k, (t.x0 + t.x1) / 2 + a if k < 2 else a, b, l, h) for k, a, b, l, h in F]
    t.batir(((1.4, 2.05), None))
    t.rabats(F)
    t.haubans((1.76, None), (5.6, -5.32))
    t.bourrelet([(2, 0.85, 2.4)])
    # Soufflets entre la tente et les abris.
    for x in (-3.0, 3.0):
        A = []
        for i, y in enumerate(np.linspace(-0.52, -0.3, 6)):
            r = 0.04 * (i % 2)
            a, b, h = x - 0.6 + r, x + 0.6 - r, 2.12 - r
            A.append([(a, y, 0.12), (b, y, 0.12), (b, y, h), (a, y, h), (a, y, 0.12)])
        peau(A, 'soufflet', 'rouleau', (5, 1))
    caillebotis(5.16, 5.96, 0.55, 1.85)
    # Panneau au-dessus de l'entrée.
    q = np.array([[(-1, -1, 0), (1, -1, 0)], [(-1, 1, 0), (1, 1, 0)]], float)
    quad((5.24, 0.94, 2.16), (5.24, 1.46, 2.16), (5.24, 1.46, 2.68), (5.24, 0.94, 2.68), (1, 0, 0), 'panneau', q=q,
         densite=1.5)
    for y in (0.98, 1.42):
        barre((5.1, y, 2.42), (5.24, y, 2.42), 0.012, 'metal', 4)
    # Caisses de matériel médical, bouteilles d'oxygène.
    for x, y, z, k in ((5.58, 2.62, 0.0, 0), (5.6, 2.58, 0.36, 1), (5.56, -0.18, 0.0, 2)):
        bloc(x - 0.3, x + 0.3, y - 0.24, y + 0.24, z + 0.02, z + 0.36, 'caisse', 'caisse-toit', plan='caisse',
             densite=1.4)
    for i in range(3):
        c = np.array([5.32 + 0.2 * i, 2.18 + 0.02 * i, 0.0])
        barre(c, c + (0, 0, 1.02), 0.085, 'oxygene', 10, pas=(1, 3))
        barre(c + (0, 0, 1.02), c + (0, 0, 1.14), 0.083, 'oxygene', 10, r2=0.03)
        barre(c + (0, 0, 1.13), c + (0, 0, 1.24), 0.035, 'metal', 6)
    groupe_electrogene(-5.96, -5.36, 0.55, 2.05, 1.12)
    tuyau([(-5.66, 0.6, 0.35), (-5.66, 0.42, 0.05), (-5.62, 0.0, 0.025), (-5.7, -0.35, 0.03), (-5.72, -0.52, 0.34)],
          0.022, 'noir', 5, lisse=True)
    extincteur(5.3, 0.2)
    l = math.hypot(1.52, 2.9 - 1.82)

    def toit_abri(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), ABRI * 1.04, flou)
        t.eclat(0.08 * bruit(q * 0.9, 431) + 0.05 * bruit(q * 7.0, 432))
        t.trait((x / 1.18 - np.round(x / 1.18)) * 1.18, JOINT, l=0.01, force=0.4)
        for c in (-2.99, 2.99):
            croix(t, x, y, c, -1.72, 1.9)
        t.eclat(-0.18 * np.clip(bruit(q * 1.6, 433) - 0.1, 0, 1))
        rouiller(t, np.clip(bruit(q * 2.0, 434) - 0.62, 0, 1))
        return t.c

    def panneau(q, flou):
        t = Toile(len(q), BLANC, flou * 4)
        croix(t, q[:, 0], q[:, 1], 0.0, 0.0, 1.9)
        t.trait(np.maximum(np.abs(q[:, 0]), np.abs(q[:, 1])) - 0.97, JOINT, l=0.03, force=0.6)
        return t.c

    def caisse(q, flou):
        a, z, k = q.T
        l = k % 1000
        t = Toile(len(q), OLIVE * 1.15, flou)
        t.eclat(0.08 * bruit(np.stack([a, z, k], 1) * 6, 441))
        t.trait(z % 0.36 - 0.27, JOINT * 0.5, l=0.006, force=0.8)
        t.pose(np.minimum(np.abs(a - l * 0.22), np.abs(a - l * 0.78)) - 0.018, OLIVE * 0.75)
        croix(t, a, z % 0.36, l / 2, 0.15, 0.17)
        return t.c

    def clim(q, flou):
        a, z, k = q.T
        l = k % 1000
        t = Toile(len(q), BLANC * 0.88, flou)
        d = boite(a, z, 0.08, l - 0.08, 2.63, 2.87, 0.02)
        t.pose(np.where(np.sin(z * 2 * math.pi / 0.045) > -0.1, d, 9.0), NOIR * 1.6)
        coulures(t, a + k, z * 2, 443, 1.4)
        return t.c

    def clim_toit(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), BLANC * 0.86, flou)
        cx = np.where(x > 0, 4.89, -4.89)
        d = np.hypot(x - cx, y + 1.79)
        t.pose(d - 0.32, NOIR * 1.5)
        t.pose(np.maximum(np.abs((d / 0.055) % 1 - 0.5) * 0.055 - 0.009, d - 0.32), BLANC * 0.7)
        t.pose(d - 0.07, BLANC * 0.7)
        return t.c

    return {**pieces_de_toile(451), 'toit': peindre_toile_toit(461, t.travee, None, ((-0.03, 0.95, 1.35),)),
            'paroi': peindre_paroi(471, t.travee, F), 'abri': peindre_abri, 'abri-toit': toit_abri,
            'cadre': gris(ABRI * 0.8, 475, 1.6), 'coin': gris(ABRI * 0.62, 477, 1.6), 'groupe': peindre_groupe,
            'clim': clim, 'clim-toit': clim_toit, 'panneau': panneau, 'caisse': caisse,
            'caisse-toit': gris(OLIVE * 1.2, 479, 1.6), 'oxygene': gris(BLANC * 0.95, 481, 1.2)}


# ---------------------------------------------------------------------------
# Filet de camouflage : 12 × 8 × 3 m, sur six mâts ; on entre par les deux bouts.

MATS = [(x, y) for x in (-4.1, 0.0, 4.1) for y in (-2.3, 2.3)]
FEUILLAGE = [np.array(c) / 255 for c in ((96, 112, 64), (126, 130, 78), (116, 96, 66), (62, 72, 48), (152, 141, 98))]


def hauteur_filet(x, y):
    """Nappe tendue sur les mâts : elle pend entre eux et descend vers les bords."""
    c = np.max([2.97 - 0.19 * np.hypot(x - a, y - b) ** 0.9 for a, b in MATS], axis=0)
    z = np.maximum(c, 2.52 + 0.05 * np.cos(x * 1.1))
    z = z - 1.42 * (np.clip(np.abs(y) - 2.3, 0, None) / 1.7) ** 1.35
    return z - 0.62 * (np.clip(np.abs(x) - 4.1, 0, None) / 1.9) ** 1.4


def peindre_filet(fond=False, taches=0.0):
    def f(q, flou):
        x, y, z = q.T
        t = Toile(len(q), FEUILLAGE[0], flou)
        p = np.stack([x, y, 0 * z], 1)
        g = np.stack([bruit(p * 0.55 + k * 9.3, 501 + k) + 0.45 * bruit(p * 1.5 + k * 4.1, 511 + k)
                      for k in range(5)], 1)
        g += np.array((0.24, 0.1, 0.05, -0.05, -0.18))
        t.c[:] = np.asarray(FEUILLAGE, np.float32)[g.argmax(axis=1)]
        t.eclat(0.16 * bruit(q * 7.0, 521) + 0.12 * bruit(q * 19.0, 522))
        if fond:            # entre les découpes, la maille et l'ombre
            t.eclat(-0.2 - 0.45 * np.clip(bruit(q * 11.0, 523), 0, 1))
        if taches:          # de loin : l'ombre des languettes
            t.eclat(-0.32 - taches * np.clip(bruit(q * 5.0, 524) + 0.6 * bruit(q * 10.0, 525), 0, 0.6))
        return t.c
    return f


def filet():
    n, m = 60, 40
    X, Y = np.meshgrid(np.linspace(-5.9, 5.9, n + 1), np.linspace(-3.92, 3.92, m + 1), indexing='ij')
    p = np.stack([X.ravel(), Y.ravel(), 0 * X.ravel()], 1)
    interieur = (np.abs(X) < 5.89) & (np.abs(Y) < 3.91)
    X = X + 0.075 * bruit(p * 6.1, 531).reshape(X.shape) * interieur - 0.12 * np.sign(X) * ~interieur * np.abs(
        np.sin(Y * math.pi / 1.96)) * (np.abs(X) > 5.89)
    Y = Y + 0.075 * bruit(p * 6.1, 532).reshape(X.shape) * interieur - 0.12 * np.sign(Y) * ~interieur * np.abs(
        np.sin(X * math.pi / 1.97)) * (np.abs(Y) > 3.91)
    Z = hauteur_filet(X, Y) + 0.05 * bruit(p * 1.6, 533).reshape(X.shape)
    P = np.stack([X, Y, Z], 2)
    c = P[:-1, :-1].reshape(-1, 3)
    trous = (bruit(c * (1.9, 1.9, 0) + 3.3, 541) + 0.6 * bruit(c * (4.3, 4.3, 0), 542) > 0.3).reshape(n, m)
    U = np.stack([X, np.sign(Y) * (np.abs(Y) + (2.97 - Z) * 0.35)], 2)
    nappe(P, U, 'filet', 'fond', (0, 0, 1), (0, 0), trous=trous, lisse=True)
    nappe(P[::5, ::5], U[::5, ::5], 'filet-loin', 'nappe', (0, 0, 1), densite=0.5, loin=True, lisse=True)
    # Languettes découpées dans la toile, qui frisent ; celles du bord retombent.
    k = 2800
    h = lambda g: np.modf(np.abs(np.sin(np.arange(k) * 12.9898 + g * 78.233) * 43758.5453))[0]
    x, y = h(1) * 11.6 - 5.8, h(2) * 7.6 - 3.8
    bord = h(3) < 0.12
    long = h(4) < 0.6
    x = np.where(bord & ~long, np.where(x > 0, 5.82, -5.82), x)
    y = np.where(bord & long, np.where(y > 0, 3.84, -3.84), y)
    sol = lambda x, y: hauteur_filet(x, y) + 0.05 * bruit(np.stack([x, y, 0 * x], 1) * 1.6, 533)
    c = np.stack([x, y, sol(x, y) + 0.015 + 0.03 * h(5)], 1)
    a = np.stack([0 * x + 0.1, 0 * x, sol(x + 0.05, y) - sol(x - 0.05, y)], 1)
    b = np.stack([0 * x, 0 * x + 0.1, sol(x, y + 0.05) - sol(x, y - 0.05)], 1)
    a /= np.linalg.norm(a, axis=1, keepdims=True); b /= np.linalg.norm(b, axis=1, keepdims=True)
    g, l, w = h(6) * 2 * math.pi, 0.17 + 0.13 * h(7), 0.038 + 0.03 * h(8)
    u = a * np.cos(g)[:, None] + b * np.sin(g)[:, None]
    u[bord] = np.stack([0 * x, 0 * x, 0 * x - 1], 1)[bord] + 0.35 * u[bord]
    v = np.cross(np.where(bord[:, None], np.where(long[:, None], (0, 1, 0), (1, 0, 0)), np.cross(a, b)), u)
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    n = np.cross(u, v)
    frise = (h(9) * 1.3 - 0.35) * 0.3
    F = np.zeros((k, 5, 2, 3))
    for i, (s, e) in enumerate(((0.0, 0.45), (0.22, 0.95), (0.5, 1.0), (0.78, 0.85), (1.0, 0.3))):
        m = c + u * (l * (s - 0.35))[:, None] + n * (l * frise * (2 * s - 0.7) ** 2)[:, None]
        for j, o in enumerate((-1, 1)):
            F[:, i, j] = m + v * (w * e * o)[:, None] + n * (0.12 * w * e)[:, None] * o
    F = np.clip(F, (-5.98, -3.98, 0.0), (5.98, 3.98, 3.02))
    U = np.zeros((k, 5, 2, 2))
    U[..., 0] = (np.arange(k) % 60 * 0.045)[:, None, None] + np.array((0.004, 0.041))
    U[..., 1] = (np.arange(k) // 60 * 0.09)[:, None, None] + np.linspace(0.004, 0.086, 5)[:, None]
    vide = np.zeros((5 * k - 1, 1), bool)
    vide[4::5] = True                   # rien entre deux languettes
    nappe(F.reshape(5 * k, 2, 3), U.reshape(5 * k, 2, 2), 'feuilles', 'feuilles', (0, 0, 1), (0, 0), trous=vide,
          lisse=True)
    for x, y in MATS:
        z = float(hauteur_filet(np.array(x), np.array(y))) - 0.05
        barre((x, y, 0), (x, y, z), 0.032, 'mat', 8, pas=(1, 4))
        barre((x, y, 0), (x, y, 0.03), 0.13, 'mat', 10)
        for i in range(6):                                      # tête en ombrelle, qui écarte la maille
            b = i * math.pi / 3
            tuyau([(x, y, z - 0.04), (x + 0.2 * math.cos(b), y + 0.2 * math.sin(b), z + 0.005),
                   (x + 0.36 * math.cos(b), y + 0.36 * math.sin(b), z - 0.05)], 0.013, 'mat', 4)
    for x, y in [(sx * a, sy * 3.86) for sx in (-1, 1) for sy in (-1, 1) for a in (1.97, 5.8)] + [
            (sx * 5.84, 0.0) for sx in (-1, 1)] + [(0.0, sy * 3.86) for sy in (-1, 1)]:
        z = float(hauteur_filet(np.array(x), np.array(y)))
        b = np.array([np.clip(x * 1.03, -5.96, 5.96), np.clip(y * 1.03, -3.96, 3.96), 0.02])
        tuyau([(x, y, z), (x * 1.01, y * 1.01, z / 2), b], 0.009, 'corde')
        barre(b - (0, 0, 0.02), b + (0, 0, 0.14), 0.014, 'mat', 5)
    return {'fond': peindre_filet(True), 'feuilles': peindre_filet(), 'nappe': peindre_filet(taches=1.0),
            'corde': gris(CORDE * 0.8, 551, 1.6), 'mat': gris(OLIVE * 0.95, 553, 2.0)}

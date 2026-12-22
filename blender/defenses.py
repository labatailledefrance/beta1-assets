# Défenses bâties d'une base (E-01) : sacs de sable, barbelés, chevaux de frise, tour de
# guet. Importé par constructions.py. Ne se lance pas seul.
#
# Chaque fonction construit un modèle dans l'emprise de son type (mod `base`,
# constructions/*.toml) et rend ses peintres. Un élément de mur se pose bout à bout avec
# ses voisins : ce qui file d'un élément au suivant s'arrête au bord, à la même place.
import math
import numpy as np

from formes import *

VERT_ARMEE = np.array((84, 88, 62)) / 255
ACIER = np.array((124, 126, 122)) / 255
TERRE = np.array((112, 92, 66)) / 255
JUTE = [np.array(c) / 255 for c in ((160, 141, 104), (152, 134, 98), (144, 129, 94), (134, 123, 88), (112, 109, 80))]


# ---------------------------------------------------------------------------
# Peintures.


def hasard(k, graine=0.0):
    """Nombre de [0, 1[ propre à chaque valeur de `k`."""
    h = np.sin(np.asarray(k, float) * 127.1 + graine * 311.7) * 43758.5453
    return h - np.floor(h)


def peindre_sac(q, flou):
    k = np.round(q[:, 0] / 10.0)
    p = q - np.stack([10.0 * k, 0 * k, 0 * k], 1)
    x, y, z = p.T
    t = Toile(len(q), JUTE[0], flou)
    i = np.clip(np.floor(hasard(k) ** 1.7 * len(JUTE)), 0, len(JUTE) - 1).astype(int)
    t.c[:] = np.asarray(JUTE, np.float32)[i]
    t.eclat((hasard(k, 3.1) - 0.5) * 0.16)
    s = p + np.stack([k * 3.7, k * 1.3, 0 * k], 1)
    # Toile grossière, plis en travers, bouts cousus.
    t.eclat(0.035 * np.sin(x * 2 * math.pi / 0.021) * np.sin((y + z) * 2 * math.pi / 0.021))
    t.eclat(0.09 * bruit(s * (16, 5, 5), 41) + 0.07 * bruit(s * 4.0, 42) + 0.05 * bruit(s * 45.0, 43))
    t.trait(np.abs(x) - 0.215, JOINT * 0.8, l=0.004, force=0.5)
    t.eclat(np.where(np.abs(x) > 0.215, 0.1, 0.0))
    # Terre qui a suinté, dessus poussiéreux.
    k = np.clip(bruit(s * 3.0, 44) - 0.25, 0, 1) * 0.7
    t.c += (TERRE.astype(np.float32) * 0.9 - t.c) * k[:, None].astype(np.float32)
    t.eclat(0.1 * np.clip(z / 0.07, -1, 1))
    return t.c


def peindre_rangs(h, z0=0.0, l=0.5):
    """Mur de sacs vu de loin, à plat : rangs de hauteur `h` depuis `z0`, sacs de longueur `l`."""
    def f(q, flou):
        a, z, k = q.T
        r = np.floor((z - z0) / h)
        i = np.floor(a / l + 0.5 * (r % 2))
        u, v = a / l + 0.5 * (r % 2) - i - 0.5, (z - z0) / h - r - 0.5
        n = i + 37 * r + 11 * np.floor(k / 1000)
        t = Toile(len(q), JUTE[0], flou)
        t.c[:] = np.asarray(JUTE, np.float32)[np.floor(hasard(n) ** 1.7 * len(JUTE)).astype(int)]
        t.eclat((hasard(n, 3.1) - 0.5) * 0.16 + 0.05 * bruit(q * 9.0, 47) + 0.2 * v)
        t.eclat(-0.55 * np.exp(-(0.5 - np.abs(v)) / 0.08))
        t.eclat(-0.35 * np.exp(-(0.5 - np.abs(u)) / 0.04))
        return t.c
    return f


def peindre_acier(couleur, graine, rouille=0.35):
    """Acier peint, écaillé : la rouille gagne par taches et par les arêtes."""
    def f(q, flou):
        x, w, g = q.T
        t = Toile(len(q), couleur, flou)
        p = np.stack([x * 3.0, w * 9.0, g * 7.3], 1)
        t.eclat(0.08 * bruit(p * 0.6, graine) + 0.05 * bruit(p * 4.0, graine + 1))
        n = bruit(p, graine + 2) + 0.5 * bruit(p * 3.1, graine + 3)
        rouiller(t, np.clip((n - 1.0 + rouille * 1.6) * 4.0, 0, 1) * 0.95)
        t.eclat(np.where(n > 1.2 - rouille * 1.6, 0.12 * bruit(p * 9.0, graine + 4), 0))
        return t.c
    return f


def peindre_bois(couleur, graine, veines=1.0):
    """Bois brut grisé : fil, nœuds, tête noircie, propres à chaque pièce."""
    def f(q, flou):
        x, w, g = q.T
        t = Toile(len(q), couleur, flou)
        t.eclat((hasard(g, graine) - 0.5) * 0.3)
        o = np.stack([x * 0.9 + g * 3.1, w * 26.0 + 0.8 * np.sin(x * 2.3 + g), g * 5.7], 1)
        t.eclat(veines * (0.13 * bruit(o, graine) + 0.08 * bruit(o * (3, 2.6, 1), graine + 1)))
        t.eclat(-0.3 * np.clip(bruit(np.stack([x * 2.6 + g, w * 9.0, g * 3.3], 1), graine + 2) - 0.72, 0, 1) * 3)
        gris_ = np.clip(0.35 + 0.5 * bruit(np.stack([x * 0.8, w * 3.0, g * 1.7], 1), graine + 3), 0, 0.8)
        t.c += (np.array((138, 132, 120), np.float32) / 255 - t.c) * (gris_ * 0.6)[:, None].astype(np.float32)
        t.eclat(np.where(x < 0.012, -0.3, 0.0))
        return t.c
    return f


def corniere(a, b, w, e, sorte, haut, **k):
    """Cornière à ailes égales `w`, d'épaisseur `e`, de a à b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    y = np.cross(np.asarray(haut, float), d); y /= np.linalg.norm(y)
    z = np.cross(d, y)
    poutre(a + z * w / 2, b + z * w / 2, e, w, sorte, haut, **k)
    poutre(a + y * w / 2, b + y * w / 2, w, e, sorte, haut, **k)


# ---------------------------------------------------------------------------
# Mur de sacs de sable : 2 × 0,7 × 1 m, huit rangs croisés.


def mur_de_sacs():
    k = 0
    for r in range(8):
        z = 0.0625 + 0.125 * r
        pose = []
        if r % 2 == 0:
            pose = [(x, s * 0.176, 0.51, 0.35, 0) for x in (-0.75, -0.25, 0.25, 0.75) for s in (-1, 1)]
        else:           # une boutisse à chaque bout : le rang se croise avec l'élément voisin
            pose = [(x, s * 0.176, 0.51, 0.35, 0) for x in (-0.5, 0.0, 0.5) for s in (-1, 1)]
            pose += [(s * 0.875, 0.0, 0.69, 0.25, 90) for s in (-1, 1)]
        for x, y, l, b, cap in pose:
            k += 1
            h = hasard(np.array([k, k + 0.3, k + 0.7]), 5.0) - 0.5
            bord = abs(x) > 0.7
            sac((x + (0 if bord else h[0] * 0.03), y + h[1] * 0.02, z), l * (0.985 if bord else 1.0), b, 0.142,
                cap + h[2] * (3 if bord else 8), k, pas=(0, 0))
    bloc(-1.0, 1.0, -0.34, 0.34, 0.0, 0.985, 'rangs', 'rangs-dessus', densite=0.5, loin=True)
    return {'sac': peindre_sac, 'rangs': peindre_rangs(0.125), 'rangs-dessus': peindre_rangs(0.34, -0.34)}


# ---------------------------------------------------------------------------
# Réseau de barbelés : 10 × 1,2 × 1 m, trois rouleaux de concertina en pyramide.


def rouleau(y, z, r, tours, seg, phase, demi=5.0):
    """Ligne d'un rouleau étiré le long de X : ses spires penchent d'un côté puis de l'autre."""
    a = np.linspace(0, 2 * math.pi * tours, tours * seg + 1)
    x = -demi + 2 * demi * a / a[-1]
    x += 0.085 * np.sin(1.5 * a + phase) * np.clip((demi - np.abs(x)) * 4, 0, 1)
    n = np.stack([a * 0.23, 0 * a + phase, 0 * a], 1)
    R = r * (1 + 0.05 * bruit(n, 71))
    p = np.stack([x, y + R * np.cos(a + phase), z + R * np.sin(a + phase) + 0.012 * bruit(n * 0.7, 72)], 1)
    p[:, 2] = np.maximum(p[:, 2], 0.012)
    return p


def lames(P, ecart, l, b, graine):
    """Lames d'un fil barbelé le long de la ligne `P` : losanges de `l` × `b`, en travers du fil."""
    s = cumul(np.linalg.norm(np.diff(P, axis=0), axis=1))
    u = np.arange(ecart / 2, s[-1], ecart)
    C = np.stack([np.interp(u, s, P[:, k]) for k in range(3)], 1)
    D = np.stack([np.interp(u + 0.01, s, P[:, k]) - np.interp(u - 0.01, s, P[:, k]) for k in range(3)], 1)
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    a = hasard(np.arange(len(u)), graine)[:, None] * 2 * math.pi
    e = np.cross(D, (0.3, 0.5, 0.81)); e /= np.linalg.norm(e, axis=1, keepdims=True)
    n = np.cos(a) * e + np.sin(a) * np.cross(D, e)
    return np.stack([C - D * l / 2, C - n * b / 2, C + D * l / 2, C + n * b / 2], 1)


def barbeles():
    # Piquets d'acier tous les 2,5 m, l'écart tenu d'un élément à l'autre.
    for x in (-3.75, -1.25, 1.25, 3.75):
        corniere((x, 0.0, 0.0), (x + 0.012, 0.01, 1.0), 0.05, 0.009, 'piquet', (1, 0, 0), pas=(1, 1))
    lignes = [rouleau(s * 0.305, 0.29, 0.285, 32, 16, 0.9 * s) for s in (-1, 1)]
    lignes.append(rouleau(0, 0.725, 0.262, 32, 16, 2.4))
    F = []
    for i, P in enumerate(lignes):
        tuyau(P, 0.0085, 'fil', bouts=False, lisse=True)
        F.append(lames(P, 0.21, 0.075, 0.034, i))
    # Fils tendus de piquet en piquet.
    for y, z in ((0.0, 0.985), (0.0, 0.62), (-0.05, 0.3), (0.05, 0.3)):
        x = np.linspace(-5, 5, 17)
        P = np.stack([x, 0 * x + y, z - 0.018 * np.abs(np.cos((x + 5) * math.pi / 2.5))], 1)
        tuyau(P, 0.006, 'fil', bouts=False)
        F.append(lames(P, 0.16, 0.05, 0.04, 9.0 + z))
    F = np.concatenate(F)
    semis(F, np.tile([[(0, 0), (0.08, 0), (0.08, 0.04), (0, 0.04)]], (len(F), 1, 1)), 'lame', 'lames')
    # De loin : moins de spires, en rubans.
    for y, z, r, phase in ((-0.305, 0.29, 0.285, -0.9), (0.305, 0.29, 0.285, 0.9), (0, 0.725, 0.262, 2.4)):
        P = rouleau(y, z, r, 20, 6, phase)
        e = np.array([0.02, 0, 0])
        u = np.abs((np.arange(len(P)) / 4.0) % 2 - 1) * 0.6
        nappe(np.stack([P - e, P + e], 1), np.stack([np.stack([u, 0 * u], 1), np.stack([u, 0 * u + 0.2], 1)], 1),
              'commun-fil', 'fil', (0, 0, 1), loin=True)
    fil = gris(np.array((150, 152, 150)) / 255, 81, 1.6)
    return {'piquet': peindre_acier(VERT_ARMEE * 0.9, 83, 0.3), 'fil': fil,
            'lame': gris(np.array((172, 174, 172)) / 255, 85, 1.5)}


# ---------------------------------------------------------------------------
# Chevaux de frise : 3 × 1,4 × 1,4 m, cornières croisées sur une poutre, fil barbelé.


def chevaux_de_frise():
    for x, l in ((0.0, 3.0),):
        poutre((x - l / 2, 0, 0.7), (x + l / 2, 0, 0.7), 0.09, 0.09, 'acier', pas=(1, 1))
    for i, x in enumerate((-1.2, -0.6, 0.0, 0.6, 1.2)):
        for s in (-1, 1):
            d = 0.045 * s
            j = (hasard(i * 2 + s, 2.0) - 0.5) * 0.06
            corniere((x + d + j, -s * 0.665, 0.0), (x + d - j, s * 0.665, 1.39), 0.065, 0.011, 'acier', (s, 0, 0),
                     pas=(1, 1))
            # Semelle et gousset soudés.
            poutre((x + d + j - 0.07, -s * 0.655, 0.008), (x + d + j + 0.07, -s * 0.655, 0.008), 0.08, 0.016, 'acier',
                   pas=(0, 0), plan='semelle', graine=3)
            poutre((x + d * 2.1, -0.1, 0.7), (x + d * 2.1, 0.1, 0.7), 0.012, 0.2, 'acier', pas=(0, 0), plan='gousset',
                   graine=4)
    for s in (-1, 1):
        poutre((-1.5, s * 0.6, 0.075), (1.5, s * 0.6, 0.075), 0.05, 0.012, 'acier', haut=(0, s, 1), pas=(1, 1))
    F = []
    for i, (y, z) in enumerate(((-0.63, 1.33), (0.63, 1.33), (-0.4, 1.1), (0.4, 1.1), (-0.42, 0.28), (0.42, 0.28),
                                (0.0, 0.98))):
        x = np.linspace(-1.5, 1.5, 21)
        c = np.abs(np.sin((x + 1.5) * math.pi / 0.6 - math.pi / 2))
        P = np.stack([x, y + 0.02 * np.sin(x * 5 + i), z - (0.05 + 0.02 * (i % 3)) * (1 - c ** 2)], 1)
        tuyau(P, 0.006, 'fil', bouts=False)
        F.append(lames(P, 0.13, 0.05, 0.045, i))
    # Un fil lâche enroulé en travers des croisillons.
    a = np.linspace(0, 2 * math.pi * 9, 9 * 10 + 1)
    P = np.stack([-1.45 + 2.9 * a / a[-1], 0.36 * np.cos(a), 1.06 + 0.24 * np.sin(a)], 1)
    tuyau(P, 0.007, 'fil', bouts=False)
    F = np.concatenate(F + [lames(P, 0.17, 0.06, 0.045, 20)])
    semis(F, np.tile([[(0, 0), (0.08, 0), (0.08, 0.04), (0, 0.04)]], (len(F), 1, 1)), 'lame', 'lames')
    return {'acier': peindre_acier(np.array((96, 78, 62)) / 255, 91, 0.55),
            'fil': gris(np.array((140, 140, 136)) / 255, 93, 1.6),
            'lame': gris(np.array((160, 160, 156)) / 255, 95, 1.5)}


# ---------------------------------------------------------------------------
# Tour de guet : 3 × 3 × 6 m, charpente en bois, parapet de sacs, toit en tôle ondulée.


def tour():
    b, h = 1.33, 1.2                    # écart des pieds en bas, sous le plancher
    pied = lambda z: b + (h - b) * z / 3.8
    coins = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for x, y in coins:
        bloc(x * b - 0.17, x * b + 0.17, y * b - 0.17, y * b + 0.17, 0.0, 0.09, 'beton', pas=(1, 1))
        poutre((x * b, y * b, 0.08), (x * h, y * h, 3.8), 0.17, 0.17, 'bois', haut=(1, 0, 0))
    for (xa, ya), (xb, yb) in zip(coins, coins[1:] + coins[:1]):
        n = np.array([(xa + xb) / 2, (ya + yb) / 2, 0.0]) * 0.11
        p = lambda x, y, z, k=1.0: np.array([x * pied(z), y * pied(z), z]) + n * k
        poutre(p(xa, ya, 1.25), p(xb, yb, 1.25), 0.05, 0.16, 'bois')
        poutre(p(xa, ya, 1.42), p(xb, yb, 3.6), 0.045, 0.14, 'bois')
        poutre(p(xb, yb, 1.42, 1.45), p(xa, ya, 3.6, 1.45), 0.045, 0.14, 'bois')
    # Plancher : deux poutres, solives, planches ; une trémie pour l'échelle, à l'avant.
    for x in (-1.2, 1.2):
        poutre((x, -1.48, 3.66), (x, 1.48, 3.66), 0.09, 0.2, 'bois')
    for y in (-1.44, -0.75, 0.0, 0.75, 1.44):
        poutre((-1.48, y, 3.83), (1.1 if abs(y) < 0.5 else 1.48, y, 3.83), 0.07, 0.15, 'bois', pas=(1, 1))
    for i in range(13):
        y = -1.385 + 2.77 * i / 12
        poutre((-1.5, y, 3.93), (1.08 if abs(y) < 0.5 else 1.5, y, 3.93), 0.215, 0.045, 'bois', pas=(1, 1))
    # Échelle, qui dépasse le plancher.
    for s in (-1, 1):
        poutre((1.42, s * 0.27, 0.0), (1.3, s * 0.27, 4.95), 0.045, 0.09, 'bois', haut=(1, 0, 0))
    for k in range(1, 16):
        z = 0.31 * k
        x = 1.42 - 0.12 * z / 4.95
        poutre((x, -0.3, z), (x, 0.3, z), 0.045, 0.045, 'bois', pas=(0, 0), plan='barreau', graine=7)
    # Parapet : quatre rangs de sacs sur le bord du plancher, lisse au-dessus.
    k = 200
    for r in range(4):
        z = 3.955 + 0.07 + 0.128 * r
        for cote in range(4):
            for i in range(6):
                u = -1.24 + 0.496 * i + (0.24 if (r + cote) % 2 else 0.0)
                if u > 1.3 or (cote == 1 and abs(u) < 0.62):
                    continue
                k += 1
                d = (hasard(np.array([k, k + 0.4]), 8.0) - 0.5) * 0.05
                x, y, cap = [(u, -1.335, 0), (1.335, u, 90), (-u, 1.335, 180), (-1.335, -u, 270)][cote]
                sac((x + d[0] * 0.4, y + d[1] * 0.4, z), 0.5, 0.31, 0.145, cap + d[0] * 120, k, pas=(0, 0), fin=False,
                    densite=0.8)
    for x0, x1, y0, y1 in ((-1.49, 1.49, -1.48, -1.19), (-1.49, 1.49, 1.19, 1.48), (-1.48, -1.19, -1.19, 1.19),
                           (1.19, 1.48, -1.19, -0.4), (1.19, 1.48, 0.4, 1.19)):
        bloc(x0, x1, y0, y1, 3.955, 4.48, 'rangs', 'rangs-dessus', densite=0.4, loin=True)
    for x, y in coins:
        poutre((x * 1.13, y * 1.13, 3.95), (x * 1.13, y * 1.13, 5.7 + 0.062 * x), 0.1, 0.1, 'bois', haut=(1, 0, 0))
    for x0, y0, x1, y1 in ((-1.2, -1.2, 1.2, -1.2), (1.2, 1.2, -1.2, 1.2), (-1.2, 1.2, -1.2, -1.2),
                           (1.2, -1.2, 1.2, -0.4), (1.2, 0.4, 1.2, 1.2)):
        poutre((x0, y0, 5.0), (x1, y1, 5.0), 0.14, 0.045, 'bois')
        poutre((x0, y0, 4.72), (x1, y1, 4.72), 0.04, 0.13, 'bois')
    # Toit d'une pente, vers l'arrière ; tôles ondulées clouées sur les pannes.
    pente = lambda x: 5.83 + 0.055 * x
    for s in (-1, 1):
        poutre((-1.45, s * 1.13, pente(-1.45) - 0.09), (1.45, s * 1.13, pente(1.45) - 0.09), 0.06, 0.12, 'bois')
    for x in (-1.3, -0.45, 0.45, 1.3):
        poutre((x, -1.46, pente(x) - 0.01), (x, 1.46, pente(x) - 0.01), 0.06, 0.05, 'bois')
    y = np.linspace(-1.5, 1.5, 121)
    x = np.array([-1.5, 0.02, 1.5])
    P = np.array([[(a, c, pente(a) + 0.033 + 0.016 * math.sin(c * 2 * math.pi / 0.1)) for c in y] for a in x])
    nappe(P, P[..., :2], 'toit', 'tole', (0, 0, 1), (2, 5))
    # Projecteur, tourné vers l'extérieur.
    c = np.array([-1.2, 1.2, 5.03])
    d = np.array([-0.62, 0.62, -0.2]); d /= np.linalg.norm(d)
    barre(c, c + (0, 0, 0.16), 0.03, 'noir', 6)
    q = c + (0, 0, 0.27)
    tube(q - d * 0.13, q + d * 0.1, 0.07, 0.14, 'projecteur', 'noir', 12, (0, 0))
    tube(q + d * 0.095, q + d * 0.108, 0.125, 0.125, 'optique', 'verre', 12, (0, 0))

    def tole(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), np.array((150, 154, 152)) / 255, flou)
        i = np.floor((y + 1.5) / 0.75)
        t.eclat((hasard(i + 7 * (x > 0.02), 4.0) - 0.5) * 0.14 + 0.06 * bruit(q * 1.3, 101) + 0.05 * bruit(q * 9, 102))
        t.trait(np.minimum(np.abs((y + 1.5) / 0.75 - np.round((y + 1.5) / 0.75)) * 0.75, np.abs(x - 0.02)), JOINT,
                l=0.008, force=0.7)
        n = bruit(q * (0.7, 3.0, 1), 103) + 0.5 * bruit(q * (2.0, 9.0, 1), 104)
        rouiller(t, np.clip(n * 1.3 - 0.35, 0, 0.85))
        for a in (-1.3, -0.45, 0.45, 1.3):          # clous et leur rouille
            e = np.hypot(x - a, (y / 0.2 - np.round(y / 0.2)) * 0.2)
            rouiller(t, 0.8 * np.clip(1.6 - e / 0.012, 0, 1))
        return t.c

    return {'bois': peindre_bois(np.array((142, 112, 78)) / 255, 111), 'sac': peindre_sac,
            'rangs': peindre_rangs(0.13, 3.955), 'rangs-dessus': peindre_rangs(0.3, -1.49),
            'beton': gris(np.array((146, 144, 138)) / 255, 113, 1.5), 'tole': tole,
            'noir': gris(NOIR * 1.6, 115, 1.4), 'verre': gris(np.array((176, 190, 196)) / 255, 117)}

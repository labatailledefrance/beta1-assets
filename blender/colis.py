# Cargaison (E-01, D-05) : caisse et boîte de munitions, palette vide, palettes de caisses, de
# cartons et d'obus. Importé par objets.py et piles.py. Ne se lance pas seul.
#
# Dimensions accordées aux emballages du jeu (mod `base`, emballages/emballages.toml) : une caisse de
# 60 × 40 × 25 cm fait 60 l, contient trois boîtes métalliques, et se pose à quatre par couche sur une
# palette de 1,2 × 0,8 m. Formes relevées sur des photographies (approchées, à vérifier).
import math
import numpy as np

from formes import *
from conteneurs import losange
from defenses import hasard
from largage import ACIER_CLOU, KRAFT, VERT_BOIS

PIN = np.array((196, 161, 110)) / 255
PALETTE = np.array((184, 152, 108)) / 255
GALVA = np.array((166, 168, 164)) / 255
BOITE = np.array((82, 88, 62)) / 255
LAITON = np.array((196, 158, 82)) / 255
CUIVRE = np.array((156, 98, 60)) / 255
ENCRE = np.array((44, 42, 40)) / 255
CLAIR = np.array((206, 200, 172)) / 255
OBUS = np.array((80, 84, 56)) / 255
BLANC = np.array((228, 226, 216)) / 255
FEUILLARD = np.array((92, 96, 100)) / 255

L, B, H = 0.60, 0.40, 0.25              # caisse, hors tout
LB, BB, HB = 0.295, 0.155, 0.178        # boîte métallique, sans sa poignée
LP, BP, HP = 1.2, 0.8, 0.144            # palette
PATIN, COUVERCLE = 0.022, 0.222         # caisse : bas du corps, bas du couvercle
CX, CY = 0.278, 0.191                   # demi-longueur et demi-largeur du corps


# ---------------------------------------------------------------------------
# Repères et pavés.


def repere(o=(0, 0, 0), cap=0.0, tangage=0.0):
    """Place des points locaux : tangage autour de X, puis cap autour de Z (degrés), puis `o`."""
    c, s = math.cos(math.radians(cap)), math.sin(math.radians(cap))
    d, t = math.cos(math.radians(tangage)), math.sin(math.radians(tangage))
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, d, -t], [0, t, d]])
    return lambda v: np.asarray(v, float) @ R.T + np.asarray(o, float)


def pave(p, x0, x1, y0, y1, z0, z1, sorte, dessus=None, dessous=None, plan=None, pas=(0, 0), g=0, densite=1.0,
         loin=False, murs=(0, 1, 2, 3)):
    """Boîte dans le repère `p`. Pans : 0 vers -y, 1 vers +x, 2 vers +y, 3 vers -x. Peinture des murs : q =
    (abscisse sur le pan, hauteur, 10 g + pan) ; des faces : q = (x, y, 10 g), depuis le milieu."""
    C = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    D = [x1 - x0, y1 - y0] * 2
    plan = plan or plan_neuf(sorte)
    m = np.array([(x0 + x1) / 2, (y0 + y1) / 2, 0])
    if murs:
        d = cumul([D[k] for k in murs])
        A, U, Q = (np.zeros((2, 2 * len(murs), n)) for n in (3, 2, 3))
        for i, z in enumerate((z0, z1)):
            for j, k in enumerate(murs):
                for t in (0, 1):
                    A[i, 2 * j + t] = (*C[(k + t) % 4], z)
                    U[i, 2 * j + t] = (d[j] + t * D[k], z - z0)
                    Q[i, 2 * j + t] = (t * D[k], z - z0, 10 * g + k)
        trous = np.zeros((1, 2 * len(murs) - 1), bool)
        trous[:, 1::2] = True
        nappe(p(A), U, plan, sorte, p(np.array([m + (0, 0, z0), m + (0, 0, z1)])), pas, q=Q, densite=densite,
              loin=loin, trous=trous if len(murs) < 4 else None)
    for face, z, s in ((dessus, z1, 1), (dessous, z0, -1)):
        if face:
            P = np.array([[(x0, y0, z), (x1, y0, z)], [(x0, y1, z), (x1, y1, z)]])
            nappe(p(P), P[..., :2] - (x0, y0), f'{plan}-{face}{s}', face, p((0, 0, s)) - p((0, 0, 0)), pas,
                  q=P - m * (1, 1, 0) + (0, 0, 10 * g - z), densite=densite, loin=loin)


def planche(p, a, b, l, h, sorte, plan, g, pas=(0, 0), c=0.004, densite=1.0):
    """Pièce de bois de section l × h aux arêtes abattues, de a à b (le long de X ou de Y). Peinture : voir
    `poutre`."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = np.linalg.norm(b - a)
    d = (b - a) / n
    y = np.cross((0, 0, 1), d)
    S = [(-l / 2, -h / 2 + c), (-l / 2, h / 2 - c), (-l / 2 + c, h / 2), (l / 2 - c, h / 2), (l / 2, h / 2 - c),
         (l / 2, -h / 2 + c), (l / 2 - c, -h / 2), (-l / 2 + c, -h / 2), (-l / 2, -h / 2 + c)]
    S = np.array([y * u + (0, 0, w) for u, w in S])
    v = cumul(np.linalg.norm(np.diff(S, axis=0), axis=1))
    e = h / 2
    X, F = (-e, 0, n, n + e), (0, 1, 1, 0)
    A = np.array([(a if i < 2 else b) + S * f for i, f in enumerate(F)])
    nappe(p(A), [[(x + e, w) for w in v] for x in X], plan, sorte, p(np.array([a, a, b, b])), pas,
          q=np.array([[(x, w, g) for w in v] for x in X]), densite=densite)


def bande(p, P, travers, larg, sorte, dehors, pas=(0, 0), plan=None):
    """Feuillard ou sangle à plat le long de `P`, large de `larg` vers `travers`, vu du côté opposé à `dehors`."""
    P = np.asarray(P, float)
    e = np.asarray(travers, float) * larg / 2
    s = cumul(np.linalg.norm(np.diff(P, axis=0), axis=1))
    u = np.stack([np.stack([s, 0 * s], 1), np.stack([s, 0 * s + larg], 1)], 1)
    nappe(p(np.stack([P - e, P + e], 1)), u, plan or plan_neuf(sorte), sorte,
          p(np.repeat([np.asarray(dehors, float)], len(P), 0)), pas, q=np.concatenate([u, u[..., :1] * 0], 2))


# ---------------------------------------------------------------------------
# Peintures.


def pose_bois(t, x, w, g, graine, veines=1.0):
    """Fil et nœuds d'une planche : x le long du fil, w en travers, g propre à la planche."""
    o = np.stack([x * 1.1 + g * 3.7, w * 34.0 + 0.9 * np.sin(x * 3.1 + g), g * 5.3], 1)
    t.eclat(veines * (0.12 * bruit(o, graine) + 0.07 * bruit(o * (3, 2.7, 1), graine + 1)))
    f = bruit(np.stack([x * 6.0 + g * 2.1, w * 190.0, g * 4.1], 1), graine + 3)         # fibres
    t.eclat(0.05 * f - 0.22 * np.clip(f - 0.62, 0, 1))
    n = np.stack([x * 5.0 + g * 1.9, w * 13.0 + g, g * 2.3], 1)
    k = np.clip(bruit(n, graine + 2) - 0.74, 0, 1) * 3.6 * veines
    t.c += (np.array((104, 64, 36), np.float32) / 255 - t.c) * np.clip(k, 0, 0.75)[:, None].astype(np.float32)


def ecailles(t, p, u, graine, couleur, marge=0.007, force=0.85):
    """Peinture partie : par éclats nets, surtout à moins de `marge` d'une arête (`u` : distance à l'arête)."""
    k = 0.45 * bruit(p * (11.0, 70.0, 1), graine) + 0.55 * bruit(p * (70.0, 260.0, 1), graine + 1)
    e = np.maximum((k + 0.95 - u / marge) * 3.0, (k - 0.6) * 9.0)
    t.c += (np.asarray(couleur, np.float32) - t.c) * (np.clip(e, 0, 1) * force)[:, None].astype(np.float32)


def clous(t, a, b, A, B_, r=0.0035):
    """Têtes de clou aux croisements des abscisses `A` et des hauteurs `B_`, leur coulure de rouille."""
    da = np.min([np.abs(a - x) for x in A], 0)
    for y in B_:
        t.pose(np.hypot(da, b - y) - r, ACIER_CLOU)
        rouiller(t, 0.4 * np.exp(-(da / 0.004) ** 2) * np.clip(1 - np.abs(b - y + 0.012) / 0.014, 0, 1))


def peindre_corps(couleur, graine, encre, peint, textes=(), etiquette=None):
    """Murs d'une caisse de bois : deux planches par pan, clous, pochoirs du pan avant et du pan arrière,
    arêtes usées. `peint` : 1 sous une peinture, 0 bois brut."""
    def f(q, flou):
        a, z, k = q.T
        pan, g = k % 10, np.floor(k / 10)
        l = np.where(pan % 2 == 0, 2 * CX, 2 * CY)
        t = Toile(len(q), couleur, flou)
        i = np.floor(z / 0.1)
        n = i + 2 * pan + 9 * g
        t.eclat((hasard(n, graine) - 0.5) * (0.12 + 0.16 * (1 - peint)))
        pose_bois(t, a, z, n, graine, 1.0 - 0.4 * peint)
        t.trait(z - 0.1, NOIR, l=0.0016, force=0.75)
        d = np.minimum(a, l - a)
        clous(t, d, z, (0.011,), (0.025, 0.075, 0.125, 0.175))
        clous(t, np.abs(a - l / 2) - 0.13, z, (0.07,), (0.012,))
        p = np.stack([a + pan * 1.7, z, g * 3.0], 1)
        for quel, chaine, h, a0, z0 in textes:
            m = np.clip(0.95 + 0.35 * bruit(p * 60.0, graine + 5), 0, 1) * (pan == quel)
            ecrire(t, chaine, h, a, z, a0, z0, encre, ou=m, force=0.88, flou=0.0008)
        if etiquette:
            losange(t, a, z, 0.056, 0.062, 0.04, etiquette, ou=(pan % 2 == 0) * 1.0)
        u = np.minimum(d, np.minimum(z, 0.2 - z))
        if peint:
            ecailles(t, p, u, graine + 6, PIN * 0.8)
        t.eclat(-0.16 * np.clip(bruit(p * (3.0, 6.0, 1), graine + 8), 0, 1) - 0.12 * np.exp(-z / 0.02))
        return t.c
    return f


def peindre_dessus(couleur, graine, encre, peint, textes=(), planches=3):
    """Dessus d'un couvercle : planches en long, clous, pochoirs. q = (x, y) depuis le milieu."""
    def f(q, flou):
        x, y, k = q.T
        g = np.round(k / 10)
        w = 0.392 / planches
        i = np.clip(np.floor((y + 0.196) / w), 0, planches - 1)
        t = Toile(len(q), couleur, flou)
        n = i + 5 * g
        t.eclat((hasard(n, graine) - 0.5) * (0.12 + 0.12 * (1 - peint)) + 0.04)
        pose_bois(t, x, y, n, graine, 1.0 - 0.4 * peint)
        v = (y + 0.196) - i * w
        t.trait(np.where(i > 0, v, 9.0), NOIR, l=0.0018, force=0.8)
        clous(t, np.abs(x), v, (0.265, 0.225), (0.03, w - 0.03))
        p = np.stack([x, y, g * 3.0], 1)
        for chaine, h, a0, z0 in textes:
            m = np.clip(0.95 + 0.35 * bruit(p * 55.0, graine + 5), 0, 1)
            ecrire(t, chaine, h, x, y, a0, z0, encre, ou=m, force=0.85, flou=0.0008)
        u = np.minimum(0.3 - np.abs(x), 0.196 - np.abs(y))
        if peint:
            ecailles(t, p, u, graine + 6, PIN * 0.8)
        t.eclat(-0.2 * np.clip(bruit(p * 4.0, graine + 8) - 0.2, 0, 1))
        return t.c
    return f


def peindre_tasseau(couleur, graine, peint):
    """Tasseaux, patins et chants de couvercle, de la teinte de leur caisse. q : voir `pave`."""
    def f(q, flou):
        a, z, k = q.T
        t = Toile(len(q), couleur, flou)
        n = k + 0.5
        t.eclat((hasard(n, graine) - 0.5) * 0.12)
        pose_bois(t, a, z, n, graine, 1.0 - 0.4 * peint)
        if peint:
            ecailles(t, np.stack([a + k, z, 0 * a], 1), np.minimum(a, z) + 0.002, graine + 6, PIN * 0.8, 0.004)
        t.eclat(-0.18 * np.clip(bruit(np.stack([a * 4.0 + k, z * 9.0, k], 1), graine + 8), 0, 1))
        return t.c
    return f


def peindre_galva(q, flou):
    a, z, _ = q.T
    t = Toile(len(q), GALVA, flou)
    t.eclat(0.12 * bruit(q * (90.0, 90.0, 1), 931) + 0.08 * bruit(q * (25.0, 25.0, 1), 932))
    rouiller(t, 0.9 * np.clip(bruit(q * (30.0, 30.0, 1), 933) - 0.45, 0, 1))
    return t.c


def peindre_feuillard(q, flou):
    s, w, _ = q.T
    t = Toile(len(q), np.array((92, 96, 100)) / 255, flou)
    t.eclat(0.1 * bruit(q * (6.0, 60.0, 1), 935) + 0.2 * np.exp(-((w - 0.0095) / 0.003) ** 2))
    rouiller(t, 0.8 * np.clip(bruit(q * (4.0, 30.0, 1), 936) - 0.35, 0, 1))
    return t.c


def peindre_boite(textes=()):
    """Tôle peinte d'une boîte : panneaux emboutis, pochoirs jaunes, arêtes à nu. q = (abscisse, z, pan)."""
    def f(q, flou):
        a, z, k = q.T
        pan = k % 10
        l = np.where(pan % 2 == 0, LB, BB)
        t = Toile(len(q), BOITE, flou)
        p = np.stack([a + pan * 1.3, z, 0 * a], 1)
        t.eclat(0.05 * bruit(p * 9.0, 941) + 0.04 * bruit(p * 45.0, 942))
        # Panneau embouti : arête haute à l'ombre, arête basse au jour.
        d = np.maximum(np.abs(a - l / 2) - (l / 2 - 0.028), np.abs(z - 0.078) - 0.05)
        cote = np.where(z > 0.078, 1.0, -1.0)
        t.eclat(np.exp(-(d / 0.0022) ** 2) * np.where(np.abs(z - 0.078) > 0.044, 0.3 * -cote, 0.12))
        for quel, chaine, h, a0, z0 in textes:
            ecrire(t, chaine, h, a, z, a0, z0, JAUNE * 1.05, ou=(pan == quel) * 1.0, force=0.92, flou=0.0007)
        u = np.minimum(np.minimum(a, l - a), z)
        ecailles(t, p, u, 943, np.array((132, 130, 122)) / 255, 0.0045, 0.75)
        rouiller(t, 0.5 * np.clip(bruit(p * 12.0, 945) - 0.62, 0, 1) + 0.25 * np.exp(-z / 0.004))
        return t.c
    return f


def peindre_boite_dessus(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), BOITE * 1.06, flou)
    p = np.stack([x, y, 0 * x], 1)
    t.eclat(0.05 * bruit(p * 9.0, 951) + 0.04 * bruit(p * 45.0, 952))
    d = np.maximum(np.abs(x) - LB / 2 + 0.03, np.abs(y) - BB / 2 + 0.026)
    t.eclat(0.25 * np.exp(-(d / 0.002) ** 2) * np.sign(-y))
    u = np.minimum(LB / 2 - 0.006 - np.abs(x), BB / 2 - 0.006 - np.abs(y))
    ecailles(t, p, np.maximum(u, 0), 953, np.array((132, 130, 122)) / 255, 0.004, 0.75)
    return t.c


def peindre_bois_palette(q, flou):
    """Planches de palette : fil, bouts noircis, clous torsadés aux appuis. q : voir `planche`."""
    x, w, g = q.T
    t = Toile(len(q), PALETTE, flou)
    t.eclat((hasard(g, 5.0) - 0.5) * 0.26)
    pose_bois(t, x, w, g, 961)
    k = np.clip(0.3 + 0.55 * bruit(np.stack([x * 1.7, w * 5.0, g * 1.7], 1), 963), 0, 0.85) * 0.55
    t.c += (np.array((142, 134, 120), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    for c in (0.0725, 0.6, 1.1275):             # les trois traverses
        for e in (-0.035, 0.035):
            for v in (0.03, 0.075, 0.12):       # tour de la planche : le dessus suit le premier chant
                r = np.hypot(x - c - e, w - 0.022 - v)
                t.pose(np.where(g < 10, r - 0.0045, 9.0), ACIER_CLOU * 0.8)
                rouiller(t, np.where(g < 10, 0.5 * np.exp(-(r / 0.009) ** 2), 0.0))
    t.eclat(np.where(x < 0.0, -0.22, 0.0) - 0.2 * np.exp(-np.abs(x) / 0.02)
            - 0.25 * np.clip(bruit(np.stack([x * 3.0, w * 7.0, g], 1), 964) - 0.35, 0, 1))
    return t.c


def peindre_de(q, flou):
    """Dés de palette : aggloméré ou bois debout, marque au fer sur les faces du dehors."""
    a, z, k = q.T
    pan, g = k % 10, np.floor(k / 10)
    t = Toile(len(q), PALETTE * 0.94, flou)
    p = np.stack([a + pan, z, g * 2.0], 1)
    t.eclat((hasard(g, 7.0) - 0.5) * 0.2 + 0.09 * bruit(p * (70.0, 50.0, 1), 971) + 0.09 * bruit(p * 20.0, 972))
    brule = np.array((70, 46, 30)) / 255
    if (g == 1).any():
        o = np.where((g == 1) & (pan % 2 == 0), np.hypot((a - 0.0725) / 1.55, z - 0.039) - 0.029, 9.0)
        t.trait(o, brule, l=0.0016, force=0.85)
        for n in (0, 2):
            ecrire(t, 'FR', 0.026, a, z, 0.052, 0.026, brule, ou=((g == 1) & (pan == n)) * 1.0, force=0.85, flou=0.0008)
    if (g == 2).any():
        ou = ((g == 2) & (pan % 2 == 0)) * 1.0
        t.trait(np.where(ou > 0, boite(a, z, 0.02, 0.125, 0.014, 0.064), 9.0), brule, l=0.0012, force=0.8)
        ecrire(t, 'FR-29 0126', 0.012, a, z, 0.028, 0.044, brule, ou=ou, force=0.85, flou=0.0007)
        ecrire(t, 'HT 09-29', 0.012, a, z, 0.034, 0.023, brule, ou=ou, force=0.85, flou=0.0007)
    t.eclat(-0.3 * np.clip(1 - z / 0.03 + 0.5 * bruit(p * 14.0, 973), 0, 1))
    return t.c


def peindre_palette_loin(longueur, largeur):
    """Flancs de la palette vue de loin : planches, dés, vides sombres."""
    def f(q, flou):
        a, z, k = q.T
        pan = k % 10
        l = np.where(pan % 2 == 0, longueur, largeur)
        t = Toile(len(q), PALETTE * 0.72, flou)
        vide = np.maximum(np.abs(np.abs(a - l / 2) - l / 4) - (l / 4 - 0.11), np.abs(z - 0.061) - 0.039)
        bas = np.where(pan % 2 == 0, 9.0, np.maximum(np.abs(np.abs(a - l / 2) - l / 4) - (l / 4 - 0.11), z - 0.022))
        t.pose(np.minimum(vide, bas), NOIR * 1.3)
        return t.c
    return f


def peindre_palette_dessus(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), PALETTE, flou)
    d = np.min([np.abs(np.abs(y) - c) for c in (0.0925, 0.235)], 0)
    t.eclat(0.08 * bruit(np.stack([x * 1.5, y * 30.0, 0 * x], 1), 975))
    t.pose(d - 0.02, NOIR * 1.6)
    return t.c


# ---------------------------------------------------------------------------
# Caisse de munitions.


def poignee(p, s):
    """Tasseaux d'un bout de caisse et corde de portage, du côté `s` de X."""
    x0, x1 = sorted((s * CX, s * L / 2))
    for z0, z1, n in ((0.15, 0.2, 'haut'), (0.03, 0.07, 'bas')):
        pave(p, x0, x1, -0.19, 0.19, z0, z1, 'tasseau', 'tasseau', plan=f'tasseau-{n}', murs=(0, 1, 2) if s > 0 else
             (0, 2, 3), g=1)
    P = [(s * 0.2885, y, z) for y, z in ((-0.075, 0.16), (-0.069, 0.122), (-0.035, 0.098), (0, 0.092), (0.035, 0.098),
                                         (0.069, 0.122), (0.075, 0.16))]
    tuyau(p(P), 0.0068, 'corde', 5, lisse=True, bouts=False)


def grenouillere(p, x, ouverte=False):
    """Fermeture à levier, sur le devant."""
    pave(p, x - 0.02, x + 0.02, -0.1945, -CY, 0.132, 0.192, 'galva', 'galva', plan='platine')
    pave(p, x - 0.012, x + 0.012, -0.199, -0.1945, 0.12, 0.172, 'galva', 'galva', plan='levier')
    if not ouverte:
        tuyau(p([(x - 0.013, -0.1975, 0.165), (x - 0.013, -0.1975, 0.236), (x + 0.013, -0.1975, 0.236),
                 (x + 0.013, -0.1975, 0.165)]), 0.0022, 'galva', 4, plan='etrier', bouts=False)


def couvercle(p, sorte, v, haut=True, pas=(0, 0), dessous=None):
    """Couvercle, dans le repère de la caisse fermée : planches, crochets devant, pentures derrière."""
    pave(p, -L / 2, L / 2, -0.196, 0.196, COUVERCLE, H, sorte + '-chant', sorte + '-dessus' if haut else None, dessous,
         plan=f'{sorte}-couvercle-{v}', pas=pas, g=v)
    for x in (-0.175, 0.175):
        pave(p, x - 0.016, x + 0.016, -0.1995, -0.196, 0.228, 0.243, 'galva', plan='crochet')
        pave(p, x - 0.024, x + 0.024, 0.196, 0.199, 0.227, 0.246, 'galva', plan='penture-haut', murs=(1, 2, 3))


def caisse(p, sorte, v, haut=True, bouts=(-1, 1), pas=(0, 0), arriere=True, ouverte=False):
    """Caisse de bois, posée au milieu de son fond ; `v` : l'une de ses peintures. `haut`, `bouts`, `arriere` :
    ce qui se voit d'elle dans une pile."""
    for x in (-0.21, 0.21):
        pave(p, x - 0.03, x + 0.03, -0.186, 0.186, 0, PATIN, 'tasseau', plan='patin', g=2)
    pave(p, -CX, CX, -CY, CY, PATIN, COUVERCLE, sorte, plan=f'{sorte}-{v}', pas=pas, g=v)
    for s in bouts:
        poignee(p, s)
    for x in (-0.175, 0.175):
        grenouillere(p, x, ouverte)
        if arriere:
            pave(p, x - 0.024, x + 0.024, CY, 0.1945, 0.16, 0.218, 'galva', plan='penture', murs=(1, 2, 3))
            barre(p((x - 0.024, 0.1955, 0.222)), p((x + 0.024, 0.1955, 0.222)), 0.0042, 'galva', 5)
    if not ouverte:
        couvercle(p, sorte, v, haut, pas)


CARTOUCHES = ((0, '5,56 MM', 0.03, 0.17, 0.125), (0, '2520 CARTOUCHES', 0.018, 0.165, 0.072),
              (0, 'LOT 12-29', 0.018, 0.165, 0.035), (0, '40 KG', 0.018, 0.46, 0.035),
              (2, '5,56 MM', 0.03, 0.17, 0.125), (2, '2520 CARTOUCHES', 0.018, 0.165, 0.05))
HAUT = (('MUNITIONS', 0.05, -0.17, 0.03), ('5,56 MM', 0.036, -0.17, -0.055))


# Caisse d'une autre munition : ni calibre ni nombre.
SANS_CALIBRE = ((0, 'MUNITIONS', 0.027, 0.165, 0.125), (0, 'LOT 3-29', 0.018, 0.165, 0.072),
                (0, '40 KG', 0.018, 0.46, 0.035), (2, 'MUNITIONS', 0.027, 0.165, 0.125))
HAUT_SANS_CALIBRE = (('MUNITIONS', 0.05, -0.17, -0.01),)


def peintres_caisse(sorte, couleur, graine, encre, peint, marques=CARTOUCHES, haut=HAUT):
    return {sorte: peindre_corps(couleur, graine, encre, peint, marques, '1.4'),
            sorte + '-dessus': peindre_dessus(couleur, graine + 10, encre, peint, haut),
            sorte + '-chant': peindre_tasseau(couleur * 1.02, graine + 20, peint)}


def communs(couleur, peint, graine=981):
    """Peintures des petites pièces d'une caisse."""
    return {'tasseau': peindre_tasseau(couleur, graine, peint), 'galva': peindre_galva,
            'corde': gris(np.array((172, 150, 108)) / 255, graine + 3, 1.6)}


VERT = VERT_BOIS * 0.94


def caisse_munitions():
    caisse(repere(), 'verte', 0, pas=(1, 1))
    return {**peintres_caisse('verte', VERT, 1001, CLAIR, 1), **communs(VERT * 1.02, 1)}


def caisse_ouverte():
    """Couvercle rabattu, trois boîtes dedans, la dernière ouverte sur ses bandes."""
    p = repere()
    caisse(p, 'verte', 0, pas=(1, 1), ouverte=True)
    e = 0.018
    x, y, z = CX - e, CY - e, PATIN + 0.012
    k = len(NAPPES)
    pave(p, -x, x, -y, y, z, COUVERCLE, 'brut', dessous='brut-dessus', pas=(1, 1), g=1)
    inverser(len(NAPPES) - k)
    for g, (x0, x1, y0, y1) in enumerate(((-CX, CX, -CY, -y), (-CX, CX, y, CY))):       # tranche des planches
        quad((x0, y0, COUVERCLE), (x1, y0, COUVERCLE), (x1, y1, COUVERCLE), (x0, y1, COUVERCLE), (0, 0, 1), 'brut',
             pas=(1, 1), q=np.array([[(0, 0, g), (x1 - x0, 0, g)], [(0, e, g), (x1 - x0, e, g)]], float))
    for g, (x0, x1) in enumerate(((-CX, -x), (x, CX))):
        quad((x0, -y, COUVERCLE), (x0, y, COUVERCLE), (x1, y, COUVERCLE), (x1, -y, COUVERCLE), (0, 0, 1), 'brut',
             pas=(1, 1), q=np.array([[(0, 0, g + 2), (2 * y, 0, g + 2)], [(0, e, g + 2), (2 * y, e, g + 2)]], float))
    for i, a in enumerate((-0.172, -0.002, 0.168)):
        boite_metal(repere((a, 0, z), 90), ouverte=i == 2)
    # Le couvercle tourne autour de l'axe des pentures, jusqu'à pendre un peu en arrière.
    axe = np.array((0, 0.1955, 0.222))
    r = repere(axe, 0, -104)
    couvercle(lambda v: r(np.asarray(v, float) - axe), 'verte', 0, pas=(1, 1), dessous='brut-dessus')
    return {**peintres_caisse('verte', VERT, 1001, CLAIR, 1), **communs(VERT * 1.02, 1), **peintres_boite(),
            'brut': peindre_tasseau(PIN * 0.97, 1041, 0), 'brut-dessus': peindre_dessus(PIN * 0.95, 1051, ENCRE, 0)}


# ---------------------------------------------------------------------------
# Boîte métallique.


def tour(l, b, c):
    """Rectangle l × b aux angles abattus de `c`, dans le sens direct."""
    x, y = l / 2, b / 2
    return np.array([(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c),
                     (-x, -y + c), (-x + c, -y)])


def coque(p, niveaux, sorte, plan, dessus=None, pas=(1, 2)):
    """Volume à angles abattus ; `niveaux` = (z, l, b, c). Peinture des murs comme `pave`."""
    T = [np.concatenate([tour(l, b, c), np.full((9, 1), z)], 1) for z, l, b, c in niveaux]
    A = np.array(T)
    s = cumul(np.linalg.norm(np.diff(tour(*niveaux[0][1:]), axis=0), axis=1))
    c = niveaux[0][3]
    v = cumul([math.hypot(n[0] - m[0], (n[2] - m[2]) / 2) for m, n in zip(niveaux, niveaux[1:])])
    U = np.stack([np.repeat(s[None], len(A), 0), np.repeat(v[:, None], 9, 1)], 2)
    Q = np.zeros_like(A)                        # abscisse et pan de chaque coin
    Q[..., 0] = c, LB - c, c, BB - c, c, LB - c, c, BB - c, BB
    Q[..., 1], Q[..., 2] = A[..., 2], (0, 0, 1, 1, 2, 2, 3, 3, 3)
    m = np.array([(0, 0, n[0]) for n in niveaux])
    nappe(p(A), U, plan, sorte, p(m), pas, q=Q)
    if dessus:
        z = niveaux[-1][0]
        P = np.stack([T[-1] * (0, 0, 1), T[-1]])
        nappe(p(P), P[..., :2] + (LB / 2, BB / 2), plan + '-dessus', dessus, p((0, 0, 1)) - p((0, 0, 0)),
              (1, pas[1]) if pas[0] else (0, 0), q=P - (0, 0, z))


def boite_metal(p, ouverte=False, pas=(1, 2)):
    """Boîte à cartouches en tôle : corps, couvercle à charnières, levier au bout, poignée couchée."""
    coque(p, [(0, LB - 0.004, BB - 0.004, 0.008), (0.004, LB, BB, 0.01), (0.152, LB, BB, 0.01)], 'boite', 'boite',
          pas=pas)
    x = LB / 2
    if ouverte:
        dedans = len(NAPPES)
        coque(p, [(0.118, LB - 0.004, BB - 0.004, 0.009), (0.152, LB - 0.004, BB - 0.004, 0.009)], 'boite-dedans',
              'boite-dedans', pas=(0, 0))
        inverser(len(NAPPES) - dedans)
        # Bandes de cartouches, tête-bêche sur deux files.
        n = 19
        for i in range(n):
            a = -0.126 + 0.252 * i / (n - 1)
            for s in (-1, 1):
                z = 0.139 + 0.004 * math.sin(i * 0.9 + s) - 0.003 * (i % 2)
                y0, y1, y2 = s * 0.068, s * 0.026, s * 0.009
                barre(p((a, y0, z)), p((a, y1, z)), 0.0056, 'laiton', 6)
                barre(p((a, y1, z)), p((a, y2, z)), 0.0036, 'cuivre', 5, r2=0.0012)
            if i < n - 1:
                pave(p, a, a + 0.014, -0.05, 0.05, 0.128, 0.137, 'maillon', 'maillon', plan='maillon')
    else:
        coque(p, [(0.148, LB + 0.003, BB + 0.003, 0.011), (0.171, LB + 0.003, BB + 0.003, 0.011),
                  (HB, LB - 0.012, BB - 0.012, 0.009)], 'boite', 'boite-couvercle', 'boite-dessus', pas=pas)
        for s in (-1, 1):
            pave(p, s * 0.052 - 0.008, s * 0.052 + 0.008, -0.012, 0.006, HB - 0.003, HB + 0.005, 'levier', 'levier',
                 plan='oeil')
        tuyau(p([(-0.052, 0.0, HB + 0.003), (-0.054, 0.02, HB + 0.004), (-0.044, 0.034, HB + 0.004),
                 (0.044, 0.034, HB + 0.004), (0.054, 0.02, HB + 0.004), (0.052, 0.0, HB + 0.003)]), 0.0035, 'levier', 5,
              plan='poignee-boite', bouts=False)
    # Levier de fermeture, à l'avant ; charnière, à l'arrière.
    pave(p, x, x + 0.004, -0.032, 0.032, 0.07, 0.148, 'levier', 'levier', plan='platine-boite', murs=(0, 1, 2))
    if not ouverte:
        pave(p, x + 0.004, x + 0.009, -0.026, 0.026, 0.088, 0.166, 'levier-trou', 'levier', 'levier',
             plan='levier-boite', murs=(0, 1, 2))
        barre(p((x + 0.008, -0.03, 0.088)), p((x + 0.008, 0.03, 0.088)), 0.0035, 'levier', 5)
    for s in (-1, 1):
        pave(p, -x - 0.004, -x, s * 0.045 - 0.014, s * 0.045 + 0.014, 0.128, 0.16, 'levier', 'levier', plan='charniere',
             murs=(0, 2, 3))
        barre(p((-x - 0.004, s * 0.045 - 0.016, 0.153)), p((-x - 0.004, s * 0.045 + 0.016, 0.153)), 0.0036, 'galva', 5)


def peintres_boite():
    marques = ((0, '5,56 MM', 0.024, 0.075, 0.094), (0, '840 CARTOUCHES', 0.0145, 0.06, 0.066),
               (0, 'LOT 12-29', 0.0145, 0.06, 0.04), (2, '5,56 MM', 0.024, 0.075, 0.094),
               (2, '840 CARTOUCHES', 0.0145, 0.06, 0.066))

    def levier_trou(q, flou):
        a, z, k = q.T
        t = Toile(len(q), BOITE * 0.92, flou)
        t.eclat(0.08 * bruit(q * (40.0, 40.0, 1), 1071))
        r = np.where(k % 10 == 1, np.hypot(a - 0.026, z - 0.03), 9.0)
        t.pose(r - 0.0145, NOIR)
        t.trait(r - 0.0165, BOITE * 1.7, l=0.0012, force=0.7)
        return t.c
    return {'boite': peindre_boite(marques), 'boite-dessus': peindre_boite_dessus,
            'levier': gris(BOITE * 0.9, 1061, 2.0), 'levier-trou': levier_trou,
            'boite-dedans': gris(BOITE * 0.7, 1063, 1.5), 'galva': peindre_galva,
            'laiton': gris(LAITON, 1065, 1.5), 'cuivre': gris(CUIVRE, 1067, 1.5),
            'maillon': gris(np.array((70, 72, 74)) / 255, 1069, 1.5)}


def boite_munitions():
    boite_metal(repere())
    return peintres_boite()


# ---------------------------------------------------------------------------
# Palette.

LAMES = ((-0.3275, 0.145), (-0.165, 0.1), (0.0, 0.145), (0.165, 0.1), (0.3275, 0.145))


def palette_nue(p):
    """Palette de 1,2 × 0,8 m : cinq lames, trois traverses, neuf dés, trois semelles ; de loin, un pavé peint."""
    k = 0
    for i, (y, l) in enumerate(LAMES):
        planche(p, (-LP / 2, y, 0.133), (LP / 2, y, 0.133), l, 0.022, 'lame', f'lame-{i}', i)
    for i, x in enumerate((-0.5275, 0.0, 0.5275)):
        planche(p, (x, -BP / 2, 0.111), (x, BP / 2, 0.111), 0.145, 0.022, 'lame', f'traverse-{i % 2}', 11 + i % 2)
        for y, b in ((-0.35, 0.1), (0.0, 0.145), (0.35, 0.1)):
            k += 1
            g = 0 if y == 0 else 2 if x == 0 else 1
            pave(p, x - 0.0725, x + 0.0725, y - b / 2, y + b / 2, 0.022, 0.1, 'de', plan=f'de-{b}-{g}', g=g)
    for i, (y, b) in enumerate(((-0.35, 0.1), (0.0, 0.145), (0.35, 0.1))):
        planche(p, (-LP / 2, y, 0.011), (LP / 2, y, 0.011), b, 0.022, 'lame', f'semelle-{b}', 14 + i % 2, c=0.006)
    pave(p, -LP / 2, LP / 2, -BP / 2, BP / 2, 0, HP, 'palette-loin', 'palette-loin-dessus', plan='palette-loin',
         pas=(1, 1), densite=0.35, loin=True)


def peintres_palette(longueur=LP, largeur=BP):
    return {'lame': peindre_bois_palette, 'de': peindre_de, 'palette-loin': peindre_palette_loin(longueur, largeur),
            'palette-loin-dessus': peindre_palette_dessus}


def palette():
    palette_nue(repere())
    return peintres_palette()


def cerclage(p, axe, c, demi, bas, haut, sorte='feuillard', larg=0.019, cale=None):
    """Feuillard autour de la charge, dans le plan `axe` = c ; il passe sous les lames de la palette, et sur des
    cales épaisses de 18 mm jusqu'à `cale` du milieu."""
    f = (lambda u, z: (c, u, z)) if axe == 'x' else (lambda u, z: (u, c, z))
    T = [f(-demi + 0.12, bas), f(-demi - 0.001, bas), f(-demi - 0.0025, bas + 0.03), f(-demi - 0.0025, haut - 0.004),
         f(-demi + 0.004, haut + 0.0025), *([f(-cale, haut + 0.02), f(cale, haut + 0.02)] if cale else []),
         f(demi - 0.004, haut + 0.0025), f(demi + 0.0025, haut - 0.004),
         f(demi + 0.0025, bas + 0.03), f(demi + 0.001, bas), f(demi - 0.12, bas)]
    travers = (1, 0, 0) if axe == 'x' else (0, 1, 0)
    bande(p, T, travers, larg, sorte, f(0, (bas + haut) / 2), plan=f'{sorte}-{axe}')
    z = bas + 0.62 * (haut - bas)               # le sceau
    w = larg / 2 + 0.002
    a = (c - w, c + w, -demi - 0.007, -demi) if axe == 'x' else (-demi - 0.007, -demi, c - w, c + w)
    pave(p, *a, z - 0.024, z + 0.024, 'galva', 'galva', plan=f'sceau-{axe}')


def etiquette(p, x, y, z, s=-1, l=0.21, h=0.148):
    """Fiche plastifiée collée sur la charge, face à -y ou +y."""
    q = np.array([[(0, 0, 0), (l, 0, 0)], [(0, h, 0), (l, h, 0)]], float)
    a, b = (x, x + l) if s < 0 else (x + l, x)
    quad(p((a, y, z)), p((b, y, z)), p((b, y, z + h)), p((a, y, z + h)), p((0, s, 0)) - p((0, 0, 0)), 'fiche',
         pas=(0, 0), plan='fiche', q=q)


def peindre_fiche(titre, lignes, danger=None):
    def f(q, flou):
        a, z, _ = q.T
        t = Toile(len(q), BLANC, flou)
        t.trait(boite(a, z, 0.005, 0.205, 0.005, 0.143), ENCRE, l=0.001, force=0.8)
        ecrire(t, titre, 0.017, a, z, 0.012, 0.118, ENCRE, flou=0.0008)
        for i, x in enumerate(lignes):
            ecrire(t, x, 0.011, a, z, 0.012, 0.092 - 0.019 * i, ENCRE, flou=0.0008)
        for i in range(26):
            t.pose(np.maximum(np.abs(a - 0.014 - 0.0042 * i) - 0.0006 - 0.0014 * hasard(i, 3.0),
                              np.abs(z - 0.018) - 0.008), ENCRE)
        if danger:
            losange(t, a, z, 0.163, 0.06, 0.036, danger)
        t.eclat(0.05 * bruit(q * (20.0, 20.0, 1), 1091))
        return t.c
    return f


COUCHES = 5


def peindre_pile_caisses(couleur, encre, cerclee, fiche=None):
    """Pile de caisses vue de loin, à plat : ses flancs ; `fiche` : son rectangle sur le devant."""
    def f(q, flou):
        a, h, k = q.T
        pan = k % 10
        l = np.where(pan % 2 == 0, L, B)
        i, j = np.floor(a / l), np.floor(h / H)
        u, v = a - i * l, h - j * H
        t = Toile(len(q), couleur * 0.9, flou)
        t.eclat((hasard(i + 3 * j + 11 * pan, 5.0) - 0.5) * 0.16 + 0.05 * bruit(q * (4.0, 60.0, 1), 1101))
        t.pose(np.where(pan % 2 == 0, 9.0, np.maximum(np.abs(u - l / 2) - 0.19, np.abs(v - 0.11) - 0.04)),
               couleur * 0.5)
        t.pose(v - PATIN, NOIR * 1.5, 0.75)
        t.trait(v - COUVERCLE, NOIR, l=0.003, force=0.6)
        t.trait(np.minimum(u, l - u), NOIR, l=0.004, force=0.7)
        c = np.maximum(np.abs(np.abs(u - l / 2) - 0.175) - 0.016, np.abs(v - 0.18) - 0.06)
        t.pose(np.where(pan % 2 == 0, c, 9.0), GALVA * 0.85)
        t.pose(np.where(pan % 2 == 0, np.maximum(np.abs(u - 0.29) - 0.12, np.abs(v - 0.12) - 0.045), 9.0), encre, 0.35)
        if cerclee:
            t.trait(np.where(pan % 2 == 0, np.minimum(np.abs(np.abs(a - 0.6) - 0.565), np.abs(a - 0.6)),
                             np.abs(a - 0.4) - 0.335), FEUILLARD, l=0.0095, force=1.0)
        if fiche:
            t.pose(np.where(pan == 0, boite(a, h, *fiche), 9.0), BLANC)
        return t.c
    return f


def palette_munitions(marques=CARTOUCHES, haut=HAUT,
                      fiche=('CART. 5,56 MM', ('20 CAISSES', '50400 COUPS', '800 KG'))):
    """Vingt caisses de bois brut, cerclées sur la palette."""
    p = repere()
    palette_nue(p)
    k = 0
    for h in range(COUCHES):
        for s in (-1, 1):                       # le devant des caisses vers le dehors
            for x in (-0.3, 0.3):
                k += 1
                e = (hasard(np.array([k, k + 0.3, k + 0.6]), 21.0) - 0.5) * (0.004, 0.004, 0.5)
                o = (x + e[0], s * 0.2 + e[1], HP + H * h)
                dehors = (1 if x > 0 else -1) * (1 if s < 0 else -1)
                caisse(repere(o, (0 if s < 0 else 180) + e[2]), 'brute', k % 4, haut=h == COUCHES - 1, bouts=(dehors,),
                       arriere=False)
    z = HP + H * COUCHES
    for i, y in enumerate((-0.335, 0.335)):     # bois de calage, sous les feuillards
        planche(p, (-0.6, y, z + 0.009), (0.6, y, z + 0.009), 0.09, 0.018, 'lame', 'calage', 17)
    for x in (-0.565, 0.0, 0.565):
        cerclage(p, 'x', x, 0.402, 0.119, z, cale=0.38)
    for y in (-0.335, 0.335):
        cerclage(p, 'y', y, 0.603, 0.119, z + 0.018)
    etiquette(p, 0.085, -0.404, HP + 0.79)
    pave(p, -LP / 2, LP / 2, -BP / 2, BP / 2, HP, z, 'pile-loin', 'pile-loin-dessus', plan='pile-loin', pas=(1, 1),
         densite=0.35, loin=True)

    def pile_dessus(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), PIN * 0.96, flou)
        t.eclat(0.09 * bruit(q * (2.0, 40.0, 1), 1105))
        t.trait(np.minimum(np.abs(x), np.abs(y)), NOIR, l=0.004, force=0.7)
        t.pose(np.abs(np.abs(y) - 0.335) - 0.045, PALETTE)
        t.trait(np.min([np.abs(np.abs(x) - 0.565), np.abs(x), np.abs(np.abs(y) - 0.335)], 0),
                FEUILLARD, l=0.0095, force=1.0)
        return t.c
    return {**peintres_palette(), **peintres_caisse('brute', PIN, 1021, ENCRE, 0, marques, haut),
            **communs(PIN * 0.97, 0), 'feuillard': peindre_feuillard,
            'pile-loin': peindre_pile_caisses(PIN, ENCRE, True, (0.685, 0.895, 0.79, 0.938)),
            'pile-loin-dessus': pile_dessus, 'fiche': peindre_fiche(*fiche, '1.4')}


# ---------------------------------------------------------------------------
# Palette de vivres.

LC, BC, HC, RANGS = 0.3, 0.4, 0.2, 6


RATIONS = (('RATIONS', 0.023, 0.125), ('DE COMBAT', 0.023, 0.085), ('6 X 24 H', 0.018, 0.045))


def peindre_carton(marques):
    """Flancs d'un carton ; `marques` : (texte, hauteur, z). Peinture : voir `pave`."""
    def f(q, flou):
        a, h, k = q.T
        pan, g = k % 10, np.floor(k / 10)
        l = np.where(pan % 2 == 0, 0.298, 0.398)
        t = Toile(len(q), KRAFT * 1.08, flou)
        r = np.stack([a + pan * 1.9 + g * 3.3, h, 0 * a], 1)
        t.eclat((hasard(g, 41.0) - 0.5) * 0.13 + 0.035 * bruit(r * 7.0, 1111) + 0.03 * np.sin(a * 2 * math.pi / 0.0068))
        t.pose(np.abs(a - l / 2) - 0.026, KRAFT * 1.3, 0.35)                                 # adhésif
        for quel, x0 in ((0, 0.062), (1, 0.075), (3, 0.075)):
            m = (pan == quel) * 1.0
            if m.any():
                for texte, haut, z in marques:
                    ecrire(t, texte, haut, a, h, x0, z, ENCRE, ou=m, force=0.85, flou=0.0008)
        for x in (0.028, 0.052):                # « haut » : deux flèches
            d = np.minimum(np.maximum(np.abs(a - l + x) - 0.0022, np.abs(h - 0.045) - 0.018),
                           np.maximum(np.abs(a - l + x) - (0.076 - h) * 0.6, np.abs(h - 0.068) - 0.008))
            t.pose(d, ENCRE, 0.85)
        u = np.minimum(np.minimum(a, l - a), np.minimum(h, 0.198 - h))
        t.eclat(-0.3 * np.exp(-u / 0.0035) - 0.14 * np.clip(bruit(r * 5.0, 1113) - 0.35, 0, 1))
        return t.c
    return f


def peindre_carton_dessus(q, flou):
    x, y, g = q.T
    t = Toile(len(q), KRAFT * 1.12, flou)
    r = np.stack([x + g, y, 0 * x], 1)
    t.eclat((hasard(g / 10, 43.0) - 0.5) * 0.1 + 0.04 * bruit(r * 6.0, 1115))
    t.pose(np.abs(x) - 0.026, KRAFT * 1.32, 0.6)
    t.trait(x, KRAFT * 0.5, l=0.0012, force=0.7)
    t.eclat(-0.3 * np.exp(-np.minimum(0.149 - np.abs(x), 0.199 - np.abs(y)) / 0.004))
    return t.c


def peindre_cartons_loin(filee):
    """Pile de cartons vue de loin, à plat ; `filee` : ses cornières, ses feuillards et sa fiche."""
    def f(q, flou):
        a, h, k = q.T
        pan = k % 10
        l = np.where(pan % 2 == 0, LC, BC)
        i, j = np.floor(a / l), np.floor(h / HC)
        u, v = a - i * l, h - j * HC
        t = Toile(len(q), KRAFT * 1.06, flou)
        t.eclat((hasard(i + 5 * j + 13 * pan, 7.0) - 0.5) * 0.15)
        t.pose(boite(u, v, 0.03, 0.17, 0.045, 0.15), ENCRE, 0.3)
        t.trait(np.minimum(np.minimum(u, l - u), np.minimum(v, HC - v)), KRAFT * 0.35, l=0.003, force=0.8)
        if filee:
            n = np.where(pan % 2 == 0, LP, BP)
            t.pose(np.minimum(a, n - a) - 0.05, np.array((192, 176, 146)) / 255)
            t.trait(np.where(pan % 2 == 0, np.abs(a - 0.6) - 0.33, a - 0.4), NOIR, l=0.0075, force=0.9)
            t.pose(np.where(pan == 0, boite(a, h, 0.495, 0.705, 0.62, 0.768), 9.0), BLANC)
        return t.c
    return f


def peindre_cartons_loin_dessus(filee):
    def f(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), KRAFT * 1.12, flou)
        u = np.abs((x + 0.6) / LC - np.round((x + 0.6) / LC)) * LC
        t.trait(np.minimum(u, np.abs(y)), KRAFT * 0.35, l=0.003, force=0.8)
        if filee:
            t.trait(np.minimum(np.abs(np.abs(x) - 0.33), np.abs(y)), NOIR, l=0.0075, force=0.9)
        return t.c
    return f


def palette_vivres(marques=RATIONS, fiche=('RATIONS', ('48 CARTONS', '288 JOURS', '580 KG'))):
    """Quarante-huit cartons, cornières de carton, feuillards de plastique."""
    p = repere()
    palette_nue(p)
    k = 0
    for h in range(RANGS):
        for i in range(4):
            for s in (-1, 1):
                k += 1
                e = (hasard(np.array([k, k + 0.3, k + 0.6]), 31.0) - 0.5) * (0.005, 0.006, 0.9)
                g = k % 5
                o = (-0.45 + LC * i + e[0], s * 0.2 + e[1], HP + HC * h)
                murs = [0] + ([1] if (i == 3) == (s < 0) and i in (0, 3) else [3] if i in (0, 3) else [])
                pave(repere(o, (0 if s < 0 else 180) + e[2]), -0.149, 0.149, -0.199, 0.199, 0.001, HC - 0.001, 'carton',
                     'carton-dessus' if h == RANGS - 1 else None, plan=f'carton-{g}-{len(murs)}{murs[-1]}', g=g,
                     murs=murs)
    z = HP + HC * RANGS
    for x in (-1, 1):
        for y in (-1, 1):
            a, b = x * 0.605, y * 0.405
            quad(p((a, b, HP)), p((a - x * 0.05, b, HP)), p((a - x * 0.05, b, z)), p((a, b, z)), (0, y, 0), 'corniere',
                 pas=(0, 0), plan='corniere')
            quad(p((a, b, HP)), p((a, b - y * 0.05, HP)), p((a, b - y * 0.05, z)), p((a, b, z)), (x, 0, 0), 'corniere',
                 pas=(0, 0), plan='corniere')
    for x in (-0.33, 0.33):
        cerclage(p, 'x', x, 0.404, 0.119, z, 'plastique', 0.015)
    cerclage(p, 'y', 0.0, 0.604, 0.119, z, 'plastique', 0.015)
    etiquette(p, -0.105, -0.408, HP + 0.62)
    pave(p, -LP / 2, LP / 2, -BP / 2, BP / 2, HP, z, 'cartons-loin', 'cartons-loin-dessus', plan='cartons-loin',
         pas=(1, 1), densite=0.35, loin=True)

    def corniere_(q, flou):
        t = Toile(len(q), np.array((192, 176, 146)) / 255, flou)
        t.eclat(0.06 * bruit(q * 9.0, 1117))
        return t.c

    return {**peintres_palette(), 'carton': peindre_carton(marques), 'carton-dessus': peindre_carton_dessus,
            'corniere': corniere_, 'plastique': gris(NOIR * 1.5, 1121, 2.0), 'galva': peindre_galva,
            'cartons-loin': peindre_cartons_loin(True), 'cartons-loin-dessus': peindre_cartons_loin_dessus(True),
            'fiche': peindre_fiche(*fiche)}


# ---------------------------------------------------------------------------
# Palette d'obus.

PROFIL = ((0.0, 0.069), (0.012, 0.0745), (0.055, 0.0772), (0.36, 0.0772), (0.54, 0.065), (0.70, 0.0335))
BOUCHON = ((0.70, 0.0365), (0.722, 0.0365), (0.733, 0.0))
FILES, PASX, PASY = 7, 0.168, 0.21


def revolution(p, c, profil, sorte, n, plan):
    t = np.linspace(0, 2 * math.pi, n + 1)
    A = np.array([np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t), 0 * t + c[2] + z], 1) for z, r in profil])
    s = cumul([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(profil, profil[1:])])
    U = np.stack([np.repeat(t[None] * 0.0775, len(A), 0), np.repeat(s[:, None], n + 1, 1)], 2)
    Q = np.stack([np.repeat(t[None], len(A), 0), np.repeat([[z] for z, _ in profil], n + 1, 1), 0 * U[..., 0]], 2)
    nappe(p(A), U, plan, sorte, p(np.array([(c[0], c[1], c[2] + z) for z, _ in profil])), (0, 0), q=Q)


def palette_obus():
    """Vingt et un obus de 155 mm debout, une tonne, bouchon de levage vissé, serrés sous un plateau."""
    p = repere()
    palette_nue(p)
    for i in range(FILES):
        for j in range(3):
            c = (PASX * (i - 3), PASY * (j - 1), HP)
            revolution(p, c, PROFIL, 'obus', 12, 'obus')
            revolution(p, c, BOUCHON, 'bouchon', 10, 'bouchon')
            g = np.linspace(0.1, math.pi - 0.1, 6)
            tuyau(p(np.stack([c[0] + 0.024 * np.cos(g), 0 * g + c[1], c[2] + 0.728 + 0.034 * np.sin(g)], 1)), 0.0062,
                  'bouchon-anneau', 4, bouts=False, lisse=True)
    z = HP + 0.548
    x, y = 0.595, 0.3
    for i, v in enumerate((-0.2025, 0.0, 0.2025)):      # plateau : les ogives le traversent
        planche(p, (-x, v, z + 0.011), (x, v, z + 0.011), 0.195, 0.022, 'lame', f'plateau-{i % 2}', 25 + i % 2)
    for a in (-0.42, 0.0, 0.42):
        cerclage(p, 'x', a, y + 0.002, 0.119, z + 0.022)
    cerclage(p, 'y', 0.105, x + 0.002, 0.119, z + 0.022)
    etiquette(p, -0.32, -y - 0.006, HP + 0.33)
    x, y = PASX * 3.45, PASY * 1.37
    pave(p, -x, x, -y, y, HP, z, 'obus-loin', plan='obus-loin', pas=(1, 1), densite=0.5, loin=True)
    pave(p, -0.595, 0.595, -0.3, 0.3, z, z + 0.022, 'lame-loin', 'plateau-loin', plan='plateau-loin', pas=(1, 1),
         densite=0.5, loin=True)
    pave(p, -PASX * 3.3, PASX * 3.3, -PASY * 1.2, PASY * 1.2, z + 0.022, HP + 0.733, 'ogives-loin', 'ogives-dessus',
         plan='ogives-loin', pas=(1, 1), densite=0.5, loin=True)
    vert = OBUS * 0.92

    def obus(q, flou):
        a, h, _ = q.T
        t = Toile(len(q), vert, flou)
        r = np.stack([np.cos(a), np.sin(a), h * 6], 1)
        t.eclat(0.06 * bruit(r * 3.0, 1131) + 0.05 * bruit(r * 13.0, 1132))
        t.pose(np.abs(h - 0.095) - 0.0155, CUIVRE)
        t.trait(h - 0.095, CUIVRE * 0.7, l=0.0015, force=0.6)
        s = a * 0.0772
        for s0 in (0.121, 0.364):               # face à +y et face à -y
            for chaine, haut, z0, large in (('155', 0.05, 0.33, 0.09), ('EXPLOSIF', 0.022, 0.29, 0.113),
                                            ('LOT 4-29', 0.022, 0.255, 0.103)):
                ecrire(t, chaine, haut, s, h, s0 - large / 2, z0, JAUNE, flou=0.0009)
        t.trait(h - 0.47, JAUNE, l=0.006, force=0.95)
        e = np.clip(bruit(r * (6.0, 6.0, 3.0), 1133) - 0.62, 0, 1) * 1.6
        t.c += (np.array((120, 118, 110), np.float32) / 255 - t.c) * np.clip(e, 0, 0.6)[:, None].astype(np.float32)
        t.eclat(-0.2 * np.exp(-h / 0.03))
        return t.c

    def obus_loin(q, flou):
        a, h, k = q.T
        t = Toile(len(q), vert, flou)
        pas = np.where(k % 2 == 0, PASX, PASY)
        w = (a - np.where(k % 2 == 0, PASX * 3.45, PASY * 1.37)) / pas + 0.5
        u = np.abs(w % 1 - 0.5) * 2             # 0 au milieu d'un obus, 1 entre deux
        t.eclat(0.12 - 0.75 * u ** 3)
        t.pose(np.abs(h - 0.095) - 0.0155, CUIVRE * 0.9)
        t.pose(np.maximum((u - 0.45) * 0.08, np.abs(h - 0.31) - 0.05), JAUNE, 0.45)
        t.pose(np.where(k == 0, boite(a, h, 0.26, 0.47, 0.33, 0.478), 9.0), BLANC)
        return t.c

    def ogives(q, flou):
        a, z, k = q.T
        t = Toile(len(q), vert * 0.9, flou)     # ogives vertes, bouchons jaunes
        pas, m = np.where(k % 2 == 0, PASX, PASY), np.where(k % 2 == 0, PASX * 3.3, PASY * 1.2)
        u = np.abs(((a - m) / pas + 0.5) % 1 - 0.5) * 2
        t.eclat(0.1 - 0.7 * u ** 2)
        t.pose(np.maximum(0.108 - z, (u - 0.55) * 0.09), JAUNE * 0.9)
        return t.c

    def ogives_dessus(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), vert * 0.55, flou)
        u, v = (np.abs((c / pas + 0.5) % 1 - 0.5) * pas for c, pas in ((x, PASX), (y, PASY)))
        t.pose(np.hypot(u, v) - 0.045, JAUNE)
        return t.c

    bois = {k: gris(PALETTE * f, 1141 + i, 1.5) for i, (k, f) in enumerate((('lame-loin', 0.95), ('plateau-loin', 1.0)))}
    return {**peintres_palette(), 'obus': obus, 'bouchon': gris(JAUNE, 1151, 2.0),
            'bouchon-anneau': gris(JAUNE * 0.95, 1153, 2.0), 'feuillard': peindre_feuillard, 'galva': peindre_galva,
            'obus-loin': obus_loin, 'ogives-loin': ogives, 'ogives-dessus': ogives_dessus, **bois,
            'fiche': peindre_fiche('OBUS DE 155 MM', ('21 COUPS', 'EXPLOSIF', '1000 KG'), '1.1')}

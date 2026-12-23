# Conteneurs de 20 pieds (E-01) : l'abri modulaire, et les pièces dont depots.py fait son dépôt de
# munitions. Importé par constructions.py. Ne se lance pas seul.
#
# Un conteneur se pose contre son voisin et s'empile : rien ne dépasse de son cadre, ni du dessus de
# ses coins. Une paroi se lit dans le sens direct vu de dessus : q = (abscisse depuis son bout gauche
# vu de dehors, z, rang de la paroi), rang 0 vers -y, 1 vers +x, 2 vers +y, 3 vers -x.
import math
import numpy as np

from formes import *
from toiles import salir

VERT_ARMEE = np.array((84, 88, 62)) / 255
SABLE = np.array((152, 138, 108)) / 255
POCHOIR = np.array((208, 204, 186)) / 255
ORANGE = np.array((226, 106, 26)) / 255
ALU = np.array((168, 170, 166)) / 255
ACIER = np.array((112, 114, 110)) / 255
ROUGE = np.array((164, 34, 30)) / 255

LONGUEUR, LARGEUR, HAUTEUR = 6.058, 2.42, 2.591
SEUIL, LINTEAU = 0.17, 2.49     # bas et haut des parois
RETRAIT = 0.05                  # des parois derrière le cadre
ONDE = (0.0, 0.096, 0.139, 0.235, 0.278)    # une onde de la tôle : crête, pente, creux, pente (à arêtes vives)


# ---------------------------------------------------------------------------
# Peintures.


def losange(t, a, z, a0, z0, r, chaine='1.1', ou=1.0):
    """Étiquette de danger des explosifs : losange orange bordé de noir."""
    d = np.where(np.asarray(ou) > 0, (np.abs(a - a0) + np.abs(z - z0) - r) / math.sqrt(2), 9.0)
    t.pose(d, ORANGE)
    t.trait(d + 0.05 * r, NOIR, l=0.02 * r, force=0.9)
    e = np.hypot(a - a0, z - z0 - 0.42 * r) / r             # la bombe qui éclate
    rayons = np.cos(np.arctan2(z - z0 - 0.42 * r, a - a0) * 7) * 0.07 + 0.17
    t.pose(np.where(d < 0, (e - rayons) * r, 9.0), NOIR)
    ecrire(t, chaine, 0.24 * r, a, z, a0 - 0.053 * r * len(chaine), z0 - 0.17 * r, NOIR, ou=(d < 0) * 1.0, flou=0.002)
    ecrire(t, '1', 0.2 * r, a, z, a0 - 0.05 * r, z0 - 0.68 * r, NOIR, ou=(d < 0) * 1.0, flou=0.002)


def peindre_tole(couleur, graine, textes=(), losanges=(), usure=1.0):
    """Tôle ondulée peinte. `textes` : (paroi, chaîne, hauteur, abscisse, z) ; `losanges` : (paroi, abscisse,
    z, demi-diagonale)."""
    def f(q, flou):
        s, z, k = q.T
        t = Toile(len(q), couleur, flou)
        p = np.stack([s + 9.7 * k, z, 0 * s + graine * 0.31], 1)
        t.eclat(0.055 * bruit(p * 0.55, graine) + 0.035 * bruit(p * (3.0, 0.8, 1), graine + 1)
                + 0.03 * bruit(p * 7.0, graine + 2) + 0.018 * bruit(p * 34.0, graine + 3))
        for paroi, chaine, h, a0, z0 in textes:
            m = 0.78 + 0.25 * bruit(p * 11.0, graine + 4)
            ecrire(t, chaine, h, s, z, a0, z0, POCHOIR, ou=np.where(k == paroi, m, 0.0), force=0.9, flou=0.002)
        for paroi, a0, z0, r in losanges:
            losange(t, s, z, a0, z0, r, ou=k == paroi)
        coulures(t, p[:, 0], z, graine + 5, 0.8 * usure, rouille=0.8)
        # Éclats de peinture : aux chocs, puis le long du bas.
        n = bruit(p * 4.2, graine + 6) + 0.55 * bruit(p * 13.0, graine + 7) + 0.35 * np.exp(-(z - SEUIL) / 0.12)
        rouiller(t, np.clip((n - 1.12 + 0.1 * (usure - 1)) * 5.0, 0, 1) * 0.9)
        salir(t, z - SEUIL, p, graine + 8, 0.45, 0.7)
        return t.c
    return f


def peindre_cadre(couleur, graine):
    """Montants et longerons ; les fourreaux des fourches sont peints dans les longerons du bas."""
    def f(q, flou):
        a, z, k = q.T
        l = k % 1000
        t = Toile(len(q), couleur * 0.94, flou)
        p = np.stack([a + 3.3 * np.floor(k / 1000), z * 2, 0 * a], 1)
        t.eclat(0.06 * bruit(p * 1.2, graine) + 0.05 * bruit(p * 8.0, graine + 1))
        bas = (l > 5) & (z < 0.2)
        for c in (-1.03, 1.03):
            d = np.where(bas, boite(a, z, l / 2 + c - 0.18, l / 2 + c + 0.18, 0.045, 0.135, 0.01), 9.0)
            t.pose(d - 0.012, couleur * 0.7)
            t.pose(d, NOIR * 0.7)
        rouiller(t, np.clip((bruit(p * 3.7, graine + 2) + 0.6 * bruit(p * 15.0, graine + 3) - 0.75) * 4.0, 0, 1) * 0.9)
        return t.c
    return f


def peindre_coin(couleur, graine):
    """Pièce de coin moulée, son trou oblong sur chaque face."""
    def f(q, flou):
        a, z, k = q.T
        l = k % 1000
        t = Toile(len(q), couleur * 0.8, flou)
        t.eclat(0.12 * bruit(q * (14.0, 14.0, 1), graine) + 0.06 * bruit(q * (60.0, 60.0, 1), graine + 1))
        d = boite(a, z, l / 2 - 0.04, l / 2 + 0.04, 0.026, 0.09, 0.03)
        t.pose(d - 0.008, couleur * 0.6)
        t.pose(d, NOIR * 0.6)
        rouiller(t, np.clip((bruit(q * (19.0, 19.0, 1), graine + 2) - 0.2) * 2.0, 0, 0.8))
        return t.c
    return f


def peindre_toit(couleur, graine):
    def f(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), couleur * 1.04, flou)
        p = np.stack([x, y, 0 * x], 1)
        t.eclat(0.08 * bruit(p * 0.8, graine) + 0.05 * bruit(p * 6.0, graine + 1)
                - 0.2 * np.clip(bruit(p * 1.5, graine + 2) - 0.1, 0, 1))
        rouiller(t, np.clip((bruit(p * 2.4, graine + 3) + 0.5 * bruit(p * 9.0, graine + 4) - 0.85) * 3.0, 0, 1) * 0.85)
        return t.c
    return f


def peindre_vantail(couleur, graine, losanges=(), textes=()):
    """Vantail d'origine : joint de caoutchouc, étiquettes. q = (abscisse depuis les gonds, z, rang)."""
    def f(q, flou):
        a, z, k = q.T
        a = np.where(k == 1, 1.15 - a, a)           # gonds à droite : le texte se lit quand même de gauche à droite
        t = Toile(len(q), couleur, flou)
        p = np.stack([a + 2.9 * k, z, 0 * a], 1)
        t.eclat(0.06 * bruit(p * 0.9, graine) + 0.05 * bruit(p * 8.0, graine + 1))
        for n, chaine, h, a0, z0 in textes:
            ecrire(t, chaine, h, a, z, a0, z0, POCHOIR, ou=np.where(k == n, 0.85, 0.0), flou=0.002)
        for n, a0, z0, r in losanges:
            losange(t, a, z, a0, z0, r, ou=k == n)
        coulures(t, p[:, 0], z, graine + 3, 1.0)
        rouiller(t, np.clip((bruit(p * 4.0, graine + 4) + 0.5 * bruit(p * 14.0, graine + 5) - 1.0) * 4.0, 0, 1) * 0.9)
        t.pose(-boite(a, z, 0.02, 1.13, SEUIL + 0.03, LINTEAU - 0.03, 0.03), NOIR * 1.3)
        salir(t, z - SEUIL, p, graine + 6, 0.4, 0.6)
        return t.c
    return f


# ---------------------------------------------------------------------------
# Pièces.


def ondes(s0, s1):
    """Abscisses de s0 à s1 où la tôle change de pente, et son creux (0 : crête, 1 : fond) à chacune."""
    n = np.arange(math.floor(s0 / ONDE[-1]), math.ceil(s1 / ONDE[-1]) + 1)
    s = (n[:, None] * ONDE[-1] + np.array(ONDE[:-1])[None]).ravel()
    s = np.concatenate([[s0], s[(s > s0 + 0.004) & (s < s1 - 0.004)], [s1]])
    return s, np.interp(s % ONDE[-1], ONDE, (0, 0, 1, 1, 0))


def tole(o, u, s0, s1, z0, z1, rang, plan, sorte='tole', creux=0.036):
    """Tôle ondulée verticale, d'abscisses s0 à s1 depuis `o` vers `u` ; l'extérieur est à droite de `u`."""
    o, u = np.asarray(o, float), np.asarray(u, float)
    n = np.array([u[1], -u[0]])
    s, c = ondes(s0, s1)
    xy = o + s[:, None] * u - (c * creux)[:, None] * n
    P = np.stack([np.concatenate([xy, np.full((len(s), 1), z)], 1) for z in (z0, z1)])
    uv = np.stack([np.stack([s, 0 * s + z], 1) for z in (z0, z1)])
    nappe(P, uv, plan, sorte, (*n, 0), (1, 4), q=np.concatenate([uv, uv[..., :1] * 0 + rang], 2))


def coin(x, y, sx, sy, z, teinte=''):
    """Pièce de coin : son angle extérieur en (x, y)."""
    a, b = sorted((x, x - sx * 0.178)), sorted((y, y - sy * 0.162))
    bloc(*a, *b, z, z + 0.118, 'coin' + teinte, plan='coin-iso' + teinte, densite=1.3)


def cadre(x0, x1, y0, y1, teinte=''):
    """Coins, montants, longerons et traverses d'un conteneur posé au sol ; `teinte` : suffixe des sortes et des
    plans de peinture, quand un modèle a des conteneurs de couleurs différentes."""
    h, t = HAUTEUR, teinte
    for x, sx in ((x0, -1), (x1, 1)):
        for y, sy in ((y0, -1), (y1, 1)):
            for z in (0.0, h - 0.118):
                coin(x, y, sx, sy, z, t)
            a, b = sorted((x - sx * 0.006, x - sx * 0.12)), sorted((y - sy * 0.006, y - sy * 0.1))
            bloc(*a, *b, 0.118, h - 0.118, 'cadre' + t, plan='montant' + t)
        a = sorted((x - sx * 0.01, x - sx * 0.09))
        bloc(*a, y0 + 0.095, y1 - 0.095, 0.02, SEUIL, 'cadre' + t, plan='traverse-basse' + t)
        bloc(*a, y0 + 0.095, y1 - 0.095, LINTEAU, h - 0.012, 'cadre' + t, plan='traverse-haute' + t)
    for y, sy in ((y0, -1), (y1, 1)):
        b = sorted((y - sy * 0.01, y - sy * 0.09))
        bloc(x0 + 0.115, x1 - 0.115, *b, 0.02, SEUIL, 'cadre' + t, plan='longeron-bas' + t)
        bloc(x0 + 0.115, x1 - 0.115, *b, LINTEAU, h - 0.012, 'cadre' + t, plan='longeron-haut' + t)


def toit(x0, x1, y0, y1, teinte=''):
    """Toit de tôle, ses ondes en travers, un peu sous les coins."""
    s, c = ondes(0.05, x1 - x0 - 0.05)
    P = np.array([[(x0 + a, y, HAUTEUR - 0.03 - 0.02 * b) for a, b in zip(s, c)] for y in (y0 + 0.05, y1 - 0.05)])
    nappe(P, P[..., :2], 'toit' + teinte, 'toit' + teinte, (0, 0, 1), (1, 4), densite=0.6)


def parois(x0, x1, y0, y1):
    """Origine et direction des quatre parois, dans le sens direct."""
    e = RETRAIT
    return (((x0, y0 + e), (1, 0)), ((x1 - e, y0), (0, 1)), ((x1, y1 - e), (-1, 0)), ((x0 + e, y1), (0, -1)))


def repere(o, u):
    """Point (abscisse, saillie vers l'extérieur, z) d'une paroi."""
    o, u = np.asarray(o, float), np.asarray(u, float)
    n = np.array([u[1], -u[0]])
    return lambda a, e, z: np.array([*(o + a * u + e * n), z])


def plaque(p, a0, a1, z0, z1, e0, e1, sorte, plan=None, densite=1.0, pas=(1, 1), chant=None, rang=0):
    """Plaque droite sur une paroi de repère `p`, de la saillie e0 à e1. q de la face : (abscisse depuis a0,
    hauteur depuis z0, rang)."""
    n = p(0, 1, 0) - p(0, 0, 0)
    q = np.array([[(0, 0, rang), (a1 - a0, 0, rang)], [(0, z1 - z0, rang), (a1 - a0, z1 - z0, rang)]], float)
    quad(p(a0, e1, z0), p(a1, e1, z0), p(a1, e1, z1), p(a0, e1, z1), n, sorte, pas, densite, plan, q)
    tour = [(a0, z0), (a1, z0), (a1, z1), (a0, z1), (a0, z0)]
    A = np.array([[p(a, e, z) for a, z in tour] for e in (e0, e1)])
    L = cumul([a1 - a0, z1 - z0, a1 - a0, z1 - z0])
    u = np.stack([np.stack([L * 0 + e, L], 1) for e in (0.0, abs(e1 - e0))])
    c = A.mean(axis=1)
    nappe(A, u, plan_neuf('chant'), chant or sorte + '-chant', c, pas, densite=0.5 * densite)


def baie(p, a0, a1, z0, z1, l=0.055, e0=-0.05, e1=0.022, sorte='dormant'):
    """Encadrement d'une ouverture, autour de (a0, a1, z0, z1)."""
    for b0, b1, y0, y1 in ((a0 - l, a1 + l, z1, z1 + l), (a0 - l, a1 + l, z0 - l, z0), (a0 - l, a0, z0, z1),
                           (a1, a1 + l, z0, z1)):
        plaque(p, b0, b1, y0, y1, e0, e1, sorte, chant=sorte, pas=(0, 0) if b1 - b0 < 0.1 else (1, 1))


def tige(p, a, b, r, sorte='barreau', n=5):
    """Barre ronde entre deux points (abscisse, saillie, z) d'une paroi."""
    barre(p(*a), p(*b), r, sorte, n)


def vantail(o, u, rang, dehors=1, teinte=''):
    """Vantail d'origine, large de 1,15 m : `o` ses gonds, `u` vers son bord libre ; `dehors` : côté de la face
    extérieure (1 : à droite de `u`)."""
    o, u, sorte = np.asarray(o, float), np.asarray(u, float), 'vantail' + teinte
    n = np.array([u[1], -u[0]]) * dehors
    p = lambda a, e, z: np.array([*(o + a * u + e * n), z])
    z0, z1, l = SEUIL + 0.01, LINTEAU - 0.01, 1.15
    # Face extérieure : quatre bandes en creux.
    Z, E = [z0], [0.0]
    for i in range(4):
        c = z0 + 0.32 + 0.555 * i
        Z += [c - 0.2, c - 0.165, c + 0.165, c + 0.2]
        E += [0.0, -0.025, -0.025, 0.0]
    Z.append(z1); E.append(0.0)
    P = np.array([[p(a, e, z) for a in (0.0, l)] for z, e in zip(Z, E)])
    uv = np.array([[(a, z) for a in (0.0, l)] for z in Z])
    nappe(P, uv, f'{sorte}-{rang}', sorte, (*n, 0), (len(Z) - 1, 1), q=np.array([[(a, z, rang) for a in (0, l)]
                                                                               for z in Z], float))
    # Dos et chants.
    tour = [(l, 0.0), (l, -0.05), (0, -0.05), (0, 0.0)]
    A = np.array([[p(a, e, z) for a, e in tour] for z in (z0, z1)])
    nappe(A, np.array([[(b, z) for b in cumul([0.05, l, 0.05])] for z in (z0, z1)]), f'dos-{sorte}',
          'cadre' + teinte, A.mean(1), densite=0.35)
    for a in (0.34, 0.86):                      # barres de condamnation, leurs cames et leurs guides
        barre(p(a, 0.032, z0 - 0.02), p(a, 0.032, z1 + 0.02), 0.017, 'galva', 6, pas=(1, 2))
        for z in (z0 + 0.04, 0.62, 1.5, z1 - 0.04):
            c = p(a, 0.022, z)
            poutre(c - (*(u * 0.05), 0), c + (*(u * 0.05), 0), 0.05, 0.045, 'galva', haut=(*n, 0), pas=(0, 0),
                   plan='guide', graine=3)
        d = 0.42 if a < 0.6 else -0.42
        poutre(p(a, 0.05, 1.12), p(a + d, 0.05, 1.12 - 0.02), 0.035, 0.012, 'galva', haut=(*n, 0), pas=(0, 0),
               plan='poignee', graine=4)
    for z in (0.35, 0.95, 1.65, 2.3):           # gonds
        barre(p(0.0, 0.012, z - 0.06), p(0.0, 0.012, z + 0.06), 0.02, 'galva', 6)


def conteneur(x0, y0, teinte='', ouvert=False):
    """Conteneur de 20 pieds, son angle vers -x et -y en (x0, y0), ses portes vers +x."""
    x1, y1 = x0 + LONGUEUR, y0 + LARGEUR
    cadre(x0, x1, y0, y1, teinte)
    toit(x0, x1, y0, y1, teinte)
    W = parois(x0, x1, y0, y1)
    for k, l in ((0, LONGUEUR), (2, LONGUEUR), (3, LARGEUR)):       # les deux flancs ont la même peinture
        tole(*W[k], 0.1, l - 0.1, SEUIL, LINTEAU, k, f'tole{teinte}-{k % 2}', 'tole' + teinte)
    for rang, (y, s) in enumerate(((y0 + 0.055, 1), (y1 - 0.055, -1))):
        a = math.radians((96 if s > 0 else 101) if ouvert else 0)
        vantail((x1 - 0.062, y), (math.sin(a), s * math.cos(a)), rang, s, teinte)


# ---------------------------------------------------------------------------
# Abri modulaire : 6,06 × 2,42 × 2,59 m, un conteneur aménagé en bureau.


def peindre_vitre(q, flou):
    """Fenêtre coulissante : deux vantaux d'aluminium, stores à lames baissés à moitié."""
    a, z, petite = q.T
    l, h = 1.4 - 0.6 * petite, 0.95 - 0.45 * petite
    t = Toile(len(q), VITRE * 1.25, flou)
    t.eclat(0.5 * (z / h) + 0.25 * np.clip(np.sin((a * 1.1 + z) * 5.0), 0.3, 1))
    store = np.where(a < l / 2, z - 0.42 * h, z - 0.2 * h)
    lame = 0.5 + 0.5 * np.sin(z * 2 * math.pi / 0.032)
    m = np.clip(store / 0.004, 0, 1) * (0.42 + 0.3 * lame)
    t.c += (np.array((150, 148, 136), np.float32) / 255 * 0.62 - t.c) * m[:, None].astype(np.float32)
    bord = np.minimum(np.minimum(a, l - a), np.minimum(z, h - z))
    t.pose(np.minimum(bord, np.abs(a - l / 2)) - 0.028, ALU * 0.9)
    t.trait(np.minimum(bord, np.abs(a - l / 2)) - 0.03, NOIR, l=0.004, force=0.8)
    t.eclat(0.04 * bruit(q * (9.0, 9.0, 1), 611) - 0.1 * np.clip(bruit(q * (2.0, 5.0, 1), 612), 0, 1))
    return t.c


def peindre_porte(q, flou):
    """Porte de service en acier : hublot grillagé, poignée, plaque de propreté, numéro."""
    a, z, _ = q.T
    t = Toile(len(q), VERT_ARMEE * 1.14, flou)
    p = np.stack([a, z, 0 * a], 1)
    t.eclat(0.05 * bruit(p * 1.4, 621) + 0.04 * bruit(p * 11.0, 622))
    d = boite(a, z, 0.27, 0.65, 1.32, 1.8, 0.03)
    t.pose(d - 0.03, ALU * 0.75)
    t.pose(d, VITRE * 1.5)
    g = np.minimum(np.abs((a / 0.03) % 1 - 0.5), np.abs((z / 0.03) % 1 - 0.5)) * 0.03
    t.pose(np.where(d < 0, g - 0.002, 9.0), ACIER * 0.8, 0.5)
    t.pose(boite(a, z, 0.06, 0.86, 0.05, 0.3, 0.01), ALU * 0.72)
    rouiller(t, np.clip((bruit(p * 5.0, 623) + 0.5 * bruit(p * 17.0, 624) - 1.05) * 4.0, 0, 1))
    k = np.clip(0.3 - np.hypot(a - 0.8, z - 1.0), 0, 1)
    t.eclat(-0.5 * k)
    salir(t, z, p, 625, 0.35, 0.7)
    return t.c


def peindre_clim(q, flou):
    """Climatiseur encastré : grille à lames, ventilateur."""
    a, z, _ = q.T
    t = Toile(len(q), np.array((186, 184, 172)) / 255, flou)
    t.eclat(0.05 * bruit(q * (6.0, 6.0, 1), 631))
    d = np.hypot(a - 0.36, z - 0.31)
    t.pose(d - 0.25, NOIR * 1.1)
    r = np.arctan2(z - 0.31, a - 0.36) + d * 5
    t.pose(np.where(np.cos(r * 5) > 0.1, d - 0.23, 9.0), ACIER * 0.55)
    t.pose(np.maximum(np.abs((d / 0.032) % 1 - 0.5) * 0.032 - 0.005, d - 0.25), ALU * 0.8)
    t.pose(d - 0.05, ALU * 0.8)
    g = boite(a, z, 0.68, 0.92, 0.08, 0.54, 0.01)
    t.pose(np.where(np.sin(z * 2 * math.pi / 0.036) > -0.1, g, 9.0), NOIR * 1.3)
    t.trait(boite(a, z, 0.0, 0.98, 0.0, 0.62), JOINT, l=0.012, force=0.7)
    coulures(t, a * 2, z * 2, 632, 1.6)
    return t.c


def peindre_armoire(q, flou):
    """Armoire électrique : éclair, serrure, prise."""
    a, z, _ = q.T
    t = Toile(len(q), np.array((150, 152, 146)) / 255, flou)
    t.eclat(0.05 * bruit(q * (7.0, 7.0, 1), 641))
    t.trait(boite(a, z, 0.02, 0.48, 0.02, 0.68, 0.02), JOINT * 0.7, l=0.005, force=0.9)
    tri = poly(a, z, [(0.13, 0.36), (0.37, 0.36), (0.25, 0.57)])
    t.pose(tri, JAUNE)
    t.trait(tri + 0.012, NOIR, l=0.006, force=0.9)
    t.pose(poly(a, z, [(0.262, 0.525), (0.225, 0.455), (0.25, 0.455), (0.238, 0.39), (0.278, 0.47), (0.252, 0.47)]),
           NOIR)
    t.pose(np.hypot(a - 0.42, z - 0.3) - 0.018, NOIR)
    coulures(t, a * 3, z * 2, 642, 1.2)
    return t.c


def peindre_volet(q, flou):
    a, z, _ = q.T
    t = Toile(len(q), VERT_ARMEE * 1.05, flou)
    p = np.stack([a, z, 0 * a], 1)
    t.eclat(0.06 * bruit(p * 2.0, 651) + 0.05 * bruit(p * 12.0, 652))
    d = boite(a, z, 0.05, 0.6, 0.06, 0.9, 0.02)
    t.trait(d, VERT_ARMEE * 0.55, l=0.008, force=0.8)
    for c in (0.0, 1.0):
        w = np.abs((a - 0.325) / 0.27 - (1 - 2 * c) * (z - 0.48) / 0.42) * 0.22
        t.eclat(np.where((d < 0) & (w < 0.018), 0.12, 0))
    rouiller(t, np.clip((bruit(p * 5.0, 653) + 0.5 * bruit(p * 16.0, 654) - 0.95) * 4.0, 0, 1))
    return t.c


def abri_modulaire():
    x0, x1, y0, y1 = -LONGUEUR / 2, LONGUEUR / 2, -LARGEUR / 2, LARGEUR / 2
    cadre(x0, x1, y0, y1)
    toit(x0, x1, y0, y1)
    W = parois(x0, x1, y0, y1)
    # Parois : la tôle s'arrête aux ouvertures (abscisses, bas, haut).
    P, F, A = (0.95, 1.87, SEUIL + 0.02, 2.17), (3.3, 4.7, 1.05, 2.0), (3.6, 4.4, 1.5, 2.0)
    for rang, trous in ((0, (P, F)), (2, (A,)), (3, ((0.72, 1.7, 1.5, 2.12),))):
        l = LONGUEUR if rang % 2 == 0 else LARGEUR
        s = 0.1
        for a0, a1, b0, b1 in trous:
            tole(*W[rang], s, a0, SEUIL, LINTEAU, rang, plan_neuf('tole'))
            if b0 > SEUIL + 0.1:
                tole(*W[rang], a0, a1, SEUIL, b0, rang, plan_neuf('tole'))
            tole(*W[rang], a0, a1, b1, LINTEAU, rang, plan_neuf('tole'))
            s = a1
        tole(*W[rang], s, l - 0.1, SEUIL, LINTEAU, rang, plan_neuf('tole'))
    for rang, (y, s) in enumerate(((y0 + 0.055, 1), (y1 - 0.055, -1))):
        vantail((x1 - 0.062, y), (0, s), rang, s)
    # Façade : porte, fenêtre et ses volets rabattus sur la tôle, lampe, aération.
    p = repere(*W[0])
    baie(p, *P, e1=0.03)
    plaque(p, *P, -0.05, -0.02, 'porte', chant='dormant')
    tige(p, (1.76, 0.03, 1.17), (1.64, 0.03, 1.17), 0.012, 'galva')
    tige(p, (1.76, -0.02, 1.17), (1.76, 0.03, 1.17), 0.014, 'galva')
    for z in (0.5, 1.2, 1.9):
        tige(p, (0.95, 0.03, z - 0.06), (0.95, 0.03, z + 0.06), 0.014, 'galva')
    baie(p, *F, e1=0.02, sorte='alu')
    plaque(p, *F, -0.05, -0.015, 'vitre', chant='alu')
    for a in (3.3 - 0.06 - 0.65, 4.7 + 0.06):
        plaque(p, a, a + 0.65, 1.04, 2.0, 0.003, 0.028, 'volet', plan='volet', chant='dormant')
    for a in (3.24, 4.76):
        for z in (1.2, 1.84):
            tige(p, (a, 0.03, z - 0.05), (a, 0.03, z + 0.05), 0.014, 'galva')
    for z in (1.29, 1.53, 1.77):
        tige(p, (3.27, 0.022, z), (4.73, 0.022, z), 0.009)
    plaque(p, 1.3, 1.52, 2.27, 2.39, 0.0, 0.045, 'lampe', chant='dormant')
    plaque(p, 5.52, 5.82, 2.05, 2.3, 0.0, 0.02, 'grille', chant='dormant')
    plaque(p, 2.12, 2.42, 1.35, 1.75, 0.0, 0.012, 'affiche', chant='alu', densite=1.4)
    # Derrière : jour en hauteur à barreaux, armoire électrique et ses gaines.
    p = repere(*W[2])
    baie(p, *A, e1=0.02, sorte='alu')
    plaque(p, *A, -0.05, -0.015, 'vitre', chant='alu', rang=1)
    for a in np.linspace(3.72, 4.28, 5):
        tige(p, (a, 0.02, 1.47), (a, 0.02, 2.03), 0.009)
    plaque(p, 1.0, 1.5, 0.85, 1.55, 0.0, 0.048, 'armoire', chant='gris')
    for a, z0, z1 in ((1.15, 1.55, 2.5), (1.25, 1.55, 2.5), (1.3, 0.2, 0.85)):
        tige(p, (a, 0.016, z0), (a, 0.016, z1), 0.014, 'noir')
    plaque(p, 5.3, 5.6, 0.35, 0.6, 0.0, 0.02, 'grille', chant='dormant')
    # Bout : climatiseur encastré, son écoulement.
    p = repere(*W[3])
    baie(p, 0.72, 1.7, 1.5, 2.12, e1=0.03)
    plaque(p, 0.72, 1.7, 1.5, 2.12, -0.05, 0.022, 'clim', chant='gris')
    tige(p, (0.85, 0.01, 1.45), (0.85, 0.01, 0.2), 0.012, 'noir')

    def affiche(q, flou):
        a, z, _ = q.T
        t = Toile(len(q), np.array((222, 220, 208)) / 255, flou)
        for i, l in enumerate((0.16, 0.22, 0.2, 0.22, 0.12)):
            t.pose(boite(a, z, 0.04, 0.04 + l, 0.25 - 0.045 * i, 0.262 - 0.045 * i), NOIR * 2.5, 0.8)
        t.pose(boite(a, z, 0.04, 0.26, 0.31, 0.36), np.array((34, 56, 128)) / 255)
        t.eclat(0.06 * bruit(q * (12.0, 12.0, 1), 661))
        return t.c

    def grille(q, flou):
        a, z, _ = q.T
        t = Toile(len(q), ACIER, flou)
        d = boite(a, z, 0.03, 0.27, 0.03, 0.22, 0.01)
        t.pose(np.where(np.sin(z * 2 * math.pi / 0.036) > -0.1, d, 9.0), NOIR)
        t.eclat(0.08 * bruit(q * (14.0, 14.0, 1), 663))
        return t.c

    def lampe(q, flou):
        a, z, _ = q.T
        t = Toile(len(q), np.array((226, 220, 190)) / 255, flou)
        t.trait(np.minimum(np.abs(a - 0.073), np.abs(a - 0.147)), NOIR, l=0.005, force=0.9)
        t.trait(boite(a, z, 0, 0.22, 0, 0.12), NOIR, l=0.012, force=0.9)
        return t.c

    textes = ((2, 'ARMEE DE TERRE', 0.17, 1.95, 1.25), (2, 'TARE 3 150 KG', 0.07, 1.95, 1.06))
    return {'tole': peindre_tole(VERT_ARMEE * 1.1, 601, textes, usure=0.8), 'cadre': peindre_cadre(VERT_ARMEE, 605),
            'coin': peindre_coin(VERT_ARMEE, 607), 'toit': peindre_toit(VERT_ARMEE, 609),
            'vantail': peindre_vantail(VERT_ARMEE * 1.1, 615), 'vitre': peindre_vitre, 'porte': peindre_porte,
            'clim': peindre_clim, 'armoire': peindre_armoire, 'volet': peindre_volet, 'affiche': affiche,
            'grille': grille, 'lampe': lampe, **ferrures()}


def ferrures():
    """Peintures des petites pièces de métal."""
    return {'galva': gris(ACIER * 1.15, 671, 1.8), 'dormant': gris(VERT_ARMEE * 0.8, 673, 1.6),
            'alu': gris(ALU, 675, 1.2), 'gris': gris(ACIER * 1.2, 677, 1.4), 'noir': gris(NOIR * 1.3, 679, 1.2),
            'barreau': gris(ACIER * 0.7, 681, 1.6)}

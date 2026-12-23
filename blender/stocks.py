# Stocks lourds des dépôts (E-01, D-05) : eau et retardant en cuves grillagées, métaux, pneus, chenilles, tubes de
# canon, corps en housses ; et la citerne souple, le sac de vivres et le sac de sable seuls. Voir piles.py.
# Importé par objets.py. Ne se lance pas seul. Formes relevées sur des photographies (approchées, à vérifier).
from piles import *
from piles import sac as sac_de_farine
from defenses import peindre_sac as peindre_sac_de_sable, sac as sac_de_sable
from depots import CITERNE, citerne, peindre_citerne
from formes import BLANC_FR, METAL, NOIR
from roulants import PNEU, face, peindre_pneu, plaque, pneu_nu, tourne

LC, BC = 1.2, 1.0                       # cuve de 1 000 litres
PVC = np.array((52, 56, 46)) / 255
CUIVRE, LAITON, PLOMB = (np.array(c) / 255 for c in ((186, 102, 66), (178, 146, 72), (112, 116, 124)))
CALAMINE = np.array((82, 88, 98)) / 255


# ---------------------------------------------------------------------------
# Cuves grillagées.


def cuve(couleur, textes, fond):
    """Cuve de plastique de 1 000 litres dans sa cage galvanisée, sur palette d'acier ; `couleur` : du liquide vu au
    travers ; `textes` : (chaîne, hauteur, abscisse, z) de l'étiquette, `fond` : sa couleur."""
    p = repere()
    x, y = LC / 2, BC / 2
    for i in (-1, 0, 1):                        # patins et bac
        for j in (-1, 0, 1):
            pave(p, i * (x - 0.07) - 0.06, i * (x - 0.07) + 0.06, j * (y - 0.06) - 0.05, j * (y - 0.06) + 0.05, 0.02, 0.11, 'plastique-noir', plan='patin')
        pave(p, -x, x, i * (y - 0.06) - 0.05, i * (y - 0.06) + 0.05, 0.0, 0.022, 'cage', 'cage', plan='semelle')
    pave(p, -x, x, -y, y, 0.108, 0.150, 'cage', 'cage', 'cage', plan='bac', pas=(1, 1))
    niveaux = [(0.152, 1.10, 0.90, 0.10), (0.19, 1.15, 0.95, 0.12), (1.06, 1.15, 0.95, 0.12), (1.115, 1.09, 0.89, 0.13)]
    coque(p, niveaux, 'cuve', 'cuve', 'cuve-dessus', pas=(1, 1))
    # Cage : ceintures horizontales, montants, croisillons du dessus.
    def ceinture_(z, r=0.0095):
        c = 0.10
        P = []
        for sx, sy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
            for a in np.radians(np.linspace(a0, a0 + 90, 4)):
                P.append((sx * (x - c) + c * math.cos(a), sy * (y - c) + c * math.sin(a), z))
        tuyau([*P, P[0], P[1]], r, 'cage', 5, plan='tube-cage')
    for z in (0.165, 0.34, 0.52, 0.70, 0.88, 1.055):
        ceinture_(z)
    ceinture_(1.13, 0.013)
    for u in np.linspace(-0.44, 0.44, 7):
        for s in (1, -1):
            barre((u, s * (y - 0.006), 0.15), (u, s * (y - 0.006), 1.13), 0.0085, 'cage', 5)
    for v in np.linspace(-0.34, 0.34, 5):
        for s in (1, -1):
            barre((s * (x - 0.006), v, 0.15), (s * (x - 0.006), v, 1.13), 0.0085, 'cage', 5)
    for u in (-0.30, 0.30):
        barre((u, -y + 0.01, 1.135), (u, y - 0.01, 1.135), 0.011, 'cage', 6)
    # Bouchon, vanne et son volant papillon, étiquettes.
    tourne((0, 0, 1.112), (0, 0, 1), [(0, 0.115), (0.02, 0.115), (0.022, 0.10), (0.055, 0.10), (0.06, 0.09), (0.06, 0.0)], 'plastique-noir', 16, 'bouchon', (3, 4))
    o = np.array((0.575, 0.0, 0.215))
    tourne(o, (1, 0, 0), [(0, 0.0), (0, 0.05), (0.05, 0.05), (0.05, 0.036), (0.085, 0.036), (0.085, 0.0)], 'plastique-noir', 12, 'vanne')
    pave(p, o[0] + 0.03, o[0] + 0.05, -0.06, 0.06, o[2] + 0.05, o[2] + 0.066, 'levier', 'levier', 'levier', plan='levier')
    for f in (face((0.0, -y - 0.012, 0.60), (1, 0, 0), (0, 0, 1)), face((0.0, y + 0.012, 0.60), (-1, 0, 0), (0, 0, 1))):
        plaque(f, [(-0.27, -0.17), (0.27, -0.17), (0.27, 0.17), (-0.27, 0.17)], 0.003, 'cage', 'plaque-cuve', plan='plaque-cuve', local=0, c=0.001, pas=(2, 1))

    def corps(q, flou):
        a, z, k = q.T
        t = Toile(len(q), couleur, flou)
        p_ = np.stack([a + 3 * (k % 10), z, 0 * a], 1)
        plein = 1 / (1 + np.exp(-(0.985 + 0.004 * bruit(p_ * 3, 3001) - z) / 0.004))    # niveau du liquide
        clair = np.array((214, 214, 204)) / 255
        t.c += (clair.astype(np.float32) - t.c) * (0.55 + 0.35 * (1 - plein))[:, None].astype(np.float32) * (1 - 0.35 * plein)[:, None].astype(np.float32)
        for h in (0.43, 0.79):                      # nervures soufflées
            t.eclat(-0.16 * np.exp(-((z - h) / 0.018) ** 2) + 0.12 * np.exp(-((z - h - 0.03) / 0.014) ** 2))
        for i in range(9):                          # graduation
            ecrire(t, str(900 - 100 * i), 0.022, a, z, 0.07, 0.925 - 0.088 * i, NOIR, ou=((k % 10) == 1) * 1.0, force=0.7, flou=0.001)
        t.eclat(0.05 * bruit(p_ * 5, 3002) - 0.20 * np.clip(1 - z / 0.35, 0, 1) * (0.6 + 0.5 * bruit(p_ * 9, 3003)))
        return t.c

    def dessus(q, flou):
        t = Toile(len(q), couleur * 0.35 + np.array((214, 214, 204)) / 255 * 0.65, flou)
        r = np.hypot(q[:, 0], q[:, 1])
        t.eclat(-0.2 * np.exp(-((r - 0.16) / 0.012) ** 2) + 0.06 * bruit(q * 8, 3004))
        return t.c

    def etiquette_(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), fond, flou)
        encre = NOIR if fond.mean() > 0.45 else BLANC_FR
        t.trait(boite(u, v, -0.26, 0.26, -0.16, 0.16, 0.01), encre, 0.004, 0.9)
        for chaine, h, a, z in textes:
            ecrire(t, chaine, h, u, v, a, z, encre, flou=0.0015)
        t.eclat(0.08 * bruit(q * 14, 3005) - 0.25 * np.clip(bruit(q * 5, 3006) - 0.35, 0, 1))
        return t.c
    return {'cuve': corps, 'cuve-dessus': dessus, 'plaque-cuve': etiquette_, 'cage': gris(np.array((146, 150, 152)) / 255, 3007, 2.0),
            'plastique-noir': gris(NOIR * 1.3, 3008, 1.6), 'levier': gris(ROUGE_VIF, 3009, 1.4)}


ROUGE_VIF = np.array((178, 38, 30)) / 255


def cuve_eau():
    return cuve(np.array((110, 122, 104)) / 255, (('EAU', 0.080, -0.23, 0.05), ('NON POTABLE', 0.050, -0.23, -0.035), ('1000 L', 0.040, -0.23, -0.11)),
                np.array((40, 84, 140)) / 255)


def cuve_retardant():
    return cuve(np.array((190, 62, 48)) / 255, (('RETARDANT', 0.062, -0.23, 0.06), ('FEUX DE FORET', 0.042, -0.23, -0.02), ('1000 L - 1100 KG', 0.034, -0.23, -0.10)),
                BLANC_FR)


# ---------------------------------------------------------------------------
# Métaux.


def rouille_fine(t, p, graine, force):
    a = bruit(p * 5, graine) + 0.6 * bruit(p * 19, graine + 1)
    t.c += (np.array((140, 80, 46), np.float32) / 255 - t.c) * np.clip(a * 1.1 + force - 0.5, 0, 0.9)[:, None].astype(np.float32)


def feuilles(couleur, graine, pas, texte, rouille=0.0, oxyde=None):
    """Tranche d'une pile de tôles ou de cathodes d'épaisseur `pas`. q : voir `pave`."""
    def f(q, flou):
        a, z, k = q.T
        t = Toile(len(q), couleur, flou)
        n = np.floor(z / pas)
        t.eclat((hasard(n + 7 * k, graine * 0.1) - 0.5) * 0.35)
        t.trait(np.abs(z / pas - np.round(z / pas)) * pas, NOIR, l=0.0016, force=0.85)
        p = np.stack([a, z * 4, k], 1)
        t.eclat(0.10 * bruit(p * 7, graine))
        if rouille:
            rouille_fine(t, np.stack([a, z, k], 1), graine + 2, rouille)
        if oxyde is not None:
            t.c += (oxyde.astype(np.float32) - t.c) * np.clip(bruit(np.stack([a, z, k], 1) * 6, graine + 4) * 1.2 - 0.2, 0, 0.6)[:, None].astype(np.float32)
        ecrire(t, texte, 0.055, a, z, 0.12, 0.16, BLANC_FR, ou=((k % 10) % 2 == 0) * 1.0, force=0.8, flou=0.002)
        return t.c

    def dessus(q, flou):
        t = Toile(len(q), couleur * 1.12, flou)
        t.eclat(0.10 * bruit(q * 3, graine + 6) + 0.05 * bruit(q * np.array((90, 6, 1)), graine + 7))
        if rouille:
            rouille_fine(t, q, graine + 8, rouille - 0.1)
        if oxyde is not None:
            t.c += (oxyde.astype(np.float32) - t.c) * np.clip(bruit(q * 5, graine + 9) * 1.4 - 0.1, 0, 0.6)[:, None].astype(np.float32)
        return t.c
    return f, dessus


def palette_toles(sorte, l, b, h, blocs, graine):
    """Tôles empilées en `blocs` paquets un peu décalés, cerclées sur une palette."""
    p = repere()
    palette_nue(p)
    e = h / blocs
    for i in range(blocs):
        d = ecart(i + 1, graine, (0.016, 0.012, 0.8))
        pave(repere((d[0], d[1], HP), d[2]), -l / 2, l / 2, -b / 2, b / 2, i * e, (i + 1) * e, sorte, sorte + '-dessus',
             plan=f'{sorte}-{i}', pas=(1, 1), g=i)
    for x in (-0.33, 0.33):
        cerclage(p, 'x', x, b / 2 + 0.012, 0.03, HP + h + 0.002)
    return p


def palette_acier():
    palette_toles('acier', 1.16, 0.76, 0.15, 3, 61.0)
    a, d = feuilles(CALAMINE, 3021, 0.010, 'S355 - 10 MM', rouille=0.25)
    return {**peintres_palette(), 'acier': a, 'acier-dessus': d, 'feuillard': peindre_feuillard, 'galva': peindre_galva}


def palette_cuivre():
    vert = np.array((86, 138, 118)) / 255
    palette_toles('cuivre', 1.0, 0.76, 0.17, 4, 63.0)
    a, d = feuilles(CUIVRE, 3041, 0.012, 'CU 99,99', oxyde=vert)
    return {**peintres_palette(), 'cuivre': a, 'cuivre-dessus': d, 'feuillard': peindre_feuillard, 'galva': peindre_galva}


def palette_laiton():
    """Vingt-six barres rondes, calées, cerclées."""
    p = repere()
    palette_nue(p)
    r = 0.039
    k = 0
    for h, n in enumerate((9, 8, 9)):
        for i in range(n):
            y = (i - (n - 1) / 2) * 2 * r * 1.02
            e = 0.03 * (hasard(k, 65.0) - 0.5)
            barre((-0.59 + e, y, HP + r + h * r * 1.76), (0.59 + e, y, HP + r + h * r * 1.76), r, 'laiton', 9)
            k += 1
    pave(p, -0.59, 0.59, -0.355, 0.355, HP, HP + 0.215, 'laiton', 'laiton', plan='laiton-loin', pas=(1, 1), densite=0.35, loin=True)
    for s in (1, -1):                                   # cales de bois
        pave(p, -0.45, -0.35, s * 0.375 - 0.022, s * 0.375 + 0.022, HP, HP + 0.09, 'de', plan='cale-laiton')
        pave(p, 0.35, 0.45, s * 0.375 - 0.022, s * 0.375 + 0.022, HP, HP + 0.09, 'de', plan='cale-laiton')
    for x in (-0.25, 0.25):
        cerclage(p, 'x', x, 0.362, 0.03, HP + 2 * r + 2 * r * 1.76 + 0.002)

    def laiton(q, flou):
        t = Toile(len(q), LAITON, flou)
        t.eclat(0.12 * bruit(q * np.array((2, 16, 16)), 3061) + 0.08 * bruit(q * np.array((60, 60, 60)), 3062) - 0.35 * np.clip(bruit(q * 5, 3063) - 0.3, 0, 1))
        return t.c
    return {**peintres_palette(), 'laiton': laiton, 'feuillard': peindre_feuillard, 'galva': peindre_galva}


def lingot(p, v):
    """Lingot de plomb : 0,6 m, flancs en dépouille, oreilles de prise."""
    A = [(0.0, 0.60, 0.092), (0.030, 0.60, 0.092), (0.034, 0.52, 0.090), (0.072, 0.50, 0.066)]
    P = [p(np.array([(-l / 2, -b / 2, z), (l / 2, -b / 2, z), (l / 2, b / 2, z), (-l / 2, b / 2, z), (-l / 2, -b / 2, z)])) for z, l, b in A]
    c = [p(np.repeat([(0, 0, z)], 5, 0)) for z in (0.0, 0.072)]
    q = [np.array([(-l / 2, -b / 2, z), (l / 2, -b / 2, z), (l / 2, b / 2, z), (-l / 2, b / 2, z), (-l / 2, -b / 2, z)]) + (3.0 * v, 0, 0) for z, l, b in A]
    peau([*P, c[1]], f'lingot-{v}', 'plomb', (0, 0), q=np.array([*q, np.repeat([(3.0 * v, 0, 0.072)], 5, 0)]))


def palette_plomb():
    """Couches croisées de lingots, une tonne."""
    p = repere()
    palette_nue(p)
    with atelier():
        for v in range(3):
            lingot(seul(v), v)
    k = 0
    for h in range(4):
        if h % 2 == 0:
            places = [(sx * 0.302, (i - 3.5) * 0.0965, 0) for sx in (-1, 1) for i in range(8)]
        else:
            places = [((i - 5.5) * 0.0965, sy * 0.0, 90) for sy in (0,) for i in range(12)]
        for x, y, cap in places:
            k += 1
            e = ecart(k, 67.0, (0.010, 0.004, 1.2))
            lingot(repere((x + e[0], y + e[1], HP + 0.072 * h), cap + e[2]), k % 3)
    pave(p, -0.6, 0.6, -0.39, 0.39, HP, HP + 0.288, 'plomb', 'plomb', plan='plomb-loin', pas=(1, 1), densite=0.35, loin=True)
    for x in (-0.33, 0.33):
        cerclage(p, 'x', x, 0.398, 0.03, HP + 0.292)

    def plomb(q, flou):
        t = Toile(len(q), PLOMB, flou)
        t.eclat(0.16 * bruit(q * 6, 3071) + 0.10 * bruit(q * 34, 3072))
        t.c += (np.array((176, 178, 178), np.float32) / 255 - t.c) * np.clip(bruit(q * 9, 3073) - 0.1, 0, 0.6)[:, None].astype(np.float32)
        x = q[:, 0] - 3.0 * np.round(q[:, 0] / 3.0)
        ecrire(t, 'PB 99,97', 0.028, x, q[:, 1], -0.075, -0.013, NOIR, ou=(q[:, 2] > 0.07) * 1.0, force=0.5, flou=0.0012)
        return t.c
    return {**peintres_palette(), 'plomb': plomb, 'feuillard': peindre_feuillard, 'galva': peindre_galva}


# ---------------------------------------------------------------------------
# Pièces de rechange.


def tas_pneus():
    """Six pneus de camion en deux piles de trois."""
    k = 0
    for x in (-0.64, 0.64):
        for h in range(3):
            k += 1
            e = ecart(k, 71.0, (0.05, 0.05, 0.0))
            pneu_nu((x + e[0], e[1], 0.175 + 0.352 * h), (0, 0, 1), 0.625, 0.375, 0.30)
    return {'pneu': peindre_pneu(0.625, 0.30, 3101, boue=0.25), 'dedans-pneu': gris(NOIR * 0.9, 3102, 2.0)}


def tas_chenilles():
    """Une chenille roulée sur elle-même, calée, sanglée."""
    l, e0 = 0.635, 0.052
    a = np.linspace(0, 2 * math.pi * 4.6, 190)
    r = 0.13 + 0.118 * a / (2 * math.pi)
    R = r[-1]
    o = np.array((0.0, 0.0, R + 0.028))
    fin = -math.pi / 2 - a[-1]                          # le bout traîne au sol
    P = np.stack([r * np.cos(a + fin), 0 * a, r * np.sin(a + fin)], 1) + o
    N = np.stack([np.cos(a + fin), 0 * a, np.sin(a + fin)], 1)
    queue = np.array([P[-1] + (0.16 * k, 0, 0) for k in range(1, 5)])
    P = np.concatenate([P, queue]); N = np.concatenate([N, np.repeat([(0, 0, -1.0)], 4, 0)])
    s = cumul(np.linalg.norm(np.diff(P, axis=0), axis=1))
    m = np.arange(len(P)) % 3                           # deux points par patin, un par creux
    dehors = np.where(m == 2, 0.018, 0.034)[:, None]
    Q = []
    for d, y in ((dehors, -l / 2), (dehors, l / 2), (-0.030, l / 2), (-0.030, -l / 2), (dehors, -l / 2)):
        Q.append(P + N * d + (0, y, 0))
    A = np.stack(Q, 1)
    v = (0.0, l, l + 0.06, 2 * l + 0.06, 2 * l + 0.12)
    U = np.stack(np.broadcast_arrays(s[:, None], np.array(v)[None]), 2)
    nappe(A, U, 'chenille', 'chenille', P, (6, 1), q=np.concatenate([U, 0 * U[..., :1]], 2))
    for s_ in (1, -1):
        pave(repere((s_ * 0.52, 0, 0)), -0.09, 0.09, -0.30, 0.30, 0.0, 0.10, 'de', 'de', plan='cale')
    bande(repere(), [o + (R + 0.045) * np.array((math.cos(t), 0, math.sin(t))) for t in np.linspace(-1.2, math.pi + 1.2, 22)], (0, 1, 0), 0.05, 'sangle', o)

    def chenille(q, flou):
        u, w, _ = q.T
        t = Toile(len(q), np.array((74, 74, 74)) / 255, flou)
        f = np.abs((u / 0.166) % 1 - 0.5)
        dehors_ = (w < l) & (w > 0)
        t.pose(np.where(dehors_, np.maximum(0.03 - f, np.abs(np.abs(w - l / 2) - 0.15) - 0.12), 9.0), PNEU * 0.9)
        t.trait(f * 0.166, NOIR, 0.006, 0.8)
        p = np.stack([u, w, 0 * u], 1)
        rouille_fine(t, p, 3111, 0.12)
        t.eclat(0.12 * bruit(p * 22, 3113))
        return t.c
    return {'chenille': chenille, 'de': peindre_de, 'sangle': gris(np.array((196, 120, 40)) / 255, 3115, 1.6)}


def tas_tubes():
    """Tube de canon de 155 mm sur ses berceaux de bois, bouche et culasse bouchées ; un second rang se pose sur
    leurs cornes."""
    p = repere()
    for x in (-2.1, 0.1, 2.2):
        pave(p, x - 0.06, x + 0.06, -0.42, 0.42, 0.0, 0.10, 'de', 'de', plan='berceau', pas=(1, 1))
        for s in (1, -1):
            L = [(0.10, [(x - 0.05, s * 0.27 - 0.13), (x + 0.05, s * 0.27 - 0.13), (x + 0.05, s * 0.27 + 0.13), (x - 0.05, s * 0.27 + 0.13)]),
                 (0.22, [(x - 0.05, s * 0.34 - 0.06), (x + 0.05, s * 0.34 - 0.06), (x + 0.05, s * 0.34 + 0.06), (x - 0.05, s * 0.34 + 0.06)]),
                 (0.47, [(x - 0.05, s * 0.34 - 0.06), (x + 0.05, s * 0.34 - 0.06), (x + 0.05, s * 0.34 + 0.06), (x - 0.05, s * 0.34 + 0.06)])]
            loft(L, 'de', 'de', plan='corne')
    profil = [(0.0, 0.0), (0.0, 0.155), (0.02, 0.16), (0.62, 0.16), (0.64, 0.150), (1.35, 0.145), (1.75, 0.128), (3.6, 0.112), (5.2, 0.100), (5.21, 0.100)]
    o = np.array((-2.95, 0.0, 0.30))
    tourne(o, (1, 0, 0), profil, 'tube', 20, 'tube', (1, 3))
    # Frein de bouche à deux évents, bouchon rouge.
    tourne(o + (5.21, 0, 0), (1, 0, 0), [(0, 0.100), (0.01, 0.135), (0.10, 0.140), (0.115, 0.105), (0.20, 0.105), (0.215, 0.140), (0.30, 0.140), (0.315, 0.105), (0.40, 0.105),
                                        (0.415, 0.135), (0.50, 0.130), (0.51, 0.09)], 'tube', 20, 'frein', (3, 3))
    tourne(o + (5.71, 0, 0), (1, 0, 0), [(0, 0.098), (0.04, 0.098), (0.05, 0.085), (0.05, 0.0)], 'bouchon', 16, 'bouchon', (3, 4))
    for x in (-2.1, 0.1, 2.2):
        r = float(np.interp(x - o[0], [a for a, _ in profil], [b for _, b in profil])) + 0.004
        bande(p, [o * (0, 1, 1) + (x + 0.09, r * math.cos(t) * 1.0, r * math.sin(t)) for t in np.linspace(-0.5, math.pi + 0.5, 12)] +
              [(x + 0.09, -0.40, 0.10)], (1, 0, 0), 0.045, 'sangle', (x, 0, 0.2))

    def tube(q, flou):
        t = Toile(len(q), np.array((74, 82, 60)) / 255, flou)
        t.eclat(0.08 * bruit(q * np.array((2, 9, 9)), 3121) + 0.05 * bruit(q * 40, 3122))
        graisse = np.clip(bruit(q * np.array((3, 7, 7)), 3123) * 1.3 + 0.1, 0, 1)
        t.c += (np.array((122, 96, 48), np.float32) / 255 - t.c) * (0.45 * graisse)[:, None].astype(np.float32)
        x = q[:, 0]
        t.pose(np.abs(x + 2.38) - 0.10, METAL * 0.8, 0.9)
        ecrire(t, '155 MM - TUBE NEUF', 0.055, x, q[:, 2] - 0.30, -1.35, -0.02, BLANC_FR, ou=(q[:, 1] < 0) * 1.0, force=0.8, flou=0.002)
        return t.c
    return {'tube': tube, 'de': peindre_de, 'bouchon': gris(ROUGE_VIF, 3124, 1.6), 'sangle': gris(np.array((196, 120, 40)) / 255, 3125, 1.6)}


# ---------------------------------------------------------------------------
# Corps.


def housse(p, v):
    """Housse mortuaire fermée : toile enduite, fermeture à glissière, poignées de sangle."""
    X = np.array([-1.0, -0.97, -0.88, -0.75, -0.5, -0.2, 0.1, 0.35, 0.55, 0.68, 0.76, 0.86, 0.96, 1.0])
    # Largeur et épaisseur le long du corps : pieds, jambes, torse, tête.
    l = np.interp(X, [-1.0, -0.97, -0.85, -0.55, -0.05, 0.35, 0.62, 0.80, 0.95, 1.0], [0.10, 0.17, 0.20, 0.21, 0.25, 0.30, 0.31, 0.20, 0.15, 0.08])
    h = np.interp(X, [-1.0, -0.97, -0.88, -0.75, -0.40, 0.05, 0.40, 0.62, 0.72, 0.84, 0.95, 1.0], [0.02, 0.12, 0.215, 0.15, 0.17, 0.20, 0.235, 0.20, 0.16, 0.20, 0.10, 0.02])
    a = np.linspace(0, 2 * math.pi, 15)
    A = []
    for x, b, e in zip(X, l, h):
        c, s = np.cos(a), np.sin(a)
        y = b * np.sign(c) * np.abs(c) ** 0.75
        z = np.where(s > 0, e * (0.22 + 0.78 * np.abs(s) ** 0.85), e * 0.22 * (1 - np.abs(s) ** 0.6))
        q = np.stack([0 * a + x, y, z], 1)
        z = z + 0.018 * bruit(q * np.array((7, 5, 0)) + 9 * v, 3131) * (s > 0.1)
        A.append(np.stack([0 * a + x, y, np.maximum(z, 0)], 1))
    A = np.array(A)
    B = np.concatenate([A[:1] * 0 + A[:1].mean(1, keepdims=True), A, A[-1:] * 0 + A[-1:].mean(1, keepdims=True)])
    peau(p(B), f'housse-{v}', 'housse', (3, 4), lisse=True, q=B + (4.0 * v, 0, 0))
    for x in (-0.55, 0.0, 0.5):
        for s in (1, -1):
            b = float(np.interp(x, X, l))
            tuyau(p([(x - 0.11, s * (b - 0.02), 0.08), (x - 0.08, s * (b + 0.02), 0.045), (x, s * (b + 0.035), 0.03), (x + 0.08, s * (b + 0.02), 0.045), (x + 0.11, s * (b - 0.02), 0.08)]),
                  0.010, 'poignee-housse', 4, plan='poignee-housse')


def peindre_housse(q, flou):
    v = np.round(q[:, 0] / 4.0)
    x, y, z = q[:, 0] - 4.0 * v, q[:, 1], q[:, 2]
    t = Toile(len(q), PVC, flou)
    p = np.stack([x + 3 * v, y, z], 1)
    t.eclat(0.10 * bruit(p * 4, 3141) + 0.16 * bruit(p * np.array((13, 6, 6)), 3142) + 0.05 * bruit(p * 45, 3143))
    haut = z > 0.09
    glissiere = np.abs(y - 0.012 * np.sin(x * 5 + v))
    t.pose(np.where(haut, glissiere - 0.016, 9.0), NOIR * 1.1)
    t.pose(np.where(haut & (np.abs(x) < 0.88), glissiere - 0.004, 9.0), METAL * 0.9)
    e = np.maximum(np.abs(x - 0.40) - 0.075, np.abs(y - 0.12) - 0.05)          # fiche d'identité
    t.pose(np.where(haut, e, 9.0), BLANC_FR * 0.9)
    for i in range(3):
        t.pose(np.where(haut, np.maximum(np.abs(x - 0.40) - 0.055, np.abs(y - 0.095 - 0.022 * i) - 0.002), 9.0), NOIR, 0.8)
    t.c += (np.array((120, 104, 80), np.float32) / 255 - t.c) * np.clip(0.6 - z / 0.12 + 0.4 * bruit(p * 6, 3144), 0, 0.5)[:, None].astype(np.float32)
    return t.c


PEINTRES_HOUSSE = {'housse': peindre_housse, 'poignee-housse': gris(NOIR * 1.6, 3145, 1.4)}


def sac_mortuaire():
    housse(repere(), 0)
    return dict(PEINTRES_HOUSSE)


def tas_corps():
    """Douze corps alignés, sur deux rangs et un troisième au-dessus."""
    with atelier():
        for v in range(3):
            housse(seul(v), v)
    k = 0
    for h, n in enumerate((5, 4, 3)):
        for i in range(n):
            k += 1
            e = ecart(k, 73.0, (0.08, 0.02, 3.0))
            housse(repere((e[0], (i - (n - 1) / 2) * 0.60 + e[1], 0.175 * h), e[2] + 180 * (k % 2)), k % 3)
    return dict(PEINTRES_HOUSSE)


# ---------------------------------------------------------------------------
# Objets seuls.


def citerne_souple():
    """La citerne souple du dépôt de carburant, vannes fermées."""
    citerne(0, 0.0, 0.0)
    return {'citerne': peindre_citerne, 'sangle': gris(CITERNE * 0.6, 799, 1.6), 'rouge': gris(ROUGE_VIF, 800, 1.4), 'galva': gris(METAL, 802, 1.8)}


def sac_vivres():
    sac_de_farine(repere(), 0)
    pave(repere(), -0.22, 0.22, -0.14, 0.14, 0.0, 0.12, 'sac', 'sac-dessus', plan='sac-loin', densite=0.5, pas=(1, 1), loin=True)
    return {k: v for k, v in peintres_sacs().items() if 'loin' not in k}


def sac_sable():
    sac_de_sable((0.0, 0.0, 0.0625), 0.51, 0.35, 0.142, 0, 1, pas=(2, 3))
    return {'sac': peindre_sac_de_sable}

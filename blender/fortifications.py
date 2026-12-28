# Fortifications en éléments (E-01) : gabion rempli de terre et mur de béton préfabriqué. Importé par constructions.py. Ne se
# lance pas seul.
#
# Un élément se pose contre son voisin : ses arêtes sont exactement au bord de son emprise (mod `base`,
# constructions/hesco.toml et bremer.toml), et le haut du gabion porte celui du dessus sans jour entre les deux.
from formes import *
from defenses import hasard

TOILE = np.array((170, 153, 118)) / 255
TERRE_TASSEE = np.array((116, 93, 66)) / 255
CAILLOU = np.array((136, 122, 102)) / 255
FIL = np.array((150, 152, 146)) / 255
BETON = np.array((158, 153, 141)) / 255
LICHEN = np.array((104, 110, 74)) / 255

# ---------------------------------------------------------------------------
# Gabion : 1,18 × 1,18 × 1,12 m.

COTE, HAUTEUR = 0.59, 1.12
MAILLE = 2 * COTE / 15          # maille du treillis soudé


def flanc_de_gabion(k, n=8):
    """Face `k` (0 vers -y, puis dans le sens direct) : la terre pousse la toile entre des arêtes droites. q = (abscisse, z, k)."""
    u, v = np.linspace(-1, 1, n + 1), np.linspace(0, 1, n + 1)
    U, V = np.meshgrid(u, v)
    e = 0.018 * (1 - U ** 4) * np.sin(math.pi * V ** 0.8)
    e *= 1 + 0.55 * bruit(np.stack([U.ravel() * 2.1 + 9 * k, V.ravel() * 2.3, 0 * U.ravel()], 1), 1401).reshape(U.shape)
    a = math.radians(90 * k)
    x, y = U * COTE, -(COTE + e)
    P = np.stack([x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), V * HAUTEUR], 2)
    q = np.stack([x + COTE, V * HAUTEUR, np.full(U.shape, float(k))], 2)
    nappe(P, q[..., :2], f'flanc-{k}', 'toile', (math.sin(a), -math.cos(a), 0), (n // 2, n // 2), q=q, lisse=True)


def gabion():
    for k in range(4):
        flanc_de_gabion(k)
    # Terre tassée, un peu sous le bord ; revers de la toile autour.
    b, u = COTE - 0.006, np.linspace(-1, 1, 10)
    X, Y = np.meshgrid(u, u)
    m = np.maximum(np.abs(X), np.abs(Y))
    g = np.stack([X.ravel() * 2.4, Y.ravel() * 2.4, 0 * X.ravel()], 1)
    d = bruit(g, 1411).reshape(X.shape) + 0.5 * bruit(g * 2.3, 1412).reshape(X.shape)
    Z = HAUTEUR - 0.068 + 0.038 * (1 - m ** 2) + np.where(m < 0.99, 0.011 * d, 0.0)
    P = np.stack([X * b, Y * b, Z], 2)
    nappe(P, P[..., :2], 'terre', 'terre', (0, 0, 1), (9, 9), lisse=True)
    C = np.array([(-b, -b), (b, -b), (b, b), (-b, b), (-b, -b)])
    A = np.array([np.concatenate([C * k, np.full((5, 1), z)], 1) for z, k in ((HAUTEUR - 0.075, 1.0), (HAUTEUR, COTE / b))])
    s = cumul([2 * b] * 4)
    nappe(A, np.stack(np.broadcast_arrays(s[None], np.array([[0.0], [0.075]])), 2), 'revers', 'revers', A.mean(1), (1, 1), densite=0.5)
    inverser(1)
    for x, y in C[:4]:                          # spirales des coins, fil du haut
        c = np.array((x, y, 0.0)) * (0.985, 0.985, 1)
        tourne_spirale(c)
    tuyau([(x * 1.004, y * 1.004, HAUTEUR - 0.006) for x, y in C], 0.006, 'fil', 4, plan='fil-haut', bouts=False)
    return {'toile': peindre_toile_de_gabion, 'terre': peindre_terre_tassee, 'revers': peindre_revers, 'spirale': peindre_spirale,
            'fil': gris(FIL, 1431, 2.0)}


def tourne_spirale(c, r=0.017, n=6):
    a = np.linspace(0, 2 * math.pi, n + 1)
    A = np.array([np.stack([c[0] + k * np.cos(a), c[1] + k * np.sin(a), 0 * a + z], 1)
                  for z, k in ((0.0, r), (HAUTEUR - 0.004, r), (HAUTEUR - 0.002, 0.001))])
    q = np.stack(np.broadcast_arrays(a[None] * r, np.array([[0.0], [HAUTEUR], [HAUTEUR + r]]), 0.0), 2)
    nappe(A, q[..., :2], 'spirale', 'spirale', A[:, :-1].mean(1), (0, 0), q=q, lisse=True)


def peindre_spirale(q, flou):
    """Ressort enfilé dans les mailles de deux faces : fils en biais, l'ombre entre eux."""
    u, z, _ = q.T
    t = Toile(len(q), TOILE * 0.34, flou)
    w = np.abs(np.modf((z + u * 0.35) / 0.026)[0] - 0.5) * 0.026
    t.pose(0.0075 - w, FIL * 0.95)
    rouiller(t, np.clip(bruit(np.stack([u * 9, z * 7, 0 * z], 1), 1433) - 0.15, 0, 0.6))
    return t.c


def peindre_toile_de_gabion(q, flou):
    """Toile non tissée sous son treillis : chaque maille gonfle un peu, plis, terre qui suinte, humidité du bas."""
    a, z, k = q.T
    p = np.stack([a + 3.7 * k, z, 0 * a], 1)
    t = Toile(len(q), TOILE, flou)
    t.eclat((hasard(k, 7.0) - 0.5) * 0.08 + 0.07 * bruit(p * 1.3, 1421) + 0.05 * bruit(p * (5.0, 2.2, 1), 1422) + 0.05 * bruit(p * (60, 18, 1), 1423)
            + 0.035 * bruit(p * 95.0, 1424))
    # Pli de la toile, de biais, propre à chaque face.
    for i in range(3):
        c, b = 0.25 + 0.35 * i + 0.1 * hasard(k, i + 1.0), (hasard(k, i + 4.0) - 0.5) * 0.9
        d = a - c * 1.1 - b * (z - 0.5) - 0.03 * bruit(p * 3.0, 1425 + i)
        t.eclat(0.13 * np.exp(-((d - 0.012) / 0.016) ** 2) - 0.17 * np.exp(-((d + 0.012) / 0.018) ** 2))
    i, j = a / MAILLE, z / MAILLE
    fi, fj = i - np.round(i), j - np.round(j)
    t.eclat(0.10 * np.where(fj > 0, -1, 1) * np.exp(-np.abs(fj) / 0.16))        # le jour vient d'en haut
    t.eclat(-0.10 * np.exp(-np.abs(fi) / 0.12))
    # Terre passée par la trame, coulures du haut, éclaboussures du bas, un peu de vert.
    m = np.clip(bruit(p * 2.4, 1428) + 0.5 * bruit(p * 8.0, 1429) - 0.28, 0, 1) * 0.55
    m += np.clip(bruit(p * (7.0, 0.7, 1), 1430) - 0.15, 0, 1) * np.clip((z - 0.45) / 0.6, 0, 1) * 0.65
    m += np.clip(1 - z / (0.34 * (1 + 0.5 * bruit(p * 3.0, 1432))), 0, 1) ** 1.3 * 0.75
    t.c += (TERRE_TASSEE.astype(np.float32) * 0.92 - t.c) * np.clip(m, 0, 0.8)[:, None].astype(np.float32)
    v = np.clip(bruit(p * 3.3 + 5.0, 1434) + 0.4 * bruit(p * 13, 1435) - 0.4, 0, 1) * np.clip(1.1 - z, 0, 1) * 0.7
    t.c += (LICHEN.astype(np.float32) - t.c) * np.clip(v, 0, 0.5)[:, None].astype(np.float32)
    # Treillis : ombre portée, puis fil et son reflet.
    l = 0.0026
    dx, dz = np.abs(fi) * MAILLE, np.abs(fj) * MAILLE
    t.pose(np.abs((j + 0.09) - np.round(j + 0.09)) * MAILLE - l * 1.6, TOILE * 0.36, 0.55)
    t.pose(np.abs((i - 0.07) - np.round(i - 0.07)) * MAILLE - l * 1.4, TOILE * 0.36, 0.45)
    c = FIL * (1 + 0.10 * bruit(p * 30.0, 1443))[:, None]
    r = np.clip(bruit(p * 5.0, 1436) + 0.5 * bruit(p * 21, 1437) - 0.05, 0, 0.7)[:, None]
    c = c * (1 - r) + ROUILLE * 0.9 * r
    w = np.clip(0.5 - (np.minimum(dx, dz) - l) / t.flou, 0, 1)[:, None]
    t.c += ((c - t.c) * w * 0.95).astype(np.float32)
    # Laize rabattue par-dessus le treillis, en haut.
    bord = z - HAUTEUR + 0.085 + 0.012 * np.sin(a * 9 + 2 * k) + 0.014 * bruit(p * 11, 1438)
    t.trait(bord + 0.006, TOILE * 0.35, 0.006, 0.6)
    n = np.clip(0.5 + bord / t.flou, 0, 1)
    fond = TOILE * (1.02 + 0.07 * bruit(p * (40, 14, 1), 1439) + 0.10 * bruit(p * (3, 9, 1), 1440))[:, None]
    fond = fond + (TERRE_TASSEE - fond) * np.clip(0.25 + 0.6 * bruit(p * 5, 1441), 0, 0.7)[:, None]
    t.c += ((fond - t.c) * n[:, None]).astype(np.float32)
    return t.c


def peindre_revers(q, flou):
    t = Toile(len(q), TOILE * 1.05, flou)
    t.eclat(0.12 * bruit(q * 9, 1442))
    t.c += (TERRE_TASSEE.astype(np.float32) - t.c) * np.clip((HAUTEUR - q[:, 2]) / 0.09, 0, 0.85)[:, None].astype(np.float32)
    return t.c


def peindre_terre_tassee(q, flou):
    """Remblai pris sur place : terre, cailloux de toutes tailles, brins d'herbe sèche."""
    x, y, _ = q.T
    p = np.stack([x, y, 0 * x], 1)
    t = Toile(len(q), TERRE_TASSEE, flou)
    t.eclat(0.16 * bruit(p * 3.0, 1451) + 0.13 * bruit(p * 11.0, 1452) + 0.12 * bruit(p * 45.0, 1453) + 0.08 * bruit(p * 110.0, 1454))
    for i, (pas, r0) in enumerate(((0.024, 0.008), (0.045, 0.015), (0.11, 0.027))):
        g = p[:, :2] / pas + 0.37 * i
        c = np.floor(g)
        n = c[:, 0] * 57 + c[:, 1] * 131 + i * 997
        o = np.stack([hasard(n, 1.0), hasard(n, 2.0)], 1) * 0.5 + 0.25
        w = (g - c - o) * pas
        ang = hasard(n, 3.0) * 3.14
        a, b = w[:, 0] * np.cos(ang) + w[:, 1] * np.sin(ang), -w[:, 0] * np.sin(ang) + w[:, 1] * np.cos(ang)
        r = r0 * (0.45 + 0.55 * hasard(n, 4.0))
        d = np.hypot(a, b * 1.5) - r * (1 + 0.18 * np.sin(3 * np.arctan2(b, a) + n))
        d = np.where(hasard(n, 5.0) > 0.45, d, 9.0)
        t.pose(d - 0.004, TERRE_TASSEE * 0.42, 0.7)
        teinte = CAILLOU * (0.72 + 0.5 * hasard(n, 6.0))[:, None] * (1 + 0.35 * np.clip((w[:, 1] - w[:, 0]) / r0, -1, 1))[:, None]
        k = np.clip(0.5 - d / t.flou, 0, 1)[:, None] * 0.92
        t.c += ((teinte - t.c) * k).astype(np.float32)
    h = np.clip(bruit(p * 4.0 + 3.0, 1456) - 0.25, 0, 1) * (np.abs(np.sin(x * 210 + 9 * bruit(p * 14, 1457))) < 0.16)
    t.c += (np.array((150, 142, 84), np.float32) / 255 - t.c) * np.clip(h * 2.2, 0, 0.8)[:, None].astype(np.float32)
    t.eclat(-0.22 * np.clip((np.maximum(np.abs(x), np.abs(y)) - COTE + 0.07) / 0.07, 0, 1))
    return t.c


# ---------------------------------------------------------------------------
# Mur de béton en T : 1,8 × 0,86 × 4,43 m, anses de levage comprises.

DEMI, BETON_HAUT = 0.90, 4.355
PROFIL = [(0.415, 0.0), (0.43, 0.015), (0.43, 0.150), (0.205, 0.545), (0.170, 0.700), (0.128, BETON_HAUT - 0.022), (0.108, BETON_HAUT)]


def mur_de_beton():
    C = np.array(PROFIL + [(-y, z) for y, z in PROFIL[::-1]])
    n = len(C)
    m = C.mean(0)
    # Arêtes des bouts abattues : l'ombre du joint se lit d'un élément à l'autre, sans jour au travers.
    dedans = np.where(np.abs(C[:, :1]) > 0, C - np.stack([np.sign(C[:, 0]) * 0.024, 0 * C[:, 1]], 1), C)
    X = [-DEMI, -DEMI + 0.024, -0.3, 0.3, DEMI - 0.024, DEMI]
    A = np.array([[(x, *c) for c in (dedans if i in (0, 5) else C)] for i, x in enumerate(X)])
    s = cumul(np.linalg.norm(np.diff(C, axis=0), axis=1))
    axe = np.array([[(x * 0.96, 0.0, z) for _, z in C] for x in X])
    # Un pan à la fois : devant, dessus, derrière.
    for a, b, nom in ((0, len(PROFIL), 'devant'), (len(PROFIL) - 1, len(PROFIL) + 1, 'dessus'), (len(PROFIL), n, 'derriere')):
        P = A[:, a:b]
        U = np.stack(np.broadcast_arrays(s[None, a:b] - s[a], (np.array(X) + DEMI)[:, None]), 2)
        sens = {'devant': (0, 1, 0.12), 'dessus': (0, 0, 1), 'derriere': (0, -1, 0.12)}[nom]
        q = P * (1, 1, 1)
        nappe(P, U, nom, 'beton', sens, (5, 1), q=q)
    for x, sx in ((-DEMI, -1), (DEMI, 1)):              # bouts : le T, sa feuillure en creux
        k = len(PROFIL)
        G, D = dedans[:k], dedans[k:][::-1]
        P = np.stack([np.concatenate([np.full((k, 1), x), H], 1) for H in (G, G * (0.28, 1), D * (0.28, 1), D)])
        nappe(P, P[..., [2, 1]] + (0, 0.5), 'bout', 'bout', (sx, 0, 0), (3, 1), densite=0.7)
    nappe(np.array([[(-DEMI, -0.385, 0.0), (DEMI, -0.385, 0.0)], [(-DEMI, 0.385, 0.0), (DEMI, 0.385, 0.0)]]), [[(0, 0), (1.8, 0)], [(0, 0.8), (1.8, 0.8)]],
          'semelle', 'bout', (0, 0, -1), densite=0.1)
    for u in (-0.45, 0.45):                             # anses de câble d'acier
        P = [(u - 0.075, 0, BETON_HAUT - 0.03), (u - 0.072, 0, BETON_HAUT + 0.030), (u - 0.045, 0, BETON_HAUT + 0.060), (u, 0, BETON_HAUT + 0.066),
             (u + 0.045, 0, BETON_HAUT + 0.060), (u + 0.072, 0, BETON_HAUT + 0.030), (u + 0.075, 0, BETON_HAUT - 0.03)]
        tuyau(P, 0.009, 'cable', 5, plan='cable', bouts=False, lisse=True)
    return {'beton': peindre_beton, 'bout': peindre_bout, 'cable': gris(np.array((112, 92, 78)) / 255, 1491, 3.0)}


def fond_de_beton(q, flou, graine):
    """Béton brut de coffrage : nuages, bulles, laitance."""
    t = Toile(len(q), BETON, flou)
    t.eclat(0.08 * bruit(q * (0.9, 0.9, 0.7), graine) + 0.06 * bruit(q * (4.0, 4.0, 3.0), graine + 1) + 0.045 * bruit(q * 19.0, graine + 2)
            + 0.04 * bruit(q * 85.0, graine + 3))
    k = np.clip(bruit(q * (1.6, 1.6, 1.0) + 4.0, graine + 4), 0, 1) * 0.32
    t.c += (np.array((186, 181, 168), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    return t


def bulles(t, a, b, pas, r, graine, part=0.5):
    """Bulles d'air du coulage : petits trous ronds, sombres, le bord du bas éclairé."""
    g = np.stack([a, b], 1) / pas
    c = np.floor(g)
    n = c[:, 0] * 61 + c[:, 1] * 137 + graine
    w = (g - c - 0.3 - 0.4 * np.stack([hasard(n, 1.0), hasard(n, 2.0)], 1)) * pas
    k = r * (0.35 + 0.65 * hasard(n, 3.0) ** 2)
    part = part * np.clip(0.6 + 1.6 * bruit(np.stack([a, b, 0 * a], 1) * 1.7, 1489), 0.1, 1.6)      # par plaques
    d = np.where(hasard(n, 4.0) < part, np.hypot(w[:, 0], w[:, 1]) - k, 9.0)
    t.pose(np.where(d < 8, np.hypot(w[:, 0], w[:, 1] + k * 0.45) - k, 9.0), BETON * 1.18, 0.5)
    t.pose(d, BETON * 0.52, 0.8)


def peindre_beton(q, flou):
    x, y, z = q.T
    cote = np.sign(y)
    a = x * -cote                                       # lu de gauche à droite, de chaque côté
    p = np.stack([a + 5.3 * cote, z, 0 * z], 1)
    t = fond_de_beton(np.stack([x, y * 3, z], 1), flou, 1461)
    fut = z > 0.56
    # Joints des banches et trous de leurs tiges.
    for b in (1.62, 3.02):
        d = z - b - 0.004 * np.sin(x * 7)
        t.eclat(0.10 * np.exp(-((d - 0.012) / 0.010) ** 2))
        t.trait(d, BETON * 0.55, 0.004, 0.65)
        t.eclat(0.05 * np.where(z > b, 1, -1) * np.exp(-np.abs(d) / 0.25))
    t.trait(np.where((np.abs(y) > 0.1), a - 0.02, 9.0), BETON * 0.6, 0.0025, 0.4 * (z > 0.6))
    bulles(t, p[:, 0], z, 0.047, 0.0065, 11, 0.38)
    bulles(t, p[:, 0], z, 0.17, 0.012, 53, 0.30)
    for u in (-0.45, 0.45):                             # ancres de levage : cône, rouille qui en coule
        for h in (3.72, 1.05):
            r = np.hypot(a - u, z - h)
            t.pose(np.where(fut, r - 0.044, 9.0), BETON * 0.84)
            ombre = np.clip(0.62 + 6 * (h - z), 0.45, 1.0)[:, None]             # creux : le haut dans l'ombre
            t.pose(np.where(fut, r - 0.034, 9.0), BETON * 0.62 * ombre)
            t.pose(np.where(fut, r - 0.012, 9.0), ROUILLE * 0.6)
            w = 0.022 + 0.05 * np.clip(h - z, 0, 2)
            k = np.exp(-((a - u + 0.02 * bruit(p * 3, 1470)) / w) ** 2) * np.clip((h - z) / 0.05, 0, 1) * np.clip(1 - (h - z) / 1.1, 0, 1)
            rouiller(t, 0.55 * k * fut * np.clip(0.7 + bruit(p * (22, 2.0, 1), 1471), 0, 1))
    # Pochoirs : numéro et masse d'un côté ; repère de pose de l'autre.
    encre = np.array((52, 54, 56)) / 255
    use = 0.72 + 0.35 * bruit(p * 16, 1472)
    for c, h, a0, z0, ou in (('B 0417', 0.16, -0.36, 2.38, cote > 0), ('6 500 KG', 0.085, -0.30, 2.22, cote > 0), ('B 0417', 0.10, -0.24, 3.30, cote < 0)):
        ecrire(t, c, h, a, z, a0, z0, encre, ou=ou * use, flou=flou / 3)
    # Fissures de retrait.
    for i, (u, h) in enumerate(((-0.55, 2.1), (0.28, 3.3), (0.62, 1.2))):
        d = (a - u - 0.09 * bruit(np.stack([z * 2.3 + i, 0 * z, 0 * z], 1), 1473) - 0.025 * bruit(np.stack([z * 13, 0 * z + i, 0 * z], 1), 1474))
        t.trait(np.where(np.abs(z - h) < 0.42, d, 9.0), BETON * 0.36, 0.0016, 0.7)
    # Eau : coulures noires depuis le haut, traces blanches, terre et lichen du bas.
    k = np.clip(bruit(np.stack([a * 5.5 + 7 * cote, z * 0.22, 0 * z], 1), 1475) + 0.35 * bruit(np.stack([a * 21, z * 0.5, 0 * z], 1), 1476) + 0.05, 0, 1)
    t.eclat(-0.42 * k * np.clip((z - 1.6) / 2.6, 0, 1) ** 0.8)
    k = np.clip(bruit(np.stack([a * 9.0 - 3, z * 0.3, 0 * z], 1), 1477) - 0.42, 0, 1)
    t.c += (np.array((196, 192, 180), np.float32) / 255 - t.c) * (k * 0.8)[:, None].astype(np.float32)
    v = np.clip(bruit(p * 2.6, 1478) + 0.6 * bruit(p * 10, 1479) + 0.6 * bruit(p * 34, 1488) + 0.25 - z * 0.42, 0, 1) * 0.75
    v += np.clip(bruit(p * 6.0, 1480) + 0.5, 0, 1) * np.clip((z - BETON_HAUT + 0.16) / 0.16, 0, 1) * 0.6
    t.c += (LICHEN.astype(np.float32) * 0.86 - t.c) * np.clip(v, 0, 0.62)[:, None].astype(np.float32)
    b = np.clip(1 - z / (0.62 * (1 + 0.55 * bruit(p * 3.2, 1481))), 0, 1) ** 1.2 * (0.85 + 0.3 * bruit(p * 15, 1482))
    t.c += (TERRE_TASSEE.astype(np.float32) * 0.95 - t.c) * np.clip(b * 0.85, 0, 0.85)[:, None].astype(np.float32)
    # Éclats aux arêtes : le gravier se voit.
    bord = np.minimum(DEMI - np.abs(x), np.where(fut, BETON_HAUT - z, 9.0))
    e = bord - 0.030 * np.clip(bruit(p * 7.0, 1483) + 0.6 * bruit(p * 23, 1484) - 0.12, 0, 1) * 2.4
    t.pose(e, BETON * 0.78, 0.9)
    t.pose(np.where(bruit(p * 90, 1485) > 0.25, e, 9.0), CAILLOU * 1.12, 0.8)
    # Passages des fourches, sous la semelle.
    for u in (-0.42, 0.42):
        d = np.where(z < 0.2, boite(a, z, u - 0.15, u + 0.15, -0.05, 0.088, 0.012), 9.0)
        t.pose(d - 0.010, BETON * 0.62)
        t.pose(d, NOIR * 0.55)
    return t.c


def peindre_bout(q, flou):
    """Bout d'un élément : languette au milieu, terre du bas."""
    x, y, z = q.T
    t = fond_de_beton(np.stack([y * 2 + x, y * 3, z], 1), flou, 1486)
    p = np.stack([y, z, x], 1)
    t.pose(np.where(z > 0.3, np.abs(y) - 0.045, 9.0), BETON * 0.5)
    t.eclat(-0.2 * np.clip(bruit(p * (5, 0.5, 1), 1487) + 0.2, 0, 1))
    t.c += (TERRE_TASSEE.astype(np.float32) - t.c) * np.clip(0.8 - z / 0.6, 0, 0.8)[:, None].astype(np.float32)
    return t.c

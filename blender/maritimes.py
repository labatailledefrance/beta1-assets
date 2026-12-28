# Conteneurs maritimes de 20 et de 40 pieds (E-01) : importé par constructions.py. Ne se lance pas seul.
#
# Tôle, coins et peintures de conteneurs.py. Ceux-ci sont hauts (neuf pieds et demi), d'où les bandes jaunes et noires des
# longerons du haut. Seuls les coins touchent les bords de l'emprise (mod `base`, constructions/conteneur-*.toml) : posés
# bout à bout ou empilés, les conteneurs se touchent par eux, comme les vrais. Portes vers +x.
from conteneurs import *
from defenses import hasard

BRIQUE = np.array((139, 66, 46)) / 255
BLEU_MARINE = np.array((60, 86, 104)) / 255
LARGE, HAUT = 2.42, 2.92
BAS, SOUS_TOIT = 0.155, HAUT - 0.105    # bas et haut des parois
VANTAIL = LARGE / 2 - 0.062             # largeur d'un battant


def charpente(x0, x1, y0, y1):
    """Coins, montants, longerons et traverses ; les rails arrivent à quelques millimètres des coins."""
    for x, sx in ((x0, -1), (x1, 1)):
        for y, sy in ((y0, -1), (y1, 1)):
            for z in (0.0, HAUT - 0.118):
                coin(x, y, sx, sy, z)
            a, b = sorted((x - sx * 0.006, x - sx * 0.12)), sorted((y - sy * 0.006, y - sy * 0.1))
            bloc(*a, *b, 0.118, HAUT - 0.118, 'cadre', plan='montant')
        a = sorted((x - sx * 0.008, x - sx * 0.09))
        bloc(*a, y0 + 0.095, y1 - 0.095, 0.0, BAS, 'cadre', plan='traverse-basse')
        bloc(*a, y0 + 0.095, y1 - 0.095, SOUS_TOIT, HAUT - 0.004, 'cadre', plan='traverse-haute')
    for y, sy in ((y0, -1), (y1, 1)):
        b = sorted((y - sy * 0.008, y - sy * 0.09))
        bloc(x0 + 0.115, x1 - 0.115, *b, 0.0, BAS, 'cadre', plan='longeron-bas', densite=0.5)
        bloc(x0 + 0.115, x1 - 0.115, *b, SOUS_TOIT, HAUT - 0.004, 'cadre', plan='longeron-haut', densite=0.5)
    quad((x0 + 0.09, y0 + 0.09, 0.03), (x1 - 0.09, y0 + 0.09, 0.03), (x1 - 0.09, y1 - 0.09, 0.03), (x0 + 0.09, y1 - 0.09, 0.03), (0, 0, -1),
         'dessous', densite=0.15)


def couverture(x0, x1, y0, y1, saut):
    """Toit de tôle, ses ondes en travers, trois centimètres sous les coins ; goussets de renfort aux quatre angles."""
    s, c = ondes(0.05, x1 - x0 - 0.05)
    P = np.array([[(x0 + a, y, HAUT - 0.022 - 0.022 * b) for a, b in zip(s, c)] for y in (y0 + 0.05, y1 - 0.05)])
    nappe(P, P[..., :2], 'toit', 'toit', (0, 0, 1), (1, saut), densite=0.6)
    for x, sx in ((x0, 1), (x1, -1)):
        for y, sy in ((y0, 1), (y1, -1)):
            a, b = sorted((x + sx * 0.17, x + sx * 0.44)), sorted((y + sy * 0.09, y + sy * 0.34))
            bloc(*a, *b, HAUT - 0.03, HAUT - 0.012, 'cadre', plan='gousset', pas=(0, 0))


def battant(o, u, rang, dehors):
    """Battant de porte : quatre panneaux en creux, deux crémones et leurs cames, poignées sous leur verrou, gonds. `o` : ses
    gonds ; `u` : vers son bord libre ; `dehors` : côté de la face extérieure (1 : à droite de `u`)."""
    o, u = np.asarray(o, float), np.asarray(u, float)
    n = np.array([u[1], -u[0]]) * dehors
    p = lambda a, e, z: np.array([*(o + a * u + e * n), z])
    z0, z1, l = BAS + 0.012, SOUS_TOIT - 0.012, VANTAIL
    Z, E = [z0], [0.0]
    h = (z1 - z0 - 0.08) / 4
    for i in range(4):
        c = z0 + 0.04 + h * (i + 0.5)
        Z += [c - h * 0.40, c - h * 0.33, c + h * 0.33, c + h * 0.40]
        E += [0.0, -0.026, -0.026, 0.0]
    Z.append(z1); E.append(0.0)
    A = (0.0, 0.07, 0.10, l - 0.10, l - 0.07, l)        # le creux s'arrête aux montants du battant
    P = np.array([[p(a, e * (1 < j < 4), z) for j, a in enumerate(A)] for z, e in zip(Z, E)])
    q = np.array([[(a, z, rang) for a in A] for z in Z], float)
    nappe(P, q[..., :2], f'vantail-{rang}', 'vantail', (*n, 0), (len(Z) - 1, len(A) - 1), q=q)
    ferrure = lambda a, z, da, dz, e0, e1, plan: pave_mur(p, a - da, a + da, z - dz, z + dz, e0, e1, plan)
    for k, a in enumerate((0.30, l - 0.27)):
        barre(p(a, 0.034, z0 - 0.075), p(a, 0.034, z1 + 0.055), 0.017, 'galva', 6, pas=(1, 2))
        for z in (z0 + 0.10, z0 + 0.62, z1 - 0.72, z1 - 0.10):
            ferrure(a, z, 0.050, 0.022, 0.0, 0.054, 'guide')
        for z in (z0 - 0.062, z1 + 0.042):              # cames et gâches, sur les traverses
            ferrure(a, z, 0.062, 0.030, 0.0, 0.052, 'came')
        d = 0.40 if k == 0 else -0.40
        z = 1.12 if k == 0 else 1.24
        poutre(p(a, 0.050, z), p(a + d, 0.050, z - 0.015), 0.036, 0.012, 'galva', haut=(*n, 0), pas=(0, 0), plan='poignee', graine=4)
        ferrure(a + d * 0.86, z - 0.013, 0.055, 0.048, 0.0, 0.046, 'verrou')
    for z in np.linspace(z0 + 0.20, z1 - 0.20, 5):      # gonds
        barre(p(-0.004, 0.012, z - 0.06), p(-0.004, 0.012, z + 0.06), 0.021, 'galva', 6)
        ferrure(0.055, z, 0.055, 0.028, 0.0, 0.010, 'penture')


def pave_mur(p, a0, a1, z0, z1, e0, e1, plan):
    """Petite pièce d'acier en saillie de `e0` à `e1` sur une paroi, sans son dos."""
    C = [(a0, z0), (a1, z0), (a1, z1), (a0, z1), (a0, z0)]
    m = ((a0 + a1) / 2, (z0 + z1) / 2)
    A = np.array([[p(a, e0, z) for a, z in C], [p(a, e1, z) for a, z in C], [p(m[0], e1, m[1])] * 5])
    s = cumul([a1 - a0, z1 - z0, a1 - a0, z1 - z0])
    e = e1 - e0
    U = np.stack(np.broadcast_arrays(s[None], np.array([[0.0], [e], [e + min(a1 - a0, z1 - z0) / 2]])), 2)
    nappe(A, U, plan, 'galva', np.array([p(m[0], e0 - 0.1, m[1])] * 3), (0, 0))


def peindre_longerons(couleur, graine):
    """Montants et rails de conteneurs.py ; bandes d'avertissement de la grande hauteur aux bouts des rails du haut."""
    fond = peindre_cadre(couleur, graine)

    def f(q, flou):
        a, z, k = q.T
        l = k % 1000
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = np.asarray(fond(q, flou), np.float32)
        bout = np.minimum(a, l - a)
        d = np.where((z > SOUS_TOIT - 0.01) & (l > 2.0), bout - 0.36, 9.0)
        usure = np.clip(0.95 + 0.6 * bruit(np.stack([a * 9, z * 12, k * 0.01], 1), graine + 7), 0, 1)
        t.pose(d, JAUNE * 0.92, 0.95 * usure)
        w = np.abs(np.modf((a + z) / 0.16 + 40)[0] - 0.5) * 0.16 - 0.04
        t.pose(np.maximum(d, w), NOIR, 0.95 * usure)
        return t.c
    return f


def peindre_battants(couleur, graine, numero, code, poids):
    """Battants : joint de caoutchouc, marques et table des poids à droite, plaque d'agrément et étiquettes à gauche.
    q = (abscisse depuis les gonds, z, rang)."""
    def f(q, flou):
        a, z, k = q.T
        a = np.where(k == 1, VANTAIL - a, a)            # gonds à droite : le texte se lit de gauche à droite
        t = Toile(len(q), couleur, flou)
        p = np.stack([a + 2.9 * k, z, 0 * a], 1)
        t.eclat(0.07 * bruit(p * 0.9, graine) + 0.05 * bruit(p * 7.0, graine + 1) + 0.02 * bruit(p * 34.0, graine + 2))
        droite, gauche = (k == 1) * 0.88, (k == 0) * 0.88
        marque = lambda c, h, a0, z0, ou: ecrire(t, c, h, a, z, a0, z0, POCHOIR, ou=ou, flou=flou / 3)
        marque(numero, 0.092, 0.17, 2.56, droite)
        marque(code, 0.092, 0.17, 2.43, droite)
        for i, (nom, kg) in enumerate(poids):
            marque(nom, 0.046, 0.31, 2.12 - 0.135 * i, droite)
            marque(kg, 0.046, 0.50, 2.12 - 0.135 * i, droite)
        g = np.where(k == 0, 0.0, 9.0)
        t.pose(g + boite(a, z, 0.40, 0.62, 1.44, 1.60, 0.006), ALU * 0.86)      # plaque d'agrément
        for i in range(6):
            t.pose(g + boite(a, z, 0.42, 0.60 - 0.03 * (i % 3), 1.455 + 0.022 * i, 1.463 + 0.022 * i), NOIR * 2, 0.7)
        t.pose(g + boite(a, z, 0.70, 0.90, 1.46, 1.60, 0.004), BLANC_FR * 0.86)
        t.pose(g + poly(a, z, [(0.735, 1.48), (0.865, 1.48), (0.80, 1.585)]), JAUNE)
        marque(numero[:4], 0.06, 0.40, 2.30, gauche * 0.8)
        coulures(t, p[:, 0], z, graine + 3, 1.1)
        rouiller(t, np.clip((bruit(p * 4.0, graine + 4) + 0.6 * bruit(p * 14.0, graine + 5) + 0.45 * bruit(p * 47.0, graine + 8) - 1.0) * 3.0, 0, 1) * 0.8)
        for b in (0.30, VANTAIL - 0.27):                # frottement des poignées, coulures des gâches
            b = np.where(k == 1, VANTAIL - b, b)
            rouiller(t, 0.5 * np.exp(-((a - b) / 0.03) ** 2) * np.clip(0.4 + bruit(p * (6, 2, 1), graine + 6), 0, 1))
        t.pose(-boite(a, z, 0.016, VANTAIL - 0.012, BAS + 0.026, SOUS_TOIT - 0.026, 0.03), NOIR * 1.3)
        salir(t, z - BAS, p, graine + 7, 0.45, 0.65)
        return t.c
    return f


def peindre_flancs(couleur, graine, longueur, numero):
    """Tôle de conteneurs.py ; sur les flancs, l'ancien nom du loueur recouvert d'un aplat plus frais, et des tôles redressées."""
    X = longueur - 0.38
    fond = peindre_tole(couleur, graine, [(k, numero, 0.10, X - 0.95, 2.58) for k in (0, 2)] + [(3, numero, 0.10, 1.0, 2.58)], usure=1.35)
    m, l = longueur / 2, min(1.55, longueur * 0.21)

    def f(q, flou):
        s, z, k = q.T
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = np.asarray(fond(q, flou), np.float32)
        p = np.stack([s, z, 0 * s], 1)
        flanc = np.where(k == 3, 9.0, 0.0)
        t.eclat(0.10 * np.clip(0.5 - (flanc + boite(s, z, m - l, m + l, 1.28, 2.18, 0.02)) / 0.012, 0, 1) * (1 + 0.6 * bruit(p * 3.0, graine + 21)))
        # Frottements des conteneurs voisins et des fourches, sur les crêtes : peinture claire, puis métal rouillé.
        crete = ondes_creux(s) < 0.4
        onde = np.floor(s / ONDE[-1])
        for i, z0 in enumerate((0.42, 0.86, 1.05, 1.72, 2.36)):
            m_ = bruit(np.stack([s * 0.9 + i * 5.1, 0 * s, 0 * s], 1), graine + 23) + 0.8 * (hasard(onde, i + 0.7) - 0.5) - 0.30
            w = np.abs(z - z0 - 0.07 * (hasard(onde, i + 0.2) - 0.5) - 0.05 * bruit(p * 1.3, graine + 24)) - 0.008 - 0.03 * np.clip(m_, 0, 1)
            d = np.where(crete & (m_ > 0), w, 9.0)
            t.pose(d - 0.006, np.asarray(couleur) * 1.35 + 0.05, 0.45)
            t.pose(d + 0.006, ROUILLE * 0.9, 0.7 * np.clip(0.4 + bruit(p * 9.0, graine + 25), 0, 1))
        # Rouille du rail du haut, qui coule par les crêtes.
        k = np.clip(bruit(np.stack([s * 6.0, 0 * s, k * 3.0], 1), graine + 26) - 0.25, 0, 1) * np.clip((z - 1.5) / 1.2, 0, 1) ** 1.5
        rouiller(t, 1.1 * k * crete)
        # Pluie : la crasse coule du toit sur la hauteur, plus noire au fond des ondes.
        t.eclat(-0.10 * (ondes_creux(s) > 0.5) - 0.12 * np.clip((z - 1.9) / 0.9, 0, 1) * np.clip(0.5 + bruit(p * (5.0, 0.6, 1), graine + 22), 0, 1))
        return t.c
    return f


def ondes_creux(s):
    return np.interp(s % ONDE[-1], ONDE, (0, 0, 1, 1, 0))


def peindre_dessus(couleur, graine, longueur, numero):
    """Toit de conteneurs.py, passé au soleil, l'eau qui stagne entre deux ondes, le numéro lu du ciel."""
    fond = peindre_toit(couleur, graine)

    def f(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = np.asarray(fond(q, flou), np.float32)
        p = np.stack([x, y, 0 * x], 1)
        t.c += (np.array((150, 140, 128), np.float32) / 255 - t.c) * np.clip(0.16 + 0.12 * bruit(p * 0.7, graine + 11), 0, 0.4)[:, None].astype(np.float32)
        ecrire(t, numero, 0.17, y, -x, -0.85, longueur / 2 - 0.80, POCHOIR, force=0.8, flou=flou / 3)
        k = (ondes_creux(x + longueur / 2) > 0.6) * np.clip(0.35 + bruit(p * (1.2, 4.0, 1), graine + 12), 0, 1)
        t.eclat(-0.30 * k)
        rouiller(t, np.clip((bruit(p * 1.7, graine + 13) + 0.5 * bruit(p * 7.0, graine + 14) - 0.78) * 3.0, 0, 1) * 0.8)
        return t.c
    return f


def conteneur_maritime(longueur, couleur, graine, numero, code, poids, saut):
    """Construction d'un conteneur ; `saut` : colonnes de tôle sautées au loin (quatre par onde)."""
    def f():
        x0, x1, y0, y1 = -longueur / 2, longueur / 2, -LARGE / 2, LARGE / 2
        charpente(x0, x1, y0, y1)
        couverture(x0, x1, y0, y1, saut)
        W = parois(x0, x1, y0, y1)
        for k, l in ((0, longueur), (2, longueur), (3, LARGE)):         # les deux flancs ont la même peinture
            o, u = np.asarray(W[k][0], float), np.asarray(W[k][1], float)
            s, c = ondes(0.1, l - 0.1)
            m = np.array([u[1], -u[0]])
            xy = o + s[:, None] * u - (c * 0.036)[:, None] * m
            P = np.stack([np.concatenate([xy, np.full((len(s), 1), z)], 1) for z in (BAS, SOUS_TOIT)])
            uv = np.stack([np.stack([s, 0 * s + z], 1) for z in (BAS, SOUS_TOIT)])
            nappe(P, uv, f'tole-{k % 2}', 'tole', (*m, 0), (1, saut), q=np.concatenate([uv, uv[..., :1] * 0 + k], 2))
        for rang, (y, s) in enumerate(((y0 + 0.055, 1), (y1 - 0.055, -1))):
            battant((x1 - 0.066, y), (0, s), rang, s)
        x, a, b, c, d = x1 - 0.105, y0 + 0.05, y1 - 0.05, BAS - 0.02, SOUS_TOIT + 0.02
        quad((x, a, c), (x, b, c), (x, b, d), (x, a, d), (1, 0, 0), 'dessous', densite=0.15, plan='feuillure')     # joints des portes
        return {'tole': peindre_flancs(couleur, graine, longueur, numero), 'cadre': peindre_longerons(couleur, graine + 30),
                'coin': peindre_coin(couleur * 0.9, graine + 40), 'toit': peindre_dessus(couleur, graine + 50, longueur, numero),
                'vantail': peindre_battants(couleur, graine + 70, numero, code, poids), 'galva': gris(ACIER * 0.95, graine + 80, 2.2),
                'dessous': gris(NOIR * 1.3, graine + 85, 2.0)}
    return f


conteneur_20 = conteneur_maritime(6.41, BRIQUE, 1210, 'LBFU 204518 7', '25G1', (('MAX', '30 480 KG'), ('TARE', '2 300 KG'), ('NET', '28 180 KG'), ('CUB', '37,4 M3')), 4)
conteneur_40 = conteneur_maritime(12.07, BLEU_MARINE, 1310, 'LBFU 417063 2', '45G1', (('MAX', '30 480 KG'), ('TARE', '3 750 KG'), ('NET', '26 730 KG'), ('CUB', '76,2 M3')), 8)

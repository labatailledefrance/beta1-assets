# Piles des dépôts (E-01, D-05) : ce que le client pose au sol pour montrer les stocks. `palette-<famille>` :
# la ressource sur palettes ; `tas-<famille>` : en vrac ou en caisses, posée à même le sol. La famille d'une
# ressource est au catalogue (`modele`, mod `base`). Importé par objets.py. Ne se lance pas seul.
#
# Un modèle montre à peu près ce que porte une palette du jeu : une tonne, 1,5 m³.
from colis import *
from defenses import hasard

SAC = np.array((188, 170, 138)) / 255
GEOTEXTILE = np.array((168, 152, 120)) / 255


def seul(i):
    """Place d'un objet cuit à l'atelier : par terre, loin de la pile et des autres."""
    return repere((20.0 + 6 * i, 0, 0))


def ecart(k, graine, pas=(0.012, 0.012, 3.0)):
    """Petit désordre d'un objet posé : écarts en x et y (m), cap (degrés)."""
    return (hasard(np.array([k, k + 0.3, k + 0.6]), graine) - 0.5) * pas


# ---------------------------------------------------------------------------
# Caisses.


def palette_autres_munitions():
    return palette_munitions(SANS_CALIBRE, HAUT_SANS_CALIBRE, ('MUNITIONS', ('20 CAISSES', '800 KG')))


def tas_caisses(marques=CARTOUCHES, haut=HAUT):
    """Treize caisses peintes, posées à la main : trois couches, et ce qui reste dessus."""
    with atelier():
        for v in range(3):
            caisse(seul(v), 'verte', v)
    p = repere()
    k = 0
    for h, places in enumerate((((-1, -1), (1, -1), (-1, 1), (1, 1)),) * 3 + (((-1, 1),),)):
        for i, s in places:
            k += 1
            e = ecart(k, 51.0)
            caisse(repere((i * 0.302 + e[0], s * 0.203 + e[1], H * h), (0 if s < 0 else 180) + e[2]), 'verte', k % 3,
                   haut=h == 3 or (h == 2 and (i, s) != (-1, 1)), arriere=False)
    x, y = 0.605, 0.405
    pave(p, -x, x, -y, y, 0, 3 * H, 'tas-loin', 'tas-loin-dessus', plan='tas-loin', pas=(1, 1), densite=0.35, loin=True)
    pave(p, -x, 0, 0.003, y, 3 * H, 4 * H, 'tas-loin', 'tas-loin-dessus', plan='tas-loin-haut', pas=(1, 1),
         densite=0.35, loin=True)
    return {**peintres_caisse('verte', VERT, 1201, CLAIR, 1, marques, haut), **communs(VERT * 1.02, 1),
            'tas-loin': peindre_pile_caisses(VERT * 1.06, CLAIR, False), 'tas-loin-dessus': gris(VERT, 1205, 1.5)}


def tas_autres_munitions():
    return tas_caisses(SANS_CALIBRE, HAUT_SANS_CALIBRE)


def caisse_longue(p, v):
    """Caisse d'un missile ou d'une bombe : 3,1 m, cadres de bois, cordes aux bouts."""
    l, b, h = 1.55, 0.26, 0.56
    for x in (-1.0, 1.0):
        planche(p, (x, -b, 0.04), (x, b, 0.04), 0.1, 0.08, 'tasseau', 'cale-longue', 3, c=0.006)
    pave(p, -l, l, -b, b, 0.08, h, 'longue', 'longue-dessus', plan=f'longue-{v}', pas=(1, 1), g=v)
    for x in (-1.36, -0.46, 0.46, 1.36):
        pave(p, x - 0.045, x + 0.045, -b - 0.022, b + 0.022, 0.07, h + 0.02, 'cadre', 'cadre', plan='cadre', g=1,
             pas=(1, 1))
    for s in (-1, 1):
        for y in (-0.13, 0.13):
            tuyau(p([(s * l, y - 0.06, 0.36), (s * (l + 0.03), y - 0.045, 0.31), (s * (l + 0.035), y, 0.29),
                     (s * (l + 0.03), y + 0.045, 0.31), (s * l, y + 0.06, 0.36)]), 0.009, 'corde', 5, bouts=False,
                  lisse=True)


def tas_missiles():
    """Deux caisses longues, côte à côte."""
    with atelier():
        caisse_longue(seul(0), 0)
    for i, y in enumerate((-0.31, 0.31)):
        e = ecart(i + 1, 53.0, (0.05, 0.01, 0.8))
        caisse_longue(repere((e[0], y + e[1], 0), e[2] + 180 * i), 0)

    def flanc(q, flou):
        a, h, k = q.T
        pan, g = k % 10, np.floor(k / 10)
        t = Toile(len(q), VERT, flou)
        n = np.floor(h / 0.12) + 5 * pan + 13 * g
        t.eclat((hasard(n, 1211.0) - 0.5) * 0.1)
        pose_bois(t, a, h, n, 1213, 0.6)
        t.trait(np.abs(h / 0.12 - np.round(h / 0.12)) * 0.12, NOIR, l=0.002, force=0.6)
        ecailles(t, np.stack([a + 3 * pan + 7 * g, h, 0 * a], 1), np.minimum(h, 0.48 - h) + 0.004, 1215,
                 PIN * 0.8)
        for quel in (0, 2):
            m = (pan == quel) * 1.0
            ecrire(t, 'MUNITION GUIDEE', 0.055, a, h, 1.2, 0.27, CLAIR, ou=m, flou=0.001)
            ecrire(t, 'NE PAS CHOQUER', 0.035, a, h, 1.2, 0.17, CLAIR, ou=m, flou=0.001)
            ecrire(t, 'LOT 7-29', 0.035, a, h, 2.15, 0.1, CLAIR, ou=m, flou=0.001)
        losange(t, np.where(pan % 2 == 0, a, 9.0), h, 0.62, 0.25, 0.09, '1.1')
        return t.c

    def dessus(q, flou):
        x, y, g = q.T
        t = Toile(len(q), VERT * 1.03, flou)
        n = np.floor((y + 0.26) / 0.13) + g
        t.eclat((hasard(n, 1217.0) - 0.5) * 0.1)
        pose_bois(t, x, y, n, 1219, 0.6)
        t.trait(np.abs(y / 0.13 - np.round(y / 0.13)) * 0.13, NOIR, l=0.002, force=0.6)
        ecailles(t, np.stack([x, y, g], 1), 0.262 - np.abs(y), 1221, PIN * 0.8)
        return t.c
    return {'longue': flanc, 'longue-dessus': dessus, **communs(VERT * 1.02, 1),
            'cadre': peindre_tasseau(VERT * 0.92, 1223, 1)}


# ---------------------------------------------------------------------------
# Cartons.

NEUTRES = (('FRAGILE', 0.021, 0.125), ('LOT 5-29', 0.018, 0.085))


def palette_cartons():
    return palette_vivres(NEUTRES, ('MATERIEL', ('48 CARTONS', 'CRAINT L\'EAU')))


def carton(p, g, dessus=True):
    pave(p, -0.149, 0.149, -0.199, 0.199, 0.001, HC - 0.001, 'carton', 'carton-dessus' if dessus else None,
         plan=f'carton-{g}', g=g)


def tas_cartons(marques=RATIONS):
    """Trente et un cartons, posés à la main : trois couches pleines, et ce qui reste dessus."""
    with atelier():
        for g in range(5):
            carton(seul(g), g)
    p = repere()
    pris = [{(i, s) for i in range(4) for s in (-1, 1)}] * 3
    pris += [{(0, -1), (1, -1), (0, 1), (1, 1), (2, 1)}, {(0, 1), (1, 1)}]
    k = 0
    for h, places in enumerate(pris):
        for i, s in sorted(places):
            k += 1
            e = ecart(k, 57.0)
            couvert = h + 1 < len(pris) and (i, s) in pris[h + 1]
            carton(repere((-0.453 + 0.302 * i + e[0], s * 0.203 + e[1], HC * h), (0 if s < 0 else 180) + e[2]), k % 5,
                   not couvert)
    x, y = 0.605, 0.405
    for n, (x0, x1, y0, y1, z0, z1) in enumerate(((-x, x, -y, y, 0, 3 * HC), (-x, 0, -y, y, 3 * HC, 4 * HC),
                                                  (-x, 0, 0, y, 4 * HC, 5 * HC), (0, 0.302, 0, y, 3 * HC, 4 * HC))):
        pave(p, x0, x1, y0, y1, z0, z1, 'cartons-loin', 'cartons-loin-dessus', plan=f'cartons-loin-{n}', pas=(1, 1),
             densite=0.35, loin=True)
    return {'carton': peindre_carton(marques), 'carton-dessus': peindre_carton_dessus,
            'cartons-loin': peindre_cartons_loin(False), 'cartons-loin-dessus': peindre_cartons_loin_dessus(False)}


def tas_cartons_neutres():
    return tas_cartons(NEUTRES)


# ---------------------------------------------------------------------------
# Sacs.

LS, BS, HS = 0.5, 0.33, 0.12


def sac(p, v, dessus=True):
    """Sac de 25 kg couché, rebondi, et son dessus quand il se voit."""
    t = np.linspace(0, 2 * math.pi, 13)
    c, n = np.cos(t), np.sin(t)

    def anneau_(z, d):                          # contour en retrait de `d`
        return np.stack([np.sign(c) * np.abs(c) ** 0.5 * (LS / 2 - d), np.sign(n) * np.abs(n) ** 0.5 * (BS / 2 - d),
                         0 * c + z], 1)
    A = np.array([anneau_(z, d) for z, d in ((0.0, 0.035), (0.028, 0.005), (0.082, 0.0), (0.112, 0.028))])
    s = cumul(np.linalg.norm(np.diff(A[2], axis=0), axis=1))
    w = cumul(np.linalg.norm(np.diff(A[:, 0], axis=0), axis=1))
    U = np.stack([np.repeat(s[None], 4, 0), np.repeat(w[:, None], 13, 1)], 2)
    nappe(p(A), U, f'sac-{v}', 'sac', p(np.array([(0, 0, 0.0), (0, 0, 0.028), (0, 0, 0.082), (0, 0, 0.112)])), (0, 0),
          q=np.concatenate([U, 0 * U[..., :1] + v], 2), lisse=True)
    if dessus:
        P = np.array([anneau_(0.112, 0.028), anneau_(0.124, 0.075), A[0] * 0 + (0, 0, 0.127)])
        nappe(p(P), P[..., :2] + (LS / 2, BS / 2), f'sac-{v}-dessus', 'sac-dessus', p((0, 0, 1)) - p((0, 0, 0)), (0, 0),
              q=P * (1, 1, 0) + (0, 0, v), lisse=True)


def couche_sacs(h):
    """Places des cinq sacs d'une couche (x, y, cap) ; une couche sur deux est retournée."""
    s = 1 if h % 2 else -1
    return [(x, s * 0.165, 90) for x in (-0.335, 0.0, 0.335)] + [(x, -s * 0.25, 0) for x in (-0.25, 0.25)]


def peintres_sacs():
    def cote(q, flou):
        a, h, v = q.T
        t = Toile(len(q), SAC, flou)
        t.eclat((hasard(v, 61.0) - 0.5) * 0.14 + 0.09 * bruit(np.stack([a * 9 + v * 5, h * 22, v], 1), 1231))
        t.eclat(-0.12 * np.clip(bruit(np.stack([a * 40 + v, h * 9, v], 1), 1233), 0, 1))
        t.eclat(-0.3 * np.exp(-h / 0.012))
        return t.c

    def haut(q, flou):
        x, y, v = q.T
        t = Toile(len(q), SAC * 1.05, flou)
        t.eclat((hasard(v, 61.0) - 0.5) * 0.14 + 0.08 * bruit(np.stack([x * 9 + v * 3, y * 9, v], 1), 1235))
        t.pose(np.abs(np.abs(x) - 0.19) - 0.006, np.array((62, 84, 120)) / 255, 0.7)
        ecrire(t, '25 KG', 0.05, x, y, -0.075, -0.02, np.array((62, 84, 120)) / 255, flou=0.001, force=0.8)
        t.eclat(-0.16 * np.clip(bruit(np.stack([x * 3 + v, y * 3, v], 1), 1237) - 0.2, 0, 1))
        return t.c

    def loin(q, flou):
        a, h, k = q.T
        t = Toile(len(q), SAC * 0.94, flou)
        j = np.floor(h / HS)
        l = np.where((j + k) % 2 == 0, 0.333, 0.5)
        u = np.abs(a / l + 0.5 * (j % 2) - np.round(a / l + 0.5 * (j % 2))) * l
        t.eclat((hasard(np.floor(a / l) + 7 * j + 31 * k, 63.0) - 0.5) * 0.14)
        t.eclat(-0.5 * np.exp(-np.minimum(u, np.minimum(h - j * HS, (j + 1) * HS - h)) / 0.016))
        return t.c
    return {'sac': cote, 'sac-dessus': haut, 'sacs-loin': loin, 'sacs-loin-dessus': gris(SAC, 1239, 2.5)}


def palette_sacs():
    """Quarante sacs de 25 kg, une tonne, cerclés sur la palette."""
    with atelier():
        for v in range(4):
            sac(seul(v), v)
    p = repere()
    palette_nue(p)
    k, n = 0, 8
    for h in range(n):
        for x, y, cap in couche_sacs(h):
            k += 1
            e = ecart(k, 65.0, (0.01, 0.01, 2.0))
            sac(repere((x + e[0], y + e[1], HP + HS * h), cap + e[2]), k % 4, h == n - 1)
    z = HP + HS * n
    for x in (-0.3, 0.3):
        cerclage(p, 'x', x, 0.418, 0.119, z + 0.004, 'plastique', 0.015)
    etiquette(p, -0.105, -0.424, HP + 0.5)
    pave(p, -0.5, 0.5, -0.412, 0.412, HP, z, 'sacs-loin', 'sacs-loin-dessus', plan='sacs-loin', pas=(1, 1),
         densite=0.35, loin=True)
    return {**peintres_palette(), **peintres_sacs(), 'plastique': gris(NOIR * 1.5, 1241, 2.0), 'galva': peindre_galva,
            'fiche': peindre_fiche('SACS', ('40 SACS DE 25 KG', '1000 KG'))}


def tas_sacs():
    """Trente sacs empilés à même le sol : cinq couches, et ce qui reste dessus."""
    with atelier():
        for v in range(4):
            sac(seul(v), v)
    p = repere()
    k, n = 0, 5
    for h in range(n + 2):
        places = couche_sacs(h)
        if h >= n:                              # le tas s'affaisse en montant
            places = places[: 3 if h == n else 2]
        for x, y, cap in places:
            k += 1
            e = ecart(k, 67.0, (0.03, 0.03, 9.0))
            sac(repere((x + e[0], y * (1 if h < n else 0.8) + e[1], HS * h), cap + e[2]), k % 4, h >= n - 1)
    pave(p, -0.51, 0.51, -0.42, 0.42, 0, n * HS, 'sacs-loin', 'sacs-loin-dessus', plan='sacs-loin', pas=(1, 1),
         densite=0.35, loin=True)
    pave(p, -0.5, 0.5, 0.0, 0.33, n * HS, (n + 1) * HS, 'sacs-loin', 'sacs-loin-dessus', plan='sacs-loin-haut',
         pas=(1, 1), densite=0.35, loin=True)
    return peintres_sacs()


# ---------------------------------------------------------------------------
# Planches.

LPL, EP, LARG = 2.4, 0.027, 0.133        # planches : longueur, épaisseur, largeur
PAQUET = 6 * EP + 0.03                   # paquet de six planches, et son tasseau


def peindre_paquet(q, flou):
    """Flancs et bouts d'un paquet de planches. q : voir `pave`."""
    a, h, k = q.T
    pan, g = k % 10, np.floor(k / 10)
    j = np.floor(h / EP)
    bout = pan % 2 == 1
    i = np.where(bout, np.floor(a / LARG), 0)
    n = j * 7 + i * 3 + g * 17 + pan * 5
    t = Toile(len(q), PIN, flou)
    t.eclat((hasard(n, 71.0) - 0.5) * 0.24)
    pose_bois(t, np.where(bout, 0, a), np.where(bout, 0, h), n, 1251)
    v = np.minimum(h - j * EP, (j + 1) * EP - h)
    u = np.where(bout, np.minimum(a - i * LARG, (i + 1) * LARG - a), 9.0)
    t.eclat(np.where(bout, -0.12 + 0.1 * np.sin((h - j * EP) * 900 + 2 * np.sin(a * 60 + n)), 0))      # cernes
    t.eclat(-0.75 * np.exp(-np.minimum(u, v) / 0.0016))
    return t.c


def peindre_paquet_dessus(q, flou):
    x, y, g = q.T
    i = np.floor((y + 0.4) / LARG)
    t = Toile(len(q), PIN * 1.03, flou)
    t.eclat((hasard(i + g, 73.0) - 0.5) * 0.2)
    pose_bois(t, x, y, i + g, 1253)
    t.eclat(-0.7 * np.exp(-np.abs((y + 0.4) / LARG - np.round((y + 0.4) / LARG)) * LARG / 0.002))
    return t.c


def peindre_bois_loin(q, flou):
    a, h, k = q.T
    t = Toile(len(q), PIN * 0.88, flou)
    j = np.floor(h / EP)
    t.eclat((hasard(j * 7 + np.where(k % 2 == 1, np.floor(a / LARG), 0) + k, 75.0) - 0.5) * 0.2)
    c = (h - 0.08) % PAQUET
    t.pose(PAQUET - 0.03 - c, NOIR * 1.6, 0.8)                                          # vide entre deux paquets
    t.pose(np.maximum(h - 0.08, 0.05 - np.min([np.abs(a - x) for x in (0.2, 0.86, 1.54, 2.2)], 0)), NOIR, 0.8)
    return t.c


def paquet(p, v):
    pave(p, -LPL / 2, LPL / 2, -0.4, 0.4, 0, 6 * EP, 'paquet', 'paquet-dessus', plan=f'paquet-{v}', g=v)


def paquets(p, n, desordre=0.0):
    """`n` paquets de six planches d'épaisseur sur des chevrons, séparés par des tasseaux ; rend leur dessus."""
    with atelier():
        for v in range(2):
            paquet(seul(v), v)
    X = (-1.0, -0.34, 0.34, 1.0)
    for x in X:
        planche(p, (x, -0.4, 0.04), (x, 0.4, 0.04), 0.08, 0.08, 'lame', 'chevron', 31, c=0.006)
    z = 0.08
    for i in range(n):
        e = ecart(i + 1, 77.0, (0.05, 0.01, 1.0)) * desordre
        paquet(repere((e[0], e[1], z), e[2]), i % 2)
        z += 6 * EP
        if i < n - 1:
            for x in X:
                planche(p, (x, -0.4, z + 0.015), (x, 0.4, z + 0.015), 0.04, 0.03, 'lame', 'tasseau-bois', 32, c=0.003)
            z += 0.03
    pave(p, -LPL / 2, LPL / 2, -0.4, 0.4, 0, z, 'bois-loin', 'paquet-dessus', plan='bois-loin', pas=(1, 1),
         densite=0.35, loin=True)
    return z


def peintres_bois():
    return {'lame': peindre_bois_palette, 'paquet': peindre_paquet, 'paquet-dessus': peindre_paquet_dessus,
            'bois-loin': peindre_bois_loin}


def palette_bois():
    """Quatre paquets de planches de 2,4 m, cerclés."""
    p = repere()
    z = paquets(p, 4)
    for x in (-0.7, 0.7):
        cerclage(p, 'x', x, 0.402, 0.072, z)
    etiquette(p, -0.105, -0.406, 0.42)
    return {**peintres_bois(), 'feuillard': peindre_feuillard, 'galva': peindre_galva,
            'fiche': peindre_fiche('BOIS', ('PLANCHES 2,4 M', '700 KG'))}


def planche_seule(p, v):
    planche(p, (-LPL / 2, 0, 0), (LPL / 2, 0, 0), LARG, EP, 'lame', f'planche-{v}', 41 + v, c=0.002)


def tas_bois():
    """Deux paquets défaits, des planches jetées dessus."""
    p = repere()
    z = paquets(p, 2, 1.0)
    with atelier():
        for v in range(4):
            planche_seule(repere((38.0 + 6 * v, 0, EP)), v)
    for i in range(11):
        e = ecart(i + 1, 79.0, (0.3, 0.03, 9.0))
        c = z + EP * (0.5 + (i // 5)) + 0.002 * (i % 5)
        y = -0.31 + 0.155 * (i % 5) + (0.06 if i >= 5 else 0)
        planche_seule(repere((e[0], y + e[1], c), e[2]), i % 4)
    return peintres_bois()


# ---------------------------------------------------------------------------
# Gabions pliés.

LG, BG, HG = 1.14, 0.76, 0.095


def gabion(p, v, dessus):
    """Gabions pliés à plat : grillage et géotextile."""
    pave(p, -LG / 2, LG / 2, -BG / 2, BG / 2, 0.003, HG - 0.003, 'plis', 'grille' if dessus else None, plan=f'plis-{v}',
         g=v)
    for s in (-1, 1):                           # broches d'assemblage, qui dépassent aux bouts
        barre(p((s * (LG / 2 - 0.02), -BG / 2 - 0.02, HG / 2)), p((s * (LG / 2 - 0.02), BG / 2 + 0.02, HG / 2)), 0.004,
              'galva', 5)


def peintres_gabions():
    def plis(q, flou):
        a, h, k = q.T
        t = Toile(len(q), GEOTEXTILE, flou)
        n = np.floor(h / 0.0158) + 9 * k
        t.eclat((hasard(n, 81.0) - 0.5) * 0.24 + 0.08 * bruit(np.stack([a * 6, h * 70, k], 1), 1261))
        t.eclat(-0.7 * np.exp(-np.abs(h / 0.0158 - np.round(h / 0.0158)) * 0.0158 / 0.0018))
        t.trait(np.abs(a / 0.076 - np.round(a / 0.076)) * 0.076, GALVA * 0.8, l=0.0022, force=0.75)
        return t.c

    def grille(q, flou):
        x, y, g = q.T
        t = Toile(len(q), GEOTEXTILE * 1.05, flou)
        t.eclat(0.1 * bruit(np.stack([x * 5, y * 5, g], 1), 1263) + 0.05 * bruit(np.stack([x * 60, y * 60, g], 1), 1265))
        d = [np.abs(c / 0.076 - np.round(c / 0.076)) * 0.076 for c in (x, y)]
        t.trait(np.min(d, 0) - 0.0015, NOIR, l=0.004, force=0.25)
        t.trait(np.min(d, 0), GALVA * 0.85, l=0.0022, force=0.95)
        return t.c

    def loin(q, flou):
        a, h, k = q.T
        t = Toile(len(q), GEOTEXTILE * 0.86, flou)
        t.eclat((hasard(np.floor(h / HG) + 9 * k, 83.0) - 0.5) * 0.16)
        t.trait(np.abs(h / HG - np.round(h / HG)) * HG, NOIR, l=0.008, force=0.6)
        return t.c
    return {'plis': plis, 'grille': grille, 'galva': peindre_galva, 'gabions-loin': loin,
            'gabions-loin-dessus': gris(GEOTEXTILE * 0.92, 1267, 2.0)}


def palette_gabions():
    """Douze piles de gabions pliés, cerclées sur la palette."""
    p = repere()
    palette_nue(p)
    n = 12
    with atelier():
        for v in range(2):
            gabion(seul(v), v, True)
    for i in range(n):
        e = ecart(i + 1, 85.0, (0.012, 0.012, 0.8))
        gabion(repere((e[0], e[1], HP + HG * i), e[2]), i % 2, i == n - 1)
    z = HP + HG * n
    for x in (-0.35, 0.35):
        cerclage(p, 'x', x, 0.408, 0.119, z)
    etiquette(p, -0.105, -0.414, HP + 0.6)
    pave(p, -LG / 2, LG / 2, -BG / 2, BG / 2, HP, z, 'gabions-loin', 'gabions-loin-dessus', plan='gabions-loin',
         pas=(1, 1), densite=0.35, loin=True)
    return {**peintres_palette(), **peintres_gabions(), 'feuillard': peindre_feuillard,
            'fiche': peindre_fiche('GABIONS', ('PLIES', '37 PIECES', '670 KG'))}


def tas_gabions():
    """Sept piles de gabions pliés à même le sol, de travers."""
    p = repere()
    n = 7
    with atelier():
        for v in range(2):
            gabion(seul(v), v, True)
    for i in range(n):
        e = ecart(i + 1, 87.0, (0.06, 0.05, 8.0))
        gabion(repere((e[0], e[1], HG * i), e[2]), i % 2, True)
    pave(p, -LG / 2 - 0.01, LG / 2 + 0.01, -BG / 2 - 0.01, BG / 2 + 0.01, 0, HG * n, 'gabions-loin',
         'gabions-loin-dessus', plan='gabions-loin', pas=(1, 1), densite=0.35, loin=True)
    return peintres_gabions()


# ---------------------------------------------------------------------------
# Palettes vides.


def tas_palettes():
    """Dix palettes vides empilées."""
    with atelier():
        palette_nue(seul(0))
    for i in range(10):
        e = ecart(i + 1, 89.0, (0.03, 0.03, 2.5))
        palette_nue(repere((e[0], e[1], HP * i), e[2]))
    return peintres_palette()

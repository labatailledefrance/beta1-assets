# Zombies (E-01) : importé par personnages.py. Même corps que les vivants, peau morte, vêtements déchirés et souillés,
# en maillage léger ; au loin, le même corps réduit.
from gens import *
from gestes import cles, pieds, tronc_penche

LOIN = 320                      # triangles
SANG, SANG_SEC, BOUE = '6a100c', '3a0f0b', '4a3b28'


def chair(base='8a9378', graine=1, plaies=0.72):
    """Peau morte : marbrures, plaies, sang autour de la bouche et sur les mains."""
    def f(P, N):
        x, y, z = P.T
        t = lin(base) * (0.70 + 0.55 * bruit(P, 0.05, graine))[:, None]
        t = np.where((bruit(P, 0.09, graine + 1) > 0.62)[:, None], t * (0.74, 0.78, 0.92), t)                  # lividités
        t[bruit(P, 0.075, graine + 2) > plaies + 0.10 * (z > 1.62)] = lin(SANG)
        t[(z > 1.565) & (z < 1.610) & (x > 0.045) & (np.abs(y) < 0.045)] = lin(SANG)                          # menton
        m = np.clip((np.abs(y) - 0.72) / 0.12, 0, 0.8)[:, None] * (bruit(P, 0.05, graine + 3) > 0.42)[:, None]
        return t * (1 - m) + lin(SANG_SEC) * m
    return f


def souille(tissu, graine=1, sang=0.66, boue=1.0):
    """Tissu taché : sang sur le devant et les avant-bras, boue dans le bas, déteint."""
    def f(P, N):
        x, y, z = P.T
        t = tissu(P, N) * (0.62 + 0.5 * bruit(P, 0.12, graine + 20))[:, None]
        b = bruit(P, 0.13, graine + 21) + 0.14 * marche(x, 0.0, 0.10) * marche(z, 1.05, 1.45) + 0.10 * marche(np.abs(y), 0.45, 0.68) * (np.abs(z - 1.435) < 0.12)
        k = np.clip((b - sang) / 0.05, 0, 0.92)[:, None]
        t = t * (1 - k) + np.where((bruit(P, 0.05, graine + 22) > 0.5)[:, None], lin(SANG), lin(SANG_SEC)) * k
        m = (np.clip((0.55 - z) / 0.55, 0, 1) * boue * (0.35 + 0.8 * bruit(P, 0.10, graine + 23)))[:, None]
        m = np.clip(m, 0, 0.8)
        return t * (1 - m) + lin(BOUE) * m
    return f


def dechire(tissu, peau, graine=1, seuil=0.74, zone=lambda P: np.ones(len(P), bool)):
    """Trous d'un vêtement, qui laissent voir la peau."""
    return lambda P, N: np.where(((bruit(P, 0.11, graine + 40) > seuil) & zone(P))[:, None], peau(P, N), tissu(P, N))


def ballants(gauche, droit, ampl=5, retard=0.12, tours=1):
    """Bras qui pendent ou se tendent vers la proie, mains molles, à la traîne du buste. Par côté : hauteur du bras depuis la
    verticale, pli du coude (degrés), écart."""
    def f(R, Q, t):
        for s, c, (haut, coude, ecart) in ((1, 'g', gauche), (-1, 'd', droit)):
            x = allures.onde(t, retard + 0.25 * s, tours)
            a, b = (math.radians(v) for v in (haut + ampl * x, haut + coude + 1.6 * ampl * allures.onde(t, retard + 0.10 + 0.25 * s, tours)))
            allures.bras_vers(R, Q, c, (math.sin(a), ecart * s, -math.cos(a)), (math.sin(b), -0.4 * ecart * s, -math.cos(b)), 0.45)
    return f


def voute(penche, roulis, tete=(14, 6, 0)):
    """Ce qui distingue l'un de l'autre : dos plus ou moins voûté, épaule basse, tête qui pend."""
    def f(R):
        for n, k in (('ventre', 0.4), ('torse', 0.7), ('poitrine', 1.0), ('claviculeg', 1.0), ('claviculed', 1.0)):
            R[RANG[n]] = rot('Y', penche * k) @ rot('X', roulis * k) @ R[RANG[n]]
        R[RANG['cou']] = rot('Y', penche * 0.6) @ rot('X', roulis) @ R[RANG['cou']]
        R[RANG['tete']] = rot('X', tete[0]) @ rot('Y', tete[1]) @ rot('Z', tete[2]) @ R[RANG['tete']]
    return f


def main_de(R, Q, cote, point, doigts, coude=(-0.1, 0.55, -0.8)):
    """La paume à `point`, les doigts selon `doigts`, le pouce en dedans et en haut."""
    s = 1 if cote == 'g' else -1
    d = unite(np.array(doigts, float) * (1, s, 1))
    plier(R, Q, cote, np.asarray(point, float) - d * 0.09, rot_main(cote, d, (0.10, -s, 0.35)), np.array(coude, float) * (1, s, 1))


def agripper(roulis, tete):
    """Il attrape sa proie des deux mains, la tire à lui et mord."""
    def pose(R, t):
        penche, plus_bas = cles(t, [(0.00, (12, 4)), (0.22, (24, -6)), (0.50, (36, 10)), (0.62, (40, 16)), (0.85, (18, 2))])
        tronc_penche(R, penche, 7 * math.sin(2 * math.pi * t), plus_bas)
        R[RANG['tete']] = rot('X', tete[0] * 0.6 + roulis) @ R[RANG['tete']]
        return np.array((-0.10 + 0.004 * penche, 0.0, -0.075 - 0.0010 * penche))

    def tenue(R, Q, t):
        pieds(R, Q, (0.20, 0.03, 0), (-0.24, -0.04, 0), (6, -24))
        for c, s, u in (('g', 1, t), ('d', -1, (t + 0.06) % 1.0)):
            tire = float(cles(u, [(0.00, 0.0), (0.18, 0.05), (0.52, 1.0), (0.64, 0.95), (0.88, 0.15)]))
            main_de(R, Q, c, (0.74 - 0.27 * tire, s * (0.17 - 0.05 * tire), 1.40 - 0.10 * tire), (0.88, -0.30, -0.30 - 0.25 * tire))
    return Mouvement(None, 16, True, tenue, None, pose, 11.0)


def griffer(roulis, tete):
    """Contre un mur, il griffe et cherche à monter : une main après l'autre, un genou après l'autre."""
    def pose(R, t):
        s = math.sin(2 * math.pi * t)
        tronc_penche(R, 9, 9 * s, -30)
        R[RANG['tete']] = rot('X', tete[0] * 0.5 - 4 * s) @ R[RANG['tete']]
        return np.array((0.02, 0.02 * s, -0.045))

    def tenue(R, Q, t):
        monte = [max(0.0, math.sin(2 * math.pi * (t + d))) for d in (0.0, 0.5)]
        pieds(R, Q, *[(0.03 + 0.20 * m, 0.0, 0.34 * m) for m in monte], (4, -4))
        for c, s, u in (('g', 1, (t + 0.55) % 1.0), ('d', -1, (t + 0.05) % 1.0)):
            x, z = cles(u, [(0.00, (0.43, 1.86)), (0.45, (0.43, 1.30)), (0.62, (0.34, 1.42)), (0.88, (0.38, 1.88))])
            main_de(R, Q, c, (x, s * 0.19, z), (0.40, -0.10, 0.90), (-0.45, 0.80, -0.35))
    return Mouvement(None, 16, True, tenue, None, pose, 12.0)


def affole(tours):
    """En feu : les bras battent l'air au-dessus des épaules, `tours` fois par cycle."""
    def f(R, Q, t):
        for s, nom in ((1, 'g'), (-1, 'd')):
            a = 2 * math.pi * tours * t + (0.0 if s > 0 else 2.2)
            d = unite(np.array((0.40 + 0.45 * math.sin(a), s * (0.55 + 0.30 * math.cos(a)), 0.35 + 0.50 * math.cos(a + 0.7))))
            main_de(R, Q, nom, Q[RANG['bras' + nom]] + d * 0.56, (d[0], s * d[1], d[2] + 0.3), (-0.5, 0.6, -0.6))
    return f


def en_flammes():
    """La démarche d'un zombie qui brûle : il se débat, le buste jeté d'un côté puis de l'autre."""
    m = demarche(7, (12, 0, 0))
    for mv, tours, penche in ((m[0], 1, 8), (m[1], 2, 10), (m[2], 2, 6)):
        mv.tenue, mv.avant = affole(tours), voute(penche, -4, (-10, -16, 12))
    return m


def demarche(roulis=5, tete=(14, 6, 0)):
    """Attente, marche, course, coup, mort, agripper, griffer un mur : l'ordre que lit le client. L'épaule qui tombe dit
    quelle jambe traîne, et de quel côté il s'abat."""
    k = 1 if roulis > 0 else -1
    pend, tend = (10, 16, 0.14), (58, 24, 0.12)
    bras = lambda a, b, *v: ballants(*((a, b) if k > 0 else (b, a)), *v)
    return [Mouvement(allures.vaciller(k), 10, True, bras((26, 34, 0.16), pend, 3), voute(5, roulis, tete)),
            Mouvement(allures.errer(k), 20, True, bras(tend, pend, 6), voute(4, roulis * 0.6, tete)),
            Mouvement(allures.poursuivre(k), 16, True, bras((84, 16, 0.10), (62, 34, 0.16), 15), voute(2, roulis * 0.6, (tete[0] * 0.5, -4, 0))),
            Mouvement(allures.frapper(), 12, True, None, voute(3, 0, (6, 0, 0))), Mouvement(allures.s_abattre(k), 14, False),
            agripper(roulis, tete), griffer(roulis, tete)]


def corps_mort(c, haut, bas, peau, chaussure='2c2622', femme=False, courtes=False, manches=None, cheveux_=None, longs=0.0, chignon=False, k=1.0):
    """Corps commun d'un zombie : tronc, bras, jambes, tête ; `manches` : tissu des bras s'il diffère du haut."""
    tronc(c, haut, femme=femme, bas=bas, plis=0.06)
    m = manches or haut
    e = 0.90 if femme else 1.0

    def bras_(c):
        if courtes:
            manche(c, peau, 0.80 * e, plis=0.03)
            manche(c, m, 1.10 * e, 0.375, plis=0.10)
        else:
            manche(c, m, e, plis=0.12)
        main_molle(c, peau)
    c.paire(bras_)

    def jambe_(c):
        jambe(c, bas, 0.94 if femme else 1.0, blouse=False, plis=0.09)
        botte(c, souille(uni(chaussure, 0.1), 5), uni('1a1816', 0.1), 0.13)
    c.paire(jambe_)
    visage(c, peau)
    if cheveux_:
        cheveux(c, cheveux_, longs=longs, chignon=chignon, volume=1.05)
        meches(c, cheveux_, graine=len(c.pieces))


def visage(c, peau):
    """Tête émaciée : orbites creuses, yeux laiteux, bouche ouverte et mâchoire en sang."""
    r = [TETE[k] for k in (0, 1, 2, 4, 5, 6, 8, 9, 10)]
    A = anneaux('z', [(x, 0, z) for z, x, _, _ in r], [(a, b * 0.96) for _, _, a, b in r], 12)
    A[3, 0, 0] += 0.020
    A[4, 0, 0] += 0.010
    A[4, [1, 11], 0] -= 0.012                   # orbites
    A[2, [1, 2, 10, 11]] *= (0.93, 0.93, 1)     # joues creuses
    c.ajouter(*tube(A), peau, poids_tronc, 70)
    A = anneaux('z', [(-0.010, 0, 1.490), (0.0, 0, 1.590)], [(0.058, 0.056), (0.054, 0.052)], 7)
    c.ajouter(*tube(A, (False, False)), peau, poids_tronc, 80)
    for s in (1, -1):
        for x, a, b, t in ((0.088, 0.014, 0.0095, '33261f'), (0.0905, 0.0062, 0.0052, 'a8a586')):           # orbite, œil
            A = anneaux('x', [(-0.020, 0, 0), (0, 0, 0)], [(a, b), (a, b)], 6)
            c.ajouter(*tube(A @ rot('Z', s * 18).T + (x, s * 0.034, 1.684), (False, True)), uni(t, 0), 'tete')
    for x, a, b, t in ((0.0975, 0.026, 0.017, SANG), (0.1015, 0.019, 0.011, '120505')):          # lèvres, gueule
        c.ajouter(*tube(anneaux('x', [(0.070, 0, 1.606), (x, 0, 1.606)], [(a, b), (a, b)], 8), (False, True)), uni(t, 0.1), 'tete')
    c.ajouter(*pave((0.1015, 0, 1.6135), (0.004, 0.024, 0.004)), uni('8f8668', 0), 'tete')


def foule(faire, *a, **k):
    """Rend (corps de près, corps de loin, mouvements) d'une variante."""
    c, loin = Corps(), Corps()
    with leger():
        mv = faire(c, *a, **k)
    loin.pieces = list(c.pieces)
    loin.alleger(LOIN, 0.006)
    return c, loin, mv


def ville(c):
    """Tenue de ville : sweat déchiré, jean."""
    p = chair('8b957a', 1)
    haut = dechire(souille(uni('6f7680', 0.15), 1), p, 1, 0.76)
    corps_mort(c, haut, souille(uni('34415a', 0.2), 2), p, cheveux_='2e2821')
    return demarche(6)


def ouvrier_mort(c):
    """Tenue de travail : gilet orange à bandes, chemise."""
    p = chair('8f9a8a', 3)
    chemise = souille(uni('5a6470', 0.15), 3)
    corps_mort(c, chemise, souille(uni('3f4650', 0.2), 4), p, '4a3420', cheveux_='23201c')
    veste(c, souille(uni('b4531c', 0.1), 6, 0.70), 0.920, 1.465, 1.08, ouverte=chemise)
    bandes(c, (1.000, 1.180), 'a8a858', k=1.105)
    return demarche(-5, (-14, 4, 0))


def paysan(c):
    """Tenue de campagne : chemise à carreaux, salopette."""
    p = chair('97936f', 5, 0.70)

    def carreaux(P, N):
        u = np.where(np.abs(P[:, 1]) > 0.20, P[:, 1], P[:, 2])
        a, b = np.sin(u * 2 * np.pi / 0.09) > 0, np.sin(np.where(np.abs(P[:, 1]) > 0.20, P[:, 0], P[:, 1]) * 2 * np.pi / 0.09) > 0
        return np.where(a[:, None], lin('7a2f28'), lin('a08c78')) * np.where(b, 1.0, 0.62)[:, None]
    chemise, toile = souille(carreaux, 7), souille(uni('3a4a63', 0.2), 8)
    corps_mort(c, lambda P, N: np.where(((P[:, 2] < 1.12) | (P[:, 0] > 0.05) & (P[:, 2] < 1.36) & (np.abs(P[:, 1]) < 0.13))[:, None], toile(P, N), chemise(P, N)), toile, p, '3d3226', manches=chemise, courtes=True, cheveux_='6a6256')
    for s in (1, -1):
        q = [(0.128, s * 0.095, 1.350), (0.090, s * 0.100, 1.470), (0.0, s * 0.100, 1.505), (-0.090, s * 0.080, 1.460), (-0.130, s * 0.040, 1.300), (-0.120, s * 0.02, 1.12)]
        c.ajouter(*bande(q, [(1, 0, 0.2), (0.7, 0, 0.7), (0, 0, 1), (-0.7, 0, 0.7), (-1, 0, 0), (-1, 0, 0)], 0.045, 0.006), toile, poids_tronc)
    return demarche(4, (10, 10, 12))


def randonneur(c):
    """Tenue de randonnée : veste, sac à dos resté sur les épaules."""
    p = chair('7f8a78', 7)
    veste_ = dechire(souille(uni('4a6048', 0.15), 9), souille(uni('8a8578', 0.1), 10), 9, 0.74)
    corps_mort(c, veste_, souille(uni('5a513c', 0.2), 11), p, '57492f', cheveux_='3a2a1c')
    veste(c, veste_, 0.880, 1.470, 1.08, col=veste_)
    toile = souille(uni('7a3a24', 0.12), 12)
    c.ajouter(*pave((-0.222, 0, 1.285), (0.150, 0.290, 0.420), rot('Y', 3), 0.035), toile, 'poitrine')
    c.ajouter(*pave((-0.312, 0, 1.230), (0.050, 0.210, 0.190), None, 0.014), toile, 'poitrine')
    c.ajouter(*fil([(-0.225, -0.165, 1.030), (-0.225, 0.165, 1.030)], 0.050, 7), souille(uni('5b5a42', 0.12), 13), 'torse')
    for s in (1, -1):
        q = [(0.130, s * 0.100, 1.300), (0.090, s * 0.108, 1.470), (0.0, s * 0.112, 1.512), (-0.120, s * 0.095, 1.470)]
        c.ajouter(*bande(q, [(1, 0, 0.2), (0.7, 0, 0.7), (0, 0, 1), (-0.7, 0, 0.7)], 0.045, 0.010), toile, 'poitrine')
    return demarche(-4, (-10, 12, -8))


def femme_robe(c):
    """Femme en robe et gilet, cheveux longs défaits."""
    p = chair('949a84', 11, 0.70)
    robe, gilet_ = souille(uni('6a4a62', 0.15), 13, 0.64), souille(uni('8d8678', 0.12), 14)
    corps_mort(c, robe, p, p, '2a2224', femme=True, manches=gilet_, cheveux_='4a3a2a', longs=0.30)
    veste(c, robe, 0.560, 1.10, 1.10, femme=True, plis=0.10)
    veste(c, dechire(gilet_, robe, 13, 0.72), 0.930, 1.470, 1.08, femme=True, ouverte=robe)
    return demarche(5, (16, 8, 0))


def femme_bureau(c):
    """Femme en tenue de bureau : chemisier, pantalon, chignon défait."""
    p = chair('8f8d78', 15)
    chemisier = dechire(souille(uni('a8a59a', 0.1), 15, 0.62), p, 15, 0.75)
    corps_mort(c, chemisier, souille(uni('2c2c34', 0.2), 16), p, '1c1a1a', femme=True, cheveux_='5a4a30', chignon=True)
    veste(c, chemisier, 0.880, 1.468, 1.05, femme=True)
    return demarche(-6, (-16, 6, 10))


def en_feu(c):
    """Zombie calciné : chair et vêtements noirs, fentes incandescentes."""
    def braise(P, N):
        t = lin('1d1815') * (0.6 + 0.8 * bruit(P, 0.05, 1))[:, None]
        t = np.where((bruit(P, 0.10, 2) > 0.62)[:, None], lin('4a2018') * (0.7 + 0.6 * bruit(P, 0.04, 5))[:, None], t)
        f = np.clip(1 - np.abs(bruit(P, 0.085, 3) - 0.5) / 0.055, 0, 1)[:, None]
        g = np.clip(f * (0.5 + 1.1 * bruit(P, 0.2, 4))[:, None], 0, 1)
        return t * (1 - g) + np.array((1.0, 0.30, 0.03)) * g
    corps_mort(c, braise, braise, braise, femme=False)
    veste(c, braise, 0.900, 1.470, 1.06, plis=0.12)
    c.pieces = [Piece(p.P, p.F, braise, p.poids, p.angle) for p in c.pieces]
    return en_flammes()

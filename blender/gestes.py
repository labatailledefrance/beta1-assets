# Gestes des personnages, animés par le projet (E-01) : importé par personnages.py. Aucune animation source : chaque
# image se calcule, les os depuis le repos, puis les bras et les jambes par cinématique inverse.
#
# Dans l'ordre que lit le client, après les postures à bord : bâtir à la pelle, travailler à genoux, tirer un genou à
# terre, descendre sous voile, blessé étendu, tenir la lance à incendie, recharger un genou à terre, tirer couché, porter un
# corps en marche, puis à l'arrêt, tirer à l'épaule, planter un piquet à la masse, passer la bande d'une mitrailleuse,
# observer aux jumelles.
from tenues import *

HANCHE = JOINT['cuisseg'][2]


def cles(t, points):
    """Valeur à l'instant t d'un cycle qui passe par `points` [(instant, valeur)], lissée d'un point au suivant."""
    k = max(i for i, (d, _) in enumerate(points) if d <= t)
    (a, va), (b, vb) = points[k], points[(k + 1) % len(points)]
    x = (t - a) / ((b - a) % 1.0)
    x = x * x * (3 - 2 * x)
    return np.asarray(va, float) * (1 - x) + np.asarray(vb, float) * x


def saisir(R, Q, cote, point, pouce, coude):
    """Main fermée autour d'un manche qui passe en `point`, le pouce le long de `pouce`."""
    s = 1 if cote == 'g' else -1
    p = unite(pouce)
    v = np.asarray(point, float) - Q[RANG['bras' + cote]]
    Rm = rot_main(cote, v - p * np.dot(v, p), p)
    return plier(R, Q, cote, point - Rm @ (PRISE * (1, s, 1)), Rm, np.array(coude, float))


def dos(corps_):
    """Jusqu'où va ce qu'il porte dans le dos (x, au repos), hors ce qui n'en dépasse que d'un brin."""
    P = [p.P[(p.P[:, 2] > 1.0) & (p.P[:, 2] < 1.5) & (np.abs(p.P[:, 1]) < 0.16)] for p in corps_.pieces if not p.W[0, len(OS):].any()]
    return float(np.percentile(np.concatenate(P)[:, 0], 1.5))


def en_bandouliere(corps_):
    """L'arme à plat en travers du dos, par-dessus ce qui s'y trouve, canon en haut à gauche."""
    return pendre('arme', (dos(corps_) - 0.030, -0.045, 1.150), (0.0, 0.50, 0.86), (0, -0.86, 0.50))


def tronc_penche(R, penche, lacet=0, tete=0):
    """Dos rond : le buste se penche davantage du bassin aux épaules ; la tête regarde `tete` degrés plus bas."""
    for n, k in (('bassin', 0.35), ('ventre', 0.6), ('torse', 0.85), ('poitrine', 1.0), ('claviculeg', 1.0), ('claviculed', 1.0)):
        R[RANG[n]] = rot('Z', lacet * k) @ rot('Y', penche * k)
    R[RANG['cou']] = rot('Z', lacet * 0.6) @ rot('Y', penche * 0.6 + tete * 0.5)
    R[RANG['tete']] = rot('Z', lacet * 0.5) @ rot('Y', penche * 0.4 + tete)


def pieds(R, Q, gauche, droit, tourne=(8, -14)):
    """Pieds à plat, écartés du repos de `gauche` et `droit`, jambes pliées en conséquence."""
    for c, d, a in (('g', gauche, tourne[0]), ('d', droit, tourne[1])):
        for n in ('cuisse', 'tibia', 'pied'):
            R[RANG[n + c]] = rot('Z', a)
        appuyer(R, Q, c, np.array(d, float))


def a_genou(R, Q):
    """Genou droit au sol, orteils repliés ; pied gauche à plat devant."""
    ic, it, ip = (RANG[n + 'd'] for n in ('cuisse', 'tibia', 'pied'))
    R[ic], R[it], R[ip] = rot('Z', -12) @ rot('Y', 6), rot('Z', -6) @ rot('Y', 84), rot('Z', -6) @ rot('Y', 62)
    Q[it] = Q[ic] + R[ic] @ (JOINT['tibiad'] - JOINT['cuissed'])
    Q[ip] = Q[it] + R[it] @ (JOINT['piedd'] - JOINT['tibiad'])
    for n in ('cuisse', 'tibia', 'pied'):
        R[RANG[n + 'g']] = rot('Z', 10)
    appuyer(R, Q, 'g', np.array((0.40, 0.045, 0.0)))


BAISSE = 0.50 - HANCHE              # du bassin quand un genou est à terre

# ---------------------------------------------------------------------------
# Outils des gestes, sur l'os « travail ».

PELLE = 1.02                        # de la poignée au bout du manche


def pelle(c):
    """Pelle ronde : manche de frêne, douille, fer bombé. Origine à la poignée, fer vers +X, son creux vers +Z."""
    a = Arme(c, 'travail')
    a.cyl((-0.06, 0, 0), (PELLE, 0, 0), 0.0165, BOIS, 7)
    a.fil([(PELLE - 0.10, 0, 0.0), (PELLE + 0.02, 0, 0.002), (PELLE + 0.07, 0, -0.012)], (0.021, 0.022, 0.012), ACIER, 7)
    # Le fer : une plaque courbe, la pointe arrondie.
    x = np.array((0.0, 0.03, 0.10, 0.18, 0.24, 0.275)) + PELLE + 0.03
    l = np.array((0.085, 0.108, 0.112, 0.098, 0.058, 0.014))
    v = np.linspace(-1, 1, 5)
    g = np.array([[(a_, b * k, -0.030 + 0.034 * k * k + 0.10 * (a_ - x[2]) ** 2) for k in v] for a_, b in zip(x, l)])
    a.pose(tube(np.concatenate((g, g[:, ::-1] - (0, 0, 0.006)), 1)), uni('6f7376', 0.25), 50)


def lance(c):
    """Lance à incendie : robinet, poignée, diffuseur, et le départ de son tuyau. Origine à la poignée, jet vers +X."""
    a = Arme(c, 'travail')
    a.cyl((-0.06, 0, 0.055), (0.16, 0, 0.055), 0.026, 'gris', 9)
    a.fil([(0.15, 0, 0.055), (0.17, 0, 0.055), (0.27, 0, 0.055), (0.30, 0, 0.055)], (0.028, 0.040, 0.044, 0.036), NOIR, 10)
    poignee(a, 0.02, 0.030)
    a.fil([(0.02, 0, 0.080), (0.00, 0, 0.115), (-0.05, 0, 0.125)], 0.008, 'rouge', 5)
    a.fil([(-0.05, 0, 0.055), (-0.20, -0.01, 0.040), (-0.42, -0.05, -0.10), (-0.62, -0.09, -0.42), (-0.80, -0.10, -0.82), (-1.05, -0.08, -1.02), (-1.45, 0.02, -1.03)],
          0.026, uni('b9a06a', 0.15), 8)


PIQUET = np.array((1.105, -0.015, 0.880))       # la tête du piquet qu'il plante, là où retombe la masse


def masse(c):
    """Masse, de la main qui la tient au bout de son manche (origine) à sa tête, vers +X ; et le piquet, planté."""
    a = Arme(c, 'masse')
    a.cyl((-0.07, 0, 0), (0.80, 0, 0), 0.0165, BOIS, 6)
    a.pose(pave((0.775, 0, 0), (0.075, 0.075, 0.190), None, 0.012), ACIER)
    x, y, z = PIQUET
    for d in ((0.016, 0), (0, 0.016)):              # une cornière
        c.ajouter(*pave((x + d[0] / 2, y + d[1] / 2, z / 2 - 0.05), (0.007 + d[0], 0.007 + d[1], z + 0.10)), uni('5a4a3c', 0.3), 'piquet')


def jumelles(c):
    """Jumelles : origine entre les oculaires, objectifs vers +X."""
    a = Arme(c, 'jumelles')
    for s in (1, -1):
        a.fil([(-0.004, s * 0.033, 0), (0.030, s * 0.035, 0), (0.050, s * 0.046, 0), (0.135, s * 0.050, 0), (0.150, s * 0.050, 0)], (0.017, 0.019, 0.027, 0.031, 0.028), NOIR, 8)
    a.pave(0.045, 0.110, 0.030, -0.014, 0.016, NOIR, 0.004)


# La bande que passe le second d'une mitrailleuse : de la boîte, à sa droite, à ses mains, puis au sol, vers l'arme.
BANDE = [(0.66, -0.300, 0.150), (0.70, -0.240, 0.235), (0.76, -0.130, 0.215), (0.82, -0.045, 0.190), (0.88, 0.040, 0.195), (0.96, 0.110, 0.160),
         (1.06, 0.120, 0.060), (1.18, 0.085, 0.022), (1.34, 0.030, 0.022), (1.50, 0.020, 0.022)]
MAINS = ((0.905, 0.065, 0.195), (0.770, -0.110, 0.212))        # la gauche et la droite, sur elle


def bande_et_boite(c):
    """Boîte à munitions ouverte et sa bande, à leur place au sol : l'os ne bouge que d'un rien."""
    a = Arme(c, 'bande')
    a.pave(0.52, 0.78, (-0.39, -0.23), 0.0, 0.165, VERT, 0.006)
    a.pave(0.515, 0.785, (-0.40, -0.392), 0.02, 0.19, VERT)
    q = np.array(BANDE)
    travers = np.cross(np.gradient(q, axis=0), (0, 0, 1.0))
    travers = np.array([unite(v) for v in travers])
    dessus = np.cross(travers, np.gradient(q, axis=0))
    c.ajouter(*bande(q, [unite(v) for v in dessus], 0.062, 0.010), SORTES['laiton'], 'bande')
    c.ajouter(*bande(q + 0.007 * np.array([unite(v) for v in dessus]), [unite(v) for v in dessus], 0.018, 0.006), SORTES[ACIER], 'bande')


# ---------------------------------------------------------------------------
# Gestes.

# La pelletée : poignée, bout visé du fer, creux du fer, place de la main gauche sur le manche, qui y glisse (m) ; pieds
# fixes, le dos se plie et se tourne.
PELLETEE = [
    (0.00, ((0.25, -0.14, 1.00), (0.86, 0.14, 0.10), (0.35, 0, 0.94), 0.34)),       # au-dessus du tas
    (0.22, ((0.36, -0.10, 0.93), (0.88, 0.13, -0.10), (0.45, 0, 0.90), 0.32)),      # le fer s'enfonce
    (0.34, ((0.34, -0.09, 0.87), (1.00, 0.16, 0.04), (0.0, 0, 1.0), 0.29)),         # il fait levier
    (0.52, ((0.12, -0.13, 0.92), (0.95, 0.26, 0.64), (0.0, 0.1, 1.0), 0.36)),       # il porte
    (0.68, ((0.16, -0.10, 0.98), (0.55, 1.05, 0.92), (0.10, 0.75, 0.55), 0.46)),    # il jette à gauche
    (0.80, ((0.15, -0.11, 1.00), (0.66, 0.80, 0.68), (0.10, 0.55, 0.80), 0.44)),
]
DOS = [(0.00, (44, -16, 6)), (0.22, (56, -20, 2)), (0.34, (58, -18, 0)), (0.52, (38, -4, 6)), (0.68, (20, 34, -4)), (0.80, (26, 20, 0))]


def a_la_pelle(corps_):
    arme = en_bandouliere(corps_)

    def pose(R, t):
        penche, lacet, tete = cles(t, DOS)
        tronc_penche(R, penche, lacet, tete)
        return np.array((-0.07 + 0.0018 * (penche - 30), 0.0, -0.085 - 0.0016 * (penche - 20)))

    def tenue(R, Q, t):
        pieds(R, Q, (0.27, 0.05, 0), (-0.20, -0.05, 0), (6, -38))
        o, vers, creux, gauche = (cles(t, [(d, v[i]) for d, v in PELLETEE]) for i in range(4))
        Ra = repere(vers - o, creux)
        Ra = np.stack((Ra[:, 0], np.cross(Ra[:, 1], Ra[:, 0]), Ra[:, 1]), 1)
        R[RANG['travail']], Q[RANG['travail']] = Ra, o
        d = Ra[:, 0]
        saisir(R, Q, 'd', o, d, (-0.55, -0.55, 0.10))
        ECARTS.append(saisir(R, Q, 'g', o + d * gauche, d, (-0.10, 0.70, -0.30)))
        arme(R, Q, t)
    return Mouvement(None, 18, True, tenue, None, False, None, pose, 11.0)


def travail_a_genoux(corps_):
    """Les deux mains à l'ouvrage devant lui, l'une après l'autre : soigner, réparer, emballer, ramasser."""
    arme = en_bandouliere(corps_)

    def pose(R, t):
        s = math.sin(2 * math.pi * t)
        tronc_penche(R, 33 + 3 * s, 4 * s, 18)
        return np.array((-0.02, 0.0, BAISSE))

    def tenue(R, Q, t):
        a_genou(R, Q)
        for c, s, u in (('g', 1, t), ('d', -1, t + 0.5)):
            k = 2 * math.pi * u
            p = np.array((0.53 + 0.055 * math.cos(k), s * (0.10 + 0.02 * math.sin(k)), 0.22 + 0.05 * max(0.0, math.sin(k))))
            Rm = rot_main(c, np.array((0.80, -s * 0.25, -0.55)), np.array((0.30, -s * 0.90, 0.25)))
            plier(R, Q, c, p - Rm @ np.array((0, s * 0.09, 0)), Rm, np.array((-0.30, s * 0.80, -0.20)))
        arme(R, Q, t)
    return Mouvement(None, 12, True, tenue, None, False, None, pose, 8.0)


def tir_a_genou(tir):
    """Le tir debout `tir`, un genou à terre."""
    def pose(R, t):
        R[RANG['bassin']] = rot('Z', -14)
        tir.avant(R)
        return np.array((0.0, 0.0, BAISSE))

    def tenue(R, Q, t):
        a_genou(R, Q)
        tir.tenue(R, Q, t)
    return Mouvement(None, 12, True, tenue, None, False, None, pose, 12.0)


# Le rechargement, une fois : ce que l'arme a de basculé, la part de la main gauche hors de sa prise, et où elle va, du
# chargeur (0) à la poche du ventre (1), un rien sous le puits (en m) avant d'y pousser le neuf.
RECHARGE = [
    (0.00, (0.0, 0.0, 0.0, 0.00)),
    (0.14, (0.8, 1.0, 0.0, 0.02)),       # la main au chargeur
    (0.24, (1.0, 1.0, 0.1, 0.13)),       # il tombe
    (0.40, (1.0, 1.0, 1.0, 0.00)),       # à la poche
    (0.50, (1.0, 1.0, 1.0, 0.00)),
    (0.66, (1.0, 1.0, 0.0, 0.12)),       # le neuf sous le puits
    (0.72, (0.9, 1.0, 0.0, 0.01)),       # poussé
    (0.80, (0.7, 1.0, 0.0, 0.01)),
    (0.93, (0.0, 0.0, 0.0, 0.00)),
]
# Le milieu d'un chargeur en place, dans le repère de l'arme.
PUITS = (0.095, 0.0, -0.095)


def recharger(prises):
    """Un genou à terre, l'arme basculée canon en l'air ; la main gauche change le chargeur, les yeux sur le puits."""
    def pose(R, t):
        k = float(cles(t, RECHARGE)[0])
        R[RANG['bassin']] = rot('Z', -10)
        buste(-16, 11, (4, 10 + 20 * k, 6 * k))(R)
        return np.array((0.0, 0.0, BAISSE))

    def tenue(R, Q, t):
        a_genou(R, Q)
        bascule, libre, poche_, dessous = cles(t, RECHARGE)
        Ra = rot('Z', 12 * bascule) @ rot('Y', -34 * bascule) @ rot('X', 24 * bascule)
        o = Q[RANG['brasd']] + np.array((0.055, 0.050, 0.048)) - Ra @ np.array(prises['epaule'])
        placer(R, Q, prises, Ra, o + bascule * np.array((0.03, 0.03, -0.09)))
        i, m = RANG['poitrine'], RANG['maing']
        prise, tourne = Q[m].copy(), R[m].copy()
        puits = Q[RANG['arme']] + Ra @ (np.array(PUITS) - (0, 0, dessous))
        ventre = Q[i] + R[i] @ (np.array((0.235, 0.095, 1.130)) - JOINT['poitrine'])
        saisir(R, Q, 'g', puits * (1 - poche_) + ventre * poche_, Ra[:, 2] * (1 - poche_) + R[i][:, 2] * poche_, (-0.10, 0.75, -0.55))
        a, b = (mathutils.Matrix(x.tolist()).to_quaternion() for x in (tourne, R[m]))
        plier(R, Q, 'g', prise * (1 - libre) + Q[m] * libre, np.array(a.slerp(b, libre).to_matrix()), np.array((-0.10, 0.60, -0.75)))
    return Mouvement(None, 24, True, tenue, None, False, None, pose, 8.0)


def tir_couche(tir):
    """À plat ventre derrière l'arme du tir debout `tir`, sur les coudes, jambes écartées, talons à plat."""
    def pose(R, t):
        for n, a in (('bassin', 88), ('ventre', 84), ('torse', 76), ('poitrine', 68), ('claviculeg', 68), ('claviculed', 68)):
            R[RANG[n]] = rot('Z', -6) @ rot('Y', a)
        R[RANG['cou']], R[RANG['tete']] = rot('Y', 40), rot('Z', -3) @ rot('Y', 10) @ rot('X', 12)
        for c, s in (('g', -1), ('d', 1)):
            R[RANG['cuisse' + c]] = rot('Z', s * 13 - 6) @ rot('Y', 91)
            R[RANG['tibia' + c]] = rot('Z', s * 15 - 6) @ rot('Y', 92)
            # Le pied à plat, sa pointe en dehors, la semelle vers l'arrière.
            pointe = unite(np.array((-0.45, -s, -0.10)))
            haut = unite(np.array((1.0, 0, 0)) - pointe * pointe[0])
            R[RANG['pied' + c]] = np.stack((pointe, np.cross(haut, pointe), haut), 1)
        return np.array((-0.18, 0.04, 0.17 - JOINT['bassin'][2]))
    return Mouvement(None, 12, True, tir.tenue, None, False, None, pose, 12.0)


def a_plat_ventre(source, n, ips, tenue, tete=(0, 10, 0)):
    """La posture du tir couché `source`, les bras placés par `tenue`, la tête tournée de `tete` (roulis, tangage, lacet)."""
    def pose(R, t):
        T = source.pose(R, t)
        R[RANG['cou']], R[RANG['tete']] = rot('Y', 44), rot('Z', tete[2]) @ rot('Y', tete[1]) @ rot('X', tete[0])
        return T

    def poser(R, Q, t):
        tenue(R, Q, t)
        # Le fusil à plat, à portée de la main droite.
        R[RANG['arme']], Q[RANG['arme']] = rot('Z', 6) @ rot('X', 88), np.array((0.30, -0.56, 0.035))
    return Mouvement(None, n, True, poser, None, False, None, pose, ips)


def passer_la_bande(couche):
    """Second d'une mitrailleuse, à plat ventre, tourné vers elle : ses deux mains soulèvent la bande et l'accompagnent."""
    def tenue(R, Q, t):
        leve = 0.012 * math.sin(2 * math.pi * t)
        R[RANG['bande']], Q[RANG['bande']] = np.eye(3), np.array((0.0, 0.0, leve))
        for c, s, p, k in (('g', 1, MAINS[0], 0.0), ('d', -1, MAINS[1], 0.5)):
            # Les mains vont et viennent le long de la bande, l'une après l'autre.
            d = 0.028 * math.sin(2 * math.pi * (t + k))
            Rm = rot_main(c, np.array((0.80, -s * 0.30, 0.10)), np.array((0.15, -s * 0.35, 0.92)))
            plier(R, Q, c, np.array(p) + (d, d, leve - 0.004) - Rm @ np.array((0, s * 0.10, -0.012)), Rm, np.array((-0.20, s * 0.80, -0.55)))
    return a_plat_ventre(couche, 10, 8.0, tenue, (0, 22, -4))


def observer(couche):
    """À plat ventre, sur les coudes, les jumelles aux yeux ; le regard balaie lentement."""
    def tenue(R, Q, t):
        i = RANG['tete']
        R[RANG['jumelles']] = R[i]
        o = Q[RANG['jumelles']] = Q[i] + R[i] @ (np.array((0.118, 0, 1.672)) - JOINT['tete'])
        for c, s in (('g', 1), ('d', -1)):
            Rm = R[i] @ rot_main(c, np.array((0.72, -s * 0.52, 0.45)), np.array((-0.30, -s * 0.30, 0.90)))
            plier(R, Q, c, o + R[i] @ np.array((0.085, s * 0.062, -0.020)) - Rm @ np.array((0.0, s * 0.085, -0.020)), Rm, np.array((-0.10, s * 0.55, -0.85)))

    g = a_plat_ventre(couche, 8, 2.0, tenue)
    pose = g.pose

    def balayer(R, t):
        T = pose(R, t)
        a = 9 * math.sin(2 * math.pi * t)
        R[RANG['cou']], R[RANG['tete']] = rot('Z', 0.5 * a) @ R[RANG['cou']], rot('Z', a) @ rot('Y', 2)
        return T
    g.pose = balayer
    return g


# Le coup de masse : la main droite au bout du manche, le sens du manche ; la gauche glisse de la tête (m) à la droite.
COUP = [
    (0.00, ((0.30, -0.10, 0.96), (0.94, 0.10, 0.02), 0.16)),        # la tête sur le piquet
    (0.16, ((0.26, -0.14, 0.98), (0.80, -0.10, 0.55), 0.34)),       # elle remonte
    (0.34, ((0.18, -0.20, 1.36), (0.25, -0.20, 1.00), 0.52)),       # à la verticale
    (0.50, ((0.10, -0.12, 1.74), (-0.72, 0.02, 0.62), 0.30)),       # au-dessus de la tête, dans son dos
    (0.62, ((0.24, -0.08, 1.66), (0.10, 0.04, 1.00), 0.20)),        # elle part
    (0.74, ((0.34, -0.09, 1.26), (0.90, 0.09, 0.40), 0.16)),
    (0.80, ((0.30, -0.10, 0.96), (0.94, 0.10, 0.02), 0.16)),        # le coup
]
ELAN = [(0.00, 24), (0.16, 20), (0.34, 6), (0.50, -8), (0.62, -2), (0.74, 16), (0.80, 26)]


def a_la_masse(corps_):
    """Debout devant son piquet, il lève la masse au-dessus de sa tête et l'abat."""
    arme = en_bandouliere(corps_)

    def pose(R, t):
        penche = float(cles(t, ELAN))
        tronc_penche(R, penche, 0, 10 - 0.3 * penche)
        return np.array((-0.02 - 0.0012 * penche, 0.0, -0.045 - 0.0016 * max(penche, 0)))

    def tenue(R, Q, t):
        pieds(R, Q, (0.12, 0.07, 0), (-0.14, -0.06, 0), (10, -26))
        o, sens, gauche = (cles(t, [(d, v[i]) for d, v in COUP]) for i in range(3))
        d = unite(sens)
        cote = unite(np.cross((0, 0, 1.0), (1.0, 0, 0)))
        haut = unite(np.cross(d, cote))
        R[RANG['masse']], Q[RANG['masse']] = np.stack((d, np.cross(haut, d), haut), 1), o
        R[RANG['piquet']], Q[RANG['piquet']] = np.eye(3), np.zeros(3)
        saisir(R, Q, 'd', o, d, (-0.30, -0.80, -0.30))
        ECARTS.append(saisir(R, Q, 'g', o + d * float(gauche), d, (-0.20, 0.85, -0.30)))
        arme(R, Q, t)
    return Mouvement(None, 16, True, tenue, None, False, None, pose, 12.0)


def sous_voile():
    """Mains aux élévateurs, jambes serrées et fléchies ; l'arme le long du côté droit."""
    arme = pendre('arme', (0.030, -0.225, 1.090), (0.10, 0.03, -0.99), (1, 0, 0))

    def pose(R, t):
        s = math.sin(2 * math.pi * t)
        tronc_penche(R, 4 + 1.5 * s, 0, 14)
        for c, a in (('g', 2), ('d', -2)):
            R[RANG['cuisse' + c]] = rot('Z', a) @ rot('Y', -24 - 3 * s)
            R[RANG['tibia' + c]] = rot('Z', a) @ rot('Y', 20 + 5 * s)
            R[RANG['pied' + c]] = rot('Z', a) @ rot('Y', 24)
        return np.zeros(3)

    def tenue(R, Q, t):
        for c, s in (('g', 1), ('d', -1)):
            saisir(R, Q, c, np.array((0.03, s * 0.225, 1.94)), (0, 0, 1), (0.10, s * 0.95, 0.0))
        arme(R, Q, t)
    return Mouvement(None, 8, True, tenue, None, False, None, pose, 3.0)


def etendu(corps_):
    """Blessé grave, sur le dos ou adossé à son sac : une main sur le ventre, un genou relevé, il respire."""
    leve = math.degrees(math.asin(min(0.75, max(0.0, (-dos(corps_) - 0.16) / 0.42))))

    def pose(R, t):
        s = math.sin(2 * math.pi * t)
        for n, k in (('bassin', 0.25), ('ventre', 0.7), ('torse', 1.0), ('poitrine', 1.0), ('claviculeg', 1.0), ('claviculed', 1.0)):
            R[RANG[n]] = rot('Y', -88 + leve * k + 1.4 * s * k)
        R[RANG['cou']], R[RANG['tete']] = rot('Y', -76 + leve), rot('X', 16) @ rot('Y', -66 + leve)
        for c, cuisse, tibia, pied, a in (('g', -90, -88, -76, 12), ('d', -132, -34, -6, -7)):
            R[RANG['cuisse' + c]], R[RANG['tibia' + c]] = rot('Z', a) @ rot('Y', cuisse), rot('Z', a) @ rot('Y', tibia)
            R[RANG['pied' + c]] = rot('Z', a * 2) @ rot('Y', pied)
        return np.array((0.0, 0.0, 0.14 - JOINT['bassin'][2]))

    def tenue(R, Q, t):
        ip = RANG['poitrine']
        ventre = Q[ip] + R[ip] @ np.array((0.215, 0.02, -0.21))
        Rm = rot_main('g', R[ip] @ np.array((-0.10, -0.95, -0.25)), R[ip] @ np.array((0.15, -0.20, 0.95)))
        plier(R, Q, 'g', ventre - Rm @ np.array((0, 0.07, 0)), Rm, np.array((0.10, 0.90, -0.10)))
        S = Q[RANG['brasd']]
        Rm = rot_main('d', (0.90, -0.40, 0.0), (0.35, 0.90, 0.10))
        plier(R, Q, 'd', np.array((S[0] + 0.38, S[1] - 0.24, 0.055)), Rm, np.array((-0.20, -0.95, 0.0)))
        R[RANG['arme']], Q[RANG['arme']] = rot('Z', 12) @ rot('X', 88), np.array((0.02, -0.62, 0.035))
    return Mouvement(None, 10, True, tenue, None, False, None, pose, 3.5)


def a_la_lance():
    """Pompier au jet : bien campé, penché contre le recul, les deux mains sur la lance."""
    def pose(R, t):
        tronc_penche(R, 13 + 0.8 * math.sin(2 * math.pi * t), -10, 0)
        return np.array((0.03, 0.0, -0.075))

    def tenue(R, Q, t):
        pieds(R, Q, (0.26, 0.05, 0), (-0.26, -0.05, 0), (8, -42))
        u = 2 * math.pi * t
        Ra = rot('Z', 1.2 * math.sin(u)) @ rot('Y', -9 + 1.0 * math.cos(2 * u))
        o = np.array((0.250, -0.115, 1.080)) + (0.006 * math.sin(3 * u), 0, 0.004 * math.cos(2 * u))
        placer(R, Q, dict(gauche=(0.215, 0, 0.048), dessous=True), Ra, o, 'travail')
    return Mouvement(None, 8, True, tenue, None, False, None, pose, 8.0)


# Un corps dans sa housse, plié sur l'épaule droite : le milieu de la housse des pieds, devant, à la tête, derrière (x, y, z),
# sa demi-largeur et sa demi-épaisseur ; dans le repère du buste au repos.
CHARGE = [
    ((0.250, -0.150, 0.690), 0.055, 0.030), ((0.262, -0.150, 0.715), 0.095, 0.080), ((0.275, -0.150, 0.800), 0.100, 0.070),
    ((0.285, -0.152, 1.000), 0.105, 0.066), ((0.285, -0.158, 1.180), 0.115, 0.074), ((0.262, -0.170, 1.350), 0.130, 0.084),
    ((0.190, -0.190, 1.500), 0.145, 0.092), ((0.075, -0.205, 1.592), 0.158, 0.096), ((-0.060, -0.210, 1.605), 0.165, 0.096),
    ((-0.185, -0.205, 1.530), 0.170, 0.100), ((-0.270, -0.195, 1.390), 0.180, 0.108), ((-0.305, -0.185, 1.220), 0.200, 0.115),
    ((-0.310, -0.178, 1.060), 0.205, 0.108), ((-0.305, -0.174, 0.945), 0.165, 0.090), ((-0.300, -0.172, 0.860), 0.105, 0.088),
    ((-0.292, -0.172, 0.770), 0.098, 0.086), ((-0.280, -0.172, 0.722), 0.060, 0.040),
]


def depouille(c):
    """La housse de `CHARGE`, sur l'os « outil » : toile enduite, plis, fermeture, sangles."""
    m, b, e = (np.array([v[i] for v in CHARGE], float) for i in range(3))
    d = np.gradient(m, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    dehors = np.cross(np.array((0, 1.0, 0)), d)             # du côté opposé au porteur
    travers = np.cross(d, dehors)
    k = np.arange(12) * 2 * math.pi / 12
    A = m[:, None] + travers[:, None] * (b[:, None] * np.cos(k))[..., None] + dehors[:, None] * (e[:, None] * np.sin(k))[..., None]
    toile = uni('43483b', 0.22)
    c.ajouter(*tube(froisser(A, 0.10, 0.09, 31)), toile, 'outil', 60)
    c.ajouter(*bande(m[1:-1] + dehors[1:-1] * (e[1:-1] + 0.002)[:, None], dehors[1:-1], 0.016, 0.005), uni('1b1c1a', 0), 'outil')
    for i in (3, 6, 11):
        t = np.linspace(-0.35, math.pi + 0.35, 9)
        q = m[i] + travers[i] * ((b[i] + 0.004) * np.cos(t))[:, None] + dehors[i] * ((e[i] + 0.006) * np.sin(t))[:, None]
        c.ajouter(*bande(q, q - m[i], 0.032, 0.006), uni('2b2a22', 0.1), 'outil')


def porter(source, n):
    """Un corps sur l'épaule droite : le bras droit le tient devant, le gauche balance, le buste fait contrepoids."""
    def avant(R):
        for os_, k in (('ventre', 0.4), ('torse', 0.7), ('poitrine', 1.0), ('claviculeg', 1.0), ('claviculed', 1.0)):
            R[RANG[os_]] = rot('X', -6 * k) @ rot('Y', 10 * k)
        R[RANG['cou']] = rot('X', -12) @ rot('Y', 14)
        R[RANG['tete']] = rot('Z', 8) @ rot('X', -13) @ rot('Y', 6)

    def tenue(R, Q, t):
        ip = RANG['poitrine']
        poser = lambda p: Q[ip] + R[ip] @ (np.array(p, float) - JOINT['poitrine'])
        # Il pèse : il suit le buste, et s'affaisse à chaque pas.
        R[RANG['outil']] = R[ip] @ rot('X', 1.5 * math.sin(2 * math.pi * t))
        Q[RANG['outil']] = poser((0, 0, 0)) - (0, 0, 0.008 * abs(math.sin(2 * math.pi * t)))
        Rm = R[ip] @ rot_main('d', np.array((-0.25, 0.95, -0.10)), np.array((0.10, 0.10, 0.98)))
        plier(R, Q, 'd', poser((0.375, -0.215, 1.130)), Rm, np.array((0.15, -0.95, -0.25)))
    return Mouvement(source, n, True, tenue, avant)


def a_l_epaule(corps_):
    """Lance-roquettes sur l'épaule droite (os « outil »), un genou à terre ; le fusil dans le dos."""
    arme = en_bandouliere(corps_)

    def pose(R, t):
        tronc_penche(R, 7 + 0.6 * math.sin(2 * math.pi * t), -14, -4)
        R[RANG['tete']] = rot('X', 8) @ rot('Y', 4)
        return np.array((0.0, 0.0, BAISSE))

    def tenue(R, Q, t):
        a_genou(R, Q)
        Ra = rot('Y', 0.5 * math.cos(2 * math.pi * t))
        o = Q[RANG['brasd']] + np.array((0.120, 0.020, 0.120))
        R[RANG['outil']], Q[RANG['outil']] = Ra, o
        saisir(R, Q, 'd', o + Ra @ np.array((0.065, 0, -0.105)), Ra[:, 2], (-0.20, -0.75, -0.60))
        ECARTS.append(saisir(R, Q, 'g', o + Ra @ np.array((0.290, 0.010, -0.070)), Ra[:, 0], (0.10, 0.45, -0.88)))
        arme(R, Q, t)
    return Mouvement(None, 8, True, tenue, None, False, None, pose, 4.0)


# Ceux qu'une formation met à côté d'une arme servie à deux : son second observe, ou passe la bande d'une mitrailleuse.
OBSERVENT = ('soldat', 'soldat-chef', 'soldat-mitrailleur', 'soldat-antichar')
POURVOIENT = ('soldat',)


def gestes(corps_, debout, role=''):
    """Les gestes d'un humain de ce `role`, à la suite de ses animations `debout` et de ses postures à bord ; un nombre pour
    ce qu'il ne fait pas : le rang de l'animation montrée à la place."""
    arme, genoux = debout[2].source != 'Interact', len(debout) + len(POSTURES) + 1
    pompier = role == 'pompier'
    (lance if pompier else pelle)(corps_)
    if not pompier:
        masse(corps_)
    if role in OBSERVENT:
        jumelles(corps_)
    if role in POURVOIENT:
        bande_et_boite(corps_)
    faits = [genoux if pompier else a_la_pelle(corps_), travail_a_genoux(corps_), tir_a_genou(debout[2]) if arme else genoux,
             sous_voile(), etendu(corps_), a_la_lance() if pompier else 2]
    if arme and debout[2].prises.get('hanche'):       # au lance-flammes : ni chargeur, ni tir à plat ventre
        couche = genoux + 1
        faits += [couche, couche]
    else:
        couche = genoux + 6 if arme else genoux
        faits += [recharger(debout[2].prises), tir_couche(debout[2])] if arme else [genoux, genoux]
    faits += [porter('Walk', 20), porter('Idle_Neutral', 10)] if role == 'sanitaire' else [4, 0]
    faits.append(a_l_epaule(corps_) if role == 'soldat-antichar' else genoux + 1 if arme else genoux)
    faits.append(genoux if pompier else a_la_masse(corps_))
    faits += [passer_la_bande(faits[7]) if role in POURVOIENT else couche, observer(faits[7]) if role in OBSERVENT else couche]
    course = debout[1].tenue            # qui range ce que ce rôle porte d'autre (tablette, corps)
    for g in faits:
        if course and not isinstance(g, int):
            g.tenue = ensemble(course, g.tenue)
    return faits

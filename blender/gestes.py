# Gestes des personnages, animés par le projet (E-01) : importé par personnages.py. Aucune animation source : chaque
# image se calcule, les os depuis le repos, puis les bras et les jambes par cinématique inverse.
#
# Dans l'ordre que lit le client, après les postures à bord : bâtir à la pelle, travailler à genoux, tirer un genou à
# terre, descendre sous voile, blessé étendu, tenir la lance à incendie, recharger un genou à terre, tirer couché.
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


def gestes(corps_, debout, pompier=False):
    """Les gestes d'un humain, à la suite de ses animations `debout` et de ses postures à bord ; un nombre pour ce qu'il ne
    fait pas : le rang de l'animation montrée à la place."""
    arme, genoux = debout[2].source != 'Interact', len(debout) + len(POSTURES) + 1
    (lance if pompier else pelle)(corps_)
    faits = [genoux if pompier else a_la_pelle(corps_), travail_a_genoux(corps_), tir_a_genou(debout[2]) if arme else genoux,
             sous_voile(), etendu(corps_), a_la_lance() if pompier else 2]
    if arme and debout[2].prises.get('hanche'):       # au lance-flammes : ni chargeur, ni tir à plat ventre
        faits += [genoux + 1, genoux + 1]
    else:
        faits += [recharger(debout[2].prises), tir_couche(debout[2])] if arme else [genoux, genoux]
    course = debout[1].tenue            # qui range ce que ce rôle porte d'autre (tablette)
    for g in faits:
        if course and not isinstance(g, int):
            g.tenue = ensemble(course, g.tenue)
    return faits

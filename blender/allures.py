# Allures des personnages (E-01) : attendre, marcher, courir, tirer, frapper, mourir ; importé par soldats.py, gens.py,
# zombies.py, tenues.py et gestes.py. Rien n'est enregistré : chaque image se calcule.
#
# Une allure rend, à l'instant t d'un cycle (de 0 à 1), les rotations du tronc, le déplacement du bassin, et pour chaque
# pied sa place et ses orteils. Un pied posé ne glisse pas : il recule dans le repère du personnage à la vitesse où celui-ci
# avance dans le jeu, roule sur le talon, se pose à plat, puis pousse sur la plante. Les jambes suivent par cinématique
# inverse (corps.appuyer), et les bras d'un homme sans arme par `bras`.
from corps import *

# Du point du sol sous la cheville, pied à plat : le bord arrière du talon, l'articulation des orteils.
TALON, PLANTE = -0.072, 0.130


class Allure:
    """`duree` d'un cycle (s) ; `pose(R, t)` tourne le tronc et rend (bassin, pieds, orteils) ; `bras(R, Q, t)`."""

    def __init__(self, duree, pose, bras=None):
        self.duree, self.pose, self.bras = duree, pose, bras


def courbe(t, points, boucle=False):
    """Courbe lisse qui passe par `points` [(instant, valeur)], sans les dépasser ; `boucle` : elle revient au premier."""
    X = np.array([p[0] for p in points], float)
    V = np.array([np.atleast_1d(np.asarray(p[1], float)) for p in points])
    if boucle:
        X = np.concatenate(([X[-1] - 1], X, [X[0] + 1, X[1] + 1]))
        V = np.concatenate((V[-1:], V, V[:2]))
        t = X[1] + (t - X[1]) % 1.0
    pente = np.diff(V, axis=0) / np.diff(X)[:, None]
    M = np.zeros_like(V)
    a, b = pente[:-1], pente[1:]
    M[1:-1] = np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)       # moyenne harmonique : pas de dépassement
    k = int(np.clip(np.searchsorted(X, t, 'right') - 1, 0, len(X) - 2))
    h = X[k + 1] - X[k]
    x = min(max((t - X[k]) / h, 0.0), 1.0)
    v = (V[k] * (1 + 2 * x) * (1 - x) ** 2 + M[k] * h * x * (1 - x) ** 2 + V[k + 1] * x * x * (3 - 2 * x) + M[k + 1] * h * x * x * (x - 1))
    return v if len(v) > 1 else float(v[0])


def onde(t, retard=0.0, tours=1):
    """Cosinus d'un cycle, au plus haut à l'instant `retard`."""
    return math.cos(2 * math.pi * tours * (t - retard))


def tourner(lacet=0.0, tangage=0.0, roulis=0.0):
    """Lacet vers la gauche, tangage vers l'avant, roulis qui lève le côté gauche (degrés)."""
    return rot('Z', lacet) @ rot('X', roulis) @ rot('Y', tangage)


def tronc(R, bassin, poitrine, tete):
    """Bassin, poitrine et tête (lacet, tangage, roulis) ; le dos passe de l'un à l'autre."""
    b, p, h = (np.array(v, float) for v in (bassin, poitrine, tete))
    for n, v in (('bassin', b), ('ventre', b * 0.6 + p * 0.4), ('torse', b * 0.25 + p * 0.75), ('poitrine', p), ('claviculeg', p), ('claviculed', p),
                 ('cou', p * 0.5 + h * 0.5), ('tete', h)):
        R[RANG[n]] = tourner(*v)


def rouler(x, y, tangage, lacet=0.0, z=0.0):
    """Le pied qui, à plat, serait en (x, y), penché de `tangage` : il roule sur le talon ou sur la plante, sans glisser.
    Rend sa rotation et la place du point sous la cheville."""
    Z = rot('Z', lacet)
    q = np.array((TALON if tangage < 0 else PLANTE, 0.0, 0.0))
    Rp = Z @ rot('Y', tangage)
    return Rp, np.array((x, y, z)) + Z @ q - Rp @ q


class Pas:
    """Ce que fait un pied pendant un cycle : `appui`, sa part au sol ; `devant`, où il se pose (m) ; `longueur` du cycle
    (m) ; `tangage` [(part du cycle, degrés)] ; `leve` : hauteur au milieu du vol ; `vol` : points de passage de la
    cheville [(part du vol, (x, z))] à la place d'une simple enjambée."""

    def __init__(self, appui, devant, longueur, tangage, y, lacet=6.0, leve=0.05, vol=None, racle=0.0):
        self.appui, self.devant, self.longueur, self.tangage = appui, devant, longueur, tangage
        self.y, self.lacet, self.leve, self.vol, self.racle = y, lacet, leve, vol, racle

    def pose(self, u):
        """Rotation du pied, place du point sous la cheville, orteils (degrés), à la part u de son cycle."""
        f = courbe(u, self.tangage, True)
        if u < self.appui:
            Rp, S = rouler(self.devant - self.longueur * u, self.y, f, self.lacet)
            return Rp, S, max(f, 0.0)
        s = (u - self.appui) / (1 - self.appui)
        Rp, _ = rouler(0, 0, f, self.lacet)
        e = 1e-3
        bord = lambda v: rouler(self.devant - self.longueur * v, self.y, courbe(v, self.tangage, True), self.lacet)[1]
        A, B = bord(self.appui), bord(0.0)
        if self.vol:
            x, z = courbe(s, [(0.0, A[[0, 2]])] + self.vol + [(1.0, B[[0, 2]])])
        else:
            # D'un appui à l'autre, en partant et en arrivant à la vitesse du sol.
            d = 1 - self.appui
            va, vb = (A - bord(self.appui - e)) / e * d, (bord(e) - B) / e * d * 0.45
            x, _, z = A * (1 + 2 * s) * (1 - s) ** 2 + va * s * (1 - s) ** 2 + B * s * s * (3 - 2 * s) + vb * s * s * (s - 1)
            z += self.leve * math.sin(math.pi * s) ** 2
        # Jamais sous le sol : ni le talon, ni la plante, ni le bout des orteils, qui se redressent.
        plie = max(f, 0.0) * (1 - float(marche(s, 0.0, 0.45)))
        plante = -PLANTE * math.sin(math.radians(f))
        bas = min(-TALON * math.sin(math.radians(f)), plante, plante - 0.080 * math.sin(math.radians(f - plie)))
        S = np.array((x, self.y + 0.012 * math.sin(math.pi * s) * np.sign(self.y or 1), max(z, -bas + (0.018 - self.racle) * math.sin(math.pi * s))))
        return Rp, S, plie


def pieds_poses(R, places):
    """Pieds immobiles : `places` {côté: (x, y, lacet[, tangage])}, depuis leur place au repos."""
    C, orteils = np.zeros((2, 3)), np.zeros(2)
    for i, c in enumerate('gd'):
        x, y, lacet, *reste = places[c]
        f = reste[0] if reste else 0.0
        Rp, C[i] = rouler(x, y, f, lacet)
        orteils[i] = max(f, 0.0)
        jambe(R, c, lacet, Rp)
    return C, orteils


def jambe(R, c, lacet, Rp):
    """Le genou suit la pointe du pied ; `Rp` : rotation du pied."""
    R[RANG['cuisse' + c]] = R[RANG['tibia' + c]] = rot('Z', lacet)
    R[RANG['pied' + c]] = Rp


def balancer(ampl, milieu, coude, ecart=0.10, dedans=0.10, decale=0.0, tours=1, mou=0.0):
    """Bras qui balancent à contretemps des jambes : amplitude et milieu (degrés, vers l'avant), coude (plié de, plus)
    ; `ecart` et `dedans` : coudes en dehors, mains en dedans ; `mou` : la main pend."""
    def f(R, Q, t):
        for c, s in (('g', 1), ('d', -1)):
            k = -s * onde(t, decale, tours)
            a = math.radians(milieu + ampl * k)
            b = a + math.radians(coude[0] + coude[1] * k)
            bras_vers(R, Q, c, (math.sin(a), s * ecart, -math.cos(a)), (math.sin(b), -s * dedans, -math.cos(b)), mou)
    return f


def bras_vers(R, Q, c, haut, bas, mou=0.0, pouce=None):
    """Bras et avant-bras dans ces directions, le pouce vers l'avant ; `mou` : la main retombe."""
    s = 1 if c == 'g' else -1
    a = np.linalg.norm(JOINT['avantbras' + c] - JOINT['bras' + c])
    b = np.linalg.norm(JOINT['main' + c] - JOINT['avantbras' + c])
    haut, bas = unite(haut), unite(bas)
    S = Q[RANG['bras' + c]]
    coude = S + haut * a
    poignet = coude + bas * b
    v = unite(poignet - S)
    pole = coude - S - v * np.dot(coude - S, v)
    if np.linalg.norm(pole) < 0.02:
        pole = np.array((-1.0, 0.25 * s, 0.0))
    avant = np.array((bas[2] * -1.0, -0.35 * s, max(bas[0], 0.0))) if pouce is None else np.array(pouce, float)
    doigts = unite(bas * (1 - mou) + np.array((0.0, 0.0, -1.0)) * mou + 1e-3)
    plier(R, Q, c, poignet, rot_main(c, doigts, avant), pole)


# ---------------------------------------------------------------------------
# Les vivants.


def _attente(places, bassin, epaules, z, bras, duree=5 / 3):
    """Debout, au repos : il respire, et son poids passe un rien d'une jambe à l'autre."""
    def pose(R, t):
        r, p = onde(t, 0.35), onde(t, 0.10)
        tronc(R, (bassin[0], bassin[1], bassin[2] + 0.5 * p), (epaules + 0.4 * p, 3.0 - 0.9 * r, -0.4 * p), (1.2 * p, 2.0 + 0.5 * r, 0))
        return (np.array((0.0, 0.006 * p, z + 0.0035 * r)), *pieds_poses(R, places))
    return Allure(duree, pose, bras)


# Sans arme, les bras le long du corps, une hanche plus basse ; en garde, le pied gauche devant.
DEBOUT = _attente({'g': (0.02, 0.0, 9), 'd': (-0.03, 0.0, -13)}, (-3, 1, 1.0), 0, -0.012, balancer(0.8, 3, (13, 0), 0.13, 0.02, 0.35))
GARDE = _attente({'g': (0.13, 0.01, 6), 'd': (-0.15, -0.03, -32)}, (-16, 2, 0.5), -19, -0.030, balancer(0.8, 6, (16, 0), 0.14, 0.02, 0.35))


def _marche(vitesse, duree, appui, devant):
    """Marche : bassin qui avance avec la jambe, tombe du côté de celle qui vole, épaules à contretemps."""
    tangage = [(0.0, -21), (0.05, -9), (0.11, 0), (0.34, 0), (0.48, 17), (appui, 47), (appui + 0.07, 56), (0.80, 6), (0.93, -19)]
    p = {c: Pas(appui, devant, vitesse * duree, tangage, y, a, 0.045) for c, y, a in (('g', -0.040, 7), ('d', 0.040, -7))}

    def pose(R, t):
        pas = onde(t)                               # 1 quand la jambe gauche est devant
        charge = onde(t, 0.17)                      # 1 quand elle vient de prendre le poids
        tronc(R, (-7.5 * pas, 3.0, 3.6 * charge), (5.0 * pas, 5.5 + 1.0 * onde(t, 0.06, 2), -1.8 * charge), (0.6 * pas, 3.0 - 0.8 * onde(t, 0.10, 2), 0))
        C, orteils = marcher(R, p, t)
        return np.array((0.010 * onde(t, 0.52, 2), 0.021 * onde(t, 0.29), -0.040 + 0.025 * onde(t, 0.305, 2))), C, orteils
    return Allure(duree, pose, balancer(19, 3, (21, 9), 0.13, 0.06, 0.02))


def marcher(R, pas, t):
    """Pose les deux pieds : le gauche prend appui à t = 0, le droit une demi-période après."""
    C, orteils = np.zeros((2, 3)), np.zeros(2)
    for i, c in enumerate('gd'):
        Rp, C[i], orteils[i] = pas[c].pose((t + 0.5 * i) % 1.0)
        jambe(R, c, pas[c].lacet, Rp)
    return C, orteils


# À la vitesse de l'homme à pied dans le jeu : 1,4 m/s.
MARCHE = _marche(1.4, 1.10, 0.60, 0.400)


def _course(vitesse, duree, appui, devant):
    """Course : buste penché, un appui bref, puis les deux pieds en l'air ; le talon remonte derrière, le genou devant."""
    tangage = [(0.0, -7), (0.06, 0), (0.15, 2), (appui, 46), (appui + 0.14, 92), (0.62, 78), (0.80, 14), (0.93, -11)]
    vol = [(0.24, (-0.50, 0.335)), (0.50, (-0.10, 0.360)), (0.73, (0.27, 0.215)), (0.90, (0.345, 0.075))]
    p = {c: Pas(appui, devant, vitesse * duree, tangage, y, a, vol=vol) for c, y, a in (('g', -0.055, 5), ('d', 0.055, -5))}

    def pose(R, t):
        pas, charge = onde(t, 0.02), onde(t, 0.14)
        tronc(R, (-9.0 * pas, 10.0, 3.5 * charge), (7.0 * pas, 17.0 + 1.6 * onde(t, 0.16, 2), -2.2 * charge), (0.8 * pas, 5.0 - 1.2 * onde(t, 0.20, 2), 0))
        C, orteils = marcher(R, p, t)
        return np.array((0.02 + 0.012 * onde(t, 0.40, 2), 0.012 * onde(t, 0.14), -0.052 - 0.029 * onde(t, 0.125, 2))), C, orteils
    return Allure(duree, pose, balancer(36, -4, (84, 16), 0.16, 0.22, 0.02))


# À celle de l'homme qui court : 3,5 m/s.
COURSE = _course(3.5, 0.792, 0.30, 0.285)


def tirer(coups=3, hanche=False, duree=2 / 3):
    """Debout, en appui sur la jambe avant ; chacun des `coups` pousse l'épaule, puis tout le corps, qui revient. La joue est
    sur la crosse, sauf quand l'arme se tient à la hanche."""
    def pose(R, t):
        k = (t * coups) % 1.0
        r = math.exp(-5.0 * k) if coups else 0.0
        tronc(R, (-22 - 0.8 * r, 5 - 1.2 * r, 0), (-31, 9 - 1.5 * r, 0), (0, 7, 0))
        R[RANG['tete']] = rot('Y', 6 - 1.0 * r) if hanche else rot('Z', -3) @ rot('Y', 8 - 1.2 * r) @ rot('X', 12)
        return (np.array((0.030 - 0.009 * r, 0.004, -0.050)), *pieds_poses(R, {'g': (0.17, 0.015, 4), 'd': (-0.20, -0.045, -44)}))
    return Allure(duree, pose)


def _geste():
    """Un civil à l'ouvrage, debout : une main prend, l'autre pose, le buste suit."""
    def pose(R, t):
        k = onde(t, 0.2)
        tronc(R, (-3 * k, 4, 0.8 * k), (-8 * k, 13, -1.0 * k), (-6 * k, 21, 0))
        return (np.array((-0.012, 0.012 * k, -0.026)), *pieds_poses(R, {'g': (0.08, 0.02, 9), 'd': (-0.09, -0.02, -17)}))

    def bras(R, Q, t):
        for c, s in (('g', 1), ('d', -1)):
            k = onde(t, 0.2) * -s
            a, b = math.radians(16 + 13 * k), math.radians(88 + 9 * k)
            bras_vers(R, Q, c, (math.sin(a), 0.16 * s, -math.cos(a)), (math.sin(b), -s * (0.26 - 0.10 * k), -math.cos(b)), 0.12)
    return Allure(1.25, pose, bras)


OUVRAGE = _geste()


# ---------------------------------------------------------------------------
# La mort : le choc, les genoux qui lâchent, la chute, le sol, puis le corps qui se relâche.


def _mort(depart, chute, jambes_, bras_, couche=(0.35, 0.75), duree=14 / 13.44):
    """`depart` : places des pieds (x, y, lacet) ; `chute` : [(instant, bassin (x, y, z), bassin, poitrine, tête (lacet,
    tangage, roulis))] ; `jambes_` : par côté, [(instant, x, y, z, tangage, lacet, roulis du pied)] une fois qu'il décolle, et
    où va le genou à la fin ; `bras_` : par côté, [(instant, bras, avant-bras)] ; `couche` : quand il finit de tomber."""
    def pose(R, t):
        T, b, p, h = (courbe(t, [(k[0], k[1 + i]) for k in chute]) for i in range(4))
        tronc(R, b, p, h)
        C, orteils, k = np.zeros((2, 3)), np.zeros(2), float(marche(t, *couche))
        for i, c in enumerate('gd'):
            x, y, lacet = depart[c]
            etapes, genou = jambes_[c]
            x, y, z, f, lacet, roulis = courbe(t, [(0.0, (x, y, 0.0, 0.0, lacet, 0.0))] + [(e[0], e[1:]) for e in etapes])
            _, C[i] = rouler(x, y, f, lacet, z)
            # Debout, le genou va devant ; couché, vers le ciel, le sol ou le côté.
            d = unite(np.array((math.cos(math.radians(lacet)), math.sin(math.radians(lacet)), 0.0)) * (1 - k) + np.array(genou, float) * k)
            R[RANG['cuisse' + c]] = R[RANG['tibia' + c]] = repere(d, (0.02, 1.0, 0.01))
            R[RANG['pied' + c]] = tourner(lacet, f, roulis)
            orteils[i] = max(f, 0.0) * (1 - k)
        return T, C, orteils

    def bras(R, Q, t):
        for c in 'gd':
            haut, bas = (courbe(t, [(k[0], k[1 + i]) for k in bras_[c]]) for i in range(2))
            bras_vers(R, Q, c, haut, bas, 0.35 * float(marche(t, 0.05, 0.4)) * (1 - float(marche(t, 0.70, 0.88))))
    return Allure(duree, pose, bras)


# À la renverse : assis d'abord, le dos ensuite, la tête qui claque et roule ; une jambe s'étend, l'autre se couche pliée.
_RENVERSE = [
    (0.00, (0.00, 0.00, -0.03), (-12, 2, 0), (-14, 5, 0), (0, 3, 0)),
    (0.08, (-0.035, 0.00, -0.05), (-6, -2, 1), (12, -13, 3), (4, 16, 0)),
    (0.24, (-0.085, 0.01, -0.19), (-3, -6, 2), (10, -2, 4), (6, 24, 4)),
    (0.42, (-0.27, 0.02, -0.46), (0, -22, 2), (8, -12, 3), (5, 14, 4)),
    (0.56, (-0.50, 0.02, -0.755), (2, -48, 2), (7, -42, 3), (4, -14, 4)),
    (0.68, (-0.60, 0.02, -0.775), (3, -78, 2), (6, -80, 4), (5, -48, 5)),
    (0.76, (-0.635, 0.02, -0.785), (3, -89, 1), (6, -93, 4), (5, -98, 8)),
    (0.85, (-0.645, 0.02, -0.775), (3, -88, 1), (6, -86, 4), (6, -84, 20)),
    (1.00, (-0.650, 0.02, -0.790), (3, -91, 1), (6, -91, 5), (8, -92, 34))]
_BRAS_RENVERSE = {
    'g': [(0.00, (0.25, 0.25, -0.95), (0.80, -0.10, -0.45)), (0.12, (0.05, 0.62, -0.75), (0.70, 0.45, 0.10)), (0.38, (0.45, 0.45, -0.70), (0.75, 0.25, 0.05)),
          (0.62, (0.45, 0.70, 0.35), (0.45, 0.45, 0.75)), (0.77, (-0.25, 0.95, 0.02), (-0.05, 0.60, 0.70)), (0.88, (-0.38, 0.92, -0.10), (-0.55, 0.75, 0.05)),
          (1.00, (-0.40, 0.90, -0.12), (-0.72, 0.68, -0.14))],
    'd': [(0.00, (0.20, -0.25, -0.95), (0.80, 0.10, -0.40)), (0.12, (-0.25, -0.60, -0.75), (0.45, -0.55, -0.25)), (0.38, (0.10, -0.60, -0.75), (0.65, -0.35, -0.30)),
          (0.58, (0.30, -0.80, -0.20), (0.65, -0.55, 0.30)), (0.76, (0.42, -0.88, -0.05), (0.70, -0.40, 0.45)), (0.88, (0.50, -0.85, -0.12), (0.92, -0.38, 0.02)),
          (1.00, (0.52, -0.84, -0.14), (0.95, -0.25, -0.14))]}
MORT = _mort({'g': (0.13, 0.01, 6), 'd': (-0.12, -0.03, -30)}, _RENVERSE, {
    'g': ([(0.46, 0.13, 0.01, 0.0, 0, 6, 0), (0.60, 0.17, 0.02, 0.03, -20, 9, -5), (0.76, 0.27, 0.06, 0.05, -48, 14, -22), (0.88, 0.315, 0.09, 0.0, -58, 16, -36),
           (1.00, 0.325, 0.10, 0.0, -60, 16, -44)], (0.0, 0.35, 0.95)),
    'd': ([(0.20, -0.12, -0.03, 0.0, 14, -30, 0), (0.40, -0.12, -0.03, 0.0, 22, -30, 0), (0.56, -0.10, -0.05, 0.0, 2, -32, 6), (0.76, -0.06, -0.12, 0.0, -10, -40, 18),
           (0.90, -0.02, -0.20, 0.0, -24, -46, 42), (1.00, 0.0, -0.22, 0.0, -28, -48, 52)], (0.10, -0.90, 0.42))}, _BRAS_RENVERSE)


# ---------------------------------------------------------------------------
# Les morts qui marchent. `k` : 1 s'ils traînent la jambe droite, -1 la gauche.


def _de_cote(k, pas_bonne, pas_folle):
    return {'g': pas_bonne, 'd': pas_folle} if k > 0 else {'g': pas_folle, 'd': pas_bonne}


def errer(k=1, vitesse=0.5, duree=4 / 3):
    """Démarche cassée : la bonne jambe fait le pas, l'autre se traîne, pied en dehors, et le buste s'effondre sur elle."""
    L = vitesse * duree
    bonne = Pas(0.68, 0.225, L, [(0.0, -12), (0.08, 0), (0.46, 0), (0.68, 30), (0.76, 34), (0.90, -4), (0.96, -12)], -0.015 * k, 9 * k, 0.045)
    folle = Pas(0.56, 0.085, L, [(0.0, 9), (0.10, 0), (0.30, 3), (0.56, 40), (0.66, 46), (0.86, 24), (0.95, 12)], -0.035 * k, -34 * k, 0.004, racle=0.016)
    p, retard = _de_cote(k, bonne, folle), 0.56        # la jambe folle se pose tard

    def pose(R, t):
        tombe = math.exp(-((((t - retard - 0.16 + 0.5) % 1.0) - 0.5) / 0.15) ** 2)            # appui sur la jambe folle
        pas = onde(t, 0.05)
        tronc(R, (-9 * pas * k, 6 + 3 * tombe, (3 - 9 * tombe) * -k), (7 * pas * k, 9 + 8 * tombe, (9 * tombe - 2) * k),
              ((5 * onde(t, 0.35) - 4) * k, 10 + 9 * onde(t, 0.88), (7 * onde(t, 0.82)) * k))
        C, orteils = np.zeros((2, 3)), np.zeros(2)
        for i, c in enumerate('gd'):
            u = t if p[c] is bonne else (t - retard) % 1.0
            Rp, C[i], orteils[i] = p[c].pose(u)
            jambe(R, c, p[c].lacet, Rp)
        return np.array((0.012 * onde(t, 0.62), (0.030 - 0.070 * tombe) * k, -0.055 + 0.012 * onde(t, 0.36) - 0.035 * tombe)), C, orteils
    return Allure(duree, pose)


def poursuivre(k=1, vitesse=3.0, duree=0.792):
    """Course jetée en avant, le buste devance les jambes, une foulée longue, une courte."""
    L = vitesse * duree
    f = [(0.0, 2), (0.08, 2), (0.18, 8), (0.31, 48), (0.44, 84), (0.62, 66), (0.80, 14), (0.92, 0)]
    longue = Pas(0.31, 0.235, L, f, -0.050 * k, 10 * k, vol=[(0.24, (-0.56, 0.27)), (0.50, (-0.16, 0.30)), (0.74, (0.23, 0.17)), (0.90, (0.30, 0.06))])
    courte = Pas(0.31, 0.150, L, f, 0.030 * k, -20 * k, vol=[(0.20, (-0.60, 0.21)), (0.52, (-0.22, 0.215)), (0.76, (0.13, 0.11)), (0.90, (0.20, 0.045))])
    p, retard = _de_cote(k, longue, courte), 0.47

    def pose(R, t):
        pas, charge = onde(t, 0.02), onde(t, 0.14)
        tronc(R, (-11 * pas * k, 16, 4 * charge * k), (12 * pas * k, 29 + 4 * onde(t, 0.62), (-6 * charge - 3) * k),
              ((8 * onde(t, 0.3) + 4) * k, 6 + 7 * onde(t, 0.22, 2), 9 * onde(t, 0.40) * k))
        C, orteils = np.zeros((2, 3)), np.zeros(2)
        for i, c in enumerate('gd'):
            u = t if p[c] is longue else (t - retard) % 1.0
            Rp, C[i], orteils[i] = p[c].pose(u)
            jambe(R, c, p[c].lacet, Rp)
        return np.array((-0.02 + 0.015 * onde(t, 0.42, 2), 0.018 * onde(t, 0.14) * k, -0.082 - 0.028 * onde(t, 0.125, 2))), C, orteils
    return Allure(duree, pose)


def vaciller(k=1, duree=5 / 3):
    """Debout, il tangue sur ses pieds, une jambe molle, et sa tête sursaute."""
    def pose(R, t):
        s, c = onde(t, 0.0), onde(t, 0.25)
        saut = math.exp(-((t - 0.62) / 0.05) ** 2)
        tronc(R, (3 * s * k, 3, (2.5 + 1.0 * c) * k), ((5 * s - 4) * k, 5 + 2.5 * c, (2.5 * c - 3) * k), ((6 * c + 16 * saut) * k, 10 + 4 * s - 9 * saut, (6 * s - 14 * saut) * k))
        return (np.array((0.014 * s, (0.016 + 0.018 * c) * k, -0.036 + 0.004 * s)),
                *pieds_poses(R, {'g': (0.03, 0.01, 8), 'd': (-0.10, -0.03, -30)} if k > 0 else {'g': (-0.10, 0.03, 30), 'd': (0.03, -0.01, -8)}))
    return Allure(duree, pose)


def frapper(duree=12 / 14.4):
    """Il se fend et abat la main droite, tout le buste derrière elle ; l'autre cherche à saisir."""
    corps_ = [(0.00, (-0.03, 0.00, -0.05), (-8, 6, 0), (-12, 12, 0), (0, 4, 4)), (0.26, (-0.08, -0.02, -0.055), (-20, 0, -2), (-38, -4, -7), (10, -8, 8)),
              (0.44, (0.12, 0.02, -0.10), (10, 14, 3), (26, 27, 9), (4, -4, -8)), (0.58, (0.14, 0.03, -0.115), (15, 17, 3), (36, 35, 10), (-6, 14, -10)),
              (0.80, (0.03, 0.01, -0.07), (0, 10, 1), (6, 20, 3), (-2, 10, 0))]
    main_droite = [(0.00, (0.55, -0.40, -0.70), (0.90, -0.05, 0.25)), (0.26, (-0.15, -0.72, 0.62), (0.20, -0.30, 0.95)), (0.38, (0.55, -0.50, 0.60), (0.80, -0.10, 0.60)),
                   (0.46, (0.90, -0.10, -0.05), (0.95, 0.25, -0.20)), (0.60, (0.62, 0.35, -0.70), (0.55, 0.65, -0.55)), (0.80, (0.45, -0.10, -0.85), (0.85, 0.25, -0.20))]
    main_gauche = [(0.00, (0.80, 0.20, -0.40), (0.95, -0.10, 0.20)), (0.26, (0.92, 0.10, -0.05), (0.98, -0.05, 0.10)), (0.50, (0.35, 0.55, -0.70), (0.80, 0.20, 0.30)),
                   (0.80, (0.60, 0.35, -0.60), (0.90, 0.00, 0.30))]

    def pose(R, t):
        T, b, p, h = (courbe(t, [(k[0], k[1 + i]) for k in corps_], True) for i in range(4))
        tronc(R, b, p, h)
        leve = float(courbe(t, [(0.0, 0.0), (0.30, 6.0), (0.56, 34.0), (0.84, 8.0)], True))
        return (T, *pieds_poses(R, {'g': (0.20, 0.01, 6), 'd': (-0.18, -0.03, -26, leve)}))

    def bras(R, Q, t):
        for c, cles_ in (('g', main_gauche), ('d', main_droite)):
            haut, bas = (courbe(t, [(k[0], k[1 + i]) for k in cles_], True) for i in range(2))
            bras_vers(R, Q, c, haut, bas, 0.15)
    return Allure(duree, pose, bras)


# Face contre terre : à genoux d'abord, puis le buste s'abat, les bras n'arrêtent rien.
_EN_AVANT = [
    (0.00, (0.00, 0.00, -0.05), (0, 6, 2), (-6, 14, -4), (0, 12, 6)),
    (0.09, (-0.02, 0.00, -0.07), (6, -2, 2), (14, -8, -6), (-4, -26, 10)),
    (0.24, (0.08, -0.01, -0.24), (4, 0, 3), (8, 6, -6), (0, 8, 12)),
    (0.38, (0.27, -0.02, -0.420), (2, 4, 4), (2, 14, -6), (4, 34, 10)),
    (0.48, (0.32, -0.02, -0.435), (0, 14, 4), (-2, 34, -5), (6, 50, 6)),
    (0.64, (0.63, -0.03, -0.63), (-3, 58, 3), (-6, 72, -3), (6, 64, 2)),
    (0.76, (0.74, -0.03, -0.825), (-4, 88, 2), (-8, 95, 0), (2, 92, -10)),
    (0.86, (0.745, -0.03, -0.805), (-4, 86, 2), (-8, 88, 2), (0, 82, -26)),
    (1.00, (0.75, -0.03, -0.830), (-4, 90, 3), (-8, 92, 3), (0, 90, -42))]
_BRAS_EN_AVANT = {
    'g': [(0.00, (0.70, 0.20, -0.60), (0.85, -0.05, -0.20)), (0.12, (0.20, 0.55, -0.70), (0.70, 0.25, 0.30)), (0.40, (0.10, 0.25, -0.95), (0.30, 0.05, -0.95)),
          (0.64, (0.30, 0.55, -0.75), (0.35, 0.25, -0.85)), (0.78, (0.40, 0.88, -0.05), (0.90, 0.30, -0.12)), (1.00, (0.42, 0.88, -0.10), (0.95, 0.22, -0.10))],
    'd': [(0.00, (0.40, -0.20, -0.85), (0.70, -0.05, -0.55)), (0.12, (0.00, -0.65, -0.70), (0.50, -0.55, 0.05)), (0.40, (0.02, -0.25, -0.95), (0.18, -0.10, -0.98)),
          (0.64, (-0.20, -0.45, -0.85), (-0.10, -0.35, -0.90)), (0.78, (-0.80, -0.58, -0.05), (-0.75, -0.55, -0.10)), (1.00, (-0.84, -0.50, -0.09), (-0.92, -0.25, -0.12))]}


def s_abattre(k=1):
    """Un zombie touché tombe face contre terre (`k` 1), ou à la renverse (-1)."""
    if k < 0:
        return MORT
    return _mort({'g': (0.03, 0.01, 8), 'd': (-0.10, -0.03, -30)}, _EN_AVANT, {
        'g': ([(0.10, 0.03, 0.01, 0.0, 6, 8, 0), (0.24, -0.04, 0.01, 0.0, 30, 8, 0), (0.38, -0.19, 0.01, 0.0, 66, 8, 0), (0.50, -0.21, 0.01, 0.0, 74, 8, 0),
               (0.76, -0.33, 0.03, 0.02, 104, 12, 0), (1.00, -0.36, 0.05, 0.0, 118, 16, 0)], (0.05, 0.25, -0.95)),
        'd': ([(0.10, -0.10, -0.03, 0.0, 10, -22, 0), (0.24, -0.15, -0.03, 0.0, 34, -20, 0), (0.38, -0.26, -0.04, 0.0, 68, -16, 0), (0.50, -0.28, -0.04, 0.0, 80, -14, 0),
               (0.70, -0.35, -0.05, 0.10, 116, -14, 0), (0.86, -0.37, -0.07, 0.02, 112, -16, 0), (1.00, -0.38, -0.08, 0.0, 120, -18, 0)], (0.05, -0.45, -0.85))}, _BRAS_EN_AVANT)

# Soldats de l'armée de Terre (E-01) : importé par personnages.py. Un rôle = une tenue, un matériel, une arme.
import allures
from tenues import *

TREILLIS = camouflage(BME, 0.14)
TOILE = camouflage([('8a7e5e', 1.0), ('656646', 0.42), ('66503a', 0.28), ('3d3a2c', 0.16)], 0.12, 5, 0.08)
COUVRE_CASQUE = camouflage(BME, 0.10, 21)
FOULARD = uni('8a7d5c', 0.12)
SACS = camouflage([('867a5a', 1.0), ('626444', 0.42), ('644e38', 0.28), ('3a382a', 0.18)], 0.15, 9, 0.08)
REPOS = ((0.235, -0.115, 1.150), (0.52, 0.56, -0.64))
COURSE = ((0.220, -0.095, 1.105), (0.42, 0.62, 0.66))


def mouvements(prises, repos=REPOS, course=COURSE, **tir):
    """Attente, course, tir, mort, marche : l'ordre que lit le client."""
    r = tenir(prises, *repos)
    m = [Mouvement(allures.GARDE, 10, True, r),
         Mouvement(allures.COURSE, 16, True, tenir(prises, *course, balance=5.0)),
         Mouvement(allures.tirer(tir.get('secousses', 3), tir.get('hanche', False)), 12, True, epauler(prises, **tir)),
         Mouvement(allures.MORT, 14, False, lacher(prises, r)),
         Mouvement(allures.MARCHE, 20, True, tenir(prises, *repos, balance=2.5))]
    m[2].prises = prises
    return m


def homme(c, treillis=TREILLIS, toile=TOILE, peau=PEAU, barbe=None, tete_nue=False, gant=GANT, **gil):
    """Combattant équipé, sans arme."""
    tronc(c, treillis)
    bras(c, treillis, gant)
    jambes(c, treillis)
    tete(c, peau, '3a2c20', barbe, yeux=tete_nue)
    foulard(c, FOULARD)
    gilet(c, toile, **gil)
    if not tete_nue:
        casque(c, COUVRE_CASQUE)


def fusilier(c):
    homme(c)
    return mouvements(hk416(Arme(c)))


def chef(c):
    """Chef de groupe : lance-grenades sous le fusil, jumelles, deux postes radio, étui à carte."""
    homme(c)
    a = Arme(c, 'poitrine')
    for s in (1, -1):
        a.fil([(0.205, s * 0.034, 1.215), (0.205, s * 0.034, 1.262), (0.200, s * 0.028, 1.318)], (0.027, 0.026, 0.017), NOIR, 9)
        a.fil([(0.190, s * 0.040, 1.315), (0.150, s * 0.078, 1.440), (0.080, s * 0.090, 1.520)], 0.004, NOIR, 4)
    a.pave(0.190, 0.210, 0.022, 1.262, 1.292, NOIR, 0.004)
    a.pose(pave((-0.080, -0.180, 1.250), (0.060, 0.042, 0.150), None, 0.008), TOILE)
    a.fil([(-0.090, -0.180, 1.32), (-0.110, -0.184, 1.46), (-0.150, -0.180, 1.78)], 0.0045, NOIR, 4)
    c.ajouter(*pave((0.040, 0.206, 0.86), (0.150, 0.014, 0.190), rot('X', -4), 0.005), uni('3c4a3a', 0.1), 'cuisseg')
    c.ajouter(*pave((0.040, 0.214, 0.86), (0.120, 0.006, 0.150), rot('X', -4)), uni('b9b48c', 0.2), 'cuisseg')
    return mouvements(hk416(Arme(c), lg=True))


def mitrailleur(c):
    """Mitrailleur : Minimi, boîtes à munitions sur le ventre et aux hanches."""
    homme(c, chargeurs=0)
    for y in (0.072, -0.072):
        poche(c, 0.192, y, 1.175, (0.064, 0.126, 0.142), TOILE, ch=0.012)
    poche(c, 0.050, 0.210, 0.985, (0.120, 0.070, 0.150), TOILE, {'bassin': 0.8, 'ventre': 0.2}, ch=0.012)
    q = [(0.150, 0.110, 1.440), (0.176, 0.045, 1.372), (0.200, -0.030, 1.300), (0.196, -0.100, 1.255)]
    c.ajouter(*bande(q, (1, 0, 0.2), 0.052, 0.012), SORTES['laiton'], GILET)
    return mouvements(minimi(Arme(c)), repos=((0.230, -0.120, 1.110), (0.55, 0.62, -0.42)), secousses=4)


def outils(c):
    """Pelle et coupe-boulon du sapeur, en croix sur le sac."""
    a = Arme(c, 'poitrine', (-0.425, 0.045, 1.300), repere(np.array((0, -0.22, 0.97)), np.array((-1.0, 0, 0))))
    a.cyl((-0.34, 0, 0), (0.26, 0, 0), 0.015, BOIS, 7)
    a.profil([(0.235, 0.085), (0.255, 0.092), (0.400, 0.088), (0.465, 0.048), (0.490, 0.0), (0.465, -0.048), (0.400, -0.088), (0.255, -0.092), (0.235, -0.085)], 0.006, 'gris')
    a.cyl((0.20, 0, 0), (0.34, 0, 0), 0.018, ACIER, 7, 0.006)
    a.pave(-0.375, -0.335, 0.012, -0.055, 0.055, BOIS, 0.004)
    a = Arme(c, 'poitrine', (-0.440, -0.090, 1.290), repere(np.array((0, 0.10, 0.99)), np.array((-1.0, 0, 0))))
    for s in (1, -1):
        a.fil([(-0.30, 0, s * 0.045), (0.02, 0, s * 0.026), (0.16, 0, s * 0.012)], 0.013, 'rouge', 6)
    a.pave(0.15, 0.27, 0.010, -0.026, 0.026, ACIER, 0.003)


def sapeur(c):
    """Sapeur : sac, pelle, coupe-boulon, cordeau et pains d'explosif au gilet."""
    homme(c, sac_eau=False)
    sac_a_dos(c, SACS, h=0.42)
    outils(c)
    for k in range(3):
        c.ajouter(*pave((0.196, 0.050 - 0.036 * k, 1.342), (0.030, 0.030, 0.085), None, 0.006), uni('9a8a4a', 0.1), GILET)
    t = np.linspace(0, 2 * np.pi, 9)
    c.ajouter(*fil([(-0.02 + 0.055 * math.cos(u), 0.236, 1.00 + 0.055 * math.sin(u)) for u in t], 0.012, 5), uni('b5642a', 0.1), {'bassin': 0.8, 'ventre': 0.2}, 100)
    return mouvements(hk416(Arme(c)))


def infirmier(c):
    """Infirmier : croix rouge au bras, au casque et sur le sac de soins."""
    homme(c, sac_eau=False)
    sac_a_dos(c, uni('5c6146', 0.12), h=0.44, l=0.32, p=0.19, tapis=False)
    croix(c, -0.465, 0, 1.270, 0.130, 'poitrine')
    for s in (1, -1):
        A = anneaux('y', [(-0.010, s * y, 1.435) for y in (0.262, 0.264, 0.352, 0.354)], [(0.066, 0.066), (0.071, 0.072), (0.066, 0.068), (0.060, 0.062)], 11)
        W = poids_bras if s > 0 else miroir(poids_bras)
        c.ajouter(*tube(A), uni('e4e4de', 0.05), W)
        c.ajouter(*pave((-0.010, s * 0.308, 1.506), (0.062, 0.020, 0.008)), uni('b3201f', 0), W)
        c.ajouter(*pave((-0.010, s * 0.308, 1.506), (0.020, 0.062, 0.008)), uni('b3201f', 0), W)
        croix(c, -0.050, s * 0.112, 1.752, 0.044, 'tete', 'y')
    return mouvements(hk416(Arme(c)))


def radio(c):
    """Opérateur radio, contrôleur aérien : poste dorsal, antenne fouet, combiné, désignateur laser au gilet."""
    homme(c, sac_eau=False, radio=False)
    sac_a_dos(c, SACS, h=0.36, l=0.31, p=0.18, tapis=False)
    a = Arme(c, 'poitrine')
    a.pave(-0.385, -0.235, 0.135, 1.470, 1.600, uni('49513a', 0.1), 0.008)
    a.pave(-0.232, -0.226, 0.118, 1.484, 1.586, NOIR)
    for y in (-0.09, -0.04, 0.02):
        a.cyl((-0.30, y, 1.598), (-0.30, y, 1.622), 0.014, NOIR, 8)
    a.pave(-0.33, -0.27, (0.055, 0.115), 1.598, 1.606, 'verre')
    a.cyl((-0.355, 0.105, 1.598), (-0.355, 0.105, 1.660), 0.012, NOIR, 6)
    a.fil([(-0.355, 0.105, 1.64), (-0.362, 0.107, 2.00), (-0.385, 0.110, 2.38), (-0.430, 0.112, 2.72)], (0.006, 0.005, 0.004, 0.003), NOIR, 4)
    a.fil([(-0.300, -0.09, 1.61), (-0.16, -0.13, 1.60), (0.03, -0.135, 1.530), (0.128, -0.105, 1.440)], 0.0055, NOIR, 5)
    a.pose(pave((0.158, -0.100, 1.390), (0.034, 0.044, 0.150), rot('Y', -4), 0.010), NOIR)
    a.pave(0.176, 0.222, (-0.030, 0.110), 1.300, 1.372, NOIR, 0.008)
    a.cyl((0.218, 0.085, 1.336), (0.228, 0.085, 1.336), 0.022, 'verre', 9)
    a.cyl((0.218, 0.020, 1.336), (0.228, 0.020, 1.336), 0.016, 'verre', 9)
    return mouvements(hk416(Arme(c)))


def antichar(c):
    """Grenadier antichar : deux AT4 CS en travers du dos, sangle sur la poitrine."""
    homme(c, sac_eau=False)
    for y, x, s in ((0.045, -0.225, 1), (-0.075, -0.325, 1)):
        at4(Arme(c, 'poitrine', (x, y, 1.300), repere(np.array((0, -0.34 * s, 0.94)), np.array((-1.0, 0, 0)))))
    q = [(-0.17, -0.165, 1.440), (-0.02, -0.125, 1.515), (0.130, -0.070, 1.440), (0.176, 0.040, 1.310), (0.130, 0.160, 1.150), (0.0, 0.215, 1.070), (-0.15, 0.170, 1.040)]
    n = [(-0.5, -0.4, 0.8), (0, -0.2, 1), (0.9, 0, 0.5), (1, 0, 0.1), (0.8, 0.7, 0), (0, 1, 0), (-0.8, 0.7, 0)]
    c.ajouter(*bande(q, n, 0.040, 0.009), SORTES[NOIR], GILET)
    at4(Arme(c, 'outil'))
    return cacher(mouvements(hk416(Arme(c))), 'outil')


FEUILLES = camouflage(FEUILLAGE, 0.10, 2, 0.18)
LANIERES = ('6d7440', '58602f', '7f7a48', '4a4427', '3f4a26', '8b8452')


def camoufle(c, graine):
    """Tenue de tireur : capuche et cape couvertes de lanières, visage peint."""
    tronc(c, FEUILLES)
    bras(c, FEUILLES, '4a4a30', coude=False, ecusson=False)
    jambes(c, FEUILLES, genoux=False)
    tete(c, '55553a', '33331f', yeux='sombres')
    foulard(c, FEUILLES, 1.05)
    A = anneaux('z', [(-0.012, 0, z) for z in (0.880, 0.960, 1.050, 1.150, 1.250, 1.350, 1.425, 1.470)],
                [(0.150, 0.205), (0.146, 0.198), (0.138, 0.186), (0.136, 0.185), (0.142, 0.192), (0.142, 0.202), (0.124, 0.186), (0.098, 0.140)], 18, 2.3)
    c.ajouter(*tube(froisser(A, 0.06, 0.07, 3), (False, False)), FEUILLES, poids_tronc, 85)
    capuche(c, FEUILLES)
    sac_a_dos(c, FEUILLES, h=0.30, l=0.24, p=0.11, tapis=False, x=-0.150)
    g = np.random.default_rng(graine)
    # Lanières semées sur le dos, les épaules, les bras, les cuisses et la capuche.
    t, z = g.uniform(0, 2 * np.pi, 170), g.uniform(0.95, 1.47, 170)
    a, b = (np.interp(z, (0.88, 1.15, 1.35, 1.47), v) for v in ((0.155, 0.140, 0.146, 0.10), (0.210, 0.190, 0.206, 0.145)))
    n = np.stack((np.cos(t), np.sin(t), np.zeros_like(t)), 1)
    garde = (n[:, 0] < 0.55) | (z < 1.05)
    P = np.stack((-0.012 + a * n[:, 0], b * n[:, 1], z), 1)
    filasse(c, P[garde], n[garde], poids_tronc, LANIERES, (0.10, 0.20), graine=graine)
    P = np.stack((-0.28 + g.uniform(-0.01, 0.0, 34), g.uniform(-0.12, 0.12, 34), g.uniform(1.10, 1.44, 34)), 1)
    filasse(c, P, np.tile((-1.0, 0, 0), (34, 1)), poids_tronc, LANIERES, (0.10, 0.20), graine=graine + 1)
    t, z = g.uniform(0.9, 2 * np.pi - 0.9, 46), g.uniform(1.62, 1.80, 46)
    r = np.interp(z, (1.62, 1.72, 1.80), (0.112, 0.118, 0.082))
    n = np.stack((np.cos(t), np.sin(t) * 0.85, np.full_like(t, 0.25)), 1)
    filasse(c, np.stack((-0.006 + r * n[:, 0], r * n[:, 1], z), 1), unite(n), lambda P: rigide('tete', len(P)), LANIERES, (0.07, 0.14), 0.011, graine + 2)
    for s in (1, -1):
        y, t = g.uniform(0.16, 0.62, 34), g.uniform(-0.3, np.pi + 0.3, 34)
        r = np.interp(y, (0.16, 0.46, 0.62), (0.078, 0.057, 0.048))
        n = np.stack((np.cos(t), np.zeros_like(t), np.sin(t)), 1)
        filasse(c, np.stack((-0.010 + r * n[:, 0], s * y, 1.435 + r * n[:, 2]), 1), unite(n + (0, 0.4 * s, 0)), poids_bras if s > 0 else miroir(poids_bras), LANIERES, (0.05, 0.10), 0.012, graine + 3 + s, (0, s * 0.8, -0.35))


def precision(c):
    """Tireur de précision : HK417 à lunette."""
    camoufle(c, 5)
    return mouvements(hk417(Arme(c)), secousses=1)


def elite(c):
    """Tireur d'élite : Hécate II."""
    camoufle(c, 23)
    return mouvements(hecate(Arme(c)), repos=((0.215, -0.130, 1.120), (0.50, 0.62, -0.50)), secousses=1)


def forces_speciales(c):
    """Forces spéciales : casque à coupe haute, jumelles de nuit relevées, écouteurs, barbe, HK416 à réducteur de son."""
    t = camouflage(SOMBRE_FS, 0.10, 13)
    toile = camouflage([('6e6a50', 1.0), ('55573f', 0.40), ('3a3a2e', 0.25)], 0.12, 14, 0.08)
    tronc(c, t)
    bras(c, t, '3a382f', ecusson=False)
    jambes(c, t, cuir=('6b5638', '2a2521'))
    tete(c, PEAU, '2c221a', '33271c')
    foulard(c, uni('4c4d3a', 0.12), 1.04)
    gilet(c, toile, plaque=0.29)
    casque(c, camouflage(SOMBRE_FS, 0.09, 15), lunettes=False, jvn=True, coupe_haute=True)
    ecouteurs(c, NOIR)
    a = Arme(c, 'poitrine')
    a.fil([(0.187, 0.115, 1.250), (0.187, 0.115, 1.262), (0.187, 0.115, 1.305), (0.187, 0.115, 1.316)], (0.012, 0.024, 0.024, 0.012), uni('4a5236', 0.1), 8)
    a.fil([(0.187, -0.115, 1.250), (0.187, -0.115, 1.262), (0.187, -0.115, 1.305), (0.187, -0.115, 1.316)], (0.012, 0.024, 0.024, 0.012), 'gris', 8)
    return mouvements(hk416(Arme(c), silencieux=True, couleur=SABLE), secousses=4)


def incendiaire(c):
    """Spécialiste incendiaire : lance-flammes fabriqué, réservoirs dorsaux, tablier de cuir, cagoule et visière."""
    drap = lambda P, N: lin('6b5c42') * (0.72 + 0.5 * bruit(P, 0.10, 7))[:, None] * (0.45 + 0.55 * marche(P[:, 2], 0.05, 0.7))[:, None]
    cuir = lambda P, N: lin('4a3020') * (0.65 + 0.7 * bruit(P, 0.06, 8))[:, None]
    tronc(c, drap)
    bras(c, drap, '3b2618', ecusson=False)
    jambes(c, drap, cuir=('2c241c', '191614'))
    c.paire(lambda c: c.ajouter(*tube(anneaux('y', [(-0.010, y, 1.435) for y in (0.560, 0.575, 0.640, 0.715)], [(0.050, 0.050), (0.064, 0.064), (0.056, 0.055), (0.044, 0.042)], 11)), cuir, poids_bras))
    A = anneaux('z', [(-0.004, 0, z) for z in (0.620, 0.720, 0.850, 0.960, 1.050, 1.180, 1.300, 1.390)],
                [(0.190, 0.222), (0.172, 0.214), (0.150, 0.208), (0.136, 0.192), (0.128, 0.172), (0.130, 0.176), (0.138, 0.188), (0.128, 0.176)], 18, 2.4)
    c.ajouter(*tube(froisser(A, 0.04, 0.09, 5), (False, False)), cuir, poids_jupe, 85)
    tete(c, PEAU, '3a2c20', yeux=False)
    capuche(c, uni('8a8270', 0.12), 0.95)
    t = np.radians(np.linspace(-62, 62, 9))
    g = np.stack([np.stack((0.004 + r * np.cos(t), r * 0.86 * np.sin(t), np.full(9, z)), 1) for r, z in ((0.108, 1.628), (0.119, 1.630), (0.122, 1.690), (0.118, 1.750), (0.108, 1.752))], 1)
    c.ajouter(*tube(g), uni('2a3034', 0.05), 'tete')
    c.ajouter(*tube(anneaux('z', [(-0.004, 0, z) for z in (1.744, 1.747, 1.764, 1.767)], [(0.106, 0.090), (0.122, 0.103), (0.119, 0.101), (0.102, 0.086)], 16)), SORTES[NOIR], 'tete')
    ceinturon(c, uni('4d4030', 0.1), etui=False)
    for s in (1, -1):
        q = [(0.140, s * 0.085, 1.300), (0.120, s * 0.098, 1.450), (0.030, s * 0.110, 1.506), (-0.060, s * 0.108, 1.500), (-0.150, s * 0.095, 1.430)]
        c.ajouter(*bande(q, [(1, 0, 0.2), (0.8, 0, 0.6), (0.2, 0, 1), (-0.3, 0, 1), (-0.9, 0, 0.5)], 0.050, 0.014), SORTES[NOIR], 'poitrine')
    bouteilles(c)
    p = lance_flammes(Arme(c))
    return mouvements(p, repos=((0.235, -0.105, 1.050), (0.72, 0.52, -0.38)), course=((0.215, -0.085, 1.075), (0.52, 0.62, 0.50)), hanche=True, secousses=0)


def telepilote(c):
    """Télépilote : tablette dans les mains, fusil à la bretelle ; il prend le fusil pour courir et tirer. Drone sur le sac."""
    homme(c, sac_eau=False)
    sac_a_dos(c, SACS, h=0.40, l=0.30, p=0.15, tapis=False)
    quadricoptere(Arme(c, 'poitrine', (-0.475, 0, 1.300), repere(np.array((0, 0, 1.0)), np.array((0, 1.0, 0)))), 0.92)
    a = Arme(c, 'poitrine')
    for y in (0.12, -0.12):
        a.fil([(-0.30, y, 1.52), (-0.31, y, 1.62), (-0.325, y * 1.15, 1.92)], (0.009, 0.007, 0.006), NOIR, 5)
    p = hk416(Arme(c))
    tablette(Arme(c, 'outil'))
    mv = mouvements(p)
    fusil = pendre('arme', (0.060, -0.215, 1.060), (0.16, 0.05, -0.98), (1, 0, 0))
    range_ = pendre('outil', (0.205, -0.125, 1.140), (0.98, 0, 0.18))
    prises = dict(gauche=(-0.005, 0.26, -0.012), libre=True)
    for i, o, d in ((0, (0.320, -0.130, 1.170), (0.86, 0, -0.50)), (4, (0.315, -0.130, 1.150), (0.88, 0, -0.46))):
        mv[i].tenue = ensemble(fusil, tenir(prises, o, d, balance=0.0 if i == 0 else 2.0, os_='outil'))
        mv[i].avant = regard(mv[i].avant, 24)
    mv[1].tenue, mv[2].tenue = ensemble(mv[1].tenue, range_), ensemble(mv[2].tenue, range_)
    mv[3].tenue = ensemble(mv[3].tenue, range_)
    return mv


def regard(avant, tangage):
    """Ajoute à une préparation la tête baissée de `tangage` degrés."""
    def f(R):
        if avant:
            avant(R)
        R[RANG['tete']] = rot('Y', tangage)
    return f


def legionnaire(c):
    """Légionnaire : béret vert, insigne, tenue de l'armée de Terre."""
    homme(c, tete_nue=True, peau=PEAU_MATE)
    beret(c, '2f5136')
    return mouvements(hk416(Arme(c)))

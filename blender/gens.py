# Forces de l'ordre, secours, soignants et civils (E-01) : importé par personnages.py. Mêmes outils que les soldats.
from soldats import *
from gestes import depouille

CIVIL = ((allures.DEBOUT, 10, True), (allures.COURSE, 16, True), (allures.OUVRAGE, 10, True), (allures.MORT, 14, False), (allures.MARCHE, 20, True))


def civil(tenue=None):
    """Attente, course, geste, mort, marche d'un homme sans arme."""
    return [Mouvement(a, n, b, tenue) for a, n, b in CIVIL]


def sanitaire(c):
    """Équipe sanitaire : combinaison étanche à capuche, masque à cartouches, gants épais, bottes, traces de son travail."""
    def toile(P, N):
        t = lin('d9d8d0') * (0.86 + 0.2 * bruit(P, 0.06, 2))[:, None]
        sale = (0.55 * marche(-P[:, 2], -0.75, -0.10) + 0.55 * marche(bruit(P, 0.11, 8), 0.60, 0.85))[:, None]
        t = t * (1 - np.clip(sale, 0, 0.75)) + lin('5a4a38') * np.clip(sale, 0, 0.75)
        s = (bruit(P, 0.07, 12) > 0.74) & (P[:, 0] > 0.0) & (P[:, 2] < 1.40)
        t[s] = lin('5c1c16')
        return t
    tronc(c, toile, 1.06, plis=0.07)
    c.paire(lambda c: manche(c, toile, 1.08))
    c.paire(lambda c: main_ouverte(c, uni('3f6f9a', 0.1)))
    c.paire(lambda c: c.ajouter(*tube(anneaux('y', [(-0.010, y, 1.435) for y in (0.585, 0.595, 0.660, 0.722)], [(0.046, 0.045), (0.065, 0.064), (0.058, 0.057), (0.038, 0.034)], 10)), uni('3f6f9a', 0.1), poids_bras))
    def bas(c):
        jambe(c, toile, 1.06, plis=0.11)
        botte(c, uni('3a4a3a', 0.12), uni('24241f', 0.1), 0.34)
        c.ajouter(*tube(anneaux('z', [(-0.010, 0.100, z) for z in (0.140, 0.185, 0.300, 0.345, 0.350)], [(0.058, 0.052), (0.088, 0.082), (0.095, 0.089), (0.100, 0.094), (0.070, 0.064)], 11)), uni('3a4a3a', 0.12), poids_jambe)
    c.paire(bas)
    tete(c, PEAU, yeux=False)
    capuche(c, toile, 0.70)
    q = [(np.interp(z, [t[0] for t in TRONC], [t[1] for t in TRONC]) * 1.06 - 0.006, 0, z) for z in np.linspace(0.93, 1.44, 9)]
    c.ajouter(*bande(q, (1, 0, 0), 0.014, 0.008), uni('8f8f88', 0), poids_tronc)
    a = Arme(c, 'tete')
    a.fil([(0.060, 0, 1.612), (0.085, 0, 1.620), (0.128, 0, 1.628), (0.140, 0, 1.630)], (0.052, 0.050, 0.034, 0.022), uni('3c4044', 0.05), 10)
    for s in (1, -1):
        a.cyl((0.088, s * 0.044, 1.612), (0.112, s * 0.076, 1.602), 0.029, uni('b0457a', 0.05), 10)
    t = np.radians(np.linspace(-58, 58, 9))
    g = np.stack([np.stack((0.006 + r * np.cos(t), r * 0.84 * np.sin(t), np.full(9, z)), 1) for r, z in ((0.094, 1.655), (0.108, 1.658), (0.110, 1.706), (0.096, 1.710))], 1)
    c.ajouter(*tube(g), uni('7f98a0', 0.05), 'tete')
    c.ajouter(*tube(anneaux('z', [(-0.004, 0, z) for z in (1.674, 1.678, 1.694, 1.698)], [(0.108, 0.090), (0.120, 0.100), (0.120, 0.100), (0.108, 0.090)], 16)), SORTES[NOIR], 'tete')
    A = anneaux('z', [(-0.008, 0, z) for z in (1.018, 1.022, 1.052, 1.056)], [(0.110, 0.160), (0.122, 0.174), (0.121, 0.172), (0.110, 0.160)], 18, 2.3)
    c.ajouter(*tube(A), uni('b9a23c', 0.1), poids_tronc)
    depouille(c)
    return cacher(civil(), 'outil')


BLEU_GN, BLEU_PN = '26324e', '1d2438'


def _agent(c, treillis, toile, marque):
    tronc(c, treillis)
    bras(c, treillis, '1e2024', coude=False)
    jambes(c, treillis, cuir=('1f1f20', '141414'), genou='20242e')
    tete(c, PEAU, '3a2c20', yeux=True)
    gilet(c, toile, plaque=0.31, chargeurs=2, sac_eau=False, sangle='17191f')
    c.ajouter(*pave((-0.180, 0, 1.360), (0.006, 0.210, 0.048), rot('Y', 4)), uni(marque, 0), GILET)
    c.ajouter(*pave((0.196, 0.055, 1.352), (0.006, 0.096, 0.026)), uni(marque, 0), GILET)


def gendarme(c):
    """Gendarme mobile : treillis bleu, gilet, képi souple, bande GENDARMERIE claire."""
    t = lambda P, N: lin(BLEU_GN) * (0.85 + 0.3 * bruit(P, 0.05, 3))[:, None]
    _agent(c, t, uni('1b2233', 0.12), 'd5d8dc')
    casquette(c, '222c46')
    return mouvements(hk416(Arme(c)))


def policier(c):
    """Policier : tenue bleu nuit, gilet, casquette, pistolet-mitrailleur."""
    t = lambda P, N: lin(BLEU_PN) * (0.85 + 0.3 * bruit(P, 0.05, 3))[:, None]
    _agent(c, t, uni('15181f', 0.12), 'e0e2e4')
    casquette(c, '181e30')
    c.ajouter(*tube(anneaux('z', [(-0.004, 0, z) for z in (1.728, 1.730, 1.742, 1.744)], [(0.100, 0.082), (0.1075, 0.0885), (0.1075, 0.0885), (0.100, 0.082)], 16)), uni('d8dade', 0), 'tete')
    return mouvements(ump(Arme(c)), repos=((0.235, -0.115, 1.160), (0.50, 0.50, -0.70)))


def casquette(c, couleur):
    bord = lambda t: 1.722 + 0.0 * t
    A = calotte(0.105, 0.086, 0.088, 1.722, bord, k=4, haut=84)
    c.ajouter(*tube(froisser(A, 0.015, 0.05), (False, True)), uni(couleur, 0.08), 'tete', 80)
    t = np.radians(np.linspace(-58, 58, 9))
    r0, r1 = 0.098, 0.172
    g = np.stack([np.stack((r * np.cos(t) * (1 if r < 0.12 else 1.0), 0.80 * r0 / 0.098 * 0.098 * np.sin(t) * (1.0 if r < 0.12 else 0.92), np.full(9, z) - 0.018 * (r > 0.12) - 0.010 * np.sin(t) ** 2 * (r > 0.12)), 1)
                  for r, z in ((r0, 1.722), (r0, 1.730), (r1, 1.728), (r1, 1.722))], 1)
    c.ajouter(*tube(g), uni(couleur, 0.05), 'tete')


def pompier(c):
    """Sapeur-pompier en tenue de feu : veste et surpantalon à bandes, casque F1 chromé, appareil respiratoire."""
    drap = lambda P, N: lin('1f2734') * (0.8 + 0.4 * bruit(P, 0.06, 3))[:, None]
    tronc(c, drap)
    c.paire(lambda c: manche(c, drap, 1.12))
    c.paire(lambda c: main_ouverte(c, uni('8a6a3a', 0.12)))
    c.paire(lambda c: c.ajouter(*tube(anneaux('y', [(-0.010, y, 1.435) for y in (0.640, 0.650, 0.722)], [(0.046, 0.045), (0.061, 0.060), (0.037, 0.033)], 10)), uni('8a6a3a', 0.12), poids_bras))
    pantalon(c, drap, '16161a', 'b8a030', botte_=False, plis=0.09)
    veste(c, drap, 0.800, 1.470, 1.13, col=drap)
    bandes(c, (0.850, 1.200), k=1.155, l=0.055)
    bandes_membre(c, 'y', (0.360, 0.590), k=1.13, l=0.045)
    bandes_membre(c, 'z', (0.260,), l=0.055, k=1.04)
    tete(c, PEAU, '3a2c20')
    chrome = lambda P, N: lin('b9bec2') * (0.55 + 0.60 * np.clip(N[:, 2:3] * 0.6 + 0.5, 0, 1)) * (0.92 + 0.16 * bruit(P, 0.05))[:, None]
    bord = lambda t: np.interp(np.abs((t + np.pi) % (2 * np.pi) - np.pi), (0.0, 0.85, 1.3, 2.2, np.pi), (1.742, 1.728, 1.640, 1.622, 1.600))
    A = calotte(0.138, 0.118, 0.150, 1.705, bord, -0.008, 18, 6)
    A = np.concatenate((((A[0] - A[0].mean(0)) * (0.88, 0.88, 1) + A[0].mean(0))[None], A))
    c.ajouter(*tube(A, (False, True)), chrome, 'tete', 60)
    q = [(0.120, 0, 1.775), (0.080, 0, 1.826), (0.0, 0, 1.862), (-0.080, 0, 1.834), (-0.140, 0, 1.756)]
    c.ajouter(*fil(q, (0.008, 0.013, 0.014, 0.013, 0.008), 6), chrome, 'tete')
    c.ajouter(*pave((0.136, 0, 1.778), (0.012, 0.050, 0.046), rot('Y', -20), 0.004), uni('a9252a', 0), 'tete')
    t = np.radians(np.linspace(-66, 66, 9))
    g = np.stack([np.stack((0.004 + r * np.cos(t), r * 0.84 * np.sin(t), np.full(9, z)), 1) for r, z in ((0.120, 1.700), (0.132, 1.702), (0.140, 1.756), (0.126, 1.760))], 1)
    c.ajouter(*tube(g), uni('b98a38', 0.05), 'tete')
    a = Arme(c, 'poitrine')
    a.fil([(-0.225, 0, z) for z in (1.030, 1.045, 1.080, 1.440, 1.480, 1.500)], (0.022, 0.052, 0.068, 0.068, 0.050, 0.020), uni('c8a428', 0.08), 12)
    a.pave(-0.180, -0.150, 0.110, 1.06, 1.46, NOIR, 0.008)
    for s in (1, -1):
        q = [(0.158, s * 0.100, 1.180), (0.158, s * 0.096, 1.340), (0.110, s * 0.104, 1.470), (0.030, s * 0.112, 1.512), (-0.060, s * 0.108, 1.505), (-0.150, s * 0.090, 1.430)]
        c.ajouter(*bande(q, [(1, 0, 0), (1, 0, 0.2), (0.7, 0, 0.7), (0.1, 0, 1), (-0.3, 0, 1), (-0.9, 0, 0.4)], 0.044, 0.012), SORTES[NOIR], 'poitrine')
    a.fil([(-0.20, 0.03, 1.50), (-0.10, 0.12, 1.53), (0.10, 0.12, 1.45), (0.17, 0.06, 1.33)], 0.010, NOIR, 6)
    a.pose(pave((0.176, 0.040, 1.300), (0.036, 0.060, 0.070), None, 0.010), NOIR)
    return civil()


def pilote(c):
    """Pilote de chasse éjecté : combinaison verte, pantalon anti-G, gilet de sauvetage, casque à visière relevée."""
    drap = lambda P, N: lin('5b6040') * (0.82 + 0.36 * bruit(P, 0.05, 3))[:, None]
    anti_g = lambda P, N: lin('474b33') * (0.80 + 0.4 * bruit(P, 0.06, 6))[:, None]
    tronc(c, drap)
    c.paire(lambda c: manche(c, drap, 1.04))
    c.paire(lambda c: main_ouverte(c, uni('6a6f4c', 0.12)))
    def bas(c):
        jambe(c, drap, 1.02)
        jambe(c, anti_g, 1.10, z1=0.36, blouse=False)
        botte(c, uni('1c1b19', 0.10), uni('121211', 0.1))
    c.paire(bas)
    c.paire(lambda c: poche(c, 0.030, 0.206, 0.66, (0.130, 0.024, 0.170), anti_g, 'cuisseg'))
    tete(c, PEAU, '3a2c20')
    # Fermeture à glissière, écusson et bandeau de nom.
    q = [(np.interp(z, [t[0] for t in TRONC], [t[1] for t in TRONC]) * 1.02 - 0.004, 0, z) for z in np.linspace(0.93, 1.44, 9)]
    c.ajouter(*bande(q, (1, 0, 0), 0.012, 0.006), uni('2c2c28', 0), poids_tronc)
    # Gilet de sauvetage : deux boudins sur la poitrine et la nuque, brassière et sangles du harnais.
    toile = uni('3f4530', 0.12)
    for s in (1, -1):
        q = [(0.158, s * 0.072, 1.180), (0.176, s * 0.078, 1.270), (0.164, s * 0.092, 1.390), (0.092, s * 0.116, 1.490), (-0.010, s * 0.118, 1.528), (-0.092, s * 0.070, 1.520)]
        c.ajouter(*fil(q, (0.030, 0.046, 0.046, 0.036, 0.034, 0.028), 9), toile, 'poitrine')
        q = [(0.138, s * 0.120, 1.440), (0.150, s * 0.140, 1.300), (0.130, s * 0.166, 1.130), (0.060, s * 0.186, 1.010), (-0.080, s * 0.170, 1.000)]
        c.ajouter(*bande(q, [(1, s * 0.3, 0.2), (1, s * 0.4, 0), (0.8, s * 0.6, 0), (0.3, s, 0), (-0.6, s, 0)], 0.044, 0.010), uni('2f3226', 0.05), poids_tronc)
        c.ajouter(*pave((0.158, s * 0.140, 1.250), (0.014, 0.050, 0.034), None, 0.004), SORTES[ACIER], GILET)
    A = anneaux('z', [(-0.008, 0, z) for z in (1.098, 1.102, 1.146, 1.150)], [(0.118, 0.168), (0.136, 0.188), (0.135, 0.186), (0.118, 0.168)], 18, 2.4)
    c.ajouter(*tube(A), uni('2f3226', 0.08), poids_tronc)
    c.ajouter(*pave((0.140, 0, 1.124), (0.024, 0.070, 0.046), None, 0.006), SORTES[NOIR], GILET)
    for y in (0.105, -0.105):
        poche(c, 0.140, y, 1.060, (0.044, 0.080, 0.090), toile, {'ventre': 0.7, 'bassin': 0.3})
    a = Arme(c, 'poitrine')
    a.fil([(0.205, 0.090, 1.200), (0.205, 0.090, 1.250), (0.200, 0.088, 1.300)], (0.014, 0.014, 0.010), uni('d86a1c', 0.05), 7)
    # Casque de vol : coque claire, visière sombre relevée, écouteurs, masque à oxygène décroché d'un côté.
    coque = uni('c9cac4', 0.10)
    bord = lambda t: np.interp(np.abs((t + np.pi) % (2 * np.pi) - np.pi), (0.0, 0.75, 1.20, 2.1, np.pi), (1.738, 1.728, 1.612, 1.604, 1.590))
    A = calotte(0.134, 0.116, 0.144, 1.700, bord, k=7)
    A = np.concatenate((((A[0] - A[0].mean(0)) * (0.88, 0.88, 1) + A[0].mean(0))[None], A))
    c.ajouter(*tube(A, (False, True)), coque, 'tete', 60)
    t = np.radians(np.linspace(-74, 74, 13))
    g = np.stack([np.stack((-0.002 + r * np.cos(t), r * 0.86 * np.sin(t), np.full(13, z) - 0.010 * np.abs(np.sin(t))), 1)
                  for r, z in ((0.128, 1.742), (0.143, 1.744), (0.138, 1.796), (0.112, 1.832), (0.100, 1.830))], 1)
    c.ajouter(*tube(g), uni('15191d', 0.03), 'tete', 60)
    a = Arme(c, 'tete')
    for s in (1, -1):
        a.cyl((-0.010, s * 0.100, 1.668), (-0.010, s * 0.124, 1.668), 0.044, coque, 12, 0.036)
        a.pose(pave((0.052, s * 0.106, 1.636), (0.030, 0.012, 0.018), None, 0.003), SORTES[ACIER])
    a.fil([(0.060, -0.112, 1.630), (0.096, -0.118, 1.600), (0.112, -0.112, 1.560), (0.106, -0.104, 1.530)], (0.020, 0.036, 0.034, 0.018), uni('2b2f2c', 0.05), 9)
    a.fil([(0.104, -0.104, 1.535), (0.120, -0.110, 1.480), (0.150, -0.100, 1.400), (0.166, -0.060, 1.300)], 0.014, uni('33372f', 0.05), 7)
    return civil()


def ouvrier(c):
    """Ouvrier du génie civil : gilet orange à bandes, casque de chantier, pantalon de travail, gants."""
    toile = lambda P, N: lin('39465a') * (0.8 + 0.4 * bruit(P, 0.05, 3))[:, None]
    chemise = lambda P, N: lin('6d7078') * (0.85 + 0.3 * bruit(P, 0.05, 4))[:, None]
    tronc(c, chemise, bas=toile)
    bras_civils(c, chemise, PEAU_MATE, gant='a08a50')
    pantalon(c, toile, '6b4a2c')
    c.paire(lambda c: poche(c, 0.0, 0.196, 0.70, (0.120, 0.022, 0.150), toile, 'cuisseg'))
    tete(c, PEAU_MATE, '1f1a16', '1f1a16')
    veste(c, uni('d8641c', 0.08), 0.930, 1.470, 1.08, ouverte=chemise)
    bandes(c, (0.985, 1.180), 'dfe25a', k=1.105)
    for s in (1, -1):
        q = [(0.150, s * 0.090, 1.180), (0.148, s * 0.092, 1.340), (0.110, s * 0.098, 1.465), (0.030, s * 0.104, 1.500), (-0.060, s * 0.100, 1.492), (-0.134, s * 0.090, 1.400), (-0.142, s * 0.088, 1.200)]
        c.ajouter(*bande(q, [(1, 0, 0), (1, 0, 0.1), (0.7, 0, 0.7), (0.1, 0, 1), (-0.3, 0, 1), (-1, 0, 0.2), (-1, 0, 0)], 0.044, 0.005), uni('dfe25a', 0.03), 'poitrine')
    casque_chantier(c, 'd9b428')
    ceinturon(c, uni('6b4a2c', 0.1), etui=False)
    return civil()


def mecanicien(c):
    """Mécanicien militaire : combinaison tachée de cambouis, casquette, casque antibruit au cou, outils à la ceinture ;
    le fusil en main."""
    def drap(P, N):
        t = lin('565c42') * (0.80 + 0.40 * bruit(P, 0.05, 3))[:, None]
        # Le cambouis : aux cuisses et sur le ventre, là où il s'essuie les mains.
        k = np.clip((bruit(P, 0.07, 11) - 0.56) * 5, 0, 1) * np.where((P[:, 2] > 0.45) & (P[:, 2] < 1.25) & (P[:, 0] > 0.02), 0.75, 0.25)
        return t * (1 - k)[:, None] + lin('1d1b17') * k[:, None]
    tronc(c, drap)
    c.paire(lambda c: (manche(c, drap, 1.06), main_(c, uni('2f3132', 0.12))))
    c.paire(lambda c: c.ajouter(*tube(anneaux('y', [(-0.010, y, 1.435) for y in (0.655, 0.665, 0.722)], [(0.040, 0.040), (0.051, 0.050), (0.037, 0.033)], 9)), uni('8a7346', 0.12), poids_bras))
    pantalon(c, drap, '2a2622', '171614', botte_=True, plis=0.08)
    veste(c, drap, 0.900, 1.470, 1.075, col=drap)
    for s in (1, -1):
        c.ajouter(*bande([(np.interp(z, [t[0] for t in TRONC], [t[1] for t in TRONC]) * 1.09 - 0.002, s * 0.007, z) for z in np.linspace(0.93, 1.43, 8)], (1, 0, 0), 0.010, 0.006), uni('8f9190', 0), poids_tronc)
        poche(c, 0.128, s * 0.082, 1.330, (0.022, 0.092, 0.100), drap)
        poche(c, 0.020, s * 0.198, 0.690, (0.130, 0.026, 0.165), drap, 'cuisse' + ('g' if s > 0 else 'd'))
    c.ajouter(*pave((0.141, -0.082, 1.392), (0.006, 0.080, 0.018)), uni('2f3326', 0), GILET)              # bande patronymique
    for k, t in enumerate(('22377f', 'e2e4e2', 'b8262c')):
        c.ajouter(*pave((0.012 - 0.022 * k, 0.285, 1.505), (0.022, 0.044, 0.004)), uni(t, 0), poids_bras)
    # Ceinture à outils : clés, tournevis, marteau, chiffon rouge.
    cuir, h = uni('5a3f28', 0.15), {'bassin': 0.8, 'ventre': 0.2}
    A = anneaux('z', [(-0.008, 0, z) for z in (0.985, 0.990, 1.030, 1.035)], [(0.126, 0.178), (0.133, 0.186), (0.131, 0.183), (0.124, 0.174)], 16, 2.4)
    c.ajouter(*tube(A), cuir, {'bassin': 0.6, 'ventre': 0.4}, 40)
    c.ajouter(*pave((0.128, 0, 1.010), (0.012, 0.050, 0.044), None, 0.004), SORTES['gris'], h)
    a = Arme(c, 'bassin')
    a.pose(pave((0.040, 0.200, 0.935), (0.135, 0.044, 0.150), None, 0.010), cuir)
    for k, (x, r, z, t) in enumerate(((0.085, 0.010, 1.085, 'rouge'), (0.058, 0.010, 1.070, 'jaune'), (0.030, 0.008, 1.095, 'gris'), (0.002, 0.009, 1.060, 'gris'))):
        a.fil([(x, 0.202, 0.99), (x, 0.202, z - 0.055), (x, 0.203, z)], (r * 0.7, r, r * 0.9), t, 6)
        if k > 1:                       # la tête d'une clé plate
            a.pose(pave((x, 0.203, z + 0.008), (0.030, 0.009, 0.026), None, 0.004), t)
    a.pose(pave((0.010, -0.200, 0.940), (0.110, 0.042, 0.140), None, 0.010), cuir)
    a.cyl((-0.050, -0.212, 1.045), (-0.062, -0.212, 0.780), 0.012, BOIS, 6)
    a.pose(pave((-0.048, -0.212, 1.060), (0.105, 0.028, 0.030), rot('Y', -3), 0.005), ACIER)
    q = [(-0.105, 0.110, 1.000), (-0.142, 0.112, 0.960), (-0.150, 0.108, 0.860), (-0.140, 0.104, 0.790)]
    c.ajouter(*bande(q, [(-0.4, 0, 1), (-1, 0, 0.2), (-1, 0, 0), (-1, 0, 0)], 0.075, 0.010), uni('8c2f28', 0.2), h)
    tete(c, PEAU, '2c2119', '2c2119')
    casquette(c, '4a5038')
    # Casque antibruit, descendu autour du cou.
    a = Arme(c, 'poitrine')
    t = np.radians(np.linspace(-118, 118, 11))
    a.fil([(-0.022 - 0.088 * math.cos(u), 0.096 * math.sin(u), 1.512 + 0.012 * math.cos(u)) for u in t], 0.0085, NOIR, 6)
    for s in (1, -1):
        d = unite(np.array((0.55, -s * 0.75, 0.10)))
        p = np.array((0.052, s * 0.094, 1.500))
        a.fil([p - d * 0.026, p - d * 0.020, p + d * 0.010, p + d * 0.018], (0.024, 0.036, 0.036, 0.028), 'jaune', 9)
        a.fil([p + d * 0.016, p + d * 0.030], 0.030, NOIR, 9)
    return mouvements(hk416(Arme(c)))


def casque_chantier(c, couleur):
    bord = lambda t: 1.720 + 0.0 * t
    A = calotte(0.124, 0.104, 0.122, 1.718, bord, k=5, haut=86)
    c.ajouter(*tube(A, (False, True)), uni(couleur, 0.05), 'tete', 70)
    B = anneaux('z', [(0.004 + d, 0, z) for d, z in ((0, 1.712), (0.010, 1.714), (0.010, 1.722), (0, 1.728))], [(0.118, 0.100), (0.150, 0.118), (0.150, 0.118), (0.122, 0.102)], 18)
    c.ajouter(*tube(B), uni(couleur, 0.05), 'tete')
    c.ajouter(*fil([(0.112, 0, 1.770), (0.060, 0, 1.828), (0.0, 0, 1.844), (-0.060, 0, 1.828), (-0.112, 0, 1.770)], 0.013, 6), uni(couleur, 0.05), 'tete')


def colon_homme(c):
    """Civil débarqué : blouson, jean, sac de voyage à l'épaule."""
    jean = lambda P, N: lin('3a4f70') * (0.7 + 0.6 * bruit(P, 0.06, 3))[:, None]
    pull = uni('a39c88', 0.12)
    tronc(c, pull, bas=jean)
    blouson = lambda P, N: lin('54452f') * (0.75 + 0.5 * bruit(P, 0.06, 4))[:, None]
    bras_civils(c, blouson, PEAU, k=1.06)
    pantalon(c, jean, '4a3626')
    veste(c, blouson, 0.920, 1.480, 1.10, col=blouson, ouverte=pull)
    tete(c, PEAU, '4a3524', '4a3524')
    cheveux(c, '4a3524')
    sac = uni('4b5a48', 0.12)
    a = 'bassin'
    c.ajouter(*fil([(-0.24, -0.255, 0.98), (-0.22, -0.255, 0.98), (0.18, -0.255, 0.98), (0.20, -0.255, 0.98)], (0.09, 0.115, 0.115, 0.09), 12), sac, a, 60)
    q = [(-0.12, -0.250, 1.09), (-0.14, -0.120, 1.32), (-0.06, 0.060, 1.500), (0.05, 0.090, 1.505), (0.135, -0.020, 1.32), (0.10, -0.250, 1.09)]
    c.ajouter(*bande(q, [(-0.6, -0.6, 0), (-1, 0, 0.2), (-0.2, 0, 1), (0.3, 0, 1), (1, 0, 0.2), (0.6, -0.6, 0)], 0.040, 0.006), uni('3a463a', 0.1), poids_tronc)
    return civil()


def colon_femme(c):
    """Civile débarquée : manteau court, foulard, sac à dos, cheveux longs."""
    toile = lambda P, N: lin('4b4a52') * (0.8 + 0.4 * bruit(P, 0.05, 3))[:, None]
    manteau = lambda P, N: lin('7d3f38') * (0.78 + 0.44 * bruit(P, 0.06, 5))[:, None]
    tronc(c, uni('c9c0a8', 0.08), femme=True, bas=toile)
    bras_civils(c, manteau, PEAU, k=0.90)
    pantalon(c, toile, '3a2a22', femme=True)
    veste(c, manteau, 0.780, 1.480, 1.10, col=None, femme=True, ouverte=uni('c9c0a8', 0.08))
    foulard(c, uni('b08a3c', 0.15), 0.94)
    tete(c, PEAU, '5a3a22')
    cheveux(c, '5a3a22', longs=0.26)
    sac_a_dos(c, uni('46566a', 0.12), h=0.36, l=0.27, p=0.14, tapis=True, x=-0.150)
    return civil()


def soignant(c):
    """Personnel de santé : tunique et pantalon verts, masque, charlotte, stéthoscope."""
    bleu = lambda P, N: lin('4f9298') * (0.85 + 0.3 * bruit(P, 0.05, 3))[:, None]
    tronc(c, bleu, femme=True)
    bras_civils(c, bleu, PEAU, courtes=True, k=0.92)
    pantalon(c, bleu, 'd8d8d4', 'c4c4c0', femme=True)
    veste(c, bleu, 0.830, 1.465, 1.06, femme=True)
    tete(c, PEAU, '3a281c')
    masque(c)
    bord = lambda t: np.interp(np.abs((t + np.pi) % (2 * np.pi) - np.pi), (0.0, 1.0, 1.6, np.pi), (1.745, 1.728, 1.690, 1.650))
    A = calotte(0.116, 0.096, 0.122, 1.705, bord, -0.010, 16, 5)
    A = np.concatenate((((A[0] - A[0].mean(0)) * (0.86, 0.86, 1) + A[0].mean(0))[None], A))
    c.ajouter(*tube(froisser(A, 0.06, 0.03), (False, True)), uni('6aa6ac', 0.08), 'tete', 85)
    q = [(0.150, 0.045, 1.290), (0.140, 0.062, 1.390), (0.070, 0.082, 1.490), (-0.030, 0.076, 1.520), (-0.066, 0, 1.522), (-0.030, -0.076, 1.520), (0.070, -0.082, 1.490), (0.140, -0.058, 1.390), (0.150, -0.045, 1.300)]
    c.ajouter(*fil(q, 0.0065, 5), SORTES[NOIR], poids_tronc, 100)
    c.ajouter(*fil([(0.148, 0.045, 1.275), (0.160, 0.045, 1.275)], 0.018, 9), SORTES['gris'], poids_tronc)
    c.ajouter(*pave((0.146, -0.070, 1.330), (0.008, 0.050, 0.066)), uni('e6e6e2', 0), poids_tronc)
    return civil()


def milicien(c):
    """Milicien : veste de chasse, bonnet, brassard tricolore, cartouchière, fusil de chasse."""
    toile = lambda P, N: lin('4f5238') * (0.75 + 0.5 * bruit(P, 0.06, 3))[:, None]
    jean = lambda P, N: lin('3f4654') * (0.7 + 0.6 * bruit(P, 0.06, 3))[:, None]
    pull = uni('7a3428', 0.12)
    tronc(c, pull, bas=jean)
    c.paire(lambda c: (manche(c, toile, 1.08), main_(c, uni(PEAU, 0.05))))
    pantalon(c, jean, '3f4a30', '23241c', botte_=True)
    veste(c, toile, 0.880, 1.475, 1.10, col=toile, ouverte=pull)
    for s in (1, -1):
        poche(c, 0.118, s * 0.090, 0.985, (0.030, 0.100, 0.110), toile, poids_tronc)
    tete(c, PEAU, '4a3a2a', '6a5a48')
    A = calotte(0.108, 0.090, 0.106, 1.716, lambda t: 1.706 + 0.0 * t, k=5, haut=84)
    c.ajouter(*tube(froisser(A, 0.03, 0.03), (False, True)), uni('3a3f36', 0.15), 'tete', 80)
    c.ajouter(*tube(anneaux('z', [(-0.004, 0, z) for z in (1.698, 1.702, 1.732, 1.736)], [(0.100, 0.084), (0.112, 0.094), (0.112, 0.094), (0.102, 0.086)], 16)), uni('30342d', 0.15), 'tete')
    for k, t in enumerate(('22377f', 'e2e4e2', 'b8262c')):
        y = 0.285 + 0.024 * k
        c.ajouter(*tube(anneaux('y', [(-0.010, y + d, 1.435) for d in (-0.012, -0.0119, 0.0119, 0.012)], [(0.060, 0.060), (0.075, 0.076), (0.075, 0.076), (0.060, 0.060)], 11)), uni(t, 0.05), poids_bras)
    q = [(0.140, 0.110, 1.430), (0.156, 0.030, 1.300), (0.146, -0.070, 1.170), (0.090, -0.180, 1.080)]
    c.ajouter(*bande(q, [(1, 0.2, 0.2), (1, 0, 0), (1, -0.2, 0), (0.6, -0.8, 0)], 0.050, 0.008), uni('4a3020', 0.1), poids_tronc)
    for k in np.linspace(0.12, 0.88, 9):
        p = np.array([np.interp(k, (0, 0.35, 0.7, 1), [v[i] for v in q]) for i in range(3)]) + (0.014, 0, 0)
        c.ajouter(*fil([p - (0, 0.010, 0.026), p + (0, 0.010, 0.026)], 0.009, 6), uni('a8322a', 0.05), poids_tronc)
    return mouvements(fusil_de_chasse(Arme(c)), repos=((0.225, -0.115, 1.130), (0.50, 0.62, -0.50)), secousses=1)


def blesse(c):
    """Blessé : tête et jambe bandées, bras gauche en écharpe, vêtements tachés."""
    def taches(h, g):
        def f(P, N):
            t = lin(h) * (0.75 + 0.5 * bruit(P, 0.06, g))[:, None]
            t[bruit(P, 0.08, g + 5) > 0.74] = lin('4c1512')
            return t
        return f
    chemise, toile = taches('9a9688', 3), taches('46505e', 4)
    tronc(c, chemise, bas=toile)
    bras_civils(c, chemise, PEAU, courtes=True)
    pantalon(c, toile, '3a2c22')
    veste(c, chemise, 0.880, 1.465, 1.06)
    tete(c, 'c2a08a', '3a2a1e')
    cheveux(c, '3a2a1e')
    gaze = lambda P, N: np.where((bruit(P, 0.05, 9) > 0.70)[:, None], lin('7a2018'), lin('d8d4c6') * (0.85 + 0.2 * bruit(P, 0.02))[:, None])
    c.ajouter(*tube(anneaux('z', [(-0.004 + 0.010 * (z - 1.72) / 0.03, 0, z) for z in (1.698, 1.702, 1.756, 1.762)], [(0.098, 0.080), (0.111, 0.090), (0.108, 0.088), (0.092, 0.074)], 16)), gaze, 'tete')
    c.ajouter(*tube(anneaux('z', [(0.000, 0.097, z) for z in (0.590, 0.594, 0.700, 0.704)], [(0.080, 0.074), (0.092, 0.084), (0.096, 0.088), (0.082, 0.076)], 13)), gaze, poids_jambe)
    c.ajouter(*tube(anneaux('y', [(-0.010, y, 1.435) for y in (0.395, 0.405, 0.560, 0.700, 0.712)], [(0.054, 0.056), (0.064, 0.074), (0.062, 0.072), (0.054, 0.060), (0.044, 0.048)], 11)), gaze, poids_bras)
    q = [(0.125, 0.030, 1.200), (0.120, 0.075, 1.400), (0.030, 0.088, 1.505), (-0.060, 0.050, 1.520), (-0.060, -0.050, 1.520), (0.030, -0.088, 1.505), (0.120, -0.060, 1.400), (0.145, 0.010, 1.190)]
    c.ajouter(*bande(q, [(1, 0, 0.1), (1, 0, 0.3), (0.2, 0.3, 1), (-0.6, 0, 1), (-0.6, 0, 1), (0.2, -0.3, 1), (1, 0, 0.3), (1, 0, 0)], 0.045, 0.007), gaze, poids_tronc)

    def echarpe(R, Q, t):
        i = RANG['poitrine']
        Rm = R[i] @ rot_main('g', (0.35, -0.94, 0.0), (0.2, 0.05, 0.98))
        plier(R, Q, 'g', Q[i] + R[i] @ (np.array((0.205, 0.075, 1.170)) - JOINT['poitrine']), Rm, np.array((-0.2, 0.75, -0.6)))
    return civil(echarpe)

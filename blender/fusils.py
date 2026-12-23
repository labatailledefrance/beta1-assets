# Fusils et pistolet vus seuls (E-01) : HK416F et ses variantes, HK417, SCAR-H PR, Hécate II, fusil de chasse,
# Glock 17. Importé par armement.py ; repère et unités de mecanique.py (décimètres, origine à la poignée).
from mecanique import *

Z = 0.62        # axe du canon des HK, au-dessus de la poignée


# ---------------------------------------------------------------------------
# Pièces communes.


def poignee_pistolet(sorte='poignee', coupes=((0.02, 0.07, -8, 0.27, 0.115), (-0.05, -0.10, -14, 0.225, 0.130), (-0.12, -0.30, -17, 0.205, 0.145),
                                               (-0.21, -0.58, -18, 0.215, 0.150), (-0.29, -0.84, -18, 0.235, 0.150), (-0.33, -0.98, -18, 0.255, 0.145))):
    membre(courbe(coupes, 11), sorte, 'poignee', r=0.115, k=3, ch=0.02, pas=2)


def detente(x=0.36, z=0.05, L=0.27, sorte='noir'):
    t = np.linspace(0, 1, 6)
    pontet([(x + 0.03 * math.sin(3.0 * k) + 0.085 * k ** 3, z - L * k) for k in t], 0.045, 0.038, sorte, coins=False)


def sous_garde(x0, x1, z0, z1, creux, sorte='noir', e=0.030, l=0.075):
    P = np.array([(x0, z0), (x0 + 0.05, z0 - (z0 - creux) * 0.72), (x0 + 0.13, creux), (x1 - 0.12, creux), (x1 - 0.04, creux + (z1 - creux) * 0.25), (x1, z1)])
    s = cumul(np.linalg.norm(np.diff(P, axis=0), axis=1)); u = np.linspace(0, s[-1], 11)
    pontet(np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], 1), e, l, sorte)


def viseur_ferme(x, z, sorte='noir'):
    """Point rouge à tube fermé sur son embase de rail, long de 83 mm ; `z` : dessus du rail."""
    a = z + 0.40
    fut([(x - 0.27, 0.125, z - 0.03, z + 0.05), (x + 0.27, 0.125, z - 0.03, z + 0.05)], sorte, 'embase-viseur', r=0.03)
    fut([(x - 0.20, 0.095, z + 0.03, a - 0.10), (x + 0.20, 0.095, z + 0.03, a - 0.10)], sorte, 'pied-viseur', r=0.03)
    boulon(x, z + 0.005, -0.125, 0.055, 'acier', 0.035)
    rond([(x - 0.36, 0.150), (x - 0.415, 0.158), (x - 0.415, 0.186), (x - 0.40, 0.198), (x - 0.22, 0.198), (x - 0.20, 0.186), (x + 0.20, 0.186), (x + 0.22, 0.198), (x + 0.40, 0.198), (x + 0.415, 0.186), (x + 0.415, 0.158), (x + 0.36, 0.150)],
         sorte, a, n=24, plan='tube-viseur')
    lentille(x + 0.36, 0.152, a); lentille(x - 0.36, 0.152, a, sens=-1)
    tourne((x + 0.03, 0, a), (0, -1, 0.15), [(0.10, 0.115), (0.235, 0.115), (0.25, 0.10), (0.25, 0.0)], sorte, 16, 'pile-viseur', (0, 0), creneaux={1: 0.108})
    tourne((x + 0.03, 0, a), (0, 0.1, 1), [(0.10, 0.070), (0.245, 0.070), (0.255, 0.060), (0.255, 0.0)], sorte, 12, 'tourelle-viseur', (0, 0))


def lunette(x0, x1, z, r=0.15, objectif=0.28, oculaire=0.21, sorte='noir', plan='lunette', embase=None):
    """Lunette de tir de x0 (oculaire) à x1 (objectif), axe en `z` ; `embase` : dessus du rail où elle est posée."""
    L = x1 - x0
    p = lambda k: x0 + L * k
    rond([(p(0.02), oculaire * 0.80), (p(0), oculaire * 0.84), (p(0), oculaire * 0.95), (p(0.012), oculaire), (p(0.05), oculaire), (p(0.055), oculaire * 0.955), (p(0.065), oculaire * 0.955), (p(0.07), oculaire),
          (p(0.17), oculaire), (p(0.21), r * 1.12), (p(0.27), r * 1.12), (p(0.275), r), (p(0.62), r), (p(0.74), objectif * 0.93), (p(0.78), objectif), (p(0.985), objectif), (p(1), objectif * 0.96), (p(1), objectif * 0.86), (p(0.97), objectif * 0.84)],
         sorte, z, n=28, plan=plan)
    lentille(p(0.97), objectif * 0.85, z, n=28); lentille(p(0.02), oculaire * 0.81, z, sens=-1, n=28)
    c = p(0.44)
    fut([(c - 0.20, r * 1.12, z - r * 1.12, z + r * 1.12), (c + 0.20, r * 1.12, z - r * 1.12, z + r * 1.12)], sorte, plan + '-bloc', r=r * 0.6, k=3)
    for d, h, rr in (((0, 0, 1), 0.23, 0.125), ((0, -1, 0), 0.21, 0.115), ((0, 1, 0), 0.19, 0.115)):
        tourne((c, 0, z), d, [(r, rr * 0.86), (r * 1.25, rr * 0.86), (r * 1.25, rr), (r + h - 0.015, rr), (r + h, rr * 0.88), (r + h, 0.0)], 'molette', 24, f'{plan}-tourelle-{rr:.3f}', (1, 3), peint=True)
    if embase is not None:
        for q in (0.315, 0.575):
            x = p(q)
            fut([(x - 0.09, 0.155, embase - 0.04, embase + 0.05), (x + 0.09, 0.155, embase - 0.04, embase + 0.05)], sorte, plan + '-pince')
            fut([(x - 0.075, 0.10, embase + 0.04, z - r * 0.6), (x + 0.075, 0.10, embase + 0.04, z - r * 0.6)], sorte, plan + '-pied')
            rond([(x - 0.085, r * 0.98), (x - 0.085, r * 1.18), (x + 0.085, r * 1.18), (x + 0.085, r * 0.98)], sorte, z, n=24, plan=plan + '-collier')
            for y in (1, -1):
                tourne((x, y * (r * 1.12), z), (0, 0, 1), [(-0.045, 0.0), (-0.045, 0.040), (0.045, 0.040), (0.045, 0.0)], 'acier', 8, plan + '-vis', (0, 0))
            tourne((x, 0.155, embase + 0.005), (0, 1, 0), [(0, 0.055), (0.035, 0.055), (0.045, 0.045), (0.045, 0.0)], 'acier', 6, plan + '-ecrou', (0, 0))


def bipied(x, z, L, ecart=0.30, avance=0.10, sorte='noir', pied='gomme', tige='acier'):
    """Bipied ouvert, jambes télescopiques, patins de caoutchouc ; tête sous le rail en `z`."""
    fut([(x - 0.13, 0.115, z - 0.13, z + 0.02), (x + 0.13, 0.115, z - 0.13, z + 0.02)], sorte, 'tete-bipied', r=0.03)
    tourne((x, -0.17, z - 0.17), (0, 1, 0), [(0, 0.0), (0, 0.055), (0.34, 0.055), (0.34, 0.0)], 'acier', 10, 'axe-bipied', (0, 0))
    for s in (1, -1):
        a = np.array((x, s * 0.13, z - 0.17)); b = np.array((x + avance, s * ecart, z - L)); d = b - a
        q = lambda k: a + d * k
        A = [(0.0, 0.062), (0.03, 0.070), (0.50, 0.066), (0.52, 0.074), (0.58, 0.074), (0.60, 0.050)]
        n = float(np.linalg.norm(d))
        tourne(a, d, [(0, 0.0)] + [(k * n, r) for k, r in A] + [(0.60 * n, 0.0)], sorte, 12, 'jambe-bipied', (1, 3), peint=False)
        tourne(q(0.58), d, [(0, 0.040), (0.36 * n, 0.040)], tige, 10, 'tige-bipied', (1, 3))
        tourne(q(0.92), d, [(0, 0.0), (0, 0.058), (0.05 * n, 0.080), (0.075 * n, 0.080), (0.08 * n, 0.060), (0.08 * n, 0.0)], pied, 12, 'pied-bipied', (1, 3))


# ---------------------------------------------------------------------------
# HK416F, sa version à lance-grenades, sa version silencieuse, HK417.


def carcasse_hk(garde, calibre=1.0):
    """Boîtier, culasse, commandes, poignée et sous-garde ; `garde` : bout du garde-main ; `calibre` : 1 en 5,56, plus long
    et plus haut en 7,62."""
    m = 0.68 * calibre                  # longueur du puits de chargeur
    p = 0.56 + m                        # son bord avant
    av = p + 0.20                       # bout du boîtier
    # Boîtier inférieur : tour arrière, corps, puits évasé.
    fut([(-0.53, 0.165, 0.36, 0.80, 0.14), (-0.40, 0.165, 0.33, 0.80, 0.14)], 'noir', 'tour', k=4)
    fut([(-0.44, 0.125, 0.14, 0.49), (-0.10, 0.125, 0.03, 0.49), (0.50, 0.125, 0.01, 0.49), (0.60, 0.150, -0.02, 0.49), (0.64, 0.152, -0.16, 0.49), (p - 0.03, 0.152, -0.19, 0.49), (p, 0.150, 0.02, 0.49)],
        'carcasse', 'bas', r=0.035, ch=0.010)
    fut([(0.575, 0.166, -0.235, -0.150), (p - 0.005, 0.166, -0.265, -0.180)], 'carcasse', 'levre', r=0.04)
    # Boîtier supérieur.
    fut([(-0.50, 0.150, 0.49, 0.86, 0.10), (-0.30, 0.158, 0.47, 0.88, 0.09), (av - 0.12, 0.158, 0.47, 0.88, 0.09), (av, 0.175, 0.44, 0.88, 0.11)], 'carcasse', 'haut', k=3)
    rail(-0.50, garde, 0.885, 'noir')
    # Levier d'armement et ses oreilles.
    fut([(-0.68, 0.225, 0.80, 0.885), (-0.60, 0.245, 0.80, 0.885), (-0.52, 0.10, 0.80, 0.885)], 'noir', 'armement', r=0.03)
    # Côté droit : volet d'éjection, sa charnière, déflecteur, pousse-culasse.
    for x0, x1, z0, z1, e in ((0.36, p - 0.06, 0.525, 0.745, 0.014),):
        plat([(x0, z0), (x1, z0), (x1, z1 - 0.03), (x1 - 0.03, z1), (x0 + 0.03, z1), (x0, z1 - 0.03)], -0.156, -0.156 - e, 'acier', 'volet')
        barre((x0 - 0.03, -0.166, z0 - 0.012), (x1 + 0.03, -0.166, z0 - 0.012), 0.014, 'acier', 6)
    fut([(0.20, 0.010, 0.52, 0.72), (0.31, 0.040, 0.50, 0.74), (0.34, 0.038, 0.50, 0.74)], 'carcasse', 'deflecteur', y=-0.165, r=0.02)
    tourne((-0.02, -0.12, 0.62), (-0.62, -0.78, 0), [(0, 0.075), (0.12, 0.075), (0.125, 0.058), (0.19, 0.058), (0.20, 0.048), (0.20, 0.0)], 'noir', 14, 'pousse-culasse', (0, 0))
    # Commandes : sélecteur des deux côtés, arrêtoirs, goupilles.
    for s in (1, -1):
        boulon(0.03, 0.245, s * 0.124, 0.062, 'noir', 0.030, 14, False)
        plat([(0.00, 0.215), (0.06, 0.205), (0.24, 0.225), (0.25, 0.250), (0.06, 0.285), (0.00, 0.275)], s * 0.150, s * 0.182, 'noir', f'selecteur-{s}')
        for x, z in ((0.19, 0.245), (0.43, 0.175)):
            boulon(x, z, s * 0.124, 0.024, 'acier', 0.008)
        boulon(-0.32, 0.395, s * 0.124, 0.040, 'acier', 0.012)
        boulon(p - 0.09, 0.365, s * 0.150, 0.040, 'acier', 0.012)
        plat([(0.50, 0.20), (0.62, 0.20), (0.62, 0.29), (0.50, 0.29)], s * 0.145, s * 0.180, 'noir', f'arretoir-{s}')
    plat([(0.50, 0.33), (0.58, 0.31), (0.60, 0.52), (0.565, 0.60), (0.49, 0.60), (0.47, 0.50)], 0.128, 0.176, 'noir', 'arretoir-culasse')
    poignee_pistolet()
    sous_garde(0.14, 0.60, 0.01, -0.10, -0.30)
    detente()
    return p, av


def crosse_hk(joue=False):
    """Crosse réglable sur son tube, plaque de couche ; `joue` : appui-joue relevé des fusils de précision."""
    rond([(-0.50, 0.146), (-1.60, 0.146)], 'noir', Z, plan='tube-crosse')
    rond([(-0.53, 0.16), (-0.53, 0.185), (-0.60, 0.185), (-0.60, 0.16)], 'acier', Z, n=16, plan='ecrou-crosse', pas=(0, 0), creneaux={1: 0.172, 2: 0.172})
    fut([(-1.22, 0.175, 0.40, 0.81, 0.12), (-1.40, 0.190, 0.36, 0.83, 0.12), (-1.85, 0.195, 0.30, 0.845, 0.10), (-2.25, 0.190, 0.07, 0.85, 0.08), (-2.70, 0.180, -0.32, 0.85, 0.07), (-2.96, 0.175, -0.52, 0.845, 0.07)],
        'crosse', 'crosse', k=3, ch=0.02)
    fut([(-2.955, 0.170, -0.53, 0.850, 0.09), (-3.02, 0.178, -0.55, 0.850, 0.10), (-3.10, 0.160, -0.52, 0.82, 0.12)], 'gomme', 'couche', k=3, ch=0.02)
    fut([(-1.62, 0.060, 0.17, 0.33), (-2.02, 0.060, 0.14, 0.30)], 'noir', 'levier-crosse', r=0.03)
    for s in (1, -1):
        tourne((-2.55, s * 0.17, 0.42), (0, s, 0), [(0, 0.075), (0.030, 0.075), (0.032, 0.050), (0.012, 0.045), (0.012, 0.0)], 'acier', 14, 'oeillet', (0, 0))
    if joue:
        fut([(-1.45, 0.150, 0.80, 0.97, 0.10), (-1.55, 0.165, 0.80, 1.02, 0.11), (-2.45, 0.165, 0.80, 1.02, 0.11), (-2.55, 0.150, 0.80, 0.97, 0.10)], 'polymere', 'joue', k=3)


def garde_main(x0, x1, w=0.255, zb=0.30, zh=0.875):
    """Garde-main octogonal percé d'ouïes, un rail sur chaque face."""
    fut([(x0, w, zb, zh, 0.13), (x1, w, zb, zh, 0.13)], 'garde-main', 'garde-main', k=1, ch=0.015)
    for s in (1, -1):
        rail(x0 + 0.10, x1 - 0.03, 0.585, 'noir', s * (w + 0.012), (0, s, 0), base=0.02)
    rail(x0 + 0.10, x1 - 0.03, zb - 0.012, 'noir', 0.0, (0, 0, -1), base=0.02)


def poignee_avant(x, z):
    """Poignée verticale à rainures, serrée sur le rail du dessous."""
    fut([(x - 0.21, 0.135, z - 0.10, z + 0.02), (x + 0.21, 0.135, z - 0.10, z + 0.02)], 'polymere', 'pince-avant', r=0.03)
    p = [(0.08, 0.0), (0.08, 0.150), (0.16, 0.140)]
    for k in range(7):
        s = 0.22 + 0.075 * k
        p += [(s, 0.140), (s + 0.012, 0.130), (s + 0.040, 0.130), (s + 0.052, 0.140)]
    p += [(0.80, 0.142), (0.86, 0.155), (0.93, 0.155), (0.95, 0.140), (0.95, 0.0)]
    tourne((x, 0, z), (0, 0, -1), p, 'polymere', 18, 'poignee-avant', (0, 0))
    tourne((x, 0, z), (0, 0, -1), [(0.08, 0.14), (0.93, 0.15), (0.95, 0.0)], 'polymere', 8, 'poignee-avant-loin', (1, 1)); NAPPES[-1].loin = True


def hausse_guidon(xh, xg, z=0.92):
    """Organes de visée rabattus : œilleton à l'arrière, guidon à l'avant."""
    fut([(xh - 0.16, 0.115, z - 0.02, z + 0.07), (xh + 0.16, 0.115, z - 0.02, z + 0.07)], 'noir', 'hausse', r=0.02)
    tourne((xh + 0.02, -0.075, z + 0.10), (0, 1, 0), [(0, 0.0), (0, 0.06), (0.15, 0.06), (0.15, 0.0)], 'noir', 12, 'tambour', (0, 0))
    fut([(xg - 0.17, 0.115, z - 0.02, z + 0.06), (xg + 0.17, 0.115, z - 0.02, z + 0.06)], 'noir', 'guidon', r=0.02)
    fut([(xg - 0.12, 0.050, z + 0.05, z + 0.12), (xg + 0.15, 0.080, z + 0.05, z + 0.13)], 'noir', 'guidon-2', r=0.02)


def cache_flamme(x0, x1, r=0.105, ame=0.034, z=Z):
    tourne((0, 0, z), (1, 0, 0), [(x0, 0.075), (x0 + 0.02, r), (x0 + 0.10, r), (x0 + 0.105, r * 0.93), (x1 - 0.02, r * 0.93), (x1, r * 0.80), (x1, ame), (x1 - 0.25, ame), (x1 - 0.25, 0.0)], 'cache-flamme', 20, 'cache-flamme', (1, 2), peint=True)


def silencieux(x0, x1, r, z=Z, sorte='silencieux'):
    rond([(x0, 0.08), (x0, r * 0.86), (x0 + 0.03, r), (x0 + 0.24, r), (x0 + 0.25, r * 0.95), (x0 + 0.29, r * 0.95), (x0 + 0.30, r), (x1 - 0.05, r), (x1, r * 0.88), (x1, 0.045), (x1 - 0.2, 0.045), (x1 - 0.2, 0.0)], sorte, z, n=28, plan='silencieux')


def chargeur_556(x, z=-0.12):
    """Chargeur de trente coups en polymère, courbe, nervuré, talon saillant."""
    C = [(x, z + 0.06, 1, 0.300, 0.112), (x + 0.012, z - 0.18, 3, 0.300, 0.112), (x + 0.045, z - 0.50, 7, 0.300, 0.112), (x + 0.105, z - 0.86, 11, 0.300, 0.112), (x + 0.185, z - 1.20, 15, 0.300, 0.112), (x + 0.205, z - 1.27, 15.5, 0.300, 0.112)]
    membre(courbe(C, 12), 'chargeur', 'chargeur', r=0.035, k=2, ch=0.0, pas=3)
    membre([(x + 0.198, z - 1.245, 15.5, 0.335, 0.140), (x + 0.216, z - 1.31, 15.5, 0.345, 0.142), (x + 0.236, z - 1.375, 15.5, 0.330, 0.135)], 'polymere', 'talon', r=0.05, ch=0.012)


def dessin_carcasse(p, texte_, serie):
    def f(t, q):
        x, y, z = q.T
        cote = np.abs(y) > 0.115
        t.trait(z - 0.478, NOIR_ARME * 0.35, 0.004, 0.9, cote)
        # Puits de chargeur : nervures ; numéro et calibre gravés à gauche, repères du sélecteur.
        t.trait(np.abs(boite(x, z, 0.655, p - 0.06, -0.13, 0.30, 0.03)), NOIR_ARME * 0.55, 0.004, 0.7, cote)
        for k, mots in enumerate((*texte_.split('/'), serie)):
            graver(t, q, mots, 0.050 if k < 1 else 0.038, p - 0.09, 0.215 - 0.075 * k, 1)
        graver(t, q, serie, 0.036, 0.70, 0.090, -1)
        for a, b, c in ((0.10, 0.325, BLANC_MARQUE), (0.225, 0.300, ROUGE_FR), (0.02, 0.355, ROUGE_FR)):
            t.pose(np.where(cote, np.hypot(x - a, z - b) - 0.011, 1.0), c, 0.8)
        poussiere(t, q, 2101, 0.05)
    return f


def dessin_garde_main(x0, x1):
    def f(t, q):
        x, y, z = q.T
        # Ouïes ovales des quatre pans coupés, entre les rails.
        biais = (np.abs(y) > 0.135) & ((z > 0.76) | (z < 0.42))
        u = (x - x0 - 0.20) % 0.30 - 0.15
        d = np.hypot(np.maximum(np.abs(u) - 0.055, 0), np.minimum(np.abs(np.abs(y) - 0.190), 9) * 1.3) - 0.032
        d = np.where(biais & (x > x0 + 0.14) & (x < x1 - 0.12), d, 1.0)
        t.pose(d - 0.008, NOIR_ARME * 1.35, 0.6)
        t.pose(d, NOIR_ARME * 0.22)
    return f


def dessin_chargeur(t, q):
    x, y, z = q.T
    s = z - 0.10 * (x - 0.9)
    dans = np.maximum(-0.21 - s + 0.0, 0) * 0 + np.where((s < -0.36) & (s > -1.30), 0.0, 1.0)
    u = (s + 0.36) % 0.155 - 0.0775
    t.trait(np.where(dans > 0, 1.0, u), POLYMERE * 0.45, 0.012, 0.85)
    t.trait(np.where(dans > 0, 1.0, u - 0.022), POLYMERE * 1.6, 0.005, 0.5)
    t.trait(np.where((np.abs(y) > 0.1) & (s > -1.30), np.abs(x - 0.86 - 0.10 * s ** 2) - 0.19, 1.0), POLYMERE * 0.55, 0.005, 0.6)


def dessin_crosse(t, q):
    x, y, z = q.T
    c = np.abs(y) > 0.10
    t.trait(np.where(c, boite(x, z, -2.85, -1.55, 0.36, 0.74, 0.08), 1.0), POLYMERE * 0.5, 0.006, 0.7)
    t.trait(np.where(c, z - 0.03 - 0.42 * (x + 2.95) / 1.0, 1.0) + np.where(x > -2.30, 1.0, 0.0), POLYMERE * 0.6, 0.005, 0.5)


def peindre_cache_flamme(q, flou):
    """Fentes d'un cache-flamme ; q = (abscisse, rayon, angle)."""
    x, r, a = q.T
    t = Toile(len(q), ACIER * 0.85, flou)
    t.eclat(0.05 * bruit(q * 6.0, 2203))
    m = x.max()
    u = (a / (2 * math.pi) * 5) % 1 - 0.5
    d = np.maximum(np.abs(u) * 2 * math.pi / 5 * 0.1 - 0.020, np.abs(x - m + 0.20) - 0.105)
    t.pose(np.where(r > 0.07, d, 1.0), np.array((12, 12, 13)) / 255)
    t.pose(np.where(r < 0.06, -1.0, 1.0), np.array((10, 10, 11)) / 255)
    t.eclat(-0.35 * np.clip((x - m + 0.12) / 0.12, 0, 1) * (r > 0.06))
    return t.c


peindre_cache_flamme.usure = (NU, 0.45)


def peintres_hk(p, garde, texte_, serie, couleur=NOIR_ARME):
    return {**communs(), 'carcasse': matiere(couleur, 2210, dessin_carcasse(p, texte_, serie)), 'garde-main': matiere(NOIR_ARME, 2220, dessin_garde_main(*garde)),
            'crosse': matiere(POLYMERE, 2230, dessin_crosse, usure=(POLYMERE * 1.7, 0.5), grain=0.05), 'chargeur': matiere(POLYMERE * 0.95, 2240, dessin_chargeur, usure=(POLYMERE * 1.7, 0.5)),
            'cache-flamme': peindre_cache_flamme, 'silencieux': matiere(np.array((52, 52, 52)) / 255, 2250, usure=(NU, 0.6), taches=0.08)}


def hk416f(lg=False, discret=False):
    """HK416F : canon de 14,5 pouces, crosse sortie, viseur point rouge, poignée avant ; 0,90 m."""
    g0, g1 = 1.44, 3.95
    p, av = carcasse_hk(g1)
    crosse_hk()
    garde_main(g0, g1)
    chargeur_556(0.90)
    viseur_ferme(0.45, 0.922)
    hausse_guidon(-0.28, g1 - 0.24)
    rond([(g1 - 0.1, 0.0), (g1 - 0.1, 0.105), (g1 + 0.10, 0.105), (g1 + 0.12, 0.086), (4.55, 0.086), (4.56, 0.112), (4.68, 0.112), (4.69, 0.086), (5.48, 0.080)], 'acier', Z, plan='canon')
    fut([(4.40, 0.040, 0.40, 0.58), (4.62, 0.040, 0.40, 0.58)], 'acier', 'tenon-baionnette')
    if discret:
        silencieux(5.30, 7.05, 0.185)
    else:
        cache_flamme(5.46, 5.95)
    # Désignateur laser sur le rail de droite.
    fut([(3.05, 0.075, 0.44, 0.74), (3.62, 0.075, 0.44, 0.74)], 'boitier', 'boitier', y=-0.375, r=0.03)
    for z in (0.52, 0.66):
        rond([(3.60, 0.050), (3.66, 0.050), (3.67, 0.040), (3.67, 0.0)], 'noir', z, -0.375, 12, 'lampe', (0, 0)); lentille(3.672, 0.036, z, -0.375, n=12)
    if lg:
        lance_grenades()
    else:
        poignee_avant(2.62, 0.265)
    pontet([(-0.86, 0.50), (-0.84, 0.36), (-0.78, 0.31), (-0.70, 0.31), (-0.64, 0.36), (-0.62, 0.50)], 0.03, 0.05, 'acier', 'anneau-bretelle')
    return {**peintres_hk(p, (g0, g1), 'HK416 F/5,56 x 45', 'F 104 872'), 'boitier': matiere(SABLE, 2260, usure=(SABLE * 1.3, 0.5))}


def lance_grenades():
    """Lance-grenades de 40 mm sous le garde-main : canon rayé qui bascule, sa poignée et sa détente."""
    a = -0.06
    tourne((0, 0, a), (1, 0, 0), [(1.62, 0.0), (1.62, 0.235), (1.65, 0.250), (2.02, 0.250), (2.03, 0.238), (3.92, 0.238), (3.95, 0.250), (4.06, 0.250), (4.08, 0.235), (4.08, 0.202), (2.2, 0.200), (2.2, 0.0)], 'lance', 30, 'lance', (1, 2), peint=True)
    fut([(1.44, 0.165, -0.33, 0.26), (1.70, 0.185, -0.30, 0.26), (1.95, 0.170, 0.02, 0.26)], 'noir', 'culasse-lg', r=0.05)
    fut([(1.60, 0.120, 0.16, 0.27), (3.80, 0.120, 0.16, 0.27)], 'noir', 'berceau-lg', r=0.03)
    membre(courbe([(1.52, -0.28, -12, 0.17, 0.115), (1.47, -0.50, -14, 0.165, 0.135), (1.38, -0.86, -15, 0.175, 0.140), (1.33, -1.04, -15, 0.19, 0.135)], 8), 'polymere', 'poignee-lg', r=0.10, k=3, ch=0.02, pas=2)
    sous_garde(1.68, 2.08, -0.30, -0.28, -0.56)
    detente(1.86, -0.28, 0.20)
    # Hausse à cadran sur le flanc gauche.
    tourne((2.30, 0.29, 0.42), (0, 1, 0), [(0, 0.12), (0.04, 0.12), (0.05, 0.10), (0.05, 0.0)], 'noir', 18, 'cadran', (0, 0))
    fut([(2.22, 0.020, 0.42, 0.98), (2.38, 0.020, 0.42, 0.98)], 'noir', 'hausse-lg', y=0.36, r=0.02)


def peindre_lance(q, flou):
    x, r, a = q.T
    t = Toile(len(q), NOIR_ARME * 0.95, flou)
    t.eclat(0.06 * bruit(q * np.array((1.5, 4, 1.2)), 2301) + 0.035 * bruit(q * 30.0, 2302))
    # Crans de prise de la bague, rayures à l'intérieur.
    k = np.where((x > 2.25) & (x < 3.2) & (r > 0.225), (x * 1.0) % 0.14 - 0.07, 1.0)
    t.trait(k, NOIR_ARME * 0.4, 0.016, 0.8)
    t.pose(np.where(r < 0.215, -1.0, 1.0), np.array((44, 44, 45)) / 255)
    t.trait(np.where(r < 0.215, ((a / (2 * math.pi) * 6 + x * 0.3) % 1 - 0.5) * 0.2, 1.0), np.array((16, 16, 17)) / 255, 0.022, 0.9)
    return t.c


peindre_lance.usure = (NU, 0.55)


def hk416f_lg():
    return {**hk416f(lg=True), 'lance': peindre_lance}


def hk416f_silencieux():
    return hk416f(discret=True)


def chargeur_762(x, z0, z1, demi=0.375, l=0.128, sorte='chargeur'):
    """Chargeur droit de vingt coups de 7,62, à fond débordant."""
    membre([(x, z0, 0, demi, l), (x, (z0 + z1) / 2, 0, demi, l), (x, z1 + 0.05, 0, demi, l)], sorte, 'chargeur', r=0.035, ch=0.0)
    membre([(x, z1 + 0.075, 0, demi + 0.025, l + 0.018), (x, z1, 0, demi + 0.025, l + 0.018)], 'polymere', 'talon', r=0.04, ch=0.015)


def dessin_chargeur_droit(t, q):
    x, y, z = q.T
    c = np.abs(y) > 0.10
    m = (x.min() + x.max()) / 2
    for a in (-0.16, 0.16):
        t.trait(np.where(c & (z > z.min() + 0.12), x - m - a, 1.0), NOIR_ARME * 0.45, 0.012, 0.8)
        t.trait(np.where(c & (z > z.min() + 0.12), x - m - a - 0.020, 1.0), NOIR_ARME * 1.7, 0.004, 0.5)
    for k in range(4):
        t.pose(np.where(c, np.hypot(x - m, z - z.min() - 0.22 - 0.22 * k) - 0.018, 1.0), NOIR_ARME * 0.3)


def hk417():
    """HK417 de précision : 7,62, lunette, appui-joue, bipied, réducteur de son couleur sable ; 1,12 m avec lui."""
    g0, g1 = 1.62, 4.55
    p, av = carcasse_hk(g1, 1.25)
    crosse_hk(joue=True)
    garde_main(g0, g1, 0.265, 0.27, 0.875)
    chargeur_762(1.00, -0.05, -1.15)
    lunette(-0.72, 2.62, 1.40, objectif=0.300, embase=0.922)
    rond([(g1 - 0.1, 0.0), (g1 - 0.1, 0.12), (g1 + 0.12, 0.12), (g1 + 0.14, 0.10), (5.80, 0.095)], 'acier', Z, plan='canon')
    silencieux(5.62, 7.85, 0.215)
    bipied(4.05, 0.26, 2.25)
    return {**peintres_hk(p, (g0, g1), 'HK417/7,62 x 51', 'F 003 418'), 'chargeur': matiere(POLYMERE, 2241, dessin_chargeur_droit, usure=(POLYMERE * 1.7, 0.6)),
            'silencieux': matiere(SABLE, 2251, usure=(SABLE * 0.55, 0.6), taches=0.09)}


# ---------------------------------------------------------------------------
# SCAR-H PR.

TERRE = np.array((132, 108, 78)) / 255


def scar_h_pr():
    """SCAR-H PR : boîtier monobloc couleur terre, canon de 20 pouces, crosse de précision, lunette, bipied ; 1,10 m."""
    a, h = 0.68, 0.985
    fut([(-0.62, 0.150, 0.44, 0.95), (-0.55, 0.165, 0.40, 0.97), (3.22, 0.165, 0.40, 0.97), (3.28, 0.155, 0.42, 0.96)], 'terre', 'haut', r=0.07, k=3)
    rail(-0.58, 3.24, h, 'noir')
    fut([(-0.60, 0.120, 0.16, 0.43), (-0.12, 0.130, 0.04, 0.43), (0.50, 0.130, 0.01, 0.43), (0.60, 0.165, -0.02, 0.43), (0.65, 0.172, -0.20, 0.43), (1.46, 0.172, -0.22, 0.43), (1.52, 0.165, 0.02, 0.43)], 'terre-bas', 'bas', r=0.04, ch=0.015)
    for s in (1, -1):
        rail(1.95, 3.18, 0.62, 'noir', s * 0.176, (0, s, 0), base=0.02)
        plat([(0.00, 0.215), (0.06, 0.205), (0.22, 0.225), (0.23, 0.250), (0.06, 0.285), (0.00, 0.275)], s * 0.128, s * 0.175, 'noir', f'selecteur-{s}')
        for x, z in ((0.20, 0.23), (0.44, 0.17), (-0.44, 0.33), (1.38, 0.33)):
            boulon(x, z, s * (0.13 if x < 1 else 0.168), 0.030, 'acier', 0.010)
        for x in (-0.30, 0.42, 1.75, 2.55, 3.05):
            boulon(x, 0.90, s * 0.163, 0.026, 'acier', 0.008)
    rail(1.70, 3.18, 0.392, 'noir', 0.0, (0, 0, -1), base=0.02)
    # Levier d'armement à gauche, dans sa rainure ; fenêtre d'éjection à droite.
    tourne((1.66, 0.150, 0.83), (0, 1, 0), [(0, 0.045), (0.10, 0.045), (0.11, 0.065), (0.27, 0.070), (0.29, 0.055), (0.29, 0.0)], 'noir', 14, 'levier-armement', (1, 2))
    plat([(0.50, 0.55), (1.30, 0.55), (1.34, 0.60), (1.34, 0.78), (0.46, 0.78), (0.46, 0.60)], -0.155, -0.1665, 'culasse', 'culasse', ch=0.002)
    fut([(0.34, 0.012, 0.52, 0.80), (0.44, 0.040, 0.50, 0.82)], 'terre', 'deflecteur', y=-0.170, r=0.02)
    poignee_pistolet()
    sous_garde(0.14, 0.60, 0.01, -0.12, -0.30, 'terre-bas')
    detente()
    chargeur_762(1.05, -0.05, -1.12, 0.36, 0.125)
    # Bloc de prise de gaz et guidon rabattu, canon, frein de bouche.
    fut([(3.34, 0.105, 0.56, 1.00), (3.74, 0.105, 0.56, 1.00)], 'acier', 'prise-gaz', r=0.05)
    rond([(3.70, 0.055), (3.86, 0.055), (3.88, 0.045), (3.88, 0.0)], 'acier', 0.90, n=12, plan='regulateur')
    fut([(3.38, 0.045, 1.00, 1.09), (3.72, 0.075, 1.00, 1.10)], 'noir', 'guidon', r=0.02)
    rond([(3.20, 0.0), (3.20, 0.135), (3.80, 0.130), (3.82, 0.112), (6.45, 0.100), (6.62, 0.100)], 'acier', a, plan='canon')
    cache_flamme(6.52, 7.06, 0.140, 0.045, a)
    # Crosse de précision : appui-joue et plaque réglables, évidement du bas.
    fut([(-0.60, 0.150, 0.42, 0.93, 0.08), (-1.05, 0.160, 0.40, 0.93, 0.08), (-1.35, 0.165, 0.18, 0.93, 0.08), (-1.95, 0.165, 0.02, 0.93, 0.07), (-2.55, 0.160, -0.18, 0.93, 0.07), (-2.72, 0.155, -0.24, 0.92, 0.07)], 'terre-bas', 'crosse', k=3, ch=0.02)
    fut([(-1.25, 0.135, 0.92, 1.06, 0.10), (-1.35, 0.150, 0.90, 1.11, 0.11), (-2.40, 0.150, 0.90, 1.11, 0.11), (-2.50, 0.135, 0.92, 1.06, 0.10)], 'terre-bas', 'joue', k=3)
    fut([(-2.72, 0.110, 0.05, 0.75), (-2.86, 0.110, 0.05, 0.75)], 'acier', 'glissiere-couche', r=0.03)
    fut([(-2.84, 0.155, -0.30, 0.88, 0.08), (-2.90, 0.165, -0.33, 0.90, 0.10), (-3.02, 0.150, -0.30, 0.86, 0.12)], 'gomme', 'couche', k=3, ch=0.02)
    for x in (-1.62, -2.12):
        tourne((x, -0.155, 0.80), (0, -1, 0), [(0, 0.075), (0.05, 0.075), (0.06, 0.06), (0.06, 0.0)], 'noir', 16, 'molette-joue', (0, 0), creneaux={1: 0.068})
    lunette(-0.85, 2.55, 1.46, objectif=0.310, embase=h + 0.037)
    bipied(2.85, 0.35, 2.30)

    def flanc(t, q):
        x, y, z = q.T
        c = np.abs(y) > 0.13
        # Rainure du levier, ouïes de l'avant, marquages.
        t.pose(np.where(y > 0.13, boite(x, z, 0.60, 2.25, 0.805, 0.855, 0.025), 1.0), TERRE * 0.22)
        for k in range(4):
            t.pose(np.where(c, boite(x, z, 2.02 + 0.30 * k, 2.20 + 0.30 * k, 0.815, 0.875, 0.03), 1.0), TERRE * 0.20)
            t.pose(np.where(c, boite(x, z, 2.02 + 0.30 * k, 2.20 + 0.30 * k, 0.435, 0.480, 0.02), 1.0), TERRE * 0.20)
        t.trait(np.where(c & (x > 1.55), z - 0.755, 1.0), TERRE * 0.6, 0.004, 0.7)
        graver(t, q, '7,62 x 51', 0.050, -0.40, 0.63, 1, TERRE * 0.4, 0.9)
        graver(t, q, 'H 021 556', 0.045, -0.40, 0.54, 1, TERRE * 0.4, 0.9)
        poussiere(t, q, 2311, 0.10)

    def bas(t, q):
        x, y, z = q.T
        c = np.abs(y) > 0.10
        t.trait(np.where(c, np.abs(boite(x, z, 0.72, 1.40, -0.14, 0.28, 0.03)), 1.0), TERRE * 0.5, 0.004, 0.7)
        t.trait(np.where(c & (x < -1.2), boite(x, z, -2.60, -1.45, 0.25, 0.70, 0.08), 1.0), TERRE * 0.5, 0.006, 0.7)
        t.trait(np.where(c & (x < -1.2), z - 0.80, 1.0), TERRE * 0.55, 0.004, 0.6)
        poussiere(t, q, 2312, 0.08)

    def culasse(q, flou):
        t = Toile(len(q), np.array((74, 74, 76)) / 255, flou)
        x, _, z = q.T
        t.pose(boite(x, z, 0.40, 0.72, 0.40, 0.90), np.array((16, 16, 17)) / 255)
        t.trait(z - 0.70, np.array((30, 30, 31)) / 255, 0.006, 0.8)
        t.eclat(0.08 * bruit(q * np.array((2, 2, 14.0)), 2313))
        return t.c
    return {**communs(), 'terre': matiere(TERRE, 2320, flanc, usure=(TERRE * 1.45, 0.7), taches=0.06), 'terre-bas': matiere(TERRE * 0.94, 2330, bas, usure=(TERRE * 1.4, 0.5), grain=0.05),
            'culasse': culasse, 'chargeur': matiere(NOIR_ARME, 2340, dessin_chargeur_droit), 'cache-flamme': peindre_cache_flamme,
            'poignee': matiere(POLYMERE, 2341, dessin_poignee, usure=(POLYMERE * 1.8, 0.55), grain=0.05)}


# ---------------------------------------------------------------------------
# Hécate II.

KAKI_PGM = np.array((74, 78, 60)) / 255


def hecate_ii():
    """PGM Hécate II, 12,7 mm : canon cannelé, frein de bouche, poignée de transport, crosse réglable, bipied ; 1,38 m."""
    a = 0.70
    # Boîtier et son châssis.
    rond([(-1.05, 0.0), (-1.05, 0.20), (-1.00, 0.225), (2.35, 0.225), (2.40, 0.205), (2.40, 0.0)], 'kaki', a, n=28, plan='boitier')
    fut([(-1.00, 0.150, 0.20, 0.62), (-0.30, 0.160, 0.12, 0.62), (0.55, 0.165, 0.06, 0.62), (2.10, 0.165, 0.06, 0.62), (2.60, 0.160, 0.20, 0.62), (4.05, 0.145, 0.26, 0.56), (4.15, 0.130, 0.30, 0.54)], 'kaki', 'chassis', r=0.05, k=3, ch=0.02)
    rail(-0.95, 2.20, a + 0.245, 'noir')
    # Culasse : manchon, levier à boule ; fenêtre d'éjection peinte.
    rond([(-1.05, 0.10), (-1.42, 0.115), (-1.60, 0.125), (-1.66, 0.105), (-1.66, 0.0)], 'acier', a, n=20, plan='manchon')
    tourne((-0.62, -0.18, a - 0.02), (-0.10, -0.86, -0.50), [(0, 0.055), (0.34, 0.045), (0.36, 0.05)], 'acier', 12, 'levier', (1, 2))
    boule((-0.665, -0.565, a - 0.245), 0.105, 'polymere', 16, (2, 2), -0.99)
    # Canon cannelé, frein de bouche à deux chambres.
    rond([(2.30, 0.225), (2.75, 0.225), (2.85, 0.195), (3.30, 0.185)], 'acier', a, n=24, plan='talon-canon')
    n = 24
    x = np.array([3.30, 3.36, 7.90, 7.98, 8.75])
    t_ = np.linspace(0, 2 * math.pi, n * 2 + 1)
    R = np.array([[0.185] * len(t_), 0.182 - 0.022 * (np.cos(8 * t_) < 0.1), 0.152 - 0.018 * (np.cos(8 * t_) < 0.1), [0.150] * len(t_), [0.145] * len(t_)])
    A = np.stack(np.broadcast_arrays(x[:, None], R * np.cos(t_), a + R * np.sin(t_)), 2)
    peau(A, 'canon', 'acier', (1, 6))
    fut([(8.70, 0.17, a - 0.17, a + 0.17, 0.12), (8.85, 0.25, a - 0.19, a + 0.19, 0.07), (9.86, 0.25, a - 0.19, a + 0.19, 0.07), (9.95, 0.20, a - 0.16, a + 0.16, 0.08)], 'frein', 'frein', k=3)
    tourne((9.948, 0, a), (1, 0, 0), [(0.0, 0.085), (0.004, 0.075), (0.004, 0.0)], 'ombre', 18, 'bouche', (0, 0))
    # Chargeur, poignée, pontet.
    membre([(1.30, 0.10, 0, 0.62, 0.150), (1.30, -0.30, 0, 0.62, 0.150), (1.30, -0.78, 0, 0.60, 0.150)], 'acier', 'chargeur', r=0.03, ch=0.015)
    plat([(1.90, 0.06), (1.98, 0.06), (2.02, -0.16), (1.94, -0.18)], -0.06, 0.06, 'acier', 'arretoir')
    poignee_pistolet('poignee', ((0.02, 0.12, -8, 0.27, 0.135), (-0.05, -0.10, -14, 0.235, 0.150), (-0.12, -0.30, -17, 0.215, 0.165), (-0.21, -0.58, -18, 0.225, 0.170), (-0.30, -0.88, -18, 0.255, 0.170), (-0.34, -1.02, -18, 0.275, 0.160)))
    sous_garde(0.14, 0.66, 0.06, 0.06, -0.26, 'noir', 0.035, 0.085)
    detente(0.38, 0.08, 0.26)
    # Crosse : poutre, appui-joue réglable, plaque de couche, béquille arrière.
    fut([(-0.95, 0.130, 0.24, 0.60), (-1.40, 0.120, 0.26, 0.54), (-3.30, 0.120, 0.22, 0.50)], 'kaki', 'poutre', r=0.04, k=2)
    fut([(-1.75, 0.150, 0.72, 0.90, 0.10), (-1.85, 0.170, 0.66, 1.00, 0.13), (-3.05, 0.170, 0.66, 1.00, 0.13), (-3.15, 0.150, 0.72, 0.90, 0.10)], 'polymere', 'joue', k=4)
    for x_ in (-2.10, -2.80):
        tourne((x_, 0, 0.46), (0, 0, 1), [(0, 0.045), (0.26, 0.045)], 'acier', 10, 'pied-joue', (1, 2))
        tourne((x_, -0.115, 0.38), (0, -1, 0), [(0, 0.07), (0.06, 0.07), (0.07, 0.055), (0.07, 0.0)], 'noir', 16, 'molette-joue', (0, 0), creneaux={1: 0.062})
    fut([(-3.25, 0.110, -0.42, 0.86), (-3.42, 0.110, -0.46, 0.88)], 'kaki', 'cadre-couche', r=0.04)
    fut([(-3.42, 0.165, -0.56, 0.92, 0.10), (-3.50, 0.180, -0.58, 0.94, 0.11), (-3.66, 0.160, -0.54, 0.90, 0.13)], 'gomme', 'couche', k=3, ch=0.02)
    barre((-1.50, 0, 0.25), (-3.28, 0, -0.34), 0.045, 'acier', 10, (1, 2))
    tourne((-3.00, 0, -0.20), (0, 0, -1), [(0, 0.055), (0.12, 0.055), (0.13, 0.075), (0.20, 0.075), (0.21, 0.04), (0.72, 0.04), (0.73, 0.09), (0.80, 0.09), (0.81, 0.0)], 'acier', 14, 'bequille', (1, 2))
    # Poignée de transport, rabattue sur le côté gauche ; lunette ; bipied.
    pontet([(2.62, a + 0.20), (2.62, a + 0.52), (2.72, a + 0.62), (3.62, a + 0.62), (3.72, a + 0.52), (3.72, a + 0.18)], 0.06, 0.055, 'acier', 'transport')
    tourne((2.78, 0, a + 0.62), (1, 0, 0), [(0, 0.05), (0.01, 0.085), (0.76, 0.085), (0.77, 0.05)], 'gomme', 14, 'prise-transport', (1, 2))
    lunette(-1.30, 2.55, 1.46, r=0.17, objectif=0.300, oculaire=0.225, embase=a + 0.282)
    bipied(3.75, 0.30, 2.85, 0.62, 0.35, 'kaki')

    def flanc(t, q):
        x, y, z = q.T
        t.pose(np.where((y < -0.10) & (z > 0.60), boite(x, z, -0.10, 1.70, 0.64, 0.86, 0.04), 1.0), np.array((40, 40, 42)) / 255)
        t.pose(np.where((y < -0.10) & (z > 0.60), boite(x, z, -0.05, 1.66, 0.73, 0.83, 0.04), 1.0), np.array((92, 92, 94)) / 255)
        graver(t, q, 'HECATE II', 0.075, 1.60, 0.66, 1, BLANC_MARQUE, 0.6)
        graver(t, q, '12,7 x 99', 0.050, 0.95, 0.66, 1, BLANC_MARQUE, 0.6)
        for x_ in (2.9, 3.2, 3.5):
            t.pose(np.where(np.abs(y) > 0.10, boite(x, z, x_, x_ + 0.16, 0.36, 0.44, 0.04), 1.0), KAKI_PGM * 0.25)
        poussiere(t, q, 2411, 0.10)

    def frein(t, q):
        x, y, z = q.T
        c = np.abs(y) > 0.18
        for x_ in (9.02, 9.32, 9.62):
            u = x + 0.35 * (np.abs(z - a) - 0.05)
            t.pose(np.where(c, np.maximum(np.abs(u - x_) - 0.075, np.abs(z - a) - 0.135), 1.0), np.array((13, 13, 14)) / 255)
        t.eclat(-0.25 * np.clip(bruit(q * 3.0, 2412), 0, 1))
    return {**communs(), 'kaki': matiere(KAKI_PGM, 2420, flanc, usure=(NU, 0.7), taches=0.06), 'frein': matiere(ACIER * 0.9, 2430, frein)}


# ---------------------------------------------------------------------------
# Fusil de chasse, Glock.


def fusil_de_chasse():
    """Fusil juxtaposé de calibre 12 : crosse demi-pistolet et devant en noyer quadrillés, bascule gravée ; 1,15 m."""
    # Crosse : du pontet à la plaque de couche.
    C = [(0.62, 0.30, 84, 0.20, 0.150, 0.08), (0.30, 0.26, 82, 0.20, 0.150, 0.09), (-0.05, 0.17, 72, 0.175, 0.150, 0.12), (-0.45, 0.02, 68, 0.175, 0.150, 0.13), (-0.85, -0.12, 76, 0.215, 0.155, 0.13),
         (-1.50, -0.24, 84, 0.33, 0.175, 0.14), (-2.40, -0.42, 86, 0.47, 0.200, 0.15), (-3.10, -0.55, 87, 0.60, 0.205, 0.15), (-3.20, -0.57, 87, 0.61, 0.200, 0.15)]
    membre(courbe(C, 18), 'noyer', 'crosse', r=0.13, k=4, ch=0.0, pas=3)
    membre([(-3.19, -0.57, 87, 0.61, 0.200, 0.15), (-3.25, -0.58, 87, 0.60, 0.195, 0.15), (-3.29, -0.587, 87, 0.56, 0.16, 0.14)], 'polymere', 'couche', k=4, ch=0.0)
    # Bascule, clé d'ouverture, pontet, deux détentes.
    fut([(0.48, 0.148, 0.07, 0.485, 0.07), (0.80, 0.185, 0.04, 0.515, 0.08), (1.12, 0.225, 0.03, 0.545, 0.09), (1.42, 0.232, 0.03, 0.555, 0.09)], 'bascule', 'bascule', k=3, ch=0.015)
    fut([(0.18, 0.048, 0.40, 0.475), (0.50, 0.040, 0.46, 0.525), (0.72, 0.062, 0.49, 0.550), (0.86, 0.040, 0.50, 0.550)], 'acier', 'cle', r=0.025)
    P = [(0.02, 0.02), (0.06, -0.12), (0.18, -0.24), (0.42, -0.27), (0.68, -0.24), (0.82, -0.12), (0.88, 0.05)]
    pontet(P, 0.028, 0.055, 'acier', 'pontet')
    detente(0.32, 0.10, 0.24, 'laiton'); detente(0.54, 0.10, 0.24, 'laiton')
    # Canons, bande, guidon ; devant de noyer.
    for s in (1, -1):
        rond([(1.40, 0.0), (1.40, 0.125), (1.90, 0.122), (3.2, 0.108), (8.38, 0.104), (8.40, 0.100), (8.40, 0.093), (8.15, 0.093), (8.15, 0.0)], 'bronze', 0.42, s * 0.108, 20, 'canon')
    fut([(1.42, 0.050, 0.46, 0.575), (8.36, 0.032, 0.45, 0.530)], 'bronze', 'bande', r=0.012, k=1)
    fut([(1.60, 0.030, 0.28, 0.38), (8.36, 0.022, 0.31, 0.38)], 'bronze', 'bande-basse', r=0.01, k=1)
    boule((8.28, 0, 0.535), 0.026, 'laiton', 10, (0, 0))
    C = [(1.44, 0.205, 0.05, 0.40, 0.10), (2.2, 0.215, 0.06, 0.42, 0.12), (3.3, 0.200, 0.14, 0.41, 0.12), (3.72, 0.150, 0.24, 0.40, 0.10), (3.80, 0.110, 0.29, 0.39, 0.08)]
    fut(C, 'noyer', 'devant', k=4, ch=0.012)

    def quadrillage(t, q):
        x, y, z = q.T
        c = np.abs(y) > 0.06
        for zone in (boite(x, z + 0.10 * (x - 2.5), 1.75, 3.35, 0.10, 0.29, 0.06), boite(x + 0.35 * z, z, -0.72, -0.18, -0.30, 0.18, 0.06)):
            d = np.where(c, zone, 1.0)
            for s in (1, -1):
                u = (x * 0.8 + s * z * 1.3) % 0.035 - 0.0175
                t.trait(np.where(d < -0.01, u, 1.0), NOYER * 0.45, 0.003, 0.75)
            t.trait(d, NOYER * 0.4, 0.005, 0.8)

    def gravure(t, q):
        x, y, z = q.T
        c = np.abs(y) > 0.13
        t.trait(np.where(c, boite(x, z, 0.62, 1.36, 0.10, 0.55, 0.06), 1.0), NU * 0.5, 0.004, 0.8)
        # Rinceaux : spirales de feuillage, tour à tour d'un sens et de l'autre.
        for k, (x0, z0, r) in enumerate(((0.75, 0.22, 0.085), (0.96, 0.36, 0.115), (1.19, 0.22, 0.095), (1.24, 0.42, 0.075), (0.75, 0.42, 0.065), (0.97, 0.16, 0.055))):
            u, v = x - x0, (z - z0) * (1 if k % 2 else -1)
            d = np.hypot(u, v)
            tour = (d / 0.020 - np.arctan2(v, u) / (2 * math.pi)) % 1 - 0.5
            t.trait(np.where(c & (d < r), tour * 0.020, 1.0), NU * 0.55, 0.0022, 0.55)
    return {**communs(), 'noyer': bois(NOYER, 2510, quadrillage), 'bascule': matiere(np.array((138, 138, 136)) / 255, 2520, gravure, usure=(NU * 1.35, 0.4), gras=0.15),
            'bronze': matiere(np.array((40, 42, 50)) / 255, 2530, usure=(NU, 0.6), gras=0.25)}


def glock_17():
    """Glock 17 : glissière d'acier, carcasse de polymère, chargeur de dix-sept coups ; 202 mm."""
    # Glissière et canon.
    fut([(-0.72, 0.120, 0.265, 0.500), (-0.68, 0.127, 0.250, 0.512), (1.10, 0.127, 0.250, 0.512), (1.16, 0.112, 0.275, 0.490)], 'glissiere', 'glissiere', r=0.030, k=2, ch=0.010)
    rond([(1.10, 0.0), (1.10, 0.075), (1.185, 0.075), (1.19, 0.068), (1.19, 0.046), (1.05, 0.046), (1.05, 0.0)], 'acier', 0.405, n=18, plan='canon')
    rond([(1.12, 0.040), (1.172, 0.040), (1.176, 0.030), (1.176, 0.0)], 'acier', 0.300, n=12, plan='guide', pas=(0, 0))
    fut([(-0.62, 0.095, 0.505, 0.560), (-0.46, 0.085, 0.505, 0.575)], 'noir', 'hausse', r=0.012)
    fut([(0.98, 0.022, 0.505, 0.570), (1.09, 0.018, 0.505, 0.550)], 'noir', 'guidon', r=0.008)
    # Carcasse : devant à rail, corps, bec de canard.
    fut([(-0.70, 0.085, 0.115, 0.250), (-0.45, 0.118, 0.030, 0.250), (0.10, 0.122, 0.030, 0.250), (0.42, 0.122, 0.060, 0.250), (1.08, 0.120, 0.095, 0.250), (1.10, 0.112, 0.105, 0.245)], 'carcasse-p', 'carcasse', r=0.03, ch=0.008)
    fut([(0.62, 0.108, 0.060, 0.100), (0.78, 0.108, 0.060, 0.100)], 'carcasse-p', 'rail-carcasse', r=0.01)
    fut([(0.86, 0.108, 0.060, 0.100), (1.06, 0.108, 0.060, 0.100)], 'carcasse-p', 'rail-carcasse', r=0.01)
    C = [(-0.22, 0.10, -4, 0.335, 0.122, 0.09), (-0.255, -0.05, -12, 0.270, 0.142, 0.10), (-0.300, -0.20, -20, 0.255, 0.148, 0.11), (-0.375, -0.42, -21, 0.262, 0.150, 0.11), (-0.460, -0.68, -21, 0.258, 0.150, 0.11), (-0.530, -0.88, -21, 0.268, 0.148, 0.10)]
    membre(courbe(C, 12), 'crosse-p', 'crosse', k=4, ch=0.0, pas=2)
    membre([(-0.528, -0.875, -21, 0.262, 0.146, 0.09), (-0.545, -0.930, -21, 0.285, 0.152, 0.09), (-0.560, -0.965, -21, 0.270, 0.142, 0.08)], 'polymere', 'talon', k=3, ch=0.01)
    # Pontet anguleux, détente à sûreté.
    P = [(0.02, 0.02), (0.02, -0.14), (0.06, -0.235), (0.16, -0.262), (0.46, -0.262), (0.565, -0.225), (0.585, -0.12), (0.565, 0.0), (0.545, 0.07)]
    pontet(P, 0.034, 0.055, 'polymere', 'pontet')
    detente(0.26, 0.07, 0.235, 'polymere')
    for s in (1, -1):
        plat([(-0.02, 0.175), (0.26, 0.180), (0.30, 0.205), (0.26, 0.228), (-0.02, 0.222)], s * 0.118, s * 0.140, 'noir', f'arretoir-{s}', ch=0.004)
        plat([(0.36, 0.135), (0.45, 0.135), (0.45, 0.168), (0.36, 0.168)], s * 0.118, s * 0.132, 'noir', f'verrou-{s}', ch=0.003)
        for x, z in ((0.17, 0.145), (-0.40, 0.140), (0.30, 0.115)):
            boulon(x, z, s * 0.119, 0.020, 'polymere', 0.004, 10, False)
    tourne((-0.06, 0.135, -0.06), (0, 1, 0), [(0, 0.055), (0.025, 0.052), (0.025, 0.0)], 'polymere', 12, 'bouton-chargeur', (0, 0))
    lacet([(-0.700, 0.030, -0.80), (-0.745, 0.030, -0.83), (-0.760, 0.0, -0.845), (-0.745, -0.030, -0.83), (-0.700, -0.030, -0.80)], 0.010, 'acier', 'dragonne')

    def glissiere(t, q):
        x, y, z = q.T
        c = np.abs(y) > 0.10
        u = (x + 0.10 * (z - 0.38)) % 0.045 - 0.0225
        for a, b in ((-0.66, -0.36), (0.80, 1.02)):
            t.trait(np.where(c & (x > a) & (x < b), u, 1.0), NOIR_ARME * 0.40, 0.008, 0.9)
            t.trait(np.where(c & (x > a) & (x < b), u - 0.013, 1.0), NOIR_ARME * 1.6, 0.003, 0.6)
        # Fenêtre d'éjection : le canon d'acier affleure.
        f = np.maximum(np.maximum(0.02 - x, x - 0.40), np.where((y < -0.09), 0.375 - z, np.where(z > 0.50, 0.0 - 1 + (y > 0.06) * 2, 1.0)))
        t.pose(f, np.array((104, 104, 106)) / 255)
        t.trait(f, np.array((14, 14, 15)) / 255, 0.006, 0.9)
        graver(t, q, '17   9 x 19', 0.055, 0.66, 0.36, 1)
        graver(t, q, 'FRA 08 214', 0.036, -0.30, 0.30, -1)

    def crosse(t, q):
        x, y, z = q.T
        a = x - 0.385 * (z + 0.42) + 0.375
        c = np.abs(y) > 0.10
        d = boite(a, z, -0.19, 0.17, -0.80, -0.20, 0.06)
        u, v = (a + 0.5 * z) % 0.028 - 0.014, (z - 0.5 * a) % 0.028 - 0.014
        t.pose(np.where(d < 0, np.maximum(np.abs(u), np.abs(v)) - 0.008, 1.0), POLYMERE * 1.6, 0.8)
        t.trait(np.where(~c & (z < -0.18) & (z > -0.82), z % 0.032 - 0.016, 1.0), POLYMERE * 0.5, 0.005, 0.7)
    return {**communs(), 'glissiere': matiere(NOIR_ARME * 1.05, 2610, glissiere, usure=(NU, 0.85), gras=0.1), 'carcasse-p': matiere(POLYMERE, 2620, usure=(POLYMERE * 1.8, 0.5), grain=0.05),
            'crosse-p': matiere(POLYMERE, 2630, crosse, usure=(POLYMERE * 1.8, 0.4), grain=0.05)}

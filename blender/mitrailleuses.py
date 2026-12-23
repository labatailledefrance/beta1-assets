# Mitrailleuses vues seules (E-01) : Minimi, MAG 58 sur trépied, 12,7 mm sur trépied. Importé par armement.py ; repère
# et unités de mecanique.py (décimètres, origine à la poignée).
from fusils import bipied, cache_flamme, detente, peindre_cache_flamme, poignee_pistolet, sous_garde, viseur_ferme
from mecanique import *

VERT_CAISSE = np.array((74, 80, 52)) / 255
MAILLON = np.array((96, 92, 82)) / 255


# ---------------------------------------------------------------------------
# Munitions, trépied.


def cartouche(o, L, r, plan):
    """Cartouche à gorge, balle vers +X, prise dans son maillon ; `o` : son culot."""
    p = [(0.0, 0.0), (0.0, r), (0.025 * L, r), (0.035 * L, r * 0.86), (0.06 * L, r), (0.52 * L, r * 0.95), (0.60 * L, r * 0.62), (0.70 * L, r * 0.60)]
    tourne(o, (1, 0, 0), p, 'laiton', 10, plan + '-etui', (0, 0))
    tourne(o, (1, 0, 0), [(0.70 * L, r * 0.58), (0.84 * L, r * 0.50), (0.94 * L, r * 0.28), (L, 0.0)], 'cuivre', 10, plan + '-balle', (0, 0))
    tourne(o, (1, 0, 0), [(0.14 * L, r), (0.14 * L, r * 1.12), (0.44 * L, r * 1.10), (0.44 * L, r * 0.94)], 'maillon', 10, plan + '-maillon', (0, 0))


def bande(P, x, L, r):
    """Bande de cartouches jointives le long de la ligne `P` = [(y, z)] ; `x` : leurs culots."""
    P = np.asarray(P, float)
    s = cumul(np.linalg.norm(np.diff(P, axis=0), axis=1))
    n = int(s[-1] / (2.25 * r))
    for k in range(n + 1):
        u = s[-1] * k / max(n, 1)
        cartouche((x, np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])), L, r, f'cartouche-{L:.2f}')
    # Au loin, un ruban de laiton.
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    N = np.stack([-d[:, 1], d[:, 0]], 1) * r
    for sens in (1, -1):
        A = np.array([[(x + a, *(p + sens * n_)) for a in (0.0, 0.8 * L)] for p, n_ in zip(P, N)])
        nappe(A, np.stack(np.broadcast_arrays(np.array([[0.0, 0.8 * L]]), s[:, None]), 2), 'ruban', 'laiton', np.stack([0 * P[:, 0] + x, *(P - sens * N).T], 1), (1, 1), loin=True)


def trepied(tete, avant, arriere, y, sol, barre_x, sorte='kaki', r=0.13):
    """Trépied bas : une jambe devant, deux derrière reliées par la barre de pointage graduée, bêches aux pieds.
    `tete` = (x, z) ; `avant`, `arriere` : abscisses des pieds ; `y` : leur écart."""
    x, z = tete
    tourne((x, 0, z), (0, 0, 1), [(-0.42, 0.0), (-0.42, r * 1.3), (-0.34, r * 1.9), (0.0, r * 1.9), (0.04, r * 1.5), (0.10, r * 1.5), (0.10, 0.0)], sorte, 20, 'tete-trepied', (1, 2))
    a = np.array((x, 0.0, z - 0.22))
    for k, b in enumerate(((avant, 0.0, sol + 0.10), (arriere, y, sol + 0.10), (arriere, -y, sol + 0.10))):
        b = np.array(b); d = b - a; n = np.linalg.norm(d); d = d / n
        tourne(a + d * 0.12, d, [(0, 0.0), (0, r * 0.95), (0.35, r), (0.55 * n, r), (0.555 * n, r * 1.18), (0.60 * n, r * 1.18), (0.605 * n, r * 0.78), (n - 0.14, r * 0.78), (n - 0.14, 0.0)], sorte, 16, f'jambe-{k > 0}', (1, 2))
        # Collier de serrage, bêche.
        e = np.cross(d, (0, 0, 1)); e /= np.linalg.norm(e)
        tourne(a + d * 0.58 * n, e, [(-r * 1.6, 0.0), (-r * 1.6, 0.05), (r * 1.9, 0.05), (r * 1.9, 0.10), (r * 2.3, 0.10), (r * 2.3, 0.0)], 'acier', 10, 'serrage', (0, 0))
        c = b * (1, 1, 0) + (0, 0, sol)
        h = d * (1, 1, 0); h /= np.linalg.norm(h)
        A = [c + h * u + e * v + (0, 0, w) for u, v, w in ((-0.16, -0.24, 0.10), (-0.16, 0.24, 0.10), (0.20, 0.13, -0.05), (0.20, -0.13, -0.05))]
        dalle(A, 0.05, 'beche', sorte, (1, 1))
        poutre(c + (0, 0, 0.06), c + (0, 0, 0.30), 0.10, 0.16, sorte, h, plan='talon-beche')
    k = (barre_x - x) / (arriere - x)
    zb, yb = z - 0.22 + (sol + 0.32 - z) * k, y * k
    poutre((barre_x, -yb, zb), (barre_x, yb, zb), 0.08, 0.15, 'pointage', (0, 0, 1), plan='barre-pointage')
    return zb


def pointage(x, z0, z1, y=0.0):
    """Mécanisme de pointage : vis d'élévation à deux molettes, coulisse sur la barre."""
    fut([(x - 0.14, 0.13, z0 - 0.12, z0 + 0.14), (x + 0.14, 0.13, z0 - 0.12, z0 + 0.14)], 'acier', 'coulisse', y=y, r=0.03)
    L = z1 - z0
    tourne((x, y, z0 + 0.12), (0, 0, 1), [(0, 0.05), (0.25 * L, 0.05), (0.25 * L, 0.17), (0.25 * L + 0.09, 0.17), (0.25 * L + 0.09, 0.075), (0.60 * L, 0.075), (0.60 * L, 0.14), (0.60 * L + 0.07, 0.14), (0.60 * L + 0.07, 0.045), (L - 0.12, 0.045)],
           'acier', 18, 'vis-pointage', (1, 3), creneaux={2: 0.155, 3: 0.155, 6: 0.128, 7: 0.128})


def peindre_pointage(q, flou):
    """Barre de pointage graduée ; q = (longueur, tour, graine)."""
    u, v, _ = q.T
    t = Toile(len(q), VERT_CAISSE, flou)
    t.eclat(0.07 * bruit(q * 2.0, 2761) + 0.04 * bruit(q * 20.0, 2762))
    m = u % 0.10 - 0.05
    t.trait(np.where((v % 0.23) > 0.12, m, 1.0), BLANC_MARQUE, 0.004, 0.8)
    return t.c


peindre_pointage.usure = (NU, 0.8)


def caisse_munitions(x0, x1, y0, y1, z0, z1, sorte='caisse-mun'):
    """Boîte de bande en tôle emboutie, couvercle à charnière, poignée, fermoir."""
    m, l = (y0 + y1) / 2, (y1 - y0) / 2
    fut([(x0, l, z0, z1 - 0.16), (x1, l, z0, z1 - 0.16)], sorte, 'caisse-mun', y=m, r=0.05, ch=0.02)
    fut([(x0 - 0.02, l + 0.02, z1 - 0.17, z1), (x1 + 0.02, l + 0.02, z1 - 0.17, z1)], sorte, 'couvercle-mun', y=m, r=0.05, ch=0.02)
    fut([(x0 - 0.05, l * 0.4, z1 - 0.42, z1 - 0.06), (x0 - 0.01, l * 0.4, z1 - 0.42, z1 - 0.06)], 'acier', 'fermoir', y=m, r=0.01)


def peindre_caisse(textes, couleur=VERT_CAISSE, graine=2770):
    """`textes` = [(chaîne, hauteur, x de sa fin, z)], lus du côté gauche."""
    def dessin(t, q):
        x, y, z = q.T
        for mots, h, x_, z_ in textes:
            ecrire(t, mots, h, -x, z, -x_, z_, (205 / 255, 176 / 255, 60 / 255), (y > y.max() - 0.06) * 1.0, 0.85, flou=0.004, points=34)
        poussiere(t, q, graine + 1, 0.18)
    return matiere(couleur, graine, dessin, usure=(NU, 0.8), taches=0.08)


def peintres_bande():
    return {'cuivre': matiere(np.array((158, 92, 58)) / 255, 2701, usure=(NU, 0.0), gras=0.2), 'maillon': matiere(MAILLON, 2702, usure=(NU * 1.2, 0.6)),
            'kaki': matiere(VERT_CAISSE, 2703, lambda t, q: poussiere(t, q, 2704, 0.20), usure=(NU, 0.9), taches=0.08), 'pointage': peindre_pointage, 'cache-flamme': peindre_cache_flamme}


def rivets(t, x, z, ou, points, r=0.016, couleur=ACIER):
    for a, b in points:
        d = np.where(ou, np.hypot(x - a, z - b), 1.0)
        t.pose(d - r, couleur * 1.35, 0.9)
        t.trait(d - r, couleur * 0.45, 0.003, 0.8)


# ---------------------------------------------------------------------------


def minimi():
    """Minimi de 5,56 : couvercle à rail, canon lourd et sa poignée, sac de deux cents coups, bipied ouvert ; 1,04 m."""
    a = 0.86
    fut([(-1.12, 0.180, 0.36, 0.88), (-1.02, 0.195, 0.26, 0.90), (1.98, 0.195, 0.26, 0.90), (2.10, 0.185, 0.30, 0.88)], 'boitier', 'boitier', r=0.03)
    # Couvercle d'alimentation, couloir et sa planchette, rail et point rouge.
    fut([(-0.62, 0.170, 0.90, 1.02), (-0.50, 0.215, 0.88, 1.10), (0.95, 0.225, 0.88, 1.12), (1.22, 0.190, 0.88, 1.06)], 'boitier', 'couvercle', r=0.05, k=3)
    fut([(0.05, 0.330, 0.76, 0.885), (0.98, 0.330, 0.76, 0.885)], 'acier', 'couloir', y=0.07, r=0.02)
    rail(-0.45, 0.92, 1.125, 'noir')
    viseur_ferme(0.28, 1.162)
    # Levier d'armement à droite, sa glissière ; poignée, pontet, détente.
    fut([(-0.40, 0.022, 0.60, 0.70), (1.80, 0.022, 0.60, 0.70)], 'acier', 'glissiere-armement', y=-0.205, r=0.01)
    tourne((1.55, -0.21, 0.65), (0, -1, 0), [(0, 0.040), (0.10, 0.040), (0.12, 0.065), (0.28, 0.060), (0.30, 0.045), (0.30, 0.0)], 'noir', 12, 'levier-armement', (1, 2))
    fut([(-0.52, 0.125, 0.10, 0.30), (0.62, 0.125, 0.10, 0.30)], 'noir', 'sous-boitier', r=0.03)
    poignee_pistolet('poignee', ((0.02, 0.17, -8, 0.27, 0.115), (-0.05, 0.00, -14, 0.225, 0.130), (-0.12, -0.20, -17, 0.205, 0.145), (-0.21, -0.48, -18, 0.215, 0.150), (-0.29, -0.74, -18, 0.235, 0.150), (-0.33, -0.88, -18, 0.255, 0.145)))
    sous_garde(0.14, 0.60, 0.11, 0.11, -0.20)
    detente(0.36, 0.14, 0.26)
    # Crosse de polymère, plaque de couche.
    fut([(-1.10, 0.165, 0.34, 0.90, 0.08), (-1.45, 0.150, 0.34, 0.90, 0.10), (-1.95, 0.155, 0.16, 0.92, 0.10), (-2.65, 0.165, -0.22, 0.93, 0.09), (-3.16, 0.170, -0.46, 0.93, 0.08)], 'crosse', 'crosse', k=3, ch=0.02)
    fut([(-3.15, 0.170, -0.48, 0.935, 0.09), (-3.22, 0.178, -0.50, 0.94, 0.10), (-3.29, 0.155, -0.46, 0.90, 0.12)], 'gomme', 'couche', k=3, ch=0.02)
    # Garde-main, cylindre des gaz, canon, pare-chaleur, poignée de transport.
    fut([(2.08, 0.215, 0.24, 0.66, 0.08), (2.30, 0.245, 0.16, 0.68, 0.09), (3.95, 0.235, 0.18, 0.66, 0.09), (4.10, 0.200, 0.26, 0.62, 0.08)], 'garde-main', 'garde-main', k=3, ch=0.02)
    rond([(4.05, 0.0), (4.05, 0.085), (4.72, 0.085), (4.74, 0.12), (5.02, 0.12), (5.04, 0.085), (5.16, 0.085), (5.17, 0.0)], 'acier', 0.50, n=16, plan='cylindre-gaz')
    rond([(1.95, 0.0), (1.95, 0.150), (2.35, 0.150), (2.38, 0.120), (4.70, 0.108), (4.72, 0.145), (4.98, 0.145), (5.00, 0.100), (6.10, 0.092)], 'acier', a, plan='canon', n=22)
    cache_flamme(6.05, 6.56, 0.118, 0.032, a)
    fut([(4.74, 0.055, 0.56, 0.80), (4.98, 0.055, 0.56, 0.80)], 'acier', 'prise-gaz', r=0.02)
    t = np.linspace(math.radians(-15), math.radians(195), 13)
    A = np.array([[(x, r * math.cos(k), a + r * math.sin(k)) for k in t] for x, r in ((2.42, 0.19), (2.46, 0.205), (4.52, 0.195), (4.56, 0.18))])
    nappe(A, np.stack(np.broadcast_arrays(np.array([0, 0.05, 2.1, 2.15])[:, None], t[None] * 0.2), 2), 'pare-chaleur', 'pare-chaleur', np.array([(x, 0, a) for x in (2.42, 2.46, 4.52, 4.56)]), (1, 3))
    for s in (1, -1):
        fut([(4.76, 0.014, 1.00, 1.42), (4.94, 0.014, 1.00, 1.42)], 'noir', 'oreille', y=s * 0.075, r=0.01, ch=0.006)
    barre((4.85, 0, 0.98), (4.85, 0, 1.34), 0.022, 'acier', 8)
    lacet([(2.16, 0.0, 0.98), (2.16, 0.10, 1.22), (2.20, 0.17, 1.40), (2.34, 0.20, 1.47)], 0.040, 'acier', 'tige-transport', 8)
    tourne((2.30, 0.20, 1.47), (1, 0, 0), [(0, 0.0), (0, 0.055), (0.05, 0.078), (0.95, 0.078), (1.00, 0.055), (1.00, 0.0)], 'polymere', 14, 'poignee-transport', (1, 2))
    # Sac de deux cents coups, la bande qui en monte.
    fut([(0.10, 0.375, -1.16, 0.02, 0.10), (0.20, 0.42, -1.20, 0.06, 0.12), (1.52, 0.42, -1.20, 0.06, 0.12), (1.62, 0.375, -1.16, 0.02, 0.10)], 'sac', 'sac', y=0.15, k=3, ch=0.03)
    fut([(0.18, 0.10, 0.03, 0.30), (0.90, 0.10, 0.03, 0.30)], 'noir', 'patte-sac', y=0.10, r=0.02)
    bande([(0.43, 0.02), (0.475, 0.22), (0.49, 0.42), (0.475, 0.62), (0.42, 0.78), (0.31, 0.90)], 0.22, 0.57, 0.048)
    bipied(4.40, 0.46, 2.85, 0.75, 0.20)

    def flanc(t, q):
        x, y, z = q.T
        c = np.abs(y) > 0.17
        rivets(t, x, z, c & (z < 0.89), [(k, 0.33) for k in np.arange(-0.9, 2.0, 0.32)] + [(k, 0.83) for k in (-0.9, -0.7, 1.4, 1.7, 1.92)])
        t.pose(np.where(c & (y < 0), boite(x, z, 0.22, 0.98, 0.42, 0.56, 0.02), 1.0), np.array((16, 16, 17)) / 255)
        graver(t, q, 'MINIMI  5,56 x 45', 0.055, -0.30, 0.62, 1)
        graver(t, q, 'F 11 7204', 0.045, -0.30, 0.52, 1)

    def gm(t, q):
        x, y, z = q.T
        c = np.abs(y) > 0.19
        u = (x - 2.5) % 0.16 - 0.08
        t.trait(np.where(c & (x > 2.45) & (x < 3.9) & (z > 0.25) & (z < 0.58), u, 1.0), POLYMERE * 0.45, 0.018, 0.85)

    def toile(t, q):
        x, y, z = q.T
        t.eclat(0.05 * np.sign(np.sin(x * 300) * np.sin(z * 300)))
        for z_ in (-0.30, -0.36):
            t.trait(z - z_, VERT_CAISSE * 0.6, 0.004, 0.8)
        t.pose(np.where(np.abs(y - 0.15) > 0.3, boite(x, z, 0.70, 1.00, -0.62, -0.18, 0.02), 1.0), VERT_CAISSE * 0.72)
        for x_ in (0.36, 1.36):
            t.pose(np.abs(x - x_) - 0.055, VERT_CAISSE * 0.78, 0.8)
        poussiere(t, q, 2712, 0.25)

    def ouies(t, q):
        x, y, z = q.T
        b = np.arctan2(z - a, y)
        u, v = (x - 2.56) % 0.30 - 0.15, ((b + 0.1) % 0.62 - 0.31) * 0.2
        t.pose(np.where((x > 2.6) & (x < 4.4), np.hypot(np.maximum(np.abs(u) - 0.05, 0), v) - 0.026, 1.0), np.array((15, 15, 16)) / 255)
    return {**communs(), **peintres_bande(), 'boitier': matiere(ACIER * 0.82, 2710, flanc), 'garde-main': matiere(POLYMERE, 2720, gm, usure=(POLYMERE * 1.8, 0.5)),
            'crosse': matiere(POLYMERE, 2730, usure=(POLYMERE * 1.8, 0.5), grain=0.05), 'sac': matiere(VERT_CAISSE * 1.05, 2740, toile, usure=(VERT_CAISSE * 1.3, 0.4), taches=0.08), 'pare-chaleur': matiere(ACIER * 0.8, 2750, ouies)}


def mag_58():
    """MAG 58 de 7,62 sur son trépied : boîtier riveté, bande de sa caisse, canon à poignée ; 1,26 m."""
    a = 0.98
    fut([(-1.62, 0.180, 0.44, 1.10), (-1.50, 0.205, 0.34, 1.14), (2.30, 0.205, 0.34, 1.14), (2.42, 0.190, 0.42, 1.10)], 'boitier', 'boitier', r=0.025)
    fut([(-0.62, 0.180, 1.12, 1.24), (-0.50, 0.225, 1.12, 1.32), (0.98, 0.240, 1.12, 1.36), (1.32, 0.190, 1.12, 1.24)], 'boitier', 'couvercle', r=0.05, k=3)
    fut([(0.00, 0.40, 1.00, 1.13), (1.02, 0.40, 1.00, 1.13)], 'acier', 'couloir', y=0.07, r=0.02)
    # Hausse à lamelle couchée ; levier d'armement à droite.
    fut([(-1.30, 0.090, 1.13, 1.22), (-0.72, 0.070, 1.13, 1.20)], 'acier', 'hausse', r=0.015)
    for s in (1, -1):
        fut([(-1.36, 0.016, 1.12, 1.36), (-1.18, 0.016, 1.12, 1.36)], 'acier', 'joue-hausse', y=s * 0.095, r=0.01, ch=0.006)
    fut([(-0.60, 0.020, 0.72, 0.82), (1.90, 0.020, 0.72, 0.82)], 'acier', 'glissiere-armement', y=-0.215, r=0.01)
    tourne((1.62, -0.22, 0.77), (0, -1, 0), [(0, 0.045), (0.12, 0.045), (0.14, 0.075), (0.33, 0.070), (0.35, 0.05), (0.35, 0.0)], 'noir', 12, 'levier-armement', (1, 2))
    fut([(-0.70, 0.115, 0.08, 0.38), (0.72, 0.115, 0.08, 0.38)], 'boitier', 'bloc-detente', r=0.03)
    poignee_pistolet('poignee', ((0.02, 0.15, -8, 0.27, 0.120), (-0.05, -0.02, -14, 0.225, 0.135), (-0.12, -0.22, -17, 0.205, 0.150), (-0.21, -0.50, -18, 0.215, 0.155), (-0.29, -0.78, -18, 0.235, 0.155), (-0.33, -0.93, -18, 0.255, 0.150)))
    sous_garde(0.14, 0.66, 0.09, 0.09, -0.24, 'acier')
    detente(0.38, 0.12, 0.27, 'acier')
    fut([(-1.60, 0.165, 0.46, 1.10, 0.08), (-1.85, 0.150, 0.46, 1.08, 0.12), (-2.30, 0.165, 0.26, 1.08, 0.13), (-3.10, 0.190, -0.18, 1.08, 0.12), (-3.95, 0.200, -0.48, 1.06, 0.11)], 'crosse', 'crosse', k=4, ch=0.02)
    fut([(-3.94, 0.200, -0.49, 1.065, 0.11), (-4.00, 0.205, -0.50, 1.065, 0.12), (-4.08, 0.180, -0.46, 1.03, 0.13)], 'acier', 'couche', k=4, ch=0.02)
    # Canon, tube des gaz et son régulateur, poignée de transport, guidon ; bipied replié dessous.
    rond([(2.25, 0.0), (2.25, 0.195), (2.62, 0.195), (2.64, 0.165), (4.90, 0.140), (7.30, 0.118), (7.32, 0.150), (7.62, 0.150), (7.64, 0.108), (8.00, 0.105)], 'acier', a, plan='canon', n=24)
    cache_flamme(7.92, 8.56, 0.140, 0.045, a)
    rond([(2.38, 0.0), (2.38, 0.110), (5.70, 0.100), (5.72, 0.150), (6.05, 0.150), (6.07, 0.115), (6.24, 0.115), (6.25, 0.0)], 'acier', 0.60, n=16, plan='tube-gaz')
    fut([(5.76, 0.060, 0.66, 0.92), (6.00, 0.060, 0.66, 0.92)], 'acier', 'prise-gaz', r=0.02)
    for s in (1, -1):
        fut([(7.36, 0.016, 1.10, 1.52), (7.58, 0.016, 1.10, 1.52)], 'noir', 'oreille', y=s * 0.085, r=0.01, ch=0.006)
        tourne((6.10, s * 0.10, 0.46), (-1, 0, -0.03), [(0, 0.0), (0, 0.050), (2.70, 0.050), (2.72, 0.085), (2.86, 0.085), (2.86, 0.0)], 'acier', 10, 'jambe-repliee', (1, 2))
    barre((7.47, 0, 1.08), (7.47, 0, 1.44), 0.024, 'acier', 8)
    lacet([(2.75, 0.0, 1.14), (2.78, 0.16, 1.32), (2.84, 0.26, 1.46), (2.98, 0.29, 1.52)], 0.045, 'acier', 'tige-transport', 8)
    tourne((2.92, 0.29, 1.52), (1, 0, 0), [(0, 0.0), (0, 0.06), (0.05, 0.090), (1.12, 0.090), (1.18, 0.06), (1.18, 0.0)], 'polymere', 14, 'poignee-transport', (1, 2))
    # Caisse et bande de 7,62 ; berceau, trépied et pointage.
    caisse_munitions(-0.10, 1.20, 0.42, 1.36, -0.80, 0.62)
    fut([(0.05, 0.16, -0.10, 0.02), (1.05, 0.16, -0.10, 0.02)], 'kaki', 'support-caisse', y=0.32, r=0.02)
    bande([(0.82, 0.56), (0.80, 0.80), (0.72, 1.00), (0.58, 1.12), (0.40, 1.14)], 0.10, 0.71, 0.060)
    fut([(-0.95, 0.10, -0.02, 0.10), (2.10, 0.13, -0.06, 0.10), (2.30, 0.13, -0.06, 0.10)], 'kaki', 'berceau', r=0.03)
    fut([(1.75, 0.250, -0.05, 0.42), (2.15, 0.250, -0.05, 0.42)], 'kaki', 'etrier', r=0.03)
    z = trepied((1.95, -0.20), 6.10, -4.20, 3.10, -3.70, -2.10)
    pointage(-0.80, z, 0.02)
    poutre((-2.10, 0, z), (-0.80, 0, z), 0.10, 0.10, 'kaki', (0, 0, 1), plan='bras-pointage')

    def flanc(t, q):
        x, y, z = q.T
        c = (np.abs(y) > 0.18) & (z < 1.13) & (z > 0.33)
        rivets(t, x, z, c, [(k, 0.42) for k in np.arange(-1.40, 2.3, 0.24)] + [(k, 1.05) for k in (-1.40, -1.10, -0.80, 1.30, 1.55, 1.80, 2.05, 2.25)] + [(k, 0.92) for k in (1.42, 1.92)])
        t.pose(np.where(c & (y < 0), boite(x, z, 0.10, 0.95, 0.46, 0.64, 0.02), 1.0), np.array((16, 16, 17)) / 255)
        t.trait(np.where(c & (x > -1.2), z - 0.90, 1.0), ACIER * 0.5, 0.004, 0.6)
        graver(t, q, 'MAG 58  7,62 x 51', 0.070, -0.42, 0.74, 1)
        graver(t, q, 'F 58 31 906', 0.050, -0.42, 0.62, 1)
    return {**communs(), **peintres_bande(), 'boitier': matiere(ACIER * 0.80, 2810, flanc), 'crosse': matiere(POLYMERE, 2820, usure=(POLYMERE * 1.8, 0.5), grain=0.05),
            'caisse-mun': peindre_caisse([('250 CART. 7,62', 0.112, 1.12, -0.10), ('ORDINAIRES', 0.10, 1.12, -0.28), ('LOT 07-29', 0.09, 1.12, -0.44)])}


def mitrailleuse_12_7():
    """Mitrailleuse lourde de 12,7 mm sur trépied : poignées jumelles, manchon ajouré, canon lourd ; 1,65 m."""
    a = 0.30
    # Boîtier, couvercle, plaque arrière et ses deux poignées de bois.
    fut([(0.62, 0.300, -0.42, 0.62), (0.70, 0.315, -0.46, 0.66), (6.20, 0.315, -0.46, 0.66), (6.28, 0.300, -0.42, 0.62)], 'boitier', 'boitier', r=0.02)
    fut([(2.30, 0.260, 0.64, 0.78), (2.45, 0.285, 0.64, 0.86), (5.20, 0.285, 0.64, 0.86), (5.40, 0.250, 0.64, 0.76)], 'boitier', 'couvercle', r=0.05, k=3)
    fut([(0.50, 0.330, -0.50, 0.70), (0.66, 0.330, -0.50, 0.70)], 'acier', 'plaque', r=0.03)
    for z_, l in ((0.52, 0.98), (-0.32, 0.98)):
        poutre((0.48, 0, z_), (-0.02, 0, z_), 0.30, 0.10, 'acier', (0, 0, 1), plan='bras-poignee')
        poutre((0.02, -0.52, z_), (0.02, 0.52, z_), 0.16, 0.08, 'acier', (0, 0, 1), plan='traverse-poignee')
    for s in (1, -1):
        tourne((0.02, s * 0.44, 0.10), (0, 0, 1), [(-0.40, 0.0), (-0.40, 0.085), (-0.34, 0.10), (-0.05, 0.125), (0.15, 0.125), (0.33, 0.10), (0.39, 0.085), (0.39, 0.0)], 'noyer', 18, 'poignee-bois', (1, 2))
    fut([(0.18, 0.09, 0.02, 0.24), (0.40, 0.07, 0.02, 0.24)], 'acier', 'detente-papillon', r=0.04)
    rond([(0.50, 0.12), (0.30, 0.12), (0.28, 0.10), (0.28, 0.0)], 'acier', -0.05, n=16, plan='tampon')
    # Hausse, levier d'armement, couloir, bande et caisse.
    fut([(1.30, 0.13, 0.65, 0.76), (2.00, 0.11, 0.65, 0.74)], 'acier', 'hausse', r=0.02)
    fut([(1.34, 0.17, 0.74, 1.12), (1.40, 0.17, 0.74, 1.12)], 'acier', 'planche-hausse', r=0.02, ch=0.006)
    tourne((2.10, -0.31, 0.16), (0, -1, 0), [(0, 0.055), (0.10, 0.055), (0.12, 0.10), (0.42, 0.09), (0.45, 0.06), (0.45, 0.0)], 'acier', 14, 'levier-armement', (1, 2))
    fut([(1.55, 0.030, 0.06, 0.26), (3.30, 0.030, 0.06, 0.26)], 'acier', 'glissiere-armement', y=-0.33, r=0.02)
    fut([(3.05, 0.50, 0.42, 0.62), (4.75, 0.50, 0.42, 0.62)], 'acier', 'couloir', y=0.06, r=0.02)
    caisse_munitions(2.85, 4.75, 0.72, 2.20, -1.05, 0.40)
    fut([(2.95, 0.52, -1.16, -1.06), (4.65, 0.52, -1.16, -1.06)], 'kaki', 'plateau-caisse', y=1.10, r=0.02)
    for x in (3.10, 4.50):
        poutre((x, 0.30, -0.36), (x, 0.80, -1.10), 0.12, 0.07, 'kaki', (1, 0, 0), plan='bras-caisse')
    bande([(1.40, 0.32), (1.36, 0.52), (1.20, 0.68), (0.95, 0.72), (0.70, 0.64), (0.46, 0.60)], 3.12, 1.38, 0.102)
    # Manchon ajouré, canon, poignée de transport.
    rond([(6.20, 0.0), (6.20, 0.33), (6.30, 0.365), (8.55, 0.365), (8.62, 0.33), (8.62, 0.0)], 'manchon', a, n=28, plan='manchon')
    rond([(8.50, 0.27), (8.95, 0.27), (9.00, 0.235), (11.0, 0.225), (16.10, 0.185), (16.14, 0.17), (16.14, 0.064), (15.8, 0.064), (15.8, 0.0)], 'acier', a, n=24, plan='canon')
    lacet([(9.30, 0, a + 0.22), (9.30, 0.0, a + 0.52), (9.42, 0.0, a + 0.64), (10.50, 0.0, a + 0.64), (10.62, 0.0, a + 0.52), (10.62, 0.0, a + 0.22)], 0.05, 'acier', 'poignee-canon', 8)
    tourne((9.50, 0, a + 0.64), (1, 0, 0), [(0, 0.05), (0.02, 0.095), (0.90, 0.095), (0.92, 0.05)], 'noyer', 14, 'prise-canon', (1, 2))
    # Berceau, trépied, pointage.
    fut([(4.95, 0.36, -0.95, -0.44), (5.65, 0.36, -0.95, -0.44)], 'kaki', 'berceau', r=0.05)
    for s in (1, -1):
        boulon(5.30, -0.66, s * 0.36, 0.13, 'acier', 0.05, 12)
    z = trepied((5.30, -1.10), 9.90, -1.70, 3.60, -4.40, 0.60, r=0.16)
    pointage(1.60, z, -0.44)
    poutre((0.60, 0, z), (1.60, 0, z), 0.12, 0.12, 'kaki', (0, 0, 1), plan='bras-pointage')

    def flanc(t, q):
        x, y, z = q.T
        c = (np.abs(y) > 0.28) & (z < 0.655)
        rivets(t, x, z, c, [(k, -0.36) for k in np.arange(0.90, 6.1, 0.42)] + [(k, 0.56) for k in (0.90, 1.32, 1.74, 2.4, 5.2, 5.6, 6.0)], 0.028)
        t.trait(np.where(c, z + 0.24, 1.0), ACIER * 0.5, 0.005, 0.6)
        t.pose(np.where(c & (y < 0), boite(x, z, 3.10, 4.70, 0.36, 0.58, 0.03), 1.0), np.array((16, 16, 17)) / 255)
        graver(t, q, 'CAL. 12,7 x 99', 0.110, 2.70, 0.20, 1)
        graver(t, q, 'F 127 4418', 0.080, 2.70, 0.03, 1)

    def trous(t, q):
        x, y, z = q.T
        b = np.arctan2(z - a, y) / (2 * math.pi) * 8
        k = np.floor((x - 6.42) / 0.34)
        u, v = (x - 6.42) % 0.34 - 0.17, ((b + 0.5 * (k % 2)) % 1 - 0.5) * 2 * math.pi * 0.365 / 8
        d = np.where((x > 6.42) & (x < 8.46), np.hypot(u, v) - 0.088, 1.0)
        t.pose(d, np.array((15, 15, 16)) / 255)
        t.trait(d - 0.006, ACIER * 1.5, 0.005, 0.5)
    return {**communs(), **peintres_bande(), 'boitier': matiere(ACIER * 0.82, 2910, flanc), 'manchon': matiere(ACIER * 0.82, 2920, trous), 'noyer': bois(NOYER * 0.85, 2930),
            'caisse-mun': peindre_caisse([('100 CART. 12,7', 0.17, 4.62, -0.32), ('PERFORANTES', 0.13, 4.62, -0.54), ('LOT 12-28', 0.12, 4.62, -0.74)], graine=2940)}

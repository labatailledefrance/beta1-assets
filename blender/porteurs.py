# Porteurs du programme PPT (E-01) : importé par terrestres.py. Le châssis 8 × 8 et la cabine blindée du PPLOG,
# en plateau bâché (PPT) et en dépanneur à grue (PPLD). Cotes approchées, formes relevées sur une photographie.
from camions import *
from trm import peindre_bache, peindre_rideau, plateau_bache

BACHE = (-4.70, 1.72)


def ppt():
    chassis(False); cabine(); pare_brise(); nez()
    mobiles = tourelleau()
    secours((2.16, -0.30, 2.02))
    plateau_bache(*BACHE, z=1.52, haut=3.44)
    antenne((2.50, 1.02, 2.90), 1.9)
    P = peintres(2601, '6143 0218')
    P.update({'plateau': peindre_caisse(CAMO_PLATEAU, 2611, boue=(1.0, 1.9)), 'plancher': peindre_plancher,
              'bache': peindre_bache(CAMO_PLATEAU, 2613, BACHE, 6), 'rideau': peindre_rideau(CAMO_PLATEAU, 2616),
              'corde': gris(np.array((150, 140, 108)) / 255, 2619, 2.0)})
    return P, mobiles


# ---------------------------------------------------------------------------
# Dépanneur.


def porte(f, u0, u1, v0, v1, plan):
    """Porte de coffre et sa poignée encastrée."""
    plaque(f, cadre(u0, u1, v0, v1, 0.02), 0.014, 'caisse', plan=plan, pas=(2, 1))
    m = u1 - 0.09
    plaque(lambda p: f(np.asarray(p, float) + (m, (v0 + v1) / 2, 0.012)), cadre(-0.035, 0.035, -0.06, 0.06, 0.012), 0.005, 'ouie', 'ouie', plan='poignee-coffre', c=0.001)


def carrosserie():
    """Coffres : hauts derrière la cabine, bas jusqu'à l'arrière, passages de roue découpés."""
    B = [(1.22, 0.80), (1.245, 1.0)]
    coque([(-4.82, [(1.19, 1.12), (1.225, 1.22), (1.225, 2.00), (1.14, 2.12), (0.0, 2.14)]),
           (-4.70, [*B, (1.245, 2.06), (1.16, 2.19), (0.0, 2.21)]),
           (-0.02, [*B, (1.245, 2.06), (1.16, 2.19), (0.0, 2.21)]),
           (0.20, [*B, (1.245, 2.38), (1.16, 2.50), (0.0, 2.50)]),
           (0.74, [*B, (1.245, 2.38), (1.16, 2.50), (0.0, 2.50)])],
          [(x, R + 0.05, 0.77) for x in AR], sortes=('coffre', 'coffre-dessus'), bouts=('coffre', 'coffre'), fond=0.60, plan='coffres')
    for x in AR:
        aile(x, R + 0.05, 0.77, 1.245, 8 if x == AR[0] else 0, 180 if x == AR[0] else 172, l=0.025, e=0.05, plan=f'aile-coffre{x}')
    for s in (1, -1):
        L = [(1.30, rectangle(0.98, 1.98, *sorted((s * 0.52, s * 1.24)))), (2.60, rectangle(0.98, 1.98, *sorted((s * 0.52, s * 1.24)))),
             (2.94, rectangle(1.02, 1.92, *sorted((s * 0.52, s * 0.96))))]
        loft(L, 'coffre', 'coffre', 'passage', plan=f'coffre-haut{s}')
        h = face((1.48, s * 1.242, 1.30), (-s, 0, 0), (0, 0, 1))
        porte(h, -0.44, 0.44, 0.13, 1.27, 'porte-haute')
        plaque(h, cadre(-0.42, 0.42, 0.045, 0.085), 0.003, 'jaune', plan='jaune-coffre', c=0.001, pas=(2, 1))
        k = lambda x, z: face((x, s * 1.247, z), (-s, 0, 0), (0, 0, 1))
        porte(k(0.46, 0.0), -0.23, 0.23, 0.92, 2.34, 'porte-etroite')
        porte(k(-0.02, 0.0), -0.19, 0.19, 1.42, 1.98, 'porte-moyenne')
        for x, l in ((-0.95, 0.66), (-2.35, 0.66), (-3.78, 0.68)):
            porte(k(x, 0.0), -l, l, 1.76, 2.04, f'abattant{l}')
        plaque(k(-2.40, 1.69), cadre(-2.02, 2.02, -0.020, 0.020), 0.003, 'jaune', plan='jaune-long', c=0.001, pas=(2, 1))
        for x in (0.46, -1.24, -2.65):
            plaque(k(x, 0.86 if x > 0 else 1.44), cadre(-0.04, 0.04, -0.022, 0.022), 0.012, 'plastique', 'feu-orange', plan='repetiteur', local=0, c=0.003)
        barre((-4.60, s * 1.02, 2.20), (-4.60, s * 1.02, 2.62), 0.020, 'coffre', 6)          # garde-corps arrière
        tuyau([(-4.60, s * 1.02, 2.62), (-4.50, s * 1.02, 2.72), (-4.12, s * 1.02, 2.72), (-4.02, s * 1.02, 2.62), (-4.02, s * 1.02, 2.20)], 0.020, 'coffre', 6,
              plan='tube-coffre')
        for z, e in ((2.26, 0.0), (2.32, 0.12)):    # barres de remorquage, couchées sur les coffres
            barre((-3.4 + e, s * 1.02, z), (-1.1 + e, s * 0.94, z), 0.035, 'jaune', 8, (1, 2))
    pave(repere(), 1.05, 1.90, -0.52, 0.52, 1.40, 2.10, 'chassis', 'chassis', 'chassis', plan='groupe', pas=(1, 1))


def grue():
    """Grue : couronne, bâti, flèche à deux éléments vers l'arrière, vérins, treuils, moufle et garde-corps."""
    o = np.array((-2.25, 0.0, 2.20))
    tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.64), (0.10, 0.64), (0.12, 0.54), (0.26, 0.54), (0.28, 0.60), (0.36, 0.60), (0.36, 0.0)], 'coffre', 24, 'couronne-grue', (2, 3))
    a, b = np.array((-0.72, 0.0, 2.84)), np.array((-5.02, 0.0, 3.52))
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array((-d[2], 0.0, d[0])) * -1
    for s in (1, -1):
        y = np.array((0, s * 0.30, 0))
        poutre((-2.70, s * 0.30, 2.62), a + y + (-0.05, 0, -0.02), 0.07, 0.40, 'coffre', plan='bati')
        poutre((-1.90, s * 0.30, 2.60), a + y + (0.10, 0, 0.0), 0.05, 0.22, 'plastique', plan='bati-bas')
        p, q = np.array((-1.95, s * 0.36, 2.50)), a + d * 2.35 + (0, s * 0.27, -0.05)
        m = p + (q - p) * 0.62
        barre(p, m, 0.085, 'verin', 12, (1, 2)); barre(m, q, 0.050, 'galva', 10, (1, 2))
        # Garde-corps le long de la flèche.
        r = [a + d * k + n * h + (0, s * 0.27, 0) for k, h in ((0.25, 0.26), (0.32, 0.42), (3.9, 0.44), (4.05, 0.28))]
        tuyau(r, 0.020, 'coffre', 6, plan='tube-coffre')
        for k in (1.4, 2.6):
            barre(a + d * k + n * 0.20 + (0, s * 0.22, 0), a + d * k + n * 0.43 + (0, s * 0.27, 0), 0.018, 'coffre', 5)
    poutre(a - d * 0.15, a + d * 3.05, 0.42, 0.46, 'fleche', haut=n, plan='fleche', graine=1)
    poutre(a + d * 3.0, a + d * 4.02, 0.32, 0.36, 'fleche', haut=n, plan='fleche-2', graine=2)
    tourne(a - (0, 0.40, 0), (0, 1, 0), [(0, 0.0), (0, 0.13), (0.80, 0.13), (0.80, 0.0)], 'plastique', 14, 'axe', (1, 2))
    for c in ((-0.35, 0.0, 3.10), (-0.42, 0.0, 2.74)):      # treuils
        tourne(np.array(c) - (0, 0.33, 0), (0, 1, 0), [(0, 0.0), (0, 0.20), (0.04, 0.20), (0.04, 0.145), (0.62, 0.145), (0.62, 0.20), (0.66, 0.20), (0.66, 0.0)], 'treuil', 18,
               'treuil', (1, 2), peint=True)
        for s in (1, -1):
            pave(repere(c), -0.12, 0.12, s * 0.38 - 0.04, s * 0.38 + 0.04, -0.14, 0.14, 'coffre', 'coffre', 'coffre', plan='palier')
    for s in (1, -1):
        barre(np.array((-0.38, s * 0.10, 3.26)), a + d * 4.1 + n * 0.30 + (0, s * 0.10, 0), 0.008, 'cable', 4, (1, 2))
    # Tête : joues, poulies, brins, moufle et crochet.
    t = a + d * 4.18
    for s in (1, -1):
        f = face(t + (0, s * 0.17, 0), d * s, n)
        plaque(f, [(-0.24, -0.26), (0.16, -0.34), (0.30, -0.10), (0.26, 0.26), (0.02, 0.36), (-0.24, 0.20)] if s > 0 else
               [(-0.16, -0.34), (0.24, -0.26), (0.24, 0.20), (-0.02, 0.36), (-0.26, 0.26), (-0.30, -0.10)], 0.035, 'fleche', plan=f'joue{s}')
    for k, h in ((0.02, 0.16), (0.10, -0.16)):
        tourne(t + d * k + n * h - (0, 0.15, 0), (0, 1, 0), [(0, 0.0), (0, 0.15), (0.03, 0.15), (0.06, 0.12), (0.09, 0.15), (0.21, 0.15), (0.24, 0.12), (0.27, 0.15), (0.30, 0.15),
                                                           (0.30, 0.0)], 'plastique', 16, 'poulie', (2, 2))
    c = t + d * 0.12 + n * -0.18
    bas = np.array((c[0], 0.0, 2.62))
    for y in (-0.09, -0.03, 0.03, 0.09):
        barre(c + (0, y, -0.12), bas + (0, y, 0.16), 0.008, 'cable', 4, (1, 2))
    pave(repere(bas), -0.10, 0.10, -0.14, 0.14, -0.10, 0.18, 'jaune', 'jaune', 'jaune', plan='moufle')
    e = np.radians(np.linspace(100, 400, 11))
    tuyau([bas + (0.105 * math.cos(k), 0, -0.24 + 0.115 * math.sin(k)) for k in e], 0.028, 'plastique', 7, plan='crochet', pas=(2, 2))
    tuyau([(-4.20, 0.45, 2.30), (-3.9, 0.52, 2.27), (-3.4, 0.42, 2.27), (-3.0, 0.50, 2.27)], 0.020, 'cable', 5, plan='tube-cable')


def relevage():
    """Bras de relevage arrière, replié : poutre, traverse et fourches."""
    poutre((-4.60, 0, 1.00), (-5.24, 0, 0.78), 0.30, 0.26, 'coffre', plan='bras-relevage')
    poutre((-5.26, -0.86, 0.80), (-5.26, 0.86, 0.80), 0.16, 0.18, 'coffre', haut=(0, 0, 1), plan='traverse-relevage')
    for s in (1, -1):
        poutre((-5.30, s * 0.72, 0.80), (-5.30, s * 0.72, 1.46), 0.12, 0.10, 'coffre', haut=(1, 0, 0), plan='fourche')
        barre((-4.80, s * 0.20, 1.44), (-5.16, s * 0.20, 0.90), 0.050, 'verin', 8, (1, 2))
        manille(np.array((-4.98, s * 0.46, 0.74)), (-1, 0, 0), 0.075)
    tourne((-5.18, -0.28, 1.24), (0, 1, 0), [(0, 0.0), (0, 0.13), (0.03, 0.13), (0.03, 0.09), (0.53, 0.09), (0.53, 0.13), (0.56, 0.13), (0.56, 0.0)], 'treuil', 14, 'treuil-ar',
           (1, 2), peint=True)


def peindre_treuil(q, flou):
    """Tambour : joues peintes, câble enroulé."""
    h, r, a = q.T
    t = Toile(len(q), VERT_CE * 0.85, flou)
    k = (r < 0.16) & (h > 0.02) & (h < 0.64)
    t.pose(np.where(k, -1.0, 1.0), ACIER * 0.95)
    t.eclat(np.where(k, 0.35 * np.sin(h * 2 * math.pi / 0.020), 0.0) + 0.08 * bruit(np.stack([h * 40, a * 3, r * 9], 1), 2641))
    return t.c


def ppld():
    chassis(False); cabine(); pare_brise(); nez()
    mobiles = tourelleau()
    carrosserie(); grue(); relevage()
    for s in (1, -1):                           # gyrophares
        tourne((4.02, s * 0.86, 2.955), (0, 0, 1), [(0, 0.0), (0, 0.075), (0.03, 0.075), (0.035, 0.06), (0.13, 0.055), (0.15, 0.03), (0.15, 0.0)], 'gyrophare', 12, 'gyrophare',
               (1, 2), peint=True)
    antenne((2.50, 1.02, 2.90), 1.9)
    P = peintres(2651, '6153 0027')
    c = peindre_caisse(CAMO_PLATEAU, 2661, boue=(0.7, 1.7))
    P.update({'coffre': c, 'coffre-dessus': c, 'fleche': lambda q, flou: peindre_fleche(q, flou), 'verin': gris(VERT_CE * 1.05, 2663, 1.6),
              'cable': gris(ACIER * 0.8, 2664, 2.0), 'treuil': peindre_treuil, 'gyrophare': peindre_gyrophare, 'aile': c})
    return P, mobiles


def peindre_fleche(q, flou):
    """Flèche camouflée ; `poutre` peint en (longueur, tour, graine), une joue au point du modèle."""
    t = Toile(len(q), (0, 0, 0), flou)
    t.c = centre_europe(q * (1.0, 1.3, 1.0), 2662, 1.0).astype(np.float32)
    patine(t, q, 2665, (0.9, 0.9, 0.9), 1.1)
    t.eclat(0.035 * bruit(q * 30, 2666))
    return t.c


def peindre_gyrophare(q, flou):
    h, r, a = q.T
    t = Toile(len(q), np.array((232, 128, 22)) / 255, flou)
    t.eclat(0.35 * np.sin(a * 2 + 0.6) * np.clip(h * 10, 0, 1))
    t.pose(h - 0.036, NOIR)
    return t.c

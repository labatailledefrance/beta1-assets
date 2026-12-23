# Lanceurs, grenades, drone et outils vus seuls (E-01) : AT4 CS, poste Akeron MP, lance-flammes, LBD, grenades, drone
# léger, bouclier, pelle, masse, brancard. Importé par armement.py ; unités de mecanique.py (décimètres). Origine à la
# poignée, au milieu de l'objet, ou au sol pour ce qui s'y pose (lance-flammes, poste de tir, brancard).
from fusils import detente, peindre_lance, poignee_pistolet, sous_garde, viseur_ferme
from mecanique import *

OLIVE = np.array((78, 84, 56)) / 255
JAUNE_MARQUE = np.array((206, 172, 48)) / 255
ALU_BRUT = np.array((158, 160, 160)) / 255


def debout(profil, sorte, o=(0.0, 0.0, 0.0), n=24, plan=None, pas=(1, 2), **k):
    """Pièce de révolution d'axe Z : `profil` = [(z, rayon)]."""
    tourne(o, (0, 0, 1), profil, sorte, n, plan, pas, **k)


def sangle(P, l, sorte='sangle', plan=None, e=0.022, pas=(1, 1), cote=None):
    """Sangle plate le long de `P` = [(x, y, z)], large de `l`, posée sur le côté ; vue des deux faces."""
    P = np.asarray(P, float)
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    lat = np.cross(d, (0.0, 0.0, 1.0)); m = np.linalg.norm(lat, axis=1, keepdims=True)
    lat = np.where(m > 0.05, lat / np.maximum(m, 1e-6), (0.0, 1.0, 0.0))
    if cote is not None:
        lat = np.asarray(cote, float) - d * (d @ np.asarray(cote, float))[:, None]
        lat /= np.linalg.norm(lat, axis=1, keepdims=True)
    h = np.cross(lat, d)
    A = []
    for p, a, b in zip(P, lat * l / 2, h * e / 2):
        A.append([p - a - b, p + a - b, p + a + b, p - a + b, p - a - b])
    peau(fermer(np.array(A)), plan or plan_neuf(sorte), sorte, pas)


def tisse(couleur, graine):
    def dessin(t, q):
        x, y, z = q.T
        t.eclat(0.07 * np.sin((x + y) * 160) * np.sin((z + y * 0.5) * 160))
        poussiere(t, q, graine + 1, 0.16)
    return matiere(couleur, graine, dessin, usure=(np.asarray(couleur) * 1.3, 0.4), taches=0.07)


# ---------------------------------------------------------------------------
# Lanceurs.


def at4_cs():
    """AT4 CS de 84 mm : tube de fibre à usage unique, embouts de mousse, organes de visée, sangle ; 1,04 m."""
    rond([(-4.30, 0.0), (-4.30, 0.50), (-2.55, 0.50), (-2.50, 0.475), (4.30, 0.475), (4.30, 0.0)], 'tube', 0.0, n=32, plan='tube', pas=(1, 2), peint=True)
    rond([(4.10, 0.46), (4.12, 0.585), (4.20, 0.610), (5.02, 0.610), (5.12, 0.580), (5.12, 0.455), (4.98, 0.440), (4.95, 0.0)], 'gomme', 0.0, n=32, plan='embout-avant')
    rond([(-4.10, 0.48), (-4.12, 0.605), (-4.20, 0.630), (-5.08, 0.630), (-5.18, 0.600), (-5.18, 0.470), (-5.00, 0.450), (-4.95, 0.0)], 'gomme', 0.0, n=32, plan='embout-arriere')
    for x in (-3.35, 2.95):
        rond([(x - 0.10, 0.46), (x - 0.10, 0.520), (x + 0.10, 0.520), (x + 0.10, 0.46)], 'acier', 0.0, n=32, plan='collier')
    # Mécanisme de mise à feu sur le dessus, sûretés, détente à bouton.
    fut([(-0.55, 0.130, 0.42, 0.66), (1.75, 0.130, 0.42, 0.66)], 'boitier', 'mecanisme', y=-0.05, r=0.05, k=3, ch=0.03)
    fut([(1.10, 0.075, 0.64, 0.76), (1.42, 0.060, 0.64, 0.80)], 'rouge', 'bouton-feu', y=-0.05, r=0.04, k=3)
    tourne((-0.25, -0.05, 0.64), (0, 0, 1), [(0, 0.075), (0.07, 0.075), (0.09, 0.055), (0.09, 0.0)], 'acier', 14, 'axe-armement', (0, 0))
    plat([(-0.30, 0.70), (0.42, 0.72), (0.46, 0.78), (0.40, 0.82), (-0.30, 0.79)], -0.09, -0.02, 'acier', 'levier-armement')
    # Visées sous leurs volets, à gauche du tube.
    for x, L in ((1.95, 0.52), (-0.05, 0.62)):
        fut([(x, 0.085, 0.36, 0.60), (x + L, 0.085, 0.36, 0.60)], 'boitier', f'volet-{L:.2f}', y=0.30, r=0.03)
        fut([(x + 0.06, 0.055, 0.58, 0.86), (x + 0.14, 0.055, 0.58, 0.86)], 'acier', 'oeilleton', y=0.30, r=0.015, ch=0.006)
    # Appui d'épaule et poignée avant repliés sous le tube.
    membre([(-1.70, -0.52, 0, 0.62, 0.20), (-1.72, -0.60, 2, 0.60, 0.22), (-1.76, -0.68, 4, 0.52, 0.20)], 'boitier', 'appui-epaule', r=0.12, k=3, ch=0.02)
    membre([(1.30, -0.50, 0, 0.60, 0.09), (1.30, -0.62, 0, 0.60, 0.10), (1.30, -0.70, 0, 0.54, 0.09)], 'boitier', 'poignee-avant', r=0.07, k=3, ch=0.02)
    # Sangle de transport.
    t = np.linspace(0, 1, 15)
    sangle(np.stack([-3.35 + 6.30 * t, -0.20 - 0.10 * np.sin(math.pi * t), -0.50 - 0.95 * np.sin(math.pi * t) ** 0.8], 1), 0.34)

    def tube(q, flou):
        """q = (abscisse, rayon, angle) ; angle 0 : vers -Y, puis le haut."""
        x, r, a = q.T
        t = Toile(len(q), OLIVE, flou)
        t.eclat(0.05 * bruit(q * np.array((1.2, 1, 1.0)), 3001) + 0.04 * bruit(q * np.array((3.0, 1, 24.0)), 3002) + 0.03 * bruit(q * np.array((40.0, 1, 20.0)), 3003))
        # Flanc gauche et flanc droit : l'angle ramené à une hauteur sur la génératrice.
        for cote, a0 in ((1, G), (-1, D)):
            v = ((a - a0 + math.pi) % (2 * math.pi) - math.pi) * 0.475 * SENS[cote]
            u = -x if cote > 0 else x
            ou = (np.abs(v) < 0.6) * 1.0
            t.pose(np.where(ou > 0, boite(x, v, 2.00, 2.85, -0.36, 0.36, 0.03), 1.0), np.array((212, 210, 198)) / 255, 0.92)
            for k in range(3):                      # vignettes du mode d'emploi
                x_ = 2.10 + 0.235 * k
                t.trait(np.where(ou > 0, boite(x, v, x_, x_ + 0.20, -0.08, 0.30, 0.01), 1.0), NOIR, 0.004, 0.9)
                t.pose(np.where(ou > 0, np.hypot(x - x_ - 0.07, v - 0.20) - 0.028, 1.0), NOIR, 0.9)
                t.trait(np.where((ou > 0) & (x > x_ + 0.02) & (x < x_ + 0.18), v - 0.11 - 0.06 * k * (x - x_), 1.0), NOIR, 0.012, 0.9)
            for k in range(4):
                t.trait(np.where((ou > 0) & (x > 2.08) & (x < 2.76 - 0.1 * (k % 2)), v + 0.16 + 0.045 * k, 1.0), NOIR, 0.006, 0.7)
            for mots, h, x_, v_ in (('AT4 CS', 0.20, -2.20, 0.02), ('84 MM', 0.11, -2.20, -0.18), ('LOT 04-28', 0.08, -2.20, -0.32)):
                L = {0.20: 1.05, 0.11: 0.62, 0.08: 0.62}[h]
                ecrire(t, mots, h, u, v, -(x_ + L) if cote > 0 else x_, v_, JAUNE_MARQUE, ou, 0.9, flou=0.0035, points=34)
        t.pose(np.abs(x - 3.62) - 0.14, JAUNE_MARQUE * 0.92)
        t.pose(np.abs(x - 3.40) - 0.035, NOIR)
        t.trait(x + 2.52, OLIVE * 0.4, 0.010, 0.9)
        return t.c
    # Angles, dans le repère de `tourne`, des génératrices du flanc gauche (+Y) et du flanc droit (-Y).
    G, D = angle_x((0, 1, 0)), angle_x((0, -1, 0))
    return {**communs(), 'tube': tube, 'boitier': matiere(OLIVE * 0.62, 3010, usure=(OLIVE * 1.3, 0.6)), 'rouge': matiere(np.array((158, 38, 32)) / 255, 3011, usure=(NU, 0.4)), 'sangle': tisse(OLIVE * 0.75, 3012)}


def angle_x(v):
    """Angle, autour d'un axe X (repère de `tourne`), de la direction `v`."""
    p = np.cross((1.0, 0.0, 0.0), (0.0, 0.0, 1.0)); q = np.cross((1.0, 0.0, 0.0), p)
    return math.atan2(np.dot(v, q), np.dot(v, p)) % (2 * math.pi)


def montee(cote):
    """+1 si l'angle croît vers le haut sur le flanc `cote` d'une pièce d'axe X, sinon -1."""
    a = angle_x((0, cote, 0))
    return 1 if (angle_x((0, cote, 0.1)) - a + math.pi) % (2 * math.pi) - math.pi > 0 else -1


SENS = {1: montee(1), -1: montee(-1)}


def poste_akeron_mp():
    """Poste de tir Akeron MP : tube de lancement dans son berceau, bloc de visée à deux optiques, trépied bas ; au sol."""
    a = 3.30                    # axe du tube
    rond([(-6.30, 0.0), (-6.30, 0.70), (6.30, 0.70), (6.30, 0.0)], 'tube', a, n=32, plan='tube', pas=(1, 2), peint=True)
    for x0, x1, s in ((6.20, 6.85, 1), (-6.20, -6.85, -1)):
        rond([(x0, 0.68), (x0, 0.86), (x0 + s * 0.06, 0.90), (x1 - s * 0.10, 0.90), (x1, 0.82), (x1, 0.70), (x1 - s * 0.10, 0.66), (x1 - s * 0.08, 0.0)], 'gomme', a, n=32, plan=f'embout-{s}')
    for x in (-3.60, -0.60, 3.40):
        rond([(x - 0.10, 0.69), (x - 0.10, 0.755), (x + 0.10, 0.755), (x + 0.10, 0.69)], 'boitier', a, n=32, plan='collier')
    lacet([(-1.55, 0, a + 0.72), (-1.50, 0, a + 1.12), (-1.36, 0, a + 1.22), (0.10, 0, a + 1.22), (0.24, 0, a + 1.12), (0.29, 0, a + 0.72)], 0.055, 'boitier', 'poignee-tube', 8)
    # Berceau et bloc de visée, à gauche du tube.
    fut([(-2.30, 0.32, a - 1.12, a - 0.66), (2.50, 0.32, a - 1.12, a - 0.66)], 'boitier', 'berceau', r=0.06, k=3, ch=0.04)
    fut([(-1.55, 0.44, a - 1.00, a + 0.78, 0.12), (-1.20, 0.60, a - 1.10, a + 0.95, 0.14), (1.10, 0.62, a - 1.10, a + 1.02, 0.14), (1.45, 0.58, a - 1.02, a + 0.98, 0.14)], 'visee', 'visee', y=1.48, k=3, ch=0.05)
    fut([(1.40, 0.60, a - 1.06, a + 1.06, 0.12), (1.95, 0.60, a - 1.06, a + 1.10, 0.12)], 'gomme', 'capot-optique', y=1.48, k=3, ch=0.03)
    for y, z, r in ((1.28, a + 0.46, 0.34), (1.72, a - 0.30, 0.26), (1.22, a - 0.62, 0.16)):
        rond([(1.90, r + 0.05), (1.99, r + 0.05), (2.00, r + 0.03), (2.00, r), (1.94, r * 0.97)], 'noir', z, y, 24, f'bague-{r:.2f}'); lentille(1.945, r, z, y, n=24, creux=0.05)
    # Oculaire et son œilleton, écran, deux poignées de pointage.
    tourne((-1.50, 1.48, a + 0.42), (-1, 0, 0), [(0, 0.26), (0.30, 0.26), (0.34, 0.22), (0.42, 0.24), (0.72, 0.31), (0.76, 0.29), (0.74, 0.19), (0.52, 0.16), (0.52, 0.0)], 'gomme', 22, 'oculaire', (1, 2))
    for y in (0.98, 1.98):
        membre([(-1.62, a - 0.42, 0, 0.13, 0.11), (-1.72, a - 0.85, -12, 0.13, 0.12), (-1.84, a - 1.35, -12, 0.15, 0.12)], 'polymere', 'poignee', y=y, r=0.09, k=3, ch=0.02)
    fut([(-1.80, 0.62, a - 0.46, a - 0.28), (-1.45, 0.62, a - 0.46, a - 0.28)], 'boitier', 'barre-poignees', y=1.48, r=0.04)
    tourne((-1.86, 1.98, a - 0.42), (0, 0, 1), [(0, 0.07), (0.16, 0.07), (0.18, 0.05), (0.18, 0.0)], 'rouge', 12, 'bouton-tir', (0, 0))
    fut([(-0.60, 0.40, a + 0.98, a + 1.30), (0.50, 0.40, a + 0.98, a + 1.30)], 'gomme', 'batterie', y=1.48, r=0.06, k=3, ch=0.03)
    lacet([(-0.70, 1.20, a - 1.02), (-0.95, 0.90, a - 1.45), (-1.60, 0.55, a - 1.50), (-2.25, 0.25, a - 1.10)], 0.06, 'gomme', 'cable', 8)
    # Tête et trépied à jambes repliables.
    debout([(a - 1.95, 0.0), (a - 1.95, 0.28), (a - 1.60, 0.34), (a - 1.30, 0.34), (a - 1.26, 0.26), (a - 1.10, 0.26), (a - 1.10, 0.0)], 'boitier', (0.2, 0.45, 0), 24, 'tete')
    fut([(-0.30, 0.60, a - 1.20, a - 1.04), (0.80, 0.60, a - 1.20, a - 1.04)], 'boitier', 'platine', y=0.55, r=0.05)
    c = np.array((0.2, 0.45, a - 1.62))
    for k, b in enumerate(((5.40, 0.45, 0.14), (-3.60, 3.90, 0.14), (-3.60, -3.00, 0.14))):
        b = np.array(b); d = b - c; n = np.linalg.norm(d); d = d / n
        tourne(c + d * 0.22, d, [(0, 0.0), (0, 0.13), (0.10, 0.17), (0.34, 0.17), (0.40, 0.125), (0.55 * n, 0.125), (0.555 * n, 0.155), (0.61 * n, 0.155), (0.615 * n, 0.095), (n - 0.24, 0.095), (n - 0.24, 0.0)], 'boitier', 16, 'jambe', (1, 2))
        h = d * (1, 1, 0); h /= np.linalg.norm(h); e = np.cross((0, 0, 1), h); o = b * (1, 1, 0)
        dalle([o + h * u + e * v + (0, 0, w) for u, v, w in ((-0.20, -0.30, 0.13), (-0.20, 0.30, 0.13), (0.26, 0.16, -0.04), (0.26, -0.16, -0.04))], 0.06, 'beche', 'boitier')

    G, D = angle_x((0, 1, 0)), angle_x((0, -1, 0))

    def tube(q, flou):
        x, r, a_ = q.T
        t = Toile(len(q), OLIVE * 0.95, flou)
        t.eclat(0.05 * bruit(q * np.array((0.8, 1, 1.0)), 3101) + 0.035 * bruit(q * np.array((2.0, 1, 24.0)), 3102))
        for cote, a0 in ((1, G), (-1, D)):
            v = ((a_ - a0 + math.pi) % (2 * math.pi) - math.pi) * 0.70 * SENS[cote]
            u = -x if cote > 0 else x
            for mots, h, x_, L, v_ in (('MISSILE AKERON MP', 0.22, -5.90, 2.9, 0.02), ('DE COMBAT', 0.14, -5.90, 1.05, -0.22)):
                ecrire(t, mots, h, u, v, -(x_ + L) if cote > 0 else x_, v_, JAUNE_MARQUE, (np.abs(v) < 0.7) * 1.0, 0.9, flou=0.004, points=34)
            t.pose(np.where(np.abs(v) < 0.8, boite(x, v, 4.10, 5.10, -0.30, 0.30, 0.04), 1.0), np.array((206, 204, 192)) / 255, 0.9)
            for k in range(6):
                t.trait(np.where((x > 4.20) & (x < 4.98 - 0.16 * (k % 3)) & (np.abs(v) < 0.8), v - 0.20 + 0.08 * k, 1.0), NOIR, 0.010, 0.75)
        t.pose(np.abs(x - 5.60) - 0.12, JAUNE_MARQUE * 0.9)
        return t.c

    def visee(t, q):
        x, y, z = q.T
        c = np.abs(y - 1.48) > 0.50
        t.trait(np.where(c, boite(x, z, -0.95, 0.95, a - 0.80, a + 0.70, 0.08), 1.0), OLIVE * 0.4, 0.008, 0.8)
        for x_, z_ in ((-0.85, a - 0.70), (0.85, a - 0.70), (-0.85, a + 0.60), (0.85, a + 0.60)):
            t.pose(np.where(c, np.hypot(x - x_, z - z_) - 0.035, 1.0), OLIVE * 0.45)
        ecrire(t, 'POSTE DE TIR', 0.13, -x, z, -0.70, a + 0.28, BLANC_MARQUE, (y > 1.98) * 1.0, 0.7, flou=0.004, points=34)
        ecrire(t, 'F 26 0417', 0.10, -x, z, -0.70, a + 0.10, BLANC_MARQUE, (y > 1.98) * 1.0, 0.7, flou=0.004, points=34)
        poussiere(t, q, 3111, 0.18)
    return {**communs(), 'tube': tube, 'visee': matiere(OLIVE * 0.9, 3110, visee, usure=(NU, 0.6)), 'boitier': matiere(OLIVE * 0.72, 3120, lambda t, q: poussiere(t, q, 3121, 0.15), usure=(NU, 0.7)),
            'rouge': matiere(np.array((158, 38, 32)) / 255, 3011, usure=(NU, 0.4))}


def lance_flammes():
    """Lance-flammes d'atelier : deux bouteilles et leur gaz sur un bâti de portage, tuyau, lance ; debout, au sol."""
    # Bouteilles, cerclées sur le bâti.
    B = [(0.0, 0.0), (0.0, 0.66), (0.08, 0.80), (0.24, 0.86), (3.90, 0.86), (4.15, 0.80), (4.40, 0.62), (4.55, 0.36), (4.60, 0.22), (4.78, 0.20), (4.80, 0.0)]
    for y in (0.92, -0.92):
        debout([(z + 0.55, r) for z, r in B], 'bouteille', (0, y, 0), 28, f'bouteille-{y > 0}')
        debout([(5.33, 0.13), (5.52, 0.13), (5.54, 0.10), (5.54, 0.0)], 'laiton', (0, y, 0), 14, 'robinet', (1, 2))
        tourne((-0.10, y, 5.48), (1, 0, 0), [(0, 0.05), (0.34, 0.05), (0.36, 0.0)], 'laiton', 8, 'tige-robinet', (0, 0))
        tourne((0.26, y, 5.48), (1, 0, 0), [(0, 0.0), (0, 0.17), (0.07, 0.17), (0.07, 0.0)], 'rouge', 16, 'volant', (0, 0), creneaux={1: 0.145, 2: 0.145})
    debout([(z * 0.80 + 0.95, r * 0.47) for z, r in B], 'gaz', (0.88, 0.0, 0), 22, 'gaz')
    debout([(4.76, 0.11), (4.95, 0.11), (4.97, 0.08), (4.97, 0.0)], 'laiton', (0.88, 0.0, 0), 12, 'detendeur', (0, 0))
    tourne((0.88, 0.0, 4.90), (0.4, 1, 0), [(0, 0.05), (0.18, 0.05), (0.18, 0.16), (0.25, 0.16), (0.26, 0.13), (0.26, 0.0)], 'laiton', 16, 'manometre', (0, 0))
    for y in (1, -1):
        lacet([(0.88, y * 0.05, 4.86), (0.70, y * 0.30, 5.10), (0.35, y * 0.72, 5.36), (0.05, y * 0.86, 5.40)], 0.045, 'laiton', 'tuyau-gaz', 8)
    lacet([(0, 0.92, 0.62), (0, 0.80, 0.40), (0, 0.0, 0.36), (0, -0.80, 0.40), (0, -0.92, 0.62)], 0.065, 'laiton', 'collecteur', 8)
    # Bâti de tubes soudés, planche dorsale, bretelles.
    X = -0.98
    for y in (1.10, -1.10):
        lacet([(1.10, y, 0.09), (0.20, y, 0.08), (X + 0.10, y, 0.08), (X, y, 0.18), (X, y, 2.0), (X, y, 4.9), (X, y * 0.93, 5.35), (X, y * 0.80, 5.50)], 0.075, 'bati', 'montant', 10)
    lacet([(X, 0.88, 5.50), (X, 0.4, 5.52), (X, -0.4, 5.52), (X, -0.88, 5.50)], 0.075, 'bati', 'traverse-haute', 10)
    for x, z in ((1.05, 0.09), (0.0, 0.09), (X, 1.30), (X, 3.90)):
        barre((x, 1.10, z), (x, -1.10, z), 0.06, 'bati', 10, (1, 2))
    fut([(X - 0.16, 0.95, 1.10, 4.40, 0.25), (X - 0.05, 0.95, 1.10, 4.40, 0.25)], 'toile', 'dossier', k=4, ch=0.05)
    for z in (1.55, 3.65):
        t = np.linspace(0, 2 * math.pi, 33)
        S = np.stack([0.875 * np.cos(t), 0.875 * np.sin(t) + 0.92 * np.clip(np.sin(t) * 40, -1, 1)], 1)
        A = np.array([np.stack([S[:, 0] * k, S[:, 1] * k, 0 * t + z + h], 1) for k, h in ((0.985, -0.13), (1.01, -0.13), (1.01, 0.13), (0.985, 0.13))])
        peau(A, 'cerclage', 'nu', (1, 2))
    for y in (0.55, -0.55):
        t = np.linspace(0, 1, 13)
        sangle(np.stack([X - 0.10 - 0.95 * np.sin(math.pi * t) ** 0.7, y * (1 + 0.35 * t), 4.75 - 3.55 * t], 1), 0.42, 'sangle', 'bretelle', cote=(0, 1, 0))
    # La lance, posée contre les bouteilles : même dessin que dans les mains du spécialiste.
    o, k = np.array((2.35, 2.35, 0.84)), len(NAPPES)
    lance_a_main()
    c, s = math.cos(math.radians(-14)), math.sin(math.radians(-14))
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    for x in NAPPES[k:]:
        x.P = x.P @ R.T + o
        x.sens = x.sens @ R.T + (o if x.sens.ndim == 2 else 0)
    b = R @ np.array((-1.62, 0, 0.45)) + o
    t = np.linspace(0, 1, 25)
    P0, P1, P2, P3 = b, b + R @ np.array((-2.2, 0.0, -0.9)), np.array((0.1, -3.6, 0.0)), np.array((0.0, -0.55, 0.36))
    P = (1 - t)[:, None] ** 3 * P0 + (3 * t * (1 - t) ** 2)[:, None] * P1 + (3 * t ** 2 * (1 - t))[:, None] * P2 + t[:, None] ** 3 * P3
    P[:, 2] = np.maximum(P[:, 2], 0.13)
    lacet(P, 0.12, 'gomme', 'flexible', 12, (2, 3))

    def rustine(t, q, couleur, mots, h):
        """Peinture d'atelier au pinceau, ancienne peinture dessous, coulures ; mots peints à la main."""
        x, y, z = q.T
        dessous = np.clip((bruit(q * np.array((1.3, 1.3, 0.8)), 3201) + 0.5 * bruit(q * 6.0, 3204) - 0.62) * 3.0, 0, 1)
        t.c += (np.array((112, 100, 92), np.float32) / 255 - t.c) * (0.75 * dessous)[:, None].astype(np.float32)
        rouiller(t, 0.75 * np.clip((bruit(q * np.array((2.5, 2.5, 1.2)), 3202) - 0.34) * 3.0, 0, 1))
        t.eclat(0.07 * bruit(q * np.array((6.0, 6.0, 0.5)), 3203))
        t.trait(z - 0.88, couleur * 0.45, 0.02, 0.8)          # cordons de soudure
        t.trait(z - 4.42, couleur * 0.45, 0.02, 0.8)
        u = y - np.sign(y) * 1.10
        for m, h_, z_, L in mots:
            ecrire(t, m, h_, u, z, -L / 2, z_, np.array((224, 214, 186)) / 255, (x > (0.3 if h else 1.0)) * 1.0, 0.9, flou=0.004, points=30)
    rouge = np.array((122, 46, 34)) / 255
    return {**communs(), 'bouteille': matiere(rouge, 3210, lambda t, q: rustine(t, q, rouge, (('DANGER', 0.17, 3.00, 0.80), ('GAZOLE', 0.17, 2.68, 0.78), ('ESSENCE', 0.17, 2.36, 0.84)), 1), usure=(NU * 0.9, 0.8), taches=0.09),
            'gaz': matiere(np.array((70, 74, 78)) / 255, 3220, usure=(NU, 0.8), taches=0.09), 'bati': matiere(OLIVE * 0.8, 3230, lambda t, q: rouiller(t, 0.6 * np.clip(bruit(q * 2.5, 3231) - 0.4, 0, 1)), usure=(NU, 0.8)),
            'rouge': matiere(np.array((158, 38, 32)) / 255, 3011, usure=(NU, 0.6)), 'toile': tisse(OLIVE * 0.95, 3240), 'sangle': tisse(OLIVE * 0.7, 3250),
            'brule': brule}


def brule(q, flou):
    """Brûleur : acier bleui, puis suie vers la bouche ; q = (abscisse, rayon, angle)."""
    x, r, a = q.T
    t = Toile(len(q), ACIER * 1.15, flou)
    u = np.clip((x - x.min()) / max(np.ptp(x), 1e-6), 0, 1)
    for c, m, l in (((150, 116, 62), 0.30, 0.10), ((104, 72, 112), 0.42, 0.08), ((62, 84, 128), 0.54, 0.09)):
        k = np.exp(-((u - m) / l) ** 2) * 0.6 * (r > r.max() * 0.6)
        t.c += (np.array(c, np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    t.eclat(-0.75 * np.clip((u - 0.62 + 0.08 * bruit(q * 4.0, 3261)) / 0.25, 0, 1) + 0.06 * bruit(q * 9.0, 3262))
    return t.c


brule.usure = (NU, 0.3)


def lance_a_main():
    """Lance : tube, brûleur, veilleuse et son robinet, deux poignées, vannes ; origine à la poignée."""
    z = 0.45
    rond([(-1.62, 0.0), (-1.62, 0.17), (-1.40, 0.17), (-1.38, 0.13), (-1.00, 0.13), (4.90, 0.12), (4.90, 0.0)], 'acier', z, n=16, plan='tube-lance')
    rond([(4.70, 0.12), (4.72, 0.20), (4.90, 0.23), (5.90, 0.30), (6.10, 0.33), (6.12, 0.30), (5.95, 0.26), (5.40, 0.16), (5.40, 0.0)], 'brule', z, n=22, plan='bruleur', peint=True)
    for k in range(6):
        b = 2 * math.pi * k / 6
        boule((5.10, 0.236 * math.cos(b), z + 0.236 * math.sin(b)), 0.022, 'ombre', 6, (0, 0), -0.9)
    lacet([(2.90, 0.0, z + 0.14), (3.05, 0.14, z + 0.26), (3.40, 0.18, z + 0.36), (5.40, 0.18, z + 0.42), (5.90, 0.14, z + 0.40)], 0.045, 'laiton', 'veilleuse', 8)
    tourne((5.86, 0.14, z + 0.40), (1, 0, -0.1), [(0, 0.0), (0, 0.08), (0.26, 0.09), (0.26, 0.05), (0.18, 0.0)], 'laiton', 12, 'bec', (0, 0))
    fut([(-0.95, 0.20, 0.22, 0.68), (0.95, 0.20, 0.22, 0.68)], 'rouge', 'corps-lance', r=0.07, k=3, ch=0.03)
    poignee_pistolet('poignee', ((0.02, 0.22, -8, 0.24, 0.125), (-0.05, 0.02, -14, 0.215, 0.140), (-0.12, -0.18, -17, 0.205, 0.150), (-0.21, -0.46, -18, 0.215, 0.155), (-0.29, -0.70, -18, 0.235, 0.150)))
    sous_garde(0.14, 0.64, 0.23, 0.23, -0.10, 'acier')
    detente(0.36, 0.26, 0.28, 'laiton')
    tourne((1.76, 0, z - 0.10), (0, 0, -1), [(0, 0.10), (0.10, 0.15), (0.20, 0.13), (1.02, 0.14), (1.10, 0.16), (1.14, 0.12), (1.14, 0.0)], 'gomme', 16, 'poignee-lance', (1, 2))
    rond([(1.55, 0.12), (1.55, 0.18), (1.97, 0.18), (1.97, 0.12)], 'acier', z, n=16, plan='collier-lance', pas=(0, 0))
    debout([(0, 0.07), (0.20, 0.07), (0.20, 0.17), (0.30, 0.17), (0.32, 0.13), (0.32, 0.0)], 'laiton', (1.05, 0, z + 0.10), 14, 'vanne', (0, 0), creneaux={2: 0.15, 3: 0.15})


def lbd():
    """Lanceur de balles de défense de 40 mm : canon basculant, viseur point rouge, crosse repliable ; 0,60 m."""
    a = 0.52
    tourne((0, 0, a), (1, 0, 0), [(0.62, 0.0), (0.62, 0.265), (0.66, 0.285), (1.20, 0.285), (1.22, 0.262), (3.62, 0.262), (3.66, 0.275), (3.78, 0.275), (3.80, 0.258), (3.80, 0.204), (1.6, 0.202), (1.6, 0.0)], 'lance', 30, 'lance', (1, 2), peint=True)
    fut([(-0.72, 0.170, 0.22, 0.82, 0.08), (-0.50, 0.200, 0.12, 0.90, 0.09), (0.40, 0.215, 0.05, 0.92, 0.09), (0.70, 0.215, 0.10, 0.92, 0.09)], 'boitier', 'boitier', k=3, ch=0.02)
    fut([(0.60, 0.165, 0.02, 0.24), (1.40, 0.165, 0.04, 0.22), (1.55, 0.13, 0.12, 0.24)], 'boitier', 'charniere', r=0.05)
    rail(-0.55, 2.10, 0.955, 'noir')
    fut([(0.60, 0.075, 0.76, 0.93), (2.14, 0.075, 0.76, 0.93)], 'boitier', 'pont-rail', r=0.02)
    viseur_ferme(0.35, 0.992)
    poignee_pistolet('poignee', ((0.02, 0.14, -8, 0.27, 0.120), (-0.05, -0.03, -14, 0.225, 0.135), (-0.12, -0.23, -17, 0.205, 0.150), (-0.21, -0.51, -18, 0.215, 0.155), (-0.29, -0.78, -18, 0.235, 0.155), (-0.33, -0.92, -18, 0.255, 0.150)))
    sous_garde(0.14, 0.66, 0.09, 0.07, -0.24)
    detente(0.38, 0.12, 0.27)
    for s in (1, -1):
        plat([(0.48, 0.60), (0.62, 0.58), (0.92, 0.62), (0.94, 0.70), (0.60, 0.72), (0.48, 0.70)], s * 0.205, s * 0.245, 'noir', f'verrou-{s}')
        boulon(1.05, 0.12, s * 0.160, 0.050, 'acier', 0.015)
        boulon(-0.30, 0.34, s * 0.195, 0.045, 'noir', 0.030, 12, False)
    # Poignée avant repliable, crosse squelette.
    membre(courbe([(2.05, 0.24, 0, 0.17, 0.13), (2.05, 0.02, -4, 0.15, 0.13), (2.02, -0.40, -6, 0.155, 0.145), (1.98, -0.72, -6, 0.17, 0.140)], 7), 'polymere', 'poignee-avant', r=0.10, k=3, ch=0.02, pas=2)
    fut([(-0.92, 0.090, 0.28, 0.80), (-0.70, 0.110, 0.24, 0.82)], 'acier', 'charniere-crosse', r=0.04)
    pontet([(-0.90, 0.70), (-1.60, 0.72), (-2.40, 0.74), (-2.86, 0.74)], 0.11, 0.060, 'acier', 'branche-haute', coins=False)
    pontet([(-0.90, 0.36), (-1.50, 0.24), (-2.20, -0.02), (-2.82, -0.36)], 0.09, 0.055, 'acier', 'branche-basse')
    fut([(-1.30, 0.110, 0.72, 0.86, 0.06), (-2.50, 0.110, 0.74, 0.88, 0.06)], 'polymere', 'joue', k=3, ch=0.02)
    fut([(-2.80, 0.155, -0.46, 0.82, 0.09), (-2.88, 0.170, -0.48, 0.84, 0.10), (-3.00, 0.150, -0.44, 0.80, 0.12)], 'gomme', 'couche', k=3, ch=0.02)

    def flanc(t, q):
        x, y, z = q.T
        c = np.abs(y) > 0.17
        t.trait(np.where(c, boite(x, z, -0.42, 0.40, 0.20, 0.78, 0.06), 1.0), NOIR_ARME * 0.5, 0.004, 0.7)
        graver(t, q, 'LBD 40 x 46', 0.075, 0.34, 0.48, 1)
        graver(t, q, 'GN 11 0386', 0.050, 0.34, 0.38, 1)
    return {**communs(), 'boitier': matiere(NOIR_ARME, 3310, flanc), 'lance': peindre_lance}


# ---------------------------------------------------------------------------
# Grenades.


def bouchon(z, sorte='alu'):
    """Bouchon allumeur : corps, cuillère, goupille et son anneau ; `z` : dessus du corps de la grenade."""
    debout([(z - 0.02, 0.165), (z + 0.05, 0.165), (z + 0.06, 0.135), (z + 0.20, 0.135), (z + 0.21, 0.105), (z + 0.30, 0.105), (z + 0.31, 0.0)], sorte, n=20, plan='bouchon', pas=(1, 2))
    P = [(-0.13, z + 0.26), (-0.06, z + 0.345), (0.10, z + 0.35), (0.20, z + 0.30), (0.27, z + 0.12), (0.335, z - 0.12), (0.365, z - 0.40), (0.355, z - 0.62)]
    pontet(P, 0.016, 0.062, 'cuillere', 'cuillere')
    tourne((-0.02, -0.16, z + 0.245), (0, 1, 0), [(0, 0.0), (0, 0.014), (0.34, 0.014), (0.34, 0.0)], 'nu', 8, 'goupille', (0, 0))
    t = np.linspace(0, 2 * math.pi, 25)
    r = 0.155
    tuyau(np.stack([-0.02 + 0.03 * np.sin(t), -0.18 - 0.35 * r * (1 - np.cos(t)), z + 0.245 - r + r * np.cos(t)], 1), 0.013, 'nu', 6, (2, 2), 'anneau', bouts=False, lisse=True)


def grenade():
    """Grenade à main défensive : corps ovoïde quadrillé, bouchon allumeur, cuillère et anneau ; 0,95 dm de haut."""
    H = 0.31
    N, M = 25, 40
    u = np.linspace(-1, 1, N)
    prof = 0.295 * (1 - np.abs(u) ** 2.6 * 0.62)
    prof[0], prof[-1] = 0.13, 0.155
    t = np.linspace(0, 2 * math.pi, M + 1)
    # Quadrillage en relief : sillons entre des carreaux saillants.
    si = (np.arange(N) % 4 == 0) & (np.arange(N) > 1) & (np.arange(N) < N - 2)
    sj = np.arange(M + 1) % 4 == 0
    R = prof[:, None] - 0.016 * (si[:, None] | (sj[None] & (np.abs(u)[:, None] < 0.9)))
    A = np.stack(np.broadcast_arrays(R * np.cos(t), R * np.sin(t), (u * H)[:, None]), 2)
    z0, z1 = A[0] * 0 + (0, 0, -H), A[-1] * 0 + (0, 0, H)
    U = np.stack(np.broadcast_arrays(np.concatenate([[-0.13], cumul(np.hypot(np.diff(prof), np.diff(u * H))), [0.95]])[:, None], t[None] * 0.295), 2)
    nappe(np.concatenate([[z0], A, [z1]]), U, 'corps', 'corps', np.array([(0, 0, 0.0)] * (N + 2)), (2, 2),
          q=np.stack(np.broadcast_arrays(np.concatenate([[-1], u, [1]])[:, None], np.concatenate([prof[:1], prof, prof[-1:]])[:, None], t[None]), 2), lisse=True)
    bouchon(H)

    def corps(q, flou):
        v, r, a = q.T
        t = Toile(len(q), OLIVE, flou)
        t.eclat(0.06 * bruit(np.stack([v * 2, np.cos(a), np.sin(a)], 1), 3401) + 0.04 * bruit(np.stack([v * 20, 8 * np.cos(a), 8 * np.sin(a)], 1), 3402))
        k = np.minimum(np.abs((a / (2 * math.pi) * 10 + 0.5) % 1 - 0.5) * 0.185, np.abs(((v + 1) * 3 + 0.5) % 1 - 0.5) * 0.10)
        t.trait(np.where(np.abs(v) < 0.9, k, 1.0), OLIVE * 0.45, 0.004, 0.7)
        t.pose(np.where(v > 0.80, np.abs(v - 0.86) - 0.035, 1.0), JAUNE_MARQUE, 0.9)
        return t.c
    corps.usure = (OLIVE * 0.6 + 0.12, 0.7)
    return {**communs(), 'corps': corps, 'alu': matiere(ALU_BRUT, 3410, usure=(ALU_BRUT * 1.2, 0.4), gras=0.1), 'cuillere': matiere(OLIVE * 0.9, 3420, usure=(NU, 0.8))}


def grenade_incendiaire():
    """Grenade incendiaire : corps cylindrique serti, bouchon allumeur, cuillère et anneau ; 1,45 dm de haut."""
    H = 0.575
    debout([(-H, 0.0), (-H, 0.27), (-H + 0.02, 0.305), (-H + 0.05, 0.315), (-H + 0.08, 0.305), (-H + 0.09, 0.300), (H - 0.09, 0.300), (H - 0.08, 0.305), (H - 0.05, 0.315), (H - 0.02, 0.305), (H, 0.27), (H, 0.15), (H, 0.0)],
           'corps', n=32, plan='corps', pas=(1, 2), peint=True)
    bouchon(H)

    def corps(q, flou):
        z, r, a = q.T
        t = Toile(len(q), np.array((122, 124, 120)) / 255, flou)
        t.eclat(0.05 * bruit(np.stack([z * 3, np.cos(a), np.sin(a)], 1), 3501) + 0.035 * bruit(np.stack([z * 30, 10 * np.cos(a), 10 * np.sin(a)], 1), 3502))
        flanc = r > 0.296
        t.pose(np.where(flanc, np.abs(z - 0.30) - 0.065, 1.0), np.array((166, 44, 34)) / 255)
        for a0 in (0.0, math.pi):
            u = ((a - a0 + math.pi) % (2 * math.pi) - math.pi) * 0.30
            for mots, h, L, z_ in (('GR A MAIN', 0.085, 0.56, 0.08), ('INCENDIAIRE', 0.085, 0.66, -0.06), ('LOT 03-29', 0.060, 0.38, -0.18)):
                ecrire(t, mots, h, u, z, -L / 2, z_, np.array((150, 34, 28)) / 255, flanc * 1.0, 0.95, flou=0.003, points=34)
        for z_ in (-H + 0.095, H - 0.095):
            t.trait(z - z_, np.array((40, 40, 40)) / 255, 0.006, 0.7)
        return t.c
    corps.usure = (NU, 0.8)
    return {**communs(), 'corps': corps, 'alu': matiere(ALU_BRUT, 3410, usure=(ALU_BRUT * 1.2, 0.4), gras=0.1), 'cuillere': matiere(np.array((122, 124, 120)) / 255, 3520, usure=(NU, 0.8))}


# ---------------------------------------------------------------------------
# Drone léger.


def pale(c, a, L, sens):
    """Pale vrillée depuis le moyeu `c`, dans la direction `a`, longue de L ; `sens` de rotation."""
    e, l = np.array((math.cos(a), math.sin(a), 0.0)), np.array((-math.sin(a), math.cos(a), 0.0)) * sens
    A = []
    for u, w, p in ((0.06, 0.06, 28), (0.16, 0.10, 26), (0.32, 0.155, 21), (0.60, 0.125, 14), (0.86, 0.085, 10), (0.97, 0.050, 8), (1.0, 0.018, 8)):
        k = math.radians(p)
        d, n = l * math.cos(k) + np.array((0, 0, math.sin(k))), -l * math.sin(k) + np.array((0, 0, math.cos(k)))
        o = c + e * L * u
        A.append([o + d * w * s + n * h for s, h in ((-0.42, 0.0), (0.12, 0.016), (0.58, 0.004), (0.10, -0.004), (-0.42, 0.0))])
    peau(fermer(np.array(A)), 'pale', 'pale', (2, 1), lisse=True)


def drone_leger():
    """Drone du télépilote : quatre bras dépliés, nacelle stabilisée, batterie à l'arrière ; 0,38 m d'un moteur à l'autre."""
    fut([(-1.34, 0.18, -0.10, 0.14, 0.07), (-1.24, 0.27, -0.16, 0.22, 0.10), (-0.70, 0.33, -0.20, 0.30, 0.13), (0.20, 0.33, -0.20, 0.30, 0.13), (0.78, 0.28, -0.16, 0.25, 0.12), (1.08, 0.19, -0.08, 0.18, 0.09)], 'coque', 'coque', k=4, ch=0.02)
    fut([(-1.36, 0.22, 0.00, 0.30, 0.07), (-0.30, 0.24, 0.02, 0.36, 0.08)], 'batterie', 'batterie', k=3, ch=0.03)
    # Nacelle : étrier, caméra et ses deux objectifs.
    tourne((1.10, 0, 0.05), (1, 0, 0), [(0, 0.10), (0.12, 0.10), (0.13, 0.08), (0.13, 0.0)], 'noir', 14, 'cardan', (0, 0))
    pontet([(1.20, 0.05), (1.30, 0.05), (1.30, -0.02)], 0.05, 0.19, 'noir', 'etrier')
    for s in (1, -1):
        fut([(1.22, 0.014, -0.18, 0.08), (1.46, 0.014, -0.18, 0.08)], 'noir', 'joue-nacelle', y=s * 0.19, r=0.03, ch=0.005)
    fut([(1.24, 0.150, -0.21, 0.09, 0.08), (1.50, 0.150, -0.21, 0.09, 0.08)], 'polymere', 'camera', k=4, ch=0.02)
    for y, z, r in ((0.055, -0.055, 0.075), (-0.075, -0.10, 0.045), (-0.075, 0.01, 0.030)):
        rond([(1.49, r + 0.012), (1.53, r + 0.012), (1.535, r)], 'noir', z, y, 16, f'bague-{r:.3f}', (0, 0)); lentille(1.532, r, z, y, n=16)
    # Bras, moteurs, hélices, pieds.
    for x, y, zb, a0 in ((1.10, 1.52, 0.12, 0.5), (-1.12, 1.46, -0.04, 1.9)):
        for s in (1, -1):
            r = np.array((0.62 if x > 0 else -0.78, s * 0.24, zb)); m = np.array((x, s * y, zb + 0.05))
            d = m - r; n = np.linalg.norm(d)
            tourne(r - d / n * 0.10, d, [(0, 0.0), (0, 0.105), (0.18, 0.115), (0.30, 0.080), (n * 0.80, 0.060), (n, 0.085), (n + 0.10, 0.09), (n + 0.12, 0.0)], 'coque', 14, f'bras-{x > 0}', (1, 2))
            debout([(-0.11, 0.0), (-0.11, 0.115), (-0.06, 0.140), (0.05, 0.140), (0.06, 0.125), (0.075, 0.140), (0.20, 0.140), (0.225, 0.110), (0.23, 0.05), (0.29, 0.045), (0.29, 0.0)], 'moteur', m, 20, 'moteur', (1, 2))
            debout([(-0.62, 0.0), (-0.62, 0.045), (-0.58, 0.055), (-0.12, 0.040), (-0.10, 0.070)], 'polymere', m, 10, 'pied', (1, 2))
            c = m + np.array((0, 0, 0.255))
            for k in (0, math.pi):
                pale(c, a0 * s + k, 1.12, s * (1 if x > 0 else -1))
            boule(m + d / n * np.array((0.06, 0.06, 0)) + (0, 0, -0.03), 0.085, 'feu', 10, (0, 0), -0.9)

    def coque_(t, q):
        x, y, z = q.T
        t.trait(np.where(np.abs(y) > 0.2, z - 0.04, 1.0), ACIER * 0.5, 0.004, 0.8)
        for k in range(5):
            t.pose(np.where(np.abs(y) > 0.28, boite(x, z, -0.52 + 0.11 * k, -0.46 + 0.11 * k, -0.10, 0.0, 0.015), 1.0), ACIER * 0.35)
        ecrire(t, 'ARMEE DE TERRE', 0.075, np.where(y > 0, -x, x), z, -0.36, 0.09, BLANC_MARQUE, (np.abs(y) > 0.28) * 1.0, 0.7, flou=0.003, points=30)

    def batterie(t, q):
        x, y, z = q.T
        t.trait(np.abs(y) - 0.12, ACIER * 0.5, 0.004, 0.7)
        for k in range(4):
            t.pose(np.where(z > 0.2, np.hypot(x + 1.15, y - 0.045 * (k - 1.5)) - 0.013, 1.0), np.array((84, 190, 96)) / 255 if k < 3 else ACIER * 0.4)
        t.pose(np.where(z > 0.2, np.hypot(x + 0.98, y) - 0.045, 1.0), ACIER * 0.45)
    return {**communs(), 'coque': matiere(np.array((86, 89, 92)) / 255, 3610, coque_, usure=(NU, 0.4), grain=0.04), 'batterie': matiere(np.array((52, 54, 57)) / 255, 3620, batterie, usure=(NU, 0.4)),
            'moteur': matiere(np.array((44, 45, 48)) / 255, 3630, lambda t, q: t.trait(q[:, 2] % 0.04 - 0.02, NU * 0.5, 0.004, 0.5), usure=(NU * 1.2, 0.8)),
            'pale': matiere(np.array((34, 35, 37)) / 255, 3640, usure=(NU, 0.2), grain=0.02), 'feu': matiere(np.array((186, 44, 36)) / 255, 3650, usure=(NU, 0.0))}


# ---------------------------------------------------------------------------
# Bouclier, outils, brancard.


def bouclier():
    """Bouclier de maintien de l'ordre : plaque de polycarbonate cintrée, cadre de caoutchouc, brassard et poignée au dos."""
    H, L, R = 4.75, 2.75, 5.2
    n, m = 17, 17
    u = np.linspace(-1, 1, n)
    z = H * np.sign(u) * (1 - (1 - np.abs(u)) ** 1.9)         # rangs serrés aux deux bouts
    y = np.linspace(-1, 1, m)
    coin = lambda v: 1 - 0.16 * (1 - np.sqrt(np.clip(1 - np.clip((np.abs(v) - 0.90) / 0.10, 0, 1) ** 2, 0, 1)))      # coins arrondis
    A = np.zeros((n, m, 3))
    for i, h in enumerate(z):
        l = L * coin(h / H)
        a = y * l / R
        A[i] = np.stack([R * np.cos(a) - R + 0.25 * (1 - (h / H) ** 2) * 0.6, R * np.sin(a), 0 * a + h], 1)
    U = np.stack(np.broadcast_arrays(z[:, None], y[None] * L), 2)
    q = np.stack([A[..., 0] * 0 + 1, A[..., 1], A[..., 2]], 2)
    nappe(A, U, 'plaque', 'plaque', (1, 0, 0), (3, 2), q=q, lisse=True)
    nappe(A - (0.06, 0, 0), U, 'plaque-dos', 'plaque', (-1, 0, 0), (3, 2), q=q * (-1, 1, 1), lisse=True)
    bord = np.concatenate([A[0], A[1:, -1], A[-1, -2::-1], A[-2:0:-1, 0]])
    k = np.concatenate([bord, bord[:1]]) - (0.03, 0, 0)
    tuyau(k, 0.085, 'gomme', 8, (2, 2), 'cadre', bouts=False, lisse=True)
    # Dos : platine, brassard à sangle, poignée.
    fut([(-0.42, 1.35, -1.35, 1.55, 0.25), (-0.20, 1.35, -1.35, 1.55, 0.25)], 'polymere', 'platine', k=4, ch=0.05)
    lacet([(-0.38, 0.95, -0.55), (-0.80, 0.95, -0.52), (-0.98, 0.95, -0.35), (-1.00, 0.95, 0.10), (-0.98, 0.95, 0.55), (-0.80, 0.95, 0.72), (-0.38, 0.95, 0.75)], 0.11, 'gomme', 'poignee-dos', 10)
    t = np.linspace(0, math.pi, 11)
    B = np.array([[(-0.40 - 0.95 * math.sin(a), -0.72 + 0.62 * math.cos(a), h) for a in t] for h in (-0.45, 0.85)])
    for s, e in ((1, 0.0), (-1, 0.03)):
        nappe(B + (e, 0, 0), np.stack(np.broadcast_arrays(np.array([[0.0], [1.3]]), t[None] * 0.8), 2), f'brassard-{s}', 'sangle', (-s, 0, 0), (1, 2), lisse=True)
    for y_, z_ in ((1.15, 1.35), (1.15, -1.15), (-1.15, 1.35), (-1.15, -1.15)):
        tourne((-0.30, y_, z_), (1, 0, 0), [(0.0, 0.10), (0.33, 0.10), (0.36, 0.07), (0.36, 0.0)], 'acier', 12, 'rivet', (0, 0))

    def plaque(q_, flou):
        """Polycarbonate peint opaque : fond clair bleuté, reflets en biais, rayures ; bandeau et inscription."""
        s, y, z = q_.T
        t = Toile(len(q_), np.array((142, 158, 168)) / 255, flou)
        t.eclat(0.16 * np.clip(z / H, -1, 1) - 0.10 * (y / L) ** 2 + 0.03 * bruit(q_ * 0.8, 3701))
        u = y + 0.55 * z
        for c, l, f in ((-1.3, 0.55, 0.22), (-0.35, 0.16, 0.18), (2.6, 0.35, 0.14)):
            t.c += (np.array((214, 224, 230), np.float32) / 255 - t.c) * (np.clip(1 - np.abs(u - c) / l, 0, 1) ** 0.5 * f)[:, None].astype(np.float32)
        for k in range(26):                      # rayures d'usage
            a, b, c = math.sin(k * 12.9) * 2.2, math.sin(k * 78.2) * 3.8, math.sin(k * 2.4) * 1.4
            d = (y - a) * math.cos(c) + (z - b) * math.sin(c)
            w = -(y - a) * math.sin(c) + (z - b) * math.cos(c)
            t.trait(np.where(np.abs(w) < 0.35 + 0.3 * abs(math.sin(k)), d, 1.0), np.array((206, 212, 214)) / 255, 0.006, 0.45)
        devant = (s > 0) * 1.0
        LARGEUR = texte('GENDARMERIE', 0.44, 136, 0.006)[1]
        bleu = np.array((30, 44, 84)) / 255
        t.pose(np.where(s > 0, np.abs(z - 2.55) - 0.44, 1.0), bleu, 0.96)
        for h in (2.04, 3.06):
            t.trait(np.where(s > 0, z - h, 1.0), BLANC_MARQUE, 0.02, 0.9)
        ecrire(t, 'GENDARMERIE', 0.44, y, z, -LARGEUR / 2, 2.34, BLANC_MARQUE * 1.12, devant, 0.96, flou=0.006, points=60)
        t.eclat(-0.25 * np.clip((-z - 3.6) / 1.4, 0, 1) * np.clip(0.6 + bruit(q_ * 1.7, 3702), 0, 1))
        return t.c
    return {**communs(), 'plaque': plaque, 'sangle': tisse(np.array((40, 42, 46)) / 255, 3710)}


def manche(coupes, sorte, plan):
    """Manche de bois le long de X : `coupes` = [(x, z, demi-largeur, demi-hauteur)]."""
    A = []
    for x, z, l, h in coupes:
        c = contour(l, h, min(l, h) * 0.98, 4)
        A.append(np.stack([0 * c[:, 0] + x, c[:, 0], z + c[:, 1]], 1))
    peau(fermer(A), plan, sorte, (2, 3))


def pelle():
    """Pelle ronde : fer embouti à douille, manche de frêne cintré, pomme ; 1,30 m, le milieu à l'origine."""
    x = np.linspace(-6.4, 3.6, 13)
    flex = lambda x_: 0.55 * np.clip((x_ + 1.0) / 4.6, 0, 1) ** 2 * -1.0 + 0.35 * np.clip((x_ - 1.2) / 2.4, 0, 1) ** 2
    manche([(-6.52, 0.0, 0.10, 0.10), (-6.48, 0.0, 0.18, 0.18), (-6.30, 0.0, 0.205, 0.205)] + [(a, flex(a), 0.175, 0.185) for a in x[1:]], 'frene', 'manche')
    z0 = float(flex(3.6))
    # Douille conique, deux rivets.
    rond([(2.15, 0.19), (2.15, 0.225), (3.4, 0.235), (3.75, 0.245), (4.15, 0.19), (4.65, 0.09), (5.05, 0.0)], 'fer', z0 + 0.03, n=18, plan='douille')
    for a in (2.45, 2.95):
        tourne((a, -0.25, z0 + 0.03), (0, 1, 0), [(0, 0.0), (0.0, 0.03), (0.03, 0.055), (0.47, 0.055), (0.50, 0.03), (0.50, 0.0)], 'nu', 10, 'rivet', (0, 0))
    # Fer : grille (longueur, largeur), creusé, nervure en langue sous la douille, pointe arrondie.
    n, m = 17, 15
    u, v = np.linspace(0, 1, n), np.linspace(-1, 1, m)
    larg = np.interp(u, (0, 0.05, 0.12, 0.45, 0.62, 0.78, 0.90, 0.97, 1.0), (0.84, 1.13, 1.22, 1.20, 1.12, 0.90, 0.58, 0.28, 0.06))
    A = np.zeros((n, m, 3))
    for i, (a, l) in enumerate(zip(u, larg)):
        langue = 0.17 * np.clip(1 - a / 0.50, 0, 1) * np.exp(-(v * l / 0.24) ** 2)
        creux = -0.30 * (1 - (v * l / 1.25) ** 2) * math.sin(math.pi * min(0.12 + a * 0.75, 1.0))
        epaule = 0.16 * np.clip(1 - a / 0.05, 0, 1) * (np.abs(v) > 0.3)
        A[i] = np.stack([3.62 + 2.95 * a - 0.10 * (v ** 2) * (1 - a), v * l, z0 - 0.06 + creux + langue + epaule + 0.55 * a ** 2 * 0.3 - 0.10 * a], 1)
    U = np.stack(np.broadcast_arrays(u[:, None] * 3.0, v[None] * 1.25), 2)
    Q = np.stack([A[..., 0], A[..., 1], A[..., 2] * 0 + 1], 2)
    nappe(A, U, 'fer-dessus', 'lame', (0, 0, 1), (2, 2), q=Q, lisse=True)
    nappe(A - (0, 0, 0.035), U, 'fer-dessous', 'lame', (0, 0, -1), (2, 2), q=Q * (1, 1, -1), lisse=True)
    tour = np.concatenate([A[0], A[1:, -1], A[-1, -2::-1], A[-2:0:-1, 0]]); tour = np.concatenate([tour, tour[:1]])
    nappe(np.stack([tour, tour - (0, 0, 0.035)]), np.stack(np.broadcast_arrays(np.array([[0.0], [0.04]]), cumul(np.linalg.norm(np.diff(tour, axis=0), axis=1))[None]), 2), 'tranche', 'nu',
          np.array([tour.mean(0), tour.mean(0)]), (1, 1))

    def lame(q_, flou):
        a, y, s = q_.T
        t = Toile(len(q_), np.array((52, 60, 58)) / 255, flou)
        t.eclat(0.06 * bruit(q_ * 1.5, 3801) + 0.04 * bruit(q_ * 14.0, 3802))
        usee = np.clip((a - 4.55 + 0.35 * bruit(q_ * 1.2, 3803) + 0.35 * np.abs(y)) / 0.7, 0, 1)
        k = usee[:, None].astype(np.float32)
        acier = NU * (0.95 + 0.10 * bruit(q_ * np.array((0.7, 9.0, 1)), 3804))[:, None]
        t.c += (acier.astype(np.float32) - t.c) * k * 0.9
        rouiller(t, 0.55 * np.clip(bruit(q_ * 1.8, 3805) - 0.35, 0, 1))
        terre = np.clip(bruit(q_ * 1.1, 3806) - 0.25 + 0.5 * np.clip(a - 5.2, 0, 1), 0, 1) * 0.55
        t.c += (np.array((96, 78, 56), np.float32) / 255 - t.c) * terre[:, None].astype(np.float32)
        return t.c
    frene = np.array((176, 138, 92)) / 255
    return {**communs(), 'frene': bois(frene, 3810, lambda t, q_: poussiere(t, q_, 3811, 0.35, (92, 74, 54))), 'lame': lame, 'fer': matiere(np.array((52, 60, 58)) / 255, 3820, lambda t, q_: rouiller(t, 0.5 * np.clip(bruit(q_ * 2.2, 3821) - 0.3, 0, 1)), usure=(NU, 0.9))}


def masse():
    """Masse de cinq kilos : tête d'acier forgé à pans, manche de frêne vernis gainé au bout ; 0,90 m."""
    manche([(-4.55, 0, 0.12, 0.15), (-4.50, 0, 0.17, 0.225), (-4.20, 0, 0.165, 0.225), (-3.60, 0, 0.140, 0.190), (-1.5, 0, 0.135, 0.180), (1.5, 0, 0.145, 0.195), (3.2, 0, 0.155, 0.215), (4.42, 0, 0.150, 0.210)], 'frene', 'manche')
    A = []
    for x, l, h in ((-4.10, 0.180, 0.240), (-4.05, 0.195, 0.255), (-2.65, 0.170, 0.222), (-2.60, 0.150, 0.200)):
        c = contour(l, h, l * 0.98, 4); A.append(np.stack([0 * c[:, 0] + x, c[:, 0], c[:, 1]], 1))
    peau(A, 'gaine', 'gomme', (1, 3))
    # Tête : pans coupés, faces de frappe bombées et matées, coin d'acier.
    B = [(-0.88, 0.0), (-0.885, 0.20), (-0.865, 0.285), (-0.80, 0.325), (-0.56, 0.330), (-0.44, 0.300), (0.44, 0.300), (0.56, 0.330), (0.80, 0.325), (0.865, 0.285), (0.885, 0.20), (0.88, 0.0)]
    o = np.array((3.95, 0, 0))
    t = np.linspace(0, 2 * math.pi, 33)
    pans = lambda r, k: r / np.maximum(np.maximum(np.abs(np.cos(t)), np.abs(np.sin(t))), (np.abs(np.cos(t)) + np.abs(np.sin(t))) / math.sqrt(2) * k)
    P = np.array([np.stack([o[0] + pans(r, 1.06) * np.cos(t), pans(r, 1.06) * np.sin(t), 0 * t + z], 1) for z, r in B])
    peau(P, 'tete', 'tete', (1, 2))
    fut([(4.28, 0.150, -0.21, 0.21, 0.148), (4.46, 0.142, -0.20, 0.20, 0.140)], 'frene', 'bout-manche', k=4, ch=0.02)
    fut([(4.40, 0.012, -0.15, 0.15), (4.475, 0.012, -0.15, 0.15)], 'nu', 'coin', r=0.005, ch=0.003)

    def tete(t_, q):
        x, y, z = q.T
        k = np.clip((np.abs(z) - 0.74 + 0.05 * bruit(q * 3.0, 3901)) / 0.10, 0, 1)
        t_.c += ((NU * 1.05).astype(np.float32) - t_.c) * (0.85 * k)[:, None].astype(np.float32)
        t_.eclat(-0.18 * k * np.clip(bruit(q * 7.0, 3902), 0, 1))
        rouiller(t_, 0.5 * np.clip(bruit(q * 2.4, 3903) - 0.4, 0, 1) * (1 - k))
        ecrire(t_, '5 KG', 0.16, x, z, 3.80, -0.08, NU * 0.45, (y < -0.25) * 1.0, 0.9, flou=0.004, points=34)
    frene = np.array((178, 132, 78)) / 255
    return {**communs(), 'frene': bois(frene, 3910, lambda t_, q: poussiere(t_, q, 3911, 0.22, (92, 74, 54)), 0.14), 'tete': matiere(np.array((60, 62, 66)) / 255, 3920, tete, usure=(NU, 0.9), taches=0.08)}


def brancard():
    """Brancard pliant : hampes d'aluminium à poignées, toile olive, pieds et entretoises, trois sangles ; 2,29 m, au sol."""
    H, Y = 1.55, 2.60
    for s in (1, -1):
        rond([(-9.4, 0.0), (-9.4, 0.17), (9.4, 0.17), (9.4, 0.0)], 'alu', H, s * Y, 16, 'hampe', (1, 2))
        for d in (1, -1):
            rond([(d * 9.25, 0.17), (d * 9.25, 0.20), (d * 9.40, 0.215), (d * 11.2, 0.200), (d * 11.4, 0.215), (d * 11.45, 0.18), (d * 11.45, 0.0)], 'gomme', H, s * Y, 16, 'poignee', (1, 2))
            x = d * 7.3                                  # pied en étrier, soudé sous la hampe
            lacet([(x - 0.75, s * Y, H - 0.10), (x - 0.72, s * Y, 0.50), (x - 0.52, s * Y, 0.16), (x, s * Y, 0.11), (x + 0.52, s * Y, 0.16), (x + 0.72, s * Y, 0.50), (x + 0.75, s * Y, H - 0.10)], 0.11, 'alu', 'pied', 10)
            rond([(x - 0.30, 0.12), (x - 0.30, 0.16), (x + 0.30, 0.16), (x + 0.30, 0.12)], 'gomme', 0.16, s * Y, 12, 'patin', (0, 0))
    for d in (1, -1):                                    # entretoise articulée au milieu
        x = d * 7.9
        for s in (1, -1):
            poutre((x, s * (Y - 0.10), H - 0.30), (x + d * 0.25, 0.0, H - 0.34), 0.16, 0.10, 'alu', (0, 0, 1), plan='entretoise')
        debout([(H - 0.46, 0.0), (H - 0.46, 0.16), (H - 0.22, 0.16), (H - 0.22, 0.0)], 'acier', (x + d * 0.25, 0, 0), 14, 'articulation', (0, 0))
    # Toile, creusée entre les hampes, ses ourlets autour d'elles.
    n, m = 21, 17
    x, v = np.linspace(-9.0, 9.0, n), np.linspace(-1, 1, m)
    creux = 0.42 * (1 - v ** 2)[None] * (0.75 + 0.25 * np.cos(x / 9.0 * math.pi / 2))[:, None]
    Z = H + 0.19 - creux + 0.025 * np.sin(x * 1.7)[:, None] * (1 - v ** 2)[None]
    A = np.stack(np.broadcast_arrays(x[:, None], v[None] * Y, Z), 2)
    U = np.stack(np.broadcast_arrays(x[:, None], v[None] * Y), 2)
    nappe(A, U, 'toile', 'toile', (0, 0, 1), (4, 2), lisse=True)
    nappe(A - (0, 0, 0.03), U, 'toile-dessous', 'toile', (0, 0, -1), (4, 2), lisse=True)
    t = np.linspace(math.radians(90), math.radians(330), 9)
    for s in (1, -1):
        B = np.array([[(x_, s * (Y - 0.205 * math.cos(a)), H + 0.205 * math.sin(a)) for a in t] for x_ in (-9.0, 9.0)])
        nappe(B, np.stack(np.broadcast_arrays(np.array([[-9.0], [9.0]]), t[None] * 0.21), 2), 'ourlet', 'toile', np.array([(-9.0, s * Y, H), (9.0, s * Y, H)]), (1, 2), lisse=True)
    # Sangles : en travers, leur boucle au milieu ; coussin de tête.
    for x_ in (-5.2, 0.4, 5.4):
        w = np.linspace(-1, 1, 15)
        P = np.stack([0 * w + x_, w * (Y + 0.02), H + 0.225 - 0.34 * (1 - w ** 2)], 1)
        nappe(np.stack([P - (0.24, 0, 0), P + (0.24, 0, 0)]), np.stack(np.broadcast_arrays(np.array([[0.0], [0.48]]), w[None] * Y), 2), 'sangle', 'sangle', (0, 0, 1), (1, 2), lisse=True)
        fut([(x_ - 0.30, 0.20, H - 0.11, H - 0.03), (x_ + 0.30, 0.20, H - 0.11, H - 0.03)], 'nu', 'boucle', y=0.45, r=0.02)
    A = []
    for a, l, h in ((7.05, 1.2, 0.05), (7.15, 1.45, 0.16), (7.7, 1.55, 0.26), (8.3, 1.45, 0.17), (8.4, 1.2, 0.05)):
        c = contour(l, h, h * 0.95, 4); A.append(np.stack([0 * c[:, 0] + a, c[:, 0], H - 0.02 + c[:, 1] - 0.0 * a], 1))
    peau(fermer(A), 'coussin', 'coussin', (1, 3), lisse=True)

    def toile(t_, q):
        a, y, z = q.T
        t_.eclat(0.05 * np.sin(a * 110) * np.sin(y * 110) + 0.05 * bruit(q * np.array((0.3, 1.2, 1)), 4001))
        t_.trait(np.abs(y) - Y + 0.42, OLIVE * 0.55, 0.012, 0.8)
        t_.trait(np.abs(y) - Y + 0.50, OLIVE * 0.55, 0.012, 0.6)
        t_.trait(np.abs(a) - 8.75, OLIVE * 0.55, 0.012, 0.8)
        taches = np.clip(bruit(q * np.array((0.5, 0.6, 1)), 4002) - 0.45, 0, 1) * 0.5
        t_.c += (np.array((66, 52, 38), np.float32) / 255 - t_.c) * taches[:, None].astype(np.float32)
        poussiere(t_, q, 4003, 0.25)
    return {**communs(), 'alu': matiere(ALU_BRUT * 0.92, 4010, usure=(ALU_BRUT * 1.2, 0.5), taches=0.05, gras=0.08), 'toile': matiere(OLIVE * 1.05, 4020, toile, usure=(OLIVE * 1.3, 0.3)),
            'sangle': tisse(np.array((52, 56, 42)) / 255, 4030), 'coussin': tisse(OLIVE * 0.85, 4040)}

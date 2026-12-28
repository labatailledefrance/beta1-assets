# Deux-roues (E-01) : moto trail de l'armée de Terre (importée par terrestres.py), moto et scooter civils et leurs
# épaves (importés par civils.py). Sans marque. Repère : mètres, +X avant, +Y gauche, +Z haut, au sol, au milieu de
# l'empattement.
#
# Gabarits relevés sur des photographies (approchés, à vérifier) : trail de 660 cm³, roadster de 700 cm³, scooter de
# 125 cm³. Roues ajourées : on voit au travers.
from engins import *

BLANC = np.array((222, 222, 217)) / 255
CUIR = np.array((40, 40, 42)) / 255
ALU_MOTEUR = np.array((118, 119, 118)) / 255


# ---------------------------------------------------------------------------
# Formes.


def corps(coupes, sorte, plan, y=0.0, n=16, e=2.3, pas=(1, 2), miroir=False, densite=1.0):
    """Volume tendu sur des coupes en travers (x, demi-largeur, bas, haut), fermé aux deux bouts."""
    A = np.array([anneau(x, y, w, w, zb, zh, e, n) for x, w, zb, zh in coupes])
    bout = lambda a: a * 0 + a[:-1].mean(0)
    peau(np.concatenate([[bout(A[0])], A, [bout(A[-1])]]), plan, sorte, pas, miroir=miroir, densite=densite)


def lisser(coupes, n):
    """Coupes adoucies en `n` rangs."""
    C = np.array(coupes, float)
    s = cumul(np.abs(np.diff(C[:, 0])) + 0.3 * np.abs(np.diff(C[:, 3])))
    return np.stack([pchip(s, C[:, k], np.linspace(0, s[-1], n)) for k in range(C.shape[1])], 1)


def colonne(niveaux, sorte, plan, n=16, e=2.6, pas=(1, 2), y=0.0):
    """Volume tendu sur des coupes à plat (z, arrière, avant, demi-largeur)."""
    t = np.linspace(0, 2 * math.pi, n + 1)
    c, s = sp(np.cos(t), e), sp(np.sin(t), e)
    A = np.array([np.stack([(a + b) / 2 + (b - a) / 2 * c, y + w * s, 0 * t + z], 1) for z, a, b, w in niveaux])
    bout = lambda a: a * 0 + a[:-1].mean(0)
    peau(np.concatenate([[bout(A[0])], A, [bout(A[-1])]]), plan, sorte, pas)


def bulle(P, l, sorte, plan, creux=0.05, n=7):
    """Pare-brise galbé le long de `P` = [(x, z)], demi-largeurs `l` ; vu des deux côtés."""
    u = np.linspace(-1, 1, n)
    A = np.array([[(x - creux * w ** 2, w * a, z) for w in u] for (x, z), a in zip(P, l)])
    v = cumul([math.dist(a, b) for a, b in zip(P, P[1:])])
    U = np.array([[(w * a, h) for w in u] for a, h in zip(l, v)])
    for k in (1, -1):
        nappe(A - (0.003 * (k < 0), 0, 0), U, plan, sorte, (k, 0, 0.4 * k), (1, 2), q=np.stack([U[..., 0], U[..., 1], U[..., 0] * 0 + v[-1]], 2))


def roue_ajouree(x, r, l, rj, rayons, disque, moyeu=0.05):
    """Roue dont on voit au travers. `rayons` : 0 à fils croisés, sinon nombre de branches doubles ; `disque` : rayon des
    disques de frein, à gauche et à droite (0 : aucun)."""
    debut = len(NAPPES)
    o, d, h, g = np.array((x, 0.0, r)), (0, 1, 0), l / 2, r - rj
    demi = [(h * 0.60, rj), (h * 0.93, rj + 0.32 * g), (h, rj + 0.58 * g), (h * 0.80, rj + 0.85 * g), (h * 0.42, r * 0.993)]
    tourne(o, d, [(-a, b) for a, b in demi] + [(0.0, r)] + demi[::-1], 'pneu', 36, f'pneu-{r:.2f}-{l:.2f}', (2, 4), peint=True, lisse=True)
    tourne(o, d, [(-h * 0.60, rj), (-h * 0.52, rj - 0.012), (-h * 0.30, rj - 0.024), (h * 0.30, rj - 0.024), (h * 0.52, rj - 0.012), (h * 0.60, rj)],
           'jante', 36, f'jante-{r:.2f}-{l:.2f}', (2, 4), peint=True)
    inverser(1)
    m = h * 0.75
    tourne(o, d, [(-m, 0.0), (-m, moyeu * 0.7), (-m * 0.8, moyeu), (m * 0.8, moyeu), (m, moyeu * 0.7), (m, 0.0)], 'alu-moteur', 14, f'moyeu-{r:.2f}-{l:.2f}', (0, 3))
    p = lambda a, b, y: (x + b * math.cos(a), y, r + b * math.sin(a))
    if rayons:
        for k in range(rayons):
            a = 2 * math.pi * k / rayons + 0.15
            for e in (-0.13, 0.13):
                poutre(p(a + e * 1.6, moyeu * 0.8, 0), p(a + e, rj - 0.018, 0), 0.026, 0.016, 'branche', (0, 1, 0), (0, 0), plan='branche')
    else:
        for k in range(18):
            a = 2 * math.pi * k / 18
            for s, e in ((1, 0.42), (-1, -0.42)):
                barre(p(a + e, moyeu * 0.9, s * m * 0.7), p(a, rj - 0.02, 0), 0.0028, 'rayon')
    for s, R in zip((1, -1), disque):
        if R:
            y = s * (h + 0.012 if l < 0.12 else h * 0.72)
            for a, b, k in ((0.0, 0.004, 1), (0.004, 0.0, -1)):
                tourne((x, y, r), d, [(a, R), (a, R * 0.62)], 'disque', 24, f'disque-{R:.2f}', (0, 3), peint=True)
                NAPPES[-1].sens = np.array((0.0, -k, 0.0))
            for k in range(5):
                a = 2 * math.pi * k / 5
                barre(p(a, R * 0.66, y), p(a, moyeu * 0.7, y), 0.007, 'noir', 4)
    rattacher(debut, Roue(o, r, h))


def fourche(x, r, haut, y, chasse, soufflet=False, tube_=0.021):
    """Fourche : de l'axe de la roue à la hauteur `haut`, couchée de `chasse` degrés. Rend le point du haut."""
    t = math.tan(math.radians(chasse))
    P = lambda z: (x - (z - r) * t, z)
    a, b, c = P(r), P(r + (haut - r) * 0.52), P(haut)
    for s in (1, -1):
        barre((a[0], s * y, a[1] - 0.02), (b[0], s * y, b[1]), 0.027, 'fourreau', 10, (0, 0))
        barre((b[0], s * y, b[1]), (c[0], s * y, c[1]), tube_, 'chrome', 10)
        if soufflet:
            k = np.linspace(0, 1, 15)
            tourne((b[0], s * y, b[1] - 0.05), (c[0] - b[0], 0, c[1] - b[1]), [(0, 0.0)] + [(u * math.dist(b, c) * 0.62, 0.036 if i % 2 else 0.028) for i, u in enumerate(k)] + [(math.dist(b, c) * 0.62, 0.0)],
                   'plastique', 10, 'soufflet', (2, 2))
        poutre((a[0] - 0.045, s * (y + 0.004), a[1] + 0.13), (a[0] - 0.09, s * (y + 0.004), a[1] + 0.21), 0.05, 0.055, 'noir', (0, 1, 0), (0, 0), plan='etrier')
    barre((x, -y - 0.03, r), (x, y + 0.03, r), 0.012, 'acier', 8)
    for z in (haut - 0.02, haut - 0.20):
        q = P(z)
        poutre((q[0], -y - 0.03, q[1]), (q[0], y + 0.03, q[1]), 0.06, 0.035, 'noir', (0, 0, 1), (0, 0), plan='te')
    return c


def guidon(x, z, l, releve, retro_=0.30):
    """Guidon, poignées, leviers et rétroviseurs ; (x, z) : son pontet."""
    P = [(x - 0.10, -l, z + releve - 0.01), (x - 0.02, -l * 0.52, z + releve), (x + 0.01, -0.09, z + 0.01), (x + 0.01, 0.09, z + 0.01), (x - 0.02, l * 0.52, z + releve), (x - 0.10, l, z + releve - 0.01)]
    tuyau(P, 0.011, 'noir', 8)
    for s in (1, -1):
        a, b = np.array((x - 0.10, s * l, z + releve - 0.01)), np.array((x - 0.055, s * l * 0.74, z + releve - 0.005))
        barre(a, b, 0.017, 'plastique', 10)
        barre(b + (0.02, -s * 0.03, 0.0), a + (0.055, 0, -0.015), 0.006, 'alu-moteur', 5)
        pave(repere(tuple(b + (0.012, -s * 0.035, 0.0))), -0.025, 0.025, -0.028, 0.028, -0.02, 0.022, 'plastique', plan='commodo')
        m = np.array((x + 0.02, s * l * 0.86, z + releve + retro_ * 0.62))
        tuyau([b + (0.01, -s * 0.03, 0.02), b + (0.03, 0, 0.08), m], 0.006, 'noir', 5)
        f = face(m, (0, -1, 0), (0.10, 0, 1))
        plaque(f, rond(0.058, 12) * (1.25, 0.9), 0.010, 'plastique', 'miroir', plan='retroviseur', c=0.003)
        f = face(m, (0, 1, 0), (0.10, 0, 1))
        plaque(f, rond(0.058, 12) * (1.25, 0.9), 0.022, 'plastique', plan='retroviseur-dos', c=0.012)


def moteur(x, z, incl, h, w=0.13, ailettes=6):
    """Bloc-moteur : carter, couvercles ronds, cylindre incliné de `incl` degrés vers l'avant, culasse."""
    corps(lisser([(x - 0.24, 0.07, z - 0.07, z + 0.10), (x - 0.18, w * 0.85, z - 0.12, z + 0.15), (x, w, z - 0.15, z + 0.14), (x + 0.14, w * 0.9, z - 0.14, z + 0.10), (x + 0.20, 0.06, z - 0.08, z + 0.05)], 8),
          'alu-moteur', 'carter', e=3.2, pas=(2, 2))
    for s in (1, -1):
        for a, b, r in ((x + 0.03, z - 0.02, 0.098), (x - 0.13, z + 0.03, 0.072)):
            tourne((a, s * (w - 0.02), b), (0, s, 0), [(0, r + 0.008), (0.028, r + 0.004), (0.040, r - 0.012), (0.044, r * 0.45), (0.050, r * 0.42), (0.050, 0.0)], 'couvercle', 18, f'couvercle-{r:.2f}', (2, 3), peint=True)
    a = math.radians(incl)
    d = np.array((math.sin(a), 0, math.cos(a)))
    o = np.array((x + 0.04, 0, z + 0.10))
    u = np.array((d[2], 0, -d[0]))
    for k in range(ailettes):
        c = o + d * (0.02 + k * h * 0.55 / ailettes)
        e = 0.078 + 0.006 * (k % 2)
        dalle([c + u * e + (0, 0.105, 0), c - u * e + (0, 0.105, 0), c - u * e - (0, 0.105, 0), c + u * e - (0, 0.105, 0)], h * 0.30 / ailettes, 'ailette', 'alu-moteur', (0, 0))
    poutre(o, o + d * h * 0.62, 0.17, 0.12, 'alu-moteur', u, (0, 0), plan='cylindre')
    poutre(o + d * h * 0.60, o + d * h, 0.21, 0.155, 'culasse', u, (0, 0), plan='culasse')
    return o + d * h * 0.75 + u * 0.075


def bequille(x, y=0.12):
    barre((x, y, 0.27), (x - 0.10, y + 0.17, 0.012), 0.011, 'noir', 6)
    pave(repere((x - 0.10, y + 0.17, 0.0)), -0.035, 0.03, -0.02, 0.025, 0.0, 0.014, 'noir', plan='patin-bequille')


def plaque_moto(x, z, incl=15):
    """Plaque d'immatriculation arrière, son feu et ses clignotants."""
    a = math.radians(incl)
    f = face((x, 0, z), (0, -1, 0), (-math.sin(a), 0, math.cos(a)))
    plaque(f, cadre(-0.105, 0.105, -0.065, 0.065, 0.008), 0.006, 'plastique', 'immat-moto', plan='immat-moto', local=0, c=0.001)


def clignotants(x, y, z, sens):
    for s in (1, -1):
        barre((x, s * y * 0.4, z), (x, s * y, z), 0.006, 'noir', 5)
        corps([(x - 0.032, 0.012, z - 0.012, z + 0.012), (x - 0.01 * sens, 0.022, z - 0.018, z + 0.018), (x + 0.032, 0.012, z - 0.012, z + 0.012)], 'feu-orange', 'clignotant', y=s * (y + 0.02), n=8, pas=(0, 0))


def bras_oscillant(pivot, roue_, y, h=0.045):
    for s in (1, -1):
        poutre((pivot[0], s * y * 0.9, pivot[1]), (roue_[0] - 0.05, s * y, roue_[1]), 0.026, h, 'noir', (0, 0, 1), (0, 0), plan='bras-oscillant')
    barre((roue_[0], -y - 0.03, roue_[1]), (roue_[0], y + 0.03, roue_[1]), 0.012, 'acier', 8)
    # Chaîne, sous son carter, et couronne.
    c = (y - 0.028)
    for dz in (0.055, -0.045):
        barre((pivot[0] - 0.02, c, pivot[1] + dz * 0.7), (roue_[0], c, roue_[1] + dz * 1.5), 0.009, 'chaine', 4)
    tourne((roue_[0], c - 0.004, roue_[1]), (0, 1, 0), [(0, 0.0), (0, 0.088), (0.008, 0.088), (0.008, 0.0)], 'chaine', 20, 'couronne', (0, 4))


# ---------------------------------------------------------------------------
# Machines.


def trail():
    """Trail militaire : roues à fils, soufflets, grande bulle, top-case et valises."""
    av, ar, rf, rr = 0.76, -0.74, 0.345, 0.325
    roue_ajouree(av, rf, 0.092, 0.272, 0, (0.145, 0.145))
    roue_ajouree(ar, rr, 0.135, 0.222, 0, (0, 0.12))
    fourche(av, rf, 1.06, 0.095, 27, True)
    bras_oscillant((-0.20, 0.43), (ar, rr), 0.11)
    sortie = moteur(0.03, 0.40, 14, 0.34)
    # Cadre, berceau, arceaux de protection, amortisseur.
    for s in (1, -1):
        y = s * 0.115
        tuyau([(0.42, s * 0.03, 0.92), (0.33, y, 0.70), (0.30, y, 0.36), (0.20, y, 0.23), (-0.08, y, 0.22), (-0.20, y, 0.40), (-0.24, y, 0.62), (-0.42, y, 0.80), (-0.86, s * 0.09, 0.88)], 0.016, 'noir', 7)
        barre((0.38, s * 0.04, 0.88), (-0.24, y, 0.66), 0.018, 'noir', 7)
        tuyau([(0.31, y, 0.66), (0.33, s * 0.24, 0.58), (0.29, s * 0.26, 0.44), (0.24, s * 0.20, 0.32), (0.18, y, 0.24)], 0.012, 'noir', 6)
        barre((-0.12, s * 0.12, 0.30), (-0.13, s * 0.23, 0.31), 0.012, 'noir', 6)
        barre((-0.42, s * 0.12, 0.42), (-0.43, s * 0.22, 0.43), 0.010, 'noir', 6)
        # Silencieux, de part et d'autre de la selle.
        tourne((-0.36, s * 0.155, 0.74), (-0.52, 0, 0.14), [(0, 0.0), (0.01, 0.035), (0.05, 0.056), (0.48, 0.056), (0.52, 0.040), (0.54, 0.026), (0.50, 0.020), (0.50, 0.0)], 'pot', 14, 'silencieux', (1, 2))
        # Flancs de carénage : le haut peint, le bas en plastique noir.
        corps(lisser([(0.52, 0.030, 0.83, 0.92), (0.46, 0.045, 0.76, 0.96), (0.32, 0.060, 0.70, 0.97), (0.16, 0.050, 0.72, 0.95), (0.04, 0.020, 0.78, 0.90)], 8), 'peinture', 'ouie', y=s * 0.145, n=14, e=2.6)
        corps(lisser([(0.42, 0.025, 0.64, 0.76), (0.32, 0.048, 0.58, 0.77), (0.18, 0.045, 0.60, 0.76), (0.06, 0.020, 0.66, 0.76)], 6), 'plastique', 'ouie-bas', y=s * 0.150, n=12, e=2.6)
        corps(lisser([(-0.14, 0.020, 0.62, 0.80), (-0.24, 0.034, 0.60, 0.84), (-0.36, 0.030, 0.68, 0.84), (-0.44, 0.012, 0.76, 0.83)], 6), 'peinture', 'cache-lateral', y=s * 0.115, n=10)
    barre((-0.22, 0, 0.50), (-0.30, 0, 0.80), 0.032, 'ressort', 10)
    tuyau([sortie, sortie + (0.07, 0.02, -0.07), (0.315, 0.05, 0.40), (0.24, 0.07, 0.24), (0.02, 0.09, 0.21), (-0.18, 0.13, 0.42), (-0.30, 0.15, 0.66), (-0.38, 0.155, 0.74)], 0.021, 'echappement-moto', 8)
    pave(repere((0.33, 0, 0.62), tangage=0), -0.02, 0.02, -0.12, 0.12, -0.13, 0.12, 'radiateur', plan='radiateur')
    corps(lisser([(0.26, 0.02, 0.20, 0.24), (0.22, 0.10, 0.17, 0.26), (0.05, 0.12, 0.165, 0.24), (-0.12, 0.10, 0.18, 0.24), (-0.16, 0.05, 0.20, 0.23)], 6), 'plastique', 'sabot', e=3.0, n=12)
    # Réservoir, selle, arrière.
    corps(lisser([(0.40, 0.05, 0.84, 0.96), (0.34, 0.12, 0.78, 1.02), (0.20, 0.160, 0.74, 1.075), (0.02, 0.155, 0.74, 1.05), (-0.12, 0.115, 0.78, 0.97), (-0.19, 0.06, 0.82, 0.91)], 12), 'peinture', 'reservoir-moto', n=22, e=2.4)
    tourne((0.12, 0, 1.06), (-0.1, 0, 1), [(0, 0.045), (0.018, 0.042), (0.022, 0.03), (0.022, 0.0)], 'alu-moteur', 14, 'bouchon')
    corps(lisser([(-0.06, 0.05, 0.93, 0.985), (-0.12, 0.09, 0.88, 0.965), (-0.30, 0.135, 0.845, 0.915), (-0.42, 0.145, 0.85, 0.93), (-0.50, 0.14, 0.86, 0.965), (-0.72, 0.115, 0.88, 0.975), (-0.80, 0.06, 0.90, 0.955)], 14), 'cuir', 'selle', n=18, e=2.9)
    corps(lisser([(-0.52, 0.10, 0.82, 0.88), (-0.75, 0.10, 0.84, 0.91), (-0.94, 0.07, 0.86, 0.92), (-1.02, 0.03, 0.87, 0.91)], 7), 'plastique', 'dosseret', n=12)
    # Tête de fourche, phares superposés, bulle, garde-boue.
    corps(lisser([(0.655, 0.03, 0.96, 1.06), (0.63, 0.085, 0.90, 1.12), (0.55, 0.140, 0.86, 1.16), (0.42, 0.150, 0.88, 1.14), (0.36, 0.13, 0.92, 1.10)], 9), 'plastique', 'tete', n=18, e=2.6)
    corps(lisser([(0.60, 0.05, 1.05, 1.13), (0.56, 0.125, 1.02, 1.17), (0.46, 0.145, 1.02, 1.17), (0.40, 0.10, 1.05, 1.14)], 7), 'peinture', 'tete-haut', n=16, e=2.6)
    for z, r in ((0.955, 0.045), (1.045, 0.052)):
        tourne((0.628 if z < 1 else 0.632, 0, z), (1, 0, 0.12), [(0, r + 0.014), (0.045, r + 0.008), (0.050, r), (0.044, r), (0.048, r * 0.5), (0.050, 0.0)], 'phare', 14, f'phare-{r:.3f}', (0, 0), peint=True)
    bulle([(0.605, 1.10), (0.575, 1.20), (0.52, 1.32), (0.455, 1.43), (0.43, 1.47)], (0.13, 0.165, 0.165, 0.135, 0.08), 'bulle', 'bulle', 0.09)
    garde_boue(av, rf, 0.385, 28, 152, 1, -0.065, 0.065, 'peinture', 0.006, 0.05)
    garde_boue(ar, rr, 0.36, 40, 118, 1, -0.07, 0.07, 'plastique', 0.006)
    guidon(0.40, 1.10, 0.42, 0.06)
    clignotants(0.50, 0.21, 1.00, 1); clignotants(-0.98, 0.15, 0.86, -1)
    plaque(face((-1.025, 0, 0.885), (0, -1, 0), (0, 0, 1)), cadre(-0.055, 0.055, -0.02, 0.022, 0.006), 0.014, 'feu-rouge', plan='feu-arriere')
    poutre((-0.98, 0, 0.87), (-1.045, 0, 0.66), 0.10, 0.014, 'plastique', (1, 0, 0), (0, 0), plan='bavette')
    f = face((-1.075, 0, 0.70), (0, -1, 0), (-0.25, 0, 1))
    plaque(f, cadre(-0.125, 0.125, -0.075, 0.075, 0.008), 0.006, 'plastique', 'immat-militaire', plan='immat-militaire', local=0, c=0.001)
    # Bagages : porte-paquet, top-case et son gyrophare, valises.
    for s in (1, -1):
        tuyau([(-0.52, s * 0.12, 0.90), (-0.60, s * 0.15, 0.985), (-1.08, s * 0.15, 0.985)], 0.009, 'noir', 6)
        tuyau([(-0.44, s * 0.14, 0.86), (-0.50, s * 0.215, 0.84), (-0.96, s * 0.215, 0.84), (-0.96, s * 0.215, 0.56), (-0.52, s * 0.215, 0.56), (-0.50, s * 0.215, 0.84)], 0.009, 'noir', 6)
        y0, y1 = sorted((s * 0.235, s * 0.435))
        carene([(0.50, (-0.98, -0.52, y0, y1)), (0.88, (-1.00, -0.50, y0, y1))], 0.03, 0.02, 'malle', f'valise', 2, (1, 3))
        anse((-0.82, s * 0.335, 0.885), (-0.68, s * 0.335, 0.885), 0.025, (0, 0, 1), 0.008, 'noir')
    carene([(0.995, (-1.13, -0.75, -0.20, 0.20)), (1.26, (-1.15, -0.73, -0.22, 0.22)), (1.31, (-1.15, -0.73, -0.22, 0.22))], 0.03, 0.025, 'malle', 'top-case', 2, (1, 3))
    tourne((-0.94, 0, 1.31), (0, 0, 1), [(0, 0.0), (0, 0.075), (0.012, 0.075), (0.016, 0.062), (0.042, 0.055), (0.048, 0.0)], 'feu-orange', 16, 'gyrophare-plat')
    bequille(-0.02)


def roadster(brulee=False):
    """Roadster civil : roues à branches, pot bas à droite, pas de carénage."""
    av, ar, rf, rr = 0.70, -0.70, 0.300, 0.315
    roue_ajouree(av, rf, 0.122, 0.222, 5, (0.141, 0.141))
    roue_ajouree(ar, rr, 0.182, 0.222, 5, (0, 0.12))
    fourche(av, rf, 0.93, 0.105, 25, tube_=0.022)
    bras_oscillant((-0.17, 0.42), (ar, rr), 0.125, 0.06)
    sortie = moteur(0.06, 0.41, 24, 0.30, 0.14)
    for s in (1, -1):
        y = s * 0.12
        tuyau([(0.40, s * 0.03, 0.83), (0.26, y, 0.70), (0.02, y * 1.05, 0.66), (-0.14, y, 0.56), (-0.18, y * 0.9, 0.38), (-0.14, y * 0.9, 0.28)], 0.020, 'noir', 7)
        tuyau([(-0.10, y, 0.62), (-0.36, y * 0.9, 0.72), (-0.74, y * 0.6, 0.86)], 0.015, 'noir', 7)
        barre((-0.20, s * 0.11, 0.35), (-0.36, s * 0.17, 0.42), 0.012, 'alu-moteur', 6)
        barre((-0.28, s * 0.14, 0.36), (-0.29, s * 0.24, 0.365), 0.011, 'noir', 6)
        # Écopes du réservoir.
        corps(lisser([(0.46, 0.020, 0.66, 0.74), (0.40, 0.040, 0.60, 0.80), (0.28, 0.052, 0.62, 0.86), (0.12, 0.040, 0.70, 0.86), (0.02, 0.015, 0.76, 0.84)], 8), 'plastique', 'ecope', y=s * 0.145, n=12, e=2.5)
        corps(lisser([(-0.10, 0.018, 0.62, 0.74), (-0.20, 0.034, 0.60, 0.76), (-0.34, 0.026, 0.68, 0.78), (-0.42, 0.010, 0.74, 0.78)], 6), 'plastique', 'cache-lateral', y=s * 0.105, n=10)
    barre((-0.20, 0, 0.44), (-0.34, 0, 0.66), 0.032, 'ressort', 10)
    for dy in (0.05, -0.05):
        tuyau([sortie + (0, dy, 0), sortie + (0.07, dy, -0.05), (0.36, dy, 0.44), (0.32, dy * 0.8, 0.26), (0.16, -0.03 + dy * 0.4, 0.17), (-0.02, -0.06, 0.165)], 0.019, 'echappement-moto', 8)
    tourne((0.0, -0.07, 0.165), (-0.36, -0.10, 0.10), [(0, 0.0), (0.0, 0.03), (0.05, 0.060), (0.30, 0.066), (0.42, 0.058), (0.44, 0.036), (0.41, 0.030), (0.41, 0.0)], 'pot', 16, 'silencieux', (1, 2))
    pave(repere((0.37, 0, 0.56)), -0.018, 0.018, -0.14, 0.14, -0.14, 0.13, 'radiateur', plan='radiateur')
    corps(lisser([(0.36, 0.06, 0.78, 0.90), (0.30, 0.125, 0.75, 0.965), (0.16, 0.165, 0.73, 1.01), (0.0, 0.155, 0.72, 0.975), (-0.12, 0.10, 0.71, 0.86), (-0.18, 0.06, 0.72, 0.80)], 12), 'peinture', 'reservoir-moto', n=22, e=2.4)
    tourne((0.12, 0, 1.0), (-0.12, 0, 1), [(0, 0.045), (0.016, 0.042), (0.020, 0.03), (0.020, 0.0)], 'alu-moteur', 14, 'bouchon')
    if not brulee:
        corps(lisser([(-0.10, 0.06, 0.78, 0.85), (-0.18, 0.115, 0.76, 0.83), (-0.32, 0.145, 0.76, 0.815), (-0.44, 0.135, 0.79, 0.85), (-0.50, 0.10, 0.82, 0.86)], 9), 'cuir', 'selle', n=16, e=2.8)
        corps(lisser([(-0.48, 0.09, 0.83, 0.885), (-0.58, 0.11, 0.85, 0.915), (-0.72, 0.085, 0.89, 0.94), (-0.80, 0.04, 0.91, 0.945)], 7), 'cuir', 'selle-passager', n=14, e=2.8)
    corps(lisser([(-0.38, 0.09, 0.74, 0.79), (-0.58, 0.095, 0.80, 0.86), (-0.78, 0.07, 0.86, 0.92), (-0.90, 0.025, 0.90, 0.94)], 8), 'peinture', 'coque-arriere', n=14)
    # Optique, compteur, garde-boue.
    corps(lisser([(0.62, 0.045, 0.80, 0.91), (0.59, 0.085, 0.76, 0.95), (0.51, 0.095, 0.77, 0.97), (0.44, 0.06, 0.82, 0.95)], 7), 'plastique', 'tete', n=16, e=2.6)
    plaque(face((0.605, 0, 0.855), (0, 1, 0), (-0.12, 0, 1)), [(-0.045, -0.07), (0.045, -0.07), (0.075, 0.03), (0.05, 0.075), (-0.05, 0.075), (-0.075, 0.03)], 0.022, 'plastique', 'phare-plat', plan='phare-roadster', local=0, creux=(0.010, 0.004))
    pave(repere((0.47, 0, 1.0), tangage=0), -0.03, 0.03, -0.06, 0.06, -0.015, 0.02, 'plastique', plan='compteur')
    garde_boue(av, rf, 0.325, 20, 150, 1, -0.075, 0.075, 'plastique', 0.006, 0.05)
    garde_boue(ar, rr, 0.34, 60, 130, 1, -0.08, 0.08, 'plastique', 0.006)
    guidon(0.39, 0.95, 0.37, 0.09)
    clignotants(0.46, 0.17, 0.80, 1); clignotants(-0.93, 0.13, 0.74, -1)
    plaque(face((-0.905, 0, 0.92), (0, -1, 0), (0, 0, 1)), cadre(-0.05, 0.05, -0.015, 0.018, 0.005), 0.014, 'feu-rouge', plan='feu-arriere')
    poutre((-0.80, 0, 0.87), (-0.95, 0, 0.66), 0.06, 0.016, 'plastique', (1, 0, 0), (0, 0), plan='bavette')
    plaque_moto(-0.965, 0.66, 20)
    bequille(-0.05)


def scooter(brulee=False):
    """Scooter de 125 cm³ : tablier, plancher plat, coffre sous la selle, top-case."""
    av, ar, r = 0.665, -0.645, 0.235
    roue_ajouree(av, r, 0.105, 0.158, 5, (0.11, 0), 0.04)
    roue_ajouree(ar, r, 0.125, 0.158, 5, (0, 0), 0.05)
    t = fourche(av, r, 0.60, 0.075, 25)
    garde_boue(av, r, 0.258, 12, 168, 1, -0.07, 0.07, 'peinture', 0.008, 0.09)
    # Tablier : il monte du plancher au guidon.
    colonne([(0.30, 0.30, 0.44, 0.16), (0.40, 0.34, 0.50, 0.19), (0.52, 0.36, 0.57, 0.215), (0.66, 0.35, 0.59, 0.215), (0.80, 0.32, 0.55, 0.19), (0.90, 0.29, 0.49, 0.14), (0.95, 0.29, 0.44, 0.08)], 'peinture', 'tablier', 24, 2.6)
    colonne([(0.36, 0.285, 0.40, 0.15), (0.60, 0.315, 0.42, 0.185), (0.84, 0.275, 0.40, 0.155), (0.90, 0.27, 0.38, 0.10)], 'plastique', 'contre-tablier', 18, 3.0)
    for s in (1, -1):
        f = face((0.575, s * 0.115, 0.66), (-0.35 * s, 1, 0), (-0.10, 0, 1))
        plaque(f, [(-0.065, -0.05), (0.055, -0.03), (0.065, 0.04), (-0.055, 0.015)], 0.018, 'plastique', 'phare-plat', plan=f'phare-scooter{s}', local=0, creux=(0.007, 0.003))
        f = face((0.555, s * 0.12, 0.79), (-0.45 * s, 1, 0), (-0.25, 0, 1))
        plaque(f, [(-0.05, -0.014), (0.05, -0.004), (0.05, 0.016), (-0.05, 0.010)], 0.012, 'feu-orange', plan='clignotant-avant')
    # Plancher et bas de caisse.
    carene([(0.24, (-0.28, 0.42, -0.15, 0.15)), (0.33, (-0.30, 0.42, -0.19, 0.19))], 0.05, 0.02, 'plastique', 'plancher', 3, (1, 3))
    # Coque arrière, selle, moteur sur le bras.
    corps(lisser([(-0.14, 0.10, 0.32, 0.66), (-0.20, 0.155, 0.31, 0.71), (-0.36, 0.180, 0.36, 0.735), (-0.58, 0.175, 0.46, 0.745), (-0.80, 0.125, 0.56, 0.755), (-0.95, 0.05, 0.64, 0.74)], 14), 'peinture', 'coque-arriere', n=22, e=2.7)
    if not brulee:
        corps(lisser([(-0.10, 0.06, 0.70, 0.765), (-0.16, 0.12, 0.70, 0.785), (-0.38, 0.150, 0.715, 0.785), (-0.52, 0.150, 0.725, 0.82), (-0.80, 0.110, 0.745, 0.825), (-0.88, 0.05, 0.755, 0.805)], 13), 'cuir', 'selle', n=18, e=2.9)
    corps(lisser([(-0.24, 0.07, 0.24, 0.38), (-0.32, 0.10, 0.18, 0.40), (-0.50, 0.10, 0.16, 0.40), (-0.70, 0.07, 0.16, 0.34), (-0.78, 0.03, 0.19, 0.30)], 8), 'alu-moteur', 'groupe', y=0.075, n=14, e=3.0)
    tourne((-0.42, 0.165, 0.28), (0, 1, 0), [(0, 0.09), (0.022, 0.085), (0.03, 0.03), (0.03, 0.0)], 'couvercle', 16, 'couvercle-variateur', peint=True)
    tourne((-0.34, -0.145, 0.24), (-0.52, -0.02, 0.13), [(0, 0.0), (0.0, 0.03), (0.05, 0.058), (0.42, 0.062), (0.50, 0.045), (0.50, 0.0)], 'pot', 14, 'silencieux', (1, 2))
    barre((ar, 0.12, 0.26), (-0.60, 0.12, 0.56), 0.026, 'ressort', 8)
    garde_boue(ar, r, 0.262, 35, 150, 1, -0.07, 0.07, 'plastique', 0.006)
    # Guidon caréné, pare-brise court, poignées, rétroviseurs.
    corps(lisser([(0.40, 0.03, 0.97, 1.02), (0.38, 0.12, 0.95, 1.05), (0.31, 0.17, 0.95, 1.055), (0.24, 0.12, 0.96, 1.04), (0.21, 0.05, 0.98, 1.02)], 8), 'peinture', 'carter-guidon', n=16, e=2.6)
    barre((0.33, 0, 0.86), (0.32, 0, 0.98), 0.035, 'noir', 10)
    guidon(0.31, 0.985, 0.34, 0.03, 0.30)
    if not brulee:
        bulle([(0.415, 1.0), (0.405, 1.08), (0.37, 1.18), (0.345, 1.23)], (0.13, 0.16, 0.13, 0.07), 'bulle', 'bulle', 0.07)
    # Porte-bagages, top-case, feu et plaque.
    for s in (1, -1):
        tuyau([(-0.62, s * 0.13, 0.78), (-0.78, s * 0.15, 0.85), (-0.98, s * 0.09, 0.86)], 0.011, 'noir', 6)
    if not brulee:
        carene([(0.865, (-1.13, -0.79, -0.17, 0.17)), (1.0, (-1.17, -0.77, -0.21, 0.21)), (1.13, (-1.15, -0.79, -0.20, 0.20))], 0.09, 0.06, 'peinture', 'top-case', 3, (1, 2))
        plaque(face((-1.165, 0, 0.985), (0, -1, 0), (0, 0, 1)), cadre(-0.10, 0.10, -0.016, 0.016, 0.006), 0.010, 'feu-rouge', plan='catadioptre')
    plaque(face((-0.935, 0, 0.70), (0, -1, 0), (0.15, 0, 1)), cadre(-0.055, 0.055, -0.025, 0.028, 0.008), 0.022, 'feu-rouge', plan='feu-arriere')
    poutre((-0.86, 0, 0.66), (-0.97, 0, 0.46), 0.14, 0.016, 'plastique', (1, 0, 0), (0, 0), plan='bavette')
    plaque_moto(-0.985, 0.50, 18)
    bequille(-0.22, 0.10)


# ---------------------------------------------------------------------------
# Peintures.


def peindre_pneu_moto(graine, crampons):
    """Gomme : sculptures en chevron, flanc plus lisse, poussière."""
    def f(q, flou):
        h, r, a = q.T
        t = Toile(len(q), PNEU * 0.9, flou)
        s = a * r.max()
        roul = r > r.max() * (0.90 if crampons else 0.93)
        p = 0.055 if crampons else 0.085
        t.pose(np.where(roul, np.abs((s / p + np.abs(h) * (9 if crampons else 5)) % 1 - 0.5) * p - (0.010 if crampons else 0.004), 9.0), PNEU * 0.35)
        t.pose(np.where(roul, np.abs(h) - (0.005 if crampons else 0.003), 9.0), PNEU * 0.35)
        t.trait(np.where(roul, 9.0, r - r.max() * 0.88), PNEU * 0.55, 0.004, 0.8)
        c = np.stack([np.cos(a) * r, np.sin(a) * r, h], 1)
        k = np.clip(0.22 + 0.40 * bruit(c * 9, graine), 0, 0.5)
        t.c += (BOUE.astype(np.float32) * 0.8 - t.c) * k[:, None].astype(np.float32)
        return t.c
    return f


def peindre_disque(etat, graine):
    def f(q, flou):
        h, r, a = q.T
        t = Toile(len(q), METAL * (0.95 if etat == 'neuve' else 0.6), flou)
        R = r.max()
        n = 20
        for k, d in ((0.72, 0.0), (0.82, 0.5), (0.92, 0.0)):
            e = np.abs((a * n / (2 * math.pi) + d) % 1 - 0.5) * 2 * math.pi / n * r
            t.pose(np.hypot(e, r - R * k) - 0.0045, NOIR * 0.7)
        t.eclat(0.10 * np.sin(r * 2600))
        if etat != 'neuve':
            rouiller(t, 0.5 + 0.5 * bruit(q * 9, graine))
        return t.c
    return f


def peindre_phare(etat, plat=False):
    """Optique ; `plat` : peinte en (u, v), sinon en (hauteur, rayon, angle)."""
    def f(q, flou):
        t = Toile(len(q), np.array((0.70, 0.73, 0.75)), flou)
        if plat:
            u, v = q[:, 0], q[:, 1]
            t.eclat(0.25 * np.cos(u * 150) * (np.abs(v) < 0.05))
            t.pose(np.hypot(u, v + 0.005) - 0.022, np.array((0.88, 0.90, 0.92))); t.trait(np.hypot(u, v + 0.005) - 0.026, NOIR, 0.004, 0.8)
        else:
            h, r, a = q.T
            t.pose(0.045 - h, NOIR * 1.3)
            t.eclat(0.18 * np.cos(a * 18) * (r > 0.02) * (h > 0.04)); t.pose(np.where(h > 0.044, r - 0.012, 9.0), np.array((0.90, 0.92, 0.94)))
        if etat != 'neuve':
            t.c *= 0.35
        return t.c
    return f


def peindre_bulle(etat):
    """Plexiglas teinté, vu sur le noir du tableau de bord. q = (largeur, hauteur, hauteur totale)."""
    def f(q, flou):
        u, v, h = q.T
        t = Toile(len(q), np.array((0.40, 0.46, 0.50)), flou)
        k = np.clip(v / h, 0, 1)
        t.eclat(0.30 * k - 0.22)
        t.eclat(0.22 * np.exp(-(((u - 0.05) * 1.0 + (v - 0.15) * 0.4) / 0.018) ** 2))
        if etat != 'neuve':
            t.c *= 0.5
        return t.c
    return f


def peindre_plaque_moto(numero, etat, l=0.105, h=0.065, bande=True):
    """Plaque sur deux lignes. q = (u, v)."""
    haut, bas = numero
    def f(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), np.array((0.90, 0.90, 0.87)), flou)
        t.trait(np.minimum(l - np.abs(u), h - np.abs(v)) - 0.005, NOIR, 0.003, 0.8)
        if bande:
            t.pose(u + l - 0.022, np.array((30, 62, 140)) / 255)
        for chaine, z in ((haut, h * 0.12), (bas, -h * 0.80)):
            c = h * 0.72
            _, larg = texte(chaine, c, ppm=700, flou=flou / 2)
            c *= min(1.0, (2 * l - (0.045 if bande else 0.03)) / larg)
            _, larg = texte(chaine, c, ppm=700, flou=flou / 2)
            ecrire(t, chaine, c, u, v, -larg / 2 + (0.008 if bande else 0), z, NOIR, flou=flou / 2)
        if etat != 'neuve':
            t.c *= 0.62 if etat != 'brulee' else 0.25
            t.eclat(0.25 * bruit(q * 40, 91))
        return t.c
    return f


def peindre_malle(etat, graine):
    """Coffre de plastique noir nervuré, ses fermetures."""
    def f(q, flou):
        x, y, z = q.T
        t = Toile(len(q), NOIR * 1.35, flou)
        for k in np.arange(0.52, 1.30, 0.075):
            t.pose(np.abs(z - k) - 0.012, NOIR * 1.9, 0.6); t.trait(z - k + 0.014, NOIR * 0.5, 0.004, 0.8)
        t.pose(boite(np.abs(y), z, 0.10, 0.14, 1.20, 1.27, 0.004), METAL * 0.8)
        usure(t, q, etat, graine, 0.4, 0.15)
        return t.c
    return f


def dessin_filet(couleur, z0, pente=0.25):
    """Filets de couleur sur la peinture."""
    def f(t, q):
        d = q[:, 2] - z0 + pente * q[:, 0]
        t.pose(np.abs(d) - 0.016, couleur); t.pose(np.abs(d + 0.032) - 0.005, couleur)
    return f


def peintres_deux_roues(couleur, etat, graine, numero, jante, dessin=None, crampons=False):
    v = lambda c, k, d=None: vieux(np.asarray(c, float), etat, graine + k, d, 0.35)
    use = 1.0 if etat == 'neuve' else 0.6
    # Brûlé, le plastique est noirci ; seul le métal rouille.
    p = (lambda c, k, d=None: gris(SOMBRE * (0.9 + 0.1 * k), graine + k, 2.5)) if etat == 'brulee' else v
    rouille = (lambda p, k: p) if etat == 'neuve' else (lambda p, k: rouillee(p, graine + k))
    return {
        'peinture': p(couleur, 1, dessin), 'plastique': p(NOIR * 1.35, 2), 'noir': v(NOIR * 1.2, 3), 'cuir': p(CUIR, 4), 'malle': peindre_malle(etat, graine + 5),
        'pneu': peindre_pneu_moto(graine + 6, crampons), 'jante': v(jante, 7), 'branche': v(jante, 8), 'rayon': gris(METAL * 0.75 * use, graine + 9),
        'disque': peindre_disque(etat, graine + 10), 'alu-moteur': rouille(v(ALU_MOTEUR * 0.85, 11), 41), 'couvercle': rouille(v(ALU_MOTEUR * 1.15, 12), 42), 'culasse': v(ALU_MOTEUR * 0.55, 13),
        'fourreau': v(NOIR * 1.7, 14), 'chrome': rouille(gris(CHROME * use, graine + 15), 43), 'acier': rouille(gris(ACIER * 1.4, graine + 16), 44), 'chaine': gris(np.array((0.30, 0.27, 0.22)), graine + 17, 2.0),
        'ressort': v(np.array((0.55, 0.50, 0.12)) if etat == 'neuve' else SOMBRE, 18), 'pot': rouille(v(SOMBRE * 1.1, 19), 45), 'echappement-moto': rouille(v(np.array((0.42, 0.35, 0.27)), 20), 46),
        'radiateur': peindre_grille, 'phare': peindre_phare(etat), 'phare-plat': peindre_phare(etat, True), 'bulle': peindre_bulle(etat),
        'miroir': gris(np.array((120, 136, 146)) / 255 * use, graine + 21), 'feu-rouge': peindre_glace(np.array((158, 26, 24)) / 255 * use), 'feu-orange': peindre_glace(np.array((214, 118, 24)) / 255 * use),
        'immat-moto': peindre_plaque_moto(numero, etat), 'immat-militaire': peindre_plaque_moto(numero, etat, 0.125, 0.075, False),
    }


def moto_militaire():
    trail()
    return peintres_deux_roues(VERT_CE * 0.95, 'neuve', 8100, ('6159', '0111'), NOIR * 1.3, crampons=True), []


# nom -> (construction, couleur, état de l'épave, plaque, jantes, filet, inclinaison de l'épave couchée)
MACHINES = {
    'moto-civile': (roadster, np.array((26, 62, 132)) / 255, 'abandonnee', ('GH-417', 'KT'), NOIR * 1.6, dessin_filet(BLANC, 0.86), 81),
    'scooter': (scooter, np.array((186, 188, 186)) / 255, 'brulee', ('EY-206', 'RB'), np.array((0.45, 0.46, 0.47)), None, -79),
}


def neuf_deux_roues(nom):
    def f():
        construire, couleur, _, numero, jante, dessin, _ = MACHINES[nom]
        construire()
        return peintres_deux_roues(couleur, 'neuve', 8200 + 57 * len(nom), numero, jante, dessin)
    return f


def epave_deux_roues(nom):
    """La machine couchée sur le côté."""
    def f():
        construire, couleur, etat, numero, jante, dessin, a = MACHINES[nom]
        construire(etat == 'brulee')
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        deplacer(0, np.array([[1, 0, 0], [0, c, s], [0, -s, c]]), np.zeros(3))
        deplacer(0, np.eye(3), np.array((0, -np.mean([(n.P[..., 1].min() + n.P[..., 1].max()) / 2 for n in NAPPES]), -min(n.P[..., 2].min() for n in NAPPES) - 0.02)))
        return peintres_deux_roues(couleur, etat, 8300 + 57 * len(nom), numero, jante, dessin)
    return f

# VBCI VCI, véhicule de combat d'infanterie 8 × 8 (E-01) : importé par terrestres.py. Châssis de vbci.py, tourelle
# monoplace à canon de 25 mm. Cotes publiques ; formes de la tourelle approchées (à vérifier).
import vbci
from griffon import plus, vers
from roulants import *
from vbci import TOIT, chassis

O = np.array((-0.10, -0.12, TOIT))              # centre de la circulaire
P = O + (0.62, 0.0, 0.36)                       # tourillon du canon


def episcope(p, cap, l=0.10):
    """Épiscope sur le toit, sa glace vers `cap` (degrés)."""
    q = repere(p, cap)
    pave(q, -0.07, 0.07, -l, l, -0.02, 0.085, 'plastique', 'plastique', plan='episcope-toit')
    n = np.array((math.cos(math.radians(cap)), math.sin(math.radians(cap))))
    plaque(vers(q((0.072, 0, 0.040)), n), cadre(-l * 0.8, l * 0.8, -0.028, 0.028), 0.004, 'plastique', 'vitre', plan='glace-toit', local=0, c=0.001)


def pans(o, niveaux, sorte, plan, **k):
    """Volume à pans, ses contours donnés autour de `o` ; peint au point du modèle : le camouflage passe les arêtes."""
    n = len(NAPPES)
    loft([(z + o[2], [(x + o[0], y + o[1]) for x, y in c]) for z, c in niveaux], sorte, sorte, sorte, plan=plan, **k)
    for x in NAPPES[n:]:
        x.q = x.P


def coffre(p, *a, **k):
    """`pave` peint au point du modèle, comme `pans`."""
    n = len(NAPPES)
    pave(p, *a, **k)
    for x in NAPPES[n:]:
        x.q = x.P


def corps():
    """Caisson soudé : joues inclinées, avant fendu pour le berceau, nuque et son panier."""
    B = [(-1.02, -0.52), (-0.80, -0.74), (0.24, -0.74), (0.74, -0.40), (0.74, 0.40), (0.24, 0.74), (-0.80, 0.74), (-1.02, 0.52)]
    B = np.array(B)
    H = B * (0.86, 0.80) - (0.05, 0)
    pans(O, [(0.02, B * 0.94), (0.12, B), (0.34, B * (0.99, 0.985)), (0.62, H)], 'tourelle', 'corps-tourelle', pas=(1, 1))
    tourne(O - (0, 0, 0.03), (0, 0, 1), [(0, 0.0), (0, 0.80), (0.05, 0.80), (0.07, 0.76), (0.07, 0.0)], 'toit', 28, 'chemin-tourelle', (1, 2))
    # Joues rapportées de part et d'autre du canon.
    for s in (1, -1):
        L_ = [(0.10, [(0.66, 0.17), (0.92, 0.20), (0.84, 0.40), (0.60, 0.46)]), (0.34, [(0.66, 0.17), (0.98, 0.20), (0.88, 0.42), (0.60, 0.48)]), (0.58, [(0.52, 0.17), (0.74, 0.20), (0.68, 0.36), (0.48, 0.42)])]
        pans(O, [(z, [(x, s * y) for x, y in (c if s > 0 else c[::-1])]) for z, c in L_], 'tourelle', f'joue-tourelle{s}')
    # Panier de nuque : tubes et bagages.
    z0, z1 = O[2] + 0.14, O[2] + 0.50
    Q = [(-1.02, -0.62), (-1.36, -0.58), (-1.36, 0.58), (-1.02, 0.62)]
    for z in (z0, (z0 + z1) / 2, z1):
        tuyau([(O[0] + x, O[1] + y, z) for x, y in Q], 0.013, 'anse', 5, plan='tube-anse')
    for y in np.linspace(-0.56, 0.56, 7):
        barre((O[0] - 1.36, O[1] + y, z0), (O[0] - 1.36, O[1] + y, z1), 0.009, 'anse', 4)
        barre((O[0] - 1.36, O[1] + y, z0), (O[0] - 1.00, O[1] + y, z0), 0.009, 'anse', 4)
    for y, g in ((-0.32, 5), (0.30, 6)):
        sac((O[0] - 1.17, O[1] + y, z0 + 0.14), 0.52, 0.28, 0.26, 90, g, 'sac-toile', (2, 2), fin=False)


def toit_tourelle():
    """Trappe du chef et sa couronne d'épiscopes, viseurs, antenne, capteur de vent."""
    z = O[2] + 0.62
    c = np.array((O[0] - 0.30, O[1] - 0.10, z))
    tourne(c - (0, 0, 0.02), (0, 0, 1), [(0, 0.0), (0, 0.37), (0.06, 0.36), (0.09, 0.30), (0.09, 0.0)], 'tourelle', 26, 'couronne-chef', (1, 2))
    tourne(c + (0, 0, 0.06), (0, 0, 1), [(0, 0.0), (0, 0.27), (0.035, 0.265), (0.05, 0.22), (0.06, 0.0)], 'tourelle', 22, 'trappe-chef', (1, 2))
    barre(c + (-0.30, -0.08, 0.06), c + (-0.30, 0.08, 0.06), 0.030, 'charniere', 8)
    anse(c + (0.08, -0.07, 0.115), c + (0.08, 0.07, 0.115), 0.03, (0, 0, 1))
    for a in (-105, -60, -20, 20, 60, 105, 150):
        r = math.radians(a)
        episcope(c + (0.42 * math.cos(r), 0.42 * math.sin(r) * 0.94, -0.02), a, 0.085)
    # Viseur du tireur : caisson blindé à deux volets, à bâbord.
    o = np.array((O[0] + 0.28, O[1] + 0.36, z - 0.03))
    L_ = [(0.0, rectangle(-0.22, 0.20, -0.17, 0.17)), (0.05, rectangle(-0.22, 0.22, -0.18, 0.18)), (0.30, rectangle(-0.20, 0.19, -0.17, 0.17)), (0.34, rectangle(-0.14, 0.14, -0.13, 0.13))]
    pans(o, L_, 'tourelle', 'viseur-tireur', pas=(1, 1))
    g = vers(o + (0.212, 0, 0.17), (1, 0))
    plaque(g, cadre(-0.14, 0.14, -0.10, 0.10, 0.015), 0.020, 'plastique', 'ouie', plan='face-viseur-t', local=0, creux=(0.012, 0.012), c=0.004)
    for u, r in ((-0.060, 0.050), (0.060, 0.038)):
        plaque(plus(g, u, 0, 0.012), rond(r, 14), 0.010, 'plastique', 'lentille', plan=f'lentille{r}', local=0, c=0.003)
    tourne((O[0] - 0.72, O[1] + 0.40, z - 0.02), (0, 0, 1), [(0, 0.0), (0, 0.07), (0.05, 0.05), (0.32, 0.018), (0.33, 0.05), (0.40, 0.05), (0.41, 0.0)], 'plastique', 10, 'capteur-vent', (1, 2))
    antenne((O[0] - 0.80, O[1] - 0.44, z - 0.05), 1.7)
    # Lance-fumigènes par quatre, en éventail, sur chaque joue.
    for s in (1, -1):
        b = np.array((O[0] + 0.12, O[1] + s * 0.70, O[2] + 0.40))
        plaque(face(b, (-s, 0, 0), (0, -0.18 * s, 1.0)), cadre(-0.26, 0.26, -0.10, 0.10, 0.02), 0.030, 'tourelle', plan='platine-galix', c=0.006)
        for i, e in enumerate((-0.18, -0.06, 0.06, 0.18)):
            galix(b + (e, s * 0.03, 0.0), s * (62 - 16 * i), 24)


def canon():
    """Canon de 25 mm sous son masque, manchon, tube, frein de bouche ; mitrailleuse coaxiale à tribord."""
    q = repere(P)
    pave(q, -0.10, 0.30, -0.15, 0.15, -0.15, 0.16, 'tourelle', 'tourelle', 'tourelle', plan='berceau', pas=(1, 1))
    L_ = [(-0.19, [(0.10, -0.15), (0.32, -0.12), (0.32, 0.12), (0.10, 0.15)]), (0.0, [(0.10, -0.16), (0.44, -0.12), (0.44, 0.12), (0.10, 0.16)]), (0.18, [(0.10, -0.14), (0.30, -0.10), (0.30, 0.10), (0.10, 0.14)])]
    pans(P, L_, 'tourelle', 'masque')
    tourne(P + (0.40, 0, 0.0), (1, 0, 0), [(0, 0.0), (0, 0.075), (0.16, 0.070), (0.18, 0.048), (0.62, 0.044), (0.64, 0.032), (1.62, 0.027), (1.63, 0.044), (1.70, 0.046), (1.72, 0.036), (1.76, 0.036), (1.78, 0.046), (1.86, 0.044), (1.87, 0.026), (1.84, 0.0)],
           'arme', 16, 'tube-25', (1, 2))
    tourne(P + (0.30, -0.19, 0.03), (1, 0, 0), [(0, 0.0), (0, 0.034), (0.30, 0.034), (0.31, 0.018), (0.52, 0.018), (0.53, 0.024), (0.60, 0.024), (0.60, 0.0)], 'arme', 12, 'tube-coax', (1, 2))
    pave(q, 0.05, 0.34, -0.26, -0.14, -0.06, 0.12, 'tourelle', 'tourelle', 'tourelle', plan='masque-coax')
    pave(q, 0.10, 0.40, 0.14, 0.27, -0.05, 0.09, 'plastique', 'plastique', 'plastique', plan='projecteur')
    plaque(vers(P + (0.402, 0.205, 0.02), (1, 0)), rond(0.050, 14), 0.010, 'plastique', 'lentille', plan='lentille-proj', local=0, c=0.003)


def toit():
    """Trappes de la troupe, l'une ouverte, épiscopes, extracteur, galerie arrière et ses filets roulés."""
    f = face((0, 0, TOIT - 0.012), (1, 0, 0), (0, 1, 0))
    for s in (1, -1):
        x, y = -2.62, s * 0.56
        plaque(f, cadre(x - 0.56, x + 0.56, y - 0.38, y + 0.38, 0.12), 0.050, 'toit', plan='trappe-troupe', c=0.014, pas=(1, 1))
        plaque(plus(f, 0, 0, 0.045), cadre(x - 0.48, x + 0.48, y - 0.31, y + 0.31, 0.10), 0.030, 'toit', plan='volet-troupe', c=0.010, pas=(1, 1))
        for e in (-0.32, 0.32):
            barre(f((x + e - 0.07, y + 0.36 * s, 0.075)), f((x + e + 0.07, y + 0.36 * s, 0.075)), 0.026, 'charniere', 6)
        anse(f((x - 0.10, y, 0.075)), f((x + 0.10, y, 0.075)), 0.035, (0, 0, 1))
        for e in (-0.36, 0.0, 0.36):
            episcope(np.array((x + e, s * 1.10, TOIT - 0.03)), s * 90, 0.09)
    plaque(f, cadre(1.02, 1.56, -1.02, -0.36, 0.05), 0.030, 'toit', 'grille', plan='grille-toit', c=0.008)
    plaque(f, cadre(0.98, 1.60, 0.20, 1.02, 0.06), 0.040, 'toit', plan='trappe-moteur', c=0.012)
    for x, y, h in ((-1.62, 1.18, 2.3), (-1.62, -1.20, 2.3)):
        antenne((x, y, TOIT - 0.04), h)
    pave(repere((1.02, -1.14, TOIT - 0.03)), -0.16, 0.16, -0.12, 0.12, 0, 0.22, 'coffre-vert', 'coffre-vert', plan='brouilleur')
    z = TOIT + 0.12
    for y in (-1.20, -0.40, 0.40, 1.20):
        barre((-3.36, y, z), (-4.02, y, z + 0.04), 0.022, 'anse', 6, (1, 2))
        barre((-3.40, y, TOIT - 0.03), (-3.40, y, z), 0.020, 'anse', 5)
    for x in (-3.36, -3.70, -4.02):
        barre((x, -1.22, z + 0.02), (x, 1.22, z + 0.02), 0.022, 'anse', 6, (1, 2))
    tourne((-3.70, -1.10, z + 0.16), (0, 1, 0), [(0, 0.0), (0, 0.10), (0.03, 0.13), (0.70, 0.12), (1.12, 0.135), (1.55, 0.12), (2.17, 0.13), (2.20, 0.10), (2.20, 0.0)], 'toile', 14, 'filet', (3, 3), lisse=True)
    for y in (-0.75, 0.0, 0.75):
        tuyau([(-3.70 + 0.14 * math.cos(b), y, z + 0.16 + 0.14 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 13)], 0.010, 'plastique', 4, plan='sangle')


def details_tourelle(t, q, flou):
    x, y, z = (q - O).T
    a = np.abs(y)
    h = (z > 0.60)
    for b in (-0.72, 0.10):
        t.trait(np.where(h, x - b, 9.0), NOIR, 0.005, 0.5)
    for b in np.arange(-0.85, 0.6, 0.16):
        t.pose(np.where(h, np.hypot(x - b, a - 0.52), 9.0) - 0.010, NOIR, 0.55)
        t.pose(np.where(~h & (a > 0.55), np.hypot(x - b, z - 0.20), 9.0) - 0.012, NOIR, 0.55)
    t.trait(np.where(~h & (a > 0.5), z - 0.345, 9.0), NOIR, 0.006, 0.6)


def vbci_vci():
    chassis(); toit()
    with piece(1):
        corps(); toit_tourelle()
    with piece(2):
        canon()
    Q = vbci.peintres(2930, '6184 0305')
    Q['tourelle'] = peindre_caisse(vbci.CAMO, 2937, details_tourelle, boue=(0.2, 0.9))
    return Q, [(TOURELLE, 2, 0, O), (CANON, 1, 1, P)]

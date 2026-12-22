# EDA-R, engin de débarquement amphibie rapide (E-01) -> modeles/vehicules/eda-r.p24v,
# format de militaires.py.
#
# Modélisé par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers. Cotes publiques :
# 30 m de long, 12,8 m de large ; le reste est relevé sur un plan et des photographies
# (approché, à vérifier). Catamaran d'aluminium brut à plate-forme entre les flotteurs,
# représentée à mi-course, rampes relevées ; tirant d'eau de 1,3 m, celui du catalogue
# (mod base, navires/eda-r.toml). Marques du L9092, communes aux quatre engins.
#
# Construction et peinture : nappes.py et navires.py. Repère : mètres, +X avant, +Y
# gauche (bâbord), +Z haut, origine à la flottaison, au milieu de la coque.
#
# blender -b --factory-startup -P blender/eda-r.py -- <racine> <sortie>
# (<racine> n'est pas lue.)
import bpy, sys, os, math
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from navires import *

_RACINE, SORTIE = sys.argv[sys.argv.index('--') + 1:][:2]

YI, YE = 4.54, 6.4          # faces intérieure et extérieure des flotteurs
QUILLE, ROUGE = -1.3, 0.95  # bas des flotteurs, haut de la carène rouge
PONT = 2.6                  # coursives
TOIT = 5.1
PLATE_FORME = 0.75
XS = [-15, -14.2, -12, -9, -6, -3, 0, 2, 4, 6, 7.5, 9, 10.5, 12, 12.8, 13.5, 14.2, 14.7, 15]


def le(points):
    x, y = zip(*points)
    return lambda s: np.interp(s, x, y)


fond_z = le([(-15, -0.75), (-13.5, -1.15), (-11, QUILLE), (10.5, QUILLE), (12.8, -1.15), (14.2, -0.8), (15, -0.4)])
quille_d = le([(-15, 1.15), (4, 1.2), (7.5, 1.1), (10.5, 0.85), (13.5, 0.45), (15, 0.1)])
rouge_d = le([(-15, 1.38), (4, 1.4), (7.5, 1.3), (10.5, 1.05), (13.5, 0.66), (15, 0.28)])
genou_z = le([(-15, 1.3), (3, 1.3), (6, 1.36), (9, 1.6), (12, 1.95), (15, 2.2)])
bord_d = le([(-15, YE - YI), (13.5, YE - YI), (15, 0.86)])

# ---------------------------------------------------------------------------
# Flotteurs (à bâbord, puis doublés à tribord).


def bandes(lignes, plan, sorte, sens, q=None, c=1, **k):
    """Nappe le long du navire : `lignes` = [(x -> d, x -> z)], d compté depuis la face intérieure."""
    A = np.array([[(x, c * (YI + float(d(x))), float(z(x))) for x in XS] for d, z in lignes])
    v = cumul(np.linalg.norm(np.diff(A, axis=0), axis=2).max(axis=1))
    nappe(A, np.stack([A[..., 0], np.repeat(v[:, None], len(XS), 1)], 2), plan, sorte,
          np.asarray(sens, float) * (1, c, 1),
          (1, 3), **k)


def flotteur():
    cte = lambda v: lambda x: v
    bouchain = lambda x: fond_z(x) + 0.22
    bandes([(lambda x: 0.05, fond_z), (lambda x: quille_d(x) - 0.12, fond_z), (quille_d, bouchain),
            (rouge_d, cte(ROUGE))], 'carene', 'carene', (0, 1, -0.3))
    # Face intérieure, d'aplomb : carène, puis mur du puits sous les coursives.
    bandes([(lambda x: 0.05, fond_z), (cte(0.0), bouchain), (cte(0.0), cte(ROUGE)), (cte(0.0), cte(PONT))],
           'puits', 'puits', (0, -1, 0))
    # Tableau arrière et tuyères des hydrojets.
    x = -15.0
    n = [(0.05, quille_d(x) - 0.12, fond_z(x)), (0.0, quille_d(x), bouchain(x)), (0.0, rouge_d(x), ROUGE),
         (0.0, YE - YI, genou_z(x)), (0.0, YE - YI, PONT)]
    A = np.array([[(x, YI + a, z), (x, YI + b, z)] for a, b, z in n])
    nappe(A, A[..., 1:], 'tableau', 'tableau', (-1, 0, 0))
    # Étrave : fermée entre la face intérieure et le bordé.
    e = 15.0
    n = [(0.05, quille_d(e), fond_z(e)), (0.0, rouge_d(e), ROUGE), (0.0, bord_d(e), genou_z(e)), (0.0, bord_d(e), PONT)]
    A = np.array([[(e, YI + a, z), (e, YI + b, z)] for a, b, z in n])
    nappe(A, A[..., 1:], 'etrave', 'etrave', (1, 0, 0))
    for y in (0.36, 0.98):
        barre((x + 0.1, YI + y, -0.42), (x - 0.4, YI + y, -0.42), 0.25, 'noire', 14)
        barre((x - 0.4, YI + y, -0.42), (x - 0.62, YI + y, -0.49), 0.25, 'gris', 14, r2=0.17)
    # Coursive, pavois pleins, défense noire de l'avant.
    A = np.array([[(a, YI + d, PONT) for a in (-15, 7.6)] for d in (0.9, YE - YI)])
    nappe(A, A[..., :2], 'coursive', 'coursive', (0, 0, 1))
    A = np.array([[(a, YI + d, PONT) for a in (-15, -14.2)] for d in (0.0, 0.9)])
    nappe(A, A[..., :2], 'coursive-ar', 'coursive', (0, 0, 1))
    bloc(-14.86, -14.2, YI, YI + 0.12, PONT, 3.95, 'pavois')
    bloc(-15.0, -12.8, YE - 0.14, YE, PONT, 3.95, 'pavois', densite=1.0)
    bloc(-15.0, -14.86, YI, YE - 0.14, PONT, 3.95, 'pavois')
    bloc(-6.2, -3.2, YE - 0.12, YE, PONT, 3.75, 'pavois')
    liston([(4.2, YE, 2.45), (9, YE, 2.45), (13.5, YE, 2.45), (15.0, YI + 0.86, 2.45), (15.03, YI + 0.1, 2.45)], 0.3,
           0.1,
           pas=(1, 1))
    for a, b in ((-12.8, -6.2), (-3.2, 7.4)):
        garde([(a, YE - 0.07, PONT), (b, YE - 0.07, PONT)], h=1.15, ecart=1.6, r=0.03)
    # Radeau dans son berceau, coffre d'incendie, bouées, bittes.
    barre((-8.5, YE - 0.55, 3.72), (-6.35, YE - 0.55, 3.72), 0.56, 'radeau', 18, pas=(1, 3))
    for a in (-8.0, -6.9):
        barre((a - 0.04, YE - 0.55, 3.72), (a + 0.04, YE - 0.55, 3.72), 0.575, 'noire', 18)
        bloc(a - 0.06, a + 0.06, YE - 1.0, YE - 0.1, PONT, 3.3, 'gris', pas=(0, 0), densite=0.4)
    bloc(6.6, 7.1, YI + 1.0, YI + 1.4, PONT + 0.1, PONT + 0.95, 'incendie', pas=(0, 0), densite=0.6)
    bouee((-1.4, YE + 0.02, 3.2)); bouee((5.6, YE + 0.02, 3.2))
    bittes(-13.6, YE - 0.45, PONT); bittes(3.9, YE - 0.3, PONT)


def cabine():
    """Avant du flotteur au-dessus de la défense : nez à facettes et poste vitré."""
    def c(x0, x1, xf, df, xs, ds):
        return [(x0, YI), (x1, YI), (xf, YI + df), (xs, YI + ds), (x0, YI + ds)]
    loft([(PONT, c(7.3, 15.0, 15.0, 0.86, 13.5, 1.86)), (3.65, c(7.6, 15.0, 15.0, 0.80, 13.5, 1.74)),
          (4.1, c(8.2, 14.05, 14.05, 0.76, 13.0, 1.58)), (5.05, c(9.1, 13.25, 13.25, 0.72, 12.45, 1.42)),
          (5.2, c(9.3, 12.8, 12.8, 0.62, 12.1, 1.26))], 'cabine', 'toit', plan='cabine', reel=True)
    bittes(14.55, YI + 0.38, 3.8, ecart=0.26, r=0.06, h=0.2)
    barre((10.2, YI + 1.35, 5.15), (10.2, YI + 1.35, 5.45), 0.05, 'clair', 8)
    bloc(10.05, 10.35, YI + 1.2, YI + 1.5, 5.45, 5.65, 'clair', pas=(0, 0), densite=0.6)    # projecteur
    # Essuie-glaces.
    barre((14.0, YI + 0.3, 4.2), (13.45, YI + 0.55, 4.8), 0.014, 'noire')
    barre((13.62, YI + 1.25, 4.2), (13.1, YI + 1.0, 4.78), 0.014, 'noire')


def rouf():
    """Local technique le long du puits, toit en auvent sur la coursive."""
    d = 0.92
    loft([(PONT, rectangle(-14.2, 9.2, YI, YI + d)), (TOIT - 0.1, rectangle(-14.2, 9.2, YI, YI + d))], 'rouf',
         plan='rouf')
    bloc(-14.4, 9.35, YI - 0.03, YI + 1.42, TOIT - 0.1, TOIT, 'clair', 'toit', dessous='dessous')
    for x in (-10.2, -5.4, -0.6, 3.8):          # potelets de l'auvent
        barre((x, YI + 1.36, PONT), (x, YI + 1.36, TOIT - 0.1), 0.045, 'barre', 6)
    for x, l, h in ((-12.4, 1.2, 0.32), (-8.6, 0.8, 0.24), (-4.0, 1.4, 0.3), (0.4, 0.8, 0.24), (4.4, 1.0, 0.3)):
        bloc(x - l / 2, x + l / 2, YI + 0.25, YI + 0.95, TOIT, TOIT + h, 'coffre', densite=0.6, pas=(0, 0))
    for x in (-10.6, -2.2, 2.4, 6.3):
        barre((x, YI + 0.6, TOIT), (x, YI + 0.6, TOIT + 0.28), 0.13, 'gris', 12)
        barre((x, YI + 0.6, TOIT + 0.28), (x, YI + 0.6, TOIT + 0.36), 0.2, 'gris', 12)
    for x, z, l, h in ((-11.3, 3.5, 0.5, 0.7), (-5.0, 3.6, 0.8, 0.5), (-0.9, 3.4, 0.45, 0.8), (3.2, 3.5, 0.6, 0.6)):
        bloc(x, x + l, YI + d, YI + d + 0.2, z, z + h, 'coffre', densite=0.6, pas=(0, 0))
    bloc(-14.35, -13.0, YI + 0.1, YI + 1.4, TOIT, TOIT + 0.42, 'bleute', densite=0.6)
    # Chemins de câbles et passe-coques le long du mur du puits.
    for z, r in ((3.02, 0.05), (3.14, 0.03), (3.24, 0.03)):
        barre((-9.4, YI - 0.05, z), (8.9, YI - 0.05, z), r, 'barre', 6)


def levage(x, s):
    """Vérins, guides et chaîne porte-câbles de la plate-forme ; `s` : vers le milieu du navire."""
    for k, r in ((0.0, 0.13), (0.42, 0.1)):
        barre((x + s * k, YI - 0.2, PLATE_FORME), (x + s * k, YI - 0.2, 3.4), r, 'bleute', 14, pas=(1, 3))
        barre((x + s * k, YI - 0.2, 3.4), (x + s * k, YI - 0.2, 4.85), r * 0.62, 'chrome', 12)
        bloc(x + s * k - 0.18, x + s * k + 0.18, YI - 0.42, YI, 4.85, 5.0, 'gris', pas=(0, 0), densite=0.5,
             dessous='gris')
    # Guide : montant en caisson, console, tuyaux.
    bloc(x - s * 0.95 - 0.17, x - s * 0.95 + 0.17, YI - 0.5, YI - 0.12, PLATE_FORME, 3.55, 'gris', densite=0.8)
    bloc(x - s * 0.95 - 0.3, x - s * 0.95 + 0.3, YI - 0.55, YI, 3.55, 3.75, 'gris', densite=0.6, dessous='gris')
    for k in range(5):
        a = x - s * (0.32 + 0.09 * k)
        barre((a, YI - 0.06, PLATE_FORME), (a, YI - 0.06, 4.7 - 0.12 * k), 0.028, 'barre', 6)
    # Chaîne porte-câbles : boucle noire.
    t = np.linspace(0, 1, 11)
    X = x + s * (0.95 + 0.38 * np.where(t < 0.5, 0, 1) + 0 * t)
    Z = np.where(t < 0.5, 4.9 - 2 * t * 3.0, 1.9 + (2 * t - 1) * 2.4)
    Z[5] = 1.72; X[5] = x + s * 1.14
    e = np.array([(0.05, -0.03), (0.05, -0.16), (-0.05, -0.16), (-0.05, -0.03), (0.05, -0.03)])
    v = np.array([0, 0.13, 0.23, 0.36, 0.46])
    for brin in (slice(0, 6), slice(5, 11)):    # descente, puis remontée
        x_, z_ = X[brin], Z[brin]
        u = cumul(np.hypot(np.diff(x_), np.diff(z_)))
        nappe([[(a + ex, YI + ey, z) for ex, ey in e] for a, z in zip(x_, z_)], [[(w, k) for k in v] for w in u],
              plan_neuf('chaine'), 'chaine', np.stack([x_, 0 * x_ + YI - 0.095, z_], 1), (5, 1),
              q=[[(w, k, 0) for k in v] for w in u], densite=0.6)
    # Échelle.
    e = x - s * 1.55
    for k in (-0.2, 0.2):
        barre((e + k, YI - 0.1, PLATE_FORME), (e + k, YI - 0.1, TOIT + 0.6), 0.025, 'barre', 4)
    for z in np.arange(1.0, 5.3, 0.3):
        barre((e - 0.2, YI - 0.1, z), (e + 0.2, YI - 0.1, z), 0.018, 'barre')


# ---------------------------------------------------------------------------
# Entre les flotteurs.


def plate_forme():
    bloc(-12.9, 12.5, -YI + 0.05, YI - 0.05, -0.4, PLATE_FORME, 'chassis', 'pont', densite=1.0, plan='plate-forme',
         dessous='dessous')
    n = len(NAPPES)
    for x, s in ((12.2, 1), (-12.4, -1)):       # bajoyers des rampes, feux, élingues
        r = lambda d: rectangle(*sorted((x, x + s * d)), 3.62, 4.48)
        loft([(-0.45, r(1.05)), (1.2, r(0.78)), (1.95, r(0.55))], 'bajoyer', 'gris', dessous='dessous',
             plan='bajoyer' + str(s))
        loft([(1.5, rectangle(*sorted((x + s * 0.68, x + s * 0.8)), 4.0, 4.34)),
              (1.8, rectangle(*sorted((x + s * 0.6, x + s * 0.8)), 4.0, 4.34))], 'phare', 'noir', dessous='noir',
             pas=(0, 0))
        P = [(x + s * 0.4, 3.9, 2.0), (x + s * 0.75, 3.8, 1.5), (x + s * 1.0, 3.76, 0.6), (x + s * 1.06, 3.8, 0.1)]
        for a, b in zip(P, P[1:]):
            barre(a, b, 0.05, 'sangle', 8)
        barre((x + s * 0.35, 3.9, 1.95), (x + s * 0.35, 3.9, 2.15), 0.07, 'gris', 12)
    # Rampe avant relevée, penchée vers l'avant, en deux volets ; rampe arrière.
    e = np.array([2.0, 0.0, 3.9]) / np.hypot(2.0, 3.9)
    rampe((12.75, 0, -0.05), e, [(0.0, 0.008, 3.5), (1.95, 0.008, 3.5), (2.2, 0.008, 2.74), (4.3, 0.008, 2.74),
                                 (4.45, 0.12, 2.6)],
          0.2, 'rampe-av')
    for y in (0.5, 1.45, 2.35):                 # raidisseurs de la face avant
        p, k = np.array([12.75, y, -0.05]) + np.array([e[2], 0, -e[0]]) * 0.12, 0.05
        barre(p + e * 0.15, p + e * 1.0, k, 'metal', 4)
        barre(p + e * 3.1, p + e * 4.25, k, 'metal', 4)
    e = np.array([-0.75, 0.0, 3.0]) / np.hypot(0.75, 3.0)
    rampe((-12.95, 0, 0.1), e, [(0.0, 0.008, 3.45), (3.55, 0.008, 3.45), (3.65, 0.12, 3.35)], 0.2, 'rampe-ar')
    symetriser(n)
    # Portiques.
    for x in (12.0, -12.35):
        bloc(x, x + 0.5, -YI, YI, 4.5, 5.06, 'poutre', densite=1.0, dessous='dessous')
    for a in (-1.62, 0.06):
        bloc(12.5, 12.66, a, a + 1.56, 4.66, 4.84, 'lampe', pas=(0, 0), densite=0.8)
        bloc(12.5, 12.72, a - 0.02, a + 1.58, 4.84, 4.92, 'poutre', pas=(0, 0), densite=0.4)
    pavillon((-12.1, -2.9, 5.0), (-12.5, -2.9, 6.9), l=1.15)
    barre((-12.1, -2.9, 5.0), (-12.5, -2.9, 6.95), 0.03, 'clair', 6)


def tourelle():
    """Passerelle surélevée, sur le toit du flotteur tribord, en encorbellement sur le puits."""
    def c(xa, xf, xn, ye, yn, yi):
        return [(xa, ye), (xf, ye), (xn, ye + yn), (xn, yi - yn), (xf, yi), (xa, yi)]
    a, b = c(7.75, 9.85, 10.15, -5.95, 0.35, -4.5), c(7.5, 10.1, 10.6, -6.05, 0.42, -3.95)
    s = c(7.62, 9.95, 10.4, -5.93, 0.4, -4.07)
    loft([(5.05, a), (5.62, a), (5.8, b), (6.12, b), (6.62, s)], 'tourelle', dessous='bleute', plan='tourelle')
    loft([(6.62, c(7.4, 10.15, 10.7, -6.13, 0.44, -3.87)), (6.74, c(7.4, 10.15, 10.7, -6.13, 0.44, -3.87))], 'bleute',
         'toit',
         dessous='bleute')
    barre((8.0, -5.0, 6.74), (8.0, -5.0, 8.3), 0.045, 'clair', 8, r2=0.03)
    for z, y in ((7.5, 0.0), (8.3, 0.0)):
        barre((8.0, -5.0 + y, z), (8.0, -5.0 + y, z + 0.14), 0.075, 'noir', 12)
    barre((8.0, -5.35, 7.75), (8.0, -4.65, 7.75), 0.02, 'clair', 6)
    boule((8.5, -4.5, 6.98), 0.16, n=12)
    barre((8.5, -4.5, 6.74), (8.5, -4.5, 6.9), 0.06, 'pied', 8)
    barre((9.7, -5.6, 6.74), (9.7, -5.6, 6.98), 0.05, 'pied', 8)       # projecteur
    barre((9.6, -5.6, 7.05), (9.86, -5.6, 7.05), 0.13, 'clair', 12)
    # Radar de navigation et mitrailleuses.
    barre((9.9, 5.2, 5.2), (9.9, 5.2, 5.75), 0.11, 'clair', 12)
    bloc(9.7, 10.1, 5.0, 5.4, 5.75, 5.95, 'clair', pas=(0, 0), densite=0.8)
    bloc(9.82, 9.98, 4.25, 6.15, 5.98, 6.12, 'clair', pas=(0, 0), densite=0.8)
    mitrailleuse((11.4, 5.35, 5.2), 12, h=0.5); mitrailleuse((-9.6, -YE + 0.35, PONT), -78, h=1.35)
    for x, y, z, h in ((7.0, -5.3, TOIT, 3.2), (-13.6, 5.2, TOIT + 0.4, 2.8), (8.8, 5.6, 5.15, 2.4),
                       (-13.6, -5.2, TOIT + 0.4, 2.0)):
        barre((x, y, z), (x, y, z + 0.25), 0.035, 'noire', 6)
        barre((x, y, z + 0.2), (x, y, z + h), 0.014, 'noire', r2=0.006)
    bloc(9.0, 9.9, 4.68, 5.0, 5.2, 5.5, 'coffre', pas=(0, 0), densite=0.5)


# ---------------------------------------------------------------------------
# Peinture.

ALU = np.array((132, 135, 136)) / 255
BLEUTE = np.array((138, 151, 166)) / 255
CARENE = np.array((158, 40, 36)) / 255
SOL = np.array((54, 56, 59)) / 255


def alu(t, a, z, pan):
    """Tôles d'aluminium brut soudées : cordons clairs, nuances et brossage, suie."""
    p = np.stack([a + pan * 31.7, z, 0 * a + pan * 5.3], 1)
    t.eclat(0.09 * bruit(p * np.array((0.45, 0.9, 1)), 811) + 0.07 * bruit(p * np.array((0.7, 5.0, 1)), 812)
            + 0.05 * bruit(p * 3.5, 813) + 0.035 * bruit(p * 11.0, 814))
    i, j = np.floor(a / 1.25), np.floor(z / 1.2 + 0.4)
    h = np.sin(i * 91.7 + j * 47.3 + np.asarray(pan) * 13.1) * 43758.5453
    t.eclat((h - np.floor(h) - 0.5) * 0.10)
    t.trait((z / 1.2 + 0.4 - np.round(z / 1.2 + 0.4)) * 1.2, JOINT, l=0.007, force=0.3)
    t.trait((a / 1.25 - np.round(a / 1.25)) * 1.25, np.array((176, 178, 176)) / 255, l=0.012, force=0.4)
    t.trait((a / 1.25 - np.round(a / 1.25)) * 1.25 - 0.03, JOINT, l=0.008, force=0.25)
    k = np.clip(bruit(p * np.array((0.35, 0.8, 1)), 815) - 0.35, 0, 1)
    t.c += (np.array((104, 98, 90), np.float32) / 255 - t.c) * (k * 0.5)[:, None].astype(np.float32)


def suie(t, x, z, x0, z0, force=0.85):
    """Trace d'échappement autour d'une sortie de coque."""
    d = np.hypot((x - x0) * np.where(x < x0, 0.42, 1.1), (z - z0) * np.where(z > z0, 0.8, 1.2))
    k = np.exp(-(d / 0.85) ** 2) * (0.8 + 0.3 * bruit(np.stack([x * 3, z * 3, 0 * x], 1), 821))
    t.c += (NOIR.astype(np.float32) - t.c) * np.clip(k * force, 0, 0.9)[:, None].astype(np.float32)


def marques_tirant(t, x, z, x0, bas, haut):
    """Échelle de tirant d'eau : chiffres figurés par des tirets blancs."""
    d = np.abs((z - bas) / 0.2 - np.round((z - bas) / 0.2)) * 0.2 - 0.045
    d = np.maximum(d, np.maximum(np.abs(x - x0) - 0.05, np.maximum(bas - 0.05 - z, z - haut - 0.05)))
    t.pose(d, BLANC, 0.85)


def peindre_flanc(cote):
    def f(q, flou):
        x, y, z = q.T
        a = -x * cote                   # lu de gauche à droite, vu du large
        t = Toile(len(q), ALU, flou)
        alu(t, x, z, 0)
        vieillir(t, q, 831 + cote)
        t.trait(z - 1.34, JOINT, l=0.02, force=0.5)
        t.pose(z - ROUGE - 0.05, NOIR, 0.85)
        t.eclat(-0.25 * np.exp(-np.clip(z - ROUGE, 0, 9) / 0.35))
        for x0, z0 in ((0.8, 1.5), (-6.0, 1.45)):
            suie(t, x, z, x0, z0)
            t.pose(np.hypot(x - x0, z - z0) - 0.15, NOIR * 0.6)
        for x0, l in ((-2.2, 0.35), (2.9, 0.3), (-9.8, 0.3)):          # rejets d'eau : traînées de sel
            k = np.exp(-((x - x0) / 0.12) ** 2) * np.clip((1.7 - z) * 3, 0, 1)
            t.c += (np.array((206, 208, 204), np.float32) / 255 - t.c) * (k * 0.6)[:, None].astype(np.float32)
            t.pose(np.hypot(x - x0, z - 1.72) - 0.07, NOIR)
        a0 = -8.7 if cote == BABORD else 5.35
        for dx, dz in ((0.035, -0.035), (-0.035, 0.035)):
            ecrire(t, 'L9092', 0.68, a, z, a0 + dx, 1.5 + dz, BLANC * 0.95, force=0.55)
        ecrire(t, 'L9092', 0.68, a, z, a0, 1.5, NOIR)
        coulures(t, x, z, 837, 0.9, rouille=0.15)
        return t.c
    return f


def peindre_carene(q, flou):
    x, y, z = q.T
    t = Toile(len(q), CARENE, flou)
    t.eclat(0.09 * bruit(q * 0.35, 841) + 0.05 * bruit(q * np.array((0.6, 2.0, 5.0)), 842) + 0.03 * bruit(q * 7.0, 843))
    t.trait((x / 2.5 - np.round(x / 2.5)) * 2.5, l=0.01, force=0.35)
    t.eclat(-0.3 * np.clip(-(z - 0.12) * 3, 0, 1))                       # mouillé, puis algues
    k = np.clip(0.4 - z * 0.8 + 0.6 * bruit(q * np.array((0.9, 0.9, 2.2)), 845), 0, 1) * 0.45
    t.c += (np.array((78, 70, 52), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    k = np.clip(bruit(q * np.array((2.4, 2.4, 0.25)), 846) - 0.25, 0, 1) * np.clip((z + 0.2) * 1.2, 0, 1) * 0.5
    t.c += (np.array((196, 150, 138), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    for x0 in (14.2, 0.4, -13.4):
        marques_tirant(t, x, z, x0, -0.6, 0.8)
    return t.c


def peindre_puits(q, flou):
    x, y, z = q.T
    t = Toile(len(q), ALU * 0.94, flou)
    alu(t, x, z, 7)
    vieillir(t, q, 851)
    # Tôle nervurée au ras de la plate-forme, plinthe rouge de la carène dessous.
    t.trait((x / 0.625 - np.round(x / 0.625)) * 0.625, l=0.012, force=0.35, ou=(z < 2.3) * 1.0)
    d = z - ROUGE
    m = np.clip(0.5 - d / flou, 0, 1)[:, None].astype(np.float32)
    t.c += (peindre_carene(q, flou) * 0.8 - t.c) * m
    t.trait(d, NOIR, l=0.03)
    coulures(t, x, z, 853, rouille=0.15)
    return t.c


def peindre_tableau(q, flou):
    x, y, z = q.T
    t = Toile(len(q), ALU, flou)
    alu(t, y, z, 9)
    t.pose(z - ROUGE, CARENE * 0.92)
    t.trait(z - ROUGE - 0.03, NOIR, l=0.04)
    t.eclat(-0.3 * np.clip(-(z - 0.12) * 3, 0, 1))
    for y0 in (0.36, 0.98):
        t.pose(np.hypot(y - YI - y0, z + 0.42) - 0.34, METAL * 0.6)
    ouverture(t, boite(y, z, YI + 0.5, YI + 1.35, 1.5, 2.25, 0.12), 'porte', y, z)
    coulures(t, y * 2, z, 861, 1.2, rouille=0.15)
    return t.c


def peindre_etrave(q, flou):
    x, y, z = q.T
    t = Toile(len(q), ALU, flou)
    alu(t, y, z, 11)
    t.pose(z - ROUGE, CARENE)
    t.trait(z - ROUGE - 0.03, NOIR, l=0.04)
    t.eclat(-0.3 * np.clip(-(z - 0.12) * 3, 0, 1))
    return t.c


def grille_d_air(t, a, z, d):
    t.pose(d, ALU * 0.75)
    t.pose(np.where(np.sin(z * 2 * math.pi / 0.13) > 0, d + 0.05, 9.0), NOIR * 1.2)
    t.trait(d, JOINT, l=0.015)


def decor_rouf(t, a, z, pan):
    alu(t, a, z, pan)
    x = np.where(pan == 0, a - 14.2, 9.2 - a)
    mur = pan == 0                      # côté puits
    for x0, l, b, c in ((-7.8, 0.75, 3.5, 4.6), (-5.6, 1.1, 3.55, 4.55), (-4.3, 1.1, 3.55, 4.55), (1.9, 0.75, 3.5, 4.6),
                        (4.0, 1.4, 3.6, 4.5)):
        d = np.where(mur, boite(x, z, x0, x0 + l, b, c, 0.04), 9.0)
        if l < 1:
            grille_d_air(t, a, z, d)
        else:
            t.pose(d, ALU * 1.12, 0.7)
            t.trait(d, JOINT, l=0.015)
            t.trait(np.where(mur, x - x0 - l / 2, 9.0), JOINT, l=0.01, ou=(d < 0) * 1.0)
    # Fentes de ventilation au bas du mur.
    t.pose(np.where(mur, np.maximum(boite(z, 0 * z, 2.7, 2.92, -1, 1), 0.06 - np.abs((x / 0.7) % 1 - 0.5) * 0.7), 9.0),
           SOMBRE, 0.85)
    dehors = pan == 2                   # côté coursive
    for x0, l, b, c in ((-9.6, 0.9, 3.3, 4.5), (-3.9, 1.3, 3.5, 4.4), (1.2, 0.8, 3.3, 4.5), (5.3, 0.9, 3.4, 4.5)):
        grille_d_air(t, a, z, np.where(dehors, boite(x, z, x0, x0 + l, b, c, 0.04), 9.0))
    t.pose(np.where(dehors, z - 2.78, 9.0), SOL * 1.2, 0.8)


def peindre_pont(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), SOL, flou)
    t.eclat(0.10 * bruit(q * 0.5, 871) + 0.07 * bruit(q * 14.0, 872))
    t.trait((x / 2.5 - np.round(x / 2.5)) * 2.5, l=0.012, force=0.5)
    # Lignes de guidage, bandes jaunes et noires des bords, passages de roues usés.
    for y0 in (-2.0, -0.7, 0.7, 2.0):
        t.trait(y - y0, BLANC, l=0.04, force=0.75, ou=(np.abs(x) < 12.2) * 1.0)
    bord = np.maximum(3.55 - np.abs(y), np.abs(y) - 4.0)
    bout = np.maximum(11.7 - np.abs(x), np.maximum(np.abs(x) - 12.2, np.abs(y) - 4.0))
    for d in (np.maximum(bord, np.abs(x) - 12.2), bout):
        t.pose(d, JAUNE, 0.92)
        t.pose(np.maximum(d, np.abs(((x + y) / 0.7) % 1 - 0.5) * 0.5 - 0.125), NOIR, 0.95)
    # Points de saisine.
    i, j = (x / 1.25 - np.round(x / 1.25)) * 1.25, (y / 1.25 - np.round(y / 1.25)) * 1.25
    c = np.hypot(i, j)
    t.pose(np.where(np.abs(y) < 3.3, c - 0.09, 9.0), METAL * 0.55)
    t.pose(np.where(np.abs(y) < 3.3, c - 0.05, 9.0), NOIR)
    for y0 in (-1.35, 1.35):
        k = np.exp(-((np.abs(y - y0) - 0.95) / 0.28) ** 2) * np.clip(0.5 + bruit(q * np.array((0.3, 2.0, 1)), 873), 0,
                                                                     1)
        t.c += (np.array((104, 98, 90), np.float32) / 255 - t.c) * (0.5 * k)[:, None].astype(np.float32)
    k = np.clip(bruit(q * 0.8, 874) - 0.2, 0, 1) * 0.5                     # sable
    t.c += (np.array((150, 134, 104), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    return t.c


def dessus_de_rampe(t, y, w, haut):
    """Face de roulement : revêtement noir, lignes blanches, chevrons jaunes."""
    t.pose(0 * y - 1, SOL * 0.85)
    t.eclat(0.08 * bruit(np.stack([y * 12, w * 12, 0 * y], 1), 881))
    for y0 in (0.7, 1.4, 2.0, 2.6, 3.2):
        t.trait(y - y0, BLANC, l=0.03, force=0.8)
    for a, b in ((0.05, 0.55), (haut[1] - 0.32, haut[1])):
        d = np.maximum(a - y, y - b)
        t.pose(d, JAUNE, 0.95)
        t.pose(np.maximum(d, np.abs(((w + y) / 0.6) % 1 - 0.5) * 0.42 - 0.105), NOIR, 0.95)
    k = np.clip(bruit(np.stack([y * 0.9, w * 0.5, 0 * y], 1), 882), 0, 1) * 0.35
    t.c += (np.array((112, 104, 92), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)


def peindre_rampe_av(q, flou):
    y, w, s = q.T
    t = Toile(len(q), SOL * 0.8, flou)
    r = Toile(len(q), SOL * 0.8, flou)
    dessus_de_rampe(r, y, w, (4.4, 3.5))
    # Face avant : métal sombre rayé par le sable, percée de deux regards grillagés.
    p = np.stack([y, w, 0 * y], 1)
    t.c[:] = np.array((74, 78, 80), np.float32) / 255
    t.eclat(0.12 * bruit(p * np.array((5.0, 0.5, 1)), 885) + 0.10 * bruit(p * 1.2, 886) + 0.05 * bruit(p * 9.0, 887))
    k = np.clip(1.2 - w, 0, 1) * np.clip(0.4 + bruit(p * np.array((4.0, 0.8, 1)), 888), 0, 1) * 0.6
    t.c += (np.array((138, 138, 134), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    for w0 in (0.12, 0.95, 3.2, 4.3):
        i = (y / 0.36 - np.round(y / 0.36)) * 0.36
        t.pose(np.hypot(i, w - w0) - 0.05, NOIR * 0.6)
    t.trait((y / 0.72 - np.round(y / 0.72)) * 0.72, METAL * 0.75, l=0.012, force=0.4)
    for toile in (t, r):
        for y0 in (0.85, 1.95):
            d = boite(y, w, y0 - 0.36, y0 + 0.36, 1.75, 2.85, 0.24)
            toile.pose(d - 0.05, METAL * 0.7)
            toile.pose(d, NOIR * 0.7)
            g = np.minimum(np.abs((y / 0.15) % 1 - 0.5) * 0.15, np.abs((w / 0.15) % 1 - 0.5) * 0.15) - 0.018
            toile.pose(np.maximum(d, g), METAL)
    t.c[s < 0] = r.c[s < 0]
    return t.c


def peindre_rampe_ar(q, flou):
    y, w, s = q.T
    t = Toile(len(q), SOL, flou)
    dessus_de_rampe(t, y, w, (3.6, 3.45))
    return t.c


def decor_bajoyer(t, a, z, pan):
    t.pose(np.maximum(boite(a, z, 0.12, 0.74, -0.2, 1.05, 0.05), np.where(np.isin(pan, (1, 3)), -9.0, 9.0)),
           BLEUTE * 0.85, 0.7)
    t.eclat(-0.12 * np.clip(-(z - 0.2) * 2, 0, 1))


def decor_poutre(t, a, z, pan):
    t.trait(np.where(pan % 2 == 1, np.abs(z - 4.78) - 0.22, 9.0), JOINT, l=0.02)
    i = (a / 1.8 - np.round(a / 1.8)) * 1.8
    long = pan % 2 == 1
    t.trait(np.where(long, i, 9.0), l=0.012)
    t.trait(np.where(long & (np.abs(a - 4.5) > 2.5), np.hypot(i - 0.7, z - 4.78) - 0.1, 9.0), JOINT, l=0.02, force=0.8)
    ecrire(t, '100T', 0.2, a, z, 7.2, 4.68, JAUNE, ou=(pan == 1) * 1.0, flou=0.006)


def decor_tourelle(t, a, z, pan):
    # Insigne de flanc : disque jaune, navire stylisé.
    d = np.where(pan == 0, np.hypot(a - 1.0, z - 5.42), 9.0)
    t.pose(d - 0.27, NOIR)
    t.pose(d - 0.25, JAUNE)
    t.pose(np.where(pan == 0, poly(a, z, [(0.86, 5.36), (1.14, 5.36), (1.18, 5.44), (1.04, 5.44), (1.0, 5.56),
                                          (0.96, 5.44),
                                          (0.82, 5.44)]), 9.0), NOIR)


def peindre_cabine(q, flou):
    f = murs(901, [('vitre', 1, 0.08, 0.68, 4.2, 4.95), ('vitre', 2, 0.12, 1.12, 4.2, 4.95),
                   ('vitre', 3, 0.15, 1.15, 4.25, 4.9),
                   ('vitre', 3, 1.3, 2.1, 4.3, 4.88)], base=ALU, toles_=9.0, rouille=0.15, decor=alu, force=0.7)
    return f(q, flou)


def peindre_toit(q, flou):
    x, y, z = q.T
    t = Toile(len(q), np.array((168, 171, 170)) / 255, flou)
    t.eclat(0.07 * bruit(q * 0.5, 911) + 0.05 * bruit(q * 6.0, 912))
    t.trait((x / 2.5 - np.round(x / 2.5)) * 2.5, l=0.012, force=0.4)
    m = np.abs(np.abs(y) - YI - 0.6) - 0.5                                 # chemin antidérapant
    t.pose(np.where(np.abs(x) < 14, m, 9.0), SOL * 1.7, 0.55)
    return t.c


def peindre_chaine(q, flou):
    w, d, _ = q.T
    t = Toile(len(q), NOIR * 1.2, flou)
    t.trait((w / 0.12 - np.round(w / 0.12)) * 0.12, METAL * 0.45, l=0.012, force=0.8)
    return t.c


PEINTRES = pieces_communes(701) | {
    'flanc-b': peindre_flanc(BABORD), 'flanc-t': peindre_flanc(TRIBORD),
    'carene': peindre_carene, 'puits': peindre_puits,
    'tableau': peindre_tableau, 'etrave': peindre_etrave, 'coursive': gris(SOL * 1.25, 921, 1.4),
    'pavois': murs(923, base=ALU, toles_=9.0, rouille=0.15, decor=alu), 'cabine': peindre_cabine,
    'rouf': murs(931, portes=[(2, [(1.6, PONT), (6.9, PONT), (11.9, PONT), (18.6, PONT)]), (3, [(0.05, PONT)])],
                 base=ALU, toles_=9.0, rouille=0.15, decor=decor_rouf),
    'toit': peindre_toit, 'coffre': gris(ALU * 0.82, 933, 1.4), 'bleute': gris(BLEUTE,
        935), 'metal': gris(METAL * 0.45, 937, 1.5),
    'chrome': gris(np.array((186, 190, 192)) / 255, 939, 0.6), 'chaine': peindre_chaine,
    'dessous': gris(GRIS * 0.55, 943, 1.8), 'chassis': murs(941, base=GRIS * 0.72, toles_=9.0), 'pont': peindre_pont,
    'bajoyer': murs(943, base=GRIS * 0.8, toles_=9.0, decor=decor_bajoyer, force=1.4),
    'phare': gris(np.array((226, 228, 214)) / 255, 945, 0.5), 'lampe': gris(np.array((236, 236, 224)) / 255, 947, 0.3),
    'sangle': gris(np.array((186, 132, 40)) / 255, 949,
                   1.6), 'rampe-av': peindre_rampe_av, 'rampe-ar': peindre_rampe_ar,
    'poutre': murs(951, base=BLEUTE, toles_=9.0, decor=decor_poutre, force=0.7),
    'tourelle': murs(961, vitres=[((0, 1, 2, 3, 4, 5), 5.98, 6.5, 0.8)], portes=[], base=BLEUTE, toles_=9.0,
                     decor=decor_tourelle, force=0.6),
}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    flotteur(); cabine(); rouf(); levage(10.9, -1); levage(-10.9, 1)
    symetriser(0)
    cte = lambda v: lambda x: v
    for c, n in ((BABORD, 'flanc-b'), (TRIBORD, 'flanc-t')):
        bandes([(rouge_d, cte(ROUGE)), (bord_d, genou_z), (bord_d, cte(PONT))], n, n, (0, 1, 0), c=c)
    plate_forme(); tourelle()
    modele('eda-r', NAVIRE, (1.0, 0.0, 0.0), PEINTRES, SORTIE, ombre=2.0)


main()

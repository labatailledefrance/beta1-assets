# Matériel ferroviaire (E-01) -> modeles/vehicules/<nom>.p24v, format de militaires.py : locomotive électrique de
# fret, wagons plat, porte-conteneurs et citerne, voiture motrice d'une rame électrique.
#
# Modélisé par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers, sans marque : gabarits courants du réseau
# français, voie de 1,435 m ; cotes de détail approchées. Construction et peinture : nappes.py, engins.py.
# Repère : mètres, +X avant, +Y gauche, +Z haut, dessus du rail à z = 0.
#
# blender -b --factory-startup -P blender/trains.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue.)
import sys, os

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nappes
from engins import *

GRIS_CAISSE = np.array((178, 182, 182)) / 255
VERT_FRET = np.array((52, 122, 78)) / 255
BLEU_RAME = np.array((28, 74, 132)) / 255
CYAN_RAME = np.array((52, 148, 178)) / 255
ROUGE_OXYDE = np.array((112, 58, 44)) / 255
BALLAST = np.array((104, 84, 66)) / 255                 # poussière de voie

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]


# ---------------------------------------------------------------------------
# Roulement, choc et traction.


def essieu(x, r, boite_y=1.02):
    """Essieu monté : deux roues à boudin, l'axe et ses boîtes."""
    for c in (1, -1):
        tourne((x, c * 0.75, r), (0, c, 0), [(-0.072, 0.09), (-0.072, r + 0.030), (-0.044, r + 0.030), (-0.034, r), (0.064, r - 0.006), (0.064, r - 0.075), (0.020, r - 0.095), (0.000, r * 0.45),
                                            (0.055, 0.15), (0.085, 0.13), (0.085, 0.0)], 'roue-fer', 28, f'roue-{r:.2f}', (2, 4), peint=True)
        barre((x, c * 0.80, r), (x, c * boite_y, r), 0.075, 'bogie', 10, (0, 0))
    barre((x, -0.70, r), (x, 0.70, r), 0.085, 'bogie', 10, (0, 0))


def ressort(x, y, z0, z1, r=0.09, n=5):
    P = [(0, 0.0)]
    h = (z1 - z0) / n
    for k in range(n):
        P += [(h * (k + 0.08), r * 0.80), (h * (k + 0.5), r), (h * (k + 0.92), r * 0.80)]
    tourne((x, y, z0), (0, 0, 1), P + [(z1 - z0, 0.0)], 'ressort', 10, f'ressort-{r:.2f}', (0, 0))


def bogie_wagon(x):
    """Bogie de wagon à deux essieux, longerons en col de cygne, ressorts en hélice."""
    r, e = 0.46, 0.90
    for d in (e, -e):
        essieu(x + d, r)
    for c in (1, -1):
        y = sorted((c * 0.96, c * 1.06))
        tole([(x - 1.32, 0.50), (x - 1.20, 0.72), (x - 0.62, 0.74), (x - 0.42, 0.62), (x + 0.42, 0.62), (x + 0.62, 0.74), (x + 1.20, 0.72), (x + 1.32, 0.50), (x + 1.14, 0.60), (x + 0.66, 0.60), (x + 0.46, 0.34),
              (x - 0.46, 0.34), (x - 0.66, 0.60), (x - 1.14, 0.60)], *y, 'bogie', 'longeron-y25')
        for d in (e, -e):
            caisson(x + d - 0.14, x + d + 0.14, *sorted((c * 0.95, c * 1.13)), r - 0.14, r + 0.14, 'bogie', plan='boite-essieu')
            tourne((x + d, c * 1.13, r), (0, c, 0), [(0, 0.0), (0, 0.115), (0.03, 0.105), (0.03, 0.0)], 'bogie', 14, 'couvercle-boite')
            for k in (-0.25, 0.25):
                ressort(x + d + k, c * 1.04, 0.40, 0.66, 0.075, 4)
                caisson(x + d + k - 0.09, x + d + k + 0.09, *sorted((c * 0.95, c * 1.12)), 0.36, 0.40, 'bogie', plan='semelle-ressort', pas=(0, 0))
        for d in (e - 0.52, -e + 0.52, e + 0.50, -e - 0.50):     # semelles de frein
            caisson(x + d - 0.04, x + d + 0.04, *sorted((c * 0.70, c * 0.80)), 0.34, 0.60, 'noir', plan='semelle-frein', pas=(0, 0))
    caisson(x - 0.24, x + 0.24, -0.98, 0.98, 0.52, 0.76, 'bogie', plan='traverse-bogie')
    for d in (1.26, -1.26):
        caisson(x + d - 0.05, x + d + 0.05, -0.98, 0.98, 0.54, 0.66, 'bogie', plan='traverse-bout')
    tourne((x, 0, 0.76), (0, 0, 1), [(0, 0.0), (0, 0.24), (0.10, 0.20), (0.10, 0.0)], 'bogie', 16, 'crapaudine')


def bogie_moteur(x, r=0.575, e=1.30, s=1, haut=1.02):
    """Bogie moteur : châssis fermé, moteurs, suspension secondaire, amortisseurs, sablières."""
    for d in (e, -e):
        essieu(x + d, r, 1.06)
        caisson(x + d * 0.42 - 0.40, x + d * 0.42 + 0.40, -0.62, 0.62, r - 0.26, r + 0.30, 'bogie', plan='moteur-bogie')
    a = e + 0.62
    for c in (1, -1):
        y = sorted((c * 0.99, c * 1.11))
        tole(arrondir([(x - a, r + 0.02), (x - a + 0.10, r + 0.26), (x - e, r + 0.34), (x - e * 0.55, r + 0.26), (x - e * 0.35, r + 0.12), (x + e * 0.35, r + 0.12), (x + e * 0.55, r + 0.26), (x + e, r + 0.34), (x + a - 0.10, r + 0.26),
                       (x + a, r + 0.02)], 24).tolist() + [(x + a - 0.18, r + 0.06), (x + e * 0.62, r + 0.04), (x + e * 0.40, r - 0.14), (x - e * 0.40, r - 0.14), (x - e * 0.62, r + 0.04), (x - a + 0.18, r + 0.06)],
             *y, 'bogie', 'longeron-moteur')
        for d in (e, -e):
            caisson(x + d - 0.17, x + d + 0.17, *sorted((c * 1.02, c * 1.20)), r - 0.17, r + 0.17, 'bogie', plan='boite-essieu')
            tourne((x + d, c * 1.20, r), (0, c, 0), [(0, 0.0), (0, 0.14), (0.05, 0.13), (0.06, 0.0)], 'bogie', 16, 'couvercle-boite')
            for k in (-0.30, 0.30):
                ressort(x + d + k, c * 1.07, r - 0.10, r + 0.24, 0.085, 4)
            tuyau([(x + d + math.copysign(0.56, d), c * 0.86, r + 0.2), (x + d + math.copysign(0.60, d), c * 0.80, r - 0.2), (x + d + math.copysign(0.52, d), c * 0.76, 0.08)], 0.028, 'noir', 6, plan='sabliere')
        for k in (-0.26, 0.26):
            ressort(x + k, c * 1.04, r + 0.12, haut, 0.12, 5)
        poutre((x - 0.62, c * 1.20, r + 0.30), (x + 0.75, c * 1.24, r + 0.42), 0.07, 0.07, 'noir', plan='amortisseur')
        tole([(x - 0.20, r + 0.12), (x + 0.20, r + 0.12), (x + 0.12, haut + 0.02), (x - 0.12, haut + 0.02)], *sorted((c * 1.12, c * 1.15)), 'bogie', 'console-bogie')
    caisson(x - 0.36, x + 0.36, -1.0, 1.0, r - 0.10, r + 0.18, 'bogie', plan='traverse-bogie')


def choc(x, s, z=1.055):
    """Tampons, crochet, tendeur et demi-accouplements d'une extrémité (`s` : +1 à l'avant)."""
    for c in (1, -1):
        o = (x, c * 0.875, z)
        caisson(*sorted((x - s * 0.02, x + s * 0.03)), c * 0.875 - 0.17, c * 0.875 + 0.17, z - 0.17, z + 0.17, 'noir', plan='semelle-tampon', pas=(0, 0))
        tourne(o, (s, 0, 0), [(0, 0.0), (0, 0.125), (0.28, 0.115), (0.28, 0.085), (0.48, 0.085), (0.49, 0.215), (0.515, 0.225), (0.535, 0.20), (0.545, 0.0)], 'noir', 18, 'tampon', (1, 3))
    tole([(x, z - 0.06), (x + s * 0.20, z - 0.05), (x + s * 0.32, z + 0.02), (x + s * 0.30, z + 0.11), (x + s * 0.22, z + 0.06), (x + s * 0.12, z + 0.06), (x, z + 0.06)], -0.030, 0.030, 'acier-nu', 'crochet-traction')
    tuyau([(x + s * 0.16, -0.05, z - 0.01), (x + s * 0.20, -0.07, z - 0.16), (x + s * 0.20, -0.06, z - 0.32), (x + s * 0.20, 0.0, z - 0.40), (x + s * 0.20, 0.06, z - 0.32), (x + s * 0.20, 0.07, z - 0.16), (x + s * 0.16, 0.05, z - 0.01)],
          0.020, 'acier-nu', 7, plan='tendeur')
    barre((x + s * 0.20, 0, z - 0.34), (x + s * 0.20, 0, z - 0.12), 0.026, 'acier-nu', 8, (0, 0))
    for c in (1, -1):
        for y, l in ((0.30, 0.34), (0.42, 0.30)):
            tuyau([(x + s * 0.02, c * y, z - 0.10), (x + s * 0.12, c * y, z - 0.12), (x + s * 0.18, c * y, z - 0.24), (x + s * 0.13, c * (y - 0.02), z - l - 0.10), (x + s * 0.05, c * (y - 0.06), z - l - 0.06)], 0.022, 'plastique', 7, plan='boyau-frein')
            barre((x + s * 0.01, c * y, z - 0.10), (x + s * 0.07, c * y, z - 0.105), 0.030, 'feu-rouge' if y > 0.35 else 'noir', 8, (0, 0))


def pantographe(x, y0=0.0, s=1, z=3.98):
    """Pantographe unijambiste replié sur ses isolateurs."""
    for a in (-0.85, 0.85):
        for c in (0.55, -0.55):
            tourne((x + a, c, z - 0.12), (0, 0, 1), [(0, 0.0), (0, 0.07)] + [(0.04 + 0.05 * k + d, r_) for k in range(4) for d, r_ in ((0, 0.055), (0.02, 0.095), (0.03, 0.055))] + [(0.25, 0.05), (0.25, 0.0)], 'isolateur', 12, 'isolateur', (0, 0))
    q = z + 0.15
    for c in (0.55, -0.55):
        poutre((x - 1.0, c, q), (x + 1.0, c, q), 0.05, 0.06, 'panto', plan='cadre-panto')
    for a in (-0.85, 0.0, 0.85):
        poutre((x + a, -0.58, q), (x + a, 0.58, q), 0.05, 0.05, 'panto', plan='cadre-panto-t')
    barre((x + s * 0.80, 0, q + 0.06), (x - s * 1.05, 0, q + 0.20), 0.045, 'panto', 10, (1, 2))
    tuyau([(x + s * 0.70, 0.10, q + 0.04), (x - s * 1.02, 0.10, q + 0.12)], 0.016, 'panto', 6, plan='bielle-panto')
    for c in (0.28, -0.28):
        barre((x - s * 1.05, c * 0.6, q + 0.20), (x + s * 0.55, c, q + 0.28), 0.022, 'panto', 8, (0, 0))
    barre((x - s * 1.05, -0.30, q + 0.20), (x - s * 1.05, 0.30, q + 0.20), 0.035, 'panto', 8, (0, 0))
    for d in (0.42, 0.72):                              # archet, ses bandes et ses cornes
        tuyau([(x + s * d, -0.80, q + 0.18), (x + s * d, -0.70, q + 0.27), (x + s * d, -0.55, q + 0.31), (x + s * d, 0.55, q + 0.31), (x + s * d, 0.70, q + 0.27), (x + s * d, 0.80, q + 0.18)], 0.020, 'carbone', 7, plan='archet')
    for c in (0.50, -0.50):
        poutre((x + s * 0.38, c, q + 0.29), (x + s * 0.76, c, q + 0.29), 0.03, 0.03, 'panto', plan='palonnier')


# ---------------------------------------------------------------------------
# Caisse à section constante et ses bouts.


def fuselage(xs, demi, sorte, plan, bouts, nez, rond_=(0.10, 6.0), recul=0):
    """Caisse symétrique : `demi` = demi-section [(y, z)], du bas au faîte. `bouts` : côtés fermés (+1, -1) ; `nez(z)` :
    abscisse de la face avant ; `rond_` : (retrait du bord, puissance de l'arrondi) ; `recul` : anneaux qui suivent ce bord."""
    D = np.array(demi, float)
    v = cumul(np.linalg.norm(np.diff(D, axis=0), axis=1))
    A = np.array([[(x, y, z) for y, z in D] for x in xs])
    bord = np.array([nez(z) - rond_[0] for z in D[:, 1]])
    for s in bouts:                                     # les derniers anneaux suivent peu à peu le bord de la face
        i, d = (-1, -1) if s > 0 else (0, 1)
        for k in range(recul + 1):
            A[i + d * k, :, 0] = s * bord + (A[i + d * (recul + 1), :, 0] - s * bord) * (k / (recul + 1))
    zc = (D[:, 1].min() + D[:, 1].max()) / 2
    nappe(A, np.stack([A[..., 0], np.broadcast_to(v, A.shape[:2])], 2), plan, sorte, np.array([(x, 0, zc) for x in A[..., 0].mean(1)]), (1, 2), miroir=True)
    t = np.linspace(0, 1, 8)
    for s in bouts:
        P = np.array([[(s * (nez(z) - rond_[0] * a ** rond_[1]), y * a, z) for a in t] for y, z in D])
        nappe(P, np.stack([P[..., 1], np.broadcast_to(v[:, None], P.shape[:2])], 2), plan + '-face', 'face-' + sorte, (s, 0, 0), (2, 1), miroir=True)


def droite(x, y):
    """Interpolation linéaire par morceaux, comme fonction."""
    return lambda z: float(np.interp(z, x, y))


SECTION_LOCO = [(0.0, 0.98), (1.34, 0.98), (1.42, 1.06), (1.43, 1.30), (1.43, 2.10), (1.43, 2.86), (1.40, 3.24), (1.32, 3.52), (1.14, 3.74), (0.86, 3.86), (0.45, 3.93), (0.0, 3.95)]
NEZ_LOCO = droite([0.98, 1.25, 2.28, 3.42, 3.95], [9.24, 9.30, 9.30, 8.82, 8.40])


def locomotive():
    fuselage([-8.7, -8.2, -5, -2, 2, 5, 8.2, 8.7], SECTION_LOCO, 'loco', 'loco', (1, -1), NEZ_LOCO, (0.13, 5.0))
    for x in (5.2, -5.2):
        bogie_moteur(x)
    # Transformateur et coffres sous caisse, chasse-obstacles.
    carene([(0.34, (-2.55, 2.55, -1.18, 1.18)), (0.98, (-2.65, 2.65, -1.28, 1.28))], 0.06, 0.02, 'coffre', 'transformateur')
    for s in (1, -1):
        for a in (-1.9, -0.65, 0.65, 1.9):
            plaque(face((a, s * 1.245, 0.66), (-s, 0, 0), (0, 0, 1)), cadre(-0.52, 0.52, -0.22, 0.22, 0.02), 0.012, 'coffre', plan='porte-sous-caisse', pas=(0, 0))
        choc(s * 9.28, s)
        tole([(s * 9.10, 0.98), (s * 9.36, 0.98), (s * 9.44, 0.34), (s * 9.34, 0.22), (s * 9.18, 0.34)], -1.18, 1.18, 'noir', 'chasse-pierres')
        # Face : glaces, essuie-glaces, feux, mains courantes, marche.
        f = face((s * 9.30, 0, 2.28), (0, s, 0), (-s * 0.48, 0, 1.14))
        for c in (1, -1):
            vitre(f, [(min(c * 0.05, c * 1.14), 0.09), (max(c * 0.05, c * 1.14), 0.09), (max(c * 0.05, c * 1.08), 0.96), (min(c * 0.05, c * 1.08), 0.96)])
            barre(f((c * 0.62, 0.04, 0.05)), f((c * 0.34, 0.62, 0.05)), 0.010, 'noir', 5, (0, 0))
            barre(f((c * 0.24, 0.40, 0.055)), f((c * 0.44, 0.84, 0.055)), 0.009, 'noir', 5, (0, 0))
            g = face((s * 9.302, c * 0.98, 1.55), (0, s, 0), (0, 0, 1))
            plaque(g, cadre(-0.24, 0.24, -0.11, 0.11, 0.03), 0.030, 'noir', plan='optique-loco', pas=(0, 0))
            for u, w in ((0.11, 'feu-blanc'), (-0.11, 'feu-rouge')):
                plaque(lambda p, u=u: g(np.asarray(p, float) + (u * c * s, 0, 0.030)), rond(0.085, 14), 0.010, 'plastique', w, plan='glace-' + w, local=0, c=0.003)
            tuyau([(s * 9.31, c * 0.60, 2.16), (s * 9.38, c * 0.60, 2.16), (s * 9.38, c * 1.16, 2.16), (s * 9.31, c * 1.16, 2.16)], 0.014, 'noir', 6, plan='main-face')
            caisson(*sorted((s * 9.28, s * 9.48)), c * 0.86 - 0.20, c * 0.86 + 0.20, 1.27, 1.30, 'caillebotis', plan='marche-face', pas=(0, 0))
        h = face((s * 8.66, 0, 3.60), (0, s, 0), (-s * 0.42, 0, 0.53))
        plaque(h, cadre(-0.17, 0.17, -0.08, 0.10, 0.03), 0.05, 'noir', 'feu-blanc', plan='feu-haut', local=0, creux=(0.02, 0.008))
        plaque(face((s * 9.301, 0, 1.72), (0, s, 0), (0, 0, 1)), cadre(-0.27, 0.27, -0.10, 0.10, 0.01), 0.008, 'plastique', 'numero-loco', plan='numero-loco', local=0, c=0.002)
        for c in (1, -1):
            # Porte de cabine, sa glace, marchepieds, mains courantes ; baie latérale.
            d = face((s * 7.62, c * 1.432, 1.10), (-c, 0, 0), (0, 0, 1))
            plaque(d, cadre(-0.33, 0.33, 0.06, 2.00, 0.05), 0.012, 'noir', 'porte-loco', plan='porte-loco', pas=(0, 0), c=0.004)
            vitre(lambda p, d=d: d(np.asarray(p, float) + (0, 0, 0.012)), cadre(-0.22, 0.22, 1.10, 1.80, 0.05))
            anse(d((-0.20, 0.86, 0.012)), d((-0.05, 0.86, 0.012)), 0.05, (0, c, 0), 0.010, 'noir')
            for u in (-0.42, 0.42):
                anse(d((u, 0.10, 0.0)), d((u, 1.30, 0.0)), 0.06, (0, c, 0), 0.014, 'galva')
            for z in (0.36, 0.62, 0.86):
                caisson(s * 7.62 - 0.24, s * 7.62 + 0.24, *sorted((c * 1.14, c * 1.40)), z - 0.015, z + 0.015, 'caillebotis', plan='marche-loco', pas=(0, 0))
            for u in (-0.25, 0.25):
                barre((s * 7.62 + u, c * 1.36, 0.36), (s * 7.62 + u, c * 1.36, 1.0), 0.014, 'noir', 6, (0, 0))
            b = face((s * 8.36, c * 1.432, 2.30), (-c, 0, 0), (0, 0, 1))
            k = -c * s
            C = [(-k * 0.26, 0.08), (k * 0.36, 0.08), (k * 0.22, 0.72), (-k * 0.26, 0.72)]
            vitre(b, C if k > 0 else C[::-1])
            retroviseur((s * 8.76, c * 1.40, 2.86), c, 0.34, 0.12, ((0.0, 0.14, 0.0),))
            for a in np.linspace(-5.7, 5.7, 9) if s > 0 else ():        # grilles d'aération
                e = face((a, c * 1.418, 3.05), (-c, 0, 0), (0, -c * 0.075, 0.38))
                persiennes(e, -0.55, 0.55, -0.20, 0.22, 7, 'noir', e=0.024, plan='grille-loco')
    # Toiture : pantographes, disjoncteur, barres, climatiseurs, avertisseurs.
    pantographe(5.6, s=1); pantographe(-5.6, s=-1)
    for a, l in ((0.0, 1.5), (2.75, 0.75), (-2.75, 0.75)):
        carene([(3.86, (a - l, a + l, -0.78, 0.78)), (4.10, (a - l + 0.05, a + l - 0.05, -0.72, 0.72))], 0.08, 0.06, 'toit-loco', 'capot-toit')
    for a in (-2.75, -1.0, 0.0, 1.0, 2.75):
        tourne((a, 0, 4.10), (0, 0, 1), [(0, 0.0), (0, 0.36), (0.03, 0.36), (0.03, 0.31), (0.012, 0.30), (0.012, 0.0)], 'noir', 20, 'ventilateur', (0, 0))
    for y in (-0.92, 0.92):
        for a in np.linspace(-4.2, 4.2, 5):
            tourne((a, y, 3.80), (0, 0, 1), [(0, 0.0), (0, 0.05)] + [(0.03 + 0.045 * k + d, r_) for k in range(4) for d, r_ in ((0, 0.04), (0.018, 0.075), (0.027, 0.04))] + [(0.22, 0.035), (0.22, 0.0)], 'isolateur', 10, 'isolateur-barre', (0, 0))
        barre((-4.5, y, 4.03), (4.5, y, 4.03), 0.018, 'cuivre', 7, (1, 2))
    for s in (1, -1):
        carene([(3.84, (s * 7.9 - 0.45, s * 7.9 + 0.45, -0.55, 0.55)), (4.04, (s * 7.9 - 0.42, s * 7.9 + 0.42, -0.50, 0.50))], 0.06, 0.05, 'toit-loco', 'clim-cabine')
        for y in (-0.14, 0.14):
            tourne((s * 8.44, y, 3.93), (s, 0, 0), [(-0.30, 0.0), (-0.30, 0.035), (-0.05, 0.030), (0.06, 0.075), (0.065, 0.065), (0.0, 0.0)], 'galva', 12, 'avertisseur')
        antenne((s * 7.1, 0.0, 3.92), 0.35)


def peindre_loco(face_):
    """Livrée d'un engin de fret sans marque : gris clair, bandeau et faces verts, bas de caisse sombre."""
    def f(q, flou):
        x, y, z = q.T
        t = Toile(len(q), GRIS_CAISSE, flou)
        a = np.abs(x)
        if face_:
            t.pose(z - 2.30, VERT_FRET)
            t.pose(np.abs(z - 2.32) - 0.03, BLANC_FR)
            t.pose(np.maximum(2.36 - z, z - 3.44), NOIR)
            t.pose(z - 1.24, SOMBRE)
        else:
            t.pose(3.62 - z, SOMBRE * 1.7)
            t.pose(np.maximum(z - 2.42, 8.55 - a - (z - 1.2) * 0.45), VERT_FRET)
            t.pose(np.maximum(np.abs(z - 2.52) - 0.05, a - 8.62), VERT_FRET)
            t.pose(np.maximum(np.maximum(2.36 - z, z - 3.30), 8.02 - a), NOIR)
            t.pose(z - 1.22, SOMBRE)
            t.trait(np.where(z < 3.6, np.abs((x + 0.7125 * 8) % 1.425 - 0.7125), 9.0), NOIR, 0.006, 0.35)
            t.trait(z - 2.80, NOIR, 0.005, 0.35)
        usure(t, q, 'neuve', 8101, 1.25)
        coulures(t, x + y, z, 8103, 0.7)
        k = np.clip((1.9 - z) / 1.0, 0, 1) ** 1.4 * (0.35 + 0.5 * bruit(q * (0.8, 2, 3), 8104))
        t.c += (BALLAST.astype(np.float32) - t.c) * np.clip(k, 0, 0.6)[:, None].astype(np.float32)
        return t.c
    return f


# ---------------------------------------------------------------------------
# Wagons.


def chassis_wagon(L, y=1.30, z=1.18, ventre=True):
    """Longerons en ventre de poisson, traverses, tampons, frein à main, réservoir et timonerie."""
    a = L / 2
    for c in (1, -1):
        C = [(-a, z), (-a, z - 0.26), (-a + 4.6, z - 0.26), (-a + 6.2, z - 0.62), (a - 6.2, z - 0.62), (a - 4.6, z - 0.26), (a, z - 0.26), (a, z)] if ventre else [(-a, z), (-a, z - 0.26), (a, z - 0.26), (a, z)]
        C = [C[0], *C[1:-1], C[-1]]
        for u, e in ((y, 0.012), (0.42, 0.012)):
            P = np.array([[(x_, c * u, z_) for x_, z_ in ((b, z), (b, float(np.interp(b, [p[0] for p in C[1:-1]], [p[1] for p in C[1:-1]]))))] for b in np.linspace(-a, a, 27)])
            for k in (1, -1):
                nappe(P + (0, k * c * e, 0), np.stack(np.broadcast_arrays(P[..., 0], P[..., 2]), 2), f'longeron-{u}', 'chassis-wagon', (0, k * c, 0), (2, 1))
            barre_ = [(b, float(np.interp(b, [p[0] for p in C[1:-1]], [p[1] for p in C[1:-1]]))) for b in np.linspace(-a, a, 13)]
            for (b0, z0), (b1, z1) in zip(barre_[:-1], barre_[1:]):
                poutre((b0, c * u, z0), (b1, c * u, z1), 0.16, 0.02, 'chassis-wagon', plan=f'semelle-longeron-{abs(z1 - z0):.2f}', pas=(1, 1))
        for b in np.linspace(-a + 1.2, a - 1.2, 12):    # raidisseurs, crochets d'arrimage
            zb = float(np.interp(b, [p[0] for p in C[1:-1]], [p[1] for p in C[1:-1]]))
            caisson(b - 0.012, b + 0.012, *sorted((c * y, c * (y + 0.07))), zb, z, 'chassis-wagon', plan=f'raidisseur-wagon-{z - zb:.2f}', pas=(0, 0))
    for b in np.linspace(-a + 0.06, a - 0.06, 11):
        caisson(b - 0.05, b + 0.05, -y, y, z - 0.22, z - 0.02, 'chassis-wagon', plan='traverse-wagon', pas=(1, 1))
    for s in (1, -1):
        caisson(*sorted((s * a, s * (a - 0.10))), -1.35, 1.35, z - 0.36, z + 0.02, 'chassis-wagon', plan='traverse-tete')
        choc(s * a, s)
        for c in (1, -1):                               # marchepieds et mains courantes des agents
            tuyau([(s * (a - 0.10), c * 1.26, z - 0.36), (s * (a - 0.10), c * 1.26, 0.42), (s * (a - 0.52), c * 1.26, 0.42), (s * (a - 0.52), c * 1.26, z - 0.26)], 0.018, 'noir', 6, plan='marchepied-wagon')
            tuyau([(s * (a + 0.02), c * 1.18, z - 0.10), (s * (a + 0.16), c * 1.18, z - 0.06), (s * (a + 0.16), c * 0.62, z - 0.06), (s * (a + 0.02), c * 0.62, z - 0.10)], 0.016, 'feu-jaune', 6, plan='main-attelage')
        bogie_wagon(s * (a - 2.5))
        plaque(face((s * (a + 0.004), 1.12, z - 0.24), (0, s, 0), (0, 0, 1)), cadre(-0.07, 0.07, -0.08, 0.08), 0.010, 'plastique', 'feu-rouge', plan='signal-queue', local=0, c=0.002)
    tourne((-1.5, 0.0, z - 0.52), (1, 0, 0), [(0, 0.0), (0.05, 0.16), (0.10, 0.19), (0.90, 0.19), (0.95, 0.16), (1.0, 0.0)], 'chassis-wagon', 16, 'reservoir-frein', (1, 3))
    tourne((0.6, 0.0, z - 0.48), (1, 0, 0), [(0, 0.0), (0, 0.14), (0.42, 0.14), (0.42, 0.04), (0.70, 0.04), (0.70, 0.0)], 'chassis-wagon', 14, 'cylindre-frein', (1, 3))
    barre((-a + 1.4, 0.10, 0.74), (a - 1.4, 0.10, 0.74), 0.022, 'noir', 6, (0, 0))
    for c in (1, -1):                                   # volant de frein, changement vide-chargé, étiquettes
        tuyau([(1.9 + 0.17 * math.cos(b), c * (y + 0.12), z - 0.40 + 0.17 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 15)], 0.016, 'feu-jaune', 6, plan='volant-frein')
        for b in (0.4, 1.97):
            barre((1.9 - 0.16 * math.cos(b), c * (y + 0.12), z - 0.40 - 0.16 * math.sin(b)), (1.9 + 0.16 * math.cos(b), c * (y + 0.12), z - 0.40 + 0.16 * math.sin(b)), 0.010, 'feu-jaune', 5, (0, 0))
        barre((1.9, c * y, z - 0.40), (1.9, c * (y + 0.12), z - 0.40), 0.022, 'noir', 6, (0, 0))
        plaque(face((-2.6, c * (y + 0.014), z - 0.24), (-c, 0, 0), (0, 0, 1)), cadre(-0.55, 0.55, -0.15, 0.15), 0.004, 'chassis-wagon', 'marquage-wagon', plan='marquage-wagon', local=0, c=0.001)


def wagon_plat():
    chassis_wagon(18.8)
    a = 9.4
    # Plancher de bois entre ses rives, ranchers rabattables, bouts.
    caisson(-a + 0.05, a - 0.05, -1.36, 1.36, 1.18, 1.245, 'chassis-wagon', plan='sous-plancher')
    pave(repere(), -a + 0.05, a - 0.05, -1.36, 1.36, 1.24, 1.25, 'plancher', 'plancher', plan='plancher-wagon', pas=(1, 1), murs=())
    for c in (1, -1):
        caisson(-a, a, *sorted((c * 1.36, c * 1.44)), 1.10, 1.29, 'chassis-wagon', plan='rive-wagon')
        for x in np.linspace(-8.5, 8.5, 9):
            caisson(x - 0.09, x + 0.09, *sorted((c * 1.44, c * 1.53)), 1.02, 1.28, 'chassis-wagon', plan='gaine-rancher')
            bras([(x, 1.10), (x + 0.001, 2.42)], [0.11, 0.09], 0.075, c * 1.485, 'rancher', 'rancher')
            anse((x + 0.32, c * 1.44, 1.20), (x + 0.48, c * 1.44, 1.20), 0.05, (0, c, 0), 0.012, 'noir')
    for s in (1, -1):
        caisson(*sorted((s * (a - 0.06), s * a)), -1.34, 1.34, 1.25, 1.70, 'chassis-wagon', plan='bout-wagon')
        for y in (-0.9, 0.0, 0.9):
            caisson(*sorted((s * a, s * (a + 0.05))), y - 0.05, y + 0.05, 1.12, 1.68, 'chassis-wagon', plan='nervure-bout', pas=(0, 0))
    for x in np.linspace(-7.4, 7.4, 6):                 # traverses de calage
        caisson(x - 0.05, x + 0.05, -1.26, 1.26, 1.25, 1.33, 'bois', plan='calage-wagon', pas=(1, 1))


def wagon_conteneurs():
    """Châssis squelette de 60 pieds : verrous de coin, passerelles de bout, sans plancher."""
    chassis_wagon(18.8, y=1.10)
    a = 9.4
    for x in (-9.13, -6.12, -3.05, 0.0, 3.05, 6.12, 9.13):
        caisson(x - 0.11, x + 0.11, -1.28, 1.28, 1.08, 1.22, 'chassis-wagon', plan='traverse-verrou')
        for c in (1, -1):
            caisson(x - 0.13, x + 0.13, *sorted((c * 1.02, c * 1.26)), 1.22, 1.245, 'acier-nu', plan='platine-verrou', pas=(0, 0))
            for u in ((-0.07, 0.07) if abs(x) < 9 and abs(x) > 0.1 else (0.0,)):
                tourne((x + u, c * 1.13, 1.245), (0, 0, 1), [(0, 0.0), (0, 0.045), (0.05, 0.042), (0.10, 0.018), (0.105, 0.0)], 'acier-nu', 10, 'verrou')
    for x in np.linspace(-7.6, 7.6, 6):                 # croisillons
        poutre((x - 1.2, -1.04, 1.10), (x + 1.2, 1.04, 1.10), 0.07, 0.05, 'chassis-wagon', plan='croisillon')
        poutre((x - 1.2, 1.04, 1.06), (x + 1.2, -1.04, 1.06), 0.07, 0.05, 'chassis-wagon', plan='croisillon')
    for s in (1, -1):
        caisson(*sorted((s * (a - 0.02), s * (a - 0.42))), -1.20, 1.20, 1.19, 1.215, 'caillebotis', plan='passerelle-wagon')
        for c in (1, -1):
            tuyau([(s * (a - 0.06), c * 1.22, 1.18), (s * (a - 0.06), c * 1.22, 2.05), (s * (a - 0.06), c * 0.72, 2.05), (s * (a - 0.06), c * 0.72, 1.18)], 0.018, 'feu-jaune', 7, plan='garde-corps-wagon')


def wagon_citerne():
    L, a, r, zc = 15.2, 7.6, 1.44, 2.66
    chassis_wagon(L, ventre=False)
    P = [(0, 0.0), (0.02, 0.40), (0.10, 0.88), (0.26, 1.24), (0.46, 1.40), (0.70, r)]
    fond = [(h, v) for h, v in P]
    long = 2 * a - 0.7
    corps = [(h, r) for h in np.linspace(0.9, long - 0.9, 7)]
    tourne((-long / 2, 0, zc), (1, 0, 0), fond + corps + [(long - h, v) for h, v in fond[::-1]], 'cuve-wagon', 40, 'cuve-wagon', (1, 4), lisse=True)
    for x in np.linspace(-long / 2 + 0.9, long / 2 - 0.9, 7):
        tourne((x - 0.03, 0, zc), (1, 0, 0), [(0, r - 0.01), (0, r + 0.022), (0.06, r + 0.022), (0.06, r - 0.01)], 'cuve-wagon', 40, 'cerclage', (0, 0))
    for x in (-4.9, 4.9):                               # berceaux
        for c in (1, -1):
            tole([(x - 0.30, 1.16), (x + 0.30, 1.16), (x + 0.22, 1.62), (x - 0.22, 1.62)], *sorted((c * 0.92, c * 1.00)), 'chassis-wagon', 'berceau')
        caisson(x - 0.24, x + 0.24, -1.05, 1.05, 1.16, 1.34, 'chassis-wagon', plan='berceau-bas')
    # Passerelle de toit, trous d'homme, soupapes, échelle.
    z = zc + r
    caisson(-5.8, 5.8, 0.24, 0.66, z + 0.05, z + 0.085, 'caillebotis', plan='passerelle-citerne')
    for x in np.linspace(-5.6, 5.6, 9):
        caisson(x - 0.02, x + 0.02, 0.22, 0.68, z - 0.12, z + 0.05, 'galva', plan='pied-passerelle', pas=(0, 0))
    tuyau([(-5.75, 0.70, z + 0.05), (-5.75, 0.70, z + 0.55), (5.75, 0.70, z + 0.55), (5.75, 0.70, z + 0.05)], 0.018, 'galva', 6, plan='garde-corps-citerne')
    for x in np.linspace(-3.8, 3.8, 5):
        barre((x, 0.70, z + 0.05), (x, 0.70, z + 0.55), 0.014, 'galva', 6, (0, 0))
    for x in (-2.4, 2.4):
        tourne((x, 0, z - 0.06), (0, 0, 1), [(0, 0.0), (0, 0.30), (0.16, 0.30), (0.16, 0.35), (0.20, 0.35), (0.24, 0.24), (0.25, 0.0)], 'cuve-wagon', 22, 'trou-homme', (1, 3))
        for k in range(6):
            b = k * math.pi / 3
            barre((x + 0.32 * math.cos(b), 0.32 * math.sin(b), z + 0.08), (x + 0.32 * math.cos(b), 0.32 * math.sin(b), z + 0.18), 0.020, 'galva', 6, (0, 0))
    tourne((0.0, -0.10, z - 0.04), (0, 0, 1), [(0, 0.0), (0, 0.10), (0.12, 0.10), (0.12, 0.14), (0.15, 0.14), (0.15, 0.06), (0.30, 0.05), (0.30, 0.0)], 'galva', 14, 'soupape')
    for c in (1, -1):
        for x in (-0.24, 0.24):                         # échelle médiane, cintrée sur la cuve
            C = [(x, c * (r + 0.10) * math.sin(b), zc + (r + 0.10) * math.cos(b)) for b in np.radians(np.linspace(18, 92, 8))]
            tuyau([*C, (x, c * (r + 0.08), 1.24)], 0.018, 'galva', 6, plan='montant-echelle')
        for b in np.radians(np.linspace(26, 90, 6)):
            barre((-0.24, c * (r + 0.10) * math.sin(b), zc + (r + 0.10) * math.cos(b)), (0.24, c * (r + 0.10) * math.sin(b), zc + (r + 0.10) * math.cos(b)), 0.012, 'galva', 5, (0, 0))
        for w in (1.5, 1.8, 2.1, 2.4):
            barre((-0.24, c * (r + 0.09), w), (0.24, c * (r + 0.09), w), 0.012, 'galva', 5, (0, 0))
        # Plaques de danger, vannes de vidange.
        f = face((2.2, c * (r + 0.035), zc - 0.05), (-c, 0, 0), (0, 0, 1))
        plaque(f, cadre(-0.30, 0.30, -0.20, 0.20, 0.02), 0.012, 'galva', 'adr', plan='adr-wagon', local=0, c=0.002)
        plaque(lambda p, f=f: f(np.asarray(p, float) + (-0.62, 0, 0)), [(0, -0.24), (0.24, 0), (0, 0.24), (-0.24, 0)], 0.012, 'galva', 'danger', plan='danger-wagon', local=0, c=0.002)
        tuyau([(0.0, c * 0.10, 1.26), (0.0, c * 0.60, 1.02), (0.0, c * 1.14, 0.98)], 0.065, 'galva', 9, plan='vidange')
        tourne((0.0, c * 1.14, 0.98), (0, c, 0), [(0, 0.0), (0, 0.11), (0.05, 0.11), (0.05, 0.08), (0.12, 0.08), (0.12, 0.0)], 'galva', 14, 'bride-vidange')


# ---------------------------------------------------------------------------
# Rame.


SECTION_RAME = [(0.0, 0.42), (1.16, 0.42), (1.30, 0.50), (1.38, 0.90), (1.42, 1.30), (1.44, 1.80), (1.43, 2.30), (1.40, 2.80), (1.34, 3.16), (1.18, 3.46), (0.92, 3.62), (0.50, 3.71), (0.0, 3.74)]
PORTES_RAME = (-6.6, 4.0)


def nez_rame(z):
    return float(np.interp(z, [0.42, 0.70, 1.15, 1.60, 2.20, 2.90, 3.40, 3.74], [12.90, 13.16, 13.25, 13.14, 12.72, 12.02, 11.34, 10.70]))


def rame():
    fuselage([-13.1, -12.6, -9, -5, -1, 3, 7, 8.6, 9.4, 10.2, 11.0], SECTION_RAME, 'rame', 'rame', (1,), nez_rame, (1.35, 2.6), 2)
    for x in (9.2, -9.4):
        bogie_moteur(x, 0.43, 1.20, haut=0.86)
    # Bout de rame : tôle d'extrémité et soufflet d'intercirculation.
    B = np.array([(-13.1, y, z) for y, z in SECTION_RAME] + [(-13.1, -y, z) for y, z in SECTION_RAME[::-1]])
    B = np.concatenate([B, B[:1]])
    m = np.repeat([[-13.1, 0, 2.0]], len(B), 0)
    nappe(np.array([m, B]), np.stack([np.stack([p[:, 1], p[:, 2]], 1) for p in (m, B)]), 'bout-rame', 'noir', (-1, 0, 0), (1, 2))
    for k in range(4):
        x = -13.12 - 0.09 * k
        g = [(y * (1 if k % 2 else 0.95), 1.45 + (z - 1.45) * (1 if k % 2 else 0.97)) for y, z in ((-0.78, 0.62), (0.78, 0.62), (0.88, 0.75), (0.88, 2.85), (0.70, 3.02), (-0.70, 3.02), (-0.88, 2.85), (-0.88, 0.75))]
        tole_x(g, x - 0.075, x, 'plastique', f'soufflet-{k % 2}')
    # Portes à deux vantaux, seuils, glaces ; carénages de bas de caisse.
    for c in (1, -1):
        for x in PORTES_RAME:
            for s in (-1, 1):
                panneau(x + s * 0.335, c, -0.325, 0.325, 0.62, 2.72, 0.022, 'porte-rame', 'porte-rame')
                panneau(x + s * 0.335, c, -0.225, 0.225, 1.22, 2.52, 0.030, 'cadre', 'cadre-porte', pas=(0, 0))
                panneau(x + s * 0.335, c, -0.195, 0.195, 1.25, 2.49, 0.033, 'verre', 'glace-porte', True)
            caisson(x - 0.72, x + 0.72, *sorted((c * 1.30, c * 1.47)), 0.55, 0.61, 'galva', plan='seuil-rame', pas=(0, 0))
            plaque(lambda p, x=x, c=c: flanc_rame(np.asarray(p, float), x + 0.86, c), cadre(-0.045, 0.045, 1.36, 1.50, 0.015), 0.012, 'feu-jaune', plan='bouton-porte')
        for x0, x1 in ((-7.4, -0.2), (0.2, 6.9)):
            caisson(x0, x1, *sorted((c * 0.60, c * 1.24)), 0.20, 0.50, 'coffre', plan='coffre-rame')
        # Feux du nez.
        for u, z, r_, w in ((0.92, 1.36, 0.085, 'feu-blanc'), (0.74, 1.36, 0.065, 'feu-blanc'), (1.07, 1.36, 0.055, 'feu-rouge')):
            a = u / float(np.interp(z, [p[1] for p in SECTION_RAME[1:]], [p[0] for p in SECTION_RAME[1:]]))
            o = np.array((nez_rame(z) - 1.35 * a ** 2.6, c * u, z))
            d = np.array((1.0, c * 1.35 * 2.6 * a ** 1.6 / 1.42, 0.10)); d /= np.linalg.norm(d)
            tourne(o - d * 0.02, d, [(0, 0.0), (0, r_ * 1.15), (0.035, r_ * 1.15), (0.040, r_ * 0.95)], 'noir', 16, 'cuve-feu')
            tourne(o - d * 0.02, d, [(0.036, r_ * 0.96), (0.042, r_ * 0.6), (0.044, 0.0)], w, 16, 'glace-nez-' + w)
        barre((12.46, c * 0.30, 2.42), (12.16, c * 0.10, 2.92), 0.011, 'noir', 5, (0, 0))
    # Attelage automatique sous son bouclier, chasse-obstacles.
    caisson(12.6, 13.34, -0.16, 0.16, 0.86, 1.10, 'noir', plan='barre-attelage')
    tourne((13.30, 0, 0.98), (1, 0, 0), [(0, 0.0), (0, 0.18), (0.16, 0.20), (0.22, 0.19), (0.22, 0.09), (0.30, 0.05), (0.30, 0.0)], 'acier-nu', 16, 'tete-attelage')
    tole([(12.3, 0.44), (12.96, 0.44), (13.02, 0.26), (12.86, 0.16), (12.5, 0.22)], -1.05, 1.05, 'noir', 'chasse-pierres')
    # Toiture : climatisation, coffres, pantographe.
    for x0, x1 in ((-12.4, -8.3), (-3.6, 0.2), (0.9, 4.8), (5.6, 9.0)):
        carene([(3.55, (x0, x1, -0.98, 0.98)), (3.92, (x0 + 0.08, x1 - 0.08, -0.84, 0.84))], 0.12, 0.09, 'toit-rame', 'coffre-toit')
        for x in np.linspace(x0 + 0.8, x1 - 0.8, 3):
            tourne((x, 0, 3.915), (0, 0, 1), [(0, 0.0), (0, 0.32), (0.025, 0.32), (0.025, 0.27), (0.010, 0.26), (0.010, 0.0)], 'noir', 18, 'ventilateur', (0, 0))
    pantographe(-6.0, s=1, z=3.80)
    antenne((10.2, 0.0, 3.66), 0.35)


def flanc_rame(p, x, c):
    """Repère d'un flanc de la rame, au droit de `x` : (u, hauteur, relief) posé sur la section galbée."""
    y = np.interp(p[..., 1], [b for _, b in SECTION_RAME[2:]], [a for a, _ in SECTION_RAME[2:]])
    return np.stack([x - c * p[..., 0], c * (y + p[..., 2]), p[..., 1]], -1)


def panneau(x, c, u0, u1, z0, z1, e, sorte, plan, local=False, pas=(1, 4)):
    """Panneau rectangulaire en relief de `e` sur le flanc galbé ; `local` : peint en (u, hauteur depuis son bas)."""
    Z = np.linspace(z0, z1, 9)
    g = lambda u, h: flanc_rame(np.stack([np.full(9, float(u)), Z, np.full(9, float(h))], 1), x, c)
    P = np.array([g(u0, -0.01), g(u0, e), g(u1, e), g(u1, -0.01)])
    U = np.stack(np.broadcast_arrays(np.array([-e, 0, u1 - u0, u1 - u0 + e])[:, None], Z[None] - z0), 2)
    Q = np.concatenate([U + ((u0, 0) if local else (0, 0)), np.zeros((4, 9, 1))], 2) if local else None
    nappe(P, U, plan, sorte, np.repeat([[x, 0, (z0 + z1) / 2]], 4, 0) * (1, 0, 1), pas, q=Q)
    for z in (Z[0], Z[-1]):
        h = np.array([[(u0, z, -0.01), (u1, z, -0.01)], [(u0, z, e), (u1, z, e)]], float)
        nappe(flanc_rame(h, x, c), h[..., [0, 2]], plan + '-chant', sorte, (0, 0, 1 if z == Z[-1] else -1), (0, 0), q=Q[:2, :2] if local else None)


def tole_x(C, x0, x1, sorte, plan):
    """Contour (y, z) extrudé le long de X."""
    C = np.array([*C, C[0]], float)
    m = np.repeat([C[:-1].mean(0)], len(C), 0)
    peau([[(x, *p) for p in P] for x, P in ((x0, m), (x0, C), (x1, C), (x1, m))], plan, sorte, (1, 1))


def baies_rame(x, z):
    """Distance aux glaces des voyageurs, entre les portes."""
    d = np.full(len(x), 9.0)
    for x0, x1 in ((-12.5, -11.0), (-10.8, -9.3), (-9.1, -7.6), (-5.6, -4.1), (-3.9, -2.4), (-2.2, -0.7), (-0.5, 1.0), (1.2, 2.9), (5.0, 6.5), (6.7, 8.2), (8.4, 9.9)):
        d = np.minimum(d, boite(x, z, x0, x1, 1.86, 2.78, 0.10))
    return d


def peindre_rame(face_):
    """Livrée de rame régionale sans marque : blanc, bande vitrée noire, vague bleue vers le nez."""
    def f(q, flou):
        x, y, z = q.T
        t = Toile(len(q), np.array((206, 208, 206)) / 255, flou)
        onde = 0.95 + 0.55 * np.clip((x + 4.0) / 14.0, 0, 1) ** 1.6 + 0.05 * np.sin(x * 0.5)
        t.pose(z - onde - 0.12, CYAN_RAME); t.pose(z - onde, BLEU_RAME)
        nez = 10.7 - x + (z - 1.8) * 0.55
        t.pose(nez, BLEU_RAME)
        t.pose(3.40 - z, SOMBRE * 1.9)
        vit = np.maximum(np.abs(z - 2.32) - 0.56, x - 10.4)
        t.pose(vit, NOIR * 0.9)
        d = baies_rame(x, z)
        t.trait(d, SOMBRE * 1.6, 0.012, 0.9)
        verre(t, d + 0.012, x, np.clip((z - 1.86) / 0.92, 0, 1), 'neuve', 8203)
        # Pare-brise enveloppant et baie latérale de la cabine.
        p = np.maximum(np.maximum(2.02 + 0.10 * np.abs(y) - z, z - 3.20), 11.05 - x)
        t.pose(p - 0.05, NOIR * 0.8)
        verre(t, p, y + x, np.clip((z - 2.0) / 1.1, 0, 1), 'neuve', 8205)
        t.pose(np.where(x > 11.0, z - 0.62, 9.0), SOMBRE)
        t.pose(z - 0.60, SOMBRE)
        for a in (-13.0, -7.42, -5.78, 3.18, 4.82):
            t.trait(np.where(z < 3.4, x - a, 9.0), NOIR, 0.005, 0.35)
        usure(t, q, 'neuve', 8201, 0.75)
        k = np.clip((1.3 - z) / 0.8, 0, 1) ** 1.4 * (0.25 + 0.45 * bruit(q * (0.8, 2, 3), 8204))
        t.c += (BALLAST.astype(np.float32) - t.c) * np.clip(k, 0, 0.5)[:, None].astype(np.float32)
        return t.c
    return f


# ---------------------------------------------------------------------------
# Peintures communes.


def peindre_roue_fer(r):
    def f(q, flou):
        h, d, a = q.T
        t = Toile(len(q), np.array((86, 70, 58)) / 255, flou)
        p = np.stack([np.cos(a) * d, np.sin(a) * d, h], 1)
        t.pose(np.where(h < 0.066, (r - 0.012) - d, 9.0), np.array((0.56, 0.56, 0.56)))
        t.trait(d - (r - 0.085), NOIR, 0.006, 0.6)
        k = 0.4 + 0.6 * bruit(p * 6, 8301) + 0.3 * bruit(p * 25, 8302)
        t.c += (BALLAST.astype(np.float32) * 0.8 - t.c) * np.clip(np.where(d < r - 0.02, k * 0.7, 0.0), 0, 0.7)[:, None].astype(np.float32)
        return t.c
    return f


def poussiereux(couleur, graine, dessin=None, force=1.0, bas=1.6):
    """Peinture de bas de caisse et de bogie, couverte de poussière de frein et de ballast."""
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        if dessin:
            dessin(t, q)
        rouiller(t, np.clip(0.8 * bruit(q * (1.5, 4, 4), graine) + 0.4 * bruit(q * 9, graine + 1) - 0.42, 0, 0.6) * force)
        k = np.clip((bas - q[:, 2]) / 1.1, 0.12, 1) * (0.55 + 0.5 * bruit(q * 2.2, graine + 2) + 0.25 * bruit(q * 14, graine + 3))
        t.c += (BALLAST.astype(np.float32) * 0.92 - t.c) * np.clip(k * force, 0, 0.72)[:, None].astype(np.float32)
        t.eclat(0.04 * bruit(q * 30, graine + 4))
        return t.c
    return f


def peindre_plancher(q, flou):
    """Madriers en travers, usés, tachés."""
    x, y, _ = q.T
    n = np.floor(x / 0.20)
    t = Toile(len(q), np.array((116, 98, 76)) / 255, flou)
    g = np.modf(np.abs(np.sin(n * 12.9898) * 43758.5453))[0]
    t.eclat(0.22 * (g - 0.5) + 0.14 * bruit(np.stack([x * 24, y * 1.6, 0 * x], 1), 8401) + 0.10 * bruit(np.stack([x * 1.2, y * 1.2, 0 * x], 1), 8402))
    t.trait(np.abs((x / 0.20) % 1 - 0.5) * 0.20 - 0.10, NOIR, 0.005, 0.75)
    return t.c


def peindre_cuve_wagon(q, flou):
    """Cuve gris clair : cerclages, coulures sous les trous d'homme, bas noirci."""
    x, y, z = q.T
    t = Toile(len(q), np.array((172, 174, 170)) / 255, flou)
    t.pose(np.abs(z - 2.66) - 0.10, np.array((196, 106, 34)) / 255)         # bande des gaz et liquides dangereux
    for a in np.arange(-6, 6.5, 2.05):
        t.trait(x - a, NOIR, 0.004, 0.3)
    for a in (-2.4, 2.4):
        k = np.exp(-((x - a) / 0.34) ** 2) * np.clip((z - 1.3) / 2.6, 0, 1) * (0.5 + 0.7 * bruit(q * (9, 9, 0.8), 8411))
        t.c += (np.array((70, 56, 44), np.float32) / 255 - t.c) * np.clip(k, 0, 0.75)[:, None].astype(np.float32)
    coulures(t, x, z, 8412, 1.2)
    k = np.clip((2.2 - z) / 1.0, 0, 1) * (0.4 + 0.5 * bruit(q * 2.5, 8413))
    t.c += (BALLAST.astype(np.float32) * 0.9 - t.c) * np.clip(k, 0, 0.6)[:, None].astype(np.float32)
    return t.c


def peindre_marquage(q, flou):
    """Inscriptions réglementaires d'un wagon : numéro à douze chiffres, tare, longueur."""
    u, v, _ = q.T
    t = Toile(len(q), ROUGE_OXYDE * 0.9, flou)
    for texte_, h, u0, v0 in (('33 87 390 4 218-6', 0.085, -0.50, 0.035), ('F-LBDF', 0.055, -0.50, -0.055), ('22,4 t', 0.050, -0.10, -0.055), ('19,9 m', 0.050, 0.20, -0.055), ('REV 11.29', 0.035, -0.50, -0.12)):
        ecrire(t, texte_, h, u, v, u0, v0, BLANC_FR, flou=flou / 2, points=60)
    t.eclat(0.08 * bruit(q * 20, 8421))
    return t.c


def peindre_danger(q, flou):
    """Losange des liquides inflammables."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((190, 38, 34)) / 255, flou)
    d = np.abs(u) + np.abs(v)
    t.trait(d - 0.215, BLANC_FR, 0.004, 0.9)
    for x0, h, l in ((0.0, 0.11, 0.045), (-0.035, 0.07, 0.03), (0.035, 0.075, 0.03)):      # flamme
        t.pose(np.maximum(np.abs(u - x0 - 0.01 * np.sin(v * 40)) - l * np.clip(1 - (v + 0.02) / h, 0, 1) ** 0.7, np.maximum(-0.02 - v, v - h)), BLANC_FR)
    t.pose(np.maximum(np.abs(v + 0.035) - 0.008, np.abs(u) - 0.075), BLANC_FR)
    ecrire(t, '3', 0.07, u, v, -0.022, -0.145, BLANC_FR, flou=flou / 2, points=60)
    return t.c


def peindre_numero(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), VERT_FRET, flou)
    _, l = texte('7012', 0.15, ppm=500, flou=flou / 2)
    ecrire(t, '7012', 0.15, u, v, -l / 2, -0.055, BLANC_FR, flou=flou / 2, points=80)
    return t.c


def peintres_train(genre):
    g = {'loco': 8100, 'rame': 8200, 'wagon': 8300}[genre]
    r = {'loco': 0.575, 'rame': 0.43, 'wagon': 0.46}[genre]
    lisse = lambda c, k, b=1.2: vieux(np.asarray(c, float), 'neuve', g + k, None, b)
    return {
        **communs(GRIS_CAISSE, g, 0.4, 0.3, 0.2), **sortes_communes('neuve', g), 'roue-fer': peindre_roue_fer(r), 'bogie': poussiereux(SOMBRE * 1.5, g + 1), 'ressort': poussiereux(SOMBRE * 1.2, g + 6),
        'coffre': poussiereux(SOMBRE * 1.7, g + 11, None, 0.8), 'chassis-wagon': poussiereux(ROUGE_OXYDE, g + 16, None, 0.9, 1.4), 'rancher': poussiereux(np.array((86, 84, 80)) / 255, g + 21, None, 0.5),
        'plancher': peindre_plancher, 'bois': gris(np.array((0.48, 0.39, 0.27)), g + 26, 2.5), 'noir': lisse(SOMBRE, 27), 'cadre': lisse(SOMBRE * 0.8, 28), 'acier-nu': gris(np.array((0.36, 0.34, 0.32)), g + 29, 2.5),
        'loco': peindre_loco(False), 'face-loco': peindre_loco(True), 'porte-loco': lisse(GRIS_CAISSE * 0.97, 30), 'toit-loco': lisse(SOMBRE * 1.9, 31), 'numero-loco': peindre_numero,
        'rame': peindre_rame(False), 'face-rame': peindre_rame(True), 'porte-rame': lisse(CYAN_RAME, 32, 0.6), 'toit-rame': lisse(np.array((0.52, 0.53, 0.53)), 33), 'verre': peindre_verre('neuve', g + 34),
        'isolateur': gris(np.array((0.38, 0.20, 0.14)), g + 35), 'panto': gris(np.array((0.50, 0.50, 0.49)), g + 36, 2.0), 'carbone': gris(NOIR, g + 37), 'cuivre': gris(np.array((0.52, 0.36, 0.24)), g + 38, 2.0),
        'cuve-wagon': peindre_cuve_wagon, 'marquage-wagon': peindre_marquage, 'danger': peindre_danger, 'feu-jaune': gris(JAUNE, g + 39, 2.0), 'ouie': gris(NOIR * 0.7, g + 40, 2.0),
    }


# (nom servi, construction, peinture, atlas en texels)
MODELES = [
    ('locomotive-electrique', locomotive, 'loco', (4096, 3072)),
    ('wagon-plat', wagon_plat, 'wagon', (3072, 2560)),
    ('wagon-conteneurs', wagon_conteneurs, 'wagon', (3072, 2048)),
    ('wagon-citerne', wagon_citerne, 'wagon', (3072, 2560)),
    ('rame-electrique', rame, 'rame', (4096, 3072)),
]

for nom, construire, genre, taille in MODELES:
    if SEULS and nom not in SEULS:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    nappes.vider()
    nappes.atlas(*taille, densite=400.0, soudure=4000.0)
    construire()
    nappes.modele(nom, 0, (1.0, 0.0, 0.0), peintres_train(genre), SORTIE, ombre=1.0, sol=True)

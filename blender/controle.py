# Point de contrôle (E-01) : guérite, barrière levante, herse, blocs de béton et sacs de sable. Importé par
# constructions.py. Ne se lance pas seul.
#
# La voie passe le long de Y, sous la barrière. Formes relevées sur des photographies (approchées, à vérifier).
from defenses import hasard, peindre_rangs, peindre_sac
from engins import *
from toiles import extincteur, salir

BETON = np.array((158, 156, 150)) / 255
GUERITE = VERT_CE * 1.02
GX0, GX1, GY0, GY1 = -3.72, -2.36, 0.36, 1.84


def bloc_de_beton(x, y, cap, l=1.9):
    """Séparateur de béton préfabriqué, ses fourreaux de fourches et ses anneaux."""
    p = repere((x, y, 0.0), cap)
    C = [(-0.29, 0.0), (0.29, 0.0), (0.29, 0.10), (0.16, 0.30), (0.09, 0.80), (-0.09, 0.80), (-0.16, 0.30), (-0.29, 0.10)]
    A = np.array([[(a, *c) for c in C + C[:1]] for a in (-l / 2, l / 2)])
    m = np.array([(a, 0.0, 0.35) for a in (-l / 2, l / 2)])
    s = cumul(np.linalg.norm(np.diff(np.array(C + C[:1]), axis=0), axis=1))
    nappe(p(A), [np.stack([s, 0 * s + a], 1) for a in (0, l)], 'bloc-beton', 'beton', p(m), q=np.concatenate([A[..., :1], A[..., 1:]], 2))
    for a, k in ((-l / 2, -1), (l / 2, 1)):
        c = np.array([(a, *c) for c in C + C[:1]])
        i = np.repeat([[a, 0.0, 0.35]], len(c), 0)
        nappe(p(np.stack([i, c])), np.stack([i, c])[..., 1:], 'bout-beton', 'beton', p((k, 0, 0)) - p((0, 0, 0)), q=np.stack([i, c]))
    for a in (-0.45, 0.45):
        tuyau(p([(a - 0.06, 0, 0.79), (a - 0.05, 0, 0.86), (a + 0.05, 0, 0.86), (a + 0.06, 0, 0.79)]), 0.010, 'fer', 5, plan='anneau-beton')


def guerite():
    x0, x1, y0, y1 = GX0, GX1, GY0, GY1
    zb, zv, zh = 0.14, 1.12, 2.16
    pave(repere(((x0 + x1) / 2, (y0 + y1) / 2, 0.0)), -(x1 - x0) / 2 - 0.05, (x1 - x0) / 2 + 0.05, -(y1 - y0) / 2 - 0.05, (y1 - y0) / 2 + 0.05, 0.0, zb, 'socle', 'plancher-g', plan='socle-guerite', pas=(1, 1))
    # Montants, bandeau ; panneaux du bas sur trois côtés, porte ouverte vers -y.
    for x in (x0 + 0.04, x1 - 0.04):
        for y in (y0 + 0.04, y1 - 0.04):
            poutre((x, y, zb), (x, y, zh + 0.06), 0.08, 0.08, 'montant-g', haut=(1, 0, 0), plan='montant-guerite')
    cotes = (((x1, (y0 + y1) / 2), (0, 1), y1 - y0, 'est'), (((x0 + x1) / 2, y1), (-1, 0), x1 - x0, 'nord'), ((x0, (y0 + y1) / 2), (0, -1), y1 - y0, 'ouest'))
    for (x, y), u, l, nom in cotes:
        n = np.array((u[1], -u[0]))
        f = face((x - 0.03 * n[0], y - 0.03 * n[1], 0.0), (*u, 0), (0, 0, 1))
        g = face((x - 0.03 * n[0], y - 0.03 * n[1], 0.0), (-u[0], -u[1], 0), (0, 0, 1))
        h = l / 2 - 0.08
        plaque(f, cadre(-h, h, zb, zv), 0.03, 'guerite', plan=f'bas-{nom}', c=0.004, pas=(1, 1))
        plaque(g, cadre(-h, h, zb, zv), 0.02, 'dedans-g', plan=f'bas-dedans-{nom}', c=0.004, pas=(0, 0))
        plaque(f, cadre(-h, h, zh - 0.12, zh + 0.06), 0.03, 'guerite', plan=f'haut-{nom}', c=0.004, pas=(1, 1))
        plaque(g, cadre(-h, h, zh - 0.12, zh + 0.06), 0.02, 'dedans-g', plan=f'haut-dedans-{nom}', c=0.004, pas=(0, 0))
        poutre(f((0, zv, 0.005)), f((0, zh - 0.12, 0.005)), 0.05, 0.05, 'montant-g', haut=(1, 0, 0) if u[0] == 0 else (0, 1, 0), plan='meneau-guerite')
        for a, b in ((-h, -0.02), (0.02, h)):           # deux vantaux vitrés
            plaque(f, cadre(a, b, zv, zh - 0.12), 0.018, 'noir', 'vitre', plan=f'vitre-guerite-{b - a:.2f}', local=0, creux=(0.035, 0.010), pas=(1, 1))
            plaque(g, cadre(-b, -a, zv, zh - 0.12), 0.006, 'noir', 'vitre', plan=f'vitre-dedans-{b - a:.2f}', local=0, creux=(0.035, 0.004))
    # Porte, ouverte contre le montant ; tablette et téléphone de campagne au-dedans.
    c, s = math.cos(math.radians(-62)), math.sin(math.radians(-62))
    for k in (1, -1):
        f = face((x1 - 0.06, y0 + 0.02, zb), (-c * k, s * k, 0) if k > 0 else (c, -s, 0), (0, 0, 1))
        C = cadre(0.0, 0.66, 0.02, 1.98, 0.01) if k > 0 else cadre(-0.66, 0.0, 0.02, 1.98, 0.01)
        plaque(f, C, 0.018, 'guerite', plan=f'porte-guerite{k}', c=0.004, pas=(1, 1))
        plaque(lambda p, k=k, f=f: f(np.asarray(p, float) + (0.33 * k, 1.45, 0.018)), cadre(-0.20, 0.20, -0.30, 0.30, 0.02), 0.008, 'noir', 'vitre', plan='hublot-guerite', local=0, creux=(0.03, 0.006))
        plaque(lambda p, k=k, f=f: f(np.asarray(p, float) + (0.58 * k, 0.95, 0.018)), cadre(-0.02, 0.02, -0.06, 0.06, 0.006), 0.02, 'noir', plan='poignee-guerite')
    pave(repere((x1 - 0.24, (y0 + y1) / 2 + 0.10, 0.96)), -0.18, 0.18, -0.55, 0.55, 0.0, 0.03, 'bois', 'bois', 'bois', plan='tablette', pas=(0, 0))
    pave(repere((x1 - 0.24, y1 - 0.42, 0.99), 12), -0.09, 0.09, -0.13, 0.13, 0.0, 0.11, 'noir', 'noir', plan='telephone')
    pave(repere((x1 - 0.26, y0 + 0.55, 0.99), -20), -0.105, 0.105, -0.15, 0.15, 0.0, 0.012, 'papier', 'papier', plan='registre')
    pave(repere((x0 + 0.42, y1 - 0.45, zb), 25), -0.17, 0.17, -0.17, 0.17, 0.42, 0.46, 'bois', 'bois', 'bois', plan='tabouret')
    for a in (-0.13, 0.13):
        for b in (-0.13, 0.13):
            barre((x0 + 0.42 + a, y1 - 0.45 + b, zb), (x0 + 0.42 + a * 0.9, y1 - 0.45 + b * 0.9, zb + 0.42), 0.014, 'bois', 5)
    # Toit débordant à une pente, cornière, projecteur, haut-parleur, gyrophare, antenne.
    ex, ey = 0.22, 0.22
    T = lambda z: [(x0 - ex, y0 - ey - 0.06), (x1 + ex, y0 - ey - 0.06), (x1 + ex, y1 + ey), (x0 - ex, y1 + ey)]
    loft([(zh + 0.05, [(x0 + 0.02, y0 + 0.02), (x1 - 0.02, y0 + 0.02), (x1 - 0.02, y1 - 0.02), (x0 + 0.02, y1 - 0.02)]), (zh + 0.09, T(0)), (zh + 0.19, T(0)), (zh + 0.24, [(x + (0.05 if x < -3 else -0.05), y + (0.05 if y < 1 else -0.05)) for x, y in T(0)])], 'toit-g', 'toit-g', 'dedans-g', plan='toit-guerite', pas=(1, 1))
    o = np.array((x1 + 0.10, y0 - 0.10, zh + 0.27))
    barre(o - (0, 0, 0.04), o + (0, 0, 0.10), 0.014, 'galva', 6)
    d = np.array((0.80, -0.55, -0.22)); d /= np.linalg.norm(d)
    f = face(o + (0, 0, 0.13) + d * 0.02, np.cross((0, 0, 1), d), np.cross(d, np.cross((0, 0, 1), d)))
    plaque(f, cadre(-0.14, 0.14, -0.10, 0.10, 0.02), 0.06, 'noir', 'optique-g', plan='projecteur-guerite', local=0, creux=(0.014, 0.012))
    plaque(face(o + (0, 0, 0.13) + d * 0.02, -np.cross((0, 0, 1), d), np.cross(d, np.cross((0, 0, 1), d))), cadre(-0.14, 0.14, -0.10, 0.10, 0.02), 0.03, 'noir', plan='dos-projecteur-guerite')
    tourne((x0 + 0.30, y0 - 0.05, zh + 0.24), (0, 0, 1), [(0, 0.055), (0.02, 0.055), (0.03, 0.042), (0.11, 0.038), (0.125, 0.0)], 'feu-orange-g', 12, 'gyrophare-guerite')
    antenne((x0 + 0.12, y1 - 0.10, zh + 0.23), 0.27)
    # Plaque « POSTE DE GARDE » sous le toit, vers la voie.
    for (x, y), u in ((((x0 + x1) / 2, y0 - 0.02), (1, 0, 0)),):
        plaque(face((x, y - 0.0, zh - 0.02), u, (0, 0, 1)), cadre(-0.46, 0.46, -0.075, 0.075, 0.01), 0.014, 'noir', 'enseigne', plan='enseigne', local=0, c=0.003, pas=(1, 1))
    poutre((x0 + 0.05, y0 + 0.02, zh - 0.02), (x1 - 0.05, y0 + 0.02, zh - 0.02), 0.05, 0.16, 'montant-g', plan='linteau-guerite')


def barriere():
    """Barrière levante baissée : lisse, contrepoids, fourche de repos, jupe de tôle, disque « HALTE »."""
    x0, x1, z = -1.78, 3.62, 1.00
    # Fût du mécanisme.
    pave(repere((x0, 0.0, 0.0)), -0.22, 0.22, -0.20, 0.20, 0.0, 0.03, 'noir', 'noir', plan='platine-barriere', pas=(1, 1))
    for s in (1, -1):
        tole([(x0 - 0.13, 0.03), (x0 + 0.13, 0.03), (x0 + 0.10, 1.14), (x0 - 0.10, 1.14)], *sorted((s * 0.07, s * 0.095)), 'jaune-g', 'flasque-barriere')
    poutre((x0 - 0.115, 0, 0.04), (x0 - 0.10, 0, 0.90), 0.14, 0.012, 'jaune-g', haut=(1, 0, 0), plan='dos-barriere')
    barre((x0, -0.13, z), (x0, 0.13, z), 0.028, 'galva', 10)
    # Lisse et contrepoids.
    poutre((x0 - 0.62, 0, z), (x1 + 0.12, 0, z), 0.075, 0.11, 'lisse-g', plan='lisse-barriere')
    for a in (-0.62, -0.50, -0.38):
        pave(repere((x0 + a, 0, z)), -0.05, 0.05, -0.13, 0.13, -0.17, 0.13, 'fonte-g', 'fonte-g', 'fonte-g', plan='contrepoids', pas=(1, 1))
    # Jupe : lisse basse suspendue par des barreaux.
    barre((x0 + 0.45, 0, 0.36), (x1 - 0.12, 0, 0.36), 0.018, 'blanc-g', 6, (1, 2))
    for a in np.linspace(x0 + 0.45, x1 - 0.12, 14):
        barre((a, 0, 0.36), (a, 0, z - 0.05), 0.010, 'blanc-g', 5, (0, 0))
    # Fourche de repos et cadenas.
    pave(repere((x1, 0.0, 0.0)), -0.16, 0.16, -0.16, 0.16, 0.0, 0.03, 'noir', 'noir', plan='platine-fourche', pas=(1, 1))
    poutre((x1, 0, 0.03), (x1, 0, 0.86), 0.09, 0.09, 'jaune-g', haut=(1, 0, 0), plan='fourche')
    for s in (1, -1):
        poutre((x1, s * 0.03, 0.84), (x1, s * 0.065, 1.12), 0.07, 0.018, 'jaune-g', haut=(0, 1, 0), plan='dent-fourche')
    # Disque.
    for k in (1, -1):
        f = face((0.95, -0.045 * k, z), (k, 0, 0), (0, 0, 1))
        plaque(f, rond(0.27, 24), 0.012, 'galva', 'halte', plan='halte', local=0, c=0.003, pas=(1, 2))
    for a in (x0 + 1.5, x1 - 0.5):                      # catadioptres
        for k in (1, -1):
            plaque(face((a, -0.0375 * k, z), (k, 0, 0), (0, 0, 1)), rond(0.032, 10), 0.012, 'noir', 'feu-rouge-g', plan='catadioptre', local=0, c=0.003)


def herse(x, y):
    """Herse à pointes repliable, tirée en travers de la moitié de la voie."""
    X = np.linspace(-1.35, 1.35, 13)
    for i, a in enumerate(X[:-1]):
        for s in (1, -1):
            b = X[i + 1]
            poutre((x + a, y - 0.16 * s, 0.03 + 0.008 * s), (x + b, y + 0.16 * s, 0.03 + 0.008 * s), 0.028, 0.008, 'fer', plan='branche-herse')
    for i, a in enumerate(np.linspace(-1.35, 1.35, 25)):
        for s in (-1, 1) if i % 2 == 0 else (0,):
            barre((x + a, y + 0.16 * s, 0.03), (x + a, y + 0.16 * s, 0.12), 0.011, 'galva', 4, r2=0.001)
    tuyau([(x - 1.36, y + 0.16, 0.05), (x - 1.55, y + 0.10, 0.012), (x - 1.75, y - 0.05, 0.012), (x - 2.05, y + 0.12, 0.012), (x - 2.3, y + 0.05, 0.012)], 0.008, 'corde-g', 5, plan='corde-herse')


def panneau_d_arret(x, y, cap):
    p = lambda a, e, z: (x + a * math.cos(math.radians(cap)) - e * math.sin(math.radians(cap)), y + a * math.sin(math.radians(cap)) + e * math.cos(math.radians(cap)), z)
    u = np.array(p(1, 0, 0)) - np.array(p(0, 0, 0))
    f = face(p(0, 0, 0.92), u, (0, 0.0, 1))
    plaque(f, cadre(-0.42, 0.42, -0.42, 0.42, 0.02), 0.02, 'galva', 'consignes', plan='consignes', local=0, c=0.003, pas=(1, 1))
    plaque(face(p(0, 0, 0.92), -u, (0, 0, 1)), cadre(-0.42, 0.42, -0.42, 0.42, 0.02), 0.004, 'galva', plan='dos-consignes', pas=(1, 1))
    for a in (-0.34, 0.34):
        barre(p(a, 0.02, 0.0), p(a, 0.02, 1.34), 0.020, 'galva', 6, (1, 2))
        barre(p(a, 0.03, 0.70), p(a, 0.42, 0.0), 0.016, 'galva', 6, (1, 2))
    for i in (0, 1):
        sac(p(-0.34 + 0.68 * i, 0.40, 0.07), 0.44, 0.28, 0.13, cap + 90 + 12 * i, 40 + i, pas=(2, 2), fin=False)


def point_de_controle():
    guerite(); barriere(); herse(1.15, -1.10)
    for x, y, cap in ((2.62, 1.52, 0), (-1.02, 1.62, 90 - 72)):
        bloc_de_beton(x, y, cap)
    panneau_d_arret(-1.05, -1.55, 0)
    # Mur de sacs en équerre autour de la guérite, côté route et côté menace.
    k = 300
    for r in range(6):
        z = 0.065 + 0.122 * r
        d = 0.24 if r % 2 else 0.0
        for i in range(4):
            k += 1; h = hasard_(k)
            sac((-3.60 + 0.49 * i + d * (i < 3) - (0.12 if r % 2 and i == 3 else 0), -0.16 + 0.03 * h[0], z), 0.50, 0.33, 0.145, 8 * h[1], k, pas=(0, 0), fin=False)
        for i in range(2 if r < 5 else 1):
            k += 1; h = hasard_(k)
            sac((-3.80 + 0.03 * h[0], -0.64 - 0.49 * i - d, z), 0.50, 0.33, 0.145, 90 + 8 * h[1], k, pas=(0, 0), fin=False)
    bloc(-3.84, -1.92, -0.32, 0.0, 0.0, 0.74, 'rangs', 'rangs-dessus', densite=0.4, loin=True)
    bloc(-3.96, -3.64, -1.50, -0.32, 0.0, 0.68, 'rangs', 'rangs-dessus', densite=0.4, loin=True)
    extincteur(-2.05, 0.55, 0.55)
    for x, y in ((3.80, -1.72), (3.80, 1.0), (0.1, -1.85)):     # cônes
        pave(repere((x, y, 0.0), 10 * x), -0.17, 0.17, -0.17, 0.17, 0.0, 0.03, 'noir', 'noir', plan='semelle-cone', pas=(1, 1))
        tourne((x, y, 0.03), (0, 0, 1), [(0, 0.125), (0.02, 0.12), (0.46, 0.035), (0.47, 0.0)], 'cone-g', 12, 'cone-g', (1, 2), peint=True)
    g = 9800

    def beton(q, flou):
        x, y, z = q.T
        t = Toile(len(q), BETON, flou)
        t.eclat(0.08 * bruit(q * 2.3, g) + 0.06 * bruit(q * 11.0, g + 1) + 0.04 * bruit(q * 40.0, g + 2))
        t.pose(0.70 - bruit(q * 16.0, g + 3), BETON * 0.55, 0.7)
        d = np.where(np.abs(y) > 0.1, boite(x, z, -0.55, -0.35, 0.0, 0.09), 9.0)
        d = np.minimum(d, np.where(np.abs(y) > 0.1, boite(x, z, 0.35, 0.55, 0.0, 0.09), 9.0))
        t.pose(d, NOIR * 1.2)
        t.pose(np.where((z > 0.52) & (z < 0.70), np.abs(((x + z) / 0.36) % 1 - 0.5) * 0.36 - 0.09, 9.0), ROUGE_FR * 0.95, 0.8)
        t.pose(np.where((z > 0.52) & (z < 0.70), 0.09 - np.abs(((x + z) / 0.36) % 1 - 0.5) * 0.36, 9.0), BLANC_FR * 0.95, 0.75)
        coulures(t, x + 3 * np.sign(y), z * 2, g + 4, 1.0, rouille=0.3)
        salir(t, z, q, g + 5, 0.25, 0.7)
        return t.c

    def lisse(q, flou):
        x, w, _ = q.T
        t = Toile(len(q), BLANC_FR, flou)
        t.pose(np.abs((x / 1.0) % 1 - 0.5) - 0.25, ROUGE_FR)
        t.eclat(0.06 * bruit(q * (4, 12, 1), g + 7))
        t.pose(0.78 - bruit(q * (9, 20, 1), g + 8), METAL * 0.6, 0.7)
        return t.c

    def glace(q, flou):
        u, v, _ = q.T
        h = np.where(v > 0.8, (v - 1.12) / 0.92, (v + 0.30) / 0.60)
        t = Toile(len(q), VITRE * 1.5, flou)
        t.c += (np.array((132, 152, 166), np.float32) / 255 - t.c) * np.clip(0.12 + 0.50 * h, 0, 0.7)[:, None].astype(np.float32)
        d = np.abs(((u * 0.9 + v * 0.55) / 0.62) % 1 - 0.5)
        t.eclat(0.22 * np.clip((0.13 - d) / 0.03, 0, 1) * np.clip(h, 0.2, 1) + 0.05 * bruit(q * (5, 5, 1), g + 40))
        t.c += (np.array((150, 140, 118), np.float32) / 255 - t.c) * np.clip(0.4 - h * 2.0 + 0.2 * bruit(q * (9, 9, 1), g + 41), 0, 0.45)[:, None].astype(np.float32)
        return t.c

    def halte(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), ROUGE_FR, flou)
        t.trait(np.hypot(u, v) - 0.245, BLANC_FR, 0.010, 1.0)
        _, l = texte('HALTE', 0.095, ppm=500, flou=0.002)
        ecrire(t, 'HALTE', 0.095, u, v, -l / 2, -0.035, BLANC_FR, flou=0.002, points=90)
        t.eclat(0.05 * bruit(q * (9, 9, 1), g + 9))
        return t.c

    def enseigne(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), NOIR * 1.3, flou)
        t.trait(boite(u, v, -0.44, 0.44, -0.06, 0.06, 0.008), BLANC_FR, 0.003, 0.9)
        _, l = texte('POSTE DE GARDE', 0.075, ppm=700, flou=0.0015)
        ecrire(t, 'POSTE DE GARDE', 0.075, u, v, -l / 2, -0.028, BLANC_FR, flou=0.0015, points=80)
        return t.c

    def consignes(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), BLANC_FR * 0.98, flou)
        t.pose(-v + 0.15, ROUGE_FR)
        t.trait(boite(u, v, -0.405, 0.405, -0.405, 0.405, 0.01), NOIR, 0.006, 0.9)
        for c, h, z, k in (('STOP', 0.19, 0.215, BLANC_FR), ('POINT DE CONTROLE', 0.053, 0.050, NOIR), ('COUPEZ LE MOTEUR', 0.052, -0.075, NOIR), ('PREPAREZ VOS PAPIERS', 0.045, -0.175, NOIR), ('CONTROLE SANITAIRE', 0.052, -0.30, ROUGE_FR)):
            _, l = texte(c, h, ppm=600, flou=0.002)
            ecrire(t, c, h, u, v, -l / 2, z, k, flou=0.002, points=80)
        t.eclat(0.05 * bruit(q * (6, 6, 1), g + 10))
        coulures(t, u * 2 + 4, v * 2 + 1, g + 11, 0.7)
        return t.c

    def cone(q, flou):
        h, r, a = q.T
        t = Toile(len(q), np.array((214, 86, 24)) / 255, flou)
        t.pose(np.abs(h - 0.26) - 0.055, BLANC_FR)
        t.eclat(0.07 * bruit(np.stack([np.cos(a), np.sin(a), h * 5], 1) * 3.0, g + 12) - 0.2 * np.clip(0.1 - h, 0, 1))
        return t.c

    def details(t, q, flou):
        x, y, z = q.T
        v = (x + y) * 0 + np.where(np.abs(x - GX1) < 0.05, y, x)
        t.trait(np.where((z > 0.2) & (z < 1.08), (v / 0.30 - np.round(v / 0.30)) * 0.30, 9.0), NOIR, 0.005, 0.4)

    return {
        'guerite': peindre_caisse(GUERITE, g + 20, details, boue=(0.1, 0.8), force=0.9), 'dedans-g': gris(np.array((156, 158, 146)) / 255, g + 21, 1.6), 'socle': gris(BETON * 0.9, g + 22, 2.0), 'plancher-g': gris(np.array((98, 92, 82)) / 255, g + 23, 2.4),
        'toit-g': gris(VERT_CE * 0.8, g + 24, 2.2), 'montant-g': gris(GUERITE * 0.92, g + 39, 1.8), 'vitre': glace, 'noir': gris(NOIR * 1.4, g + 26, 1.8), 'bois': peindre_bois_plat, 'papier': gris(np.array((222, 218, 200)) / 255, g + 27), 'galva': gris(METAL * 0.75, g + 28, 2.2),
        'optique-g': gris(np.array((214, 218, 214)) / 255, g + 29), 'feu-orange-g': gris(np.array((0.82, 0.42, 0.10)), g + 30), 'antenne': gris(NOIR * 1.3, g + 31), 'enseigne': enseigne, 'jaune-g': peindre_caisse(JAUNE * 0.95, g + 32, boue=(0.0, 0.5)), 'lisse-g': lisse,
        'fonte-g': gris(np.array((70, 72, 74)) / 255, g + 33, 2.4), 'blanc-g': gris(BLANC_FR * 0.92, g + 34, 1.8), 'halte': halte, 'feu-rouge-g': gris(np.array((178, 30, 24)) / 255, g + 35), 'fer': gris(METAL * 0.55, g + 36, 2.4), 'corde-g': gris(np.array((160, 142, 104)) / 255, g + 37, 2.0),
        'consignes': consignes, 'beton': beton, 'sac': peindre_sac, 'rangs': peindre_rangs(0.122), 'rangs-dessus': peindre_rangs(0.33, -1.5), 'rouge': gris(ROUGE_FR * 0.9, g + 38, 1.4), 'cone-g': cone,
    }


def hasard_(k):
    return hasard(np.array([k, k + 0.3]), 51.0) - 0.5


def peindre_bois_plat(q, flou):
    t = Toile(len(q), np.array((148, 116, 78)) / 255, flou)
    t.eclat(0.10 * bruit(q * (3, 26, 1), 9861) + 0.06 * bruit(q * 14.0, 9862))
    return t.c

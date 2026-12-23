# Énergie et eau d'une base (E-01) : groupe électrogène, mât d'éclairage, point de traitement de l'eau. Importé par
# constructions.py. Ne se lance pas seul.
#
# Formes et dimensions relevées sur des photographies (approchées, à vérifier).
from conteneurs import LINTEAU, ROUGE, SEUIL, VERT_ARMEE, cadre as cadre_conteneur, ferrures, peindre_cadre, peindre_coin, peindre_tole, peindre_toit, toit as toit_conteneur, tole as tole_conteneur
from defenses import peindre_bois
from depots import BLANC, courbe, panneau, peindre_panneau
from engins import *
from toiles import caillebotis, extincteur, jerrican, salir

VERT = VERT_CE * 1.02


def au_modele(n):
    """Les nappes ajoutées depuis la `n`-ième se peignent au point du modèle."""
    for k in range(n, len(NAPPES)):
        NAPPES[k].q = NAPPES[k].P


def pictogramme_eclair(t, x, y, r, ou=1.0):
    """Triangle jaune bordé de noir et son éclair, de demi-hauteur `r`."""
    T = [(-r, -0.75 * r), (r, -0.75 * r), (0.0, r)]
    d = np.where(ou, poly(x, y, T), 9.0)
    t.pose(d - 0.06 * r, NOIR); t.pose(d + 0.06 * r, JAUNE)
    t.pose(np.where(ou, poly(x, y, [(0.10 * r, 0.52 * r), (-0.22 * r, -0.12 * r), (0.02 * r, -0.10 * r)]), 9.0), NOIR)
    t.pose(np.where(ou, poly(x, y, [(-0.10 * r, -0.62 * r), (0.22 * r, 0.02 * r), (-0.04 * r, 0.0)]), 9.0), NOIR)


def cable(P, r=0.018, sorte='cable', n=40):
    tuyau(courbe(P, n), r, sorte, 6, (4, 2), plan='gaine-' + sorte, lisse=True)


def prise(p, sorte):
    """Prise industrielle à clapet, couchée sur le plan `p`."""
    plaque(p, cadre(-0.042, 0.042, -0.05, 0.05, 0.01), 0.022, sorte, plan='socle-prise-' + sorte, c=0.004)
    o, d = p((0, 0.004, 0.02)), p((0, -0.45, 1.0)) - p((0, 0, 0))
    tourne(o, d, [(0, 0.032), (0.055, 0.032), (0.055, 0.037), (0.075, 0.037), (0.08, 0.0)], sorte, 12, 'corps-prise-' + sorte)


# ---------------------------------------------------------------------------
# Groupe électrogène : 3,5 × 1,4 × 1,9 m, insonorisé, sur son berceau.


def groupe_electrogene():
    X, Y, Z0, Z1 = 1.58, 0.60, 0.30, 1.66
    # Berceau : longerons, traverses, fourreaux de fourches, bac de rétention.
    for s in (1, -1):
        poutre((-1.70, s * 0.56, 0.15), (1.70, s * 0.56, 0.15), 0.10, 0.18, 'berceau', plan='longeron-groupe')
        for k in (-1, 1):
            tourne((k * 1.63, s * 0.635, 0.15), (0, s, 0), [(-0.02, 0.05), (0.035, 0.05), (0.045, 0.03), (0.045, 0.0)], 'noir', 10, 'oeil-arrimage')
            pave(repere((k * 1.45, s * 0.56, 0.0)), -0.13, 0.13, -0.09, 0.09, 0.0, 0.06, 'bois', 'bois', plan='cale-groupe')
    for x in (-1.66, -0.55, 0.55, 1.66):
        poutre((x, -0.56, 0.15), (x, 0.56, 0.15), 0.12, 0.16, 'berceau', plan='traverse-groupe')
    # Capotage : bas droit, arêtes de toit abattues, plinthe.
    contour_ = lambda e, r: tour_coupe(X - e, Y - e, r)
    loft([(0.24, contour_(-0.02, 0.05)), (Z0, contour_(-0.02, 0.05))], 'plinthe', plan='plinthe-groupe')
    n = len(NAPPES)
    loft([(Z0, contour_(0, 0.045)), (Z1 - 0.09, contour_(0, 0.045)), (Z1 - 0.02, contour_(0.045, 0.045)), (Z1, contour_(0.11, 0.045))], 'capot', 'capot', plan='capot-groupe', pas=(1, 1))
    au_modele(n)
    # Portes de service en relief, gonds et crémones, ouïes.
    for s in (1, -1):
        f = face((0, s * Y, 0.98), (-s, 0, 0), (0, 0, 1))
        m = lambda C: [(-s * u, v) for u, v in (C if s < 0 else C[::-1])]
        for i, (a, b) in enumerate(((-0.98, -0.18), (-0.14, 0.66))):
            plaque(f, m(cadre(a, b, -0.60, 0.50, 0.03)), 0.016, 'capot', plan=f'porte-groupe{s}{i}', c=0.006, pas=(1, 1))
            for z in (-0.42, 0.32):
                pave(repere((a + 0.02, s * (Y + 0.026), 0.98 + z)), -0.022, 0.022, -0.012, 0.012, -0.06, 0.06, 'noir', 'noir', 'noir', plan='gond-groupe')
            plaque(lambda v, u=b - 0.09: f(np.asarray(v, float) + (-s * u, -0.02, 0.016)), cadre(-0.030, 0.030, -0.075, 0.075, 0.01), 0.010, 'noir', plan='poignee-groupe', creux=(0.008, 0.007))
        # Ouïes d'aspiration sur la première porte, moitié basse.
        g = face((-0.58, s * (Y + 0.016), 0.72), (-s, 0, 0), (0, 0, 1))
        persiennes(g, -0.30, 0.30, -0.24, 0.24, 9, 'capot', e=0.035, plan=f'ouie-groupe{s}')
        # Trappe de remplissage et sa coulure.
        plaque(lambda v: f(np.asarray(v, float) + (-s * 1.20, -0.42, 0)), cadre(-0.13, 0.13, -0.10, 0.10, 0.02), 0.012, 'capot', plan=f'trappe-gazole{s}', c=0.004)
    # Bout avant : radiateur derrière sa grille ; bout arrière : pupitre vitré, prises, bornier.
    persiennes(face((X, 0, 0.94), (0, 1, 0), (0, 0, 1)), -0.44, 0.44, -0.50, 0.48, 16, 'capot', e=0.035, plan='radiateur')
    f = face((-X, 0, 0.98), (0, -1, 0), (0, 0, 1))
    plaque(f, cadre(-0.44, 0.44, 0.02, 0.50, 0.03), 0.022, 'capot', 'pupitre', plan='pupitre', local=0, creux=(0.03, 0.018), pas=(1, 1))
    plaque(f, cadre(-0.44, 0.44, -0.62, -0.02, 0.03), 0.022, 'capot', 'bornier', plan='bornier', local=0, creux=(0.03, 0.016), pas=(1, 1))
    prises = [(-0.28, 'bleu'), (-0.14, 'bleu'), (0.02, 'rouge'), (0.18, 'rouge')]
    for u, c in prises:
        prise(lambda v, u=u: f(np.asarray(v, float) + (u, -0.20, 0.004)), c)
    # Toit : anneau de levage, sortie d'échappement et son chapeau, évent, gyrophare d'alarme.
    pave(repere((0, 0, Z1)), -0.22, 0.22, -0.05, 0.05, 0.0, 0.02, 'noir', 'noir', plan='semelle-levage')
    a = np.linspace(0, math.pi, 9)
    tuyau(np.stack([0.10 * np.cos(a), 0 * a, Z1 + 0.02 + 0.13 * np.sin(a)], 1), 0.022, 'noir', 6, plan='anneau-levage')
    pave(repere((1.08, 0, Z1)), -0.24, 0.24, -0.32, 0.32, 0.0, 0.03, 'noir', 'noir', plan='grille-echappement')
    tourne((1.10, 0.12, Z1), (0, 0, 1), [(0, 0.065), (0.17, 0.065), (0.17, 0.0)], 'echappement', 12, 'pot-groupe')
    n = len(NAPPES)
    tourne((0, 0, 0), (0, 0, 1), [(0, 0.0), (0, 0.078), (0.012, 0.078), (0.016, 0.0)], 'echappement', 12, 'clapet-groupe')
    c, s_ = math.cos(0.7), math.sin(0.7)
    deplacer(n, np.array(((c, 0, s_), (0, 1, 0), (-s_, 0, c))), np.array((1.07, 0.12, Z1 + 0.215)))
    tourne((-1.32, 0.38, Z1), (0, 0, 1), [(0, 0.05), (0.02, 0.05), (0.03, 0.038), (0.09, 0.034), (0.105, 0.0)], 'feu-orange', 12, 'gyrophare')
    # Câbles vers le réseau, bobine lâche au sol, prise de terre, extincteur, jerrican.
    for i, (u, c) in enumerate(prises[::1]):
        o = f((u, -0.20, 0.004)) + (-0.065, 0, -0.035)
        cable([o, o + (-0.05, 0, -0.20), (-1.715 + 0.01 * i, -u * 1.05, 0.05), (-1.70, -u * 0.9 - 0.14, 0.022), (-1.66, -0.64 - 0.012 * i, 0.022 + 0.030 * (i % 2)), (-0.9, -0.67 + 0.012 * i, 0.022), (0.4 + 0.25 * i, -0.665, 0.022)], 0.017, 'cable' if c == 'rouge' else 'cable-bleu', 26)
    barre((-1.70, 0.62, 0.0), (-1.70, 0.62, 0.34), 0.010, 'galva', 6)
    tuyau(courbe([(-1.70, 0.62, 0.30), (-1.72, 0.55, 0.12), (-1.70, 0.50, 0.16)], 8), 0.006, 'terre-elec', 4, plan='tresse')
    g = 9400
    return {
        'capot': peindre_caisse(VERT, g, details_groupe, boue=(0.15, 0.95), force=0.9), 'plinthe': gris(NOIR * 1.5, g + 1, 2.0), 'berceau': gris(NOIR * 1.35, g + 2, 2.0),
        'noir': gris(NOIR * 1.45, g + 3, 1.8), 'ouie': gris(NOIR * 0.6, g + 4, 2.0), 'galva': gris(METAL * 0.72, g + 5, 2.4), 'bois': gris(np.array((132, 104, 72)) / 255, g + 6, 2.4),
        'echappement': peindre_echappement, 'pupitre': peindre_pupitre, 'bornier': peindre_bornier, 'bleu': gris(np.array((36, 84, 150)) / 255, g + 7), 'rouge': gris(np.array((172, 34, 28)) / 255, g + 8),
        'cable': gris(NOIR * 1.3, g + 9, 1.6), 'cable-bleu': gris(NOIR * 1.7, g + 10, 1.6), 'terre-elec': gris(np.array((116, 142, 58)) / 255, g + 11), 'feu-orange': gris(np.array((0.82, 0.42, 0.10)), g + 12),
    }


def tour_coupe(x, y, c):
    """Rectangle de demi-côtés `x`, `y` aux angles abattus de `c`."""
    return [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)]


def details_groupe(t, q, flou):
    x, y, z = q.T
    ou = np.abs(y) > 0.59
    for s in (1, -1):
        o = ou & (y * s > 0)
        u = -s * x
        _, l = texte('120 kVA', 0.13, ppm=500, flou=flou / 2)
        ecrire(t, '120 kVA', 0.13, u, z, -s * 1.10 - l / 2, 1.10, BLANC_FR, o, flou=flou / 2, points=90)
        _, l = texte('GAZOLE', 0.05, ppm=700, flou=flou / 2)
        ecrire(t, 'GAZOLE', 0.05, u, z, -s * 1.20 - l / 2, 0.69, JAUNE, o, flou=flou / 2, points=60)
        pictogramme_eclair(t, u + s * 0.26, z - 1.24, 0.09, o)
        # Gazole renversé sous la trappe.
        t.eclat(np.where(o, -0.45 * np.clip(1 - np.abs(x - 1.20 + 0.02 * bruit(q * 9, 9421)) / 0.07, 0, 1) * np.clip((0.50 - z) / 0.1, 0, 1), 0))
    # Suie autour de l'échappement.
    d = np.hypot(x - 1.10, y - 0.12)
    t.eclat(np.where(z > 1.6, -0.5 * np.exp(-(d / 0.28) ** 2), 0))


def peindre_echappement(q, flou):
    t = Toile(len(q), np.array((104, 82, 66)) / 255, flou)
    t.eclat(0.14 * bruit(q * 14.0, 9425) - 0.5 * np.clip((q[:, 2] - 1.77) / 0.06, 0, 1))
    return t.c


def peindre_pupitre(q, flou):
    """Pupitre : trois cadrans, écran, voyants, arrêt d'urgence. q : voir `plaque`."""
    u, v, _ = q.T
    v = v - 0.26
    t = Toile(len(q), np.array((120, 124, 122)) / 255, flou)
    for a in (-0.29, -0.16, -0.03):
        d = np.hypot(u - a, v - 0.09)
        t.pose(d - 0.052, NOIR); t.pose(d - 0.045, BLANC)
        t.pose(np.where(d < 0.04, np.abs((u - a) * 0.8 - (v - 0.075)) - 0.003, 9.0), NOIR)
    t.pose(boite(u, v, 0.06, 0.25, 0.03, 0.15, 0.01), NOIR); t.pose(boite(u, v, 0.075, 0.235, 0.045, 0.135), np.array((64, 92, 74)) / 255)
    for i, c in enumerate(((0.20, 0.55, 0.24), (0.80, 0.55, 0.12), (0.72, 0.14, 0.10))):
        t.pose(np.hypot(u + 0.30 - 0.06 * i, v + 0.06) - 0.012, np.array(c))
    for i in range(6):
        t.pose(boite(u, v, -0.10 + 0.045 * i, -0.075 + 0.045 * i, -0.085, -0.035, 0.004), NOIR * 1.4)
    d = np.hypot(u - 0.28, v + 0.07)
    t.pose(d - 0.055, JAUNE); t.pose(d - 0.035, ROUGE)
    ecrire(t, 'ARRET D URGENCE', 0.018, u, v, 0.17, -0.185, NOIR, flou=0.0015)
    ecrire(t, 'GROUPE ELECTROGENE  400 V  50 HZ', 0.026, u, v, -0.36, -0.155, NOIR, flou=0.0015)
    t.eclat(0.05 * bruit(q * 12.0, 9427))
    return t.c


def peindre_bornier(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), np.array((104, 108, 106)) / 255, flou)
    v = v + 0.32
    pictogramme_eclair(t, u - 0.33, v - 0.10, 0.055)
    for a, c in ((-0.28, '230 V'), (-0.14, '230 V'), (0.02, '400 V'), (0.18, '400 V')):
        ecrire(t, c, 0.028, u, v, a - 0.038, 0.20, BLANC, flou=0.0015)
    for i in range(7):                                  # disjoncteurs
        t.pose(boite(u, v, -0.34 + 0.075 * i, -0.285 + 0.075 * i, -0.20, -0.08, 0.004), BLANC * 0.9)
        t.pose(boite(u, v, -0.325 + 0.075 * i, -0.30 + 0.075 * i, -0.135, -0.10), NOIR)
    t.eclat(0.05 * bruit(q * 12.0, 9428))
    salir(t, v + 0.25, q, 9429, 0.3, 0.5)
    return t.c


# ---------------------------------------------------------------------------
# Éclairage de périmètre : 2 × 2 × 7 m, groupe sur remorque, mât télescopique, quatre projecteurs à diodes.


def projecteur(o, cap, site):
    """Projecteur à diodes sur sa lyre, tourné vers `cap`, penché de `site` degrés vers le sol."""
    a, b = math.radians(cap), math.radians(site)
    d = np.array((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), -math.sin(b)))
    u = np.array((-math.sin(a), math.cos(a), 0.0))
    v = np.cross(d, u)
    o = np.asarray(o, float)
    f = face(o + d * 0.05, u, v)
    plaque(f, cadre(-0.25, 0.25, -0.17, 0.17, 0.02), 0.05, 'noir', 'diodes', plan='projecteur-diodes', local=0, c=0.008, creux=(0.018, 0.012), pas=(1, 1))
    g = face(o + d * 0.05, -u, v)
    for k in range(9):                                  # ailettes de refroidissement au dos
        x = -0.21 + 0.0525 * k
        pave(lambda p, x=x: g(np.asarray(p, float) + (x, 0, 0)), -0.005, 0.005, -0.15, 0.15, 0.0, 0.06, 'noir', 'noir', plan='ailette-projecteur')
    plaque(g, cadre(-0.25, 0.25, -0.17, 0.17, 0.02), 0.006, 'noir', plan='dos-projecteur', c=0.002, pas=(1, 1))
    for s in (1, -1):
        barre(o + u * s * 0.27 + d * 0.07, o + u * s * 0.27 - d * 0.10 - (0, 0, 0.02), 0.012, 'galva', 5)
    barre(o - u * 0.27 - d * 0.10 - (0, 0, 0.02), o + u * 0.27 - d * 0.10 - (0, 0, 0.02), 0.014, 'galva', 5, (1, 1))


def eclairage_perimetre():
    H = 6.62
    # Châssis de remorque : longerons, timon, anneau, roue jockey, stabilisateurs déployés.
    for s in (1, -1):
        poutre((-0.70, s * 0.36, 0.40), (0.62, s * 0.36, 0.40), 0.06, 0.09, 'berceau', plan='longeron-mat')
        poutre((0.58, s * 0.36, 0.40), (0.92, 0.0, 0.40), 0.05, 0.08, 'berceau', plan='timon-mat')
        roue(-0.05, s * 0.66, 0.29, 0.17, 0.17, s, 32, 0.03, 0.03, 'roue-mat', rm=0.05)
        garde_boue(-0.05, 0.29, 0.345, 15, 165, s, 0.56, 0.76, 'aile', joue=0.03)
        for k in (-1, 1):
            a = np.array((k * 0.62 - 0.02, s * 0.40, 0.40))
            b = np.array((k * 0.90, s * 0.90, 0.40))
            poutre(a, b, 0.055, 0.055, 'berceau', plan='bras-stabilisateur')
            barre((*b[:2], 0.05), (*b[:2], 0.62), 0.024, 'galva', 8, (1, 2))
            tourne((*b[:2], 0.0), (0, 0, 1), [(0, 0.0), (0, 0.095), (0.012, 0.095), (0.03, 0.04), (0.06, 0.03)], 'galva', 12, 'patin-mat')
            barre((b[0], b[1], 0.62), (b[0] - k * 0.09, b[1], 0.62), 0.009, 'galva', 5)
            barre((b[0] - k * 0.09, b[1], 0.60), (b[0] - k * 0.09, b[1], 0.70), 0.012, 'noir', 5)
    poutre((-0.70, -0.36, 0.40), (-0.70, 0.36, 0.40), 0.06, 0.09, 'berceau', plan='traverse-mat')
    barre((-0.05, -0.60, 0.29), (-0.05, 0.60, 0.29), 0.03, 'noir', 8)
    tourne((0.92, 0.0, 0.40), (0, 0, 1), [(-0.03, 0.035), (-0.03, 0.06), (0.03, 0.06), (0.03, 0.035), (-0.03, 0.035)], 'noir', 12, 'anneau-timon')
    barre((0.76, 0.0, 0.12), (0.76, 0.0, 0.72), 0.024, 'galva', 8, (1, 2))
    tourne((0.76, -0.03, 0.09), (0, 1, 0), [(0, 0.0), (0, 0.09), (0.06, 0.09), (0.06, 0.0)], 'noir', 14, 'roue-jockey')
    # Capot du groupe, porte et ouïes, échappement, coffret.
    n = len(NAPPES)
    c = lambda e, r=0.05: [(x - 0.12, y) for x, y in tour_coupe(0.60 - e, 0.42 - e, r)]
    loft([(0.45, c(0)), (1.02, c(0)), (1.10, c(0.03)), (1.14, c(0.10))], 'capot', 'capot', plan='capot-mat', pas=(1, 1))
    au_modele(n)
    for s in (1, -1):
        f = face((-0.12, s * 0.42, 0.75), (-s, 0, 0), (0, 0, 1))
        plaque(f, cadre(-0.47, 0.47, -0.24, 0.26, 0.03), 0.012, 'capot', plan=f'porte-mat{s}', c=0.004, pas=(1, 1))
        persiennes(lambda p: f(np.asarray(p, float) + (0.0, 0.0, 0.012)), *((-0.38, -0.04) if s > 0 else (0.04, 0.38)), -0.18, 0.06, 6, 'capot', e=0.028, plan=f'ouie-mat{s}')
        plaque(lambda p: f(np.asarray(p, float) + (s * 0.30, 0.12, 0.012)), cadre(-0.025, 0.025, -0.05, 0.05, 0.008), 0.008, 'noir', plan='loquet-mat')
    plaque(face((-0.72, 0, 0.78), (0, -1, 0), (0, 0, 1)), cadre(-0.30, 0.30, -0.18, 0.20, 0.02), 0.02, 'capot', 'coffret', plan='coffret-mat', local=0, creux=(0.02, 0.014), pas=(1, 1))
    for y in (-0.33, 0.33):
        feu(face((-0.70, y * 1.06, 0.44), (0, -1, 0), (0, 0, 1)), cadre(-0.055, 0.055, -0.035, 0.035, 0.008), 'feu-rouge', miroir=False, plan='feu-mat')
    barre((-0.50, 0.22, 1.12), (-0.50, 0.22, 1.30), 0.028, 'echappement', 10, (1, 2))
    # Mât : pied, quatre éléments emboîtés, colliers, câble de levage, treuil à main.
    x = 0.56
    pave(repere((x, 0, 0.44)), -0.09, 0.09, -0.09, 0.09, 0.0, 0.05, 'noir', 'noir', plan='pied-mat')
    z = (0.46, 2.10, 3.68, 5.20, H)
    for i, (a, b) in enumerate(zip(z, z[1:])):
        l = 0.12 - 0.022 * i
        poutre((x, 0, a - (0.06 if i else 0)), (x, 0, b), l, l, 'mat', haut=(1, 0, 0), plan=f'mat-{i}')
        if i < 3:
            poutre((x, 0, b - 0.10), (x, 0, b), l + 0.022, l + 0.022, 'noir', haut=(1, 0, 0), plan=f'collier-mat{i}')
            barre((x + 0.07, 0, b - 0.05), (x + 0.10, 0, b - 0.05), 0.022, 'noir', 8)
    tuyau([(x + 0.085, 0.0, 1.02), (x + 0.082, 0.0, 2.05), (x + 0.062, 0, 3.62), (x + 0.05, 0, 5.15)], 0.005, 'galva', 3, plan='cable-mat')
    tourne((x + 0.07, -0.07, 0.98), (0, 1, 0), [(0, 0.0), (0, 0.075), (0.012, 0.075), (0.012, 0.045), (0.128, 0.045), (0.128, 0.075), (0.14, 0.075), (0.14, 0.0)], 'galva', 14, 'treuil-mat')
    barre((x + 0.07, 0.07, 0.98), (x + 0.07, 0.16, 0.98), 0.010, 'galva', 5)
    barre((x + 0.07, 0.15, 0.98), (x + 0.07, 0.15, 1.17), 0.009, 'galva', 5)
    barre((x + 0.07, 0.14, 1.17), (x + 0.07, 0.24, 1.17), 0.014, 'noir', 6)
    # Câble électrique en spirale autour du mât.
    a = np.linspace(0, 1, 150)
    tours = 2 * math.pi * 17
    tuyau(np.stack([x + 0.088 * np.cos(tours * a), 0.088 * np.sin(tours * a), 1.35 + (H - 1.45) * a ** 0.94], 1), 0.010, 'cable', 4, (5, 2), lisse=True)
    # Tête : deux traverses, quatre projecteurs, anémomètre, paratonnerre.
    for dz in (0.0, 0.46):
        poutre((x, -0.40, H - 0.06 + dz * 0.7), (x, 0.40, H - 0.06 + dz * 0.7), 0.05, 0.05, 'mat', plan='traverse-tete')
        for s in (1, -1):
            projecteur((x + 0.12, s * 0.30, H - 0.20 + dz * 0.75), s * (22 if dz else 10), 34 - 14 * (dz > 0))
    poutre((x, 0, H - 0.1), (x, 0, H + 0.36), 0.05, 0.05, 'mat', haut=(1, 0, 0), plan='potence-tete')
    barre((x, 0, H + 0.34), (x, 0, H + 0.40), 0.008, 'galva', 5)
    # Haubans, du deuxième collier aux stabilisateurs.
    for k in (-1, 1):
        for s in (1, -1):
            tuyau([(x, 0, 3.62), (k * 0.90, s * 0.90, 0.66)], 0.0045, 'galva', 3, (1, 1), plan='hauban')
    cable([(-0.74, 0.10, 0.62), (-0.86, 0.12, 0.40), (-0.93, 0.18, 0.05), (-0.95, 0.55, 0.018), (-0.80, 0.80, 0.018), (-0.96, 0.95, 0.018)], 0.012, 'cable', 20)
    g = 9450

    def capot(t, q, flou):
        x, y, z = q.T
        ou = np.abs(y) > 0.41
        for s in (1, -1):
            o = ou & (y * s > 0)
            pictogramme_eclair(t, -s * x, z - 0.90, 0.055, o)
        t.pose(np.where(np.abs(x + 0.12) > 0.60 - 0.055, np.abs(z - 0.55) - 0.03, 9.0), JAUNE * 0.95, 0.85)
        t.eclat(np.where(z > 1.09, -0.5 * np.exp(-(np.hypot(x + 0.5, y - 0.22) / 0.16) ** 2), 0))

    def diodes(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), np.array((206, 210, 206)) / 255, flou)
        a, b = np.abs((u / 0.058) % 1 - 0.5) * 0.058, np.abs((v / 0.058) % 1 - 0.5) * 0.058
        t.pose(np.minimum(a, b) - 0.004, METAL * 0.6)
        d = np.hypot(0.029 - a, 0.029 - b)
        t.pose(d - 0.013, np.array((248, 244, 208)) / 255); t.trait(d - 0.015, METAL * 0.5, 0.003, 0.6)
        return t.c

    def coffret(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), np.array((112, 116, 114)) / 255, flou)
        pictogramme_eclair(t, u + 0.19, v - 0.05, 0.06)
        for i in range(4):
            t.pose(boite(u, v, -0.06 + 0.08 * i, -0.01 + 0.08 * i, 0.02, 0.10, 0.005), NOIR * 1.2)
            t.pose(np.hypot(u + 0.035 - 0.08 * i, v - 0.13) - 0.010, np.array((0.22, 0.58, 0.26)))
        d = np.hypot(u - 0.18, v + 0.09)
        t.pose(d - 0.045, JAUNE); t.pose(d - 0.028, ROUGE)
        ecrire(t, 'PROJECTEURS', 0.024, u, v, -0.10, -0.07, BLANC, flou=0.0015)
        t.eclat(0.05 * bruit(q * 12.0, 9461))
        return t.c

    return {
        **communs(VERT, g, 0.29, 0.17, 0.17, jante=NOIR * 2.6, rb=0.09, boulons=5, rm=0.05),
        'capot': peindre_caisse(VERT, g + 1, capot, boue=(0.3, 0.8), force=0.8), 'berceau': gris(NOIR * 1.4, g + 2, 2.0), 'noir': gris(NOIR * 1.4, g + 3, 1.8),
        'mat': gris(METAL * 0.80, g + 4, 2.0), 'diodes': diodes, 'coffret': coffret, 'cable': gris(NOIR * 1.3, g + 5, 1.6), 'echappement': gris(np.array((104, 82, 66)) / 255, g + 6, 2.0), 'ouie': gris(NOIR * 0.6, g + 7, 2.0),
    }


# ---------------------------------------------------------------------------
# Point de traitement de l'eau : 8 × 5 × 2,6 m, station d'osmose en conteneur de 10 pieds, deux cuves souples, une
# rampe de puisage.


GRIS_CLAIR = np.array((178, 182, 178)) / 255
BLEU_EAU = np.array((44, 92, 128)) / 255
TOILE_CUVE = np.array((58, 96, 116)) / 255


def cuve(x, y, r, h, ouverte):
    """Cuve souple autoportante : jupe évasée, collier flottant, l'eau ou un couvercle de toile."""
    z = np.array([0.0, 0.04, 0.22, 0.48, 0.76, h - 0.10, h - 0.04])
    k = np.array([0.95, 1.0, 1.02, 0.97, 0.88, 0.76, 0.72])
    a = np.linspace(0, 2 * math.pi, 33)
    pli = 1 + 0.012 * np.cos(a * 8)[None] * np.clip(1 - z / h, 0, 1)[:, None]
    R = r * 0.97 * k[:, None] * pli
    P = np.stack([x + R * np.cos(a), y + R * np.sin(a), np.repeat(z[:, None], 33, 1)], 2)
    peau(P, 'jupe-cuve', 'jupe-cuve', (2, 2), q=np.stack(np.broadcast_arrays(a[None], z[:, None], 0.0), 2), lisse=True)
    rc = r * 0.97 * 0.70
    c = np.stack([x + rc * np.cos(a), y + rc * np.sin(a), 0 * a + h - 0.06], 1)
    c[-1] = c[1] * 0.12 + c[0] * 0.88                   # les bouts se recouvrent
    tuyau(c, 0.075, 'collier', 8, (4, 2), plan='collier-cuve', bouts=False, lisse=True)
    m = np.linspace(0, 1, 5)
    Z = (h - 0.17 if ouverte else h + 0.02) + (0.0 if ouverte else 0.05) * (1 - m ** 2)
    D = np.stack([x + (rc * m[:, None]) * np.cos(a), y + (rc * m[:, None]) * np.sin(a), np.repeat(np.broadcast_to(Z, (5,))[:, None], 33, 1)], 2)
    nappe(D, D[..., :2] - (x, y), 'eau-cuve' if ouverte else 'couvercle-cuve', 'eau' if ouverte else 'couvercle', (0, 0, 1), (4, 2), q=D - (x, y, 0))
    if ouverte:                                         # dedans du collier jusqu'à l'eau
        nappe(np.stack([np.concatenate([c[:, :2] * 1.0, np.full((33, 1), e)], 1) for e in (h - 0.18, h - 0.04)]), np.stack([np.stack([a * rc, 0 * a + e], 1) for e in (0, 0.14)]), 'dedans-cuve', 'jupe-cuve', np.repeat([[x, y, h - 0.1]], 2, 0) + np.array([[0, 0, 0], [0, 0, 0]]), (0, 0), q=np.stack([np.stack([a, 0 * a + e, 0 * a + 1], 1) for e in (0.5, 0.6)]))
        inverser(1)
    for b in np.arange(8) * math.pi / 4 + 0.2:          # poignées de sangle
        p = lambda t, e, w: (x + (r * (0.97 * np.interp(t, z, k)) + e) * math.cos(b + w), y + (r * (0.97 * np.interp(t, z, k)) + e) * math.sin(b + w), t)
        tuyau([p(0.50, 0.0, -0.06), p(0.47, 0.035, -0.03), p(0.47, 0.035, 0.03), p(0.50, 0.0, 0.06)], 0.010, 'sangle', 4, plan='poignee-cuve')


def bidon(x, y, z, sorte='bidon'):
    bloc(x - 0.13, x + 0.13, y - 0.11, y + 0.11, z, z + 0.30, sorte, sorte, plan='bidon', pas=(0, 0))
    barre((x - 0.06, y, z + 0.30), (x - 0.06, y, z + 0.345), 0.028, 'bleu', 8)
    tuyau([(x + 0.01, y, z + 0.30), (x + 0.03, y, z + 0.35), (x + 0.10, y, z + 0.35), (x + 0.12, y, z + 0.30)], 0.014, sorte, 4, plan='anse-bidon')


def robinet(x, y, z):
    """Robinet à boisseau, bec vers le sol."""
    barre((x, y, z), (x, y - 0.10, z), 0.017, 'laiton', 8)
    tuyau([(x, y - 0.08, z), (x, y - 0.15, z - 0.01), (x, y - 0.17, z - 0.09)], 0.015, 'laiton', 6, plan='bec-robinet')
    poutre((x, y - 0.06, z + 0.045), (x + 0.075, y - 0.06, z + 0.06), 0.022, 0.008, 'bleu', plan='manette')
    barre((x, y - 0.06, z), (x, y - 0.06, z + 0.045), 0.009, 'laiton', 5)


def point_traitement_eau():
    X0, X1, Y0, Y1 = -3.96, -0.97, 0.02, 2.44
    cadre_conteneur(X0, X1, Y0, Y1); toit_conteneur(X0, X1, Y0, Y1)
    e = 0.05
    for k, (o, u, l) in enumerate((((X1 - e, Y0), (0, 1), Y1 - Y0), ((X1, Y1 - e), (-1, 0), X1 - X0), ((X0 + e, Y1), (0, -1), Y1 - Y0))):
        tole_conteneur(o, u, 0.1, l - 0.1, SEUIL, LINTEAU, k + 1, f'tole-eau-{k % 2}')
    # Dedans : parois lisses, plancher, plafond et sa réglette.
    a, b, c, d = X0 + 0.10, X1 - 0.10, Y0 + 0.02, Y1 - 0.10
    z0, z1 = 0.17, 2.47
    quad((a, d, z0), (b, d, z0), (b, d, z1), (a, d, z1), (0, -1, 0), 'dedans', plan='fond-dedans')
    for x, s in ((a, 1), (b, -1)):
        quad((x, c, z0), (x, d, z0), (x, d, z1), (x, c, z1), (s, 0, 0), 'dedans', plan='bout-dedans')
    quad((a, c, z0), (b, c, z0), (b, d, z0), (a, d, z0), (0, 0, 1), 'plancher', plan='plancher')
    quad((a, c, z1), (b, c, z1), (b, d, z1), (a, d, z1), (0, 0, -1), 'dedans', plan='plafond', densite=0.4, pas=(0, 0))
    poutre((a + 0.4, 1.0, z1 - 0.04), (b - 0.4, 1.0, z1 - 0.04), 0.14, 0.05, 'lampe', plan='reglette')
    # Auvent : le panneau du flanc relevé, sur deux béquilles ; marchepied.
    f = repere(((X0 + X1) / 2, Y0 + 0.02, 2.50), 0, -8)
    pave(f, -1.38, 1.38, -1.62, 0.0, 0.0, 0.05, 'auvent', 'auvent', 'dedans-auvent', plan='auvent', pas=(1, 1))
    for x in (X0 + 0.22, X1 - 0.22):
        barre((x, Y0 + 0.02, 1.70), f((x - (X0 + X1) / 2, -1.40, 0.0)), 0.018, 'galva', 6, (1, 2))
    pave(repere((-2.45, -0.20, 0.0)), -0.45, 0.45, -0.20, 0.18, 0.0, 0.09, 'galva', 'caillebotis-eau', plan='marchepied', pas=(1, 1))
    # Préfiltres à sable : deux bouteilles et leurs têtes, à gauche.
    for i, x in enumerate((-3.52, -3.02)):
        tourne((x, 1.45, z0), (0, 0, 1), [(0, 0.0), (0, 0.17), (0.05, 0.20), (0.10, 0.215), (1.20, 0.215), (1.33, 0.16), (1.38, 0.07), (1.45, 0.07), (1.47, 0.11), (1.62, 0.11), (1.65, 0.06), (1.65, 0.0)], 'bouteille', 16, 'bouteille-filtre', (1, 2))
        barre((x, 1.45, z0 + 1.52), (x, 1.16, z0 + 1.52), 0.035, 'bleu', 8, (1, 2))
        barre((x, 1.16, z0 + 1.52), (x, 1.16, z0 + 0.22), 0.035, 'bleu', 8, (1, 2))
    barre((-3.62, 1.16, z0 + 0.22), (-1.55, 1.16, z0 + 0.22), 0.042, 'bleu', 8, (1, 2))
    # Pompe haute pression, son moteur.
    tourne((-3.70, 0.62, z0 + 0.24), (1, 0, 0), [(0, 0.0), (0, 0.10), (0.03, 0.135), (0.36, 0.135), (0.38, 0.10), (0.44, 0.10), (0.44, 0.16), (0.48, 0.16), (0.52, 0.11), (0.70, 0.11), (0.74, 0.07), (0.74, 0.0)], 'pompe', 16, 'pompe-eau', (1, 2))
    for x in (-3.55, -3.14):
        pave(repere((x, 0.62, z0)), -0.05, 0.05, -0.13, 0.13, 0.0, 0.13, 'noir', 'noir', plan='pied-pompe')
    tuyau(courbe([(-3.10, 0.62, z0 + 0.33), (-3.10, 0.66, z0 + 0.62), (-2.90, 0.90, z0 + 0.80), (-2.62, 1.16, z0 + 0.80)], 12), 0.030, 'galva', 8, (2, 2), plan='refoulement', lisse=True)
    # Membranes : huit tubes couchés dans leur bâti.
    for x in (-2.62, -1.42):
        for y in (1.05, 1.62):
            poutre((x, y, z0), (x, y, 2.16), 0.05, 0.05, 'galva', haut=(1, 0, 0), plan='bati-membranes', pas=(1, 1))
    for i in range(5):
        z = z0 + 0.62 + 0.29 * i
        for y in (1.20, 1.48):
            tourne((-2.76, y, z), (1, 0, 0), [(0, 0.0), (0, 0.075), (0.03, 0.112), (0.09, 0.112), (0.095, 0.10), (1.40, 0.10), (1.405, 0.112), (1.46, 0.112), (1.49, 0.075), (1.49, 0.0)], 'membrane', 14, 'membrane', (1, 2), peint=True)
        for x in (-2.62, -1.42):
            poutre((x, 1.02, z - 0.125), (x, 1.66, z - 0.125), 0.04, 0.03, 'galva', plan='berceau-membrane')
        if i < 4:
            s = 1 if i % 2 else -1
            m = -2.02
            tuyau([(m + s * 0.74, 1.20, z), (m + s * 0.84, 1.20, z + 0.05), (m + s * 0.84, 1.20, z + 0.24), (m + s * 0.74, 1.20, z + 0.29)], 0.022, 'galva', 6, plan='coude-membrane', lisse=True)
    # Armoire de commande, à droite ; dosage : bidons et leur tuyau.
    pave(repere((-1.24, 0.62, 0.62)), -0.16, 0.16, -0.34, 0.34, 0.0, 1.10, 'armoire-eau', 'armoire-eau', 'armoire-eau', plan='armoire-eau', pas=(1, 1))
    plaque(face((-1.40, 0.62, 1.20), (0, -1, 0), (0, 0, 1)), cadre(-0.29, 0.29, -0.46, 0.46, 0.02), 0.015, 'armoire-eau', 'synoptique', plan='synoptique', local=0, pas=(1, 1))
    for i, (x, y) in enumerate(((-1.30, 0.32), (-1.30, 0.62), (-1.62, 0.40))):
        bidon(x, y, z0)
    # Aspiration : tuyau armé vers la rivière, crépine et flotteur.
    tuyau(courbe([(-3.70, 0.62, z0 + 0.24), (-3.72, 0.10, z0 + 0.20), (-3.70, -0.35, 0.10), (-3.55, -1.10, 0.06), (-3.00, -1.75, 0.06), (-2.20, -1.95, 0.06), (-1.55, -2.10, 0.07)], 30), 0.052, 'arme', 10, (3, 2), plan='aspiration', lisse=True)
    tourne((-1.55, -2.10, 0.09), (1, -0.18, 0), [(0, 0.0), (0, 0.06), (0.04, 0.085), (0.36, 0.085), (0.40, 0.06), (0.40, 0.0)], 'crepine', 14, 'crepine', peint=True)
    # Eau traitée : du conteneur aux cuves, puis à la rampe.
    cuve(0.72, 1.36, 1.0, 1.22, False); cuve(2.86, 1.36, 1.0, 1.22, True)
    tuyau(courbe([(-1.58, 1.16, z0 + 0.22), (-1.52, 0.70, z0 + 0.20), (-1.46, 0.02, z0 + 0.06), (-1.10, -0.28, 0.05), (-0.45, 0.10, 0.05), (-0.36, 0.70, 0.20), (-0.27, 1.05, 0.30)], 26), 0.034, 'tuyau-bleu', 8, (3, 2), plan='refoulement-cuve', lisse=True)
    tuyau([(1.68, 1.36, 0.24), (1.90, 1.36, 0.24)], 0.045, 'galva', 8, (1, 2), plan='liaison-cuves')
    tuyau(courbe([(2.86, 0.38, 0.22), (2.86, 0.10, 0.16), (2.70, -0.30, 0.05), (2.10, -0.62, 0.05), (1.42, -0.62, 0.06), (1.08, -0.76, 0.13), (0.82, -0.78, 0.21)], 24), 0.034, 'tuyau-bleu', 8, (3, 2), plan='depart-rampe', lisse=True)
    # Surpresseur.
    pave(repere((0.62, -0.78, 0.0)), -0.32, 0.32, -0.20, 0.20, 0.0, 0.05, 'noir', 'noir', plan='semelle-pompe', pas=(1, 1))
    tourne((0.36, -0.78, 0.22), (1, 0, 0), [(0, 0.0), (0, 0.09), (0.03, 0.12), (0.28, 0.12), (0.30, 0.09), (0.34, 0.15), (0.42, 0.15), (0.48, 0.05), (0.48, 0.0)], 'pompe', 14, 'surpresseur', (1, 2))
    tuyau(courbe([(0.74, -0.78, 0.34), (0.74, -0.80, 0.60), (0.80, -1.10, 0.92), (0.92, -1.42, 1.0)], 12), 0.026, 'tuyau-bleu', 8, (2, 2), plan='montee-rampe', lisse=True)
    # Rampe de puisage, ses tréteaux, ses robinets, le caillebotis et les jerricans.
    barre((0.86, -1.46, 1.0), (3.56, -1.46, 1.0), 0.032, 'galva', 10, (1, 2))
    for x in (1.0, 3.42):
        for s in (1, -1):
            barre((x, -1.46 + s * 0.02, 1.02), (x, -1.46 + s * 0.30, 0.0), 0.022, 'galva', 6, (1, 2))
        barre((x, -1.62, 0.45), (x, -1.30, 0.45), 0.014, 'galva', 5)
    for x in np.linspace(1.24, 3.18, 5):
        robinet(x, -1.46, 1.0)
    caillebotis(1.02, 3.42, -2.12, -1.52, 'longeron')
    for i, x in enumerate((1.24, 1.725, 2.21, 2.95, 3.18, 3.62, 3.62)):
        jerrican(x, (-1.72, -1.72, -1.72, -1.80, -1.80, -1.75, -1.30)[i], 'jerrican-eau', 0.066 if i < 5 else 0.0)
    panneau(3.72, -0.55, -60, 'panneau-eau', 1.65)
    extincteur(-0.80, 0.32, 0.55)
    g = 9500

    def panneau_eau(q, flou):
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = peindre_panneau((('EAU POTABLE', 0.062, 0.085, 0.235), ('NE PAS SOUILLER', 0.036, 0.155, 0.11)))(q, flou)
        a, z = q[:, 0] - 0.35, q[:, 1] - 0.52
        d = np.minimum(np.hypot(a, z + 0.05) - 0.10, poly(a, z, [(-0.088, -0.005), (0.088, -0.005), (0.0, 0.19)]))
        t.pose(d, BLEU_EAU * 1.15)
        t.pose(np.where(d < -0.02, np.abs(np.hypot(a, z + 0.05) - 0.065) + np.where(a < -0.01, 0, 9.0) - 0.008, 9.0), BLANC)
        return t.c

    def jupe(q, flou):
        a, z, k = q.T
        t = Toile(len(q), TOILE_CUVE, flou)
        p = np.stack([np.cos(a) * 1.1, np.sin(a) * 1.1, z], 1)
        t.eclat(0.08 * bruit(p * 1.7, 9511) + 0.05 * bruit(p * 8.0, 9512))
        u = (a / (math.pi / 4) - np.round(a / (math.pi / 4))) * math.pi / 4
        t.trait(np.abs(u) - 0.014, TOILE_CUVE * 0.55, 0.006, 0.7)
        t.trait(z - 0.76, TOILE_CUVE * 0.55, 0.008, 0.6)
        for b in (0.4, 2.0, 3.6, 5.2):
            ecrire(t, 'EAU 1 500 L', 0.13, (np.mod(a - b + math.pi, 2 * math.pi) - math.pi) * 0.93, z, -0.40, 0.55, BLANC, np.where(k < 0.5, 0.9, 0.0), flou=0.003)
        coulures(t, a * 1.0, z, 9513, 0.7, rouille=0.0)
        salir(t, z, p, 9514, 0.3, 0.6)
        return t.c

    def eau(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), np.array((58, 104, 116)) / 255, flou)
        p = np.stack([x, y, 0 * x], 1)
        t.eclat(0.10 * bruit(p * 2.2, 9516) + 0.06 * bruit(p * (9, 4, 1), 9517) + 0.22 * np.clip((x + y) * 0.6, -0.5, 0.5))
        return t.c

    def couvercle(q, flou):
        x, y, _ = q.T
        t = Toile(len(q), TOILE_CUVE * 0.85, flou)
        p = np.stack([x, y, 0 * x], 1)
        a = np.arctan2(y, x)
        t.eclat(0.10 * bruit(p * 2.0, 9518) + 0.08 * np.cos(a * 16) * np.hypot(x, y) + 0.05 * bruit(p * 9.0, 9519))
        t.pose(np.hypot(x, y) - 0.09, NOIR * 1.6); t.trait(np.hypot(x, y) - 0.10, METAL, 0.008, 0.6)
        return t.c

    def membrane(q, flou):
        h, r, a = q.T
        t = Toile(len(q), np.array((214, 216, 208)) / 255, flou)
        t.pose(np.minimum(h - 0.092, 1.398 - h), BLEU_EAU)
        t.pose(np.where(r > 0.09, np.abs(np.abs(h - 0.745) - 0.36) - 0.02, 9.0), METAL * 0.6)
        t.eclat(0.05 * bruit(np.stack([h * 3, np.cos(a), np.sin(a)], 1) * 4.0, 9521))
        return t.c

    def crepine(q, flou):
        h, r, a = q.T
        t = Toile(len(q), METAL * 0.85, flou)
        x, y = np.abs((h / 0.03) % 1 - 0.5) * 0.03, np.abs((a / 0.35) % 1 - 0.5) * 0.35 * 0.085
        t.pose(np.where((h > 0.05) & (h < 0.35), np.hypot(x, y) - 0.008, 9.0), NOIR)
        return t.c

    def plancher(q, flou):
        t = Toile(len(q), np.array((92, 94, 90)) / 255, flou)
        x, y, _ = q.T
        a, b = (x + y) / 0.07, (x - y) / 0.07
        t.eclat(0.12 * (np.maximum(np.abs(a % 1 - 0.5), np.abs(b % 1 - 0.5)) > 0.42) + 0.10 * bruit(q * 3.0, 9523))
        t.eclat(-0.35 * np.clip(bruit(q * 1.4, 9524), 0, 1))
        return t.c

    def dedans(q, flou):
        x, y, z = q.T
        t = Toile(len(q), GRIS_CLAIR, flou)
        t.eclat(0.04 * bruit(q * 1.2, 9526) + 0.03 * bruit(q * 9.0, 9527))
        t.trait((x / 0.9 - np.round(x / 0.9)) * 0.9, JOINT, 0.006, 0.4)
        return t.c

    def synoptique(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), np.array((188, 192, 188)) / 255, flou)
        t.trait(boite(u, v, -0.26, 0.26, -0.43, 0.43, 0.01), NOIR, 0.004, 0.6)
        t.pose(boite(u, v, -0.20, 0.10, 0.16, 0.36, 0.01), NOIR); t.pose(boite(u, v, -0.185, 0.085, 0.175, 0.345), np.array((52, 100, 120)) / 255)
        t.trait(np.where(boite(u, v, -0.18, 0.08, 0.18, 0.34) < 0, v - 0.26 - 0.03 * np.sin(u * 60), 9.0), np.array((160, 220, 200)) / 255, 0.004, 0.9)
        for i in range(3):
            d = np.hypot(u + 0.16 - 0.15 * i, v - 0.04)
            t.pose(d - 0.055, NOIR); t.pose(d - 0.047, BLANC); t.pose(np.where(d < 0.042, np.abs(u + 0.16 - 0.15 * i + (v - 0.04) * 0.7) - 0.003, 9.0), ROUGE)
        for i, k in enumerate(((0.20, 0.55, 0.24), (0.20, 0.55, 0.24), (0.80, 0.55, 0.12), (0.72, 0.14, 0.10))):
            t.pose(np.hypot(u + 0.18 - 0.08 * i, v + 0.10) - 0.018, np.array(k))
        d = np.hypot(u - 0.18, v + 0.12)
        t.pose(d - 0.05, JAUNE); t.pose(d - 0.032, ROUGE)
        ecrire(t, 'OSMOSEUR', 0.045, u, v, -0.21, -0.27, NOIR, flou=0.0015)
        ecrire(t, '2 500 L/H', 0.035, u, v, -0.21, -0.35, NOIR, flou=0.0015)
        pictogramme_eclair(t, u - 0.17, v + 0.32, 0.05)
        return t.c

    vert = VERT_ARMEE
    return {
        **ferrures(), 'tole': peindre_tole(vert, g, textes=((3, 'EAU', 0.42, 0.62, 1.32), (1, 'TRAITEMENT', 0.17, 0.42, 1.62), (1, 'DE L EAU', 0.17, 0.62, 1.36), (2, 'TRAITEMENT DE L EAU', 0.20, 0.30, 1.45))),
        'cadre': peindre_cadre(vert, g + 10), 'coin': peindre_coin(vert, g + 20), 'toit': peindre_toit(vert, g + 25), 'auvent': gris(vert, g + 30, 2.0), 'dedans-auvent': dedans, 'dedans': dedans, 'plancher': plancher,
        'lampe': gris(np.array((236, 236, 220)) / 255, g + 31), 'caillebotis-eau': gris(METAL * 0.6, g + 32, 3.0), 'bouteille': gris(np.array((70, 104, 124)) / 255, g + 33, 1.6), 'bleu': gris(BLEU_EAU * 1.1, g + 34, 1.4),
        'pompe': gris(np.array((52, 92, 84)) / 255, g + 35, 2.0), 'membrane': membrane, 'armoire-eau': gris(np.array((160, 164, 160)) / 255, g + 36, 1.2), 'synoptique': synoptique, 'bidon': gris(np.array((204, 206, 198)) / 255, g + 37, 1.2),
        'arme': peindre_arme, 'crepine': crepine, 'jupe-cuve': jupe, 'collier': gris(np.array((176, 96, 40)) / 255, g + 38, 1.6), 'eau': eau, 'couvercle': couvercle, 'sangle': gris(NOIR * 1.8, g + 39), 'tuyau-bleu': gris(BLEU_EAU * 0.95, g + 40, 1.6),
        'laiton': gris(np.array((168, 134, 66)) / 255, g + 41, 1.6), 'planche': peindre_bois(np.array((150, 118, 80)) / 255, g + 42), 'jerrican-eau': gris(np.array((150, 136, 100)) / 255, g + 43, 1.6), 'metal': gris(METAL * 0.7, g + 44),
        'panneau-eau': panneau_eau, 'rouge': gris(ROUGE, g + 45, 1.4),
    }


def peindre_arme(q, flou):
    """Tuyau d'aspiration annelé : la spirale rigide sous la gomme."""
    t = Toile(len(q), np.array((62, 74, 66)) / 255, flou)
    x, y, z = q.T
    t.eclat(0.14 * np.sin((x * 0.8 + y * 1.1) * 2 * math.pi / 0.05) + 0.06 * bruit(q * 5.0, 9531))
    return t.c

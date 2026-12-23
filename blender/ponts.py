# Franchissement (E-01) : travures d'assaut du SPRAT posées bout à bout, module de pont flottant à l'eau (PFM déplié).
# Importé par constructions.py. Ne se lance pas seul.
#
# Le pont d'assaut s'appuie au sol par ses deux bouts ; l'origine du pont flottant est à la flottaison, et ses modules se
# posent bout à bout le long de X. Dimensions relevées sur des photographies (approchées, à vérifier).
from colis import coque as bahut
from engins import *
from pfm import prisme
from sprat import details_travure, peindre_tablier, voie

DEMI_MODULE = 5.0
PONT = 0.42                                             # tablier du pont flottant, au-dessus de l'eau
FOND = -0.45


def pastille_de_classe(classe, r):
    """Panneau rond de la classe d'un pont : jaune, bord et nombre noirs, peint en (u, v)."""
    _, l = texte(classe, r * 0.95, ppm=400, flou=0.003)

    def f(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), JAUNE * 1.05, flou)
        t.trait(np.hypot(u, v) - r * 0.90, NOIR, r * 0.05, 1.0)
        ecrire(t, classe, r * 0.95, u, v, -l / 2, -r * 0.40, NOIR, flou=0.003, points=60)
        t.eclat(0.06 * bruit(q * (6, 6, 1), 9301))
        coulures(t, u * 2 + 5, v * 2 + 1, 9302, 0.6)
        return t.c
    return f


# ---------------------------------------------------------------------------
# Pont d'assaut : 26 × 4 × 1 m, deux travures de 13 m liées au milieu.


def pont_assaut():
    x = np.array([-13.0, -12.4, -10.6, -9.6, *np.linspace(-8.2, 8.2, 13), 9.6, 10.6, 12.4, 13.0])
    a = np.abs(x)
    zb = np.interp(a, (0, 8.2, 10.6, 12.4, 13.0), (0.30, 0.20, 0.03, 0.0, 0.0))
    zh = np.interp(a, (0, 8.2, 9.6, 12.4, 13.0), (0.97, 0.90, 0.78, 0.16, 0.06))
    for s in (1, -1):
        voie(s, x, zb, zh, 0.52, 1.88, 'travure-posee', np.arange(-11.66, 11.8, 0.53), (-0.06, 0.06))
        for b in (-7.6, -3.3, 3.3, 7.6):                # barres de manutention
            z = float(np.interp(b, x, (zb + zh) / 2))
            barre((b - 0.75, s * 1.965, z), (b + 0.75, s * 1.965, z), 0.016, 'galva', 6, (0, 0))
        for k in (-1, 1):
            # Bavette articulée au bout de la rampe, ses crampons.
            g = repere((k * 12.86, s * 1.20, 0.0), 0)
            pave(g, -0.14, 0.14, -0.66, 0.66, 0.0, 0.035, 'noir', 'noir', plan='bavette-travure')
            for y in (-0.5, -0.17, 0.17, 0.5):
                barre(g((-0.10, y, 0.0)), g((-0.10, y, 0.075)), 0.024, 'galva', 6)
            # Jalons rétroréfléchissants au bord de la voie.
            for b in (4.4, 9.2):
                z = float(np.interp(b, x[len(x) // 2:], zh[len(x) // 2:]))
                p = np.array((k * b, s * 1.955, z))
                barre(p - (0, 0, 0.20), p + (0, 0, 0.62), 0.013, 'galva', 6, (1, 2))
                pave(repere(p + (0, 0, 0.44), 0), -0.045, 0.045, -0.012, 0.012, 0.0, 0.18, 'jalon', plan='jalon', pas=(1, 1))
        # Verrous de la jonction, en bas et en haut du flanc.
        for z in (0.40, 0.88):
            tourne((0.0, s * 1.93, z), (0, s, 0), [(0, 0.0), (0, 0.075), (0.05, 0.075), (0.06, 0.05), (0.06, 0.0)], 'bras', 12, 'verrou-travure')
            barre((-0.24, s * 1.965, z), (0.24, s * 1.965, z), 0.028, 'noir', 6)
    for b in np.linspace(-10.4, 10.4, 11):
        z = (np.interp(b, x, zb) + np.interp(b, x, zh)) / 2
        poutre((b, -0.53, z), (b, 0.53, z), 0.10, 0.16, 'noir', plan='entretoise')
    for b0, b1 in ((-10.4, -8.32), (8.32, 10.4), (-1.04, 1.04)):     # croisillons entre les voies
        for s in (1, -1):
            z0, z1 = (np.interp(b, x, (zb + zh) / 2) for b in (b0, b1))
            barre((b0, -s * 0.5, z0), (b1, s * 0.5, z1), 0.028, 'noir', 6, (1, 2))
    # Classe du pont, plantée à l'entrée.
    for k in (-1, 1):
        p = np.array((k * 12.3, -k * 1.80, 0.16))
        barre(p - (0, 0, 0.1), p + (0, 0, 1.0), 0.016, 'galva', 6, (1, 2))
        plaque(face(p + (k * 0.018, 0, 0.98), (0, k, 0), (0, 0, 1)), rond(0.17, 20), 0.006, 'galva', 'classe', plan='classe', local=0, c=0.002, pas=(1, 2))
        plaque(face(p + (k * 0.018, 0, 0.98), (0, -k, 0), (0, 0, 1)), rond(0.17, 20), 0.002, 'galva', plan='dos-classe', c=0.001, pas=(1, 2))
    g = 9310
    c = lambda k, d=None: peindre_caisse(centre_europe, g + k, d, boue=(0.0, 0.7))
    return {
        'travure': c(1, details_travure(1.86, -11.66)), 'tablier': peindre_tablier(1.20, g + 2), 'noir': peindre_caisse(NOIR * 1.45, g + 5, boue=(0.0, 0.5), fane=0.04),
        'bras': gris(NOIR * 1.7, g + 6, 2.0), 'galva': gris(METAL * 0.72, g + 7, 2.4), 'jalon': peindre_jalon, 'classe': pastille_de_classe('80', 0.17),
    }


def peindre_jalon(q, flou):
    """Bandes rouges et blanches rétroréfléchissantes. q : voir `pave`."""
    a, z, _ = q.T
    t = Toile(len(q), np.array((214, 214, 206)) / 255, flou)
    t.pose(np.abs((z / 0.12) % 1 - 0.5) * 0.12 - 0.03, np.array((176, 34, 28)) / 255)
    t.eclat(0.06 * bruit(q * (30, 30, 1), 9321))
    return t.c


# ---------------------------------------------------------------------------
# Pont flottant : module de 10 × 9,9 m, quatre caissons côte à côte, un bec de chaque bord, deux propulseurs.


def propulseur(k, s):
    """Moteur hors-bord sur sa platine, au bout du bec, son guidon vers le tablier."""
    o = np.array((k * 3.55, s * 4.86, 0.0))
    p = repere(o, 0 if s > 0 else 180)
    # Platine, chaise.
    pave(p, -0.34, 0.34, -0.42, 0.06, 0.66, 0.72, 'module', 'module', 'module', plan='platine')
    pave(p, -0.17, 0.17, 0.02, 0.12, 0.28, 0.86, 'noir', 'noir', 'noir', plan='chaise')
    # Embase et hélice sous l'eau, fût, capot.
    bahut(p, [(-0.62, 0.10, 0.34, 0.03), (-0.30, 0.13, 0.30, 0.04), (0.40, 0.17, 0.26, 0.05), (0.86, 0.24, 0.34, 0.06)], 'moteur', 'fut-moteur')
    n = len(NAPPES)
    bahut(repere((0, 0, 0)), [(0.84, 0.36, 0.56, 0.08), (0.92, 0.42, 0.66, 0.10), (1.24, 0.42, 0.68, 0.12), (1.38, 0.32, 0.54, 0.12)], 'capot-moteur', 'capot-moteur', 'capot-moteur')
    deplacer(n, np.eye(3) if s > 0 else np.diag((-1.0, -1.0, 1.0)), o + (0, s * 0.12, 0))
    deplacer(n - 1, np.eye(3), np.array((0, s * 0.12, 0)))
    tourne(p((0, 0.02, -0.66)), p((0, 1, 0)) - p((0, 0, 0)), [(-0.16, 0.0), (-0.12, 0.05), (0.10, 0.06), (0.28, 0.035), (0.30, 0.0)], 'moteur', 12, 'torpille')
    for a in range(3):
        r = math.radians(120 * a + 20)
        d = np.array((math.cos(r), 0, math.sin(r)))
        e = np.array((-math.sin(r), 0.5, math.cos(r)))
        C = [(0, 0.36, -0.66) + d * 0.04, (0, 0.36, -0.66) + d * 0.13 - e * 0.06, (0, 0.36, -0.66) + d * 0.18, (0, 0.36, -0.66) + d * 0.13 + e * 0.06]
        dalle([p(x) for x in C], 0.012, 'pale', 'galva', (0, 0))
    tuyau([p((0, -0.18, 0.98)), p((0, -0.55, 1.04)), p((0.03, -0.92, 1.06))], 0.022, 'plastique', 6, plan='barre-franche')


def bitte(x, y, z):
    """Deux bollards sur leur semelle, une aussière tournée autour."""
    pave(repere((x, y, z)), -0.20, 0.20, -0.07, 0.07, 0.0, 0.015, 'noir', 'noir', plan='semelle-bitte')
    for a in (-0.11, 0.11):
        tourne((x + a, y, z), (0, 0, 1), [(0, 0.035), (0.13, 0.035), (0.14, 0.05), (0.165, 0.05), (0.175, 0.03), (0.175, 0.0)], 'noir', 10, 'bitte')
    t = np.linspace(0, 1, 40)
    a = t * 2 * math.pi * 2.5
    tuyau(np.stack([x + 0.155 * np.sin(a), y + 0.052 * np.sin(2 * a), z + 0.035 + 0.055 * t], 1), 0.012, 'cordage', 5, lisse=True)


def glene(x, y, z, r, tours, graine):
    """Cordage lové à plat."""
    a = np.linspace(0, 2 * math.pi * tours, tours * 14)
    b = r * (1 + 0.06 * bruit(np.stack([a * 0.5, 0 * a, 0 * a], 1), graine))
    k = np.floor(a / (2 * math.pi)) % 3
    tuyau(np.stack([x + (b - 0.026 * k) * np.cos(a), y + (b - 0.026 * k) * np.sin(a), z + 0.014 + 0.022 * a / (2 * math.pi) / 1.6], 1), 0.013, 'cordage', 5, lisse=True)


def pont_flottant():
    X = DEMI_MODULE - 0.02
    for s in (1, -1):
        p = lambda C, s=s: [(s * y, z) for y, z in (C if s > 0 else C[::-1])]
        for i, (a, b) in enumerate(((0.012, 1.60), (1.62, 3.20))):
            prisme(p([(a, FOND), (b, FOND), (b, PONT - 0.015), (b - 0.02, PONT), (a + 0.02, PONT), (a, PONT - 0.015)]), -X, X, 'module' if i else 'chaussee', f'caisson{i}{s}', 2)
        # Bec : fond relevé, plat-bord, bourrelet au bord.
        prisme(p([(3.22, FOND), (3.70, FOND + 0.06), (4.62, 0.30), (4.86, 0.60), (4.86, 0.70), (4.66, 0.70), (4.20, PONT), (3.22, PONT)]), -X + 0.10, X - 0.10, 'module', f'bec-ouvert{s}', 2)
        barre((-X + 0.12, s * 4.88, 0.655), (X - 0.12, s * 4.88, 0.655), 0.062, 'caoutchouc', 12, (1, 2))
        for x in np.linspace(-X + 0.45, X - 0.45, 13):
            poutre((x, s * 4.18, PONT + 0.012), (x, s * 4.66, 0.712), 0.05, 0.03, 'noir', plan='nervure-bec-ouvert')
        # Chasse-roue de la chaussée, sur ses chandeliers bas.
        poutre((-X + 0.05, s * 2.10, PONT + 0.17), (X - 0.05, s * 2.10, PONT + 0.17), 0.09, 0.09, 'chasse-roue', pas=(1, 1), plan='chasse-roue')
        for x in np.linspace(-X + 0.35, X - 0.35, 9):
            poutre((x, s * 2.10, PONT), (x, s * 2.10, PONT + 0.13), 0.07, 0.07, 'noir', (1, 0, 0), plan='pied-chasse-roue')
        # Charnières entre les caissons, et du caisson au bec.
        for y, n in ((1.61, 9), (3.21, 7)):
            for x in np.linspace(-X + 0.6, X - 0.6, n):
                barre((x - 0.13, s * y, PONT + 0.008), (x + 0.13, s * y, PONT + 0.008), 0.030, 'noir', 8)
                for a in (-0.09, 0.09):
                    pave(repere((x + a, s * y, PONT)), -0.028, 0.028, -0.12, 0.12, 0.0, 0.014, 'noir', 'noir', plan='patte-charniere')
        for k in (-1, 1):
            # Bouts : trappes de visite, peignes d'assemblage, tire-fort, bittes.
            for y in (0.80, 2.40):
                plaque(face((k * X, s * y, 0.02), (0, k, 0), (0, 0, 1)), rond(0.17, 20), 0.02, 'brun', plan='trappe-flottant', pas=(1, 2))
            for y in (0.22, 0.52, 1.10, 1.40, 1.84, 2.96):
                pave(repere((k * (X + 0.02), s * y, 0.0)), -0.045, 0.045, -0.04, 0.04, 0.16, 0.36, 'brun', 'brun', 'brun', plan='peigne-flottant')
            pave(repere((k * 4.55, s * 2.62, PONT)), -0.22, 0.22, -0.14, 0.14, 0.0, 0.16, 'noir', 'noir', plan='verrou-flottant')
            barre((k * 4.55 - 0.05, s * 2.62, PONT + 0.16), (k * 4.55 - 0.38, s * 2.62, PONT + 0.36), 0.018, 'galva', 6)
            bitte(k * 4.30, s * 3.75, PONT)
        for x in (-2.0, 0.0, 2.0):                      # panneaux de pont des caissons extérieurs
            plaque(face((x, s * 2.66, PONT), (1, 0, 0), (0, 1, 0)), cadre(-0.32, 0.32, -0.28, 0.28, 0.06), 0.012, 'module', plan='panneau-flottant', pas=(1, 1))
            anse((x - 0.09, s * 2.66, PONT + 0.012), (x + 0.09, s * 2.66, PONT + 0.012), 0.035, (0, 0, 1), 0.009, 'noir')
    propulseur(1, 1); propulseur(-1, -1)
    glene(1.35, 3.72, PONT, 0.27, 7, 9341); glene(-1.6, -3.68, PONT, 0.25, 6, 9342)
    # Gaffes le long du bec, bouées de sauvetage couchées.
    for s, x in ((1, -2.6), (-1, 2.6)):
        for i in (0, 1):
            y = s * (3.42 + 0.11 * i)
            barre((x - 1.4, y, PONT + 0.045), (x + 1.4, y + s * 0.05, PONT + 0.045), 0.021, 'bois', 6, (1, 2))
        for a in (-0.9, 0.9):
            pave(repere((x + a, s * 3.48, PONT)), -0.03, 0.03, -0.13, 0.13, 0.0, 0.024, 'noir', 'noir', plan='cale-gaffe')
        a = np.linspace(0, 2 * math.pi, 21)
        c = np.array((x - s * 2.65, s * 3.72, PONT + 0.055))
        tuyau(np.stack([c[0] + 0.27 * np.cos(a), c[1] + 0.27 * np.sin(a), 0 * a + c[2]], 1), 0.055, 'bouee', 8, (2, 2), plan='bouee', bouts=False, lisse=True)

    def bouee(q, flou):
        x, y, _ = q.T
        d = np.where(y > 0, np.arctan2(y - 3.72, x + 5.25), np.arctan2(y + 3.72, x - 5.25))
        t = Toile(len(q), np.array((206, 78, 26)) / 255, flou)
        t.pose(np.abs(np.abs((d / (math.pi / 2)) % 1 - 0.5) - 0.0) - 0.12, BLANC_FR)
        t.eclat(0.08 * bruit(q * 14.0, 9351))
        return t.c

    def chaussee(q, flou):
        """Dessus des caissons du milieu : antidérapant en chevrons, deux lignes jaunes, traces de roues et de boue."""
        x, y, z = q.T
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = centre_europe(q, 9352, 1.25).astype(np.float32)
        d = z > PONT - 0.012
        t.c = np.where(d[:, None], (VERT_CE * 0.80).astype(np.float32), t.c)
        e = np.abs((x / 0.07) % 1 - 0.5) * 0.07
        t.eclat(np.where(d, 0.18 * np.exp(-(e / 0.010) ** 2) - 0.16 * np.exp(-((e - 0.018) / 0.007) ** 2), 0.0))
        t.eclat(0.08 * bruit(q * 1.1, 9353) + 0.05 * bruit(q * 7.0, 9354))
        for a in (0.10, 1.48):
            t.pose(np.where(d, np.abs(np.abs(y) - a) - 0.035, 9.0), JAUNE * 0.95, 0.85)
        r = np.exp(-((np.abs(y) - 0.98) / 0.30) ** 2)
        k = np.where(d, np.clip(0.22 + 0.6 * r * (0.7 + 0.6 * bruit(q * (0.6, 5, 1), 9355)) + 0.35 * bruit(q * 2.2, 9356), 0, 0.72), 0.0)
        t.c += (BOUE.astype(np.float32) * 0.78 - t.c) * k[:, None].astype(np.float32)
        t.trait(np.where(d, x, 9.0), NOIR, 0.006, 0.5)
        return t.c

    def flanc(t, q, flou):
        x, y, z = q.T
        a = np.abs(y)
        for b in (-2.5, 0.0, 2.5):
            t.trait(np.where(z > PONT - 0.01, x - b, 9.0), NOIR, 0.006, 0.5)
        # Ligne de flottaison : algues, sel.
        t.c += (np.array((58, 62, 40), np.float32) / 255 - t.c) * np.clip(0.75 - (z + 0.05) * 9 + 0.3 * bruit(q * 6.0, 9357), 0, 0.8)[:, None].astype(np.float32)
        t.trait(np.where(a > 3.3, z - 0.06 - 0.01 * bruit(q * 9.0, 9358), 9.0), BLANC_FR * 0.8, 0.012, 0.45)
        for s in (1, -1):
            ecrire(t, '240', 0.24, s * x, s * y, -3.95, 3.86, BLANC_FR, (z > PONT - 0.01) & (y * s > 3.3), flou=flou / 2, points=90)

    g = 9360
    return {
        'module': peindre_caisse(lambda q: centre_europe(q, g + 1, 1.25), g + 2, flanc, boue=(-0.6, -0.5), force=0.8), 'chaussee': chaussee, 'chasse-roue': peindre_chasse_roue,
        'noir': gris(NOIR * 1.45, g + 5, 2.0), 'brun': peindre_caisse(BRUN_CE, g + 4, boue=(-0.6, -0.5)), 'galva': gris(METAL * 0.72, g + 7, 2.4), 'caoutchouc': gris(NOIR * 1.5, g + 8, 3.0),
        'moteur': gris(np.array((60, 63, 66)) / 255, g + 9, 1.8), 'capot-moteur': peindre_capot_moteur, 'plastique': gris(NOIR * 1.2, g + 10, 1.4), 'cordage': gris(np.array((168, 152, 116)) / 255, g + 11, 2.2),
        'bois': gris(np.array((160, 126, 82)) / 255, g + 12, 2.0), 'bouee': bouee,
    }


def peindre_chasse_roue(q, flou):
    """Bandes jaunes et noires, passées. q : voir `poutre`."""
    x, w, _ = q.T
    t = Toile(len(q), JAUNE * 0.95, flou)
    t.pose(np.abs((x / 0.8) % 1 - 0.5) * 0.8 - 0.2, NOIR * 1.3)
    t.eclat(0.08 * bruit(q * (3, 9, 1), 9371))
    k = np.clip(0.2 + 0.5 * bruit(q * (2, 7, 1), 9372), 0, 0.6)
    t.c += (BOUE.astype(np.float32) * 0.8 - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_capot_moteur(q, flou):
    x, y, z = q.T
    t = Toile(len(q), np.array((74, 78, 80)) / 255, flou)
    t.eclat(0.05 * bruit(q * 4.0, 9381) + 0.03 * bruit(q * 20.0, 9382))
    t.pose(np.abs(z - 1.10) - 0.035, METAL * 1.1, 0.85)
    t.trait(z - 0.93, NOIR, 0.005, 0.8)
    return t.c

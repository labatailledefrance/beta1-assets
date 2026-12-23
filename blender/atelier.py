# Atelier de maintenance (E-01) : hangar démontable de 20 × 15 × 8 m, arceaux d'acier et toile, ouvert vers +X ; au-dedans,
# portique de levage et groupe moteur, établis, servantes, compresseur, fûts et pneus. Importé par constructions.py. Ne se
# lance pas seul.
#
# Formes relevées sur des photographies (approchées, à vérifier).
from bidons import fut, peintres_futs
from defenses import hasard
from engins import *
from toiles import extincteur, salir

TOILE = np.array((124, 126, 98)) / 255
DEDANS = np.array((186, 184, 164)) / 255
GALVA = METAL * 0.82
BETON = np.array((150, 148, 142)) / 255
BLEU_OUTIL, ROUGE_OUTIL = np.array((40, 74, 122)) / 255, np.array((158, 34, 28)) / 255

DEMI_L, DEMI_l, SABLIERE, FAITE = 9.75, 7.30, 4.55, 7.85
ARCEAUX = np.linspace(-DEMI_L, DEMI_L, 6)
PORTE_L, PORTE_H = 5.3, 5.7                             # demi-largeur et hauteur de l'ouverture


def section(n=19, retrait=0.0):
    """Tour de l'arceau dans le plan (y, z), de droite à gauche : jambes un peu penchées, toit cintré."""
    a = np.linspace(0, math.pi, n)
    y = -(DEMI_l - 0.10 - retrait) * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.86
    z = SABLIERE + (FAITE - SABLIERE - retrait) * np.sin(a) ** 0.92
    j = [(s * (DEMI_l - retrait - 0.10 * t), SABLIERE * t) for s, T in ((-1, (0.0, 0.5)), (1, (0.5, 0.0))) for t in T]
    return np.array([*j[:2], *np.stack([y, z], 1), *j[2:]])


def toile():
    """Toile tendue sur les arceaux, un peu creusée entre eux, vue du dehors et du dedans."""
    S = section()
    c = np.array([0.0, 2.6])
    d = S - c
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    x, k = [], []
    for a, b in zip(ARCEAUX, ARCEAUX[1:]):
        for t in (0.0, 0.25, 0.5, 0.75):
            x.append(a + (b - a) * t); k.append(4 * t * (1 - t))
    x.append(ARCEAUX[-1]); k.append(0.0)
    pied = np.clip(S[:, 1] / 0.8, 0, 1)
    P = np.array([[(a, *(s - v * 0.10 * e * f)) for s, v, f in zip(S, d, pied)] for a, e in zip(x, k)])
    v = cumul(np.linalg.norm(np.diff(S, axis=0), axis=1))
    U = np.array([[(a, b) for b in v] for a in x])
    centre = np.array([(a, 0.0, 2.6) for a in x])
    nappe(P, U, 'toile-dehors', 'toile', centre, (2, 2), densite=0.55, lisse=True)
    nappe(P - [(0, *(0.03 * e)) for e in d], U, 'toile-dedans', 'toile-dedans', centre, (2, 2), densite=0.35, lisse=True)
    inverser(1)


def charpente():
    S = section(13, 0.10)
    for i, x in enumerate(ARCEAUX):
        x = x - 0.06 * np.sign(x)
        for p, q in zip(S, S[1:]):
            poutre((x, *p), (x, *q), 0.10, 0.16, 'galva-a', haut=(0, -p[0] - q[0] + 1e-3, 5.2 - p[1] - q[1]), plan=f'arceau-{np.linalg.norm(q - p):.2f}', pas=(1, 1))
        for s in (1, -1):
            pave(repere((x, s * (DEMI_l - 0.12), 0.03)), -0.22, 0.22, -0.22, 0.22, 0.0, 0.03, 'galva-a', 'galva-a', plan='platine-arceau', pas=(0, 0))
            for a in (-0.15, 0.15):
                barre((x + a, s * (DEMI_l - 0.26), 0.03), (x + a, s * (DEMI_l - 0.26), 0.11), 0.018, 'noir', 6)
    for p in section(13, 0.27)[1:-1:2]:                 # pannes
        barre((-DEMI_L + 0.1, *p), (DEMI_L - 0.1, *p), 0.032, 'galva-a', 6, (1, 2))
    for a, b in ((ARCEAUX[0], ARCEAUX[1]), (ARCEAUX[-2], ARCEAUX[-1])):       # croix de contreventement
        for s in (1, -1):
            y = s * (DEMI_l - 0.32)
            for z0, z1 in ((0.2, SABLIERE), (SABLIERE, 0.2)):
                barre((a, y, z0), (b, y - s * 0.05, z1), 0.012, 'galva-a', 5, (1, 1))
    # Ballasts de béton au pied des arceaux, dehors.
    for x in ARCEAUX:
        for s in (1, -1):
            pave(repere((x * 0.985, s * (DEMI_l + 0.02), 0.0)), -0.42, 0.42, -0.16, 0.16, 0.0, 0.42, 'beton-a', 'beton-a', plan='ballast', pas=(1, 1))


def pignon(x, sens, ouvert):
    """Pignon de toile ; ouvert : au-dessus et de part et d'autre de la porte, son rideau roulé."""
    S = section(19)
    f = lambda y, z, e=0.0: (x + sens * e, y, z)
    def panneau_(C, plan):
        C = np.array(C, float)
        m = C.mean(0)
        P = np.array([[f(*m)] * (len(C) + 1), [f(*c) for c in [*C, C[0]]]])
        q = P[..., 1:]
        for k, (sorte, dens) in ((1, ('toile-pignon', 0.55)), (-1, ('toile-dedans', 0.3))):
            nappe(P - ((0.015 * sens if k < 0 else 0.0), 0, 0), q * (sens * k, 1), f'{plan}-{k}', sorte, (sens * k, 0, 0), (1, 1), densite=dens, q=P)
    if ouvert:
        haut = [p for p in S if p[1] >= PORTE_H]
        yb = np.interp(PORTE_H, S[:len(S) // 2 + 1, 1], S[:len(S) // 2 + 1, 0])
        panneau_([(yb, PORTE_H), *haut, (-yb, PORTE_H)][::-1], f'pignon-haut{sens}')
        for s in (1, -1):
            C = [(-DEMI_l, 0.0), *[p for p in S[1:len(S) // 2] if p[1] < PORTE_H], (yb, PORTE_H), (-PORTE_L, PORTE_H), (-PORTE_L, 0.0)]
            panneau_([(s * -y, z) for y, z in C], f'pignon-bas{sens}{s}')
            poutre(f(s * PORTE_L, 0.0, -0.08), f(s * PORTE_L, PORTE_H + 0.1, -0.08), 0.12, 0.12, 'galva-a', haut=(1, 0, 0), plan='montant-porte')
        poutre(f(-PORTE_L, PORTE_H + 0.05, -0.08), f(PORTE_L, PORTE_H + 0.05, -0.08), 0.12, 0.14, 'galva-a', plan='linteau-porte')
        # Rideau roulé sous le linteau, ses sangles, une lisière qui pend.
        tuyau([f(y, PORTE_H - 0.20 - 0.03 * math.cos(y * 1.7), 0.10) for y in np.linspace(-PORTE_L + 0.05, PORTE_L - 0.05, 13)], 0.20, 'toile-roulee', 10, (2, 2), plan='rideau-roule', lisse=True)
        for y in np.linspace(-PORTE_L + 0.7, PORTE_L - 0.7, 6):
            tourne(f(y - 0.03, PORTE_H - 0.20 - 0.03 * math.cos(y * 1.7), 0.10), (0, 1, 0), [(0, 0.200), (0, 0.215), (0.06, 0.215), (0.06, 0.200)], 'sangle-a', 12, 'sangle-rideau', (0, 0))
            tuyau([f(y, PORTE_H - 0.40, 0.12), f(y + 0.02, PORTE_H - 0.75, 0.13), f(y - 0.01, PORTE_H - 1.0, 0.12)], 0.012, 'sangle-a', 4, plan='bout-sangle')
    else:
        panneau_(list(S)[::-1], f'pignon{sens}')
        # Porte de service, deux extracteurs, fenêtres de film.
        g = face(f(4.6, 0.0, 0.02), (0, sens, 0), (0, 0, 1))
        plaque(g, cadre(-0.50, 0.50, 0.0, 2.10, 0.01), 0.05, 'galva-a', 'porte-a', plan='porte-atelier', local=0, creux=(0.05, 0.02), pas=(1, 1))
        for y in (-3.0, 3.0):
            tourne(f(y, 5.4, 0.0), (sens, 0, 0), [(0, 0.46), (0.10, 0.46), (0.12, 0.42), (0.12, 0.40), (0.05, 0.38), (0.05, 0.0)], 'galva-a', 20, 'extracteur', (1, 2))
            for a in range(5):
                h = face(f(y, 5.4, 0.06), (0, math.cos(a * 1.2566), math.sin(a * 1.2566)), (0, -math.sin(a * 1.2566), math.cos(a * 1.2566)))
                plaque(h, [(0.05, -0.05), (0.34, -0.11), (0.35, 0.09), (0.05, 0.05)], 0.008, 'noir', plan='pale-extracteur')
        for y in (-4.6, -1.6, 1.6):
            plaque(face(f(y, 2.2, 0.005), (0, sens, 0), (0, 0, 1)), cadre(-0.75, 0.75, -0.45, 0.45, 0.05), 0.012, 'toile-roulee', 'film', plan='fenetre-atelier', local=0, creux=(0.06, 0.005), pas=(1, 1))


def sol_():
    X, Y = np.linspace(-9.95, 9.95, 5), np.linspace(-7.42, 7.42, 5)
    P = np.array([[(x, y, 0.03) for y in Y] for x in X])
    nappe(P, P[..., :2], 'dalle', 'dalle', (0, 0, 1), (4, 4), densite=0.55)
    c = [(-9.95, -7.42), (9.95, -7.42), (9.95, 7.42), (-9.95, 7.42), (-9.95, -7.42)]
    for (a, b), (d, e) in zip(c, c[1:]):
        n = (b - e, d - a, 0)
        quad((a, b, -0.02), (d, e, -0.02), (d, e, 0.03), (a, b, 0.03), (-n[0], -n[1], 0), 'beton-a', plan='chant-dalle', densite=0.2, pas=(1, 1))


def etabli(x, y, cap, l=2.6, graine=0):
    """Établi de tôle, son panneau d'outils, un étau, des caisses et des pièces."""
    p = repere((x, y, 0.03), cap)
    pave(p, -l / 2, l / 2, -0.38, 0.38, 0.86, 0.92, 'bois-a', 'bois-a', 'bois-a', plan='plateau-etabli', pas=(1, 1))
    for a in (-l / 2 + 0.28, l / 2 - 0.28):
        pave(p, a - 0.24, a + 0.24, -0.33, 0.33, 0.06, 0.86, 'tiroirs', 'bleu-a', 'bleu-a', plan='caisson-etabli', pas=(1, 1))
    pave(p, -l / 2 + 0.5, l / 2 - 0.5, -0.30, 0.33, 0.22, 0.25, 'galva-a', 'galva-a', plan='tablette-etabli')
    f = face(p((0, 0.36, 1.45)), p((1, 0, 0)) - p((0, 0, 0)), (0, 0, 1))
    plaque(lambda v: f(np.asarray(v, float) * (1, 1, 1)), cadre(-l / 2, l / 2, -0.45, 0.45), 0.02, 'bleu-a', 'outils', plan='panneau-outils', local=graine, c=0.003, pas=(1, 1))
    # Étau.
    q = lambda v: p(np.asarray(v, float) + (l / 2 - 0.35, -0.18, 0.92))
    pave(q, -0.08, 0.08, -0.10, 0.10, 0.0, 0.10, 'fonte-a', 'fonte-a', plan='etau')
    pave(q, -0.09, 0.09, -0.02, 0.05, 0.10, 0.19, 'fonte-a', 'fonte-a', plan='mors')
    pave(q, -0.09, 0.09, -0.15, -0.09, 0.08, 0.19, 'fonte-a', 'fonte-a', plan='mors-mobile')
    barre(q((0, -0.15, 0.13)), q((0, -0.27, 0.13)), 0.014, 'galva-a', 6); barre(q((-0.10, -0.25, 0.13)), q((0.10, -0.25, 0.13)), 0.008, 'galva-a', 5)
    for i in range(3):
        h = hasard(np.array([i + graine, i + graine + 0.4]), 61.0) - 0.5
        c = repere(p((-l / 2 + 0.45 + 0.42 * i, -0.05 + 0.16 * h[0], 0.92)), cap + 40 * h[1])
        pave(c, -0.15, 0.15, -0.10, 0.10, 0.0, 0.13, 'bac', 'bac-dedans', plan='bac')


def servante(x, y, cap):
    """Servante d'atelier rouge à tiroirs, sur roulettes."""
    p = repere((x, y, 0.03), cap)
    pave(p, -0.34, 0.34, -0.23, 0.23, 0.12, 0.92, 'servante', 'servante-dessus', 'servante-dessus', plan='servante', pas=(1, 1))
    for a in (-0.27, 0.27):
        for b in (-0.17, 0.17):
            tourne(p((a, b - 0.015, 0.06)), p((0, 1, 0)) - p((0, 0, 0)), [(0, 0.0), (0, 0.06), (0.03, 0.06), (0.03, 0.0)], 'noir', 10, 'roulette')
    tuyau(p([(0.34, -0.18, 0.84), (0.42, -0.18, 0.86), (0.42, 0.18, 0.86), (0.34, 0.18, 0.84)]), 0.012, 'galva-a', 5, plan='poignee-servante')
    barre(p((-0.20, 0.02, 0.935)), p((0.10, -0.08, 0.935)), 0.012, 'galva-a', 5)
    barre(p((-0.12, 0.12, 0.935)), p((0.20, 0.10, 0.935)), 0.009, 'galva-a', 5)


def groupe_moteur(o, cap):
    """Moteur diesel en V et sa boîte, comme au bout du palan."""
    p = repere(o, cap)
    pave(p, -0.62, 0.50, -0.26, 0.26, 0.10, 0.62, 'moteur-a', 'moteur-a', 'moteur-a', plan='bloc-moteur', pas=(1, 1))
    for s in (1, -1):
        n = len(NAPPES)
        pave(repere(), -0.58, 0.46, -0.13, 0.13, 0.0, 0.30, 'moteur-a', 'culasse', plan='culasse', pas=(1, 1))
        a = math.radians(-38 * s)
        c = math.radians(cap)
        R = np.array(((math.cos(c), -math.sin(c), 0), (math.sin(c), math.cos(c), 0), (0, 0, 1))) @ np.array(((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))))
        deplacer(n, R, np.array(p((0, s * 0.18, 0.52))))
        tuyau(p([(-0.55, s * 0.47, 0.60), (-0.2, s * 0.50, 0.58), (0.3, s * 0.50, 0.58), (0.62, s * 0.36, 0.66)]), 0.045, 'echappement-a', 8, plan='collecteur', lisse=True)
        for k in range(4):
            barre(p((-0.45 + 0.26 * k, s * 0.36, 0.60)), p((-0.45 + 0.26 * k, s * 0.49, 0.58)), 0.035, 'echappement-a', 6)
    tourne(p((-0.62, 0, 0.36)), p((-1, 0, 0)) - p((0, 0, 0)), [(0, 0.0), (0, 0.17), (0.05, 0.17), (0.05, 0.10), (0.09, 0.10), (0.09, 0.13), (0.13, 0.13), (0.13, 0.0)], 'noir', 16, 'poulie-moteur')
    tourne(p((0.50, 0, 0.36)), p((1, 0, 0)) - p((0, 0, 0)), [(0, 0.0), (0, 0.34), (0.16, 0.34), (0.22, 0.25), (0.62, 0.20), (0.66, 0.12), (0.76, 0.11), (0.76, 0.0)], 'moteur-a', 18, 'boite-vitesses', (1, 2))
    tourne(p((0.62, 0.20, 0.80)), p((0, 1, 0)) - p((0, 0, 0)), [(-0.12, 0.0), (-0.12, 0.09), (-0.04, 0.13), (0.04, 0.13), (0.12, 0.08), (0.12, 0.0)], 'echappement-a', 14, 'turbo')
    pave(p, -0.40, 0.32, -0.20, 0.20, -0.08, 0.10, 'moteur-a', None, 'moteur-a', plan='carter')
    pave(p, -0.30, 0.20, -0.10, 0.10, 0.62, 0.80, 'culasse', 'culasse', plan='filtre-moteur')
    for a, b in ((-0.45, 0.18), (-0.45, -0.18), (0.38, 0.18), (0.38, -0.18)):
        tuyau([p((a, b, 0.86)), p((-0.03, 0, 1.55))], 0.014, 'galva-a', 5, plan='elingue-moteur')


def portique(x, y):
    """Portique roulant de cinq tonnes, palan à chaîne, un groupe moteur au crochet."""
    H = 3.9
    for s in (1, -1):
        yb = y + s * 2.3
        poutre((x - 0.85, yb, 0.24), (x + 0.85, yb, 0.24), 0.12, 0.14, 'jaune-a', plan='sommier')
        for k in (-1, 1):
            poutre((x + k * 0.72, yb, 0.28), (x + k * 0.12, yb, H - 0.12), 0.10, 0.10, 'jaune-a', haut=(1, 0, 0), plan='jambe-portique')
            tourne((x + k * 0.76, yb - 0.04, 0.13), (0, 1, 0), [(0, 0.0), (0, 0.10), (0.08, 0.10), (0.08, 0.0)], 'noir', 12, 'galet-portique')
        poutre((x - 0.42, yb, 1.95), (x + 0.42, yb, 1.95), 0.07, 0.08, 'jaune-a', plan='entrait-portique')
        poutre((x, yb, H - 0.75), (x, yb - s * 0.7, H - 0.1), 0.07, 0.07, 'jaune-a', haut=(1, 0, 0), plan='gousset-portique')
    for z in (-0.13, 0.13):                             # poutre en I
        poutre((x, y - 2.55, H + z), (x, y + 2.55, H + z), 0.20, 0.03, 'poutre-a', plan='semelle-poutre')
    poutre((x, y - 2.55, H), (x, y + 2.55, H), 0.03, 0.24, 'poutre-a', plan='ame-poutre')
    pave(repere((x, y, H - 0.50)), -0.13, 0.13, -0.24, 0.24, 0.0, 0.32, 'rouge-a', 'rouge-a', 'rouge-a', plan='palan', pas=(1, 1))
    barre((x, y, 2.50), (x, y, H - 0.48), 0.018, 'galva-a', 5, (1, 1))
    tuyau([(x, y, 2.52), (x, y, 2.44), (x + 0.05, y, 2.38), (x + 0.02, y, 2.31), (x - 0.045, y, 2.34)], 0.020, 'noir', 6, plan='crochet')
    tuyau([(x + 0.10, y + 0.2, H - 0.30), (x + 0.12, y + 0.22, 2.0), (x + 0.11, y + 0.22, 1.35)], 0.010, 'noir', 5, plan='commande')
    pave(repere((x + 0.11, y + 0.22, 1.16)), -0.03, 0.03, -0.04, 0.04, 0.0, 0.20, 'jaune-a', 'jaune-a', 'jaune-a', plan='boitier-palan')
    groupe_moteur((x, y, 0.78), 90)


def chandelles(x, y):
    for a, b in ((0, 0), (0.5, 0.1), (0.2, 0.5)):
        o = np.array((x + a, y + b, 0.03))
        for k in range(3):
            r = 2.09 * k + a
            barre(o + (0.17 * math.cos(r), 0.17 * math.sin(r), 0), o + (0, 0, 0.34), 0.016, 'jaune-a', 5)
        barre(o + (0, 0, 0.26), o + (0, 0, 0.50), 0.022, 'galva-a', 6)
        pave(repere(o + (0, 0, 0.50)), -0.06, 0.06, -0.035, 0.035, 0.0, 0.025, 'galva-a', 'galva-a', plan='tete-chandelle')


def compresseur(x, y):
    p = repere((x, y, 0.03), 90)
    tourne(p((-0.75, 0, 0.42)), p((1, 0, 0)) - p((0, 0, 0)), [(0, 0.0), (0.02, 0.12), (0.10, 0.25), (0.16, 0.27), (1.34, 0.27), (1.40, 0.25), (1.48, 0.12), (1.50, 0.0)], 'bleu-a', 16, 'cuve-compresseur', (1, 2))
    for a in (-0.5, 0.5):
        pave(p, a - 0.04, a + 0.04, -0.20, 0.20, 0.0, 0.22, 'noir', 'noir', plan='pied-compresseur')
    pave(p, -0.45, 0.45, -0.16, 0.16, 0.68, 0.72, 'noir', 'noir', 'noir', plan='platine-compresseur')
    tourne(p((-0.38, 0, 0.88)), p((1, 0, 0)) - p((0, 0, 0)), [(0, 0.0), (0, 0.13), (0.30, 0.13), (0.32, 0.05), (0.32, 0.0)], 'fonte-a', 14, 'moteur-compresseur')
    pave(p, 0.08, 0.38, -0.12, 0.12, 0.72, 1.12, 'fonte-a', 'fonte-a', plan='tete-compresseur')
    a = np.linspace(0, 2 * math.pi * 4, 44)
    tuyau(np.stack([0 * a + x + 0.42 + 0.012 * a / 6, y + 0.24 * np.cos(a), 1.25 + 0.24 * np.sin(a)], 1), 0.016, 'jaune-a', 5, (3, 2), plan='tuyau-air', lisse=True)


def pile_de_pneus(x, y, n, r=0.62, l=0.38):
    for i in range(n):
        h = hasard(np.array([i + x, i + y]), 63.0) - 0.5
        pneu_nu((x + 0.05 * h[0], y + 0.05 * h[1], 0.03 + l * (i + 0.5)), (0, 0, 1), r, l, r * 0.52, 24)


def atelier_maintenance():
    sol_(); toile(); charpente(); pignon(DEMI_L + 0.02, 1, True); pignon(-DEMI_L - 0.02, -1, False)
    portique(-1.6, -1.4)
    for i, (x, y, cap, l) in enumerate(((-6.6, 6.62, 0, 2.6), (-3.6, 6.62, 0, 2.6), (-7.2, -6.62, 180, 2.6))):
        etabli(x, y, cap, l, i)
    servante(-4.4, 1.7, 20); servante(1.4, -3.6, -65)
    compresseur(-9.0, 2.6); chandelles(0.6, 1.4)
    for i, (x, y) in enumerate(((-4.7, -6.55), (-4.05, -6.6), (-3.4, -6.5), (-4.4, -5.95))):
        fut(repere((x, y, 0.03), 70 * i), i % 3)
    pile_de_pneus(-1.2, -6.35, 3); pile_de_pneus(0.15, -6.4, 4); pile_de_pneus(1.5, -6.3, 2)
    # Caisses de pièces, transpalette, bac de vidange, éclairage suspendu.
    for i, (x, y, z, l, b, h, cap) in enumerate(((0.4, 6.3, 0.03, 1.3, 0.9, 0.75, 0), (0.45, 6.32, 0.78, 1.0, 0.7, 0.5, 5), (2.3, 6.3, 0.03, 1.6, 0.9, 0.95, -2))):
        pave(repere((x, y, z), cap), -l / 2, l / 2, -b / 2, b / 2, 0.0, h, 'caisse-a', 'caisse-a', plan=f'caisse-a{i}', pas=(1, 1), g=i)
    pave(repere((-1.6, -1.4, 0.03), 90), -0.55, 0.55, -0.40, 0.40, 0.0, 0.10, 'noir', 'huile', plan='bac-vidange', pas=(1, 1))
    for x in (-7.8, -3.9, 0.0, 3.9, 7.4):
        for y in (-3.2, 3.2):
            z = 6.3
            poutre((x - 0.65, y, z), (x + 0.65, y, z), 0.26, 0.07, 'lampe-a', plan='luminaire')
            for a in (-0.5, 0.5):
                barre((x + a, y, z + 0.03), (x + a, y * 0.98, 7.0), 0.006, 'noir', 4, (0, 0))
    for y in (-5.75, 5.75):
        extincteur(9.35, y, 0.6)
    pave(repere((9.2, 6.3, 0.03), 90), -0.30, 0.30, -0.14, 0.14, 0.85, 1.65, 'armoire-a', 'armoire-a', 'armoire-a', plan='armoire-a', pas=(1, 1))
    g = 9900

    def lustre(t, p, graine, z):
        t.eclat(0.09 * bruit(p * (0.35, 0.45, 1), graine) + 0.05 * bruit(p * (2.6, 0.7, 1), graine + 1) + 0.03 * bruit(p * 9.0, graine + 2))

    def toile_(q, flou):
        x, y, z = q.T
        t = Toile(len(q), TOILE, flou)
        p = np.stack([x, y + z * 0.7 * np.sign(y), 0 * x], 1)
        lustre(t, p, g + 1, z)
        d = np.min([np.abs(x - a) for a in ARCEAUX], 0)
        t.trait(d - 0.09, TOILE * 0.6, 0.010, 0.7); t.eclat(np.where(d < 0.09, 0.07, 0.0))
        e = np.abs(((x + DEMI_L) / 1.3) % 1 - 0.5) * 1.3
        t.trait(e - 0.65 + 0.012, TOILE * 0.65, 0.006, 0.4)
        for k in (0.9, SABLIERE):
            t.trait(z - k, TOILE * 0.6, 0.012, 0.55)
        t.eclat(np.where(z < 0.9, -0.08, 0.0))
        coulures(t, x, z, g + 4, 1.1, rouille=0.25)
        salir(t, z, np.stack([x, z, 0 * x], 1), g + 5, 0.9, 0.7)
        return t.c

    def pignon_(q, flou):
        x, y, z = q.T
        t = Toile(len(q), TOILE * 0.98, flou)
        p = np.stack([y, z, np.sign(x) * 3], 1)
        lustre(t, p, g + 11, z)
        e = np.abs((y / 1.46) % 1 - 0.5) * 1.46
        t.trait(e - 0.73 + 0.012, TOILE * 0.65, 0.008, 0.5)
        t.trait(z - 0.9, TOILE * 0.6, 0.012, 0.5)
        _, l = texte('ATELIER', 0.72, ppm=140, flou=0.006)
        ecrire(t, 'ATELIER', 0.72, y, z, -l / 2, 6.30, NOIR * 1.2, (x > 0) * 0.85, flou=0.008, points=110)
        coulures(t, y + 40, z, g + 14, 1.0, rouille=0.2)
        salir(t, z, p, g + 15, 0.9, 0.7)
        return t.c

    def dedans(q, flou):
        t = Toile(len(q), DEDANS, flou)
        x, y, z = q.T
        t.eclat(0.05 * bruit(q * 0.6, g + 21) + 0.03 * bruit(q * 4.0, g + 22))
        e = np.abs(((x + DEMI_L) / 1.3) % 1 - 0.5) * 1.3
        t.trait(e - 0.65 + 0.012, DEDANS * 0.75, 0.008, 0.4)
        t.eclat(-0.18 * np.clip(1 - z / 1.2, 0, 1))
        return t.c

    def dalle(q, flou):
        x, y, _ = q.T
        p = np.stack([x, y, 0 * x], 1)
        t = Toile(len(q), BETON * 0.96, flou)
        t.eclat(0.07 * bruit(p * 0.5, g + 31) + 0.05 * bruit(p * 2.7, g + 32) + 0.04 * bruit(p * 13.0, g + 33))
        for v, l in ((x, 4.0), (y, 3.75)):
            t.trait((v / l - np.round(v / l)) * l, NOIR, 0.010, 0.5)
        for s in (1, -1):                               # allées peintes
            t.pose(np.where(np.abs(x) < 9.5, np.abs(y - s * 5.15) - 0.05, 9.0), JAUNE * 0.95, 0.75)
        # Huile et traces de pneus.
        for a, b, r in ((-1.6, -1.4, 1.1), (3.6, 0.3, 0.8), (-4.2, -6.2, 0.9), (5.6, -1.1, 0.5), (0.9, 1.8, 0.5)):
            d = np.hypot(x - a, y - b) + 0.35 * bruit(p * 1.8, g + 34)
            t.eclat(-0.50 * np.clip((r - d) * 2.5, 0, 1))
        for a in (-1.25, 1.25):
            e = np.abs(y - a - 0.25 * np.sin(x * 0.35)) - 0.20
            t.eclat(np.where(x > -0.5, -0.16 * np.clip(-e / 0.05, 0, 1) * (0.7 + 0.4 * np.sign(np.sin((x + np.abs(y - a) * 1.2) * 2 * math.pi / 0.14))), 0))
        k = np.clip((x - 6.5) / 4 + 0.5 * bruit(p * 1.1, g + 35), 0, 1) * 0.45
        t.c += (BOUE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
        return t.c

    def outils(q, flou):
        u, v, k = q.T
        t = Toile(len(q), BLEU_OUTIL * 1.35, flou)
        a, b = np.abs((u / 0.05) % 1 - 0.5) * 0.05, np.abs((v / 0.05) % 1 - 0.5) * 0.05
        t.pose(np.hypot(a, b) - 0.006, NOIR, 0.6)
        clair = METAL * 1.15
        for i in range(9):                              # clés, de la plus grande à la plus petite
            x0, l = -1.15 + 0.11 * i, 0.44 - 0.032 * i
            t.pose(boite(u, v, x0 - 0.010, x0 + 0.010, 0.30 - l, 0.30, 0.004), clair)
            for z in (0.30, 0.30 - l):
                d = np.hypot(u - x0, v - z)
                t.pose(d - 0.026, clair); t.pose(np.maximum(d - 0.013, -9), BLEU_OUTIL * 1.2)
        for i in range(6):                              # tournevis
            x0 = 0.02 + 0.075 * i
            t.pose(boite(u, v, x0 - 0.005, x0 + 0.005, -0.06, 0.18, 0.002), clair)
            t.pose(boite(u, v, x0 - 0.014, x0 + 0.014, 0.16, 0.28, 0.008), (ROUGE_OUTIL, JAUNE)[i % 2])
        for i, x0 in enumerate((0.62, 0.80, 0.98)):     # marteaux, massette
            t.pose(boite(u, v, x0 - 0.012, x0 + 0.012, -0.12, 0.26, 0.004), np.array((170, 128, 78)) / 255)
            t.pose(boite(u, v, x0 - 0.055 - 0.01 * i, x0 + 0.055 + 0.01 * i, 0.22, 0.28, 0.008), NOIR * 1.8)
        t.pose(boite(u, v, -1.15, -0.45, -0.36, -0.29, 0.01), clair)     # scie, niveau, règle
        t.pose(boite(u, v, -0.35, 0.25, -0.35, -0.30, 0.01), JAUNE)
        t.trait(np.hypot(u - 0.80, v + 0.28) - 0.09, NOIR * 1.3, 0.020, 1.0)
        t.eclat(0.04 * bruit(q * (6, 6, 1), g + 41))
        return t.c

    def tiroirs(couleur, n, graine):
        def f(q, flou):
            a, z, k = q.T
            t = Toile(len(q), couleur, flou)
            u = np.mod(k, 10)
            h = np.where(z > 0, z, 0)
            e = np.abs(((h - 0.06) / 0.80 * n) % 1 - 0.5) * 0.80 / n
            t.trait(0.40 / n - e, NOIR, 0.006, 0.8)
            t.pose(np.where(np.isin(u, (0, 2)), np.maximum(np.abs(e - 0.24 / n) - 0.008, 0.06 - a), 9.0), METAL)
            t.eclat(0.05 * bruit(q * (5, 5, 1), graine) - 0.1 * np.clip(0.3 - z, 0, 1))
            return t.c
        return f

    def caisse_(q, flou):
        a, z, k = q.T
        t = Toile(len(q), np.array((168, 136, 92)) / 255, flou)
        e = np.abs((z / 0.145) % 1 - 0.5) * 0.145
        t.trait(0.0725 - e, NOIR, 0.006, 0.7)
        t.eclat(0.12 * bruit(np.stack([a * 2.0, z * 26, k], 1), g + 51) + (hasard(np.floor(z / 0.145) + k * 7, 65.0) - 0.5) * 0.18)
        ecrire(t, 'PIECES', 0.16, a, z, 0.24, 0.28, NOIR * 1.3, 0.85, flou=0.003)
        return t.c

    def film(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), np.array((150, 164, 166)) / 255, flou)
        t.eclat(0.12 * bruit(q * (3, 1.5, 1), g + 53) + 0.10 * np.sin(u * 9 + v * 4) * 0.5)
        t.trait(np.abs(u) - 0.25, TOILE * 0.7, 0.012, 0.9); t.trait(v, TOILE * 0.7, 0.012, 0.9)
        return t.c

    def porte(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), VERT_CE * 0.95, flou)
        t.trait(boite(u, v, -0.40, 0.40, 0.12, 0.95, 0.03), NOIR, 0.006, 0.6)
        t.pose(boite(u, v, -0.26, 0.26, 1.25, 1.80, 0.02), VITRE * 1.6)
        t.pose(boite(u, v, 0.30, 0.38, 0.98, 1.06, 0.01), METAL)
        t.eclat(0.05 * bruit(q * (4, 4, 1), g + 55))
        return t.c

    def huile(q, flou):
        t = Toile(len(q), np.array((24, 20, 16)) / 255, flou)
        t.eclat(0.3 * np.clip(bruit(q * (2, 2, 1), g + 57), 0, 1))
        return t.c

    m = peindre_caisse
    return {
        **peintres_futs(), 'toile': toile_, 'toile-pignon': pignon_, 'toile-dedans': dedans, 'toile-roulee': gris(TOILE * 0.95, g + 60, 2.4), 'sangle-a': gris(NOIR * 1.8, g + 61), 'film': film, 'porte-a': porte, 'dalle': dalle,
        'galva-a': gris(GALVA, g + 62, 2.0), 'beton-a': gris(BETON * 0.94, g + 63, 2.4), 'noir': gris(NOIR * 1.4, g + 64, 1.8), 'bois-a': gris(np.array((166, 130, 86)) / 255, g + 65, 2.6), 'tiroirs': tiroirs(BLEU_OUTIL * 1.1, 4, g + 66), 'bleu-a': gris(BLEU_OUTIL * 1.1, g + 67, 1.6),
        'outils': outils, 'fonte-a': gris(np.array((84, 92, 96)) / 255, g + 68, 2.2), 'bac': gris(np.array((186, 92, 30)) / 255, g + 69, 1.6), 'bac-dedans': gris(NOIR * 1.9, g + 70, 3.0), 'servante': tiroirs(ROUGE_OUTIL, 6, g + 71), 'servante-dessus': gris(ROUGE_OUTIL * 0.9, g + 72),
        'moteur-a': gris(np.array((96, 108, 98)) / 255, g + 73, 2.8), 'culasse': gris(np.array((132, 134, 130)) / 255, g + 74, 2.8), 'echappement-a': gris(np.array((112, 84, 66)) / 255, g + 75, 2.6), 'jaune-a': gris(JAUNE * 0.95, g + 76, 2.0), 'poutre-a': gris(JAUNE * 0.95, g + 77, 1.6), 'rouge-a': gris(ROUGE_OUTIL * 1.05, g + 78),
        'pneu': peindre_pneu(0.62, 0.62 * 0.52, g + 79, 0.2), 'dedans-pneu': gris(NOIR * 0.9, g + 83, 2.0), 'caisse-a': caisse_, 'huile': huile, 'lampe-a': gris(np.array((232, 232, 220)) / 255, g + 80), 'rouge': gris(ROUGE_FR * 0.9, g + 81, 1.4), 'armoire-a': gris(np.array((158, 162, 158)) / 255, g + 82, 1.4),
    }

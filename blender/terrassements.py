# Terrain travaillé par le génie (E-01) : champ de mines, tronçon de piste sommaire, fosse commune. Importé par
# constructions.py. Ne se lance pas seul.
#
# Le terrain du jeu n'est pas creusé sous eux : ce qui est en creux est entouré de déblais. Formes relevées sur des
# photographies (approchées, à vérifier).
from colis import palette_nue, peintres_palette
from defenses import corniere, hasard, lames, peindre_acier
from depots import panneau, peindre_panneau
from engins import *
from piles import peintres_sacs, sac as sac_papier, seul
from stocks import housse, peindre_housse

TERRE = np.array((118, 94, 66)) / 255
TERRE_FRAICHE = np.array((98, 74, 50)) / 255
CHAUX = np.array((222, 220, 210)) / 255


def tertre(x, y, r, h, graine, sorte='terre', n=14, plan=None, creux=0.0):
    """Petit tas de terre au contour irrégulier, son bord sous le sol ; `creux` : milieu tassé."""
    a = np.linspace(0, 2 * math.pi, n + 1)
    k = np.array([0.0, 0.35, 0.65, 0.88, 1.0])
    f = 1 + 0.22 * bruit(np.stack([np.cos(a) * 1.3 + graine * 3.1, np.sin(a) * 1.3, 0 * a], 1), 9601)
    f[-1] = f[0]
    R = r * k[:, None] * f
    P = np.stack([x + R * np.cos(a), y + R * np.sin(a), np.repeat((h * (1 - k ** 2) - creux * (1 - k) ** 2)[:, None], n + 1, 1)], 2)
    P[..., 2] += 0.35 * h * bruit(P.reshape(-1, 3) * (5.0, 5.0, 0) + (0, 0, graine), 9602).reshape(P.shape[:2]) * (1 - k)[:, None]
    P[-1, :, 2] = -0.004
    nappe(P, P[..., :2] - (x, y), plan or plan_neuf('tertre'), sorte, (0, 0, 1), (2, 2), densite=0.6, lisse=True)


def peindre_terre(couleur, graine, herbe=0.0):
    def f(q, flou):
        p = q * (1, 1, 1.5)
        t = Toile(len(q), couleur, flou)
        t.eclat(0.12 * bruit(p * 1.7, graine) + 0.13 * bruit(p * 7.0, graine + 1) + 0.12 * bruit(p * 24.0, graine + 2))
        t.pose(0.55 - bruit(p * 17.0, graine + 3), couleur * 1.35, 0.55)        # cailloux
        if herbe:
            k = np.clip(bruit(p * 2.3, graine + 4) + 0.6 * bruit(p * 9.0, graine + 5) - 0.45, 0, 1) * 1.4 * herbe
            t.c += (np.array((88, 96, 54), np.float32) / 255 - t.c) * np.clip(k, 0, 0.8)[:, None].astype(np.float32)
        return t.c
    return f


# ---------------------------------------------------------------------------
# Champ de mines : 10 × 10 m, clôture de deux fils barbelés, panneaux, mines antichars à demi enterrées.


def panneau_mines(x, y, cap, z=0.86):
    """Triangle rouge, pointe en bas, pendu au fil du haut."""
    c, s = math.cos(math.radians(cap)), math.sin(math.radians(cap))
    T = [(-0.17, 0.0), (0.0, -0.29), (0.17, 0.0)]
    for k, plan in ((1, 'panneau-mines'), (-1, 'dos-mines')):
        f = face((x + c * 0.012 * k, y + s * 0.012 * k, z), (-s * k, c * k, 0), (0, 0, 1))
        plaque(f, T, 0.004, 'galva', 'mines', plan=plan, local=k, c=0.001, pas=(1, 1))
    for a in (-0.13, 0.13):
        tuyau([(x - s * a, y + c * a, z - 0.01), (x - s * a, y + c * a, z + 0.045)], 0.004, 'galva', 4, plan='attache')


def mine_antichar(x, y, z, cap):
    """Mine antichar à action de ventre : corps plat, tête magnétique, poignée repliée."""
    n = len(NAPPES)
    tourne((0, 0, 0), (0, 0, 1), [(-0.10, 0.14), (0.045, 0.14), (0.062, 0.128), (0.066, 0.085), (0.052, 0.080), (0.052, 0.0)], 'mine', 16, 'mine', (1, 2), peint=True)
    tourne((0.02, 0, 0.05), (0, 0, 1), [(0, 0.034), (0.022, 0.034), (0.028, 0.026), (0.028, 0.0)], 'mine-tete', 10, 'tete-mine')
    tuyau([(-0.11, -0.05, 0.055), (-0.155, -0.04, 0.03), (-0.155, 0.04, 0.03), (-0.11, 0.05, 0.055)], 0.007, 'mine-tete', 4, plan='poignee-mine')
    a = math.radians(cap)
    deplacer(n, np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1))), np.array((x, y, z)))


def mine_de_flanc(x, y, cap):
    """Mine à effet horizontal sur son affût, son fil de déclenchement tendu jusqu'à un piquet."""
    a = math.radians(cap)
    d, u = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    o = np.array((x, y, 0.34))
    tourne(o - d * 0.14, d, [(0, 0.0), (0, 0.075), (0.02, 0.095), (0.24, 0.10), (0.27, 0.10), (0.27, 0.088), (0.235, 0.0)], 'mine-tete', 16, 'mine-de-flanc', (1, 2))
    for s in (1, -1):
        barre(o + u * s * 0.10, o + u * s * 0.19 - d * 0.14 - (0, 0, 0.34), 0.011, 'galva', 5)
        barre(o + u * s * 0.10, o + u * s * 0.19 + d * 0.14 - (0, 0, 0.34), 0.011, 'galva', 5)
    barre(o + (0, 0, 0.10), o + (0, 0, 0.15), 0.012, 'galva', 5)
    e = o + d * 3.2 - (0, 0, 0.12)
    barre((e[0], e[1], 0.0), (e[0], e[1], 0.28), 0.010, 'bois', 5)
    tuyau([o + d * 0.12, (o + e) / 2 - (0, 0, 0.012), e], 0.0025, 'galva', 3, plan='fil-piege')


def champ_de_mines():
    L = 4.94
    pieux = [(x, s * L) for s in (-1, 1) for x in np.linspace(-L, L, 5)] + [(s * L, y) for s in (-1, 1) for y in (-L / 2, 0.0, L / 2)]
    for i, (x, y) in enumerate(pieux):
        h = hasard(np.array([i, i + 0.4, i + 0.8]), 21.0) - 0.5
        corniere((x, y, -0.02), (x + 0.05 * h[0], y + 0.05 * h[1], 1.02 + 0.04 * h[2]), 0.05, 0.008, 'piquet', (1, 0, 0), pas=(1, 1))
    F = []
    for cote in range(4):
        r = math.radians(90 * cote)
        R = np.array(((math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r))))
        for z in (0.42, 0.90):
            t = np.linspace(-L, L, 25)
            c = np.abs(np.cos((t + L) * math.pi / (L / 2)))
            xy = np.stack([t, 0 * t - L - 0.03], 1) @ R
            P = np.stack([xy[:, 0], xy[:, 1], z - 0.05 * (1 - c ** 2) * (1 + 0.5 * math.sin(cote * 3 + z * 9))], 1)
            tuyau(P, 0.0055, 'fil', 3, (4, 1), plan='fil-champ', bouts=False)
            F.append(lames(P, 0.20, 0.05, 0.045, cote + z))
        for t in (-2.47 / 2, 2.47 * 1.5) if cote % 2 else (-2.47 * 1.5, 2.47 / 2):
            x, y = np.array((t, -L - 0.045)) @ R
            panneau_mines(x, y, 90 * cote - 90, 0.845)
    F = np.concatenate(F)
    semis(F, np.tile([[(0, 0), (0.08, 0), (0.08, 0.04), (0, 0.04)]], (len(F), 1, 1)), 'lame', 'lames')
    # Mines : quatre rangées décalées, la terre remuée autour, une sur trois encore visible.
    k = 0
    for i in range(4):
        for j in range(4):
            h = hasard(np.array([k, k + 0.3, k + 0.6]), 23.0) - 0.5
            x, y = -3.7 + 2.35 * j + (0.9 if i % 2 else 0) - 0.45 + 0.5 * h[0], -3.6 + 2.4 * i + 0.5 * h[1]
            visible = k % 3 == 1
            tertre(x, y, 0.40 + 0.08 * h[2], 0.045 if visible else 0.085, k, plan=f'tertre-{k}')
            if visible:
                mine_antichar(x, y, 0.035, 360 * h[2])
            k += 1
    mine_de_flanc(-2.9, 2.55, -14)
    for i in range(26):                                 # touffes d'herbe sèche, laissées sur pied
        h = hasard(np.array([i, i + 0.2, i + 0.4, i + 0.6]), 25.0)
        c = np.array((-4.6 + 9.2 * h[0], -4.6 + 9.2 * h[1], -0.01))
        a = 2 * math.pi * (h[2] + np.arange(7) / 7)
        l = 0.12 + 0.16 * hasard(np.arange(7) + i, 26.0)
        d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        e = np.stack([-np.sin(a), np.cos(a), 0 * a], 1) * 0.012
        b = c + d * 0.03
        s = c + d * (0.05 + l * 0.5)[:, None] + np.stack([0 * a, 0 * a, l], 1)
        semis(np.stack([b - e, b + e, s + e * 0.2, s - e * 0.2], 1), np.tile([[(0, 0), (0.024, 0), (0.016, 0.3), (0.008, 0.3)]], (7, 1, 1)), 'herbe', 'brins', (0, 0, 1))

    def mines(q, flou):
        u, v, k = q.T
        t = Toile(len(q), np.array((178, 30, 26)) / 255, flou)
        T = [(-0.17, 0.0), (0.0, -0.29), (0.17, 0.0)]
        t.trait(poly(u, v, T) + 0.010, BLANC_FR, 0.005, 1.0)
        for kk in (1, -1):
            ecrire(t, 'MINES', 0.044, u, v, -0.073, -0.066, BLANC_FR, k * kk > 0, flou=0.0012, points=90)
        # Tête de mort : crâne, orbites, mâchoire, tibias.
        d = np.minimum(np.hypot(u, (v + 0.125) * 1.05) - 0.030, boite(u, v, -0.016, 0.016, -0.168, -0.14, 0.004))
        o = np.minimum(np.abs(u * 0.55 + (v + 0.158)) , np.abs(-u * 0.55 + (v + 0.158))) - 0.005
        t.pose(np.where(np.abs(u) < 0.052, o, 9.0), BLANC_FR); t.pose(d - 0.004, np.array((178, 30, 26)) / 255); t.pose(d, BLANC_FR)
        t.pose(np.hypot(np.abs(u) - 0.012, v + 0.127) - 0.0075, NOIR); t.pose(np.hypot(u, v + 0.142) - 0.004, NOIR)
        t.eclat(0.06 * bruit(q * (18, 18, 1), 9611))
        coulures(t, u * 4 + 3 * k, v * 4 + 1.4, 9612, 0.9)
        return t.c

    def mine(q, flou):
        h, r, a = q.T
        t = Toile(len(q), np.array((86, 90, 58)) / 255, flou)
        p = np.stack([r * np.cos(a), r * np.sin(a), h], 1)
        t.eclat(0.08 * bruit(p * 14.0, 9614))
        t.trait(np.where(h > 0.03, r - 0.105, 9.0), NOIR, 0.003, 0.5)
        ecrire(t, 'MI AC', 0.030, p[:, 0], p[:, 1], -0.045, -0.062, JAUNE, h > 0.04, flou=0.0015)
        k = np.clip(0.35 + 0.7 * bruit(p * 9.0, 9615), 0, 0.75)
        t.c += (TERRE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
        return t.c

    g = 9620
    return {'piquet': peindre_acier(VERT_CE * 0.8, g, 0.45), 'fil': gris(np.array((132, 124, 112)) / 255, g + 1, 1.6), 'lame': gris(np.array((150, 146, 138)) / 255, g + 2, 1.5), 'galva': gris(METAL * 0.7, g + 3, 2.0),
            'mines': mines, 'mine': mine, 'mine-tete': gris(np.array((74, 78, 52)) / 255, g + 4, 2.0), 'terre': peindre_terre(TERRE_FRAICHE * 1.05, g + 5, 0.5), 'bois': gris(np.array((140, 110, 74)) / 255, g + 9), 'herbe': gris(np.array((150, 138, 84)) / 255, g + 10, 2.0)}


# ---------------------------------------------------------------------------
# Piste sommaire : tronçon de 60 × 30 m, terre compactée, bourrelets de la niveleuse, balises. Deux tronçons se
# suivent le long de X : leur profil en travers est le même aux deux bouts.


def balise(x, y, k):
    """Balise de bord : cône bas orange et blanc sur sa semelle, lampe à éclats une fois sur deux."""
    pave(repere((x, y, 0.05), 9 * (hasard(k, 31.0) - 0.5)), -0.24, 0.24, -0.24, 0.24, 0.0, 0.035, 'noir', 'noir', plan='semelle-balise', pas=(1, 1))
    tourne((x, y, 0.085), (0, 0, 1), [(0, 0.17), (0.02, 0.165), (0.42, 0.055), (0.44, 0.04), (0.44, 0.0)], 'cone', 12, 'cone-balise', (1, 2), peint=True)
    if k % 2 == 0:
        tourne((x, y, 0.52), (0, 0, 1), [(0, 0.045), (0.05, 0.045), (0.06, 0.055), (0.12, 0.05), (0.145, 0.025), (0.145, 0.0)], 'lampe', 10, 'lampe-balise', (1, 2))


def panneau_de_bord(x, y, s):
    """Panneau de toile orange tendu en travers du bord, cloué au sol sur ses piquets."""
    f = face((x, y, 0.62), (s, 0, 0), (0, -0.35 * s, 1))
    plaque(f, cadre(-0.9, 0.9, -0.42, 0.42), 0.02, 'toile-orange', plan='toile-orange', c=0.004, pas=(1, 1))
    for a in (-0.88, 0.88):
        barre((x + a, y + 0.16 * s, 0.0), (x + a, y - 0.15 * s, 1.08), 0.022, 'bois', 5, (1, 1))
        barre((x + a, y + 0.55 * s, 0.03), (x + a, y - 0.10 * s, 0.90), 0.018, 'bois', 5, (0, 0))


def piste_sommaire():
    X, Y = np.linspace(-30, 30, 61), np.concatenate([[-15.0, -14.6, -14.2, -13.7, -13.2, -12.6], np.linspace(-12, 12, 21), [12.6, 13.2, 13.7, 14.2, 14.6, 15.0]])
    x, y = np.meshgrid(X, Y, indexing='ij')
    p = np.stack([x.ravel(), y.ravel(), 0 * x.ravel()], 1)
    b = lambda f, g: bruit(p * f, g).reshape(x.shape)
    m = np.clip((30 - np.abs(x)) / 5, 0, 1)             # rien ne dépend de x aux deux bouts
    a = np.abs(y)
    z = 0.10 - 0.05 * (a / 13) ** 2                     # bombement
    z += 0.26 * np.exp(-((a - 13.7 - 0.25 * m * b((0.25, 0.4, 1), 9631)) / 0.42) ** 2) * (1 + 0.5 * m * b((0.7, 0.8, 1), 9632))
    z += m * (0.012 * b((0.5, 0.9, 1), 9633) + 0.03 * np.clip(a - 13, 0, 1) * b((2.1, 2.1, 1), 9634))
    z = np.where(a > 14.9, -0.03, np.where(a > 14.5, np.minimum(z, 0.05), z))
    P = np.stack([x, y, z], 2)
    nappe(P, P[..., :2], 'piste', 'piste', (0, 0, 1), (3, 2), densite=0.34, lisse=True)
    k = 0
    for i in range(8):
        for s in (-1, 1):
            balise(-26.25 + 7.5 * i, s * 12.9, k); k += 1
    for s in (-1, 1):
        for i in (-1, 1):
            panneau_de_bord(i * 15.0, s * 14.35, s)
    pierre = lambda r: tourne((0, 0, 0), (0, 0, 1), [(-r * 0.6, 0.0), (-r * 0.5, r * 0.75), (0.0, r), (r * 0.45, r * 0.7), (r * 0.6, 0.0)], 'pierre', 7, 'pierre', (0, 0))
    with nappes.atelier():
        pierre(0.2)
        deplacer(len(NAPPES) - 1, np.eye(3), np.array(seul(0)((0, 0, 0.3))))
    for i in range(70):                                 # cailloux rejetés sur les bourrelets
        h = hasard(np.array([i, i + 0.2, i + 0.4, i + 0.6]), 33.0)
        r = 0.06 + 0.14 * h[2] ** 2
        o = np.array((-29 + 58 * h[0], (1 if i % 2 else -1) * (13.3 + 1.1 * h[1]), 0.22 - 0.16 * h[1]))
        n = len(NAPPES)
        pierre(r)
        c, s_ = math.cos(6.3 * h[3]), math.sin(6.3 * h[3])
        deplacer(n, np.array(((c * 1.25, -s_, 0.1), (s_ * 1.25, c, 0.15), (-0.1, -0.15, 0.8))), o)

    def piste(q, flou):
        x, y, z = q.T
        m = np.clip((30 - np.abs(x)) / 4, 0, 1)
        p = np.stack([x, y, 0 * x], 1)
        t = Toile(len(q), TERRE * 1.16, flou)
        c = np.clip((13.2 - np.abs(y)) / 0.8, 0, 1)     # dans l'emprise roulée
        t.eclat(m * (0.09 * bruit(p * (0.10, 0.22, 1), 9641) + 0.07 * bruit(p * (0.5, 0.8, 1), 9642)) + 0.07 * bruit(p * 3.1, 9643) + 0.06 * bruit(p * 11.0, 9644))
        # Passes de la niveleuse et du compacteur, en long.
        t.eclat(c * (0.05 * bruit(np.stack([x * 0.05 * m, y * 2.6, 0 * x], 1), 9645) + 0.04 * bruit(np.stack([x * 0.2 * m, y * 8.0, 0 * x], 1), 9646)))
        t.trait(np.where(c > 0.5, (y / 2.13 - np.round(y / 2.13)) * 2.13 + 0.05 * m * bruit(p * (0.3, 0.1, 1), 9647), 9.0), TERRE * 0.72, 0.035, 0.45)
        # Traces des trains d'atterrissage, gomme et poussière tassée.
        for a, l, f in ((-3.6, 0.55, 0.30), (3.6, 0.55, 0.30), (-2.5, 0.4, 0.22), (2.5, 0.4, 0.22), (0.0, 0.35, 0.22)):
            e = np.abs(y - a - 0.35 * m * bruit(p * (0.06, 0.0, 1) + (a, 0, 0), 9648))
            t.eclat(-f * np.exp(-(e / l) ** 2) * (0.75 + 0.4 * m * bruit(p * (0.35, 2.0, 1), 9649)))
        t.pose(np.where(c < 0.6, 0.6 - bruit(p * 9.0, 9650), 0.76 - bruit(p * 12.0, 9650)), TERRE * 1.45, 0.3)
        k = np.clip((np.abs(y) - 13.4) / 1.4 + 0.5 * bruit(p * 1.6, 9651) - 0.15, 0, 1) * np.where(np.abs(y) > 13.2, 1, 0)
        t.c += (np.array((106, 104, 62), np.float32) / 255 - t.c) * (0.65 * k)[:, None].astype(np.float32)
        return t.c

    def cone(q, flou):
        h, r, a = q.T
        t = Toile(len(q), np.array((214, 92, 26)) / 255, flou)
        t.pose(np.abs(h - 0.25) - 0.055, BLANC_FR)
        p = np.stack([np.cos(a), np.sin(a), h * 5], 1)
        t.eclat(0.07 * bruit(p * 3.0, 9653))
        k = np.clip(1 - h / 0.18, 0, 1) * 0.6 + 0.12
        t.c += (TERRE.astype(np.float32) * 1.1 - t.c) * k[:, None].astype(np.float32)
        return t.c

    def toile(q, flou):
        t = Toile(len(q), np.array((210, 84, 24)) / 255, flou)
        t.eclat(0.10 * bruit(q * (1.6, 1.6, 3.0), 9655) + 0.04 * bruit(q * 14.0, 9656))
        k = np.clip(0.55 - q[:, 2], 0, 0.4)
        t.c += (TERRE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
        return t.c

    g = 9660
    return {'piste': piste, 'cone': cone, 'toile-orange': toile, 'noir': gris(NOIR * 1.6, g, 2.0), 'lampe': gris(np.array((226, 160, 50)) / 255, g + 1), 'bois': gris(np.array((150, 120, 82)) / 255, g + 2, 2.0), 'pierre': gris(np.array((150, 138, 118)) / 255, g + 3, 3.0)}


# ---------------------------------------------------------------------------
# Fosse commune : 12 × 5 × 0,8 m, tranchée entre ses déblais, corps en housses alignés sous la chaux.


def pelle(o, cap, penche, sorte_manche='bois'):
    """Pelle plantée dans la terre."""
    p = lambda v: np.asarray(o, float) + np.array(v, float) @ np.array(((math.cos(cap), math.sin(cap), 0), (-math.sin(cap), math.cos(cap), 0), (0, 0, 1)))
    d = np.array((math.sin(penche), 0, math.cos(penche)))
    barre(p(d * 0.12), p(d * 1.18), 0.017, sorte_manche, 6, (1, 2))
    barre(p(d * 1.18 - (0, 0.055, 0)), p(d * 1.18 + (0, 0.055, 0)), 0.016, sorte_manche, 6)
    f = face(p(d * 0.0), p((0, 1, 0)) - p((0, 0, 0)), p(d) - p((0, 0, 0)))
    plaque(f, [(-0.10, 0.20), (-0.095, -0.02), (0.0, -0.12), (0.095, -0.02), (0.10, 0.20)], 0.006, 'fer', plan='fer-pelle', c=0.002)
    plaque(face(p(d * 0.0), p((0, 0, 0)) - p((0, 1, 0)), p(d) - p((0, 0, 0))), [(-0.10, 0.20), (-0.095, -0.02), (0.0, -0.12), (0.095, -0.02), (0.10, 0.20)], 0.006, 'fer', plan='fer-pelle', c=0.002)


def fosse_commune():
    X, Y = np.linspace(-6, 6, 61), np.linspace(-2.5, 2.5, 27)
    x, y = np.meshgrid(X, Y, indexing='ij')
    p = np.stack([x.ravel(), y.ravel(), 0 * x.ravel()], 1)
    b = lambda f, g: bruit(p * f, g).reshape(x.shape)
    d = np.maximum(np.abs(x + 0.35) - 4.55, np.abs(y) - 1.32) + 0.10 * b((1.4, 1.4, 1), 9671)      # distance au bord de la tranchée
    haut = 0.62 + 0.16 * b((0.7, 0.9, 1), 9672)
    z = haut * np.clip(d / 0.30, 0, 1) ** 0.8 * np.clip((1.12 - d) / 0.72, 0, 1) ** 0.9
    rampe = np.clip((x - 3.6) / 1.0, 0, 1) * np.clip((1.30 - np.abs(y)) / 0.35, 0, 1)               # descente des engins, à l'avant
    aire = np.clip(np.minimum(1.3 - np.abs(x - 5.2), 1.0 - np.abs(y + 1.95)) / 0.35, 0, 1)         # place de la palette
    z = z * (1 - 0.88 * rampe) * (1 - 0.92 * aire) + 0.03
    z += 0.05 * b((3.0, 3.0, 1), 9673) * np.clip(z * 3, 0, 1) + 0.012 * b((2.2, 2.2, 1), 9674)
    bord = (np.abs(x) > 5.99) | (np.abs(y) > 2.49)
    z = np.where(bord, -0.03, z)
    P = np.stack([x, y, z], 2)
    nappe(P, P[..., :2], 'fosse', 'fosse', (0, 0, 1), (2, 2), densite=0.7, q=np.stack([x, y, d], 2), lisse=True)
    # Corps en housses, sur deux rangs, tête-bêche ; les derniers pas encore couverts.
    k = 0
    for i in range(9):
        h = hasard(np.array([i, i + 0.2, i + 0.4, i + 0.6]), 41.0) - 0.5
        if i == 7:
            continue
        housse(repere((-4.35 + 0.86 * i + 0.06 * h[0], 0.05 * h[1] + 0.1, 0.035 - (0.10 if i < 4 else 0.02)), 90 + (180 if i % 2 else 0) + 5 * h[2]), k % 3)
        k += 1
    # Chaux : palette de sacs, seau, pelles ; ruban de chantier et panneau.
    palette_nue(repere((5.10, -1.85, 0.05), 8, 0))
    for i in range(7):
        c, r = i % 4, i // 4
        sac_papier(repere((5.10 - 0.29 + 0.58 * (c % 2), -1.85 - 0.19 + 0.38 * (c // 2), 0.195 + 0.125 * r), 8), i % 3)
    pelle((2.4, 1.86, 0.58), 0.6, 0.18); pelle((-0.9, -1.92, 0.60), 2.6, 0.22)
    S = [(-5.85, -2.35), (-5.85, 2.35), (0.0, 2.42), (5.75, 2.35)]
    for x_, y_ in S + [(0.0, -2.42)]:
        barre((x_, y_, -0.02), (x_, y_, 1.05), 0.012, 'fer', 6, (1, 2))
        tourne((x_, y_, 1.03), (0, 0, 1), [(0, 0.0), (0, 0.022), (0.03, 0.022), (0.04, 0.0)], 'rubalise', 8, 'bouchon')
    for a, c in ((S[0], S[1]), (S[1], S[2]), (S[2], S[3]), (S[0], (0.0, -2.42))):
        a, c = np.array((*a, 0.93)), np.array((*c, 0.93))
        t = np.linspace(0, 1, 9)
        m = a + (c - a) * t[:, None] - np.stack([0 * t, 0 * t, 0.30 * t * (1 - t)], 1)
        w = np.stack([0 * t, 0 * t, 0.035 * np.cos(2.2 * np.sin(t * 9))], 1)
        n = np.cross(c - a, (0, 0, 1)); n /= np.linalg.norm(n)
        w += n * (0.035 * np.sin(2.2 * np.sin(t * 9)))[:, None]
        l = np.linalg.norm(c - a) * t
        for sens in (n, -n):
            nappe([m - w, m + w], [np.stack([l, 0 * l], 1), np.stack([l, 0 * l + 0.07], 1)], 'rubalise-' + f'{np.linalg.norm(c - a):.1f}', 'rubalise', sens, (1, 2), q=[np.stack([l, 0 * l, 0 * l], 1), np.stack([l, 0 * l + 0.07, 0 * l], 1)])
    panneau(5.55, 1.55, 0, 'panneau-fosse', 1.45)

    def fosse(q, flou):
        x, y, d = q.T
        p = np.stack([x, y, 0 * x], 1)
        t = Toile(len(q), TERRE_FRAICHE, flou)
        t.eclat(0.13 * bruit(p * 1.7, 9681) + 0.13 * bruit(p * 7.0, 9682) + 0.11 * bruit(p * 24.0, 9683))
        t.pose(np.where((np.abs(d - 0.76) < 0.42) | (np.abs(d - 0.15) < 0.2), 9.0, 0.68 - bruit(p * 19.0, 9684)), TERRE_FRAICHE * 1.4, 0.35)
        t.eclat(np.where(d < 0.25, -0.30 * np.clip((0.25 - d) / 0.3, 0, 1), 0))
        k = np.clip((d - 0.75) * 1.6 + 0.5 * bruit(p * 2.0, 9685), 0, 1)
        t.c += (np.array((112, 104, 66), np.float32) / 255 - t.c) * (0.5 * k)[:, None].astype(np.float32)
        # Chaux jetée au fond, plus épaisse sur les premiers rangs.
        c = np.clip(1.05 - (x + 3.0) * 0.22 + 0.9 * bruit(p * (1.3, 1.0, 1), 9686) + 0.4 * bruit(p * 6.0, 9687), 0, 1) * np.clip((0.12 - d) / 0.2, 0, 1)
        t.c += (CHAUX.astype(np.float32) - t.c) * (0.85 * c)[:, None].astype(np.float32)
        r = np.where((x > 3.4) & (d > -0.4), np.abs(np.abs(y) - 0.8) - 0.18, 9.0)       # traces de chenilles sur la rampe
        t.eclat(np.where(r < 0, -0.12 + 0.09 * np.sin(x * 2 * math.pi / 0.16), 0))
        return t.c

    def housse_(q, flou):
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = peindre_housse(q, flou)
        k = np.clip(0.25 + 0.9 * bruit(q * (3.0, 3.0, 2.0), 9691) + 0.5 * bruit(q * 11.0, 9692), 0, 0.8) * np.clip(q[:, 2] / 0.1, 0.2, 1)
        t.c += (CHAUX.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
        return t.c

    def rubalise(q, flou):
        x, z, _ = q.T
        t = Toile(len(q), BLANC_FR, flou)
        t.pose(np.abs(((x + z) / 0.30) % 1 - 0.5) * 0.30 - 0.075, ROUGE_FR)
        return t.c

    g = 9695
    return {**peintres_sacs(), **peintres_palette(), 'fosse': fosse, 'housse': housse_, 'poignee-housse': gris(NOIR * 1.6, g), 'bois': gris(np.array((150, 116, 74)) / 255, g + 1, 2.0), 'fer': gris(METAL * 0.62, g + 2, 2.4), 'rubalise': rubalise, 'galva': gris(METAL * 0.72, g + 3),
            'panneau-fosse': peindre_panneau((('ZONE SANITAIRE', 0.055, 0.105, 0.60), ('ACCES INTERDIT', 0.055, 0.115, 0.48), ('PORT DU MASQUE', 0.042, 0.155, 0.30), ('OBLIGATOIRE', 0.042, 0.195, 0.22)))}

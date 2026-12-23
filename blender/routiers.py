# Camions, bus et car civils, et leurs épaves (E-01) : importé par civils.py. Sans marque ni modèle réel. La cabine
# et la caisse d'un bus sont des gabarits de voitures.py ; châssis, caisses et citerne sont ici.
from voitures import *
from voitures import epave as epave_de, neuve as neuve_de

ALU_CLAIR = np.array((176, 180, 182)) / 255
R, RJ = 0.50, 0.29


def vieux(couleur, etat, graine, dessin=None, bas=0.8):
    """Peinture d'un élément ajouté : sa couleur, son dessin, puis l'usure de l'état."""
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        if dessin:
            dessin(t, q)
        usure(t, q, etat, graine, bas, float(np.mean(couleur)))
        return t.c
    return f


# ---------------------------------------------------------------------------
# Cabine.


def devant_cabine(z0, z1, l=1.02):
    """Pare-brise et essuie-glaces peints, plis de la face avant."""
    def f(a, y, z):
        v = boite(y, z, -l, l, z0, z1, 0.09)
        d = [(v - 0.05, NOIR), (v, None)]
        for s in (-0.62, 0.02, 0.62):
            d.append((poly(y, z, [(s - 0.30, z0 + 0.02), (s - 0.29, z0 + 0.02), (s + 0.17, z0 + 0.34), (s + 0.155, z0 + 0.35)]) - 0.006, PLASTIQUE))
        return d
    return f


CABINE = dict(avant=[(0, 0.04), (0.04, 0.10), (0.20, 0.13), (0.235, 0.10), (0.42, 0.085), (0.75, 0.04), (1, 0.0)], arriere=[(0, 0), (1, 0)],
              roue=R, l=0.31, rj=RJ, rond=0.06, coin=6, coin_avant=6, poids_lourd=True, hayon=False, baie=(99.0, 99.0), lunette=(-99.0, -99.0), miroirs=None,
              sorte_poignee='plastique', debord=0.34, debord_ar=-9.0, arrieres=(), derriere=lambda a, y, z: [], nervures=(), branches=5)


def cabine(x1, long, toit, **k):
    """Gabarit d'une cabine avancée, de sa face avant `x1` sur `long` mètres ; `toit` : hauteur du pavillon à l'arrière."""
    x0 = x1 - long
    xa = x1 - 1.22
    return Gabarit([
        (x1, 1.19, 0.42, 1.50, 1.09, 3.02, 3.07),
        (x1 - 0.20, 1.245, 0.40, 1.55, 1.155, 3.13, 3.19),
        (x1 - 0.75, 1.25, 0.40, 1.58, 1.165, 0.5 * (3.2 + toit), 0.5 * (3.2 + toit) + 0.07),
        (x0 + 0.30, 1.25, 0.40, 1.58, 1.165, toit, toit + 0.07),
        (x0, 1.24, 0.42, 1.58, 1.155, toit - 0.01, toit + 0.06)],
        essieux=(xa,), portes=[[(x1 - 1.72, 1.06), (x1 - 0.36, 1.06), (x1 - 0.30, 1.55), (x1 - 0.42, 2.86), (x1 - 1.72, 2.86)]],
        vitrees=[(x1 - 1.52, x1 - 0.30)], glaces=[(x1 - 1.49, x1 - 0.33)], linteau=2.70, poignees=[(x1 - 1.55, 1.36)],
        phares=[([(0.74, 0.74), (1.05, 0.76), (1.24, 0.84), (1.24, 0.98), (1.02, 0.97), (0.74, 0.90)], BLANC_FEU, True),
                ([(0.70, 0.50), (0.90, 0.50), (0.90, 0.58), (0.70, 0.58)], ORANGE_FEU, False)],
        calandre=[([(-0.1, 1.02), (0.88, 1.02), (0.92, 1.22), (-0.1, 1.22)], PLASTIQUE), ([(-0.1, 1.30), (0.93, 1.30), (0.95, 1.46), (-0.1, 1.46)], PLASTIQUE),
                  ([(-0.1, 0.46), (0.56, 0.46), (0.56, 0.62), (-0.1, 0.62)], PLASTIQUE)],
        bouclier=(0.70, -9.0), devant=devant_cabine(1.72, 2.80), plaques=(0.135, 0.68), zt=toit, milieu=x0 + 0.6, **{**CABINE, **k})


def equipement_cabine(x1):
    """Visière, rétroviseurs sur leurs bras, marchepieds."""
    def f(g, etat):
        if etat != 'brulee':
            poutre((x1 + 0.10, -1.02, 2.93), (x1 + 0.10, 1.02, 2.93), 0.26, 0.022, 'visiere', haut=(0.35, 0, 1), pas=(1, 1), plan='visiere')
            for s in (1, -1):
                retroviseur((x1 - 0.28, s * 1.16, 2.62), s, 0.44, 0.24, ((0.18, 0.20, 0.05), (0.02, 0.03, -0.32)))
                pave(repere((x1 - 0.02, s * 1.30, 1.78)), -0.05, 0.05, -0.08, 0.08, 0.0, 0.20, 'plastique', plan='grand-angle')
        for s in (1, -1):
            for z in (0.52, 0.80):
                pave(repere((x1 - 0.40, s * 1.235, z)), -0.16, 0.16, -0.03, 0.012, 0.0, 0.05, 'plastique', plan='marche')
    return f


def chassis(x0, x1, roues, reservoir=None):
    """Longerons, traverses, ailes, réservoir et batterie d'un porteur, entre `x0` et `x1`."""
    def f(g, etat):
        for s in (1, -1):
            poutre((x0, s * 0.42, 0.86), (x1, s * 0.42, 0.86), 0.09, 0.26, 'chassis', pas=(1, 1), plan='longeron')
        for x in np.arange(x0 + 0.3, x1, 0.9):
            poutre((x, -0.42, 0.86), (x, 0.42, 0.86), 0.07, 0.18, 'chassis', pas=(0, 0), plan='traverse')
        for x in roues:
            barre((x, -0.95, R), (x, 0.95, R), 0.09, 'chassis', 6)
            tourne((x - 0.2, 0, R), (1, 0, 0), [(0, 0.0), (0.03, 0.14), (0.2, 0.22), (0.37, 0.14), (0.40, 0.0)], 'chassis', 10, 'pont')
        if reservoir:
            a, b = reservoir
            for s in (1, -1):
                loft([(0.48, rectangle(a, b, *sorted((s * 0.62, s * 1.14)))), (0.56, rectangle(a, b, *sorted((s * 0.56, s * 1.20)))),
                      (0.94, rectangle(a, b, *sorted((s * 0.56, s * 1.20)))), (1.02, rectangle(a, b, *sorted((s * 0.62, s * 1.14))))],
                     'reservoir', 'reservoir', 'reservoir', pas=(1, 1), plan='reservoir')
    return f


def aile_de_roue(x, w, l, a0=20, a1=160, sorte='plastique'):
    """Garde-boue en arc au-dessus d'une roue, des deux côtés."""
    a = np.radians(np.linspace(a0, a1, 7))
    r = R + 0.09
    for s in (1, -1):
        for d, k in ((0.012, 1), (0.0, -1)):
            P = np.array([[(x + (r + d) * math.cos(b), s * y, R + (r + d) * math.sin(b)) for b in a] for y in (w - l, w)])
            U = np.stack(np.broadcast_arrays(a[None] * r, np.array([[0.0], [l]])), 2)
            nappe(P, U, 'garde-boue', sorte, np.array([(x, s * w, R)] * 2), (1, 3))
            if k < 0:
                inverser(1)


def arriere_remorque(x, z=0.60):
    """Barre anti-encastrement, feux et plaque, à l'arrière d'une remorque ou d'un porteur."""
    def f(g, etat):
        poutre((x + 0.10, -1.18, z), (x + 0.10, 1.18, z), 0.06, 0.13, 'chassis', haut=(0, 0, 1), pas=(1, 1), plan='barre-ar')
        for s in (1, -1):
            barre((x + 0.13, s * 0.5, z), (x + 0.35, s * 0.42, 0.80), 0.04, 'chassis', 5)
            k = face((x + 0.068, -s * 0.98, z), (0, -1, 0), (0, 0, 1))
            for u, c in ((-0.10, 'feu-rouge'), (0.02, 'feu-orange'), (0.11, 'feu-blanc')):
                plaque(lambda p: k(np.asarray(p, float) + (u, 0, 0)), cadre(-0.05, 0.05, -0.05, 0.05), 0.02, 'plastique',
                       c if etat != 'brulee' else 'plastique', plan='feu-' + c, local=0, c=0.003)
        if etat != 'brulee':
            plaque_auto((x + 0.066, 0, z), -1)
    return f


# ---------------------------------------------------------------------------
# Caisses.


def caisse_fourgon(x0, x1, z0, z1, sorte='fourgon', l=1.275):
    """Caisse droite, cornières saillantes, portes arrière et leurs barres de fermeture."""
    def f(g, etat):
        w = l
        for s in (1, -1):
            P = np.array([[(x, s * w, z) for x in np.linspace(x0, x1, 15)] for z in np.linspace(z0, z1, 5)])
            nappe(P, P[..., [0, 2]], f'{sorte}-{s}', sorte, (0, s, 0), (4, 7))
        Y = np.linspace(-w, w, 7)
        P = np.array([[(x, y, z1 + 0.02 * (1 - (y / w) ** 2)) for x in np.linspace(x0, x1, 9)] for y in Y])
        nappe(P, P[..., :2], f'{sorte}-toit', 'toit-' + sorte, (0, 0, 1), (6, 8))
        for x, s, n in ((x1, 1, 'avant'), (x0, -1, 'arriere')):
            P = np.array([[(x, y, z) for y in np.linspace(-w, w, 5)] for z in np.linspace(z0, z1, 5)])
            nappe(P, P[..., 1:], f'{sorte}-{n}', f'{n}-{sorte}', (s, 0, 0), (4, 4))
        quad((x0, -w, z0), (x1, -w, z0), (x1, w, z0), (x0, w, z0), (0, 0, -1), 'chassis', densite=0.2)
        for s in (1, -1):
            for x in (x0, x1):
                poutre((x, s * w, z0), (x, s * w, z1 + 0.01), 0.07, 0.07, 'corniere', haut=(1, 0, 0), pas=(0, 0), plan='corniere')
            for z in (z0, z1):
                poutre((x0, s * w, z), (x1, s * w, z), 0.05, 0.10, 'corniere', pas=(1, 1), plan='longeron-caisse')
            if etat != 'brulee':
                for y in (0.18, 0.92):
                    barre((x0 - 0.025, s * y, z0 + 0.05), (x0 - 0.025, s * y, z1 - 0.05), 0.016, 'corniere', 5)
    return f


def dessin_fourgon(texte_, couleur, z, h):
    """Bande et inscription sur les flancs d'une caisse de déménageur."""
    def f(t, q):
        x, y, zz = q.T
        t.pose(np.abs(zz - z + h * 1.35) - h * 0.10, couleur)
        t.pose(np.abs(zz - z + h * 1.75) - h * 0.05, couleur)
        a = flancs(x, y)
        _, l = texte(texte_, h, ppm=300, flou=t.flou / 2)
        m = float(np.median(x))
        ecrire(t, texte_, h, a, zz, np.where(y > 0, -m, m) - l / 2, z - h / 2, couleur, flou=t.flou / 2, points=110)
        for b in np.arange(-12, 12, 1.22):
            t.trait(x - b, np.array((0.5, 0.5, 0.5)), 0.004, 0.35)
    return f


def dessin_portes(t, q):
    """Deux battants à l'arrière d'une caisse."""
    _, y, z = q.T
    t.trait(y, NOIR, 0.006, 0.9)
    for k in np.linspace(z.min() + 0.2, z.max() - 0.2, 4):
        t.pose(boite(np.abs(y), z, 1.05, 1.27, k - 0.05, k + 0.05, 0.01), PLASTIQUE)
        t.pose(boite(np.abs(y), z, 0.12, 0.24, z.min() + 0.55, z.min() + 0.65, 0.01), PLASTIQUE)


def dessin_rideau(couleur, texte_):
    """Rideau coulissant : plis, sangles et boucles, inscription, bas plus sombre."""
    def f(t, q):
        x, y, z = q.T
        p = np.stack([x, 0 * z, z * 0.12], 1)
        t.eclat(0.05 * np.sin(x * 9 + 0.8 * bruit(p * 3, 7101)) + 0.07 * bruit(p * (2.2, 1, 6), 7102))
        a = flancs(x, y)
        m = float(np.median(x))
        _, l = texte(texte_, 0.62, ppm=300, flou=t.flou / 2)
        ecrire(t, texte_, 0.62, a, z, np.where(y > 0, -m, m) - l / 2, 2.42, BLANC_FR, flou=t.flou / 2, points=150)
        t.pose(np.abs(z - 2.10) - 0.07, np.array((206, 150, 40)) / 255)
        e = np.abs((x / 0.62) % 1 - 0.5) * 0.62             # sangles tous les 62 cm, leur boucle en bas
        t.pose(np.where(z < 1.95, e - 0.022, 9.0), np.asarray(couleur) * 0.62)
        t.pose(np.maximum(e - 0.035, np.abs(z - 1.42) - 0.055), ALU_CLAIR * 0.85)
        t.pose(z - 1.27, ALU_CLAIR * 0.75)
    return f


def dessous_remorque(x0, x1, essieux):
    """Longerons, béquilles, ailes, protections latérales et coffre d'une semi-remorque."""
    def f(g, etat):
        for s in (1, -1):
            poutre((x0 + 0.1, s * 0.52, 0.98), (x1 - 0.2, s * 0.52, 0.98), 0.12, 0.30, 'chassis', pas=(1, 1), plan='longeron-remorque')
            x = x1 - 2.9                        # béquilles
            pave(repere((x, s * 0.80, 0.0)), -0.07, 0.07, -0.07, 0.07, 0.42, 1.05, 'chassis', plan='bequille')
            pave(repere((x, s * 0.80, 0.0)), -0.05, 0.05, -0.05, 0.05, 0.30, 0.42, 'chassis', plan='bequille-bas')
            plaque(face((x, s * 0.80, 0.27), (1, 0, 0), (0, 1, 0)), cadre(-0.15, 0.15, -0.12, 0.12), 0.03, 'chassis', plan='semelle')
            for z in (0.55, 0.85):              # protections latérales
                poutre((essieux[0] + 0.75, s * 1.22, z), (x1 - 3.4, s * 1.22, z), 0.03, 0.11, 'alu', pas=(1, 1), plan='lisse')
            for k in np.linspace(essieux[0] + 0.95, x1 - 3.6, 4):
                poutre((k, s * 1.19, 0.48), (k, s * 1.19, 1.08), 0.05, 0.04, 'chassis', haut=(1, 0, 0), pas=(0, 0), plan='montant-lisse')
        for x in np.arange(x0 + 0.6, x1 - 0.3, 1.2):
            poutre((x, -1.2, 1.09), (x, 1.2, 1.09), 0.06, 0.10, 'chassis', pas=(0, 0), plan='traverse-remorque')
        for x in essieux:
            barre((x, -0.95, R), (x, 0.95, R), 0.075, 'chassis', 6)
            aile_de_roue(x, 1.25, 0.40, 35, 145)
        pave(repere((x1 - 4.4, 0.92, 0.52)), -0.5, 0.5, -0.26, 0.26, 0.0, 0.46, 'chassis', plan='coffre')
    return f


def tracteur_nu(x):
    """Sellette, passerelle et flexibles, derrière la cabine."""
    def f(g, etat):
        plaque(face((x, 0, 1.0), (1, 0, 0), (0, 1, 0)), rond(0.46, 14), 0.09, 'chassis', plan='sellette', pas=(1, 2))
        pave(repere((x + 1.45, 0, 1.0)), -0.45, 0.45, -0.55, 0.55, 0.0, 0.03, 'alu', plan='passerelle')
        for y, sorte in ((-0.22, 'feu-rouge'), (0.0, 'plastique'), (0.22, 'feu-orange')):
            if etat != 'brulee':
                tuyau([(x + 2.05, y, 2.0), (x + 1.75, y, 1.45), (x + 1.45, y * 0.6, 1.55), (x + 1.32, y * 0.5, 2.0)], 0.018, sorte, 5, plan='flexible-' + sorte)
        aile_de_roue(x, 1.24, 0.60, 15, 165)
    return f


# ---------------------------------------------------------------------------
# Citerne.

XC = (-8.05, 4.55)


def section_citerne(x, a):
    """Cuve à section ovale, fonds bombés."""
    x0, x1 = XC
    e = min(x - x0, x1 - x)
    k = min(1.0, (1 - (1 - min(e / 0.42, 1.0)) ** 2) ** 0.5) if e < 0.42 else 1.0
    b, h = 1.25 * k, 0.92 * k
    return (x, b * sp(math.cos(a), 2.35), 2.28 + h * sp(math.sin(a), 2.35))


def citerne_routiere(g, etat):
    x0, x1 = XC
    X = [x0, x0 + 0.02, x0 + 0.10, x0 + 0.24, x0 + 0.42, *np.linspace(x0 + 1.6, x1 - 1.6, 8), x1 - 0.42, x1 - 0.24, x1 - 0.10, x1 - 0.02, x1]
    a = np.linspace(-math.pi / 2, 1.5 * math.pi, 29)
    A = np.array([[section_citerne(x, b) for b in a] for x in X])
    c = np.stack([np.array(X) * 0.96, 0 * np.array(X), np.full(len(X), 2.28)], 1)
    u = cumul(np.linalg.norm(np.diff(A, axis=0), axis=2).max(1))
    s = cumul(np.linalg.norm(np.diff(A[8], axis=0), axis=1))
    nappe(A, np.stack(np.broadcast_arrays(u[:, None], s[None]), 2), 'cuve', 'cuve', c, (2, 4), lisse=True)
    for x in np.linspace(x0 + 0.42, x1 - 0.42, 7):      # frettes
        P = np.array([[np.array(section_citerne(x, b)) * (1, 1.012, 1) + (d, 0, (0.012 if math.sin(b) > 0 else -0.012)) for b in a] for d in (-0.05, 0.05)])
        nappe(P, np.stack(np.broadcast_arrays(np.array([[0.0], [0.10]]), s[None]), 2), 'frette', 'alu', np.array([(x, 0, 2.28)] * 2), (0, 0), lisse=True)
    # Passerelle, garde-corps rabattu, trous d'homme.
    pave(repere((0, 0, 3.17)), x0 + 0.9, x1 - 0.9, -0.42, 0.42, 0.0, 0.05, 'alu', 'caillebotis', plan='passerelle-toit', pas=(1, 1))
    for x in np.linspace(x0 + 1.7, x1 - 1.7, 4):
        tourne((x, 0, 3.2), (0, 0, 1), [(0, 0.29), (0.10, 0.29), (0.10, 0.33), (0.13, 0.33), (0.16, 0.22), (0.17, 0.0)], 'alu', 16, 'trou-homme')
        barre((x - 0.3, 0.0, 3.36), (x + 0.3, 0.0, 3.36), 0.018, 'corniere', 5)
    for s in (1, -1):
        barre((x0 + 0.9, s * 0.43, 3.30), (x1 - 0.9, s * 0.43, 3.30), 0.018, 'alu', 5, (1, 2))
        for x in np.linspace(x0 + 0.95, x1 - 0.95, 6):
            barre((x, s * 0.43, 3.2), (x, s * 0.43, 3.30), 0.014, 'alu', 4)
    for y in (-0.62, -0.28):                            # échelle arrière
        barre((x0 - 0.06, y, 1.05), (x0 - 0.02, y, 2.75), 0.020, 'alu', 5)
        barre((x0 - 0.02, y, 2.75), (x0 + 0.45, y, 3.22), 0.020, 'alu', 5)
    for z in np.arange(1.2, 2.75, 0.28):
        barre((x0 - 0.05, -0.62, z), (x0 - 0.05, -0.28, z), 0.015, 'alu', 5)
    # Berceaux, coffre à vannes, tuyaux souples dans leurs gaines, plaques de danger.
    for x in (x0 + 1.4, x0 + 3.4, x1 - 1.0):
        pave(repere((x, 0, 1.10)), -0.12, 0.12, -0.80, 0.80, 0.0, 0.50, 'chassis', plan='berceau')
    pave(repere((-1.2, -1.02, 0.62)), -0.75, 0.75, -0.16, 0.20, 0.0, 0.62, 'alu', plan='coffre-vannes', pas=(1, 1))
    for s in (1, -1):
        tourne((x0 + 3.6, s * 1.02, 1.28), (1, 0, 0), [(0, 0.0), (0, 0.085), (4.6, 0.085), (4.6, 0.0)], 'gaine', 10, 'gaine', (1, 2))
    if etat != 'brulee':
        k = face((x0 - 0.07, 0.62, 1.45), (0, -1, 0), (0, 0, 1))
        plaque(k, cadre(-0.20, 0.20, -0.15, 0.15), 0.01, 'plastique', 'adr', plan='adr', local=0, c=0.002)


def peindre_adr(q, flou):
    """Plaque orange : carburant (33 / 1203)."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((232, 112, 24)) / 255, flou)
    for c, z in (('33', 0.072), ('1203', -0.072)):
        _, l = texte(c, 0.095, ppm=500, flou=flou / 2)
        ecrire(t, c, 0.095, u, v, -l / 2, z - 0.048, NOIR, flou=flou / 2)
    t.trait(v, NOIR, 0.007, 0.95)
    t.trait(boite(u, v, -0.19, 0.19, -0.14, 0.14), NOIR, 0.007, 0.95)
    return t.c


def dessin_cuve(t, q):
    x, y, z = q.T
    t.eclat(0.10 * np.clip((z - 2.3) / 0.9, -1, 1))
    t.pose(np.where(np.abs(y) > 0.6, np.abs(z - 2.24) - 0.17, 9.0), np.array((166, 40, 34)) / 255)
    a = flancs(x, y)
    m = -1.75
    _, l = texte('CARBURANTS', 0.44, ppm=300, flou=t.flou / 2)
    ecrire(t, 'CARBURANTS', 0.44, a, z, np.where(y > 0, -m, m) - l / 2, 2.52, np.array((40, 62, 104)) / 255, (np.abs(y) > 0.6) * 1.0, flou=t.flou / 2, points=110)
    for b in (2.6, -6.3):                               # losange « liquide inflammable »
        d = (np.abs(x - b) + np.abs(z - 2.24)) * 0.7071
        k = np.abs(y) > 0.6
        t.pose(np.where(k, d - 0.19, 9.0), BLANC_FR)
        t.pose(np.where(k, d - 0.175, 9.0), np.array((190, 30, 30)) / 255)
        t.pose(np.where(k, poly(x - b, z - 2.24, [(-0.07, -0.05), (0.07, -0.05), (0.05, 0.04), (0.0, 0.12), (-0.02, 0.05), (-0.05, 0.07)]), 9.0), NOIR)


# ---------------------------------------------------------------------------
# Bus et car.


def porte_de_bus(t, x, z, a, b, z0, z1, etat):
    """Porte à deux vantaux vitrés, entre `a` et `b`."""
    d = boite(x, z, a, b, z0, z1, 0.02)
    t.pose(d, PLASTIQUE)
    m = (a + b) / 2
    for c, e in ((a + 0.07, m - 0.04), (m + 0.04, b - 0.07)):
        verre(t, boite(x, z, c, e, z0 + 0.16, z1 - 0.10, 0.04), x, np.clip((z - z0) / (z1 - z0), 0, 1), etat, 7201)
    t.trait(np.where(d < 0, x - m, 9.0), NOIR, 0.006, 0.9)


def portes_a_droite(P, z0, z1):
    def f(t, q, etat):
        x, y, z = q.T
        x = np.where(y < 0, x, 99.0)
        for a, b in P:
            porte_de_bus(t, x, z, a, b, z0, z1, etat)
    return f


def face_de_bus(z0, z1, l, girouette, h):
    """Pare-brise d'un seul tenant, girouette au-dessus."""
    def f(a, y, z):
        v = boite(y, z, -l, l, z0, z1, 0.12)
        return [(v - 0.05, NOIR), (v, None), (boite(y, z, -l * 0.86, l * 0.86, z1 + 0.06, z1 + 0.06 + h, 0.02), NOIR * 0.7),
                (poly(y, z, [(-0.75, z0 + 0.03), (-0.74, z0 + 0.03), (0.05, z0 + 0.62), (0.035, z0 + 0.63)]) - 0.008, PLASTIQUE),
                (poly(y, z, [(0.15, z0 + 0.03), (0.16, z0 + 0.03), (0.85, z0 + 0.55), (0.835, z0 + 0.56)]) - 0.008, PLASTIQUE)]
    return f


def livree_bus(couleur, z0, z1, girouette, zg, hg, nom=None, zn=0.0, hn=0.2, xn=0.0):
    """Bande de couleur en vague, girouette à diodes éteintes à demi, nom au flanc."""
    couleur = np.asarray(couleur, float)

    def f(t, q, ou):
        x, y, z = q.T
        if ou in ('flanc', 'cote'):
            k = z1 + 0.16 * np.sin(x * 0.55 + 0.6) + 0.06 * np.sin(x * 1.3)
            t.pose(np.maximum(z0 - z, z - k), couleur)
            t.pose(np.abs(z - k - 0.05) - 0.018, couleur * 0.6)
            if nom:
                a = flancs(x, y)
                _, l = texte(nom, hn, ppm=200, flou=t.flou / 2)
                ecrire(t, nom, hn, a, z, np.where(y > 0, -xn, xn) - l / 2, zn, BLANC_FR, flou=t.flou / 2)
        elif ou in ('avant', 'arriere'):
            t.pose(z - z1 - (0.05 if ou == 'avant' else 0.12), couleur)
            if ou == 'avant':
                _, l = texte(girouette, hg, ppm=300, flou=t.flou / 2)
                ecrire(t, girouette, hg, y, z, -l / 2, zg, np.array((214, 140, 30)) / 255, flou=t.flou / 2)
    return f


def dos_de_bus(z0, z1, l, moteur):
    """Lunette, capot moteur et sa grille."""
    def f(a, y, z):
        v = boite(y, z, -l, l, z0, z1, 0.10)
        d = [(v - 0.05, NOIR), (v, None), (boite(y, z, -0.95, 0.95, *moteur, 0.04) - 0.012, NOIR), (boite(y, z, -0.95, 0.95, *moteur, 0.04), PLASTIQUE * 1.4)]
        for k in np.arange(moteur[0] + 0.08, moteur[1] - 0.03, 0.075):
            d.append((boite(y, z, -0.85, 0.85, k, k + 0.028), NOIR * 0.7))
        return d
    return f


def coffres_de_toit(L):
    """Climatisation et réservoirs de toit : (x0, x1, demi-largeur, hauteur)."""
    def f(g, etat):
        for x0, x1, l, h in L:
            z = float(g.lire((x0 + x1) / 2, 'za')) - 0.01
            c = lambda e: [(x0 + e, -l + e), (x1 - e, -l + e), (x1 - e, l - e), (x0 + e, l - e)]
            loft([(z, c(0.0)), (z + h * 0.7, c(0.03)), (z + h, c(0.16))], 'caisse', 'caisse', pas=(1, 1))
            for y in (-l * 0.45, l * 0.45):
                tourne(((x0 + x1) / 2, y, z + h - 0.01), (0, 0, 1), [(0, 0.22), (0.02, 0.22), (0.02, 0.19), (-0.01, 0.17), (-0.01, 0.0)], 'plastique', 14, 'turbine')
    return f


def retros_de_bus(x, z, avance, chute):
    """Rétroviseurs en antennes, devant le pare-brise."""
    def f(g, etat):
        if etat == 'brulee':
            return
        for s in (1, -1):
            tuyau([(x - 0.25, s * 1.10, z), (x + 0.10, s * 1.26, z + 0.06), (x + avance, s * 1.30, z - 0.04), (x + avance, s * 1.30, z - chute)], 0.024,
                  'plastique', 6, (1, 2), plan='tube-plastique')
            pave(repere((x + avance, s * 1.30, z - chute - 0.36)), -0.055, 0.055, -0.115, 0.115, 0.0, 0.40, 'plastique', plan='boitier-retro', pas=(1, 1))
            f_ = face((x + avance - 0.056, s * 1.30, z - chute - 0.16), (0, -1, 0), (0, 0, 1))
            plaque(f_, cadre(-0.095, 0.095, -0.17, 0.17, 0.02), 0.004, 'miroir', plan='glace-retro', c=0.001)
    return f


BUS_COMMUN = dict(roue=0.48, l=0.29, rj=0.285, rond=0.05, coin=6, coin_avant=6, poids_lourd=True, hayon=False, baie=(99.0, 99.0), lunette=(-99.0, -99.0),
                  miroirs=None, nervures=(), portes=[], deux=True, debord=0.30, debord_ar=0.12, poignees=())


def baies_laterales(x0, x1, n):
    p = (x1 - x0) / n
    return [(x0 + p * i + 0.03, x0 + p * (i + 1) - 0.03) for i in range(n)]


VERT_BUS, BLEU_CAR = (np.array(c) / 255 for c in ((36, 122, 96), (30, 66, 122)))
BUS = Gabarit([
    (5.82, 1.190, 0.35, 1.02, 1.150, 2.900, 2.950),
    (5.60, 1.262, 0.31, 1.05, 1.215, 2.990, 3.050),
    (-5.75, 1.265, 0.31, 1.05, 1.220, 2.990, 3.050),
    (-5.92, 1.245, 0.36, 1.05, 1.195, 2.940, 3.000)],
    [(0, 0.05), (0.05, 0.10), (0.20, 0.13), (0.35, 0.12), (0.8, 0.05), (1, 0.0)], [(0, 0.03), (0.05, 0.06), (0.9, 0.05), (1, 0.0)],
    essieux=(-2.65, 3.10), vitrees=[(-5.55, 5.45)], glaces=baies_laterales(-5.50, 5.40, 8), linteau=2.62,
    devant=face_de_bus(1.02, 2.42, 1.05, 'ÉVACUATION', 0.30), derriere=dos_de_bus(1.62, 2.45, 0.92, (0.62, 1.45)),
    phares=[([(0.72, 0.62), (1.10, 0.62), (1.30, 0.72), (1.30, 0.88), (0.80, 0.84)], BLANC_FEU, True)],
    arrieres=[([(1.00, 1.55), (1.30, 1.55), (1.30, 2.30), (1.00, 2.30)], ROUGE_FEU, False), ([(1.00, 0.95), (1.30, 0.95), (1.30, 1.45), (1.00, 1.45)], ROUGE_FEU, True)],
    calandre=[], bouclier=(0.55, 0.55), plaques=(0.14, 0.62, 0.068, 0.50), zt=3.05, milieu=0.0,
    finition=portes_a_droite([(4.02, 5.28), (-0.62, 0.70), (-5.15, -3.90)], 0.34, 2.60),
    decor=livree_bus(VERT_BUS, 0.0, 0.92, 'ÉVACUATION', 2.545, 0.17), panneaux=[[(0.95, 0.46), (2.35, 0.46), (2.35, 0.96), (0.95, 0.96)]],
    extras=(coffres_de_toit([(1.2, 3.4, 0.92, 0.26), (-4.6, -1.6, 0.98, 0.32)]), retros_de_bus(5.80, 2.72, 0.42, 0.16)), **BUS_COMMUN)
CAR = Gabarit([
    (6.02, 1.170, 0.42, 1.48, 1.130, 3.300, 3.360),
    (5.72, 1.262, 0.37, 1.55, 1.205, 3.430, 3.500),
    (-5.90, 1.265, 0.37, 1.58, 1.215, 3.430, 3.500),
    (-6.12, 1.240, 0.44, 1.58, 1.185, 3.360, 3.420)],
    [(0, 0.05), (0.05, 0.12), (0.18, 0.17), (0.35, 0.16), (0.7, 0.08), (1, 0.0)], [(0, 0.03), (0.05, 0.07), (0.9, 0.06), (1, 0.0)],
    essieux=(-2.75, 3.55), vitrees=[(-5.70, 5.55)], glaces=baies_laterales(-5.65, 5.50, 7), linteau=3.06,
    devant=face_de_bus(1.32, 2.92, 1.06, 'ÉVACUATION', 0.24), derriere=dos_de_bus(2.15, 2.95, 0.95, (0.72, 1.70)),
    phares=[([(0.66, 0.74), (1.05, 0.74), (1.30, 0.86), (1.30, 1.02), (0.74, 0.96)], BLANC_FEU, True)],
    arrieres=[([(1.02, 0.95), (1.30, 0.95), (1.30, 1.95), (1.02, 1.95)], ROUGE_FEU, True)],
    calandre=[([(-0.1, 0.62), (0.50, 0.62), (0.54, 0.80), (-0.1, 0.80)], PLASTIQUE)], bouclier=(0.60, 0.62), plaques=(0.18, 0.50, 0.078, 0.56),
    zt=3.50, milieu=0.0, finition=portes_a_droite([(4.35, 5.40), (-0.35, 0.65)], 0.42, 2.95),
    decor=livree_bus(BLEU_CAR, 0.0, 1.28, 'VOYAGES', 3.015, 0.13, 'VOYAGES', 0.80, 0.26, 1.85),
    panneaux=[[(a, 0.50), (a + 1.22, 0.50), (a + 1.22, 1.44), (a, 1.44)] for a in (-1.75, 0.80, 2.05 - 0.02)],
    extras=(coffres_de_toit([(-2.2, 1.2, 0.80, 0.18)]), retros_de_bus(6.00, 3.10, 0.50, 0.30)), **BUS_COMMUN)
CAR.panneaux = CAR.panneaux[:2]


# ---------------------------------------------------------------------------
# Camions.

ROUGE_PL, BLEU_PL, JAUNE_PL = (np.array(c) / 255 for c in ((150, 36, 34), (34, 60, 104), (198, 148, 40)))


def sortes_communes(etat, graine):
    k = 1.0 if etat == 'neuve' else 0.75
    return {
        'chassis': vieux(np.array((46, 47, 49)) / 255, etat, graine + 300), 'alu': vieux(ALU_CLAIR * 0.85 * k, etat, graine + 310),
        'corniere': vieux(ALU_CLAIR * 0.92 * k, etat, graine + 320, bas=1.0), 'reservoir': vieux(ALU_CLAIR * 0.78 * k, etat, graine + 330),
        'visiere': vieux(np.array((34, 36, 38)) / 255, etat, graine + 340), 'gaine': vieux(np.array((150, 60, 40)) / 255, etat, graine + 350),
        'caillebotis': vieux(ALU_CLAIR * 0.55, etat, graine + 360), 'adr': peindre_adr,
        'feu-rouge': gris(np.array((0.58, 0.08, 0.07)) * k, graine + 370), 'feu-blanc': gris(np.array((0.72, 0.74, 0.74)) * k, graine + 371),
    }


def sortes_porteur(etat, graine):
    blanc = np.array((196, 194, 184)) / 255
    return {**sortes_communes(etat, graine), 'fourgon': vieux(blanc, etat, graine + 400, dessin_fourgon('DÉMÉNAGEMENTS', BLEU_PL, 2.55, 0.44), 1.0),
            'toit-fourgon': vieux(blanc * 0.95, etat, graine + 410), 'avant-fourgon': vieux(blanc * 0.95, etat, graine + 420),
            'arriere-fourgon': vieux(blanc, etat, graine + 430, dessin_portes, 1.0)}


def sortes_semi(etat, graine):
    gris_ = np.array((176, 176, 170)) / 255
    bleu = np.array((38, 74, 116)) / 255
    return {**sortes_communes(etat, graine), 'fourgon': vieux(bleu, etat, graine + 400, dessin_rideau(bleu, 'TRANSPORTS ROUTIERS'), 1.1),
            'toit-fourgon': vieux(gris_, etat, graine + 410), 'avant-fourgon': vieux(gris_, etat, graine + 420),
            'arriere-fourgon': vieux(gris_, etat, graine + 430, dessin_portes, 1.1)}


def sortes_citerne(etat, graine):
    return {**sortes_communes(etat, graine), 'cuve': vieux(np.array((190, 192, 190)) / 255, etat, graine + 400, dessin_cuve, 1.2)}


PORTEUR = cabine(4.12, 1.85, 3.30, trains=[(-2.05, 1.235, 0.56)], sortes=sortes_porteur, extras=(
    equipement_cabine(4.12), chassis(-4.1, 3.6, (-2.05,), (0.35, 1.45)), caisse_fourgon(-4.15, 2.10, 1.12, 3.62), arriere_remorque(-4.18),
    lambda g, etat: aile_de_roue(-2.05, 1.24, 0.58, 40, 140)))
ESSIEUX_SEMI = (-3.95, -5.26, -6.57)
SEMI = cabine(8.12, 2.18, 3.74, trains=[(3.30, 1.235, 0.56)] + [(x, 1.255, 0.38) for x in ESSIEUX_SEMI], sortes=sortes_semi, extras=(
    equipement_cabine(8.12), chassis(2.4, 7.6, (3.30,), (4.40, 5.55)), tracteur_nu(3.62), caisse_fourgon(-8.22, 5.30, 1.16, 3.98),
    dessous_remorque(-8.2, 5.2, ESSIEUX_SEMI), arriere_remorque(-8.24)))
CITERNE = cabine(8.12, 2.18, 3.50, trains=SEMI.trains, sortes=sortes_citerne, extras=(
    equipement_cabine(8.12), chassis(2.4, 7.6, (3.30,), (4.40, 5.55)), tracteur_nu(3.62), dessous_remorque(-8.0, 4.4, ESSIEUX_SEMI), citerne_routiere,
    arriere_remorque(-8.20)))

GABARITS = {
    'camion-porteur': (PORTEUR, BLANC_AUTO, 'abandonnee', BLANC_AUTO, 'DR-539-ZE'),
    'semi-remorque': (SEMI, ROUGE_PL, 'accidentee', JAUNE_PL, 'FN-084-HG'),
    'camion-citerne-civil': (CITERNE, BLEU_PL, 'brulee', BLEU_PL, 'EB-771-WS'),
    'bus': (BUS, BLANC_AUTO, 'abandonnee', BLANC_AUTO, 'CX-462-PL'),
    'car': (CAR, BLANC_AUTO, 'brulee', BLANC_AUTO, 'GA-930-MF'),
}


def neuve(nom):
    return neuve_de(nom, GABARITS)


def epave(nom):
    return epave_de(nom, GABARITS)

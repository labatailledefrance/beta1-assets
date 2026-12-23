# Mobilier urbain et signalisation (E-01) : importé par objets.py. Ne se lance pas seul.
#
# Repère : mètres, +Z haut, origine au sol. Un feu et un panneau regardent vers +X, un lampadaire tend sa
# crosse vers +X, un abribus s'ouvre vers -Y. Formes relevées dans la rue (approchées, à vérifier) ; aucune
# marque, et des textes valables partout en France.
from roulants import *

GALVA = np.array((150, 154, 154)) / 255
VERT_VILLE = np.array((44, 60, 50)) / 255
GRIS_VILLE = np.array((74, 80, 84)) / 255
BOIS_BANC = np.array((128, 92, 58)) / 255
ROUGE_P, BLEU_P, BLANC_P, JAUNE_P, NOIR_P = (np.array(c) / 255 for c in (
    (176, 30, 34), (26, 74, 148), (214, 214, 208), (226, 176, 36), (28, 28, 30)))


# ---------------------------------------------------------------------------
# Peintures.


def metal_de_rue(couleur, graine, rouille=0.0, bas=0.25):
    """Peinture ou zinc dehors depuis des années : grisée, poussière et éclaboussures au pied."""
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        t.eclat(0.07 * bruit(q * 3.0, graine) + 0.05 * bruit(q * 21, graine + 1))
        coulures(t, q[:, 0] + q[:, 1], q[:, 2], graine + 2, 0.5, rouille=0.5 + rouille)
        if rouille:
            rouiller(t, np.clip(1.4 * bruit(q * 5, graine + 6) + 0.7 * bruit(q * 19, graine + 7) - 1.0 + rouille, 0, 0.8))
        k = np.clip((bas - q[:, 2]) / bas, 0, 1) * (0.5 + 0.4 * bruit(q * 9, graine + 8))
        t.c += (BOUE.astype(np.float32) * 0.85 - t.c) * np.clip(k, 0, 0.6)[:, None].astype(np.float32)
        return t.c
    return f


def film(couleur, dessin, graine):
    """Film rétroréfléchissant d'un panneau, peint en (u, v) : `dessin(t, u, v)`, puis l'usure."""
    def f(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), couleur, flou)
        dessin(t, u, v)
        t.eclat(0.05 * bruit(q * 6, graine) + 0.02 * bruit(q * 60, graine + 1))
        k = np.clip(0.9 * bruit(np.stack([u * 9, v * 1.6, 0 * u], 1), graine + 2) - 0.45, 0, 0.35)
        t.c += (np.array((112, 108, 92), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
        return t.c
    return f


def centrer(t, chaine, h, u, v, vm, couleur, um=0.0):
    _, l = texte(chaine, h, ppm=700, flou=t.flou / 2)
    ecrire(t, chaine, h, u, v, um - l / 2, vm - h / 2, couleur, flou=t.flou / 2)


# ---------------------------------------------------------------------------
# Lampadaire et feu tricolore.


def lampadaire():
    o, z = (0, 0, 0), (0, 0, 1)
    plaque(face((0, 0, 0), (1, 0, 0), (0, 1, 0)), rond(0.19, 8), 0.025, 'mat', plan='semelle')
    for a in (45, 135, 225, 315):
        c, s = 0.145 * math.cos(math.radians(a)), 0.145 * math.sin(math.radians(a))
        tourne((c, s, 0.02), z, [(0, 0.018), (0.035, 0.018), (0.045, 0.0)], 'boulon', 6, 'boulon')
    tourne(o, z, [(0.02, 0.088), (1.10, 0.086), (1.16, 0.074), (4.2, 0.062), (7.40, 0.044), (7.44, 0.0)], 'mat', 14, 'mat', (1, 3))
    f = face((0.083, 0.0, 0.55), (0, 1, 0), (0, 0, 1))
    plaque(f, cadre(-0.035, 0.035, 0.0, 0.32, 0.01), 0.008, 'mat', plan='portillon')
    # Crosse cintrée, manchonnée sur la tête du mât.
    a = np.radians(np.linspace(0, 80, 7))
    P = [(0, 0, 7.30)] + [(0.75 * (1 - math.cos(b)), 0, 7.42 + 0.55 * math.sin(b)) for b in a] + [(1.30, 0, 8.075)]
    tuyau(P, 0.030, 'mat', 8, (1, 2), plan='crosse', lisse=True)
    tourne((0, 0, 7.22), z, [(0, 0.045), (0.0, 0.056), (0.24, 0.056), (0.26, 0.035)], 'mat', 12, 'manchon')
    # Lanterne : capot en goutte, vasque plate dessous.
    X = np.array([1.24, 1.28, 1.42, 1.66, 1.84, 1.92, 1.94])
    l = np.array([0.035, 0.075, 0.135, 0.155, 0.130, 0.075, 0.02])
    h = np.array([0.045, 0.075, 0.105, 0.095, 0.070, 0.045, 0.02])
    A = []
    for x, b, e in zip(X, l, h):
        t = np.radians(np.linspace(-20, 200, 9))
        z0 = 8.045 + (x - 1.3) * 0.10
        A.append(np.concatenate([[(x, b * math.cos(k), z0 + max(e * math.sin(k), 0)) for k in t], [(x, b * math.cos(t[0]), z0)]]))
    A = np.array(A)
    B = np.concatenate([A[:1] * 0 + A[:1].mean(1, keepdims=True), A, A[-1:] * 0 + A[-1:].mean(1, keepdims=True)])
    peau(B, 'capot', 'capot', (1, 4), lisse=False)
    B = A[:, [0, -2]]
    nappe(B + (0, 0, -0.003), B[..., :2], 'dessous', 'capot', (0, 0, -1), (2, 1))
    V = np.array([[(x, s * (b - 0.02), 8.036 + (x - 1.3) * 0.10) for s in (-1, 1)] for x, b in zip(X[2:5], l[2:5])])
    nappe(V, V[..., :2], 'vasque', 'vasque', (0, 0, -1), (0, 0))
    mat = metal_de_rue(GRIS_VILLE * 1.15, 6001)

    def peindre_mat(q, flou):
        c = mat(q, flou)
        t = Toile(len(q), NOIR, flou); t.c = c
        # Numéro de foyer et restes d'affichette.
        b = np.where(q[:, 0] > 0, boite(q[:, 1], q[:, 2], -0.030, 0.030, 1.72, 1.80, 0.004), 9.0)
        t.pose(b, JAUNE_P)
        ecrire(t, '247', 0.030, q[:, 1], q[:, 2], -0.026, 1.745, NOIR_P, (q[:, 0] > 0) * 1.0, flou=flou / 2)
        return t.c
    return {'mat': peindre_mat, 'boulon': gris(METAL * 0.7, 6011, 2), 'capot': metal_de_rue(GRIS_VILLE * 1.2, 6015),
            'vasque': gris(np.array((196, 200, 192)) / 255, 6021)}


def feu_tricolore():
    o, z = (0, 0, 0), (0, 0, 1)
    tourne(o, z, [(0, 0.15), (0.03, 0.15), (0.05, 0.085), (0.95, 0.080), (1.0, 0.058), (3.62, 0.052), (3.66, 0.0)], 'mat', 14, 'mat', (1, 3))

    def caisson(x, z0, l, h, e, r, couleurs, plan):
        """Boîtier de trois feux et leurs casquettes, sur la face avant."""
        pave(repere((x, 0, z0)), 0.0, e, -l / 2, l / 2, 0.0, h, 'caisson', plan=plan)
        f = face((x + e, 0, z0), (0, 1, 0), (0, 0, 1))
        for i, c in enumerate(couleurs):
            v = h * (5 - 2 * i) / 6
            plaque(lambda p: f(np.asarray(p, float) + (0, v, 0)), rond(r, 14), 0.006, 'noir', c, plan=f'{plan}-{c}', local=0, c=0.002)
            a = np.radians(np.linspace(-25, 205, 9))
            P = np.array([[f((r * 1.08 * math.cos(b), v + r * 1.08 * math.sin(b), d)) for b in a] for d in (0.0, r * (1.55))])
            P[1, :, 2] -= r * 0.18
            U = np.stack(np.broadcast_arrays(a[None] * r, np.array([[0.0], [r * 1.5]])), 2)
            nappe(P, U, plan + '-visiere', 'noir', np.array([f((0, v, -0.2)), f((0, v, 0.0))]), (0, 0))
            nappe(P * 1.0, U, plan + '-visiere', 'noir', np.array([f((0, v, -0.2)), f((0, v, 0.0))]), (0, 0)); inverser(1)

    f = face((0.085, 0, 2.62), (0, 1, 0), (0, 0, 1))
    plaque(f, cadre(-0.24, 0.24, 0.0, 1.02, 0.10), 0.010, 'noir', 'fond', plan='ecran', local=0, c=0.002)
    caisson(0.092, 2.70, 0.30, 0.86, 0.15, 0.105, ('rouge', 'orange', 'vert'), 'grand')
    caisson(0.058, 1.42, 0.115, 0.34, 0.07, 0.042, ('rouge', 'orange', 'vert'), 'petit')      # répétiteur
    for h in (2.80, 3.45):
        barre((0, 0, h), (0.10, 0, h), 0.022, 'noir', 6)
    # Appel piéton, sur le côté.
    p = repere((0, 0.085, 1.02))
    pave(p, -0.045, 0.045, -0.03, 0.03, 0.0, 0.16, 'jaune', plan='bouton')
    tourne((0, 0.113, 1.06), (0, 1, 0), [(0, 0.022), (0.012, 0.020), (0.014, 0.0)], 'noir', 10, 'poussoir')

    def lentille(couleur):
        def g(q, flou):
            u, v, _ = q.T
            r = np.hypot(u, v)
            t = Toile(len(q), np.array(couleur) * 0.55, flou)
            t.eclat(0.35 * np.clip(-v / r.max(), -1, 1) + 0.12 * np.sign(np.sin(u * 220) * np.sin(v * 220)) * np.clip(1 - flou / 0.01, 0, 1))
            t.pose(-(r - r.max() * 0.94), NOIR_P)
            return t.c
        return g

    def fond(t, u, v):
        t.trait(boite(u, v, -0.225, 0.225, 0.015, 1.005, 0.09), BLANC_P, 0.008, 0.95)
    return {'mat': metal_de_rue(VERT_VILLE * 1.1, 6031), 'caisson': metal_de_rue(NOIR_P * 1.5, 6041), 'noir': gris(NOIR_P * 1.3, 6045, 1.5),
            'fond': film(NOIR_P * 1.2, fond, 6051), 'jaune': gris(JAUNE_P, 6055, 1.5), 'rouge': lentille((0.80, 0.10, 0.08)),
            'orange': lentille((0.85, 0.48, 0.06)), 'vert': lentille((0.05, 0.62, 0.34))}


# ---------------------------------------------------------------------------
# Abribus.


def affiche(q, flou):
    """Dernière affiche posée avant l'abandon."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((0.86, 0.86, 0.82)), flou)
    t.pose(v - 0.42, np.array((22, 44, 96)) / 255)
    t.pose(np.maximum(1.28 - v, v - 1.70), ROUGE_P)
    for k, c in enumerate((BLEU_P, BLANC_P, ROUGE_P)):
        t.pose(boite(u, v, -0.44 + 0.07 * k, -0.37 + 0.07 * k, 1.56, 1.66), c)
    centrer(t, 'ÉVACUATION', 0.108, u, v, 1.42, BLANC_P)
    for i, l in enumerate(('RASSEMBLEMENT', 'À LA MAIRIE')):
        centrer(t, l, 0.080, u, v, 1.13 - 0.125 * i, NOIR_P)
    for i, l in enumerate(('Un seul bagage par personne', "Papiers d'identité, eau, médicaments", 'Ne prenez pas votre voiture')):
        centrer(t, l, 0.036, u, v, 0.80 - 0.075 * i, NOIR_P)
    centrer(t, 'SUIVEZ LES CONSIGNES', 0.050, u, v, 0.27, BLANC_P)
    centrer(t, 'DE LA GENDARMERIE', 0.050, u, v, 0.17, BLANC_P)
    k = np.clip(0.9 * bruit(np.stack([u * 5, v * 1.2, 0 * u], 1), 6061) - 0.3, 0, 0.5)
    t.c += (np.array((118, 112, 96), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    t.eclat(0.25 * np.clip(np.sin((u * 1.3 + v) * 2.1) - 0.7, 0, 1))
    return t.c


def horaires(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), np.array((0.82, 0.82, 0.78)), flou)
    t.pose(v - 0.0, np.array((0.82, 0.82, 0.78)))
    t.pose(0.60 - v, np.array((24, 104, 92)) / 255)
    centrer(t, 'LIGNE 3', 0.060, u, v, 0.66, BLANC_P)
    g = np.maximum(np.abs((v / 0.034) % 1 - 0.5) * 0.034 - 0.007, np.abs((u / 0.055) % 1 - 0.5) * 0.055 - 0.018)
    t.pose(np.maximum(g, boite(u, v, -0.20, 0.20, 0.04, 0.56)), NOIR_P, 0.75)
    return t.c


def abribus():
    p = repere()
    # Poteaux, traverses, toit bombé.
    for x in (-1.95, -0.65, 0.65, 1.95):
        pave(p, x - 0.035, x + 0.035, 0.68, 0.75, 0.0, 2.36, 'cadre', plan='poteau')
        plaque(face((x, 0.715, 0.0), (1, 0, 0), (0, 1, 0)), cadre(-0.08, 0.08, -0.08, 0.08), 0.012, 'cadre', plan='pied')
    for z in (0.14, 2.10):
        pave(p, -1.95, 1.95, 0.695, 0.735, z, z + 0.045, 'cadre', plan=f'traverse-{z}')
    Y = np.linspace(-0.82, 0.82, 9)
    h = 2.36 + 0.13 * (1 - (Y / 0.82) ** 2)
    A = np.array([[(x, y, z + d) for x in (-2.08, 2.08)] for d in (0.05,) for y, z in zip(Y, h)])
    B = A - (0, 0, 0.05)
    s = cumul(np.hypot(np.diff(Y), np.diff(h)))
    U = np.stack(np.broadcast_arrays(np.array([[0.0, 4.16]]), s[:, None]), 2)
    nappe(A, U, 'toit', 'toit', (0, 0, 1), (4, 1), lisse=True)
    nappe(B, U, 'plafond', 'plafond', (0, 0, -1), (4, 1), lisse=True)
    for k, y, sens in ((0, -0.82, -1), (-1, 0.82, 1)):
        quad(B[k, 0], B[k, 1], A[k, 1], A[k, 0], (0, sens, 0), 'cadre', plan='chant')
    for i, x in ((0, -1), (1, 1)):
        P = np.stack([B[:, i], A[:, i]], 1)
        nappe(P, P[..., 1:], 'pignon', 'cadre', (x, 0, 0), (4, 1))
    for x in (-1.95, 1.95):                 # consoles du toit
        tuyau([(x, 0.70, 2.10), (x, 0.35, 2.30), (x, -0.70, 2.39)], 0.022, 'cadre', 6, (1, 2), plan='tube-cadre')
    # Vitres du fond : une entière, une étoilée, une tombée ; retour de gauche.
    def vitre(f, l, h, k):
        for d, s in ((0.004, 1), (-0.004, -1)):
            P = np.array([[f((0, 0, d)), f((l, 0, d))], [f((0, h, d)), f((l, h, d))]])
            q = np.array([[(0, 0, k), (l, 0, k)], [(0, h, k), (l, h, k)]], float)
            nappe(P, q[..., :2], f'vitre-{k}', 'vitrage', (f((0, 0, 1)) - f((0, 0, 0))) * s, (1, 1), q=q)
    fond = lambda x: face((x, 0.715, 0.185), (1, 0, 0), (0, 0, 1))
    vitre(fond(-1.915), 1.23, 1.915, 0)
    vitre(fond(-0.615), 1.23, 1.915, 1)
    TESSONS = [((0, 0), (0.42, 0), (0, 0.33)), ((0.80, 0), (1.23, 0), (1.23, 0.21)), ((0, 1.55), (0.16, 1.915), (0, 1.915)),
               ((0.45, 0), (0.70, 0), (0.55, 0.10))]                # restés dans les joints
    f = fond(0.685)
    for d, s in ((0.004, -1), (-0.004, 1)):
        semis([[f((*a, d)), f((*b, d)), f((*c, d)), f((*c, d))] for a, b, c in TESSONS], [[a, b, c, c] for a, b, c in TESSONS],
              'tesson', 'tesson', (0, s, 0))
    # Caisson d'affichage double face, à droite.
    pave(p, 1.90, 2.04, -0.62, 0.62, 0.22, 2.24, 'cadre', plan='caisson')
    for s in (1, -1):
        f = face((1.97 + s * 0.07, 0, 0.32), (0, s, 0), (0, 0, 1))
        plaque(f, cadre(-0.55, 0.55, 0.0, 1.82), 0.012, 'cadre', 'affiche', plan='affiche', local=0, creux=(0.02, 0.006), pas=(1, 1))
    for y in (-0.5, 0.5):
        pave(p, 1.93, 2.01, y - 0.04, y + 0.04, 0.0, 0.22, 'cadre', plan='pied-caisson')
    # Banc, fiche horaire, enseigne.
    for i in range(4):
        poutre((-1.55, 0.30 + 0.095 * i, 0.47), (0.55, 0.30 + 0.095 * i, 0.47), 0.080, 0.030, 'lame', plan='lame', graine=i)
    for x in (-1.25, 0.25):
        tuyau([(x, 0.69, 0.40), (x, 0.27, 0.435)], 0.022, 'cadre', 6, plan='tube-cadre')
        barre((x, 0.44, 0.0), (x, 0.44, 0.44), 0.024, 'cadre', 6)
    f = face((-0.02, 0.695, 1.02), (1, 0, 0), (0, 0, 1))
    plaque(f, cadre(-0.23, 0.23, 0.0, 0.76), 0.02, 'cadre', 'horaires', plan='horaires', local=0, creux=(0.012, 0.004))
    for s in (1, -1):
        g = face((-1.55, -0.80 - s * 0.001, 2.42), (s, 0, 0), (0, 0, 1))
        plaque(g, cadre(-0.24, 0.24, 0.0, 0.36, 0.03), 0.012, 'cadre', 'enseigne', plan='enseigne', local=0, c=0.002)

    def vitrage(q, flou):
        u, v, k = q.T
        t = Toile(len(q), np.array((128, 148, 152)) / 255, flou)
        t.eclat(0.22 * (v / 1.9 - 0.5) + 0.22 * np.clip(np.sin((u + v * 0.6) * 4.2) - 0.55, 0, 1))
        for h in (0.95, 1.40):                      # bandes de points dépolis
            d = np.hypot((u / 0.045) % 1 - 0.5, (v - h) / 0.045) * 0.045 - 0.013
            t.pose(d, BLANC_P, 0.7)
        # Vitre étoilée : rayons et cercles autour du choc.
        a, r = np.arctan2(v - 1.05, u - 0.62), np.hypot(u - 0.62, v - 1.05)
        w = np.stack([a * 2.5, r * 3, 0 * r], 1)
        e = np.abs(((a + 0.10 * bruit(w * 3, 6071)) * 13 / (2 * math.pi)) % 1 - 0.5) * 2 * math.pi / 13 * r
        t.trait(np.where((k > 0.5) & (r < 0.75), e, 9.0), BLANC_P, 0.0015 + 0.002 * (r < 0.2), 0.9)
        e = np.abs(((r + 0.02 * bruit(w * 4, 6073)) / 0.13) % 1 - 0.5) * 0.13
        t.trait(np.where((k > 0.5) & (r < 0.55), e, 9.0), BLANC_P, 0.0015, 0.7)
        t.pose(np.where(k > 0.5, r - 0.045, 9.0), NOIR_P)
        c = np.clip(0.8 * bruit(q * (3, 1.2, 1), 6075) + 0.6 * np.clip(0.5 - v, 0, 1) - 0.1, 0, 0.55)
        t.c += (np.array((116, 108, 90), np.float32) / 255 - t.c) * c[:, None].astype(np.float32)
        return t.c

    def enseigne(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), np.array((24, 104, 92)) / 255, flou)
        centrer(t, 'BUS', 0.16, u, v, 0.23, BLANC_P)
        centrer(t, 'Place du Marché', 0.042, u, v, 0.075, BLANC_P)
        return t.c

    def toit(q, flou):
        t = Toile(len(q), GRIS_VILLE * 1.2, flou)
        t.c = metal_de_rue(GRIS_VILLE * 1.2, 6081)(q, flou)
        k = np.clip(1.0 * bruit(q * 2.2, 6085) + 0.6 * bruit(q * 9, 6086) - 0.35, 0, 0.75)
        t.c += (MOUSSE_TOIT.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
        for x in (-1.04, 0.0, 1.04):
            t.trait(q[:, 0] - x, NOIR_P, 0.004, 0.5)
        return t.c
    return {'cadre': metal_de_rue(GRIS_VILLE, 6091), 'toit': toit, 'plafond': gris(np.array((170, 172, 168)) / 255, 6095),
            'vitrage': vitrage, 'tesson': gris(np.array((138, 156, 160)) / 255, 6097), 'affiche': affiche, 'horaires': horaires,
            'enseigne': enseigne, 'lame': peindre_lame}


MOUSSE_TOIT = np.array((86, 90, 54)) / 255


def peindre_lame(q, flou):
    """Lame de bois verni, écaillé."""
    t = Toile(len(q), BOIS_BANC, flou)
    p = np.stack([q[:, 0] * 2.2 + 11 * q[:, 2], q[:, 1] * 46, 0 * q[:, 0]], 1)
    t.eclat(0.16 * bruit(p, 6101) + 0.08 * bruit(p * (3, 3, 1), 6102))
    k = np.clip(1.1 * bruit(np.stack([q[:, 0] * 3 + 5 * q[:, 2], q[:, 1] * 12, 0 * p[:, 0]], 1), 6103) - 0.15, 0, 0.75)
    t.c += (np.array((146, 136, 120), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    return t.c


# ---------------------------------------------------------------------------
# Banc et poubelle.


def banc():
    """Banc public : lames de bois sur deux piètements de fonte."""
    for i in range(5):
        y = -0.24 + 0.095 * i
        z = 0.445 + 0.020 * abs(i - 2.4) ** 1.2 * 0.4
        poutre((-0.90, y, z), (0.90, y, z), 0.080, 0.032, 'lame', plan='lame', graine=i)
    for i in range(3):
        k = 0.13 + 0.115 * i
        b = (0.215 + 0.30 * k, 0.445 + k)
        poutre((-0.90, *b), (0.90, *b), 0.090, 0.028, 'lame', haut=(0, -0.95, 0.30), plan='lame-dossier', graine=5 + i)
    for x in (-0.68, 0.68):
        for P in ([(x, -0.30, 0.0), (x, -0.25, 0.20), (x, -0.27, 0.42), (x, 0.0, 0.415), (x, 0.17, 0.42), (x, 0.24, 0.52), (x, 0.36, 0.86)],
                  [(x, 0.30, 0.0), (x, 0.20, 0.22), (x, 0.17, 0.42)], [(x, -0.26, 0.20), (x, 0.0, 0.29), (x, 0.21, 0.21)]):
            tuyau(P, 0.019, 'fonte', 6, (1, 2), plan='tube-fonte')
        for y in (-0.30, 0.30):
            plaque(face((x, y, 0), (1, 0, 0), (0, 1, 0)), rond(0.05, 8), 0.012, 'fonte', plan='patin')
        for y in (-0.24, -0.05, 0.14):
            tourne((x, y, 0.462), (0, 0, 1), [(0, 0.011), (0.006, 0.009), (0.008, 0.0)], 'boulon', 6, 'boulon')
    return {'lame': peindre_lame, 'fonte': metal_de_rue(VERT_VILLE, 6111, 0.25, 0.12), 'boulon': gris(METAL * 0.75, 6115, 2)}


def poubelle():
    """Bac roulant de 240 litres : cuve nervurée, couvercle, poignée, deux roues ; l'ouverture vers +X."""
    Z = [(0.045, 0.235, 0.215), (0.10, 0.25, 0.225), (0.80, 0.315, 0.27), (0.965, 0.325, 0.28), (0.97, 0.352, 0.300), (1.005, 0.352, 0.300)]

    def contour(a, b):
        r = 0.05
        return [(-a, -b + r), (-a + r, -b), (a - r, -b), (a, -b + r), (a, b - r), (a - r, b), (-a + r, b), (-a, b - r)]
    loft([(z, contour(a, b)) for z, a, b in Z], 'bac', 'bac', plan='bac', pas=(2, 1), reel=True)
    # Couvercle bombé, un peu soulevé par ce qui déborde.
    C = [(-0.36, 0.312, 0.0), (-0.36, 0.312, 0.03), (-0.30, 0.300, 0.075), (0.05, 0.296, 0.095), (0.34, 0.300, 0.060), (0.385, 0.312, 0.020), (0.385, 0.312, 0.0)]
    k = math.radians(-7)
    f = lambda x, y, z: (-0.34 + (x + 0.34) * math.cos(k) + z * math.sin(k), y, 1.015 - (x + 0.34) * math.sin(k) + z * math.cos(k))
    A = np.array([[f(x, s * b, z) for s in (-1, -0.86, 0, 0.86, 1)] for x, b, z in C])
    A[:, (0, 4), 2] -= np.array([0, 0.02, 0.045, 0.055, 0.035, 0.012, 0])[:, None]
    s = cumul(np.linalg.norm(np.diff(A[:, 2], axis=0), axis=1))
    nappe(A, np.stack(np.broadcast_arrays(s[:, None], A[0, :, 1][None]), 2), 'couvercle', 'couvercle', (0.05, 0, 1), (2, 2), densite=0.8)
    for i in (0, 4):
        B = np.stack([A[:, i], A[:, i] - (0, 0, 0.03)])
        nappe(B, np.stack(np.broadcast_arrays(s[None], np.array([[0.0], [0.03]])), 2), 'rebord', 'couvercle', (0, -1 if i == 0 else 1, 0), (0, 0))
    quad(A[0, 0], A[0, 4], A[-1, 4] - (0, 0, 0.01), A[-1, 0] - (0, 0, 0.01), (0, 0, -1), 'dessous', plan='dessous')
    barre((-0.385, -0.24, 0.99), (-0.385, 0.24, 0.99), 0.016, 'bac', 7)
    for y in (-0.24, 0.0, 0.24):
        barre((-0.385, y, 0.99), (-0.33, y, 0.955), 0.013, 'bac', 5)
    for s_ in (1, -1):
        tourne((-0.235, s_ * 0.235, 0.10), (0, s_, 0), [(0, 0.0), (0, 0.10), (0.045, 0.10), (0.045, 0.065), (0.035, 0.05), (0.035, 0.0)],
               'pneu', 16, 'roue', (1, 4))
    barre((-0.235, -0.25, 0.10), (-0.235, 0.25, 0.10), 0.014, 'dessous', 5)
    # Un sac qui dépasse.
    t = np.linspace(0, 2 * math.pi, 9)
    S_ = np.array([[(0.17 + r * 1.15 * np.cos(b), -0.02 + r * 1.2 * np.sin(b), z) for b in t] for z, r in ((0.99, 0.05), (0.995, 0.15), (1.04, 0.175), (1.075, 0.14), (1.09, 0.0))])
    d = 0.016 * bruit(S_.reshape(-1, 3) * 17, 6121).reshape(S_.shape[:2]); d[:, -1] = d[:, 0]
    S_[..., 0] += d; S_[..., 1] -= d
    peau(S_, 'sac', 'sac', (2, 2), lisse=True)

    def bac(q, flou):
        t = Toile(len(q), np.array((52, 70, 58)) / 255, flou)
        a, z, k = q.T
        pan = np.floor(k / 1000)
        l = k - 1000 * pan
        for c in (0.25, 0.75):
            t.trait(np.where(l > 0.3, np.abs(a - l * c) - 0.012, 9.0), NOIR_P, 0.003, 0.5)
        t.trait(z - 0.80, NOIR_P, 0.004, 0.4)
        m = np.where(pan == 3, 1.0, 0.0)
        t.pose(np.where(m > 0, boite(a, z, l / 2 - 0.10, l / 2 + 0.10, 0.52, 0.66, 0.01), 9.0), BLANC_P)
        ecrire(t, '17', 0.09, a, z, l / 2 - 0.05, 0.545, NOIR_P, m, flou=flou / 2)
        p = np.stack([a + pan * 3, z, 0 * a], 1)
        t.eclat(0.08 * bruit(p * 4, 6131) + 0.04 * bruit(p * 25, 6132))
        c = np.clip(0.5 * bruit(p * (9, 1.5, 1), 6133) + np.clip(0.35 - z, 0, 1) * 1.2, 0, 0.6)
        t.c += (BOUE.astype(np.float32) * 0.85 - t.c) * c[:, None].astype(np.float32)
        return t.c
    return {'bac': bac, 'couvercle': gris(np.array((196, 158, 44)) / 255, 6141, 2.0), 'dessous': gris(NOIR_P, 6145),
            'pneu': gris(NOIR_P * 1.3, 6147, 2.0), 'sac': gris(NOIR_P * 1.25, 6149, 3.0, 0.15)}


# ---------------------------------------------------------------------------
# Panneaux.


def poteau(h, x=0.0, y=0.0):
    pave(repere((x, y, 0)), -0.020, 0.020, -0.040, 0.040, 0.0, h, 'galva', plan='poteau')
    pave(repere((x, y, 0)), -0.030, 0.030, -0.050, 0.050, 0.0, 0.05, 'galva', plan='fourreau')


def panneau(contour, dessin, fond, graine, z=2.20, haut=0.70, pas=(1, 1)):
    """Panneau de police : tôle à bord tombé, deux colliers au dos ; `contour` centré, `dessin` de sa face."""
    def f():
        poteau(z + haut / 2 + 0.05)
        g = face((0.024, 0.0, z), (0, 1, 0), (0, 0, 1))
        C = np.asarray(contour, float)
        plaque(g, C, 0.026, 'galva', 'film', plan='tole', local=0, c=0.004, pas=pas)
        d = face((0.024, 0.0, z), (0, -1, 0), (0, 0, 1))
        plaque(d, C * (-1, 1) if len(C) != 3 else C, 0.0015, 'galva', plan='dos', c=0.0005, pas=pas)
        for v in (-0.16, 0.16):
            pave(repere((0, 0, z + v)), -0.028, 0.026, -0.055, 0.055, -0.018, 0.018, 'galva', plan='collier')
        return {'galva': metal_de_rue(GALVA, graine + 20), 'film': film(fond, dessin, graine)}
    return f


def anneau_rouge(t, u, v, r=0.35):
    d = np.hypot(u, v)
    t.pose(-(d - r * 0.76), ROUGE_P)
    t.pose(-(d - r * 0.97), BLANC_P)


def dessin_50(t, u, v):
    anneau_rouge(t, u, v)
    centrer(t, '50', 0.24, u, v, 0.0, NOIR_P)


def dessin_stop(t, u, v):
    k = math.pi / 4
    d = np.max([np.abs(u * math.cos(i * k) + v * math.sin(i * k)) for i in range(4)], axis=0)
    t.pose(-(d - 0.365), BLANC_P)
    centrer(t, 'STOP', 0.20, u, v, 0.0, BLANC_P)


def dessin_cedez(t, u, v):
    d = np.max([v - 0.27, -0.5 * v + 0.866 * u - 0.27, -0.5 * v - 0.866 * u - 0.27], axis=0)
    t.pose(-(d + 0.075), ROUGE_P)
    t.pose(-(d + 0.010), BLANC_P)


def dessin_danger(t, u, v):
    d = np.max([-v - 0.25, 0.5 * v + 0.866 * u - 0.25, 0.5 * v - 0.866 * u - 0.25], axis=0)
    t.pose(-(d + 0.075), ROUGE_P)
    t.pose(-(d + 0.010), BLANC_P)
    t.pose(boite(u, v, -0.026, 0.026, -0.03, 0.17, 0.02), NOIR_P)
    t.pose(np.hypot(u, v + 0.095) - 0.032, NOIR_P)


def dessin_sens_interdit(t, u, v):
    t.pose(-(np.hypot(u, v) - 0.34), BLANC_P)
    t.pose(boite(u, v, -0.245, 0.245, -0.052, 0.052), BLANC_P)


def dessin_priorite(t, u, v):
    d = (np.abs(u) + np.abs(v)) * 0.7071
    t.pose(-(d - 0.185), BLANC_P)
    t.pose(-(d - 0.265), NOIR_P)


def polygone(n, r, a0=0.0):
    a = np.radians(a0) + np.linspace(0, 2 * math.pi, n + 1)[:-1]
    return np.stack([r * np.cos(a), r * np.sin(a)], 1)


panneau_limite = panneau(rond(0.35, 24), dessin_50, BLANC_P, 6201, pas=(2, 3))
panneau_stop = panneau(polygone(8, 0.42, 22.5), dessin_stop, ROUGE_P, 6211, haut=0.8)
panneau_cedez = panneau(polygone(3, 0.56, -90), dessin_cedez, BLANC_P, 6221, z=2.25, haut=0.45)
panneau_danger = panneau(polygone(3, 0.52, 90), dessin_danger, BLANC_P, 6231, z=2.15, haut=0.6)
panneau_sens_interdit = panneau(rond(0.35, 24), dessin_sens_interdit, ROUGE_P, 6241, pas=(2, 3))
panneau_priorite = panneau(polygone(4, 0.40, 0), dessin_priorite, JAUNE_P, 6251, haut=0.75)


def panneau_direction():
    """Deux mâts et leurs lames fléchées ; elles se lisent depuis +X."""
    for y in (-0.52, 0.52):
        poteau(3.02, y=y)
    LAMES = [('CENTRE-VILLE', 1, BLANC_P, NOIR_P), ('TOUTES DIRECTIONS', 1, BLEU_P, BLANC_P), ('GARE', -1, BLANC_P, NOIR_P), ('HÔPITAL', -1, BLANC_P, NOIR_P)]
    peintres = {'galva': metal_de_rue(GALVA, 6261)}
    for i, (nom, s, fond, encre) in enumerate(LAMES):
        z = 2.84 - 0.255 * i
        C = np.array([(-0.86, -0.115), (0.72, -0.115), (0.88, 0.0), (0.72, 0.115), (-0.86, 0.115)]) * (s, 1)
        C = C if s > 0 else C[::-1]
        f = face((0.024, 0.0, z), (0, 1, 0), (0, 0, 1))
        plaque(f, C, 0.024, 'galva', f'lame-{i}', plan=f'lame-{i}', local=0, c=0.003, pas=(1, 1))
        D = C[::-1] * (-1, 1)
        plaque(face((0.024, 0.0, z), (0, -1, 0), (0, 0, 1)), D, 0.0015, 'galva', plan='dos', c=0.0005, pas=(1, 1))

        def dessin(t, u, v, nom=nom, s=s, encre=encre, C=C):
            t.trait(poly(u, v, C * (0.978, 0.86)), encre, 0.005, 0.95)
            centrer(t, nom, 0.105 if len(nom) < 14 else 0.092, u, v, 0.0, encre, -0.05 * s)
        peintres[f'lame-{i}'] = film(fond, dessin, 6271 + 5 * i)
    return peintres

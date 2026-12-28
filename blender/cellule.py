# Cellules d'aéronefs : outils communs aux avions et aux hélicoptères du projet, au-dessus de nappes.py.
#
# Repère de construction : s (distance au nez), y (gauche), z (hauteur au sol). Fuselages tendus sur des coupes,
# surfaces portantes, pales répétées autour d'un moyeu, fenestron, jambes de train, et la peinture qui leur est
# commune (vitrages, cocardes, marques).
import math
import numpy as np

import nappes
from nappes import *

TITANE = np.array((112, 112, 110)) / 255
GOMME = np.array((30, 31, 33)) / 255
CIEL = np.array((112, 132, 148)) / 255

# ---------------------------------------------------------------------------
# Courbes et fuselages.


def courbe(P, n, fermee=False, vif=0.0):
    """Courbe lisse par les points P (k, 2), rééchantillonnée en n points ; `fermee` : elle boucle ; sinon ses
    bouts sont sur le plan de symétrie, qu'elle coupe d'équerre ; `vif` : part de la ligne brisée (0 à 1)."""
    P = np.asarray(P, float)
    k = len(P)
    m = np.array([-1.0, 1.0])
    Q = np.concatenate([P[-3:], P, P[:4]] if fermee else [P[3:0:-1] * m, P, P[-2:-5:-1] * m])
    d = cumul(np.linalg.norm(np.diff(Q, axis=0), axis=1) + 1e-6)
    a, b = d[3], d[3 + k if fermee else 2 + k]
    t = np.linspace(a, b, n)
    C = np.stack([pchip(d, Q[:, 0], t), pchip(d, Q[:, 1], t)], axis=1)
    return C if not vif else C * (1 - vif) + vif * np.stack([np.interp(t, d, Q[:, 0]), np.interp(t, d, Q[:, 1])], axis=1)


def stations(cles, s):
    """Points de contrôle des coupes `cles` (s, points) interpolés aux abscisses `s`."""
    x = np.array([c[0] for c in cles])
    P = np.array([c[1] for c in cles], float)
    return np.stack([np.stack([pchip(x, P[:, i, j], s) for j in range(P.shape[2])], axis=1)
                     for i in range(P.shape[1])], axis=1)


def ovale(w, zb, zh, zc):
    """Demi-coupe d'un nez, du ventre au dos : huit points."""
    a = np.radians((-90, -58, -30, 0, 30, 55, 74, 90))
    return [(w * math.cos(x) if abs(x) < 1.5 else 0.0, zc + ((zh - zc) if x > 0 else (zc - zb)) * math.sin(x)) for x in a]


def deux_flancs(P, plan, sorte, axe, pas, **k):
    """Demi-coupe P (n, m, 3) et son miroir, chacun son plan : les marques ne sont pas symétriques."""
    m = P.shape[1] // 2
    u = cumul(np.linalg.norm(np.diff(P[:, m], axis=0), axis=1))
    v = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], axis=1)
    v -= v[:, m:m + 1]
    uv = np.stack([np.repeat(u[:, None], P.shape[1], 1), v], axis=2)
    nappe(P, uv, plan + '-gauche', sorte, axe, pas, **k)
    nappe(P * np.array([1.0, -1.0, 1.0]), uv, plan + '-droit', sorte, axe, pas, **k)


def coque(cles, s, n, plan, sorte, pas=(3, 4), vif=0.0):
    """Fuselage tendu sur les demi-coupes `cles` (s, points du ventre au dos), aux abscisses `s`, à n points."""
    P = np.array([np.concatenate([np.full((n, 1), x), courbe(c, n, vif=vif)], axis=1) for x, c in zip(s, stations(cles, s))])
    P[:, [0, -1], 1] = 0.0
    axe = np.stack([s, 0 * s, (P[:, 0, 2] + P[:, -1, 2]) / 2], axis=1)
    deux_flancs(P, plan, sorte, axe, pas)
    return P


def ogive(coupes, y, plan, sorte, e=2.2, n=16, pas=(2, 2), miroir=False, piece=0):
    """Corps profilé dans l'axe : coupes (s, demi-largeur, bas, haut) ; superellipse d'exposant `e`."""
    peau([anneau(s, y, w, w, b, h, e, n) for s, w, b, h in coupes], plan, sorte, pas, miroir=miroir, piece=piece)


# ---------------------------------------------------------------------------
# Surfaces portantes et pales.


def profil(n, ep):
    """Profil symétrique : abscisses (0 à 1), demi-épaisseurs ; bord de fuite presque nul."""
    t = (1 - np.cos(np.linspace(0, math.pi, n))) / 2
    e = 5 * ep * (0.2969 * np.sqrt(t) - 0.126 * t - 0.3516 * t ** 2 + 0.2843 * t ** 3 - 0.1036 * t ** 4)
    return t, np.maximum(e, 0.0)


def aileron(coupes, nom, sorte, normale, n=11, pas=(3, 4), piece=0, miroir=False, pied=False):
    """Surface portante plane : coupes (bord d'attaque, bord de fuite, épaisseur relative), fermée au bout, et au
    pied si `pied`. `normale` : côté de la première face."""
    N = np.asarray(normale, float) / np.linalg.norm(normale)
    A, B = (np.array([c[k] for c in coupes], float) for k in (0, 1))
    e1 = (A[-1] + B[-1] - A[0] - B[0]) / 2
    e1 -= N * (e1 @ N); e1 /= np.linalg.norm(e1)
    e2 = np.cross(N, e1)
    t, _ = profil(n, 1.0)
    corde = np.linalg.norm(B - A, axis=1)
    E = np.array([profil(n, c[2])[1] for c in coupes]) * corde[:, None]
    M = A[:, None] + t[None, :, None] * (B - A)[:, None]
    uv = np.stack([M @ e1, M @ e2], axis=2)
    k = dict(piece=piece, miroir=miroir)
    nappe(M + E[..., None] * N, uv, nom + '-a', sorte, N, pas, **k)
    nappe(M - E[..., None] * N, uv, nom + '-b', sorte, -N, pas, **k)
    for i, sens in ((-1, e1), *(((0, -e1),) if pied else ())):
        P = np.stack([M[i] + E[i][:, None] * N, M[i] - E[i][:, None] * N])
        nappe(P, np.stack([P @ e2, P @ N], axis=2), f'{nom}-bout{i}', sorte, sens, (1, pas[1]), **k)


def repeter(n0, k, centre, axe):
    """Recopie les nappes ajoutées depuis la `n0`-ième, de k en k tours autour de l'axe `axe` (1 : y, 2 : z)."""
    C = np.asarray(centre, float)
    modeles = NAPPES[n0:]
    for i in range(1, k):
        a = 2 * math.pi * i / k
        c, s = math.cos(a), math.sin(a)
        R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]] if axe == 1 else [[c, s, 0], [-s, c, 0], [0, 0, 1]])
        for n in modeles:
            sens = (n.sens - C) @ R + C if n.sens.ndim == 2 else n.sens @ R
            x = Nappe((n.P - C) @ R + C, n.uv, n.plan, n.sorte, sens, n.pas, n.q, False, n.piece, n.trous, n.loin, n.lisse)
            if getattr(n, 'interieur', False):
                x.interieur = True
            NAPPES.append(x)


def pale(centre, coupes, nom, piece, axe=2, n=9, pas=(3, 4), calage=0.0):
    """Pale d'un rotor d'axe `axe` : coupes (rayon, avant, arrière, levée, épaisseur relative) ; `calage` : angle de la
    corde (degrés). Elle part vers y (axe z) ou vers z (axe y) ; à répéter."""
    c = np.asarray(centre, float)
    k, i = math.cos(math.radians(calage)), math.sin(math.radians(calage))
    if axe == 2:
        long, corde, haut = np.array([0, 1.0, 0]), np.array([k, 0, i]), np.array([-i, 0, k])
    else:
        long, corde, haut = np.array([0, 0, 1.0]), np.array([-k, i, 0]), np.array([i, k, 0])
    lever = np.array([0, 0, 1.0]) if axe == 2 else np.array([0, 1.0, 0])
    aileron([(c + r * long + a * corde + z * lever, c + r * long - f * corde + z * lever, e) for r, a, f, z, e in coupes],
            nom, 'pale' if axe == 2 else 'pale-queue', haut, n, pas, piece, pied=True)


def disque(centre, axe, profil_, plan, sorte, n=20, pas=(1, 2), piece=0):
    """Pièce de révolution : profil (rayon, cote le long de l'axe) autour de `centre`."""
    c = np.asarray(centre, float)
    t = np.linspace(0, 2 * math.pi, n + 1)
    u, v, w = {1: ((1, 0, 0), (0, 0, 1), (0, 1, 0)), 2: ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 0: ((0, 1, 0), (0, 0, 1), (1, 0, 0))}[axe]
    u, v, w = (np.array(x, float) for x in (u, v, w))
    peau([c + z * w + r * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v) for r, z in profil_], plan, sorte, pas, piece=piece)


def moyeu(centre, r, k, bas, piece, bras=1.0, tete=0.0):
    """Moyeu à k bras : mât, plateaux cycliques et biellettes (fixes dans la pièce tournante), pièces d'attache."""
    s, y, z = centre
    n0 = len(NAPPES)
    tube((s, y + 0.55 * r, z), (s, y + bras, z), 0.115 * r / 0.5, 0.075 * r / 0.5, f'bras-{r}', 'titane', n=10, piece=piece)
    peau([anneau(s + a, y + 0.78 * r, w, w, z - h, z + h, 3.5, 12) for a, w, h in
          ((-0.30 * r, 0.0, 0.05 * r), (-0.30 * r, 0.24 * r, 0.12 * r), (0.30 * r, 0.24 * r, 0.12 * r), (0.30 * r, 0.0, 0.05 * r))],
         f'attache-{r}', 'gomme', (1, 3), piece=piece)
    tube((s + 0.34 * r, y + 0.80 * r, z - 0.10 * r), (s + 0.26 * r, y + 0.52 * r, bas + 0.35 * (z - bas)), 0.040 * r, 0.040 * r,
         f'biellette-{r}', 'chrome', n=6, pas=(0, 0), piece=piece)
    tube((s - 0.36 * r, y + 0.42 * r, z + 0.04 * r), (s - 0.36 * r, y + 1.35 * r, z + 0.02 * r), 0.070 * r, 0.060 * r,
         f'amortisseur-{r}', 'gomme', n=8, pas=(0, 0), piece=piece)
    repeter(n0, k, centre, 2)
    h = z - bas
    disque(centre, 2, [(0.0, -h), (0.34 * r, -h), (0.30 * r, -0.62 * h), (0.60 * r, -0.60 * h), (0.62 * r, -0.42 * h), (0.30 * r, -0.40 * h),
                       (0.28 * r, -0.16 * r), (0.62 * r, -0.13 * r), (0.70 * r, 0.0), (0.60 * r, 0.13 * r), (0.30 * r, 0.17 * r + tete), (0.0, 0.18 * r + tete)],
           f'mat-{r}', 'titane', 24, (1, 4), piece)


# ---------------------------------------------------------------------------
# Fenestron.


def fenestron(c, r, contour, ep, plan, sorte, levre=0.10, n=48, pas=(1, 4)):
    """Carénage d'un rotor de queue : de la veine (rayon `r`) au bord extérieur, donné par `contour` (degrés depuis
    l'arrière, vers le haut ; distance au centre) ; `ep` : demi-épaisseur."""
    a = np.linspace(0, 2 * math.pi, n + 1)
    x = np.array([p[0] for p in contour] + [360.0 + contour[0][0]])
    d = np.array([p[1] for p in contour] + [contour[0][1]])
    ro = pchip(np.concatenate([x[:-1] - 360, x]), np.concatenate([d[:-1], d]), np.degrees(a))
    L = []
    for cote in (1, -1):
        for f, e in ((0.0, 0.0), (0.0, 0.62), (0.18, 0.90), (0.55, 1.0), (1.0, 0.98)) if cote > 0 else ((1.0, 0.98), (0.55, 1.0), (0.18, 0.90), (0.0, 0.62), (0.0, 0.0)):
            L.append((r + f * levre + 0 * a, cote * e * ep + 0 * a))
        if cote > 0:
            reste = [(0.45, 0.88), (0.80, 0.58), (0.95, 0.26), (1.0, 0.0), (0.95, -0.26), (0.80, -0.58), (0.45, -0.88)]
            L += [((r + levre) * (1 - f) + ro * f, e * ep + 0 * a) for f, e in reste]
    P = np.stack([np.stack([c[0] + R * np.cos(a), c[1] + Y, c[2] + R * np.sin(a)], axis=1) for R, Y in L], axis=1)
    m = (r + levre + ro) / 2
    centre = np.stack([c[0] + m * np.cos(a), 0 * a + c[1], c[2] + m * np.sin(a)], axis=1)
    v = np.array([0.0, *np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).max(axis=0))])
    uv = np.stack([np.repeat((a * (r + 0.3))[:, None], len(L), 1), np.repeat(v[None], len(a), 0)], axis=2)
    nappe(P, uv, plan, sorte, centre, (pas[1], 2))


def turbine(c, r, pales, bras, piece, y_bras, corde=0.10, bulbe=0.30):
    """Rotor caréné : `pales` pales calées, et leur support fixe à `bras` bras, du côté `y_bras`."""
    n0 = len(NAPPES)
    pale(c, [(bulbe * r * 0.9, corde / 2, corde / 2, 0, 0.14), (0.7 * r, corde / 2, corde / 2, 0, 0.11), (0.965 * r, corde * 0.55, corde * 0.55, 0, 0.09)],
         'pale-fenestron', piece, 1, 5, (2, 2), 32.0)
    repeter(n0, pales, c, 1)
    b = bulbe * r
    disque(c, 1, [(0.0, -0.10), (b, -0.09), (b * 1.04, 0.0), (b, 0.09), (b * 0.75, 0.14), (0.0, 0.17)], 'bulbe', 'bulbe', 20, (1, 2), piece)
    n0 = len(NAPPES)
    s, y, z = c
    aileron([((s - 0.05, y + y_bras, z + 0.8 * b), (s + 0.05, y + y_bras, z + 0.8 * b), 0.30),
             ((s - 0.05, y + y_bras, z + 1.02 * r), (s + 0.05, y + y_bras, z + 1.02 * r), 0.30)], 'stator', 'gomme', (0, 1, 0), 5, (1, 2))
    repeter(n0, bras, c, 1)
    g = math.copysign(1, y_bras)
    disque((s, y + y_bras, z), 1, [(0.0, -0.05 * g), (b, -0.05 * g), (b, 0.04 * g), (b * 0.6, 0.09 * g), (0.0, 0.11 * g)], 'support', 'bulbe', 16, (1, 2))


# ---------------------------------------------------------------------------
# Accessoires.


def lame(s, y, z, h, c, plan, sorte='antenne', bas=False, ep=0.014, fleche=0.35):
    """Antenne lame."""
    g = -1 if bas else 1
    A = []
    for dz, k, rec in ((-0.05, 1.0, 0.0), (h, 0.62, fleche * h), (h, 0.0, fleche * h)):
        p = anneau(0, 0, 1, 1, -1, 1, 2, 8)[:, 1:] * np.array([[ep * k, 0.5 * c * k]])
        A.append(np.stack([s + rec + p[:, 1], y + p[:, 0], 0 * p[:, 0] + z + g * dz], axis=1))
    peau(A, plan, sorte, (0, 0))


def tige(P, r, plan, sorte, n=10, pas=(1, 2), **k):
    """Tube coudé fermé, de rayon constant ou par point."""
    P = np.asarray(P, float)
    r = np.broadcast_to(r, len(P))
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    ref = np.array((0.0, 1.0, 0.0)) if np.abs(d[:, 1]).max() < 0.95 else np.array((1.0, 0.0, 0.0))
    u = np.cross(d, ref); u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(d, u)
    t = np.linspace(0, 2 * math.pi, n + 1)
    A = [P[k_] + r[k_] * (np.cos(t)[:, None] * u[k_] + np.sin(t)[:, None] * v[k_]) for k_ in range(len(P))]
    peau([0 * A[0] + P[0]] + A + [0 * A[-1] + P[-1]], plan, sorte, pas, **k)


def boule(s, y, z, r, plan, sorte, n=12, **k):
    a = np.linspace(-math.pi / 2, math.pi / 2, 8)
    peau([anneau(s + r * math.sin(x), y, r * math.cos(x), r * math.cos(x), z - r * math.cos(x), z + r * math.cos(x), 2.0, n) for x in a],
         plan, sorte, (2, 3), **k)


def mitrailleuse(s, y, z, c, piece=0):
    """Mitrailleuse de sabord sur son affût, tournée vers le dehors (`c` : côté) et un peu vers l'avant ; (s, y, z) :
    son pivot, au bord de la fenêtre."""
    a = math.radians(24)
    d, g = np.array([-math.sin(a), c * math.cos(a), -0.05]), np.array([math.cos(a), c * math.sin(a), 0.0])
    o = np.array([s, y + c * 0.06, z])
    p = lambda u, v=0.0, h=0.0: tuple(o + u * d + v * g + np.array([0, 0, h]))
    k = dict(pas=(0, 0), piece=piece)
    tube(p(-0.10), p(0.34), 0.040, 0.036, 'arme-boite', 'arme', n=6, piece=piece, pas=(1, 2))
    tube(p(0.34), p(0.98), 0.016, 0.014, 'arme-canon', 'arme', n=8, piece=piece, pas=(1, 2))
    tube(p(0.90), p(1.02), 0.020, 0.024, 'arme-bouche', 'arme', n=8, **k)
    tube(p(0.40, 0, -0.045), p(0.74, 0, -0.035), 0.012, 0.012, 'arme-gaz', 'arme', n=6, **k)
    tube(p(-0.10, 0, 0), p(-0.26, 0, -0.02), 0.014, 0.022, 'arme-poignee', 'arme', n=6, **k)
    tube(p(0.02, 0.15, -0.20), p(0.02, 0.15, 0.02), 0.105, 0.105, 'arme-caisse', 'arme', n=4, piece=piece, pas=(1, 1))
    tube(p(0.06, 0, -0.04), p(-0.10, 0, -0.42), 0.030, 0.034, 'arme-affut', 'arme', n=8, **k)


# ---------------------------------------------------------------------------
# Train.


def roue(s, y, r, l, plan, piece):
    """Roue d'axe Y posée au sol : pneu, flanc, jante creuse."""
    p = [(0.0, 0.34), (0.18, 0.34), (0.22, 0.26), (0.50, 0.28), (0.56, 0.42), (0.76, 0.50), (0.95, 0.42), (1.0, 0.16)]
    p = p + [(a, -b) for a, b in p[::-1]]
    t = np.linspace(0, 2 * math.pi, 21)
    A = np.array([np.stack([s + a * r * np.cos(t), 0 * t + y + b * l, r + a * r * np.sin(t)], axis=1) for a, b in p])
    q = np.array([np.stack([0 * t + a, 0 * t + b, t], axis=1) for a, b in p])
    u = cumul([math.hypot((p[i + 1][0] - p[i][0]) * r, (p[i + 1][1] - p[i][1]) * l) for i in range(len(p) - 1)])
    v = np.outer([a for a, _ in p], (t - math.pi) * r)
    centre = np.repeat([[s, y, r]], len(p), 0)
    nappe(A, np.stack([np.repeat(u[:, None], 21, 1), v], axis=2), plan, 'roue', centre, (4, 4), q=q, piece=piece)


def jambe_de_train(piece, s, y, r, l, haut, nom, diabolo=0.0, devers=0.0, tire=0.45):
    """Jambe à amortisseur : une roue, ou deux écartées de `diabolo` ; `haut` : son attache ; `devers` : écart de
    l'attache vers l'axe ; `tire` : recul du pied de la contrefiche."""
    k = dict(piece=piece)
    c = 1 if y >= 0 else -1
    for dy in ((diabolo, -diabolo) if diabolo else (0.0,)):
        roue(s, y + dy, r, l, 'roue-' + nom, piece)
    yj = y if diabolo else y - c * (l / 2 + 0.05)
    tube((s, yj - (diabolo or 0.03), r), (s, (y + diabolo) if diabolo else y, r), 0.13 * r, 0.13 * r, 'essieu-' + nom, 'acier', n=8, **k)
    pied, tete = np.array((s, yj, r - 0.03)), np.array((s, yj - c * devers, haut))
    p = lambda f: tuple(pied + f * (tete - pied))
    tube(p(0), p(0.5), 0.14 * r, 0.14 * r, 'tige-' + nom, 'chrome', n=10, **k)
    tube(p(0.38), p(1), 0.22 * r, 0.26 * r, 'fut-' + nom, 'train', n=12, **k)
    a = p(0.62)
    tube(a, (s + tire, a[1] - c * devers * 0.4, haut), 0.10 * r, 0.11 * r, 'contrefiche-' + nom, 'train', n=8, **k)
    m = (s - 0.42 * r, yj, r + 0.22 * (haut - r))
    tube(p(0.06), m, 0.07 * r, 0.06 * r, 'compas-bas-' + nom, 'train', n=6, pas=(0, 0), **k)
    tube(m, p(0.46), 0.06 * r, 0.07 * r, 'compas-haut-' + nom, 'train', n=6, pas=(0, 0), **k)


def logement(piece, s0, s1, y, l, z, nom):
    """Ouverture du train : du noir au ras du ventre, que le client fait rentrer avec la jambe."""
    dalle([(s0, y + l, z), (s1, y + l, z), (s1, y - l, z), (s0, y - l, z)], 0.03, 'logement-' + nom, 'noir', piece=piece)


def emport(construire, prefixe, poses, densite, piece=0):
    """Pose un modèle de munition aux points `poses` (s du nez, y, z, roulis en degrés), allégé : son maillage
    lointain de près, son corps seul au loin. Rend ses peintres, sous des noms à lui."""
    garde = (list(NAPPES), dict(PLANS), list(SORTES))
    vider()
    peintres = construire()
    pieces, plans, sortes = list(NAPPES), dict(PLANS), list(SORTES)
    vider()
    NAPPES.extend(garde[0]); PLANS.update(garde[1]); SORTES.extend(garde[2])
    for n, (u, v, l, h, d) in plans.items():
        PLANS[prefixe + n] = [u, v, l, h, d * densite]
    for o in sortes:
        SORTES.append(prefixe + o)
    gros = max(pieces, key=lambda n: np.ptp(n.P[..., 0]) * np.ptp(n.P[..., 2]))
    for i, (s, y, z, roulis) in enumerate(poses):
        a = math.radians(roulis)
        R = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])
        for n in pieces:
            if not n.pas[0]:
                continue
            pas = (2 * n.pas[0], n.pas[1]) if n is gros else n.pas
            I, J = (np.unique(np.append(np.arange(0, m, p), m - 1)) for m, p in zip(n.P.shape[:2], pas))
            c = np.ix_(I, J)
            sens = n.sens[I] @ R + (s, y, z) if n.sens.ndim == 2 else n.sens @ R
            x = Nappe(n.P[c] @ R + (s, y, z), n.uv[c], prefixe + n.plan, SORTES.index(prefixe + sortes[n.sorte]), sens,
                      (3, 4) if n is gros else (0, 0), n.q[c], n.premiere and i == 0, piece, None, n.loin, n.lisse)
            if getattr(n, 'interieur', False):
                x.interieur = True
            NAPPES.append(x)
    return {prefixe + k: f for k, f in peintres.items()}


# ---------------------------------------------------------------------------
# Peinture.


def ecrire_sur(t, masque, x, z, x0, z0, gauche, couleur, force=0.9, ou=1.0):
    """Texte posé sur un flanc : il se lit de gauche à droite des deux côtés (nez à gauche sur le flanc gauche)."""
    f, l = masque
    a = f(np.where(gauche, x - x0, x0 + l - x), z - z0) * ou
    t.c += (np.asarray(couleur, np.float32) - t.c) * (a * force)[:, None].astype(np.float32)


def rond(t, d, r, marine=False, terne=0.0):
    """Cocarde de rayon `r` à la distance `d` de son centre ; celle de la Marine porte une ancre (voir `ancre`)."""
    g = np.array((150, 154, 156)) / 255
    f = lambda c: np.asarray(c) * (1 - terne) + g * terne
    t.pose(d - r * 1.12, f(JAUNE * 0.95))
    t.pose(d - r, f(ROUGE_FR)); t.pose(d - r * 0.68, f(BLANC_FR * 0.95)); t.pose(d - r * 0.36, f(BLEU_FR))


def ancre(t, a, h, r, ou, couleur=NOIR):
    """Ancre d'une cocarde de la Marine : `a`, `h` depuis son centre."""
    n = np.hypot(a, h)
    t.pose(np.where(ou, boite(a, h, -0.05 * r, 0.05 * r, -0.80 * r, 0.80 * r), 9.0), couleur, 0.85)
    t.pose(np.where(ou, boite(a, h, -0.30 * r, 0.30 * r, 0.48 * r, 0.58 * r), 9.0), couleur, 0.85)
    t.trait(np.where(ou & (h < -0.25 * r), n - 0.80 * r, 9.0), couleur, 0.05 * r, 0.85)


def vitre(t, d, q, graine, cadre=0.030, joint=GOMME, clair=1.0):
    """Vitrage peint : joint, verre sombre, ciel dans le haut, reflets en biais. `d` : distance à son bord."""
    s, y, z = q.T
    t.pose(d - cadre, joint, 0.95)
    k = np.clip(0.30 + 0.30 * bruit(q * np.array([0.9, 0.9, 1.4]), graine), 0, 1)
    b = np.abs(((s * 0.8 + z) * 1.15 + 0.1 * bruit(q * 2.0, graine + 1)) % 1.0 - 0.5)
    k = np.clip(k + 0.35 * np.clip(0.5 - (b - 0.10) / 0.05, 0, 1), 0, 1) * 0.55 * clair
    t.pose(d, VITRE + (CIEL - VITRE) * k[:, None])
    t.trait(d + 0.006, NOIR, 0.006, 0.6)


def rivets(t, a, b, pa, pb, pas=0.09, r=0.006, couleur=JOINT):
    """Lignes de rivets le long des joints."""
    for x in pa:
        t.pose(np.hypot(a - x - 0.02, (b / pas - np.round(b / pas)) * pas) - r, couleur, 0.35)
    for x in pb:
        t.pose(np.hypot((a / pas - np.round(a / pas)) * pas, b - x - 0.02) - r, couleur, 0.35)


def peindre_roue(q, flou):
    a, b, u = q.T
    t = Toile(len(q), GOMME * 1.15, flou)
    t.eclat(0.10 * bruit(np.stack([a * 9, b * 9, u * 7], axis=1), 11))
    t.pose((a - 0.545) * 0.3, np.array((150, 153, 154)) / 255)
    t.pose(np.where(a < 0.5, np.hypot(a - 0.36, ((u * 8 / (2 * math.pi)) % 1 - 0.5) * 0.28) - 0.05, 9.0) * 0.3, NOIR, 0.8)
    t.pose((a - 0.17) * 0.3, METAL * 0.7)
    t.trait(np.where(a > 0.9, np.abs(np.abs(b) - 0.12) - 0.02, 9.0), NOIR * 0.7, 0.008, 0.6)
    return t.c


def peindre_pale(couleur, bout, rayon, graine, large=0.12, axe=2, centre=(0, 0, 0)):
    """Pale composite : blindage du bord d'attaque, bandes de repérage, bout de couleur."""
    c = np.asarray(centre, float)

    def f(q, flou):
        d = q - c
        r = np.abs(d[:, 1] if axe == 2 else d[:, 2])
        a = d[:, 0] if axe == 2 else -d[:, 0]
        t = Toile(len(q), couleur, flou)
        t.eclat(0.10 * bruit(q * np.array([5, 0.8, 5] if axe == 2 else [5, 5, 0.8]), graine) + 0.05 * bruit(q * 14, graine + 1))
        t.pose(np.where(r > 0.22 * rayon, 0.6 * large - a, 9.0), METAL * 0.62, 0.55)
        t.eclat(-0.10 * np.clip((r / rayon - 0.55) / 0.4, 0, 1))
        for x in (0.30, 0.62):
            t.trait(np.where(a < 0.4 * large, r - x * rayon, 9.0), JAUNE * 0.7, 0.012, 0.45)
        if bout is not None:
            t.pose(rayon * 0.955 - r, bout, 0.92)
        return t.c
    return f


def peindre_metal(couleur, graine, sale=1.0):
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        t.eclat(sale * (0.12 * bruit(q * 7.0, graine) + 0.08 * bruit(q * 26.0, graine + 1)))
        t.eclat(-sale * 0.35 * np.clip(bruit(q * np.array([5.0, 5.0, 2.0]), graine + 2) - 0.25, 0, 1))
        return t.c
    return f


def peindre_optique(couleur, graine):
    """Boule optronique : coque peinte, hublots sombres vers l'avant."""
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        patine(t, q, graine)
        return t.c
    return f


def peintres_communs(graine, train=(196, 199, 198)):
    """Peintures des organes qui ne changent pas d'un appareil à l'autre."""
    return {'titane': peindre_metal(TITANE * 0.62, graine), 'gomme': peindre_metal(GOMME, graine + 5, 0.6), 'noir': peindre_uni(NOIR * 0.5, graine + 7, 0.5),
            'chrome': peindre_metal(METAL * 1.1, graine + 9, 0.6), 'acier': peindre_metal(METAL * 0.55, graine + 11),
            'train': peindre_uni(np.array(train) / 255, graine + 13), 'roue': peindre_roue, 'antenne': peindre_uni(NOIR * 1.6, graine + 15),
            'arme': peindre_metal(NOIR * 1.1, graine + 21, 0.7),
            'suie': peindre_metal(np.array((52, 47, 43)) / 255, graine + 17, 1.4), 'optique': peindre_metal(NOIR * 0.9, graine + 19, 0.4)}

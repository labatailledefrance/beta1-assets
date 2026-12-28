# Outils des véhicules terrestres faits par le projet (E-01) : importé par vbl.py, serval.py, etc. Ne se
# lance pas seul.
#
# Une coque est tendue sur des sections en travers, ses passages de roue découpés dans les flancs ; portes,
# vitres et trappes sont des plaques en relief posées dessus. Roues, chenilles, armes de bord, feux et
# camouflages sont communs à tous. Repère : mètres, +X avant, +Y gauche, +Z haut, au sol, au centre.
import math
from contextlib import contextmanager
import numpy as np

import nappes
from formes import *
from colis import pave, repere

TERRESTRE = 0
TOURELLE, CANON = 1, 2
ACIER = np.array((58, 60, 62)) / 255
PNEU = np.array((44, 43, 42)) / 255
BOUE = np.array((124, 106, 82)) / 255
CHASSIS = np.array((40, 41, 40)) / 255
VERT_CE, BRUN_CE, NOIR_CE = (np.array(c) / 255 for c in ((80, 91, 60), (112, 76, 53), (44, 46, 45)))
TERRE_DE_FRANCE, VERT_BTF, SOMBRE_BTF = (np.array(c) / 255 for c in ((143, 122, 98), (76, 92, 62), (52, 68, 52)))

# ---------------------------------------------------------------------------
# Formes.


@contextmanager
def piece(k):
    """Les nappes ajoutées ici appartiennent à la pièce mobile `k`."""
    n = len(NAPPES)
    yield
    for x in NAPPES[n:]:
        x.piece = k


def face(o, u, v):
    """Repère d'un plan : origine, sens `u`, côté de `v`. Rend (u, v, h) -> point, `h` vers le dehors (u × v)."""
    o, u, v = (np.asarray(x, float) for x in (o, u, v))
    u = u / np.linalg.norm(u)
    v = v - u * (v @ u); v /= np.linalg.norm(v)
    M = np.stack([u, v, np.cross(u, v)])
    return lambda p: np.asarray(p, float) @ M + o


def retrait(C, d):
    """Contour convexe rentré de `d`."""
    C = np.asarray(C, float)
    n = len(C)
    s = np.sign(sum(C[i - 1][0] * C[i][1] - C[i][0] * C[i - 1][1] for i in range(n)))
    L = []
    for i in range(n):
        a, b, c = C[i - 1], C[i], C[(i + 1) % n]
        e, f = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
        ne, nf = s * np.array([-e[1], e[0]]), s * np.array([-f[1], f[0]])
        L.append(b + d * (ne + nf) / max(1 + ne @ nf, 0.3))
    return np.array(L)


def plaque(f, C, e, sorte, dessus=None, c=0.008, plan=None, local=None, pas=(0, 0), densite=1.0, creux=None,
           miroir=False):
    """Plaque de contour convexe `C` (u, v), en relief de `e` sur le plan `f`, au bord abattu de `c`. `dessus` :
    sorte de sa face (par défaut `sorte`) ; `local` : elle se peint en (u, v, `local`), sinon au point du
    modèle ; `creux` : (retrait, profondeur) d'une face enfoncée dans son cadre."""
    C = np.asarray(C, float)
    plan = plan or plan_neuf(sorte)
    haut = lambda K, h: np.concatenate([K, np.full((len(K), 1), h)], 1)
    ferme = lambda K: np.concatenate([K, K[:1]])
    c = min(c, e * 0.6)
    A = [haut(C, 0.0), haut(C, e - c), haut(retrait(C, c), e)]
    k = retrait(C, c)
    if creux:
        A += [haut(retrait(C, creux[0]), e), haut(retrait(C, creux[0] + 0.004), e - creux[1])]
        k = retrait(C, creux[0] + 0.004)
        e = e - creux[1]
    A = np.array([ferme(a) for a in A])
    m = C.mean(0)
    s = cumul(np.linalg.norm(np.diff(A, axis=0), axis=2).max(1))
    t = cumul(np.linalg.norm(np.diff(A[0], axis=0), axis=1))
    axe = np.array([f((*m, -0.5 * max(e, 0.02) - 0.2))] * len(A))
    if creux:                       # l'intérieur du cadre se voit d'en face
        axe[3:] = f((*m, 0.0))
        P = f(A)
        nappe(P[:3], np.stack(np.broadcast_arrays(t[None], s[:3, None]), 2), plan, sorte, axe[:3], pas,
              densite=densite, miroir=miroir)
        for i in (2, 3):
            nappe(P[i:i + 2], np.stack(np.broadcast_arrays(t[None], s[i:i + 2, None] - s[i]), 2), f'{plan}-c{i}',
                  sorte, f((0, 0, 1)) - f((0, 0, 0)), (0, 0), densite=densite, miroir=miroir)
    else:
        nappe(f(A), np.stack(np.broadcast_arrays(t[None], s[:, None]), 2), plan, sorte, axe, pas, densite=densite,
              miroir=miroir)
    K = ferme(k)
    n = len(K)
    P = np.stack([haut(np.repeat([k.mean(0)], n, 0), e), haut(K, e)])
    q = None if local is None else np.stack([P[..., 0], P[..., 1], np.full(P.shape[:2], float(local))], 2)
    nappe(f(P), P[..., :2] - C.min(0), plan + '-f', dessus or sorte, f((0, 0, 1)) - f((0, 0, 0)), pas, q=q,
          densite=densite, miroir=miroir)


def cadre(u0, u1, v0, v1, r=0.0):
    """Contour d'un rectangle, coins coupés de `r`."""
    if not r:
        return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    return [(u0 + r, v0), (u1 - r, v0), (u1, v0 + r), (u1, v1 - r), (u1 - r, v1), (u0 + r, v1), (u0, v1 - r),
            (u0, v0 + r)]


def rond(r, n=16, u=0.0, v=0.0):
    a = np.linspace(0, 2 * math.pi, n + 1)[:-1]
    return np.stack([u + r * np.cos(a), v + r * np.sin(a)], 1)


def tourne(o, d, profil, sorte, n=16, plan=None, pas=(0, 0), peint=False, miroir=False, densite=1.0, creneaux=None,
           lisse=False, vers=0):
    """Pièce de révolution : `profil` = [(hauteur le long de `d`, rayon)], depuis `o`. `peint` : elle se peint en
    (hauteur, rayon, angle), sinon au point du modèle. `creneaux` : {rang du profil : rayon une fois sur deux}. `vers` :
    1 ou -1 pour un voile, qui n'a qu'une face, vers `d` ou à l'opposé ; 0 : un volume, vu du dehors."""
    o, d = np.asarray(o, float), np.asarray(d, float)
    d = d / np.linalg.norm(d)
    p = np.cross(d, (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)); p /= np.linalg.norm(p)
    q = np.cross(d, p)
    t = np.linspace(0, 2 * math.pi, n + 1)
    c = np.cos(t)[:, None] * p + np.sin(t)[:, None] * q
    R = np.array([np.full(n + 1, float(r)) for _, r in profil])
    for i, r in (creneaux or {}).items():
        R[i, np.arange(n + 1) % 2 == 1] = r
    H = np.array([h for h, _ in profil], float)
    A = o + H[:, None, None] * d + R[..., None] * c
    s = cumul([max(math.hypot(b[0] - a[0], b[1] - a[1]), 1e-4) for a, b in zip(profil, profil[1:])])
    u = np.stack(np.broadcast_arrays(s[:, None], t[None] * max(r for _, r in profil)), 2)
    # Vu du dehors du volume : chaque anneau s'éloigne du milieu de la pièce.
    m = o + d * (H.min() + H.max()) / 2
    axe = np.array([o + d * h * 0.02 + (m - o) * 0.98 for h in H])
    nappe(A, u, plan or plan_neuf(sorte), sorte, d * vers if vers else axe, pas, miroir=miroir, densite=densite, lisse=lisse,
          q=np.stack(np.broadcast_arrays(H[:, None], R, t[None]), 2) if peint else None)
    for x in NAPPES[-2 if miroir else -1:]:
        x.tour = True


def coque(stations, arches=(), n=8, epaule=-2, sortes=('flanc', 'dessus'), bouts=('avant', 'arriere'), plan='coque',
          fond=0.55, colonnes=(), pas=(1, 1), entier=False, deux=False):
    """Coque symétrique tendue sur des sections : `stations` = [(x, [(y, z), …])], du bas du flanc au milieu du toit.
    `arches` = [(x, z, rayon)] : passages de roue, découpés dans le flanc et doublés jusqu'à `fond` du milieu.
    `epaule` : rang de l'arête entre le flanc et le dessus, ou rangs des arêtes entre les bandes de `sortes` ;
    `bouts` : sortes des faces avant et arrière ; `entier` : la dernière bande d'un seul tenant, sans symétrie ;
    `deux` : chaque flanc a sa peinture (inscriptions)."""
    S = sorted(stations, key=lambda s: s[0])
    x0 = np.array([s[0] for s in S], float)
    Y = np.array([[p[0] for p in s[1]] for s in S], float)
    Z = np.array([[p[1] for p in s[1]] for s in S], float)
    X = set(np.round(x0, 5)) | set(colonnes)
    for xa, _, r in arches:
        X |= {round(xa + r * math.cos(t), 5) for t in np.linspace(0, math.pi, n + 1)}
    X = np.array(sorted(X))
    m = Y.shape[1]
    rangs = [k % m for k in (epaule if isinstance(epaule, tuple) else (epaule,))]
    e = rangs[0]
    y = np.array([np.interp(X, x0, Y[:, k]) for k in range(m)]).T
    z = np.array([np.interp(X, x0, Z[:, k]) for k in range(m)]).T
    for i, x in enumerate(X):
        for xa, za, r in arches:
            if abs(x - xa) < r - 1e-6:
                h = za + math.sqrt(r * r - (x - xa) ** 2)
                yh = np.interp(h, z[i, :e + 1], y[i, :e + 1])
                b = z[i, :e + 1] < h
                z[i, :e + 1][b], y[i, :e + 1][b] = h, yh
    A = np.stack([np.repeat(X[:, None], m, 1), y, z], 2)
    d = np.linalg.norm(np.diff(A, axis=0), axis=2)
    for a, b, sorte in zip([0, *rangs], [k + 1 for k in rangs] + [m], sortes):
        B = A[:, a:b]
        seul = entier and b == m
        if seul:
            B = np.concatenate([B, B[:, -2::-1] * (1, -1, 1)], 1)
        u = cumul(d[:, a:b].min(1) if sorte == sortes[0] else d[:, a:b].max(1))
        v = np.concatenate([np.zeros((len(X), 1)), np.cumsum(np.linalg.norm(np.diff(B, axis=1), axis=2), 1)], 1)
        v = v - v[:, -1:] / 2 if seul else v - v[:, -1:] if sorte == sortes[0] else v
        axe = np.stack([X * 0.97, 0 * X, np.full(len(X), 0.45 * Z.max())], 1)
        U = np.stack(np.broadcast_arrays(u[:, None], v), 2)
        nappe(B, U, f'{plan}-{sorte}', sorte, axe, pas, miroir=not seul and not deux)
        if deux and not seul:
            nappe(B * (1, -1, 1), U, f'{plan}-{sorte}-d', sorte, axe, pas)
    for i, sorte, s in ((-1, bouts[0], 1), (0, bouts[1], -1)):
        if sorte:
            P = np.stack([A[i], A[i] * (1, -1, 1)], 1)
            nappe(P, P[..., 1:], f'{plan}-bout{i}', sorte, (s, 0, 0.05), (1, 1))
    for k, (xa, za, r) in enumerate(arches):
        t = np.linspace(0, math.pi, n + 1)
        xs = xa + r * np.cos(t)
        ys = np.array([np.interp(x, X, y[:, 0]) for x in xs])
        bord = np.stack([xs, ys, za + r * np.sin(t)], 1)
        P = np.stack([bord, bord * (1, 0, 1) + (0, fond, 0)])
        U = np.stack(np.broadcast_arrays(t[None] * r, np.array([[0.0], [0.6]])), 2)
        nappe(P, U, f'{plan}-passage', 'passage', np.repeat([[xa, 0.0, za], [xa, 0.0, za]], 1, 0) + (0, 0.8, 0), (1, 1),
              miroir=True)
        inverser(2)
        M = np.stack([P[1], P[1] * (1, 1, 0) + (0, 0, float(Z[:, 0].min()) + 0.02)])
        nappe(M, M[..., ::2] - (xa, 0), f'{plan}-fond', 'passage', (0, 1, 0), (1, 1), miroir=True)
    return X, y, z


def aile(xa, za, r, y, a0=0.0, a1=180.0, l=0.07, e=0.045, sorte='aile', n=10, plan=None):
    """Élargisseur d'aile autour d'un passage de roue, des deux côtés ; `y` : cote du flanc."""
    t = np.radians(np.linspace(a0, a1, n + 1))
    c = np.stack([np.cos(t), 0 * t, np.sin(t)], 1)
    o = np.array([xa, 0, za])
    R = [(r - 0.012, y - 0.05), (r - 0.012, y + l), (r + e * 0.6, y + l), (r + e, y + l * 0.55), (r + e, y - 0.03)]
    A = np.array([o + c * a + (0, b, 0) for a, b in R])
    s = cumul([math.hypot(R[i + 1][0] - R[i][0], R[i + 1][1] - R[i][1]) for i in range(4)])
    axe = np.array([o + c.mean(0) * 0 + (0, y + l * 0.4, 0)] * 5)
    U = np.stack(np.broadcast_arrays(t[None] * r, s[:, None]), 2)
    plan = plan or plan_neuf(sorte)
    centre = np.array([o + c * (r + e * 0.4) + (0, y + l * 0.3, 0)] * 5)
    # Orientée par bandes : le dessous vers la roue, le reste vers le dehors.
    for i, sens in ((0, None), (1, (0, 1, 0)), (2, (0, 1, 0)), (3, None)):
        nappe(A[i:i + 2], U[i:i + 2], f'{plan}-{i}', sorte, np.array([o + (0, y, 0)] * 2) if sens is None else sens,
              (0, 0), miroir=True)
        if i == 0:
            inverser(2)
    return centre, axe


def persiennes(f, u0, u1, v0, v1, n, sorte, fond='ouie', e=0.03, miroir=False, plan='persienne', biais=0.55):
    """Baie d'aération sur le plan `f` : fond sombre et `n` lames inclinées, vues d'en haut comme d'en bas."""
    plaque(f, cadre(u0, u1, v0, v1), 0.004, fond, fond, c=0.001, plan=plan + '-fond', miroir=miroir)
    h = (v1 - v0) / n
    z = f((0, 0, 1)) - f((0, 0, 0))
    v = f((0, 1, 0)) - f((0, 0, 0))
    for i in range(n):
        a = v0 + i * h
        P = [[f((u, a + h * k, d)) for u in (u0, u1)] for k, d in ((0.98, 0.004), (0.98 - biais, e), (0.80 - biais, e), (0.90 - biais, 0.004))]
        s = np.array([0, e, e, 0])
        nappe(P, [[(x, y) for x in (0, u1 - u0)] for y in (0.0, h * 0.7, h * 0.95, h * 1.2)], plan, sorte,
              np.array([f(((u0 + u1) / 2, a + h * 0.55, -e * 0.6))] * 4), (0, 0), miroir=miroir)


# ---------------------------------------------------------------------------
# Roues.


def roue(x, y, r, l, rj, cote=1, n=48, creux=0.05, moyeu=0.06, plan='roue', double=False, rm=0.12):
    """Roue d'axe Y, à l'aplomb du sol. `l` : largeur ; `rj` : rayon de la jante ; `cote` : +1 à gauche ;
    `creux` : retrait du voile ; `moyeu` : saillie du moyeu, de rayon `rm`. Peinture : (hauteur, rayon, angle)."""
    debut = len(NAPPES)
    o, d = (x, y, r), (0, cote, 0)
    h = l / 2
    g = r - rj
    pneu = [(-h * 0.80, rj), (-h, rj + 0.35 * g), (-h * 0.98, rj + 0.72 * g), (-h * 0.86, r * 0.972), (-h * 0.42, r),
            (0.0, r * 0.996), (h * 0.42, r), (h * 0.86, r * 0.972), (h * 0.98, rj + 0.72 * g), (h, rj + 0.35 * g),
            (h * 0.86, rj + 0.02), (h * 0.80, rj)]
    tourne(o, d, pneu, 'pneu', n, plan + '-pneu', (3, 4), peint=True,
           creneaux={2: rj + 0.60 * g, 3: r * 0.94, 7: r * 0.94, 8: rj + 0.60 * g})
    b = h * 0.80
    voile = [(b, rj + 0.002), (b + 0.012, rj - 0.012), (b - 0.004, rj - 0.03), (b - creux, rj - 0.055),
             (b - creux * 0.7, rm + 0.07), (b - creux * 0.55, rm + 0.012), (b - creux * 0.5 + moyeu * 0.55, rm),
             (b - creux * 0.5 + moyeu, rm * 0.72), (b - creux * 0.5 + moyeu, 0.0)]
    tourne(o, d, voile, 'jante', n // 2, f'{plan}-jante-{creux}', (4, 4), peint=True, vers=1)
    dos = [(-b, rj), (-b + 0.10, rj - 0.02), (-b + 0.10, 0.0)]
    tourne(o, d, dos, 'passage', 12, plan + '-dos', (0, 0), vers=-1)
    rattacher(debut, Roue(o, r, h, cote))


def rattacher(n, organe):
    """Les nappes ajoutées depuis la `n`-ième sont celles de cette roue ou de cette chenille."""
    ORGANES.append(organe)
    for x in NAPPES[n:]:
        x.organe = organe


def deplacer(n, tour, o):
    """Tourne (matrice, points en lignes) puis place en `o` les nappes ajoutées depuis la `n`-ième."""
    tour, o = np.asarray(tour, float), np.asarray(o, float)
    for r in [r for r in ORGANES if any(x.organe is r for x in NAPPES[n:])]:
        r.deplacer(tour, o)
    for x in NAPPES[n:]:
        x.P = x.P @ tour + o
        x.sens = x.sens @ tour + o if x.sens.ndim > 1 else x.sens @ tour


def pneu_nu(o, d, r, l, rj, n=32):
    """Pneu sans jante, son milieu en `o`, son axe vers `d` : la bande de roulement, les flancs, l'intérieur."""
    h, g = l / 2, r - rj
    dehors = [(-h * 0.80, rj), (-h, rj + 0.35 * g), (-h * 0.98, rj + 0.72 * g), (-h * 0.86, r * 0.972), (0.0, r),
              (h * 0.86, r * 0.972), (h * 0.98, rj + 0.72 * g), (h, rj + 0.35 * g), (h * 0.80, rj)]
    tourne(o, d, dehors, 'pneu', n, 'pneu-nu', (4, 4), peint=True, creneaux={3: r * 0.94, 5: r * 0.94})
    dedans = [(-h * 0.80, rj), (-h * 0.72, rj + 0.45 * g), (0.0, rj + 0.80 * g), (h * 0.72, rj + 0.45 * g), (h * 0.80, rj)]
    tourne(o, d, dedans, 'dedans-pneu', n // 2, 'pneu-dedans', (2, 4))
    inverser(1)


def train(x, y, r, l, rj, **k):
    """Les deux roues d'un essieu, le pont et son différentiel."""
    for c in (1, -1):
        roue(x, c * y, r, l, rj, c, **k)
    barre((x, -y + l * 0.4, r), (x, y - l * 0.4, r), 0.055, 'essieu', 8, (0, 0))
    tourne((x - 0.17, 0.0, r), (1, 0, 0), [(0, 0.0), (0.02, 0.09), (0.12, 0.17), (0.22, 0.17), (0.32, 0.09), (0.34, 0.0)],
           'essieu', 12, 'differentiel')


def peindre_pneu(r, rj, graine, boue=0.55):
    """Gomme : crampons, flanc et ses inscriptions en relief, boue séchée."""
    def f(q, flou):
        h, rr, a = q.T
        t = Toile(len(q), PNEU, flou)
        s = a * r
        flanc = rr < r * 0.93
        # Rainures de la bande de roulement, en biais, et rainure centrale.
        pas_ = 2 * math.pi * r / 24
        w = np.abs((s / pas_ + 0.5) % 1 - 0.5) * pas_       # au creux de chaque créneau
        t.pose(np.where(rr > rj + 0.60 * (r - rj), pas_ * 0.27 - w, 9.0), PNEU * 0.42, 0.95)
        t.pose(np.where(flanc, 9.0, np.abs(np.abs(h) - 0.028 * np.sign(np.sin(s * 2 * math.pi / pas_)) - 0.03) - 0.007),
               PNEU * 0.42, 0.95)
        # Flanc : cordon, filets, lettrage qu'on devine.
        for k in (rj + 0.03, rj + 0.45 * (r - rj), rj + 0.62 * (r - rj)):
            t.trait(np.where(flanc, rr - k, 9.0), PNEU * 0.55, 0.004, 0.8)
        m = bruit(np.stack([a * 46, 0 * a, 0 * a], 1), graine) > 0
        z = np.abs(rr - (rj + 0.53 * (r - rj))) - 0.018
        t.pose(np.where(flanc & m & (np.sin(a * 2) > 0.3), z, 9.0), PNEU * 1.5, 0.35)
        p = np.stack([np.cos(a) * rr, np.sin(a) * rr, h], 1)
        k = 0.5 + 0.5 * bruit(p * 5.5, graine + 1) + 0.35 * bruit(p * 21, graine + 2)
        t.c += (BOUE.astype(np.float32) * 0.8 - t.c) * np.clip(k * boue * np.where(flanc, 0.6, 0.45), 0, 0.6)[:, None].astype(
            np.float32)
        t.eclat(0.10 * bruit(p * 34, graine + 3))
        return t.c
    return f


def peindre_jante(couleur, rj, graine, boulons=8, rb=0.155, trous=0, boue=0.45, rm=0.12):
    """Voile de roue : boulons sur le cercle `rb`, ajours, moyeu, boue dans le creux."""
    def f(q, flou):
        h, r, a = q.T
        t = Toile(len(q), couleur, flou)
        p = np.stack([np.cos(a) * r, np.sin(a) * r, h], 1)
        t.trait(r - (rj - 0.022), couleur * 0.3, 0.010, 0.9)
        t.trait(r - rm, couleur * 0.3, 0.009, 0.85)
        t.eclat(np.where(np.abs(r - (rj - 0.075)) < 0.03, -0.18, 0.0))
        e = lambda n, d: np.abs((a * n / (2 * math.pi) + d) % 1 - 0.5) * 2 * math.pi / n
        if trous:
            d = np.hypot((r - (rj - 0.075)) * 0.8, e(trous, 0.0) * r) - 0.021
            t.pose(d, NOIR * 0.5)
        d = np.hypot(r - rb, e(boulons, 0.5) * r)
        t.pose(d - 0.019, couleur * 0.4)
        t.pose(d - 0.012, couleur * 1.5)
        d = np.hypot(r - rm * 0.55, e(6, 0.0) * r)
        t.pose(d - 0.007, couleur * 0.55)
        k = 0.4 + 0.6 * bruit(p * 6, graine) + 0.3 * bruit(p * 25, graine + 1)
        t.c += (BOUE.astype(np.float32) * 0.75 - t.c) * np.clip(k * boue, 0, 0.6)[:, None].astype(np.float32)
        t.eclat(0.05 * bruit(p * 40, graine + 2))
        return t.c
    return f


# ---------------------------------------------------------------------------
# Chenilles.


def enveloppe(galets, ep=0.0, n=20):
    """Tour, dans le plan (x, z), de la courroie tendue sur `galets` = [(x, z, rayon)]."""
    a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    P = np.concatenate([np.stack([x + (r + ep) * np.cos(a), z + (r + ep) * np.sin(a)], 1) for x, z, r in galets])
    P = P[np.lexsort((P[:, 1], P[:, 0]))]
    def demi(Q):
        H = []
        for p in Q:
            while len(H) > 1 and np.cross(H[-1] - H[-2], p - H[-2]) <= 1e-9:
                H.pop()
            H.append(p)
        return H
    B, H = demi(P), demi(P[::-1])
    return np.array(B[:-1] + H[:-1])


def chenille(galets, y, l, maillons, plan='chenille', ep=0.05, loin=12):
    """Chenille de chaque côté : patins en relief, un creux entre deux ; milieu en `y`, largeur `l`. Ce qui tient dans un de
    ses `galets` tourne avec lui."""
    debut = len(NAPPES)
    C = enveloppe(galets)
    C = np.concatenate([C, C[:1]])
    s = cumul(np.linalg.norm(np.diff(C, axis=0), axis=1))
    k = np.linspace(0, s[-1], maillons * 4 + 1)
    P = np.stack([np.interp(k, s, C[:, 0]), np.interp(k, s, C[:, 1])], 1)
    d = np.roll(P[:-1], -1, 0) - np.roll(P[:-1], 1, 0)
    d = np.concatenate([d, d[:1]]); d /= np.linalg.norm(d, axis=1, keepdims=True)
    N = np.stack([d[:, 1], -d[:, 0]], 1)                      # vers le dehors (tour direct)
    haut = np.where(np.arange(len(P)) % 4 < 2, ep, ep * 0.45)[:, None]
    A = []
    for dy, dehors in ((-0.5, 0), (-0.5, 1), (0.5, 1), (0.5, 0), (-0.5, 0)):
        Q = P + N * (haut if dehors else 0.0)
        A.append(np.stack([Q[:, 0], np.full(len(P), y + dy * l), Q[:, 1]], 1))
    A = np.array(A)
    u = np.arange(len(P)) % 8
    u = np.where(u > 4, 8 - u, u) * s[-1] / (maillons * 4)
    v = cumul([ep, l, ep, l])
    c = np.array([C[:-1].mean(0)[0], y, C[:-1].mean(0)[1]])
    Q = np.stack(np.broadcast_arrays(u[None], v[:, None], np.array([0, 0, 1, 1, 2.0])[:, None]), 2)
    coeur = np.array([P[:, 0], np.full(len(P), y), P[:, 1]]).T + np.stack([N[:, 0], 0 * u, N[:, 1]], 1) * ep * 0.3
    U = np.stack(np.broadcast_arrays(u[None], v[:, None]), 2)
    for i in range(4):          # quatre bandes : chant, patins, chant, dedans
        s_ = [(0, -1, 0), None, (0, 1, 0), None][i]
        if i == 3:
            nappe(A[3:5], U[3:5], f'{plan}-3', 'chenille-dedans', np.array([c, c]), (1, loin), q=Q[3:5], miroir=True)
            inverser(2)
        elif i == 1:
            nappe(A[1:3], U[1:3], f'{plan}-1', 'chenille', np.array([c, c]), (1, loin), q=Q[1:3], miroir=True)
        else:
            nappe(A[i:i + 2], U[i:i + 2] - (0.0, v[i]), f'{plan}-0', 'chenille', s_, (1, loin), q=Q[i:i + 2], miroir=True)
    rattacher(debut, Chenille(np.stack([P[:-1, 0], 0 * P[:-1, 0], P[:-1, 1]], 1), s[-1] / maillons))
    ORGANES.extend(Roue((x, 0.0, z), r, l * 0.75, y=y) for x, z, r in galets)
    return coeur


def peindre_chenille(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), ACIER * 0.95, flou)
    k = 0.5 + 0.5 * bruit(np.stack([u * 30, v * 24, 0 * u], 1), 2301) + 0.4 * bruit(np.stack([u * 90, v * 80, 0 * u], 1), 2302)
    t.c += (BOUE.astype(np.float32) * 0.62 - t.c) * np.clip(k * 0.7, 0, 0.75)[:, None].astype(np.float32)
    t.eclat(0.06 * bruit(np.stack([u * 200, v * 60, 0 * u], 1), 2303))
    return t.c


# ---------------------------------------------------------------------------
# Accessoires.


def antenne(p, h, sorte='antenne'):
    """Embase et fouet de `h` mètres."""
    p = np.asarray(p, float)
    tourne(p, (0, 0, 1), [(0, 0.0), (0, 0.05), (0.04, 0.05), (0.06, 0.028), (0.16, 0.024), (0.19, 0.012), (0.19, 0.0)],
           sorte, 8, 'embase-antenne')
    barre(p + (0, 0, 0.17), p + (0, 0, 0.17 + h * 0.45), 0.010, sorte, 5, (1, 2), r2=0.007)
    barre(p + (0, 0, 0.16 + h * 0.45), p + (0, 0, h), 0.006, sorte, 4, (1, 2), r2=0.0025)


def anse(a, b, h, dehors, r=0.009, sorte='anse'):
    """Poignée ou marchepied en fer rond, de a à b, à `h` de la paroi."""
    a, b, n = (np.asarray(x, float) for x in (a, b, dehors))
    d = (b - a) / np.linalg.norm(b - a)
    tuyau([a, a + n * h * 0.8 + d * h * 0.05, a + n * h + d * h * 0.3, b + n * h - d * h * 0.3, b + n * h * 0.8 - d * h * 0.05, b],
          r, sorte, 5, plan='tube-' + sorte)


def manille(o, d, r=0.045):
    """Manille de remorquage au bout d'une chape, sortie vers `d`."""
    o, d = np.asarray(o, float), np.asarray(d, float)
    a = np.linspace(-0.35, math.pi + 0.35, 11)
    h = np.array([0.0, 0.0, -1.0])
    c = np.cross(d, h)
    pts = [o + d * 0.05 + c * r * math.cos(x) + (h * 0.75 + d * 0.45) * (r * 1.5 * math.sin(x) + 0.02) for x in a]
    tuyau(pts, 0.0125, 'galva', 6, plan='tube-galva')
    barre(o + d * 0.05 - c * 0.062, o + d * 0.05 + c * 0.062, 0.013, 'galva', 6)
    f = face(o - c * 0.03 - h * -0.03, c, h * -1)
    barre(o - d * 0.02, o + d * 0.075, 0.026, 'essieu', 6)
    return f


def feu(f, C, sorte, e=0.02, miroir=True, plan=None):
    """Feu sur le plan `f` : cuvelage noir et sa glace."""
    plaque(f, C, e, 'plastique', sorte, c=0.004, plan=plan or 'feu-' + sorte, local=0, creux=(0.007, 0.004),
           miroir=miroir)


def retroviseur(o, cote, h=0.32, l=0.2, bras=((0, 0.18, 0.1),)):
    """Miroir et son bras, vers l'avant du véhicule en `o`."""
    o = np.asarray(o, float)
    P = [o]
    for b in bras:
        P.append(P[-1] + np.asarray(b, float) * (1, cote, 1))
    tuyau(np.array(P), 0.012, 'plastique', 5, plan='tube-plastique')
    c = P[-1]
    coque_ = [(-0.035, 0.0), (-0.035, 0.42), (0.0, 0.5), (0.045, 0.44), (0.07, 0.25), (0.07, 0.0)]
    a = np.radians(np.linspace(0, 360, 13))
    A = np.array([[(c[0] + x, c[1] + l * k * sp(math.cos(t), 4), c[2] + h * k * sp(math.sin(t), 4)) for t in a] for x, k in coque_])
    peau(A[1:], 'retro', 'plastique', (0, 0))
    P = np.stack([A[0], A[1]])
    nappe(P, P[..., 1:] - c[1:], 'miroir', 'miroir', (-1, 0, 0), (0, 0), q=P - c)


def mitrailleuse(p, genre='12-7', sorte='arme', boite=1):
    """Mitrailleuse de bord, tourillon à l'origine, bouche vers +X. `boite` : côté de sa caisse à munitions."""
    k = {'12-7': (0.95, 0.021, 0.62, 0.075, 0.10), '7-62': (0.60, 0.012, 0.42, 0.05, 0.075)}[genre]
    canon, r, corps, e, h = k
    P = lambda *a, **b: pave(p, *a, sorte, sorte, sorte, plan=f'{sorte}-{plan_neuf("p")}', **b)
    P(-corps * 0.62, corps * 0.38, -e / 2, e / 2, -h * 0.55, h * 0.45)
    P(-corps * 0.55, corps * 0.05, -e * 0.62, e * 0.62, h * 0.45, h * 0.62)
    P(-corps * 0.30, -corps * 0.12, -e * 1.5, e * 1.5, -h * 0.05, h * 0.25)
    d = p((1, 0, 0)) - p((0, 0, 0))
    x = corps * 0.38
    tourne(p((x, 0, 0)), d, [(0, 0.0), (0, r * 2.0), (canon * 0.22, r * 2.0), (canon * 0.24, r * 1.1), (canon * 0.88, r),
                              (canon * 0.89, r * 1.7), (canon * 0.985, r * 1.55), (canon, r * 0.8), (canon * 0.95, 0.0)],
           sorte, 10, f'{sorte}-tube', (1, 3))
    for s in (-1, 1):           # poignées arrière
        barre(p((-corps * 0.62, s * e * 0.7, -h * 0.4)), p((-corps * 0.72, s * e * 0.7, h * 0.45)), 0.013, sorte, 6)
        barre(p((-corps * 0.60, s * e * 0.7, -h * 0.4)), p((-corps * 0.60, s * e * 0.2, -h * 0.4)), 0.01, sorte, 5)
    if boite:
        y = boite * (e * 0.75 + 0.075)
        pave(p, -corps * 0.35, -corps * 0.35 + 0.29, y - 0.075, y + 0.075, -h - 0.1, h * 0.35, 'boite-mun', 'boite-mun',
             'boite-mun')


def galix(o, cap, site=20, sorte='tube-galix'):
    """Tube lance-pots fumigènes."""
    c, s = math.cos(math.radians(cap)), math.sin(math.radians(cap))
    e = math.radians(site)
    d = (c * math.cos(e), s * math.cos(e), math.sin(e))
    tourne(o, d, [(0, 0.0), (0, 0.046), (0.02, 0.048), (0.17, 0.048), (0.18, 0.044), (0.165, 0.040), (0.15, 0.0)], sorte, 10,
           sorte)


# ---------------------------------------------------------------------------
# Peintures.


def centre_europe(p, graine=2101, e=1.0):
    """Camouflage Centre-Europe : larges taches brunes et noires sur vert. `p` en mètres."""
    p = np.asarray(p, float) / e
    o = np.stack([bruit(p * 1.4 + k * 17.0, graine + 5 + k) for k in range(3)], 1) * 0.28
    a = bruit((p + o) * np.array((1.45, 0.9, 0.7)), graine) + 0.2 * bruit((p + o) * 2.6, graine + 1)
    b = bruit((p + o) * np.array((1.35, 0.9, 0.75)) + 31.7, graine + 2) + 0.2 * bruit((p + o) * 2.4, graine + 3)
    return np.where((b > 0.17)[:, None], NOIR_CE, np.where((a > 0.10)[:, None], BRUN_CE, VERT_CE))


def scorpion(p, graine=2151, maille=0.24):
    """Camouflage des véhicules Scorpion : éclats verts anguleux sur terre de France."""
    p = np.asarray(p, float) / maille
    # Cellules d'un semis brouillé, distance en losange : bords droits, à plusieurs pans.
    i = np.floor(p).astype(np.int64)
    mieux = np.full(len(p), 1e9)
    site = np.zeros((len(p), 3))
    h = lambda c, k: (np.modf(np.sin((c * (127.1, 311.7, 74.7)).sum(1) + graine * 0.013 + k * 19.19) * 43758.5453)[0] + 1) % 1
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = (i + (dx, dy, dz)).astype(float)
                s = c + np.stack([h(c, k) for k in range(3)], 1)
                w = p - s
                d = np.abs(w[:, 0] + 0.45 * w[:, 2]) * 0.75 + np.abs(w[:, 2] - 0.35 * w[:, 0]) + np.abs(w[:, 1])
                m = d < mieux
                mieux[m], site[m] = d[m], s[m]
    g = site * maille
    a = bruit(g * np.array((1.5, 1.2, 1.5)), graine) + 0.45 * bruit(g * 4.1, graine + 1)
    b = bruit(g * 3.3 + 9.0, graine + 2)
    return np.where((a > 0.16)[:, None], np.where((b > 0.22)[:, None], SOMBRE_BTF, VERT_BTF), TERRE_DE_FRANCE)


def peindre_caisse(camo, graine, details=None, boue=(0.3, 1.1), force=1.0, fane=0.10):
    """Tôle peinte : camouflage (fonction de points, ou couleur unie), `details(t, q, flou)`, poussière, boue
    projetée sous `boue[1]` mètres, coulures."""
    def f(q, flou):
        c = camo(q) if callable(camo) else np.repeat(np.asarray(camo, float)[None], len(q), 0)
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = c.astype(np.float32)
        # Peinture fanée : le contraste baisse par plages.
        k = np.clip(fane + 0.10 * bruit(q * 0.9, graine), 0, 0.3)[:, None].astype(np.float32)
        t.c += (np.array((132, 124, 104), np.float32) / 255 - t.c) * k
        if details:
            details(t, q, flou)
        patine(t, q, graine + 1, (0.9, 0.9, 0.35), 1.1 * force)
        t.eclat(0.035 * bruit(q * 30, graine + 5))
        z = np.clip((boue[1] - q[:, 2]) / (boue[1] - boue[0]), 0, 1)
        k = z ** 1.3 * (0.42 + 0.5 * bruit(q * 3.1, graine + 6) + 0.3 * bruit(q * 13, graine + 7))
        t.c += (BOUE.astype(np.float32) * 0.86 - t.c) * np.clip(k * force, 0, 0.7)[:, None].astype(np.float32)
        return t.c
    return f


def peindre_vitre_blindee(q, flou):
    """Glace épaisse : sombre, le ciel en haut, un reflet en biais, la poussière dans les coins."""
    u, v, _ = q.T
    t = Toile(len(q), np.array((38, 47, 52)) / 255, flou)
    h = (v - v.min()) / max(np.ptp(v), 1e-6)
    t.c += (np.array((104, 124, 134), np.float32) / 255 - t.c) * np.clip(0.12 + 0.55 * h ** 1.6, 0, 1)[:, None].astype(np.float32)
    r = np.sin(u * 7.0 + v * 11.0 + 0.7)
    t.eclat(0.10 * np.clip(r - 0.55, 0, 1) * 2)
    k = np.clip(0.18 + 0.4 * bruit(q * 7, 2201) - h * 0.25, 0, 0.35)
    t.c += (BOUE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_passage(q, flou):
    """Dessous et passages de roue : noir, crotté."""
    t = Toile(len(q), CHASSIS, flou)
    k = 0.35 + 0.5 * bruit(q * 4, 2211) + 0.3 * bruit(q * 17, 2212)
    t.c += (BOUE.astype(np.float32) * 0.6 - t.c) * np.clip(k * 0.8, 0, 0.6)[:, None].astype(np.float32)
    return t.c


def peindre_glace(couleur, stries=0.012):
    """Glace d'un feu, peinte en (u, v) : stries, reflet."""
    def f(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), couleur, flou)
        t.eclat(0.16 * np.sign(np.sin(u * math.pi / stries)) * np.clip(1 - flou / stries, 0, 1))
        t.eclat(0.35 * np.clip((v - v.mean()) / max(np.ptp(v), 1e-6), -0.5, 0.5))
        return t.c
    return f


def peindre_optique(r):
    """Phare rond : couronne, parabole, ampoule ; peint en (u, v), centré."""
    def f(q, flou):
        u, v, _ = q.T
        d = np.hypot(u, v)
        t = Toile(len(q), np.array((176, 184, 188)) / 255, flou)
        t.eclat(0.5 * np.clip(v / r, -1, 1) - 0.3 * np.clip(d / r, 0, 1))
        t.pose(d - r * 0.22, (0.96, 0.95, 0.88))
        t.pose(-(d - r * 0.93), NOIR)
        return t.c
    return f


def peindre_immatriculation(numero, haut=0.052):
    """Plaque militaire : fond noir, drapeau à gauche, numéro blanc, en (u, v) depuis le milieu."""
    def f(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), NOIR * 0.9, flou)
        for k, c in enumerate((BLEU_FR, BLANC_FR, ROUGE_FR)):
            t.pose(boite(u, v, -0.195 + 0.013 * k, -0.182 + 0.013 * k, -0.016, 0.016), c)
        _, l = texte(numero, haut, ppm=700, flou=flou / 2)
        ecrire(t, numero, haut, u, v, 0.022 - l / 2, -haut / 2, BLANC_FR, flou=flou / 2)
        return t.c
    return f


def pastille(classe, r=0.055):
    """Pastille jaune de la classe de pont."""
    def f(q, flou):
        u, v, _ = q.T
        t = Toile(len(q), JAUNE * 0.95, flou)
        _, l = texte(classe, r, ppm=900, flou=flou / 2)
        ecrire(t, classe, r, u, v, -l / 2, -r / 2, NOIR, flou=flou / 2)
        t.pose(-(np.hypot(u, v) - r * 0.92), NOIR)
        return t.c
    return f


def immatriculation(f, haut=0.055, l=0.26):
    plaque(f, cadre(-l, l, -haut, haut, 0.008), 0.008, 'plastique', 'immat', c=0.002, plan='immat', local=0)


def communs(camo, graine, r, l, rj, numero='6234 0119', jante=None, **k):
    """Peintres communs à tous : roues, dessous, caoutchoucs, feux, vitres, armes."""
    unie = VERT_CE if jante is None else jante
    return {
        'pneu': peindre_pneu(r, rj, graine + 40), 'jante': peindre_jante(unie * 0.92, rj, graine + 45, **k),
        'passage': peindre_passage, 'essieu': gris(CHASSIS * 1.05, graine + 47, 2.0), 'aile': gris(NOIR * 1.25, graine + 48, 2.0),
        'plastique': gris(NOIR * 1.15, graine + 49, 1.6), 'antenne': gris(NOIR * 1.3, graine + 50),
        'anse': gris(unie * 0.72, graine + 51, 2.0), 'galva': gris(METAL * 0.72, graine + 52, 2.4),
        'miroir': gris(np.array((120, 136, 146)) / 255, graine + 53), 'vitre': peindre_vitre_blindee,
        'arme': gris(ACIER * 0.72, graine + 54, 2.4), 'boite-mun': gris(VERT_CE * 0.8, graine + 55, 2.2),
        'tube-galix': gris(VERT_CE * 0.62, graine + 56, 2.0), 'feu-rouge': peindre_glace(np.array((158, 26, 24)) / 255),
        'feu-orange': peindre_glace(np.array((214, 118, 24)) / 255), 'feu-blanc': peindre_glace(np.array((196, 202, 204)) / 255),
        'immat': peindre_immatriculation(numero),
    }

# Outils des modèles faits par le projet (E-01) : importé par a400m.py, pha-mistral.py, etc.
# Il ne se lance pas seul ; un modèle à la fois, d'où l'état du module (`vider` entre deux).
#
# Construction : tout est une grille de points (une « nappe »). Le niveau 1 reprend
# les mêmes nappes en sautant des lignes : même silhouette, mêmes coordonnées de
# texture. Une nappe a sa place dans l'atlas (son « plan », à l'échelle en mètres) ;
# deux pièces symétriques ou répétées partagent la leur.
#
# Peinture : chaque texel de l'atlas retrouve son point sur le modèle, et la couleur
# est calculée en ce point (tôles, trappes, vitres, marques, salissures), puis
# assombrie par l'occlusion ambiante cuite par Cycles.
#
# Sortie : modeles/vehicules/<nom>.p24v, ou un fichier de plusieurs modèles, format de
# glb.py ; mètres, +X avant, +Y gauche, +Z haut.
import bpy, os, struct, math, tempfile
from contextlib import contextmanager
import numpy as np

VERSION = 2
AVION, NAVIRE, CONSTRUCTION = 2, 4, 5
TERRESTRE = 0
CAISSE, ROTOR, TRAIN, ROUE, CHENILLE = 0, 3, 4, 5, 6
AUCUN = 255
LARGEUR, HAUTEUR = 4096, 2048
DENSITE_MAX = 200.0     # texels par mètre, au plus (fixée par `atlas`)
SOUDURE = 2000.0        # sommets soudés à 1 / SOUDURE mètre près (fixée par `atlas`)
MARGE = 6           # texels entre deux plans de l'atlas
QUALITE = 90
ANGLE_LISSAGE = math.radians(38)
SOMMETS_MAX = 65535
REPERE = [1.0, 0.0, 0.0]    # sens de X, x et z de l'origine (fixé par `modele`)

NOIR = np.array((26, 27, 29)) / 255
JOINT = np.array((70, 75, 80)) / 255
JAUNE = np.array((214, 164, 34)) / 255
VITRE = np.array((24, 31, 38)) / 255
BLEU_FR, BLANC_FR, ROUGE_FR = (np.array(c) / 255 for c in ((34, 56, 128), (226, 228, 226), (186, 36, 44)))
METAL = np.array((158, 160, 160)) / 255

# ---------------------------------------------------------------------------
# Nappes.


class Nappe:
    """Grille de points `P` (n, m, 3) en (s, y, z), coordonnées `uv` (n, m, 2) en
    mètres dans le plan `plan`, repère de peinture `q` (par défaut, `P`).
    `trous` (n - 1, m - 1) : mailles absentes de près, gardées au loin (peintes) ; `loin` :
    nappe du seul niveau 1 ; `lisse` : sans arête vive, quel que soit l'angle."""

    def __init__(self, P, uv, plan, sorte, sens, pas, q=None, premiere=True, piece=0, trous=None, loin=False,
                 lisse=False):
        self.P, self.uv, self.plan, self.sorte, self.sens, self.pas = P, uv, plan, sorte, sens, pas
        self.q = P if q is None else q
        self.premiere, self.piece, self.trous, self.loin, self.lisse = premiere, piece, trous, loin, lisse
        self.atelier = ATELIER
        self.organe = None      # `Roue` ou `Chenille` dont elle fait partie
        self.tour = False       # de révolution : son tour suit les colonnes de l'atlas


class Roue:
    """Roue d'axe Y qui roule au sol : son moyeu, son rayon, sa demi-largeur, son côté (+1 à gauche). `y` : pour les deux
    galets d'un essieu, qui tournent ensemble, le milieu de chacun ; leur moyeu est alors dans l'axe."""

    def __init__(self, centre, r, demi, cote=1, y=0.0):
        self.centre, self.r, self.demi, self.cote, self.y = np.asarray(centre, float), r, demi, cote, y
        self.roule = True

    def contient(self, P):
        """Tout ce qui tient dans son volume tourne avec elle : crampons, boulons, dents d'un barbotin."""
        d = P - self.centre
        travers = np.abs(np.abs(d[..., 1]) - self.y) if self.y else np.abs(d[..., 1])
        return bool((np.hypot(d[..., 0], d[..., 2]) <= max(self.r * 1.06, self.r + 0.06)).all() and (travers <= self.demi * 1.12).all())

    def deplacer(self, tour, o):
        """Portée ailleurs qu'au sol (roue de secours, engin sur un plateau), elle ne roule plus."""
        self.centre = self.centre @ tour + o
        self.roule &= bool(np.allclose(tour, np.eye(3))) and abs(o[2]) < 0.3 * self.r


class Chenille:
    """Courroie qui tourne : sa ligne (n, 3), fermée, de tour direct vu avec +X à droite, et la longueur d'un maillon."""

    def __init__(self, ligne, maillon):
        self.ligne, self.maillon, self.roule = np.asarray(ligne, float), maillon, True

    def deplacer(self, tour, o):
        self.ligne = self.ligne @ tour + o
        self.roule &= bool(np.allclose(tour, np.eye(3))) and abs(o[2]) < 0.1


NAPPES = []
ORGANES = []    # roues et chenilles du modèle
PLANS = {}      # nom -> [u0, v0, largeur, hauteur, densité]
SORTES = []     # numéro -> nom de la sorte de surface, pour la peinture
ATELIER = False # les nappes ajoutées ne sont pas dessinées (voir `atelier`)


def vider():
    """Oublie le modèle précédent."""
    NAPPES.clear()
    ORGANES.clear()
    PLANS.clear()
    SORTES.clear()


@contextmanager
def atelier():
    """Les nappes ajoutées ici ne sont pas dessinées : elles réservent leur plan et en donnent l'occlusion.
    Pour un objet répété en pile, cuit seul et à l'écart : sa première copie est souvent la plus enfouie."""
    global ATELIER
    ATELIER = True
    try:
        yield
    finally:
        ATELIER = False


def atlas(largeur, hauteur, densite=200.0, soudure=2000.0):
    """Taille de l'atlas des modèles à venir (texels, paire), sa densité au plus (texels par mètre) et la
    finesse de la soudure des sommets (par mètre) : un petit objet demande plus que les valeurs par défaut."""
    global LARGEUR, HAUTEUR, DENSITE_MAX, SOUDURE
    LARGEUR, HAUTEUR, DENSITE_MAX, SOUDURE = largeur, hauteur, densite, soudure


def nappe(P, uv, plan, sorte, sens, pas=(1, 1), q=None, piece=0, miroir=False, densite=1.0, trous=None, loin=False,
          lisse=False):
    """Ajoute une nappe. `sens` : vecteur sortant, ou centres (n, 3) dont la
    surface s'éloigne. `pas` : lignes et colonnes sautées au loin (0 : absente) ;
    `loin` : absente de près ; `lisse` : sans arête vive."""
    P, uv = np.asarray(P, float), np.asarray(uv, float)
    premiere = plan not in PLANS
    if premiere:
        lo, hi = uv.reshape(-1, 2).min(0), uv.reshape(-1, 2).max(0)
        PLANS[plan] = [lo[0], lo[1], hi[0] - lo[0], hi[1] - lo[1], densite]
    if sorte not in SORTES:
        SORTES.append(sorte)
    NAPPES.append(Nappe(P, uv, plan, SORTES.index(sorte), np.asarray(sens, float), pas, q, premiere, piece, trous,
                        loin, lisse))
    if miroir:
        m = np.array([1.0, -1.0, 1.0])
        NAPPES.append(Nappe(P * m, uv, plan, SORTES.index(sorte), np.asarray(sens, float) * m, pas, q, False, piece,
                            trous, loin, lisse))


def cumul(d):
    return np.concatenate([[0.0], np.cumsum(d)])


def peau(anneaux, plan, sorte, pas=(1, 1), **k):
    """Nappe tendue sur des anneaux fermés (n, m, 3), dépliée en longueur d'arc."""
    A = np.asarray(anneaux, float)
    c = A[:, :-1].mean(axis=1)
    u = cumul(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(axis=1))
    v = np.concatenate([np.zeros((len(A), 1)), np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2), axis=1)], axis=1)
    v -= v[:, -1:] / 2
    nappe(A, np.stack([np.repeat(u[:, None], A.shape[1], 1), v], axis=2), plan, sorte, c, pas, **k)


def pchip(x, y, t):
    """Interpolation cubique monotone (Fritsch-Carlson) : pas de dépassement."""
    x, y, t = np.asarray(x, float), np.asarray(y, float), np.asarray(t, float)
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros_like(y)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = np.clip(np.searchsorted(x, t) - 1, 0, len(h) - 1)
    r = np.clip((t - x[i]) / h[i], 0, 1)
    return ((1 + 2 * r) * (1 - r) ** 2 * y[i] + r * (1 - r) ** 2 * h[i] * m[i]
            + r * r * (3 - 2 * r) * y[i + 1] + r * r * (r - 1) * h[i] * m[i + 1])


def sp(x, e):
    """Puissance signée : superellipse."""
    return np.sign(x) * np.abs(x) ** (2.0 / e)


def anneau(s, y, dg, dd, zb, zh, e=2.2, n=24, zc=None):
    """Superellipse fermée dans le plan s : demi-largeurs vers +y et -y, bas, haut."""
    a = np.linspace(-math.pi / 2, 1.5 * math.pi, n + 1)
    c, si = sp(np.cos(a), e), sp(np.sin(a), e)
    zc = (zb + zh) / 2 if zc is None else zc
    return np.stack([np.full(n + 1, float(s)), y + np.where(c > 0, dg, dd) * c,
                     zc + np.where(si > 0, zh - zc, zc - zb) * si], axis=1)


def tube(a, b, ra, rb, plan, sorte, n=10, pas=(1, 2), **k):
    """Tronc de cône fermé de a à b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    r = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    p = np.cross(d, r); p /= np.linalg.norm(p)
    q = np.cross(d, p)
    t = np.linspace(0, 2 * math.pi, n + 1)
    cercle = np.cos(t)[:, None] * p + np.sin(t)[:, None] * q
    peau([a + 0 * cercle, a + ra * cercle, b + rb * cercle, b + 0 * cercle], plan, sorte, pas, **k)


def dalle(coins, ep, plan, sorte, pas=(1, 1), **k):
    """Plaque : quatre coins (tour du bord), épaisseur `ep` le long de la normale."""
    c = np.asarray(coins, float)
    n = np.cross(c[1] - c[0], c[3] - c[0]); n *= ep / np.linalg.norm(n) / 2
    m = c.mean(axis=0)
    tour = lambda p, f: np.concatenate([m + p + (c - m) * f, (m + p + (c - m) * f)[:1]])
    peau([tour(-n, 0), tour(-n, 1), tour(n, 1), tour(n, 0)], plan, sorte, pas, **k)


def inverser(n):
    """Les `n` dernières nappes se voient de l'intérieur."""
    for x in NAPPES[-n:]:
        x.interieur = True


# ---------------------------------------------------------------------------
# Atlas.


def ranger():
    """Place des plans : étagères, à la plus grande densité qui tient."""
    noms = sorted(PLANS, key=lambda n: -PLANS[n][3] * PLANS[n][4])

    def essai(d):
        places, etageres = {}, []     # étagère : [y, hauteur, x libre]
        bas = MARGE
        for n in noms:
            w = int(math.ceil(PLANS[n][2] * PLANS[n][4] * d)) + 1
            h = int(math.ceil(PLANS[n][3] * PLANS[n][4] * d)) + 1
            for e in etageres:
                if h <= e[1] and e[2] + w + MARGE <= LARGEUR:
                    places[n] = (e[2], e[0]); e[2] += w + MARGE
                    break
            else:
                if bas + h + MARGE > HAUTEUR or w + 2 * MARGE > LARGEUR:
                    return None
                etageres.append([bas, h, MARGE + w + MARGE])
                places[n] = (MARGE, bas); bas += h + MARGE
        return places

    a, b = 5.0, DENSITE_MAX
    for _ in range(24):
        m = (a + b) / 2
        a, b = (m, b) if essai(m) else (a, m)
    return essai(a), a


def en_texels(n, places, densite):
    """Coordonnées d'une nappe en texels, origine en haut à gauche."""
    p = PLANS[n.plan]
    return (n.uv - np.array(p[:2])) * densite * p[4] + np.array(places[n.plan]) + 0.5


def vers_modele(P):
    """Du repère de construction (REPERE) à celui du modèle : +X avant, +Y gauche, +Z haut."""
    sens, x0, z0 = REPERE
    return np.stack([x0 + sens * P[..., 0], P[..., 1], P[..., 2] + z0], axis=-1)


def triangles(n, saut):
    """Indices (i, j) des triangles d'une nappe, avec les lignes gardées, bien orientés."""
    ni, nj = n.P.shape[:2]
    garde = lambda m, k: np.unique(np.append(np.arange(0, m, k), m - 1))
    I, J = garde(ni, saut[0]), garde(nj, saut[1])
    X = vers_modele(n.P)
    a = np.arange(ni * nj).reshape(ni, nj)[np.ix_(I, J)]
    A, B, C, D = a[:-1, :-1].ravel(), a[1:, :-1].ravel(), a[1:, 1:].ravel(), a[:-1, 1:].ravel()
    T = np.concatenate([np.stack([A, B, C], 1), np.stack([A, C, D], 1)])
    F = X.reshape(-1, 3)
    N = np.cross(F[T[:, 1]] - F[T[:, 0]], F[T[:, 2]] - F[T[:, 0]])
    bon = np.linalg.norm(N, axis=1) > 1e-7
    if n.trous is not None and tuple(saut) == (1, 1):
        bon &= ~np.tile(np.asarray(n.trous, bool).ravel(), 2)
    T, N = T[bon], N[bon]
    s = n.sens
    if s.ndim == 1:
        dehors = np.array([REPERE[0] * s[0], s[1], s[2]])[None]
    else:
        c = vers_modele(s)
        dehors = F[T].mean(axis=1) - c[T // nj].mean(axis=1)
    signe = (N * dehors).sum()
    if (signe < 0) != getattr(n, 'interieur', False):
        T = T[:, ::-1]
    return F, T


def tracer(places, densite):
    """Pour chaque texel : point de peinture (3 f32) et sorte (255 : vide)."""
    Q = np.zeros((HAUTEUR, LARGEUR, 3), np.float32)
    S = np.full((HAUTEUR, LARGEUR), 255, np.uint8)
    for n in NAPPES:
        if not n.premiere:
            continue
        uv = en_texels(n, places, densite)
        ni, nj = n.P.shape[:2]
        q = np.asarray(n.q, float)
        # Par bandes : chaque maille, en deux triangles.
        for i in range(ni - 1):
            for j in range(nj - 1):
                c = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                for t in ((0, 1, 2), (0, 2, 3)):
                    a, b, d = (uv[c[k]] for k in t)
                    aire = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])
                    if abs(aire) < 1e-9:
                        continue
                    x0, x1 = int(min(a[0], b[0], d[0]) - 1), int(max(a[0], b[0], d[0]) + 2)
                    y0, y1 = int(min(a[1], b[1], d[1]) - 1), int(max(a[1], b[1], d[1]) + 2)
                    x0, y0 = max(x0, 0), max(y0, 0)
                    X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
                    l1 = ((X - a[0]) * (d[1] - a[1]) - (Y - a[1]) * (d[0] - a[0])) / aire
                    l2 = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / aire
                    l0 = 1 - l1 - l2
                    e = 0.02
                    m = (l0 >= -e) & (l1 >= -e) & (l2 >= -e)
                    if not m.any():
                        continue
                    v = l0[m][:, None] * q[c[t[0]]] + l1[m][:, None] * q[c[t[1]]] + l2[m][:, None] * q[c[t[2]]]
                    Q[y0:y1, x0:x1][m] = v
                    S[y0:y1, x0:x1][m] = n.sorte
    return Q, S


# ---------------------------------------------------------------------------
# Peinture.


def bruit(p, graine):
    """Bruit de valeurs 3D lissé, dans [-1, 1]."""
    p = np.asarray(p, np.float32)
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    r = 0.0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                h = ((i[:, 0] + a) * 73856093 ^ (i[:, 1] + b) * 19349663 ^ (i[:,
                    2] + c) * 83492791 ^ graine * 2654435761)
                h = (h ^ (h >> 13)) * 1274126177 & 0xffffffff
                h = ((h ^ (h >> 16)) & 0xffff) / 32767.5 - 1
                r = r + h * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:,
                    2] if c else 1 - f[:, 2])
    return r


def poly(x, y, P):
    """Distance signée à un polygone (négative dedans)."""
    P = np.asarray(P, float)
    d = np.full(x.shape, 1e9); s = np.ones(x.shape)
    for i in range(len(P)):
        a, b = P[i], P[i - 1]
        e = b - a
        wx, wy = x - a[0], y - a[1]
        t = np.clip((wx * e[0] + wy * e[1]) / (e @ e), 0, 1)
        d = np.minimum(d, np.hypot(wx - e[0] * t, wy - e[1] * t))
        c1, c2, c3 = y >= a[1], y < b[1], e[0] * wy > e[1] * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return d * s


def boite(x, y, x0, x1, y0, y1, r=0.0):
    """Distance signée à un rectangle arrondi."""
    a = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r
    b = np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
    return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r


class Toile:
    """Texels d'une sorte : couleurs `c`, mélangées par des distances signées."""

    def __init__(self, n, fond, flou):
        self.c = np.repeat(np.asarray(fond, np.float32)[None], n, 0)
        self.flou = flou

    def pose(self, d, couleur, force=1.0):
        """Remplit là où la distance est négative, bord adouci."""
        a = np.clip(0.5 - d / self.flou, 0, 1) * force
        self.c += (np.asarray(couleur, np.float32) - self.c) * a[:, None].astype(np.float32)

    def trait(self, d, couleur=JOINT, l=0.012, force=0.55, ou=None):
        """Trait de demi-largeur `l` sur la ligne d = 0."""
        a = np.clip(0.5 - (np.abs(d) - l) / self.flou, 0, 1) * force
        if ou is not None:
            a = a * ou
        self.c += (np.asarray(couleur, np.float32) - self.c) * a[:, None].astype(np.float32)

    def eclat(self, k):
        self.c *= np.asarray(1 + k, np.float32)[:, None]


def texte(chaine, hauteur, ppm=160, flou=0.005):
    """Masque d'un texte (police de Blender) : fonction (x, y) -> [0, 1], x depuis son début ; et sa largeur.
    `ppm` : points par mètre du masque ; `flou` : demi-texel de l'atlas (m)."""
    cu = bpy.data.curves.new('t', 'FONT')
    cu.body = chaine
    cu.offset = 0.012
    o = bpy.data.objects.new('t', cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    me.calc_loop_triangles()
    V = np.array([v.co[:2] for v in me.vertices])
    T = [t.vertices[:] for t in me.loop_triangles]
    V[:, 0] -= V[:, 0].min()
    e = hauteur / 0.7           # hauteur des capitales de la police : environ 0,7
    V *= e
    w, h = int(V[:, 0].max() * ppm) + 4, int((V[:, 1].max() - V[:, 1].min()) * ppm) + 4
    y0 = V[:, 1].min()
    M = np.zeros((h, w), np.float32)
    for t in T:
        a, b, c = (V[k] - (0, y0) for k in t)
        a, b, c = a * ppm + 1, b * ppm + 1, c * ppm + 1
        aire = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(aire) < 1e-9:
            continue
        X0, X1 = int(min(a[0], b[0], c[0])), int(max(a[0], b[0], c[0])) + 2
        Y0, Y1 = int(min(a[1], b[1], c[1])), int(max(a[1], b[1], c[1])) + 2
        X, Y = np.meshgrid(np.arange(X0, min(X1, w)), np.arange(Y0, min(Y1, h)))
        l1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / aire
        l2 = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / aire
        M[Y0:min(Y1, h), X0:min(X1, w)][(l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)] = 1
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)

    def lire(x, y):
        # Moyenne de 3 × 3 échantillons à l'échelle du texel de l'atlas.
        r = 0
        for dx in (-flou, 0, flou):
            for dy in (-flou, 0, flou):
                i, j = ((y + dy - y0) * ppm + 1).astype(int), ((x + dx) * ppm + 1).astype(int)
                ok = (i >= 0) & (i < h) & (j >= 0) & (j < w)
                r = r + np.where(ok, M[np.clip(i, 0, h - 1), np.clip(j, 0, w - 1)], 0)
        return r / 9
    return lire, w / ppm


def toles(t, a, b, pa, pb, graine, force=0.4, nuance=0.022):
    """Tôles : joints aux abscisses `pa` et `pb`, et nuance propre à chacune."""
    for v, p in ((a, pa), (b, pb)):
        for x in p:
            t.trait(v - x, force=force, l=0.006)
    i, j = np.searchsorted(pa, a), np.searchsorted(pb, b)
    h = np.sin(i * 127.1 + j * 311.7 + graine * 17.3) * 43758.5453
    t.eclat((h - np.floor(h) - 0.5) * 2 * nuance)


def patine(t, q, graine, sens=(0.25, 1.6, 1.6), force=1.0):
    """Vieillissement : grandes taches, coulures étirées, grain fin."""
    k = 0.035 * bruit(q * 0.45, graine) + 0.03 * bruit(q * np.array(sens), graine + 1)
    k += 0.022 * bruit(q * np.array(sens) * 4.0, graine + 2) + 0.018 * bruit(q * 9.0, graine + 3)
    t.eclat(k * force)


def peindre_uni(couleur, graine, force=1.0, texture=1.0):
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        patine(t, q, graine, (0.7, 3, 3), force)
        t.eclat(0.03 * texture * bruit(q * 22.0, graine + 9))
        return t.c
    return f


# ---------------------------------------------------------------------------
# Maillages et écriture.


def maillage(nom, nappes, saut, places, densite, origine=(0, 0, 0)):
    """Objet Blender de ces nappes ; `saut` : None (près) ou vrai (loin)."""
    V, T, U, doux = [], [], [], []
    n0 = 0
    for n in nappes:
        s = n.pas if saut else (1, 1)
        if not s[0] or (n.loin and not saut):
            continue
        F, t = triangles(n, s)
        V.append(F - np.asarray(origine)); T.append(t + n0)
        U.append(en_texels(n, places, densite).reshape(-1, 2) / np.array([LARGEUR, HAUTEUR]))
        doux.append(np.full(len(t), n.lisse))
        n0 += len(F)
    V, T, U = np.concatenate(V), np.concatenate(T), np.concatenate(U)
    # Sommets soudés par position : normales continues d'une nappe à l'autre.
    soudes = np.round(V * SOUDURE).astype(np.int64)
    _, premier, inverse = np.unique(soudes, axis=0, return_index=True, return_inverse=True)
    inverse = inverse.reshape(-1)
    W = inverse[T]
    bon = (W[:, 0] != W[:, 1]) & (W[:, 1] != W[:, 2]) & (W[:, 0] != W[:, 2])
    W, T, doux = W[bon], T[bon], np.concatenate(doux)[bon]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(V[premier].tolist(), [], W.tolist())
    if len(me.polygons) != len(W):
        raise RuntimeError('faces perdues')
    uv = me.uv_layers.new(name='UV')
    c = U[T.ravel()].copy()
    c[:, 1] = 1 - c[:, 1]
    uv.data.foreach_set('uv', c.astype(np.float32).ravel())
    me.update()
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth_by_angle(angle=ANGLE_LISSAGE)
    if doux.any():
        vives = me.attributes.get('sharp_edge')
        aretes = np.empty(len(me.loops), np.int32); me.loops.foreach_get('edge_index', aretes)
        if vives:
            s = np.empty(len(me.edges), bool); vives.data.foreach_get('value', s)
            dures = np.zeros(len(s), bool)
            dures[aretes.reshape(-1, 3)[~doux].ravel()] = True      # bordent aussi une nappe à arêtes vives
            vives.data.foreach_set('value', s & dures)
            me.update()
    return o


def occlusion(places, densite, distance, sol=False, solidaires=(0,)):
    """Occlusion ambiante de l'atlas, cuite par Cycles à demi-définition ; `sol` : le modèle est
    posé par terre, qui l'ombre aussi ; `solidaires` : ses pièces qui s'ombrent entre elles."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 48
    sc.cycles.seed = 0
    if sc.world is None:
        sc.world = bpy.data.worlds.new('m')
    sc.world.light_settings.distance = distance
    img = bpy.data.images.new('ao', LARGEUR // 2, HAUTEUR // 2, float_buffer=True)
    img.generated_color = (1, 1, 1, 1)
    mat = bpy.data.materials.new('ao')
    mat.use_nodes = True
    n = mat.node_tree.nodes.new('ShaderNodeTexImage')
    n.image = img
    mat.node_tree.nodes.active = n
    if sol:
        bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.004))
    # Un groupe à la fois : l'hélice, qui tourne, n'ombre pas la nacelle.
    for corps in (True, False):
        choix = [x for x in NAPPES if (x.piece in solidaires) == corps and not x.loin]
        if not choix:
            continue
        cible = maillage('cible', [x for x in choix if x.premiere], None, places, densite)
        cible.data.materials.append(mat)
        reste = [x for x in choix if not x.premiere and (corps or x.piece == 1)]
        autres = maillage('reste', reste, None, places, densite) if reste else None
        bpy.ops.object.select_all(action='DESELECT')
        cible.select_set(True)
        bpy.context.view_layer.objects.active = cible
        bpy.ops.object.bake(type='AO', margin=4, use_clear=False)
        bpy.data.objects.remove(cible)
        if autres:
            bpy.data.objects.remove(autres)
    px = np.empty(LARGEUR * HAUTEUR, np.float32)
    img.pixels.foreach_get(px)
    a = px.reshape(HAUTEUR // 2, LARGEUR // 2, 4)[::-1, :, 0]
    # Agrandi par interpolation linéaire.
    y = np.clip((np.arange(HAUTEUR) + 0.5) / 2 - 0.5, 0, HAUTEUR // 2 - 1)
    x = np.clip((np.arange(LARGEUR) + 0.5) / 2 - 0.5, 0, LARGEUR // 2 - 1)
    i, j = y.astype(int), x.astype(int)
    i1, j1 = np.minimum(i + 1, HAUTEUR // 2 - 1), np.minimum(j + 1, LARGEUR // 2 - 1)
    fy, fx = (y - i)[:, None], (x - j)[None]
    h = a[i][:, j] * (1 - fx) + a[i][:, j1] * fx
    b = a[i1][:, j] * (1 - fx) + a[i1][:, j1] * fx
    return h * (1 - fy) + b * fy


def etaler(C, plein, n):
    """Couleurs étendues de `n` texels hors des plans, pour les mipmaps."""
    for _ in range(n):
        for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            v = np.roll(plein, d, ax) & ~plein
            C[v] = np.roll(C, d, ax)[v]
            plein = plein | v
    return C


def en_jpeg(C):
    img = bpy.data.images.new('atlas', LARGEUR, HAUTEUR)
    px = np.ones((HAUTEUR, LARGEUR, 4), np.float32)
    px[..., :3] = np.clip(C[::-1], 0, 1)
    img.pixels.foreach_set(px.ravel())
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'a.jpg')
        img.file_format = 'JPEG'
        img.save(filepath=f, quality=QUALITE)
        return open(f, 'rb').read()


def niveau(o):
    """Le sous-maillage d'un niveau ; sommets soudés par (position, normale, UV)."""
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    tl = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('loops', tl)
    nl = len(me.loops)
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co)
    nr = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', nr)
    uv = np.empty(nl * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv)
    P, N, UV = co.reshape(-1, 3)[vi], nr.reshape(-1, 3), uv.reshape(-1, 2).copy()
    UV[:, 1] = 1 - UV[:, 1]
    cle = np.concatenate([np.round(P * 1e4), np.round(N * 1e3), np.round(UV * 1e5)], axis=1)
    _, premier, inverse = np.unique(cle[tl], axis=0, return_index=True, return_inverse=True)
    rep = tl[premier]
    if len(rep) > SOMMETS_MAX:
        raise RuntimeError(f'{len(rep)} sommets')
    normales = N[rep] / np.maximum(np.linalg.norm(N[rep], axis=1, keepdims=True), 1e-6)
    return (struct.pack('<BBI', 1, 0, len(rep)) + P[rep].astype('<f4').tobytes() + normales.astype('<f4').tobytes()
            + UV[rep].astype('<f4').tobytes() + struct.pack('<I', len(inverse.reshape(-1)))
            + inverse.reshape(-1).astype('<u2').tobytes()), n


def rouler(genre):
    """Roues et chenilles d'un véhicule, avec leurs nappes, chacune rattachée à l'organe où elle tient tout entière."""
    vus = [r for r in ORGANES if r.roule] if genre == TERRESTRE and REPERE[0] > 0 else []
    roues = [r for r in vus if isinstance(r, Roue)]
    for x in NAPPES:
        if x.organe is None:
            x.organe = next((r for r in roues if not x.atelier and r.contient(x.P)), None)
        elif x.organe not in vus:
            x.organe = None
    return [(r, L) for r in vus if (L := [x for x in NAPPES if x.organe is r and not x.atelier])]


def meme_forme(a, b):
    """L'organe `b` = (organe, nappes) est-il la même roue que `a`, au besoin retournée d'un demi-tour autour de Z ?"""
    (ra, A), (rb, B) = a, b
    if isinstance(ra, Chenille) or isinstance(rb, Chenille) or ra.r != rb.r or len(A) != len(B):
        return False
    tour = np.array([ra.cote * rb.cote, ra.cote * rb.cote, 1.0])
    return all(x.plan == y.plan and x.P.shape == y.P.shape and np.abs((x.P - ra.centre) * tour + rb.centre - y.P).max() < 2e-3
               for x, y in zip(A, B))


def moyenner(ao, roues, places, densite):
    """L'ombre d'une roue tourne avec elle : la même sur tout son tour, qui suit les colonnes de l'atlas."""
    for plan in {x.plan for _, L in roues for x in L if x.tour}:
        (x, y), (_, _, l, h, d) = places[plan], PLANS[plan]
        z = np.s_[y:y + int(math.ceil(h * d * densite)) + 1, x:x + int(math.ceil(l * d * densite)) + 1]
        ao[z] = ao[z].mean(axis=0)


def assembler(nom, genre, repere, peintres, rotors=(), ombre=2.5, sol=False, mobiles=()):
    """Range, peint, cuit et rend les nappes : le modèle, dans le format de glb.py.

    `repere` : (sens de X, x et z de l'origine) ; `peintres` : sorte -> fonction (points, flou) ->
    couleurs ; `rotors` : pivots, dans le repère de construction, des pièces 1 et suivantes ;
    `ombre` : portée de l'occlusion ambiante (m) ; `sol` : posé par terre ; `mobiles` : (rôle, axe, pièce
    parente, pivot) des pièces qui suivent les rotors : tourelle, canon, train, rotor d'hélicoptère. Une jambe de train se replie
    d'un quart de tour, vers l'arrière (axe Y) ou vers l'axe de l'avion (axe X), puis disparaît.

    De près, chaque roue et chaque chenille d'un véhicule (`ORGANES`) est une pièce de plus ; au loin, elles restent
    fondues dans la leur."""
    REPERE[:] = repere
    organes = rouler(genre)
    places, densite = ranger()
    print('ATLAS', len(PLANS), 'plans,', round(densite, 1), 'texels par mètre')
    Q, S = tracer(places, densite)
    C = np.zeros((HAUTEUR, LARGEUR, 3), np.float32)
    flou = 1.3 / densite
    for k, sorte in enumerate(SORTES):
        m = S == k
        if m.any():
            C[m] = peintres[sorte](Q[m].astype(np.float64), flou)
    # Tourelle, canon et train ombrent la caisse, et elle eux ; un rotor, non.
    solidaires = [0, *(1 + len(rotors) + k for k, m in enumerate(mobiles) if m[0] != ROTOR)]
    ao = np.clip(occlusion(places, densite, ombre, sol, solidaires), 0, 1)
    moyenner(ao, [x for x in organes if isinstance(x[0], Roue)], places, densite)
    C *= (0.42 + 0.58 * ao ** 1.15)[..., None]
    jpeg = en_jpeg(etaler(C, S != 255, MARGE))
    pieces = [(CAISSE, 2, AUCUN, (0.0, 0.0, 0.0))]
    pieces += [(ROTOR, 0, 0, vers_modele(np.array(p, float))) for p in rotors]
    pieces += [(role, axe, parent, vers_modele(np.array(p, float))) for role, axe, parent, p in mobiles]
    corps = bytearray(struct.pack('<B', len(pieces) + len(organes)))
    totaux = [0, 0]
    tous = []
    for k, (role, axe, parent, pivot) in enumerate(pieces):
        corps += struct.pack('<BBB3f', role, axe, parent, *pivot)
        for loin in (0, 1):
            dessinees = [x for x in NAPPES if x.piece == k and not x.atelier and (loin or x.organe is None)]
            o = maillage(f'p{k}-{loin}', dessinees, loin, places, densite)
            b, n = niveau(o)
            corps += b
            totaux[loin] += n
            if not loin:
                tous.append(np.array([v.co for v in o.data.vertices]))
    faites = []
    for k, (r, L) in enumerate(organes, len(pieces)):
        roue = isinstance(r, Roue)
        pivot = vers_modele(r.centre if roue else np.zeros(3))
        corps += struct.pack('<BBB3f', ROUE if roue else CHENILLE, 1, L[0].piece, *(pivot if roue else (0.0, 0.0, 0.0)))
        forme = next(((i, a) for i, a in faites if meme_forme(a, (r, L))), None)
        if roue:
            retournee = forme is not None and forme[1][0].cote != r.cote
            corps += struct.pack('<fBB', r.r, retournee, AUCUN if forme is None else forme[0])
        else:
            ligne = vers_modele(r.ligne)[:, [0, 2]]
            corps += struct.pack('<fH', r.maillon, len(ligne)) + ligne.astype('<f4').tobytes()
        if forme is None:
            o = maillage(f'p{k}-0', L, 0, places, densite, pivot if roue else (0, 0, 0))
            b, n = niveau(o)
            corps += b
            totaux[0] += n
            tous.append(np.array([v.co for v in o.data.vertices]) + (pivot if roue else 0.0))
            faites.append((k, (r, L)))
        else:
            corps += struct.pack('<B', 0)
        corps += struct.pack('<B', 0)
    P = np.concatenate(tous)
    print('MODELE', nom, 'pièces', len(pieces), 'roues et chenilles', len(organes), 'de', len(faites), 'formes,', 'triangles', totaux, 'min', P.min(0).round(2), 'max', P.max(0).round(2))
    return (struct.pack('<B', len(nom)) + nom.encode() + struct.pack('<BB', genre, 1) + bytes((255, 255, 255))
            + struct.pack('<I', len(jpeg)) + jpeg + bytes(corps))


def ecrire_modeles(chemin, sortie, modeles):
    """Écrit des modèles assemblés dans le fichier `chemin` du dossier `sortie`."""
    contenu = b'P24V' + struct.pack('<2I', VERSION, len(modeles)) + b''.join(modeles)
    f = os.path.join(sortie, chemin)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, 'wb') as g:
        g.write(contenu)
    print(chemin, len(contenu), 'octets')


def modele(nom, genre, repere, peintres, sortie, rotors=(), ombre=2.5, sol=False, mobiles=()):
    """Un modèle dans son fichier, `<sortie>/vehicules/<nom>.p24v` (paramètres : `assembler`)."""
    ecrire_modeles(f'vehicules/{nom}.p24v', sortie, [assembler(nom, genre, repere, peintres, rotors, ombre,
                                                                    sol, mobiles)])

# Outils des personnages faits par le projet (E-01) : importé par armes.py, tenues.py et personnages.py.
#
# Un personnage est une liste de pièces (sommets, triangles, poids des os, couleur) posées sur un squelette au
# repos, bras en croix. Le squelette a ses propres longueurs ; il reprend les rotations des animations CC0 de
# Quaternius, os par os. Les bras d'un homme armé sont replacés par cinématique inverse : les mains tiennent
# l'arme, l'arme suit la poitrine.
#
# Couleur par sommet, assombrie par l'occlusion ambiante ; format .vat de personnages.py.
# Mètres, +X avant, +Y gauche, +Z haut.
import bpy, math, mathutils, os, struct
import numpy as np
from mathutils.bvhtree import BVHTree

# Os : (parent, articulation au repos, os de Quaternius dont il prend la rotation). Côté gauche ; le droit est en miroir.
_CENTRE = {
    'bassin': (None, (-0.005, 0, 0.95), 'Hips'), 'ventre': ('bassin', (-0.005, 0, 1.05), 'Abdomen'),
    'torse': ('ventre', (-0.01, 0, 1.18), 'Torso'), 'poitrine': ('torse', (-0.01, 0, 1.32), 'Chest'),
    'cou': ('poitrine', (-0.015, 0, 1.50), 'Neck'), 'tete': ('cou', (0.0, 0, 1.575), 'Head')}
_COTE = {
    'clavicule': ('poitrine', (0.0, 0.03, 1.44), 'Shoulder'), 'bras': ('clavicule', (-0.01, 0.182, 1.435), 'UpperArm'),
    'avantbras': ('bras', (-0.01, 0.462, 1.435), 'LowerArm'), 'main': ('avantbras', (-0.01, 0.722, 1.435), 'Wrist'),
    'cuisse': ('bassin', (0.0, 0.096, 0.925), 'UpperLeg'), 'tibia': ('cuisse', (0.006, 0.100, 0.50), 'LowerLeg'),
    'pied': ('tibia', (-0.012, 0.100, 0.085), 'Foot')}
OS = [(n, p, np.array(j, float), q) for n, (p, j, q) in _CENTRE.items()]
for _s, _c in ((1, 'g'), (-1, 'd')):
    OS += [(n + _c, p + _c if p in _COTE else p, np.array(j, float) * (1, _s, 1), q + ('.L' if _s > 0 else '.R'))
           for n, (p, j, q) in _COTE.items()]
RANG = {n: i for i, (n, *_) in enumerate(OS)}
JOINT = {n: j for n, _, j, _ in OS}
# Os sans parent, placés par la tenue : ce que tiennent les mains, ce qui pend, et l'outil d'un geste, caché le reste du
# temps (réduit à un point dans la poitrine).
LIBRES = ('arme', 'outil', 'travail', 'masse', 'piquet', 'jumelles', 'bande')
OUTILS = LIBRES[2:]         # ce qui ne sert qu'à un geste, caché le reste du temps
RANG.update({n: len(OS) + i for i, n in enumerate(LIBRES)})
NB = len(OS) + len(LIBRES)
HANCHE_Q = 0.964            # hauteur de la hanche du squelette de Quaternius
PRISE = np.array((0.0, 0.100, -0.030))      # axe de ce que tient la main fermée, depuis le poignet (main gauche)
AXES = np.array(((0, -1, 0), (1, 0, 0), (0, 0, 1)), float).T        # repère de l'import -> celui du jeu


def lin(h):
    """Couleur linéaire d'un hexadécimal sRGB."""
    return np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)])


def unite(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def rot(axe, deg):
    return np.array(mathutils.Matrix.Rotation(math.radians(deg), 3, axe))


def marche(x, a, b):
    """0 avant a, 1 après b, lisse entre les deux."""
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------------------
# Bruit et motifs.


def bruit(P, taille, graine=0):
    """Bruit de valeur lissé, entre 0 et 1, au point P ; `taille` en mètres."""
    q = np.asarray(P, float) / taille + 31.7 + graine * 7.31
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    s = 0.0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                h = ((i[..., 0] + a) * 73856093 ^ (i[..., 1] + b) * 19349663 ^ (i[..., 2] + c) * 83492791 ^ graine * 2654435) & 0x7fffffff
                h = (h * 1103515245 + 12345) & 0x7fffffff
                v = (h >> 8 & 0xffff) / 65535
                s = s + v * abs(1 - a - f[..., 0]) * abs(1 - b - f[..., 1]) * abs(1 - c - f[..., 2])
    return s


def camouflage(couleurs, taille=0.13, graine=0, usure=0.10):
    """Taches de couleurs : [(couleur, part), ...], la première est le fond."""
    fond, *taches = [(lin(c), p) for c, p in couleurs]

    def f(P, N):
        c = np.tile(fond[0], (len(P), 1))
        for k, (t, part) in enumerate(taches):
            b = 0.7 * bruit(P * (1, 1, 1.5), taille, graine + 11 * k + 3) + 0.3 * bruit(P, taille * 0.45, graine + 17 * k + 5)
            seuil = 0.5 + 0.30 * (0.5 - part) / 0.5
            c = np.where((b > seuil)[:, None], t, c)
        return c * (1 - usure + 2 * usure * bruit(P, 0.05, graine + 90))[:, None]
    return f


def uni(h, usure=0.10, graine=0):
    c = lin(h)
    return lambda P, N: c * (1 - usure + 2 * usure * bruit(P, 0.04, graine))[:, None]


# ---------------------------------------------------------------------------
# Pièces.


class Piece:
    def __init__(self, P, F, couleur, poids, angle=60):
        self.P, self.F, self.couleur, self.angle = np.asarray(P, float), np.asarray(F, int), couleur, angle
        self.poids = poids if callable(poids) else lambda P: rigide(poids, len(P))
        self.W = self.poids(self.P)


def rigide(os_, n):
    """Poids d'une pièce rigide : un os, ou {os: part}."""
    W = np.zeros((n, NB))
    for k, v in ({os_: 1.0} if isinstance(os_, str) else os_).items():
        W[:, RANG[k]] = v
    return W


class Corps:
    """Liste de pièces ; `gauche` et `droite` ajoutent une pièce et son miroir."""

    def __init__(self):
        self.pieces = []

    def ajouter(self, P, F, couleur, poids, angle=60):
        self.pieces.append(Piece(P, F, couleur, poids, angle))

    def paire(self, f, *a, **k):
        """Appelle f(corps, *a, **k) pour la gauche, puis ajoute le miroir de ce qu'elle a posé."""
        n = len(self.pieces)
        f(self, *a, **k)
        for p in self.pieces[n:]:
            self.pieces.append(Piece(p.P * (1, -1, 1), p.F[:, ::-1], p.couleur, miroir(p.poids), p.angle))

    def alleger(self, cible, part_min=0.0):
        """Réduit le personnage à `cible` triangles : chaque pièce à proportion, les plus petites (part de la surface
        totale sous `part_min`) retirées."""
        aire = [np.linalg.norm(np.cross(p.P[p.F[:, 1]] - p.P[p.F[:, 0]], p.P[p.F[:, 2]] - p.P[p.F[:, 0]]), axis=1).sum() for p in self.pieces]
        garde = [(p, a) for p, a in zip(self.pieces, aire) if a > part_min * sum(aire)]
        # Une grande pièce lisse garde plus que sa part, une petite pièce dense moins : moyenne du compte et de l'aire.
        n, s = sum(len(p.F) for p, _ in garde), sum(a for _, a in garde)
        self.pieces = [reduire(p, max(4, cible * (0.5 * len(p.F) / n + 0.5 * a / s))) for p, a in garde]


def miroir(poids):
    """Poids du côté droit d'après ceux du côté gauche."""
    def f(P):
        W = poids(P * (1, -1, 1)).copy()
        for nom in _COTE:
            g, d = RANG[nom + 'g'], RANG[nom + 'd']
            W[:, [g, d]] = W[:, [d, g]]
        return W
    return f


def reduire(p, cible):
    """Pièce réduite à environ `cible` triangles."""
    if len(p.F) <= cible:
        return p
    me = bpy.data.meshes.new('r')
    me.from_pydata(p.P.tolist(), [], p.F.tolist())
    ob = bpy.data.objects.new('r', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new('s', 'WELD').merge_threshold = 1e-5
    ob.modifiers.new('d', 'DECIMATE').ratio = cible / len(p.F)
    ob.modifiers.new('t', 'TRIANGULATE')
    m = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    P, F = np.array([v.co for v in m.vertices]), np.array([list(q.vertices) for q in m.polygons])
    bpy.data.objects.remove(ob)
    return Piece(P, F, p.couleur, p.poids, max(p.angle, 75))


def orienter(P, F):
    """Triangles tournés vers l'extérieur (volume positif autour du centre)."""
    a, b, c = (P[F[:, k]] - P.mean(0) for k in range(3))
    return F if np.einsum('ij,ij->', a, np.cross(b, c)) >= 0 else F[:, ::-1]


def tube(A, bouts=(True, True)):
    """Surface des anneaux A (k, n, 3), fermée autour ; `bouts` : fermer le premier, le dernier."""
    A = np.asarray(A, float)
    k, n = A.shape[:2]
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing='ij')
    a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j
    F = [np.stack((a, b, c), -1).reshape(-1, 3), np.stack((a, c, d), -1).reshape(-1, 3)]
    P = A.reshape(-1, 3)
    for bout, r, sens in ((bouts[0], 0, -1), (bouts[1], k - 1, 1)):
        if bout:
            P = np.vstack((P, A[r].mean(0)))
            j = np.arange(n)
            t = np.stack((np.full(n, len(P) - 1), r * n + j, r * n + (j + 1) % n), -1)
            F.append(t[:, ::sens])
    F = np.vstack(F)
    return P, orienter(P, F)


def anneaux(axe, centres, rayons, n, e=2.0, depart=0.0):
    """Anneaux (superellipses d'exposant e) normaux à `axe` ('x', 'y' ou 'z'), un par centre ; rayons (a, b) selon
    les deux autres axes : (x, y) pour z, (x, z) pour y, (y, z) pour x."""
    t = np.arange(n) * 2 * np.pi / n + depart
    A = np.zeros((len(centres), n, 3))
    u, v = {'x': (1, 2), 'y': (0, 2), 'z': (0, 1)}[axe]
    for k, (c, r) in enumerate(zip(centres, rayons)):
        ek = r[2] if len(r) > 2 else e
        A[k] = c
        A[k, :, u] += r[0] * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / ek)
        A[k, :, v] += r[1] * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / ek)
    return A


def fil(points, rayon, n=6, bouts=(True, True)):
    """Tube de section ronde le long de points ; rayon constant ou par point."""
    Q = np.asarray(points, float)
    r = np.broadcast_to(rayon, len(Q))
    d = unite(np.gradient(Q, axis=0))
    ref = np.array((0, 0, 1.0)) if abs(d[:, 2]).mean() < 0.8 else np.array((1.0, 0, 0))
    u = unite(np.cross(d, ref))
    v = np.cross(d, u)
    t = np.arange(n) * 2 * np.pi / n
    A = Q[:, None] + r[:, None, None] * (np.cos(t)[None, :, None] * u[:, None] + np.sin(t)[None, :, None] * v[:, None])
    return tube(A, bouts)


def pave(c, dim, R=None, ch=0.0, pointe=1.0):
    """Pavé de centre c et de côtés dim, tourné par R ; `ch` : chanfrein ; `pointe` : taille du dessus sur le dessous."""
    d = np.asarray(dim, float) / 2
    R = np.eye(3) if R is None else R
    S = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
    if ch <= 0:
        P = S * d
        F = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
    else:
        P = np.concatenate([S * d - S * np.where(np.arange(3) == k, 0, ch) for k in range(3)])      # 3 points par coin
        P, F = enveloppe(P)
    if pointe != 1.0:
        k = 1 + (pointe - 1) * (P[:, 2:3] / d[2] + 1) / 2
        P = P * np.concatenate((k, k, np.ones_like(k)), 1)
    return P @ R.T + np.asarray(c, float), orienter(P, F)


def enveloppe(P):
    """Enveloppe convexe de points."""
    import bmesh
    bm = bmesh.new()
    for p in P:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.index_update()
    Q = np.array([v.co for v in bm.verts])
    F = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    return Q, F


def bande(points, normale, largeur, ep=0.006):
    """Sangle plate le long de points : section rectangulaire, à plat contre `normale` (une, ou une par point)."""
    Q = np.asarray(points, float)
    N = unite(np.broadcast_to(np.asarray(normale, float), Q.shape))
    d = unite(np.gradient(Q, axis=0))
    u = unite(np.cross(d, N)) * largeur / 2
    N = N * ep
    return tube(np.stack((Q - u, Q + u, Q + u + N, Q - u + N), 1))


# ---------------------------------------------------------------------------
# Poids.


def melange(n, *parts):
    W = np.zeros((n, NB))
    for os_, w in parts:
        W[:, RANG[os_]] += w
    return W / W.sum(1, keepdims=True)


def poids_tronc(P):
    """Bassin, ventre, torse, poitrine, cou et tête, d'après la hauteur."""
    z = P[:, 2]
    b = [marche(z, *i) for i in ((0.97, 1.09), (1.09, 1.22), (1.22, 1.36), (1.47, 1.53), (1.55, 1.61))]
    noms = ['bassin', 'ventre', 'torse', 'poitrine', 'cou', 'tete']
    hauts = [np.ones(len(z))] + b
    return melange(len(z), *[(n, hauts[k] * (1 - hauts[k + 1] if k < 5 else 1)) for k, n in enumerate(noms)])


def poids_bras(P):
    """Du buste à la main, côté gauche."""
    y = P[:, 1]
    e, c, m = marche(y, 0.125, 0.225), marche(y, 0.415, 0.51), marche(y, 0.695, 0.735)
    tronc = poids_tronc(P)
    bras = melange(len(y), ('brasg', (1 - c) + 1e-9), ('avantbrasg', c * (1 - m)), ('maing', c * m))
    return tronc * (1 - e)[:, None] + bras * e[:, None]


def poids_jambe(P):
    """De la hanche au pied, côté gauche."""
    z = P[:, 2]
    h, g, c = marche(-z, -0.98, -0.84), marche(-z, -0.56, -0.44), marche(-z, -0.13, -0.07)
    return melange(len(z), ('bassin', 1 - h), ('cuisseg', h * (1 - g)), ('tibiag', h * g * (1 - c)), ('piedg', h * g * c))


# ---------------------------------------------------------------------------
# Animations de Quaternius : rotations de chaque os et déplacement du bassin.


def charger_squelette(chemin):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=chemin)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    for b in arm.pose.bones:
        b['depart'] = [list(v) for v in b.matrix_basis]
    return arm


def relever(arm, nom, n, boucle=True):
    """n images de l'animation `nom` : rotations (n, os, 3, 3), déplacements du bassin (n, 3) et des deux chevilles
    (n, 2, 3) depuis le repos, images par seconde."""
    a = next(a for a in bpy.data.actions if a.name.split('|')[-1].split('_CharacterArmature')[0] == nom)
    ad = arm.animation_data or arm.animation_data_create()
    for t in ad.nla_tracks:
        t.mute = True
    for b in arm.pose.bones:                # un os sans clé garde la pose du fichier, pas celle de l'animation d'avant
        b.matrix_basis = mathutils.Matrix([list(v) for v in b['depart']])
    ad.action = a
    if len(getattr(ad, 'action_suitable_slots', ())):
        ad.action_slot = ad.action_suitable_slots[0]
    sc = bpy.context.scene
    f0, f1 = a.frame_range
    W = arm.matrix_world
    repos = {q: (W @ arm.data.bones[q].matrix_local) for _, _, _, q in OS}
    R, T, C = np.zeros((n, len(OS), 3, 3)), np.zeros((n, 3)), np.zeros((n, 2, 3))
    e = JOINT['cuisseg'][2] / HANCHE_Q
    for k in range(n):
        x = f0 + (f1 - f0) * k / (n if boucle else n - 1)
        sc.frame_set(int(x), subframe=x - int(x))
        bpy.context.view_layer.update()
        for i, (_, _, _, q) in enumerate(OS):
            m = W @ arm.pose.bones[q].matrix
            d = np.array((m.to_3x3().normalized() @ repos[q].to_3x3().normalized().inverted()))
            R[k, i] = AXES.T @ d @ AXES
        d = (W @ arm.pose.bones['Hips'].matrix).to_translation() - repos['Hips'].to_translation()
        T[k] = AXES.T @ np.array(d) * e
        for i, q in enumerate(('Foot.L', 'Foot.R')):
            C[k, i] = AXES.T @ np.array((W @ arm.pose.bones[q].matrix).to_translation() - repos[q].to_translation()) * e
    return R, T, C, n / ((f1 - f0) / sc.render.fps)


def enchainer(R, T):
    """Position de chaque articulation (os, 3) d'une image, d'après les rotations R (os, 3, 3)."""
    Q = np.zeros((len(OS), 3))
    for i, (_, p, j, _) in enumerate(OS):
        Q[i] = j + T if p is None else Q[RANG[p]] + R[RANG[p]] @ (j - JOINT[p])
    return Q


def repere(d, m):
    """Repère direct dont le premier axe est d, le deuxième m rendu normal à d."""
    d = unite(d)
    m = unite(m - d * np.dot(d, m))
    return np.stack((d, m, np.cross(d, m)), 1)


def plier(R, Q, cote, poignet, Rmain, coude):
    """Cinématique inverse d'un bras : la main à `poignet`, tournée de Rmain, le coude du côté de `coude`."""
    s = 1 if cote == 'g' else -1
    ib, ia, im = (RANG[n + cote] for n in ('bras', 'avantbras', 'main'))
    S, a = Q[ib], np.linalg.norm(JOINT['avantbras' + cote] - JOINT['bras' + cote])
    b = np.linalg.norm(JOINT['main' + cote] - JOINT['avantbras' + cote])
    v = poignet - S
    L = min(np.linalg.norm(v), a + b - 0.004)
    d = unite(v)
    x = (a * a - b * b + L * L) / (2 * L)
    h = math.sqrt(max(a * a - x * x, 0))
    m = unite(coude - d * np.dot(d, coude))
    E, T = S + d * x + m * h, S + d * L
    repos = repere(np.array((0, s, 0.0)), np.array((-1.0, 0, 0)))
    R[ib], R[ia], R[im] = repere(E - S, m) @ repos.T, repere(T - E, m) @ repos.T, Rmain
    Q[ia], Q[im] = E, T
    return np.linalg.norm(v) - L


def appuyer(R, Q, cote, d):
    """Jambe pliée pour que la plante du pied suive celle de l'animation, déplacée de `d` depuis le repos."""
    ic, it, ip = (RANG[n + cote] for n in ('cuisse', 'tibia', 'pied'))
    talon = JOINT['pied' + cote] * (1, 1, 0) + d            # l'os Foot de Quaternius est au sol
    but = talon + R[ip] @ (JOINT['pied' + cote] * (0, 0, 1))
    a = np.linalg.norm(JOINT['tibia' + cote] - JOINT['cuisse' + cote])
    b = np.linalg.norm(JOINT['pied' + cote] - JOINT['tibia' + cote])
    v = but - Q[ic]
    L = min(np.linalg.norm(v), a + b - 0.002)
    u = unite(v)
    x = (a * a - b * b + L * L) / (2 * L)
    genou = R[it] @ np.array((1.0, 0, 0)) + R[ic] @ np.array((1.0, 0, 0))
    m = unite(genou - u * np.dot(u, genou))
    G, P = Q[ic] + u * x + m * math.sqrt(max(a * a - x * x, 0)), Q[ic] + u * L
    av = np.array((1.0, 0, 0))
    for i, j, k, d0 in ((ic, 'cuisse', G - Q[ic], 'tibia'), (it, 'tibia', P - G, 'pied')):
        R[i] = repere(k, m) @ repere(JOINT[d0 + cote] - JOINT[j + cote], av).T
    Q[it], Q[ip] = G, P


def rot_main(cote, doigts, pouce):
    """Rotation de la main fermée : doigts (avant de se plier) et pouce dans les directions données."""
    s = 1 if cote == 'g' else -1
    return repere(np.asarray(doigts, float), np.asarray(pouce, float)) @ repere(np.array((0, s, 0.0)), np.array((1.0, 0, 0))).T


class Mouvement:
    """Une animation d'un personnage : source, nombre d'images, boucle ; `avant` corrige les rotations d'une image,
    `tenue` place l'arme et les bras une fois les articulations posées ; `bassin` : le déplacement du bassin, à la place
    de celui de la source. Un geste du projet n'a pas de source (`None`) : sa `pose` tourne les os depuis le repos à
    l'instant t (de 0 à 1) et rend le déplacement du bassin ; `ips` : ses images par seconde."""

    def __init__(self, source, n, boucle=True, tenue=None, avant=None, appuis=True, bassin=None, pose=None, ips=None):
        self.source, self.n, self.boucle, self.tenue, self.avant, self.appuis = source, n, boucle, tenue, avant, appuis
        self.bassin, self.pose, self.ips = bassin, pose, ips
        self.prises = None          # de l'arme que tient un tir


def images(arm, mouvements):
    """Matrices (images, os, 3, 4) de tous les mouvements, et la table des animations. Un nombre à la place d'un mouvement :
    les images de l'animation de ce rang, sans les écrire deux fois."""
    M, table = [], []
    for mv in mouvements:
        if isinstance(mv, int):
            table.append(mv)
            continue
        if mv.pose:
            R, T, C = np.tile(np.eye(3), (mv.n, len(OS), 1, 1)), np.zeros((mv.n, 3)), np.zeros((mv.n, 2, 3))
            ips = mv.ips
        else:
            R, T, C, ips = relever(arm, mv.source, mv.n, mv.boucle)
        table.append((len(M), mv.n, ips))
        for k in range(mv.n):
            t = k / mv.n if mv.boucle else k / (mv.n - 1)
            Rk = np.concatenate((R[k], np.tile(np.eye(3), (len(LIBRES), 1, 1))))
            if mv.pose:
                T[k] = mv.pose(Rk, t)
            if mv.avant:
                mv.avant(Rk)
            depart = T[k] if mv.bassin is None else np.array(mv.bassin)
            Q = np.concatenate((enchainer(Rk, depart), np.zeros((len(LIBRES), 3))))
            for n in OUTILS:
                Rk[RANG[n]], Q[RANG[n]] = 0, Q[RANG['poitrine']]
            if mv.appuis:
                for i, s in enumerate('gd'):
                    appuyer(Rk, Q, s, C[k, i])
            if mv.tenue:
                mv.tenue(Rk, Q, t)
            J = np.stack([JOINT.get(n, np.zeros(3)) for n in list(RANG)])
            M.append(np.concatenate((Rk, (Q - np.einsum('oij,oj->oi', Rk, J))[..., None]), -1))
    return np.stack(M), [table[t] if isinstance(t, int) else t for t in table]


# ---------------------------------------------------------------------------
# Assemblage et écriture.


def normales(P, F, angle):
    """Normale de chaque coin (f, 3, 3) : moyenne des faces voisines à moins de `angle` degrés."""
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    fu = unite(fn)
    N = np.zeros((len(F), 3, 3))
    autour = [[] for _ in range(len(P))]
    for f, t in enumerate(F):
        for v in t:
            autour[v].append(f)
    c = math.cos(math.radians(angle))
    for f, t in enumerate(F):
        for k, v in enumerate(t):
            g = autour[v]
            N[f, k] = fn[[h for h in g if fu[h] @ fu[f] >= c - 1e-9]].sum(0)
    return unite(N)


def occlusion(P, N, arbre, rayons=40, portee=0.35, force=0.75):
    """Part de ciel vue de chaque point, de 1 - force à 1."""
    i = np.arange(rayons) + 0.5
    phi, z = i * 2.399963, 1 - 2 * i / rayons
    D = np.stack((np.cos(phi) * np.sqrt(1 - z * z), np.sin(phi) * np.sqrt(1 - z * z), z), 1)
    o = np.zeros(len(P))
    for k, (p, n) in enumerate(zip(P, N)):
        d = unite(D + n * 1.02)
        t = n @ d.T
        s = sum(w for v, w in zip(d, t) if arbre.ray_cast(mathutils.Vector(p + n * 0.004), mathutils.Vector(v), portee)[0])
        o[k] = s / t.sum()
    return 1 - force * o


def octaedre(n):
    n = n / np.maximum(np.abs(n).sum(-1, keepdims=True), 1e-9)
    x, y, z = np.moveaxis(n, -1, 0)
    bas = z < 0
    x, y = np.where(bas, (1 - np.abs(y)) * np.where(x >= 0, 1, -1), x), np.where(bas, (1 - np.abs(x)) * np.where(y >= 0, 1, -1), y)
    return np.floor((x * .5 + .5) * 4095 + .5) * 4096 + np.floor((y * .5 + .5) * 4095 + .5)


def ecrire(corps, chemin, M, table, sol=(), assis=()):
    """Soude, ombre, anime et écrit le personnage. `sol` : rangs des animations dont les pieds touchent le sol ; `assis` :
    de celles dont l'origine est le siège, laissées à leur hauteur."""
    P, N, C, W, F = [], [], [], [], []
    base = 0
    soude = [np.round(p.P, 5) for p in corps.pieces]
    tout_P = np.vstack(soude)
    tout_F = np.vstack([p.F + d for p, d in zip(corps.pieces, np.cumsum([0] + [len(p.P) for p in corps.pieces[:-1]]))])
    groupe = lambda W: int(W[:, len(OS):].sum(0) @ np.arange(1, len(LIBRES) + 1) > 0) * (1 + int(np.argmax(W[0, len(OS):])))
    g = np.concatenate([np.full(len(p.F), groupe(p.W)) for p in corps.pieces])
    arbres = {k: BVHTree.FromPolygons(tout_P.tolist(), tout_F[g == k].tolist()) for k in np.unique(g)}
    for p, q in zip(corps.pieces, soude):
        aire = np.linalg.norm(np.cross(q[p.F[:, 1]] - q[p.F[:, 0]], q[p.F[:, 2]] - q[p.F[:, 0]]), axis=1)
        f = p.F[aire > 1e-8]
        n = normales(q, f, p.angle)
        cle = np.concatenate((q[f].reshape(-1, 3), np.round(n.reshape(-1, 3), 2), f.reshape(-1, 1)), 1)
        _, prem, inv = np.unique(cle, axis=0, return_index=True, return_inverse=True)
        v = f.reshape(-1)[prem]
        pv, nv = q[v], n.reshape(-1, 3)[prem]
        c = np.clip(p.couleur(pv, nv), 0, 1)
        a = arbres[groupe(p.W)]
        P.append(pv); N.append(nv); W.append(p.W[v]); C.append(c * occlusion(pv, nv, a)[:, None])
        F.append(inv.reshape(-1, 3) + base)
        base += len(prem)
    P, N, C, W, F = (np.concatenate(x) for x in (P, N, C, W, F))
    assert len(P) <= 8192, f'{len(P)} sommets'          # borne du client (foule.rs, MAX_SOMMETS)
    B = np.einsum('vo,moij->mvij', W, M)
    X = np.einsum('mvij,vj->mvi', B[..., :3], P) + B[..., 3]
    Y = unite(np.einsum('mvij,vj->mvi', B[..., :3], N))
    porte = ~W[:, [RANG[n] for n in OUTILS]].any(1)         # l'outil d'un geste peut entrer dans le sol
    deja = set()
    for r, (d, n, _) in enumerate(table):
        if r in assis or d in deja:
            continue
        deja.add(d)
        bas = X[d:d + n, porte, 2].min(1)
        X[d:d + n, :, 2] -= (bas if r in sol else np.minimum(bas, 0) * 0.5)[:, None]       # l'équipement s'écrase un peu
    I = np.concatenate((X, octaedre(Y)[..., None]), -1).astype('<f4')
    with open(chemin, 'wb') as o:
        o.write(b'P24V' + struct.pack('<4I', len(P), F.size, len(M), len(table)))
        for t in table:
            o.write(struct.pack('<IIf', *t))
        o.write(np.concatenate((C, np.ones((len(C), 1))), 1).astype('<f4').tobytes() + F.astype('<u4').tobytes() + I.tobytes())
    print('VAT', os.path.basename(chemin), 'sommets', len(P), 'triangles', len(F), 'images', len(M), 'octets', os.path.getsize(chemin),
          'boîte', X[0].min(0).round(2), X[0].max(0).round(2))

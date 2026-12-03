# Arbres générés par le projet (B-04, E-01) : prototype.
#
# Les arbres sont modélisés par ce script, sans modèle tiers ni IA : un
# squelette de branches tiré d'une graine fixe (même arbre à chaque exécution),
# des branches en tubes lisses, un feuillage en cartes à transparence découpée
# dont les normales sont celles d'une enveloppe arrondie (la houppe s'éclaire
# comme un volume, pas comme des cartes), et des textures peintes par le script
# (écorce, grappes de feuilles, aiguilles, palmes). Versions brûlées : le même
# squelette, sans feuillage ni rameaux fins, écorce calcinée.
#
# blender -b --factory-startup -P blender/arbres_generes.py -- <sortie> [rendu]
import bpy, bmesh, sys, os, math, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SORTIE = ARGS[0] if ARGS else '/tmp/arbres'
RENDU = len(ARGS) > 1 and ARGS[1] == 'rendu'
COMPARER = ARGS[2] if len(ARGS) > 2 else None
os.makedirs(SORTIE, exist_ok=True)

TEX = 512  # côté d'une texture peinte


# ------------------------------------------------------------------ peinture

def lin(c):
    """sRGB (0-255) -> linéaire (0-1)."""
    c = np.asarray(c, dtype=np.float32) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def bruit_periodique(rng, n, frequences, amplitude=1.0):
    """Bruit 1D périodique sur n pixels : somme de sinus de fréquences entières."""
    x = np.arange(n) / n
    s = np.zeros(n, dtype=np.float32)
    for f in frequences:
        s += rng.uniform(0.3, 1.0) / f * np.sin(2 * math.pi * (f * x + rng.random()))
    return amplitude * s / max(1e-6, np.abs(s).max())


def ecorce(rng, fond, sombre, clair, style):
    """Écorce peinte, raccordable en x (tour du tronc) et en y (le long)."""
    n = TEX
    img = np.zeros((n, n, 4), dtype=np.float32)
    fond, sombre, clair = lin(fond), lin(sombre), lin(clair)
    y = np.arange(n)[:, None] / n
    x = np.arange(n)[None, :] / n
    if style == 'bouleau':
        # Blanc, lenticelles noires horizontales.
        t = np.zeros((n, n), dtype=np.float32)
        for _ in range(40):
            cy, cx, w, h = rng.random(), rng.random(), rng.uniform(0.05, 0.25), rng.uniform(0.006, 0.02)
            dy = np.minimum(np.abs(y - cy), 1 - np.abs(y - cy))
            dx = np.minimum(np.abs(x - cx), 1 - np.abs(x - cx))
            t = np.maximum(t, ((dx / w) ** 2 + (dy / h) ** 2 < 1).astype(np.float32))
        v = 0.5 + 0.5 * bruit_periodique(rng, n, [3, 7, 13])[None, :] * 0.3
        c = fond * (0.85 + 0.15 * v[..., None]) * (1 - t[..., None]) + sombre * t[..., None]
    elif style == 'anneaux':
        # Palmier : anneaux horizontaux.
        a = 0.5 + 0.5 * np.sin(2 * math.pi * 24 * y + 0.4 * np.sin(2 * math.pi * 2 * x))
        a = a ** 3
        v = bruit_periodique(rng, n, [5, 11, 23])[None, :] * 0.15
        c = fond + (sombre - fond) * a[..., None] + (clair - fond) * np.clip(v[..., None], 0, 1)
    else:
        # Sillons verticaux (chêne : profonds ; pin : plaques).
        f = [4, 6, 9, 14, 22] if style == 'sillons' else [3, 5, 8]
        sillon = bruit_periodique(rng, n, f)[None, :]
        ondule = bruit_periodique(rng, n, [2, 3, 5])[:, None] * 0.04
        sillon = np.roll(sillon, 0, axis=1) + ondule
        prof = np.clip(np.abs(np.sin(math.pi * (sillon * 2.5 + x * (8 if style == 'sillons' else 5)))), 0, 1)
        plaques = 0.5 + 0.5 * np.sin(2 * math.pi * (12 if style == 'plaques' else 30) * y + 6 * sillon)
        m = prof ** (3 if style == 'sillons' else 1.5)
        if style == 'plaques':
            m = np.maximum(m, (plaques > 0.92).astype(np.float32))
        lum = np.clip(0.5 + 0.5 * bruit_periodique(rng, n, [7, 17, 31])[None, :] * 0.6, 0, 1)
        c = fond * (1 - m[..., None]) + sombre * m[..., None]
        c = c + (clair - fond) * (lum[..., None] - 0.5) * (1 - m[..., None])
    img[..., :3] = np.clip(c, 0, 1)
    img[..., 3] = 1
    return img


def disque_feuilles(rng, couleurs, n_feuilles, forme):
    """Grappe de feuilles peinte : feuilles en ellipses, lumière d'en haut à
    gauche, ombre en bas ; alpha tout ou rien."""
    n = TEX
    img = np.zeros((n, n, 4), dtype=np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    cols = [lin(c) for c in couleurs]
    feuilles = []
    for _ in range(n_feuilles):
        a = rng.random() * 2 * math.pi
        # Bord irrégulier : rayon modulé par l'angle (lobes).
        bord = 0.40 + 0.06 * math.sin(3 * a + 1.3) + 0.04 * math.sin(5 * a + 0.4)
        r = math.sqrt(rng.random()) * bord
        feuilles.append((0.5 + r * math.cos(a), 0.5 + r * math.sin(a)))
    feuilles.sort(key=lambda p: -p[1])  # du bas vers le haut : le haut recouvre
    for cx, cy in feuilles:
        if forme == 'aiguilles':
            L, l = rng.uniform(0.10, 0.16), 0.006
        else:
            L, l = rng.uniform(0.045, 0.07), rng.uniform(0.022, 0.032)
        ang = rng.random() * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        dx, dy = xx - cx, yy - cy
        u, v = dx * ca + dy * sa, -dx * sa + dy * ca
        m = (u / L) ** 2 + (v / l) ** 2 < 1
        if not m.any():
            continue
        # Lumière : haut-gauche clair, bas sombre ; teinte tirée au hasard.
        hauteur = 1 - cy  # 1 en haut
        k = min(len(cols) - 1, max(0, int((hauteur * 0.7 + rng.random() * 0.5) * len(cols))))
        c = cols[k] * rng.uniform(0.9, 1.1)
        # Nervure : un peu plus claire au centre.
        nerv = np.clip(1 - np.abs(v / l), 0, 1) ** 4 * 0.15
        img[m, :3] = np.clip(c[None, :] * (1 + nerv[m][:, None]), 0, 1)
        img[m, 3] = 1
    return img


def palme(rng, couleurs):
    """Palme pennée peinte : nervure centrale le long de y, folioles obliques."""
    n = TEX
    img = np.zeros((n, n, 4), dtype=np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    cols = [lin(c) for c in couleurs]
    rachis = np.abs(xx - 0.5) < 0.008
    img[rachis, :3] = cols[0]
    img[rachis, 3] = 1
    for i in range(46):
        t = 0.03 + i / 46 * 0.94
        for cote in (-1, 1):
            L = 0.46 * math.sin(math.pi * min(1, t * 1.05)) ** 0.6 * rng.uniform(0.85, 1.0)
            ang = math.radians(rng.uniform(35, 50))
            x1, y1 = 0.5 + cote * L * math.sin(ang), t + L * math.cos(ang) * 0.5
            # Segment de (0.5, t) à (x1, y1), épaisseur décroissante.
            vx, vy = x1 - 0.5, y1 - t
            ln2 = vx * vx + vy * vy
            s = np.clip(((xx - 0.5) * vx + (yy - t) * vy) / ln2, 0, 1)
            d = np.hypot(xx - 0.5 - s * vx, yy - t - s * vy)
            m = d < 0.012 * (1 - s) + 0.002
            c = cols[min(len(cols) - 1, 1 + (i + (cote > 0)) % (len(cols) - 1))] * rng.uniform(0.9, 1.05)
            img[m, :3] = np.clip(c, 0, 1)
            img[m, 3] = 1
    return img


def image(nom, px):
    if nom in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nom])
    im = bpy.data.images.new(nom, TEX, TEX, alpha=True, float_buffer=True)
    im.colorspace_settings.name = 'Linear Rec.709'
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def materiau(nom, img, decoupe):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = 0.9
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    tex.interpolation = 'Closest' if decoupe else 'Linear'
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    if decoupe:
        seuil = nt.nodes.new('ShaderNodeMath')
        seuil.operation = 'GREATER_THAN'
        seuil.inputs[1].default_value = 0.5
        nt.links.new(tex.outputs['Alpha'], seuil.inputs[0])
        nt.links.new(seuil.outputs['Value'], bsdf.inputs['Alpha'])
        m.surface_render_method = 'DITHERED'
        # Feuillage : un peu de lumière traverse.
        if 'Subsurface Weight' in bsdf.inputs:
            pass
    return m


# --------------------------------------------------------------- squelette

class Branche:
    def __init__(self, points, rayons, niveau):
        self.points, self.rayons, self.niveau = points, rayons, niveau


def pousser(rng, depart, direction, longueur, rayon, niveau, p, out):
    """Une branche : pas successifs avec courbure aléatoire et gravitropisme,
    puis des branches filles le long d'elle (récursif)."""
    n = max(3, int(longueur / p['pas'][niveau]))
    pts, rs = [depart.copy()], [rayon]
    d = direction.normalized()
    for i in range(1, n + 1):
        t = i / n
        perturbe = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * p['courbure'][niveau]
        d = (d + perturbe + Vector((0, 0, p['gravite'][niveau]))).normalized()
        pts.append(pts[-1] + d * (longueur / n))
        rs.append(rayon * (1 - t * p['effile'][niveau]))
    b = Branche(pts, rs, niveau)
    out.append(b)
    if niveau + 1 >= len(p['enfants']):
        return
    k = p['enfants'][niveau]
    debut, fin = p['zone'][niveau]
    phase = rng.random() * 2 * math.pi
    for j in range(k):
        t = debut + (fin - debut) * (j + rng.random() * 0.8) / k
        i = min(n - 1, int(t * n))
        base = pts[i].lerp(pts[i + 1], t * n - i)
        axe = (pts[i + 1] - pts[i]).normalized()
        # Phyllotaxie : angle d'or autour de l'axe, inclinaison de l'essence.
        rot = phase + j * 2.39996 + rng.gauss(0, 0.3)
        perp = axe.orthogonal().normalized()
        perp.rotate(Quaternion(axe, rot))
        incl = math.radians(p['angle'][niveau] + rng.gauss(0, 8))
        dfille = (axe * math.cos(incl) + perp * math.sin(incl)).normalized()
        # Longueur : profil de la houppe selon la position sur le parent.
        lf = longueur * p['rapport'][niveau] * p['profil'](t) * rng.uniform(0.8, 1.15)
        rf = rs[i] * p['rayon_fille'][niveau]
        if lf > 0.15:
            pousser(rng, base, dfille, lf, rf, niveau + 1, p, out)


# ------------------------------------------------------------------- maillage

def tubes(branches, cotes_par_niveau, rayon_min):
    """Tubes lisses (normales par sommet), UV : u autour, v le long, à l'échelle
    du rayon du tronc pour que l'écorce ne s'étire pas."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UV')
    for b in branches:
        k = cotes_par_niveau[min(b.niveau, len(cotes_par_niveau) - 1)]
        anneaux = []
        v_acc = 0.0
        prev_n = None
        for i, (pt, r) in enumerate(zip(b.points, b.rayons)):
            r = max(r, rayon_min)
            if i < len(b.points) - 1:
                axe = (b.points[i + 1] - pt).normalized()
            else:
                axe = (pt - b.points[i - 1]).normalized()
            n0 = prev_n if prev_n is not None else axe.orthogonal().normalized()
            n0 = (n0 - axe * n0.dot(axe)).normalized()
            prev_n = n0
            b0 = axe.cross(n0)
            anneau = [bm.verts.new(pt + (n0 * math.cos(2 * math.pi * j / k) + b0 * math.sin(2 * math.pi * j / k)) * r) for j in range(k)]
            if i:
                v_acc += (pt - b.points[i - 1]).length / (2 * math.pi * max(b.rayons[0], 0.05))
            anneaux.append((anneau, v_acc))
        for (a0, v0), (a1, v1) in zip(anneaux, anneaux[1:]):
            for j in range(k):
                j1 = (j + 1) % k
                f = bm.faces.new((a0[j], a0[j1], a1[j1], a1[j]))
                f.smooth = True
                for l, (uu, vv) in zip(f.loops, ((j / k, v0), ((j + 1) / k, v0), ((j + 1) / k, v1), (j / k, v1))):
                    l[uvl].uv = (uu * 0.5, vv)  # moitié gauche de l'atlas : écorce
        # Bout fermé.
        dernier = anneaux[-1][0]
        c = bm.verts.new(b.points[-1] + (b.points[-1] - b.points[-2]).normalized() * b.rayons[-1])
        for j in range(k):
            f = bm.faces.new((dernier[j], dernier[(j + 1) % k], c))
            f.smooth = True
    return bm


def cartes(rng, branches, p, centre, demi):
    """Cartes de feuillage au bout des rameaux : quads orientés au hasard,
    normales = direction depuis le centre de la houppe (aplatie)."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UV')
    normales = []
    bouts = [b for b in branches if b.niveau >= p['niveau_feuilles']]
    for b in bouts:
        for i in range(1, len(b.points)):
          for _ in range(p.get('cartes_par_point', 1)):
            if rng.random() > p['densite']:
                continue
            pos = b.points[i] + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * p['ecart_cartes']
            s = p['taille_cartes'] * rng.uniform(0.75, 1.25)
            q = Quaternion(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized(), rng.random() * math.pi)
            ex, ey = q @ Vector((s, 0, 0)), q @ Vector((0, s, 0))
            vs = [bm.verts.new(pos + a * ex + bb * ey) for a, bb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = bm.faces.new(vs)
            f.smooth = True
            for l, uv in zip(f.loops, ((0.5, 0), (1, 0), (1, 1), (0.5, 1))):
                l[uvl].uv = uv  # moitié droite de l'atlas : feuillage
            d = pos - centre
            n = Vector((d.x / demi.x, d.y / demi.y, d.z / demi.z))
            n = (n.normalized() * 0.8 + Vector((0, 0, 0.35))).normalized()
            normales.extend([n] * 4)
    return bm, normales


def palmes(rng, sommet, n, longueur):
    """Couronne de palmes : bandes arquées, texture de palme (moitié droite)."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UV')
    for j in range(n):
        az = j * 2.39996 + rng.gauss(0, 0.2)
        elev = math.radians(rng.uniform(-35, 45))
        L = longueur * rng.uniform(0.8, 1.1)
        dirh = Vector((math.cos(az), math.sin(az), 0))
        lat = Vector((-math.sin(az), math.cos(az), 0))
        segs = 8
        prev = None
        for i in range(segs + 1):
            t = i / segs
            # Arc : monte puis retombe sous son poids.
            ang = elev - t * t * math.radians(80)
            pt = sommet + dirh * (L * t * math.cos(ang * 0.5)) + Vector((0, 0, L * t * math.sin(ang) * 0.6))
            w = L * 0.2 * (math.sin(math.pi * min(1, t * 1.1 + 0.05)) ** 0.5 + 0.1)
            # Folioles pendantes : la bande est pliée en V.
            gauche = bm.verts.new(pt - lat * w + Vector((0, 0, -w * 0.4)))
            milieu = bm.verts.new(pt)
            droite = bm.verts.new(pt + lat * w + Vector((0, 0, -w * 0.4)))
            cur = (gauche, milieu, droite, t)
            if prev:
                for a, b2, u0, u1 in ((0, 1, 0.5, 0.75), (1, 2, 0.75, 1.0)):
                    f = bm.faces.new((prev[a], prev[b2], cur[b2], cur[a]))
                    f.smooth = True
                    for l, uv in zip(f.loops, ((u0, prev[3]), (u1, prev[3]), (u1, t), (u0, t))):
                        l[uvl].uv = uv
            prev = cur
    return bm


def objet(nom, bm, mat, normales=None):
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    if normales:
        me.normals_split_custom_set([n for n in normales])
    o = bpy.data.objects.new(nom, me)
    bpy.context.collection.objects.link(o)
    return o


# ----------------------------------------------------------------- essences

def profil_ovale(t):
    return 0.35 + 0.65 * math.sin(math.pi * min(1.0, 0.15 + t))


def profil_cone(t):
    return max(0.08, 1.0 - t) ** 0.9


def profil_parasol(t):
    return 1.0 - 0.45 * t


ESSENCES = {
    'chene': dict(
        hauteur=16, tronc=0.45, graine=11,
        ecorce=((96, 86, 74), (48, 40, 34), (140, 130, 115), 'sillons'),
        feuilles=((44, 66, 30), (62, 92, 38), (86, 118, 48), (120, 146, 62)), forme='feuilles', n_feuilles=260,
        pas=[1.2, 0.8, 0.5, 0.3], courbure=[0.06, 0.18, 0.25, 0.3], gravite=[0.0, 0.05, 0.02, 0.0],
        effile=[0.75, 0.85, 0.9, 0.9], enfants=[9, 6, 5], zone=[(0.3, 0.95), (0.15, 1.0), (0.2, 1.0)],
        angle=[62, 50, 45], rapport=[0.62, 0.55, 0.5], rayon_fille=[0.55, 0.5, 0.5], profil=profil_ovale,
        niveau_feuilles=2, densite=1.0, ecart_cartes=0.35, taille_cartes=1.15, cartes_par_point=2,
        cotes=[10, 7, 5, 4], longueur_tronc=1.0,
    ),
    'pin': dict(
        hauteur=20, tronc=0.35, graine=7,
        ecorce=((128, 72, 50), (62, 38, 30), (170, 110, 80), 'plaques'),
        feuilles=((30, 52, 30), (44, 72, 40), (66, 94, 52)), forme='aiguilles', n_feuilles=320,
        pas=[1.5, 0.7, 0.4, 0.3], courbure=[0.02, 0.15, 0.25, 0.3], gravite=[0.0, 0.18, 0.1, 0.0],
        effile=[0.8, 0.85, 0.9, 0.9], enfants=[7, 6, 5], zone=[(0.7, 0.97), (0.25, 1.0), (0.3, 1.0)],
        angle=[78, 55, 40], rapport=[0.55, 0.6, 0.5], rayon_fille=[0.5, 0.5, 0.5], profil=profil_parasol,
        niveau_feuilles=2, densite=1.0, ecart_cartes=0.3, taille_cartes=1.0, cartes_par_point=2,
        cotes=[9, 6, 5, 4],
        longueur_tronc=1.0,
    ),
}


def arbre(nom, e, brule=False):
    rng = random.Random(e['graine'])
    p = dict(e)
    branches = []
    pousser(rng, Vector((0, 0, 0)), Vector((0, 0, 1)), e['hauteur'] * e['longueur_tronc'], e['tronc'], 0, p, branches)
    if brule:
        # Rameaux fins tombés, bouts cassés.
        branches = [b for b in branches if b.niveau < 3]
        for b in branches:
            if b.niveau >= 1:
                n = max(2, int(len(b.points) * random.Random(len(b.points)).uniform(0.55, 0.9)))
                b.points, b.rayons = b.points[:n], b.rayons[:n]
    rng_t = random.Random(e['graine'] + 1)
    fond, sombre, clair, style = e['ecorce']
    if brule:
        fond, sombre, clair = (38, 34, 32), (12, 11, 11), (70, 64, 58)
    gauche = ecorce(rng_t, fond, sombre, clair, style)
    droite = np.zeros_like(gauche) if brule else disque_feuilles(rng_t, e['feuilles'], e['n_feuilles'], e['forme'])
    # Atlas : écorce à gauche, feuillage à droite (une demi-largeur chacun).
    atlas = np.concatenate([gauche[:, ::2], droite[:, ::2]], axis=1)
    img = image(nom + '_atlas', atlas)
    m_ec = materiau(nom + '_ecorce', img, False)
    o = objet(nom, tubes(branches, e['cotes'], 0.015), m_ec)
    if not brule:
        pts = [pt for b in branches if b.niveau >= p['niveau_feuilles'] for pt in b.points]
        lo = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
        hi = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
        centre, demi = (lo + hi) / 2, (hi - lo) / 2 + Vector((0.5, 0.5, 0.5))
        bm, normales = cartes(rng, branches, p, centre, demi)
        m_f = materiau(nom + '_feuillage', img, True)
        f = objet(nom + '_feuillage', bm, m_f, normales)
        f.parent = o
    return o


def cocotier(nom, brule=False):
    rng = random.Random(23)
    h = 15
    pts, rs = [Vector((0, 0, 0))], [0.22]
    d = Vector((0.25, 0, 1)).normalized()
    for i in range(1, 15):
        d = (d + Vector((-0.012, 0.004, 0.02))).normalized()
        pts.append(pts[-1] + d * (h / 14))
        rs.append(0.22 - 0.06 * i / 14)
    b = Branche(pts, rs, 0)
    fond, sombre, clair = ((120, 108, 92), (70, 62, 52), (150, 140, 120)) if not brule else ((38, 34, 32), (12, 11, 11), (70, 64, 58))
    gauche = ecorce(rng, fond, sombre, clair, 'anneaux')
    droite = np.zeros_like(gauche) if brule else palme(rng, ((86, 96, 40), (70, 104, 40), (92, 128, 52), (120, 146, 64)))
    img = image(nom + '_atlas', np.concatenate([gauche[:, ::2], droite[:, ::2]], axis=1))
    o = objet(nom, tubes([b], [10], 0.02), materiau(nom + '_ecorce', img, False))
    if not brule:
        f = objet(nom + '_palmes', palmes(rng, pts[-1], 18, 5.0), materiau(nom + '_palmes', img, True))
        f.parent = o
    return o


# ------------------------------------------------------------------- rendu

def rendu(objets, comparaison, fichier):
    sc = bpy.context.scene
    try:
        sc.render.engine = 'BLENDER_EEVEE'
    except TypeError:
        pass
    sc.render.resolution_x, sc.render.resolution_y = 2000, 900
    sc.render.film_transparent = False
    w = bpy.data.worlds.new('ciel')
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (0.55, 0.62, 0.7, 1)
    bg.inputs['Strength'].default_value = 0.6
    sc.world = w
    # Sol.
    bpy.ops.mesh.primitive_plane_add(size=200)
    sol = bpy.context.object
    ms = bpy.data.materials.new('sol')
    ms.use_nodes = True
    next(n for n in ms.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (0.12, 0.16, 0.06, 1)
    sol.data.materials.append(ms)
    soleil = bpy.data.lights.new('soleil', 'SUN')
    soleil.energy = 4.0
    ls = bpy.data.objects.new('soleil', soleil)
    ls.rotation_euler = (math.radians(50), 0, math.radians(-40))
    sc.collection.objects.link(ls)
    tous = list(objets) + ([comparaison] if comparaison else [])
    for k, o in enumerate(tous):
        o.location.x = (k - (len(tous) - 1) / 2) * 16
    cam = bpy.data.cameras.new('cam')
    cam.type = 'ORTHO'
    cam.ortho_scale = 16 * len(tous) + 4
    co = bpy.data.objects.new('cam', cam)
    co.location = (0, -60, 38)
    co.rotation_euler = (math.radians(62), 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co
    co.location.z += 0
    sc.render.filepath = fichier
    bpy.ops.render.render(write_still=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
objs = [
    arbre('chene', ESSENCES['chene']),
    arbre('chene_brule', ESSENCES['chene'], brule=True),
    arbre('pin', ESSENCES['pin']),
    cocotier('cocotier'),
]
for o in objs:
    nb = sum(len(c.data.polygons) for c in [o] + list(o.children))
    print('arbre', o.name, 'faces', nb)
comp = None
if COMPARER:
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=COMPARER)
    imp = [o for o in bpy.context.selected_objects if o.type == 'MESH']
    for o in imp:
        m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m
    for o in list(bpy.context.selected_objects):
        if o.type != 'MESH':
            bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in imp:
        o.select_set(True)
    bpy.context.view_layer.objects.active = imp[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    comp = bpy.context.view_layer.objects.active
    zmin = min(v.co.z for v in comp.data.vertices)
    k = 15 / (max(v.co.z for v in comp.data.vertices) - zmin)
    for v in comp.data.vertices:
        v.co = Vector((v.co.x * k, v.co.y * k, (v.co.z - zmin) * k))
    for poly in comp.data.polygons:
        poly.use_smooth = False
if RENDU:
    rendu(objs, comp, os.path.join(SORTIE, 'apercu.png'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SORTIE, 'arbres.blend'))

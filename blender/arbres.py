# Arbres (B-04, E-01) -> modeles/arbres.p24a et modeles/arbres.p24t, lus par le client.
#
# Les arbres sont modélisés par ce script, sans modèle tiers ni IA (CC-BY-SA-4.0,
# comme tout asset fait par le projet) : un squelette de branches tiré d'une
# graine fixe (le même arbre à chaque exécution), des branches en tubes lisses,
# un feuillage en cartes à transparence découpée dont les normales sont celles
# d'une enveloppe arrondie (la houppe s'éclaire comme un volume), des textures
# peintes par le script (écorces, grappes de feuilles, aiguilles, palmes).
# Chaque essence a sa version brûlée : le même squelette, sans feuillage ni
# rameaux fins, bouts cassés, écorce calcinée. Une essence à feuilles caduques
# a aussi deux couches d'hiver, que le client montre à la place des feuilles
# tombées, sur les mêmes cartes : les rameaux nus d'une carte de feuillage, et
# la houppe nue entière, pour les silhouettes des arbres lointains.
#
# Format v3 (petit-boutiste) :
#   b'P24A', u32 version (3), u32 C (côté d'une couche), u32 L (couches),
#   L × u8 genre de couche (0 écorce opaque, 1 feuillage découpé, 2 hiver),
#   L × u8 rameaux nus de ce feuillage, L × u8 sa houppe nue (rangs de couche ;
#   0xFF : aucune),
#   u32 N (modèles), puis par modèle : u8 code, u8 longueur du nom, nom UTF-8,
#   u16 rang de la version brûlée (0xFFFF : aucune), puis trois niveaux de
#   détail (0 près, 1 moyen, 2 loin) : u32 sommets, u32 indices, sommets de
#   24 octets (position f32×3, normale i8×3 snorm, u8 couche, uv f32×2),
#   indices u32 (triangles).
# Positions : hauteur 1, pied du tronc à l'origine, +Z haut ; le client met
# chaque arbre à l'échelle. UV : (0, 0) en haut à gauche d'une couche,
# répétées (l'écorce dépasse 1 le long des branches).
# arbres.p24t : les L couches et leurs mipmaps (format P24T, voir p24t()).
# Couche d'hiver : rouge, clarté du rameau ; vert, tirage de la feuille qui
# était là (de 0 à 1, uniforme, le même sur toute la feuille) ; alpha, le rameau.
#
# blender -b --factory-startup -P blender/arbres.py -- <racine> <sortie> [apercu]
# (<racine> n'est pas lue : aucune source.) « apercu » rend aussi toutes les
# essences dans <sortie>/apercu-*.png.
import bpy, sys, os, math, random, struct
import numpy as np
from mathutils import Vector, Quaternion

ARGS = sys.argv[sys.argv.index('--') + 1:]
SORTIE = ARGS[1]
APERCU = len(ARGS) > 2 and ARGS[2] == 'apercu'
os.makedirs(SORTIE, exist_ok=True)

C = 256  # côté d'une couche de texture

# Codes des modèles (beta1-client, modeles_arbres.rs) : les cinq essences du
# semis (ordre de `Essence`), puis arbre de forêt tropicale, palmier, arbre brûlé.
FEUILLU, CONIFERE, PEUPLIER, FRUITIER, BUISSON, TROPICAL, PALMIER, BRULE = range(8)


# ================================================================= peinture

def lin(c):
    """sRGB (0-255) -> linéaire (0-1)."""
    c = np.asarray(c, dtype=np.float32) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def bruit(rng, n, frequences):
    """Bruit 1D périodique sur n pixels, entre -1 et 1 : sinus de fréquences entières."""
    x = np.arange(n) / n
    s = np.zeros(n, dtype=np.float32)
    for f in frequences:
        s += rng.uniform(0.3, 1.0) / f * np.sin(2 * math.pi * (f * x + rng.random()))
    return s / max(1e-6, float(np.abs(s).max()))


def ecorce(graine, fond, sombre, clair, style):
    """Écorce peinte, raccordable dans les deux sens ; ligne 0 en haut."""
    rng = random.Random(graine)
    n = C
    img = np.zeros((n, n, 4), dtype=np.float32)
    fond, sombre, clair = lin(fond), lin(sombre), lin(clair)
    y = np.arange(n)[:, None] / n
    x = np.arange(n)[None, :] / n
    if style == 'bouleau':
        t = np.zeros((n, n), dtype=np.float32)
        for _ in range(36):
            cy, cx, w, h = rng.random(), rng.random(), rng.uniform(0.05, 0.25), rng.uniform(0.008, 0.025)
            dy = np.minimum(np.abs(y - cy), 1 - np.abs(y - cy))
            dx = np.minimum(np.abs(x - cx), 1 - np.abs(x - cx))
            t = np.maximum(t, ((dx / w) ** 2 + (dy / h) ** 2 < 1).astype(np.float32))
        v = bruit(rng, n, [3, 7, 13])[None, :]
        c = fond * (0.9 + 0.1 * v[..., None]) * (1 - t[..., None]) + sombre * t[..., None]
    elif style == 'anneaux':
        a = (0.5 + 0.5 * np.sin(2 * math.pi * 16 * y + 0.4 * np.sin(2 * math.pi * 2 * x))) ** 3
        v = np.clip(bruit(rng, n, [5, 11, 23])[None, :], 0, 1) * 0.3
        c = fond + (sombre - fond) * a[..., None] + (clair - fond) * v[..., None]
    elif style == 'lisse':
        # Hêtre, platane, troncs tropicaux : lisse, taches douces.
        t1 = bruit(rng, n, [2, 3, 5])[None, :] * bruit(rng, n, [2, 3, 4])[:, None]
        t2 = bruit(rng, n, [4, 7])[None, :] + bruit(rng, n, [3, 6])[:, None]
        m = np.clip(0.5 + 0.5 * t1, 0, 1)
        plaques = (t2 > 0.9).astype(np.float32) * 0.6
        c = fond * (1 - m[..., None] * 0.3) + clair * (m[..., None] * 0.3) + (sombre - fond) * plaques[..., None]
    else:
        # 'sillons' (chêne, châtaignier : profonds) ou 'plaques' (pins).
        sillon = bruit(rng, n, [4, 6, 9, 14] if style == 'sillons' else [3, 5, 8])[None, :]
        ondule = bruit(rng, n, [2, 3, 5])[:, None] * 0.05
        freq = 8 if style == 'sillons' else 5
        prof = np.abs(np.sin(math.pi * (sillon * 2.5 + x * freq + ondule * freq)))
        m = prof ** (3 if style == 'sillons' else 1.5)
        if style == 'plaques':
            plaques = 0.5 + 0.5 * np.sin(2 * math.pi * 10 * y + 6 * sillon)
            m = np.maximum(m, (plaques > 0.9).astype(np.float32))
        lum = np.clip(0.5 + 0.3 * bruit(rng, n, [7, 17, 31])[None, :], 0, 1)
        c = fond * (1 - m[..., None]) + sombre * m[..., None]
        c = c + (clair - fond) * (lum[..., None] - 0.5) * (1 - m[..., None])
    img[..., :3] = np.clip(c, 0, 1)
    img[..., 3] = 1
    return img


def grappe(graine, couleurs, n_feuilles, forme):
    """Grappe de feuilles peinte : lumière d'en haut, ombre en bas, bord lobé ;
    alpha tout ou rien. forme : 'feuilles', 'grandes', 'lanceolees', 'aiguilles'.
    Rend aussi le tirage de la feuille vue en chaque point."""
    rng, sort = random.Random(graine), random.Random(graine + 500)
    n = C
    img = np.zeros((n, n, 4), dtype=np.float32)
    tirages = np.random.default_rng(graine).random((n, n), dtype=np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    cols = [lin(c) for c in couleurs]
    feuilles = []
    for _ in range(n_feuilles):
        a = rng.random() * 2 * math.pi
        bord = 0.40 + 0.06 * math.sin(3 * a + 1.3) + 0.04 * math.sin(5 * a + 0.4)
        r = math.sqrt(rng.random()) * bord
        feuilles.append((0.5 + r * math.cos(a), 0.5 + r * math.sin(a)))
    feuilles.sort(key=lambda p: -p[1])  # du bas vers le haut : le haut recouvre
    for cx, cy in feuilles:
        if forme == 'aiguilles':
            L, l = rng.uniform(0.10, 0.16), 0.007
        elif forme == 'lanceolees':
            L, l = rng.uniform(0.06, 0.09), rng.uniform(0.012, 0.018)
        elif forme == 'grandes':
            L, l = rng.uniform(0.08, 0.12), rng.uniform(0.035, 0.05)
        else:
            L, l = rng.uniform(0.045, 0.07), rng.uniform(0.022, 0.032)
        ang = rng.random() * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        # Boîte englobante : ne calculer que la zone de la feuille.
        x0, x1 = max(0, int((cx - L) * n)), min(n, int((cx + L) * n) + 2)
        y0, y1 = max(0, int((cy - L) * n)), min(n, int((cy + L) * n) + 2)
        dx, dy = xx[y0:y1, x0:x1] - cx, yy[y0:y1, x0:x1] - cy
        u, v = dx * ca + dy * sa, -dx * sa + dy * ca
        m = (u / L) ** 2 + (v / l) ** 2 < 1
        if not m.any():
            continue
        hauteur = 1 - cy
        k = min(len(cols) - 1, max(0, int((hauteur * 0.7 + rng.random() * 0.5) * len(cols))))
        c = cols[k] * rng.uniform(0.9, 1.1)
        nerv = np.clip(1 - np.abs(v / l), 0, 1) ** 4 * 0.15
        zone = img[y0:y1, x0:x1]
        zone[m, :3] = np.clip(c[None, :] * (1 + nerv[m][:, None]), 0, 1)
        zone[m, 3] = 1
        tirages[y0:y1, x0:x1][m] = sort.random()
    return img, tirages


# Ce que porte une carte nue : tiges au départ (inclinaisons), part de la hauteur, demi-épaisseur, chance de
# se diviser par pas selon le niveau.
RAMILLE = ((-0.3, 0.35), 0.8, 0.006, (0.5, 0.35, 0.2))
HOUPPE = ((-0.42, -0.12, 0.14, 0.45), 0.92, 0.009, (0.85, 0.7, 0.55))


def rameaux(graine, tirages, dessin):
    """Couche d'hiver : des tiges nues qui partent du bas de la carte et se
    divisent vers le haut, et les tirages des feuilles qu'elles portaient."""
    departs, hauteur, epaisseur, chances = dessin
    rng = random.Random(graine + 900)
    n = C
    img = np.zeros((n, n, 4), dtype=np.float32)
    img[..., 0] = 0.5
    img[..., 1] = tirages
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n

    def rameau(x, y, cap, longueur, epais, niveau):
        pas = max(3, int(longueur / 0.035))
        for i in range(pas):
            cap += rng.gauss(0, 0.10) - 0.03 * cap
            nx, ny = x + math.sin(cap) * longueur / pas, y - math.cos(cap) * longueur / pas
            e = epais * (1 - 0.6 * (i + 0.5) / pas)
            marge = e + 2 / n
            x0, x1 = max(0, int((min(x, nx) - marge) * n)), min(n, int((max(x, nx) + marge) * n) + 2)
            y0, y1 = max(0, int((min(y, ny) - marge) * n)), min(n, int((max(y, ny) + marge) * n) + 2)
            if x1 > x0 and y1 > y0:
                vx, vy = nx - x, ny - y
                px, py = xx[y0:y1, x0:x1] - x, yy[y0:y1, x0:x1] - y
                s = np.clip((px * vx + py * vy) / max(vx * vx + vy * vy, 1e-9), 0, 1)
                ecart = (px - s * vx) * vy - (py - s * vy) * vx
                m = np.hypot(px - s * vx, py - s * vy) < e
                zone = img[y0:y1, x0:x1]
                zone[m, 0] = np.where(ecart[m] > 0, 0.32, 0.62)
                zone[m, 3] = 1
            x, y = nx, ny
            if niveau < 3 and i >= pas // 5 and rng.random() < chances[niveau]:
                cote = 1 if (i + niveau) % 2 else -1
                reste = longueur * (1 - i / pas)
                rameau(x, y, cap + cote * rng.uniform(0.45, 0.95), max(0.07, reste * rng.uniform(0.55, 0.9)),
                       max(epais * 0.6, 0.0024), niveau + 1)

    for depart in departs:
        rameau(0.5 + 0.02 * depart, 0.985, depart + rng.gauss(0, 0.08), hauteur * rng.uniform(0.9, 1.1), epaisseur, 0)
    return img


def palme(graine, couleurs, eventail=False):
    """Palme pennée (nervure le long de la couche, de haut en bas) ou, si
    `eventail`, palme en éventail (rayons depuis le bas au centre)."""
    rng = random.Random(graine)
    n = C
    img = np.zeros((n, n, 4), dtype=np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    cols = [lin(c) for c in couleurs]

    def segment(x0, y0, x1, y1, e0, e1, c):
        vx, vy = x1 - x0, y1 - y0
        s = np.clip(((xx - x0) * vx + (yy - y0) * vy) / (vx * vx + vy * vy), 0, 1)
        d = np.hypot(xx - x0 - s * vx, yy - y0 - s * vy)
        m = d < e0 + (e1 - e0) * s
        img[m, :3] = np.clip(c, 0, 1)
        img[m, 3] = 1

    if eventail:
        for i in range(34):
            a = math.radians(-80 + 160 * i / 33 + rng.gauss(0, 2))
            L = rng.uniform(0.42, 0.48)
            c = cols[1 + i % (len(cols) - 1)] * rng.uniform(0.9, 1.05)
            segment(0.5, 0.97, 0.5 + L * math.sin(a), 0.97 - L * math.cos(a) * 1.9, 0.018, 0.006, c)
        return img
    segment(0.5, 0.0, 0.5, 1.0, 0.009, 0.006, cols[0])
    for i in range(46):
        t = 0.03 + i / 46 * 0.94
        for cote in (-1, 1):
            L = 0.46 * math.sin(math.pi * min(1, t * 1.05)) ** 0.6 * rng.uniform(0.85, 1.0)
            a = math.radians(rng.uniform(35, 50))
            c = cols[1 + (i + (cote > 0)) % (len(cols) - 1)] * rng.uniform(0.9, 1.05)
            segment(0.5, t, 0.5 + cote * L * math.sin(a), t + L * math.cos(a) * 0.5, 0.012, 0.002, c)
    return img


def feuille_bananier(graine, couleurs):
    """Feuille de bananier : limbe entier, nervure centrale, déchirures latérales."""
    rng = random.Random(graine)
    n = C
    img = np.zeros((n, n, 4), dtype=np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    cols = [lin(c) for c in couleurs]
    larg = 0.46 * np.sin(np.pi * np.clip(yy, 0, 1)) ** 0.5
    m = np.abs(xx - 0.5) < larg
    # Déchirures : bandes obliques vides.
    for _ in range(9):
        t = rng.uniform(0.1, 0.9)
        cote = rng.choice((-1, 1))
        d = (yy - t) - 0.35 * np.abs(xx - 0.5)
        m &= ~((np.abs(d) < 0.006) & ((xx - 0.5) * cote > 0.06))
    nerv = np.abs(xx - 0.5) < 0.012
    strie = 0.5 + 0.5 * np.sin(2 * math.pi * 40 * (yy - 0.35 * np.abs(xx - 0.5)))
    base = cols[1] + (cols[2] - cols[1]) * strie[..., None] * 0.3 + (cols[3] - cols[1]) * (1 - yy[..., None]) * 0.3
    img[m, :3] = np.clip(base[m], 0, 1)
    img[nerv & m, :3] = cols[0]
    img[m, 3] = 1
    return img


# ================================================================ maillages

class Maillage:
    """Sommets (position, normale, uv, couche) et triangles."""

    def __init__(self):
        self.pos, self.nor, self.uv, self.couche, self.tri = [], [], [], [], []

    def sommet(self, p, n, uv, couche):
        self.pos.append(Vector(p))
        self.nor.append(Vector(n).normalized())
        self.uv.append(uv)
        self.couche.append(couche)
        return len(self.pos) - 1

    def triangle(self, a, b, c):
        self.tri.append((a, b, c))

    def quad(self, a, b, c, d):
        self.tri.append((a, b, c))
        self.tri.append((a, c, d))


class Branche:
    def __init__(self, points, rayons, niveau):
        self.points, self.rayons, self.niveau = points, rayons, niveau


def pousser(rng, depart, direction, longueur, rayon, niveau, e, out):
    """Une branche : pas successifs avec courbure aléatoire et gravitropisme,
    puis ses branches filles (récursif)."""
    n = max(3, int(longueur / e['pas'][niveau]))
    pts, rs = [depart.copy()], [rayon]
    d = direction.normalized()
    for i in range(1, n + 1):
        t = i / n
        perturbe = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * e['courbure'][niveau]
        d = (d + perturbe + Vector((0, 0, e['gravite'][niveau]))).normalized()
        pts.append(pts[-1] + d * (longueur / n))
        rs.append(rayon * (1 - t * e['effile'][niveau]))
    if niveau == 0 and e.get('evase', 0):
        # Pied évasé (contreforts du fromager) sur les premiers pas.
        for i in range(len(rs)):
            t = i / n
            rs[i] *= 1 + e['evase'] * max(0.0, 1 - t / 0.12) ** 2
    out.append(Branche(pts, rs, niveau))
    if niveau + 1 > len(e['enfants']):
        return
    k = e['enfants'][niveau]
    debut, fin = e['zone'][niveau]
    phase = rng.random() * 2 * math.pi
    for j in range(k):
        t = debut + (fin - debut) * (j + rng.random() * 0.8) / k
        i = min(n - 1, int(t * n))
        base = pts[i].lerp(pts[i + 1], t * n - i)
        axe = (pts[i + 1] - pts[i]).normalized()
        rot = phase + j * 2.39996 + rng.gauss(0, 0.3)
        perp = axe.orthogonal().normalized()
        perp.rotate(Quaternion(axe, rot))
        incl = math.radians(e['angle'][niveau] + rng.gauss(0, 8))
        dfille = (axe * math.cos(incl) + perp * math.sin(incl)).normalized()
        lf = longueur * e['rapport'][niveau] * e['profil'](t) * rng.uniform(0.8, 1.15)
        rf = rs[i] * e['rayon_fille'][niveau]
        if lf > 0.12:
            pousser(rng, base, dfille, lf, rf, niveau + 1, e, out)


def tubes(m, branches, cotes, couche, niveau_max, rayon_ref):
    """Tubes lisses : une couronne de sommets par point (couture dupliquée pour
    les UV), normales radiales, bout fermé. v le long de la branche, à
    l'échelle du tronc pour que l'écorce ne s'étire pas."""
    for b in branches:
        if b.niveau > niveau_max or len(b.points) < 2:
            continue
        k = cotes[min(b.niveau, len(cotes) - 1)]
        prev_n, v_acc, anneaux = None, 0.0, []
        for i, (pt, r) in enumerate(zip(b.points, b.rayons)):
            r = max(r, 0.012)
            axe = (b.points[i + 1] - pt if i < len(b.points) - 1 else pt - b.points[i - 1]).normalized()
            n0 = prev_n if prev_n is not None else axe.orthogonal().normalized()
            n0 = (n0 - axe * n0.dot(axe)).normalized()
            prev_n = n0
            b0 = axe.cross(n0)
            if i:
                v_acc += (pt - b.points[i - 1]).length / (2 * math.pi * rayon_ref)
            anneau = []
            for j in range(k + 1):
                a = 2 * math.pi * j / k
                rad = n0 * math.cos(a) + b0 * math.sin(a)
                anneau.append(m.sommet(pt + rad * r, rad, (j / k, v_acc), couche))
            anneaux.append(anneau)
        for a0, a1 in zip(anneaux, anneaux[1:]):
            for j in range(k):
                m.quad(a0[j], a0[j + 1], a1[j + 1], a1[j])
        axe = (b.points[-1] - b.points[-2]).normalized()
        bout = m.sommet(b.points[-1] + axe * max(b.rayons[-1], 0.012), axe, (0.5, v_acc), couche)
        for j in range(k):
            m.triangle(anneaux[-1][j], anneaux[-1][j + 1], bout)


def cartes_feuillage(rng, branches, e):
    """Cartes de feuillage au bout des rameaux : (centre, axes, normale)."""
    pts = [pt for b in branches if b.niveau >= e['niveau_feuilles'] for pt in b.points[1:]]
    if not pts:
        return []
    lo = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
    hi = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
    centre, demi = (lo + hi) / 2, (hi - lo) / 2 + Vector((0.6, 0.6, 0.6))
    cartes = []
    for b in branches:
        if b.niveau < e['niveau_feuilles']:
            continue
        for pt in b.points[1:]:
            for _ in range(e['cartes_par_point']):
                pos = pt + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * e['ecart_cartes']
                s = e['taille_cartes'] * rng.uniform(0.75, 1.25)
                q = Quaternion(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized(),
                               rng.random() * math.pi)
                d = pos - centre
                n = Vector((d.x / demi.x, d.y / demi.y, d.z / demi.z))
                n = (n.normalized() * 0.8 + Vector((0, 0, 0.35))).normalized()
                cartes.append((pos, q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)), s, n))
    return cartes


def poser_cartes(m, cartes, couche, pas, echelle):
    for k in range(0, len(cartes), pas):
        pos, ex, ey, s, n = cartes[k]
        s *= echelle
        ids = [m.sommet(pos + (a * ex + b * ey) * s, n, uv, couche)
               for a, b, uv in ((-1, -1, (0, 1)), (1, -1, (1, 1)), (1, 1, (1, 0)), (-1, 1, (0, 0)))]
        m.quad(*ids)


def palmes(m, rng, sommet, n, longueur, largeur, couche, segs, tombant=80, elev=(-35, 45)):
    """Couronne de palmes (ou feuilles de bananier) : bandes arquées pliées en V."""
    for j in range(n):
        az = j * 2.39996 + rng.gauss(0, 0.2)
        el = math.radians(rng.uniform(*elev))
        L = longueur * rng.uniform(0.8, 1.1)
        dirh = Vector((math.cos(az), math.sin(az), 0))
        lat = Vector((-math.sin(az), math.cos(az), 0))
        prev = None
        for i in range(segs + 1):
            t = i / segs
            ang = el - t * t * math.radians(tombant)
            pt = sommet + dirh * (L * t * math.cos(ang * 0.5)) + Vector((0, 0, L * t * math.sin(ang) * 0.6))
            w = L * largeur * (math.sin(math.pi * min(1, t * 1.1 + 0.05)) ** 0.5 + 0.1)
            haut = (dirh * 0.4 + Vector((0, 0, 1))).normalized()
            cur = (m.sommet(pt - lat * w + Vector((0, 0, -w * 0.4)), haut - lat * 0.3, (0, t), couche),
                   m.sommet(pt, haut, (0.5, t), couche),
                   m.sommet(pt + lat * w + Vector((0, 0, -w * 0.4)), haut + lat * 0.3, (1, t), couche))
            if prev:
                m.quad(prev[0], prev[1], cur[1], cur[0])
                m.quad(prev[1], prev[2], cur[2], cur[1])
            prev = cur


# ================================================================= essences

def ovale(t):
    return 0.35 + 0.65 * math.sin(math.pi * min(1.0, 0.15 + t))


def cone(t):
    return max(0.08, 1.0 - t) ** 0.9


def parasol(t):
    return 1.0 - 0.45 * t


def colonne(t):
    return 0.3 + 0.2 * math.sin(math.pi * t)


def boule(t):
    return 0.5 + 0.5 * math.sin(math.pi * min(1.0, 0.1 + t))


def feuillu(**k):
    """Feuillu de base, surchargé par essence."""
    e = dict(
        hauteur=16, tronc=0.4, troncs=1, evase=0.3,
        pas=[1.2, 0.8, 0.5, 0.3], courbure=[0.05, 0.18, 0.25, 0.3], gravite=[0.0, 0.05, 0.02, 0.0],
        effile=[0.75, 0.85, 0.9, 0.9], enfants=[9, 6, 5], zone=[(0.3, 0.95), (0.15, 1.0), (0.2, 1.0)],
        angle=[60, 50, 45], rapport=[0.6, 0.55, 0.5], rayon_fille=[0.55, 0.5, 0.5], profil=ovale,
        niveau_feuilles=2, ecart_cartes=0.35, taille_cartes=1.15, cartes_par_point=2,
        cotes=[10, 7, 5, 4], forme='feuilles', n_feuilles=260, type='arbre', caduc=True,
    )
    e.update(k)
    return e


def conifere(**k):
    e = feuillu(
        hauteur=22, tronc=0.35, evase=0.2,
        pas=[1.5, 0.6, 0.4, 0.3], courbure=[0.015, 0.12, 0.2, 0.3], gravite=[0.0, -0.05, 0.0, 0.0],
        effile=[0.92, 0.85, 0.9, 0.9], enfants=[26, 5], zone=[(0.12, 0.98), (0.2, 1.0)],
        angle=[82, 45], rapport=[0.28, 0.45], rayon_fille=[0.35, 0.5], profil=cone,
        niveau_feuilles=1, ecart_cartes=0.25, taille_cartes=0.9, cartes_par_point=2,
        cotes=[9, 5, 4], forme='aiguilles', n_feuilles=320, caduc=False,
    )
    e.update(k)
    return e


ECORCE_BRULEE = ((34, 31, 29), (10, 9, 9), (66, 60, 55), 'sillons')

# (nom, code, paramètres). Couleurs sRGB : écorce (fond, sombre, clair, style),
# feuillage du plus sombre au plus clair.
ESSENCES = [
    ('chene', FEUILLU, feuillu(
        graine=11, ecorce=((96, 86, 74), (48, 40, 34), (140, 130, 115), 'sillons'),
        feuilles=((44, 66, 30), (62, 92, 38), (86, 118, 48), (120, 146, 62)), angle=[62, 50, 45],
        rapport=[0.62, 0.55, 0.5])),
    ('hetre', FEUILLU, feuillu(
        graine=12, hauteur=20, tronc=0.38, ecorce=((140, 138, 130), (90, 88, 84), (176, 174, 166), 'lisse'),
        feuilles=((48, 74, 26), (70, 104, 34), (100, 136, 44), (140, 166, 64)), zone=[(0.35, 0.97), (0.15, 1.0), (0.2, 1.0)],
        angle=[45, 55, 45], rapport=[0.5, 0.55, 0.5], gravite=[0.0, 0.08, 0.0, -0.02])),
    ('frene', FEUILLU, feuillu(
        graine=13, hauteur=20, tronc=0.33, ecorce=((128, 124, 112), (70, 66, 60), (160, 156, 144), 'sillons'),
        feuilles=((52, 76, 34), (74, 104, 44), (104, 134, 56), (138, 160, 76)), forme='lanceolees', n_feuilles=320,
        enfants=[7, 6, 5], angle=[40, 50, 45], rapport=[0.55, 0.5, 0.5], zone=[(0.4, 0.97), (0.2, 1.0), (0.2, 1.0)])),
    ('chataignier', FEUILLU, feuillu(
        graine=14, hauteur=18, tronc=0.5, ecorce=((104, 92, 78), (52, 44, 38), (138, 124, 108), 'sillons'),
        feuilles=((40, 62, 24), (58, 88, 32), (84, 116, 42), (114, 140, 56)), forme='grandes', n_feuilles=150,
        enfants=[8, 6, 5], angle=[55, 50, 45], rapport=[0.65, 0.55, 0.5])),
    ('platane', FEUILLU, feuillu(
        graine=15, hauteur=22, tronc=0.45, ecorce=((150, 146, 120), (104, 96, 72), (196, 192, 160), 'lisse'),
        feuilles=((50, 80, 30), (72, 108, 38), (102, 140, 50), (138, 168, 70)), forme='grandes', n_feuilles=150,
        zone=[(0.35, 0.95), (0.15, 1.0), (0.2, 1.0)], angle=[40, 50, 45], rapport=[0.55, 0.55, 0.5])),
    ('bouleau', FEUILLU, feuillu(
        graine=16, hauteur=17, tronc=0.22, ecorce=((214, 210, 200), (36, 34, 32), (240, 238, 230), 'bouleau'),
        feuilles=((62, 92, 32), (88, 122, 40), (120, 154, 52), (160, 184, 74)), n_feuilles=300,
        enfants=[10, 5, 4], angle=[35, 55, 45], rapport=[0.42, 0.5, 0.5], gravite=[0.0, -0.02, -0.06, -0.08],
        zone=[(0.35, 0.98), (0.2, 1.0), (0.2, 1.0)], taille_cartes=0.95)),
    ('tilleul', FEUILLU, feuillu(
        graine=17, hauteur=20, ecorce=((110, 102, 90), (58, 52, 46), (148, 140, 126), 'sillons'),
        feuilles=((46, 72, 28), (68, 100, 36), (96, 130, 46), (130, 158, 62)), profil=boule,
        angle=[50, 50, 45], rapport=[0.6, 0.55, 0.5])),
    ('peuplier', PEUPLIER, feuillu(
        graine=18, hauteur=26, tronc=0.35, ecorce=((132, 128, 116), (70, 66, 60), (170, 166, 152), 'sillons'),
        feuilles=((52, 80, 30), (74, 108, 38), (104, 138, 50), (140, 164, 70)), enfants=[22, 4], profil=colonne,
        zone=[(0.12, 0.98), (0.2, 1.0)], angle=[18, 30], rapport=[0.4, 0.5], rayon_fille=[0.3, 0.5],
        niveau_feuilles=1, pas=[1.5, 0.6, 0.4], courbure=[0.01, 0.08, 0.2], gravite=[0.0, 0.05, 0.0],
        effile=[0.9, 0.85, 0.9], cotes=[9, 5, 4], taille_cartes=1.0, ecart_cartes=0.3)),
    ('sapin', CONIFERE, conifere(
        graine=21, ecorce=((120, 112, 104), (64, 58, 54), (150, 144, 136), 'lisse'),
        feuilles=((22, 46, 32), (32, 62, 42), (48, 82, 54))
    )),
    ('epicea', CONIFERE, conifere(
        graine=22, hauteur=25, ecorce=((112, 82, 64), (58, 40, 32), (150, 116, 92), 'plaques'),
        feuilles=((20, 42, 26), (30, 58, 34), (46, 78, 46)), gravite=[0.0, -0.12, -0.05, 0.0], angle=[88, 40]
    )),
    ('pin_maritime', CONIFERE, feuillu(
        graine=7, hauteur=20, tronc=0.35, evase=0.2, ecorce=((128, 72, 50), (62, 38, 30), (170, 110, 80), 'plaques'),
        feuilles=((30, 52, 30), (44, 72, 40), (66, 94, 52)), forme='aiguilles', n_feuilles=320, caduc=False,
        pas=[1.5, 0.7, 0.4, 0.3], courbure=[0.02, 0.15, 0.25, 0.3], gravite=[0.0, 0.18, 0.1, 0.0],
        effile=[0.8, 0.85, 0.9, 0.9], enfants=[7, 6, 5], zone=[(0.7, 0.97), (0.25, 1.0), (0.3, 1.0)],
        angle=[78, 55, 40], rapport=[0.55, 0.6, 0.5], rayon_fille=[0.5, 0.5, 0.5], profil=parasol,
        ecart_cartes=0.3, taille_cartes=1.0, cotes=[9, 6, 5, 4])),
    ('pin_sylvestre', CONIFERE, feuillu(
        graine=8, hauteur=24, tronc=0.32, evase=0.2, ecorce=((176, 96, 56), (96, 54, 36), (210, 140, 96), 'plaques'),
        feuilles=((34, 60, 40), (50, 80, 50), (72, 102, 62)), forme='aiguilles', n_feuilles=320, caduc=False,
        pas=[1.5, 0.7, 0.4, 0.3], courbure=[0.02, 0.15, 0.25, 0.3], gravite=[0.0, 0.1, 0.05, 0.0],
        effile=[0.82, 0.85, 0.9, 0.9], enfants=[9, 5, 4], zone=[(0.55, 0.97), (0.25, 1.0), (0.3, 1.0)],
        angle=[65, 50, 40], rapport=[0.4, 0.55, 0.5], rayon_fille=[0.45, 0.5, 0.5], profil=ovale,
        ecart_cartes=0.3, taille_cartes=0.95, cotes=[9, 6, 5, 4])),
    ('pommier', FRUITIER, feuillu(
        graine=31, hauteur=6, tronc=0.18, evase=0.2, ecorce=((106, 92, 80), (56, 48, 42), (140, 126, 110), 'plaques'),
        feuilles=((46, 74, 30), (56, 88, 34), (66, 102, 38), (80, 118, 44), (94, 132, 48), (180, 60, 46)), enfants=[5, 5, 5],
        zone=[(0.35, 0.8), (0.1, 1.0), (0.2, 1.0)], angle=[55, 50, 45], rapport=[0.9, 0.6, 0.5],
        pas=[0.5, 0.4, 0.3, 0.2], taille_cartes=0.7, ecart_cartes=0.2, profil=boule, cotes=[8, 6, 5, 4])),
    ('poirier', FRUITIER, feuillu(
        graine=32, hauteur=8, tronc=0.2, evase=0.2, ecorce=((92, 84, 76), (44, 40, 36), (124, 116, 106), 'plaques'),
        feuilles=((40, 70, 32), (50, 84, 36), (58, 96, 40), (72, 112, 46), (86, 126, 50), (196, 180, 80)), enfants=[7, 5, 5],
        zone=[(0.35, 0.95), (0.1, 1.0), (0.2, 1.0)], angle=[35, 45, 45], rapport=[0.6, 0.6, 0.5],
        pas=[0.6, 0.4, 0.3, 0.2], taille_cartes=0.75, ecart_cartes=0.2, cotes=[8, 6, 5, 4])),
    ('olivier', FRUITIER, feuillu(
        graine=33, hauteur=7, tronc=0.3, evase=0.6, ecorce=((116, 108, 96), (60, 54, 48), (152, 144, 130), 'sillons'),
        feuilles=((60, 76, 52), (80, 98, 66), (104, 122, 86), (136, 150, 112)), forme='lanceolees', n_feuilles=340, caduc=False,
        enfants=[4, 6, 5], zone=[(0.3, 0.7), (0.1, 1.0), (0.2, 1.0)], angle=[45, 55, 50], rapport=[0.9, 0.6, 0.5],
        courbure=[0.15, 0.25, 0.3, 0.3], pas=[0.5, 0.4, 0.3, 0.2], taille_cartes=0.8, ecart_cartes=0.25,
        profil=boule, cotes=[9, 6, 5, 4])),
    ('noisetier', BUISSON, feuillu(
        graine=41, hauteur=4, tronc=0.06, troncs=6, evase=0.0, ecorce=((112, 92, 72), (60, 48, 38), (146, 124, 100), 'lisse'),
        feuilles=((44, 70, 28), (64, 98, 36), (92, 128, 46), (124, 152, 62)), forme='grandes', n_feuilles=150,
        enfants=[5, 4], zone=[(0.3, 1.0), (0.2, 1.0)], angle=[40, 45], rapport=[0.5, 0.5], rayon_fille=[0.6, 0.6],
        pas=[0.4, 0.3, 0.2], niveau_feuilles=1, taille_cartes=0.6, ecart_cartes=0.2, cotes=[5, 4, 4])),
    ('fromager', TROPICAL, feuillu(
        graine=51, caduc=False, hauteur=30, tronc=0.8, evase=2.2, ecorce=((150, 146, 132), (96, 92, 82), (186, 182, 168), 'lisse'),
        feuilles=((34, 70, 26), (50, 98, 32), (76, 130, 42), (110, 158, 58)), forme='grandes', n_feuilles=150,
        enfants=[7, 6, 5], zone=[(0.6, 0.97), (0.15, 1.0), (0.2, 1.0)], angle=[75, 50, 45],
        rapport=[0.45, 0.55, 0.5], profil=parasol, gravite=[0.0, 0.08, 0.02, 0.0])),
    ('manguier', TROPICAL, feuillu(
        graine=52, caduc=False, hauteur=14, tronc=0.4, ecorce=((96, 84, 72), (50, 42, 36), (130, 116, 100), 'sillons'),
        feuilles=((24, 52, 26), (36, 72, 34), (56, 98, 44), (80, 122, 56)), forme='lanceolees', n_feuilles=300,
        profil=boule, enfants=[8, 6, 5], zone=[(0.25, 0.9), (0.1, 1.0), (0.2, 1.0)], angle=[55, 50, 45],
        rapport=[0.7, 0.55, 0.5], cartes_par_point=3)),
    ('flamboyant', TROPICAL, feuillu(
        graine=53, caduc=False, hauteur=10, tronc=0.35, evase=0.5, ecorce=((130, 120, 106), (74, 66, 58), (166, 156, 140), 'lisse'),
        feuilles=((40, 84, 30), (52, 98, 34), (60, 112, 38), (200, 60, 34), (230, 92, 40)), forme='lanceolees', n_feuilles=360,
        enfants=[6, 6, 5], zone=[(0.45, 0.85), (0.2, 1.0), (0.2, 1.0)], angle=[70, 55, 45],
        rapport=[1.0, 0.55, 0.5], profil=parasol, gravite=[0.0, 0.02, 0.0, 0.0], pas=[0.8, 0.6, 0.4, 0.3])),
    ('arbre_foret', TROPICAL, feuillu(
        graine=54, caduc=False, hauteur=35, tronc=0.6, evase=1.2, ecorce=((134, 126, 110), (80, 74, 64), (170, 162, 146), 'lisse'),
        feuilles=((22, 56, 24), (32, 80, 30), (50, 106, 40), (76, 130, 52)), forme='grandes', n_feuilles=150,
        enfants=[6, 6, 5], zone=[(0.72, 0.97), (0.15, 1.0), (0.2, 1.0)], angle=[60, 50, 45],
        rapport=[0.35, 0.55, 0.5], profil=parasol, gravite=[0.0, 0.1, 0.02, 0.0], pas=[1.8, 0.8, 0.5, 0.3])),
    ('cocotier', PALMIER, dict(
        type='palmier', graine=61, hauteur=15, tronc=0.22, penche=0.25, n_palmes=18, palme=5.0,
        ecorce=((120, 108, 92), (70, 62, 52), (150, 140, 120), 'anneaux'),
        feuilles=((86, 96, 40), (70, 104, 40), (92, 128, 52), (120, 146, 64)))),
    ('palmier_royal', PALMIER, dict(
        type='palmier', graine=62, hauteur=20, tronc=0.3, penche=0.03, n_palmes=16, palme=4.5,
        ecorce=((170, 168, 160), (120, 118, 112), (200, 198, 190), 'anneaux'),
        feuilles=((60, 90, 40), (60, 100, 40), (84, 126, 50), (112, 146, 62)))),
    ('bananier', FRUITIER, dict(
        type='bananier', graine=63, hauteur=5, tronc=0.15, n_palmes=9, palme=2.6,
        ecorce=((110, 120, 66), (70, 80, 40), (146, 154, 90), 'lisse'),
        feuilles=((150, 170, 80), (60, 110, 40), (84, 138, 50), (110, 160, 64)))),
    ('palmier_eventail', BUISSON, dict(
        type='eventail', graine=64, hauteur=4, tronc=0.12, n_palmes=14, palme=1.6,
        ecorce=((112, 100, 84), (64, 56, 46), (144, 132, 112), 'anneaux'),
        feuilles=((60, 90, 40), (60, 104, 44), (84, 128, 54), (112, 150, 66)))),
]


# =============================================================== génération

class Couches:
    """Couches de texture, partagées par clé."""

    def __init__(self):
        self.images, self.genres, self.cles = [], [], {}
        # Couche de feuillage -> ses rameaux nus, sa houppe nue.
        self.hivers = {}

    def couche(self, cle, genre, peindre):
        if cle not in self.cles:
            self.cles[cle] = len(self.images)
            self.images.append(peindre())
            self.genres.append(genre)
        return self.cles[cle]


def squelette(e):
    rng = random.Random(e['graine'])
    branches = []
    troncs = e.get('troncs', 1)
    for t in range(troncs):
        if troncs == 1:
            d = Vector((0, 0, 1))
        else:
            a = 2 * math.pi * t / troncs + rng.gauss(0, 0.3)
            d = Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, 1))
        h = e['hauteur'] * (rng.uniform(0.75, 1.0) if troncs > 1 else 1.0)
        pousser(rng, Vector((0, 0, 0)), d, h, e['tronc'], 0, e, branches)
    return branches


def bruler(branches, graine):
    """Rameaux fins tombés (niveau 3 et plus ; niveau 2 pour un arbre à deux
    niveaux), bouts cassés à 55-90 %."""
    rng = random.Random(graine)
    nmax = max(b.niveau for b in branches)
    garde = [b for b in branches if b.niveau < max(2, nmax)]
    out = []
    for b in garde:
        if b.niveau >= 1:
            n = max(2, int(len(b.points) * rng.uniform(0.55, 0.9)))
            out.append(Branche(b.points[:n], b.rayons[:n], b.niveau))
        else:
            out.append(b)
    return out


# Niveaux de détail : (cartes de feuillage au plus, côtés des tubes au plus,
# un anneau gardé sur `saut` pour les branches).
DETAILS = [(700, 8, 1), (160, 5, 2), (40, 4, 3)]


def espacer(branches, saut):
    """Branches avec un point sur `saut` (le premier et le dernier gardés) ;
    le tronc garde ses points au niveau 0 de détail."""
    out = []
    for b in branches:
        s = saut if b.niveau else max(1, saut - 1)
        if b.niveau >= 1 and saut == 1:
            s = 2
        idx = list(range(0, len(b.points), s))
        if idx[-1] != len(b.points) - 1:
            idx.append(len(b.points) - 1)
        out.append(Branche([b.points[i] for i in idx], [b.rayons[i] for i in idx], b.niveau))
    return out


def arbre(nom, code, e, couches, brule):
    graine = e['graine']
    ec = ECORCE_BRULEE if brule else e['ecorce']
    c_ecorce = couches.couche(('ecorce', ec), 0, lambda: ecorce(graine, *ec))
    niveaux = []
    rng = random.Random(graine + 1000)
    if e['type'] == 'arbre':
        branches = squelette(e)
        if brule:
            branches = bruler(branches, graine)
        forme = e['forme']
        c_feuil = None
        if not brule:
            img, tirages = grappe(graine, e['feuilles'], e['n_feuilles'], forme)
            c_feuil = couches.couche(('grappe', nom), 1, lambda: img)
            if e['caduc']:
                couches.hivers[c_feuil] = tuple(couches.couche((d, nom), 2, lambda: rameaux(graine, tirages, d))
                                                for d in (RAMILLE, HOUPPE))
        cartes = [] if brule else cartes_feuillage(rng, branches, e)
        # Branches tracées : jusqu'au niveau sous les feuilles (les rameaux du
        # niveau des feuilles sont sous les cartes) ; un arbre brûlé garde tout.
        haut = max(b.niveau for b in branches) if brule else max(0, e['niveau_feuilles'] - 1)
        for k, (cartes_max, kmax, saut) in enumerate(DETAILS):
            m = Maillage()
            cotes = [min(c, kmax) for c in e['cotes']]
            nmax = max(0, haut - k) if not brule else [haut, 1, 1][k]
            tubes(m, espacer(branches, saut), cotes, c_ecorce, nmax, e['tronc'])
            if cartes:
                pas = max(1, math.ceil(len(cartes) / cartes_max))
                pas0 = max(1, math.ceil(len(cartes) / DETAILS[0][0]))
                poser_cartes(m, cartes, c_feuil, pas, math.sqrt(pas / pas0))
            niveaux.append(m)
    else:
        # Palmiers, bananier, palmier en éventail : stipe arqué et couronne.
        h, r0 = e['hauteur'], e['tronc']
        pts, rs = [Vector((0, 0, 0))], [r0]
        d = Vector((e.get('penche', 0.0), 0, 1)).normalized()
        n = 14
        for i in range(1, n + 1):
            d = (d + Vector((-0.012 * e.get('penche', 0) * 4, 0.004, 0.02))).normalized()
            pts.append(pts[-1] + d * (h / n))
            rs.append(r0 * (1 - 0.3 * i / n))
        stipe = [Branche(pts, rs, 0)]
        if brule:
            k = max(3, int(n * random.Random(graine).uniform(0.6, 0.9))) if e['type'] != 'arbre' else n
            stipe = [Branche(pts[:k], rs[:k], 0)]
        c_palme = None
        if not brule:
            if e['type'] == 'palmier':
                c_palme = couches.couche(('palme', nom), 1, lambda: palme(graine, e['feuilles']))
            elif e['type'] == 'eventail':
                c_palme = couches.couche(('eventail', nom), 1, lambda: palme(graine, e['feuilles'], eventail=True))
            else:
                c_palme = couches.couche(('bananier', nom), 1, lambda: feuille_bananier(graine, e['feuilles']))
        for k, (_, kmax, saut) in enumerate(DETAILS):
            pas, ech = (1, 3, 9)[k], (1.0, 1.55, 2.4)[k]
            m = Maillage()
            tubes(m, espacer(stipe, saut), [kmax], c_ecorce, 0, r0)
            if c_palme is not None:
                rr = random.Random(graine + 7)
                nb = max(5, e['n_palmes'] // (1 if pas == 1 else (2 if pas == 3 else 3)))
                segs = 8 if pas == 1 else (4 if pas == 3 else 2)
                if e['type'] == 'palmier':
                    palmes(m, rr, pts[-1], nb, e['palme'], 0.2, c_palme, segs)
                elif e['type'] == 'bananier':
                    palmes(m, rr, pts[-1], nb, e['palme'], 0.22, c_palme, segs, tombant=60, elev=(20, 70))
                else:
                    eventails(m, rr, pts[-1], nb, e['palme'], c_palme, ech)
            niveaux.append(m)
    return niveaux


def eventails(m, rng, sommet, n, longueur, couche, echelle):
    """Palmes en éventail : pétiole droit, palme en carte au bout, face au ciel
    et à l'extérieur."""
    for j in range(n):
        az = j * 2.39996 + rng.gauss(0, 0.2)
        el = math.radians(rng.uniform(5, 70))
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        bout = sommet + d * longueur * rng.uniform(0.7, 1.0)
        s = longueur * 0.45 * min(echelle, 1.4)
        lat = Vector((-math.sin(az), math.cos(az), 0))
        haut = (d.cross(lat)).normalized()
        if haut.z < 0:
            haut = -haut
        nrm = (d * 0.3 + Vector((0, 0, 1))).normalized()
        # Base de la palme au bout du pétiole, palme tournée vers l'extérieur.
        ids = [m.sommet(bout + lat * a * s + d * b * s * 1.2, nrm, uv, couche)
               for a, b, uv in ((-1, 0, (0, 1)), (1, 0, (1, 1)), (1, 1, (1, 0)), (-1, 1, (0, 0)))]
        m.quad(*ids)


# ================================================================== écriture

def srgb8(x):
    x = np.clip(x, 0, 1)
    return np.round(np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055) * 255).astype(np.uint8)


def mipmaps(img, genre):
    """Niveaux de C à 1 px. Couleur : moyenne pondérée par l'alpha, en linéaire
    (pas de frange sombre autour des feuilles) ; couche d'hiver : un texel sur
    quatre, pour que les tirages restent uniformes. Découpé (feuillage, rameaux) : l'alpha de
    chaque niveau est recalé pour garder la couverture du niveau 0 (part des
    texels au-dessus de 0,5), sinon les houppes s'évident de loin."""
    niveaux = [img]
    couverture = float((img[..., 3] > 0.5).mean())
    moyenne = (img[..., :3] * img[..., 3:]).sum((0, 1)) / max(1e-6, float(img[..., 3].sum()))
    cur = img
    while cur.shape[0] > 1:
        n = cur.shape[0] // 2
        b = cur.reshape(n, 2, n, 2, 4)
        a = b[..., 3].sum((1, 3))
        rgb = (b[..., :3] * b[..., 3:]).sum((1, 3))
        rgb = np.where(a[..., None] > 1e-6, rgb / np.maximum(a[..., None], 1e-6), moyenne)
        nouv = np.empty((n, n, 4), dtype=np.float32)
        nouv[..., :3] = cur[::2, ::2, :3] if genre == 2 else rgb
        nouv[..., 3] = a / 4
        if genre:
            al = nouv[..., 3]
            # Échelle telle que la part des texels au-dessus de 0,5 vaille la couverture.
            bas, haut = 0.0, 8.0
            for _ in range(24):
                m = (bas + haut) / 2
                if float((al * m > 0.5).mean()) < couverture:
                    bas = m
                else:
                    haut = m
            nouv[..., 3] = np.clip(al * haut, 0, 1)
        niveaux.append(nouv)
        cur = nouv
    return niveaux


def p24t(couches):
    """Format P24T de beta1-assets : "P24T", u32 côté, u32 couches, puis par
    couche ses mipmaps RGBA 8 bits sRGB (alpha linéaire), de C à 1 px ; ligne 0 en haut."""
    out = bytearray(b'P24T' + struct.pack('<2I', C, len(couches.images)))
    for img, genre in zip(couches.images, couches.genres):
        for niv in mipmaps(img, genre):
            px = np.empty(niv.shape, dtype=np.uint8)
            px[..., :3] = srgb8(niv[..., :3])
            px[..., 3] = np.round(np.clip(niv[..., 3], 0, 1) * 255).astype(np.uint8)
            out += px.tobytes()
    return bytes(out)


def ecrire(modeles, couches):
    out = bytearray(b'P24A' + struct.pack('<3I', 3, C, len(couches.images)))
    out += bytes(couches.genres)
    for loin in (0, 1):
        out += bytes(couches.hivers[k][loin] if k in couches.hivers else 0xFF for k in range(len(couches.images)))
    out += struct.pack('<I', len(modeles))
    for nom, code, brule_de, niveaux, h in modeles:
        nb = nom.encode()
        out += struct.pack('<BB', code, len(nb)) + nb + struct.pack('<H', brule_de)
        for m in niveaux:
            out += struct.pack('<II', len(m.pos), 3 * len(m.tri))
            for p, n, uv, c in zip(m.pos, m.nor, m.uv, m.couche):
                q = [max(-127, min(127, round(x * 127))) for x in n]
                out += struct.pack('<3f3bB2f', p.x / h, p.y / h, p.z / h, *q, c, uv[0], uv[1])
            for t in m.tri:
                out += struct.pack('<3I', *t)
    with open(os.path.join(SORTIE, 'arbres.p24a'), 'wb') as f:
        f.write(out)
    with open(os.path.join(SORTIE, 'arbres.p24t'), 'wb') as f:
        f.write(p24t(couches))
    print('arbres.p24a', len(out), 'octets ;', len(couches.images), 'couches ;', len(modeles), 'modèles')


# ==================================================================== aperçu

def objet_apercu(nom, m, h, mats):
    me = bpy.data.meshes.new(nom)
    me.from_pydata([tuple(p) for p in m.pos], [], [tuple(t) for t in m.tri])
    uvl = me.uv_layers.new(name='UV')
    for poly in me.polygons:
        poly.use_smooth = True
        poly.material_index = m.couche[me.loops[poly.loop_start].vertex_index]
        for li in poly.loop_indices:
            u, v = m.uv[me.loops[li].vertex_index]
            uvl.data[li].uv = (u, 1 - v)
    for mt in mats:
        me.materials.append(mt)
    me.normals_split_custom_set_from_vertices([tuple(n) for n in m.nor])
    o = bpy.data.objects.new(nom, me)
    bpy.context.collection.objects.link(o)
    return o


# Rameaux nus, comme `saisons.rs` du client (linéaire).
RAMEAU = (0.17, 0.135, 0.105)


def materiaux_apercu(couches, hiver=False):
    """Les matériaux des couches ; `hiver` : rameaux nus au lieu des feuilles."""
    mats = []
    for k, (img, genre) in enumerate(zip(couches.images, couches.genres)):
        if hiver and k in couches.hivers:
            nu = couches.images[couches.hivers[k][0]]
            img = np.concatenate((nu[..., :1] * np.array(RAMEAU, dtype=np.float32), nu[..., 3:]), axis=2)
        im = bpy.data.images.new(f'c{k}', C, C, alpha=True, float_buffer=True)
        im.colorspace_settings.name = 'Linear Rec.709'
        im.pixels.foreach_set(img[::-1].ravel())
        mt = bpy.data.materials.new(f'c{k}')
        mt.use_nodes = True
        nt = mt.node_tree
        bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        bsdf.inputs['Roughness'].default_value = 0.9
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = im
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        if genre == 1:
            tex.interpolation = 'Closest'
            s = nt.nodes.new('ShaderNodeMath')
            s.operation = 'GREATER_THAN'
            s.inputs[1].default_value = 0.5
            nt.links.new(tex.outputs['Alpha'], s.inputs[0])
            nt.links.new(s.outputs['Value'], bsdf.inputs['Alpha'])
            mt.surface_render_method = 'DITHERED'
        mats.append(mt)
    return mats


def apercu(modeles, couches, fichier, choix, niveau=0, hiver=False):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 2400, 900
    w = bpy.data.worlds.new('ciel')
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (0.55, 0.62, 0.7, 1)
    bg.inputs['Strength'].default_value = 0.6
    sc.world = w
    mats = materiaux_apercu(couches, hiver)
    bpy.ops.mesh.primitive_plane_add(size=600)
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
    x = 0.0
    largeur = 0.0
    for k in choix:
        k, niv = k if isinstance(k, tuple) else (k, niveau)
        nom, code, _, niveaux, h = modeles[k]
        o = objet_apercu(nom, niveaux[niv], h, mats)
        rmax = max(math.hypot(p.x, p.y) for p in niveaux[niv].pos)
        x += rmax + 1
        o.location.x = x
        x += rmax + 1
    for o in bpy.data.objects:
        if o.type == 'MESH' and o != sol:
            o.location.x -= x / 2
    cam = bpy.data.cameras.new('cam')
    cam.type = 'ORTHO'
    cam.ortho_scale = x + 2
    co = bpy.data.objects.new('cam', cam)
    co.location = (0, -100, 30)
    co.rotation_euler = (math.radians(75), 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co
    sc.render.resolution_y = max(300, int(sc.render.resolution_x * 40 / (x + 2)))
    sc.render.filepath = fichier
    bpy.ops.render.render(write_still=True)


# ==================================================================== tout

bpy.ops.wm.read_factory_settings(use_empty=True)
couches = Couches()
modeles = []
for nom, code, e in ESSENCES:
    vivant = arbre(nom, code, e, couches, False)
    brule = arbre(nom, code, e, couches, True)
    # Même échelle pour les deux : hauteur de l'arbre vivant.
    h = max(p.z for p in vivant[0].pos)
    rang = len(modeles)
    modeles.append((nom, code, rang + 1, vivant, h))
    modeles.append((nom + '_brule', BRULE, 0xFFFF, brule, h))
    print('arbre', nom, 'triangles', [len(m.tri) for m in vivant], 'brûlé', [len(m.tri) for m in brule],
          'hauteur', round(h, 1))
ecrire(modeles, couches)
if APERCU:
    vivants = list(range(0, len(modeles), 2))
    apercu(modeles, couches, os.path.join(SORTIE, 'apercu-1.png'), vivants[:8])
    apercu(modeles, couches, os.path.join(SORTIE, 'apercu-2.png'), vivants[8:16])
    apercu(modeles, couches, os.path.join(SORTIE, 'apercu-3.png'), vivants[16:])
    apercu(modeles, couches, os.path.join(SORTIE, 'apercu-brules.png'), list(range(1, len(modeles), 2))[:12])
    apercu(modeles, couches, os.path.join(SORTIE, 'apercu-niveaux.png'), [(0, 0), (0, 1), (0, 2), (16, 0), (16, 1), (16, 2), (1, 0), (1, 1), (1, 2)])
    apercu(modeles, couches, os.path.join(SORTIE, 'apercu-hiver.png'), vivants[:8], hiver=True)
    apercu(modeles, couches, os.path.join(SORTIE, 'apercu-hiver-niveaux.png'),
           [(0, 0), (0, 1), (0, 2), (2, 0), (2, 1), (2, 2), (14, 0), (14, 1), (24, 0), (30, 0)], hiver=True)

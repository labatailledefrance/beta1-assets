# Outils des munitions en vol (E-01) : corps de révolution, ailerons, conduits, prises d'air, et leur
# peinture. Importé par bombes.py et missiles.py. Ne se lance pas seul.
#
# Repère de construction : s, en mètres depuis la pointe vers l'arrière, +Y gauche, +Z haut ; angles
# autour de l'axe en degrés, 0 à gauche, 90 en haut.
import math
import numpy as np

from formes import *

TOUR = 2 * math.pi

OLIVE = np.array((86, 88, 64)) / 255
BLANC = np.array((222, 223, 219)) / 255
GRIS_CLAIR = np.array((176, 181, 184)) / 255
GRIS_FONCE = np.array((70, 74, 80)) / 255
ACIER = np.array((168, 168, 164)) / 255
LAITON = np.array((178, 150, 92)) / 255
CUIVRE = np.array((170, 104, 58)) / 255
JAUNE_OTAN = np.array((222, 178, 40)) / 255
ROUGE = np.array((176, 40, 34)) / 255
BRUN = np.array((112, 66, 44)) / 255
SUIE = np.array((30, 28, 27)) / 255
VERRE = np.array((44, 52, 66)) / 255


# ---------------------------------------------------------------------------
# Formes.


def lisse(points, n):
    """Contour adouci par des points (s, r)."""
    s, r = np.array(points, float).T
    t = np.linspace(s[0], s[-1], n)
    return list(zip(t, pchip(s, r, t)))


def dome(r, l, n=7, s=0.0):
    """Nez arrondi : demi-ellipse de rayon `r`, longue de `l`, depuis `s`."""
    a = np.linspace(0, math.pi / 2, n)
    return [(s + l * (1 - math.cos(x)), r * math.sin(x)) for x in a]


def ogive(r, l, pointe=0.0, n=12):
    """Nez en ogive de rayon `r`, long de `l` ; `pointe` : rayon de son bout arrondi."""
    R = (r * r + l * l) / (2 * r)
    s = l * np.linspace(0, 1, n) ** 1.4
    y = np.sqrt(np.maximum(R * R - (l - s) ** 2, 0)) + r - R
    if not pointe:
        return list(zip(s, y))
    k = s[y > pointe]
    s0 = k[0] * 0.98
    y0 = math.sqrt(R * R - (l - s0) ** 2) + r - R
    d = s0 - y0 * 0.8                       # la pointe rognée : ramenée à l'origine
    points = dome(y0, y0 * 0.8, 5, d) + [(a, b) for a, b in zip(s, y) if a > s0]
    return [((a - d) * l / (l - d), b) for a, b in points]


def corps(contour, plan='corps', sorte='corps', n=40, pas=(1, 4), densite=1.0, y=0.0, z=0.0):
    """Surface de révolution d'axe s, par son contour (s, r) de l'avant vers l'arrière ; il peut
    rentrer dans une tuyère. Peinture : q = (s, angle en radians, r)."""
    S, R = np.array(contour, float).T
    a = np.linspace(-math.pi / 2, 1.5 * math.pi, n + 1)
    A = np.stack([np.repeat(S[:, None], n + 1, 1), y + R[:, None] * np.cos(a), z + R[:, None] * np.sin(a)], 2)
    u = cumul(np.hypot(np.diff(S), np.diff(R)))
    uv = np.stack([np.repeat(u[:, None], n + 1, 1), np.repeat(a[None] * R.max(), len(S), 0)], 2)
    q = np.stack([A[..., 0], np.repeat(a[None], len(S), 0), np.repeat(R[:, None], n + 1, 1)], 2)
    nappe(A, uv, plan, sorte, np.stack([S, 0 * S + y, 0 * S + z], 1), pas, q=q, densite=densite)


# Section d'un aileron : (part de la corde, part de l'épaisseur), dessus puis dessous.
LOSANGE = ([(0, 0), (0.22, 0.5), (0.72, 0.5), (1, 0)], [(1, 0), (0.72, -0.5), (0.22, -0.5), (0, 0)])
TOLE = ([(0, 0.5), (1, 0.5)], [(1, -0.5), (0, -0.5)])


def aileron(sections, angle, plan='aileron', sorte='aileron', forme=LOSANGE, y=0.0, z=0.0, courbe=0.0, pas=(1, 1),
            densite=1.0, vrille=0.0):
    """Aileron vers `angle` : `sections` = [(r, s du bord d'attaque, s du bord de fuite, épaisseur)], de
    l'emplanture au bout. `courbe` : courbure (1/m) d'une lame enroulée autour du corps ; `vrille` : son
    inclinaison (degrés) autour de sa base, comme un aileron planté de biais. Peinture : q = (s, r,
    face × (1 + part de la corde))."""
    f = math.radians(angle)
    r0 = sections[0][0]
    v = math.radians(vrille)
    avant = min(a for _, a, _, _ in sections)
    corde = max(b for _, _, b, _ in sections) - avant
    dessus, dessous = forme
    A, U, Q = [], [], []
    for r, a, b, e in [*sections, (*sections[-1][:3], 0.0)]:
        h = r - r0
        w = h * courbe
        e_r = np.array((0, math.cos(f + v), math.sin(f + v)))
        e_t = np.array((0, -math.sin(f + v), math.cos(f + v)))
        base = np.array((0, y + r0 * math.cos(f), z + r0 * math.sin(f)))
        base = base + (e_r * math.sin(w) + e_t * (1 - math.cos(w))) / courbe if courbe else base + e_r * h
        normale = e_t * math.cos(w) - e_r * math.sin(w)
        L, u, q = [], [], []
        for face, points in ((1, dessus), (-1, dessous), (0, dessus[:1])):
            for c, t in points:
                s = a + c * (b - a)
                L.append(base + (s, 0, 0) + normale * t * e)
                x = s - avant               # une face, puis l'autre, dépliées autour du bord de fuite
                u.append((x if face > 0 else 2 * corde + 0.004 - x if face else 2 * corde + 0.008, h))
                q.append((s, r, (face or -1) * (1 + c)))
        A.append(L); U.append(u); Q.append(q)
    A = np.array(A)
    nappe(A, U, plan, sorte, A.mean(1), pas, q=np.array(Q), densite=densite)


def ailerons(sections, angles, **k):
    """Le même aileron autour du corps ; tous partagent la même peinture."""
    for a in angles:
        aileron(sections, a, **k)


CROIX, PLUS = (45, 135, 225, 315), (0, 90, 180, 270)


def conduit(s0, s1, angle, rayon, l, h, plan='conduit', sorte='conduit', bout=0.03, n=8, pas=(0, 0), densite=1.0,
            raide=2.6):
    """Goulotte ou bossage posé sur le corps, de s0 à s1 : largeur `l`, hauteur `h`, bouts fuyants sur
    `bout`. `rayon` : du corps, ou fonction de s. Peinture : q = (s, écart à l'axe du conduit, hauteur)."""
    f = math.radians(angle)
    e_r, e_t = np.array((0, math.cos(f), math.sin(f))), np.array((0, -math.sin(f), math.cos(f)))
    a = np.linspace(0, math.pi, n + 1)
    c, d = sp(np.cos(a), raide), sp(np.sin(a), raide)
    A, U, Q, C = [], [], [], []
    for s, k in ((s0, 0.0), (s0 + bout * 0.4, 0.75), (s0 + bout, 1.0), (s1 - bout, 1.0), (s1 - bout * 0.4, 0.75),
                 (s1, 0.0)):
        r = rayon(s) if callable(rayon) else rayon
        t = l / 2 * (0.55 + 0.45 * k) * c
        haut = np.sqrt(np.maximum(r * r - t * t, 0)) - 0.002 + h * k * d
        A.append((s, 0, 0) + t[:, None] * e_t + haut[:, None] * e_r)
        U.append(np.stack([0 * a + s - s0, a / math.pi * (l + 1.4 * h)], 1))
        Q.append(np.stack([0 * a + s, t, h * k * d], 1))
        C.append((s, 0, 0) + e_r * r * 0.6)
    nappe(A, U, plan, sorte, C, pas, q=np.array(Q), densite=densite)


def anneau_de_levage(s, r, h=0.05, l=0.055, e=0.007, sorte='anneau'):
    """Anneau de suspension forgé, sur le dessus du corps de rayon `r`."""
    P = [(s - l / 2, 0, r - 0.004), (s - l / 2, 0, r + h * 0.55), (s - l * 0.3, 0, r + h * 0.92), (s, 0, r + h),
         (s + l * 0.3, 0, r + h * 0.92), (s + l / 2, 0, r + h * 0.55), (s + l / 2, 0, r - 0.004)]
    tuyau(P, e, sorte, n=6, lisse=True)


def gaine(sections, plan, sorte, e=5.0, n=24, pas=(1, 2), densite=1.0, creux=0.0, angle=0.0, **k):
    """Fuseau à section rectangulaire arrondie : `sections` = [(s, y, z, demi-largeur, demi-hauteur)] ;
    `creux` : profondeur de l'ouverture de l'avant (prise d'air) ; `angle` : tournée d'autant autour de
    l'axe. Peinture : q = (s, y, z)."""
    g = math.radians(angle)
    M = np.array([[1, 0, 0], [0, math.cos(g), math.sin(g)], [0, -math.sin(g), math.cos(g)]])
    A = [anneau(s, y, l, l, z - h, z + h, e, n) for s, y, z, l, h in sections]
    if creux:
        s, y, z, l, h = sections[0]
        m = 0.86
        dedans = [anneau(s, y, l * m, l * m, z - h * m, z + h * m, e, n),
                  anneau(s + creux, y, l * m * 0.8, l * m * 0.8, z - h * m * 0.8, z + h * m * 0.8, e, n),
                  np.repeat([[s + creux, y, z]], n + 1, 0)]
        peau(np.array([A[0], dedans[0]]) @ M, plan + '-levre', 'levre', (1, pas[1]) if pas[0] else pas,
             densite=densite)
        NAPPES[-1].sens = np.array((-1.0, 0.0, 0.0))
        peau(np.array(dedans) @ M, 'creux-' + plan, 'creux', (1, pas[1]) if pas[0] else pas, densite=0.3)
        inverser(1)
    else:
        s, y, z, _, _ = sections[0]
        A = [np.repeat([[s, y, z]], n + 1, 0)] + A
    s, y, z, _, _ = sections[-1]
    A.append(np.repeat([[s, y, z]], n + 1, 0))
    peau(np.array(A) @ M, plan, sorte, pas, densite=densite, q=np.array(A), **k)


# ---------------------------------------------------------------------------
# Peinture.


def ecart(a, b):
    """Écart d'angle de b à a, dans [-π, π[."""
    return (a - b + math.pi) % TOUR - math.pi


def user(t, p, d, graine, force=1.0):
    """Peinture qui a servi : nuances, filets d'air le long du corps de diamètre `d`, grain, éraflures."""
    p = p / d
    t.eclat(force * (0.075 * bruit(p * 0.9, graine) + 0.055 * bruit(p * (0.8, 3.2, 3.2), graine + 1)
                     + 0.04 * bruit(p * (3.0, 13.0, 13.0), graine + 2) + 0.03 * bruit(p * 34.0, graine + 3)))
    k = np.clip(bruit(p * (1.6, 30.0, 30.0), graine + 4) - 0.72, 0, 1) * np.clip(bruit(p * 1.7, graine + 5), 0, 1)
    t.c += (ACIER.astype(np.float32) - t.c) * np.clip(k * 2.4 * force, 0, 0.45)[:, None].astype(np.float32)


def marquer(t, chaine, h, s, a, r, s0, angle, couleur, sens='long', force=0.92):
    """Marquage au pochoir de hauteur `h`, centré en (s0, angle) : `long`, lu le long du corps ; `tour`,
    lu autour du corps debout sur son culot."""
    lire, l = texte(chaine, h, ppm=40 / h, flou=t.flou * 0.35)
    a0 = math.radians(angle)
    d = ecart(a, a0) * r
    if sens == 'tour':
        u, v = d, s0 - s
    else:
        c = 1 if math.cos(a0) > -1e-6 else -1       # lisible de chaque côté
        u, v = c * (s - s0), c * d
    m = (np.abs(u) < l * 0.6) & (np.abs(v) < h * 1.2)
    if m.any():
        k = lire(u[m] + l / 2, v[m] + h / 2)[:, None] * force
        t.c[m] += ((np.asarray(couleur) - t.c[m]) * k).astype(np.float32)


def peindre_corps(fond, d, graine, zones=(), joints=(), vis=(), trappes=(), taches=(), textes=(), usure=1.0,
                  suie=None, nu=(), creux=None):
    """Peinture d'un corps de diamètre `d` ; q = (s, angle, r).

    `zones` : anneaux (s0, s1, couleur) ; `joints` : abscisses ; `vis` : couronnes (s, nombre, rayon,
    angle de la première) ; `trappes` : (s0, s1, angle, largeur) ; `taches` : (s0, s1, angle, largeur,
    couleur) ; `textes` : (chaîne, hauteur, s, angle, couleur, sens) ; `suie` : noircie à partir de cette
    abscisse ; `nu` : anneaux de métal nu, tourné (s0, s1, couleur) ; `creux` : (s, r), intérieur de la tuyère,
    en deçà de ce rayon après cette abscisse."""
    def f(q, flou):
        s, a, r = q.T
        t = Toile(len(q), fond, flou)
        p = np.stack([s, np.cos(a) * r, np.sin(a) * r], 1)
        for s0, s1, c in zones:
            t.pose(np.maximum(s0 - s, s - s1), c)
        for s0, s1, angle, l, c in taches:
            t.pose(boite(s, ecart(a, math.radians(angle)) * r, s0, s1, -l / 2, l / 2, min(l, s1 - s0) * 0.12), c)
        for chaine, h, s0, angle, c, sens in textes:
            marquer(t, chaine, h, s, a, r, s0, angle, c, sens)
        user(t, p, d, graine, usure)
        for s0, s1, c in nu:
            t.pose(np.maximum(s0 - s, s - s1), c)
            dedans = np.clip(0.5 - np.maximum(s0 - s, s - s1) / flou, 0, 1)
            t.eclat(dedans * (0.07 * np.sin(s * TOUR / (d * 0.028)) + 0.10 * bruit(p / d * (26.0, 1.2, 1.2), graine + 7)
                              + 0.12 * np.sin(2 * a + 0.8) * np.cos(a * 3)))
        e = max(d * 0.006, flou * 0.45)
        for s0 in joints:
            t.trait(s - s0, NOIR, l=e, force=0.62)
            t.trait(s - s0 - 2.6 * e, (1, 1, 1), l=e * 0.7, force=0.12)
            k = np.clip(1 - np.abs(s - s0) / (d * 0.09), 0, 1) ** 2         # crasse, puis écaillures
            t.eclat(-0.16 * usure * k * (0.6 + 0.6 * bruit(p / d * (2.0, 9.0, 9.0), graine + 9)))
            k = np.clip(k * 1.3 + bruit(p / d * 21.0, graine + 10) - 1.42, 0, 1) * 1.8
            t.c += (ACIER.astype(np.float32) - t.c) * np.clip(k * usure, 0, 0.7)[:, None].astype(np.float32)
        for s0, s1, angle, l in trappes:
            y = ecart(a, math.radians(angle)) * r
            b = boite(s, y, s0, s1, -l / 2, l / 2, min(l, s1 - s0) * 0.18)
            t.trait(b, NOIR, l=e * 0.8, force=0.55)
            m = min(l, s1 - s0) * 0.16
            for x in (s0 + m, s1 - m):
                for w in (m - l / 2, l / 2 - m):
                    boulon(t, np.hypot(s - x, y - w), max(d * 0.011, flou))
        for s0, n, rayon, debut in vis:
            k = ecart((a - math.radians(debut)) * n, 0.0) / n
            boulon(t, np.hypot(s - s0, k * r), max(rayon, flou))
        if suie is not None:
            k = np.clip((s - suie) / (0.9 * d), 0, 1) * (0.62 + 0.3 * bruit(p / d * (1.2, 5.0, 5.0), graine + 8))
            t.c += (SUIE.astype(np.float32) - t.c) * np.clip(k, 0, 0.88)[:, None].astype(np.float32)
        if creux:
            t.pose(np.maximum(creux[0] - s, r - creux[1]), SUIE * 0.8, 0.94)
        return t.c
    return f


def boulon(t, r, rayon):
    """Tête de vis noyée : cuvette sombre, métal clair."""
    t.pose(r - rayon * 1.5, NOIR, 0.55)
    t.pose(r - rayon, ACIER * 0.8, 0.85)
    t.pose(r - rayon * 0.4, NOIR, 0.7)


def peindre_aileron(fond, d, graine, joints=(), vis=(), textes=(), attaque=0.5, retourne=False):
    """Aileron ; q = (s, r, face × (1 + part de la corde)). `joints` : rayons ; `vis` : (s, r) ;
    `textes` : (chaîne, hauteur, s, r, couleur), le haut vers le bout de l'aileron, ou vers le corps
    (`retourne`) ; `attaque` : usure du bord d'attaque."""
    def f(q, flou):
        s, r, c = q.T
        t = Toile(len(q), fond, flou)
        for chaine, h, s0, r0, couleur in textes:
            lire, l = texte(chaine, h, ppm=40 / h, flou=flou * 0.35)
            u, v = np.sign(c) * (s0 - s), r - r0 - h / 2                # lisible sur les deux faces
            k = lire((-u if retourne else u) + l / 2, (-v if retourne else v) + h / 2)[:, None] * 0.9
            t.c += ((np.asarray(couleur) - t.c) * k).astype(np.float32)
        user(t, np.stack([s, r, np.sign(c) * d], 1), d, graine)
        e = max(d * 0.006, flou * 0.45)
        for r0 in joints:
            t.trait(r - r0, NOIR, l=e, force=0.55)
        for s0, r0 in vis:
            boulon(t, np.hypot(s - s0, r - r0), max(d * 0.013, flou))
        k = np.abs(c) - 1
        k = np.clip(1 - k / 0.05, 0, 1) * (0.55 + 0.6 * bruit(np.stack([s, r, 0 * s], 1) / d * 14.0, graine + 6))
        t.c += (ACIER.astype(np.float32) - t.c) * np.clip(k * attaque, 0, 0.85)[:, None].astype(np.float32)
        return t.c
    return f


def peindre_metal(couleur, d, graine, force=1.0):
    """Pièce de métal nu ou de peinture unie, au repère q quelconque en mètres."""
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        user(t, q, d, graine, force)
        return t.c
    return f


def peindre_noir(q, flou):
    """Fond d'une tuyère ou d'une prise d'air."""
    t = Toile(len(q), SUIE * 0.7, flou)
    t.eclat(0.2 * bruit(q * 60.0, 1301))
    return t.c

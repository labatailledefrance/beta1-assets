# Avions à hélices (E-01) : outils communs à hercules.py, bombardiers_eau.py et drones.py, au-dessus de cellule.py.
# Ne se lance pas seul.
#
# Repère de construction : s (distance au nez), y (gauche), z (hauteur au sol). Fuselages décrits par stations, ailes
# cambrées, dérives, fuseaux, hélices ; et leur peinture (panneaux, gouvernes, suie, inscriptions).
import math
import numpy as np

from nappes import *
from cellule import *

FR_CLAIR = np.array((168, 172, 174)) / 255


class Fuselage:
    """Fuselage : stations (s, demi-largeur, haut, bas), hauteur relative de sa plus grande largeur, et exposants des
    coupes en haut et en bas (2 : rond, plus : carré, moins : en V), constants ou en tables (s, valeur)."""

    def __init__(self, cles, milieu=0.5, haut=2.0, bas=2.0):
        self.cles = np.array(cles, float)
        self.t = np.sqrt(self.cles[:, 0])
        self.tables = [((0.0, v), (99.0, v)) if np.isscalar(v) else v for v in (milieu, haut, bas)]

    def en(self, s):
        """Demi-largeur, haut, bas, hauteur du maître-couple, exposants."""
        s = np.asarray(s, float)
        w, zh, zb = (pchip(self.t, self.cles[:, k], np.sqrt(s)) for k in (1, 2, 3))
        k, eh, eb = (pchip(*zip(*t), s) for t in self.tables)
        return w, zh, zb, zb + k * (zh - zb), eh, eb

    def haut(self, s):
        return float(self.en(np.array([s]))[1][0])

    def bas(self, s):
        return float(self.en(np.array([s]))[2][0])

    def flanc(self, s, z):
        """Demi-largeur à la hauteur z."""
        w, zh, zb, zc, eh, eb = (float(v[0]) for v in self.en(np.array([s])))
        h, e = ((zh - zc), eh) if z > zc else ((zc - zb), eb)
        return w * max(1 - min(abs(z - zc) / max(h, 1e-6), 1) ** e, 0) ** (1 / e)

    def dessous(self, s, y):
        """Hauteur du ventre à l'écart y de l'axe."""
        w, _, zb, zc, _, eb = self.en(s)
        return zc - (zc - zb) * np.maximum(1 - np.minimum(np.abs(y) / w, 1) ** eb, 0) ** (1 / eb)

    def ouvrir(self, piece, s0, s1, y, l, nom):
        """Ouverture du train, en noir au ras du ventre (voir `logement`) : de s0 à s1, sur `l` de part et d'autre de y."""
        s, v = np.meshgrid(np.linspace(s0, s1, 7), np.linspace(y - l, y + l, 5), indexing='ij')
        P = np.stack([s, v, self.dessous(s, v) - 0.008], axis=2)
        nappe(P, P[..., :2] - (0, y), 'logement-' + nom, 'noir', (0, 0, -1), (2, 2), piece=piece)

    def tendre(self, s, plan='fuselage', sorte='fuselage', n=29, pas=(3, 4)):
        s = np.unique(np.round(np.concatenate([np.atleast_1d(x) for x in s]), 5))
        w, zh, zb, zc, eh, eb = self.en(s)
        a = np.linspace(-math.pi / 2, math.pi / 2, n)
        c, si = np.cos(a)[None], np.sin(a)[None]
        e = np.where(si > 0, eh[:, None], eb[:, None])
        y = w[:, None] * np.abs(c) ** (2 / e)
        z = zc[:, None] + np.where(si > 0, (zh - zc)[:, None], (zc - zb)[:, None]) * sp(si, e)
        y[:, [0, -1]] = 0.0
        deux_flancs(np.stack([np.repeat(s[:, None], n, 1), y, z], axis=2), plan, sorte, np.stack([s, 0 * s, zc], axis=1), pas)


class Surface:
    """Surface portante droite : coupes (envergure, bord d'attaque, bord de fuite, cote, épaisseur relative) ; `lisse` :
    bords courbes."""

    def __init__(self, coupes, lisse=False):
        self.c = np.array(coupes, float)
        self.f = pchip if lisse else (lambda x, y, t: np.interp(t, x, y))

    def en(self, y):
        """Bord d'attaque, bord de fuite, cote, épaisseur relative."""
        return tuple(self.f(self.c[:, 0], self.c[:, k], np.clip(y, self.c[0, 0], self.c[-1, 0])) for k in (1, 2, 3, 4))

    def corde(self, s, y):
        """Position dans la corde (0 : bord d'attaque), et corde."""
        ba, bf, _, _ = self.en(y)
        return (s - ba) / np.maximum(bf - ba, 1e-3), bf - ba


def cambre(n, ep, cambrure=0.0):
    """Profil : abscisses, extrados, intrados."""
    t = (1 - np.cos(np.linspace(0, math.pi, n))) / 2
    e = 5 * ep * (0.2969 * np.sqrt(t) - 0.126 * t - 0.3516 * t ** 2 + 0.2843 * t ** 3 - 0.1015 * t ** 4)
    c = 4 * cambrure * t * (1 - t)
    e[-1] = max(e[-1], 0.002)
    return t, c + e, c - e


def aile(S, ys, nom, sorte, n=15, cambrure=0.012, pas=(3, 4), arrondi=0.35, bout='uni'):
    """Aile horizontale et sa symétrique : `<sorte>-dessus`, `<sorte>-dessous` ; `arrondi` : longueur du saumon."""
    fin = S.c[-1, 0]
    H, B = [], []
    for y in sorted({*ys, *(fin - arrondi * (1 - np.array([0, 0.5, 0.8, 0.95, 1.0])))}):
        ba, bf, z, ep = (float(v) for v in S.en(y))
        k = max(0.0, (y - fin + arrondi) / arrondi) if arrondi else 0.0
        t, h, b = cambre(n, ep * math.sqrt(max(1 - k * k, 0.02)), cambrure)
        ba += 0.45 * arrondi * k ** 2.5
        bf -= 0.15 * arrondi * k ** 2.5
        c = bf - ba
        for L, e in ((H, h), (B, b)):
            L.append(np.stack([ba + t * c, 0 * t + y, z + e * c], axis=1))
    H, B = np.array(H), np.array(B)
    for P, cote, g in ((H, 'dessus', 1), (B, 'dessous', -1)):
        nappe(P, P[..., [1, 0]], f'{nom}-{cote}', f'{sorte}-{cote}', (0, 0, g), pas, miroir=True)
    P = np.stack([H[-1], B[-1]])
    nappe(P, P[..., [0, 2]], nom + '-bout', bout, (0, 1, 0), (1, pas[1]), miroir=True)
    P = np.stack([H[:, -1], B[:, -1]])
    nappe(P, np.stack([P[..., 1], P[..., 2] * 0 + np.array([[0.0], [0.05]])], axis=2), nom + '-fuite', bout, (1, 0, 0),
          (1, pas[0]), miroir=True)


def derive(S, zs, nom='derive', sorte='derive', n=15, pas=(3, 4), y=0.0, fuite='uni', pied=False):
    """Dérive dans le plan y : `S` a la hauteur pour envergure ; deux faces, deux peintures ; coiffée en haut, et en bas
    si `pied`."""
    C = []
    for z in zs:
        ba, bf, _, ep = (float(v) for v in S.en(z))
        t, h, _ = cambre(n, ep)
        C.append(np.stack([ba + t * (bf - ba), h * (bf - ba), 0 * t + z], axis=1))
    P = np.array(C)
    m = np.array([1.0, -1.0, 1.0])
    for g, cote in ((1, 'gauche'), (-1, 'droite')):
        nappe(P * (1, g, 1) + (0, y, 0), P[..., [0, 2]], f'{nom}-{cote}', sorte, (0, g, 0), pas)
    b = np.stack([P[:, -1], P[:, -1] * m])
    nappe(b + (0, y, 0), np.stack([b[..., 2], b[..., 1]], axis=2), nom + '-fuite', fuite, (1, 0, 0), (1, pas[0]))
    for k, g in ((-1, 1), *(((0, -1),) if pied else ())):
        b = np.stack([P[k], P[k] * m])
        nappe(b + (0, y, 0), b[..., :2], f'{nom}-coiffe{k}', fuite, (0, 0, g), (1, pas[1]))


def fuseau(cles, y, plan, sorte, z=0.0, e=2.2, n=20, pas=(3, 4), miroir=True, centre=None, **k):
    """Corps profilé : cles (s, demi-largeur, haut, bas), à la hauteur `z` ; `centre` : la peinture y est relative."""
    A = np.array([anneau(s, y, w, w, z + b, z + h, e, n) for s, w, h, b in cles])
    peau(A, plan, sorte, pas, miroir=miroir, q=None if centre is None else A - np.asarray(centre, float), **k)


def helice(piece, o, R, pales, sens, corde, cone, cimeterre=0.0, pied=0.19, calage=(62, 36), recul=0.2, plan='', n=7,
           arriere=False):
    """Hélice d'axe X dans la pièce `piece`, de centre `o` : `corde` = [(rayon relatif, corde relative à R)], `cone` =
    [(avance, rayon)] ; `cimeterre` : flèche du bout ; `sens` : miroir des pales ; `arriere` : hélice propulsive."""
    o = np.asarray(o, float)
    g = -1 if arriere else 1
    peau([anneau(o[0] - g * a, o[1], r, r, o[2] - r, o[2] + r, 2.0, 20) for a, r in cone], 'cone' + plan, 'cone', (2, 4), piece=piece)
    x = np.array([pied, 0.26, 0.36, 0.5, 0.65, 0.78, 0.88, 0.945, 0.98, 1.0])
    c = np.interp(x, *zip(*corde)) * R
    c[-1] *= 0.45
    fl = -cimeterre * R * np.clip((x - 0.55) / 0.45, 0, 1) ** 2 + 0.25 * cimeterre * R * np.exp(-((x - 0.5) / 0.22) ** 2)
    ca = np.radians(np.interp(x, [pied, 1.0], calage))
    ep = np.interp(x, [pied, 0.27, 0.45, 0.8, 1.0], [0.45, 0.24, 0.12, 0.07, 0.05])
    F = [[], []]
    for i in range(len(x)):
        t, h, b = cambre(n, ep[i], 0.02)
        for f, e in zip(F, (h, b)):
            u, e_ = (0.5 - t) * c[i], e * c[i]
            tang = (u + fl[i]) * math.cos(ca[i]) - e_ * math.sin(ca[i])
            f.append(np.stack([-g * (u * math.sin(ca[i]) + e_ * math.cos(ca[i])) + g * recul, tang * sens, 0 * t + x[i] * R], axis=1))
    normale = np.array([-math.cos(0.9) * g, -math.sin(0.9) * sens, 0.0])
    t = np.repeat(((1 - np.cos(np.linspace(0, math.pi, n))) / 2)[None], len(x), 0)
    X = np.repeat(x[:, None], n, 1)
    uv = np.stack([X * R, fl[:, None] + (0.5 - t) * c[:, None]], axis=2)
    for k in range(pales):
        a = 2 * math.pi * k / pales + 0.2
        M = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
        for f, nom, s in zip(F, ('pale-avant', 'pale-arriere'), (1, -1)):
            nappe(np.array(f) @ M.T + o, uv, nom + plan, 'pale', M @ (normale * s), (4, 3), q=np.stack([X, t, 0 * t], axis=2),
                  piece=piece, densite=2.0)


def cone_rond(l, r, n=8, bout=0.25, pointe=2.0):
    """Profil d'une casserole d'hélice, de sa pointe à son bord arrière."""
    t = 1 - np.cos(np.linspace(0, math.pi / 2, n))
    return [(l * (1 - v), r * math.sqrt(max(1 - (1 - v) ** pointe, 0))) for v in t] + [(-bout, r * 0.98), (-bout - 0.01, 0.0)]


# ---------------------------------------------------------------------------
# Peinture.


def peindre_pale_avion(couleur, bout, bandes=((0.94, 2.0),), graine=701, blindage=0.45, usure=1.0):
    """Pale : q = (rayon relatif, position dans la corde) ; `bandes` : intervalles de rayon de la couleur du bout."""
    def f(q, flou):
        r, c, _ = q.T
        t = Toile(len(q), couleur, flou)
        t.eclat(0.12 * usure * bruit(np.stack([r * 14, c * 5, 0 * r], 1), graine))
        t.pose(np.where(r > blindage, (c - 0.10) * 0.45, 9.0), METAL * 0.75, 0.85)
        for a, b in bandes:
            t.pose(np.maximum(a - r, r - b) * 2.0, bout)
        t.eclat(-0.12 * usure * np.clip(bruit(np.stack([r * 30, c * 9, 0 * r], 1), graine + 2), 0, 1))
        return t.c
    return f


def peindre_voilure(S, dessus, couleur, graine, gouvernes=(), charniere=0.74, longerons=(0.14, 0.42, 0.58), nervures=(),
                    suie=(), degivrage=None, decor=None, marche=None):
    """Aile : panneaux, bord d'attaque dégivré (couleur), gouvernes (y des coupures), suie derrière les moteurs ;
    `decor` (toile, s, y absolu, z, corde relative, corde)."""
    def f(q, flou):
        s, y, z = q.T
        a = np.abs(y)
        c, l = S.corde(s, a)
        t = Toile(len(q), couleur, flou)
        for x in longerons:
            t.trait((c - x) * l, force=0.4, l=0.006)
        for x in nervures:
            t.trait(a - x, force=0.36, l=0.006, ou=(c < charniere))
        i, j = np.searchsorted(longerons, c), np.searchsorted(nervures, a) if len(nervures) else 0
        h = np.sin(i * 91.7 + j * 47.3 + dessus * 7.7 + graine) * 43758.5
        t.eclat((h - np.floor(h) - 0.5) * 0.045)
        patine(t, q, graine, (0.35, 2.4, 1.0))
        if decor:
            decor(t, s, a, z, c, l)
        if len(gouvernes):
            t.trait((c - charniere) * l, NOIR, force=0.8, l=0.014, ou=(a > gouvernes[0]) & (a < gouvernes[-1]))
            for x in gouvernes:
                t.trait(a - x, NOIR, force=0.75, l=0.012, ou=(c > charniere))
        if marche and dessus:
            t.trait(np.where((c > 0.12) & (c < 0.68), a - marche, 9.0), NOIR, force=0.4, l=0.014)
        if degivrage is not None:
            t.pose((c - 0.055) * l, degivrage, 0.85)
            t.trait((c - 0.055) * l, force=0.6, l=0.008)
        for ym, k in suie:
            t.eclat(-k * np.exp(-((a - ym) / 0.42) ** 2) * np.clip((c - 0.35) * 3, 0, 1) * (0.8 + 0.4 * bruit(q * np.array((0.5, 6, 1)), graine + 7)))
        k = np.clip(bruit(np.stack([s * 0.3, y * 6.0, z * 0], 1), graine + 9), 0, 1) ** 2 * np.clip(c * 1.5, 0, 1)
        t.eclat(-0.08 * k)
        return t.c
    return f


def peindre_derive(S, couleur, graine, charniere=0.70, bas=None, joints=(), decor=None, degivrage=None, trims=()):
    """Dérive : gouverne de direction, panneaux, bord d'attaque ; `decor` (toile, s, y, z, corde relative, corde)."""
    def f(q, flou):
        s, y, z = q.T
        c, l = S.corde(s, z)
        t = Toile(len(q), couleur, flou)
        toles(t, c * 4, z, [0.5, 1.6], list(joints), graine)
        patine(t, q, graine + 1, (0.6, 1.0, 1.4))
        if decor:
            decor(t, s, y, z, c, l)
        t.trait((c - charniere) * l, NOIR, force=0.8, l=0.014, ou=(z > (bas or -9)))
        for x in trims:
            t.trait(z - x, NOIR, force=0.7, l=0.012, ou=(c > charniere))
        if degivrage is not None:
            t.pose(np.where(z > (bas or -9), (c - 0.05) * l, 9.0), degivrage, 0.85)
        k = np.clip(bruit(np.stack([s * 0.4, y * 0, z * 6.0], 1), graine + 5), 0, 1) ** 2
        t.eclat(-0.06 * k * np.clip(c * 1.5, 0, 1))
        return t.c
    return f


def peindre_fuseau(couleur, graine, joints=(), decor=None, suie=None, sale=1.0):
    """Nacelle, réservoir ou carénage : q relative à son centre ; `suie` = (début, longueur)."""
    def f(q, flou):
        d, y, z = q.T
        t = Toile(len(q), couleur, flou)
        toles(t, d, z, list(joints), [-0.35, 0.3], graine, 0.6, 0.028)
        patine(t, q, graine + 1, (0.7, 2.5, 2.5), 1.2 * sale)
        if decor:
            decor(t, d, y, z)
        if suie:
            k = np.clip((d - suie[0]) / suie[1], 0, 1) * np.clip(0.7 - z, 0, 1)
            t.eclat(-0.45 * k * (0.8 + 0.35 * bruit(q * np.array((0.8, 6, 6)), graine + 5)))
        return t.c
    return f


def drapeau(t, s, z, s0, z0, h, ou=True):
    """Petit drapeau français, bleu vers l'avant."""
    for k, col in enumerate((BLEU_FR, BLANC_FR, ROUGE_FR)):
        t.pose(np.where(ou, boite(s - s0, z - z0, k * h / 2, (k + 1) * h / 2 + 0.004, 0, h), 9.0), col)


def protection_civile(t, a, h, r, ou=True):
    """Emblème de la protection civile : triangle bleu sur un rond orange ; `a`, `h` depuis son centre."""
    t.pose(np.where(ou, np.hypot(a, h) - r, 9.0), np.array((232, 122, 32)) / 255)
    P = [(r * 0.86 * math.cos(k), r * 0.86 * math.sin(k)) for k in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
    t.pose(np.where(ou, poly(a, h, P[::-1]), 9.0), np.array((30, 44, 120)) / 255)


def inscription(t, chaine, h, s, z, s0, z0, gauche, couleur, force=0.92, ou=1.0, centre=False, italique=0.0):
    """Texte d'un flanc, lisible des deux côtés ; `s0` : son début vers l'avant (ou son milieu)."""
    f, l = texte(chaine, h, ppm=max(60, 40 / h), flou=min(0.012, h * 0.04))
    s0 = s0 - l / 2 if centre else s0
    a = np.where(gauche, s - s0, s0 + l - s) - italique * (z - z0)
    m = f(a, z - z0) * ou * force
    t.c += (np.asarray(couleur, np.float32) - t.c) * m[:, None].astype(np.float32)

# Formes et peintures des armes et outils vus seuls (E-01) : importé par fusils.py, mitrailleuses.py et materiel.py,
# que rassemble armement.py. (Dans les mains des soldats : armes.py, bien plus simple.)
#
# Tout se dessine en DÉCIMÈTRES : les outils communs, faits pour des véhicules, gardent leurs proportions. `reduire`
# rend les mètres à la fin, sans toucher à la peinture. Repère : origine au sommet de la poignée, +X vers la bouche,
# +Y gauche, +Z haut. Cotes publiques, le reste relevé sur des photographies (approché, à vérifier).
#
# `aretes` cuit, avant la peinture, où sont les arêtes vives : c'est là que le métal et le bois s'usent.
import nappes
from roulants import *

NOIR_ARME = np.array((41, 42, 44)) / 255
ACIER = np.array((62, 63, 65)) / 255
POLYMERE = np.array((36, 37, 38)) / 255
GOMME = np.array((29, 29, 30)) / 255
SABLE = np.array((139, 121, 90)) / 255
NOYER = np.array((94, 57, 33)) / 255
LAITON = np.array((172, 136, 62)) / 255
BLANC_MARQUE = np.array((196, 197, 192)) / 255
NU = np.array((128, 129, 130)) / 255        # métal mis à nu


# ---------------------------------------------------------------------------
# Formes.


def contour(a, b, r, k=2):
    """Rectangle arrondi (2a × 2b) fermé, du milieu du bas vers +a ; `k` pans par coin."""
    r = max(min(r, a * 0.999, b * 0.999), 1e-4)
    t = np.linspace(0, math.pi / 2, k + 1)
    P = [(0.0, -b)]
    for u, v, d in ((1, -1, -0.5), (1, 1, 0.0), (-1, 1, 0.5), (-1, -1, 1.0)):
        P += [(u * (a - r) + r * math.cos(d * math.pi + x), v * (b - r) + r * math.sin(d * math.pi + x)) for x in t]
    return np.array(P + [(0.0, -b)])


def fermer(A):
    bout = lambda a: a * 0 + a[:-1].mean(0)
    return [bout(A[0]), *A, bout(A[-1])]


def fut(coupes, sorte, plan=None, y=0.0, r=0.03, k=2, ch=0.012, pas=1, **o):
    """Volume le long de X : `coupes` = [(x, demi-largeur, bas, haut[, rayon des coins])], bouts chanfreinés de `ch`."""
    C = [(*c[:4], c[4] if len(c) > 4 else r) for c in coupes]
    if ch:
        s = 1 if C[-1][0] > C[0][0] else -1
        biseau = lambda c, x: (x, c[1] - ch, c[2] + ch, c[3] - ch, max(c[4] - ch, 0.002))
        a, b = C[0], C[-1]
        C = [biseau(a, a[0]), (a[0] + s * ch, *a[1:]), *C[1:-1], (b[0] - s * ch, *b[1:]), biseau(b, b[0])]
    A = []
    for x, w, zb, zh, q in C:
        c = contour(w, (zh - zb) / 2, q, k)
        A.append(np.stack([0 * c[:, 0] + x, y + c[:, 0], (zb + zh) / 2 + c[:, 1]], 1))
    peau(fermer(A), plan or plan_neuf(sorte), sorte, (pas, k + 1) if pas else (0, 0), **o)


def membre(coupes, sorte, plan=None, y=0.0, r=0.04, k=2, ch=0.012, pas=1, **o):
    """Volume le long d'une ligne du plan (x, z) : `coupes` = [(x, z, angle, demi-longueur, demi-largeur[, rayon])] ;
    `angle` (degrés) : sens de la longueur de la coupe, 0 vers +X."""
    C = [(*c[:5], c[5] if len(c) > 5 else r) for c in coupes]
    if ch:
        def biseau(c, d):
            d = np.array((c[0] - d[0], c[1] - d[1])); d = d / np.linalg.norm(d) * ch
            return [(c[0] + d[0] * 0, c[1] + d[1] * 0, *c[2:]), (c[0] + d[0], c[1] + d[1], c[2], c[3] - ch, c[4] - ch, max(c[5] - ch, 0.002))]
        C = [*biseau(C[0], C[1])[::-1], *C[1:-1], *biseau(C[-1], C[-2])]
    A = []
    for x, z, a, l, w, q in C:
        c, a = contour(l, w, q, k), math.radians(a)
        A.append(np.stack([x + c[:, 0] * math.cos(a), y + c[:, 1], z + c[:, 0] * math.sin(a)], 1))
    peau(fermer(A), plan or plan_neuf(sorte), sorte, (pas, k + 1) if pas else (0, 0), **o)


def courbe(P, n):
    """Coupes adoucies en `n` rangs, le long de leur ligne (x, z)."""
    P = np.array(P, float)
    s = cumul(np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1])))
    return [tuple(x) for x in np.stack([pchip(s, P[:, k], np.linspace(0, s[-1], n)) for k in range(P.shape[1])], 1)]


def plat(C, y0, y1, sorte, plan=None, ch=0.008, pas=(1, 1), miroir=False):
    """Pièce découpée dans le plan (x, z), étoilée depuis son milieu, aux bords chanfreinés."""
    C = np.asarray(C, float)
    d = np.roll(C, -1, 0) - np.roll(C, 1, 0)
    n = np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    if np.einsum('ij,ij->', C - C.mean(0), n) < 0:
        n = -n
    B = C - n * ch
    m = C.mean(0)
    s = 1 if y1 > y0 else -1
    rangs = [(C * 0 + m, y0), (B, y0), (C, y0 + s * ch), (C, y1 - s * ch), (B, y1), (C * 0 + m, y1)]
    A = [np.stack([q[:, 0], q[:, 0] * 0 + y, q[:, 1]], 1) for q, y in rangs]
    peau([np.concatenate([a, a[:1]]) for a in A], plan or plan_neuf(sorte), sorte, pas, miroir=miroir)


def rond(profil, sorte, z=0.0, y=0.0, n=20, plan=None, pas=(1, 2), **k):
    """Pièce de révolution d'axe X : `profil` = [(x, rayon)]."""
    tourne((0.0, y, z), (1, 0, 0), profil, sorte, n, plan, pas, **k)


def boulon(x, z, y, r, sorte='acier', h=0.012, n=8, creux=True):
    """Goupille ou tête de vis affleurante sur un flanc, du côté du signe de `y`."""
    s = 1 if y > 0 else -1
    p = [(0.0, r), (h * 0.6, r), (h, r * 0.8)]
    tourne((x, y, z), (0, s, 0), p + ([(h, r * 0.42), (h * 0.3, r * 0.36), (h * 0.3, 0.0)] if creux else [(h, 0.0)]), sorte, n, f'boulon-{sorte}-{r:.3f}-{creux}', (0, 0))


DENT = np.array([(-0.080, -0.004), (-0.106, 0.014), (-0.106, 0.021), (-0.088, 0.037), (0.088, 0.037), (0.106, 0.021), (0.106, 0.014), (0.080, -0.004)])


def rail(x0, x1, z, sorte='noir', y=0.0, haut=(0, 0, 1), base=0.03, dents=True):
    """Rail à crans de 21 mm posé en (y, z), ses dents au pas de 10 mm vers `haut`."""
    h = np.asarray(haut, float)
    l = np.cross(h, (1.0, 0.0, 0.0))
    o = np.array((0.0, y, z))
    point = lambda x, s: o + np.array((x, 0, 0)) + np.outer(s[:, 0], l) + np.outer(s[:, 1], h)
    S = np.array([(-0.080, -base), (-0.080, 0.0), (0.080, 0.0), (0.080, -base)])
    m = lambda s: s * 0 + s.mean(0)
    peau([point(x0, m(S)), point(x0, S), point(x1, S), point(x1, m(S))], plan_neuf(sorte), sorte, (1, 1))
    if dents:
        for x in np.arange(x0 + 0.02, x1 - 0.05, 0.1):
            A = [point(x, m(DENT)), point(x, DENT), point(x + 0.050, DENT), point(x + 0.050, m(DENT))]
            nappe(A, np.stack(np.broadcast_arrays(np.array([0, 0.06, 0.11, 0.17])[:, None], cumul(np.linalg.norm(np.diff(DENT, axis=0), axis=1))[None]), 2),
                  'dent-' + sorte, sorte, h, (0, 0))
        # Au loin, un seul bandeau à la hauteur des dents.
        S = np.array([(-0.106, 0.0), (-0.100, 0.034), (0.100, 0.034), (0.106, 0.0)])
        peau([point(x0, m(S)), point(x0, S), point(x1, S), point(x1, m(S))], plan_neuf(sorte), sorte, (1, 1), loin=True)


def lacet(P, r, sorte, plan=None, n=6, pas=(1, 2)):
    """Fil ou tringle courbe, bien ronde."""
    tuyau(P, r, sorte, n, pas, plan or plan_neuf(sorte), lisse=True)


def pontet(P, e, l, sorte, plan=None, pas=(2, 1), y=0.0, coins=True):
    """Lame de largeur 2 `l` et d'épaisseur `e` le long de `P` = [(x, z)] : pontet, étrier, ressort."""
    P = np.asarray(P, float)
    if coins:                                   # angles coupés : une ligne adoucie, de mêmes bouts
        a, b = P[:-1] * 0.72 + P[1:] * 0.28, P[:-1] * 0.28 + P[1:] * 0.72
        P = np.concatenate([P[:1], np.stack([a, b], 1).reshape(-1, 2)[1:-1], P[-1:]])
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = np.stack([-d[:, 1], d[:, 0]], 1) * e / 2
    c = min(l, e) * 0.3
    A = []
    for p, u in zip(P, n):
        S = [(u, -l + c), (u, l - c), (u * 0.4, l), (-u * 0.4, l), (-u, l - c), (-u, -l + c), (-u * 0.4, -l), (u * 0.4, -l), (u, -l + c)]
        A.append([(p[0] + a[0], y + b, p[1] + a[1]) for a, b in S])
    peau(fermer(np.array(A)), plan or plan_neuf(sorte), sorte, pas)


# ---------------------------------------------------------------------------
# Usure des arêtes, échelle, écriture.


def reduire(k=0.1):
    """Des décimètres aux mètres ; les coordonnées de peinture et de texture restent en décimètres."""
    for n in NAPPES:
        n.P = n.P * k
        if n.sens.ndim == 2:
            n.sens = n.sens * k


def aretes(rayon=0.0022):
    """Sorte -> pour chacun de ses texels, dans l'ordre de `assembler`, combien il est près d'une arête (0 à 1)."""
    nappes.REPERE[:] = (1.0, 0.0, 0.0)
    places, densite = nappes.ranger()
    _, S = nappes.tracer(places, densite)
    L, H = nappes.LARGEUR, nappes.HAUTEUR
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 32
    sc.cycles.seed = 0
    img = bpy.data.images.new('aretes', L, H, float_buffer=True)
    img.generated_color = (1, 1, 1, 1)
    mat = bpy.data.materials.new('aretes')
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    sortie, lueur = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeEmission')
    bord, geo, prod = nt.nodes.new('ShaderNodeBevel'), nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeVectorMath')
    bord.samples = 8
    bord.inputs['Radius'].default_value = rayon
    prod.operation = 'DOT_PRODUCT'
    nt.links.new(bord.outputs[0], prod.inputs[0])
    nt.links.new(geo.outputs['Normal'], prod.inputs[1])
    nt.links.new(prod.outputs['Value'], lueur.inputs['Color'])
    nt.links.new(lueur.outputs[0], sortie.inputs['Surface'])
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    nt.nodes.active = t
    o = nappes.maillage('aretes', [x for x in NAPPES if x.premiere and not x.loin], None, places, densite)
    o.data.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='EMIT', margin=2, use_clear=False)
    px = np.empty(L * H * 4, np.float32)
    img.pixels.foreach_get(px)
    W = 1 - px.reshape(H, L, 4)[::-1, :, 0]
    bpy.data.objects.remove(o)
    bpy.data.images.remove(img)
    bpy.data.materials.remove(mat)
    return {s: np.clip(W[S == k], 0, 1) for k, s in enumerate(SORTES)}


def user_aretes(peintre, w):
    """Peinture partie sur les arêtes, par endroits : `peintre.usure` = (couleur mise à nu, force)."""
    teinte, force = getattr(peintre, 'usure', (NU, 0.0))

    def f(q, flou):
        c = peintre(q, flou)
        k = np.clip((w - 0.02) / 0.07, 0, 1) * np.clip(0.60 + 0.55 * bruit(q * 2.3, 71) + 0.40 * bruit(q * 13.0, 72), 0, 1) * force
        return c + (np.asarray(teinte, np.float32) - c) * k[:, None].astype(np.float32)
    return f


# ---------------------------------------------------------------------------
# Peintures.


def matiere(couleur, graine, dessin=None, usure=(NU, 0.80), grain=0.035, taches=0.05, gras=0.0):
    """Matière d'une arme : nuances, grain fin, son dessin ; `gras` : reflets de graisse et de manipulation."""
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        t.eclat(taches * bruit(q * 1.1, graine) + 0.6 * taches * bruit(q * 5.0, graine + 1) + grain * bruit(q * 38.0, graine + 2))
        if gras:
            t.eclat(gras * np.clip(bruit(q * 0.8, graine + 5), 0, 1))
        if dessin:
            dessin(t, q)
        return t.c
    f.usure = usure
    return f


def poussiere(t, q, graine, force=0.10, teinte=(128, 116, 94)):
    """Poussière dans les creux et sur le dessus, très légère."""
    k = np.clip(bruit(q * 0.9, graine) + 0.4 * bruit(q * 6.0, graine + 1), 0, 1) * force
    t.c += (np.array(teinte, np.float32) / 255 - t.c) * k[:, None].astype(np.float32)


def bois(couleur, graine, dessin=None, vernis=0.10):
    """Bois veiné le long de X."""
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        k = bruit(q * np.array((0.55, 5.0, 5.0)), graine) + 0.6 * bruit(q * np.array((1.4, 16.0, 16.0)), graine + 1)
        t.eclat(0.20 * k + 0.05 * bruit(q * np.array((3.0, 45.0, 45.0)), graine + 2) + vernis * bruit(q * 0.7, graine + 3))
        if dessin:
            dessin(t, q)
        return t.c
    f.usure = (np.asarray(couleur) * 1.45, 0.5)
    return f


def optique_(q, flou):
    """Lentille traitée : fond presque noir, reflet bleu et pourpre ; q = (hauteur, rayon, angle)."""
    _, r, a = q.T
    t = Toile(len(q), np.array((14, 18, 30)) / 255, flou)
    m = max(r.max(), 1e-6)
    k = np.clip(np.cos(a - 0.9), 0, 1) * np.clip(r / m, 0, 1) ** 2
    t.c += (np.array((70, 92, 150), np.float32) / 255 - t.c) * (0.75 * k)[:, None].astype(np.float32)
    k = np.clip(np.cos(a - 4.0), 0, 1) ** 2 * np.clip(r / m, 0, 1) ** 3
    t.c += (np.array((110, 60, 120), np.float32) / 255 - t.c) * (0.55 * k)[:, None].astype(np.float32)
    return t.c


def lentille(x, r, z, y=0.0, sens=1, creux=0.03, n=20):
    """Verre d'une optique, un peu bombé, vu du côté `sens` de X."""
    tourne((x, y, z), (sens, 0, 0), [(0.0, r), (creux * 0.5, r * 0.6), (creux * 0.62, 0.0)], 'optique', n, f'lentille-{r:.3f}', (1, 2), peint=True, lisse=True)
    NAPPES[-1].sens = np.array((float(sens), 0.0, 0.0))


def graver(t, q, chaine, h, x, z, cote=1, couleur=BLANC_MARQUE, force=0.55):
    """Marquage gravé et peint sur un flanc : lu de l'arrière à l'avant à droite, de l'avant à l'arrière à gauche."""
    a = q[:, 0] if cote < 0 else -q[:, 0]
    ecrire(t, chaine, h, a, q[:, 2], x if cote < 0 else -x, z, couleur, (q[:, 1] * cote > 0) * 1.0, force, flou=0.0035, points=34)


def dessin_poignee(t, q):
    """Poignée de polymère : joint de moulage, picots des flancs, stries de l'avant et de l'arrière."""
    x, y, z = q.T
    a = x - 0.32 * (z - 0.02) + 0.02            # le long de la coupe, depuis son milieu
    flanc = np.abs(y) > 0.085
    zone = boite(a, z, -0.15, 0.14, -0.86, -0.14, 0.08)
    u, v = (a + 0.32 * z) % 0.032 - 0.016, z % 0.032 - 0.016
    t.pose(np.where(flanc & (zone < 0), np.hypot(u, v) - 0.009, 1.0), POLYMERE * 1.55, 0.8)
    t.trait(np.where(flanc, zone, 1.0), POLYMERE * 0.45, 0.004, 0.8)
    t.trait(np.where(~flanc & (z < -0.12) & (z > -0.90), z % 0.04 - 0.02, 1.0), POLYMERE * 0.5, 0.006, 0.7)


def peindre_molette(q, flou):
    """Tourelle de réglage : stries de prise, graduation blanche au bas ; q = (hauteur, rayon, angle)."""
    h, r, a = q.T
    t = Toile(len(q), NOIR_ARME, flou)
    t.eclat(0.05 * bruit(q * 4.0, 2061))
    m, haut = r.max(), h.max()
    tour = r > m * 0.93
    u = ((a / (2 * math.pi) * 30) % 1 - 0.5) * 2 * math.pi * m / 30
    t.trait(np.where(tour & (h > haut - 0.12), u, 1.0), NOIR_ARME * 0.35, 0.004, 0.9)
    t.trait(np.where(tour & (h < haut - 0.135) & (h > haut - 0.175), u, 1.0), BLANC_MARQUE, 0.0015, 0.9)
    return t.c


peindre_molette.usure = (NU, 0.6)


def communs(graine=2000):
    """Peintures que partagent toutes les armes."""
    return {
        'noir': matiere(NOIR_ARME, graine), 'acier': matiere(ACIER, graine + 10, usure=(NU * 1.15, 0.7), gras=0.10),
        'polymere': matiere(POLYMERE, graine + 20, usure=(POLYMERE * 1.7, 0.55), grain=0.06, taches=0.03),
        'poignee': matiere(POLYMERE, graine + 25, dessin_poignee, usure=(POLYMERE * 1.8, 0.55), grain=0.05, taches=0.03),
        'gomme': matiere(GOMME, graine + 30, usure=(GOMME * 1.8, 0.4), grain=0.05),
        'laiton': matiere(LAITON, graine + 40, usure=(LAITON * 1.35, 0.5), gras=0.12),
        'nu': matiere(NU, graine + 50, usure=(NU * 1.4, 0.5), gras=0.15),
        'ombre': matiere(np.array((14, 14, 15)) / 255, graine + 60, usure=(NU, 0.0)),
        'optique': optique_, 'molette': peindre_molette,
    }

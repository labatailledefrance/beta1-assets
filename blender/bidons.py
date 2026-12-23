# Fûts et jerricans des dépôts (E-01, D-05) : carburants et lubrifiants en fûts de 216 l, essence en
# jerricans de tôle, eau potable en jerricans de plastique ; sur palettes et en tas (voir piles.py).
# Importé par objets.py. Ne se lance pas seul. Formes relevées sur des photographies (approchées, à vérifier).
from piles import *

RF, HF = 0.2925, 0.88                   # fût : rayon hors tout, hauteur
VERTS_FUT = np.array(((70, 77, 53), (84, 88, 63), (66, 78, 82))) / 255
ROUGE = np.array((176, 44, 34)) / 255


# ---------------------------------------------------------------------------
# Formes rondes.


def rond(p, profil, sorte, plan, n=24, pas=(0, 0), g=0, dedans=False, lisse=False):
    """Surface de révolution autour de z, `profil` = (z, rayon). Peinture : q = (angle, z, g)."""
    t = np.linspace(0, 2 * math.pi, n + 1)
    A = np.array([np.stack([r * np.cos(t), r * np.sin(t), 0 * t + z], 1) for z, r in profil])
    s = cumul([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(profil, profil[1:])])
    r = max(r for _, r in profil)
    nappe(p(A), np.stack([np.repeat(t[None] * r, len(A), 0), np.repeat(s[:, None], n + 1, 1)], 2), plan, sorte,
          p(np.array([(0, 0, z) for z, _ in profil])), pas,
          q=np.stack([np.repeat(t[None], len(A), 0), A[..., 2], 0 * A[..., 2] + g], 2), lisse=lisse)
    if dedans:
        inverser(1)


def disque(p, r, z, sorte, plan, n=24, pas=(0, 0), g=0, sens=1, r0=0.0):
    """Disque, ou anneau à partir de `r0`. Peinture : q = (x, y, g)."""
    t = np.linspace(0, 2 * math.pi, n + 1)
    A = np.array([np.stack([x * np.cos(t), x * np.sin(t), 0 * t + z], 1) for x in (r0, r)])
    nappe(p(A), A[..., :2] + r, plan, sorte, p((0, 0, sens)) - p((0, 0, 0)), pas, q=A * (1, 1, 0) + (0, 0, g))


def decaler(p, o):
    """Repère `p`, son origine en `o`."""
    return lambda v: p(np.asarray(v, float) + np.asarray(o, float))


# ---------------------------------------------------------------------------
# Fûts.

CORPS_FUT = ((0.0, RF), (0.012, RF), (0.018, 0.286), (0.283, 0.286), (0.2935, RF), (0.304, 0.286), (0.576, 0.286),
             (0.5865, RF), (0.597, 0.286), (0.862, 0.286), (0.868, RF), (HF, RF))


def fut(p, v, fond=False):
    """Fût d'acier à deux cercles, couvercle serti et ses deux bondes ; `fond` : son dessous se voit."""
    rond(p, CORPS_FUT, 'fut', f'fut-{v}', pas=(50, 3), g=v)
    rond(p, ((0.864, 0.284), (HF, 0.2885)), 'fut-serti', 'fut-serti', dedans=True)
    disque(p, 0.2865, 0.865, 'fut-dessus', f'fut-dessus-{v}', pas=(1, 3), g=v)
    if fond:
        disque(p, RF, 0.008, 'fut-dessus', 'fut-dessous', pas=(1, 3), g=3 + v, sens=-1)
    for y, r, h in ((-0.215, 0.036, 0.014), (0.215, 0.021, 0.012)):
        q = decaler(p, (0, y, 0.865))
        rond(q, ((0.0, r), (h, r * 0.94)), 'galva', f'bonde-{r}', 8)
        disque(q, r * 0.94, h, 'galva', f'bonde-dessus-{r}', 8)


def fut_seul():
    """Fût en service, sa pompe à main sur la grande bonde."""
    p = repere()
    fut(p, 0, fond=True)
    pompe(decaler(p, (0, -0.215, 0.87)))
    return {**peintres_futs(), 'pompe': gris(ROUGE * 0.8, 1341, 2.0), 'poignee': gris(NOIR * 1.6, 1343, 1.5),
            'tuyau': gris(NOIR * 1.4, 1345, 1.5)}


def flamme(t, a, z, a0, z0, r, ou=1.0):
    """Étiquette de danger des liquides inflammables : losange rouge, flamme noire."""
    x, y = a - a0, z - z0
    d = np.where(np.asarray(ou) > 0, (np.abs(x) + np.abs(y) - r) / math.sqrt(2), 9.0)
    t.pose(d, ROUGE)
    t.trait(d + 0.07 * r, BLANC, l=0.022 * r, force=0.9)
    f = poly(x / r, y / r, ((-0.17, 0.02), (-0.24, 0.2), (-0.13, 0.36), (-0.1, 0.24), (0.0, 0.62), (0.13, 0.34),
                            (0.16, 0.42), (0.23, 0.2), (0.16, 0.02))) * r
    t.pose(np.where(d < 0, f, 9.0), NOIR)
    t.pose(np.where(d < 0, np.maximum(np.abs(x) - 0.27 * r, np.abs(y + 0.08 * r) - 0.025 * r), 9.0), NOIR)
    ecrire(t, '3', 0.24 * r, a, z, a0 - 0.08 * r, z0 - 0.62 * r, NOIR, ou=(d < 0) * 1.0, flou=0.001)


def peindre_fut(q, flou):
    a, h, v = q.T
    v = np.round(v).astype(int)
    t = Toile(len(q), VERTS_FUT[0], flou)
    t.c[:] = VERTS_FUT[v].astype(np.float32)
    s = a * RF
    r = np.stack([np.cos(a) + v * 5.0, np.sin(a), h * 3.4], 1)
    t.eclat(0.08 * bruit(r * 1.7, 1301) + 0.05 * bruit(r * 8.0, 1302) + 0.03 * bruit(r * 40.0, 1303))
    b = bruit(r * (2.6, 2.6, 1.5), 1304)                    # tôle cabossée : un jour, une ombre
    t.eclat(0.16 * np.clip(b - 0.45, 0, 1) - 0.2 * np.clip(-b - 0.45, 0, 1))
    t.trait(s - 0.12, NOIR, l=0.0018, force=0.35)           # soudure
    for face in (4.712, 1.571):                             # face à -y et à +y
        x = s - face * RF
        k = np.clip(0.95 + 0.4 * bruit(r * 22.0, 1305), 0, 1)
        for chaine, haut, large, z0 in (('HYDROCARBURES', 0.05, 0.475, 0.475), ('216 L', 0.06, 0.2, 0.37),
                                        ('LOT 8-29', 0.03, 0.17, 0.32)):
            ecrire(t, chaine, haut, x, h, -large / 2, z0, CLAIR, ou=k, force=0.85, flou=0.0012)
    for face in (4.712, 1.571):
        flamme(t, s, h, (face - 1.13) * RF, 0.44, 0.072)
    cercles = np.min([np.abs(h - z) for z in (0.006, 0.2935, 0.5865, 0.874)], 0)
    t.eclat(-0.22 * np.exp(-((cercles - 0.0125) / 0.004) ** 2))
    ecailles(t, np.stack([s + v, h, 0 * s], 1), np.maximum(cercles - 0.004, 0) + 0.0045, 1306, np.array((118, 98, 80)) / 255, 0.007, 0.7)
    n = bruit(r * (4.0, 4.0, 3.0), 1308) + 0.5 * bruit(r * 14.0, 1309)
    rouiller(t, np.clip((n - 1.12 + 0.35 * (v == 1) + 0.3 * np.exp(-h / 0.05)) * 3.5, 0, 1) * 0.85)
    coulures(t, s, h, 1310, 1.2)
    t.c += (np.array((122, 106, 82), np.float32) / 255 - t.c) * (0.5 * np.exp(-h / 0.045) * np.clip(
        0.7 + 0.5 * bruit(r * 6.0, 1312), 0, 1))[:, None].astype(np.float32)
    return t.c


def peindre_fut_dessus(q, flou):
    x, y, g = q.T
    v = np.round(g).astype(int) % 3
    t = Toile(len(q), VERTS_FUT[0], flou)
    t.c[:] = (VERTS_FUT[v] * 1.08).astype(np.float32)
    r = np.hypot(x, y)
    p = np.stack([x + g * 3, y, 0 * x], 1)
    t.eclat(0.08 * bruit(p * 7.0, 1321) + 0.05 * bruit(p * 40.0, 1322))
    for c in (0.262, 0.15):                                 # nervures embouties
        t.eclat(np.exp(-((r - c) / 0.004) ** 2) * 0.32 * np.sign(-y + 1e-9) * np.minimum(np.abs(y) / 0.08, 1))
    n = bruit(p * 9.0, 1323) + 0.5 * bruit(p * 33.0, 1324)
    rouiller(t, np.clip((n - 0.95 + 0.9 * np.exp(-(0.2865 - r) / 0.012)) * 3.0, 0, 1) * 0.8)
    # Bavures de carburant autour de la bonde, poussière.
    k = np.clip(1.2 - np.hypot(x, y + 0.2) / (0.075 + 0.03 * bruit(p * 20.0, 1325)), 0, 1)
    t.eclat(-0.4 * np.clip(k * 2, 0, 1))
    t.c += (np.array((150, 138, 112), np.float32) / 255 - t.c) * np.clip(0.12 + 0.2 * bruit(p * 5.0, 1326), 0, 1)[
        :, None].astype(np.float32)
    return t.c


def peintres_futs():
    return {'fut': peindre_fut, 'fut-dessus': peindre_fut_dessus, 'galva': peindre_galva,
            'fut-serti': gris(VERTS_FUT[0] * 0.8, 1331, 2.0)}


def palette_large(p):
    """Palette carrée de 1,2 m, pour quatre fûts."""
    for i in range(9):
        planche(p, (-0.6, -0.55 + 0.1375 * i, 0.133), (0.6, -0.55 + 0.1375 * i, 0.133), 0.1, 0.022, 'lame',
                f'lame-{i % 4}', i % 4)
    for i, x in enumerate((-0.5275, 0.0, 0.5275)):
        planche(p, (x, -0.6, 0.111), (x, 0.6, 0.111), 0.1, 0.022, 'lame', f'traverse-{i % 2}', 11 + i % 2)
        for y in (-0.55, 0.0, 0.55):
            pave(p, x - 0.0725, x + 0.0725, y - 0.05, y + 0.05, 0.022, 0.1, 'de', plan='de', g=0)
    for i, y in enumerate((-0.55, 0.0, 0.55)):
        planche(p, (-0.6, y, 0.011), (0.6, y, 0.011), 0.1, 0.022, 'lame', f'semelle-{i % 2}', 14 + i % 2, c=0.006)
    pave(p, -0.6, 0.6, -0.6, 0.6, 0, HP, 'palette-loin', 'palette-loin-dessus', plan='palette-loin', pas=(1, 1),
         densite=0.35, loin=True)


def ceinture(p, z, larg=0.019):
    """Feuillard qui serre les quatre fûts d'une palette."""
    r, d = RF + 0.002, 0.295
    P = []
    for k, (x, y) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        for a in np.radians(np.linspace(-90, 0, 5) + 90 * k):
            P.append((x * d + r * math.cos(a), y * d + r * math.sin(a), z))
    bande(p, P + P[:1], (0, 0, 1), larg, 'feuillard', (0, 0, z), plan='feuillard')
    pave(p, -0.012, 0.012, -d - r - 0.005, -d - r, z - 0.012, z + 0.012, 'galva', 'galva', plan='sceau')


def palette_futs():
    """Quatre fûts, 860 l, ceinturés sur une palette carrée."""
    with atelier():
        for v in range(2):
            fut(seul(v), v)
    p = repere()
    palette_large(p)
    for i, (x, y) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        c = ecart(i + 1, 91.0, (0.004, 0.004, 24.0))
        fut(repere((x * 0.295 + c[0], y * 0.295 + c[1], HP), c[2] + (0 if y < 0 else 180)), int(i == 2))
    for z in (0.2, 0.66):
        ceinture(p, HP + z)
    return {**peintres_palette(1.2, 1.2), **peintres_futs(), 'feuillard': peindre_feuillard}


def pompe(p):
    """Pompe à manivelle vissée sur la grande bonde, son bec et son tuyau."""
    barre(p((0, 0, 0)), p((0, 0, 0.36)), 0.017, 'galva', 7)
    q = repere((0, 0.045, 0.4), 0, 90)
    c = lambda v: p(q(v))
    rond(c, ((0.0, 0.05), (0.008, 0.072), (0.082, 0.072), (0.09, 0.05)), 'pompe', 'pompe', 12)
    disque(c, 0.05, 0.09, 'pompe', 'pompe-face', 12)
    disque(c, 0.05, 0.0, 'pompe', 'pompe-dos', 12, sens=-1)
    barre(c((0, 0, 0.09)), c((0, 0, 0.115)), 0.012, 'galva', 6)
    barre(c((0, 0, 0.11)), c((0.12, -0.1, 0.11)), 0.008, 'galva', 5)
    barre(c((0.12, -0.1, 0.11)), c((0.12, -0.1, 0.2)), 0.013, 'poignee', 6)
    a = np.linspace(0, 1, 9)
    P = np.stack([0.06 + 0.29 * np.sin(a * 1.9), 0 * a, 0.43 + 0.05 * np.sin(a * math.pi) - 0.75 * a ** 2.2], 1)
    tuyau(p(P), 0.014, 'tuyau', 6, lisse=True)


def tas_futs():
    """Six fûts à même le sol : cinq debout, le dernier couché sur ses cales."""
    with atelier():
        for v in range(3):
            fut(seul(v), v, fond=True)
    p = repere()
    y0 = 0.15
    for i, (x, y, v) in enumerate(((-0.6, 0.295, 0), (0.0, 0.31, 1), (0.6, 0.29, 0), (-0.61, -0.3, 0),
                                   (-0.005, -0.29, 2))):
        c = ecart(i + 1, 93.0, (0.012, 0.012, 50.0))
        fut(repere((x + c[0], y + c[1] + y0, 0), c[2]), v)
    for y in (-0.62, -0.2):
        planche(p, (0.36, y + y0, 0.02), (0.88, y + y0, 0.02), 0.08, 0.04, 'lame', 'cale', 33, c=0.004)
        for s in (-1, 1):
            planche(p, (0.62 + s * 0.17, y + y0, 0.06), (0.62 + s * 0.23, y + y0, 0.06), 0.07, 0.04, 'lame', 'coin', 34,
                    c=0.004)
    fut(repere((0.62, -0.01 + y0, 0.04 + RF), 4, 90), 1, fond=True)
    return {**peintres_futs(), 'lame': peindre_bois_palette}


# ---------------------------------------------------------------------------
# Jerricans.

LJ, EJ, HJ, PASJ = 0.345, 0.165, 0.47, 0.172       # largeur, épaisseur, hauteur ; pas d'un rang
CONTOUR = np.array(((-0.142, 0), (0.142, 0), (0.164, 0.009), (0.1725, 0.031), (0.1725, 0.425), (0.165, 0.455),
                    (0.143, 0.469), (0.116, 0.465), (0.095, 0.449), (0.056, 0.403), (0.032, 0.392), (-0.082, 0.392),
                    (-0.166, 0.342), (-0.1725, 0.33), (-0.1725, 0.031), (-0.164, 0.009), (-0.142, 0)))
TOLE = np.array(((72, 79, 54), (90, 93, 67), (150, 134, 98))) / 255
PLASTIQUE = np.array(((172, 153, 112), (158, 143, 108), (96, 98, 70))) / 255


def jerrican(p, sorte, v, faces=(-1, 1), pas=(0, 0)):
    """Jerrican de 20 l : grandes faces vers -y et +y, goulot vers -x ; `faces` : celles qui se voient ; `pas` :
    ce qu'il en reste de loin, seul."""
    c = np.array((0.0, 0.2))
    dedans = c + (CONTOUR - c) * 0.925
    niveaux = [(-EJ / 2, dedans), (-0.069, CONTOUR), (0.069, CONTOUR), (EJ / 2, dedans)]
    A = np.array([np.stack([k[:, 0], 0 * k[:, 0] + y, k[:, 1]], 1) for y, k in niveaux])
    s = cumul(np.linalg.norm(np.diff(CONTOUR, axis=0), axis=1))
    w = np.array((0, 0.02, 0.158, 0.178))
    nappe(p(A), np.stack([np.repeat(s[None], 4, 0), np.repeat(w[:, None], len(s), 1)], 2), f'{sorte}-tour-{v}',
          sorte + '-tour', p(np.array([(c[0], y, c[1]) for y, _ in niveaux])), pas,
          q=np.stack([A[..., 0], A[..., 1], A[..., 2] + 10 * v], 2))
    for f in faces:
        F = np.stack([dedans * 0 + c, dedans])
        nappe(p(np.stack([F[..., 0], 0 * F[..., 0] + f * EJ / 2, F[..., 1]], 2)), F * (f * -1.0, 1) + (0.17, 0),
              f'{sorte}-face-{v}', sorte + '-face', p((0, f, 0)) - p((0, 0, 0)), pas,
              q=np.stack([F[..., 0] * -f, F[..., 1], 0 * F[..., 0] + v], 2))
    eau = sorte == 'eau'
    r = 0.011 if eau else 0.0078
    for y in (-0.052, 0.0, 0.052):
        tuyau(p([(0.105, y, 0.448), (0.08, y, 0.456), (-0.042, y, 0.456), (-0.066, y, 0.446), (-0.078, y, 0.39)]), r,
              sorte + '-anse', 5, plan=sorte + '-anses', bouts=False, lisse=True)
    n = np.array((-0.51, 0.0, 0.86))
    o = np.array((-0.126, 0.0, 0.362))
    if eau:
        barre(p(o), p(o + n * 0.018), 0.034, 'eau-anse', 9)
        barre(p(o + n * 0.016), p(o + n * 0.045), 0.041, 'bouchon', 10)
    else:
        barre(p(o), p(o + n * 0.03), 0.027, 'essence-anse', 8)
        barre(p(o + n * 0.028), p(o + n * 0.042), 0.032, 'essence-anse', 8)
        for y in (-0.024, 0.024):                       # étrier et levier du bouchon
            barre(p((-0.098, y, 0.388)), p((-0.142, y, 0.422)), 0.0045, 'galva', 4)
        barre(p((-0.142, -0.03, 0.422)), p((-0.142, 0.03, 0.422)), 0.006, 'galva', 5)


def relief(t, d, l=0.006, force=1.0):
    """Nervure emboutie de part et d'autre de d = 0 (`d` croît vers le haut) : son jour et son ombre."""
    t.eclat(force * (0.3 * np.exp(-((d + l) / (0.55 * l)) ** 2) - 0.34 * np.exp(-((d - l) / (0.55 * l)) ** 2)))


def gaufrer(t, chaine, h, x, z, x0, z0):
    """Texte embouti : son ombre, puis son jour."""
    lire, _ = texte(chaine, h, ppm=40 / h, flou=0.0009)
    t.eclat(0.4 * lire(x - x0, z - z0 + 0.0014) - 0.55 * lire(x - x0, z - z0 - 0.0014))


def patiner_tole(t, p, u, z, graine):
    """Peinture partie aux arêtes, rouille, terre au pied."""
    ecailles(t, p, u + 0.0042, graine, np.array((120, 104, 88)) / 255, 0.006, 0.75)
    n = bruit(p * 13.0, graine + 2) + 0.5 * bruit(p * 45.0, graine + 3)
    rouiller(t, np.clip((n - 1.0) * 3.0, 0, 1) * 0.75)
    t.eclat(-0.25 * np.exp(-z / 0.02) - 0.12 * np.clip(bruit(p * 6.0, graine + 4), 0, 1))


def peindre_face_tole(q, flou):
    """Grande face d'un jerrican d'essence : croix emboutie, marques en relief."""
    x, z, v = q.T
    v = np.round(v).astype(int)
    t = Toile(len(q), TOLE[0], flou)
    t.c[:] = TOLE[v].astype(np.float32)
    p = np.stack([x + v * 3.0, z, 0 * x], 1)
    t.eclat(0.07 * bruit(p * 8.0, 1351) + 0.04 * bruit(p * 50.0, 1352))
    for bx, bz in ((-0.138, 0.332), (0.138, 0.352), (-0.132, 0.045), (0.132, 0.045)):
        e = np.array((bx, bz - 0.19)); l = np.linalg.norm(e); e /= l
        k = x * e[0] + (z - 0.19) * e[1]
        d = (z - 0.19) * e[0] - x * e[1]
        d = np.where(e[0] < 0, -d, d)
        relief(t, np.where((k > 0.022) & (k < l), d, 9.0), 0.008)
    for chaine, h, z0, large in (('CARBURANT', 0.022, 0.318, 0.155), ('20 L', 0.022, 0.285, 0.05),
                                 ('2028', 0.013, 0.235, 0.035), ('FR', 0.02, 0.075, 0.026)):
        gaufrer(t, chaine, h, x, z, -large / 2, z0)
    c = (np.array((0.0, 0.2)) + (CONTOUR[:-1] - (0.0, 0.2)) * 0.925)
    patiner_tole(t, p, np.maximum(-np.minimum(poly(x, z, c), poly(-x, z, c)), 0), z, 1353)
    return t.c


def peindre_tour_tole(q, flou):
    x, y, z = q.T
    v = np.floor(z / 10 + 0.01).astype(int)
    z = z - 10 * v
    t = Toile(len(q), TOLE[0], flou)
    t.c[:] = TOLE[v].astype(np.float32)
    p = np.stack([x * 2 + v * 3.0, y, z], 1)
    t.eclat(0.07 * bruit(p * 8.0, 1361) + 0.04 * bruit(p * 50.0, 1362))
    t.eclat(-0.35 * np.exp(-((np.abs(y) - 0.0075) / 0.002) ** 2) + 0.18 * np.exp(-(y / 0.004) ** 2))        # soudure
    patiner_tole(t, p, np.abs(np.abs(y) - 0.069), z, 1363)
    return t.c


def peindre_face_eau(q, flou):
    """Grande face d'un jerrican d'eau : panneau en creux, marques en relief et au pochoir."""
    x, z, v = q.T
    v = np.round(v).astype(int)
    t = Toile(len(q), PLASTIQUE[0], flou)
    t.c[:] = PLASTIQUE[v].astype(np.float32)
    p = np.stack([x + v * 3.0, z, 0 * x], 1)
    t.eclat(0.06 * bruit(p * 7.0, 1371) + 0.03 * bruit(p * 60.0, 1372))
    d = boite(x, z, -0.128, 0.128, 0.045, 0.325, 0.02)
    t.eclat(np.where(z > 0.185, -1.0, 1.0) * 0.26 * np.exp(-(d / 0.004) ** 2))
    for k in (-0.075, 0.0, 0.075):              # trois nervures basses
        relief(t, np.where(np.abs(z - 0.1) < 0.036, x - k, 9.0), 0.006, 0.7)
    encre = np.where((v == 2)[:, None], CLAIR, ENCRE)
    for chaine, h, z0, large in (('EAU', 0.044, 0.25, 0.115), ('POTABLE', 0.034, 0.2, 0.16), ('20 L', 0.022, 0.16, 0.05)):
        lire, _ = texte(chaine, h, ppm=40 / h, flou=0.0009)
        m = lire(x + large / 2, z - z0) * np.clip(0.95 + 0.4 * bruit(p * 45.0, 1373), 0, 1) * 0.85
        t.c += (encre.astype(np.float32) - t.c) * m[:, None].astype(np.float32)
    t.eclat(-0.22 * np.exp(-z / 0.02) - 0.18 * np.clip(bruit(p * 5.0, 1374) - 0.1, 0, 1))
    k = np.clip(bruit(p * (60.0, 9.0, 1), 1375) - 0.72, 0, 1) * 2       # rayures blanchies
    t.eclat(0.3 * k)
    return t.c


def peindre_tour_eau(q, flou):
    x, y, z = q.T
    v = np.floor(z / 10 + 0.01).astype(int)
    z = z - 10 * v
    t = Toile(len(q), PLASTIQUE[0], flou)
    t.c[:] = PLASTIQUE[v].astype(np.float32)
    p = np.stack([x * 2 + v * 3.0, y, z], 1)
    t.eclat(0.06 * bruit(p * 7.0, 1381) + 0.03 * bruit(p * 60.0, 1382) + 0.14 * np.exp(-(y / 0.002) ** 2))
    relief(t, np.where(np.abs(y) < 0.05, np.abs(z - 0.18) - 0.09, 9.0), 0.005, 0.8)
    t.eclat(-0.22 * np.exp(-z / 0.02) - 0.18 * np.clip(bruit(p * 6.0, 1383) - 0.1, 0, 1))
    return t.c


def peindre_rangs_loin(couleurs, marque):
    """Rangs de jerricans vus de loin, à plat : chants devant, grandes faces aux bouts."""
    def f(q, flou):
        a, h, k = q.T
        pan = k % 10
        l = np.where(pan % 2 == 0, PASJ, LJ)
        i, z = np.floor(a / l), h % HJ
        u = np.abs(a - (i + 0.5) * l)
        n = i + 7 * np.floor(h / HJ) + 31 * k
        t = Toile(len(q), couleurs[0], flou)
        t.c[:] = couleurs[variante(n)].astype(np.float32)
        couleur = t.c.mean(0)
        t.eclat((hasard(n, 5.0) - 0.5) * 0.12)
        t.pose(np.maximum(0.375 - z, 0.012 - np.abs(u - 0.03)), NOIR * 1.4, 0.55)       # entre les anses
        t.trait(l / 2 - u, NOIR, l=0.007, force=0.75)
        t.trait(np.minimum(z, HJ - z), NOIR, l=0.006, force=0.7)
        t.trait(np.where(pan % 2 == 0, u, 9.0), couleur * 0.6, l=0.004, force=0.6)
        if marque:
            t.pose(np.where(pan % 2 == 1, np.maximum(u - 0.08, np.abs(z - 0.24) - 0.04), 9.0), ENCRE, 0.45)
        else:
            c = np.abs(np.abs(z - 0.19) - np.minimum(u, 0.14) * 1.1)
            t.trait(np.where((pan % 2 == 1) & (u < 0.14), c, 9.0), couleur * 0.6, l=0.006, force=0.7)
        return t.c
    return f


def peindre_rangs_loin_dessus(couleur):
    def f(q, flou):
        x, y, _ = q.T
        u = np.abs((x / PASJ + 0.5) % 1 - 0.5) * PASJ
        t = Toile(len(q), couleur * 0.8, flou)
        t.trait(PASJ / 2 - u, NOIR, l=0.006, force=0.7)
        t.pose(np.maximum(np.abs(np.abs(y) - 0.17) - 0.07, 0.018 - np.abs(u - 0.028)), NOIR * 1.5, 0.6)
        return t.c
    return f


def peintres_jerricans(sorte):
    eau = sorte == 'eau'
    couleurs = PLASTIQUE if eau else TOLE
    c = couleurs[0]
    r = {sorte + '-tour': peindre_tour_eau if eau else peindre_tour_tole,
         sorte + '-face': peindre_face_eau if eau else peindre_face_tole,
         sorte + '-anse': gris(c * (0.96 if eau else 0.92), 1391, 2.0),
         'rangs-loin': peindre_rangs_loin(couleurs * 0.92, eau), 'rangs-loin-dessus': peindre_rangs_loin_dessus(c)}
    return {**r, 'bouchon': gris(NOIR * 1.7, 1393, 2.0)} if eau else {**r, 'galva': peindre_galva}


def atelier_jerricans(sorte, n=3):
    with atelier():
        for v in range(n):                      # les deux grandes faces, en miroir, partagent ce plan entier
            F = np.array((((-0.17, 0.0), (0.17, 0.0)), ((-0.17, 0.47), (0.17, 0.47))))
            nappe(np.stack([F[..., 0] + 60 + 6 * v, 0 * F[..., 0], F[..., 1]], 2), F + (0.17, 0), f'{sorte}-face-{v}',
                  sorte + '-face', (0, -1, 0), (0, 0), q=np.stack([F[..., 0], F[..., 1], 0 * F[..., 0] + v], 2))
            jerrican(seul(v), sorte, v)


def jerrican_seul(sorte='essence'):
    atelier_jerricans(sorte, 1)
    jerrican(repere(), sorte, 0, pas=(1, 2))
    return {k: f for k, f in peintres_jerricans(sorte).items() if 'loin' not in k}


def jerrican_eau():
    return jerrican_seul('eau')


def variante(k):
    return (hasard(k, 97.0) * 2.6).astype(int)


def rang(sorte, n, cote, z, graine, desordre=1.0, x0=0.0, y0=0.0):
    """Rang de `n` jerricans le long de x, goulots vers le côté `cote` de y."""
    for i in range(n):
        k = i + 1 + graine
        e = ecart(k, 95.0, (0.004, 0.02, 1.5)) * desordre
        bouts = [f for f, j in ((1, 0), (-1, n - 1)) if i == j or desordre > 1]
        o = (x0 + (i - (n - 1) / 2) * PASJ + e[0], y0 + cote * (LJ / 2 + 0.004) + e[1], z)
        jerrican(repere(o, 90 * -cote + e[2]), sorte, int(variante(k)), faces=[f * -cote for f in bouts])


def palette_jerricans(sorte='essence', fiche=('ESSENCE', ('42 JERRICANS', '840 L', '780 KG'))):
    """Quarante-deux jerricans en trois couches, contreplaqué entre deux, cerclés."""
    atelier_jerricans(sorte)
    p = repere()
    palette_nue(p)
    z = HP
    for h in range(3):
        for s in (-1, 1):
            rang(sorte, 7, s, z, 20 * h + 10 * (s > 0))
        pave(p, -0.602, 0.602, -0.352, 0.352, z, z + HJ, 'rangs-loin', 'rangs-loin-dessus' if h == 2 else None,
             plan=f'rangs-loin-{h}', pas=(1, 1), g=h, densite=0.35, loin=True)
        z += HJ
        if h < 2:
            pave(p, -0.6, 0.6, -0.355, 0.355, z, z + 0.01, 'plaque', 'plaque', 'plaque', plan='plaque')
            z += 0.01
    for i, y in enumerate((-0.17, 0.17)):
        planche(p, (-0.6, y, z + 0.009), (0.6, y, z + 0.009), 0.09, 0.018, 'lame', 'calage', 17)
    for x in (-0.36, 0.36):
        cerclage(p, 'x', x, 0.36, 0.119, z, 'plastique', 0.015, cale=0.215)
    etiquette(p, -0.105, -0.365, HP + HJ + 0.12)
    return {**peintres_palette(), **peintres_jerricans(sorte), 'plastique': gris(NOIR * 1.5, 1395, 2.0),
            'galva': peindre_galva, 'plaque': gris(PALETTE * 0.96, 1397, 2.0),
            'fiche': peindre_fiche(*fiche, None)}


def palette_jerricans_eau():
    return palette_jerricans('eau', ('EAU POTABLE', ('42 JERRICANS', '840 L', '900 KG')))


def tas_jerricans(sorte='essence'):
    """Une trentaine de jerricans à même le sol : deux rangs, un second étage entamé, deux posés devant."""
    atelier_jerricans(sorte)
    p, y = repere(), 0.22
    for s in (-1, 1):
        rang(sorte, 9, s, 0, 100 + 10 * (s > 0), 1.6, y0=y)
    rang(sorte, 5, -1, HJ, 130, 2.4, -0.33, y)
    rang(sorte, 7, 1, HJ, 140, 2.0, -0.16, y)
    jerrican(repere((0.4, -0.38, 0), 24), sorte, 1)
    jerrican(repere((-0.62, -0.38, EJ / 2), 79, 90), sorte, 0)
    x = 4.5 * PASJ
    pave(p, -x, x, y - 0.35, y + 0.35, 0, HJ, 'rangs-loin', 'rangs-loin-dessus', plan='rangs-loin-0', pas=(1, 1),
         densite=0.35, loin=True)
    pave(p, -x, 0.1, y - 0.35, y + 0.35, HJ, 2 * HJ, 'rangs-loin', 'rangs-loin-dessus', plan='rangs-loin-1',
         pas=(1, 1), g=1, densite=0.35, loin=True)
    return peintres_jerricans(sorte)


def tas_jerricans_eau():
    return tas_jerricans('eau')

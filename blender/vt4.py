# VT4 (E-01) : importé par terrestres.py. Tout-terrain civil à cinq portes militarisé : pare-chocs d'acier et
# treuil, prise d'air haute, galerie chargée, marchepieds. Longueur et largeur publiques, le reste approché (à vérifier).
from gbc import jerrycan, peindre_jerrycan, peindre_sombre
from roulants import *
from voitures import BLANC_FEU, PLASTIQUE as PLASTIQUE_AUTO, ROUGE_FEU, Gabarit, carrosserie, essuie_glaces, hayon_simple, peintres_voiture, poignees, porte_arriere, \
    porte_avant, retro

R, L, RJ, YR = 0.395, 0.265, 0.215, 0.795
TERRE = np.array((122, 105, 82)) / 255          # peinture mate des matériels légers
TOILE = np.array((96, 92, 66)) / 255
ORANGE = (0.82, 0.42, 0.08)

CAISSE = Gabarit([
    (2.28, 0.885, 0.43, 1.060, 0.72, 1.120, 1.145),
    (1.96, 0.935, 0.39, 1.110, 0.76, 1.180, 1.215),
    (1.20, 0.945, 0.37, 1.155, 0.79, 1.225, 1.265),
    (0.54, 0.950, 0.37, 1.170, 0.670, 1.715, 1.765),
    (-0.35, 0.950, 0.37, 1.190, 0.680, 1.790, 1.840),
    (-1.50, 0.945, 0.37, 1.215, 0.665, 1.775, 1.825),
    (-2.06, 0.935, 0.39, 1.235, 0.650, 1.725, 1.775),
    (-2.28, 0.905, 0.45, 1.215, 0.740, 1.250, 1.280)],
    [(0, 0.07), (0.15, 0.15), (0.45, 0.185), (0.70, 0.185), (0.88, 0.13), (1, 0.0)],
    [(0, 0.06), (0.15, 0.14), (0.36, 0.155), (0.44, 0.11), (0.80, 0.07), (1, 0.0)], R, L, RJ, rond=0.06,
    essieux=(-1.35, 1.50), portes=[porte_avant(0.08, 1.10, 0.47), porte_arriere(-0.90, 0.08, -1.35, R, 0.47)],
    vitrees=[(-2.00, 1.14)], glaces=[(-1.96, -1.02), (-0.86, 0.02), (0.12, 1.12)], baie=(0.54, 1.17), lunette=(-2.28, -2.06),
    phares=[([(0.50, 0.955), (0.80, 1.005), (0.92, 1.025), (0.92, 0.915), (0.74, 0.855), (0.52, 0.855)], BLANC_FEU, True),
            ([(0.64, 0.56), (0.76, 0.56), (0.76, 0.66), (0.64, 0.66)], BLANC_FEU, False)],
    arrieres=[([(0.60, 0.95), (0.97, 0.93), (0.97, 1.16), (0.66, 1.17)], ROUGE_FEU, True)],
    calandre=[([(-0.1, 0.790), (0.42, 0.790), (0.465, 0.90), (0.44, 1.035), (-0.1, 1.045)], PLASTIQUE_AUTO)],
    bouclier=(0.755, 0.74), derriere=hayon_simple(0.75, 1.24, 0.66), poignees=[(0.22, 1.03), (-0.74, 1.05)], miroirs=(1.00, 1.19),
    zt=1.82, milieu=-0.4, trappe=(-1.80, 1.02, -1), bas=0.56, nervures=(0.42,), sorte_retro='plastique', sorte_poignee='plastique', retro=1.15)


def pare_chocs():
    """Pare-chocs d'acier : poutre pliée, treuil au milieu, arceau, crochets ; et celui de l'arrière."""
    B = [(2.36, -0.95), (2.50, -0.90), (2.635, -0.56), (2.635, 0.56), (2.50, 0.90), (2.36, 0.95)]
    r = lambda dx, k: [(x - dx * (x > 2.4), y * k) for x, y in B]
    loft([(0.52, r(0.06, 0.96)), (0.57, B), (0.70, B), (0.725, r(0.03, 0.985))], 'acier-noir', 'acier-noir', 'passage', plan='pare-chocs')
    f = face((2.636, 0.0, 0.635), (0, 1, 0), (0, 0, 1))
    en = lambda u, v=0.0, e=0.0: (lambda p: f(np.asarray(p, float) + (u, v, e)))
    plaque(en(0.0), cadre(-0.27, 0.27, -0.052, 0.052, 0.015), 0.012, 'acier-noir', 'ouie', plan='baie-treuil', creux=(0.012, 0.010))
    tourne((2.628, -0.20, 0.635), (0, 1, 0), [(0, 0.0), (0.0, 0.024), (0.40, 0.024), (0.40, 0.0)], 'cable', 10, 'tambour', (1, 2))
    barre((2.655, -0.03, 0.635), (2.655, 0.05, 0.60), 0.013, 'galva', 6)
    for s in (1, -1):
        manille(np.array((2.632, s * 0.43, 0.635)), (1, 0, 0), 0.040)
        k = lambda p, s=s: en(s * 0.36, 0.0)(p)
        P = [(2.56, s * 0.52, 0.71), (2.60, s * 0.52, 0.86), (2.590, s * 0.47, 0.945), (2.585, s * 0.38, 0.970), (2.585, 0.0, 0.970)]
        tuyau(P, 0.024, 'acier-noir', 8, (1, 2), plan='arceau', bouts=False, lisse=True)
        tourne((2.615, s * 0.30, 0.875), (1, 0, 0), [(-0.06, 0.0), (-0.05, 0.05), (0.0, 0.072), (0.012, 0.072), (0.014, 0.064)], 'plastique', 14, 'corps-projecteur', (0, 0))
        plaque(face((2.622, s * 0.30, 0.875), (0, 1, 0), (0, 0, 1)), rond(0.066, 16), 0.008, 'plastique', 'optique', plan='projecteur', local=0, c=0.003)
        barre((2.60, s * 0.30, 0.71), (2.60, s * 0.30, 0.81), 0.012, 'acier-noir', 5)
        # Crochets et rotule de l'arrière.
        manille(np.array((-2.615, s * 0.52, 0.60)), (-1, 0, 0), 0.040)
        plaque(face((2.566, s * 0.735, 0.635), (s * -0.37, s * 0.93 * s, 0), (0, 0, 1)), cadre(-0.05, 0.05, -0.028, 0.028, 0.008), 0.012, 'plastique', 'feu-orange',
               plan='clignotant', local=0, c=0.003)
    barre((2.592, -0.53, 0.86), (2.592, 0.53, 0.86), 0.018, 'acier-noir', 8, (0, 0))
    B = [(-2.40, 0.95), (-2.54, 0.90), (-2.62, 0.60), (-2.62, -0.60), (-2.54, -0.90), (-2.40, -0.95)]
    r = lambda dx, k: [(x + dx * (x < -2.42), y * k) for x, y in B]
    loft([(0.50, r(0.05, 0.97)), (0.54, B), (0.665, B), (0.69, r(0.02, 0.985))], 'acier-noir', 'antiderapant', 'passage', plan='pare-chocs-ar')
    g = face((-2.392, 0.0, 0.875), (0, -1, 0), (0.05, 0, 1))
    immatriculation(lambda p: g(np.asarray(p, float) + (0.0, 0.0, 0.0)), 0.050, 0.23)
    tuyau([(-2.60, 0, 0.52), (-2.69, 0, 0.52), (-2.69, 0, 0.60)], 0.018, 'galva', 7, plan='tube-galva')
    tourne((-2.69, 0, 0.59), (0, 0, 1), [(0, 0.012), (0.012, 0.026), (0.030, 0.030), (0.050, 0.022), (0.058, 0.0)], 'galva', 10, 'rotule')
    f = face((2.46, 0.0, 0.79), (0, 1, 0), (0, 0, 1))
    immatriculation(lambda p: f(np.asarray(p, float) + (0.0, -0.005, 0.016)), 0.050, 0.23)


def prise_air():
    """Prise d'air haute, à droite, du flanc de capot au toit, le long du montant."""
    y = -0.955
    P = np.array([(1.30, y + 0.02, 1.04), (1.26, y - 0.035, 1.12), (1.10, y - 0.030, 1.24), (0.86, y + 0.080, 1.46), (0.60, y + 0.215, 1.72), (0.56, y + 0.235, 1.80), (0.56, y + 0.235, 1.90)])
    tuyau(P, 0.040, 'plastique', 9, (1, 3), plan='prise-air', lisse=True)
    loft([(1.89, rectangle(0.50, 0.63, y + 0.180, y + 0.290)), (1.93, rectangle(0.49, 0.66, y + 0.170, y + 0.300)), (2.02, rectangle(0.49, 0.67, y + 0.170, y + 0.300)),
          (2.045, rectangle(0.51, 0.64, y + 0.190, y + 0.280))], 'plastique', 'plastique', 'plastique', plan='tete-prise', pas=(1, 1))
    persiennes(face((0.671, y + 0.235, 1.975), (0, 1, 0), (0, 0, 1)), -0.055, 0.055, -0.036, 0.036, 3, 'plastique', e=0.010, plan='grille-prise')
    plaque(face((1.30, y + 0.018, 1.02), (1, 0, 0), (0, 0, 1)), cadre(-0.09, 0.09, -0.06, 0.07, 0.02), 0.020, 'plastique', plan='platine-prise')


def galerie():
    """Galerie d'acier et son chargement : sacs, bâche roulée, jerrycans, cantine."""
    x0, x1, y, z = -1.92, 0.28, 0.66, 1.905
    for s in (1, -1):
        for h in (0.0, 0.10):
            barre((x0, s * y, z + h), (x1, s * y, z + h), 0.013, 'acier-noir', 5, (1, 2))
        for x in np.linspace(x0, x1, 6):
            barre((x, s * y, z), (x, s * y, z + 0.10), 0.010, 'acier-noir', 5)
        for x in (x0 + 0.15, -0.80, x1 - 0.15):  # pieds
            poutre((x, s * (y - 0.01), 1.76), (x, s * y, z), 0.05, 0.012, 'acier-noir', haut=(0, 1, 0), plan='pied-galerie')
    for x in (x0, x1):
        for h in (0.0, 0.10):
            barre((x, -y, z + h), (x, y, z + h), 0.013, 'acier-noir', 5, (1, 2))
    for x in np.linspace(x0 + 0.18, x1 - 0.18, 8):
        poutre((x, -y, z), (x, y, z), 0.045, 0.012, 'acier-noir', plan='latte')
    n = len(NAPPES)
    o = z + 0.008
    sac((-1.56, 0.30, o + 0.13), 0.62, 0.36, 0.27, 84, 3, 'sac-kaki', pas=(2, 2))
    sac((-1.58, -0.30, o + 0.12), 0.60, 0.33, 0.24, 96, 5, 'sac-noir', pas=(2, 2))
    sac((-1.12, 0.05, o + 0.12), 0.82, 0.34, 0.24, 91, 7, 'sac-kaki', pas=(2, 2))
    p = repere((-0.62, 0.10, o))
    pave(p, -0.24, 0.24, -0.42, 0.42, 0.0, 0.26, 'cantine', 'cantine', 'cantine', plan='cantine', pas=(1, 1))
    for v in (-0.42, 0.42):
        for u in (-0.24, 0.24):
            pave(p, u - 0.012, u + 0.012, v - 0.012, v + 0.012, 0.0, 0.263, 'acier-noir', 'acier-noir', plan='coin-cantine')
    for v in (-0.20, 0.20):
        tuyau([p((-0.250, v, 0.0)), p((-0.250, v, 0.268)), p((0.250, v, 0.268)), p((0.250, v, 0.0))], 0.008, 'sangle', 4, plan='sangle')
    tourne((-0.22, -0.60, o + 0.085), (0, 1, 0), [(0, 0.02), (0.0, 0.080), (0.30, 0.088), (0.60, 0.082), (0.90, 0.088), (1.20, 0.080), (1.20, 0.02)], 'sac-kaki', 14, 'bache-roulee',
           (1, 2), lisse=True)
    for y_ in (-0.35, 0.05, 0.42):
        tourne((-0.22, y_ - 0.012, o + 0.085), (0, 1, 0), [(0, 0.088), (0.004, 0.092), (0.020, 0.092), (0.024, 0.088)], 'sangle', 14, 'sangle-ronde')
    for x, v in ((0.08, -0.36), (0.08, 0.0), (0.08, 0.36)):
        jerrycan(x, v, o)
    for v in (-0.36, 0.0, 0.36):
        barre((0.17, v - 0.17, o + 0.25), (0.17, v + 0.17, o + 0.25), 0.008, 'sangle', 4)


def marchepieds():
    for s in (1, -1):
        y = s * 0.955
        P = [(0.94, s * 0.80, 0.42), (0.90, y, 0.40), (0.84, y, 0.40), (-0.72, y, 0.40), (-0.78, y, 0.40), (-0.82, s * 0.80, 0.42)]
        tuyau(P, 0.032, 'acier-noir', 8, (1, 2), plan='marchepied', lisse=True)
        for x in (0.50, -0.38):
            pave(repere(), x - 0.17, x + 0.17, y - 0.060, y + 0.030, 0.425, 0.440, 'acier-noir', 'antiderapant', plan='marche')
        for x in (0.72, 0.06, -0.60):
            barre((x, s * 0.78, 0.43), (x, y, 0.40), 0.018, 'acier-noir', 5)
        # Bavettes derrière les roues.
        for x in (1.50 - 0.47, -1.35 - 0.47):
            h = face((x, s * YR, 0.50), (0, -1, 0), (0.12, 0, 1))
            for k in (1, -1):
                plaque(lambda p, k=k: h(np.asarray(p, float) * (k, 1, k)), cadre(-0.15, 0.15, -0.30, 0.0, 0.02), 0.008, 'plastique', plan='bavette', c=0.002)


def dessous():
    for x, s in ((2.36, 1), (-2.36, -1)):       # jupes, sous les pare-chocs
        quad((x, -0.86, 0.38), (x, 0.86, 0.38), (x, 0.86, 0.60), (x, -0.86, 0.60), (s, 0, 0), 'passage', densite=0.4)
        quad((x, -0.80, 0.385), (x, 0.80, 0.385), (x - s * 0.5, 0.80, 0.385), (x - s * 0.5, -0.80, 0.385), (0, 0, -1), 'passage', densite=0.2)
    for x in (1.50, -1.35):                     # élargisseurs d'aile
        aile(x, R, R + 0.055, 0.928, -8, 188, l=0.034, e=0.052, sorte='plastique', n=14, plan='elargisseur')
    for s in (1, -1):
        pave(repere(), -2.40, 2.42, s * 0.46 - 0.04, s * 0.46 + 0.04, 0.42, 0.54, 'passage', 'passage', 'passage', plan='longeron', pas=(1, 1))
    pave(repere(), 0.9, 2.2, -0.30, 0.30, 0.33, 0.50, 'passage', 'passage', 'passage', plan='carter', pas=(1, 1))
    barre((-1.2, 0, 0.40), (0.9, 0, 0.42), 0.032, 'essieu', 6)
    for x in (1.50, -1.35):
        train(x, YR, R, L, RJ, n=36, rm=0.065, moyeu=0.045, creux=0.035)
    tourne((-2.30, -0.56, 0.44), (-1, 0, 0), [(0, 0.0), (0, 0.032), (0.24, 0.032), (0.24, 0.026), (0.12, 0.0)], 'essieu', 10, 'pot')


def patiner(peintre, graine, bas=0.55):
    """Service en campagne : peinture mate farinée, éclaboussures derrière les roues, éraflures."""
    def f(q, flou):
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = np.asarray(peintre(q, flou), np.float32).copy()
        x, y, z = q.T
        t.eclat(0.05 * bruit(q * (0.8, 1.2, 1.6), graine) + 0.045 * bruit(q * 5.0, graine + 1) + 0.03 * bruit(q * 27, graine + 2))
        k = np.clip((bas + 0.45 - z) / 0.62, 0, 1) ** 1.4 * (0.50 + 0.55 * bruit(q * 3.3, graine + 3) + 0.3 * bruit(q * 14, graine + 4))
        for xa in (1.50, -1.35):                # gerbes de boue derrière les roues
            d = np.hypot((x - xa + 0.42) / 0.55, (z - 0.55) / 0.42)
            k += np.clip(1 - d, 0, 1) * np.clip(0.4 + bruit(q * (5, 5, 9), graine + 5) + 0.6 * bruit(q * 30, graine + 6), 0, 1) * 0.9
        t.c += (BOUE.astype(np.float32) * 0.94 - t.c) * np.clip(k, 0, 0.72)[:, None].astype(np.float32)
        k = np.clip(bruit(q * (6, 6, 34), graine + 7) + 0.4 * bruit(q * (30, 30, 90), graine + 8) - 0.62, 0, 1) * (z < 1.1)
        t.eclat(0.35 * k)
        k = 0.10 + 0.10 * bruit(q * 1.7, graine + 9)
        t.c += (np.array((160, 146, 120), np.float32) / 255 - t.c) * np.clip(k, 0, 0.25)[:, None].astype(np.float32)
        return t.c
    return f


def peindre_toile(couleur, graine):
    """Sac de toile : plis, coutures, sangles, crasse."""
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        x = (q[:, 0] + 5) % 10 - 5
        t.eclat(0.16 * bruit(q * (4.0, 9.0, 9.0), graine) + 0.09 * bruit(q * (14, 22, 22), graine + 1) + 0.05 * bruit(q * 80, graine + 2))
        for b in (-0.15, 0.15):
            t.eclat(-0.25 * np.exp(-((np.abs(x - b) - 0.018) / 0.006) ** 2))
            t.pose(np.abs(x - b) - 0.016, couleur * 0.62, 0.9)
        t.trait(np.abs(q[:, 1]) - 0.012, couleur * 0.35, 0.003, 0.7)
        k = np.clip(0.15 + 0.35 * bruit(q * 4, graine + 3), 0, 0.4)
        t.c += (BOUE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
        return t.c
    return f


def peindre_cantine(q, flou):
    """Cantine métallique : nervures, numéro au pochoir, chocs."""
    u, v, g = q.T
    t = Toile(len(q), VERT_CE * 0.86, flou)
    p = np.stack([u, v, g * 0.3], 1)
    t.eclat(0.08 * bruit(p * 5, 2711) + 0.05 * bruit(p * 28, 2712))
    for b in (0.075, 0.185):
        t.eclat(np.where(v > 0, 0.16 * np.exp(-((v - b - 0.004) / 0.005) ** 2) - 0.22 * np.exp(-((v - b + 0.005) / 0.005) ** 2), 0))
    t.trait(np.where(v > 0, v - 0.222, 9.0), NOIR, 0.004, 0.7)
    ecrire(t, '3 CIE', 0.05, u, v, 0.30, 0.105, BLANC_FR * 0.9, ou=(g < 9) * np.clip(0.7 + bruit(p * 40, 2713), 0, 1), flou=flou / 2)
    k = bruit(p * 13, 2714) + 0.6 * bruit(p * 44, 2715)
    t.pose(np.where(k > 0.85, -0.003, 0.01), METAL * 0.6, 0.6)
    return t.c


def vt4():
    carrosserie(CAISSE); retro(CAISSE, *CAISSE.miroirs); essuie_glaces(CAISSE); poignees(CAISSE)
    pare_chocs(); prise_air(); galerie(); marchepieds(); dessous()
    antenne((-2.02, 0.56, 1.72), 1.5)
    antenne((-2.02, -0.56, 1.72), 1.1)
    P = {**communs(TERRE, 2720, R, L, RJ, '6184 0257', jante=NOIR * 1.5, boulons=6, rb=0.070, trous=8, rm=0.065),
         **{k: v for k, v in peintres_voiture(CAISSE, TERRE, 'neuve', 2700).items() if k not in ('pneu', 'jante', 'immat', 'passage', 'plastique', 'feu-orange', 'miroir')}}
    for i, k in enumerate(('flanc', 'cote', 'toit', 'avant', 'arriere')):
        P[k] = patiner(P[k], 2730 + 10 * i)
    P.update({'acier-noir': peindre_sombre(NOIR * 1.45, 2780), 'ouie': gris(NOIR * 0.6, 2781), 'optique': peindre_optique(0.064), 'cable': gris(METAL * 0.5, 2782, 3.0),
              'antiderapant': gris(NOIR * 1.5, 2783, 3.0), 'sac-kaki': peindre_toile(TOILE, 2784), 'sac-noir': peindre_toile(NOIR * 1.9, 2788), 'cantine': peindre_cantine,
              'sangle': gris(NOIR * 1.7, 2792, 2.0), 'jerrycan': peindre_jerrycan(2793),
              'plastique': gris(PLASTIQUE_AUTO * 1.15, 2796, 2.0)})
    return P, ()

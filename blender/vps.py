# VPS, véhicule de patrouille spéciale (E-01) : importé par terrestres.py. Tout-terrain ouvert, pare-brise rabattu sur
# le capot, arceaux, couronne de toit et 12,7, 7,62 du chef de bord. Longueur et largeur publiques, le reste approché
# (à vérifier). Sièges, volant et poignées des armes suivent les places de vps.toml.
from gbc import jerrycan, peindre_jerrycan, peindre_sombre
from roulants import *
from vt4 import peindre_toile

R, L, RJ, YR = 0.445, 0.265, 0.215, 0.795
AV, AR = 1.55, -1.64
CONDUCTEUR, CHEF = np.array((0.0, 0.47, 0.95)), np.array((0.0, -0.47, 0.95))
ARRIERE = [np.array((-0.83, s * 0.50, 1.03)) for s in (1, -1)]
TIREUR = np.array((-1.82, 0.0, 0.94))
SABLE, BRUN = np.array((152, 132, 102)) / 255, np.array((104, 84, 62)) / 255
TOILE = np.array((104, 96, 70)) / 255
AILES = [
    (2.425, [(0.74, 0.60), (0.77, 0.68), (0.77, 1.095), (0.72, 1.145), (0.0, 1.155)]),
    (2.340, [(0.77, 0.55), (0.80, 0.63), (0.80, 1.120), (0.75, 1.175), (0.0, 1.185)]),
    (0.840, [(0.77, 0.47), (0.80, 0.55), (0.80, 1.170), (0.75, 1.225), (0.0, 1.235)]),
]
CAPOT = [
    (2.430, [(0.600, 1.00), (0.610, 1.10), (0.605, 1.235), (0.560, 1.275), (0.0, 1.290)]),
    (2.360, [(0.625, 1.00), (0.635, 1.10), (0.630, 1.260), (0.580, 1.300), (0.0, 1.318)]),
    (0.830, [(0.690, 1.00), (0.700, 1.10), (0.695, 1.335), (0.640, 1.375), (0.0, 1.392)]),
]
AUVENT = [
    (0.845, [(0.77, 0.47), (0.80, 0.55), (0.80, 1.340), (0.755, 1.390), (0.0, 1.402)]),
    (0.660, [(0.77, 0.47), (0.80, 0.55), (0.80, 1.345), (0.755, 1.395), (0.0, 1.407)]),
]
# Benne : flancs et rebord seulement, l'intérieur est posé à part.
BENNE = [
    (-0.360, [(0.77, 0.47), (0.80, 0.55), (0.80, 1.155), (0.785, 1.172), (0.735, 1.172)]),
    (-2.400, [(0.77, 0.50), (0.80, 0.58), (0.80, 1.155), (0.785, 1.172), (0.735, 1.172)]),
    (-2.430, [(0.75, 0.53), (0.78, 0.60), (0.78, 1.150), (0.770, 1.168), (0.735, 1.168)]),
]
X_CAGE, Y_CAGE, Z_CAGE = (-1.08, -2.36), 0.665, 2.290
PIVOT, ARME = np.array((-1.11, 0.0, 2.39)), np.array((-1.13, 0.0, 2.60))
PIVOT_CHEF, ARME_CHEF = np.array((0.86, -0.48, 1.64)), np.array((0.86, -0.48, 1.68))


def camo(q):
    """Sable, larges bandes brunes au pistolet, à bords fondus."""
    p = q + (3.1, 4.2, 0.6)
    o = np.stack([bruit(p * 1.3 + k * 17.0, 2905 + k) for k in range(3)], 1) * 0.30
    a = bruit((p + o) * (1.75, 0.8, 1.1) + (0, 0, 0.6) * p[:, :1], 2900) + 0.18 * bruit((p + o) * 3.1, 2901)
    k = np.clip((a + 0.02) / 0.09, 0, 1)
    return SABLE + (BRUN - SABLE) * (k * k * (3 - 2 * k))[:, None]


def details(t, q, flou):
    """Emboutis, joints du capot et des ailes, points de soudure, arêtes râpées."""
    x, y, z = q.T
    a = np.abs(y)
    flanc = a > 0.765
    capot = (z > 1.19) & (x > 0.86) & (a < 0.72)
    t.trait(np.where(capot & (z > 1.27), a - 0.56, 9.0), NOIR, 0.004, 0.35)
    for b in (0.20, 0.36):                      # nervures du capot
        t.eclat(np.where(capot & (x > 1.38) & (x < 2.25), 0.15 * np.exp(-((a - b - 0.010) / 0.010) ** 2) - 0.20 * np.exp(-((a - b + 0.010) / 0.010) ** 2), 0))
    t.trait(np.where(capot & (a > 0.55), z - 1.215, 9.0), NOIR, 0.006, 0.6)
    t.trait(np.where((a > 0.60) & (z > 1.05) & (x > 0.86), x - 2.30, 9.0), NOIR, 0.004, 0.45)
    t.trait(np.where(flanc & (x > 0.6), x - 0.852, 9.0), NOIR, 0.006, 0.7)
    s = np.where(flanc & (x < -0.38), z - 0.985, 9.0)       # pli embouti du flanc de benne
    t.eclat(0.18 * np.exp(-((s - 0.012) / 0.012) ** 2) - 0.24 * np.exp(-((s + 0.010) / 0.012) ** 2))
    t.trait(np.where(flanc & (x < -0.38), z - 0.615, 9.0), NOIR, 0.004, 0.45)
    for b in (-0.415, -1.085, -2.33):
        t.trait(np.where(flanc & (z < 1.15), x - b, 9.0), NOIR, 0.004, 0.45)
    pas = (x + 5) % 0.11 - 0.055
    t.pose(np.where(flanc & (x < -0.38), np.hypot(pas, z - 1.125), 9.0) - 0.005, NOIR, 0.35)
    # Peinture usée au passage des bottes : seuils, rebords de benne, pied du capot.
    e = np.minimum(np.where(z > 1.10, np.abs(z - 1.170), 9.0), np.where((x > -0.4) & (x < 0.7), np.abs(z - 0.60), 9.0)) * np.where(x < 0.72, 1, 9)
    k = np.clip(bruit(q * 13, 2941) + 0.6 * bruit(q * 41, 2942) - 0.30 - e * 9, 0, 1)
    t.pose(np.where(k > 0.02, -0.004, 0.02), METAL * 0.55, 0.75)


def pose(n, avant, haut, o):
    """Place les nappes depuis la `n`-ième, faites debout : leur +Z vers `avant`, leur +X vers `haut`."""
    w, u = np.asarray(avant, float), np.asarray(haut, float)
    w = w / np.linalg.norm(w)
    u = u - w * (u @ w); u /= np.linalg.norm(u)
    deplacer(n, np.stack([u, np.cross(w, u), w]), np.asarray(o, float))


def coussin(l, b, h, r=0.05, sorte='siege', pas=(4, 6)):
    """Coussin de `l` (x) par `b` (y), épais de `h`, dessus bombé, à l'origine."""
    a = np.radians(np.array([0, 45, 90]))
    def C(d):
        d = min(d, b * 0.30)
        k = max(r - d, 0.012)
        return [(sx * (l / 2 - d - k) + k * math.cos(t + b0), sy * (b / 2 - d - k) + k * math.sin(t + b0))
                for sx, sy, b0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for t in a]
    loft([(0.0, C(0.012)), (0.018, C(0.0)), (h - 0.040, C(0.0)), (h - 0.013, C(0.012)), (h, C(0.042))], sorte, sorte, sorte, pas=pas, plan='coussin')
    if pas[0]:
        for x in NAPPES[-2:]:                   # de loin, un simple carreau
            x.pas = (1, 3)


def siege(p, sol, tete=True):
    """Siège baquet : assise sous `p`, dossier incliné, appui-tête, socle jusqu'au plancher `sol`."""
    x, y, z = p
    n = len(NAPPES)
    coussin(0.50, 0.47, 0.130, 0.07)
    pose(n, (-0.05, 0, 1), (1, 0, 0), (x + 0.045, y, z - 0.128))
    for s in (1, -1):                           # bourrelets
        n = len(NAPPES)
        coussin(0.42, 0.085, 0.150, 0.035, pas=(0, 0))
        pose(n, (-0.05, 0, 1), (1, 0, 0), (x + 0.03, y + s * 0.212, z - 0.120))
    haut = np.array((-0.15, 0.0, 1.0))
    o = np.array((x - 0.265, y, z + 0.02))
    n = len(NAPPES)
    coussin(0.66, 0.46, 0.115, 0.08)
    pose(n, (1, 0, 0.15), haut, o + haut * 0.31)
    for s in (1, -1):
        n = len(NAPPES)
        coussin(0.46, 0.085, 0.145, 0.035, pas=(0, 0))
        pose(n, (1, 0, 0.15), haut, o + haut * 0.27 + (0, s * 0.205, 0))
    if tete:
        n = len(NAPPES)
        coussin(0.17, 0.27, 0.095, 0.05)
        pose(n, (1, 0, 0.15), haut, o + haut * 0.755)
        for s in (1, -1):
            barre(o + haut * 0.60 + (0.05, s * 0.06, 0), o + haut * 0.72 + (0.05, s * 0.06, 0), 0.008, 'galva', 5)
    pave(repere((x, y, 0)), -0.17, 0.24, -0.20, 0.20, sol, z - 0.115, 'sombre', plan='socle', pas=(1, 1))
    # Harnais : deux sangles sur le dossier.
    for s in (1, -1):
        q = face(o + haut * 0.0 + (0.110, s * 0.09, 0.018), (0, 1, 0), haut)
        plaque(q, cadre(-0.022, 0.022, 0.10, 0.60), 0.010, 'sangle', plan='harnais', c=0.002)


def avant():
    """Ailes, capot, calandre, phares, auvent, pare-brise rabattu."""
    coque(AILES, [(AV, R, 0.53)], sortes=('caisse', 'toit'), bouts=('caisse', 'passage'), fond=0.54, plan='ailes', entier=True, n=10)
    coque(CAPOT, sortes=('caisse', 'toit'), bouts=('caisse', None), plan='capot', entier=True)
    coque(AUVENT, sortes=('caisse', 'toit'), bouts=('caisse', 'sombre'), plan='auvent', entier=True)
    f = face((2.424, 0.0, 0.0), (0, 1, 0), (0, 0, 1))
    en = lambda u, v, e=0.0: (lambda p: f(np.asarray(p, float) + (u, v, e)))
    plaque(f, [(-0.48, 0.795), (0.48, 0.795), (0.48, 1.225), (0.45, 1.250), (-0.45, 1.250), (-0.48, 1.225)], 0.030, 'caisse', 'ouie', plan='calandre', creux=(0.026, 0.024), pas=(2, 1))
    for i in range(8):                          # lames
        v = 0.838 + 0.0515 * i
        nappe([[f((u, v + dv, e)) for u in (-0.455, 0.455)] for dv, e in ((0.030, 0.006), (0.020, 0.026), (-0.006, 0.030), (-0.010, 0.008))], [[(x, y) for x in (0, 0.9)] for y in (0, 0.02, 0.05, 0.07)],
              'lame', 'caisse', np.array([f((0, v + 0.012, -0.01))] * 4), (1, 1))
    for u in (-0.16, 0.16):
        poutre(f((u, 0.815, 0.020)), f((u, 1.230, 0.020)), 0.018, 0.016, 'caisse', haut=(1, 0, 0), pas=(0, 0), plan='montant-calandre')
    for s in (1, -1):
        plaque(en(s * 0.645, 0.975, -0.004), cadre(-0.118, 0.118, -0.118, 0.112, 0.022), 0.032, 'sombre', 'ouie', plan='carre-phare', local=0, creux=(0.016, 0.010), pas=(2, 1))
        plaque(en(s * 0.645, 0.975, 0.012), rond(0.092, 20), 0.024, 'sombre', 'optique', plan='phare', local=0, c=0.006, pas=(2, 4))
        for d in (-0.045, 0.045):               # grille de protection
            barre(f((s * 0.645 + d, 0.880, 0.042)), f((s * 0.645 + d, 1.070, 0.042)), 0.005, 'sombre', 4)
        barre(f((s * 0.645 - 0.10, 0.975, 0.044)), f((s * 0.645 + 0.10, 0.975, 0.044)), 0.005, 'sombre', 4)
        plaque(en(s * 0.645, 0.765), cadre(-0.080, 0.080, -0.030, 0.030, 0.010), 0.020, 'sombre', 'feu-blanc', plan='av-blanc', local=0, c=0.004)
        k = face((2.235, s * 0.700, 1.176), (0, -s, 0), (s * 1.0, 0, 0.02))
        plaque(k, cadre(-0.042, 0.042, -0.070, 0.070, 0.016), 0.040, 'sombre', 'feu-orange', plan='av-orange', local=0, c=0.012)
        for x in (1.05, 2.10):                  # attaches du capot
            barre((x, s * 0.690, 1.200), (x, s * (0.650 + 0.02 * (x < 1.5)), 1.300 + 0.045 * (x < 1.5)), 0.012, 'sombre', 5)
        retroviseur((0.735, s * 0.785, 1.250), s, 0.24, 0.155, ((0.04, 0.11, 0.07), (0.0, 0.05, 0.10)))
    # Pare-brise rabattu : cadre, deux glaces, essuie-glaces, butées de caoutchouc.
    k = face((0.875, 0.0, 1.412), (0, -1, 0), (1.0, 0, -0.030))
    plaque(k, cadre(-0.665, 0.665, 0.0, 0.485, 0.025), 0.036, 'caisse', plan='cadre-baie', c=0.010, pas=(2, 1))
    quad(*(k((u, v, 0.0)) for u, v in cadre(-0.655, 0.655, 0.01, 0.475)), (0, 0, -1), 'sombre', (0, 0), densite=0.4)
    for s in (1, -1):
        g = lambda p, s=s: k(np.asarray(p, float) + (s * 0.318, 0.245, 0.032))
        plaque(g, cadre(-0.296, 0.296, -0.190, 0.190, 0.030), 0.014, 'sombre', 'glace-couchee', plan='glace', local=0, creux=(0.014, 0.008), pas=(2, 1))
        barre(g((-0.10, 0.185, 0.020)), g((0.02, 0.020, 0.024)), 0.007, 'sombre', 4)
        barre(g((-0.17, -0.02, 0.020)), g((0.21, 0.060, 0.020)), 0.008, 'sombre', 4)
        barre(k((s * 0.50, 0.02, 0.0)), k((s * 0.50, 0.02, -0.045)), 0.022, 'sombre', 6)
        barre(k((s * 0.50, 0.45, 0.0)), k((s * 0.50, 0.45, -0.060)), 0.020, 'sombre', 6)
        barre(k((s * 0.60, -0.02, 0.012)), k((s * 0.42, -0.02, 0.012)), 0.018, 'sombre', 6)


def pare_chocs():
    B = [(2.44, -0.93), (2.545, -0.90), (2.635, -0.48), (2.635, 0.48), (2.545, 0.90), (2.44, 0.93)]
    r = lambda dx, k: [(x - dx * (x > 2.5), y * k) for x, y in B]
    loft([(0.515, r(0.05, 0.97)), (0.555, B), (0.680, B), (0.705, r(0.02, 0.985))], 'sombre', 'sombre', 'passage', plan='pare-chocs')
    f = face((2.636, 0.0, 0.618), (0, 1, 0), (0, 0, 1))
    plaque(f, cadre(-0.25, 0.25, -0.048, 0.048, 0.015), 0.012, 'sombre', 'ouie', plan='baie-treuil', creux=(0.012, 0.010))
    tourne((2.628, -0.19, 0.618), (0, 1, 0), [(0, 0.0), (0.0, 0.024), (0.38, 0.024), (0.38, 0.0)], 'cable', 10, 'tambour', (1, 2))
    barre((2.655, -0.03, 0.618), (2.655, 0.05, 0.585), 0.013, 'galva', 6)
    # Treuil sur la poutre, arceau de calandre, filet roulé en travers.
    tourne((2.540, -0.16, 0.765), (0, 1, 0), [(0, 0.0), (0, 0.062), (0.05, 0.068), (0.055, 0.040), (0.265, 0.040), (0.27, 0.068), (0.32, 0.062), (0.32, 0.0)], 'sombre', 12, 'treuil', (2, 2))
    for s in (1, -1):
        manille(np.array((2.632, s * 0.40, 0.618)), (1, 0, 0), 0.040)
        tuyau([(2.555, s * 0.47, 0.69), (2.580, s * 0.47, 0.84), (2.570, s * 0.44, 0.915), (2.565, s * 0.36, 0.940), (2.565, 0.0, 0.940)], 0.022, 'sombre', 8, (2, 3), plan='arceau-avant', bouts=False, lisse=True)
    h = face((2.588, 0.69, 0.618), (-0.2095, 0.978, 0), (0, 0, 1))
    immatriculation(h, 0.046, 0.205)


def poste():
    """Plancher, tunnel, planche de bord, volant, leviers, radios."""
    p = repere()
    pave(p, -0.36, 0.67, -0.77, 0.77, 0.46, 0.530, 'caisse', 'antiderapant', 'passage', plan='plancher', pas=(1, 1))
    for s in (1, -1):                           # seuils
        pave(p, -0.37, 0.67, s * 0.765 - 0.035, s * 0.765 + 0.035, 0.455, 0.600, 'caisse', 'caisse', 'passage', plan='seuil', pas=(1, 1))
    loft([(0.52, rectangle(-0.36, 0.67, -0.150, 0.150)), (0.68, rectangle(-0.36, 0.67, -0.115, 0.115)), (0.70, rectangle(-0.36, 0.67, -0.095, 0.095))], 'sombre', 'sombre', plan='tunnel')
    # Planche de bord : bandeau, casquette, bloc de cadrans devant le conducteur, coffre radio au milieu.
    C = [(0.665, 1.08), (0.560, 1.08), (0.500, 1.13), (0.490, 1.33), (0.540, 1.385), (0.665, 1.395)]
    A = np.array([[(x, y, z) for x, z in C] for y in (-0.745, 0.745)])
    s = cumul(np.linalg.norm(np.diff(A[0], axis=0), axis=1))
    nappe(A, np.stack(np.broadcast_arrays(np.array([[0.0], [1.49]]), s[None]), 2), 'planche', 'tableau', np.array([(0.62, y, 1.24) for y in (-0.745, 0.745)]), (1, 1))
    for i, k in ((0, -1), (1, 1)):              # joues
        K = A[i]
        nappe(np.stack([np.repeat(K.mean(0)[None], 7, 0), K[[0, 1, 2, 3, 4, 5, 0]]]), np.stack([np.repeat(K.mean(0)[None], 7, 0), K[[0, 1, 2, 3, 4, 5, 0]]])[..., ::2], 'joue', 'sombre', (0, k, 0), (0, 0))
    c = face((0.496, CONDUCTEUR[1], 1.255), (0, -1, 0), (0.05, 0, 1))
    plaque(c, cadre(-0.175, 0.175, -0.060, 0.100, 0.030), 0.030, 'sombre', 'cadrans', plan='cadrans', local=0, creux=(0.010, 0.008), pas=(1, 1))
    pave(p, 0.36, 0.52, -0.155, 0.155, 1.000, 1.180, 'radio', 'radio', 'radio', plan='radio', pas=(1, 1))
    barre((0.42, -0.10, 1.18), (0.42, -0.10, 1.225), 0.010, 'sombre', 5)
    q = face((0.484, -0.02, 1.330), (0, -1, 0), (0.10, 0, 1))      # écran de navigation
    quad(*(q((u, v, 0.0)) for u, v in cadre(-0.105, 0.105, -0.070, 0.070)), (1, 0, 0), 'sombre', (0, 0))
    plaque(q, cadre(-0.105, 0.105, -0.070, 0.070, 0.012), 0.026, 'sombre', 'ecran', plan='ecran', local=0, creux=(0.012, 0.004))
    # Volant : au point où sont les mains du conducteur.
    o = CONDUCTEUR + (0.43, 0.0, 0.32)
    d = np.array((-0.80, 0.0, 0.60))
    u, v = np.array((0.0, 1.0, 0.0)), np.array((0.60, 0.0, 0.80))
    a = np.linspace(0, 2 * math.pi, 25)
    tuyau(o + 0.165 * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v), 0.0135, 'sombre', 6, (4, 3), plan='volant', bouts=False, lisse=True)
    for t in (0.15, math.pi - 0.15, -math.pi / 2):
        barre(o - d * 0.030, o + 0.160 * (math.cos(t) * u + math.sin(t) * v), 0.011, 'sombre', 5)
    tourne(o - d * 0.045, d, [(0, 0.0), (0, 0.040), (0.022, 0.044), (0.034, 0.030), (0.036, 0.0)], 'sombre', 10, 'moyeu-volant')
    barre(o - d * 0.03, o - d * 0.22, 0.026, 'sombre', 7)
    for x, y, h, k in ((0.30, 0.02, 0.24, 0.02), (0.16, -0.03, 0.15, 0.0), (0.05, 0.06, 0.17, 0.05)):       # leviers
        barre((x, y, 0.69), (x - 0.03, y + k, 0.70 + h), 0.009, 'galva', 5)
        boule((x - 0.03, y + k, 0.70 + h), 0.022, 'sombre', 8, (0, 0))
    for y in (0.36, 0.47, 0.58):                # pédales
        barre((0.655, y, 0.74), (0.615, y, 0.66), 0.010, 'sombre', 4)
        pave(repere((0.605, y, 0.645)), -0.010, 0.010, -0.030, 0.030, -0.045, 0.045, 'sombre', 'sombre', 'sombre', plan='pedale')
    pave(p, -0.33, -0.03, -0.165, 0.165, 0.70, 0.93, 'boite-mun', 'boite-mun', plan='coffre-central', pas=(1, 1))
    siege(CONDUCTEUR, 0.53); siege(CHEF, 0.53)
    # Extincteur au pied du chef de bord.
    tourne((0.50, -0.66, 0.54), (0, 0, 1), [(0, 0.0), (0, 0.045), (0.22, 0.047), (0.26, 0.030), (0.28, 0.014), (0.32, 0.014), (0.32, 0.0)], 'rouge', 10, 'extincteur')


def benne():
    """Flancs, passages de roue, plancher des passagers, plate-forme du tireur, hayon et roue de secours."""
    coque(BENNE, [(AR, R, 0.53)], sortes=('caisse', 'toit'), bouts=(None, 'caisse'), fond=0.54, plan='benne', n=10)
    p = repere()
    x0, x1, xb = -2.41, -0.36, -1.12
    for s in (1, -1):
        for (y0, z0), (y1, z1) in (((0.770, 0.47), (0.800, 0.55)), ((0.800, 0.55), (0.800, 1.155)), ((0.800, 1.155), (0.785, 1.172))):
            quad((x1, s * 0.735, z0), (x1, s * y0, z0), (x1, s * y1, z1), (x1, s * 0.735, z1), (1, 0, 0), 'caisse')
        quad((x0, s * 0.735, 0.60), (x1, s * 0.735, 0.60), (x1, s * 0.735, 1.172), (x0, s * 0.735, 1.172), (0, -s, 0), 'dedans', densite=0.7)
        a, b = sorted((s * 0.515, s * 0.735))
        pave(p, x0, xb, a, b, 0.60, 1.020, 'dedans', 'dedans', plan='coffre-roue', pas=(1, 1), densite=0.8)
    quad((x0, -0.735, 0.60), (x0, 0.735, 0.60), (x0, 0.735, 1.168), (x0, -0.735, 1.168), (1, 0, 0), 'dedans', densite=0.7)
    quad((x0, -0.77, 1.168), (x0, 0.77, 1.168), (x0 - 0.02, 0.77, 1.168), (x0 - 0.02, -0.77, 1.168), (0, 0, 1), 'caisse')
    pave(p, xb, x1, -0.735, 0.735, 0.47, 0.610, 'sombre', 'antiderapant', 'passage', plan='plancher-ar', pas=(1, 1))
    pave(p, x0, xb, -0.515, 0.515, 0.60, TIREUR[2], 'dedans', 'antiderapant', plan='plate-forme', pas=(1, 1))
    for q in ARRIERE:
        siege(q, 0.61)
    # Hayon : panneau, charnières, roue de secours, feux.
    f = face((-2.428, 0.0, 0.0), (0, -1, 0), (0, 0, 1))
    en = lambda u, v, e=0.0: (lambda k: f(np.asarray(k, float) + (u, v, e)))
    plaque(f, cadre(-0.66, 0.66, 0.66, 1.150, 0.02), 0.022, 'caisse', plan='hayon', c=0.008, pas=(2, 1))
    for u in (-0.48, 0.48):
        barre(f((u - 0.05, 0.660, 0.018)), f((u + 0.05, 0.660, 0.018)), 0.018, 'sombre', 6)
        plaque(en(u, 1.10), cadre(-0.030, 0.030, -0.035, 0.035, 0.008), 0.036, 'sombre', plan='loquet', c=0.006)
    n = len(NAPPES)
    roue(0.0, 0.0, R * 0.90, L * 0.70, RJ, 1, n=28, creux=0.04, moyeu=0.02, plan='secours', rm=0.065)
    for x in NAPPES[n:]:
        if 'jante' in x.plan:
            x.pas = (4, 2)
    deplacer(n, np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]), np.array((-2.545, 0.0, 1.030 - R * 0.90)))
    for s in (1, -1):
        for i, c in enumerate(('feu-orange', 'feu-rouge', 'feu-blanc')):
            plaque(en(s * 0.715, 0.985 - 0.082 * i), cadre(-0.045, 0.045, -0.036, 0.036, 0.008), 0.030, 'sombre', c, plan='ar-' + c, local=0, c=0.004)
        manille(np.array((-2.625, s * 0.50, 0.585)), (-1, 0, 0), 0.040)
    pave(p, -2.625, -2.40, -0.86, 0.86, 0.515, 0.650, 'sombre', 'antiderapant', 'passage', plan='pare-chocs-ar', pas=(1, 1))
    h = face((-2.626, 0.0, 0.583), (0, -1, 0), (0, 0, 1))
    immatriculation(lambda k: h(np.asarray(k, float) + (0.0, 0.0, 0.0)), 0.046, 0.21)


def arceaux():
    """Arceau des sièges avant, cage arrière, toit percé de la couronne."""
    T = dict(n=8, pas=(2, 2), lisse=True)
    for s in (1, -1):
        tuyau([(-0.385, s * 0.768, 1.15), (-0.375, s * 0.762, 1.60), (-0.365, s * 0.745, 2.02), (-0.360, s * 0.715, 2.16), (-0.358, s * 0.640, 2.235), (-0.357, s * 0.540, 2.255), (-0.357, 0.0, 2.258)],
              0.030, 'arceau', plan='arceau', bouts=False, **T)
        q = face((-0.385, s * 0.768, 1.172), (-1, 0, 0), (0, 0, 1))        # gousset plein au pied
        for k in (1, -1):
            C = np.array([(0.0, 0.0), (0.24, 0.0), (0.05, 0.50), (0.0, 0.56)]) * (k, 1)
            plaque(lambda p, k=k, q=q: q(np.asarray(p, float) * (k, 1, k)), C, 0.012, 'arceau', plan='gousset', c=0.004)
        for x in X_CAGE:
            P = [(x, s * 0.768, 1.15), (x, s * 0.755, 1.70), (x, s * 0.735, 2.06), (x, s * 0.715, 2.20), (x, s * Y_CAGE, 2.272), (x, s * 0.56, Z_CAGE), (x, 0.0, Z_CAGE)]
            tuyau(P, 0.026, 'arceau', plan='cage', bouts=False, **T)
        barre((-0.360, s * 0.690, 2.190), (X_CAGE[0], s * 0.700, 2.215), 0.022, 'arceau', 6, (1, 2))
        barre((X_CAGE[0], s * 0.700, 2.215), (X_CAGE[1], s * 0.700, 2.215), 0.022, 'arceau', 6, (1, 2))
        for z, y in ((1.40, 0.762), (1.68, 0.755)):
            barre((X_CAGE[0], s * y, z), (X_CAGE[1], s * y, z), 0.016, 'arceau', 6, (1, 2))
        barre((X_CAGE[1], s * 0.760, 1.42), (-1.92, s * 0.715, 2.21), 0.016, 'arceau', 6, (1, 2))
        for x in (*X_CAGE, -0.385):             # platines boulonnées sur le rebord
            pave(repere(), x - 0.060, x + 0.060, s * 0.765 - 0.034, s * 0.765 + 0.034, 1.168, 1.182, 'sombre', 'sombre', plan='platine')
    # Toit : tôle percée, vue des deux côtés.
    cx, r = TIREUR[0], 0.405
    x0, x1, y1 = X_CAGE[1] + 0.005, X_CAGE[0] - 0.005, 0.60
    a = np.unique(np.concatenate([np.linspace(-math.pi, math.pi, 25), [math.atan2(y, x - cx) for x in (x0, x1) for y in (-y1, y1)]]))
    c, s = np.cos(a), np.sin(a)
    k = np.minimum(np.where(c > 0, (x1 - cx) / np.maximum(c, 1e-6), (x0 - cx) / np.minimum(c, -1e-6)), y1 / np.maximum(np.abs(s), 1e-6))
    for z, d in ((2.322, 1), (2.302, -1)):
        P = np.stack([np.stack([cx + r * c, r * s, 0 * a + z], 1), np.stack([cx + k * c, k * s, 0 * a + z], 1)])
        nappe(P, P[..., :2], 'toit-perce', 'caisse' if d > 0 else 'dedans', (0, 0, d), (1, 1), densite=1.0 if d > 0 else 0.6)
    for a_, b_ in (((x0, -y1), (x1, -y1)), ((x1, -y1), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, -y1))):
        m = np.array(((a_[0] + b_[0]) / 2 - (x0 + x1) / 2, (a_[1] + b_[1]) / 2, 0.0))
        quad((*a_, 2.302), (*b_, 2.302), (*b_, 2.322), (*a_, 2.322), m, 'caisse', (0, 0))
    tourne((cx, 0, 2.300), (0, 0, 1), [(0, 0.375), (0, 0.430), (0.050, 0.430), (0.062, 0.418), (0.062, 0.388), (0.050, 0.375), (0, 0.375)], 'sombre', 28, 'couronne', (3, 4))


def armes():
    """12,7 au bord de la couronne, 7,62 devant le chef de bord. Rend les quatre pièces mobiles, dans l'ordre."""
    def loin(p, x0, x1, e, z0, z1):             # de loin, la boîte de culasse tient en un bloc
        C = [(p[0] + x, p[1] + y) for x, y in rectangle(x0, x1, -e, e)]
        loft([(p[2] + z0, C), (p[2] + z1, C)], 'arme', 'arme', loin=True, plan='culasse-loin')
    o = PIVOT
    poutre((-1.080, -0.30, 2.335), (-1.080, 0.30, 2.335), 0.13, 0.030, 'sombre', plan='embase-arme')
    tourne((o[0], 0, 2.340), (0, 0, 1), [(0, 0.0), (0, 0.070), (0.020, 0.070), (0.028, 0.048), (0.050, 0.045), (0.050, 0.0)], 'sombre', 12, 'pied-arme')
    with piece(1):
        tourne((o[0], 0, 2.385), (0, 0, 1), [(0, 0.0), (0, 0.058), (0.030, 0.058), (0.040, 0.034), (0.100, 0.030), (0.100, 0.0)], 'sombre', 12, 'pivot-arme')
        poutre((-1.23, 0, 2.495), (-0.92, 0, 2.495), 0.11, 0.022, 'sombre', plan='berceau')
        for s in (1, -1):
            plaque(face((ARME[0], s * 0.055, 2.50), (-s, 0, 0), (0, 0, 1)), [(-0.07, 0.0), (0.07, 0.0), (0.032, 0.125), (-0.032, 0.125)], 0.010, 'sombre', plan='joue-berceau', c=0.003)
    with piece(3):
        c = np.array((-0.97, 0.0, 2.575))
        mitrailleuse(repere(c), '12-7')
        loin(c, -0.40, 0.24, 0.042, -0.055, 0.062)
        barre(ARME + (0, -0.075, 0), ARME + (0, 0.075, 0), 0.016, 'galva', 6)
    o = PIVOT_CHEF
    tuyau([(0.735, o[1], 1.385), (0.735, o[1], 1.50), (0.760, o[1], 1.555), (0.830, o[1], 1.580), (o[0], o[1], 1.590)], 0.022, 'sombre', 6, (2, 2), plan='bras-chef', lisse=True)
    tourne((0.735, o[1], 1.385), (0, 0, 1), [(0, 0.0), (0, 0.055), (0.018, 0.055), (0.024, 0.030), (0.024, 0.0)], 'sombre', 10, 'pied-chef')
    tourne((o[0], o[1], 1.565), (0, 0, 1), [(0, 0.0), (0, 0.032), (0.045, 0.032), (0.045, 0.0)], 'sombre', 9, 'douille-chef')
    with piece(2):
        tourne((o[0], o[1], 1.605), (0, 0, 1), [(0, 0.0), (0, 0.028), (0.020, 0.028), (0.026, 0.018), (0.045, 0.018), (0.045, 0.0)], 'sombre', 9, 'pivot-chef', (2, 3))
        for s in (1, -1):
            barre((o[0], o[1], 1.635), (o[0], o[1] + s * 0.034, 1.685), 0.010, 'sombre', 5)
    with piece(4):
        c = ARME_CHEF + (0.05, 0.0, 0.012)
        mitrailleuse(repere(c), '7-62', boite=-1)
        loin(c, -0.27, 0.16, 0.028, -0.042, 0.046)
        barre(ARME_CHEF + (0, -0.045, 0), ARME_CHEF + (0, 0.045, 0), 0.010, 'galva', 5)
    return [(TOURELLE, 2, 0, PIVOT), (TOURELLE, 2, 0, PIVOT_CHEF), (CANON, 1, 1, ARME), (CANON, 1, 2, ARME_CHEF)]


def paquetage():
    """Sacs pendus à la cage, caisses de munitions, tube antichar, jerrycans, bâche roulée, antennes."""
    for s in (1, -1):
        for i, (x, l, sorte) in enumerate(((-1.42, 0.50, 'sac-kaki'), (-1.98, 0.54, 'sac-noir' if s > 0 else 'sac-kaki'))):
            sac((x, s * 0.885, 1.435), l, 0.23, 0.40, 2.0 * s, 3 + 2 * i + s, sorte, pas=(1, 2))
            for d in (-0.12, 0.12):             # sangles autour de la lisse
                tuyau([(x + d, s * 0.760, 1.70), (x + d, s * 0.90, 1.655), (x + d, s * 1.012, 1.56), (x + d, s * 1.012, 1.32), (x + d, s * 0.88, 1.222), (x + d, s * 0.765, 1.385)], 0.010, 'sangle', 4, plan='sangle')
        # Jerrycans dans leur casier, devant la roue arrière.
        n = len(NAPPES)
        for d in (-0.180, 0.180):
            jerrycan(0.0, d, 0.0)
        deplacer(n, np.array([[0.0, s, 0.0], [-s, 0.0, 0.0], [0.0, 0.0, 1.0]]), np.array((-0.725, s * 0.888, 0.640)))
        pave(repere(), -1.095, -0.355, s * 0.888 - 0.090, s * 0.888 + 0.090, 0.622, 0.640, 'sombre', 'sombre', 'sombre', plan='casier', pas=(1, 1))
        barre((-1.09, s * 0.980, 0.80), (-0.36, s * 0.980, 0.80), 0.010, 'sombre', 5, (1, 2))
        for x in (-1.09, -0.725, -0.36):
            tuyau([(x, s * 0.80, 0.80), (x, s * 0.980, 0.80), (x, s * 0.980, 0.63)], 0.010, 'sombre', 5, plan='tube-casier')
        # Marchepied tubulaire sous les seuils.
        tuyau([(0.92, s * 0.72, 0.46), (0.88, s * 0.86, 0.43), (0.82, s * 0.87, 0.43), (-0.96, s * 0.87, 0.43), (-1.02, s * 0.86, 0.43), (-1.06, s * 0.72, 0.46)], 0.028, 'sombre', 8, (2, 3), plan='marchepied', lisse=True)
        for x in (0.45, -0.35):
            barre((x, s * 0.72, 0.47), (x, s * 0.87, 0.43), 0.018, 'sombre', 5)
        # Bavettes derrière les roues.
        for x in (AV - 0.50, AR - 0.50):
            h = face((x, s * YR, 0.47), (0, -1, 0), (0.10, 0, 1))
            for k in (1, -1):
                plaque(lambda p, k=k, h=h: h(np.asarray(p, float) * (k, 1, k)), cadre(-0.14, 0.14, -0.26, 0.0, 0.02), 0.008, 'plastique', plan='bavette', c=0.002)
        antenne((-2.375, s * 0.700, 1.17), 2.1 if s > 0 else 1.7)
    p = repere((0, 0, TIREUR[2]))
    for x, y in ((-1.24, 0.36), (-1.24, 0.13), (-1.24, -0.12), (-1.24, -0.36)):
        pave(p, x - 0.085, x + 0.085, y - 0.095, y + 0.095, 0.0, 0.215, 'boite-mun', 'boite-mun', plan='caisse-mun', pas=(1, 1))
        anse((x, y - 0.05, TIREUR[2] + 0.215), (x, y + 0.05, TIREUR[2] + 0.215), 0.022, (0, 0, 1), 0.006, 'sombre')
    sac((-1.55, 0.625, 1.125), 0.66, 0.20, 0.22, 2, 11, 'sac-noir', pas=(2, 2))
    sac((-1.60, -0.625, 1.125), 0.74, 0.20, 0.22, 2, 13, 'sac-kaki', pas=(2, 2))
    # Bâche roulée au pied du hayon.
    tourne((-2.27, -0.50, TIREUR[2] + 0.095), (0, 1, 0), [(0, 0.02), (0.0, 0.080), (0.25, 0.092), (0.50, 0.086), (0.75, 0.093), (1.0, 0.080), (1.0, 0.02)], 'sac-kaki', 14, 'bache-roulee', (2, 3), lisse=True)
    for y in (-0.28, 0.0, 0.28):
        tourne((-2.27, y - 0.012, TIREUR[2] + 0.095), (0, 1, 0), [(0, 0.090), (0.004, 0.096), (0.020, 0.096), (0.024, 0.090)], 'sangle', 14, 'sangle-ronde')
    # Lance-roquettes jetable sanglé à la lisse haute, à gauche.
    o = np.array((-2.25, 0.815, 1.775))
    tourne(o, (1, 0, 0), [(0, 0.0), (0.0, 0.066), (0.06, 0.066), (0.075, 0.050), (0.88, 0.050), (0.895, 0.062), (0.97, 0.062), (0.97, 0.0)], 'tube-galix', 12, 'tube-antichar', (7, 3))
    for x in (0.22, 0.70):
        tourne(o + (x, 0, 0), (1, 0, 0), [(0, 0.050), (0.003, 0.055), (0.025, 0.055), (0.028, 0.050)], 'sangle', 12, 'sangle-tube')
    # Tapis de camouflage plié sur le capot, sous le cadre du pare-brise.
    sac((1.62, 0.0, 1.400), 0.90, 0.30, 0.13, 90, 17, 'filet', pas=(2, 2))
    for y in (-0.26, 0.26):
        tuyau([(1.46, y, 1.355), (1.50, y, 1.445), (1.62, y, 1.470), (1.74, y, 1.440), (1.78, y, 1.345)], 0.009, 'sangle', 4, plan='sangle')


def dessous():
    B = [(2.42, 0.74, 0.60), (2.34, 0.77, 0.55), (2.07, 0.77, 0.536), (1.03, 0.77, 0.480), (0.66, 0.77, 0.47)]
    for i in (0, 1, 3):
        (x1, y1, z1), (x0, y0, z0) = B[i], B[i + 1]
        quad((x0, -y0, z0), (x1, -y1, z1), (x1, y1, z1), (x0, y0, z0), (0, 0, -1), 'passage', densite=0.25)
    quad((-2.43, -0.77, 0.50), (-2.16, -0.77, 0.50), (-2.16, 0.77, 0.50), (-2.43, 0.77, 0.50), (0, 0, -1), 'passage', densite=0.25)
    for s in (1, -1):
        pave(repere(), -2.45, 2.46, s * 0.40 - 0.04, s * 0.40 + 0.04, 0.44, 0.56, 'passage', 'passage', 'passage', plan='longeron', pas=(1, 1))
    pave(repere(), 0.85, 2.10, -0.28, 0.28, 0.40, 0.62, 'passage', 'passage', 'passage', plan='carter', pas=(1, 1))
    pave(repere(), -1.05, -0.40, -0.34, 0.34, 0.36, 0.48, 'passage', 'passage', 'passage', plan='reservoir', pas=(1, 1))
    for x in (AV, AR):
        quad((x - 0.54, -0.56, 0.492), (x + 0.54, -0.56, 0.492), (x + 0.54, 0.56, 0.492), (x - 0.54, 0.56, 0.492), (0, 0, -1), 'passage', densite=0.25)
        for k in (1, -1):                       # dos du passage de roue, sous le bas de caisse
            u = x + k * 0.533
            quad((u, -0.77, 0.440), (u, 0.77, 0.440), (u - k * 0.012, 0.77, 0.62), (u - k * 0.012, -0.77, 0.62), (k, 0, 0), 'passage', densite=0.25)
        aile(x, R, 0.53, 0.798, 4, 176, l=0.130, e=0.040, sorte='plastique', n=14, plan='elargisseur')
        train(x, YR, R, L, RJ, n=36, rm=0.065, moyeu=0.045, creux=0.040)
    tuyau([(-1.0, -0.50, 0.44), (-1.12, -0.66, 0.42), (-1.13, -0.84, 0.41)], 0.028, 'essieu', 8, (1, 2), plan='echappement')


def peindre_siege(q, flou):
    """Toile des sièges : fils, coutures, usure, poussière."""
    t = Toile(len(q), np.array((72, 68, 56)) / 255, flou)
    y = np.abs(np.abs(q[:, 1]) - 0.485)
    t.eclat(0.08 * bruit(q * (6, 9, 9), 2951) + 0.05 * bruit(q * 60, 2952))
    m = np.abs(q[:, 1]) < 0.80
    t.trait(np.where(m, y - 0.115, 9.0), NOIR, 0.004, 0.55)
    t.eclat(np.where(m, 0.10 * np.exp(-((y - 0.105) / 0.006) ** 2), 0))
    k = np.clip(0.22 + 0.4 * bruit(q * 3.7, 2953) + 0.2 * bruit(q * 17, 2954), 0, 0.5)
    t.c += (BOUE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_tableau(q, flou):
    """Planche de bord : plastique noir poussiéreux, boîte à gants, interrupteurs, plaques."""
    x, y, z = q.T
    t = Toile(len(q), NOIR * 1.55, flou)
    t.eclat(0.10 * bruit(q * 5, 2961) + 0.05 * bruit(q * 40, 2962))
    face_ = x < 0.51
    t.trait(np.where(face_, boite(y, z, -0.70, -0.27, 1.155, 1.310, 0.02), 9.0), NOIR * 0.5, 0.004, 0.9)
    t.pose(np.where(face_, boite(y, z, -0.51, -0.46, 1.280, 1.296, 0.004), 9.0), METAL * 0.6)
    for i in range(6):
        b = 0.19 - 0.042 * i
        t.pose(np.where(face_, boite(y, z, b - 0.011, b + 0.011, 1.225, 1.250, 0.003), 9.0), (METAL * 0.55, NOIR * 0.5)[i % 2])
        t.pose(np.where(face_, np.hypot(y - b, z - 1.275) - 0.006, 9.0), ((0.75, 0.62, 0.20), (0.55, 0.12, 0.10), (0.30, 0.50, 0.25))[i % 3])
    t.pose(np.where(face_, boite(y, z, -0.66, -0.56, 1.330, 1.350, 0.003), 9.0), BLANC_FR * 0.75)
    k = np.clip((z - 1.36) / 0.03, 0, 1) * 0.35 + np.clip(0.10 + 0.3 * bruit(q * 4, 2963), 0, 0.3)
    t.c += (BOUE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_cadrans(q, flou):
    """Compte-tours et compteur, jauges, voyants."""
    u, v, _ = q.T
    t = Toile(len(q), NOIR * 0.75, flou)
    for c, r in ((-0.082, 0.056), (0.082, 0.056), (0.0, 0.024)):
        w = v - (0.022 if r > 0.03 else 0.050)
        d, a = np.hypot(u - c, w), np.arctan2(w, u - c)
        t.pose(d - r, NOIR * 1.1)
        t.trait(d - r, METAL * 0.75, 0.0035, 0.9)
        g = (np.abs((a / (math.pi / 8) + 0.5) % 1 - 0.5) < 0.10) & (d > r * 0.74) & (d < r * 0.93) & ((a > -0.8) | (a < -2.35))
        t.pose(np.where(g, -0.002, 0.01), BLANC_FR * 0.85)
        b = -0.6 if c > 0 else 2.2
        e = np.abs((u - c) * math.sin(b) - w * math.cos(b)) + np.where((u - c) * math.cos(b) + w * math.sin(b) < 0, 9.0, 0.0)
        t.pose(np.where(d < r * 0.80, e - 0.0025, 9.0), np.array((0.80, 0.30, 0.12)))
    for i, c in enumerate(((0.65, 0.15, 0.12), (0.70, 0.55, 0.15), (0.20, 0.45, 0.22))):
        t.pose(np.hypot(u - 0.018 * (i - 1), v + 0.030) - 0.0055, np.array(c))
    return t.c


def peindre_ecran(q, flou):
    """Écran de navigation : fond de carte, chemin, position."""
    u, v, _ = q.T
    p = np.stack([u, v, 0 * u], 1)
    t = Toile(len(q), np.array((58, 74, 58)) / 255, flou)
    t.eclat(0.35 * bruit(p * 22, 2971))
    t.pose(np.abs(np.sin(bruit(p * 13, 2972) * 14)) * 0.012 - 0.0022, np.array((98, 108, 78)) / 255, 0.6)
    t.pose(np.abs(v - 0.02 * np.sin(u * 40) - 0.2 * u) - 0.003, np.array((196, 168, 92)) / 255)
    t.pose(np.hypot(u - 0.012, v - 0.012) - 0.007, np.array((210, 70, 48)) / 255)
    return t.c


def peindre_radio(q, flou):
    """Poste radio : façade, afficheur, boutons, prises."""
    x, y, z = q.T
    t = Toile(len(q), VERT_CE * 0.62, flou)
    t.eclat(0.10 * bruit(q * 9, 2981) + 0.05 * bruit(q * 50, 2982))
    f = x < 0.363
    t.trait(np.where(f, boite(y, z, -0.145, 0.145, 1.010, 1.170, 0.01), 9.0), NOIR * 0.6, 0.004, 0.8)
    t.pose(np.where(f, boite(y, z, -0.030, 0.100, 1.105, 1.150, 0.004), 9.0), np.array((92, 118, 72)) / 255)
    for c, w, r in ((-0.095, 1.125, 0.020), (-0.095, 1.055, 0.016), (-0.040, 1.050, 0.013), (0.005, 1.050, 0.013), (0.055, 1.050, 0.015), (0.110, 1.050, 0.015)):
        d = np.where(f, np.hypot(y - c, z - w), 9.0)
        t.pose(d - r - 0.004, NOIR * 0.5, 0.8)
        t.pose(d - r, METAL * 0.45)
    return t.c


def peindre_glace_couchee(q, flou):
    """Glace rabattue, tournée vers le ciel : reflet, poussière, demi-lunes des balais."""
    u, v, _ = q.T
    p = np.stack([u, v, 0 * u], 1)
    t = Toile(len(q), np.array((54, 63, 67)) / 255, flou)
    k = np.clip(0.42 + 1.1 * v + 0.35 * u, 0, 1) * 0.55
    t.c += (np.array((130, 143, 149), np.float32) / 255 - t.c) * k[:, None].astype(np.float32)
    t.eclat(0.22 * np.clip(np.sin((u * 0.8 + v) * 13.0 + 0.6) - 0.55, 0, 1) * 2)
    d = np.hypot(u + 0.10, v - 0.17)
    net = 1 / (1 + np.exp((np.abs(d - 0.20) - 0.105) / 0.006))
    k = np.clip(0.38 + 0.25 * bruit(p * 7, 2991) + 0.12 * bruit(p * 40, 2992), 0, 0.7) * (1 - 0.8 * net)
    t.c += (BOUE.astype(np.float32) - t.c) * k[:, None].astype(np.float32)
    return t.c


def peindre_filet(q, flou):
    """Filet de camouflage plié : garnitures découpées, trous sombres."""
    p = q * (1, 1, 1)
    t = Toile(len(q), np.array((112, 100, 72)) / 255, flou)
    a = bruit(p * 16, 2995) + 0.5 * bruit(p * 34, 2996)
    t.pose(np.where(a > 0.22, -0.004, 0.01), np.array((84, 88, 56)) / 255)
    t.pose(np.where(a < -0.34, -0.004, 0.01), np.array((92, 72, 50)) / 255)
    t.pose(np.where(np.abs(a - 0.05) < 0.045, -0.003, 0.01), NOIR * 0.8, 0.75)
    t.eclat(0.14 * bruit(p * 6, 2997) + 0.10 * bruit(p * 70, 2998))
    return t.c


def vps():
    avant(); pare_chocs(); poste(); benne(); arceaux()
    mobiles = armes()
    paquetage(); dessous()
    P = communs(camo, 2910, R, L, RJ, '6093 0127', jante=SABLE * 0.80, boulons=5, rb=0.070, trous=8, rm=0.065)
    c = peindre_caisse(camo, 2911, details, boue=(0.35, 1.05))
    P.update({'caisse': c, 'toit': c, 'dedans': peindre_caisse(SABLE * 0.80, 2921, boue=(0.45, 1.6)), 'arceau': peindre_caisse(SABLE * 0.72, 2922, boue=(0.6, 1.9)),
              'sombre': peindre_sombre(NOIR * 1.45, 2923), 'ouie': gris(NOIR * 0.6, 2924), 'optique': peindre_optique(0.088), 'cable': gris(METAL * 0.5, 2925, 3.0),
              'antiderapant': gris(NOIR * 1.7, 2926, 3.0), 'siege': peindre_siege, 'tableau': peindre_tableau, 'cadrans': peindre_cadrans, 'ecran': peindre_ecran, 'radio': peindre_radio,
              'glace-couchee': peindre_glace_couchee, 'sac-kaki': peindre_toile(TOILE, 2927), 'sac-noir': peindre_toile(NOIR * 1.9, 2928), 'filet': peindre_filet,
              'sangle': gris(NOIR * 1.7, 2929, 2.0), 'jerrycan': peindre_jerrycan(2930), 'rouge': gris(np.array((142, 32, 26)) / 255, 2931, 2.0)})
    return P, mobiles

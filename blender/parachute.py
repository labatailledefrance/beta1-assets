# Parachute de personnel ouvert (E-01, D-05) : voile à la coupe carrée adoucie, suspentes, élévateurs. Importé par
# objets.py. Ne se lance pas seul.
#
# Origine aux pieds du parachutiste, la voile au-dessus : les suspentes se rejoignent aux épaules. Formes relevées sur des
# photographies (approchées, à vérifier).
from defenses import hasard
from formes import *

VOILE = np.array((116, 122, 92)) / 255
FUSEAUX = 28
RAYON, BAS, HAUT = 4.05, 7.35, 2.75
EPAULES = 1.52

PHI = np.linspace(math.radians(3.5), math.radians(103), 11)
MERIDIEN = np.stack([RAYON * np.sin(PHI) ** 0.94, HAUT * (np.cos(PHI) - math.cos(PHI[-1])) / (1 - math.cos(PHI[-1]))], 1)
ABSCISSE = cumul(np.linalg.norm(np.diff(MERIDIEN, axis=0), axis=1))


def carre(a):
    """Rayon relatif de la voile dans la direction `a` : un carré aux angles très ronds."""
    return (np.abs(np.cos(a)) ** 2.7 + np.abs(np.sin(a)) ** 2.7) ** (-1 / 2.7) * 0.94


def peindre_fuseau(q, flou):
    """Toile d'un fuseau : q = (écart au milieu en part de sa largeur, longueur depuis la cheminée, fuseau)."""
    a, s, k = q.T
    l = 2 * math.pi / FUSEAUX * np.interp(s, ABSCISSE, MERIDIEN[:, 0])
    t = Toile(len(q), VOILE, flou)
    p = np.stack([a * l + 5.3 * k, s, 0 * a], 1)
    i = np.floor(s / 0.78)
    t.eclat((hasard(i + 9 * k, 7.0) - 0.5) * 0.10 + 0.05 * bruit(p * (2.0, 0.8, 1), 9951) + 0.03 * bruit(p * (14.0, 3.0, 1), 9952))
    t.trait((s / 0.78 - np.round(s / 0.78)) * 0.78 + a * l * 0.6, VOILE * 0.6, l=0.008, force=0.5)      # panneaux coupés en biais
    d = (0.5 - np.abs(a)) * l
    t.pose(d - 0.016, VOILE * 0.62)
    t.eclat(-0.14 * np.exp(-np.clip(d, 0, None) / 0.07))
    t.pose(np.minimum(np.abs(s - 0.05) - 0.05, np.abs(s - ABSCISSE[-1] + 0.04) - 0.04), VOILE * 0.66)
    return t.c


def parachute():
    U = np.linspace(-0.5, 0.5, 5)
    ancres = [np.array((x, y, EPAULES + 0.62)) for x in (-0.09, 0.09) for y in (-0.24, 0.24)]
    for k in range(FUSEAUX):
        P, Q = np.zeros((len(PHI), 5, 3)), np.zeros((len(PHI), 5, 3))
        h = hasard(np.array([k, k + 0.5]), 8.0) - 0.5
        for i, (r, z) in enumerate(MERIDIEN):
            a = 2 * math.pi * (k + 0.5 + U) / FUSEAUX
            g = np.cos(U * math.pi)
            f = r / RAYON
            c = 1 + (carre(a) - 1) * f ** 2
            b = 0.17 * f * g * (1 + 0.4 * h[0])
            n = np.array([math.sin(PHI[i]), math.cos(PHI[i])])
            jupe = (0.16 + 0.07 * h[1]) * g if i == len(PHI) - 1 else 0
            P[i] = np.stack([(r * c + b * n[0]) * np.cos(a), (r * c + b * n[0]) * np.sin(a), BAS + z + b * n[1] + jupe], 1)
            Q[i] = np.stack([U, 0 * U + ABSCISSE[i], 0 * U + k % 4], 1)
        l = 2 * math.pi / FUSEAUX * MERIDIEN[:, 0]
        uv = np.stack([U[None] * l[:, None] * 1.1, Q[..., 1]], 2)
        nappe(P, uv, f'fuseau-{k % 4}', 'fuseau', np.repeat([(0, 0, BAS - 1.5)], len(PHI), 0), (5, 4), q=Q)
        nappe(P - (0, 0, 0.012), uv, f'dessous-{k % 4}', 'fuseau', np.repeat([(0, 0, BAS - 1.5)], len(PHI), 0), (5, 4), q=Q, densite=0.5)
        inverser(1)
        # Suspente, du bas du galon à l'élévateur le plus proche.
        a = 2 * math.pi * k / FUSEAUX
        r, z = MERIDIEN[-1]
        p = np.array((r * carre(a) * math.cos(a), r * carre(a) * math.sin(a), BAS + z))
        o = min(ancres, key=lambda v: (np.sign(v[0]) != np.sign(p[0] + 1e-6)) + (np.sign(v[1]) != np.sign(p[1] + 1e-6)))
        tuyau([p, o], 0.006, 'suspente', bouts=False)
        if k % 4 == 0:
            tuyau([p, o], 0.012, 'suspente', bouts=False, plan='suspente-loin', loin=True)
    r, z = MERIDIEN[0]
    for k in range(FUSEAUX // 2):                       # suspentes croisées sur la cheminée
        a = 2 * math.pi * k / FUSEAUX
        d = np.array([r * math.cos(a), r * math.sin(a), 0])
        tuyau([d + (0, 0, BAS + z), -d + (0, 0, BAS + z)], 0.005, 'suspente', bouts=False)
    # Élévateurs : quatre sangles, des maillons aux épaules ; poignées de traction.
    for o in ancres:
        e = np.array((o[0] * 0.5, o[1] * 0.80, EPAULES))
        for sens in (-1, 1):
            quad(e - (0.022, 0, 0), e + (0.022, 0, 0), o + (0.022, 0, 0), o - (0.022, 0, 0), (0, sens, 0), 'sangle', plan='elevateur', pas=(1, 1))
        barre(o - (0.028, 0, 0), o + (0.028, 0, 0), 0.007, 'maillon', 5)
        tuyau([e + (o - e) * 0.62, e + (o - e) * 0.66 + (0.0, np.sign(o[1]) * 0.05, -0.03), e + (o - e) * 0.52 + (0.0, np.sign(o[1]) * 0.05, -0.02), e + (o - e) * 0.50], 0.008, 'maillon', 5, plan='poignee-elevateur')
    return {'fuseau': peindre_fuseau, 'suspente': gris(np.array((158, 160, 134)) / 255, 9961, 1.6), 'sangle': gris(np.array((88, 92, 66)) / 255, 9962, 2.0), 'maillon': gris(METAL * 0.7, 9963)}

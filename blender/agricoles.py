# Tracteur agricole, benne et leurs épaves (E-01) : importé par civils.py. Sans marque : gabarits d'un tracteur de
# 150 chevaux et d'une benne à deux essieux. Roues à crampons en relief. Repère : mètres, +X avant, +Y gauche, +Z haut,
# au sol, au milieu de la longueur.
from engins import *

VERT_AGRI = np.array((104, 146, 44)) / 255
ROUGE_AGRI = np.array((158, 40, 32)) / 255
GRIS_AGRI = np.array((74, 77, 78)) / 255
ORGE = np.array((150, 104, 48)) / 255


def roue_agraire(x, y, r, l, rj, cote, barrettes, sorte='jante'):
    """Roue à barrettes en chevron ; `y` : milieu ; `sorte` : celle de son voile."""
    debut = len(NAPPES)
    o, d = np.array((x, y, r)), (0, cote, 0)
    h, g = l / 2, r - rj
    e = 0.052 * r / 0.9                                 # hauteur des barrettes
    R = r - e
    pneu = [(-h * 0.72, rj), (-h * 0.92, rj + 0.25 * g), (-h, rj + 0.55 * g), (-h * 0.94, R * 0.975), (-h * 0.5, R), (h * 0.5, R), (h * 0.94, R * 0.975), (h, rj + 0.55 * g), (h * 0.92, rj + 0.25 * g), (h * 0.72, rj)]
    tourne(o, d, pneu, 'pneu-agraire', 36, f'pneu-agraire-{r:.2f}', (2, 4), peint=True, lisse=True)
    for k in range(barrettes):
        for s in (1, -1):
            a0 = 2 * math.pi * (k + (0.5 if s > 0 else 0.0)) / barrettes
            P = []
            for v, da, w in ((0.04, 0.0, 0.030), (0.45, 0.13, 0.028), (0.90, 0.25, 0.036), (1.0, 0.27, 0.036)):
                bas = R * (0.995 if v < 0.95 else 0.935)
                a = a0 + da * 0.9 / r
                P.append([(b + c * w * r / 0.9 / r, s * h * v, q) for b, c, q in ((a, -1.25, bas), (a, -0.8, r if v < 0.95 else r * 0.965), (a, 0.8, r if v < 0.95 else r * 0.965), (a, 1.25, bas))])
            A = np.array([[(x + q * math.cos(a), y + b, r + q * math.sin(a)) for a, b, q in rang] for rang in P])
            q = np.array([[(b, q, a) for a, b, q in rang] for rang in P])
            am = a0 + 0.12
            c = np.array([(x + q_ * math.cos(am), y + s * h * v, r + q_ * math.sin(am)) for v, q_ in ((0.04, R * 0.93), (0.45, R * 0.93), (0.9, R * 0.93), (1.0, R * 0.90))])
            U = np.array([[(j * 0.05, v * h) for j in range(4)] for v in (0.04, 0.45, 0.90, 1.0)])
            nappe(A, U, f'barrette-{r:.2f}', 'pneu-agraire', c, (0, 0), q=q, densite=0.7)
            for i, k_ in ((0, -1), (-1, 1)):
                nappe(np.stack([A[i][:2], A[i][:1:-1]]), [[(0, 0), (0.05, 0)], [(0, 0.05), (0.05, 0.05)]], f'bout-barrette-{r:.2f}', 'pneu-agraire', (0, s * k_, 0), (0, 0), q=np.stack([q[i][:2], q[i][:1:-1]]), densite=0.4)
    b = h * 0.72
    voile = [(b, rj + 0.002), (b + 0.014, rj - 0.014), (b - 0.01, rj - 0.035), (b - 0.12, rj - 0.06), (b - 0.17, rj * 0.72), (b - 0.12, rj * 0.50), (b - 0.12, rj * 0.40), (b - 0.05, rj * 0.36), (b - 0.02, rj * 0.24), (b - 0.02, 0.0)]
    tourne(o, d, voile, sorte, 28, f'jante-agraire-{r:.2f}', (2, 4), peint=True, vers=1)
    tourne(o, d, [(-b, rj), (-b + 0.10, rj - 0.02), (-b + 0.12, rj * 0.5), (-b + 0.12, 0.0)], 'passage', 16, f'dos-agraire-{r:.2f}', (0, 0), vers=-1)
    for k in range(8):                                  # pattes du voile
        a = 2 * math.pi * k / 8
        p = o + np.array((math.cos(a), 0, math.sin(a))) * rj * 0.86 + np.array((0, cote * (b - 0.095), 0))
        pave(lambda v, a=a, p=p: np.asarray(v, float) @ np.array([[math.cos(a), 0, math.sin(a)], [0, cote, 0], [-math.sin(a), 0, math.cos(a)]]) + p, -0.045, 0.045, -0.02, 0.035, -0.055, 0.055, 'jante-unie', plan='patte-jante')
    rattacher(debut, Roue(o, r, h, cote))


def peindre_pneu_agraire(r, rj, etat, graine):
    """Gomme mate, terre entre les barrettes et sur le flanc, inscriptions moulées. q = (travers, rayon, angle)."""
    def f(q, flou):
        h, R, a = q.T
        t = Toile(len(q), PNEU * (0.95 if etat == 'neuve' else 1.1), flou)
        p = np.stack([np.cos(a) * R, np.sin(a) * R, h], 1)
        flanc = R < r * 0.90
        for k in (0.10, 0.62):
            t.trait(np.where(flanc, R - rj - k * (r - rj), 9.0), PNEU * 0.55, 0.006, 0.8)
        m = (bruit(np.stack([a * 40, 0 * a, 0 * a], 1), graine) > 0) & (np.sin(a * 2) > 0.45)
        t.pose(np.where(flanc & m, np.abs(R - rj - 0.40 * (r - rj)) - 0.028, 9.0), PNEU * 1.6, 0.4)
        creux = np.clip((r - R) / (0.05 * r), 0, 1)
        k = np.clip((0.35 + 0.5 * bruit(p * 5, graine + 1) + 0.3 * bruit(p * 19, graine + 2)) * np.where(flanc, 0.6, 0.35 + 0.65 * creux), 0, 0.75)
        t.c += (BOUE.astype(np.float32) * 0.78 - t.c) * k[:, None].astype(np.float32)
        return t.c
    return f


# ---------------------------------------------------------------------------
# Tracteur : essieu avant en x = 1,42, arrière en x = -1,40.


AV, AR = 1.42, -1.40
RAV, RAR = 0.68, 0.92


def tracteur(etat):
    for c in (1, -1):
        roue_agraire(AV, c * 0.93, RAV, 0.42, 0.37, c, 17)
        roue_agraire(AR, c * 0.96, RAR, 0.54, 0.49, c, 20)
    # Transmission, pont arrière, moteur, essieu avant et ses vérins de direction.
    corps_ = [(-1.95, 0.24, 0.60, 1.02), (-1.70, 0.30, 0.52, 1.16), (-1.10, 0.30, 0.52, 1.16), (-0.70, 0.22, 0.56, 1.04), (0.20, 0.20, 0.54, 1.02), (0.60, 0.22, 0.60, 1.10), (1.80, 0.20, 0.66, 1.08)]
    A = np.array([anneau(x, 0, w, w, a, b, 3.4, 16) for x, w, a, b in corps_])
    bout = lambda a: a * 0 + a[:-1].mean(0)
    peau(np.concatenate([[bout(A[0])], A, [bout(A[-1])]]), 'transmission', 'gris', (1, 2))
    tourne((AR, -0.74, RAR), (0, 1, 0), [(0, 0.0), (0, 0.17), (0.34, 0.19), (0.48, 0.27), (1.0, 0.27), (1.14, 0.19), (1.48, 0.17), (1.48, 0.0)], 'gris', 16, 'pont-arriere', (1, 3))
    poutre((AV, -0.70, RAV), (AV, 0.70, RAV), 0.20, 0.17, 'gris', plan='essieu-avant')
    tourne((AV - 0.17, 0, RAV), (1, 0, 0), [(0, 0.0), (0.03, 0.12), (0.10, 0.17), (0.24, 0.17), (0.31, 0.12), (0.34, 0.0)], 'gris', 14, 'diff-avant')
    for s in (1, -1):
        verin((AV - 0.17, s * 0.10, RAV + 0.02), (AV - 0.17, s * 0.60, RAV + 0.02), 0.034, 0.55, 'gris')
        poutre((AV - 0.24, s * 0.62, RAV), (AV + 0.10, s * 0.68, RAV), 0.09, 0.20, 'gris', plan='fusee')
    # Capot plongeant, calandre, phares, masses.
    cap = lisser_agri([(-0.02, 0.40, 1.00, 1.76), (0.30, 0.41, 1.00, 1.755), (0.90, 0.41, 0.98, 1.70), (1.50, 0.40, 0.94, 1.60), (1.86, 0.37, 0.92, 1.48), (2.02, 0.33, 0.93, 1.36)], 12)
    A = np.array([anneau(x, 0, w, w, a, b, 4.5, 24) for x, w, a, b in cap])
    peau(np.concatenate([[bout(A[0])], A, [bout(A[-1])]]), 'capot-tracteur', 'capot', (1, 2))
    f = face((2.03, 0, 1.15), (0, 1, 0), (0, 0, 1))
    plaque(f, [(-0.25, -0.20), (0.25, -0.20), (0.27, 0.06), (0.20, 0.17), (-0.20, 0.17), (-0.27, 0.06)], 0.03, 'noir', 'grille', plan='calandre', pas=(2, 1), creux=(0.03, 0.012))
    for s in (1, -1):
        plaque(face((1.985, s * 0.285, 1.27), (0.42 * -s, 1, 0), (-0.32, 0, 1)), [(-0.085, -0.055), (0.085, -0.035), (0.075, 0.055), (-0.065, 0.045)], 0.040, 'noir', 'feu-blanc' if etat == 'neuve' else 'noir', plan='phare-tracteur', local=0, creux=(0.012, 0.006))
        for x0 in (0.42, 1.10):                         # ouïes latérales
            persiennes(face((x0, s * 0.414, 1.30), (-s, 0, 0), (0, 0, 1)), -0.24, 0.24, -0.13, 0.13, 6, 'capot', 'grille', e=0.018, plan='ouie-tracteur')
    caisson(1.86, 2.10, -0.34, 0.34, 0.62, 0.92, 'noir', plan='support-masses')
    for k in range(10):
        y = -0.36 + 0.08 * k
        tole([(2.08, 0.58), (2.34, 0.60), (2.40, 0.66), (2.40, 0.94), (2.34, 1.00), (2.16, 1.00), (2.08, 0.94)], y - 0.034, y + 0.034, 'gris', 'masse')
    barre((2.28, -0.42, 0.80), (2.28, 0.42, 0.80), 0.02, 'acier', 6)
    # Cabine : quatre montants, grandes glaces, toit clair, ailes larges sur les roues arrière.
    cabine_vitree(-1.66, -0.04, -0.80, 0.80, 1.12, 1.62, 2.76, etat, 0.10, 'toit-agri', 'capot', 0, 0.045, 0.05)
    for s in (1, -1):
        garde_boue(AR, RAR, RAR + 0.10, 28, 150, s, 0.66, 1.24, 'capot', 0.03, 0.05)
        caisson(-1.92, -0.80, *sorted((s * 0.62, s * 0.86)), 1.30, 1.72, 'capot', plan='epaule-aile')
        garde_boue(AV, RAV, RAV + 0.085, 48, 158, s, 0.72, 1.13, 'noir', 0.018, 0.03)
        poutre((AV - 0.15, s * 0.70, RAV + 0.05), (AV - 0.15, s * 0.90, RAV + 0.76), 0.05, 0.03, 'noir', plan='support-aile')
        for z in (0.46, 0.76, 1.06):                    # marches
            caisson(-0.50, -0.10, *sorted((s * 0.60, s * 0.94)), z - 0.02, z + 0.02, 'noir', 'caillebotis', 'noir', plan='marche-engin')
        for x in (-0.52, -0.08):
            barre((x, s * 0.92, 0.44), (x, s * 0.82, 1.16), 0.018, 'noir', 6)
        for u, c_ in ((1.10, 'feu-rouge'), (0.96, 'feu-orange')):
            plaque(face((-2.10, s * u, 1.68), (0, -1, 0), (0, 0, 1)), cadre(-0.06, 0.06, -0.05, 0.05, 0.01), 0.03, 'noir', c_ if etat == 'neuve' else 'noir', plan='feu-ar-' + c_, local=0, c=0.003)
        poutre((-1.95, s * 1.02, 1.68), (-2.10, s * 1.02, 1.68), 0.24, 0.10, 'noir', plan='support-feu')
        if etat != 'brulee':
            retroviseur((-0.12, s * 0.80, 2.42), s, 0.36, 0.20, ((0.16, 0.30, 0.06), (0.0, 0.06, -0.20)))
        # Réservoir à gauche, batteries à droite, tous deux arrondis.
    carene([(0.52, (-0.78, 0.26, 0.26, 0.66)), (1.06, (-0.78, 0.26, 0.26, 0.66))], 0.10, 0.06, 'noir', 'reservoir-tracteur', 4, (1, 3))
    carene([(0.56, (-0.02, 0.44, -0.64, -0.26)), (1.02, (-0.02, 0.44, -0.64, -0.26))], 0.05, 0.04, 'noir', 'batteries-tracteur', 3, (1, 3))
    echappement(0.02, -0.56, 1.62, 2.86, 0.050, 0.62)
    tourne((0.02, -0.56, 1.10), (0, 0, 1), [(0, 0.05), (0.54, 0.05)], 'noir', 10, 'pied-pot')
    # Relevage trois points, prise de force, chape.
    for s in (1, -1):
        poutre((-1.85, s * 0.34, 0.62), (-2.50, s * 0.42, 0.52), 0.05, 0.11, 'noir', plan='bras-relevage')
        tourne((-2.52, s * 0.42 - 0.03, 0.52), (0, 1, 0), [(0, 0.025), (0, 0.055), (0.06, 0.055), (0.06, 0.025), (0, 0.025)], 'acier', 12, 'rotule')
        barre((-1.72, s * 0.30, 1.22), (-2.20, s * 0.38, 0.60), 0.024, 'acier', 8)
        poutre((-1.55, s * 0.24, 1.18), (-1.90, s * 0.32, 1.30), 0.06, 0.09, 'noir', plan='bras-levee')
    barre((-1.92, 0, 1.00), (-2.34, 0, 0.98), 0.030, 'noir', 8)
    tourne((-1.92, 0, 0.72), (-1, 0, 0), [(0, 0.0), (0, 0.10), (0.03, 0.10), (0.03, 0.03), (0.16, 0.03), (0.16, 0.0)], 'acier', 12, 'prise-force')
    caisson(-2.28, -1.80, -0.12, 0.12, 0.42, 0.56, 'noir', plan='chape-tracteur')
    if etat == 'neuve':
        plaque_auto((-2.06, 0.0, 1.62), -1)
        poutre((-1.70, 0.0, 1.62), (-2.05, 0.0, 1.62), 0.42, 0.10, 'noir', plan='support-plaque')


def lisser_agri(C, n):
    C = np.array(C, float)
    x = np.linspace(C[0, 0], C[-1, 0], n)
    return np.stack([x, *[pchip(C[:, 0], C[:, k], x) for k in (1, 2, 3)]], 1)


# ---------------------------------------------------------------------------
# Benne à deux essieux, timon posé sur sa béquille.


def remorque(etat):
    r, l, rj = 0.50, 0.40, 0.29
    for x in (-0.55, -1.95):
        for c in (1, -1):
            roue(x, c * 0.98, r, l, rj, c, n=32, creux=0.10, moyeu=0.06, plan='roue', rm=0.10)
        poutre((x, -0.86, r), (x, 0.86, r), 0.11, 0.11, 'chassis-benne', plan='essieu-benne')
    for s in (1, -1):
        poutre((-2.92, s * 0.42, 0.90), (2.05, s * 0.42, 0.90), 0.10, 0.20, 'chassis-benne', pas=(1, 1), plan='longeron-benne')
        tuyau([(-1.25 + u, s * 0.55, 0.62 + 0.17 * (1 - (abs(u) / 0.70) ** 2)) for u in (-0.70, -0.35, 0, 0.35, 0.70)], 0.05, 'chassis-benne', 6, plan='lames')
        poutre((2.0, s * 0.42, 0.88), (3.02, s * 0.06, 0.66), 0.09, 0.16, 'chassis-benne', plan='timon')
        poutre((-1.25, s * 0.42, 0.82), (-1.25, s * 0.60, 0.70), 0.16, 0.14, 'chassis-benne', plan='chape-benne')
    for x in (-2.86, -1.25, 0.3, 1.9):
        poutre((x, -0.42, 0.90), (x, 0.42, 0.90), 0.10, 0.14, 'chassis-benne', plan='traverse-benne')
    poutre((2.95, 0, 0.66), (3.22, 0, 0.64), 0.12, 0.12, 'chassis-benne', plan='tete-timon')
    a = np.linspace(0, 2 * math.pi, 15)
    tuyau([(3.30 + 0.065 * math.cos(t), 0.065 * math.sin(t), 0.64) for t in a], 0.022, 'acier', 7, plan='anneau-timon')
    barre((2.55, 0.26, 0.98), (2.55, 0.26, 0.10), 0.045, 'chassis-benne', 10)
    tourne((2.55, 0.26, 0.0), (0, 0, 1), [(0, 0.0), (0, 0.12), (0.02, 0.12), (0.05, 0.05), (0.12, 0.05)], 'acier', 14, 'patin-bequille')
    barre((2.55, 0.26, 0.92), (2.55, 0.42, 0.92), 0.012, 'acier', 6); barre((2.55, 0.42, 0.92), (2.55, 0.42, 1.08), 0.012, 'acier', 6)
    verin((0.95, 0, 0.72), (0.95, 0, 1.12), 0.12, 0.75, 'chassis-benne')
    # Caisse évasée, montants, ridelles, porte arrière.
    x0, x1, zb, zh, l0, l1 = -3.02, 2.02, 1.08, 2.32, 1.10, 1.20
    dedans = 0.05
    for s in (1, -1):
        for k, (e, sorte) in enumerate(((0.0, 'benne'), (-dedans, 'benne-dedans'))):
            P = np.array([[(x, s * (a + e), z) for x in np.linspace(x0, x1, 8)] for a, z in ((l0, zb), (l1, zh))])
            nappe(P, P[..., ::2] - (x0, zb), f'flanc-benne-{k}', sorte, (0, s * (1 if k == 0 else -1), 0), (2, 1))
        P = np.array([[(x, s * (l1 + b), zh) for x in (x0, x1)] for b in (-dedans, 0.0)])
        nappe(P, [[(x, y) for x in (0, x1 - x0)] for y in (0, dedans)], 'chant-benne', 'benne', (0, 0, 1), (0, 0))
        for x in np.linspace(x0 + 0.05, x1 - 0.05, 8):
            poutre((x, s * (l0 + 0.035), zb), (x, s * (l1 + 0.035), zh), 0.075, 0.07, 'benne', (1, 0, 0), (1, 1), plan='montant-benne')
        for z, y in ((zb + 0.02, l0), (zb + 0.62, (l0 + l1) / 2), (zh - 0.03, l1)):
            poutre((x0, s * (y + 0.028), z), (x1, s * (y + 0.028), z), 0.055, 0.085, 'benne', pas=(1, 1), plan='lisse-benne')
        for x in (-0.55, -1.95):
            garde_boue(x, r, r + 0.085, 30, 150, s, 0.78, 1.18, 'chassis-benne', 0.01, 0.03)
    for x, sens in ((x1, 1), (x0, -1)):
        for k, (e, sorte) in enumerate(((0.0, 'benne'), (-dedans, 'benne-dedans'))):
            P = np.array([[(x + sens * e, y * a, z) for y in (-1, 0, 1)] for a, z in ((l0, zb), (l1, zh - (0.0 if sens > 0 else 0.03)))])
            nappe(P, P[..., 1:] - (0, zb), f'bout-benne-{sens}-{k}', sorte, (sens * (1 if k == 0 else -1), 0, 0), (1, 1))
        for y in (-0.72, 0.0, 0.72):
            poutre((x + sens * 0.03, y, zb), (x + sens * 0.03, y * 1.06, zh - 0.02), 0.07, 0.06, 'benne', (0, 1, 0), (1, 1), plan='montant-bout')
        for z, y in ((zb + 0.03, l0), (zh - 0.04, l1)):
            poutre((x + sens * 0.03, -y, z), (x + sens * 0.03, y, z), 0.06, 0.09, 'benne', plan=f'lisse-bout-{y:.2f}')
    caisson(x0, x1, -l0, l0, zb - 0.09, zb + 0.02, 'chassis-benne', 'plancher-benne', 'chassis-benne', plan='fond-benne', pas=(2, 1))
    # Trappe à grain et son levier, tuyaux, feux, triangles.
    f = face((x0 - 0.035, 0, zb + 0.36), (0, -1, 0), (0, 0, 1))
    plaque(lambda p: f(np.asarray(p, float) + (0.36, 0, 0)), cadre(-0.18, 0.18, -0.17, 0.17), 0.03, 'chassis-benne', plan='trappe-grain')
    poutre(f((0.36, 0.10, 0.04)), f((0.36, 0.56, 0.05)), 0.04, 0.02, 'acier', plan='levier-trappe')
    if etat == 'neuve':
        tas_de_grain(x0 + dedans, x1 - dedans, l1 - dedans - 0.02, 1.98, 2.42)
    poutre((x0 + 0.08, -1.08, 0.86), (x0 + 0.08, 1.08, 0.86), 0.05, 0.16, 'chassis-benne', plan='barre-feux')
    k = face((x0 + 0.05, 0, 0.86), (0, -1, 0), (0, 0, 1))
    for s in (1, -1):
        for u, c_ in ((0.98, 'feu-rouge'), (0.84, 'feu-orange')):
            plaque(lambda p, u=u, s=s: k(np.asarray(p, float) + (s * u, 0, 0)), cadre(-0.06, 0.06, -0.05, 0.05, 0.01), 0.03, 'noir', c_ if etat == 'neuve' else 'noir', plan='feu-ar-' + c_, local=0, c=0.003)
        plaque(lambda p, s=s: k(np.asarray(p, float) + (s * 0.62, 0, 0)), [(-0.08, -0.06), (0.08, -0.06), (0.0, 0.08)], 0.012, 'noir', 'feu-rouge' if etat == 'neuve' else 'noir', plan='triangle', local=0, c=0.003)
    tuyau([(1.9, -0.10, 1.00), (2.4, -0.05, 0.98), (2.8, 0.05, 1.02), (3.05, 0.06, 0.86), (3.10, 0.05, 0.74)], 0.016, 'noir', 6, plan='flexible-benne')


def tas_de_grain(x0, x1, l, zb, zh):
    """Chargement d'orge, en dôme, dont le bord touche les flancs."""
    X, Y = np.linspace(x0, x1, 13), np.linspace(-l, l, 9)
    A = np.array([[(x, y, zb + (zh - zb) * (1 - ((2 * x - x0 - x1) / (x1 - x0)) ** 4) * (1 - (y / l) ** 2) + 0.035 * float(bruit(np.array([[x * 1.3, y * 1.3, 0]]), 8601)[0])) for y in Y] for x in X])
    nappe(A, np.stack(np.broadcast_arrays(X[:, None] - x0, Y[None] + l), 2), 'grain', 'grain', (0, 0, 1), (2, 2), lisse=True)


def peindre_grain(q, flou):
    t = Toile(len(q), ORGE, flou)
    t.eclat(0.10 * bruit(q * 5, 8602) + 0.13 * bruit(q * 60, 8603) + 0.12 * bruit(q * 170, 8604) * np.clip(1 - flou / 0.006, 0, 1))
    return t.c


def dessin_capot_tracteur(t, q):
    """Capot : bande sombre du bas, filet clair, joint avec la cabine."""
    x, y, z = q.T
    ou = np.abs(y) > 0.30
    t.trait(np.where(ou, z - 1.535 + 0.06 * x, 9.0), NOIR, 0.007, 0.6)
    t.pose(np.where(ou & (x > -0.02), np.abs(z - 1.10 + 0.02 * x) - 0.028, 9.0), BLANC_FR, 0.9)


def dessin_benne(t, q):
    x, y, z = q.T
    _, l = texte('18 T', 0.20, ppm=300, flou=t.flou / 2)
    for s in (1, -1):
        ecrire(t, '18 T', 0.20, -s * x, z, -s * 1.617 - l / 2, 1.24, BLANC_FR, y * s > 0.9, flou=t.flou / 2, points=90)


def peintres_agricoles(etat, graine, r, rj):
    v = lambda c, k, d=None, b=0.9: vieux(np.asarray(c, float), etat, graine + k, d, b)
    P = peintres_engin(VERT_AGRI, etat, graine, (r, rj, 0.5, 0.1), None, None)
    P.update({
        'capot': v(VERT_AGRI, 1, dessin_capot_tracteur), 'toit-agri': v(np.array((0.80, 0.80, 0.77)), 2), 'gris': v(GRIS_AGRI, 3), 'jante-unie': v(ROUGE_AGRI, 4),
        'jante': (peindre_jante(ROUGE_AGRI, rj, graine + 5, 8, rj * 0.62, rm=rj * 0.36) if etat == 'neuve' else rouillee(peindre_jante(ROUGE_AGRI * 0.7, rj, graine + 5, 8, rj * 0.62, rm=rj * 0.36), graine + 6)),
        'pneu-agraire': peindre_pneu_agraire(0.8, 0.43, etat, graine + 7), 'pneu': peindre_pneu(r, rj, graine + 8), 'immat': peindre_immat('DW-538-LC', etat, graine + 13), 'grille': peindre_grille,
        'chassis-benne': v(np.array((54, 58, 62)) / 255, 9), 'benne': v(ROUGE_AGRI * 1.05, 10, dessin_benne), 'benne-dedans': v(ROUGE_AGRI * 0.62, 11), 'plancher-benne': gris(np.array((104, 92, 78)) / 255, graine + 12, 3.0), 'grain': peindre_grain,
    })
    return P


MACHINES_AGRICOLES = {'tracteur-agricole': (tracteur, 'abandonnee', 0.68, 0.37), 'remorque-agricole': (remorque, 'abandonnee', 0.50, 0.29)}


def neuf_agricole(nom):
    def f():
        construire, _, r, rj = MACHINES_AGRICOLES[nom]
        construire('neuve')
        return peintres_agricoles('neuve', 8500 + 31 * len(nom), r, rj)
    return f


def epave_agricole(nom):
    """La machine laissée là : rouillée, affaissée d'un côté."""
    def f():
        construire, etat, r, rj = MACHINES_AGRICOLES[nom]
        construire(etat)
        a = math.radians(-2.6 if nom[0] == 't' else 3.2)
        c, s = math.cos(a), math.sin(a)
        deplacer(0, np.array([[1, 0, 0], [0, c, s], [0, -s, c]]), np.array((0, 0, -0.05)))
        return peintres_agricoles(etat, 8600 + 31 * len(nom), r, rj)
    return f

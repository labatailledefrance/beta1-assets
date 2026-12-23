# SOUVIM, ouverture d'itinéraires minés (E-01) : engin étroit sur huit roues hautes et minces, qui passent sans déclencher ;
# le détecteur pousse un cadre à roulettes et ses capteurs, l'autre tire la remorque à roues qui fait sauter les mines.
# Importé par terrestres.py. Proportions relevées sur des photographies (approché, à vérifier).
from agricoles import peindre_pneu_agraire, roue_agraire
from engins import *

RV, LV, RJV = 0.86, 0.22, 0.56                          # roues porteuses
RB, LB, RJB = 0.29, 0.26, 0.13                          # roulettes du cadre
ESSIEUX_V = (1.95, -1.95)
BROSSE = np.array((112, 176, 158)) / 255
VERT_VIF = np.array((52, 116, 54)) / 255


def tube_noir(*P, r=0.032):
    tuyau(P, r, 'noir', 8, plan=f'tube-souvim-{r}-{sum(math.dist(a, b) for a, b in zip(P, P[1:])):.1f}')


def porteur():
    """Caisse étroite en V, capot devant, cabine blindée au milieu, essieux portés au bout de treillis."""
    pan = lambda x0, x1, y: rectangle(x0, x1, -y, y)
    loft([(0.66, pan(-1.10, 1.20, 0.16)), (1.00, pan(-1.36, 1.46, 0.42)), (1.58, pan(-1.40, 1.52, 0.50)), (1.64, pan(-1.38, 1.50, 0.48))], 'caisse', 'caisse', 'passage', plan='caisse-souvim', pas=(1, 1))
    A = np.array([anneau(x, 0, w, w, 1.55, h, 5.0, 24) for x, w, h in ((0.22, 0.47, 2.12), (0.70, 0.47, 2.10), (1.30, 0.45, 2.00), (1.52, 0.43, 1.93))])
    bout = lambda a: a * 0 + a[:-1].mean(0)
    peau(np.concatenate([[bout(A[0])], A, [bout(A[-1])]]), 'capot-souvim', 'caisse', (1, 2))
    f = face((1.525, 0, 1.66), (0, 1, 0), (0, 0, 1))
    persiennes(f, -0.36, 0.36, -0.02, 0.24, 6, 'caisse', e=0.03, plan='calandre-souvim')
    for s in (1, -1):
        g = face((0, s * 0.502, 1.0), (-s, 0, 0), (0, s * 0.09, 1))
        for a, b in ((-1.26, -0.50), (0.62, 1.38)):
            plaque(g, cadre(*sorted((-s * a, -s * b)), 0.12, 0.52, 0.04), 0.025, 'caisse', plan='porte-souvim', pas=(2, 1))
        persiennes(lambda p, g=g, s=s: g(np.asarray(p, float) + (-s * 1.0, 0.0, 0.02)), -0.24, 0.24, 0.20, 0.46, 5, 'caisse', e=0.02, plan='ouie-souvim')
        persiennes(face((0.95, s * 0.468, 1.86), (-s, 0, 0), (0, 0, 1)), -0.30, 0.30, -0.10, 0.10, 4, 'caisse', e=0.02, plan='ouie-capot-souvim')
        # Marchepied et sa main courante, au droit de la porte.
        for z in (0.62, 0.92, 1.22):
            caisson(-0.70, -0.32, *sorted((s * 0.50, s * 0.72)), z - 0.015, z + 0.015, 'noir', 'caillebotis', 'noir', plan='marche-souvim')
        for x in (-0.72, -0.30):
            barre((x, s * 0.71, 0.56), (x, s * 0.60, 1.56), 0.016, 'noir', 6)
    # Cabine : montants épais, glaces blindées, toit débordant.
    cabine_vitree(-1.16, 0.16, -0.54, 0.54, 1.58, 2.10, 2.88, 'neuve', 0.10, 'caisse', 'caisse', 0, 0.085, 0.05, 'caisse')
    for s in (1, -1):
        tourne((0.02, s * 0.60, 2.90), (0, 0, 1), [(0, 0.0), (0, 0.05), (0.02, 0.05), (0.10, 0.045), (0.12, 0.0)], 'feu-orange', 12, 'feu-toit')
        retroviseur((0.08, s * 0.54, 2.70), s, 0.32, 0.17, ((0.12, 0.20, 0.02), (0.0, 0.05, -0.16)))
    antenne((-1.05, 0.40, 3.02), 2.4); antenne((-1.05, -0.40, 3.02), 2.4)
    echappement(-1.28, -0.38, 1.62, 2.72, 0.05, 0.42)
    # Treillis vers les essieux, ponts, bras et amortisseurs.
    for x in ESSIEUX_V:
        k = 1 if x > 0 else -1
        xa = k * 1.42
        for s in (1, -1):
            for y in (0.98, 1.30):
                n = len(NAPPES)
                roue_agraire(x, s * y, RV, LV, RJV, s, 18, 'voile-souvim')
                if y < 1.0:                             # la roue du dedans : voile caché par l'autre
                    NAPPES[n:] = [w for w in NAPPES[n:] if not w.plan.startswith(('patte-jante', 'jante-agraire'))]
            tube_noir((xa, s * 0.42, 1.52), (x + k * 0.30, s * 0.34, 1.34), (x + k * 0.62, s * 0.30, 1.06))
            tube_noir((xa, s * 0.40, 1.02), (x + k * 0.40, s * 0.30, 0.86), (x + k * 0.62, s * 0.30, 1.06))
            tube_noir((x - k * 0.10, s * 0.36, 1.40), (x + k * 0.02, s * 0.33, 0.92))
            tube_noir((xa, s * 0.42, 1.52), (x - k * 0.05, s * 0.36, 0.90))
            barre((x + k * 0.05, s * 0.30, 0.90), (x + k * 0.12, s * 0.38, 1.34), 0.050, 'bras', 8)
        barre((x, -1.36, RV), (x, 1.36, RV), 0.075, 'noir', 12)
        tourne((x - 0.20, 0, RV), (1, 0, 0), [(0, 0.0), (0.03, 0.12), (0.12, 0.20), (0.28, 0.20), (0.37, 0.12), (0.40, 0.0)], 'noir', 14, 'pont-souvim')
        tube_noir((x + k * 0.62, -0.30, 1.06), (x + k * 0.62, 0.30, 1.06), r=0.045)
        for s in (1, -1):
            garde_boue(x, RV, RV + 0.075, *((62, 150) if k > 0 else (30, 119)), s, 0.86, 1.42, 'aile', 0.012, 0.03)
            tube_noir((x - k * 0.25, s * 0.40, 1.42), (x - k * 0.25, s * 0.90, 1.74), r=0.020)
    poutre((-1.30, 0, 0.88), (-1.90, 0, 0.86), 0.09, 0.09, 'noir', plan='arbre-souvim')
    poutre((1.30, 0, 0.88), (1.90, 0, 0.86), 0.09, 0.09, 'noir', plan='arbre-souvim')
    for s in (1, -1):                                   # feux arrière
        k = face((-2.60, s * 0.42, 1.06), (0, -1, 0), (0, 0, 1))
        barre((-2.57, s * 0.28, 1.06), (-2.57, s * 0.52, 1.06), 0.02, 'noir', 6)
        for u, c in ((0.07, 'feu-rouge'), (-0.06, 'feu-orange')):
            plaque(lambda p, u=u, s=s, k=k: k(np.asarray(p, float) + (-s * u, 0, 0)), cadre(-0.055, 0.055, -0.045, 0.045, 0.01), 0.03, 'noir', c, plan='feu-souvim-' + c, local=0, c=0.003)
    immatriculation(face((-2.625, 0, 1.06), (0, -1, 0), (0, 0, 1)), 0.05, 0.22)


def phares(x, z, y=0.36):
    for s in (1, -1):
        tourne((x - 0.06, s * y, z), (1, 0, 0), [(0, 0.0), (0, 0.07), (0.07, 0.085), (0.08, 0.075)], 'noir', 14, 'cuve-phare')
        plaque(face((x + 0.012, s * y, z), (0, 1, 0), (0, 0, 1)), rond(0.075, 14), 0.008, 'plastique', 'optique', plan='phare-souvim', local=0, c=0.002)


def flexibles():
    """Bloc hydraulique vert devant la calandre et ses flexibles."""
    caisson(1.56, 1.76, -0.26, 0.26, 1.42, 1.58, 'vert-vif', plan='bloc-hydraulique')
    for k, y in enumerate(np.linspace(-0.22, 0.22, 6)):
        barre((1.77, y, 1.52), (1.84, y, 1.52), 0.018, 'galva', 6)
        s = 1 if y > 0 else -1
        h = 0.10 + 0.05 * (k % 3)
        tuyau([(1.84, y, 1.52), (1.94, y * 1.3, 1.56 + h), (1.92, s * (0.34 + 0.02 * k), 1.72 + h), (1.72, s * (0.42 + 0.01 * k), 1.70), (1.62, s * 0.45, 1.44), (2.0, s * 0.30, 1.14)], 0.013, 'vert-vif', 6, plan='flexible-vert')


def cadre_capteurs():
    """Cadre poussé : poutre, deux capteurs cylindriques, trois paires de roulettes et leurs brosses, panneau, perche."""
    xb = 3.45
    for z, e in ((0.98, 0.13), (1.10, 0.07)):
        poutre((xb, -1.22, z), (xb, 1.22, z), e, e, 'noir', pas=(1, 1), plan='poutre-cadre')
    tube_noir((xb - 0.55, -1.10, 1.06), (xb - 0.55, 1.10, 1.06), r=0.045)
    for s in (1, -1):
        tube_noir((2.57, s * 0.30, 1.06), (2.92, s * 0.55, 1.10), (xb, s * 1.08, 1.04), r=0.045)
        tube_noir((2.57, s * 0.30, 1.06), (3.00, s * 0.10, 1.40), (xb, 0.0, 1.10), r=0.040)
        tube_noir((2.20, s * 0.34, 1.36), (3.02, s * 0.10, 1.50), (xb - 0.05, s * 0.98, 1.34), r=0.036)
        tube_noir((xb - 0.55, s * 1.08, 1.06), (xb, s * 1.08, 1.06), r=0.045)
        # Montant et son bras de relevage.
        tube_noir((xb - 0.04, s * 1.04, 1.06), (xb - 0.10, s * 1.04, 2.12), r=0.036)
        poutre((xb - 0.10, s * 1.04, 2.08), (xb - 0.42, s * 0.52, 1.46), 0.05, 0.10, 'noir', plan='bras-releve')
        for z in (1.40, 1.76, 2.08):
            pave(repere((xb - 0.08, s * 1.04, z)), -0.06, 0.06, -0.075, 0.075, -0.04, 0.04, 'noir', 'noir', 'noir', plan='bride-cadre')
        # Capteur : fût couché dans le sens de la marche.
        o = (xb - 0.14, s * 1.02, 1.30)
        tourne(o, (1, 0, 0), [(0, 0.0), (0, 0.20), (0.02, 0.215), (0.40, 0.215), (0.42, 0.20), (0.42, 0.03), (0.44, 0.03), (0.44, 0.0)], 'noir', 26, 'capteur', (1, 2))
        for a in np.linspace(0, 2 * math.pi, 7)[:-1]:
            barre((xb + 0.275, o[1] + 0.15 * math.cos(a), o[2] + 0.15 * math.sin(a)), (xb + 0.292, o[1] + 0.15 * math.cos(a), o[2] + 0.15 * math.sin(a)), 0.014, 'galva', 6)
        poutre((xb, s * 1.02, 1.08), (xb, s * 1.02, 1.14), 0.12, 0.10, 'noir', (1, 0, 0), plan='berceau-capteur')
        poutre((xb + 0.10, s * 0.12, 1.02), (xb + 0.10, s * 0.92, 1.02), 0.12, 0.06, 'bras', plan='antenne-plate')
    for y in (-0.98, 0.0, 0.98):                        # jambes pivotantes
        xr = xb + (0.10 if y else 0.32)
        barre((xb, y, 0.94), (xb, y, 0.62), 0.055, 'noir', 10)
        poutre((xb, y, 0.66), (xr, y, RB + 0.02), 0.09, 0.12, 'noir', plan=f'jambe-{y == 0}')
        barre((xr, y - 0.30, RB), (xr, y + 0.30, RB), 0.022, 'acier', 8)
        for c in (1, -1):
            roue(xr, y + c * 0.235, RB, LB, RJB, c, n=28, creux=0.04, moyeu=0.02, plan='roulette', rm=0.05)
        # Brosse entre les deux roues, contact traînant.
        p = np.array((xr + 0.10, y, RB + 0.05))
        pave(repere(tuple(p)), -0.05, 0.05, -0.085, 0.085, -0.03, 0.05, 'noir', 'noir', 'noir', plan='porte-brosse')
        loft([(0.015, rectangle(p[0] - 0.09, p[0] + 0.10, y - 0.105, y + 0.105)), (p[2] - 0.03, rectangle(p[0] - 0.04, p[0] + 0.04, y - 0.075, y + 0.075))], 'brosse', plan='brosse')
        poutre((xb + 0.02, y + 0.10, 0.98), (xr + 0.18, y + 0.10, 0.12), 0.012, 0.05, 'noir', plan=f'lame-contact-{y == 0}')
    # Panneau d'antenne vert dans son arceau, perche de mesure.
    y = 0.44
    caisson(xb + 0.46, xb + 0.62, y - 0.17, y + 0.17, 0.42, 1.52, 'vert-vif', plan='panneau-antenne', pas=(1, 1))
    f = face((xb + 0.622, y, 1.32), (0, 1, 0), (0, 0, 1))
    plaque(f, cadre(-0.13, 0.13, -0.16, 0.16), 0.006, 'plastique', 'chevron', plan='chevron-souvim', local=0, c=0.001)
    tuyau([(xb + 0.05, y - 0.26, 0.98), (xb + 0.40, y - 0.26, 1.30), (xb + 0.52, y - 0.24, 1.62), (xb + 0.66, y - 0.12, 1.68), (xb + 0.72, y + 0.22, 1.62), (xb + 0.74, y + 0.25, 0.60), (xb + 0.62, y + 0.24, 0.24), (xb + 0.42, y + 0.22, 0.24)], 0.030, 'noir', 8, plan='arceau-antenne')
    for k in (-0.08, 0.08):
        tourne((xb + 0.54, y + k, 1.52), (0, 0, 1), [(0, 0.03), (0.08, 0.03), (0.08, 0.05), (0.12, 0.05), (0.12, 0.0)], 'vert-vif', 10, 'oeil-antenne')
    barre((xb - 0.55, 0.10, 1.12), (2.10, 0.46, 3.10), 0.034, 'perche', 9, (1, 2))


def remorque_mines():
    """Remorque de déclenchement : lest et deux rangées de roues lourdes à hauteur libre, timon articulé."""
    r = 0.42
    tube_noir((-2.57, 0.0, 0.86), (-3.05, 0.0, 0.74), r=0.05)
    tourne((-3.02, 0, 0.70), (0, 0, 1), [(0, 0.0), (0, 0.07), (0.10, 0.07), (0.10, 0.0)], 'acier', 12, 'rotule-souvim')
    for s in (1, -1):
        tube_noir((-3.05, 0.0, 0.76), (-3.95, s * 0.62, 0.86), (-4.30, s * 0.80, 0.90), r=0.055)
        poutre((-4.15, s * 1.18, 0.92), (-7.05, s * 1.18, 0.92), 0.10, 0.16, 'caisse', pas=(1, 1), plan='longeron-souvim')
    for x in (-4.18, -5.60, -7.02):
        poutre((x, -1.18, 0.92), (x, 1.18, 0.92), 0.10, 0.16, 'caisse', pas=(1, 1), plan='traverse-souvim')
    carene([(1.00, (-6.90, -4.32, -1.02, 1.02)), (1.50, (-6.90, -4.32, -1.02, 1.02))], 0.05, 0.04, 'caisse', 'lest', 3, (1, 3))
    for x in (-6.4, -5.6, -4.8):
        for y in (-0.70, 0.70):
            tuyau([(x - 0.07, y, 1.49), (x - 0.07, y, 1.57), (x + 0.07, y, 1.57), (x + 0.07, y, 1.49)], 0.016, 'galva', 6, plan='oeil-lest')
    f = face((0, 1.022, 1.25), (-1, 0, 0), (0, 0, 1))
    for x in (-6.5, -5.61, -4.72):
        for k, y in ((1, 1.022), (-1, -1.022)):
            plaque(face((x, y, 1.25), (-k, 0, 0), (0, 0, 1)), cadre(-0.38, 0.38, -0.18, 0.18, 0.03), 0.02, 'caisse', plan='panneau-lest', c=0.008)
    for rang, (x, Y_) in enumerate(((-4.90, (-1.0, -0.5, 0.0, 0.5, 1.0)), (-6.32, (-1.25, -0.75, -0.25, 0.25, 0.75, 1.25)))):
        for y in Y_:
            n = len(NAPPES)
            roue(x, y, r, 0.30, 0.20, 1 if y >= 0 else -1, n=20, creux=0.05, moyeu=0.02, plan='roue-mine', rm=0.07)
            dz = 0.018 * math.sin(7.0 * y + rang)          # chacune suit le sol
            deplacer(n, np.eye(3), np.array((0, 0, max(dz, 0))))
            for c in (1, -1):
                poutre((x, y + c * 0.18, r), (x + 0.58, y + c * 0.18, 0.88), 0.03, 0.09, 'noir', plan='bras-mine')
            barre((x + 0.30, y, 0.60), (x + 0.10, y, 0.98), 0.035, 'bras', 8)
    for s in (1, -1):
        for u, c in ((1.08, 'feu-rouge'), (0.92, 'feu-orange')):
            plaque(face((-7.075, s * u, 0.92), (0, -1, 0), (0, 0, 1)), cadre(-0.06, 0.06, -0.05, 0.05, 0.01), 0.03, 'noir', c, plan='feu-remorque-' + c, local=0, c=0.003)
    plaque(face((-7.07, 0, 0.92), (0, -1, 0), (0, 0, 1)), cadre(-0.40, 0.40, -0.07, 0.07), 0.006, 'plastique', 'chevron', plan='chevron-large', local=0, c=0.001)


def pare_chocs():
    """Avant de l'engin de neutralisation : traverse, treuil, tubes de protection."""
    for z in (0.90, 1.18):
        tube_noir((2.57, -0.62, z), (2.66, -0.58, z), (2.66, 0.58, z), (2.57, 0.62, z), r=0.045)
    for s in (1, -1):
        tube_noir((2.57, s * 0.30, 1.06), (2.66, s * 0.30, 1.18), r=0.04)
        tube_noir((2.66, s * 0.50, 0.90), (2.66, s * 0.50, 1.18), r=0.035)
        manille((2.70, s * 0.30, 0.90), (1, 0, 0), 0.06)
    tourne((2.50, -0.20, 1.02), (0, 1, 0), [(0, 0.0), (0, 0.11), (0.04, 0.11), (0.04, 0.07), (0.36, 0.07), (0.36, 0.11), (0.40, 0.11), (0.40, 0.0)], 'cable', 14, 'treuil')
    immatriculation(face((2.706, 0, 1.04), (0, 1, 0), (0, 0, 1)), 0.05, 0.22)


def peindre_brosse(q, flou):
    t = Toile(len(q), BROSSE, flou)
    x = q[:, 0]
    t.eclat(0.28 * bruit(np.stack([x * 160, 0 * x, q[:, 2] * 0.01], 1), 8931) + 0.15 * np.sin(x * 600))
    t.trait(x, BROSSE * 0.4, 0.004, 0.6)
    return t.c


def peindre_chevron_r(q, flou):
    u, v, _ = q.T
    t = Toile(len(q), BLANC_FR, flou)
    t.pose(np.abs(((np.abs(u) + v) / 0.17) % 1 - 0.5) * 0.17 - 0.042, np.array((178, 32, 30)) / 255)
    return t.c


def souvim(version):
    def f():
        porteur()
        if version == 'detection':
            flexibles(); cadre_capteurs(); phares(2.62, 1.30, 0.46)
        else:
            pare_chocs(); phares(2.68, 1.34, 0.44); remorque_mines()
        a, b = min(n.P[..., 0].min() for n in NAPPES), max(n.P[..., 0].max() for n in NAPPES)
        deplacer(0, np.eye(3), np.array((-(a + b) / 2, 0, 0)))
        g = 8900 + len(version)
        r, l, rj = (RB, LB, RJB) if version == 'detection' else (0.42, 0.30, 0.20)
        P = peintres_engin(VERT_CE, 'neuve', g, (r, rj, l, 0.05), None, None)
        P.update(communs(centre_europe, g, r, l, rj, '6231 0018' if version == 'detection' else '6231 0019', NOIR * 1.6 if version != 'detection' else METAL * 0.95, rm=0.05, rb=0.08, boulons=5))
        P.update({
            'caisse': peindre_caisse(centre_europe, g + 1, boue=(0.4, 1.5)), 'noir': gris(NOIR * 1.4, g + 2, 2.0), 'bras': gris(NOIR * 1.7, g + 3, 2.0), 'pneu-agraire': peindre_pneu_agraire(RV, RJV, 'neuve', g + 4),
            'jante-unie': gris(VERT_CE * 0.8, g + 5, 2.0), 'voile-souvim': peindre_jante(VERT_CE * 0.95, RJV, g + 11, 10, RJV * 0.60, rm=RJV * 0.36), 'vert-vif': peindre_caisse(VERT_VIF, g + 6, boue=(0.2, 0.9)), 'perche': gris(np.array((92, 98, 104)) / 255, g + 7, 2.0), 'brosse': peindre_brosse,
            'chevron': peindre_chevron_r, 'optique': peindre_optique(0.075), 'cable': gris(ACIER * 0.8, g + 8, 2.0), 'acier': gris(ACIER * 1.3, g + 9, 2.4), 'ouie': gris(NOIR * 0.7, g + 10, 2.0),
        })
        return P, []
    return f

# Quad et fardier (E-01) : importé par terrestres.py. Sans marque. Quad de 500 cm³ à porte-bagages ; fardier, petite
# plateforme 4 × 4 aérolargable à deux places. Gabarits approchés, à vérifier. Repère : mètres, +X avant, +Y gauche,
# +Z haut, au sol, au centre.
from deux_roues import *

RQ, LQ, RJQ = 0.315, 0.24, 0.155


def suspension(x, y, z, r, haut, cote):
    """Triangle et combiné d'une roue indépendante."""
    for d in (-0.13, 0.13):
        barre((x + d, cote * 0.13, z), (x, cote * (y - 0.06), r - 0.02), 0.014, 'noir', 6)
        barre((x + d, cote * 0.15, z + 0.14), (x, cote * (y - 0.08), r + 0.09), 0.012, 'noir', 6)
    barre((x + 0.02, cote * (y - 0.20), r + 0.02), (x + 0.02, cote * 0.24, haut), 0.030, 'ressort', 8)
    barre((x, cote * 0.10, r), (x, cote * (y - 0.04), r), 0.018, 'acier', 6)


def corbeille(x0, x1, y, z, h, barres):
    """Porte-bagages en tubes : cadre, barreaux, ridelle basse."""
    b = 0.05
    P = [(x0 + b, -y), (x1 - b, -y), (x1, -y + b), (x1, y - b), (x1 - b, y), (x0 + b, y), (x0, y - b), (x0, -y + b), (x0 + b, -y)]
    for k in (0, h):
        tuyau([(a, c, z + k) for a, c in P], 0.012, 'noir', 6, plan='corbeille')
    for c in np.linspace(-y + 0.09, y - 0.09, barres):
        barre((x0, c, z), (x1, c, z), 0.009, 'noir', 6)
    for a, c in P[:-1:2]:
        barre((a, c, z), (a, c, z + h), 0.010, 'noir', 5)


def quad():
    av, ar, y = 0.64, -0.64, 0.475
    for x in (av, ar):
        for c in (1, -1):
            roue(x, c * y, RQ, LQ if x > 0 else LQ + 0.02, RJQ, c, n=32, creux=0.05, moyeu=0.03, plan=f'roue{x}', rm=0.05)
            suspension(x, y, 0.36, RQ, 0.66, c)
    # Cadre, moteur, marchepieds.
    for s in (1, -1):
        tuyau([(0.86, s * 0.12, 0.42), (0.72, s * 0.15, 0.30), (-0.70, s * 0.15, 0.30), (-0.90, s * 0.13, 0.44), (-0.92, s * 0.13, 0.66), (0.10, s * 0.13, 0.72), (0.84, s * 0.12, 0.66), (0.86, s * 0.12, 0.42)], 0.017, 'noir', 7)
        carene([(0.30, (-0.30, 0.34, *sorted((s * 0.16, s * 0.52)))), (0.355, (-0.34, 0.36, *sorted((s * 0.15, s * 0.545))))], 0.05, 0.015, 'plastique', 'marchepied', 3, (1, 3))
        for x in np.linspace(-0.22, 0.26, 7):
            pave(repere(), x - 0.012, x + 0.012, *sorted((s * 0.20, s * 0.50)), 0.352, 0.366, 'noir', plan='strie', pas=(0, 0))
    moteur(-0.02, 0.44, -8, 0.22, 0.12, 5)
    corps(lisser([(0.62, 0.06, 0.34, 0.46), (0.40, 0.12, 0.28, 0.52), (-0.40, 0.12, 0.28, 0.50), (-0.66, 0.06, 0.34, 0.46)], 6), 'plastique', 'ventre', n=12, e=3)
    tourne((-0.30, -0.24, 0.56), (-0.62, -0.02, 0.03), [(0, 0.0), (0, 0.03), (0.05, 0.065), (0.42, 0.065), (0.50, 0.04), (0.54, 0.02), (0.54, 0.0)], 'pot', 14, 'silencieux', (1, 2))
    # Carrosserie : ailes d'un bloc par-dessus les roues, réservoir et selle au milieu, capot du guidon.
    for x, k in ((av, 1), (ar, -1)):
        for s in (1, -1):
            garde_boue(x, RQ, RQ + 0.105, *((18, 142) if k > 0 else (37, 162)), s, 0.20, 0.60, 'peinture', 0.012, 0.045)
            garde_boue(x, RQ, RQ + 0.090, *((-2, 20) if k > 0 else (159, 182)), s, 0.33, 0.62, 'plastique', 0.010)
    corps(lisser([(0.98, 0.10, 0.56, 0.66), (0.92, 0.20, 0.50, 0.74), (0.72, 0.24, 0.52, 0.80), (0.46, 0.21, 0.56, 0.84), (0.28, 0.15, 0.60, 0.84), (0.20, 0.08, 0.64, 0.80)], 10), 'peinture', 'capot-quad', n=20, e=3.0)
    corps(lisser([(0.36, 0.08, 0.64, 0.82), (0.26, 0.14, 0.60, 0.86), (0.10, 0.16, 0.56, 0.84), (-0.06, 0.14, 0.56, 0.76), (-0.14, 0.08, 0.58, 0.72)], 8), 'peinture', 'reservoir-moto', n=18, e=2.6)
    tourne((0.14, 0, 0.845), (0, 0, 1), [(0, 0.045), (0.02, 0.042), (0.025, 0.0)], 'plastique', 12, 'bouchon')
    corps(lisser([(0.02, 0.07, 0.74, 0.80), (-0.08, 0.14, 0.70, 0.80), (-0.40, 0.18, 0.70, 0.80), (-0.62, 0.18, 0.72, 0.84), (-0.76, 0.12, 0.74, 0.82)], 10), 'cuir', 'selle', n=18, e=2.9)
    corps(lisser([(-0.34, 0.16, 0.54, 0.72), (-0.70, 0.22, 0.56, 0.76), (-0.94, 0.20, 0.58, 0.74), (-1.00, 0.10, 0.60, 0.70)], 7), 'peinture', 'arriere-quad', n=18, e=3.0)
    barre((0.42, 0, 0.62), (0.30, 0, 0.98), 0.026, 'noir', 8)
    corps(lisser([(0.42, 0.03, 0.93, 1.02), (0.40, 0.10, 0.90, 1.06), (0.32, 0.13, 0.92, 1.08), (0.24, 0.09, 0.96, 1.07)], 7), 'plastique', 'tete', n=14)
    tourne((0.395, 0, 0.99), (1, 0, 0.1), [(0, 0.058), (0.035, 0.055), (0.040, 0.046), (0.036, 0.044), (0.040, 0.02), (0.042, 0.0)], 'phare', 14, 'phare-quad', (0, 0), peint=True)
    guidon(0.30, 1.02, 0.38, 0.05, 0.24)
    for s in (1, -1):
        plaque(face((0.945, s * 0.115, 0.655), (0, 1, 0), (-0.30, 0, 1)), cadre(-0.055, 0.055, -0.035, 0.035, 0.02), 0.026, 'plastique', 'phare-plat', plan='phare-quad-bas', local=0, creux=(0.008, 0.005))
        plaque(face((-0.985, s * 0.15, 0.665), (0, -1, 0), (0, 0, 1)), cadre(-0.045, 0.045, -0.025, 0.025, 0.01), 0.022, 'feu-rouge', plan='feu-arriere')
    # Pare-buffle, treuil, porte-bagages, attelage, plaque.
    tuyau([(0.90, -0.13, 0.36), (1.06, -0.15, 0.40), (1.09, -0.17, 0.62), (0.99, -0.17, 0.80), (0.99, 0.17, 0.80), (1.09, 0.17, 0.62), (1.06, 0.15, 0.40), (0.90, 0.13, 0.36)], 0.016, 'noir', 7, plan='pare-buffle')
    barre((1.085, -0.17, 0.56), (1.085, 0.17, 0.56), 0.013, 'noir', 6)
    tourne((1.0, -0.11, 0.44), (0, 1, 0), [(0, 0.0), (0, 0.05), (0.04, 0.05), (0.04, 0.032), (0.18, 0.032), (0.18, 0.05), (0.22, 0.05), (0.22, 0.0)], 'acier', 12, 'treuil')
    corbeille(0.44, 1.02, 0.40, 0.86, 0.07, 7); corbeille(-1.10, -0.44, 0.42, 0.87, 0.07, 7)
    for x in (0.52, 0.94, -0.52, -0.98):
        for s in (1, -1):
            barre((x, s * 0.17, 0.72), (x, s * 0.20, 0.87), 0.012, 'noir', 6)
    poutre((-0.88, 0, 0.32), (-1.10, 0, 0.32), 0.05, 0.05, 'noir', plan='attelage')
    tourne((-1.09, 0, 0.345), (0, 0, 1), [(0, 0.012), (0.03, 0.012), (0.035, 0.025), (0.06, 0.025), (0.075, 0.0)], 'acier', 10, 'boule-attelage')
    f = face((-1.005, 0, 0.52), (0, -1, 0), (0, 0, 1))
    poutre((-0.94, 0, 0.60), (-1.0, 0, 0.45), 0.10, 0.012, 'plastique', (1, 0, 0), (0, 0), plan='bavette')
    plaque(f, cadre(-0.125, 0.125, -0.075, 0.075, 0.008), 0.006, 'plastique', 'immat-militaire', plan='immat-militaire', local=0, c=0.001)
    # Paquetage sanglé derrière.
    colis_mou((-0.77, 0.0, 0.89), 0.27, 0.33, 0.20)


def colis_mou(o, l, w, h):
    """Sac roulé, sanglé sur un porte-bagages."""
    x, y, z = o
    A = [anneau(0, 0, l * k, l * k, 0.0, h * j, 2.5, 18) for k, j in ((0.70, 0.80), (0.92, 0.95), (1.0, 1.0), (0.98, 0.98), (1.0, 1.0), (0.92, 0.95), (0.70, 0.80))]
    Y = np.array([-w, -w * 0.94, -w * 0.6, 0, w * 0.6, w * 0.94, w])
    A = np.array([np.stack([x + a[:, 1], np.full(len(a), y + c), z + a[:, 2]], 1) for a, c in zip(A, Y)])
    bout = lambda a: a * 0 + a[:-1].mean(0)
    peau(np.concatenate([[bout(A[0])], A, [bout(A[-1])]]), 'sac', 'toile-sac', (1, 2))
    for c in (-w * 0.5, w * 0.5):
        S = np.array([[(x + a[1] * 1.03, y + c + d, z + a[2] * 1.02) for a in anneau(0, 0, l, l, 0.0, h, 2.5, 18)] for d in (-0.018, 0.018)])
        peau(S, 'sangle-sac', 'noir', (3, 2))


def quad_militaire():
    quad()
    return petits(8400, ('6209', '0047'), RQ, RJQ), []


def fardier():
    """Plateforme basse 4 × 4 : deux sièges devant, plateau derrière, arceau rabattable, pas de cabine."""
    r, l, rj, y = 0.335, 0.235, 0.19, 0.62
    for x in (0.86, -0.80):
        for c in (1, -1):
            roue(x, c * y, r, l, rj, c, n=32, creux=0.06, moyeu=0.04, plan='roue', rm=0.06)
            poutre((x + 0.30, c * 0.34, 0.40), (x, c * (y - 0.12), r), 0.06, 0.08, 'noir', pas=(0, 0), plan='bras-fardier')
            barre((x + 0.02, c * 0.44, r + 0.04), (x + 0.02, c * 0.38, 0.64), 0.034, 'ressort', 8)
        barre((x, -y + 0.1, r), (x, y - 0.1, r), 0.030, 'essieu', 8)
        tourne((x - 0.10, 0, r), (1, 0, 0), [(0, 0.0), (0.02, 0.06), (0.07, 0.10), (0.13, 0.10), (0.18, 0.06), (0.20, 0.0)], 'essieu', 12, 'differentiel')
    # Châssis : caisson plat, longerons, plateau à rebord et ses anneaux.
    caisson(-1.18, 1.10, -0.36, 0.36, 0.40, 0.54, 'caisse', 'plancher-alu', 'noir', plan='chassis-fardier', pas=(1, 1))
    caisson(-1.24, 0.28, -0.74, 0.74, 0.735, 0.775, 'caisse', 'plancher-alu', 'noir', plan='plateau-fardier', pas=(1, 1))
    for s in (1, -1):
        for x in (-1.14, -0.36, 0.18):
            poutre((x, s * 0.34, 0.50), (x, s * 0.60, 0.735), 0.05, 0.05, 'caisse', plan='console')
        poutre((-1.24, s * 0.735, 0.78), (0.28, s * 0.735, 0.78), 0.05, 0.07, 'caisse', pas=(1, 1), plan='rebord')
        for x in np.linspace(-1.08, 0.12, 5):
            anse((x - 0.045, s * 0.762, 0.765), (x + 0.045, s * 0.762, 0.765), 0.03, (0, s, 0), 0.007, 'galva')
    poutre((-1.225, -0.74, 0.78), (-1.225, 0.74, 0.78), 0.05, 0.07, 'caisse', pas=(1, 1), plan='rebord-ar')
    # Moteur sous le plateau, prise d'air, silencieux, réservoirs.
    carene([(0.42, (-0.52, 0.10, -0.30, 0.30)), (0.735, (-0.52, 0.10, -0.30, 0.30))], 0.05, 0.02, 'noir', 'groupe-fardier', 2, (1, 3))
    persiennes(face((-1.185, 0, 0.62), (0, -1, 0), (0, 0, 1)), -0.26, 0.26, -0.08, 0.10, 5, 'caisse', e=0.02, plan='ouie-fardier')
    caisson(-1.18, -0.55, -0.28, 0.28, 0.54, 0.735, 'caisse', plan='coffre-moteur')
    for s in (1, -1):
        caisson(-0.40, 0.24, *sorted((s * 0.40, s * 0.70)), 0.44, 0.68, 'caisse', plan='reservoir-fardier')
    # Poste : plancher avant, sièges, tablier, volant, marchepieds.
    caisson(0.28, 1.16, -0.60, 0.60, 0.46, 0.50, 'caisse', 'plancher-alu', 'noir', plan='plancher-poste', pas=(1, 1))
    for y0 in (0.34, -0.34):
        carene([(0.60, (0.28, 0.68, y0 - 0.22, y0 + 0.22)), (0.70, (0.27, 0.70, y0 - 0.23, y0 + 0.23))], 0.05, 0.04, 'toile-siege', 'assise', 3, (1, 3))
        caisson(0.30, 0.64, y0 - 0.17, y0 + 0.17, 0.50, 0.60, 'noir', plan='pied-siege')
        f = repere((0.30, y0, 0.68), 90, -14)
        pave(f, -0.22, 0.22, 0.0, 0.09, 0.0, 0.50, 'toile-siege', 'toile-siege', 'toile-siege', plan='dossier', pas=(1, 1))
        for s in (1, -1):
            barre((0.25, y0 + s * 0.19, 0.74), (0.13, y0 + s * 0.19, 1.22), 0.012, 'noir', 6)
    caisson(1.10, 1.17, -0.60, 0.60, 0.50, 0.92, 'caisse', plan='tablier-fardier', pas=(1, 1))
    caisson(0.96, 1.12, -0.58, 0.58, 0.84, 0.94, 'caisse', 'noir', plan='planche-bord', pas=(1, 1))
    barre((1.05, 0.34, 0.66), (0.86, 0.34, 1.0), 0.018, 'noir', 8)
    a = np.linspace(0, 2 * math.pi, 21)
    u, v = np.array((0.0, 1.0, 0.0)), np.array((0.42, 0.0, 0.56)) / 0.70
    c = np.array((0.855, 0.34, 1.005))
    tuyau([c + 0.165 * (u * math.cos(t) + v * math.sin(t)) for t in a], 0.013, 'plastique', 8, plan='volant')
    for t in (0.3, 2.84, 4.71):
        barre(c, c + 0.16 * (u * math.cos(t) + v * math.sin(t)), 0.010, 'noir', 5)
    for x, h in ((0.80, 0.22), (0.72, 0.16)):
        barre((x, -0.02, 0.50), (x - 0.04, -0.02, 0.50 + h), 0.008, 'noir', 5)
        tourne((x - 0.04, -0.02, 0.50 + h), (0, 0, 1), [(0, 0.0), (0, 0.018), (0.025, 0.02), (0.035, 0.0)], 'plastique', 8, 'pommeau')
    for s in (1, -1):
        for x, a0, a1 in ((0.86, 12, 118), (-0.80, 40, 150)):
            garde_boue(x, r, r + 0.075, a0, a1, s, 0.50, 0.745, 'caisse', 0.012, 0.02)
        # Phares, feux, pare-brousse.
        pave(repere((1.18, s * 0.48, 0.80)), 0, 0.05, -0.085, 0.085, -0.085, 0.085, 'noir', 'noir', 'noir', plan='boite-phare')
        plaque(face((1.23, s * 0.48, 0.80), (0, 1, 0), (0, 0, 1)), rond(0.068, 14), 0.012, 'plastique', 'optique', plan='phare-fardier', local=0, c=0.002)
        plaque(face((1.172, s * 0.555, 0.66), (0, 1, 0), (0, 0, 1)), cadre(-0.035, 0.035, -0.025, 0.025), 0.014, 'plastique', 'feu-orange', plan='clignotant-fardier', local=0, c=0.002)
        for y0, c_ in ((0.64, 'feu-rouge'), (0.53, 'feu-orange')):
            plaque(face((-1.252, s * y0, 0.78), (0, -1, 0), (0, 0, 1)), cadre(-0.04, 0.04, -0.028, 0.028), 0.016, 'plastique', c_, plan='feu-ar-' + c_, local=0, c=0.002)
        tuyau([(1.12, s * 0.30, 0.44), (1.26, s * 0.32, 0.46), (1.30, s * 0.34, 0.60), (1.30, s * 0.34, 0.92), (1.22, s * 0.34, 1.0), (1.12, s * 0.34, 0.92)], 0.018, 'noir', 7, plan='arceau-avant')
    for z in (0.60, 0.90):
        barre((1.30, -0.34, z), (1.30, 0.34, z), 0.016, 'noir', 7)
    tourne((1.20, -0.13, 0.50), (0, 1, 0), [(0, 0.0), (0, 0.06), (0.04, 0.06), (0.04, 0.038), (0.22, 0.038), (0.22, 0.06), (0.26, 0.06), (0.26, 0.0)], 'acier', 12, 'treuil')
    immatriculation(face((1.172, 0.0, 0.72), (0, 1, 0), (0, 0, 1)), 0.05, 0.22)
    # Arceau de sécurité derrière les sièges, filet et charge sanglée.
    for s in (1, -1):
        tuyau([(0.20, s * 0.66, 0.77), (0.16, s * 0.66, 1.42), (0.15, s * 0.58, 1.52), (0.15, 0.0, 1.55)], 0.022, 'noir', 8, plan='arceau')
        barre((-0.42, s * 0.66, 0.79), (0.165, s * 0.66, 1.34), 0.016, 'noir', 7)
    barre((0.17, -0.66, 1.14), (0.17, 0.66, 1.14), 0.016, 'noir', 7)
    for y0, z0, w in ((0.36, 0.78, 0.30), (-0.36, 0.78, 0.30)):
        carene([(z0, (-1.02, -0.34, y0 - w, y0 + w)), (z0 + 0.30, (-1.02, -0.34, y0 - w, y0 + w))], 0.02, 0.015, 'caisse-mun', 'caisse-fardier', 2, (1, 3))
        for x in (-0.86, -0.50):
            caisson(x - 0.02, x + 0.02, y0 - w - 0.006, y0 + w + 0.006, z0, z0 + 0.308, 'noir', plan='sangle-fardier', pas=(0, 0))
    colis_mou((-0.68, 0.0, 1.09), 0.21, 0.56, 0.22)
    barre((-1.24, 0, 0.46), (-1.36, 0, 0.46), 0.03, 'noir', 8)
    tourne((-1.36, 0, 0.43), (0, 0, 1), [(0, 0.05), (0.06, 0.05), (0.06, 0.025), (0.0, 0.025)], 'acier', 12, 'anneau-attelage')
    P = petits(8450, ('6229', '0031'), r, rj)
    P.update({'immat': peindre_immatriculation('6229 0031')})
    return P, []


def peindre_toile(couleur, graine):
    """Toile forte : grain, plis, crasse."""
    def f(q, flou):
        t = Toile(len(q), couleur, flou)
        t.eclat(0.12 * bruit(q * (9, 9, 14), graine) + 0.06 * bruit(q * 30, graine + 1))
        t.eclat(0.05 * np.sin(q[:, 0] * 700) * np.clip(1 - flou / 0.006, 0, 1))
        return t.c
    return f


def peindre_plancher_alu(q, flou):
    """Tôle larmée, usée."""
    x, y, z = q.T
    t = Toile(len(q), np.array((104, 110, 92)) / 255, flou)
    m = 0.045
    i = (np.floor(x / m) + np.floor(y / m)) % 2 > 0.5
    a, b = (x / m) % 1 - 0.5, (y / m) % 1 - 0.5
    d = np.where(i, np.hypot((a + b) * 2.4, a - b), np.hypot(a + b, (a - b) * 2.4)) * m * 0.7 - 0.013
    t.pose(d, np.array((138, 142, 128)) / 255, 0.7)
    k = np.clip(0.25 + 0.5 * bruit(q * 5, 8481), 0, 0.55)
    t.c += (BOUE.astype(np.float32) * 0.85 - t.c) * k[:, None].astype(np.float32)
    return t.c


def petits(graine, numero, r, rj):
    P = communs(None, graine, r, 0.24, rj, ' '.join(numero), NOIR * 1.5, boulons=4, rb=0.085, rm=0.05)
    P.update(peintres_deux_roues(VERT_CE * 0.95, 'neuve', graine, numero, NOIR * 1.3))
    P.update({'pneu': peindre_pneu(r, rj, graine + 40), 'jante': peindre_jante(NOIR * 1.7, rj, graine + 45, 4, 0.085, rm=0.05), 'caisse': peindre_caisse(VERT_CE * 0.98, graine + 60, boue=(0.2, 0.9)),
              'plancher-alu': peindre_plancher_alu, 'toile-sac': peindre_toile(np.array((92, 92, 66)) / 255, graine + 61), 'toile-siege': peindre_toile(np.array((62, 66, 50)) / 255, graine + 62),
              'caisse-mun': peindre_caisse(VERT_CE * 0.8, graine + 63, boue=(0.2, 0.5)), 'optique': peindre_optique(0.068), 'ouie': gris(NOIR * 0.7, graine + 64, 2.0)})
    return P

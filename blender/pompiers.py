# Véhicules de pompiers (E-01) : importé par civils.py. Fourgon-pompe, camion-citerne feux de forêts, échelle
# pivotante. Sans marque ni modèle réel : la cabine est le gabarit de routiers.py, le reste est ici. Cotes approchées.
from routiers import *
from routiers import cabine as cabine_de
from voitures import neuve as neuve_de

ROUGE_POMPIER = np.array((168, 24, 22)) / 255
JAUNE_FLUO = np.array((214, 206, 40)) / 255
BLEU_FEU = np.array((28, 74, 190)) / 255


def plus(f, u, v, h=0.0):
    return lambda p: f(np.asarray(p, float) + (u, v, h))


def relever(g, dz, r):
    """Le même gabarit, `dz` plus haut sur des roues de rayon `r`."""
    T = g.T.copy()
    T[:, [2, 3, 5, 6]] += dz
    m = lambda L: [([(a, b + dz) for a, b in P], *k) for P, *k in L]
    return g.variante(T=T, phares=m(g.phares), calandre=m(g.calandre), portes=[[(a, b + dz) for a, b in P] for P in g.portes], poignees=[(a, b + dz) for a, b in g.poignees],
                      linteau=g.linteau + dz, bouclier=(g.bouclier[0] + dz, g.bouclier[1]), plaques=(g.plaques[0], g.plaques[1] + dz), zt=g.zt + dz,
                      devant=devant_cabine(1.72 + dz, 2.80 + dz), r=r)


def cabine_double(x1, long, toit):
    """Cabine de six places : deux portes par flanc."""
    a, b, c = x1 - long + 0.22, x1 - 1.72, x1 - 0.36
    porte = lambda u, v, w=0.0: [(u, 1.06), (v, 1.06), (v + w, 1.55), (v - w, 2.86), (u, 2.86)]
    return cabine_de(x1, long, toit).variante(portes=[porte(b, c, 0.06), porte(a, b - 0.06)], vitrees=[(a + 0.12, x1 - 0.30)],
                                              glaces=[(x1 - 1.49, x1 - 0.33), (a + 0.16, b - 0.20)], poignees=[(b + 0.17, 1.36), (a + 0.16, 1.36)], milieu=x1 - 1.4)


def livree(z0, nom_x, h=0.19, dz=0.0):
    """Rouge ; bande jaune fluo soulignée de blanc, inscription blanche, numéro d'appel à l'avant."""
    def f(t, q, ou):
        x, y, z = q.T
        if ou in ('flanc', 'cote'):
            t.pose(np.abs(z - z0) - 0.075, JAUNE_FLUO)
            t.pose(np.abs(np.abs(z - z0) - 0.095) - 0.010, BLANC_FR)
            if nom_x is not None:
                a = flancs(x, y)
                _, l = texte('POMPIERS', h, ppm=300, flou=t.flou / 2)
                ecrire(t, 'POMPIERS', h, a, z, np.where(y > 0, -nom_x, nom_x) - l / 2, z0 + 0.17, BLANC_FR, flou=t.flou / 2)
        elif ou == 'avant':
            t.pose(np.abs(z - 1.60 - dz) - 0.035, JAUNE_FLUO)
    return f


def gyrophares(x, z, y=0.95):
    """Deux feux bleus tournants et la rampe, sur le toit de la cabine."""
    def f(g, etat):
        for s in (1, -1):
            o = np.array((x, s * y, z))
            tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.105), (0.04, 0.105), (0.05, 0.09)], 'plastique', 14, 'pied-gyro')
            tourne(o + (0, 0, 0.045), (0, 0, 1), [(0, 0.088), (0.09, 0.086), (0.14, 0.062), (0.155, 0.0)], 'gyro', 14, 'gyro', (1, 3), lisse=True)
        for s in (1, -1):                       # avertisseurs à deux tons
            tourne((x - 0.10, s * 0.28, z + 0.07), (1, 0, 0), [(0, 0.0), (0, 0.030), (0.18, 0.034), (0.26, 0.075), (0.27, 0.068), (0.20, 0.0)], 'alu', 12, 'trompe')
            barre((x - 0.05, s * 0.28, z - 0.01), (x - 0.05, s * 0.28, z + 0.07), 0.014, 'plastique', 5)
    return f


def feux_avant(x1, dz=0.0):
    """Feux de pénétration bleus dans la calandre, projecteurs longue portée."""
    def f(g, etat):
        for s in (1, -1):
            k = face((x1 + 0.128, s * 0.56, 1.37 + dz), (0, 1, 0), (0, 0, 1))
            plaque(k, cadre(-0.075, 0.075, -0.032, 0.032, 0.01), 0.018, 'plastique', 'gyro', plan='penetration', local=0, c=0.003)
    return f


def rideau(f, l, h, plan):
    """Volet roulant d'aluminium dans son cadre : barre de levage, serrure, liseré."""
    plaque(f, cadre(-l, l, 0.0, h, 0.02), 0.012, 'alu', plan=plan, pas=(1, 1))
    for a, b, c, d in ((-l, l, 0.0, 0.035), (-l, l, h - 0.035, h), (-l, -l + 0.035, 0.035, h - 0.035), (l - 0.035, l, 0.035, h - 0.035)):
        plaque(plus(f, 0, 0, 0.010), cadre(a, b, c, d), 0.012, 'alu', plan=f'cadre-volet{b - a:.2f}-{d - c:.2f}', c=0.003)
    C = [(-l + 0.03, 0.03), (l - 0.03, 0.03), (l - 0.03, h - 0.03), (-l + 0.03, h - 0.03)]
    P = [f((u, v, 0.0145)) for u, v in C]
    quad(*P, f((0, 0, 1)) - f((0, 0, 0)), 'volet', plan=plan + '-lames', q=[[(*C[0], 1), (*C[1], 1)], [(*C[3], 1), (*C[2], 1)]])
    barre(plus(f, -l * 0.62, 0.10)((0, 0, 0.045)), plus(f, l * 0.62, 0.10)((0, 0, 0.045)), 0.014, 'alu', 6)
    for s in (1, -1):
        barre(f((s * l * 0.62, 0.10, 0.005)), f((s * l * 0.62, 0.10, 0.045)), 0.010, 'alu', 5)


def carrosserie_volets(x0, x1, z0, z1, essieu, volets):
    """Caisse d'équipement : passage de roue, volets roulants, bande fluo ; `volets` = [(x, demi-largeur, bas, haut)]."""
    def f(g, etat):
        C = lambda e: [(1.21 - e, z0), (1.25 - e, z0 + 0.10), (1.25 - e, z1 - 0.10), (1.17 - e, z1), (0.0, z1 + 0.02)]
        coque([(x0, C(0.02)), (x0 + 0.05, C(0.0)), (x1 - 0.05, C(0.0)), (x1, C(0.02))], [(essieu, g.r, g.r + 0.10)] if essieu else [], n=8,
              sortes=('coffrage', 'coffrage-toit'), bouts=('coffrage', 'coffrage'), fond=0.62, plan='caisson', deux=True, pas=(2, 2))
        if essieu:
            aile(essieu, g.r, g.r + 0.10, 1.25, 0, 180, l=0.02, e=0.05, sorte='alu', plan='aile-caisson')
        for s in (1, -1):
            for i, (x, l, a, b) in enumerate(volets):
                rideau(face((x, s * 1.252, a), (-s, 0, 0), (0, 0, 1)), l, b - a, f'volet{l:.2f}-{b - a:.2f}')
            for x in np.linspace(x0 + 0.35, x1 - 0.35, 3):          # éclairage périphérique
                plaque(face((x, s * 1.236, z1 - 0.055), (-s, 0, 0), (0, -0.08 * s, 0.10)), cadre(-0.10, 0.10, -0.02, 0.02), 0.012, 'plastique', 'feu-blanc', plan='perimetre', c=0.002)
        for x in (x0 + 0.08, x1 - 0.10):
            for s in (1, -1):
                pave(repere((x, s * 1.12, z1 - 0.01)), -0.06, 0.06, -0.06, 0.06, 0.0, 0.09, 'gyro', 'gyro', plan='feu-angle')
    return f


def poupe(x, z0, z1, volet=True):
    """Face arrière : volet de la pompe ou tableau, chevrons, feux, échelle d'accès."""
    def f(g, etat):
        k = face((x - 0.002, 0.0, 0.0), (0, -1, 0), (0, 0, 1))
        if volet:
            rideau(plus(k, 0, z0 + 0.62), 0.62, z1 - z0 - 0.98, 'volet-pompe')
        plaque(plus(k, 0, z0 + 0.34), cadre(-1.16, 1.16, -0.16, 0.16), 0.008, 'plastique', 'chevron', plan='chevron', local=0, c=0.001, pas=(2, 1))
        for s in (1, -1):
            for i, c in enumerate(('feu-rouge', 'feu-orange', 'feu-blanc')):
                plaque(plus(k, s * 1.06, z0 + 0.66 + 0.15 * i), cadre(-0.07, 0.07, -0.06, 0.06, 0.015), 0.030, 'plastique', c, plan='bloc-' + c, local=0, c=0.004)
            plaque(plus(k, s * 1.02, z1 - 0.16), cadre(-0.10, 0.10, -0.045, 0.045), 0.030, 'plastique', 'gyro', plan='feu-bleu-ar', local=0, c=0.004)
        for y in (0.74, 1.00):                  # échelle vers le toit, à tribord
            barre((x - 0.09, -y, z0 + 0.55), (x - 0.09, -y, z1 + 0.10), 0.017, 'alu', 6)
        for z in np.arange(z0 + 0.65, z1 + 0.05, 0.28):
            barre((x - 0.09, -0.74, z), (x - 0.09, -1.00, z), 0.014, 'alu', 5)
        for z in (z0 + 0.60, z1 - 0.05):
            for y in (0.74, 1.00):
                barre((x - 0.09, -y, z), (x, -y, z), 0.012, 'alu', 5)
    return f


# ---------------------------------------------------------------------------
# Fourgon-pompe.


def toit_fourgon(x0, x1, z):
    """Échelle à crochets et échelle coulissante, tuyaux d'aspiration, canon à eau, mât d'éclairage, garde-corps."""
    def f(g, etat):
        for s in (1, -1):
            barre((x0 + 0.1, s * 1.08, z + 0.20), (x1 - 0.1, s * 1.08, z + 0.20), 0.018, 'alu', 6, (1, 2))
            for x in np.linspace(x0 + 0.1, x1 - 0.1, 5):
                barre((x, s * 1.08, z - 0.03), (x, s * 1.08, z + 0.20), 0.014, 'alu', 5)
        for k, (y, l) in enumerate(((0.55, 0.42), (0.55, 0.34))):   # échelle à deux plans
            h = z + 0.12 + 0.09 * k
            for e in (-l / 2, l / 2):
                poutre((x0 - 0.15 + 0.3 * k, y + e, h), (x1 - 0.2, y + e, h), 0.030, 0.075, 'alu', pas=(1, 1), plan='montant-echelle')
            for x in np.arange(x0 + 0.1, x1 - 0.3, 0.30):
                barre((x, y - l / 2, h), (x, y + l / 2, h), 0.014, 'alu', 5)
        for x in (x0 + 0.5, x1 - 0.7):
            pave(repere((x, 0.55, z)), -0.04, 0.04, -0.30, 0.30, -0.01, 0.09, 'plastique', 'plastique', plan='berceau')
        for i, y in enumerate((-0.86, -0.68)):                      # aspiraux
            tourne((x0 + 0.25, y, z + 0.10), (1, 0, 0), [(0, 0.0), (0, 0.078), (0.09, 0.078), (0.10, 0.060), (2.0, 0.060), (2.01, 0.078), (2.10, 0.078), (2.10, 0.0)], 'gomme', 12,
                   'aspiral', (3, 3))
        o = np.array((x1 - 0.75, -0.42, z))                         # canon
        tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.13), (0.05, 0.13), (0.07, 0.075), (0.30, 0.075), (0.32, 0.11), (0.40, 0.11), (0.42, 0.0)], 'laiton', 14, 'pied-canon', (1, 2))
        d = np.array((math.cos(0.30), 0, math.sin(0.30)))
        tourne(o + (0, 0, 0.36), d, [(0, 0.0), (0, 0.07), (0.35, 0.065), (0.75, 0.045), (0.76, 0.062), (0.90, 0.068), (0.90, 0.045), (0.80, 0.0)], 'laiton', 14, 'canon-eau', (2, 3))
        m = np.array((x0 + 0.65, -0.20, z))                         # mât d'éclairage replié
        pave(repere(m), -0.45, 0.35, -0.10, 0.10, 0.0, 0.12, 'plastique', 'plastique', plan='mat-replie')
        for s in (1, -1):
            pave(repere(m + (0.25, s * 0.20, 0.10)), -0.06, 0.06, -0.14, 0.14, 0.0, 0.16, 'plastique', 'feu-blanc', plan='projecteur')
    return f


def liaison(x0, x1, z0=0.62, z1=2.90):
    """Jonction sombre entre la cabine et la caisse."""
    return lambda g, etat: bloc(x0, x1, -1.12, 1.12, z0, z1, 'plastique', pas=(1, 1), plan='liaison')


# ---------------------------------------------------------------------------
# Camion-citerne feux de forêts.


def cuve_ccf(x0, x1, z0, z1):
    """Cuve à pans coupés, trappe, passerelle, lance-canon à l'arrière, coffres d'aluminium, tuyaux roulés."""
    def f(g, etat):
        C = lambda e: [(1.05 - e, z0), (1.18 - e, z0 + 0.28), (1.18 - e, z1 - 0.42), (0.74 - e, z1), (0.0, z1 + 0.02)]
        coque([(x0, C(0.10)), (x0 + 0.08, C(0.0)), (x1 - 0.08, C(0.0)), (x1, C(0.10))], [], sortes=('coffrage', 'coffrage-toit'), bouts=('coffrage', 'coffrage'), plan='cuve', deux=True,
              epaule=2, pas=(2, 2))
        for s in (1, -1):
            for x in (x0 + 0.30, x1 - 0.30):                 # frettes
                tuyau([(x, s * 1.06, z0), (x, s * 1.195, z0 + 0.28), (x, s * 1.195, z1 - 0.42), (x, s * 0.75, z1 + 0.015)], 0.020, 'alu', 5, plan='frette')
            barre((x0 + 0.1, s * 0.72, z1 + 0.42), (x1 - 0.1, s * 0.72, z1 + 0.42), 0.020, 'alu', 6, (1, 2))
            for x in np.linspace(x0 + 0.1, x1 - 0.1, 4):
                barre((x, s * 0.72, z1), (x, s * 0.72, z1 + 0.42), 0.017, 'alu', 5)
            for x, l in ((x0 + 0.62, 0.52), (x1 - 0.60, 0.50)):     # coffres bas
                pave(repere((x, s * 1.02, z0 - 0.46)), -l, l, -0.22, 0.22, 0.0, 0.48, 'alu', 'alu', 'alu', plan=f'coffre{l}', pas=(1, 1))
                rideau(face((x, s * 1.242, z0 - 0.43), (-s, 0, 0), (0, 0, 1)), l - 0.03, 0.42, f'volet-ccf{l}')
        pave(repere(), x0 + 0.1, x1 - 0.1, -0.66, 0.66, z1 + 0.015, z1 + 0.045, 'caillebotis', 'caillebotis', plan='passerelle', pas=(1, 1))
        m = (x0 + x1) / 2 + 0.35
        tourne((m, 0, z1 + 0.04), (0, 0, 1), [(0, 0.0), (0, 0.27), (0.08, 0.27), (0.08, 0.31), (0.12, 0.31), (0.16, 0.18), (0.17, 0.0)], 'coffrage-toit', 18, 'trou-homme', (1, 2))
        o = np.array((x0 + 0.55, 0.0, z1 + 0.04))
        tourne(o, (0, 0, 1), [(0, 0.0), (0, 0.14), (0.05, 0.14), (0.07, 0.07), (0.38, 0.07), (0.40, 0.11), (0.48, 0.11), (0.50, 0.0)], 'laiton', 14, 'pied-canon', (1, 2))
        d = np.array((-math.cos(0.25), 0, math.sin(0.25)))
        tourne(o + (0, 0, 0.44), d, [(0, 0.0), (0, 0.06), (0.30, 0.055), (0.60, 0.040), (0.61, 0.058), (0.74, 0.062), (0.74, 0.040), (0.66, 0.0)], 'laiton', 14, 'canon-eau', (2, 3))
        for i, y in enumerate((-0.40, 0.0, 0.40)):                  # tuyaux roulés, à l'avant de la passerelle
            c = np.array((x1 - 0.42, y, z1 + 0.22))
            a = np.linspace(0, 2 * math.pi * 3, 40)
            tuyau(np.stack([c[0] + (0.07 + 0.012 * a / 2) * np.cos(a), 0 * a + y, c[2] + (0.07 + 0.012 * a / 2) * np.sin(a)], 1), 0.030, 'toile-rouge' if i != 1 else 'toile-jaune', 5,
                  plan=f'tuyau-roule{i % 2}')
    return f


def arceau(x0, x1, zt, dz):
    """Arceau de sécurité tubulaire autour de la cabine, buttoir et treuil à l'avant."""
    def f(g, etat):
        for s in (1, -1):
            y = s * 1.31
            tuyau([(x1 + 0.20, s * 1.02, 0.92 + dz), (x1 + 0.17, s * 1.10, 1.80 + dz), (x1 - 0.02, s * 1.24, zt - 0.20), (x1 - 0.40, s * 1.18, zt + 0.12), (x0 + 0.25, s * 1.18, zt + 0.12),
                   (x0 + 0.02, y, zt - 0.10), (x0 + 0.02, y, 1.05 + dz)], 0.034, 'arceau', 7, plan='arceau', pas=(1, 2))
        for x in (x1 - 0.40, x0 + 0.25, (x0 + x1) / 2 - 0.1):
            barre((x, -1.18, zt + 0.12), (x, 1.18, zt + 0.12), 0.030, 'arceau', 7, (1, 2))
        for z in (1.02 + dz, 1.30 + dz):
            barre((x1 + 0.20, -1.03, z), (x1 + 0.20, 1.03, z), 0.030, 'arceau', 7, (1, 2))
        pave(repere((x1 + 0.10, 0, 0.55 + dz)), -0.18, 0.22, -0.95, 0.95, 0.0, 0.26, 'chassis', 'chassis', 'chassis', plan='buttoir', pas=(1, 1))
        tourne((x1 + 0.26, -0.20, 0.70 + dz), (0, 1, 0), [(0, 0.0), (0, 0.10), (0.03, 0.10), (0.04, 0.065), (0.36, 0.065), (0.37, 0.10), (0.40, 0.10), (0.40, 0.0)], 'alu', 14, 'treuil', (1, 2))
        for s in (1, -1):
            manille(np.array((x1 + 0.32, s * 0.62, 0.66 + dz)), (1, 0, 0), 0.055)
    return f


# ---------------------------------------------------------------------------
# Échelle pivotante.


def treillis(a, b, l, h, n, plan):
    """Plan d'échelle : deux montants, une lisse au-dessus, barreaux et diagonales, de `a` à `b` (dans le plan x, z)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    k = np.array((-d[2], 0, d[0]))
    L = float(np.linalg.norm(b - a))
    for s in (1, -1):
        e = np.array((0, s * l / 2, 0))
        poutre(a + e, b + e, 0.045, 0.085, 'echelle', haut=k, pas=(1, 1), plan='montant-' + plan)
        barre(a + e + k * h, b + e + k * h, 0.024, 'echelle', 6, (1, 2))
        for i in range(n):
            p, q, r = (a + e + d * L * t for t in (i / n, (i + 0.5) / n, (i + 1) / n))
            barre(p, q + k * h, 0.014, 'echelle', 4)
            barre(q + k * h, r, 0.014, 'echelle', 4)
    for x in np.arange(0.15, L, 0.32):
        barre(a + d * x - (0, l / 2, 0), a + d * x + (0, l / 2, 0), 0.015, 'echelle', 5)


def echelle(xp, z):
    """Tourelle, parc de quatre plans couchés sur la cabine, nacelle à l'avant, poste de manœuvre, vérins."""
    def f(g, etat):
        tourne((xp, 0, z - 0.02), (0, 0, 1), [(0, 0.0), (0, 0.92), (0.05, 0.94), (0.10, 0.92), (0.12, 0.70), (0.22, 0.68), (0.24, 0.0)], 'coffrage-toit', 28, 'couronne', (1, 2))
        for s in (1, -1):                       # flasques du berceau
            f_ = face((xp, s * 0.52, z + 0.18), (-s, 0, 0), (0, 0, 1))
            C = np.array([(-0.55, 0.0), (0.55, 0.0), (0.30, 0.62), (-0.40, 0.72)]) * (-s, 1)
            C = C if s < 0 else C[::-1]
            plaque(f_, C, 0.05, 'caisse-rouge', plan=f'flasque{s}', c=0.012, pas=(1, 1))
            plaque(lambda p, f_=f_: f_(np.asarray(p, float) * (-1, 1, -1)), (C * (-1, 1))[::-1], 0.02, 'caisse-rouge', plan=f'flasque-dos{s}', pas=(1, 1))
            barre((xp + 0.35, s * 0.40, z + 0.24), (xp + 1.55, s * 0.36, z + 0.62), 0.075, 'alu', 12, (1, 2))
            barre((xp + 1.55, s * 0.36, z + 0.62), (xp + 2.05, s * 0.34, z + 0.76), 0.048, 'chrome-verin', 10)
        # Du plus large, dessous, au plus étroit, tous couchés vers l'avant et légèrement descendants.
        a, b = np.array((xp - 0.55, 0, z + 0.86)), np.array((4.75, 0, 3.52))
        d = (b - a) / np.linalg.norm(b - a)
        for i, (l, h, n) in enumerate(((0.98, 0.42, 9), (0.80, 0.36, 9), (0.64, 0.30, 8), (0.50, 0.25, 8))):
            o = np.array((0, 0, 0.055 * i))
            treillis(a + d * (0.10 + 0.22 * i) + o, b - d * (0.75 - 0.25 * i) + o, l, h, n, str(i))
        # Nacelle repliée devant la cabine, ses commandes et sa lance.
        c = np.array((4.98, 0.0, 2.62))
        for z_ in (0.02, 0.55, 1.05):
            tuyau([c + (x, y, z_) for x, y in ((-0.40, -0.75), (0.34, -0.75), (0.42, -0.60), (0.42, 0.60), (0.34, 0.75), (-0.40, 0.75), (-0.40, -0.75))], 0.020, 'alu', 6, plan='lisse-nacelle', pas=(1, 2))
        for x, y in ((-0.40, -0.75), (-0.40, 0.75), (0.40, -0.70), (0.40, 0.70), (0.42, 0.0), (-0.40, 0.0)):
            barre(c + (x, y, 0.0), c + (x, y, 1.05), 0.018, 'alu', 6)
        pave(repere(c), -0.41, 0.42, -0.76, 0.76, -0.03, 0.02, 'caisse-rouge', 'caillebotis', 'caisse-rouge', plan='plancher-nacelle', pas=(1, 1))
        for u, v in (((0.425, 0, 0), (1, 0)),):
            plaque(face(c + (0.425, 0, 0.02), (0, 1, 0), (0, 0, 1)), cadre(-0.62, 0.62, 0.02, 0.50, 0.03), 0.018, 'caisse-rouge', 'bande', plan='garde-nacelle', local=0, c=0.004)
        pave(repere(c + (0.20, 0.42, 0.70)), -0.10, 0.12, -0.16, 0.16, 0.0, 0.26, 'plastique', 'plastique', plan='pupitre-nacelle')
        tourne(c + (0.46, -0.30, 0.86), (1, 0, 0.10), [(0, 0.0), (0, 0.055), (0.20, 0.050), (0.45, 0.034), (0.46, 0.050), (0.56, 0.054), (0.56, 0.035), (0.50, 0.0)], 'laiton', 12, 'canon-eau', (1, 2))
        for s in (1, -1):
            barre(b + (-0.35, s * 0.24, 0.14), c + (-0.40, s * 0.30, 0.90), 0.028, 'echelle', 6)
        # Poste de manœuvre, à bâbord de la tourelle.
        p = repere((xp - 0.10, 0.98, z + 0.06))
        pave(p, -0.42, 0.42, -0.30, 0.30, 0.0, 0.05, 'caisse-rouge', 'caillebotis', 'plastique', plan='plancher-poste', pas=(1, 1))
        pave(p, -0.36, 0.02, -0.20, 0.20, 0.30, 0.40, 'plastique', 'plastique', 'plastique', plan='assise')
        pave(p, -0.42, -0.32, -0.20, 0.20, 0.36, 0.92, 'plastique', 'plastique', 'plastique', plan='dossier')
        barre(p((-0.16, 0, 0.05)), p((-0.16, 0, 0.32)), 0.05, 'chassis', 8)
        pave(p, 0.22, 0.40, -0.26, 0.26, 0.05, 0.78, 'caisse-rouge', 'plastique', plan='pupitre', pas=(1, 1))
        tuyau([p((-0.42, 0.30, 0.05)), p((-0.42, 0.30, 0.85)), p((0.40, 0.30, 0.85)), p((0.40, 0.30, 0.05))], 0.016, 'alu', 5, plan='garde-poste')
    return f


def plateforme(x0, x1, z0, z1, essieu, volets):
    """Plateforme basse de l'échelle : coffres à volets, tôle larmée, béquilles rentrées, support de parc."""
    caisse = carrosserie_volets(x0, x1, z0, z1, essieu, volets)

    def f(g, etat):
        caisse(g, etat)
        pave(repere(), x0 + 0.05, x1 - 0.05, -1.14, 1.14, z1 + 0.015, z1 + 0.035, 'caillebotis', 'caillebotis', plan='platelage', pas=(1, 1))
        for x in (x0 + 0.62, x1 - 0.20):        # béquilles
            for s in (1, -1):
                pave(repere((x, s * 1.14, 0.42)), -0.10, 0.10, -0.10, 0.11, 0.0, 0.62, 'bande-rb', 'chassis', 'chassis', plan='bequille', pas=(1, 1))
                tourne((x, s * 1.145, 0.30), (0, 0, 1), [(0, 0.0), (0, 0.17), (0.035, 0.17), (0.05, 0.05), (0.13, 0.05), (0.13, 0.0)], 'chassis', 12, 'patin')
        for s in (1, -1):                       # support du parc derrière la cabine
            barre((x1 - 0.12, s * 0.80, z1), (x1 - 0.12, s * 0.52, 3.36), 0.045, 'caisse-rouge', 8, (1, 2))
        poutre((x1 - 0.12, -0.66, 3.36), (x1 - 0.12, 0.66, 3.36), 0.12, 0.09, 'caisse-rouge', plan='sommier', pas=(1, 1))
    return f


# ---------------------------------------------------------------------------
# Peintures.


def peindre_volet(q, flou):
    """Lames d'aluminium de 5 cm."""
    u, v, _ = q.T
    t = Toile(len(q), ALU_CLAIR * 0.92, flou)
    k = np.modf(v / 0.052 + 40)[0]
    t.eclat(0.10 * np.cos(k * 2 * math.pi) * np.clip(1 - flou / 0.05, 0, 1))
    t.trait((k - np.round(k)) * 0.052, ALU_CLAIR * 0.45, 0.003, 0.7)
    t.eclat(0.05 * bruit(q * (2, 9, 1), 7301) + 0.03 * bruit(q * 40, 7302))
    return t.c


def peindre_chevrons(q, flou):
    """Chevrons rouges et jaune fluo, ouverts vers le bas."""
    u, v, _ = q.T
    t = Toile(len(q), JAUNE_FLUO, flou)
    t.pose(np.abs(np.modf((np.abs(u) + v) / 0.24 + 40)[0] - 0.5) * 0.24 - 0.06, ROUGE_POMPIER)
    t.eclat(0.05 * bruit(q * 11, 7311))
    return t.c


def peindre_gyro(q, flou):
    t = Toile(len(q), BLEU_FEU, flou)
    t.eclat(0.22 * np.sign(np.sin((q[:, 0] + q[:, 1] + q[:, 2]) * 190)) * np.clip(1 - flou / 0.02, 0, 1) + 0.05 * bruit(q * 20, 7321))
    return t.c


def peindre_bequille(q, flou):
    t = Toile(len(q), BLANC_FR * 0.95, flou)
    t.pose(np.abs(np.modf((q[:, 0] + q[:, 1]) / 0.20 + 40)[0] - 0.5) * 0.20 - 0.05, ROUGE_POMPIER)
    t.eclat(0.08 * bruit(q * 9, 7331))
    return t.c


def coffrage(z0, mots, x, h, bande=True):
    """Dessin des flancs de la caisse : bande fluo et inscription."""
    def f(t, q):
        a, y, z = q.T
        c = np.abs(y) > 1.0
        if bande:
            t.pose(np.where(c, np.abs(z - z0) - 0.075, 9.0), JAUNE_FLUO)
            t.pose(np.where(c, np.abs(np.abs(z - z0) - 0.095) - 0.010, 9.0), BLANC_FR)
        if mots:
            _, l = texte(mots, h, ppm=300, flou=t.flou / 2)
            ecrire(t, mots, h, flancs(a, y), z, np.where(y > 0, -x, x) - l / 2, z0 + 0.17, BLANC_FR, ou=np.where(c, 1.0, 0.0), flou=t.flou / 2)
    return f


def sortes(z0, mots, x, h=0.20, bande=True):
    def f(etat, graine):
        rouge = lambda k, d=None: vieux(ROUGE_POMPIER, etat, graine + k, d, 0.8)
        return {**sortes_communes(etat, graine), 'coffrage': rouge(400, coffrage(z0, mots, x, h, bande)), 'coffrage-toit': rouge(410), 'caisse-rouge': rouge(420),
                'volet': peindre_volet, 'chevron': peindre_chevrons, 'gyro': peindre_gyro, 'bande': peindre_chevrons, 'bande-rb': peindre_bequille,
                'laiton': gris(np.array((172, 134, 66)) / 255, graine + 430, 2.0), 'gomme': gris(np.array((38, 38, 40)) / 255, graine + 431, 2.0),
                'galva': gris(METAL * 0.72, graine + 438, 2.4), 'essieu': gris(CHASSIS * 1.05, graine + 439, 2.0),
                'arceau': vieux(np.array((44, 45, 47)) / 255, etat, graine + 432), 'echelle': vieux(ALU_CLAIR * 0.96, etat, graine + 433, None, 1.0),
                'chrome-verin': gris(METAL * 1.1, graine + 434, 1.5), 'toile-rouge': gris(np.array((156, 52, 44)) / 255, graine + 435, 2.5),
                'toile-jaune': gris(np.array((190, 168, 96)) / 255, graine + 436, 2.5), 'aile': vieux(ALU_CLAIR * 0.85, etat, graine + 437)}
    return f


# ---------------------------------------------------------------------------
# Gabarits.

FOURGON_POMPE = cabine_double(3.80, 3.00, 3.10).variante(
    decor=livree(0.90, None), sortes=sortes(0.90, 'SAPEURS-POMPIERS', -0.38, 0.150), trains=[(-2.00, 1.235, 0.56)],
    extras=(equipement_cabine(3.80), gyrophares(3.05, 3.17), feux_avant(3.80), chassis(-3.7, 3.4, (-2.00,)), liaison(0.62, 0.86, 0.62, 2.95),
            carrosserie_volets(-3.78, 0.70, 0.55, 3.08, -2.00, [(-0.72, 0.54, 1.34, 2.90), (-1.95, 0.60, 1.34, 2.90), (-3.12, 0.50, 1.34, 2.90), (0.32, 0.36, 1.34, 2.90)]),
            poupe(-3.78, 0.55, 3.08), toit_fourgon(-3.6, 0.55, 3.10), arriere_remorque(-3.86, 0.50)))
RH, DZ = 0.60, 0.20
CCF = relever(cabine_double(3.42, 2.72, 3.00), DZ, RH).variante(
    decor=livree(1.16, None, dz=DZ), sortes=sortes(1.62, 'FEUX DE FORÊTS', -1.38, 0.20), trains=[(-1.70, 1.235, 0.42)], l=0.40, rj=0.27,
    extras=(equipement_cabine(3.42), gyrophares(2.60, 3.27), feux_avant(3.42, DZ), arceau(0.70, 3.42, 3.30, DZ),
            lambda g, etat: chassis_haut(-3.3, 3.0, -1.70), cuve_ccf(-3.36, 0.52, 1.36, 2.72), poupe(-3.33, 0.72, 2.36, False), arriere_remorque(-3.36, 0.78)))


def chassis_haut(x0, x1, essieu):
    """Châssis tout-terrain : longerons relevés, ponts à différentiel, ressorts, garde-boue."""
    for s in (1, -1):
        poutre((x0, s * 0.42, 1.04), (x1, s * 0.42, 1.04), 0.09, 0.28, 'chassis', pas=(1, 1), plan='longeron')
    for x in np.arange(x0 + 0.3, x1, 0.9):
        poutre((x, -0.42, 1.04), (x, 0.42, 1.04), 0.07, 0.18, 'chassis', pas=(0, 0), plan='traverse')
    for x in (essieu, 2.20):
        barre((x, -0.95, RH), (x, 0.95, RH), 0.10, 'chassis', 8)
        tourne((x - 0.2, 0, RH), (1, 0, 0), [(0, 0.0), (0.03, 0.15), (0.2, 0.24), (0.37, 0.15), (0.40, 0.0)], 'chassis', 12, 'pont')
        for s in (1, -1):
            tuyau([(x + u, s * 0.52, 0.74 + 0.14 * (abs(u) / 0.62) ** 2) for u in (-0.62, -0.3, 0, 0.3, 0.62)], 0.045, 'chassis', 6, plan='lames')
    a = np.radians(np.linspace(15, 165, 9))
    r = RH + 0.11
    for s in (1, -1):
        A = [np.array([(essieu + k * math.cos(b), s * y, RH + k * math.sin(b)) for y, k in ((0.74, r), (1.24, r), (1.255, r - 0.03), (1.24, r - 0.05), (0.74, r - 0.02), (0.74, r))]) for b in a]
        peau(A, 'garde-boue', 'plastique', (2, 3))


ECHELLE = cabine_de(4.10, 1.95, 3.02).variante(
    decor=livree(0.90, None), sortes=sortes(0.92, None, 0.0), trains=[(-2.30, 1.235, 0.56)],
    extras=(equipement_cabine(4.10), gyrophares(2.72, 3.08, 1.02), feux_avant(4.10), chassis(-4.9, 3.6, (-2.30,)),
            plateforme(-5.00, 2.00, 0.52, 1.46, -2.30, [(1.10, 0.52, 0.78, 1.32), (0.0, 0.50, 0.78, 1.32), (-1.08, 0.46, 0.78, 1.32), (-3.52, 0.46, 0.78, 1.32)]),
            echelle(-2.55, 1.50), poupe(-5.00, 0.38, 1.46, False), arriere_remorque(-5.06, 0.48)))

GABARITS = {
    'fourgon-pompe': (FOURGON_POMPE, ROUGE_POMPIER, None, None, 'FD-018-SP'),
    'camion-citerne-feux-forets': (CCF, ROUGE_POMPIER, None, None, 'EK-112-SP'),
    'echelle-pompiers': (ECHELLE, ROUGE_POMPIER, None, None, 'GC-218-SP'),
}


def neuve(nom):
    return neuve_de(nom, GABARITS)

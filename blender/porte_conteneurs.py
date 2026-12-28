# Petit porte-conteneurs de ligne, réquisitionné (E-01) : importé par flotte.py. Ne se lance pas seul.
#
# Navire d'invention, sans modèle précis : 140 m de long, 22 m de large, 8 m de tirant d'eau (type « feeder » de mille
# conteneurs, deux grues à bâbord), proportions relevées sur des photographies de navires de ce type. Coque, château et plage
# avant : cargos.py. Conteneurs aux cotes ISO ; compagnies et marques inventées.
import math
import numpy as np

from cargos import CREME, PORT, VERSIONS, Cargo, peindre_tole
from coques import *

VERSIONS['porte-conteneurs'] = dict(
    L=140.0, B=22.0, T=8.0, F=3.8, G=3.0, coque_=(30, 62, 98), pont=(112, 58, 46), nom='TREBERON', marque=(232, 232, 226), bande=(206, 98, 34),
    logis=(-56.0, -44.0, 8.0), etages=6, ancre=(5.4, .7, 2.5))
GRAINE = 1200

# Conteneurs : longueurs, largeur, hauteur, jeux de l'arrimage compris (ils se touchent : pas de jour entre eux).
QUARANTE, VINGT, LARGE, HAUT = 12.19, 6.095, 2.48, 2.605
RANGS = 8
BAIES = [5, 5, 5, 5, 4, 4, 3]           # étages, de l'arrière à l'avant
ESPACES = [.95, 3.0, .95, .95, 3.0, .95]
PREMIERE = -41.3
COTE40, COTE20, PORTES, BOUT, TOIT40, TOIT20, MACHINE = range(7)

# Compagnie : couleur, marque, sa couleur, hauteur des lettres, préfixe ; sans marque : loueurs.
LIVREES = [
    ((138, 52, 38), 'GALERNE', (224, 218, 206), 1.15, 'GLRU'), ((34, 66, 112), 'SUROIT', (226, 228, 226), 1.35, 'SRTU'),
    ((196, 92, 36), 'CORMORAN', (238, 234, 224), 1.0, 'CMRU'), ((206, 208, 204), 'ALIZE', (36, 84, 138), 1.3, 'ALZU'),
    ((52, 98, 74), 'ESTRAN', (226, 226, 214), 1.2, 'ESTU'), ((112, 116, 118), '', (30, 32, 34), .5, 'KRNU'),
    ((102, 42, 40), '', (220, 214, 200), .5, 'BRSU'), ((60, 122, 148), 'GOELAND', (236, 238, 236), 1.1, 'GOEU'),
    ((184, 152, 58), 'NOROIT', (44, 46, 50), 1.2, 'NRTU'), ((44, 48, 56), 'TRAMONTANE', (214, 98, 40), .95, 'TRMU'),
    ((150, 74, 48), '', (228, 222, 210), .5, 'PNFU'), ((214, 216, 212), 'BRISANT', (166, 40, 38), 1.0, 'BRIU'),
]
FROID = (3, 11)                         # frigorifiques : un bout porte la machine
FREQUENCES = np.array([12, 13, 9, 7, 9, 10, 11, 8, 6, 8, 11, 5]) / 109


def face(genre, livree, coins, sens, l, h, sombre=False, pas=(1, 1)):
    """Face d'un conteneur : `coins` = bas gauche, bas droit, haut droit, haut gauche, vus de dehors ; toutes celles d'un même
    genre et d'une même livrée partagent leur peinture. q = (abscisse, hauteur, 100 × livrée + genre, 0,5 de plus dans l'ombre)."""
    a, b, c, d = coins
    k = 100 * livree + genre + (.5 if sombre else 0)
    nappe([[a, b], [d, c]], [[(0, 0), (l, 0)], [(0, h), (l, h)]], f'boite-{k}', 'conteneur', sens, pas,
          q=np.array([[(0, 0, k), (l, 0, k)], [(0, h, k), (l, h, k)]], float), densite=.62 if sombre else .8 if genre in (TOIT40, TOIT20) else 1.0)


def conteneur(x0, l, y0, z0, livree, faces, retourne=False, sombres=(True, True)):
    """`faces` : visibles parmi « b » bâbord, « t » tribord, « a » avant, « r » arrière, « h » dessus."""
    x1, y1, z1 = x0 + l, y0 + LARGE, z0 + HAUT
    long = l > 7
    if 't' in faces:
        face(COTE40 if long else COTE20, livree, ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), (0, -1, 0), l, HAUT)
    if 'b' in faces:
        face(COTE40 if long else COTE20, livree, ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), (0, 1, 0), l, HAUT)
    if 'h' in faces:
        face(TOIT40 if long else TOIT20, livree, ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), (0, 0, 1), l, LARGE)
    autre = MACHINE if livree in FROID else BOUT
    if 'a' in faces:
        face(autre if retourne else PORTES, livree, ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), (1, 0, 0), LARGE, HAUT, sombres[0])
    if 'r' in faces:
        face(PORTES if retourne else autre, livree, ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), (-1, 0, 0), LARGE, HAUT, sombres[1])


def citerne(x0, y0, z0):
    """Conteneur-citerne de 20 pieds : cadre, cuve, passerelle."""
    x1, y1, z1, r = x0 + VINGT, y0 + LARGE, z0 + HAUT, .075
    C = [(x, y) for x in (x0 + r, x1 - r) for y in (y0 + r, y1 - r)]
    for x, y in C:
        barre((x, y, z0), (x, y, z1), r * 1.3, 'cadre', 4, pas=(1, 1))
    for z in (z0 + r, z1 - r):
        for y in (y0 + r, y1 - r):
            barre((x0, y, z), (x1, y, z), r, 'cadre', 4)
        for x in (x0 + r, x1 - r):
            barre((x, y0, z), (x, y1, z), r, 'cadre', 4)
    for x, s in ((x0 + r, 1), (x1 - r, -1)):
        for y, t in ((y0 + r, 1), (y1 - r, -1)):
            barre((x, y, z0 + .1), (x, y + t * .9, z0 + .62), r * .8, 'cadre', 4)
            barre((x, y, z0 + 1.0), (x + s * 1.5, y, z0 + .1), r * .7, 'cadre', 4)
    m, zc = (y0 + y1) / 2, z0 + 1.3
    t = np.linspace(-math.pi / 2, 1.5 * math.pi, 17)
    prof = [(.12, 0), (.16, .6), (.34, .95), (.6, 1.08), (VINGT - .6, 1.08), (VINGT - .34, .95), (VINGT - .16, .6), (VINGT - .12, 0)]
    A = np.array([np.stack([0 * t + x0 + x, m + a * np.cos(t), zc + a * np.sin(t)], 1) for x, a in prof])
    nappe(A, [[(x, 1.08 * w) for w in t] for x in cumul([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof, prof[1:])])], 'cuve', 'cuve',
          np.array([(x0 + min(max(x, .8), VINGT - .8), m, zc) for x, _ in prof]), (1, 2), q=A - (x0, m, z0))
    bloc(x0 + .5, x1 - .5, m - .25, m + .25, z0 + 2.4, z0 + 2.46, 'cadre', densite=.5, pas=(0, 0))
    barre((x0 + 3.0, m, zc + 1.0), (x0 + 3.0, m, zc + 1.2), .28, 'cadre', 12)


class PorteConteneurs(Cargo):
    def __init__(self):
        super().__init__('porte-conteneurs')
        self.pile = self.F + 2.62       # bas des conteneurs
        x, self.debuts = PREMIERE, []
        for e in [*ESPACES, 0]:
            self.debuts.append(x)
            x += QUARANTE + e

    # -----------------------------------------------------------------------
    # Pont : panneaux, épontilles, passerelles de saisissage.

    def panneaux(self):
        F, z = self.F, self.pile
        for i, x in enumerate(self.debuts):
            y = 7.35
            bloc(x + .3, x + QUARANTE - .3, -y, y, F, F + 1.75, 'hiloire', 'pont', densite=.7)
            for a, b in ((-y - .12, -.04), (.04, y + .12)):
                bloc(x + .1, x + QUARANTE - .1, a, b, F + 1.8, z - .06, 'panneau', 'panneau-dessus', dessous='panneau', densite=.7, plan='panneau')
            for s in (-1, 1):
                L = float(self.c.livet(x + QUARANTE)[0])
                for u in (x + .25, x + VINGT, x + QUARANTE - .25):       # épontilles des rangées du bord
                    bloc(u - .22, u + .22, s * 9.55 - .22, s * 9.55 + .22, F, z - .3, 'cloison', plan='epontille', densite=.5, pas=(1, 1))
                bloc(x, x + QUARANTE, *sorted((s * 7.5, s * 9.9)), z - .3, z - .03, 'cloison', dessous='cloison', plan='sommier', densite=.5)
                assert L > 9.9, (i, L)
                for u in (x + 1.6, x + 4.4, x + 8.4, x + 10.8):
                    bloc(u - .3, u + .3, s * 7.75 - .2, s * 7.75 + .2, F, F + 1.1, 'apparaux', plan='taquet', densite=.5, pas=(0, 0))
        for i, e in enumerate(ESPACES):                         # passavants entre les baies
            x0 = self.debuts[i] + QUARANTE
            bloc(x0 + .12, x0 + e - .12, -9.8, 9.8, z - .2, z - .08, 'cloison', 'grille', dessous='cloison', densite=.5)
            for s in (-1, 1):
                garde([(x0 + .15, s * 9.75, z - .08), (x0 + e - .15, s * 9.75, z - .08)], ecart=.8)
                for k in np.arange(F + .3, z - .1, .42):
                    barre((x0 + e / 2 - .22, s * 9.85, k), (x0 + e / 2 + .22, s * 9.85, k), .03, 'cloison')
                for d in (-.22, .22):
                    barre((x0 + e / 2 + d, s * 9.85, F), (x0 + e / 2 + d, s * 9.85, z + .9), .035, 'cloison')
        for s in (-1, 1):                                       # tuyautages du bord
            for k in range(2):
                tuyau([(PREMIERE - 4, s * (8.35 + .45 * k), F + .4), (self.gaillard - 6.5, s * (8.35 + .45 * k), F + .4)], .11, 'tube', 6, (1, 3))

    def charger(self):
        """Arrime les conteneurs ; seules les faces visibles sont dessinées."""
        r = np.random.default_rng(29)
        with atelier():                 # chaque peinture cuite sur une boîte seule, à l'écart
            for v in range(len(LIVREES)):
                for k, l in enumerate((QUARANTE, VINGT)):
                    conteneur(-60 + 16 * k, l, 200 + 9 * v, 60, v, 'btarh', False, (False, False))
                conteneur(0, VINGT, 200 + 9 * v, 60, v, 'ar', False, (True, True))
        for i, x in enumerate(self.debuts):
            n = np.full(RANGS, BAIES[i])
            n[r.integers(0, RANGS, 2)] -= 1
            if i == 3:
                n[2:5] = (3, 2, 2)
            if i == 6:
                n[[0, 7]] = 2
            cuves = (3, 4) if i == 5 else ()                    # rangées coiffées de citernes, qui ne cachent rien
            n = [0, *n, 0]
            plein = [k - (j in cuves) for j, k in enumerate(n)]
            ouvert = (i == len(self.debuts) - 1 or ESPACES[i] > 2, i == 0 or ESPACES[i - 1] > 2)
            avant = None
            for j in range(RANGS):
                y = (j - RANGS / 2) * LARGE
                for t in range(n[j + 1]):
                    v = avant if avant is not None and r.random() < .3 else int(r.choice(len(LIVREES), p=FREQUENCES))
                    avant = v
                    z = self.pile + t * HAUT
                    f = ('t' if t >= plein[j] else '') + ('b' if t >= plein[j + 2] else '') + ('h' if t == plein[j + 1] - 1 else '')
                    haut = t == n[j + 1] - 1
                    s = (not ouvert[0] and not haut, not ouvert[1] and not haut)
                    vingt = (i + j) % 3 == 1 if i < 5 else j % 2 == 0
                    if j + 1 in cuves and haut:
                        citerne(x, y, z); citerne(x + QUARANTE - VINGT, y, z)
                    elif vingt:
                        w = int(r.choice(len(LIVREES), p=FREQUENCES))
                        conteneur(x, VINGT, y, z, v, f + 'r' + ('a' if haut else ''), bool(r.integers(2)), (True, s[1]))
                        conteneur(x + QUARANTE - VINGT, VINGT, y, z, w, f + 'a' + ('r' if haut else ''), bool(r.integers(2)), (s[0], True))
                    else:
                        conteneur(x, QUARANTE, y, z, v, f + 'ar', bool(r.integers(2)), s)
                # Barres de saisissage, en croix, aux bouts dégagés et sur les rangées du bord.
                for bout, u, libre in ((1, x + QUARANTE + .03, ouvert[0]), (-1, x - .03, ouvert[1])):
                    if n[j + 1] > 1 and (libre or j in (0, RANGS - 1)):
                        z = self.pile
                        for a, b in ((.12, LARGE - .12), (LARGE - .12, .12)):
                            barre((u + bout * .22, y + a, z - .05), (u, y + b, z + HAUT * (1.98 if libre else 1.0)), .022, 'acier')

    def grue_de_bord(self, x, portee):
        """Grue de pont à bâbord, flèche couchée vers l'avant au-dessus des conteneurs, sur son chandelier."""
        F, y = self.F, 9.0
        h = F + 18.4
        bloc(x - 1.35, x + 1.35, y - 1.5, y + 1.5, F, F + 2.4, 'grue-pied', 'grue', densite=.8)
        barre((x, y, F + 2.3), (x, y, h), 1.12, 'grue', 20, pas=(1, 3))
        barre((x, y, h - .1), (x, y, h + .45), 1.5, 'noire', 20, pas=(1, 3))
        k = lambda d, w: [(x - 1.75 * d, y - w), (x + 1.55 * d, y - w), (x + 1.55 * d, y + w), (x - 1.75 * d, y + w)]
        loft([(h + .45, k(1, 1.55)), (h + 3.9, k(1, 1.55)), (h + 7.0, k(.55, 1.0))], 'grue-corps', 'grue', dessous='grue')
        bloc(x + 1.5, x + 3.0, y - 1.6, y + .1, h + 1.7, h + 3.9, 'cabine', 'grue', dessous='grue')
        for z in np.arange(F + 2.6, h - .3, .5):
            barre((x - 1.2, y - .25, z), (x - 1.2, y + .25, z), .03, 'grue')
        garde([(p, q, h + .45) for p, q in octogone(x, y, 1.95)], h=1.0, ferme=True)
        loft([(h + .3, octogone(x, y, 1.5)), (h + .45, octogone(x, y, 2.0))], 'grue', 'grille', dessous='grue', densite=.5)
        p, t = np.array([x + 1.4, y + .55, h + 1.0]), np.array([x + portee, y + .55, h + 1.35])
        d = (t - p) / np.linalg.norm(t - p)
        for s in (-1, 1):
            poutre(p + (0, s * .72, 0), t + (0, s * .36, 0), .34, .78, 'fleche', densite=.8)
            for e in (.2, .5):
                barre((x - .2, y + .3 + s * e, h + 6.9), t + (0, s * e * .6, .4), .028, 'noire')
        for l in np.linspace(2.5, portee - 5, 7):
            w = .72 - .36 * l / portee
            barre(p + d * l + (0, -w, 0), p + d * l + (0, w, 0), .12, 'grue', 6)
        barre(t - (0, .42, 0), t + (0, .42, 0), .42, 'noire', 14)
        barre(t, t - (0, 0, 1.4), .035, 'noire')
        bloc(t[0] - .35, t[0] + .35, y + .25, y + .85, t[2] - 2.3, t[2] - 1.4, 'crochet', densite=.5, pas=(0, 0))
        m = x + portee - 1.6                                    # chandelier de la flèche
        for s in (-1, 1):
            barre((m, y + .55 + s * .45, F), (m, y + .55 + s * .45, h + 1.7), .14, 'grue', 8, pas=(1, 4))
        barre((m, y - .1, h + .82), (m, y + 1.2, h + .82), .16, 'grue', 6)
        for z in np.arange(F + 3, h, 3.0):
            barre((m, y + .1, z), (m, y + 1.0, z + 1.4), .06, 'grue')

    def brise_lames(self):
        """Pavois en chevron devant la première baie, sur le gaillard."""
        z, g = self.haut - 1.0, self.gaillard + .6
        for s in (-1, 1):
            a, b = (g + 2.2, 0.0), (g, s * 8.6)
            for k in (1, -1):
                P = np.array([[(*a, z), (*b, z)], [(a[0] + .5, a[1], z + 2.3), (b[0] + .5, b[1], z + 2.3)]]) + (k * .04, 0, 0)
                nappe(P, [[(0, 0), (8.9, 0)], [(0, 2.35), (8.9, 2.35)]], plan_neuf('brise-lames'), 'interieur', (k, 0, 0), densite=.8)
            e = np.array((.04, 0, 0))                           # tranches du haut et du bout
            h0, h1, b0 = np.array((a[0] + .5, a[1], z + 2.3)), np.array((b[0] + .5, b[1], z + 2.3)), np.array((*b, z))
            quad(h0 - e, h1 - e, h1 + e, h0 + e, (0, 0, 1), 'interieur', pas=(0, 0), densite=.5)
            quad(b0 - e, b0 + e, h1 + e, h1 - e, (0, s, 0), 'interieur', pas=(0, 0), densite=.5)
            for t in np.linspace(.12, .95, 5):
                p = np.array([a[0] + (b[0] - a[0]) * t, b[1] * t, z])
                barre(p - (1.2, 0, 0), p + (.35, 0, 1.7), .07, 'interieur', 4)

    # -----------------------------------------------------------------------
    # Peinture.

    def peindre_tableau(self, couleur, marque, bas, rouge, g):
        def f(q, flou):
            x, y, z = q.T
            t = Toile(len(q), couleur, flou)
            toles_soudees(t, y + 60, z, g + 3, 3.2, 9.0)
            vieillir(t, q, g + 4); coulures(t, y, z, g + 5, 1.0, rouille=1.6)
            inscrire_droit(t, self.nom, .8, -y, z, self.F - 1.15, marque)
            inscrire_droit(t, PORT, .5, -y, z, self.F - 1.95, marque)
            for s in (-1, 1):
                ouverture(t, boite(s * y, z, self.b * .6, self.b * .6 + .9, self.F - 1.2, self.F - .5, .2), 'trou', y, z)
            t.pose(z - bas, rouge)
            return t.c
        return f

    def peintres(self):
        P, g, F = super().peintres(), GRAINE, self.F
        pont = np.array(self.pont) / 255

        def compagnie(peintre, cote):
            """Le flanc de cargos.py, et le nom de la compagnie au milieu."""
            def f(q, flou):
                t = Toile(len(q), NOIR, flou)
                t.c = np.asarray(peintre(q, flou), np.float32)
                p = .92 * np.clip(1.1 + .7 * bruit(q * np.array((.9, 1, 2.5)), g + 9), 0, 1)
                inscrire(t, cote, 'SUROIT LIGNES', 1.65, q[:, 0], q[:, 2], -25.5, 1.85, np.array(self.marque) / 255, ou=p)
                return t.c
            return f
        h = F + 18.4
        P.update({
            'babord': compagnie(P['babord'], BABORD), 'tribord': compagnie(P['tribord'], TRIBORD),
            'conteneur': peindre_conteneur, 'cadre': gris(np.array((62, 92, 118)) / 255, g + 11, 2.0), 'cuve': peindre_cuve,
            'acier': gris(np.array((118, 112, 104)) / 255, g + 13, 2.0), 'grue-pied': peindre_tole(CREME, g + 15),
            'grue-corps': murs(g + 17, [('grille', p, .7, 2.3, h + 1.2, h + 2.8) for p in (0, 2)] + [('porte', 3, 1.1, 1.95, h + .6, h + 2.5)], CREME, rouille=1.4),
            'cabine': murs(g + 19, vitres=[((0, 1, 2, 3), h + 2.45, h + 3.7, .8)], base=CREME), 'grille': peindre_caillebotis,
            'panneau-dessus': peindre_tole(pont * 1.15, g + 21),
        })
        return P


def peindre_caillebotis(q, flou):
    x, y, _ = q.T
    t = Toile(len(q), np.array((104, 104, 100)) / 255, flou)
    t.eclat(.1 * np.sin(x * 2 * math.pi / .16) + .06 * bruit(q * 2.0, GRAINE + 31))
    t.trait((y / 1.0 - np.round(y)) * 1.0, NOIR, l=.03, force=.4)
    rouiller(t, np.clip(bruit(q * .8, GRAINE + 32) - .3, 0, 1))
    return t.c


def peindre_cuve(q, flou):
    x, y, z = q.T
    t = Toile(len(q), np.array((186, 190, 188)) / 255, flou)
    t.eclat(.05 * bruit(q * 1.5, GRAINE + 33) + .03 * bruit(q * 6.0, GRAINE + 34))
    for c in (1.2, VINGT / 2, VINGT - 1.2):
        t.trait(x - c, JOINT, l=.03, force=.6)
    coulures(t, x, z, GRAINE + 35, 1.4)
    ecrire(t, 'KERVAL', .5, np.where(y < 0, x, VINGT - x), z, 1.9, 1.15, np.array((40, 76, 128)) / 255, ou=np.abs(y) > .5)
    return t.c


def peindre_conteneur(q, flou):
    """Conteneurs de toutes les livrées, rangés par le troisième nombre de `face`."""
    a, z, code = q.T
    livree, genre = np.floor(code / 100).astype(int), np.floor(code % 100).astype(int)
    sombre = code % 1 > .25
    couleurs = np.array([l[0] for l in LIVREES], np.float32) / 255
    t = Toile(len(q), NOIR, flou)
    t.c = couleurs[livree].copy()
    l = np.array([QUARANTE, VINGT, LARGE, LARGE, QUARANTE, VINGT, LARGE])[genre]
    toit = (genre == TOIT40) | (genre == TOIT20)
    H = np.where(toit, LARGE, HAUT)
    p = np.stack([a + 13.7 * genre, z, 3.1 * livree], 1)
    # Peinture passée, inégale.
    m = t.c.mean(1, keepdims=True)
    t.c += (m + .05 - t.c) * np.clip(.16 + .16 * bruit(p * .5, GRAINE + 41), 0, .4)[:, None].astype(np.float32)
    t.eclat(.07 * bruit(p * .7, GRAINE + 42) + .04 * bruit(p * 5.0, GRAINE + 43))
    # Tôle ondulée : flanc clair, creux, flanc sombre ; plus douce sur le toit et les frigorifiques.
    dedans = np.minimum(np.minimum(a - .13, l - .13 - a), np.minimum(z - np.where(toit, .08, .17), H - .1 - z))
    lisse = np.isin(livree, FROID)
    o = (a / np.where(toit, .36, .278)) % 1
    relief = np.where(o < .34, .05, np.where(o < .5, -.2, np.where(o < .84, -.08, .13)))
    k = np.where(lisse, .22, np.where(toit, .5, 1.0)) * (genre != PORTES) * (genre != MACHINE) * (dedans > 0)
    t.eclat(relief * k)
    # Marque et numéros, sur les longs pans et les portes.
    usure = .9 * np.clip(1.15 + .8 * bruit(p * np.array((2.0, 3.0, 1)), GRAINE + 44), .15, 1)
    for i, (_, nom, encre, h, prefixe) in enumerate(LIVREES):
        ici = np.flatnonzero((livree == i) & ((genre == COTE40) | (genre == COTE20) | (genre == PORTES)))
        if not len(ici):
            continue
        s, u, w, g, k = Toile(1, NOIR, flou), a[ici], z[ici], genre[ici], usure[ici]
        s.c, encre, numero = t.c[ici], np.array(encre) / 255, f'{prefixe} {204817 + 91733 * i % 700000}'
        for cote, long in ((COTE40, QUARANTE), (COTE20, VINGT)):
            if nom:
                f = h if cote == COTE40 else h * .62
                _, larg = texte(nom, f, ppm=60, flou=.02)
                ecrire(s, nom, f, u, w, (long - larg) / 2 - (1.6 if cote == COTE40 else 0), 1.32 - f / 2, encre, ou=(g == cote) * k)
            ecrire(s, numero, .2, u, w, long - 2.35, 2.12, encre, ou=(g == cote) * .9)
            ecrire(s, '45G1' if cote == COTE40 else '22G1', .17, u, w, long - 1.0, 1.84, encre, ou=(g == cote) * .9)
        ecrire(s, numero, .15, u, w, 1.3, 2.2, encre, ou=(g == PORTES) * .9)
        if nom:
            ecrire(s, nom, .24, u, w, .22, 1.72, encre, ou=(g == PORTES) * .85)
        t.c[ici] = s.c
    # Portes : deux battants, quatre crémones, leurs poignées, panneaux en creux.
    porte = genre == PORTES
    d = lambda e: np.where(porte, e, 9.0)
    t.trait(d(a - LARGE / 2), NOIR, l=.025, force=.9)
    t.trait(d(np.where(dedans > -.05, (z / .56 - np.round(z / .56)) * .56, 9.0)), NOIR, l=.03, force=.3)
    for c in (.38, .92, LARGE - .92, LARGE - .38):
        t.trait(d(np.where(dedans > -.03, a - c - .035, 9.0)), NOIR, l=.02, force=.4)
        t.trait(d(np.where(dedans > -.03, a - c, 9.0)), METAL * .95, l=.024, force=.8)
        t.pose(d(boite(a, z, c - .02, c + .32, .98, 1.05)), METAL * .8, .85)
        for w in (.4, 1.5, 2.2):
            t.pose(d(boite(a, z, c - .07, c + .07, w - .05, w + .05)), NOIR * 1.8, .6)
    # Machine frigorifique : ventilateurs, évaporateur, coffret.
    m = lambda e: np.where(genre == MACHINE, e, 9.0)
    t.pose(m(boite(a, z, .22, LARGE - .22, .3, 1.32, .04)), np.array((78, 82, 84)) / 255)
    t.trait(m(np.where(boite(a, z, .28, LARGE - .28, .36, 1.26) < 0, (z / .09 - np.round(z / .09)) * .09, 9.0)), NOIR, l=.02, force=.5)
    t.pose(m(np.hypot(a - .85, z - .8) - .4), NOIR * 1.2)
    t.trait(m(np.hypot(a - .85, z - .8) - .22), METAL * .7, l=.02, force=.7)
    t.pose(m(boite(a, z, 1.5, 2.1, .5, 1.12, .03)), np.array((196, 200, 198)) / 255)
    for c in (.75, LARGE - .75):
        t.pose(m(np.hypot(a - c, z - 1.95) - .33), NOIR * 1.5)
        t.trait(m(np.hypot(a - c, z - 1.95) - .33), METAL * .8, l=.03, force=.8)
    # Cadre, coins moulés, fourreaux.
    t.eclat(np.where(dedans < 0, -.1, 0))
    t.trait(np.where(genre == MACHINE, 9.0, dedans), NOIR, l=.018, force=.45)
    c = np.maximum(np.minimum(a, l - a) - .17, np.minimum(z, H - z) - .12)
    t.pose(c, t.c.mean(0) * .4 + np.array((90, 88, 84), np.float32) / 255 * .6, .5)
    t.pose(np.maximum(np.minimum(np.abs(a - .085), np.abs(l - .085 - a)) - .04, np.abs(np.minimum(z, H - z) - .06) - .03), NOIR * .8, .8)
    # Coulures, rouille aux arêtes et aux chocs, poussière du toit.
    mur = ~toit
    coulures(t, p[:, 0], z, GRAINE + 45, 1.1, ou=mur * 1.0, rouille=.6)
    n = bruit(p * np.array((2.6, 2.6, 1)), GRAINE + 46) + .55 * bruit(p * np.array((9.0, 9.0, 1)), GRAINE + 47)
    bord = np.exp(-np.clip(np.minimum(np.minimum(a, l - a), np.minimum(z, H - z)), 0, 9) / .16)
    rouiller(t, np.clip((n + .5 * bord - 1.0) * 3.0, 0, 1) * .85)
    t.c += (np.array((132, 124, 112), np.float32) / 255 - t.c) * (toit * np.clip(.18 + .3 * bruit(p * .8, GRAINE + 48), 0, .5))[:, None].astype(np.float32)
    # Entre deux baies, l'ombre des voisins.
    t.c *= np.where(sombre, .5, 1.0)[:, None].astype(np.float32)
    return t.c


def porte_conteneurs():
    n = PorteConteneurs()
    n.coque(); n.chateau(); n.plage_avant(); n.panneaux(); n.charger(); n.brise_lames()
    for i in (1, 4):
        n.grue_de_bord(n.debuts[i] + QUARANTE + ESPACES[i] / 2, ESPACES[i] / 2 + 2 * QUARANTE + ESPACES[i + 1] + 2.1)
    return n.peintres()

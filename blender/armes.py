# Armes et matériel portés (E-01) : importé par tenues.py. Chaque fonction pose ses pièces dans un corps, sur l'os
# « arme », et rend sa tenue : prise de la main droite, prise de la gauche, épaule, œil. Origine au sommet de la
# poignée, canon vers +X, haut +Z ; cotes publiques, le reste approché.
from corps import *

NOIR, ACIER, POLYMERE, SABLE, VERT, BOIS = 'sombre', 'acier', 'polymere', 'sable', 'vert', 'bois'
SORTES = {NOIR: uni('232527', 0.15), ACIER: uni('3c4043', 0.15), POLYMERE: uni('2c2d2c', 0.12), SABLE: uni('8c7a58', 0.10),
          VERT: uni('4b5236', 0.12), BOIS: uni('6b452a', 0.2), 'verre': uni('1a2c3c', 0.05), 'laiton': uni('a8812f', 0.15),
          'rouge': uni('9a2620', 0.1), 'jaune': uni('c09a28', 0.1), 'toile': uni('5d6044', 0.15), 'gris': uni('8b8f8e', 0.1)}
X, Y, Z = np.eye(3)


class Arme:
    """Pose des pièces rigides sur l'os « arme » (ou un autre, avec sa position et sa rotation)."""

    def __init__(self, corps, os_='arme', o=(0, 0, 0), R=None):
        self.c, self.os, self.o, self.R = corps, os_, np.asarray(o, float), np.eye(3) if R is None else R

    def pose(self, m, sorte, angle=60):
        self.c.ajouter(m[0] @ self.R.T + self.o, m[1], SORTES[sorte] if isinstance(sorte, str) else sorte, self.os, angle)

    def pave(self, x0, x1, y, z0, z1, sorte, ch=0.0, R=None, pointe=1.0):
        """Pavé de x0 à x1, de demi-largeur y (ou (y0, y1)), de z0 à z1."""
        y0, y1 = (-y, y) if np.isscalar(y) else y
        self.pose(pave(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), R, ch, pointe), sorte)

    def cyl(self, a, b, r, sorte, n=8, r2=None):
        self.pose(fil((a, b), (r, r if r2 is None else r2), n), sorte, 65)

    def fil(self, pts, r, sorte, n=6):
        self.pose(fil(pts, r, n), sorte, 100)

    def profil(self, pts, y, sorte):
        """Plaque de demi-épaisseur y découpée selon un contour convexe ou non (x, z)."""
        q = np.asarray(pts, float)
        n = len(q)
        P = np.concatenate([np.stack((q[:, 0], np.full(n, s * y), q[:, 1]), 1) for s in (-1, 1)])
        tri = np.array(mathutils.geometry.tessellate_polygon([[mathutils.Vector((a, b, 0)) for a, b in q]]))
        j = np.arange(n)
        F = np.vstack((tri, tri[:, ::-1] + n, np.stack((j, (j + 1) % n, (j + 1) % n + n), 1), np.stack((j, (j + 1) % n + n, j + n), 1)))
        a, b, c = (P[F[:, k]] for k in range(3))
        self.pose((P, F if np.einsum('ij,ij->', a, np.cross(b, c)) > 0 else F[:, ::-1]), sorte, 30)


def poignee(a, x=0.0, z=0.0, sorte=NOIR, L=0.095):
    a.profil([(x + 0.018, z + 0.004), (x - 0.030, z + 0.004), (x - 0.030 - L * 0.36, z - L), (x + 0.004 - L * 0.36, z - L - 0.004)], 0.013, sorte)


def chargeur(a, x, L, courbe=0.03, sorte=POLYMERE, y=0.012, l=0.030):
    """Chargeur courbe : x du puits, longueur, flèche vers l'avant."""
    t = np.linspace(0, 1, 4)
    av = [(x + l + courbe * k * k, 0.004 - L * k) for k in t]
    ar = [(x - l + courbe * k * k, 0.004 - L * k * 0.97) for k in t]
    a.profil(av + ar[::-1], y, sorte)


def rail(a, x0, x1, z, sorte=NOIR, pas=0.035):
    a.pave(x0, x1, 0.011, z, z + 0.007, sorte)
    for k in np.arange(x0 + pas / 2, x1 - 0.004, pas):
        a.pave(k - 0.006, k + 0.006, 0.013, z + 0.006, z + 0.011, sorte)


def viseur(a, x, z, sorte=NOIR):
    """Viseur point rouge fermé."""
    a.pave(x - 0.028, x + 0.028, 0.016, z, z + 0.016, sorte)
    a.cyl((x - 0.042, 0, z + 0.036), (x + 0.042, 0, z + 0.036), 0.024, sorte, 10)
    a.cyl((x - 0.044, 0, z + 0.036), (x + 0.044, 0, z + 0.036), 0.018, 'verre', 8)
    a.pave(x - 0.012, x + 0.010, (0.015, 0.032), z + 0.026, z + 0.046, sorte)


def lunette(a, x, z, L=0.30, r=0.017, sorte=NOIR):
    a.fil([(x - L / 2, 0, z), (x - L * 0.30, 0, z), (x - L * 0.24, 0, z), (x + L * 0.20, 0, z), (x + L * 0.30, 0, z), (x + L / 2, 0, z)],
          (r * 1.35, r * 1.35, r, r, r * 1.65, r * 1.65), sorte, 10)
    a.cyl((x - L / 2 - 0.001, 0, z), (x + L / 2 + 0.001, 0, z), r * 1.15, 'verre', 8)
    a.cyl((x, -0.028, z + 0.004), (x, 0.0, z + 0.030), 0.011, sorte, 6)
    for k in (-0.05, 0.05):
        a.pave(x + k - 0.008, x + k + 0.008, 0.013, z - r - 0.022, z - r * 0.4, sorte)


def bipied(a, x, z, L=0.24, ouvert=False, sorte=NOIR):
    for s in (1, -1):
        if ouvert:
            a.fil([(x, s * 0.018, z), (x + 0.03, s * 0.11, z - L)], 0.006, sorte, 5)
        else:
            a.fil([(x, s * 0.024, z), (x + L, s * 0.026, z - 0.008)], 0.006, sorte, 5)


def canon(a, x0, x1, z, r, cache=0.05, sorte=NOIR):
    a.cyl((x0, 0, z), (x1 - cache, 0, z), r, sorte)
    a.cyl((x1 - cache, 0, z), (x1, 0, z), r * 1.45, sorte)


def hk416(a, lg=False, silencieux=False, optique='viseur', couleur=NOIR, garde=0.235):
    """HK416F : crosse réglable, garde-main à rails, poignée avant, viseur ; 0,90 m."""
    z = 0.062
    a.profil([(-0.175, 0.078), (-0.300, 0.080), (-0.306, -0.052), (-0.282, -0.054), (-0.250, 0.010), (-0.175, 0.030)], 0.019, couleur)
    a.cyl((-0.18, 0, z - 0.004), (-0.04, 0, z - 0.004), 0.014, ACIER)
    a.profil([(-0.052, 0.046), (-0.050, 0.004), (0.045, 0.0), (0.050, -0.020), (0.118, -0.020), (0.122, 0.044)], 0.017, couleur)
    a.pave(-0.052, 0.140, 0.018, 0.042, 0.086, couleur, 0.005)
    poignee(a, sorte=couleur)
    a.fil([(0.018, 0, 0.0), (0.022, 0, -0.026), (0.046, 0, -0.027), (0.050, 0, -0.012)], 0.0032, couleur, 4)
    chargeur(a, 0.084, 0.165)
    a.pave(0.140, 0.140 + garde, 0.024, 0.034, 0.086, couleur, 0.009)
    rail(a, -0.045, 0.135 + garde, 0.086, couleur, 0.040)
    a.pave(0.155, 0.125 + garde, (0.023, 0.031), 0.052, 0.068, couleur)
    a.pave(0.155, 0.125 + garde, (-0.031, -0.023), 0.052, 0.068, couleur)
    canon(a, 0.14 + garde, 0.595, z, 0.0085)
    a.pave(0.10 + garde, 0.118 + garde, 0.009, 0.094, 0.128, couleur)       # guidon rabattable
    if silencieux:
        a.cyl((0.50, 0, z), (0.70, 0, z), 0.019, SABLE if couleur == SABLE else ACIER, 10)
    if optique == 'viseur':
        viseur(a, 0.045, 0.096)
    else:
        lunette(a, 0.055, 0.138, 0.22, 0.015)
    if lg:
        a.cyl((0.165, 0, 0.004), (0.40, 0, 0.004), 0.024, ACIER, 10)
        a.pave(0.14, 0.24, 0.022, -0.014, 0.034, couleur, 0.006)
        gauche = (0.27, 0, -0.005)
    else:
        a.cyl((0.285, 0, 0.036), (0.279, 0, -0.070), 0.0145, POLYMERE)
        gauche = (0.281, 0, -0.025)
    a.pave(0.30, 0.36, (-0.050, -0.030), 0.050, 0.074, SABLE)               # désignateur laser
    return dict(gauche=gauche, epaule=(-0.300, 0, 0.030), oeil=(-0.10, 0, 0.130))


def minimi(a):
    """Minimi 5,56 : crosse, boîte à munitions en toile, canon court, bipied replié ; 0,91 m."""
    z = 0.075
    a.profil([(-0.10, 0.096), (-0.305, 0.090), (-0.312, -0.045), (-0.285, -0.045), (-0.215, 0.030), (-0.10, 0.036)], 0.020, NOIR)
    a.pave(-0.105, 0.200, 0.026, 0.020, 0.090, ACIER, 0.006)
    a.pave(-0.060, 0.125, 0.030, 0.088, 0.112, ACIER, 0.006)
    poignee(a, 0.0, 0.020)
    a.fil([(0.020, 0, 0.02), (0.024, 0, -0.012), (0.052, 0, -0.012), (0.056, 0, 0.02)], 0.0032, NOIR, 4)
    a.pave(0.030, 0.165, (-0.030, 0.052), -0.110, 0.022, 'toile', 0.014)
    a.fil([(0.10, 0.045, 0.00), (0.10, 0.056, 0.050), (0.09, 0.030, 0.096)], 0.010, 'laiton', 5)
    a.pave(0.200, 0.400, 0.025, 0.022, 0.070, NOIR, 0.008)
    a.cyl((0.20, 0, 0.040), (0.47, 0, 0.040), 0.010, ACIER)
    canon(a, 0.18, 0.62, z + 0.010, 0.011)
    a.fil([(0.20, 0.0, 0.10), (0.20, -0.012, 0.150), (0.30, -0.012, 0.150)], 0.007, NOIR, 5)
    a.pave(0.48, 0.495, 0.008, 0.09, 0.135, NOIR)
    rail(a, -0.055, 0.12, 0.112)
    viseur(a, 0.03, 0.122)
    bipied(a, 0.41, 0.030, 0.20)
    return dict(gauche=(0.29, 0, -0.012), dessous=True, epaule=(-0.305, 0, 0.030), oeil=(-0.10, 0, 0.158))


def hk417(a, couleur=NOIR):
    """HK417 à lunette, réducteur de son et bipied ; 1,08 m."""
    r = hk416(a, optique='lunette', couleur=couleur, garde=0.29)
    a.pave(0.050, 0.122, 0.016, -0.11, 0.0, POLYMERE, 0.004)
    canon(a, 0.42, 0.66, 0.062, 0.0105)
    a.cyl((0.60, 0, 0.062), (0.80, 0, 0.062), 0.020, SABLE, 10)
    bipied(a, 0.40, 0.030, 0.21)
    return r


def hecate(a):
    """PGM Hécate II, 12,7 mm : 1,38 m, frein de bouche, crosse squelette, bipied."""
    a.profil([(-0.09, 0.070), (-0.33, 0.085), (-0.350, 0.080), (-0.355, -0.070), (-0.325, -0.070), (-0.300, 0.0), (-0.09, 0.015)], 0.018, VERT)
    a.pave(-0.10, 0.24, 0.024, 0.030, 0.090, ACIER, 0.007)
    a.pave(-0.07, 0.20, 0.022, 0.000, 0.034, VERT, 0.005)
    poignee(a, sorte=VERT)
    a.pave(0.080, 0.170, 0.019, -0.090, 0.0, NOIR, 0.004)
    a.cyl((-0.02, 0, 0.066), (-0.02, -0.075, 0.045), 0.007, ACIER, 5)
    a.pose(pave((-0.02, -0.08, 0.043), (0.026, 0.026, 0.026), None, 0.007), NOIR)
    a.pave(0.20, 0.42, 0.021, 0.010, 0.050, VERT, 0.007)
    a.cyl((0.24, 0, 0.066), (0.84, 0, 0.066), 0.0165, NOIR, 8, 0.0125)
    a.pave(0.84, 0.96, 0.034, 0.046, 0.086, NOIR, 0.006)
    lunette(a, 0.06, 0.140, 0.36, 0.019)
    bipied(a, 0.40, 0.030, 0.30)
    return dict(gauche=(0.30, 0, 0.004), dessous=True, epaule=(-0.345, 0, 0.0), oeil=(-0.14, 0, 0.140))


def at4(a):
    """AT4 CS : tube de 1,04 m, embouts, poignées, sangle ; origine au milieu."""
    a.cyl((-0.50, 0, 0), (0.50, 0, 0), 0.046, 'toile', 12)
    a.cyl((0.44, 0, 0), (0.54, 0, 0), 0.056, NOIR, 12)
    a.cyl((-0.54, 0, 0), (-0.44, 0, 0), 0.058, NOIR, 12)
    a.cyl((0.20, 0, 0), (0.235, 0, 0), 0.048, 'jaune', 12)
    a.pave(-0.02, 0.10, (0.030, 0.075), 0.010, 0.050, NOIR, 0.006)
    a.pave(-0.10, 0.18, 0.012, -0.072, -0.040, NOIR, 0.004)
    a.pave(0.05, 0.08, 0.011, -0.13, -0.06, NOIR)


def lance_flammes(a):
    """Lance d'un lance-flammes fabriqué : tube, brûleur, poignées, veilleuse."""
    a.cyl((-0.16, 0, 0.045), (0.52, 0, 0.045), 0.017, ACIER, 8)
    a.cyl((0.50, 0, 0.045), (0.62, 0, 0.045), 0.026, NOIR, 10, 0.034)
    a.fil([(0.30, 0, 0.066), (0.40, 0.030, 0.085), (0.60, 0.030, 0.085)], 0.006, 'laiton', 5)
    a.pave(-0.10, 0.10, 0.020, 0.020, 0.070, 'rouge', 0.007)
    poignee(a, 0.0, 0.020)
    a.fil([(0.020, 0, 0.02), (0.026, 0, -0.03), (0.055, 0, -0.03), (0.058, 0, 0.02)], 0.004, NOIR, 4)
    a.cyl((0.180, 0, 0.036), (0.174, 0, -0.075), 0.015, NOIR, 8)
    a.cyl((0.10, 0, 0.082), (0.10, 0, 0.115), 0.018, 'laiton', 8)
    a.fil([(-0.16, 0, 0.045), (-0.25, -0.02, 0.02), (-0.33, -0.05, -0.10)], 0.012, NOIR, 6)
    return dict(gauche=(0.176, 0, -0.030), epaule=(-0.16, 0, 0.045), oeil=(-0.1, 0, 0.2), hanche=True)


def tablette(a):
    """Station du télépilote : tablette entre deux poignées ; origine à la poignée droite."""
    a.pave(0.00, 0.020, (0.028, 0.232), -0.055, 0.085, NOIR, 0.006)
    a.pave(-0.004, 0.001, (0.040, 0.220), -0.045, 0.075, 'verre')
    for y in (0.0, 0.26):
        a.pave(-0.012, 0.026, (y - 0.024, y + 0.024), -0.065, 0.065, POLYMERE, 0.010)
        a.cyl((-0.010, y, 0.040), (-0.030, y, 0.046), 0.008, ACIER, 6)
    for y in (0.07, 0.19):
        a.cyl((0.010, y, 0.08), (0.016, y, 0.20), 0.006, NOIR, 5)


def quadricoptere(a, k=1.0, sorte=ACIER):
    """Drone léger à quatre rotors, plié en deux paires de bras ; origine au centre."""
    a.pave(-0.10 * k, 0.10 * k, 0.040 * k, -0.025 * k, 0.030 * k, sorte, 0.012 * k)
    a.pose(pave((0.105 * k, 0, -0.030 * k), (0.035 * k,) * 3, None, 0.008 * k), NOIR)
    for x in (-1, 1):
        for y in (-1, 1):
            b = (x * 0.17 * k, y * 0.16 * k, 0.030 * k)
            a.fil([(x * 0.07 * k, y * 0.03 * k, 0.010 * k), b], 0.010 * k, sorte, 5)
            a.cyl((b[0], b[1], 0.015 * k), (b[0], b[1], 0.050 * k), 0.015 * k, NOIR, 8)
            for s in (1, -1):               # deux pales
                m = np.array((b[0], b[1], 0.054 * k))
                e = np.array((math.cos(x * 0.6 + y), math.sin(x * 0.6 + y), 0)) * s
                a.pose(pave(m + e * 0.055 * k, (0.100 * k, 0.017 * k, 0.003), np.stack((e, np.cross((0, 0, 1), e), (0, 0, 1)), 1)), NOIR)


def ump(a):
    """Pistolet-mitrailleur des forces de l'ordre : carcasse en polymère, chargeur droit, crosse repliable, viseur."""
    a.profil([(-0.06, 0.070), (-0.255, 0.078), (-0.262, -0.050), (-0.240, -0.050), (-0.215, 0.040), (-0.06, 0.036)], 0.014, NOIR)
    a.pave(-0.065, 0.285, 0.022, 0.006, 0.082, POLYMERE, 0.007)
    poignee(a)
    a.pave(0.092, 0.132, 0.014, -0.185, 0.012, NOIR, 0.003)
    a.fil([(0.018, 0, 0.006), (0.022, 0, -0.026), (0.050, 0, -0.026), (0.054, 0, 0.006)], 0.0035, NOIR, 4)
    canon(a, 0.28, 0.36, 0.056, 0.012, 0.03)
    rail(a, -0.05, 0.27, 0.082)
    viseur(a, 0.06, 0.092)
    a.cyl((0.215, 0, 0.008), (0.210, 0, -0.085), 0.0145, NOIR)
    return dict(gauche=(0.212, 0, -0.045), epaule=(-0.255, 0, 0.030), oeil=(-0.1, 0, 0.128))


def fusil_de_chasse(a):
    """Fusil juxtaposé : crosse et devant en noyer, deux canons."""
    a.profil([(0.045, 0.046), (-0.060, 0.040), (-0.330, 0.018), (-0.338, -0.098), (-0.300, -0.092), (-0.075, -0.020), (0.045, 0.006)], 0.018, BOIS)
    a.pave(0.035, 0.115, 0.022, 0.004, 0.056, ACIER, 0.006)
    a.fil([(0.020, 0, 0.004), (0.026, 0, -0.024), (0.064, 0, -0.024), (0.070, 0, 0.004)], 0.0032, ACIER, 4)
    for s in (1, -1):
        a.cyl((0.11, s * 0.0115, 0.040), (0.80, s * 0.0115, 0.044), 0.0125, NOIR, 8, 0.0110)
    a.pave(0.115, 0.340, 0.021, 0.004, 0.036, BOIS, 0.008)
    return dict(gauche=(0.25, 0, -0.004), dessous=True, epaule=(-0.330, 0, -0.030), oeil=(-0.1, 0, 0.08))

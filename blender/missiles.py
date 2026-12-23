# Missiles (E-01) : antichars, sol-air, air-air, antinavire, de croisière et nucléaires. Importé par
# munitions.py. Ne se lance pas seul.
#
# Dimensions publiques, formes relevées sur des photographies (approchées, à vérifier) ; en vol : ailes
# ouvertes. L'Exocet et le missile de croisière naval ont largué leur accélérateur ; les Aster le
# gardent, seul à distinguer le 15 du 30.
from bombes import rayon_de
from projectiles import *

PLOMB = np.array((58, 62, 66)) / 255
BANDE_BLEUE = np.array((44, 62, 104)) / 255
ORANGE = np.array((206, 104, 40)) / 255


def des_deux_cotes(textes, angle=0):
    """Les mêmes marques à gauche et à droite : (chaîne, hauteur, s, écart d'angle vers le haut, couleur)."""
    return [(c, h, s, x, k, 'long') for c, h, s, d, k in textes for x in (angle + d, 180 - angle - d)]


def akeron_mp():
    """Akeron MP : autodirecteur sous dôme, corps blanc, goulottes noires, quatre ailes sombres."""
    r = 0.070
    contour = dome(0.0600, 0.060, 9) + [(0.062, 0.0625), (0.088, 0.0665), (0.120, r), (1.080, r), (1.084, 0.068),
                                        (1.285, 0.068), (1.300, 0.064), (1.300, 0.052), (1.240, 0.034), (1.240, 0.0)]
    corps(contour)
    ailerons([(0.069, 0.660, 0.830, 0.008), (0.120, 0.722, 0.838, 0.006), (0.170, 0.784, 0.846, 0.004)], CROIX,
             plan='aile', sorte='aile')
    ailerons([(0.067, 1.170, 1.270, 0.006), (0.125, 1.205, 1.285, 0.004)], PLUS, plan='gouverne', sorte='aile')
    for a in (0, 180):
        conduit(0.46, 1.09, a, r, 0.030, 0.009, bout=0.02)
    for a in CROIX:
        conduit(0.63, 0.86, a, r, 0.020, 0.006, plan='embase', bout=0.02)
    t = des_deux_cotes((('AKERON MP', 0.022, 0.535, 22, NOIR), ('LOT 04-28', 0.012, 0.535, -20, NOIR)))
    return {
        'corps': peindre_corps(BLANC, 0.14, 1601, zones=((0.0, 0.0605, VERRE * 1.5), (0.0605, 0.090, ACIER * 0.8),
                                                         (0.135, 0.180, NOIR), (0.400, 0.428, JAUNE_OTAN),
                                                         (1.082, 1.31, PLOMB)),
                               joints=(0.090, 0.122, 0.330, 0.950, 1.082), suie=1.22, creux=(1.235, 0.055),
                               vis=((0.105, 8, 0.0022, 0), (0.345, 8, 0.0022, 22.5), (1.065, 12, 0.0022, 0)),
                               trappes=((0.21, 0.29, 90, 0.045), (0.21, 0.29, 270, 0.045)),
                               taches=((0.225, 0.262, 20, 0.022, ORANGE), (0.225, 0.262, 160, 0.022, ORANGE)),
                               textes=t),
        'aile': peindre_aileron(PLOMB * 0.9, 0.14, 1611, attaque=0.45), 'conduit': peindre_metal(NOIR * 1.6, 0.08,
                                                                                                 1613),
    }


def hellfire():
    """Hellfire : nez laser sous dôme, corps presque noir, quatre petites gouvernes, quatre longues ailes."""
    r = 0.089
    contour = dome(0.066, 0.066, 9) + lisse([(0.068, 0.0690), (0.10, 0.0785), (0.15, 0.0865), (0.20, r)], 7)
    contour += [(1.560, r), (1.610, 0.0850), (1.630, 0.0820), (1.630, 0.0700), (1.560, 0.0420), (1.560, 0.0)]
    corps(contour)
    ailerons([(0.088, 0.290, 0.410, 0.010), (0.142, 0.335, 0.412, 0.006)], CROIX, plan='gouverne', sorte='aile')
    ailerons([(0.088, 0.930, 1.590, 0.011), (0.128, 1.030, 1.600, 0.009), (0.168, 1.130, 1.606, 0.006)], CROIX,
             plan='aile', sorte='aile')
    conduit(0.44, 1.52, 90, r, 0.030, 0.010)
    for s in (0.70, 1.18):
        conduit(s, s + 0.07, 90, r, 0.060, 0.018, plan='patin', bout=0.012)
    noir = np.array((56, 58, 54)) / 255
    t = des_deux_cotes((('AGM-114', 0.032, 0.765, 0, JAUNE_OTAN), ('ROCKET MOTOR', 0.015, 1.24, 14, JAUNE_OTAN),
                        ('45 KG', 0.018, 1.24, 0, JAUNE_OTAN)))
    return {
        'corps': peindre_corps(noir, 0.178, 1621, zones=((0.0, 0.067, VERRE * 1.3), (0.067, 0.076, ACIER * 0.7),
                                                         (0.560, 0.600, JAUNE_OTAN), (0.905, 0.945, BRUN)),
                               joints=(0.205, 0.455, 0.640, 0.890, 1.540), suie=1.58, creux=(1.55, 0.074),
                               vis=((0.225, 8, 0.003, 22.5), (0.475, 12, 0.003, 0), (0.655, 8, 0.003, 22.5)),
                               trappes=((0.24, 0.28, 0, 0.05), (0.24, 0.28, 180, 0.05)),
                               taches=((1.02, 1.09, 0, 0.055, BLANC), (1.02, 1.09, 180, 0.055, BLANC)), textes=t),
        'aile': peindre_aileron(noir * 1.05, 0.178, 1631, attaque=0.55, vis=((1.15, 0.10), (1.35, 0.10), (1.55, 0.10))),
        'conduit': peindre_metal(noir * 0.85, 0.08, 1633),
    }


def hot():
    """HOT : charge creuse sous une coiffe noire à pointe longue, corps beige, quatre ailes galbées, carter
    du fil de guidage à l'arrière."""
    contour = lisse([(0.0, 0.0), (0.018, 0.0115), (0.070, 0.0290), (0.120, 0.0510), (0.170, 0.0675), (0.215, 0.0745),
                     (0.260, 0.0750), (0.380, 0.0712), (0.460, 0.0665), (0.532, 0.0645)], 24)
    contour += [(0.534, 0.0658), (0.740, 0.0658), (0.748, 0.0630), (1.098, 0.0630), (1.118, 0.0600), (1.122, 0.0680),
                (1.284, 0.0680), (1.300, 0.0650), (1.300, 0.0560), (1.262, 0.0500), (1.262, 0.0)]
    corps(contour)
    ailerons([(0.068, 0.835, 1.080, 0.0045), (0.085, 0.848, 1.110, 0.004), (0.110, 0.880, 1.122, 0.004),
              (0.135, 0.918, 1.118, 0.0035), (0.158, 0.962, 1.102, 0.003)], CROIX, plan='aile', sorte='aile',
             forme=TOLE, courbe=4.0)
    for a in CROIX:
        conduit(0.800, 1.110, a, 0.063, 0.030, 0.012)
    for a in PLUS:
        conduit(1.210, 1.262, a, 0.068, 0.020, 0.008, plan='ergot', bout=0.010)
    beige = np.array((146, 140, 118)) / 255
    t = des_deux_cotes((('HOT', 0.040, 0.355, 0, BLANC), ('LOT 08-27', 0.014, 0.640, 0, NOIR),
                        ('MISSILE ANTICHAR', 0.017, 0.930, 0, BLANC)))
    return {
        'corps': peindre_corps(beige, 0.136, 1641, zones=((-1.0, 0.533, NOIR * 1.15), (0.248, 0.268, JAUNE_OTAN),
                                                          (1.090, 1.1215, np.array((92, 34, 36)) / 255)),
                               joints=(0.533, 0.744, 0.80, 1.121, 1.200), creux=(1.255, 0.054),
                               vis=((0.556, 8, 0.0022, 22.5), (1.140, 12, 0.0022, 0), (1.270, 8, 0.0025, 22.5)),
                               textes=t),
        'aile': peindre_aileron(beige * 1.05, 0.136, 1651, attaque=0.4, vis=((0.90, 0.076), (0.98, 0.076),
                                                                             (1.06, 0.076))),
        'conduit': peindre_metal(beige * 0.72, 0.08, 1653),
    }


def mistral():
    """Mistral : pyramide à huit pans de l'autodirecteur, section blanche des gouvernes et des fenêtres de la
    fusée de proximité, propulseur kaki ; le propulseur de lancement est resté derrière."""
    r = 0.046
    corps([(0.0, 0.0), (0.004, 0.0045), (0.010, 0.0040), (0.198, 0.0405), (0.200, 0.0420)], plan='pyramide',
          sorte='pyramide', n=8, pas=(1, 1))
    contour = [(0.199, 0.0), (0.199, 0.0425), (0.215, 0.0445), (0.235, r), (1.070, r), (1.072, 0.0448), (1.128, 0.0448),
               (1.130, r), (1.772, r), (1.776, 0.0430), (1.836, 0.0430), (1.838, 0.0455), (1.856, 0.0455),
               (1.860, 0.0430), (1.860, 0.0360), (1.815, 0.0220), (1.815, 0.0)]
    corps(contour, n=36)
    ailerons([(0.045, 0.535, 0.645, 0.0065), (0.066, 0.540, 0.645, 0.005), (0.090, 0.565, 0.640, 0.003)], CROIX,
             plan='gouverne', sorte='gouverne')
    ailerons([(0.042, 1.765, 1.830, 0.005), (0.098, 1.790, 1.840, 0.003)], CROIX, plan='empennage', sorte='gouverne')
    kaki = np.array((78, 80, 62)) / 255
    gris = np.array((150, 154, 158)) / 255
    fenetre = np.array((132, 48, 36)) / 255
    fenetres = [(s, s + 0.024, a, 0.017, fenetre) for s in (0.838, 0.872) for a in range(0, 360, 45)]
    hublots = [(s, s + 0.014, a, 0.012, fenetre * 0.8) for s in (0.918, 1.092) for a in range(20, 380, 60)]
    t = des_deux_cotes((('MISTRAL', 0.032, 1.49, 0, NOIR), ('LOT 10-28', 0.010, 1.31, 0, BLANC)))
    return {
        'pyramide': peindre_metal(np.array((120, 130, 142)) / 255, 0.06, 1661, 0.8),
        'corps': peindre_corps(kaki, 0.092, 1663, zones=((0.0, 0.502, gris), (0.502, 0.962, BLANC),
                                                         (0.962, 1.012, JAUNE_OTAN),
                                                         (1.012, 1.071, gris), (1.168, 1.206, BRUN),
                                                         (1.774, 1.9, BLANC)),
                               nu=((1.071, 1.129, ACIER),), joints=(0.500, 0.700, 0.800, 1.774),
                               taches=fenetres + hublots,
                               vis=((0.36, 4, 0.0035, 0), (0.515, 8, 0.0018, 22.5), (0.715, 8, 0.0018, 0)), suie=1.835,
                               creux=(1.805, 0.040), textes=t),
        'gouverne': peindre_aileron(BLANC * 0.96, 0.092, 1671, attaque=0.4),
    }


def vt1():
    """VT1 du Crotale NG : ogive effilée, long corps lisse, quatre gouvernes à l'arrière."""
    r = 0.0825
    contour = ogive(r, 0.62, 0.006, 14) + [(1.96, r), (2.02, r), (2.262, 0.0790), (2.290, 0.0750), (2.290, 0.0600),
                                           (2.215, 0.0360), (2.215, 0.0)]
    corps(contour)
    ailerons([(0.081, 1.985, 2.215, 0.011), (0.150, 2.045, 2.235, 0.008), (0.235, 2.118, 2.256, 0.004)], CROIX,
             plan='gouverne', sorte='gouverne')
    for a in (0, 180):
        conduit(0.78, 1.95, a, r, 0.028, 0.009)
    kaki = np.array((112, 116, 92)) / 255
    t = des_deux_cotes((('VT1', 0.048, 1.35, 28, NOIR), ('LOT 06-28', 0.015, 1.35, -26, NOIR)))
    return {
        'corps': peindre_corps(kaki, 0.165, 1681, zones=((-1.0, 0.500, np.array((196, 190, 170)) / 255),
                                                         (0.840, 0.875, JAUNE_OTAN), (1.080, 1.115, BRUN)),
                               joints=(0.500, 0.640, 0.760, 1.040, 1.965), suie=2.22, creux=(2.205, 0.064),
                               vis=((0.520, 8, 0.003, 0), (0.780, 8, 0.003, 22.5), (1.985, 12, 0.003, 15)),
                               trappes=((0.660, 0.740, 90, 0.05), (0.660, 0.740, 270, 0.05)),
                               taches=[(0.69, 0.72, a, 0.020, VERRE) for a in CROIX], textes=t),
        'gouverne': peindre_aileron(kaki * 0.94, 0.165, 1691, attaque=0.5), 'conduit': peindre_metal(kaki * 0.86, 0.08,
                                                                                                     1693),
    }


def mica():
    """MICA à autodirecteur électromagnétique : ogive de céramique, quatre longues ailes étroites, quatre
    gouvernes échancrées autour de la tuyère orientable."""
    r = 0.080
    contour = ogive(r, 0.50, 0.007, 13) + [(2.600, r), (2.640, 0.0765), (2.985, 0.0765), (3.080, 0.0700),
                                           (3.100, 0.0660), (3.100, 0.0560), (3.030, 0.0330), (3.030, 0.0)]
    corps(contour)
    ailerons([(0.079, 0.520, 0.790, 0.007), (0.099, 0.532, 0.784, 0.005)], CROIX, plan='virure', sorte='virure')
    ailerons([(0.079, 1.270, 2.600, 0.009), (0.120, 1.280, 2.604, 0.008), (0.150, 1.312, 2.606, 0.006),
              (0.178, 1.385, 2.606, 0.004)], CROIX, plan='aile', sorte='aile')
    ailerons([(0.075, 2.745, 2.900, 0.012), (0.110, 2.700, 2.925, 0.010), (0.170, 2.690, 2.965, 0.008),
              (0.275, 2.790, 2.985, 0.004)], CROIX, plan='gouverne', sorte='aile')
    conduit(0.84, 2.58, 90, r, 0.026, 0.008)
    for s in (0.98, 1.62):
        conduit(s, s + 0.06, 90, r, 0.050, 0.016, plan='patin', bout=0.012)
    gris = np.array((190, 194, 194)) / 255
    t = des_deux_cotes((('MICA', 0.052, 1.80, 0, NOIR), ('LOT 01-28', 0.015, 2.10, 0, NOIR),
                        ('AVANT', 0.013, 0.90, 0, NOIR)))
    return {
        'corps': peindre_corps(gris, 0.16, 1701, zones=((-1.0, 0.500, np.array((206, 203, 190)) / 255),
                                                        (0.505, 0.525, NOIR), (0.985, 1.005, NOIR),
                                                        (1.010, 1.030, ORANGE),
                                                        (1.205, 1.240, JAUNE_OTAN), (2.36, 2.39, BRUN)),
                               joints=(0.500, 0.800, 1.00, 1.250, 2.620), suie=3.03, creux=(3.02, 0.060),
                               vis=((0.82, 8, 0.003, 0), (1.05, 12, 0.003, 15), (2.60, 8, 0.003, 0),
                                    (2.655, 12, 0.003, 0)),
                               trappes=((0.86, 0.95, 270, 0.05), (1.07, 1.18, 90, 0.05)), textes=t),
        'virure': peindre_aileron(PLOMB * 1.1, 0.16, 1711, attaque=0.5),
        'aile': peindre_aileron(gris * 0.98, 0.16, 1713, attaque=0.55, vis=[(s, 0.090) for s in (1.4, 1.65, 1.9, 2.15,
                                                                                                 2.4)]),
        'conduit': peindre_metal(gris * 0.88, 0.08, 1715),
    }


def meteor():
    """Meteor : ogive effilée, deux prises d'air du statoréacteur sous le ventre, quatre gouvernes."""
    r = 0.089
    contour = ogive(r, 0.66, 0.006, 14) + [(3.560, r), (3.630, 0.0850), (3.650, 0.0800), (3.650, 0.0700),
                                           (3.540, 0.0480), (3.540, 0.0)]
    corps(contour)
    for k, a in enumerate((-46, 46)):
        gaine([(1.640, 0, -0.112, 0.046, 0.024), (1.760, 0, -0.122, 0.050, 0.036), (2.050, 0, -0.126, 0.052, 0.042),
               (3.300, 0, -0.126, 0.052, 0.042), (3.520, 0, -0.112, 0.044, 0.034), (3.600, 0, -0.095, 0.034, 0.020)],
              'prise', 'prise', angle=a, creux=0.22)
    ailerons([(0.086, 3.260, 3.520, 0.014), (0.190, 3.330, 3.560, 0.010), (0.320, 3.440, 3.606, 0.005)], (45, 135),
             plan='gouverne', sorte='gouverne')
    ailerons([(0.150, 3.270, 3.520, 0.014), (0.240, 3.340, 3.560, 0.010), (0.340, 3.440, 3.606, 0.005)], (225, 315),
             plan='gouverne-basse', sorte='gouverne')
    for s in (1.42, 2.44):
        conduit(s, s + 0.08, 90, r, 0.055, 0.018, plan='patin', sorte='conduit', bout=0.012)
    gris = np.array((182, 187, 192)) / 255
    antennes = [(0.86, 1.02, a, 0.030, GRIS_FONCE) for a in (35, 145, 215, 325)]
    t = des_deux_cotes((('METEOR', 0.046, 1.92, 14, NOIR), ('LOT 05-28', 0.014, 2.24, 14, NOIR)))
    return {
        'corps': peindre_corps(gris, 0.178, 1721, zones=((-1.0, 0.660, np.array((205, 206, 204)) / 255),
                                                         (1.330, 1.352, BANDE_BLEUE), (1.530, 1.565, JAUNE_OTAN),
                                                         (2.700, 2.722, BANDE_BLEUE), (2.760, 2.795, BRUN)),
                               joints=(0.660, 1.100, 1.340, 1.600, 2.71, 3.24), taches=antennes, suie=3.60,
                               creux=(3.53, 0.074),
                               vis=((0.685, 8, 0.003, 0), (1.12, 8, 0.003, 22.5), (1.625, 12, 0.003, 0),
                                    (3.265, 12, 0.003, 15)),
                               trappes=((1.17, 1.27, 90, 0.06), (1.17, 1.27, 270, 0.06)), textes=t),
        'prise': peindre_metal(gris * 0.94, 0.12, 1731), 'levre': peindre_metal(ACIER * 0.7, 0.05, 1733),
            'creux': peindre_noir,
        'gouverne': peindre_aileron(gris * 0.97, 0.178, 1741, attaque=0.55), 'conduit': peindre_metal(gris * 0.7, 0.08,
                                                                                                      1743),
    }


def aster(nom, longueur):
    """Aster : dard aux quatre longues ailes, et son accélérateur aux grands empennages, plus long pour le 30."""
    def construire():
        r, R = 0.090, 0.180
        dard = ogive(0.084, 0.42, 0.005, 12) + [(1.030, 0.084), (1.055, r), (2.290, r), (2.470, 0.0860),
                                                (2.520, 0.0880)]
        bas = [(2.523, 0.094), (2.540, 0.098), (2.800, 0.170), (2.850, R), (longueur - 0.10, R),
               (longueur - 0.095, 0.176), (longueur, 0.176), (longueur, 0.150), (longueur - 0.14, 0.085),
               (longueur - 0.14, 0.0)]
        corps(dard + bas)
        rayon = rayon_de((dard + bas)[:-3])
        ailerons([(0.088, 1.250, 2.150, 0.015), (0.150, 1.262, 2.166, 0.011), (0.225, 1.285, 2.180, 0.006)], PLUS,
                 plan='aile', sorte='aile')
        ailerons([(0.086, 2.330, 2.480, 0.016), (0.170, 2.345, 2.485, 0.011), (0.275, 2.385, 2.492, 0.006)], PLUS,
                 plan='gouverne', sorte='gouverne')
        debut = 2.85 + 0.30 * (longueur - 2.85)
        bout = 2.85 + 0.68 * (longueur - 2.85)
        fin = longueur - 0.16
        ailerons([(R - 0.004, debut, fin, 0.022), (0.290, (debut + bout) / 2, fin + 0.01, 0.016),
                  (0.400, bout, fin + 0.02, 0.008)], PLUS, plan='empennage', sorte='empennage')
        for a in PLUS:
            conduit(2.83, debut + 0.06, a, rayon, 0.045, 0.020)
            for s in np.linspace(debut + 0.18, fin - 0.12, 3):
                conduit(s, s + 0.07, a + 12, R, 0.030, 0.014, plan='charniere', bout=0.012)
        t = des_deux_cotes(((nom, 0.062, 1.70, 0, NOIR), ('LOT 03-28', 0.015, 1.22, 0, NOIR),
                            ('ACCELERATEUR', 0.034, 2.85 + 0.45 * (longueur - 2.85), 0, NOIR)), angle=45)
        m = 2.85 + (longueur - 2.85) * np.array((0.18, 0.62, 0.80))
        return {
            'corps': peindre_corps(BLANC * 0.98, 0.20, 1751, zones=((-1.0, 0.395, np.array((214, 208, 192)) / 255),
                                                                    (0.880, 0.915, JAUNE_OTAN),
                                                                    (m[0], m[0] + 0.045, BRUN)),
                                   joints=(0.395, 0.700, 1.045, 2.300, 2.522, 2.850, m[1], m[2]), suie=longueur - 0.09,
                                   vis=((0.420, 8, 0.003, 0), (0.725, 8, 0.003, 22.5), (2.275, 12, 0.003, 15),
                                        (2.820, 16, 0.004, 0)), creux=(longueur - 0.145, 0.155),
                                   trappes=((0.75, 0.85, 45, 0.05), (0.75, 0.85, 225, 0.05)), textes=t),
            'aile': peindre_aileron(BLANC * 0.96, 0.2, 1761, attaque=0.4, vis=[(s, 0.100) for s in (1.4, 1.7, 2.0)]),
            'gouverne': peindre_aileron(BLANC * 0.93, 0.2, 1763, attaque=0.5),
            'empennage': peindre_aileron(BLANC * 0.96, 0.3, 1765, attaque=0.4, joints=(0.290,)),
            'conduit': peindre_metal(BLANC * 0.88, 0.1, 1767),
        }
    return construire


def exocet():
    """Exocet MM40 Block 3 en croisière : radôme gris, bande noire, quatre ailes en delta tronqué, quatre
    gouvernes, quatre petites prises d'air du turboréacteur."""
    r = 0.175
    contour = ogive(r, 0.80, 0.022, 14) + [(4.340, r), (4.560, 0.1660), (4.690, 0.1540), (4.700, 0.1480),
                                           (4.700, 0.1000), (4.560, 0.0700), (4.560, 0.0)]
    corps(contour, n=44)
    rayon = rayon_de(contour[:-3])
    ailerons([(0.172, 2.080, 3.080, 0.034), (0.360, 2.440, 3.080, 0.024), (0.560, 2.830, 3.075, 0.010)], CROIX,
             plan='aile', sorte='aile')
    ailerons([(0.160, 4.140, 4.500, 0.026), (0.260, 4.270, 4.530, 0.018), (0.380, 4.420, 4.560, 0.008)], CROIX,
             plan='gouverne', sorte='gouverne')
    for a in PLUS:
        conduit(1.15, 2.92, a, rayon, 0.085, 0.026, bout=0.08)
        gaine([(3.060, 0, -0.205, 0.056, 0.026), (3.180, 0, -0.206, 0.060, 0.034), (3.420, 0, -0.196, 0.060, 0.034),
               (3.760, 0, -0.172, 0.050, 0.020), (3.900, 0, -0.160, 0.036, 0.012)], 'prise', 'prise', angle=a,
              creux=0.14)
    t = des_deux_cotes((('EXOCET MM40', 0.066, 1.76, -4, NOIR), ('BLOCK 3', 0.034, 1.76, -21, NOIR),
                        ('LOT 02-27', 0.024, 4.05, -8, NOIR)), angle=42)
    return {
        'corps': peindre_corps(BLANC, 0.35, 1771, zones=((-1.0, 0.760, np.array((148, 153, 158)) / 255),
                                                         (0.760, 1.010, NOIR),
                                                         (1.100, 1.140, JAUNE_OTAN), (3.950, 3.990, BRUN)),
                               joints=(0.760, 1.010, 1.420, 2.040, 3.100, 4.120), suie=4.62, creux=(4.55, 0.105),
                               vis=((1.035, 16, 0.005, 0), (2.065, 16, 0.005, 11), (3.125, 16, 0.005, 11),
                                    (4.145, 16, 0.005, 0)),
                               trappes=((1.18, 1.36, 45, 0.12), (1.18, 1.36, 135, 0.12), (3.55, 3.80, 45, 0.13),
                                        (3.55, 3.80, 225, 0.13)), textes=t),
        'aile': peindre_aileron(BLANC * 0.97, 0.35, 1781, attaque=0.4, joints=(0.200,),
                                vis=((2.40, 0.186), (2.65, 0.186), (2.90, 0.186))),
        'gouverne': peindre_aileron(BLANC * 0.94, 0.35, 1783, attaque=0.5), 'conduit': peindre_metal(BLANC * 0.92, 0.2,
                                                                                                     1785),
        'prise': peindre_metal(BLANC * 0.92, 0.2, 1787), 'levre': peindre_metal(ACIER * 0.7, 0.05, 1789),
            'creux': peindre_noir,
    }


def mdcn():
    """Missile de croisière naval en croisière : ailes sorties de leurs fentes, écope ventrale du
    turboréacteur, cône arrière et ses quatre gouvernes."""
    r = 0.250
    contour = dome(0.045, 0.040, 6) + lisse([(0.042, 0.049), (0.12, 0.098), (0.26, 0.168), (0.42, 0.224), (0.56, 0.247),
                                             (0.64, r)], 12)
    contour += [(4.360, r), (4.420, 0.2470), (5.180, 0.1540), (5.300, 0.1450), (5.300, 0.1150), (5.140, 0.0800),
                (5.140, 0.0)]
    corps(contour, n=48)
    rayon = rayon_de(contour[:-3])
    for a in (0, 180):
        aileron([(0.200, 2.440, 2.800, 0.050), (0.800, 2.560, 2.860, 0.036), (1.390, 2.680, 2.915, 0.020),
                 (1.425, 2.715, 2.918, 0.010)], a, plan='aile', sorte='aile', z=0.085)
    ailerons([(0.165, 4.780, 5.080, 0.026), (0.290, 4.860, 5.110, 0.018), (0.420, 4.955, 5.130, 0.008)], CROIX,
             plan='gouverne', sorte='gouverne')
    gaine([(3.250, 0, -0.300, 0.110, 0.046), (3.400, 0, -0.300, 0.118, 0.058), (3.800, 0, -0.280, 0.116, 0.056),
           (4.250, 0, -0.236, 0.090, 0.030), (4.420, 0, -0.215, 0.060, 0.016)], 'ecope', 'ecope', creux=0.26)
    conduit(0.80, 2.30, 270, rayon, 0.075, 0.022)
    gris = np.array((146, 151, 156)) / 255
    fentes = [(2.42, 4.02, a, 0.075, NOIR * 1.2) for a in (20, 160)]
    t = des_deux_cotes((('MdCN', 0.105, 1.56, 0, NOIR), ('LOT 01-27', 0.030, 2.05, 0, NOIR),
                        ('NE PAS MARCHER', 0.026, 3.60, 0, NOIR)))
    return {
        'corps': peindre_corps(gris, 0.50, 1791, zones=((-1.0, 0.041, VERRE), (0.041, 0.260,
                                                                               np.array((172, 170, 160)) / 255),
                                                        (1.000, 1.050, JAUNE_OTAN), (4.20, 4.25, BRUN)),
                               joints=(0.260, 0.640, 1.250, 2.300, 3.150, 4.390, 4.740), taches=fentes, textes=t,
                               suie=5.20,
                               creux=(5.13, 0.118), vis=((0.665, 16, 0.006, 0), (1.275, 16, 0.006, 11),
                                                         (4.360, 16, 0.006, 0)),
                               trappes=((0.75, 0.95, 90, 0.18), (1.75, 2.05, 90, 0.20), (3.25, 3.55, 90, 0.20),
                                        (4.50, 4.68, 90, 0.12))),
        'aile': peindre_aileron(gris * 1.03, 0.5, 1801, attaque=0.45, joints=(0.80,),
                                textes=(('NE PAS MARCHER', 0.030, 2.72, 0.62, NOIR),), retourne=True),
        'gouverne': peindre_aileron(gris * 0.95, 0.4, 1803, attaque=0.5), 'ecope': peindre_metal(gris * 0.96, 0.25,
                                                                                                 1805),
        'levre': peindre_metal(ACIER * 0.7, 0.05, 1807), 'creux': peindre_noir, 'conduit': peindre_metal(gris * 0.88,
                                                                                                         0.2, 1809),
    }


def peindre_cellule(fond, d, graine, joints, trappes, textes, vis=()):
    """Cellule à section arrondie d'un missile furtif ; q = (s, y, z). `trappes` : (s0, s1, y0, y1), sur le
    dessus ; `textes` : (chaîne, hauteur, s, z, couleur), sur les flancs."""
    def f(q, flou):
        s, y, z = q.T
        t = Toile(len(q), fond, flou)
        for chaine, h, s0, z0, c in textes:
            lire, l = texte(chaine, h, ppm=40 / h, flou=flou * 0.35)
            k = np.where(np.abs(y) > 0.2, lire(np.sign(y) * (s - s0) + l / 2, z - z0), 0)[:, None] * 0.92
            t.c += ((np.asarray(c) - t.c) * k).astype(np.float32)
        user(t, q, d, graine)
        e = max(d * 0.005, flou * 0.45)
        for s0 in joints:
            t.trait(s - s0, NOIR, l=e, force=0.6)
            t.eclat(-0.12 * np.clip(1 - np.abs(s - s0) / (d * 0.09), 0, 1) ** 2)
        for s0, s1, y0, y1 in trappes:
            t.trait(np.where(z > 0.05, boite(s, y, s0, s1, y0, y1, 0.03), 9.0), NOIR, l=e * 0.8, force=0.55)
        for s0, y0 in vis:
            boulon(t, np.where(z > 0.05, np.hypot(s - s0, y - y0), 9.0), 0.007)
        return t.c
    return f


def scalp():
    """SCALP : cellule furtive à flancs arrondis, nez en coin, ailes sorties du dessus, écope ventrale, six
    plans à l'arrière."""
    P = np.array([(0.0, 0.004, 0.004, -0.030), (0.06, 0.036, 0.028, -0.029), (0.25, 0.110, 0.082, -0.024),
                  (0.55, 0.200, 0.150, -0.014), (0.90, 0.270, 0.204, -0.004), (1.30, 0.310, 0.236, 0.0),
                  (1.70, 0.315, 0.240, 0.0), (3.50, 0.315, 0.240, 0.0), (3.95, 0.290, 0.222, 0.006),
                  (4.50, 0.215, 0.172, 0.018), (4.90, 0.168, 0.148, 0.024), (5.00, 0.160, 0.142, 0.024)])
    s = np.concatenate([np.linspace(0, 1.7, 14), np.linspace(3.5, 5.0, 9)])
    L, H, Z = (pchip(P[:, 0], P[:, k], s) for k in (1, 2, 3))
    gaine([(a, 0, z, l, h) for a, l, h, z in zip(s, L, H, Z)], 'cellule', 'cellule', e=3.1, n=48, pas=(2, 4))
    corps([(4.985, 0.120), (5.080, 0.110), (5.100, 0.104), (5.100, 0.088), (4.960, 0.060), (4.960, 0.0)], plan='tuyere',
          sorte='tuyere', z=0.024, n=28)
    for a in (0, 180):
        aileron([(0.240, 2.300, 2.860, 0.056), (0.700, 2.480, 2.940, 0.040), (1.380, 2.745, 3.040, 0.020),
                 (1.425, 2.790, 3.045, 0.010)], a, plan='aile', sorte='aile', z=0.150)
    for a, bout in ((62, 0.440), (118, 0.440), (0, 0.560), (180, 0.560), (240, 0.390), (300, 0.390)):
        m = 0.140 + (bout - 0.140) * 0.5
        aileron([(0.140, 4.520, 4.860, 0.026), (m, 4.660, 4.910, 0.018), (bout, 4.800, 4.960, 0.008)], a,
                plan=f'plan-{bout}', sorte='gouverne', z=0.022)
    gaine([(3.020, 0, -0.262, 0.170, 0.044), (3.160, 0, -0.262, 0.178, 0.056), (3.560, 0, -0.246, 0.170, 0.052),
           (4.050, 0, -0.200, 0.120, 0.028), (4.250, 0, -0.176, 0.080, 0.014)], 'ecope', 'ecope', creux=0.28)
    for a in (2.02, 2.78):
        anneau_de_levage(a, 0.239, 0.040, 0.060, 0.009)
    gris = np.array((86, 92, 98)) / 255
    return {
        'cellule': peindre_cellule(gris, 0.5, 1811, joints=(0.62, 1.30, 2.12, 3.02, 3.72, 4.48),
                                   trappes=((1.42, 1.98, -0.16, 0.16), (2.20, 2.96, -0.25, 0.25),
                                            (3.12, 3.60, -0.14, 0.14), (0.74, 1.18, -0.10, 0.10)),
                                   textes=(('SCALP EG', 0.085, 1.78, -0.035, BLANC),
                                           ('LOT 04-26', 0.026, 2.60, -0.02, BLANC),
                                           ('NE PAS POUSSER', 0.026, 3.36, -0.02, BLANC)),
                                   vis=[(a, b) for a in (1.46, 1.94) for b in (-0.12, 0.0, 0.12)]),
        'tuyere': peindre_corps(PLOMB * 0.9, 0.2, 1821, suie=5.02, creux=(4.95, 0.095)),
        'aile': peindre_aileron(gris * 1.05, 0.5, 1823, attaque=0.4, joints=(0.70,),
                                textes=(('NE PAS MARCHER', 0.030, 2.62, 0.52, BLANC),), retourne=True),
        'gouverne': peindre_aileron(gris * 0.95, 0.4, 1825, attaque=0.45), 'ecope': peindre_metal(gris * 0.95, 0.25,
                                                                                                  1827),
        'levre': peindre_metal(ACIER * 0.6, 0.05, 1829), 'creux': peindre_noir, 'anneau': peindre_metal(ACIER * 0.7,
                                                                                                        0.06, 1831),
    }


def asmp_a():
    """ASMP-A : ogive effilée, corps du statoréacteur entre ses deux prises d'air latérales, quatre gouvernes
    en flèche portées par leurs caissons."""
    r = 0.190
    contour = ogive(r, 1.75, 0.014, 18) + [(4.700, r), (5.200, 0.1800), (5.370, 0.1740), (5.380, 0.1700),
                                           (5.380, 0.1500), (5.180, 0.0950), (5.180, 0.0)]
    corps(contour, n=44)
    for c in (1, -1):
        gaine([(2.420, c * 0.268, -0.030, 0.070, 0.118), (2.620, c * 0.272, -0.030, 0.082, 0.126),
               (3.000, c * 0.268, -0.030, 0.092, 0.130), (4.700, c * 0.262, -0.030, 0.092, 0.130),
               (5.100, c * 0.232, -0.026, 0.072, 0.118), (5.330, c * 0.206, -0.022, 0.050, 0.104)], f'caisson{c}',
              'caisson', e=7.0, creux=0.30, n=28)
        for haut, a in ((0.050, 40), (-0.110, -40)):
            aileron([(0.0, 4.480, 4.880, 0.030), (0.060, 4.520, 4.900, 0.028), (0.240, 4.680, 5.000, 0.018),
                     (0.420, 4.850, 5.090, 0.008)], a if c > 0 else 180 - a, plan='gouverne', sorte='gouverne',
                    y=c * 0.315, z=haut)
    conduit(1.55, 4.60, 90, rayon_de(contour[:-3]), 0.110, 0.030, bout=0.12)
    t = des_deux_cotes((('ASMP-A', 0.085, 2.02, 0, NOIR), ('LOT 01-26', 0.026, 1.62, 0, NOIR)))
    return {
        'corps': peindre_corps(BLANC, 0.38, 1841, zones=((-1.0, 0.620, np.array((206, 202, 190)) / 255),
                                                         (0.900, 0.935, ROUGE), (0.955, 0.970, ROUGE)),
                               joints=(0.620, 1.180, 1.780, 2.360, 3.300, 4.420), suie=5.25, creux=(5.17, 0.156),
                               vis=((0.645, 8, 0.004, 0), (1.205, 16, 0.005, 0), (1.805, 16, 0.005, 11),
                                    (2.385, 16, 0.005, 0)),
                               trappes=((1.26, 1.50, 270, 0.12), (1.90, 2.20, 270, 0.14)), textes=t),
        'caisson': peindre_caisson, 'levre': peindre_metal(ACIER * 0.75, 0.05, 1853), 'creux': peindre_noir,
        'gouverne': peindre_aileron(BLANC * 0.96, 0.38, 1855, attaque=0.45, joints=(0.05,)),
        'conduit': peindre_metal(BLANC * 0.93, 0.2, 1857),
    }


def peindre_caisson(q, flou):
    """Caisson d'une prise d'air de l'ASMP-A : tôles, vis, liseré rouge ; q = (s, y, z)."""
    s, y, z = q.T
    t = Toile(len(q), BLANC * 0.97, flou)
    t.pose(np.where(np.abs(y) > 0.30, boite(s, z, 3.05, 4.30, -0.042, -0.018), 9.0), ROUGE)
    user(t, q, 0.3, 1851)
    for s0 in (2.62, 3.34, 4.06, 4.42):
        t.trait(s - s0, NOIR, l=max(0.002, flou * 0.45), force=0.6)
        t.eclat(-0.12 * np.clip(1 - np.abs(s - s0) / 0.04, 0, 1) ** 2)
        for h in (-0.12, -0.075, 0.015, 0.06):
            boulon(t, np.where(np.abs(y) > 0.30, np.hypot(s - s0 - 0.03, z - h), 9.0), 0.0045)
    return t.c


def m51():
    """M51 : trois étages, coiffe émoussée et son aérodisque déployé, tuyère du premier étage."""
    r = 1.150
    corps([(0.0, 0.0), (0.004, 0.170), (0.030, 0.185), (0.060, 0.170), (0.075, 0.048), (0.900, 0.052), (1.020, 0.060)],
          plan='aerodisque', sorte='aerodisque', n=24, densite=1.5)
    coiffe = lisse([(1.012, 0.180), (1.10, 0.390), (1.30, 0.640), (1.62, 0.860), (2.05, 1.015), (2.60, 1.110),
                    (3.15, r)], 18)
    contour = [(0.985, 0.0)] + coiffe + [(5.200, r), (5.210, r * 0.985), (5.260, r * 0.985), (5.270, r), (7.600, r),
                                         (7.610, r * 0.985), (7.660, r * 0.985), (7.670, r), (11.450, r),
                                         (11.480, 1.120),
                                         (11.480, 0.660), (11.500, 0.560), (12.000, 0.700), (12.000, 0.660),
                                         (11.560, 0.420), (11.560, 0.0)]
    corps(contour, n=56)
    for a in (55, 235):
        conduit(3.30, 11.38, a, r, 0.170, 0.055, bout=0.16)
    clair = np.array((204, 204, 194)) / 255
    t = des_deux_cotes((('M51', 0.62, 9.55, 0, NOIR), ('MARINE NATIONALE', 0.17, 6.45, 0, NOIR)))
    couronnes = [(s, 40, 0.014, 0) for s in (3.08, 5.14, 5.33, 7.54, 7.73, 11.36)]
    return {
        'aerodisque': peindre_metal(PLOMB, 0.4, 1861),
        'corps': peindre_corps(clair, 2.3, 1863, zones=((-1.0, 2.900, PLOMB), (5.205, 5.265, PLOMB),
                                                        (7.605, 7.665, PLOMB),
                                                        (8.35, 8.47, BRUN), (11.475, 12.1, PLOMB * 0.8)),
                               joints=(2.900, 3.150, 4.10, 6.10, 9.0, 10.30, 11.10), vis=couronnes, textes=t,
                               suie=11.30,
                               creux=(11.52, 0.665), trappes=((3.35, 3.95, 0, 0.42), (3.35, 3.95, 180, 0.42),
                                                              (3.35, 3.95, 270, 0.42), (10.45, 10.95, 90, 0.42))),
        'conduit': peindre_metal(clair * 0.92, 0.8, 1865),
    }

# Bombes, obus et roquettes (E-01) : AASM Hammer, GBU-12, obus de 155 et de 76 mm, roquettes de 227 et de 68 mm. Importé
# par munitions.py. Ne se lance pas seul.
#
# Dimensions publiques, formes relevées sur des photographies (approchées, à vérifier) ; en vol :
# ailerons ouverts, obus déjà passé par le tube.
from projectiles import *

ROUGE_FEU = np.array((190, 46, 30)) / 255
SABLE_CLAIR = np.array((204, 180, 138)) / 255


def rayon_de(contour):
    """Rayon du corps à l'abscisse s, pour y poser conduits et bossages."""
    S, R = np.array(contour, float).T
    return lambda s: float(np.interp(s, S, R))


def aasm(incendiaire=False):
    """AASM Hammer 250 : kit de guidage et ses quatre paires de gouvernes à l'avant, corps de bombe de
    250 kg, kit de propulsion et ses quatre ailettes à l'arrière. L'incendiaire, arme fictive, n'en
    diffère que par ses marques."""
    def construire():
        avant = dome(0.050, 0.030, 8) + lisse([(0.031, 0.0535), (0.07, 0.073), (0.15, 0.095), (0.28, 0.112),
                                               (0.42, 0.1165), (0.86, 0.1165)], 15)
        obus = lisse([(0.875, 0.110), (0.96, 0.106), (1.03, 0.1085), (1.14, 0.119), (1.30, 0.131), (1.45, 0.1365),
                      (2.02, 0.1365), (2.18, 0.131), (2.33, 0.119)], 22)
        arriere = [(2.336, 0.119), (2.337, 0.112), (2.40, 0.112), (2.98, 0.112), (3.035, 0.107), (3.045, 0.100),
                   (3.045, 0.082), (2.95, 0.050), (2.95, 0.0)]
        contour = avant + obus + arriere
        corps(contour)
        r = rayon_de(contour[:-3])
        ailerons([(0.106, 0.395, 0.585, 0.015), (0.225, 0.445, 0.590, 0.011), (0.345, 0.495, 0.595, 0.006)], CROIX,
                 plan='gouverne-avant', sorte='gouverne')
        ailerons([(0.110, 0.600, 0.800, 0.015), (0.225, 0.608, 0.768, 0.011), (0.345, 0.616, 0.735, 0.006)], CROIX,
                 plan='gouverne', sorte='gouverne')
        ailerons([(0.108, 2.440, 3.010, 0.020), (0.150, 2.445, 3.030, 0.016), (0.370, 2.690, 3.100, 0.007)], CROIX,
                 plan='ailette', sorte='ailette')
        for a in CROIX:
            conduit(2.40, 3.00, a, 0.112, 0.058, 0.020)
            conduit(0.57, 0.83, a, r, 0.046, 0.007, plan='embase')
        conduit(0.93, 2.36, 270, r, 0.040, 0.016, plan='goulotte')
        conduit(2.27, 2.40, 90, r, 0.060, 0.034, plan='prise', sorte='prise')
        for s in (1.462, 1.818):
            conduit(s - 0.055, s + 0.055, 90, r, 0.062, 0.006, plan='embase-anneau', sorte='acier')
            anneau_de_levage(s, 0.139, 0.054, 0.052, 0.009)
        nom, marque = ('AASM 250 INC', ROUGE_FEU) if incendiaire else ('AASM 250', JAUNE_OTAN)
        zones = [(0.0, 0.0305, VERRE), (0.0305, 0.0385, ACIER * 0.55), (1.055, 1.105, marque)]
        textes = [('LOT 07-29', 0.018, 2.12, 0, BLANC, 'long'), ('LOT 07-29', 0.018, 2.12, 180, BLANC, 'long')]
        for a in (0, 180):
            textes += [(nom, 0.040, 0.68, a, BLANC, 'long'), ('250 KG', 0.046, 1.64, a, BLANC, 'long'),
                       ('NE PAS SOULEVER ICI', 0.016, 2.70, a, BLANC, 'long')]
            if incendiaire:
                textes.append(('INCENDIAIRE', 0.036, 1.64, a - 27 if a else a + 27, marque, 'long'))
        if incendiaire:
            zones += [(1.130, 1.150, marque), (2.215, 2.235, marque)]
        return {
            'corps': peindre_corps(
                OLIVE, 0.273, 1401, zones, joints=(0.10, 0.345, 0.868, 1.25, 1.93, 2.336, 2.43, 2.97),
                vis=((0.36, 8, 0.0035, 22.5), (0.845, 12, 0.004, 15), (2.37, 12, 0.004, 0), (2.945, 8, 0.004, 0)),
                trappes=((0.43, 0.55, 90, 0.07), (0.62, 0.72, 90, 0.05), (2.52, 2.78, 90, 0.085),
                         (2.52, 2.78, 270, 0.085), (1.60, 1.68, 90, 0.05)),
                taches=((0.40, 0.44, 0, 0.05, BLANC * 0.95), (0.40, 0.44, 180, 0.05, BLANC * 0.95)),
                textes=textes, suie=2.98, creux=(2.90, 0.094), nu=((1.395, 1.412, ACIER), (1.868, 1.885, ACIER))),
            'gouverne': peindre_aileron(OLIVE * 1.04, 0.273, 1411, vis=((0.68, 0.128), (0.73, 0.128)), attaque=0.6),
            'ailette': peindre_aileron(OLIVE * 0.97, 0.273, 1421, joints=(0.150,), attaque=0.6,
                                       vis=((2.56, 0.135), (2.70, 0.135), (2.84, 0.135), (2.98, 0.135)),
                                       textes=(('NE PAS MARCHER', 0.016, 2.88, 0.27, BLANC),)),
            'conduit': peindre_metal(OLIVE * 0.92, 0.12, 1431), 'prise': peindre_metal(GRIS_FONCE * 0.8, 0.12, 1433),
            'acier': peindre_metal(ACIER * 0.62, 0.12, 1435), 'anneau': peindre_metal(LAITON, 0.06, 1437),
        }
    return construire


def gbu():
    """GBU-12 : autodirecteur laser monté sur cardan et son anneau, bloc de commande et ses quatre canards,
    corps de bombe de 250 kg, voilure arrière ouverte."""
    tete = dome(0.046, 0.045, 8) + [(0.060, 0.047), (0.150, 0.048), (0.160, 0.052), (0.198, 0.080), (0.206, 0.083),
                                    (0.268, 0.083), (0.268, 0.077), (0.215, 0.070), (0.205, 0.020), (0.340, 0.016)]
    corps(tete, plan='tete', sorte='tete', n=32)
    avant = [(0.338, 0.0), (0.338, 0.021), (0.352, 0.026), (0.500, 0.073), (0.530, 0.0785), (1.030, 0.0785),
             (1.036, 0.083), (1.060, 0.083)]
    obus = lisse([(1.062, 0.085), (1.12, 0.092), (1.22, 0.112), (1.33, 0.1295), (1.46, 0.1365), (2.10, 0.1365),
                  (2.28, 0.1355)], 18)
    arriere = [(2.284, 0.132), (2.62, 0.132), (2.66, 0.130), (3.20, 0.112), (3.23, 0.108), (3.23, 0.094), (3.12, 0.085),
               (3.12, 0.0)]
    contour = avant + obus + arriere
    corps(contour)
    r = rayon_de(contour[:-3])
    ailerons([(0.072, 0.600, 1.020, 0.013), (0.180, 0.740, 1.020, 0.010), (0.300, 0.895, 1.020, 0.005)], CROIX,
             plan='canard', sorte='canard')
    ailerons([(0.115, 2.640, 3.210, 0.022), (0.262, 2.780, 3.235, 0.018), (0.268, 2.960, 3.235, 0.009),
              (0.640, 3.110, 3.270, 0.005)], CROIX, plan='aile', sorte='aile', forme=LOSANGE)
    for a in CROIX:
        conduit(2.66, 3.20, a, r, 0.075, 0.024)
    for s in (1.560, 1.916):
        conduit(s - 0.05, s + 0.05, 90, r, 0.070, 0.006, plan='embase-anneau', sorte='acier')
        anneau_de_levage(s, 0.139, 0.054, 0.052, 0.009)
    conduit(1.70, 1.77, 90, r, 0.05, 0.022, plan='prise', sorte='acier')
    vert = OLIVE * 0.80
    textes = []
    for a in (0, 180):
        textes += [('BOMBE 250 KG', 0.030, 1.80, a, JAUNE_OTAN, 'long'), ('TRITONAL', 0.022, 1.80, a + 18, JAUNE_OTAN,
                                                                          'long'),
                   ('GBU-12', 0.034, 0.78, a, JAUNE_OTAN, 'long')]
    return {
        'tete': peindre_corps(vert, 0.16, 1451, zones=((0.0, 0.046, LAITON * 0.9), (0.046, 0.054, ACIER * 0.6)),
                              joints=(0.155, 0.202), vis=((0.10, 6, 0.0025, 0),)),
        'corps': peindre_corps(OLIVE * 0.92, 0.273, 1461,
                               zones=((0.0, 1.061, vert), (1.335, 1.395, JAUNE_OTAN), (2.284, 3.4, OLIVE * 0.84)),
                               joints=(0.515, 0.62, 1.033, 1.061, 2.284, 2.45, 2.62, 3.05),
                               vis=((0.55, 8, 0.0035, 22.5), (1.00, 8, 0.0035, 22.5), (1.048, 12, 0.003, 0),
                                    (2.32, 16, 0.004, 0), (2.59, 16, 0.004, 0), (3.10, 12, 0.004, 0)),
                               trappes=((0.66, 0.80, 90, 0.05), (2.38, 2.53, 90, 0.09), (2.38, 2.53, 270, 0.09)),
                               textes=textes, nu=((2.272, 2.284, ACIER * 0.8),), creux=(3.05, 0.100)),
        'canard': peindre_aileron(OLIVE * 0.95, 0.273, 1471, attaque=0.6, vis=((0.86, 0.10), (0.97, 0.10)),
                                  textes=(('FOR USE ON 250 KG', 0.012, 0.945, 0.19, JAUNE_OTAN),)),
        'aile': peindre_aileron(OLIVE * 0.95, 0.273, 1481, joints=(0.262,), attaque=0.6,
                                vis=((2.86, 0.18), (3.02, 0.18), (3.17, 0.18), (3.02, 0.235), (3.17, 0.235))),
        'conduit': peindre_metal(OLIVE * 0.86, 0.12, 1491), 'acier': peindre_metal(ACIER * 0.55, 0.12, 1493),
        'anneau': peindre_metal(ACIER * 0.7, 0.06, 1495),
    }


def peindre_obus(fond, marque, textes, zones=(), losanges=0, graine=1501, ceinture=(0.682, 0.716), suie=0.74,
                 pointe=0.0955, **k):
    """Obus tiré : peinture d'atelier, fusée d'acier, ceinture de cuivre rayée par le tube, culot noirci."""
    carres = [(0.262, 0.274, a + b, 0.012, marque) for a in (0, 180) for b in (-22, -7.5, 7.5, 22)]
    base = peindre_corps(fond, 0.155, graine, zones=zones, textes=textes, suie=suie, taches=() if losanges else carres,
                         joints=(pointe * 0.55, pointe, 0.475), nu=((0.0, pointe, ACIER * 0.92), (*ceinture, CUIVRE)),
                         **k)

    def f(q, flou):
        c = base(q, flou)
        s, a, r = q.T
        t = Toile(len(q), (0, 0, 0), flou)
        t.c = c
        # Rayures du tube : quarante-huit, inclinées, imprimées dans la ceinture.
        dedans = np.clip(0.5 - np.maximum(ceinture[0] - s, s - ceinture[1]) / flou, 0, 1)
        d = np.abs(ecart(48 * (a + 4.0 * (s - ceinture[0])), 0.0)) / 48 * r
        t.c *= (1 - 0.5 * dedans * np.clip(0.5 - (d - 0.0018) / flou, 0, 1))[:, None].astype(np.float32)
        for i in range(losanges):
            d = np.abs(ecart(a, i * TOUR / losanges)) * r + np.abs(s - 0.245) * 0.72
            t.pose(d - 0.010, marque)
        for z in (0.030, 0.062):            # crans de réglage de la fusée
            t.pose(np.where(np.abs(ecart(a * 12, 0.0)) / 12 * r < 0.0016, np.abs(s - z) - 0.007, 9.0), NOIR, 0.7)
        return t.c
    return f


FUSEE = dome(0.0075, 0.005, 5) + [(0.012, 0.0105), (0.050, 0.0222), (0.052, 0.0236), (0.094, 0.0300)]


def obus(fond, marque, textes, zones=()):
    """Obus de 155 mm à fusée : ogive, corps, ceinture, culot fuyant."""
    def construire():
        corps(FUSEE + lisse([(0.0955, 0.0312), (0.20, 0.0520), (0.32, 0.0678), (0.44, 0.0764), (0.47, 0.0774)], 12)
              + [(0.560, 0.0772), (0.681, 0.0768), (0.683, 0.0796), (0.714, 0.0796), (0.717, 0.0768), (0.738, 0.0768),
                 (0.792, 0.0700), (0.800, 0.0670), (0.800, 0.0530), (0.786, 0.0480), (0.786, 0.0)], n=48)
        t = [(c, h, s, a + b, marque, 'tour') for c, h, s, b in textes for a in (0, 180)]
        return {'corps': peindre_obus(fond, marque, t, zones)}
    return construire


explosif = obus(OLIVE * 0.95, JAUNE_OTAN, (('155 H', 0.024, 0.345, 0), ('EXPLOSIF', 0.016, 0.385, 0),
                                           ('LU 211', 0.016, 0.415, 0), ('LOT 12-29', 0.013, 0.600, 0)),
                ((0.110, 0.122, JAUNE_OTAN),))
fumigene = obus(np.array((116, 152, 108)) / 255, NOIR, (('155 H', 0.024, 0.345, 0), ('FUMIGENE', 0.016, 0.385, 0),
                                                        ('LOT 03-29', 0.013, 0.600, 0)),
                ((0.110, 0.122, BRUN), (0.500, 0.512, JAUNE_OTAN)))
eclairant = obus(BLANC * 0.96, NOIR, (('155 H', 0.024, 0.345, 0), ('ECLAIRANT', 0.016, 0.385, 0),
                                      ('PARACHUTE', 0.013, 0.415, 0), ('LOT 05-29', 0.013, 0.600, 0)),
                 ((0.110, 0.122, NOIR), (0.505, 0.512, NOIR), (0.520, 0.527, NOIR)))


def bonus():
    """Obus BONUS : long porteur à deux sous-munitions antichars, ogive courte, culot vissé."""
    corps(FUSEE + lisse([(0.0955, 0.0312), (0.17, 0.0510), (0.27, 0.0695), (0.35, 0.0766), (0.38, 0.0774)], 11)
          + [(0.560, 0.0772), (0.741, 0.0768), (0.743, 0.0796), (0.786, 0.0796), (0.789, 0.0768), (0.810, 0.0768),
             (0.890, 0.0680), (0.898, 0.0650), (0.898, 0.0300), (0.880, 0.0260), (0.880, 0.0)], n=48)
    t = []
    for a in (0, 180):
        t += [('155 BONUS', 0.022, 0.430, a, JAUNE_OTAN, 'tour'), ('ANTICHAR', 0.016, 0.468, a, JAUNE_OTAN, 'tour'),
              ('2 SOUS-MUN', 0.013, 0.498, a, JAUNE_OTAN, 'tour'), ('LOT 09-28', 0.013, 0.660, a, JAUNE_OTAN, 'tour')]
    return {'corps': peindre_obus(OLIVE * 1.02, JAUNE_OTAN, t, ((0.110, 0.122, JAUNE_OTAN), (0.590, 0.597, JAUNE_OTAN)),
                                  losanges=8, graine=1521, ceinture=(0.742, 0.788), suie=0.82,
                                  vis=((0.545, 8, 0.0022, 22.5), (0.725, 12, 0.0022, 0)))}


def guide():
    """Obus guidé : nez de guidage, quatre canards ouverts dans leurs fentes, huit ailettes au culot."""
    contour = dome(0.0075, 0.005, 5) + [(0.012, 0.0100), (0.110, 0.0345), (0.112, 0.0355), (0.185, 0.0510)]
    contour += lisse([(0.187, 0.0516), (0.28, 0.0660), (0.37, 0.0755), (0.42, 0.0775)], 8)
    contour += [(0.600, 0.0775), (0.858, 0.0772), (0.862, 0.0745), (0.872, 0.0745), (0.876, 0.0640), (0.985, 0.0640),
                (0.990, 0.0600), (0.990, 0.0420), (0.970, 0.0360), (0.970, 0.0)]
    corps(contour, n=48)
    ailerons([(0.064, 0.318, 0.366, 0.0065), (0.110, 0.334, 0.374, 0.005), (0.172, 0.356, 0.384, 0.003)], PLUS,
             plan='canard', sorte='canard')
    ailerons([(0.060, 0.878, 0.984, 0.0045), (0.076, 0.878, 0.996, 0.0045), (0.140, 0.892, 1.000, 0.003)],
             range(0, 360, 45), plan='ailette', sorte='ailette', forme=TOLE)
    t = []
    for a in (45, 225):
        t += [('155 GUIDE', 0.021, 0.752, a, JAUNE_OTAN, 'long'), ('LOT 02-29', 0.013, 0.560, a, JAUNE_OTAN, 'long')]
    fentes = [(0.340, 0.500, a, 0.010, NOIR * 0.9) for a in PLUS]
    vert = OLIVE * 0.98
    return {
        'corps': peindre_corps(vert, 0.155, 1531, zones=((0.112, 0.186, SABLE_CLAIR), (0.628, 0.660, JAUNE_OTAN)),
                               joints=(0.111, 0.186, 0.53, 0.60, 0.842, 0.86), taches=fentes, textes=t, suie=0.90,
                               creux=(0.95, 0.050),
                               vis=((0.205, 8, 0.0022, 22.5), (0.555, 8, 0.0028, 22.5), (0.845, 12, 0.0022, 0)),
                               trappes=((0.23, 0.29, 45, 0.03),)),
        'canard': peindre_aileron(vert * 0.9, 0.12, 1541, attaque=0.5),
        'ailette': peindre_aileron(ACIER * 0.62, 0.12, 1551, attaque=0.3, vis=((0.90, 0.069), (0.96, 0.069))),
    }


def roquette_227():
    """Roquette de 227 mm guidée : nez de guidage en acier nu, tête grise à bande jaune, propulseur, quatre
    ailettes enroulées qui se sont ouvertes."""
    R = 0.1135
    contour = ogive(R, 0.86, 0.007, 16) + [(0.865, R), (0.866, R * 0.985), (1.30, R * 0.985), (1.868, R * 0.985),
                                           (1.870, R), (3.660, R), (3.662, R * 1.03), (3.900, R * 1.03),
                                           (3.925, R * 0.98), (3.925, 0.092), (3.800, 0.046), (3.800, 0.0)]
    corps(contour)
    r = rayon_de(contour[:-3])
    ailerons([(0.046, 0.262, 0.372, 0.011), (0.150, 0.318, 0.372, 0.005)], PLUS, plan='canard', sorte='canard')
    ailerons([(0.112, 3.690, 3.895, 0.007), (0.160, 3.695, 3.900, 0.006), (0.215, 3.704, 3.910, 0.005),
              (0.270, 3.716, 3.925, 0.005), (0.315, 3.728, 3.940, 0.004)], CROIX, plan='ailette', sorte='ailette',
             forme=TOLE, courbe=5.0)
    conduit(0.80, 1.96, 270, r, 0.045, 0.012)
    kaki = np.array((146, 142, 98)) / 255
    gris = np.array((158, 158, 150)) / 255
    t = []
    for a in (0, 180):
        t += [('ROQUETTE 227 MM', 0.038, 2.65, a, NOIR, 'long'), ('LRU', 0.060, 1.18, a, NOIR, 'long'),
              ('LOT 11-28', 0.020, 1.18, a + 24, NOIR, 'long')]
    return {
        'corps': peindre_corps(gris, 0.227, 1561, zones=((1.869, 3.661, kaki), (1.500, 1.590, JAUNE_OTAN),
                                                         (3.661, 4.0, GRIS_FONCE)),
                               nu=((0.0, 0.865, ACIER),), joints=(0.20, 0.46, 0.864, 1.74, 1.869, 2.40, 3.20, 3.661),
                               vis=((0.83, 16, 0.004, 0), (0.44, 6, 0.0035, 30), (1.84, 16, 0.004, 0),
                                    (3.70, 12, 0.004, 15)),
                               trappes=((0.54, 0.68, 90, 0.05),), taches=((2.05, 2.20, 60, 0.07, BLANC),),
                               textes=t, suie=3.70, creux=(3.78, 0.100)),
        'canard': peindre_aileron(ACIER * 0.7, 0.2, 1571, attaque=0.3),
        'ailette': peindre_aileron(ACIER * 0.72, 0.2, 1581, attaque=0.3, vis=((3.74, 0.125), (3.80, 0.125),
                                                                              (3.86, 0.125))),
        'conduit': peindre_metal(gris * 0.9, 0.12, 1591),
    }


def obus_76():
    """Obus de 76 mm des frégates : ogive kaki, fusée d'acier, ceinture de cuivre près du culot."""
    fusee = dome(0.0050, 0.003, 4) + [(0.010, 0.0085), (0.042, 0.0150), (0.044, 0.0158), (0.066, 0.0184)]
    corps(fusee + lisse([(0.068, 0.0190), (0.120, 0.0290), (0.175, 0.0360), (0.205, 0.0378)], 9)
          + [(0.300, 0.0377), (0.301, 0.0392), (0.316, 0.0392), (0.317, 0.0377), (0.332, 0.0372), (0.352, 0.0335),
             (0.352, 0.0)], n=36)
    kaki = np.array((92, 96, 68)) / 255
    t = [('OBUS 76', 0.014, 0.215, a, JAUNE_OTAN, 'tour') for a in (0, 180)] + [('LOT 9-28', 0.007, 0.245, a, JAUNE_OTAN, 'tour') for a in (0, 180)]
    return {'corps': peindre_corps(kaki, 0.076, 1601, zones=((0.190, 0.198, JAUNE_OTAN),), textes=t, suie=0.325,
                                   joints=(0.043, 0.067, 0.204), nu=((0.0, 0.067, ACIER * 0.92), (0.3005, 0.3165, CUIVRE)))}


def roquette_68():
    """Roquette de 68 mm des hélicoptères : corps élancé, tête kaki, propulseur gris, ailettes ouvertes à l'arrière."""
    R = 0.034
    corps(ogive(R, 0.22, 0.004, 12) + [(0.222, R), (0.520, R), (0.522, R * 0.97), (1.300, R * 0.97), (1.302, R * 1.02),
                                       (1.385, R * 1.02), (1.395, R * 0.9), (1.395, 0.024), (1.360, 0.013), (1.360, 0.0)], n=32)
    ailerons([(0.033, 1.315, 1.385, 0.003), (0.060, 1.322, 1.390, 0.0025), (0.090, 1.335, 1.395, 0.002)], CROIX,
             plan='ailette', sorte='ailette', forme=TOLE, courbe=4.0)
    kaki = np.array((104, 106, 74)) / 255
    gris = np.array((150, 152, 148)) / 255
    t = []
    for a in (0, 180):
        t += [('ROQUETTE 68 MM', 0.016, 0.86, a, NOIR, 'long'), ('LOT 7-28', 0.008, 0.40, a, JAUNE_OTAN, 'long')]
    return {
        'corps': peindre_corps(kaki, 0.068, 1611, zones=((0.521, 1.301, gris), (0.300, 0.320, JAUNE_OTAN), (1.301, 1.4, GRIS_FONCE)),
                               nu=((0.0, 0.050, ACIER),), joints=(0.050, 0.221, 0.521, 1.301), vis=((0.505, 6, 0.0018, 0),),
                               textes=t, suie=1.33, creux=(1.365, 0.026)),
        'ailette': peindre_aileron(ACIER * 0.72, 0.068, 1621, attaque=0.3),
    }

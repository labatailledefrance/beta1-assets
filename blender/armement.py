# Armes et outils portés, vus seuls (E-01) : encyclopédie, et tout ce qui les montrera de près. Les armes dans les
# mains des soldats sont celles d'armes.py, faites avec leur corps.
#
# Modélisés par le projet, sans source (CC-BY-SA-4.0) : cotes publiques, le reste approché, à vérifier. Même format et
# même dossier que les véhicules, un fichier par modèle : le client ne charge que l'arme qu'il montre. Repère : mètres,
# origine au sommet de la poignée (outils et matériel : au milieu), +X vers la bouche, +Y gauche, +Z haut.
#
# blender -b --factory-startup -P blender/armement.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue ; des noms : seulement ces modèles, pour un essai).
import sys, os

SORTIE = sys.argv[sys.argv.index('--') + 1:][1]
SEULS = set(sys.argv[sys.argv.index('--') + 3:])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import formes
import nappes
import mecanique
from fusils import fusil_de_chasse, glock_17, hecate_ii, hk416f, hk416f_lg, hk416f_silencieux, hk417, scar_h_pr
from materiel import (at4_cs, bouclier, brancard, drone_leger, grenade, grenade_incendiaire, lance_flammes, lbd, masse,
                      pelle, poste_akeron_mp)
from mitrailleuses import mag_58, minimi, mitrailleuse_12_7

# (nom, construction, taille de la texture, texels par décimètre au plus, portée de l'ombre (m)).
MODELES = [
    ('hk416f', hk416f, (2048, 1024), 300.0, 0.03),
    ('hk416f-lg', hk416f_lg, (2048, 1024), 300.0, 0.03),
    ('hk416f-silencieux', hk416f_silencieux, (2048, 1024), 300.0, 0.03),
    ('glock-17', glock_17, (1024, 1024), 400.0, 0.015),
    ('hk417', hk417, (2048, 1024), 300.0, 0.03),
    ('scar-h-pr', scar_h_pr, (2048, 1024), 300.0, 0.03),
    ('hecate-ii', hecate_ii, (2048, 1024), 300.0, 0.04),
    ('minimi', minimi, (2048, 1024), 300.0, 0.03),
    ('mag-58', mag_58, (2048, 2048), 300.0, 0.06),
    ('mitrailleuse-12-7', mitrailleuse_12_7, (2048, 2048), 300.0, 0.08),
    ('fusil-de-chasse', fusil_de_chasse, (2048, 1024), 300.0, 0.03),
    ('at4-cs', at4_cs, (2048, 1024), 200.0, 0.04),
    ('poste-akeron-mp', poste_akeron_mp, (2048, 2048), 200.0, 0.12),
    ('lance-flammes', lance_flammes, (2048, 2048), 200.0, 0.10),
    ('lbd', lbd, (2048, 1024), 300.0, 0.03),
    ('grenade', grenade, (1024, 512), 500.0, 0.012),
    ('grenade-incendiaire', grenade_incendiaire, (1024, 512), 500.0, 0.012),
    ('drone-leger', drone_leger, (1024, 1024), 300.0, 0.03),
    ('bouclier', bouclier, (2048, 1024), 150.0, 0.06),
    ('pelle', pelle, (2048, 1024), 200.0, 0.04),
    ('masse', masse, (1024, 1024), 250.0, 0.04),
    ('brancard', brancard, (2048, 1024), 120.0, 0.12),
]

for nom, construire, taille, densite, ombre in MODELES:
    if SEULS and nom not in SEULS:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    nappes.vider()
    formes.ICI[0] = 0       # grain des tubes : le même, que l'arme soit faite seule ou à la suite des autres
    nappes.atlas(*taille, densite, 20000.0)
    peintres = construire()
    mecanique.reduire()
    bords = mecanique.aretes()
    peintres = {s: mecanique.user_aretes(peintres[s], w) for s, w in bords.items()}
    nappes.modele(nom, nappes.CONSTRUCTION, (1.0, 0.0, 0.0), peintres, SORTIE, ombre=ombre)

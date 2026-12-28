# Constructions d'une base et largage de fret (E-01) -> modeles/constructions-projet.p24v.
#
# Modélisées par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers, aux dimensions de
# leur emprise (mod `base`, constructions/*.toml) ; formes relevées sur des photographies
# (approchées, à vérifier).
#
# Construction et peinture : nappes.py et formes.py ; un module par famille. Repère : mètres,
# +X longueur, +Y gauche, +Z haut, origine au sol, au centre de l'emprise.
#
# blender -b --factory-startup -P blender/constructions.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue ; des noms : seulement ces modèles, pour un essai).
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import nappes
from aires import emplacement_chasseur, emplacement_gros_porteur, zone_de_poser
from atelier import atelier_maintenance
from conteneurs import abri_modulaire
from controle import point_de_controle
from defenses import barbeles, chevaux_de_frise, mur_de_sacs, tour
from depots import depot_carburant, depot_munitions
from energie import eclairage_perimetre, groupe_electrogene, point_traitement_eau
from fortifications import gabion, mur_de_beton
from incinerateur import incinerateur
from largage import elingues, plateforme, plateforme_vide, voile, voile_affalee
from maritimes import conteneur_20, conteneur_40
from ponts import pont_assaut, pont_flottant
from terrassements import champ_de_mines, fosse_commune, piste_sommaire
from toiles import filet, hopital, tente

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]

# (nom servi, construction, atlas en texels (et sa densité au plus, en texels par mètre), portée de l'occlusion ambiante en
# mètres).
MODELES = [
    ('sacs-de-sable', mur_de_sacs, (1024, 1024), 0.35),
    ('reseau-barbeles', barbeles, (256, 256), 0.5),
    ('chevaux-de-frise', chevaux_de_frise, (1024, 512), 0.5),
    ('tour-de-guet', tour, (2048, 1536), 1.0),
    ('tente', tente, (2048, 1536), 1.2),
    ('hopital-de-campagne', hopital, (3072, 2048), 1.4),
    ('filet-de-camouflage', filet, (1536, 1536), 0.3),
    ('zone-de-poser-helicoptere', zone_de_poser, (2048, 2304), 0.4),
    ('emplacement-avion', emplacement_chasseur, (2048, 1536), 0.4),
    ('emplacement-avion-gros-porteur', emplacement_gros_porteur, (2560, 2656), 0.4),
    ('plateforme-largage-lourd', plateforme, (2560, 2304), 0.4),
    ('plateforme-largage-lourd-vide', plateforme_vide, (2048, 1024), 0.3),
    ('elingues-largage', elingues, (256, 256), 0.3),
    ('voile-largage', voile, (1024, 1024), 2.5),
    ('voile-largage-affalee', voile_affalee, (1024, 768), 0.6),
    ('abri-modulaire', abri_modulaire, (2048, 1280), 0.6),
    ('depot-carburant', depot_carburant, (2560, 1536), 0.6),
    ('depot-munitions', depot_munitions, (3072, 2048), 0.8),
    ('incinerateur', incinerateur, (3072, 2048), 0.8),
    ('groupe-electrogene', groupe_electrogene, (2048, 1536), 0.4),
    ('eclairage-perimetre', eclairage_perimetre, (2048, 1536), 0.4),
    ('point-traitement-eau', point_traitement_eau, (3072, 3072), 0.6),
    ('atelier-maintenance', atelier_maintenance, (4096, 3072), 1.2),
    ('point-de-controle', point_de_controle, (3072, 2048), 0.4),
    ('champ-de-mines', champ_de_mines, (2048, 1536), 0.3),
    ('fosse-commune', fosse_commune, (3072, 2048), 0.5),
    ('piste-sommaire', piste_sommaire, (3072, 2048), 0.4),
    ('pont-assaut', pont_assaut, (3072, 3072), 0.6),
    ('pont-flottant', pont_flottant, (3072, 3072), 0.5),
    ('hesco', gabion, (1536, 1024, 380.0), 0.3),
    ('bremer', mur_de_beton, (2048, 1024), 0.6),
    ('conteneur-20', conteneur_20, (2048, 1280), 0.5),
    ('conteneur-40', conteneur_40, (2560, 1280), 0.5),
]

faits = []
for nom, construire, taille, ombre in MODELES:
    if SEULS and nom not in SEULS:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    nappes.vider()
    nappes.atlas(*taille)
    peintres = construire()
    faits.append(nappes.assembler(nom, nappes.CONSTRUCTION, (1.0, 0.0, 0.0), peintres, ombre=ombre, sol=True))
nappes.ecrire_modeles('constructions-projet.p24v', SORTIE, faits)

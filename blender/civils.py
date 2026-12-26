# Véhicules civils et de service (E-01) -> modeles/vehicules/<nom>.p24v, et leurs épaves, rassemblées dans
# modeles/epaves-projet.p24v ; format de militaires.py.
#
# Modélisés par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers, sans marque. Les formes sont dans les
# modules importés ; outils communs : roulants.py ; construction et sortie : nappes.py. Repère : mètres, +X
# avant, +Y gauche, +Z haut, origine au sol, au centre.
#
# blender -b --factory-startup -P blender/civils.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue ; des noms : seulement ces modèles, pour un essai).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import engins
import nappes
import pompiers
import routiers
from agricoles import epave_agricole, neuf_agricole
from chalutier import epave_bateau_de_peche
from deux_roues import epave_deux_roues, neuf_deux_roues
from voilier import epave_voilier
from voitures import epave, neuve

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]

# (nom servi, construction, atlas en texels, portée de l'occlusion ambiante en mètres) ; la construction rend les
# peintres. Une épave est une construction : elle ne roule plus.
VEHICULES = [
    ('citadine', neuve('citadine'), (2048, 1024), 0.6),
    ('berline', neuve('berline'), (2048, 1024), 0.6),
    ('break', neuve('break'), (2048, 1024), 0.6),
    ('suv', neuve('suv'), (2048, 1024), 0.6),
    ('fourgonnette', neuve('fourgonnette'), (2048, 1024), 0.6),
    ('fourgon', neuve('fourgon'), (2048, 1536), 0.6),
    ('voiture-gendarmerie', neuve('voiture-gendarmerie'), (2048, 1536), 0.6),
    ('fourgon-gendarmerie', neuve('fourgon-gendarmerie'), (2048, 2048), 0.6),
    ('ambulance', neuve('ambulance'), (2048, 2048), 0.6),
    ('camion-porteur', routiers.neuve('camion-porteur'), (2048, 2048), 0.8),
    ('semi-remorque', routiers.neuve('semi-remorque'), (3072, 2048), 0.8),
    ('camion-citerne-civil', routiers.neuve('camion-citerne-civil'), (3072, 2048), 0.8),
    ('fourgon-pompe', pompiers.neuve('fourgon-pompe'), (3072, 2048), 0.8),
    ('camion-citerne-feux-forets', pompiers.neuve('camion-citerne-feux-forets'), (3072, 2048), 0.8),
    ('echelle-pompiers', pompiers.neuve('echelle-pompiers'), (3072, 2560), 0.8),
    ('bus', routiers.neuve('bus'), (3072, 2048), 0.8),
    ('car', routiers.neuve('car'), (3072, 2048), 0.8),
    ('pelle-mecanique', engins.neuf('pelle-mecanique'), (3072, 2048), 0.8),
    ('chargeuse', engins.neuf('chargeuse'), (3072, 2048), 0.8),
    ('bulldozer', engins.neuf('bulldozer'), (3072, 2048), 0.8),
    ('grue-mobile', engins.neuf('grue-mobile'), (3072, 2560), 0.8),
    ('tracteur-agricole', neuf_agricole('tracteur-agricole'), (3072, 2560), 0.6),
    ('remorque-agricole', neuf_agricole('remorque-agricole'), (3072, 2048), 0.6),
    ('moto-civile', neuf_deux_roues('moto-civile'), (2048, 1024), 0.4),
    ('scooter', neuf_deux_roues('scooter'), (2048, 1024), 0.4),
]
EPAVES = [
    ('epave-citadine', epave('citadine'), (2048, 1024), 0.6),
    ('epave-berline', epave('berline'), (2048, 1024), 0.6),
    ('epave-break', epave('break'), (2048, 1024), 0.6),
    ('epave-suv', epave('suv'), (2048, 1024), 0.6),
    ('epave-fourgonnette', epave('fourgonnette'), (2048, 1024), 0.6),
    ('epave-fourgon', epave('fourgon'), (2048, 1536), 0.6),
    ('epave-ambulance', epave('ambulance'), (2048, 1536), 0.6),
    ('epave-camion-porteur', routiers.epave('camion-porteur'), (2048, 2048), 0.8),
    ('epave-semi-remorque', routiers.epave('semi-remorque'), (3072, 2048), 0.8),
    ('epave-camion-citerne-civil', routiers.epave('camion-citerne-civil'), (3072, 2048), 0.8),
    ('epave-bus', routiers.epave('bus'), (3072, 2048), 0.8),
    ('epave-car', routiers.epave('car'), (3072, 2048), 0.8),
    ('epave-pelle-mecanique', engins.carcasse('pelle-mecanique'), (3072, 2048), 0.8),
    ('epave-chargeuse', engins.carcasse('chargeuse'), (3072, 2048), 0.8),
    ('epave-bulldozer', engins.carcasse('bulldozer'), (3072, 2048), 0.8),
    ('epave-grue-mobile', engins.carcasse('grue-mobile'), (3072, 2560), 0.8),
    ('epave-tracteur-agricole', epave_agricole('tracteur-agricole'), (3072, 2560), 0.6),
    ('epave-remorque-agricole', epave_agricole('remorque-agricole'), (3072, 2048), 0.6),
    ('epave-moto-civile', epave_deux_roues('moto-civile'), (2048, 1024), 0.4),
    ('epave-scooter', epave_deux_roues('scooter'), (2048, 1024), 0.4),
    ('epave-bateau-de-peche', epave_bateau_de_peche, (4096, 2048), 1.2),
    ('epave-voilier', epave_voilier, (2048, 2048), .8),
]


def assembler(nom, construire, taille, ombre, genre):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    nappes.vider()
    nappes.atlas(*taille, densite=400.0, soudure=4000.0)
    peintres = construire()
    return nappes.assembler(nom, genre, (1.0, 0.0, 0.0), peintres, ombre=ombre, sol=True)


for nom, *reste in VEHICULES:
    if not SEULS or nom in SEULS:
        nappes.ecrire_modeles(f'vehicules/{nom}.p24v', SORTIE, [assembler(nom, *reste, 0)])
faits = [assembler(nom, *reste, nappes.CONSTRUCTION) for nom, *reste in EPAVES if not SEULS or nom in SEULS]
if faits:
    nappes.ecrire_modeles('epaves-projet.p24v', SORTIE, faits)

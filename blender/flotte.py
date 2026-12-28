# Navires (E-01) -> modeles/vehicules/<nom>.p24v, format décrit dans glb.py.
#
# Modélisés par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers : des coques calculées sur leurs lignes
# d'eau, aux cotes publiques ; les cotes de détail sont relevées sur des photographies (approchées, à vérifier).
#
# Outils : coques.py, navires.py et nappes.py. Repère : mètres, +X avant, +Y gauche (bâbord), +Z haut, origine à la
# flottaison, au milieu de la coque.
#
# blender -b --factory-startup -P blender/flotte.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue.)
import bpy, sys, os

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nappes import *
from brf import brf
from chalutier import bateau_de_peche
from charles_de_gaulle import porte_avions
from chasseur import chasseur_de_mines
from drone_surface import drone_de_surface
from fdi import fdi
from fremm import fremm
from cargos import cargo
from paquebot import paquebot
from patrouilleur60 import patrouilleur_de_60
from patrouilleur import patrouilleur
from pneumatique import pneumatique
from porte_conteneurs import porte_conteneurs
from suffren import suffren
from vedettes import Cotiere, Fluviale, Maritime, vedette
from voilier import voilier

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]

# nom, construction (rend les peintres), atlas, portée de l'occlusion (m)
MODELES = [
    ('charles-de-gaulle', porte_avions, (4096, 4096), 5.0),
    ('sna-suffren', suffren, (4096, 2048), 2.0),
    ('fremm-asm', fremm(False), (4096, 4096), 4.0),
    ('fremm-da', fremm(True), (4096, 4096), 4.0),
    ('fdi', fdi, (4096, 4096), 4.0),
    ('brf', brf, (4096, 4096), 5.0),
    ('chasseur-de-mines', chasseur_de_mines, (4096, 2048), 2.0),
    ('patrouilleur-oceanique', patrouilleur, (4096, 4096), 2.5),
    ('patrouilleur-antilles-guyane', patrouilleur_de_60, (4096, 4096), 2.2),
    ('vedette-cotiere', vedette(Cotiere), (4096, 2048), 1.5),
    ('vedette-gendarmerie-maritime', vedette(Maritime), (2048, 2048), 1.2),
    ('vedette-fluviale', vedette(Fluviale), (2048, 2048), .8),
    ('vraquier', cargo('vraquier'), (4096, 4096), 5.0),
    ('petrolier', cargo('petrolier'), (4096, 4096), 5.0),
    ('porte-conteneurs', porte_conteneurs, (4096, 2560), 4.0),
    ('paquebot', paquebot, (4096, 4096), 1.8),
    ('bateau-de-peche', bateau_de_peche, (4096, 2048), 1.2),
    ('voilier', voilier, (2048, 2048), .8),
    ('drone-de-surface', drone_de_surface, (2048, 2048), .8),
    ('canot-commandos', pneumatique, (2048, 2048), .5),
]


def main():
    for nom, construire, (large, haut), ombre in MODELES:
        if SEULS and nom not in SEULS:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        vider()
        atlas(large, haut)
        modele(nom, NAVIRE, (1.0, 0.0, 0.0), construire(), SORTIE, ombre=ombre)


main()

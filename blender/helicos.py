# Hélicoptères (E-01) -> modeles/vehicules/<nom>.p24v, format de militaires.py.
#
# Modélisés par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers : des surfaces calculées aux cotes
# publiques ; les cotes de détail sont relevées sur des photographies (approchées, à vérifier).
#
# NH90 NFH Caïman Marine : 16,1 m, rotor de 16,3 m, radar ventral, boule optronique sous le nez.
# Caracal (H225M) : 16,8 m, rotor à cinq pales de 16,2 m, perche de ravitaillement, mitrailleuses de sabord.
# Guépard (H160M) : 14 m, rotor de 13,4 m aux pales en double flèche, empennage biplan, fenestron ; armée de Terre,
# armée de l'Air et de l'Espace, Marine.
# Gazelle (SA341, SA342) : 9,5 m, rotor de 10,5 m, fenestron, patins ; canon de 20 mm, HOT, viseur Viviane, Mistral.
#
# Outils : cellule.py et nappes.py, dans le repère s (distance au nez), y (gauche), z (hauteur au sol).
# Pièces : la caisse, le rotor principal (axe Z), le rotor de queue (axe Y), puis le train et ses logements (rôle
# TRAIN), que le client replie en vol. Repère de sortie : mètres, +X avant, +Y gauche, +Z haut, origine au sol,
# sous le rotor.
#
# blender -b --factory-startup -P blender/helicos.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue.)
import bpy, sys, os, math
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nappes
from nappes import *
from cellule import *
from nh90 import nh90
from caracal import caracal
from guepard import guepard
from gazelle import gazelle

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]
HELICOPTERE = 1      # genre, dans militaires.py

# nom, construction (rend les peintres, l'abscisse du rotor et les pièces mobiles), atlas
MODELES = [
    ('nh90-nfh', nh90, (4096, 4096)),
    ('caracal', caracal, (4096, 4096)),
    ('guepard-terre', guepard('terre'), (4096, 4096)),
    ('guepard-air', guepard('air'), (4096, 4096)),
    ('guepard-marine', guepard('marine'), (4096, 4096)),
    ('gazelle-canon', gazelle('canon'), (4096, 2048)),
    ('gazelle-hot', gazelle('hot'), (4096, 2048)),
    ('gazelle-viviane', gazelle('viviane'), (4096, 2048)),
    ('gazelle-mistral', gazelle('mistral'), (4096, 2048)),
]


def main():
    for nom, construire, (large, haut) in MODELES:
        if SEULS and nom not in SEULS:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        vider()
        atlas(large, haut)
        peintres, s, mobiles = construire()
        modele(nom, HELICOPTERE, (-1.0, s, 0.0), peintres, SORTIE, ombre=1.4, mobiles=mobiles)


main()

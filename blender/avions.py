# Avions et drones (E-01) -> modeles/vehicules/<nom>.p24v.
#
# Modélisés par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers : des surfaces calculées aux cotes
# publiques ; les cotes de détail sont relevées sur des photographies (approchées, à vérifier).
#
# Outils : voilure.py, cellule.py et nappes.py, dans le repère s (distance au nez), y (gauche), z (hauteur au sol).
# Pièces : la caisse, les hélices (axe X), puis le train et ses logements (rôle TRAIN), que le client replie en vol.
# Repère de sortie : mètres, +X avant, +Y gauche, +Z haut, origine sous l'aile, dans l'axe du fuselage (avions) ou
# au sol (drones) : le client relève un avion sur ses roues.
#
# blender -b --factory-startup -P blender/avions.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue.)
import bpy, sys, os

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nappes import *
from hercules import hercules
from bombardiers_eau import canadair, dash8
from drones import patroller, reaper
from mirage import mirage
from spyranger import spyranger

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]
DRONE = 3               # genre, dans glb.py

# nom, genre, construction (rend les peintres, les hélices, les pièces mobiles, l'abscisse et la hauteur de l'origine), atlas
# (voir `nappes.atlas`), portée de l'occlusion (m)
MODELES = [
    ('c-130h', AVION, hercules('h'), (4096, 4096), 2.5),
    ('c-130j', AVION, hercules('j'), (4096, 4096), 2.5),
    ('kc-130j', AVION, hercules('kc'), (4096, 4096), 2.5),
    ('canadair-cl415', AVION, canadair, (4096, 4096), 2.0),
    ('dash8-q400mr', AVION, dash8, (4096, 4096), 2.2),
    ('mirage-2000d-strike', AVION, mirage('d'), (4096, 2048), 1.6),
    ('mirage-2000-5f', AVION, mirage('5f'), (4096, 2048), 1.6),
    ('mq-9-reaper', DRONE, reaper, (4096, 2048), 1.2),
    ('patroller', DRONE, patroller, (4096, 2048), 1.0),
    ('spyranger', DRONE, spyranger, (2048, 1024, 1000.0, 10000.0), .15),
]


def main():
    for nom, genre, construire, taille, ombre in MODELES:
        if SEULS and nom not in SEULS:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        vider()
        atlas(*taille)
        peintres, rotors, mobiles, (s, z) = construire()
        modele(nom, genre, (-1.0, s, -z), peintres, SORTIE, rotors, ombre, mobiles=mobiles)


main()

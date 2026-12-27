# Monuments (B-02, E-01) -> modeles/vehicules/<nom>.p24v, format de militaires.py.
#
# Modélisés par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers, sur l'emprise de leurs bâtiments dans la BD TOPO ;
# élévations relevées sur des photographies (approchées, à vérifier). Le mod `base` dit où ils se posent (`monuments/*.toml`).
#
# Construction et peinture : nappes.py et formes.py ; un module par monument. Repère : mètres, +X vers le devant, +Y à gauche,
# +Z haut, origine au sol. Un monument dépasse ce que tient un maillage : il est fait de pièces fixes.
#
# blender -b --factory-startup -P blender/monuments.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue ; des noms : seulement ces modèles, pour un essai).
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import nappes
from abbaye import abbaye
from chambord import chambord
from eiffel import tour_eiffel

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]

# (nom servi, construction, atlas en texels, texels par mètre au plus, portée de l'occlusion ambiante en mètres, posé à plat).
MODELES = [
    ('tour-eiffel', tour_eiffel, (4096, 2048), 60.0, 8.0, True),
    ('mont-saint-michel', abbaye, (4096, 4096), 40.0, 7.0, False),
    ('chambord', chambord, (4096, 4096), 40.0, 7.0, True),
]

for nom, construire, taille, densite, ombre, sol in MODELES:
    if SEULS and nom not in SEULS:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    nappes.vider()
    nappes.atlas(*taille, densite, 500.0)
    peintres = construire()
    fixes = [(nappes.CAISSE, 2, 0, (0.0, 0.0, 0.0))] * max(n.piece for n in nappes.NAPPES)
    nappes.modele(nom, nappes.CONSTRUCTION, (1.0, 0.0, 0.0), peintres, SORTIE, ombre=ombre, sol=sol, mobiles=fixes)

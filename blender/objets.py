# Cargaison posée au sol ou portée (E-01, D-05) -> modeles/objets-projet.p24v, format de militaires.py.
#
# Modélisée par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers. Construction et peinture :
# nappes.py et formes.py. Repère : mètres, +X longueur, +Y gauche, +Z haut, origine au sol, au centre.
#
# blender -b --factory-startup -P blender/objets.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue ; des noms : seulement ces modèles, pour un essai).
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import nappes
from colis import (boite_munitions, caisse_munitions, caisse_ouverte, palette, palette_munitions, palette_obus,
                   palette_vivres)

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]

# (nom servi, construction, atlas en texels, texels par mètre au plus, portée de l'occlusion en mètres).
MODELES = [
    ('caisse-munitions', caisse_munitions, (1024, 1024), 700.0, 0.12),
    ('caisse-munitions-ouverte', caisse_ouverte, (1024, 1024), 700.0, 0.15),
    ('boite-munitions', boite_munitions, (512, 512), 900.0, 0.08),
    ('palette', palette, (1024, 1024), 500.0, 0.15),
    ('palette-chargee', palette_munitions, (2048, 1536), 500.0, 0.25),
    ('palette-vivres', palette_vivres, (2048, 1536), 500.0, 0.25),
    ('palette-obus', palette_obus, (1024, 1024), 600.0, 0.2),
]

faits = []
for nom, construire, taille, densite, ombre in MODELES:
    if SEULS and nom not in SEULS:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    nappes.vider()
    nappes.atlas(*taille, densite, 10000.0)
    peintres = construire()
    faits.append(nappes.assembler(nom, nappes.CONSTRUCTION, (1.0, 0.0, 0.0), peintres, ombre=ombre, sol=True))
nappes.ecrire_modeles('objets-projet.p24v', SORTIE, faits)

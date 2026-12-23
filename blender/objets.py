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
from bidons import (fut_seul, jerrican_eau, jerrican_seul, palette_futs, palette_jerricans, palette_jerricans_eau,
                    tas_futs, tas_jerricans, tas_jerricans_eau)
from colis import (boite_munitions, caisse_munitions, caisse_ouverte, palette, palette_munitions, palette_obus,
                   palette_vivres)
from fils import palette_barbeles, tas_barbeles
from piles import (palette_autres_munitions, palette_bois, palette_cartons, palette_gabions, palette_sacs,
                   tas_autres_munitions, tas_bois, tas_caisses, tas_cartons, tas_cartons_neutres, tas_gabions,
                   tas_missiles, tas_palettes, tas_sacs)

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]

# (nom servi, construction, atlas en texels, texels par mètre au plus, portée de l'occlusion en mètres).
MODELES = [
    ('caisse-munitions', caisse_munitions, (1024, 1024), 700.0, 0.12),
    ('caisse-munitions-ouverte', caisse_ouverte, (1024, 1024), 700.0, 0.15),
    ('boite-munitions', boite_munitions, (512, 512), 900.0, 0.08),
    ('palette', palette, (1024, 1024), 500.0, 0.15),
    ('fut', fut_seul, (1024, 1024), 500.0, 0.25),
    ('jerrican', jerrican_seul, (1024, 512), 700.0, 0.12),
    ('jerrican-eau', jerrican_eau, (1024, 512), 700.0, 0.12),
    # Piles des dépôts : `palette-<famille>` et `tas-<famille>` (voir piles.py).
    ('palette-cartouches', palette_munitions, (2048, 1536), 500.0, 0.25),
    ('palette-vivres', palette_vivres, (2048, 1536), 500.0, 0.25),
    ('palette-obus', palette_obus, (1024, 1024), 500.0, 0.2),
    ('palette-munitions', palette_autres_munitions, (1024, 1024), 500.0, 0.25),
    ('palette-cartons', palette_cartons, (1024, 1024), 500.0, 0.25),
    ('palette-sacs', palette_sacs, (1024, 1024), 500.0, 0.25),
    ('palette-bois', palette_bois, (2048, 512), 500.0, 0.25),
    ('palette-gabions', palette_gabions, (2048, 512), 500.0, 0.25),
    ('tas-cartouches', tas_caisses, (1024, 1024), 500.0, 0.25),
    ('tas-munitions', tas_autres_munitions, (1024, 1024), 500.0, 0.25),
    ('tas-missiles', tas_missiles, (2048, 512), 500.0, 0.25),
    ('tas-vivres', tas_cartons, (1024, 1024), 500.0, 0.25),
    ('tas-cartons', tas_cartons_neutres, (1024, 1024), 500.0, 0.25),
    ('tas-sacs', tas_sacs, (1024, 1024), 500.0, 0.25),
    ('tas-bois', tas_bois, (2048, 512), 500.0, 0.25),
    ('tas-gabions', tas_gabions, (2048, 512), 500.0, 0.25),
    ('tas-palettes', tas_palettes, (1024, 1024), 500.0, 0.25),
    ('palette-futs', palette_futs, (2048, 1024), 500.0, 0.25),
    ('tas-futs', tas_futs, (1024, 1024), 500.0, 0.25),
    ('palette-jerricans', palette_jerricans, (1536, 1024), 500.0, 0.25),
    ('tas-jerricans', tas_jerricans, (1024, 1024), 500.0, 0.25),
    ('palette-jerricans-eau', palette_jerricans_eau, (1536, 1024), 500.0, 0.25),
    ('tas-jerricans-eau', tas_jerricans_eau, (1024, 1024), 500.0, 0.25),
    ('palette-barbeles', palette_barbeles, (1024, 1024), 500.0, 0.25),
    ('tas-barbeles', tas_barbeles, (512, 512), 500.0, 0.2),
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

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
from mobilier import (abribus, banc, feu_tricolore, lampadaire, panneau_cedez, panneau_danger, panneau_direction,
                      panneau_limite, panneau_priorite, panneau_sens_interdit, panneau_stop, poubelle)
from parachute import parachute
from piles import (palette_autres_munitions, palette_bois, palette_cartons, palette_gabions, palette_sacs,
                   tas_autres_munitions, tas_bois, tas_caisses, tas_cartons, tas_cartons_neutres, tas_gabions,
                   tas_missiles, tas_palettes, tas_sacs)
from stocks import (citerne_souple, cuve_eau, cuve_retardant, palette_acier, palette_cuivre, palette_laiton,
                    palette_plomb, sac_mortuaire, sac_sable, sac_vivres, tas_chenilles, tas_corps, tas_pneus, tas_tubes)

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
    ('palette-cuve-eau', cuve_eau, (2048, 1536), 500.0, 0.25),
    ('palette-cuve-retardant', cuve_retardant, (2048, 1536), 500.0, 0.25),
    ('palette-acier', palette_acier, (2048, 1536), 500.0, 0.25),
    ('palette-cuivre', palette_cuivre, (2048, 1536), 500.0, 0.25),
    ('palette-laiton', palette_laiton, (1536, 1024), 500.0, 0.25),
    ('palette-plomb', palette_plomb, (1024, 1024), 500.0, 0.25),
    ('tas-pneus', tas_pneus, (2048, 1536), 400.0, 0.4),
    ('tas-chenilles', tas_chenilles, (2048, 1024), 400.0, 0.4),
    ('tas-tubes', tas_tubes, (2048, 1024), 400.0, 0.3),
    ('tas-corps', tas_corps, (2048, 1536), 400.0, 0.3),
    ('sac-mortuaire', sac_mortuaire, (1024, 1024), 500.0, 0.2),
    ('sac-vivres', sac_vivres, (512, 512), 600.0, 0.1),
    ('sac-de-sable', sac_sable, (512, 512), 600.0, 0.1),
    ('citerne-souple', citerne_souple, (2048, 2048), 250.0, 0.6),
    ('parachute', parachute, (1024, 1024), 200.0, 1.2),
    # Mobilier urbain et signalisation.
    ('lampadaire', lampadaire, (1024, 1024), 300.0, 0.4),
    ('feu-tricolore', feu_tricolore, (1024, 1024), 400.0, 0.3),
    ('abribus', abribus, (2048, 2048), 350.0, 0.6),
    ('poubelle', poubelle, (1024, 1024), 500.0, 0.3),
    ('banc', banc, (1024, 512), 500.0, 0.3),
    ('panneau-signalisation', panneau_limite, (1024, 512), 500.0, 0.2),
    ('panneau-stop', panneau_stop, (1024, 512), 500.0, 0.2),
    ('panneau-cedez-le-passage', panneau_cedez, (1024, 512), 500.0, 0.2),
    ('panneau-danger', panneau_danger, (1024, 512), 500.0, 0.2),
    ('panneau-sens-interdit', panneau_sens_interdit, (1024, 512), 500.0, 0.2),
    ('panneau-priorite', panneau_priorite, (1024, 512), 500.0, 0.2),
    ('panneau-direction', panneau_direction, (1024, 1024), 500.0, 0.3),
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

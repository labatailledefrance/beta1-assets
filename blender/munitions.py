# Munitions en vol (E-01) -> modeles/vehicules/<nom>.p24v, format de militaires.py : un fichier par
# munition, nommée comme sa ressource.
#
# Modélisées par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers, aux dimensions publiques ;
# formes et marques relevées sur des photographies (approchées, à vérifier), sans emblème de fabricant.
# Le client oriente chacune sur sa trajectoire : origine au milieu de sa longueur, +X vers l'avant.
#
# Construction et peinture : nappes.py, formes.py et projectiles.py ; bombes et obus dans bombes.py,
# missiles dans missiles.py.
#
# blender -b --factory-startup -P blender/munitions.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue ; des noms : seulement ces modèles, pour un essai).
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import nappes
from bombes import aasm, bonus, eclairant, explosif, fumigene, gbu, guide, obus_76, roquette_227, roquette_68
from missiles import (akeron_mp, asmp_a, aster, exocet, hellfire, hot, m51, mdcn, meteor, mica, mistral, scalp, vt1)

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]

# (nom servi, construction, longueur en mètres, atlas en texels, portée de l'occlusion ambiante en mètres).
MODELES = [
    ('aasm-hammer', aasm(), 3.10, (2048, 1024), 0.25),
    ('aasm-hammer-incendiaire', aasm(incendiaire=True), 3.10, (2048, 1024), 0.25),
    ('gbu', gbu, 3.27, (2048, 1024), 0.25),
    ('obus-155-explosif', explosif, 0.80, (1024, 640), 0.05),
    ('obus-155-fumigene', fumigene, 0.80, (1024, 640), 0.05),
    ('obus-155-eclairant', eclairant, 0.80, (1024, 640), 0.05),
    ('obus-155-bonus', bonus, 0.898, (1024, 640), 0.05),
    ('obus-155-guide', guide, 1.00, (1024, 768), 0.08),
    ('roquette-227', roquette_227, 3.94, (2048, 768), 0.20),
    ('roquette-68', roquette_68, 1.395, (1536, 512), 0.08),
    ('obus-76', obus_76, 0.352, (1024, 640), 0.03),
    ('akeron-mp', akeron_mp, 1.30, (1536, 768), 0.12),
    ('hellfire', hellfire, 1.63, (1536, 1024), 0.15),
    ('hot', hot, 1.30, (1536, 768), 0.12),
    ('mistral', mistral, 1.86, (2048, 512), 0.08),
    ('vt1', vt1, 2.29, (2048, 768), 0.15),
    ('mica', mica, 3.10, (2048, 768), 0.18),
    ('meteor', meteor, 3.65, (2048, 1024), 0.20),
    ('aster-15', aster('ASTER 15', 4.20), 4.20, (2048, 1280), 0.25),
    ('aster-30', aster('ASTER 30', 4.90), 4.90, (2048, 1280), 0.25),
    ('exocet', exocet, 4.70, (2048, 1536), 0.30),
    ('mdcn', mdcn, 5.30, (2048, 1536), 0.40),
    ('scalp', scalp, 5.10, (2048, 1536), 0.40),
    ('asmp-a', asmp_a, 5.38, (2048, 1536), 0.35),
    ('m51', m51, 12.00, (2048, 1408), 1.20),
]

for nom, construire, longueur, taille, ombre in MODELES:
    if SEULS and nom not in SEULS:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    nappes.vider()
    nappes.atlas(*taille, densite=2000.0, soudure=10000.0)
    peintres = construire()
    nappes.modele(nom, nappes.AVION, (-1.0, longueur / 2, 0.0), peintres, SORTIE, ombre=ombre)

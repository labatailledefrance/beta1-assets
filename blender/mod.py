# Modèle d'un mod (F-03) : un glTF binaire (.glb) -> .p24v, au format des modèles du client.
#
# Le modèle est pris tel quel, dans le repère du jeu : mètres, +X avant, +Y gauche, +Z haut dans Blender
# (en glTF, +X avant et +Y haut) ; origine au sol (véhicules, hélicoptères, constructions), au centre
# (avions, drones) ou à la flottaison (navires). Rien n'est recentré ni mis à l'échelle : ce que
# l'auteur voit dans Blender est ce que le jeu pose.
#
# Pièces mobiles, d'après le nom des nœuds : `tourelle`, `canon` et `rotor`, suivis ou non de
# `_1`, `_2`… ; l'origine du nœud est leur pivot. Tout le reste est fixe.
#
# blender -b --factory-startup -P blender/mod.py -- <modele.glb> <sortie.p24v> <identifiant> <genre>
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import *
from mathutils import Matrix

SOURCE, SORTIE, IDENTIFIANT, GENRE = sys.argv[sys.argv.index('--') + 1:]
# Genre, triangles près et loin : ceux des modèles de `base`.
GENRES = {
    'terrestre': (TERRESTRE, 12000, 1500),
    'helicoptere': (HELICOPTERE, 14000, 1800),
    'avion': (AVION, 12000, 1500),
    'drone': (DRONE, 4000, 500),
    'navire': (NAVIRE, 20000, 2500),
    'construction': (CONSTRUCTION, 6000, 600),
}
ROLES = [(re.compile(rf'^{nom}(_\d+)?$', re.IGNORECASE), role)
         for nom, role in (('tourelle', TOURELLE), ('canon', CANON), ('rotor', ROTOR))]
# Demi-étendue au plus (m) : au-delà, le client refuse le modèle (une erreur d'échelle, le plus souvent).
ETENDUE_MAX = 200.0

genre, pres, loin = GENRES[GENRE]
importer(SOURCE)
liste = pieces(ROLES)
liste, objs = elaguer(liste, [cuire(objets) for _, _, _, objets in liste])
presents = [o for o in objs if o is not None]
if not presents:
    raise RuntimeError(f'{IDENTIFIANT} : aucun maillage')
lo, hi = bornes_de(presents)
if max(max(abs(x) for x in lo), max(abs(x) for x in hi)) > ETENDUE_MAX:
    raise RuntimeError(f'{IDENTIFIANT} : modèle de plus de {ETENDUE_MAX:.0f} m autour de son origine')
if len(liste) > 32:
    raise RuntimeError(f'{IDENTIFIANT} : {len(liste)} pièces mobiles, 31 au plus')
ecrire([assembler(IDENTIFIANT, genre, list(zip(liste, objs)), Matrix.Identity(4), (pres, loin))], SORTIE)

# Véhicules terrestres faits par le projet (E-01) -> modeles/vehicules/<nom>.p24v.
#
# Modélisés par le projet (CC-BY-SA-4.0), sans maillage ni texture tiers. Cotes publiques, le reste relevé sur
# des photographies (approché, à vérifier). Les formes sont dans les modules importés ; outils communs :
# roulants.py ; construction et sortie : nappes.py. Repère : mètres, +X avant, +Y gauche, +Z haut, origine au
# sol, au centre de la caisse. Tourelles et lanceurs sont des pièces mobiles, que le client oriente.
#
# blender -b --factory-startup -P blender/terrestres.py -- <racine> <sortie> [nom…]
# (<racine> n'est pas lue ; des noms : seulement ces modèles, pour un essai).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import nappes
from buffalo import buffalo
from caesar import caesar_mk2
from caesar_mk1 import caesar_mk1
from camions import pplog
from centaure import centaure
from crotale import crotale_ng
from dcl import dcl
from deux_roues import moto_militaire
from ebg import ebg_vt
from egame import egame
from gbc import gbc_180
from griffon import griffon_genie, griffon_vss
from griffon_versions import griffon_epc, griffon_mepac, griffon_voa, griffon_vtt
from jaguar import jaguar
from leclerc import leclerc, leclerc_xlr
from lru import lru
from mamba import samp_t_mamba
from pfm import pfm_porteur
from petits_porteurs import fardier, quad_militaire
from porte_char import porte_char
from porteurs import ppld, ppt
from pvp import pvp
from serval import serval_ge, serval_genie, serval_lad, serval_mct, serval_mistral, serval_nrbc, serval_vpb
from souvim import souvim
from sprat import sprat
from trm import camion_citerne, trm_10000
from vbci import vbci_vpc
from vbci_vci import vbci_vci
from vbl import vb2l, vbl, vbl_porte_missiles, vbl_ultima
from vcp import vcp
from vps import vps
from vt4 import vt4

_RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]

# (nom servi, construction, atlas en texels, portée de l'occlusion ambiante en mètres). La construction rend
# les peintres et les pièces mobiles.
MODELES = [
    ('lru', lru, (3072, 2048), 0.8),
    ('leclerc', leclerc, (4096, 3072), 0.8),
    ('leclerc-xlr', leclerc_xlr, (4096, 3072), 0.8),
    ('vbl', vbl, (2048, 2048), 0.5),
    ('vbl-ultima', vbl_ultima, (2048, 2048), 0.5),
    ('vbl-porte-missiles', vbl_porte_missiles, (2048, 2048), 0.5),
    ('vb2l', vb2l, (2048, 2048), 0.5),
    ('caesar', caesar_mk1, (3072, 3072), 0.8),
    ('caesar-mk2', caesar_mk2, (3072, 3072), 0.8),
    ('pplog', pplog, (3072, 3072), 0.8),
    ('ppt', ppt, (3072, 3072), 0.8),
    ('depanneur-roues', ppld, (3072, 3072), 0.8),
    ('porte-char', porte_char, (4096, 3072), 0.8),
    ('trm-10000', trm_10000, (3072, 3072), 0.8),
    ('camion-citerne', camion_citerne, (3072, 3072), 0.8),
    ('vbmr-griffon-vss', griffon_vss, (3072, 2560), 0.7),
    ('vbmr-griffon-genie', griffon_genie, (3072, 2560), 0.7),
    ('vbmr-griffon', griffon_vtt, (3072, 2560), 0.7),
    ('vbmr-griffon-command', griffon_epc, (3072, 2560), 0.7),
    ('vbmr-griffon-voa', griffon_voa, (3072, 2560), 0.7),
    ('vbmr-griffon-mepac', griffon_mepac, (3072, 2560), 0.7),
    ('ebrc-jaguar', jaguar, (3072, 3072), 0.7),
    ('vbci', vbci_vci, (3072, 2560), 0.7),
    ('vbci-vpc', vbci_vpc, (3072, 2560), 0.7),
    ('vcp', vcp, (3072, 2560), 0.7),
    ('centaure', centaure, (3072, 2560), 0.7),
    ('serval-vpb', serval_vpb, (2048, 3072), 0.7),
    ('serval-mct', serval_mct, (2048, 3072), 0.7),
    ('serval-lad', serval_lad, (2048, 3072), 0.7),
    ('serval-mistral', serval_mistral, (2048, 3072), 0.7),
    ('serval-genie', serval_genie, (2048, 3072), 0.7),
    ('serval-nrbc', serval_nrbc, (2048, 3072), 0.7),
    ('serval-ge', serval_ge, (2048, 3072), 0.7),
    ('egame', egame, (3072, 2048), 0.7),
    ('ebg-vt', ebg_vt, (3072, 3072), 0.8),
    ('dcl', dcl, (3072, 3072), 0.8),
    ('sprat', sprat(True), (4096, 3072), 0.8),
    ('sprat-sans-travure', sprat(False), (3072, 3072), 0.8),
    ('pfm-porteur', pfm_porteur, (4096, 3072), 0.8),
    ('souvim-detection', souvim('detection'), (3072, 2560), 0.6),
    ('souvim-neutralisation', souvim('neutralisation'), (3072, 2560), 0.6),
    ('crotale-ng', crotale_ng, (3072, 3072), 0.8),
    ('samp-t-mamba', samp_t_mamba, (4096, 3072), 0.8),
    ('buffalo', buffalo, (3072, 3072), 0.8),
    ('moto', moto_militaire, (2048, 1024), 0.4),
    ('quad', quad_militaire, (2048, 1536), 0.4),
    ('fardier', fardier, (2048, 2048), 0.4),
    ('gbc-180', gbc_180, (3072, 3072), 0.8),
    ('vt4', vt4, (2560, 2560), 0.5),
    ('pvp', pvp, (2560, 2560), 0.6),
    ('vps', vps, (2560, 2560), 0.5),
]

# « lot:k/n » : le k-ième de n lots, que le Job fait faire à autant de Blender à la fois.
if SEULS and SEULS[0].startswith('lot:'):
    lot, lots = map(int, SEULS[0][4:].split('/'))
    SEULS = [nom for nom, *_ in MODELES[lot - 1::lots]]

for nom, construire, taille, ombre in MODELES:
    if SEULS and nom not in SEULS:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    nappes.vider()
    nappes.atlas(*taille, densite=400.0, soudure=4000.0)
    peintres, mobiles = construire()
    nappes.modele(nom, 0, (1.0, 0.0, 0.0), peintres, SORTIE, ombre=ombre, sol=True, mobiles=mobiles)

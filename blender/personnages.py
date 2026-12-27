# Personnages animés -> fichiers .vat (animation de sommets), modélisés par le projet (E-01).
# Corps, tenues, équipement et armes sont construits ici (corps.py, armes.py, tenues.py, soldats.py, gens.py,
# zombies.py) ; les animations sont celles du squelette CC0 de Quaternius, dont les bras et les appuis sont
# recalculés : l'homme armé tient son arme, le zombie tend les bras ; les gestes du travail, eux, sont du projet.
# Ordre des animations : humains, 0 attente, 1 course, 2 tir ou geste, 3 mort, 4 marche, puis à bord d'un véhicule
# ouvert (une image, l'origine sur le siège) : 5 passager, 6 au volant, 7 au guidon, à califourchon ; 8 debout derrière une
# arme de bord ; puis les gestes de gestes.py : 9 à la pelle, 10 travail à genoux, 11 tir un genou à terre, 12 sous voile,
# 13 blessé étendu, 14 à la lance à incendie, 15 recharger, 16 tir couché, 17 un corps sur l'épaule en marche, 18 à
# l'arrêt, 19 tir à l'épaule, 20 à la masse, 21 passer la bande, 22 observer aux jumelles ; zombies, 0 attente, 1 marche, 2 course, 3 coup, 4 mort, 5 agripper, 6 griffer un mur.
# Repère de sortie : +X avant, +Z haut. Format (petit-boutien) :
#   "P24V", u32 nb sommets, u32 nb indices, u32 nb images, u32 nb animations,
#   animations (u32 première image, u32 nb images, f32 images/s),
#   couleurs f32x4 (linéaires) par sommet, indices u32,
#   images : f32x3 position + f32 normale (octaèdre, 2 x 12 bits) par sommet.
# Source : <racine>/quaternius-swat/swat.glb, rangée par `assets telecharger`.
# blender -b --factory-startup -P blender/personnages.py -- <racine> <sortie> [nom…]
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corps
import gens
import gestes
import soldats
import tenues
import zombies

# Humains : (nom servi, construction), que le catalogue nomme (champ `modele` des types d'unités).
HUMAINS = [
    ('soldat', soldats.fusilier),
    ('soldat-chef', soldats.chef),
    ('soldat-mitrailleur', soldats.mitrailleur),
    ('soldat-sapeur', soldats.sapeur),
    ('soldat-infirmier', soldats.infirmier),
    ('soldat-mecanicien', gens.mecanicien),
    ('soldat-radio', soldats.radio),
    ('soldat-antichar', soldats.antichar),
    ('soldat-camouflage', soldats.precision),
    ('soldat-elite', soldats.elite),
    ('soldat-forces-speciales', soldats.forces_speciales),
    ('soldat-incendiaire', soldats.incendiaire),
    ('soldat-telepilote', soldats.telepilote),
    ('soldat-legion', soldats.legionnaire),
    ('gendarme', gens.gendarme),
    ('policier', gens.policier),
    ('pompier', gens.pompier),
    ('sanitaire', gens.sanitaire),
    ('ouvrier', gens.ouvrier),
    ('pilote', gens.pilote),
    ('colon-homme', gens.colon_homme),
    ('colon-femme', gens.colon_femme),
    ('personnel-sante', gens.soignant),
    ('milicien', gens.milicien),
    ('blesse', gens.blesse),
]

# Zombies : (nom servi, construction), et le même nom suivi de « _loin » pour le modèle réduit.
ZOMBIES = [
    ('zombie_casual', zombies.ville),
    ('zombie_worker', zombies.ouvrier_mort),
    ('zombie_farmer', zombies.paysan),
    ('zombie_adv', zombies.randonneur),
    ('zombie_femme_1', zombies.femme_robe),
    ('zombie_femme_2', zombies.femme_bureau),
    ('zombie_en_feu', zombies.en_feu),
]


def main():
    racine, sortie, *seuls = sys.argv[sys.argv.index('--') + 1:]
    os.makedirs(sortie, exist_ok=True)
    # (nom, corps, mouvements, rangs de ceux dont les pieds touchent toujours le sol, rangs de ceux laissés à leur hauteur)
    faits = []
    for nom, faire in HUMAINS:
        if not seuls or nom in seuls:
            c = corps.Corps()
            debout = faire(c)
            assis = [tenues.a_bord(p, debout[-1].tenue) for p in tenues.POSTURES]
            propres = gestes.gestes(c, debout, nom)
            faits.append((nom, c, debout + assis + propres, (0, 2, 4, 8, 9, 10, 11, *range(14, 23)), (5, 6, 7, 12, 13)))
    for nom, faire in ZOMBIES:
        if not seuls or nom in seuls:
            pres, loin, mouvements = zombies.foule(faire)
            faits += [(n, c, mouvements, (0, 1, 5, 6), ()) for n, c in ((nom, pres), (nom + '_loin', loin))]
    squelette = corps.charger_squelette(os.path.join(racine, 'quaternius-swat', 'swat.glb'))
    for nom, c, mouvements, sol, assis in faits:
        corps.ecrire(c, os.path.join(sortie, nom + '.vat'), *corps.images(squelette, mouvements), sol, assis)


main()

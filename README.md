# beta1-assets

Assets tiers de [La Bataille de France](https://labatailledefrance.fr), jeu vidéo open source de reconquête de la France face aux zombies : modèles 3D, textures, sons et polices. **Le dépôt ne contient aucun asset** : seulement leur manifeste ([manifeste.toml](manifeste.toml) : URL, taille, SHA-256, licence, auteur), figé comme un lockfile, et l'outil `assets`, qui les télécharge, les vérifie et les convertit dans les formats du jeu (Blender pour les maillages, Rust pour le reste).

L'[inventaire](inventaire.toml) liste tout ce dont le jeu a besoin, un asset par ligne, avec son état : intégré, en attendant (bouche-trou tiers), ou provisoire. Chaque asset qui manque a un **provisoire** fait par le projet, qui se reconnaît à son damier magenta : modèle aux dimensions réelles, personnage et ses animations, son, icône, planche d'effet ou texture. Le vrai asset trouvé remplace son provisoire.

Sur le serveur du jeu, le chart Helm `game` ([beta1-helm](https://github.com/labatailledefrance/beta1-helm)) lance `assets publier` ; le résultat est servi sur le web, et le [client](https://github.com/labatailledefrance/beta1-client) le télécharge.

## Structure

```text
.
├── manifeste.toml         assets tiers : URL, taille, SHA-256, licence, auteur, modifications
├── inventaire.toml        tous les assets du jeu, leur état ; recettes des sons, icônes, effets provisoires
├── ATTRIBUTIONS.md        crédits, générés depuis le manifeste
├── src/
│   ├── main.rs            outil assets et ses sous-commandes
│   ├── manifeste.rs       validation du manifeste : licences, hôtes, noms de fichiers
│   ├── telechargement.rs  téléchargement vérifié (HTTPS, API de Sketchfab), archives zip
│   ├── inventaire.rs      validation de l'inventaire
│   ├── conversion/        textures et sons en Rust, appel de Blender pour les maillages ;
│   │                      provisoires/ : sons, icônes, effets et textures provisoires
│   └── publication.rs     publication complète, servie aux joueurs
├── blender/               scripts Blender : véhicules, personnages animés, matériel militaire,
│                          A400M, C-130, Rafale, bombardiers d'eau, drones, hélicoptères,
│                          PHA Mistral, engins de débarquement, ferry, roulier, frégates,
│                          patrouilleurs, vedettes, cargos, véhicules militaires et civils,
│                          engins, trains, épaves, stocks, mobilier urbain, constructions,
│                          arbres et effets, modélisés par le projet (outils communs dans
│                          nappes.py, formes.py, cellule.py, voilure.py, roulants.py,
│                          navires.py, coques.py et corps.py), modèles
│                          provisoires (damier magenta)
├── essais/                essai de conversion sans Blender et empreintes attendues
└── Dockerfile             image ghcr.io/labatailledefrance/beta1-assets, Blender compris
```

## Utilisation

`assets <sous-commande> [options]`, ou `cargo run --release -- <sous-commande>` depuis le dépôt. Les fichiers téléchargés sont rangés sous `<racine>/<id>/<nom>`.

| Sous-commande | Rôle |
|---|---|
| `verifier [--racine DIR]` | valide le manifeste ; avec `--racine`, vérifie aussi les fichiers présents |
| `telecharger --racine DIR` | télécharge les fichiers absents et vérifie leur taille et leur SHA-256 |
| `convertir --racine DIR --sortie DIR` | convertit les fichiers téléchargés en assets du jeu (`modeles/`, `sons/`, `icones/`, `polices/`, `ATTRIBUTIONS.md`) et fait les provisoires |
| `publier --sources DIR --sortie DIR --publication ID` | télécharge et convertit dans `<sortie>/<publication>/`, marqué `COMPLET` à la fin ; sort aussitôt si la publication est déjà complète |
| `attendre --fichier FICHIER` | attend qu'un fichier existe (le marqueur `COMPLET` d'une publication) |
| `attributions [--ecrire [FICHIER]]` | affiche ATTRIBUTIONS.md, ou l'écrit |
| `empreinte FICHIER` | taille et SHA-256 d'un fichier, à inscrire au manifeste |

| Option | Sous-commande | Rôle | Défaut |
|---|---|---|---|
| `--seulement ID` | `telecharger` | seulement cet asset (répétable) | tous |
| `--sans-sketchfab` | `telecharger` | sans les modèles de Sketchfab | non |
| `--sans-modeles` | `telecharger` | seulement ce qu'il faut à `convertir --sans-blender` | non |
| `--blender` | `convertir`, `publier` | exécutable de Blender | `blender`, `/opt/blender/blender` (`publier`) |
| `--scripts` | `convertir`, `publier` | dossier des scripts Blender | `blender`, `/opt/assets/blender` (`publier`) |
| `--sans-blender` | `convertir` | sans les maillages (pas de Blender) | non |
| `--cache` | `convertir` | cache des rendus Blender : un rendu dont les entrées n'ont pas changé est repris | aucun (`publier` : `rendus/` à côté de `--sortie`) |
| `--garder` | `publier` | publications complètes gardées en plus de la courante ; les autres sont supprimées | 1 |
| `--intervalle` | `attendre` | secondes entre deux essais | 10 |
| `--ecrire` | `attributions` | fichier écrit au lieu d'afficher | `ATTRIBUTIONS.md` |
| `SKETCHFAB_TOKEN` (variable d'environnement) | `telecharger`, `publier` | jeton d'API de Sketchfab | aucun : les modèles de Sketchfab échouent |

Règles pour contribuer :

- Licences acceptées : **CC0-1.0, CC-BY-3.0, CC-BY-4.0, CC-BY-NC-4.0, OFL-1.1**. `cargo test` refuse toute autre licence, un hôte de téléchargement inconnu (HTTPS seul : Poly Pizza, Poly Haven, OpenGameArt, GitHub ; Sketchfab par son API) et un ATTRIBUTIONS.md qui n'est pas à jour.
- Modèles 3D faits par IA acceptés, aux mêmes conditions de licence et de qualité que les autres ; le dire dans la PR.
- Ajouter un asset : un `[[asset]]` dans `manifeste.toml` (champs décrits en tête du fichier), avec la taille et le SHA-256 donnés par `assets empreinte`, puis `assets attributions --ecrire`, `cargo test` et une PR, relue comme un ajout de dépendance.
- Remplacer un provisoire : sa ligne de `inventaire.toml` passe à `integre`, et sa ligne de `blender/provisoires.py` (ou sa recette) est retirée ; `cargo test` vérifie que les deux concordent.

## Compilation

Prérequis : Rust par [rustup](https://rustup.rs) (la version fixée par `rust-toolchain.toml` s'installe d'elle-même), un compilateur C (cryptographie TLS), et **Blender 5.3.0** dans le `PATH` pour convertir les maillages (`--sans-blender` s'en passe).

```sh
cargo build --release                    # target/release/assets
cargo test                               # dont la validation du manifeste
essais/conversion.sh telecharger essai   # entrées des textures, sons et polices
essais/conversion.sh verifier essai      # conversion sans Blender, empreintes comparées à essais/
docker build -t beta1-assets .           # images de base sur dhi.io (docker login dhi.io)
```

La CI lance l'essai de conversion à chaque PR. Après fusion, elle publie l'image `ghcr.io/labatailledefrance/beta1-assets`, signée (cosign) et attestée (SLSA) : `assets`, les scripts de `blender/` et Blender 5.3.0 officiel, vérifié par son SHA-256.

## Licence

Code et scripts sous AGPL-3.0-or-later ([LICENSE](LICENSE)). Chaque asset tiers garde sa licence, citée dans [ATTRIBUTIONS.md](ATTRIBUTIONS.md) ; les assets produits par le projet (modèles de `blender/` sans source, arbres, effets et provisoires) sont sous CC-BY-SA-4.0. Contribuer : [CONTRIBUTING.md](https://github.com/labatailledefrance/.github/blob/main/CONTRIBUTING.md).

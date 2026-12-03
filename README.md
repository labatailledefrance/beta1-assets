# beta1-assets

Assets tiers de la beta 1 de **La Bataille de France** : modèles 3D, textures, sons, polices.

**Ce dépôt ne contient aucun asset.** Il contient leur **manifeste** ([manifeste.toml](manifeste.toml) : URL, taille, SHA-256, licence SPDX, auteur, modifications) et l'outil `assets`, qui les télécharge et les vérifie. Le projet ne redistribue donc rien dans git ; le jeu déployé, lui, sert les assets aux joueurs, d'où la liste fermée de licences. Les crédits sont dans [ATTRIBUTIONS.md](ATTRIBUTIONS.md), généré depuis le manifeste.

Code porté des prototypes P-24 à P-26 ; lancé par le chart `game` ([beta1-helm](https://github.com/labatailledefrance/beta1-helm)) en Job `assets-<hash>` (`assets publier`) depuis sa version 0.2.0.

## Règles

- Licences acceptées : **CC0-1.0, CC-BY-3.0, CC-BY-4.0, CC-BY-NC-4.0, OFL-1.1** (CC-BY-NC-4.0 : le jeu n'a aucun usage commercial, mais un fork commercial devrait remplacer ces assets). Les auteurs sont cités dans l'écran de crédits, généré depuis le manifeste.
- Exception : une œuvre dont l'**auteur a autorisé le projet** au-delà de sa licence publique, en `LicenseRef-autorisation-auteur`, avec `autorisation` (ce qui est permis) et `licence_origine` (la licence publique, contrôlée dans l'en-tête du GLB) : les modèles militaires de rran81 (licence Standard de Sketchfab, 2026-12-01).
- **Pas de modèles 3D générés par IA.**
- Assets **rendus ou modélisés par le projet** (planches d'effets de `blender/effets.py`, arbres de `blender/arbres.py`) : **CC-BY-SA-4.0** (F-05) ; leurs scripts, comme tout le dépôt, sous AGPL-3.0-or-later.
- Direction artistique au niveau de Project Zomboid : modèles et arbres détaillés, textures peintes, jamais de formes à facettes ; effets en planches animées (flipbooks) au niveau de Factorio (E-01).
- Téléchargement en HTTPS seul, depuis une liste fermée d'hôtes (Poly Pizza, Poly Haven, OpenGameArt, GitHub par SHA de commit) ; Sketchfab par son API, avec un jeton personnel (`SKETCHFAB_TOKEN`).
- Fichiers **fournis** (`fourni = true`) : copiés à la main dans les sources, vérifiés par leur taille et leur SHA-256, jamais téléchargés ni supprimés (modèles de rran81, réexportés en GLB par le mainteneur).

Le manifeste joue le rôle d'un lockfile : un fichier n'est accepté que s'il a la taille et le SHA-256 inscrits. Ajouter un asset ou en changer la version passe par une PR relue, comme une dépendance. `cargo test` (donc la CI) refuse une licence hors liste, un hôte inconnu, un nom de fichier qui sortirait de la racine, et un `ATTRIBUTIONS.md` qui n'est pas à jour.

Deux contrôles de licence s'ajoutent au téléchargement :

- **Sketchfab** : la licence actuelle du modèle est relue sur l'API publique avant chaque téléchargement. Si l'auteur l'a changée, le modèle est refusé.
- **GLB** : si l'en-tête du fichier indique une licence (`asset.extras.license`, écrit par Sketchfab), elle doit être celle du manifeste.

## Utilisation

```sh
cargo run --release -- verifier                    # valide le manifeste
cargo run --release -- telecharger --racine assets # télécharge et vérifie ce qui manque
cargo run --release -- verifier --racine assets    # revérifie tous les fichiers présents
cargo run --release -- empreinte fichier.glb       # taille et SHA-256 à inscrire au manifeste
cargo run --release -- attributions --ecrire       # régénère ATTRIBUTIONS.md
```

Les fichiers sont rangés sous `<racine>/<id>/<nom>`. Chaque fichier est reçu sous `<nom>.partiel`, vérifié, puis renommé : un fichier visible sous son nom a été vérifié. Les archives zip (sons d'OpenGameArt) sont extraites à côté d'elles, pour les seules entrées listées.

Sans `SKETCHFAB_TOKEN`, les quatre modèles Sketchfab sont signalés en échec et le reste est téléchargé (`--sans-sketchfab` les ignore). Le jeton se crée dans les paramètres du compte Sketchfab (« API token »).

## Conversion

```sh
cargo run --release -- convertir --racine assets --sortie jeu   # Blender 5.3.0 dans le PATH
cargo run --release -- convertir --racine assets --sortie jeu --sans-blender
```

Sortie, servie aux clients :

| Dossier | Contenu | Produit par |
|---|---|---|
| `modeles/` | véhicules et arbre (`.glb`, +X avant, +Z haut, échelle réelle), personnages animés (`.vat`) | [blender/vehicules.py](blender/vehicules.py), [blender/personnages.py](blender/personnages.py), Blender sans fenêtre |
| `modeles/arbres.p24a`, `modeles/arbres.p24t` | arbres (B-04, E-01) **modélisés par le projet**, sans source ni IA (CC-BY-SA-4.0) : squelette de branches tiré d'une graine fixe, branches en tubes lisses, feuillage en cartes à transparence découpée (normales d'une enveloppe arrondie de la houppe), écorces, grappes de feuilles, aiguilles et palmes peintes par le script ; 24 essences, chacune avec sa version brûlée (même squelette, sans feuillage ni rameaux fins, bouts cassés, écorce calcinée) : métropole (chêne, hêtre, frêne, châtaignier, platane, bouleau, tilleul, peuplier, sapin, épicéa, pins maritime et sylvestre, pommier, poirier, olivier, noisetier), outre-mer (fromager, manguier, flamboyant, arbre de forêt tropicale, cocotier, palmier royal, bananier, palmier en éventail) ; format v2 : hauteur 1, pied à l'origine, sommets avec normale lisse, UV et couche de texture, trois niveaux de détail (≤ 2 300, ~450, ~150 triangles), rang de la version brûlée, code par modèle (feuillu, conifère, peuplier, fruitier, buisson, tropical, palmier, brûlé) ; textures : 49 couches de 256 px avec mipmaps (format de `textures.p24t`), couverture alpha du feuillage gardée à chaque niveau ; 3,9 Mo et 17 Mo, 20 s | [blender/arbres.py](blender/arbres.py), Blender sans fenêtre |
| `modeles/vehicules.p24v` | forces armées (E-01) : 35 modèles (rran81 : Leclerc et Leclerc XLR, VBCI, VCP, Griffon et ses versions, Jaguar, CAESAR, GBC 180, VT4, VPS, PVP, Crotale NG, SAMP/T, MMP, NH90 Caïman, Tigre, Rafale, Mirage 2000D et 2000-5F, Spy'Ranger ; SNA Suffren, SNLE Le Triomphant) ; repère du jeu (+X avant, +Z haut, échelle réelle), couleur par face tirée de la texture, pièces mobiles (tourelles, canons, rotors : pivot et axe) d'après les noms de WARNO ; deux niveaux de détail, réduit (~3 000 triangles) et lointain remaillé en voxels (~400) ; 4,5 Mo, 70 s | [blender/militaires.py](blender/militaires.py), Blender sans fenêtre |
| `modeles/constructions.p24v` | constructions, même format : cellule HESCO (KIDosn, CC-BY-NC-4.0), mur Bremer (endbored, éclairci : texture presque noire), conteneurs de 20 et 40 pieds (drcrazzie, 2 sur 37, réduits à ~1 500 triangles) ; au sol, grand côté sur X ; 0,2 Mo | [blender/militaires.py](blender/militaires.py), Blender sans fenêtre |
| `modeles/effets.p24t` | feu (A-06, E-01) : planches animées rendues par le projet, sans asset tiers ni IA : 48 images de flammes (émission, alpha = intensité) puis 48 de fumée, 256 px avec mipmaps, en boucle (fondu enchaîné) ; deux simulations Mantaflow cuites et rendues par Cycles, environ 13 min | [blender/effets.py](blender/effets.py), Blender sans fenêtre |
| `modeles/textures.p24t` | 12 couches de 512 px avec mipmaps, ramenées à un détail autour de la moyenne | Rust (`src/conversion/textures.rs`) |
| `modeles/sol.p24t` | grain du sol (E-01) : 8 couches de 256 px avec mipmaps (herbe, terre, sous-bois, lande, sable, roche, asphalte, pavés), peu saturées ; 2,8 Mo | Rust (`src/conversion/textures.rs`) |
| `modeles/batiments.p24t` | grain des matériaux des bâtiments (B-02, E-01) : 9 couches de 256 px avec mipmaps (pierre, meulière, enduit, briques, bois, tuiles, ardoises, tôle, béton), peu saturées, détail autour de la moyenne (la teinte vient du style) ; 3 Mo | Rust (`src/conversion/textures.rs`) |
| `sons/` | coups de feu, explosions, zombies, moteur, réacteur et rotor d'hélicoptère synthétisés (WAV mono 16 bits), vent et vagues (OGG) | Rust (`src/conversion/sons.rs`) |
| `polices/` | VT323 et Jersey 10 (interface et site), DotGothic16 (clients d'avant), et leurs licences OFL | copie |
| `ATTRIBUTIONS.md` | crédits | généré depuis le manifeste |

Blender ne sert qu'aux maillages et aux animations ; tout le reste est en Rust, sans Python ni PIL. Les sorties ont été comparées à celles de P-26 : modèles (Blender 5.3.0), sons et police identiques octet pour octet ; textures à un ou deux niveaux près, le décodeur JPEG n'étant pas celui de PIL. La CI (`essai de conversion`) télécharge les entrées des textures, sons et police (`--sans-modeles` : Poly Pizza refuse les IP de datacenter), convertit sans Blender et compare les empreintes à [essais/sorties.sha256](essais/sorties.sha256).

## Ajouter un asset

1. Vérifier la licence sur la page de l'œuvre (CC0-1.0, CC-BY-3.0, CC-BY-4.0, CC-BY-NC-4.0 ou OFL-1.1) et noter l'auteur.
2. Ajouter un `[[asset]]` au manifeste (voir l'en-tête du fichier), avec `cargo run -- empreinte` pour la taille et le SHA-256.
3. `cargo run -- attributions --ecrire`, `cargo test`, puis PR.

## Image

`ghcr.io/labatailledefrance/beta1-assets`, publiée par la CI après fusion, signée (cosign) et attestée (SLSA), comme les autres images du projet :

- `assets` (le manifeste est compilé dedans : le digest de l'image fixe les assets) et les scripts de `blender/` ;
- Blender 5.3.0 officiel, vérifié par le SHA-256 publié sur download.blender.org, et les bibliothèques système qu'il charge même sans fenêtre (X11, xkbcommon, GL), prises dans le dépôt apt de DHI aux versions exactes ;
- base `dhi.io/debian-base:trixie` épinglée par digest, sans gestionnaire de paquets, utilisateur 65532.

Essai local dans les conditions d'un Job (racine en lecture seule, sans capacités, sans réseau pour la conversion) :

```sh
docker build -t beta1-assets .
docker run --rm --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges \
  -v "$PWD/sources:/sources" beta1-assets telecharger --racine /sources
docker run --rm --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges --network none \
  -v "$PWD/sources:/sources:ro" -v "$PWD/sortie:/sortie" \
  beta1-assets convertir --racine /sources --sortie /sortie --blender /opt/blender/blender --scripts /opt/assets/blender
```

Dans le chart `game`, le Job lance `assets publier`, l'équivalent de `datachain` pour les tiles ([H-06](https://github.com/labatailledefrance/documentation/blob/main/OPEN-PROBLEMS.md#h-06--diffusion-des-tiles)) :

```sh
assets publier --sources /donnees/sources --sortie /donnees/publications --publication <id>
assets attendre --fichier /donnees/publications/<id>/COMPLET   # initContainer
```

La publication est adressée par ses entrées : le chart dérive `<id>` du digest de l'image, qui contient le manifeste et les scripts. Une publication complète relancée sort aussitôt. Sinon, `publier` télécharge ce qui manque, convertit dans `<id>.partiel`, écrit `MANIFESTE` (SHA-256 de chaque fichier) et `COMPLET`, puis renomme : un dossier visible sous son nom est complet et ne change plus. Ensuite, `publier` supprime les anciennes publications : il garde la courante et la plus récente des autres (`--garder 1`, servie pendant la bascule), supprime les autres et les `.partiel` sans écriture depuis 24 h.

Poly Pizza (Cloudflare) refuse les IP de datacenter, srv compris : les 8 modèles Quaternius se téléchargent depuis une machine personnelle, puis se copient dans le volume des sources. `telecharger` vérifie les fichiers présents et ne télécharge que les autres.

Contribution : [CONTRIBUTING.md](https://github.com/labatailledefrance/.github/blob/main/CONTRIBUTING.md). Licence de l'outil : AGPL-3.0-or-later ; chaque asset garde la sienne.

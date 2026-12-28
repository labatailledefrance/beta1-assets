#!/usr/bin/env bash
# Essai de conversion, sans Blender : télécharge les seules entrées des sons et
# des polices (Poly Pizza refuse les IP de datacenter, dont la CI), les
# convertit, calcule les matières, puis compare les empreintes à
# essais/sorties.sha256.
#   essais/conversion.sh telecharger <dossier>
#   essais/conversion.sh verifier <dossier>
set -euo pipefail
cd "$(dirname "$0")/.."
etape=$1
dossier=$2
assets=target/release/assets
case "$etape" in
  telecharger)
    "$assets" telecharger --racine "$dossier/racine" --sans-modeles
    ;;
  verifier)
    rm -rf "$dossier/sortie"
    "$assets" convertir --racine "$dossier/racine" --sortie "$dossier/sortie" --sans-blender
    reference=$PWD/essais/sorties.sha256
    (cd "$dossier/sortie" && sha256sum --strict -c "$reference")
    # Aucune sortie en plus de celles attendues ; sinon, les lignes à ajouter à la référence.
    en_plus=$(cd "$dossier/sortie" && find . -type f -printf '%P\n' | sort | comm -23 - <(awk '{print $2}' "$reference" | sort))
    if [ -n "$en_plus" ]; then
      echo "absentes de essais/sorties.sha256 :" >&2
      (cd "$dossier/sortie" && xargs -d '\n' sha256sum <<<"$en_plus") >&2
      exit 1
    fi
    ;;
  *)
    echo "étape inconnue : $etape" >&2
    exit 2
    ;;
esac

//! `ATTRIBUTIONS.md`, généré depuis le manifeste.
//!
//! Le test `attributions_a_jour` échoue si le fichier du dépôt n'est pas celui
//! qu'on génère : impossible d'ajouter un asset sans son attribution.

use beta1_mods::assets::Asset as AssetDeMod;

use crate::manifeste::{AUTORISATION, Asset};

pub const FICHIER: &str = include_str!("../ATTRIBUTIONS.md");

fn lien_licence(spdx: &str) -> &'static str {
    match spdx {
        "CC0-1.0" => "https://creativecommons.org/publicdomain/zero/1.0/",
        "CC-BY-3.0" => "https://creativecommons.org/licenses/by/3.0/",
        "CC-BY-4.0" => "https://creativecommons.org/licenses/by/4.0/",
        "CC-BY-NC-4.0" => "https://creativecommons.org/licenses/by-nc/4.0/",
        "OFL-1.1" => "https://openfontlicense.org/",
        _ => "",
    }
}

/// Texte d'une cellule de tableau Markdown.
fn cellule(s: &str) -> String {
    let mut o = String::with_capacity(s.len());
    for c in s.chars() {
        if matches!(c, '|' | '[' | ']' | '\\' | '*' | '_' | '`' | '<' | '>') {
            o.push('\\');
        }
        o.push(c);
    }
    o
}

pub fn generer(assets: &[Asset]) -> String {
    let mut o = String::from(
        "# Attributions\n\n\
         Œuvres tierces utilisées par La Bataille de France. Aucune n'est dans ce dépôt : \
         `manifeste.toml` dit où les télécharger, et chacune garde sa licence. Les auteurs \
         sont aussi cités dans l'écran de crédits du jeu.\n\n\
         Fichier généré depuis `manifeste.toml` (`cargo run -- attributions --ecrire`) : \
         ne pas le modifier à la main.\n\n\
         | Œuvre | Auteur | Licence | Modifications |\n|---|---|---|---|\n",
    );
    for a in assets {
        let mut modifs = cellule(&a.modifications);
        if let Some(r) = &a.remarque {
            modifs.push_str(&format!(" (remarque : {})", cellule(r)));
        }
        // Œuvre utilisée par autorisation : pas de lien, sa licence publique ne le permettant pas seule.
        let licence = match &a.licence_origine {
            Some(origine) if a.licence == AUTORISATION => {
                format!("autorisation de l'auteur (licence publique : {})", cellule(origine))
            }
            _ => format!("[{}]({})", a.licence, lien_licence(&a.licence)),
        };
        o.push_str(&format!(
            "| [{}]({}) | {} | {} | {} |\n",
            cellule(&a.titre),
            a.page,
            cellule(&a.auteur),
            licence,
            modifs
        ));
    }
    o
}

/// Lignes des assets des mods, chacun avec l'identifiant du sien, à la suite de celles de `base`.
pub fn des_mods<'a>(assets: impl Iterator<Item = (&'a str, &'a AssetDeMod)>) -> String {
    let mut o = String::new();
    for (m, a) in assets {
        o.push_str(&format!(
            "| [{} (mod {})]({}) | {} | {} | {} |\n",
            cellule(&a.titre),
            m,
            a.page.as_deref().unwrap_or("#"),
            cellule(&a.auteur),
            cellule(&a.licence),
            cellule(a.modifications.as_deref().unwrap_or("aucune"))
        ));
    }
    o
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::manifeste;

    #[test]
    fn attributions_a_jour() {
        let assets = manifeste::charger().unwrap_or_else(|e| panic!("{}", e.join("\n")));
        assert!(generer(&assets) == FICHIER, "ATTRIBUTIONS.md n'est pas à jour : cargo run -- attributions --ecrire");
    }

    #[test]
    fn echappement() {
        assert_eq!(cellule("a | b [c]"), "a \\| b \\[c\\]");
    }

    #[test]
    fn toutes_les_licences_ont_un_lien() {
        for l in manifeste::LICENCES {
            assert!(!lien_licence(l).is_empty(), "{l}");
        }
    }
}

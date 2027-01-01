//! Manifeste des assets : `manifeste.toml`, compilé dans le binaire.
//!
//! Comme un lockfile : chaque fichier a une taille et un SHA-256 figés, relus
//! en PR. La validation refuse ce qui sortirait des règles du projet (licence
//! hors liste, hôte inconnu, HTTP en clair) et tout ce qui pourrait servir à
//! écrire hors de la racine (noms limités à `[A-Za-z0-9._-]`).

use std::collections::HashSet;
use std::path::{Path, PathBuf};

/// Licences acceptées : le jeu déployé sert les assets aux joueurs.
pub use beta1_mods::assets::LICENCES;
use serde::Deserialize;

/// Le manifeste du dépôt.
pub const MANIFESTE: &str = include_str!("../manifeste.toml");

/// Hôtes de téléchargement autorisés (HTTPS seul).
pub const HOTES: [&str; 1] = ["raw.githubusercontent.com"];

/// Hôtes des pages de présentation (citées dans les crédits).
pub const HOTES_PAGES: [&str; 1] = ["github.com"];

/// Taille maximale d'un fichier : un serveur ne remplit pas le disque.
pub const OCTETS_MAX: u64 = 256 << 20;

/// Suffixe d'un fichier en cours d'écriture, renommé une fois complet : réservé, aucun
/// fichier du manifeste ne le porte.
const PARTIEL: &str = ".partiel";

/// `x.glb` → `x.glb.partiel` : où écrire `but` avant de le renommer.
pub fn partiel(but: &Path) -> PathBuf {
    let mut p = but.as_os_str().to_owned();
    p.push(PARTIEL);
    PathBuf::from(p)
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
struct Brut {
    asset: Vec<Asset>,
}

/// Une œuvre : l'unité d'attribution.
#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Asset {
    /// Dossier local : `<racine>/<id>/`.
    pub id: String,
    pub titre: String,
    pub auteur: String,
    /// Identifiant SPDX, dans [`LICENCES`].
    pub licence: String,
    /// Page de présentation de l'œuvre.
    pub page: String,
    /// Ce que le projet en fait (CC-BY demande de l'indiquer).
    pub modifications: String,
    #[serde(default)]
    pub remarque: Option<String>,
    pub fichier: Vec<Fichier>,
}

/// Un fichier à télécharger.
#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Fichier {
    pub url: String,
    /// Nom local.
    pub nom: String,
    pub octets: u64,
    pub sha256: String,
}

impl Fichier {
    /// `<racine>/<id>/<nom>`.
    pub fn chemin(&self, racine: &Path, asset: &Asset) -> PathBuf {
        racine.join(&asset.id).join(&self.nom)
    }
}

/// Lit et valide un manifeste ; rend toutes les erreurs, pas seulement la première.
pub fn lire(texte: &str) -> Result<Vec<Asset>, Vec<String>> {
    let brut: Brut = toml::from_str(texte).map_err(|e| vec![format!("manifeste illisible : {e}")])?;
    let mut erreurs = Vec::new();
    let mut ids = HashSet::new();
    for a in &brut.asset {
        if !ids.insert(a.id.as_str()) {
            erreurs.push(format!("{} : identifiant en double", a.id));
        }
        for e in valider(a) {
            erreurs.push(format!("{} : {e}", a.id));
        }
    }
    if erreurs.is_empty() { Ok(brut.asset) } else { Err(erreurs) }
}

/// Le manifeste du dépôt, validé.
pub fn charger() -> Result<Vec<Asset>, Vec<String>> {
    lire(MANIFESTE)
}

fn valider(a: &Asset) -> Vec<String> {
    let mut e = Vec::new();
    let id_ok = !a.id.is_empty()
        && a.id.len() <= 64
        && !a.id.starts_with('-')
        && a.id.bytes().all(|o| o.is_ascii_lowercase() || o.is_ascii_digit() || o == b'-');
    if !id_ok {
        e.push("identifiant invalide (minuscules, chiffres, tirets)".to_owned());
    }
    for (champ, v) in [("titre", &a.titre), ("auteur", &a.auteur), ("modifications", &a.modifications)] {
        if let Err(m) = texte(v) {
            e.push(format!("{champ} {m}"));
        }
    }
    if let Some(r) = &a.remarque
        && let Err(m) = texte(r)
    {
        e.push(format!("remarque {m}"));
    }
    if !LICENCES.contains(&a.licence.as_str()) {
        e.push(format!("licence refusée : {} (acceptées : {})", a.licence, LICENCES.join(", ")));
    }
    if let Err(m) = url(&a.page, &HOTES_PAGES) {
        e.push(format!("page {m}"));
    }
    if a.fichier.is_empty() {
        e.push("aucun fichier".to_owned());
    }
    let mut noms = HashSet::new();
    for f in &a.fichier {
        e.extend(fichier(f).into_iter().map(|m| format!("{} : {m}", f.nom)));
        if !noms.insert(f.nom.as_str()) {
            e.push(format!("{} : nom en double", f.nom));
        }
    }
    e
}

fn fichier(f: &Fichier) -> Vec<String> {
    let mut e = Vec::new();
    if let Err(m) = segment(&f.nom) {
        e.push(format!("nom {m}"));
    }
    if f.nom.ends_with(PARTIEL) {
        e.push("nom réservé (.partiel)".to_owned());
    }
    if let Err(m) = url(&f.url, &HOTES) {
        e.push(format!("url {m}"));
    } else if let Some(chemin) = f.url.strip_prefix("https://raw.githubusercontent.com/") {
        // Un commit, jamais une branche : le contenu ne bouge plus.
        let reference = chemin.split('/').nth(2).unwrap_or_default();
        if !hexa(reference, 40) {
            e.push("url GitHub sans SHA de commit".to_owned());
        }
    }
    if f.octets == 0 || f.octets > OCTETS_MAX {
        e.push(format!("taille hors limites : {}", f.octets));
    }
    if !hexa(&f.sha256, 64) {
        e.push(format!("sha256 invalide : {}", f.sha256));
    }
    e
}

/// Texte d'une ligne, sans caractère de contrôle.
fn texte(s: &str) -> Result<(), String> {
    if s.trim().is_empty() {
        Err("vide".to_owned())
    } else if s.chars().any(char::is_control) || s.len() > 300 {
        Err("invalide (une ligne, 300 octets au plus)".to_owned())
    } else {
        Ok(())
    }
}

/// URL HTTPS vers un hôte de la liste, sans requête, fragment ni chemin relatif.
fn url(u: &str, hotes: &[&str]) -> Result<(), String> {
    let reste = u.strip_prefix("https://").ok_or_else(|| format!("sans HTTPS : {u}"))?;
    let hote = reste.split('/').next().unwrap_or_default();
    if !hotes.contains(&hote) {
        return Err(format!("hôte non autorisé : {hote}"));
    }
    let refus = u.contains(['?', '#', '\\', ' ', '"', '<', '>'])
        || u.chars().any(char::is_control)
        || reste.split('/').skip(1).any(|s| s == "." || s == "..");
    if refus { Err(format!("refusée : {u}")) } else { Ok(()) }
}

/// Un segment de chemin sûr : `[A-Za-z0-9._-]`, ne commence pas par un point.
fn segment(s: &str) -> Result<(), String> {
    let ok = !s.is_empty()
        && s.len() <= 200
        && !s.starts_with('.')
        && s.bytes().all(|o| o.is_ascii_alphanumeric() || matches!(o, b'.' | b'_' | b'-'));
    if ok { Ok(()) } else { Err(format!("invalide : {s:?}")) }
}

/// `n` chiffres hexadécimaux, en minuscules.
pub fn hexa(s: &str, n: usize) -> bool {
    s.len() == n && s.bytes().all(|o| matches!(o, b'0'..=b'9' | b'a'..=b'f'))
}

#[cfg(test)]
mod tests {
    use super::*;

    const BON: &str = r#"
[[asset]]
id = "exemple"
titre = "Exemple"
auteur = "Quelqu'un"
licence = "OFL-1.1"
page = "https://github.com/google/fonts/tree/9a6cc6b8ce992aff77b69c857c46af0b42cdff76/ofl/x"
modifications = "aucune"
[[asset.fichier]]
url = "https://raw.githubusercontent.com/google/fonts/9a6cc6b8ce992aff77b69c857c46af0b42cdff76/ofl/x/exemple.ttf"
nom = "exemple.ttf"
octets = 10
sha256 = "0000000000000000000000000000000000000000000000000000000000000000"
"#;

    fn erreurs(remplacer: &str, par: &str) -> Vec<String> {
        assert!(BON.contains(remplacer), "{remplacer}");
        lire(&BON.replacen(remplacer, par, 1)).err().unwrap_or_default()
    }

    #[test]
    fn manifeste_du_depot_valide() {
        let assets = charger().unwrap_or_else(|e| panic!("{}", e.join("\n")));
        assert!(!assets.is_empty());
    }

    #[test]
    fn exemple_valide() {
        let a = lire(BON).unwrap();
        assert_eq!(a[0].fichier[0].chemin(Path::new("/r"), &a[0]), Path::new("/r/exemple/exemple.ttf"));
    }

    #[test]
    fn refus() {
        let cas = [
            ("OFL-1.1", "CC-BY-SA-4.0"),
            ("OFL-1.1", "CC-BY-ND-4.0"),
            ("OFL-1.1", "LicenseRef-autre"),
            ("https://raw.githubusercontent.com", "http://raw.githubusercontent.com"),
            ("https://raw.githubusercontent.com", "https://raw.githubusercontent.com.exemple.fr"),
            // GitHub : un commit, pas une branche.
            ("fonts/9a6cc6b8ce992aff77b69c857c46af0b42cdff76/ofl/x/exemple.ttf", "fonts/main/ofl/x/exemple.ttf"),
            ("x/exemple.ttf", "x/exemple.ttf?x=1"),
            ("x/exemple.ttf", "x/../exemple.ttf"),
            ("nom = \"exemple.ttf\"", "nom = \"../exemple.ttf\""),
            ("nom = \"exemple.ttf\"", "nom = \".cache\""),
            ("nom = \"exemple.ttf\"", "nom = \"exemple.ttf.partiel\""),
            ("id = \"exemple\"", "id = \"../x\""),
            ("id = \"exemple\"", "id = \"Exemple\""),
            ("octets = 10", "octets = 0"),
            ("0000000000000000000000000000000000000000000000000000000000000000", "abc"),
            ("auteur = \"Quelqu'un\"", "auteur = \"\""),
            ("auteur = \"Quelqu'un\"", "auteur = \"a\\nb\""),
            ("page = \"https://github.com", "page = \"https://exemple.fr"),
            ("modifications = \"aucune\"", "modifications = \"aucune\"\ninconnu = 1"),
        ];
        for (a, b) in cas {
            assert!(!erreurs(a, b).is_empty(), "accepté : {a} → {b}");
        }
    }

    #[test]
    fn doublons() {
        let e = lire(&format!("{BON}\n{BON}")).err().unwrap_or_default();
        assert!(e.iter().any(|m| m.contains("identifiant en double")), "{e:?}");
        let fichier = &BON[BON.find("[[asset.fichier]]").unwrap()..];
        let e = lire(&format!("{BON}\n{fichier}")).err().unwrap_or_default();
        assert!(e.iter().any(|m| m.contains("nom en double")), "{e:?}");
    }
}

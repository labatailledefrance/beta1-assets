//! Inventaire des assets : `inventaire.toml`, compilé dans le binaire.
//!
//! La liste complète de ce que le jeu affiche ou fait entendre, un asset par
//! ligne, avec son état : intégré, en attendant (bouche-trou tiers), provisoire
//! (fait par le projet en attendant le vrai), ou manquant (animations). Les
//! provisoires des sons, des icônes, des effets et des textures sont faits depuis
//! cette liste ([`crate::conversion::provisoires`]) ; les modèles et les personnages
//! par les scripts Blender, que les tests confrontent à la liste.

use std::collections::HashSet;

use serde::Deserialize;

/// L'inventaire du dépôt.
pub const INVENTAIRE: &str = include_str!("../inventaire.toml");

/// État d'un asset.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum Etat {
    /// Le vrai asset.
    Integre,
    /// Un asset tiers sous le niveau visé, en attendant le vrai.
    EnAttendant,
    /// Fait par le projet et signalé comme tel, en attendant le vrai.
    Provisoire,
    /// Ni fait, ni servi, ni attendu par le client : une animation à venir.
    Manquant,
}

/// Catégorie d'un modèle : elle fixe son fichier servi.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum CategorieModele {
    Vehicules,
    Aeronefs,
    Navires,
    Munitions,
    Constructions,
    Objets,
    Armes,
    Epaves,
    Arbres,
}

impl CategorieModele {
    /// Constante de fichier de `blender/provisoires.py` pour un provisoire de cette catégorie.
    pub fn fichier_provisoire(self) -> &'static str {
        match self {
            Self::Vehicules | Self::Aeronefs | Self::Navires | Self::Munitions => "VEHICULES",
            Self::Constructions => "CONSTRUCTIONS",
            Self::Objets => "OBJETS",
            Self::Armes => "ARMES",
            Self::Epaves => "EPAVES",
            Self::Arbres => "",
        }
    }
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Modele {
    pub id: String,
    pub titre: String,
    pub categorie: CategorieModele,
    pub priorite: u8,
    pub etat: Etat,
}

/// Personnage, animation, effet intégré, police : sans paramètre.
#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Simple {
    pub id: String,
    pub titre: String,
    pub priorite: u8,
    pub etat: Etat,
}

/// Recette d'un son provisoire (voir l'en-tête de `inventaire.toml`).
#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RecetteSon {
    pub genre: String,
    #[serde(default)]
    pub source: Option<String>,
    #[serde(default)]
    pub modele: Option<String>,
    #[serde(default = "un")]
    pub vitesse: f64,
    #[serde(default)]
    pub duree: f64,
    #[serde(default = "un_coup")]
    pub coups: u32,
    #[serde(default)]
    pub cadence: f64,
    #[serde(default)]
    pub lointain: bool,
    #[serde(default)]
    pub etouffe: bool,
}

fn un() -> f64 {
    1.0
}

fn un_coup() -> u32 {
    1
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Son {
    pub id: String,
    pub titre: String,
    pub priorite: u8,
    pub etat: Etat,
    #[serde(default)]
    pub recette: Option<RecetteSon>,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Icone {
    pub id: String,
    pub titre: String,
    pub categorie: String,
    pub libelle: String,
    pub priorite: u8,
    pub etat: Etat,
}

impl Icone {
    /// Chemin servi.
    pub fn fichier(&self) -> String {
        format!("icones/{}/{}.png", self.categorie, self.id)
    }
}

/// Recette d'une planche d'effet provisoire.
#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RecetteEffet {
    pub genre: String,
    pub couleur: [u8; 3],
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Effet {
    pub id: String,
    pub titre: String,
    pub priorite: u8,
    pub etat: Etat,
    #[serde(default)]
    pub recette: Option<RecetteEffet>,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Texture {
    pub id: String,
    pub titre: String,
    pub priorite: u8,
    pub etat: Etat,
    #[serde(default)]
    pub teinte: Option<[u8; 3]>,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Inventaire {
    pub modeles: Vec<Modele>,
    pub personnages: Vec<Simple>,
    pub animations: Vec<Simple>,
    pub sons: Vec<Son>,
    pub icones: Vec<Icone>,
    pub effets: Vec<Effet>,
    pub textures: Vec<Texture>,
    pub polices: Vec<Simple>,
}

/// Catégories d'icônes connues (une couleur chacune, `icones.rs`).
pub const CATEGORIES_ICONES: [&str; 8] =
    ["ordres", "ressources", "lieux", "couches", "alertes", "chantiers", "interface", "curseurs"];

/// Genres de sons et d'effets connus des générateurs.
pub const GENRES_SONS: [&str; 6] = ["coup", "rafale", "explosion", "boucle", "foule", "synthese"];
pub const SOURCES_SONS: [&str; 2] = ["fusil", "mosin"];
pub const MODELES_SONS: [&str; 22] = [
    "bloop",
    "sifflement",
    "souffle",
    "nucleaire",
    "pas",
    "chenilles",
    "postcombustion",
    "turbopropulseur",
    "navire",
    "train",
    "pelle",
    "marteau",
    "scie",
    "incendie",
    "lance-flammes",
    "pluie",
    "ville",
    "oiseaux",
    "radio",
    "clic",
    "ordre",
    "alerte",
];
/// Modèles de son en plus des précédents (interface, musique).
pub const MODELES_SONS_INTERFACE: [&str; 2] = ["vote", "musique"];
pub const GENRES_EFFETS: [&str; 5] = ["fumee", "lueur", "champignon", "jet", "rideau"];

/// Identifiant servi : `[a-z0-9_-]`, 1 à 64 caractères.
fn id_valide(id: &str) -> bool {
    !id.is_empty()
        && id.len() <= 64
        && id.bytes().all(|o| o.is_ascii_lowercase() || o.is_ascii_digit() || o == b'-' || o == b'_')
}

impl Inventaire {
    /// Lit et valide l'inventaire du dépôt.
    pub fn charger() -> Result<Self, Vec<String>> {
        Self::lire(INVENTAIRE)
    }

    pub fn lire(texte: &str) -> Result<Self, Vec<String>> {
        let inv: Inventaire = toml::from_str(texte).map_err(|e| vec![format!("inventaire.toml : {e}")])?;
        let erreurs = inv.erreurs();
        if erreurs.is_empty() { Ok(inv) } else { Err(erreurs) }
    }

    /// Toutes les lignes : (sorte, id, titre, priorité, état).
    fn lignes(&self) -> Vec<(&'static str, &str, &str, u8, Etat)> {
        let mut l = Vec::new();
        l.extend(self.modeles.iter().map(|a| ("modèle", a.id.as_str(), a.titre.as_str(), a.priorite, a.etat)));
        for (sorte, v) in
            [("personnage", &self.personnages), ("animation", &self.animations), ("police", &self.polices)]
        {
            l.extend(v.iter().map(|a| (sorte, a.id.as_str(), a.titre.as_str(), a.priorite, a.etat)));
        }
        l.extend(self.sons.iter().map(|a| ("son", a.id.as_str(), a.titre.as_str(), a.priorite, a.etat)));
        l.extend(self.icones.iter().map(|a| ("icône", a.id.as_str(), a.titre.as_str(), a.priorite, a.etat)));
        l.extend(self.effets.iter().map(|a| ("effet", a.id.as_str(), a.titre.as_str(), a.priorite, a.etat)));
        l.extend(self.textures.iter().map(|a| ("texture", a.id.as_str(), a.titre.as_str(), a.priorite, a.etat)));
        l
    }

    fn erreurs(&self) -> Vec<String> {
        let mut e = Vec::new();
        for (sorte, id, titre, priorite, _) in self.lignes() {
            if !id_valide(id) {
                e.push(format!("{sorte} {id:?} : identifiant hors de [a-z0-9_-]"));
            }
            if titre.trim().is_empty() {
                e.push(format!("{sorte} {id} : sans titre"));
            }
            if !(1..=3).contains(&priorite) {
                e.push(format!("{sorte} {id} : priorité {priorite} hors de 1 à 3"));
            }
        }
        // Un nom servi par asset : unique dans sa sorte (icônes : dans leur catégorie).
        let mut vus = HashSet::new();
        for (sorte, id, ..) in self.lignes().into_iter().filter(|l| l.0 != "icône") {
            if !vus.insert(format!("{sorte}/{id}")) {
                e.push(format!("{sorte} {id} : en double"));
            }
        }
        for i in &self.icones {
            if !vus.insert(i.fichier()) {
                e.push(format!("icône {} : en double", i.fichier()));
            }
        }
        // Seule une animation peut manquer : tout le reste a au moins un provisoire.
        for (sorte, id, _, _, etat) in self.lignes() {
            if etat == Etat::Manquant && sorte != "animation" {
                e.push(format!("{sorte} {id} : manquant, sans provisoire"));
            }
        }
        for m in &self.modeles {
            if m.categorie == CategorieModele::Arbres && m.etat != Etat::Integre {
                e.push(format!("modèle {} : un arbre est fait par blender/arbres.py", m.id));
            }
        }
        for s in &self.sons {
            match (&s.recette, s.etat) {
                (Some(r), Etat::Provisoire) => e.extend(erreurs_recette(&s.id, r)),
                (None, Etat::Provisoire) => e.push(format!("son {} : provisoire sans recette", s.id)),
                (Some(_), _) => e.push(format!("son {} : recette d'un son qui n'est pas provisoire", s.id)),
                (None, _) => {}
            }
        }
        for i in &self.icones {
            if !CATEGORIES_ICONES.contains(&i.categorie.as_str()) {
                e.push(format!("icône {} : catégorie {:?} inconnue", i.id, i.categorie));
            }
            if i.libelle.len() > 4 || !i.libelle.bytes().all(|o| o.is_ascii_uppercase() || o.is_ascii_digit()) {
                e.push(format!("icône {} : libellé {:?} (quatre caractères au plus, A à Z, 0 à 9)", i.id, i.libelle));
            }
            if i.etat == Etat::Provisoire && i.libelle.is_empty() && i.categorie != "curseurs" {
                e.push(format!("icône {} : provisoire sans libellé", i.id));
            }
        }
        for f in &self.effets {
            match (&f.recette, f.etat) {
                (Some(r), Etat::Provisoire) if !GENRES_EFFETS.contains(&r.genre.as_str()) => {
                    e.push(format!("effet {} : genre {:?} inconnu", f.id, r.genre));
                }
                (None, Etat::Provisoire) => e.push(format!("effet {} : provisoire sans recette", f.id)),
                (Some(_), Etat::Integre | Etat::EnAttendant | Etat::Manquant) => {
                    e.push(format!("effet {} : recette d'un effet qui n'est pas provisoire", f.id));
                }
                _ => {}
            }
        }
        for t in &self.textures {
            if (t.etat == Etat::Provisoire) != t.teinte.is_some() {
                e.push(format!("texture {} : une teinte pour un provisoire, et seulement pour lui", t.id));
            }
        }
        e
    }

    /// Modèles provisoires : (id, constante de fichier de `provisoires.py`).
    pub fn modeles_provisoires(&self) -> Vec<(&str, &'static str)> {
        self.modeles
            .iter()
            .filter(|m| m.etat == Etat::Provisoire)
            .map(|m| (m.id.as_str(), m.categorie.fichier_provisoire()))
            .collect()
    }

    /// Comptes par état : (intégrés, en attendant, provisoires).
    pub fn comptes(&self) -> (usize, usize, usize) {
        let l = self.lignes();
        let n = |x: Etat| l.iter().filter(|a| a.4 == x).count();
        (n(Etat::Integre), n(Etat::EnAttendant), n(Etat::Provisoire))
    }
}

fn erreurs_recette(id: &str, r: &RecetteSon) -> Vec<String> {
    let mut e = Vec::new();
    if !GENRES_SONS.contains(&r.genre.as_str()) {
        e.push(format!("son {id} : genre {:?} inconnu", r.genre));
    }
    match r.genre.as_str() {
        "coup" | "rafale" => match r.source.as_deref() {
            Some(s) if SOURCES_SONS.contains(&s) => {}
            s => e.push(format!("son {id} : source {s:?} inconnue")),
        },
        "synthese" => match r.modele.as_deref() {
            Some(m) if MODELES_SONS.contains(&m) || MODELES_SONS_INTERFACE.contains(&m) => {}
            m => e.push(format!("son {id} : modèle {m:?} inconnu")),
        },
        _ => {}
    }
    if r.genre == "rafale" && (r.coups < 2 || !(0.03..=0.5).contains(&r.cadence)) {
        e.push(format!("son {id} : rafale de {} coups, cadence {}", r.coups, r.cadence));
    }
    if r.genre != "rafale" && !(0.02..=30.0).contains(&r.duree) {
        e.push(format!("son {id} : durée {} s", r.duree));
    }
    if !(0.2..=3.0).contains(&r.vitesse) {
        e.push(format!("son {id} : vitesse {}", r.vitesse));
    }
    e
}

#[cfg(test)]
mod tests {
    use super::*;

    fn inventaire() -> Inventaire {
        Inventaire::charger().unwrap_or_else(|e| panic!("{}", e.join("\n")))
    }

    /// Noms de la liste `nom = [` d'un script : la première chaîne de chaque
    /// ligne `('…'`, et les deux identifiants qui la suivent.
    fn tuples(script: &str, liste: &str) -> Vec<(String, Vec<String>)> {
        let debut = script.find(&format!("\n{liste} = [")).unwrap_or_else(|| panic!("{liste} absente"));
        let mut out = Vec::new();
        for ligne in script[debut..].lines().skip(1) {
            let l = ligne.trim();
            if l.starts_with(']') {
                break;
            }
            let Some(reste) = l.strip_prefix("('") else { continue };
            let Some((nom, suite)) = reste.split_once('\'') else { continue };
            let champs = suite.split(',').skip(1).take(2).map(|c| c.trim().to_owned()).collect();
            out.push((nom.to_owned(), champs));
        }
        out
    }

    #[test]
    fn inventaire_valide() {
        let inv = inventaire();
        let (i, a, p) = inv.comptes();
        assert!(i > 0 && a > 0 && p > 0);
    }

    #[test]
    fn refuse_les_erreurs() {
        let mauvais =
            INVENTAIRE.replacen("priorite = 1, etat = \"integre\" },", "priorite = 4, etat = \"integre\" },", 1);
        assert!(Inventaire::lire(&mauvais).is_err());
        let double = INVENTAIRE.replacen("id = \"leclerc-xlr\"", "id = \"leclerc\"", 1);
        assert!(Inventaire::lire(&double).is_err());
    }

    /// Chaque modèle provisoire est fait par `provisoires.py`, dans le fichier de sa
    /// catégorie, et chaque modèle de `provisoires.py` est un provisoire de l'inventaire.
    #[test]
    fn modeles_provisoires_faits() {
        let inv = inventaire();
        let script = include_str!("../blender/provisoires.py");
        let faits = tuples(script, "MODELES");
        let attendus = inv.modeles_provisoires();
        for (id, fichier) in &attendus {
            let f = faits.iter().find(|(n, _)| n == id).unwrap_or_else(|| panic!("{id} : absent de provisoires.py"));
            assert_eq!(f.1.get(1).map(String::as_str), Some(*fichier), "{id} : fichier");
        }
        for (n, _) in &faits {
            assert!(attendus.iter().any(|(id, _)| id == n), "{n} : dans provisoires.py, pas provisoire à l'inventaire");
        }
        assert_eq!(faits.len(), attendus.len(), "doublon dans provisoires.py");
    }

    /// Les vrais modèles convertis par `militaires.py` (véhicules, aéronefs, navires,
    /// constructions), et ceux que font les scripts sans source (`constructions.py`, `civils.py`…), sont
    /// intégrés à l'inventaire.
    #[test]
    fn modeles_integres_convertis() {
        let inv = inventaire();
        let script = include_str!("../blender/militaires.py");
        let projet = [
            include_str!("../blender/avions.py"),
            include_str!("../blender/constructions.py"),
            include_str!("../blender/flotte.py"),
            include_str!("../blender/helicos.py"),
            include_str!("../blender/munitions.py"),
            include_str!("../blender/objets.py"),
            include_str!("../blender/terrestres.py"),
            include_str!("../blender/trains.py"),
        ];
        let civils = include_str!("../blender/civils.py");
        let projet = projet.into_iter().flat_map(|s| tuples(s, "MODELES"));
        let projet = projet.chain(tuples(civils, "VEHICULES")).chain(tuples(civils, "EPAVES"));
        for (id, _) in tuples(script, "MODELES").into_iter().chain(tuples(script, "CONSTRUCTIONS")).chain(projet) {
            let nom = id.split_once('-').map_or(id.as_str(), |(auteur, reste)| {
                if ["rran81", "lafayette50", "matte0", "javierfernandez"].contains(&auteur) {
                    reste
                } else {
                    id.as_str()
                }
            });
            let m =
                inv.modeles.iter().find(|m| m.id == nom).unwrap_or_else(|| panic!("{nom} : absent de l'inventaire"));
            assert_eq!(m.etat, Etat::Integre, "{nom}");
        }
    }

    /// Les personnages de l'inventaire sont faits par `personnages.py`, et rien de plus.
    #[test]
    fn personnages_faits() {
        let inv = inventaire();
        let script = include_str!("../blender/personnages.py");
        let faits: Vec<String> =
            ["HUMAINS", "ZOMBIES"].into_iter().flat_map(|l| tuples(script, l)).map(|(n, _)| n).collect();
        assert_eq!(faits.len(), inv.personnages.len());
        for p in &inv.personnages {
            assert_eq!(p.etat, Etat::Integre, "{}", p.id);
            assert!(faits.contains(&p.id), "{} : absent de personnages.py", p.id);
        }
    }

    /// Les essences de `arbres.py` sont à l'inventaire, et seulement elles.
    #[test]
    fn arbres_a_l_inventaire() {
        let inv = inventaire();
        let script = include_str!("../blender/arbres.py");
        let essences: Vec<String> = tuples(script, "ESSENCES").into_iter().map(|(n, _)| n).collect();
        let arbres: Vec<&str> =
            inv.modeles.iter().filter(|m| m.categorie == CategorieModele::Arbres).map(|m| m.id.as_str()).collect();
        assert_eq!(essences.len(), arbres.len());
        for e in &essences {
            assert!(arbres.contains(&e.as_str()), "{e} : absent de l'inventaire");
        }
    }
}

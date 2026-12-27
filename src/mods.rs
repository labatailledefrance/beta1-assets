//! Assets des mods d'un opérateur (F-03) : lus dans leurs `assets.toml` (crate `beta1-mods`, celui
//! du serveur), téléchargés s'ils viennent d'ailleurs, convertis comme ceux de `base`, puis posés
//! dans la publication, à leur place ou à celle de l'asset qu'ils remplacent.
//!
//! L'identifiant d'une publication vient du chart, qui ne lit pas la PVC des mods : l'opérateur
//! change `mods.revision` quand il change un asset. L'empreinte des mods est rangée avec la
//! publication ([`EMPREINTE`]) : un oubli est signalé, jamais servi sans rien dire.

use std::fs;
use std::path::{Path, PathBuf};

use beta1_common::asset::{BASE, IdAsset, Place};
use beta1_mods::assets::{self, Asset, Assets, Genre, Image, Repertoire};
use beta1_mods::manifeste;
use sha2::{Digest, Sha256};

use crate::conversion::{self, Blender, rendus, sons};
use crate::inventaire::{CategorieModele, Inventaire};
use crate::manifeste::{Asset as Oeuvre, Fichier};
use crate::verification;

/// Fichier de la publication qui garde l'empreinte des mods dont elle est faite.
pub const EMPREINTE: &str = "MODS";
/// Script Blender qui convertit le modèle d'un mod.
const SCRIPT: &str = "mod.py";
/// Côté d'une icône au plus (px), le même que dans le client.
const COTE_ICONE: u32 = 256;
/// Sorties d'une conversion sans Blender, vérifiées en CI : les noms des icônes et des sons servis.
const SORTIES: &str = include_str!("../essais/sorties.sha256");

/// Un mod et ses assets, vérifiés.
#[derive(Debug, Clone)]
pub struct Mod {
    pub id: String,
    pub dossier: PathBuf,
    pub assets: Assets,
}

/// Chaque asset des mods, avec le sien, dans l'ordre de chargement.
pub fn tous(mods: &[Mod]) -> impl Iterator<Item = (&Mod, &Asset)> {
    mods.iter().flat_map(|m| m.assets.asset.iter().map(move |a| (m, a)))
}

/// Ce que l'image produit, pour l'`assets.toml` de `base` (`assets liste`).
pub fn image(inventaire: &Inventaire) -> Image {
    let modeles = |choix: fn(CategorieModele) -> bool| {
        inventaire.modeles.iter().filter(|m| choix(m.categorie)).map(|m| m.id.clone()).collect()
    };
    let sorties = |dossier: &str, extension: &str| {
        let nom = |l: &str| Some(l.split_once("  ")?.1.strip_prefix(dossier)?.strip_suffix(extension)?.to_owned());
        SORTIES.lines().filter_map(nom).collect()
    };
    let photos = conversion::entrees_sans_blender();
    use CategorieModele as C;
    Image {
        vehicules: modeles(|c| {
            matches!(c, C::Vehicules | C::Aeronefs | C::Navires | C::Munitions | C::Armes | C::Monuments)
        }),
        constructions: modeles(|c| matches!(c, C::Constructions | C::Objets | C::Epaves)),
        personnages: inventaire.personnages.iter().map(|p| p.id.clone()).collect(),
        icones: sorties("icones/", ".png"),
        sons: sorties("sons/", ".wav"),
        textures: photos.iter().filter(|(_, n)| n.ends_with(".jpg")).map(|(id, n)| format!("{id}/{n}")).collect(),
    }
}

/// La table `[image]` de l'`assets.toml` de `base`, une ligne par nature.
pub fn liste(i: &Image) -> String {
    let mut t = String::from("[image]\n");
    for (nom, valeurs) in [
        ("vehicules", &i.vehicules),
        ("constructions", &i.constructions),
        ("personnages", &i.personnages),
        ("icones", &i.icones),
        ("sons", &i.sons),
        ("textures", &i.textures),
    ] {
        let mut v = valeurs.clone();
        v.sort();
        let v: Vec<String> = v.iter().map(|x| format!("  \"{x}\",\n")).collect();
        t.push_str(&format!("{nom} = [\n{}]\n", v.concat()));
    }
    t
}

/// Lit les mods de `liste` (sauf `base`, qui est dans l'image) sous `racine`, dans leur ordre de
/// chargement ; toute faute est rapportée, et rien n'est publié.
pub fn lire(racine: &Path, liste: &[String], image: Image) -> Result<Vec<Mod>, String> {
    let liste: Vec<String> = liste.iter().filter(|m| *m != BASE).cloned().collect();
    let mut fautes = Vec::new();
    let ordre = manifeste::ordonner(racine, &liste, &[BASE], &mut fautes);
    let mut repertoire = Repertoire::default();
    let mut refus = repertoire.ajouter(BASE, &[], &Assets { asset: Vec::new(), image: Some(image) });
    let mut mods = Vec::with_capacity(ordre.len());
    for m in ordre {
        let assets = assets::lire(&m.dossier, &m.manifeste.id, &mut fautes);
        let r = repertoire.ajouter(&m.manifeste.id, &m.manifeste.dependances, &assets);
        refus.extend(r.into_iter().map(|e| format!("{} : {e}", m.manifeste.id)));
        mods.push(Mod { id: m.manifeste.id, dossier: m.dossier, assets });
    }
    refus.extend(fautes.into_iter().map(|(chemin, e)| format!("{} : {e}", chemin.display())));
    if refus.is_empty() { Ok(mods) } else { Err(refus.join("\n")) }
}

/// Empreinte de tout ce que ces mods font entrer dans la publication, dans leur ordre.
pub fn empreinte(mods: &[Mod]) -> Result<String, String> {
    let mut h = Sha256::new();
    for m in mods {
        let declaration = m.dossier.join(assets::FICHIER);
        let fichiers = m.assets.asset.iter().filter_map(|a| a.fichier.as_ref()).map(|f| m.dossier.join(f));
        h.update(format!("mod {}\n", m.id));
        for f in [declaration].into_iter().filter(|d| d.exists()).chain(fichiers) {
            let (sha256, _) = verification::empreinte(&f).map_err(|e| format!("{} : {e}", f.display()))?;
            h.update(format!("{sha256}\n"));
        }
    }
    Ok(h.finalize().iter().map(|o| format!("{o:02x}")).collect())
}

/// Les sources externes des mods, comme des assets du manifeste : même téléchargement, mêmes contrôles.
pub fn sources(mods: &[Mod]) -> Vec<Oeuvre> {
    let mut oeuvres = Vec::new();
    for (m, a) in tous(mods) {
        let Some(s) = &a.source else { continue };
        oeuvres.push(Oeuvre {
            id: format!("mods/{}", m.id),
            titre: a.titre.clone(),
            auteur: a.auteur.clone(),
            licence: a.licence.clone(),
            licence_origine: None,
            autorisation: None,
            page: a.page.clone().unwrap_or_default(),
            modifications: a.modifications.clone().unwrap_or_default(),
            remarque: None,
            fichier: vec![Fichier {
                url: Some(s.url.clone()),
                sketchfab: None,
                fourni: false,
                nom: nom_source(a),
                octets: s.octets,
                sha256: s.sha256.clone(),
                extraire: Vec::new(),
            }],
        });
    }
    oeuvres
}

/// Nom local de la source d'un asset : son identifiant, d'un seul tenant.
fn nom_source(a: &Asset) -> String {
    format!("{}.{}", a.id.replace('/', "."), a.genre.extension())
}

/// Le fichier d'un asset : dans son mod, ou téléchargé sous `racine`.
fn fichier(m: &Mod, a: &Asset, racine: &Path) -> PathBuf {
    match &a.fichier {
        Some(f) => m.dossier.join(f),
        None => racine.join("mods").join(&m.id).join(nom_source(a)),
    }
}

/// Une racine où les photos que des mods remplacent sont les leurs, et tous les autres fichiers de la conversion ceux
/// de `racine` ; `None` si aucun n'en remplace.
pub fn photos(mods: &[Mod], racine: &Path, dossier: &Path) -> Result<Option<PathBuf>, String> {
    let remplacees: Vec<(&Mod, &Asset, &str)> = tous(mods)
        .filter(|(_, a)| a.genre == Genre::Texture)
        .filter_map(|(m, a)| Some((m, a, a.remplace.as_deref()?.trim_start_matches("base:"))))
        .collect();
    if remplacees.is_empty() {
        return Ok(None);
    }
    let lier = |de: &Path, nom: &str| {
        let but = dossier.join(nom);
        creer_parent(&but)?;
        rendus::lier_fichier(de, &but)
    };
    for (id, nom) in conversion::entrees_sans_blender() {
        lier(&racine.join(id).join(nom), &format!("{id}/{nom}"))?;
    }
    for (m, a, nom) in remplacees {
        lier(&fichier(m, a, racine), nom)?;
    }
    Ok(Some(dossier.to_owned()))
}

fn creer_parent(chemin: &Path) -> Result<(), String> {
    let d = chemin.parent().ok_or("chemin sans dossier")?;
    fs::create_dir_all(d).map_err(|e| format!("{} : {e}", d.display()))
}

/// Convertit les assets des mods et les pose dans la publication `sortie`, après ceux de `base` ; rend leur nombre.
pub fn poser(mods: &[Mod], racine: &Path, sortie: &Path, blender: &Blender) -> Result<usize, String> {
    let mut n = 0;
    let mut version = None;
    for (m, a) in tous(mods) {
        // Une texture est déjà dans les tableaux ([`photos`]).
        let Some(place) = a.genre.place() else { continue };
        let (source, id) = (fichier(m, a, racine), a.identifiant(&m.id));
        let refus = |e: String| format!("{} : asset « {} » : {e}", m.id, a.id);
        // Un fichier du mod a été vérifié à sa lecture ; celui qui vient d'être téléchargé, pas encore.
        assets::verifier_fichier(&source, a.genre).map_err(refus)?;
        let chemin = |id: &str| {
            IdAsset::lire(id).map(|x| sortie.join(x.chemin(place))).ok_or_else(|| refus(format!("« {id} » illisible")))
        };
        let but = chemin(&id)?;
        creer_parent(&but)?;
        match place {
            Place::Vehicule | Place::Construction => {
                if version.is_none() {
                    version = Some(blender.version()?);
                }
                modele(blender, version.as_deref().unwrap_or_default(), (&id, a.genre), &source, &but)
                    .map_err(refus)?;
            }
            Place::Personnage => rendus::lier_fichier(&source, &but)?,
            Place::Icone => {
                let png = fs::read(&source).map_err(|e| refus(e.to_string()))?;
                icone(&png).map_err(refus)?;
                rendus::lier_fichier(&source, &but)?;
            }
            Place::Son => {
                let wav = sons::d_un_mod(&source).map_err(refus)?;
                // L'ancien fichier est retiré, jamais récrit.
                let _ = fs::remove_file(&but);
                fs::write(&but, wav).map_err(|e| refus(e.to_string()))?;
            }
        }
        if let Some(r) = &a.remplace {
            let cible = chemin(r)?;
            if cible != but {
                creer_parent(&cible)?;
                rendus::lier_fichier(&but, &cible)?;
            }
        }
        n += 1;
    }
    Ok(n)
}

/// Convertit un modèle glTF en `but`, ou le reprend du cache des rendus.
fn modele(
    blender: &Blender,
    version: &str,
    (id, genre): (&str, Genre),
    source: &Path,
    but: &Path,
) -> Result<(), String> {
    let (sha256, _) = verification::empreinte(source).map_err(|e| e.to_string())?;
    let genre = genre_blender(genre);
    let contenu = rendus::contenu(&blender.scripts, SCRIPT)?;
    let cle = rendus::cle_de(SCRIPT, &contenu, version, &format!("\n{id} {genre} {sha256}"));
    let (dossier, nom) = (but.parent().ok_or("chemin sans dossier")?, but.file_name().ok_or("chemin sans nom")?);
    let repris = blender.poser(&cle, dossier, |d| {
        blender.lancer(SCRIPT, &[source.as_os_str(), d.join(nom).as_os_str(), id.as_ref(), genre.as_ref()])
    })?;
    println!("{id} : rendu {cle} {}", if repris { "repris du cache" } else { "fait" });
    Ok(())
}

/// Genre du modèle, pour `mod.py`.
fn genre_blender(g: Genre) -> &'static str {
    match g {
        Genre::Helicoptere => "helicoptere",
        Genre::Avion => "avion",
        Genre::Drone => "drone",
        Genre::Navire => "navire",
        Genre::Construction => "construction",
        _ => "terrestre",
    }
}

/// Vérifie les dimensions d'une icône PNG, lues dans son en-tête.
fn icone(png: &[u8]) -> Result<(), String> {
    let cote = |i: usize| png.get(i..i + 4).and_then(|o| o.try_into().ok()).map(u32::from_be_bytes);
    match (png.get(12..16), cote(16), cote(20)) {
        (Some(b"IHDR"), Some(l), Some(h)) if (1..=COTE_ICONE).contains(&l) && (1..=COTE_ICONE).contains(&h) => Ok(()),
        (Some(b"IHDR"), Some(l), Some(h)) => Err(format!("icône de {l} × {h} px : {COTE_ICONE} au plus")),
        _ => Err("PNG illisible".into()),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::conversion::wav;
    use crate::verification::tests::dossier;

    fn image_du_depot() -> Image {
        image(&Inventaire::charger().unwrap_or_else(|e| panic!("{}", e.join("\n"))))
    }

    /// Un mod sous `racine`, d'un `assets.toml` et de ses fichiers.
    fn ecrire(racine: &Path, id: &str, assets: &str, fichiers: &[(&str, Vec<u8>)]) {
        let d = racine.join(id);
        fs::create_dir_all(d.join("assets")).unwrap();
        fs::write(d.join("mod.toml"), format!("id = \"{id}\"\nversion = \"1.0.0\"\ndependances = [\"base\"]\n"))
            .unwrap();
        fs::write(d.join("assets.toml"), assets).unwrap();
        for (nom, octets) in fichiers {
            fs::write(d.join("assets").join(nom), octets).unwrap();
        }
    }

    fn asset(id: &str, genre: &str, fichier: &str, remplace: &str) -> String {
        let r = if remplace.is_empty() { String::new() } else { format!("remplace = \"{remplace}\"\n") };
        format!(
            "[[asset]]\nid = \"{id}\"\ngenre = \"{genre}\"\nfichier = \"assets/{fichier}\"\n{r}titre = \"T\"\nauteur = \"A\"\nlicence = \"MIT\"\n"
        )
    }

    fn png(cote: u32) -> Vec<u8> {
        let mut p = b"\x89PNG\r\n\x1a\n\0\0\0\x0dIHDR".to_vec();
        p.extend(cote.to_be_bytes());
        p.extend(cote.to_be_bytes());
        p
    }

    /// Ce que l'image produit : les noms de l'inventaire et des sorties, sans doublon, que `base` déclare.
    #[test]
    fn liste_de_l_image() {
        let i = image_du_depot();
        for (noms, attendu) in [
            (&i.vehicules, "leclerc-xlr"),
            (&i.constructions, "tas-munitions"),
            (&i.personnages, "zombie_casual"),
            (&i.icones, "ressources/acier"),
            (&i.sons, "tir-hk416f"),
            (&i.textures, "polyhaven-brick-wall-001/brick_wall_001.jpg"),
        ] {
            assert!(noms.iter().any(|n| n == attendu), "{attendu}");
        }
        assert!(
            Repertoire::default().ajouter(BASE, &[], &Assets { asset: Vec::new(), image: Some(i.clone()) }).is_empty()
        );
        let lue: Assets = toml::from_str(&liste(&i)).unwrap();
        assert_eq!(lue.image.map(|l| l.icones.len()), Some(i.icones.len()));
    }

    #[test]
    fn icones_et_sons() {
        let (r, s) = (dossier("mods"), dossier("mods-sortie"));
        let son = wav::encoder(&[0, 1000, -8000, 0], 44_100);
        let texte = asset("ressources/ciment", "icone", "ciment.png", "")
            + &asset("ressources/acier", "icone", "acier.png", "base:ressources/acier")
            + &asset("tir-canon-bunker", "son", "tir.wav", "base:tir-canon-20");
        ecrire(&r, "bunker", &texte, &[("ciment.png", png(64)), ("acier.png", png(32)), ("tir.wav", son.clone())]);
        let mods = lire(&r, &["base".into(), "bunker".into()], image_du_depot()).unwrap();
        // Ce qu'avait `base` : retiré, pas récrit (ce pourrait être un lien vers le cache).
        fs::create_dir_all(s.join("sons")).unwrap();
        fs::write(s.join("cache.wav"), b"base").unwrap();
        fs::hard_link(s.join("cache.wav"), s.join("sons/tir-canon-20.wav")).unwrap();
        let b = Blender { executable: "absent".into(), scripts: "absent".into(), cache: None };
        assert_eq!(poser(&mods, Path::new("/absent"), &s, &b), Ok(3), "sans modèle : sans Blender");
        assert_eq!(fs::read(s.join("icones/ressources/ciment.png")).unwrap(), png(64));
        assert_eq!(fs::read(s.join("icones/ressources/acier.png")).unwrap(), png(32));
        assert_eq!(fs::read(s.join("sons/tir-canon-bunker.wav")).unwrap(), son, "déjà au format du jeu");
        assert_eq!(fs::read(s.join("sons/tir-canon-20.wav")).unwrap(), son);
        assert_eq!(fs::read(s.join("cache.wav")).unwrap(), b"base");
        // L'empreinte suit les fichiers.
        let avant = empreinte(&mods).unwrap();
        assert_eq!(avant, empreinte(&mods).unwrap());
        fs::write(r.join("bunker/assets/acier.png"), png(16)).unwrap();
        assert_ne!(avant, empreinte(&mods).unwrap());
    }

    #[test]
    fn mods_refuses() {
        let r = dossier("mods-refus");
        let refus = |nom: &str, texte: &str, fichiers: &[(&str, Vec<u8>)]| {
            ecrire(&r, nom, texte, fichiers);
            lire(&r, &[nom.to_owned()], image_du_depot()).err().unwrap_or_default()
        };
        let acier = [("acier.png", png(32))];
        let e = refus("sans-remplace", &asset("ressources/acier", "icone", "acier.png", ""), &acier);
        assert!(e.contains("déjà pris"), "{e}");
        let e = refus("inconnu", &asset("x", "terrestre", "acier.png", "base:absent"), &acier);
        assert!(e.contains(".glb") && e.contains("aucun asset"), "{e}");
        let e = lire(&r, &["absent".into()], image_du_depot()).err().unwrap_or_default();
        assert!(e.contains("mod.toml"), "{e}");
        assert!(icone(&png(COTE_ICONE)).is_ok());
        assert!(icone(&png(COTE_ICONE + 1)).is_err() && icone(&png(0)).is_err() && icone(b"\x89PNG").is_err());
    }

    /// Une photo remplacée est celle du mod ; les autres restent celles de `base`.
    #[test]
    fn photos_remplacees() {
        let (r, racine, d) = (dossier("photos-mod"), dossier("photos-racine"), dossier("photos-lien"));
        for (id, nom) in conversion::entrees_sans_blender() {
            fs::create_dir_all(racine.join(id)).unwrap();
            fs::write(racine.join(id).join(nom), b"base").unwrap();
        }
        let photo = b"\xff\xd8\xff\xe0 du mod".to_vec();
        let brique = "polyhaven-brick-wall-001/brick_wall_001.jpg";
        ecrire(&r, "a", &asset("b", "texture", "b.jpg", &format!("base:{brique}")), &[("b.jpg", photo.clone())]);
        let mods = lire(&r, &["a".into()], image_du_depot()).unwrap();
        assert_eq!(photos(&[], &racine, &d), Ok(None));
        assert_eq!(photos(&mods, &racine, &d), Ok(Some(d.clone())));
        assert_eq!(fs::read(d.join(brique)).unwrap(), photo);
        assert_eq!(fs::read(racine.join(brique)).unwrap(), b"base", "la source reste intacte");
        assert_eq!(fs::read(d.join("polyhaven-concrete/concrete.jpg")).unwrap(), b"base");
    }

    /// Une source externe se télécharge comme un asset du manifeste, sous `mods/<mod>/`.
    #[test]
    fn sources_externes() {
        let r = dossier("mods-sources");
        let s =
            format!("source = {{ url = \"https://exemple.fr/a.png\", octets = 9, sha256 = \"{}\" }}", "0".repeat(64));
        let texte = asset("ressources/ciment", "icone", "x.png", "").replace("fichier = \"assets/x.png\"", &s);
        ecrire(&r, "a", &texte, &[]);
        let mods = lire(&r, &["a".into()], image_du_depot()).unwrap();
        let o = sources(&mods);
        assert_eq!(o.len(), 1);
        let chemin = o[0].fichier[0].chemin(Path::new("/s"), &o[0]);
        assert_eq!(chemin, Path::new("/s/mods/a/ressources.ciment.png"));
        assert_eq!(fichier(&mods[0], &mods[0].assets.asset[0], Path::new("/s")), chemin);
    }
}

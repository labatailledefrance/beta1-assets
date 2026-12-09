# Véhicules, aéronefs et navires militaires (E-01) -> modeles/vehicules/<nom>.p24v,
# un fichier par modèle, chargé par le client quand il en a besoin ; et
# constructions (HESCO, mur Bremer, conteneurs) -> modeles/constructions.p24v,
# tous dans un fichier, même format.
#
# Les modèles gardent leurs textures peintes et leurs coordonnées de texture
# (E-01 : textures peintes, jamais de formes à facettes) : chaque pièce est
# réduite par fusion d'arêtes, qui garde les coutures d'UV, puis lissée par
# angle (arêtes vives au-delà de ANGLE_LISSAGE). Un sous-maillage par
# matériau ; un matériau est une texture de couleur (JPEG, répétée) ou une
# couleur unie (vitres, pièces sans texture).
#
# Repère de sortie : mètres, +X avant, +Y gauche, +Z haut. Origine : au sol,
# au centre de la caisse (véhicules, hélicoptères) ; au centre du modèle
# (avions, drones, qui volent) ; à la flottaison, au milieu de la coque (navires).
#
# Pièces mobiles : les modèles de rran81 suivent les conventions de nommage de
# WARNO (Chassis, Tourelle_01, Axe_Canon_01, Canon_01, Bloc_Moteur_1,
# Helice_Ls_1…). Une pièce est une tourelle (lacet, axe Z), un canon (site,
# axe Y, Canon_0n compris) ou un rotor (Helice_Ls_n, axe de sa plus petite
# dimension : Z pour un rotor principal, Y pour un rotor de queue, X pour une
# hélice propulsive) ; tout le reste est fixe, dans la caisse. Le client tourne
# chaque pièce autour de son pivot, après celles de ses parents.
#
# Deux niveaux de détail : 0 près de la caméra (une dizaine de milliers de
# triangles), 1 au loin (un ou deux milliers). Chaque pièce est réduite à la
# même proportion que le modèle, sans descendre sous un plancher : les pales
# et les canons, fins, ne disparaissent pas.
#
# Textures : au plus TEXTURE_MAX de côté et TEXELS_MAX texels par modèle,
# toutes ensemble ; au-delà, toutes réduites de moitié (même densité relative).
#
# Format (petit-boutiste) : b'P24V', u32 version (2), u32 nombre de modèles ;
# par modèle : u8 longueur du nom, nom UTF-8 (id du manifeste sans l'auteur),
# u8 genre ; u8 nombre de matériaux, et par matériau : couleur (3 u8 sRGB),
# u32 taille de la texture JPEG (0 : couleur unie), ses octets ; u8 nombre de
# pièces ; par pièce : u8 rôle, u8 axe, u8 parent (indice d'une pièce
# précédente, 255 : aucun), pivot (3 f32), puis deux niveaux ; par niveau :
# u8 nombre de sous-maillages ; par sous-maillage : u8 matériau, u32 sommets,
# positions (3 f32 par sommet), normales (3 f32), UV (2 f32, (0, 0) en haut à
# gauche de la texture), u32 indices, indices (u16, trois par triangle).
#
# blender -b --factory-startup -P blender/militaires.py -- <racine> <sortie> [id…]
# (des identifiants : seulement ces modèles, pour un essai).
import bpy, bmesh, sys, os, re, struct, math, tempfile
import numpy as np
from mathutils import Matrix, Vector

RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(SORTIE, exist_ok=True)

VERSION = 2
# Genres (beta1-client, modeles_vehicules.rs).
TERRESTRE, HELICOPTERE, AVION, DRONE, NAVIRE, CONSTRUCTION = range(6)
# Rôles des pièces.
CAISSE, TOURELLE, CANON, ROTOR = range(4)
AUCUN = 255

# (id du manifeste, fichier, genre, triangles près, triangles loin).
MODELES = [
    # Terre.
    ('rran81-leclerc', 'leclerc.glb', TERRESTRE, 14000, 1800),
    ('rran81-leclerc-xlr', 'leclerc-xlr.glb', TERRESTRE, 14000, 1800),
    ('rran81-vbci', 'vbci.glb', TERRESTRE, 12000, 1500),
    ('rran81-vcp', 'vcp.glb', TERRESTRE, 12000, 1500),
    ('rran81-vbmr-griffon', 'vbmr-griffon.glb', TERRESTRE, 12000, 1500),
    ('rran81-vbmr-griffon-command', 'vbmr-griffon-command.glb', TERRESTRE, 12000, 1500),
    ('rran81-vbmr-griffon-mepac', 'vbmr-griffon-mepac.glb', TERRESTRE, 12000, 1500),
    ('rran81-vbmr-griffon-voa', 'vbmr-griffon-voa.glb', TERRESTRE, 12000, 1500),
    ('rran81-ebrc-jaguar', 'ebrc-jaguar.glb', TERRESTRE, 12000, 1500),
    ('rran81-caesar', 'caesar.glb', TERRESTRE, 12000, 1500),
    ('rran81-gbc-180', 'gbc-180.glb', TERRESTRE, 10000, 1200),
    ('rran81-vt4', 'vt4.glb', TERRESTRE, 10000, 1200),
    ('rran81-vps', 'vps.glb', TERRESTRE, 10000, 1200),
    ('rran81-pvp', 'pvp.glb', TERRESTRE, 1500, 400),
    ('rran81-crotale-ng', 'crotale-ng.glb', TERRESTRE, 12000, 1500),
    ('rran81-samp-t-mamba', 'samp-t-mamba.glb', TERRESTRE, 12000, 1500),
    ('rran81-mmp', 'mmp.glb', TERRESTRE, 4000, 500),
    # Hélicoptères.
    ('rran81-nh90-caiman', 'nh90-caiman.glb', HELICOPTERE, 14000, 1800),
    ('rran81-tigre-hap-aa', 'tigre-hap-aa.glb', HELICOPTERE, 14000, 1800),
    ('rran81-tigre-had-aa', 'tigre-had-aa.glb', HELICOPTERE, 14000, 1800),
    ('rran81-tigre-had-atgm', 'tigre-had-atgm.glb', HELICOPTERE, 14000, 1800),
    # Avions et drone.
    ('rran81-rafale-c-air-air', 'rafale-c-air-to-air.glb', AVION, 12000, 1500),
    ('rran81-rafale-c-air-air-2', 'rafale-c-air-to-air-2.glb', AVION, 12000, 1500),
    ('rran81-rafale-c-cas-2', 'rafale-c-cas-2.glb', AVION, 12000, 1500),
    ('rran81-rafale-c-cas-3', 'rafale-c-cas-3.glb', AVION, 12000, 1500),
    ('rran81-rafale-c-cas-aasm', 'rafale-c-cas-aasm.glb', AVION, 12000, 1500),
    ('rran81-mirage-2000d-multirole', 'mirage-2000d-multirole.glb', AVION, 12000, 1500),
    ('rran81-mirage-2000d-strike', 'mirage-2000d-strike.glb', AVION, 12000, 1500),
    ('rran81-mirage-2000d-strike-2', 'mirage-2000d-strike-2.glb', AVION, 12000, 1500),
    ('rran81-mirage-2000d-strike-3', 'mirage-2000d-strike-3.glb', AVION, 12000, 1500),
    ('rran81-mirage-2000d-strike-4', 'mirage-2000d-strike-4.glb', AVION, 12000, 1500),
    ('rran81-mirage-2000-5f', 'mirage-5f.glb', AVION, 12000, 1500),
    ('rran81-spyranger', 'spyranger.glb', DRONE, 4000, 500),
    # Navires.
    ('lafayette50-sna-suffren', 'sna-suffren.glb', NAVIRE, 6000, 800),
    ('matte0-snle-le-triomphant', 'snle-le-triomphant.glb', NAVIRE, 12000, 1500),
    ('javierfernandez-porte-conteneurs', 'cargo-ship.glb', NAVIRE, 12000, 1500),
    ('charles-de-gaulle', 'charles_de_gaulle_aircraft_carrier.glb', NAVIRE, 20000, 2500),
]

# Nom servi des modèles dont l'id du manifeste n'a pas d'auteur (ids de P-24) ;
# les autres : l'id sans l'auteur.
NOMS = {'charles-de-gaulle': 'charles-de-gaulle'}

# Constructions : (nom servi, id du manifeste, fichier, objets gardés ou None,
# triangles près, triangles loin, éclaircissement de la couleur). Le pack de
# conteneurs en compte 37 : on garde un 20 pieds et un 40 pieds fermés. La
# texture du mur Bremer est presque noire (moyenne 52/255), un vrai Bremer est
# en béton clair.
CONSTRUCTIONS = [
    ('hesco', 'kidosn-hesco', 'hesco.glb', None, 3000, 300, 1.0),
    ('bremer', 'endbored-bremer', 'bremer.glb', None, 600, 100, 2.6),
    ('conteneur-20', 'drcrazzie-conteneurs', 'container_pack.glb', ['Object_92'], 2000, 300, 1.0),
    ('conteneur-40', 'drcrazzie-conteneurs', 'container_pack.glb', ['Object_82'], 2000, 300, 1.0),
]

# Navires venus d'autres auteurs, à remettre à l'échelle : longueur hors tout
# et tirant d'eau en surface (m), valeurs publiques (Triomphant : à vérifier) ;
# remaillage en voxels (taille en m) et couleur unie, ou None ; superstructure
# à l'arrière. Le Suffren est un écorché (aménagements intérieurs, couleurs de
# sommets disparates) : on n'en garde que la coque, remaillée en voxels, d'un
# seul tenant, noire comme le revêtement anéchoïque. Le porte-conteneurs est
# générique : taille d'un petit porte-conteneurs de ligne (feeder), tirant
# d'eau lu sur la ligne de flottaison de sa texture.
NAVIRES = {
    'lafayette50-sna-suffren': (99.5, 7.3, 0.2, (0.02, 0.02, 0.022), False),
    'matte0-snle-le-triomphant': (138.0, 10.6, None, None, False),
    'javierfernandez-porte-conteneurs': (140.0, 8.0, None, None, True),
    'charles-de-gaulle': (261.5, 9.4, None, None, False),
}

# Plancher de triangles d'une pièce réduite ; un rotor garde ses pales
# entières jusqu'à PLANCHER_ROTOR (réduites, elles disparaissent).
PLANCHER = 24
PLANCHER_ROTOR = 120
# Arêtes vives au-delà de cet angle entre faces ; lissées en deçà.
ANGLE_LISSAGE = math.radians(35)
# Textures : côté et texels au plus par modèle, plus petit côté, qualité JPEG.
TEXTURE_MAX = 2048
TEXELS_MAX = 5_000_000
TEXTURE_MIN = 64
QUALITE = 88
# Sommets au plus par sous-maillage (indices u16).
SOMMETS_MAX = 65535
VITRE = (0.03, 0.045, 0.05)
GRIS = (0.3, 0.3, 0.3)
ROLES = [(re.compile(r'^Helice_Ls_\d+$'), ROTOR), (re.compile(r'^Tourelle_\d+$'), TOURELLE),
         (re.compile(r'^Axe_Canon_\d+$'), CANON)]


def base(nom):
    """Nom sans suffixe de doublon de Blender (`.001`)."""
    return re.sub(r'\.\d{3}$', '', nom)


def role(o):
    b = base(o.name)
    for motif, r in ROLES:
        if motif.match(b):
            return r
    return None


def importer(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RACINE, f))


def pieces():
    """Pièces du modèle importé : [(rôle, parent, pivot, [objets maillages])],
    la caisse en premier ; parents avant enfants."""
    noeuds = [o for o in bpy.data.objects if role(o) is not None]
    # Parents avant enfants : par profondeur dans la hiérarchie.
    def profondeur(o):
        n = 0
        while o.parent:
            o = o.parent; n += 1
        return n
    noeuds.sort(key=lambda o: (profondeur(o), o.name))
    indice = {o.name: i + 1 for i, o in enumerate(noeuds)}

    def piece_de(o):
        while o is not None:
            if o.name in indice:
                return indice[o.name]
            o = o.parent
        return 0

    liste = [[CAISSE, AUCUN, Vector((0, 0, 0)), []]]
    for o in noeuds:
        liste.append([role(o), piece_de(o.parent), o.matrix_world.translation.copy(), []])
    for o in bpy.data.objects:
        if o.type == 'MESH' and len(o.data.polygons):
            liste[piece_de(o)][3].append(o)
    return liste


def actif(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def cuire(objets):
    """Un objet par pièce : maillages copiés, transformations du monde
    appliquées aux sommets, un seul jeu d'UV (nommé pareil partout, pour que
    la jointure le garde), joints et triangulés. Rend None sans géométrie."""
    copies = []
    for o in objets:
        me = o.data.copy()
        m = o.matrix_world.copy()
        me.transform(m)
        if m.determinant() < 0:
            me.flip_normals()
        # Le seul jeu d'UV actif, sous un nom commun.
        if me.uv_layers:
            garde = me.uv_layers.active.name
            for l in [l for l in me.uv_layers if l.name != garde]:
                me.uv_layers.remove(l)
            me.uv_layers[0].name = 'UV'
        else:
            me.uv_layers.new(name='UV')
        c = bpy.data.objects.new('p', me)
        bpy.context.scene.collection.objects.link(c)
        # Matériaux portés par l'objet plutôt que par le maillage.
        for i, s in enumerate(o.material_slots):
            if s.link == 'OBJECT' and i < len(c.material_slots):
                c.material_slots[i].material = s.material
        copies.append(c)
    if not copies:
        return None
    bpy.ops.object.select_all(action='DESELECT')
    for c in copies:
        c.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    # Normales d'origine retirées : elles ne survivent pas à la réduction.
    if o.data.has_custom_normals:
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    return o


def amont(entree, vus=None):
    """Source de la couleur branchée sur une entrée : ('image', image),
    ('sommets', nom d'attribut) ou None."""
    vus = vus or set()
    for l in entree.links:
        n = l.from_node
        if n.name in vus:
            continue
        vus.add(n.name)
        if n.type == 'TEX_IMAGE' and n.image:
            return ('image', n.image)
        if n.type == 'VERTEX_COLOR':
            return ('sommets', n.layer_name)
        if n.type == 'ATTRIBUTE':
            return ('sommets', n.attribute_name)
        for e in n.inputs:
            if e.is_linked:
                r = amont(e, vus)
                if r:
                    return r
    return None


def source(m, o):
    """Matériau du modèle pour un matériau de Blender : ('image', nom de
    l'image) ou ('unie', couleur linéaire arrondie)."""
    unie = lambda c: ('unie', tuple(round(float(x), 3) for x in c[:3]))
    if m is None:
        return unie(GRIS)
    if any(k in m.name.lower() for k in ('vitre', 'window', 'glass', 'verre')):
        return unie(VITRE)
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
    if b is None:
        return unie(m.diffuse_color)
    entree = b.inputs['Base Color']
    r = amont(entree) if entree.is_linked else None
    if r and r[0] == 'image':
        return ('image', r[1].name)
    if r and r[0] == 'sommets':
        # Couleurs des sommets : leur moyenne.
        a = o.data.color_attributes.get(r[1]) or (o.data.color_attributes[0] if o.data.color_attributes else None)
        if a is not None and len(a.data):
            buf = np.empty(len(a.data) * 4, dtype=np.float32)
            a.data.foreach_get('color', buf)
            return unie(buf.reshape(-1, 4)[:, :3].mean(axis=0))
        return unie(GRIS)
    return unie(entree.default_value)


def bornes(o):
    P = [v.co for v in o.data.vertices]
    return Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])


def bornes_de(objs):
    los, his = zip(*[bornes(o) for o in objs])
    return (Vector([min(l[i] for l in los) for i in range(3)]), Vector([max(h[i] for h in his) for i in range(3)]))


def copie(o):
    c = o.copy(); c.data = o.data.copy()
    bpy.context.scene.collection.objects.link(c)
    return c


def remailler(o, voxel):
    actif(o)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=r.name)
    return o


def coque(o, voxel):
    """Remaillage en voxels, puis seul le plus grand morceau connexe (la coque)."""
    remailler(o, voxel)
    bm = bmesh.new(); bm.from_mesh(o.data)
    vus, morceaux = set(), []
    for f in bm.faces:
        if f.index in vus:
            continue
        pile, groupe = [f], []
        vus.add(f.index)
        while pile:
            g = pile.pop(); groupe.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in vus:
                        vus.add(h.index); pile.append(h)
        morceaux.append(groupe)
    morceaux.sort(key=len)
    bmesh.ops.delete(bm, geom=[f for g in morceaux[:-1] for f in g], context='FACES')
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    return o


def elaguer(liste, objs):
    """Retire les pièces sans géométrie ni pièce enfant qui en ait (nœuds
    d'emport vides) ; renumérote les parents."""
    garder = [o is not None for o in objs]
    garder[0] = True
    for i in range(len(liste) - 1, 0, -1):
        if garder[i] and liste[i][1] != AUCUN:
            garder[liste[i][1]] = True
    nouveau = {}
    for i, g in enumerate(garder):
        if g:
            nouveau[i] = len(nouveau)
    l2, o2 = [], []
    for i, (p, o) in enumerate(zip(liste, objs)):
        if garder[i]:
            r, parent, pivot, objets = p
            l2.append([r, nouveau[parent] if parent != AUCUN else AUCUN, pivot, objets])
            o2.append(o)
    return l2, o2


def reduire(o, cible):
    """Réduction par fusion d'arêtes (garde les coutures d'UV et les matériaux),
    puis lissage par angle."""
    n = len(o.data.polygons)
    actif(o)
    if n > cible:
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = cible / n
        d.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=d.name)
    bpy.ops.object.shade_smooth_by_angle(angle=ANGLE_LISSAGE)
    return o


def srgb(c):
    def un(x):
        x = min(max(float(x), 0.0), 1.0)
        return x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055
    return bytes(int(round(un(x) * 255)) for x in c)


def niveau(o, table):
    """Sous-maillages d'un niveau : sommets soudés par (position, normale, UV),
    un sous-maillage par matériau du modèle (`table` : emplacement de matériau
    de l'objet → indice au modèle)."""
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    if n == 0:
        return struct.pack('<B', 0)
    tl = np.empty(n * 3, dtype=np.int32); me.loop_triangles.foreach_get('loops', tl)
    tm = np.empty(n, dtype=np.int32); me.loop_triangles.foreach_get('material_index', tm)
    nl = len(me.loops)
    vi = np.empty(nl, dtype=np.int32); me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get('co', co)
    nr = np.empty(nl * 3, dtype=np.float32); me.corner_normals.foreach_get('vector', nr)
    uv = np.zeros(nl * 2, dtype=np.float32)
    if me.uv_layers.active:
        me.uv_layers.active.data.foreach_get('uv', uv)
    P = co.reshape(-1, 3)[vi]
    N = nr.reshape(-1, 3)
    UV = uv.reshape(-1, 2).copy()
    # Origine des UV en haut à gauche de l'image (glTF, wgpu) ; Blender : en bas à gauche.
    UV[:, 1] = 1.0 - UV[:, 1]
    cle = np.concatenate([np.round(P * 1e4), np.round(N * 1e3), np.round(UV * 1e5)], axis=1)
    mats = np.array([table[i] if i < len(table) else 0 for i in range(max(len(table), int(tm.max()) + 1))])[tm]
    sortie = bytearray()
    presents = sorted(set(mats.tolist()))
    sortie += struct.pack('<B', len(presents))
    for m in presents:
        coins = tl.reshape(-1, 3)[mats == m].ravel()
        _, premier, inverse = np.unique(cle[coins], axis=0, return_index=True, return_inverse=True)
        rep = coins[premier]
        if len(rep) > SOMMETS_MAX:
            raise RuntimeError(f'{len(rep)} sommets dans un sous-maillage')
        normales = N[rep] / np.maximum(np.linalg.norm(N[rep], axis=1, keepdims=True), 1e-6)
        sortie += struct.pack('<BI', m, len(rep))
        sortie += P[rep].astype('<f4').tobytes() + normales.astype('<f4').tobytes() + UV[rep].astype('<f4').tobytes()
        sortie += struct.pack('<I', len(inverse)) + inverse.reshape(-1).astype('<u2').tobytes()
    return bytes(sortie)


def texture(nom_image, facteur, eclat):
    """Image réduite de `facteur`, éclaircie de `eclat`, en JPEG."""
    img = bpy.data.images[nom_image]
    w, h = img.size
    w2, h2 = max(TEXTURE_MIN, int(w * facteur)), max(TEXTURE_MIN, int(h * facteur))
    if (w2, h2) != (w, h):
        img.scale(w2, h2)
    if eclat != 1.0:
        px = np.empty(w2 * h2 * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(-1, 4)
        px[:, :3] = np.minimum(px[:, :3] * eclat, 1.0)
        img.pixels.foreach_set(px.ravel())
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 't.jpg')
        img.file_format = 'JPEG'
        img.save(filepath=f, quality=QUALITE)
        return open(f, 'rb').read()


def repere(ident, genre, objs, caisse):
    """Matrice qui ramène le modèle au repère du jeu."""
    if genre == NAVIRE:
        longueur, tirant = NAVIRES[ident][:2]
        lo, hi = bornes_de(objs)
        # Axe long sur X.
        rot = Matrix.Identity(4) if hi.x - lo.x >= hi.y - lo.y else Matrix.Rotation(math.radians(-90), 4, 'Z')
        for o in objs:
            o.data.transform(rot)
        lo, hi = bornes_de(objs)
        s = longueur / (hi.x - lo.x)
        # L'avant est du côté du kiosque (le plus haut), en avant du milieu ; à
        # l'opposé de la superstructure quand elle est à l'arrière (cargo).
        haut = [v.co.x for o in objs for v in o.data.vertices if v.co.z > hi.z - 0.15 * (hi.z - lo.z)]
        avant = 1.0 if sum(haut) / len(haut) > (lo.x + hi.x) / 2 else -1.0
        if NAVIRES[ident][4]:
            avant = -avant
        m = (Matrix.Rotation(math.radians(0 if avant > 0 else 180), 4, 'Z') @ Matrix.Scale(s, 4)
             @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
        return Matrix.Translation((0, 0, -tirant)) @ m, rot
    if genre == CONSTRUCTION:
        # Grand côté sur X, centre de l'emprise, au sol.
        lo, hi = bornes_de(objs)
        rot = Matrix.Identity(4) if hi.x - lo.x >= hi.y - lo.y else Matrix.Rotation(math.radians(90), 4, 'Z')
        for o in objs:
            o.data.transform(rot)
        lo, hi = bornes_de(objs)
        return Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)), rot
    lo, hi = bornes_de(objs)
    lc, hc = bornes_de([caisse]) if caisse else (lo, hi)
    z = (lo.z + hi.z) / 2 if genre in (AVION, DRONE) else lo.z
    return Matrix.Translation((-(lc.x + hc.x) / 2, -(lc.y + hc.y) / 2, -z)), Matrix.Identity(4)


def modele(nom, ident, fichier_glb, genre, pres, loin, garder, eclat):
    """Un modèle converti, au format décrit en tête."""
    importer(os.path.join(ident, fichier_glb))
    if garder:
        for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in garder]:
            bpy.data.objects.remove(o, do_unlink=True)
    liste = pieces()
    objs = [cuire(objets) for _, _, _, objets in liste]
    liste, objs = elaguer(liste, objs)
    presents = [o for o in objs if o is not None]
    m, rot = repere(ident, genre, presents, objs[0])
    for o in presents:
        o.data.transform(m)
    voxel, unie = NAVIRES.get(ident, (0, 0, None, None, False))[2:4]
    if voxel:
        coque(objs[0], voxel)
    # Matériaux du modèle, et pour chaque pièce : emplacement → indice au modèle.
    materiaux, tables = [], []
    for o in objs:
        t = []
        for s in (o.material_slots if o is not None else []):
            src = ('unie', tuple(round(x, 3) for x in unie)) if unie else source(s.material, o)
            if src not in materiaux:
                materiaux.append(src)
            t.append(materiaux.index(src))
        if o is not None and not t:
            src = ('unie', tuple(round(x, 3) for x in (unie or GRIS)))
            if src not in materiaux:
                materiaux.append(src)
            t.append(materiaux.index(src))
        tables.append(t)
    if len(materiaux) > 255:
        raise RuntimeError(f'{nom} : {len(materiaux)} matériaux')
    # Textures : même réduction pour toutes, jusqu'à tenir dans les bornes.
    tailles = [bpy.data.images[s[1]].size[:] for s in materiaux if s[0] == 'image']
    facteur = 1.0
    while tailles and (sum(w * h for w, h in tailles) * facteur ** 2 > TEXELS_MAX
                       or max(max(w, h) for w, h in tailles) * facteur > TEXTURE_MAX):
        facteur /= 2
    entete_mats = struct.pack('<B', len(materiaux))
    octets_textures = 0
    for genre_src, valeur in materiaux:
        if genre_src == 'image':
            jpeg = texture(valeur, facteur, eclat)
            octets_textures += len(jpeg)
            entete_mats += srgb((1, 1, 1)) + struct.pack('<I', len(jpeg)) + jpeg
        else:
            c = [min(x * eclat, 1.0) for x in valeur]
            entete_mats += srgb(c) + struct.pack('<I', 0)
    total = sum(len(o.data.polygons) for o in presents)
    corps = bytearray()
    for (r, parent, pivot, _), o, table in zip(liste, objs, tables):
        pivot = m @ (rot @ pivot)
        axe = 2
        if r == CANON:
            axe = 1
        elif r == ROTOR and o is not None:
            lo, hi = bornes(o)
            axe = min(range(3), key=lambda i: hi[i] - lo[i])
        corps += struct.pack('<BBB3f', r, axe, parent, pivot.x, pivot.y, pivot.z)
        if o is None:
            corps += struct.pack('<B', 0) * 2
            continue
        n = len(o.data.polygons)
        plancher = PLANCHER_ROTOR if r == ROTOR else PLANCHER
        k0, k1 = (max(min(n, plancher), int(n * c / total)) for c in (pres, loin))
        corps += niveau(reduire(copie(o), k0), table)
        corps += niveau(reduire(copie(o), k1), table)
    b = nom.encode()
    lo, hi = bornes_de(presents)
    print('MODELE', nom, 'pieces', len(liste), 'triangles', total, 'materiaux', len(materiaux),
          'textures', octets_textures, 'facteur', facteur, 'dimensions', [round(hi[i] - lo[i], 2) for i in range(3)])
    return (struct.pack('<B', len(b)) + b + struct.pack('<B', genre) + entete_mats
            + struct.pack('<B', len(liste)) + bytes(corps))


def ecrire(entrees, chemin):
    """Écrit les modèles [(nom, id, fichier, genre, près, loin, gardés, éclat)] dans un fichier."""
    sortie = bytearray(b'P24V' + struct.pack('<2I', VERSION, len(entrees)))
    for e in entrees:
        sortie += modele(*e)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, 'wb') as f:
        f.write(sortie)
    print(os.path.relpath(chemin, SORTIE), len(sortie), 'octets')


vehicules = [(NOMS.get(i, i.split('-', 1)[1]), i, f, g, p, l, None, 1.0) for i, f, g, p, l in MODELES]
constructions = [(n, i, f, CONSTRUCTION, p, l, g, e) for n, i, f, g, p, l, e in CONSTRUCTIONS]
if SEULS:
    vehicules = [m for m in vehicules if m[1] in SEULS]
    constructions = [m for m in constructions if m[1] in SEULS]
# Un fichier par véhicule : le client ne charge que ceux qu'il affiche.
for v in vehicules:
    ecrire([v], os.path.join(SORTIE, 'vehicules', v[0] + '.p24v'))
if constructions or not SEULS:
    ecrire(constructions, os.path.join(SORTIE, 'constructions.p24v'))

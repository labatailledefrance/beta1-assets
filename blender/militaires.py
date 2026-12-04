# Véhicules, aéronefs et navires militaires (E-01) -> modeles/vehicules.p24v,
# et constructions (HESCO, mur Bremer, conteneurs) -> modeles/constructions.p24v,
# même format, lus par le client.
#
# Comme les arbres (arbres.py) : triangles à faces plates et couleur par face,
# la texture d'origine étant échantillonnée sur chaque face ; le client n'a ni
# texture ni UV à gérer, et la passe pixel art unifie le tout (E-01).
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
# Deux niveaux de détail : 0 près de la caméra (quelques milliers de
# triangles), 1 au loin (quelques centaines). Chaque pièce est réduite à la
# même proportion que le modèle, sans descendre sous un plancher : les pales
# et les canons, fins, ne disparaissent pas.
#
# Format (petit-boutiste) : b'P24V', u32 version, u32 nombre de modèles ;
# par modèle : u8 longueur du nom, nom UTF-8 (id du manifeste sans l'auteur),
# u8 genre, u8 nombre de pièces ; par pièce : u8 rôle, u8 axe, u8 parent
# (indice d'une pièce précédente, 255 : aucun), pivot (3 f32), puis deux
# niveaux : u32 triangles, positions (9 f32 par triangle), couleurs (3 u8 sRGB
# par triangle).
#
# blender -b --factory-startup -P blender/militaires.py -- <racine> <sortie> [id…]
# (des identifiants : seulement ces modèles, pour un essai).
import bpy, bmesh, sys, os, re, struct, math
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

RACINE, SORTIE, *SEULS = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(SORTIE, exist_ok=True)

VERSION = 1
# Genres (beta1-client, modeles_vehicules.rs).
TERRESTRE, HELICOPTERE, AVION, DRONE, NAVIRE, CONSTRUCTION = range(6)
# Rôles des pièces.
CAISSE, TOURELLE, CANON, ROTOR = range(4)
AUCUN = 255

# (id du manifeste, fichier, genre, triangles près, triangles loin).
MODELES = [
    # Terre.
    ('rran81-leclerc', 'leclerc.glb', TERRESTRE, 3500, 450),
    ('rran81-leclerc-xlr', 'leclerc-xlr.glb', TERRESTRE, 3500, 450),
    ('rran81-vbci', 'vbci.glb', TERRESTRE, 3000, 400),
    ('rran81-vcp', 'vcp.glb', TERRESTRE, 3000, 400),
    ('rran81-vbmr-griffon', 'vbmr-griffon.glb', TERRESTRE, 3000, 400),
    ('rran81-vbmr-griffon-command', 'vbmr-griffon-command.glb', TERRESTRE, 3000, 400),
    ('rran81-vbmr-griffon-mepac', 'vbmr-griffon-mepac.glb', TERRESTRE, 3000, 400),
    ('rran81-vbmr-griffon-voa', 'vbmr-griffon-voa.glb', TERRESTRE, 3000, 400),
    ('rran81-ebrc-jaguar', 'ebrc-jaguar.glb', TERRESTRE, 3000, 400),
    ('rran81-caesar', 'caesar.glb', TERRESTRE, 3000, 400),
    ('rran81-gbc-180', 'gbc-180.glb', TERRESTRE, 2500, 350),
    ('rran81-vt4', 'vt4.glb', TERRESTRE, 2000, 300),
    ('rran81-vps', 'vps.glb', TERRESTRE, 2000, 300),
    ('rran81-pvp', 'pvp.glb', TERRESTRE, 1500, 250),
    ('rran81-crotale-ng', 'crotale-ng.glb', TERRESTRE, 3000, 400),
    ('rran81-samp-t-mamba', 'samp-t-mamba.glb', TERRESTRE, 3000, 400),
    ('rran81-mmp', 'mmp.glb', TERRESTRE, 1000, 150),
    # Hélicoptères.
    ('rran81-nh90-caiman', 'nh90-caiman.glb', HELICOPTERE, 3500, 500),
    ('rran81-tigre-hap-aa', 'tigre-hap-aa.glb', HELICOPTERE, 3500, 500),
    ('rran81-tigre-had-aa', 'tigre-had-aa.glb', HELICOPTERE, 3500, 500),
    ('rran81-tigre-had-atgm', 'tigre-had-atgm.glb', HELICOPTERE, 3500, 500),
    # Avions et drone.
    ('rran81-rafale-c-air-air', 'rafale-c-air-to-air.glb', AVION, 3000, 400),
    ('rran81-rafale-c-air-air-2', 'rafale-c-air-to-air-2.glb', AVION, 3000, 400),
    ('rran81-rafale-c-cas-2', 'rafale-c-cas-2.glb', AVION, 3000, 400),
    ('rran81-rafale-c-cas-3', 'rafale-c-cas-3.glb', AVION, 3000, 400),
    ('rran81-rafale-c-cas-aasm', 'rafale-c-cas-aasm.glb', AVION, 3000, 400),
    ('rran81-mirage-2000d-multirole', 'mirage-2000d-multirole.glb', AVION, 3000, 400),
    ('rran81-mirage-2000d-strike', 'mirage-2000d-strike.glb', AVION, 3000, 400),
    ('rran81-mirage-2000d-strike-2', 'mirage-2000d-strike-2.glb', AVION, 3000, 400),
    ('rran81-mirage-2000d-strike-3', 'mirage-2000d-strike-3.glb', AVION, 3000, 400),
    ('rran81-mirage-2000d-strike-4', 'mirage-2000d-strike-4.glb', AVION, 3000, 400),
    ('rran81-mirage-2000-5f', 'mirage-5f.glb', AVION, 3000, 400),
    ('rran81-spyranger', 'spyranger.glb', DRONE, 1000, 150),
    # Navires.
    ('lafayette50-sna-suffren', 'sna-suffren.glb', NAVIRE, 3000, 400),
    ('matte0-snle-le-triomphant', 'snle-le-triomphant.glb', NAVIRE, 3000, 400),
    ('javierfernandez-porte-conteneurs', 'cargo-ship.glb', NAVIRE, 3000, 400),
]

# Constructions : (nom servi, id du manifeste, fichier, objets gardés ou None,
# triangles près, triangles loin, éclaircissement de la couleur). Le pack de
# conteneurs en compte 37 : on garde un 20 pieds et un 40 pieds fermés. La
# texture du mur Bremer est presque noire (moyenne 52/255), un vrai Bremer est
# en béton clair.
CONSTRUCTIONS = [
    ('hesco', 'kidosn-hesco', 'hesco.glb', None, 900, 150, 1.0),
    ('bremer', 'endbored-bremer', 'bremer.glb', None, 300, 60, 2.6),
    ('conteneur-20', 'drcrazzie-conteneurs', 'container_pack.glb', ['Object_92'], 1500, 200, 1.0),
    ('conteneur-40', 'drcrazzie-conteneurs', 'container_pack.glb', ['Object_82'], 1500, 200, 1.0),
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
}

# Plancher de triangles d'une pièce réduite ; un rotor garde ses pales
# entières jusqu'à PLANCHER_ROTOR (réduites, elles disparaissent).
PLANCHER = 24
PLANCHER_ROTOR = 120
# Niveau lointain : chaque pièce est remaillée en voxels (taille du modèle
# divisée par VOXELS) avant d'être réduite. Les maillages d'origine sont
# coupés aux coutures d'UV et aux arêtes vives : réduits tels quels à
# quelques centaines de triangles, ils se déchirent ; soudés, la réduction
# bute sur leurs arêtes non manifold. Remaillés, ils sont étanches.
VOXELS = 80
VITRE = (0.03, 0.045, 0.05)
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


def cuire(objets):
    """Un objet par pièce : maillages copiés, transformations du monde
    appliquées aux sommets, joints et triangulés. Rend None sans géométrie."""
    copies = []
    for o in objets:
        me = o.data.copy()
        m = o.matrix_world.copy()
        me.transform(m)
        if m.determinant() < 0:
            me.flip_normals()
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


def couleurs_faces(o, images):
    """Couleur linéaire de chaque face : vitres sombres ; sinon texture de la
    couleur de base, moyenne aux coins et au centre de la face, ou couleurs
    des sommets, ou couleur unie du matériau."""
    me = o.data
    sources = []
    for s in o.material_slots:
        m = s.material
        if m is None:
            sources.append(('unie', (0.3, 0.3, 0.3))); continue
        if any(k in m.name.lower() for k in ('vitre', 'window', 'glass', 'verre')):
            sources.append(('unie', VITRE)); continue
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
        if b is None:
            sources.append(('unie', tuple(m.diffuse_color[:3]))); continue
        entree = b.inputs['Base Color']
        r = amont(entree) if entree.is_linked else None
        if r and r[0] == 'image':
            img = r[1]
            if img.name not in images:
                w, h = img.size
                px = np.empty(w * h * 4, dtype=np.float32)
                img.pixels.foreach_get(px)
                px = px.reshape(h, w, 4)
                # Blender rend les pixels d'une image 8 bits tels qu'encodés
                # (sRGB), quel que soit l'espace déclaré : linéarisés ici.
                if not img.is_float and img.colorspace_settings.name == 'sRGB':
                    c = px[:, :, :3]
                    px[:, :, :3] = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
                images[img.name] = px
            sources.append(('image', img.name))
        elif r and r[0] == 'sommets':
            sources.append(('sommets', r[1]))
        else:
            sources.append(('unie', tuple(entree.default_value[:3])))
    uv = me.uv_layers.active.data if me.uv_layers.active else None
    attr = None
    if me.color_attributes:
        a = me.color_attributes.active_color or me.color_attributes[0]
        buf = np.empty(len(a.data) * 4, dtype=np.float32)
        a.data.foreach_get('color', buf)
        attr = (a.domain, buf.reshape(-1, 4)[:, :3])
    sortie = []
    for p in me.polygons:
        src = sources[p.material_index] if p.material_index < len(sources) else ('unie', (0.3, 0.3, 0.3))
        c = np.array((0.3, 0.3, 0.3))
        if src[0] == 'unie':
            c = np.array(src[1])
        elif src[0] == 'image' and uv is not None:
            px = images[src[1]]
            h, w = px.shape[:2]
            us = [uv[i].uv for i in p.loop_indices]
            pts = us + [sum(us, Vector((0, 0))) / len(us)]
            acc = np.zeros(3)
            for q in pts:
                acc += px[int((q.y % 1.0) * h) % h, int((q.x % 1.0) * w) % w, :3]
            c = acc / len(pts)
        elif src[0] == 'sommets' and attr is not None:
            domaine, cols = attr
            idx = list(p.loop_indices) if domaine == 'CORNER' else list(p.vertices)
            c = cols[idx].mean(axis=0)
        sortie.append(c)
    return sortie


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
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True); bpy.context.view_layer.objects.active = o
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=r.name)
    return o


def lointain(o, cible, voxel):
    """Copie remaillée en voxels puis réduite ; une petite pièce (pales,
    canon fin) est seulement réduite : les voxels l'effaceraient."""
    c = copie(o)
    lo, hi = bornes(c)
    if len(c.data.polygons) > 2 * cible and min(hi - lo) > 2 * voxel:
        remailler(c, voxel)
        # Le remaillage rend des quadrilatères : la réduction compte des faces.
        bm = bmesh.new(); bm.from_mesh(c.data)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.to_mesh(c.data); bm.free()
    return reduire(c, cible)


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
    n = len(o.data.polygons)
    if n > cible:
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True); bpy.context.view_layer.objects.active = o
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = cible / n
        bpy.ops.object.modifier_apply(modifier=d.name)
    return o


def triangles(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    t = [tuple(l.vert.co.copy() for l in f.loops) for f in bm.faces]
    bm.free()
    return t


def srgb(c):
    def un(x):
        x = min(max(float(x), 0.0), 1.0)
        return x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055
    return bytes(int(round(un(x) * 255)) for x in c)


def niveau(tris, bvh, cols):
    """Chaque face prend la couleur de la face d'origine la plus proche de son centre."""
    pos = bytearray(); col = bytearray()
    for t in tris:
        _, _, i, _ = bvh.find_nearest((t[0] + t[1] + t[2]) / 3)
        c = cols[i] if i is not None else (0.3, 0.3, 0.3)
        for v in t:
            pos += struct.pack('<3f', v.x, v.y, v.z)
        col += srgb(c)
    return struct.pack('<I', len(tris)) + bytes(pos) + bytes(col)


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


def ecrire(entrees, fichier):
    """Convertit les modèles [(nom, id, fichier, genre, près, loin, gardés, éclat)]."""
    sortie = bytearray(b'P24V' + struct.pack('<2I', VERSION, len(entrees)))
    for nom, ident, fichier_glb, genre, pres, loin, garder, eclat in entrees:
        importer(os.path.join(ident, fichier_glb))
        if garder:
            for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in garder]:
                bpy.data.objects.remove(o, do_unlink=True)
        liste = pieces()
        images = {}
        objs = [cuire(objets) for _, _, _, objets in liste]
        liste, objs = elaguer(liste, objs)
        presents = [o for o in objs if o is not None]
        m, rot = repere(ident, genre, presents, objs[0])
        for o in presents:
            o.data.transform(m)
        voxel, unie = NAVIRES.get(ident, (0, 0, None, None, False))[2:4]
        if voxel:
            coque(objs[0], voxel)
        total = sum(len(o.data.polygons) for o in presents)
        lo, hi = bornes_de(presents)
        voxel_loin = max(hi - lo) / VOXELS
        corps = bytearray()
        for (r, parent, pivot, _), o in zip(liste, objs):
            pivot = m @ (rot @ pivot)
            axe = 2
            if r == CANON:
                axe = 1
            elif r == ROTOR and o is not None:
                lo, hi = bornes(o)
                axe = min(range(3), key=lambda i: hi[i] - lo[i])
            entete = struct.pack('<BBB3f', r, axe, parent, pivot.x, pivot.y, pivot.z)
            if o is None:
                corps += entete + struct.pack('<I', 0) * 2
                continue
            cols = [np.array(unie)] * len(o.data.polygons) if unie else couleurs_faces(o, images)
            if eclat != 1.0:
                cols = [np.minimum(np.array(c) * eclat, 1.0) for c in cols]
            bm = bmesh.new(); bm.from_mesh(o.data)
            bvh = BVHTree.FromBMesh(bm)
            n = len(o.data.polygons)
            plancher = PLANCHER_ROTOR if r == ROTOR else PLANCHER
            k0, k1 = (max(min(n, plancher), int(n * c / total)) for c in (pres, loin))
            niveaux = niveau(triangles(reduire(copie(o), k0)), bvh, cols)
            niveaux += niveau(triangles(lointain(o, k1, voxel_loin)), bvh, cols)
            bm.free()
            corps += entete + niveaux
        b = nom.encode()
        sortie += struct.pack('<B', len(b)) + b + struct.pack('<BB', genre, len(liste)) + bytes(corps)
        lo, hi = bornes_de(presents)
        print('MODELE', nom, 'pieces', len(liste), 'triangles', total,
              'dimensions', [round(hi[i] - lo[i], 2) for i in range(3)])
    with open(os.path.join(SORTIE, fichier), 'wb') as f:
        f.write(sortie)
    print(fichier, len(sortie), 'octets')


vehicules = [(i.split('-', 1)[1], i, f, g, p, l, None, 1.0) for i, f, g, p, l in MODELES]
constructions = [(n, i, f, CONSTRUCTION, p, l, g, e) for n, i, f, g, p, l, e in CONSTRUCTIONS]
if SEULS:
    vehicules = [m for m in vehicules if m[1] in SEULS]
    constructions = [m for m in constructions if m[1] in SEULS]
if vehicules or not SEULS:
    ecrire(vehicules, 'vehicules.p24v')
if constructions or not SEULS:
    ecrire(constructions, 'constructions.p24v')

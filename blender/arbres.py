# Arbres (B-04, E-01) -> modeles/arbres.p24a, lu par le client.
#
# Chaque modèle est ramené à une hauteur de 1, pied à l'origine (au centre du
# tronc), +Z haut ; le client le met à l'échelle de chaque arbre. Trois
# niveaux de détail, en triangles à faces plates et couleur par face (la
# texture d'origine est échantillonnée sur chaque face : le client n'a ni
# texture ni UV à gérer) :
#   0 : le modèle, réduit au besoin morceau par morceau (près de la caméra) ;
#   1 : enveloppe convexe de chaque morceau (boules de la houppe, tronc),
#       une centaine de triangles en tout (distance moyenne) ;
#   2 : la même, une quarantaine de triangles (loin).
# Réduire le modèle lui-même déchirerait ses houppes, faites de coques ouvertes.
#
# Format (petit-boutiste) : b'P24A', u32 version, u32 nombre de modèles ;
# par modèle : u8 essence, u8 longueur du nom, nom UTF-8, puis trois niveaux :
# u32 triangles, positions (9 f32 par triangle), couleurs (3 u8 sRGB par triangle).
#
# blender -b --factory-startup -P blender/arbres.py -- <racine> <sortie>
import bpy, bmesh, sys, os, struct, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

RACINE, SORTIE = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(SORTIE, exist_ok=True)

# Codes des modèles (beta1-client, modeles_arbres.rs) : les cinq essences du
# semis (ordre de `Essence`), puis arbre de forêt tropicale, palmier, arbre brûlé.
FEUILLU, CONIFERE, PEUPLIER, FRUITIER, BUISSON, TROPICAL, PALMIER, BRULE = range(8)

# (id du manifeste, fichier, essence, triangles au niveau 0).
MODELES = [
    ('google-chene', 'oak.glb', FEUILLU, 500),
    ('google-hetre', 'beech.glb', FEUILLU, 500),
    ('google-hetre-large', 'beech_wide.glb', FEUILLU, 600),
    ('google-frene', 'ash.glb', FEUILLU, 600),
    ('google-orme', 'elm.glb', FEUILLU, 600),
    ('google-sycomore', 'sycamore.glb', FEUILLU, 600),
    ('google-bouleau', 'birch.glb', FEUILLU, 450),
    ('google-peuplier', 'poplar.glb', PEUPLIER, 500),
    ('google-sapin', 'fir.glb', CONIFERE, 450),
    ('google-epicea', 'spruce.glb', CONIFERE, 600),
    ('google-pin', 'pine.glb', CONIFERE, 600),
    ('google-poirier', 'pear.glb', FRUITIER, 600),
    ('google-pommier', 'apple.glb', FRUITIER, 600),
    ('google-arbuste', 'shrub.glb', BUISSON, 400),
    # Outre-mer.
    ('google-hevea', 'rubber.glb', TROPICAL, 600),
    ('google-noyer-bresil', 'brazil_nut.glb', TROPICAL, 600),
    ('google-macassar', 'macassar.glb', TROPICAL, 600),
    ('google-balsa', 'balsa.glb', TROPICAL, 600),
    ('google-corymbia', 'bloodwood.glb', TROPICAL, 600),
    ('google-arbre-tropical', 'tropical.glb', TROPICAL, 600),
    ('google-cocotier', 'coconut_palm.glb', PALMIER, 600),
    ('google-palmier-royal', 'royal_palm.glb', PALMIER, 600),
    ('google-bananier', 'banana.glb', FRUITIER, 600),
    ('google-palmier-eventail', 'thatch_palm.glb', BUISSON, 600),
    # Arbres brûlés (feu, A-06) : branches nues, réduites plutôt qu'enveloppées
    # (l'enveloppe convexe d'un squelette de branches serait une boule pleine).
    ('google-mort', 'dead.glb', BRULE, 600),
    ('quaternius-mort-1', 'dead_1.glb', BRULE, 600),
    ('quaternius-mort-2', 'dead_2.glb', BRULE, 600),
    ('quaternius-mort-3', 'dead_3.glb', BRULE, 600),
]
# Triangles aux niveaux 1 et 2.
MOYEN, LOIN = 120, 40


def importer(f):
    """Modèle joint en un seul maillage triangulé, transformations appliquées."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RACINE, f))
    obs = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in obs:
        m = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = m
    for o in list(bpy.data.objects):
        if o.type != 'MESH':
            bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(obs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    return o


def couleurs_faces(o):
    """Couleur linéaire de chaque face : couleur de base du matériau × texture
    moyenne aux coins et au centre de la face."""
    me = o.data
    images = {}
    mats = []
    for s in o.material_slots:
        base, img = (1.0, 1.0, 1.0), None
        if s.material and s.material.node_tree:
            for n in s.material.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    base = tuple(n.inputs['Base Color'].default_value[:3])
                elif n.type == 'TEX_IMAGE' and n.image and img is None:
                    img = n.image
        if img is not None and img.name not in images:
            w, h = img.size
            px = np.empty(w * h * 4, dtype=np.float32)
            img.pixels.foreach_get(px)
            px = px.reshape(h, w, 4)
            # Blender rend les pixels d'une image 8 bits tels qu'encodés (sRGB),
            # quel que soit l'espace déclaré : linéarisés ici, avant la moyenne
            # (srgb() les réencode à l'écriture).
            if not img.is_float and img.colorspace_settings.name == 'sRGB':
                c = px[:, :, :3]
                px[:, :, :3] = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
            images[img.name] = (px, img.colorspace_settings.name)
        mats.append((base, img.name if img else None))
    uv = me.uv_layers.active.data if me.uv_layers.active else None
    sortie = []
    for p in me.polygons:
        base, nom = mats[p.material_index] if mats else ((0.3, 0.4, 0.2), None)
        c = np.array(base)
        if nom and uv is not None:
            px, _ = images[nom]
            h, w = px.shape[:2]
            us = [uv[i].uv for i in p.loop_indices]
            pts = us + [sum(us, Vector((0, 0))) / len(us)]
            acc = np.zeros(3)
            for q in pts:
                x = int((q.x % 1.0) * w) % w
                y = int((q.y % 1.0) * h) % h
                acc += px[y, x, :3]
            c = c * acc / len(pts)
        sortie.append(c)
    return sortie


def normaliser(o):
    """Pied à l'origine, au centre du tronc ; hauteur 1."""
    vs = [v.co.copy() for v in o.data.vertices]
    z0 = min(v.z for v in vs); z1 = max(v.z for v in vs)
    h = z1 - z0
    pied = [v for v in vs if v.z < z0 + 0.04 * h]
    cx = sum(v.x for v in pied) / len(pied); cy = sum(v.y for v in pied) / len(pied)
    for v in o.data.vertices:
        v.co = Vector(((v.co.x - cx) / h, (v.co.y - cy) / h, (v.co.z - z0) / h))
    o.data.update()


def copie(o, nom):
    c = o.copy(); c.data = o.data.copy(); c.name = nom
    bpy.context.scene.collection.objects.link(c)
    return c


def reduire(o, cible):
    n = len(o.data.polygons)
    if n > cible:
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True); bpy.context.view_layer.objects.active = o
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = cible / n
        bpy.ops.object.modifier_apply(modifier=d.name)
    return o


def morceaux(o):
    """Sommets de chaque morceau connexe du maillage (boule de houppe, tronc…)."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    # Sommets dupliqués par face (ombrage plat) : fusionnés, sinon chaque face serait un morceau.
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.verts.ensure_lookup_table(); bm.verts.index_update()
    vus = set(); sortie = []
    for v in bm.verts:
        if v.index in vus:
            continue
        pile = [v]; vus.add(v.index); groupe = []
        while pile:
            w = pile.pop(); groupe.append(w.co.copy())
            for e in w.link_edges:
                u = e.other_vert(w)
                if u.index not in vus:
                    vus.add(u.index); pile.append(u)
        sortie.append(groupe)
    bm.free()
    return sortie


def reduire_par_morceau(o, cible):
    """Niveau 0 : chaque morceau (tronc, houppes…) réduit à la même proportion,
    sans descendre sous 16 triangles : réduit d'un bloc, le modèle perdait ses
    troncs fins (cocotier, noyer du Brésil)."""
    n = len(o.data.polygons)
    if n <= cible:
        return o
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(o.data); bm.free()
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.separate(type='LOOSE')
    bpy.ops.object.mode_set(mode='OBJECT')
    parts = list(bpy.context.selected_objects)
    ratio = cible / n
    for p in parts:
        k = len(p.data.polygons)
        reduire(p, max(16, int(k * ratio)))
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    return bpy.context.view_layer.objects.active


def sans_petits_morceaux(o, seuil):
    """Copie sans les morceaux plus petits que `seuil` (fruits) : la couleur des
    enveloppes vient du feuillage, pas d'une pomme voisine."""
    c = copie(o, 'filtre')
    bm = bmesh.new(); bm.from_mesh(c.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    vus = set(); petits = []
    for f in bm.faces:
        if f.index in vus:
            continue
        pile = [f]; vus.add(f.index); groupe = []
        while pile:
            g = pile.pop(); groupe.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in vus:
                        vus.add(h.index); pile.append(h)
        pts = [v.co for g in groupe for v in g.verts]
        taille = max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3))
        if taille < seuil:
            petits += groupe
    bmesh.ops.delete(bm, geom=petits, context='FACES')
    bm.to_mesh(c.data); bm.free()
    return c


def enveloppes(o, budget, seuil):
    """Niveaux 1 et 2 : enveloppe convexe réduite de chaque morceau dont la plus
    grande dimension dépasse `seuil` (les fruits et les brindilles disparaissent) ;
    `budget` triangles répartis selon la surface des enveloppes."""
    coques = []
    for g in morceaux(o):
        lo = Vector([min(v[i] for v in g) for i in range(3)])
        hi = Vector([max(v[i] for v in g) for i in range(3)])
        if max(hi - lo) < seuil or len(g) < 4:
            continue
        bm = bmesh.new()
        for v in g:
            bm.verts.new(v)
        try:
            bmesh.ops.convex_hull(bm, input=bm.verts)
        except Exception:
            bm.free(); continue
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bmesh.ops.triangulate(bm, faces=bm.faces)
        if not bm.faces:
            bm.free(); continue
        aire = sum(f.calc_area() for f in bm.faces)
        me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free()
        c = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(c)
        coques.append((aire, c))
    total = sum(a for a, _ in coques) or 1.0
    tris = []
    for aire, c in coques:
        reduire(c, max(6, int(budget * aire / total)))
        tris += triangles(c)
    return tris


def triangles(o):
    """Triangles (3 sommets) d'un maillage triangulé, sens direct."""
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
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
    """Positions et couleurs d'un niveau : chaque face prend la couleur de la
    face d'origine la plus proche de son centre."""
    pos = bytearray(); col = bytearray()
    for t in tris:
        centre = (t[0] + t[1] + t[2]) / 3
        _, _, i, _ = bvh.find_nearest(centre)
        c = cols[i] if i is not None else (0.2, 0.3, 0.15)
        for v in t:
            pos += struct.pack('<3f', v.x, v.y, v.z)
        col += srgb(c)
    return struct.pack('<I', len(tris)) + bytes(pos) + bytes(col)


sortie = bytearray(b'P24A' + struct.pack('<2I', 1, len(MODELES)))
for ident, fichier, essence, fin in MODELES:
    o = importer(os.path.join(ident, fichier))
    normaliser(o)
    cols = couleurs_faces(o)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bvh = BVHTree.FromBMesh(bm)
    t0 = triangles(reduire_par_morceau(copie(o, 'fin'), fin))
    if essence == BRULE:
        t1 = triangles(reduire(copie(o, 'moyen'), 2 * MOYEN))
        t2 = triangles(reduire(copie(o, 'loin'), 2 * LOIN))
    else:
        t1 = enveloppes(o, MOYEN, 0.04)
        t2 = enveloppes(o, LOIN, 0.1)
    f = sans_petits_morceaux(o, 0.04)
    bmf = bmesh.new(); bmf.from_mesh(f.data)
    bvhf, colsf = BVHTree.FromBMesh(bmf), couleurs_faces(f)
    bmf.free()
    corps = niveau(t0, bvh, cols) + niveau(t1, bvhf, colsf) + niveau(t2, bvhf, colsf)
    nom = ident.split('-', 1)[1].encode()
    sortie += struct.pack('<BB', essence, len(nom)) + nom + corps
    bm.free()
    rmax = max(math.hypot(v.co.x, v.co.y) for v in o.data.vertices)
    print('arbre', ident, 'triangles', len(t0), len(t1), len(t2), 'rayon', round(rmax, 2))

with open(os.path.join(SORTIE, 'arbres.p24a'), 'wb') as f:
    f.write(sortie)
print('arbres.p24a', len(sortie), 'octets')

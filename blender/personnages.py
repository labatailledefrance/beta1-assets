# Personnages animés -> fichiers .vat (animation de sommets), repris de P-24
# à P-26.
# Modèles CC0 de Quaternius ; teintes refaites (peau grise et sang des
# zombies, treillis des soldats), bras tendus des zombies ajoutés à la pose.
# Personnages provisoires (PROVISOIRES, un par personnage provisoire de
# l'inventaire, inventaire.toml) : un corps de Quaternius aux teintes du rôle,
# sous un damier magenta qui le signale, avec les animations de sa famille puis
# celles de son rôle ; une animation qui manque y est jouée, en attendant, par
# l'animation de Quaternius la plus proche (ANIMATIONS). Une animation déjà
# cuite dans le fichier n'est pas recuite : sa ligne de la table est reprise.
# Repère de sortie : +X avant, +Z haut. Format (petit-boutien) :
#   "P24V", u32 nb sommets, u32 nb indices, u32 nb images, u32 nb animations,
#   animations (u32 première image, u32 nb images, f32 images/s),
#   couleurs f32x4 (linéaires) par sommet, indices u32,
#   images : f32x3 position + f32 normale (octaèdre, 2 x 12 bits) par sommet.
# Sources : <racine>/<id>/<nom>, rangées par `assets telecharger`.
# blender -b --factory-startup -P blender/personnages.py -- <racine> <sortie> [provisoire…]
# (des noms de provisoires : seulement eux, pour un essai).
import bpy, sys, math, mathutils, os, struct, random
RACINE, SORTIE = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(SORTIE, exist_ok=True)
# Modèle Quaternius -> dossier du manifeste.
ID = {'casual': 'quaternius-casual', 'worker': 'quaternius-worker', 'farmer': 'quaternius-farmer',
      'adv': 'quaternius-adventurer', 'swat': 'quaternius-swat', 'rifle': 'quaternius-assault-rifle'}
IPS = 15

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x ** 2.2 for x in c]

# Teintes par nom de matériau.
PEAU = {'Skin': '8b957a', 'Skin_Darker': '6f785f', 'Eye': 'd8d4a0', 'Eyebrows': '2a2620', 'Hair': '2e2821', 'Moustache': '2e2821'}
Z = {
    'casual': {**PEAU, 'LightBrown': '8d8a80', 'LightBlue': '3b4656', 'White': '9a9488', 'Red_Dark': '4a2a26'},
    'worker': {**PEAU, 'Skin': '8f9a8a', 'Worker_Yellow': '8a7636', 'Worker_Vest': '80502c', 'LightBrown': '6d6a58', 'Black': '23211f', 'Grey': '4b4a48', 'Brown2': '4d4333', 'Brown': '3f3629'},
    'farmer': {**PEAU, 'Skin': '97936f', 'Brown': '54432f', 'Brown2': '3d3226', 'LightBlue': '364660', 'Beige': '8f8062', 'Red': '6b2a24'},
    'adv': {**PEAU, 'Skin': '7f8a78', 'Green': '46523a', 'LightGreen': '5b6448', 'Black': '24221f', 'Grey': '4c4b48', 'Brown2': '57492f', 'Brown': '4a3d2a', 'Gold': '6b5a2c'},
}
# Damier des provisoires : côté d'une case (m), magenta (celui de provisoires.py).
DAMIER = 0.15
MAGENTA = 'be32aa'
SOLDAT = {'Swat': '5b6240', 'Swat_Black': '3b3f2a', 'Skin': 'b98a68', 'Visor': '14181a', 'Main': '1c1d1c', 'MainDark': '121312', 'MainLight': '2a2b29'}

def charger(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RACINE, ID[f], f + '.glb'))
    for o in [o for o in bpy.data.objects if o.name.startswith('Icosphere')]:
        bpy.data.objects.remove(o)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    return arm, [o for o in bpy.data.objects if o.type == 'MESH']

def action(nom):
    for a in bpy.data.actions:
        if a.name.split('|')[-1].split('_CharacterArmature')[0] == nom:
            return a
    raise KeyError(nom + ' ' + str([a.name for a in bpy.data.actions]))

def poser(arm, a):
    ad = arm.animation_data or arm.animation_data_create()
    for t in ad.nla_tracks: t.mute = True
    ad.action = a
    if hasattr(ad, 'action_suitable_slots') and len(ad.action_suitable_slots):
        ad.action_slot = ad.action_suitable_slots[0]

def tendre_bras(arm, t, ampl):
    """Bras tendus vers l'avant, buste penché : démarche de zombie."""
    bpy.context.view_layer.update()
    W = arm.matrix_world
    # Dans le monde de l'import : avant = -Y, haut = +Z.
    for nom, cote in (('UpperArm.L', 1), ('UpperArm.R', -1)):
        b = arm.pose.bones.get(nom)
        if b is None:
            continue
        d = (W.to_3x3() @ (b.tail - b.head)).normalized()
        cible = mathutils.Vector((cote * 0.22, -1, -0.12 + ampl * math.sin(t + cote))).normalized()
        q = d.rotation_difference(cible)
        m = W @ b.matrix
        p = m.to_translation()
        r = mathutils.Matrix.Translation(p) @ q.to_matrix().to_4x4() @ mathutils.Matrix.Translation(-p)
        b.matrix = W.inverted() @ r @ m
        bpy.context.view_layer.update()
        f = arm.pose.bones.get(nom.replace('Upper', 'Lower'))
        if f:
            d = (W.to_3x3() @ (f.tail - f.head)).normalized()
            cible = mathutils.Vector((-cote * 0.1, -1, 0.05)).normalized()
            q = d.rotation_difference(cible)
            m = W @ f.matrix
            p = m.to_translation()
            r = mathutils.Matrix.Translation(p) @ q.to_matrix().to_4x4() @ mathutils.Matrix.Translation(-p)
            f.matrix = W.inverted() @ r @ m
            bpy.context.view_layer.update()

def octa(n):
    s = abs(n.x) + abs(n.y) + abs(n.z) or 1
    x, y = n.x / s, n.y / s
    if n.z < 0:
        x, y = (1 - abs(y)) * (1 if x >= 0 else -1), (1 - abs(x)) * (1 if y >= 0 else -1)
    return float(int((x * .5 + .5) * 4095 + .5) * 4096 + int((y * .5 + .5) * 4095 + .5))

def cuire(f, sortie, teintes, anims, tris, zombie, arme=None, provisoire=False):
    random.seed(sortie)
    arm, obs = charger(f)
    for o in obs:
        for m in [m for m in o.modifiers if m.type != 'ARMATURE']:
            o.modifiers.remove(m)
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    # Fusion des sommets doublés par l'export, puis réduction.
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=max(ob.dimensions) / max(ob.matrix_world.to_scale()) * 1e-5); bpy.ops.object.mode_set(mode='OBJECT')
    n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    print('fusion', sortie, n)
    d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / n)
    while ob.modifiers[0] != d: bpy.ops.object.modifier_move_up(modifier='d')
    bpy.ops.object.modifier_apply(modifier='d')
    me = ob.data
    me.calc_loop_triangles()
    noms = [m.name.split('.')[0] for m in me.materials]
    # Sommets du jeu : (sommet, matériau).
    cle, sommets, idx = {}, [], []
    for t in me.loop_triangles:
        for v in t.vertices:
            k = (v, t.material_index)
            if k not in cle:
                cle[k] = len(sommets); sommets.append(k)
            idx.append(cle[k])
    sang = [mathutils.Vector((random.uniform(-.3, .3), random.uniform(-.4, .1), random.uniform(.5, 1.75))) for _ in range(9)] if zombie else []
    cols = []
    for v, mi in sommets:
        c = list(lin(teintes[noms[mi]]))
        p = ob.matrix_world @ me.vertices[v].co
        k = 0.82 + 0.36 * random.random()
        c = [x * k for x in c]
        if any((p - s).length < 0.1 for s in sang) and not noms[mi].startswith('Hair'):
            c = [0.13 * k, 0.012, 0.01]
        if provisoire and sum(math.floor(x / DAMIER) for x in p) % 2 == 0:
            c = [x + (m - x) * 0.6 for x, m in zip(c, lin(MAGENTA))]
        cols.append(c + [1.0])
    # Arme : maillage rigide suivant la main droite.
    av, ai, ac = [], [], []
    if arme:
        av0 = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(RACINE, ID[arme], arme + '.glb'))
        g = [o for o in set(bpy.data.objects) - av0 if o.type == 'MESH'][0]
        bpy.context.view_layer.objects.active = g
        d = g.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris * 0.3 / sum(len(p.vertices) - 2 for p in g.data.polygons))
        bpy.ops.object.select_all(action='DESELECT'); g.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
        g.data.calc_loop_triangles()
        gn = [m.name.split('.')[0] for m in g.data.materials]
        ech = 0.9 / 5.17
        ck = {}
        for t in g.data.loop_triangles:
            for v in t.vertices:
                k = (v, t.material_index)
                if k not in ck:
                    ck[k] = len(av)
                    # Canon +X, haut +Z ; origine à la poignée.
                    q = g.matrix_world @ g.data.vertices[v].co
                    av.append((q - mathutils.Vector((-0.1, 0, -0.1))) * ech)
                    ac.append(list(lin(SOLDAT[gn[t.material_index]])) + [1.0])
                ai.append(ck[k])
        g.hide_set(True)
        idx += [i + len(sommets) for i in ai]
        cols += ac
    images, table = [], []
    sc = bpy.context.scene
    cuites = {}
    for nom, nimg, tend in anims:
        if (nom, nimg, tend) in cuites:
            table.append(cuites[(nom, nimg, tend)])
            continue
        poser(arm, action(nom))
        f0, f1 = action(nom).frame_range
        table.append((len(images), nimg, nimg / ((f1 - f0) / sc.render.fps)))
        cuites[(nom, nimg, tend)] = table[-1]
        for k in range(nimg):
            x = f0 + (f1 - f0) * k / (nimg if tend is not None or nom not in ('Death',) else nimg - 1)
            sc.frame_set(int(x), subframe=x - int(x))
            if zombie and tend is not None:
                tendre_bras(arm, 2 * math.pi * k / nimg, tend)
            dg = bpy.context.evaluated_depsgraph_get()
            ev = ob.evaluated_get(dg)
            mm = ev.data
            W = ev.matrix_world
            N3 = W.to_3x3()
            img = []
            for v, _ in sommets:
                p = W @ mm.vertices[v].co
                nn = (N3 @ mm.vertices[v].normal).normalized()
                # avant -Y -> +X : (x, y) -> (-y, x)
                img += [-p.y, p.x, p.z, octa(mathutils.Vector((-nn.y, nn.x, nn.z)))]
            if arme:
                pa = arm.evaluated_get(dg)
                def os_(n):
                    b = pa.pose.bones[n]; return pa.matrix_world @ b.head, pa.matrix_world @ b.tail
                h, t2 = os_('Wrist.R') if 'Wrist.R' in pa.pose.bones else os_('LowerArm.R')
                h2, _ = os_('Wrist.L') if 'Wrist.L' in pa.pose.bones else os_('LowerArm.L')
                main = (h + t2) / 2
                viser = 'Gun' in nom or 'Shoot' in nom
                dirx = mathutils.Vector((0, -1, -0.03)) if viser else mathutils.Vector((0.75, -0.55, -0.35))
                dirx.normalize()
                up = mathutils.Vector((0, 0, 1)); cot = up.cross(dirx).normalized(); up = dirx.cross(cot)
                Mx = mathutils.Matrix((dirx, cot, up)).transposed()
                for q in av:
                    p = main + Mx @ q
                    nn = (Mx @ mathutils.Vector((0, 1 if q.y > 0 else -1, .4))).normalized()
                    img += [-p.y, p.x, p.z, octa(mathutils.Vector((-nn.y, nn.x, nn.z)))]
            images.append(img)
    nv = len(sommets) + len(av)
    with open(os.path.join(SORTIE, sortie + '.vat'), 'wb') as o:
        o.write(b'P24V' + struct.pack('<4I', nv, len(idx), len(images), len(table)))
        for t in table: o.write(struct.pack('<IIf', *t))
        for c in cols: o.write(struct.pack('<4f', *c))
        o.write(struct.pack('<%dI' % len(idx), *idx))
        for im in images: o.write(struct.pack('<%df' % len(im), *im))
    xs = [images[0][i::4] for i in range(3)]
    print('VAT', sortie, 'sommets', nv, 'triangles', len(idx) // 3, 'images', len(images), table, [(round(min(a), 2), round(max(a), 2)) for a in xs])

ZA = [('Idle', 10, 0.15), ('Walk', 20, 0.12), ('Run', 16, 0.25), ('Punch_Right', 12, None), ('Death', 14, None)]
SA = [('Idle_Gun', 10, None), ('Run', 16, None), ('Idle_Gun_Shoot', 12, None), ('Death', 14, None)]
if not sys.argv[sys.argv.index('--') + 1:][2:]:
    for f, t in Z.items():
        cuire(f, 'zombie_' + f, t, ZA, 1100, True)
        cuire(f, 'zombie_' + f + '_loin', t, ZA, 320, True)
    cuire('swat', 'soldat', SOLDAT, SA, 2200, False, 'rifle')

# Animations qui manquent : (id de l'inventaire, animation de Quaternius jouée en
# attendant, images).
ANIMATIONS = [
    ('marche', 'Walk', 20),
    ('tir-accroupi', 'Gun_Shoot', 10),
    ('tir-couche', 'Idle_Gun_Pointing', 10),
    ('rechargement', 'Interact', 10),
    ('lancer-grenade', 'Sword_Slash', 10),
    ('tir-epaule', 'Idle_Gun_Pointing', 10),
    ('mitrailleuse-trepied', 'Gun_Shoot', 10),
    ('zombie-agrippement', 'Punch_Left', 10),
    ('zombie-escalade', 'Interact', 10),
    ('zombie-combustion', 'HitRecieve', 10),
    ('travail-pelle', 'Sword_Slash', 10),
    ('travail-marteau', 'Punch_Right', 10),
    ('porter-charge', 'Walk', 20),
    ('brancard', 'Walk', 20),
    ('porter-corps', 'Walk', 20),
    ('lance-incendie', 'Idle_Gun_Pointing', 10),
    ('lance-flammes', 'Idle_Gun_Shoot', 10),
    ('parachute', 'Idle_Neutral', 10),
]

# Familles : animations en tête de table. Humains : 0 attente, 1 course, 2 tir (soldat)
# ou geste (civil), 3 mort (comme soldat.vat), 4 marche, puis celles du rôle ; zombies :
# celles des zombies (attente, marche, course, coup, mort), puis celles du rôle.
SM = SA + [('Walk', 20, None)]
CA = [('Idle', 10, None), ('Run', 16, None), ('Interact', 10, None), ('Death', 14, None), ('Walk', 20, None)]
FAMILLES = {'soldat': SM, 'civil': CA, 'zombie': ZA}
PEAU_H = {'Skin': 'c8987a', 'Skin_Darker': 'a97b5f', 'Eye': 'ece8e0', 'Eyebrows': '2a2620', 'Hair': '3a2e24',
          'Moustache': '3a2e24'}


def humain(f, **t):
    """Teintes d'un humain sur le corps `f` : celles du zombie, peau et vêtements refaits."""
    return {**Z[f], **PEAU_H, **t}


# Personnages provisoires : (sortie, corps, teintes, famille, animations du rôle, arme).
# Les humains, que le catalogue nomme (champ `modele` des types d'unités), ont des
# tirets ; les zombies gardent le nom de leurs variantes (zombie_<variante>).
PROVISOIRES = [
    ('soldat-legion', 'swat', {**SOLDAT, 'Swat': '6a6b45', 'Swat_Black': 'd8d8d0'}, 'soldat',
     ['tir-accroupi', 'tir-couche', 'rechargement', 'lancer-grenade', 'mitrailleuse-trepied',
      'travail-pelle', 'porter-charge'], 'rifle'),
    ('soldat-forces-speciales', 'swat', {**SOLDAT, 'Swat': '3a3d36', 'Swat_Black': '1e1f1c'}, 'soldat',
     ['tir-accroupi', 'tir-couche', 'rechargement', 'lancer-grenade', 'parachute'], 'rifle'),
    ('soldat-radio', 'swat', {**SOLDAT, 'Swat_Black': '2e4a6a'}, 'soldat', ['tir-accroupi', 'tir-couche'],
     'rifle'),
    ('soldat-camouflage', 'swat', {**SOLDAT, 'Swat': '6e7a4a', 'Swat_Black': '4f5a32'}, 'soldat',
     ['tir-accroupi', 'tir-couche', 'rechargement'], 'rifle'),
    ('soldat-antichar', 'swat', {**SOLDAT, 'Swat_Black': '7a5a30'}, 'soldat', ['tir-epaule', 'tir-accroupi'],
     'rifle'),
    ('soldat-incendiaire', 'swat', {**SOLDAT, 'Swat': '8a6a3a', 'Swat_Black': '5a2a20'}, 'soldat',
     ['lance-flammes'], 'rifle'),
    ('soldat-telepilote', 'swat', {**SOLDAT, 'Swat_Black': '505a6a'}, 'soldat', ['tir-accroupi'], 'rifle'),
    ('zombie_femme_1', 'casual', {**Z['casual'], 'LightBlue': '5a3a56', 'White': '8a7a8a', 'Hair': '4a3a2a'}, 'zombie',
     ['zombie-agrippement', 'zombie-escalade'], None),
    ('zombie_femme_2', 'farmer', {**Z['farmer'], 'Beige': '7a6a7a', 'LightBlue': '6a4a60', 'Hair': '5a4a30'},
     'zombie', ['zombie-agrippement', 'zombie-escalade'], None),
    ('zombie_en_feu', 'adv', {k: '2a2420' for k in Z['adv']} | {'Gold': 'e06020', 'LightGreen': 'c04a18'}, 'zombie',
     ['zombie-combustion', 'zombie-agrippement'], None),
    ('colon-homme', 'casual', humain('casual', LightBrown='8a7a60', LightBlue='3e5a80', White='d0ccc0',
                                     Red_Dark='7a3030'), 'civil', ['porter-charge', 'travail-pelle'], None),
    ('colon-femme', 'farmer', humain('farmer', Brown='6a4a30', Brown2='4a3a2a', LightBlue='8090b0', Beige='c0a888',
                                     Red='a04040'), 'civil', ['porter-charge'], None),
    ('ouvrier', 'worker', humain('worker', Worker_Vest='e07020', Worker_Yellow='d8b030', LightBrown='6a5a40'),
     'civil', ['travail-pelle', 'travail-marteau', 'porter-charge'], None),
    ('gendarme', 'swat', {**SOLDAT, 'Swat': '22305a', 'Swat_Black': '15192a'}, 'soldat', ['rechargement'],
     'rifle'),
    ('policier', 'swat', {**SOLDAT, 'Swat': '2c3e6e', 'Swat_Black': '1a1f33'}, 'soldat', [], 'rifle'),
    ('pompier', 'worker', humain('worker', Worker_Yellow='c8a020', Worker_Vest='30343a', LightBrown='2a2e34',
                                 Brown='303030', Brown2='303030'), 'civil',
     ['lance-incendie', 'porter-charge', 'brancard'], None),
    ('sanitaire', 'worker', humain('worker', Worker_Yellow='e0e0e0', Worker_Vest='e8e8e8', LightBrown='d8d8d8',
                                   Brown='d0d0d0', Brown2='d0d0d0', Grey='9a9a9a'), 'civil',
     ['porter-corps', 'brancard', 'travail-pelle'], None),
    ('personnel-sante', 'casual', humain('casual', LightBrown='e8e8e8', LightBlue='6aa0a8', White='f0f0f0',
                                         Red_Dark='6aa0a8'), 'civil', ['brancard'], None),
    ('milicien', 'farmer', humain('farmer', Brown='5a4a30', Brown2='3a3022', LightBlue='4a5a3a', Beige='8a7a5a',
                                  Red='b03030'), 'soldat', ['tir-accroupi'], 'rifle'),
    ('blesse', 'casual', humain('casual', White='f0f0f0', LightBrown='8a7a60', LightBlue='3e5a80', Red_Dark='8a2020'),
     'civil', [], None),
]

PAR_ID = {a: (nom, n) for a, nom, n in ANIMATIONS}
SEULS = sys.argv[sys.argv.index('--') + 1:][2:]
for sortie, f, teintes, famille, role, arme in PROVISOIRES:
    if SEULS and sortie not in SEULS:
        continue
    anims = list(FAMILLES[famille]) + [(PAR_ID[a][0], PAR_ID[a][1], None) for a in role]
    zombie = famille == 'zombie'
    cuire(f, sortie, teintes, anims, 1100, zombie, arme, provisoire=True)
    if zombie:
        cuire(f, sortie + '_loin', teintes, anims, 320, True, provisoire=True)

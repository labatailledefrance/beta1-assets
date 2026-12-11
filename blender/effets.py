# Effets (A-06, E-01) -> modeles/effets.p24t, lu par le client : planches animées
# (flipbooks) de flammes, de fumée et d'explosion, rendues depuis trois simulations
# Mantaflow.
#
# Le projet rend lui-même ses effets (pas d'IA, pas d'asset tiers) : une
# simulation de feu, une de fumée et une d'explosion, cuites puis rendues par
# Cycles en vue de côté orthographique. Les planches de flammes et de fumée
# bouclent : les images de la fin se fondent dans celles du début. Celle de
# l'explosion se joue une fois : boule de feu, puis fumée qui monte.
#
#   couches 0 à N-1         : flamme seule, émission sur fond noir ; RGB = couleur,
#                             A = intensité (le client l'ajoute à l'image) ;
#   couches N à 2N-1        : fumée seule, éclairée ; RGB = couleur, A = opacité ;
#   couches 2N à 2N+M-1     : flammes de l'explosion (comme la flamme) ;
#   couches 2N+M à 2N+2M-1  : fumée de l'explosion (comme la fumée).
#
# Format (petit-boutiste) : b'P24T', u32 côté, u32 nombre de couches, puis pour
# chaque couche ses mipmaps RGBA 8 bits (sRGB), du côté à 1 px.
#
# blender -b --factory-startup -P blender/effets.py -- <racine> <sortie>
import bpy, sys, os, struct, shutil, tempfile
import numpy as np

RACINE, SORTIE = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(SORTIE, exist_ok=True)

COTE = 256          # px par image
N = 48              # images par planche
FONDU = 24          # images de fondu pour boucler (la moitié de la boucle)
# Premières images rendues : celles d'un régime établi (la flamme prend vite,
# le panache de fumée met plus longtemps à remplir le cadre).
DEBUT_FLAMME = 50
DEBUT_FUMEE = 150
FIN = DEBUT_FUMEE + N + FONDU
RESOLUTION = 80     # cases du domaine sur son plus grand côté
ECHANTILLONS = 48
M = 32              # images de la planche d'explosion (jouée une fois)
PAS = 3             # images de la simulation entre deux images de l'explosion
FIN_EXPLOSION = 2 + M * PAS


def scene_vide():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, FIN
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = ECHANTILLONS
    sc.cycles.use_denoising = True
    sc.cycles.seed = 7
    sc.render.resolution_x = sc.render.resolution_y = COTE
    # EXR flottant : relu en linéaire, sans aller-retour sRGB.
    sc.render.image_settings.file_format = 'OPEN_EXR'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '32'
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('monde')
    sc.world = w
    return sc


def domaine(cache, hauteur_centre, echelle):
    bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, hauteur_centre))
    dom = bpy.context.object
    dom.scale = echelle
    m = dom.modifiers.new('fluide', 'FLUID')
    m.fluid_type = 'DOMAIN'
    d = m.domain_settings
    d.domain_type = 'GAS'
    d.resolution_max = RESOLUTION
    d.use_noise = True
    d.noise_scale = 2
    d.cache_directory = cache
    d.cache_type = 'ALL'
    d.cache_frame_start, d.cache_frame_end = 1, FIN
    # Sommet ouvert : la fumée sort par le haut au lieu de s'y accumuler.
    d.use_collision_border_top = False
    return dom, d


def source(rayon, genre, **reglages):
    bpy.ops.mesh.primitive_cylinder_add(radius=rayon, depth=0.1, location=(0, 0, 0.12))
    s = bpy.context.object
    f = s.modifiers.new('fluide', 'FLUID')
    f.fluid_type = 'FLOW'
    fs = f.flow_settings
    fs.flow_type = genre
    fs.flow_behavior = 'INFLOW'
    fs.surface_distance = 0.4
    for k, v in reglages.items():
        setattr(fs, k, v)
    s.hide_render = True
    return s


def cuire(dom):
    bpy.context.view_layer.objects.active = dom
    bpy.ops.fluid.bake_all()


def camera(centre_z, champ):
    bpy.ops.object.camera_add(location=(0, -12, centre_z), rotation=(1.5707963, 0, 0))
    cam = bpy.context.object
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = champ
    bpy.context.scene.camera = cam


def rendre(dossier, debut, n=N + FONDU, pas=1):
    sc = bpy.context.scene
    images = []
    for k in range(debut, debut + n * pas, pas):
        sc.frame_set(k)
        sc.render.filepath = os.path.join(dossier, f'{k:04d}.exr')
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(sc.render.filepath)
        px = np.array(img.pixels[:], dtype=np.float32).reshape(COTE, COTE, 4)[::-1]
        bpy.data.images.remove(img)
        images.append(px)
    return images


def boucler(images):
    """N images qui bouclent : les FONDU premières se fondent dans les FONDU suivant la N-ième."""
    sortie = []
    for i in range(N):
        if i < FONDU:
            w = (i + 1) / (FONDU + 1)
            sortie.append(images[i] * w + images[i + N] * (1 - w))
        else:
            sortie.append(images[i])
    return sortie


def flamme(travail):
    scene_vide()
    dom, d = domaine(os.path.join(travail, 'cache-flamme'), 1.6, (1.0, 1.0, 1.6))
    d.vorticity = 0.3
    d.burning_rate = 0.6
    d.flame_smoke = 0.0
    d.flame_vorticity = 0.6
    d.alpha = 0.0
    d.beta = 1.5
    source(0.45, 'FIRE', fuel_amount=1.2)
    cuire(dom)
    dom.data.materials.append(materiau_flamme('flamme'))
    bpy.context.scene.world.color = (0, 0, 0)
    bpy.context.scene.render.film_transparent = False
    camera(1.6, 3.2)
    images = boucler(rendre(os.path.join(travail, 'flamme'), DEBUT_FLAMME))
    # Le cache de la simulation n'est plus utile : place pour celui de la fumée.
    shutil.rmtree(os.path.join(travail, 'cache-flamme'), ignore_errors=True)
    shutil.rmtree(os.path.join(travail, 'flamme'), ignore_errors=True)
    return intensite(images)


def materiau_flamme(nom):
    """Émission seule, lue dans l'attribut « flame » : rampe du rouge sombre au jaune pâle."""
    mat = bpy.data.materials.new(nom)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    sortie = nt.nodes.new('ShaderNodeOutputMaterial')
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Density'].default_value = 0.0
    attr = nt.nodes.new('ShaderNodeAttribute')
    attr.attribute_name = 'flame'
    rampe = nt.nodes.new('ShaderNodeValToRGB')
    e = rampe.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.0, 0.0, 0.0, 1)
    e[1].position, e[1].color = 1.0, (1.0, 0.82, 0.42, 1)
    e.new(0.12).color = (0.35, 0.03, 0.0, 1)
    e.new(0.35).color = (0.95, 0.22, 0.02, 1)
    e.new(0.65).color = (1.0, 0.5, 0.08, 1)
    nt.links.new(attr.outputs['Fac'], rampe.inputs['Fac'])
    nt.links.new(rampe.outputs['Color'], vol.inputs['Emission Color'])
    fois = nt.nodes.new('ShaderNodeMath')
    fois.operation = 'MULTIPLY'
    fois.inputs[1].default_value = 16.0
    nt.links.new(attr.outputs['Fac'], fois.inputs[0])
    nt.links.new(fois.outputs[0], vol.inputs['Emission Strength'])
    nt.links.new(vol.outputs[0], sortie.inputs['Volume'])
    return mat


def intensite(images):
    """Intensité dans l'alpha, couleur ramenée à pleine intensité (le client multiplie)."""
    sortie_ = []
    for px in images:
        rgb = np.clip(px[..., :3], 0.0, 1.0)
        a = np.clip(rgb.max(axis=2), 0.0, 1.0)
        couleur = rgb / np.maximum(a[..., None], 1e-4)
        sortie_.append(np.dstack([couleur, a]))
    return sortie_


def fumee(travail):
    scene_vide()
    dom, d = domaine(os.path.join(travail, 'cache-fumee'), 1.6, (1.0, 1.0, 1.6))
    d.vorticity = 0.35
    d.alpha = 0.6
    d.beta = 0.9
    source(0.45, 'SMOKE', density=1.0, temperature=1.2)
    cuire(dom)
    dom.data.materials.append(materiau_fumee('fumee'))
    eclairer()
    camera(1.6, 3.2)
    images = boucler(rendre(os.path.join(travail, 'fumee'), DEBUT_FUMEE))
    shutil.rmtree(os.path.join(travail, 'cache-fumee'), ignore_errors=True)
    shutil.rmtree(os.path.join(travail, 'fumee'), ignore_errors=True)
    return images


def eclairer():
    """Soleil et ciel de la fumée, fond transparent."""
    bpy.ops.object.light_add(type='SUN', rotation=(0.8, 0.3, 0.9))
    bpy.context.object.data.energy = 4.0
    bpy.context.scene.world.color = (0.35, 0.36, 0.38)
    bpy.context.scene.render.film_transparent = True


def materiau_fumee(nom):
    mat = bpy.data.materials.new(nom)
    mat.use_nodes = True
    nt = mat.node_tree
    vol = next(n for n in nt.nodes if n.type == 'PRINCIPLED_VOLUME') if any(
        n.type == 'PRINCIPLED_VOLUME' for n in nt.nodes) else nt.nodes.new('ShaderNodeVolumePrincipled')
    sortie = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None) or nt.nodes.new('ShaderNodeOutputMaterial')
    for n in list(nt.nodes):
        if n not in (vol, sortie):
            nt.nodes.remove(n)
    vol.inputs['Density'].default_value = 6.0
    vol.inputs['Color'].default_value = (0.7, 0.68, 0.65, 1)
    vol.inputs['Anisotropy'].default_value = 0.3
    nt.links.new(vol.outputs[0], sortie.inputs['Volume'])
    return mat


def explosion(travail):
    """Boule de feu brève, puis fumée qui monte : (flammes, fumée), M images chacune."""
    sc = scene_vide()
    sc.frame_end = FIN_EXPLOSION
    dom, d = domaine(os.path.join(travail, 'cache-explosion'), 3.0, (2.4, 2.4, 3.0))
    d.cache_frame_end = FIN_EXPLOSION
    d.vorticity = 0.25
    d.burning_rate = 0.9
    d.flame_smoke = 2.0
    d.flame_vorticity = 0.8
    d.flame_ignition = 1.1
    d.flame_max_temp = 2.5
    d.alpha = 0.2
    d.beta = 1.6
    # Souffle : une sphère de combustible chaud, projetée vers l'extérieur, quelques images.
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.55, subdivisions=3, location=(0, 0, 0.6))
    s = bpy.context.object
    f = s.modifiers.new('fluide', 'FLUID')
    f.fluid_type = 'FLOW'
    fs = f.flow_settings
    fs.flow_type = 'BOTH'
    fs.flow_behavior = 'INFLOW'
    fs.flow_source = 'MESH'
    fs.surface_distance = 0.3
    fs.fuel_amount = 4.0
    fs.temperature = 4.0
    fs.density = 1.5
    fs.use_initial_velocity = True
    fs.velocity_normal = 14.0
    fs.use_inflow = True
    fs.keyframe_insert('use_inflow', frame=1)
    fs.keyframe_insert('use_inflow', frame=4)
    fs.use_inflow = False
    fs.keyframe_insert('use_inflow', frame=5)
    s.hide_render = True
    cuire(dom)
    # Flammes : émission seule sur fond noir.
    dom.data.materials.append(materiau_flamme('explosion-flamme'))
    sc.world.color = (0, 0, 0)
    sc.render.film_transparent = False
    camera(3.0, 6.0)
    feu = intensite(rendre(os.path.join(travail, 'explosion-flamme'), 2, M, PAS))
    # Fumée : éclairée, fond transparent.
    dom.data.materials.clear()
    dom.data.materials.append(materiau_fumee('explosion-fumee'))
    eclairer()
    fum = rendre(os.path.join(travail, 'explosion-fumee'), 2, M, PAS)
    shutil.rmtree(os.path.join(travail, 'cache-explosion'), ignore_errors=True)
    return feu + fum


def srgb(lin):
    a = np.clip(lin, 0.0, 1.0)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)


def mipmaps(px):
    """Niveaux RGBA 8 bits sRGB, du côté à 1 px ; moyenne linéaire, alpha prémultiplié."""
    niveaux = []
    a0 = np.clip(px[..., 3:4].astype(np.float64), 0, 1)
    pre = np.dstack([np.clip(px[..., :3], 0, 1) * a0, a0])
    while True:
        a = pre[..., 3:4]
        rgb = np.where(a > 1e-6, pre[..., :3] / np.maximum(a, 1e-6), 0.0)
        o = np.dstack([srgb(rgb), a])
        niveaux.append(np.round(o * 255).astype(np.uint8).tobytes())
        if pre.shape[0] == 1:
            return niveaux
        h = pre.shape[0] // 2
        pre = pre.reshape(h, 2, h, 2, 4).mean(axis=(1, 3))


def ecrire(couches, chemin):
    with open(chemin, 'wb') as f:
        f.write(b'P24T' + struct.pack('<II', COTE, len(couches)))
        for px in couches:
            # Les images de Blender sont en linéaire ; le fichier, en sRGB.
            for niveau in mipmaps(px):
                f.write(niveau)


travail = tempfile.mkdtemp(prefix='effets-')
try:
    couches = flamme(travail) + fumee(travail) + explosion(travail)
    ecrire(couches, os.path.join(SORTIE, 'effets.p24t'))
    print(f'effets : {len(couches)} couches de {COTE} px')
finally:
    shutil.rmtree(travail, ignore_errors=True)

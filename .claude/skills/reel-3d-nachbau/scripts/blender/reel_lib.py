"""reel_lib.py – Bausteine für den 3D-Reel im Stil des Vorbilds (Blender 4.2+ / 5.x, headless).

Benutzung in einer Szene:
    import sys; sys.path.insert(0, '<pfad>/scripts/blender'); from reel_lib import *
    reset(); setup_render(frames=(1, 150))
    room = build_room(); sofa = add_sofa((0, 1.2, 0)); man = make_character('casual')
    pose(man, 'sit', frame=1); cam = add_camera((2.6, -2.4, 1.6), (0, 1.0, 0.8), lens=32)
    render_to('/abs/out/s03_')
Start:  blender -b -P scenes/s03_wohnzimmer.py      (oder: python3 -c 'import bpy' mit pip-bpy)

Gestaltungsregeln (aus dem Vorbild gemessen):
  * Figuren: Spielzeug-/Roblox-artig, weich gerundete Grundkörper, KEIN Gesicht (keine Augen, Nase, Mund).
  * Licht weich und warm, leichter Dunst, tiefe Schärfentiefe bei Nahaufnahmen, Bloom auf Lichtern.
  * Farben gedeckt: Wände beige, Holzboden warm, Möbel navy, Akzente gold / rot.
"""
import bpy, math, os, random
from mathutils import Vector

# ---------------------------------------------------------------- Farben (sRGB-Hex aus dem Vorbild)
PAL = {
    'skin': '#A86F4C', 'shirt': '#34445E', 'shirt_dark': '#3B4E6C', 'trousers': '#1D2335',
    'cap': '#14161D', 'shoe': '#15161B', 'thobe': '#ECEAE4', 'kufi': '#F4F2EC',
    'wall': '#CDBB9C', 'wall2': '#BFAE90', 'skirting': '#E9E4DA', 'ceiling': '#E6DFD2',
    'floor_a': '#A8784F', 'floor_b': '#8E623F', 'sofa': '#2E3446', 'table': '#5A2E22',
    'mat': '#22305A', 'mat_border': '#C9A54E', 'clock_rim': '#2B2B33', 'clock_face': '#EDEBE6',
    'gold3d': '#C9962F', 'gold_glow': '#FFC24D', 'dark3d': '#2E1A1C', 'terracotta': '#C77452',
    'navy_ink': '#1F2A44', 'red_ink': '#C21F35', 'plaque': '#1E2540', 'plaque_red': '#7E1C28',
}

def hexrgb(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)

# ---------------------------------------------------------------- Szene / Render
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def setup_render(frames=(1, 120), fps=30, res=(1080, 1920), engine='EEVEE', samples=64, preview=False):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = frames
    sc.render.fps = fps
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 50 if preview else 100
    if engine == 'EEVEE':
        for e in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
            try: sc.render.engine = e; break
            except TypeError: pass
        ee = sc.eevee
        for k, v in (('taa_render_samples', samples), ('use_shadows', True), ('use_raytracing', True),
                     ('use_gtao', True), ('use_bloom', True), ('use_soft_shadows', True)):
            if hasattr(ee, k): setattr(ee, k, v)
    else:
        sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.device = 'CPU'
        sc.cycles.use_denoising = True
    sc.render.use_motion_blur = True
    if hasattr(sc.render, 'motion_blur_shutter'): sc.render.motion_blur_shutter = 0.5
    vs = sc.view_settings
    # 'Standard' hält die Farben satt wie im Vorbild (AgX/Filmic wäscht Hemdblau und Gold aus)
    try: vs.view_transform = 'Standard'
    except TypeError: pass
    try: vs.look = 'None'
    except TypeError: pass
    vs.exposure = -0.15; vs.gamma = 1.0
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    world(sc)
    add_bloom(sc)
    return sc

def world(sc, color='#D8CFC0', strength=0.45):
    w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = hexrgb(color); bg.inputs[1].default_value = strength

def add_bloom(sc, threshold=0.9, size=7, mix=-0.75):
    """Leuchten um helle Stellen (Fenster, Goldschrift). Blender 4.2+ hat kein EEVEE-Bloom mehr -> Compositor."""
    try:
        if hasattr(sc, 'compositing_node_group'):           # Blender 5.x
            ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
            nodes, links = ng.nodes, ng.links
            rl = nodes.new('CompositorNodeRLayers')
            out = nodes.new('NodeGroupOutput'); ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        else:                                               # Blender 4.x
            sc.use_nodes = True; nodes, links = sc.node_tree.nodes, sc.node_tree.links; nodes.clear()
            rl = nodes.new('CompositorNodeRLayers'); out = nodes.new('CompositorNodeComposite')
        gl = nodes.new('CompositorNodeGlare')
        for k, v in (('glare_type', 'FOG_GLOW'), ('threshold', threshold), ('size', size), ('mix', mix)):
            if hasattr(gl, k):
                try: setattr(gl, k, v)
                except Exception: pass
        for name, v in (('Type', 'Fog Glow'), ('Threshold', threshold), ('Strength', 0.45), ('Size', 0.6)):
            if name in gl.inputs:
                try: gl.inputs[name].default_value = v
                except Exception: pass
        links.new(rl.outputs['Image'], gl.inputs['Image']); links.new(gl.outputs['Image'], out.inputs[0])
    except Exception as e:
        print('Bloom übersprungen:', e)

def render_to(prefix, animation=True):
    sc = bpy.context.scene; sc.render.filepath = prefix
    bpy.ops.render.render(animation=animation, write_still=not animation)

# ---------------------------------------------------------------- Materialien
def mat(name, color, rough=0.75, metal=0.0, emit=None, emit_strength=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = hexrgb(color)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if emit:
        k = 'Emission Color' if 'Emission Color' in p.inputs else 'Emission'
        p.inputs[k].default_value = hexrgb(emit); p.inputs['Emission Strength'].default_value = emit_strength
    if alpha < 1: p.inputs['Alpha'].default_value = alpha
    return m

def image_mat(name, path, emit=0.0):
    """Bild (PNG/JPG) oder Video (MP4) als Textur, z. B. Handy-UI, Gemälde, TV, Fensterausblick."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes.get('Principled BSDF')
    tex = nt.nodes.new('ShaderNodeTexImage'); img = bpy.data.images.load(path); tex.image = img
    if path.lower().endswith(('.mp4', '.mov')):
        img.source = 'MOVIE'; tex.image_user.frame_duration = 100000; tex.image_user.use_auto_refresh = True
    nt.links.new(tex.outputs['Color'], p.inputs['Base Color'])
    if emit:
        k = 'Emission Color' if 'Emission Color' in p.inputs else 'Emission'
        nt.links.new(tex.outputs['Color'], p.inputs[k]); p.inputs['Emission Strength'].default_value = emit
    p.inputs['Roughness'].default_value = 0.4
    return m

def wood_floor_mat():
    m = bpy.data.materials.new('Holzboden'); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes.get('Principled BSDF'); n = nt.nodes
    tco = n.new('ShaderNodeTexCoord')
    brick = n.new('ShaderNodeTexBrick')            # Dielen = lange, schmale "Ziegel"
    brick.inputs['Color1'].default_value = hexrgb(PAL['floor_a'])
    brick.inputs['Color2'].default_value = hexrgb(PAL['floor_b'])
    brick.inputs['Mortar'].default_value = hexrgb('#5E4029')
    nt.links.new(tco.outputs['Object'], brick.inputs['Vector'])   # Maße in Metern
    brick.inputs['Scale'].default_value = 1.0
    brick.inputs['Mortar Size'].default_value = 0.004
    brick.inputs['Brick Width'].default_value = 1.1; brick.inputs['Row Height'].default_value = 0.15
    brick.offset = 0.5
    noise = n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 40; noise.inputs['Detail'].default_value = 2
    mix = n.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 0.18
    nt.links.new(brick.outputs['Color'], mix.inputs[1]); nt.links.new(noise.outputs['Color'], mix.inputs[2])
    nt.links.new(mix.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.45
    return m

# ---------------------------------------------------------------- Grundkörper
def _obj(o, name, m=None, parent=None):
    o.name = name
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    bpy.ops.object.shade_smooth() if bpy.context.view_layer.objects.active == o else None
    return o

def rbox(name, size, loc, m=None, bevel=0.04, segs=4, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new('Rundung', 'BEVEL'); b.width = bevel; b.segments = segs; b.limit_method = 'NONE'
    bpy.ops.object.shade_smooth()
    return _obj(o, name, m, parent)

def capsule(name, radius, length, loc, m=None, parent=None, axis='Z'):
    """Zylinder mit Halbkugel-Enden (Arme/Beine/Hände des Vorbilds)."""
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=length, vertices=24, location=loc)
    o = bpy.context.object
    b = o.modifiers.new('Rundung', 'BEVEL'); b.width = radius * 0.95; b.segments = 6; b.limit_method = 'NONE'
    bpy.ops.object.shade_smooth()
    if axis == 'X': o.rotation_euler = (0, math.pi / 2, 0)
    if axis == 'Y': o.rotation_euler = (math.pi / 2, 0, 0)
    return _obj(o, name, m, parent)

def sphere(name, r, loc, m=None, scale=(1, 1, 1), parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24)
    o = bpy.context.object; o.scale = scale; bpy.ops.object.shade_smooth()
    return _obj(o, name, m, parent)

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o)
    o.location = loc; o.empty_display_size = 0.08
    if parent: o.parent = parent
    return o

# ---------------------------------------------------------------- Figur (ohne Gesicht!)
def make_character(style='casual', name='Mann', loc=(0, 0, 0)):
    """style='casual' (Mütze, blaues Hemd, Navy-Hose) | 'thobe' (weißer Thobe + weiße Kufi).
    Gibt dict mit Gelenk-Empties zurück: root, hips, chest, head, sh_L/R, el_L/R, hip_L/R, kn_L/R.
    Maße in Metern, Gesamthöhe ~1,75 m. Proportionen wie Vorbild: großer runder Kopf, kastiger Rumpf."""
    th = style == 'thobe'
    M = {k: mat(f'{name}_{k}', PAL[c]) for k, c in (
        ('skin', 'skin'), ('top', 'thobe' if th else 'shirt'), ('legs', 'thobe' if th else 'trousers'),
        ('cap', 'kufi' if th else 'cap'), ('shoe', 'shoe'))}
    J = {}
    J['root'] = root = empty(f'{name}_root', loc)
    J['hips'] = hips = empty(f'{name}_hips', (0, 0, 0.92), root)
    J['chest'] = chest = empty(f'{name}_chest', (0, 0, 0.0), hips)
    # Rumpf
    rbox(f'{name}_torso', (0.42, 0.25, 0.60), (0, 0, 0.31), M['top'], 0.09, parent=chest)
    if th:  # Thobe fällt bis zu den Knöcheln
        rbox(f'{name}_thobe_rock', (0.44, 0.27, 0.80), (0, 0, -0.42), M['top'], 0.08, parent=hips)
    else:
        rbox(f'{name}_becken', (0.44, 0.25, 0.16), (0, 0, -0.02), M['legs'], 0.05, parent=hips)
    # Kopf + Hals
    J['head'] = head = empty(f'{name}_head', (0, 0, 0.62), chest)
    capsule(f'{name}_hals', 0.06, 0.08, (0, 0, -0.02), M['skin'], head)
    sphere(f'{name}_kopf', 0.158, (0, 0, 0.15), M['skin'], (1, 0.97, 1.05), head)
    cap = sphere(f'{name}_muetze', 0.165, (0, 0, 0.165), M['cap'], (1.0, 0.99, 0.98), head)
    # Mütze = obere Kopfhälfte: unteren Teil per Boolean wegschneiden
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.0)); cut = bpy.context.object
    cut.scale = (0.5, 0.5, 0.26); cut.parent = head; cut.location = (0, 0, 0.03); cut.hide_render = True; cut.hide_viewport = True
    bo = cap.modifiers.new('Schnitt', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'
    # Arme: Ärmel bis Ellbogen (hochgekrempelt), Unterarm + Hand = Hautkapsel
    for s, x in (('L', 1), ('R', -1)):
        sh = J[f'sh_{s}'] = empty(f'{name}_sh_{s}', (x * 0.255, 0, 0.49), chest)
        capsule(f'{name}_oberarm_{s}', 0.07, 0.34, (0, 0, -0.15), M['top'], sh)
        capsule(f'{name}_manschette_{s}', 0.075, 0.06, (0, 0, -0.30), M['top'], sh)
        el = J[f'el_{s}'] = empty(f'{name}_el_{s}', (0, 0, -0.32), sh)
        capsule(f'{name}_unterarm_{s}', 0.058, 0.36, (0, 0, -0.17), M['skin'], el)
        if th:  # lange Ärmel beim Thobe
            capsule(f'{name}_aermel_{s}', 0.07, 0.24, (0, 0, -0.10), M['top'], el)
        hp = J[f'hip_{s}'] = empty(f'{name}_hip_{s}', (x * 0.11, 0, -0.06), hips)
        if not th: capsule(f'{name}_oberschenkel_{s}', 0.095, 0.46, (0, 0, -0.22), M['legs'], hp)
        kn = J[f'kn_{s}'] = empty(f'{name}_kn_{s}', (0, 0, -0.44), hp)
        if not th: capsule(f'{name}_unterschenkel_{s}', 0.088, 0.44, (0, 0, -0.21), M['legs'], kn)
        else: capsule(f'{name}_bein_{s}', 0.07, 0.40, (0, 0, -0.20), M['skin'], kn)
        rbox(f'{name}_schuh_{s}', (0.12, 0.24, 0.08), (0, -0.05, -0.43), M['shoe'], 0.035, parent=kn)
    return J

# Posen: Winkel in Grad (X = vor/zurück, Y = seitlich).  Werte am Vorbild abgeschätzt.
POSES = {
    # Konvention: Figur schaut nach -Y. Negative X-Rotation = Glied nach VORNE. Y-Rotation = seitlich.
    'stand':  dict(sh_L=(0, -6, 0), sh_R=(0, 6, 0), el_L=(-8, 0, 0), el_R=(-8, 0, 0)),
    'sit':    dict(hip_L=(-90, 0, 0), hip_R=(-90, 0, 0), kn_L=(90, 0, 0), kn_R=(90, 0, 0),
                   sh_L=(-30, -6, 0), sh_R=(-34, 6, 0), el_L=(-65, 0, 0), el_R=(-70, 0, 0), _z=-0.45),
    'phone':  dict(hip_L=(-90, 0, 0), hip_R=(-90, 0, 0), kn_L=(90, 0, 0), kn_R=(90, 0, 0),   # sitzt, Handy vor der Brust
                   sh_L=(-25, 14, 0), sh_R=(-25, -14, 0), el_L=(-95, 0, 0), el_R=(-95, 0, 0), head=(18, 0, 0), _z=-0.45),
    'qiyam':  dict(sh_L=(-22, 20, 0), sh_R=(-22, -20, 0), el_L=(-100, 0, 0), el_R=(-100, 0, 0), head=(8, 0, 0)),  # Hände auf der Brust
    'ruku':   dict(chest=(88, 0, 0), sh_L=(-80, 0, 0), sh_R=(-80, 0, 0), head=(-5, 0, 0)),
    'sujood': dict(_hipsrot=(40, 0, 0), _z=-0.43, hip_L=(-40, 0, 0), hip_R=(-40, 0, 0), kn_L=(90, 0, 0), kn_R=(90, 0, 0),
                   chest=(72, 0, 0), sh_L=(-100, -6, 0), sh_R=(-100, 6, 0), el_L=(-20, 0, 0), el_R=(-20, 0, 0), head=(10, 0, 0)),
    'lie':    dict(_hipsrot=(-90, 0, 0), _z=-0.66, sh_L=(0, -4, 0), sh_R=(0, 4, 0)),   # auf dem Rücken (Bett/Sofa)
    'lie_side': dict(_hipsrot=(-90, 0, 90), _z=-0.66, hip_L=(-30, 0, 0), hip_R=(-25, 0, 0), kn_L=(40, 0, 0), kn_R=(45, 0, 0),
                     sh_L=(-60, 0, 0), sh_R=(-70, 0, 0), el_L=(-60, 0, 0), el_R=(-50, 0, 0)),  # schlafend, eingerollt
}

def pose(J, name, frame=None):
    p = POSES[name]
    for k, e in J.items():
        if k in ('root', 'hips'): continue
        e.rotation_euler = tuple(math.radians(a) for a in p.get(k, (0, 0, 0)))
        if frame is not None: e.keyframe_insert('rotation_euler', frame=frame)
    J['hips'].location.z = 0.92 + p.get('_z', 0)
    J['hips'].rotation_euler = tuple(math.radians(a) for a in p.get('_hipsrot', (0, 0, 0)))
    if frame is not None:
        J['hips'].keyframe_insert('location', frame=frame); J['hips'].keyframe_insert('rotation_euler', frame=frame)

def walk_cycle(J, f0, f1, speed=1.1, direction=(0, 1, 0), stride=24):
    """Gehen wie im Vorbild: ruhig, steif, Arme pendeln gegenläufig, leichtes Wippen."""
    d = Vector(direction).normalized(); start = J['root'].location.copy()
    for f in range(f0, f1 + 1, 2):
        ph = (f - f0) / stride * 2 * math.pi; s = math.sin(ph)
        J['root'].location = start + d * speed * (f - f0) / 30; J['root'].keyframe_insert('location', frame=f)
        for k, a in (('hip_L', 22 * s), ('hip_R', -22 * s), ('sh_L', -18 * s), ('sh_R', 18 * s)):
            J[k].rotation_euler = (math.radians(a), 0, 0); J[k].keyframe_insert('rotation_euler', frame=f)
        for k, a in (('kn_L', max(0, -30 * math.sin(ph + 1.2))), ('kn_R', max(0, 30 * math.sin(ph + 1.2)))):
            J[k].rotation_euler = (math.radians(-abs(a)), 0, 0); J[k].keyframe_insert('rotation_euler', frame=f)
        J['hips'].location.z = 0.92 + 0.015 * abs(math.cos(ph)); J['hips'].keyframe_insert('location', frame=f)

# ---------------------------------------------------------------- Räume und Requisiten
def build_room(w=6.0, d=6.0, h=2.9, wall=PAL['wall'], with_ceiling=True):
    """Kasten-Raum: Boden (Holzdielen), 4 Wände beige mit weißer Fußleiste, Decke."""
    floor = rbox('Boden', (w, d, 0.04), (0, 0, -0.02), wood_floor_mat(), 0.0, 1)
    wm = mat('Wand', wall, 0.9); sk = mat('Fussleiste', PAL['skirting'], 0.5)
    for n, sz, lc in (('Wand_hinten', (w, 0.1, h), (0, d / 2, h / 2)), ('Wand_links', (0.1, d, h), (-w / 2, 0, h / 2)),
                      ('Wand_rechts', (0.1, d, h), (w / 2, 0, h / 2)), ('Wand_vorne', (w, 0.1, h), (0, -d / 2, h / 2))):
        rbox(n, sz, lc, wm, 0.0, 1)
    rbox('Fussleiste_h', (w, 0.03, 0.09), (0, d / 2 - 0.06, 0.045), sk, 0.005, 2)
    rbox('Fussleiste_l', (0.03, d, 0.09), (-w / 2 + 0.06, 0, 0.045), sk, 0.005, 2)
    if with_ceiling: rbox('Decke', (w, d, 0.05), (0, 0, h + 0.025), mat('Decke', PAL['ceiling'], 0.9), 0, 1)
    # weiches Raumlicht: großes Flächenlicht + warmes Fensterlicht
    bpy.ops.object.light_add(type='AREA', location=(0, 0, h - 0.05)); L = bpy.context.object
    L.data.size = w * 0.7; L.data.energy = 420; L.data.color = (1.0, 0.93, 0.84)
    return floor

def add_window(loc, size=(2.2, 1.6), view_image=None, rain=True, rot_z=0.0):
    """Großes Fenster mit Ausblick (Bild/Video des Gartens mit Blütenbaum im Regen) + Licht von außen."""
    W, H = size
    # Loch in die Wand schneiden, an der das Fenster sitzt
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); hole = bpy.context.object
    hole.name = 'Fensterloch'; hole.rotation_euler.z = rot_z; hole.scale = (W, 0.6, H); hole.hide_render = True; hole.hide_viewport = True
    for o in bpy.data.objects:
        if o.name.startswith('Wand') and o.type == 'MESH':
            mn = [o.matrix_world @ Vector(c) for c in o.bound_box]
            if all(min(v[i] for v in mn) - 0.31 <= loc[i] <= max(v[i] for v in mn) + 0.31 for i in range(3)):
                bo = o.modifiers.new('Fenster', 'BOOLEAN'); bo.object = hole; bo.operation = 'DIFFERENCE'
    frame_m = mat('Fensterrahmen', '#3A3E46', 0.5)
    for n, sz, off in (('oben', (W + 0.1, 0.12, 0.06), (0, 0, H / 2)), ('unten', (W + 0.1, 0.12, 0.06), (0, 0, -H / 2)),
                       ('links', (0.06, 0.12, H), (-W / 2, 0, 0)), ('rechts', (0.06, 0.12, H), (W / 2, 0, 0))):
        o = rbox(f'Fenster_{n}', sz, Vector(loc) + Vector(off), frame_m, 0.01, 2)
    bpy.ops.mesh.primitive_plane_add(size=1, location=Vector(loc) + Vector((0, 0.25, 0)))
    v = bpy.context.object; v.name = 'Ausblick'; v.scale = (W * 1.3, H * 1.3, 1); v.rotation_euler = (math.pi / 2, 0, rot_z)
    v.data.materials.append(image_mat('Ausblick', view_image, emit=1.2) if view_image else mat('Ausblick', '#9DB0A8', emit='#C9D6CF', emit_strength=1.5))
    bpy.ops.object.light_add(type='AREA', location=Vector(loc) + Vector((0, 0.4, 0))); L = bpy.context.object
    L.rotation_euler = (math.radians(90), 0, 0); L.data.size = W; L.data.energy = 250; L.data.color = (0.85, 0.9, 1.0)
    if rain: add_rain(center=Vector(loc) + Vector((0, 0.8, 0.5)), area=(W * 1.4, 0.8), height=H + 1.2)
    return v

def add_sofa(loc, rot_z=0.0, color=PAL['sofa']):
    m = mat('Sofa', color, 0.85); root = empty('Sofa', loc); root.rotation_euler.z = rot_z
    rbox('Sofa_sitz', (2.0, 0.85, 0.42), (0, 0, 0.21), m, 0.06, parent=root)
    rbox('Sofa_lehne', (2.0, 0.22, 0.5), (0, 0.32, 0.62), m, 0.06, parent=root)
    rbox('Sofa_arm_L', (0.2, 0.85, 0.62), (-1.0, 0, 0.31), m, 0.06, parent=root)
    rbox('Sofa_arm_R', (0.2, 0.85, 0.62), (1.0, 0, 0.31), m, 0.06, parent=root)
    return root

def add_table(loc, size=(0.9, 0.6, 0.42)):
    m = mat('Tisch', PAL['table'], 0.55); root = empty('Tisch', loc)
    rbox('Tisch_platte', (size[0], size[1], 0.05), (0, 0, size[2]), m, 0.01, parent=root)
    for x in (-1, 1):
        for y in (-1, 1):
            rbox('Tisch_bein', (0.05, 0.05, size[2]), (x * (size[0] / 2 - 0.05), y * (size[1] / 2 - 0.05), size[2] / 2), m, 0.01, parent=root)
    return root

def add_clock(loc, r=0.28, rot=(math.pi / 2, 0, 0), speed=1.0, f0=1, f1=300, fast=False):
    """Wanduhr: dunkler Rand, helles Ziffernblatt, schwarze Striche, schwarze Zeiger, roter Sekundenzeiger.
    fast=True: Zeiger rasen (Zeitraffer wie Szene S05)."""
    root = empty('Uhr', loc); root.rotation_euler = rot
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.06, vertices=64, location=(0, 0, 0)); rim = bpy.context.object
    rim.name = 'Uhr_rand'; rim.parent = root; rim.data.materials.append(mat('Uhr_rand', PAL['clock_rim'], 0.4))
    bpy.ops.mesh.primitive_cylinder_add(radius=r * 0.9, depth=0.065, vertices=64); face = bpy.context.object
    face.name = 'Uhr_blatt'; face.parent = root; face.data.materials.append(mat('Uhr_blatt', PAL['clock_face'], 0.6))
    blk = mat('Uhr_schwarz', '#151515', 0.5)
    for i in range(60):
        a = i / 60 * 2 * math.pi; long = i % 5 == 0
        o = rbox('Strich', (0.014 if long else 0.006, (0.07 if long else 0.035) * r / 0.28, 0.004),
                 (math.sin(a) * r * 0.78, math.cos(a) * r * 0.78, 0.034), blk, 0.001, 1, parent=root)
        o.rotation_euler.z = -a
    hands = {}
    for n, L, wdt, m in (('h', 0.5, 0.03, blk), ('m', 0.74, 0.022, blk), ('s', 0.85, 0.006, mat('Uhr_rot', '#C8102E', 0.4))):
        piv = empty(f'Zeiger_{n}', (0, 0, 0.04 + len(hands) * 0.004), root)
        rbox(f'Zeiger_{n}_m', (wdt, r * L, 0.004), (0, r * L / 2 - r * 0.08, 0), m, 0.002, 1, parent=piv)
        hands[n] = piv
    sphere('Uhr_achse', 0.018, (0, 0, 0.05), blk, parent=root)
    k = 40 if fast else 1
    for n, per in (('h', 43200), ('m', 3600), ('s', 60)):
        e = hands[n]; e.rotation_euler.z = 0; e.keyframe_insert('rotation_euler', frame=f0)
        e.rotation_euler.z = -2 * math.pi * (f1 - f0) / 30 / per * k * (60 if fast and n != 's' else 1)
        e.keyframe_insert('rotation_euler', frame=f1)
        linear(e)
    return root

def add_picture(loc, img, size=(1.0, 0.7), rot_z=0.0, frame_color='#F1EEE8', emit=0.3):
    """Gerahmtes Bild an der Wand (Regenstraße, Landschaft, …). img darf auch ein MP4 sein (animierter Text im Bild)."""
    root = empty('Bild', loc); root.rotation_euler = (math.pi / 2, 0, rot_z)
    rbox('Bild_rahmen', (size[0] + 0.12, size[1] + 0.12, 0.04), (0, 0, 0), mat('Rahmen', frame_color, 0.5), 0.01, 2, parent=root)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.022)); pl = bpy.context.object
    pl.scale = (size[0], size[1], 1); pl.parent = root; pl.data.materials.append(image_mat('Bild_inhalt', img, emit))
    return root

def add_prayer_mat(loc, rot_z=0.0):
    root = empty('Gebetsteppich', loc); root.rotation_euler.z = rot_z
    rbox('Teppich', (0.7, 1.2, 0.012), (0, 0, 0.006), mat('Teppich', PAL['mat'], 0.95), 0.004, 1, parent=root)
    rbox('Teppich_rand', (0.62, 1.12, 0.002), (0, 0, 0.013), mat('Teppich_rand', PAL['mat_border'], 0.7), 0.0, 1, parent=root)
    rbox('Teppich_mitte', (0.58, 1.08, 0.003), (0, 0, 0.014), mat('Teppich', PAL['mat'], 0.95), 0.0, 1, parent=root)
    return root

def add_plaque(loc, img, size=(0.42, 0.5), rot_z=0.0):
    """Gebetszeit-Tafel an der Wand (Textur aus HTML: Name lat. + arab. + Uhrzeit, Navy; aktuelles Gebet rot)."""
    root = empty('Tafel', loc); root.rotation_euler = (math.pi / 2, 0, rot_z)
    rbox('Tafel_koerper', (size[0], size[1], 0.035), (0, 0, 0), mat('Tafel', PAL['plaque'], 0.6), 0.008, 2, parent=root)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.019)); pl = bpy.context.object
    pl.scale = (size[0] * 0.94, size[1] * 0.94, 1); pl.parent = root; pl.data.materials.append(image_mat('Tafel_bild', img, 0.4))
    return root

# ---------------------------------------------------------------- Regen
def add_rain(center=(0, 3, 1.5), area=(4, 2), height=4.0, count=4000, f0=1, f1=400, speed=9.0):
    """Regen als Partikel aus dünnen, langen, halbtransparenten Stäbchen (+ Motion Blur = Schlieren)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(center[0], center[1], center[2] + height / 2))
    em = bpy.context.object; em.name = 'Regen_emitter'; em.scale = (area[0], area[1], 1)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0035, depth=0.28, vertices=6, location=(0, 0, -50)); drop = bpy.context.object
    drop.name = 'Regentropfen'; drop.data.materials.append(mat('Regen', '#DDE6F0', 0.1, emit='#E8F0FF', emit_strength=0.6, alpha=0.35))
    em.modifiers.new('Regen', 'PARTICLE_SYSTEM'); ps = em.particle_systems[0].settings
    ps.count = count; ps.frame_start = f0 - 60; ps.frame_end = f1; ps.lifetime = 40
    ps.normal_factor = 0; ps.object_align_factor = (0.15, 0, -speed); ps.effector_weights.gravity = 0
    ps.render_type = 'OBJECT'; ps.instance_object = drop; ps.particle_size = 1; ps.size_random = 0.4
    ps.use_rotations = True; ps.rotation_mode = 'VEL'
    em.show_instancer_for_render = False
    return em

# ---------------------------------------------------------------- 3D-Arabisch (aus arabic_svg.py)
def import_arabic_3d(svg_path, height=0.5, extrude=0.06, bevel=0.008, m=None, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0)):
    """SVG (ein <path> pro Wort) importieren -> Kurven extrudieren -> je Wort ein Objekt.
    Rückgabe: Liste der Wort-Objekte in Sprechreihenfolge (w0, w1, …)."""
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=svg_path)
    objs = [o for o in bpy.data.objects if o not in before and o.type == 'CURVE']
    if not objs: raise RuntimeError('SVG-Import ergab keine Kurven')
    # Gesamtbreite messen und auf gewünschte Höhe skalieren
    zs = [v.co for o in objs for s in o.data.splines for v in (s.bezier_points or s.points)]
    minx = min(c.x for c in zs); maxx = max(c.x for c in zs); miny = min(c.y for c in zs); maxy = max(c.y for c in zs)
    k = height / max(1e-6, (maxy - miny))
    root = empty('Arabisch3D', loc); root.rotation_euler = rot
    objs.sort(key=lambda o: o.name)
    for o in objs:
        o.data.extrude = extrude / k; o.data.bevel_depth = bevel / k; o.data.bevel_resolution = 3
        o.data.fill_mode = 'BOTH'
        o.scale = (k, k, k); o.location = (-(minx + maxx) / 2 * k, -(miny + maxy) / 2 * k, 0)
        o.parent = root
        if m: o.data.materials.clear(); o.data.materials.append(m)
    return objs

def gold_text_mat():
    return mat('Gold3D', PAL['gold3d'], 0.3, 0.45, emit=PAL['gold_glow'], emit_strength=0.25)

def word_pop_in(obj, frame, dur=8, rise=0.25):
    """Wort erscheint: von unten hochschieben + skalieren (Albani-Treppe, Wörter über dem Handy)."""
    end_loc = obj.location.copy(); end_sc = obj.scale.copy()
    obj.location = end_loc + Vector((0, -rise, 0)); obj.scale = end_sc * 0.001
    obj.keyframe_insert('location', frame=frame); obj.keyframe_insert('scale', frame=frame)
    obj.location = end_loc; obj.scale = end_sc
    obj.keyframe_insert('location', frame=frame + dur); obj.keyframe_insert('scale', frame=frame + dur)
    ease(obj)

def wipe_reveal(obj, f0, f1, rtl=True, soft=0.06):
    """Schreib-Effekt für Wandschrift: Material wird von rechts nach links sichtbar (wie mit Pinsel geschrieben)."""
    for slot in obj.material_slots:
        m = slot.material.copy(); slot.material = m; nt = m.node_tree; n = nt.nodes
        p = n.get('Principled BSDF'); tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ')
        mr = n.new('ShaderNodeMapRange'); val = n.new('ShaderNodeValue')
        nt.links.new(tc.outputs['Generated'], sep.inputs[0])
        # sichtbar, wo x >= 1 - progress (rtl)  bzw. x <= progress (ltr); weiche Kante = soft
        add = n.new('ShaderNodeMath'); add.operation = 'ADD' if rtl else 'SUBTRACT'
        nt.links.new(sep.outputs['X'], add.inputs[0]); nt.links.new(val.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], mr.inputs['Value'])
        mr.inputs['From Min'].default_value = 1.0 if rtl else 0.0
        mr.inputs['From Max'].default_value = 1.0 + soft if rtl else -soft
        mr.clamp = True
        nt.links.new(mr.outputs['Result'], p.inputs['Alpha'])
        if hasattr(m, 'surface_render_method'): m.surface_render_method = 'BLENDED'
        elif hasattr(m, 'blend_method'): m.blend_method = 'BLEND'
        val.outputs[0].default_value = 0.0; val.outputs[0].keyframe_insert('default_value', frame=f0)
        val.outputs[0].default_value = 1.0 + soft; val.outputs[0].keyframe_insert('default_value', frame=f1)

# ---------------------------------------------------------------- Kamera
def add_camera(loc, target, lens=35, dof_dist=None, fstop=2.8, name='Kamera'):
    cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); bpy.context.collection.objects.link(cam)
    cam.location = loc; cd.lens = lens; cd.sensor_width = 36
    tgt = empty(name + '_ziel', target)
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    if dof_dist:
        cd.dof.use_dof = True; cd.dof.focus_object = tgt; cd.dof.aperture_fstop = fstop
    bpy.context.scene.camera = cam
    return cam, tgt

def move(obj, frames_locs, interp='EASE'):
    """[(frame, (x,y,z)), …] – weiche Kamerafahrt (Dolly / Push-in)."""
    for f, l in frames_locs:
        obj.location = l; obj.keyframe_insert('location', frame=f)
    ease(obj) if interp == 'EASE' else linear(obj)

def handheld(cam, strength=0.004, scale=40):
    """Leichtes Handkamera-Wackeln wie im Vorbild (sehr subtil)."""
    if not cam.animation_data or not cam.animation_data.action:
        cam.keyframe_insert('rotation_euler', frame=1)
    for fc in _fcurves(cam):
        if fc.data_path == 'rotation_euler':
            mod = fc.modifiers.new('NOISE'); mod.strength = strength * 10; mod.scale = scale; mod.phase = random.random() * 100

def _fcurves(o):
    ad = o.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, 'fcurves'): return list(act.fcurves)
    out = []                                         # Blender 5.x: geschichtete Actions
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out

def ease(o):
    for fc in _fcurves(o):
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.easing = 'AUTO'

def linear(o):
    for fc in _fcurves(o):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

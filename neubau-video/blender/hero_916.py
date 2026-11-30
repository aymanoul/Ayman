# Hochformat-Standbilder (9:16) für Higgsfield-Vorlagen – Ayman 29.11.
# Aufruf aus neubau-video/:
#   ../iqama-video/.venv-blender/bin/python blender/hero_916.py -- "(pos)" "(ziel)" lens out.png [w h samples sonne_grad hof_props hof_offen]
import bpy, bmesh, sys, math, os
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index('--') + 1:]
pos, ziel, lens, out = eval(a[0]), eval(a[1]), float(a[2]), a[3]
W = int(a[4]) if len(a) > 4 else 1080
H = int(a[5]) if len(a) > 5 else 1920
SAMPLES = int(a[6]) if len(a) > 6 else 24
SONNE = float(a[7]) if len(a) > 7 else 0        # 0 = Sonne wie im Modell, sonst Höhe in Grad (Sonnenuntergang)
PROPS = len(a) > 8 and a[8] == '1'               # Atay + Gebäck auf dem Lounge-Couchtisch
HOF_OFFEN = len(a) > 9 and a[9] == '1'

bpy.ops.wm.open_mainfile(filepath='blender/neubau.blend')
sc = bpy.context.scene
for m in list(sc.timeline_markers):
    sc.timeline_markers.remove(m)
sc.frame_set(int(os.environ.get('HERO_FRAME', int(67.3 * 30))))   # Bau-Roadmap: Bild der jeweiligen Bauphase
if HOF_OFFEN and 'Hofdach_Schienen' in bpy.data.objects:
    sch = bpy.data.objects['Hofdach_Schienen']
    if sch.animation_data: sch.animation_data_clear()
    sch['offen'] = 1.0; sch.update_tag()

for _praefix in [x for x in os.environ.get('HERO_OHNE', '').split(',') if x]:   # Objekte für dieses Bild ausblenden
    for _o in bpy.data.objects:
        if _o.name.startswith(_praefix):
            if _o.animation_data: _o.animation_data_clear()
            _o.hide_render = True

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

if os.environ.get('HERO_ERDE') == '1' and 'Grube_Boden' in bpy.data.objects:      # Roadmap Aushub: Grubensohle als Erde
    _m = bpy.data.materials.new('Erde_Sohle'); _m.use_nodes = True
    _p = _m.node_tree.nodes['Principled BSDF']; _p.inputs['Base Color'].default_value = lin('#7A5E43'); _p.inputs['Roughness'].default_value = 0.95
    _g = bpy.data.objects['Grube_Boden']; _g.data.materials.clear(); _g.data.materials.append(_m)

def _lin_alt(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

def mat(name, col, rough=0.5, metal=0.0, trans=0.0, emit=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = lin(col)
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if trans: p.inputs['Transmission Weight'].default_value = trans; p.inputs['IOR'].default_value = 1.45
    if emit: p.inputs['Emission Color'].default_value = lin(emit); p.inputs['Emission Strength'].default_value = es
    return m

def drehkoerper(name, profil, loc, m, steps=48):
    """profil: Liste (r, z) von unten nach oben -> Rotationskörper um Z."""
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in profil]
    for i in range(len(vs) - 1): bm.edges.new((vs[i], vs[i + 1]))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=steps, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location = loc; o.data.materials.append(m)
    return o

if PROPS:
    SILBER = mat('Silber', '#D9D9DC', 0.18, 1.0)
    GLAS = mat('Teeglas', '#F4F2EE', 0.02, 0.0, 1.0)
    TEE = mat('Tee', '#A8561B', 0.1, 0.0, 0.6)
    GOLD = mat('Glasband', '#2A2622', 0.35, 0.6)       # dunkles Band mit Goldmuster wie in Aymans Foto
    MINZE = mat('Minze', '#3E7B2E', 0.6)
    TEIG = mat('Gebaeck', '#EDBE6E', 0.5)
    tx, ty, tz = 7.95, 25.56, 0.352                       # Couchtisch (Lounge, Mitte 7.57/25.4, Laterne bei 7.32)
    # Tablett
    drehkoerper('Tablett', [(0, 0), (0.2, 0), (0.215, 0.012), (0.22, 0.022), (0.208, 0.016), (0, 0.006)], (tx, ty, tz), SILBER, 64)
    # Kanne (Berrad): Bauch, Hals, Deckel mit Spitze
    kx, ky = tx - 0.06, ty + 0.05
    drehkoerper('Kanne', [(0, 0), (0.055, 0), (0.06, 0.01), (0.085, 0.05), (0.09, 0.085), (0.075, 0.12), (0.045, 0.15), (0.04, 0.175),
                          (0.05, 0.185), (0.052, 0.195), (0.045, 0.205), (0.03, 0.235), (0.012, 0.255), (0.018, 0.268), (0.008, 0.29), (0, 0.3)],
                (kx, ky, tz + 0.02), SILBER)
    # Tülle: gebogenes Rohr
    cu = bpy.data.curves.new('Tuelle', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.011; cu.bevel_resolution = 4
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    for bp, p in zip(sp.bezier_points, [(0.07, 0, 0.07), (0.13, 0, 0.13), (0.17, 0, 0.2)]):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    t = bpy.data.objects.new('Tuelle', cu); sc.collection.objects.link(t); t.location = (kx, ky, tz + 0.02); t.rotation_euler.z = -0.6
    t.data.materials.append(SILBER)
    # Henkel: halber Torus
    bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.009, location=(kx, ky, tz + 0.14))
    hk = bpy.context.object; hk.rotation_euler = (math.pi / 2, 0, -0.6 + math.pi); hk.location.x -= 0.075 * math.cos(-0.6); hk.location.y -= 0.075 * math.sin(-0.6)
    hk.data.materials.append(SILBER)
    # EIN Teeglas mit Tee, Band, Minze (Ayman: eine Kanne, ein Glas)
    for i, (gx, gy) in enumerate(((tx + 0.1, ty - 0.07),)):
        drehkoerper(f'Glas{i}', [(0, 0), (0.026, 0), (0.028, 0.004), (0.032, 0.09), (0.03, 0.09), (0.025, 0.006), (0, 0.006)], (gx, gy, tz + 0.02), GLAS, 32)
        drehkoerper(f'Tee{i}', [(0, 0), (0.024, 0), (0.029, 0.072), (0, 0.072)], (gx, gy, tz + 0.026), TEE, 32)
        drehkoerper(f'Band{i}', [(0.0305, 0), (0.0315, 0), (0.0322, 0.03), (0.031, 0.03)], (gx, gy, tz + 0.045), GOLD, 32)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.014, location=(gx, gy, tz + 0.1)); mz = bpy.context.object
        mz.scale = (1, 1, 0.5); mz.data.materials.append(MINZE)
    # Gebäckteller mit gerippten Halbmonden (wie Aymans Bild)
    px, py = 7.6, 25.17
    drehkoerper('Gebaeckteller', [(0, 0), (0.15, 0), (0.17, 0.02), (0.19, 0.03), (0.185, 0.034), (0.165, 0.024), (0, 0.008)], (px, py, tz), SILBER, 64)
    # Gebäck wie in Aymans Foto: flache, gerippte Halbmond-Fächer, strahlenförmig zu einer Kuppel geschichtet
    def faecher(nm):
        bm = bmesh.new(); R, NA, NR, D = 0.055, 28, 6, 0.007
        reihen = []
        for side in (-1, 1):
            rows = []
            for j in range(NR + 1):
                rr = R * j / NR; row = []
                for i in range(NA + 1):
                    a_ = math.pi * i / NA
                    rip = 0.0028 * math.sin(a_ * 26) * (j / NR)        # Rillen
                    row.append(bm.verts.new((rr * math.cos(a_), side * D / 2 + rip, rr * math.sin(a_) * 0.75)))
                rows.append(row)
            reihen.append(rows)
        for rows in reihen:
            for j in range(NR):
                for i in range(NA):
                    bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        for i in range(NA):                                              # Rand schließen
            bm.faces.new((reihen[0][NR][i], reihen[1][NR][i], reihen[1][NR][i + 1], reihen[0][NR][i + 1]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        for p_ in me.polygons: p_.use_smooth = True
        o = bpy.data.objects.new(nm, me); sc.collection.objects.link(o); o.data.materials.append(TEIG); return o
    k_ = 0
    for rr, n, zz, kipp in ((0.135, 16, 0.012, 1.05), (0.095, 12, 0.03, 0.85), (0.055, 8, 0.05, 0.65), (0.015, 4, 0.068, 0.35)):
        for k in range(n):
            ang = 2 * math.pi * k / n + rr * 9
            g = faecher(f'Gebaeck{k_}'); k_ += 1
            g.location = (px + rr * math.cos(ang), py + rr * math.sin(ang), tz + zz)
            # Rundung nach außen, leicht nach außen gekippt, schräg überlappend
            g.rotation_euler = (0, -kipp, 0); g.rotation_mode = 'XYZ'
            g.matrix_world = Matrix.Translation(g.location) @ Matrix.Rotation(ang + 0.35, 4, 'Z') @ Matrix.Rotation(-kipp, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'Z')

if SONNE:
    so = bpy.data.objects.get('Sonne')
    if so:
        import os
        az = os.environ.get('HERO_SONNE_AZ', '-0.55,-0.83').split(',')
        h = math.radians(SONNE); r = Vector((float(az[0]), float(az[1]), 0)).normalized()
        zur = Vector((r.x * math.cos(h), r.y * math.cos(h), math.sin(h)))
        so.rotation_euler = (-zur).to_track_quat('-Z', 'Y').to_euler()
        so.data.color = (1.0, 0.66, 0.40); so.data.energy = float(os.environ.get('HERO_SONNE_E', '4.2'))
        for nd in sc.world.node_tree.nodes:
            if nd.type == 'TEX_SKY':
                for k, v in (('sun_elevation', h), ('sun_rotation', math.atan2(zur.x, zur.y))):
                    if hasattr(nd, k): setattr(nd, k, v)
                if hasattr(nd, 'sun_direction'): nd.sun_direction = zur

if SONNE and os.environ.get('HERO_ABENDHIMMEL') == '1':
    # Abendhimmel: warmer Horizont (zur Sonne hin stärker), Rosa/Lavendel darüber, oben noch hellblau – nicht dunkel
    nt = sc.world.node_tree; N = nt.nodes; L = nt.links
    wout = [n for n in N if n.type == 'OUTPUT_WORLD'][0]
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0])
    def rampe(stops):
        r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) > 1: e.remove(e[-1])
        e[0].position, e[0].color = stops[0][0], lin(stops[0][1])
        for pos_, c in stops[1:]:
            el = e.new(pos_); el.color = lin(c)
        L.new(sx.outputs['Z'], r.inputs[0]); return r
    warm = rampe([(0.0, '#FFB55E'), (0.12, '#FFB47A'), (0.3, '#F9AC92'), (0.5, '#E2A9B0'), (0.72, '#A9B0D8'), (1.0, '#7C9FD6')])
    kuehl = rampe([(0.0, '#F9C0A6'), (0.3, '#E9B4B6'), (0.55, '#B6AED0'), (0.8, '#8EA6D4'), (1.0, '#6C8FC8')])
    dp = N.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; L.new(tc.outputs['Generated'], dp.inputs[0])
    dp.inputs[1].default_value = (r.x, r.y, 0)
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.3; mr.inputs['From Max'].default_value = 1.0
    L.new(dp.outputs['Value'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L.new(mr.outputs['Result'], mx.inputs['Factor']); L.new(kuehl.outputs['Color'], mx.inputs[6]); L.new(warm.outputs['Color'], mx.inputs[7])
    bg = N.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = float(os.environ.get('HERO_HIMMEL_E', '1.3'))
    # zarte, von der Abendsonne angestrahlte Schleierwolken (nur oberhalb des Horizonts)
    vm = N.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY'; vm.inputs[1].default_value = (1.0, 1.0, 5.0)
    L.new(tc.outputs['Generated'], vm.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.6
    L.new(vm.outputs[0], nz.inputs['Vector'])
    wr = N.new('ShaderNodeValToRGB'); e = wr.color_ramp.elements; e[0].position = 0.5; e[0].color = (0, 0, 0, 1); e[1].position = 0.72; e[1].color = (1, 1, 1, 1)
    L.new(nz.outputs['Fac'], wr.inputs[0])
    hz = N.new('ShaderNodeMapRange'); hz.inputs['From Min'].default_value = 0.05; hz.inputs['From Max'].default_value = 0.3
    L.new(sx.outputs['Z'], hz.inputs['Value'])
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(wr.outputs['Color'], mm.inputs[0]); L.new(hz.outputs['Result'], mm.inputs[1])
    mm2 = N.new('ShaderNodeMath'); mm2.operation = 'MULTIPLY'; mm2.inputs[1].default_value = 0.75; L.new(mm.outputs[0], mm2.inputs[0])
    wk = N.new('ShaderNodeMix'); wk.data_type = 'RGBA'; wk.inputs[7].default_value = lin('#FFB08A')
    L.new(mm2.outputs[0], wk.inputs['Factor']); L.new(mx.outputs[2], wk.inputs[6])
    L.new(wk.outputs[2], bg.inputs['Color']); L.new(bg.outputs[0], wout.inputs['Surface'])

cd = bpy.data.cameras.new('C'); cd.lens = lens; cd.clip_start = 0.02
cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = pos; cam.rotation_euler = (Vector(ziel) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.filepath = out
bpy.ops.render.render(write_still=True)

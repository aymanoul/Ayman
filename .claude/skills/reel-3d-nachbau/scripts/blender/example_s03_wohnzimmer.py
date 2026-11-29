"""Beispielszene S03 (Vorbild 3,1–5,2 s): Mann sitzt auf dem Navy-Sofa im Wohnzimmer, Uhr an der Wand,
Couchtisch, Regenfenster rechts. Kamera: erhöhte Halbtotale, langsamer Push-in.

  blender -b -P example_s03_wohnzimmer.py -- /abs/out/s03_  [--preview] [--still 40]
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_lib import *

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['/tmp/s03_']
out = argv[0]; preview = '--preview' in argv
still = int(argv[argv.index('--still') + 1]) if '--still' in argv else None
engine = 'CYCLES' if '--cycles' in argv else 'EEVEE'

reset()
setup_render(frames=(1, 63), preview=preview, engine=engine, samples=24 if engine == 'CYCLES' else 64)
build_room(w=7, d=7, h=2.9)
add_sofa((0.2, 1.2, 0), rot_z=math.pi)                 # Sofa-Rücken zur Kamera: Mann wird von hinten gesehen
add_table((0.3, 2.3, 0))                       # Tisch vor dem Mann (Blickrichtung +Y)
add_clock((-0.4, 3.44, 2.0), r=0.26)
man = make_character('casual', loc=(0.2, 1.25, 0))
man['root'].rotation_euler.z = math.pi
pose(man, 'sit', frame=1)
cam, tgt = add_camera((3.4, -3.2, 2.7), (0.2, 1.0, 0.7), lens=30)
move(cam, [(1, (3.4, -3.2, 2.7)), (63, (3.0, -2.7, 2.45))])
handheld(cam)
bpy.ops.object.light_add(type='SUN', location=(4, -2, 5)); s = bpy.context.object
s.data.energy = 2.2; s.data.color = (1.0, 0.9, 0.78); s.rotation_euler = (math.radians(50), math.radians(10), math.radians(40))
if hasattr(s.data, 'angle'): s.data.angle = math.radians(12)   # weiche Schatten

if still:
    bpy.context.scene.frame_set(still); render_to(out + f'{still:04d}.png', animation=False)
else:
    render_to(out)

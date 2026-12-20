# Run with blender -b -P forge/blender_import.py
import bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
(root/'output').mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for i,p in enumerate(sorted((root/'generator/motion/meshes').glob('*.glb'))):
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(p))
 for o in set(bpy.data.objects)-before:
  if o.parent is None:o.location.x+=i*4
bpy.ops.wm.save_as_mainfile(filepath=str(root/'output/sculta-library.blend'))

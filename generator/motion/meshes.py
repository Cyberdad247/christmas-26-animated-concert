from pathlib import Path
import subprocess
Path('meshes').mkdir(exist_ok=True)
for name,source in {'orb':'sphere(1, 10)','bead':'sphere(1, 6)','block':'box(2, 2, 2) | bevel("all", 0.31)','pipe':'cylinder(1, 2, 14)','skirt':'cone(1, 0.46, 2, 16)','point':'cone(1, 0, 2, 10)','ice':'box(1, 1, 1.65) | bevel("all", 0.38)'}.items():
 path=Path('meshes')/(name+'.sculta');path.write_text(name+' = '+source+'\n')
 for ext in ['obj','glb']:
  subprocess.run(['node_modules/.bin/sculta','eval','--strict','--critique','--out',str(path.with_suffix('.'+ext)),str(path)],check=True)

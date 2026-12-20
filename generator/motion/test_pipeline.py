from pathlib import Path
import unittest,json
root=Path(__file__).resolve().parents[1]
class TestPipeline(unittest.TestCase):
 def test_timeline(self):
  data=json.loads((root/'motion/timeline.json').read_text())
  frames=0
  self.assertEqual(len(data['tracks']),24)
  for i,row in enumerate(data['tracks'],1):
   self.assertEqual(row['n'],i)
   self.assertEqual(round(row['chapter']*24),frames)
   frames+=288 if i in (1,24) else 216
   self.assertEqual(round(row['performance']*24),frames)
   frames+=row['frames']
  self.assertEqual(data['frames'],frames+288)
 def test_packets(self):
  for i in range(1,25):
   item=json.loads(next((root/'packets').glob(f'{i:02}-*.json')).read_text())
   spec=item['render_spec']
   self.assertEqual(spec['engine'],'Sculta 0.4.7')
   self.assertEqual(spec['chapter'],i)
   for key in ['mesh_build','renderer']:self.assertTrue((root.parent/spec[key]).is_file())
if __name__=='__main__':unittest.main()

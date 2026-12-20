import csv,json,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1]
class Encore(unittest.TestCase):
 def test_catalog(self):
  m=json.loads((root/'manifest.json').read_text())
  self.assertEqual([x['n'] for x in m['branches']],list(range(1,25)))
  self.assertEqual(m['totals']['skits'],24)
  self.assertEqual(m['trunk']['acts'][-1]['tracks'],[24])
  self.assertIsNone(m['branches'][-1]['leaves']['skit_before'])
 def test_timing(self):
  p=json.loads((root/'packets/24-this-christmas.json').read_text())
  b=p['beat_map']
  self.assertEqual(b[0]['start_s'],0)
  self.assertEqual(b[-1]['end_s'],p['duration_s'])
  self.assertTrue(all(a['end_s']==c['start_s'] for a,c in zip(b,b[1:])))
  self.assertTrue(all(a['start_s']<a['end_s'] for a in b))
 def test_technical(self):
  with (root/'motion/results.csv').open() as f:rows=list(csv.reader(f))[1:]
  self.assertEqual([int(r[0]) for r in rows],list(range(1,25)))
  self.assertTrue(all(r[-1]=='PASS' for r in rows))
if __name__=='__main__':unittest.main()

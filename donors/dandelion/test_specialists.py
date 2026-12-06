import tempfile,shutil,subprocess,zipfile,unittest
from pathlib import Path
import torch
from experiment import Experiment,DATA,ROOT
from specialties import SPECIALTIES
from discovery import Discovery
from payments import Payments

class SpecialistTests(unittest.TestCase):
 def test_distinct_material_memory_and_working_collaboration_artifact(self):
  torch.set_num_threads(2)
  with tempfile.TemporaryDirectory() as directory:
   exp=Experiment(directory);exp.set('source',str(ROOT/'materials'))
   for key in SPECIALTIES:shutil.copytree(DATA/key/'model',exp.root/key/'model')
   discovery=Discovery(exp);exp.discovery=discovery;exp.payment_engine=Payments(exp)
   hd=discovery.retrieve('Movement','gate center');social=discovery.retrieve('Being','mesh communication')
   self.assertTrue(any('humanDesign' in h['source'] or 'gate-mappings' in h['source'] for h in hd))
   self.assertTrue(any('meshEventStore' in h['source'] for h in social))
   discovery.note('Movement','Unique observed signal seventytwo',kind='observation')
   self.assertTrue(any('experience:event' in h['source'] for h in discovery.retrieve('Movement','seventytwo')))
   self.assertFalse(any('seventytwo' in h['text'] for h in discovery.retrieve('Being','seventytwo')))
   result=discovery.cycle('Find contradictory gate mappings and preserve source evidence')
   self.assertIn('Source conflict',result)
   record=exp.get('last_discovery');self.assertEqual(len(record['notes']),4)
   self.assertEqual(len(record['notes'][3]['collaboration_inputs']),3)
   product=Path(record['notes'][3]['artifact']['file']);unpack=Path(directory)/'run';unpack.mkdir()
   with zipfile.ZipFile(product) as z:z.extractall(unpack)
   import sys
   output=subprocess.run([sys.executable,str(unpack/'search.py'),'Head'],check=True,text=True,capture_output=True).stdout
   self.assertIn('Head',output)
   self.assertFalse(exp.get('running',False));self.assertIsNone(exp.get('start'))
if __name__=='__main__':unittest.main()

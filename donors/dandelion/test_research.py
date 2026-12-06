import tempfile,unittest
from pathlib import Path
from research_tools import permutation_test
class ResearchTests(unittest.TestCase):
 def test_reproducible_observation(self):
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'data.csv';f.write_text('group,value\na,1\na,2\nb,8\nb,9\n')
   a=permutation_test(f,'group','value');b=permutation_test(f,'group','value')
   self.assertEqual(a,b);self.assertEqual(a['mean_difference'],-7)
   self.assertEqual(a['counts'],[2,2]);self.assertGreater(a['two_sided_permutation_p'],0)
 def test_invalid_data_fails_explicitly(self):
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'data.csv';f.write_text('group,value\na,nan\nb,2\n')
   with self.assertRaises(ValueError):permutation_test(f,'group','value')
if __name__=='__main__':unittest.main()

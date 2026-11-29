import json, math, os, tempfile, unittest
from build import classify, record, write_snapshot
class CollectorTests(unittest.TestCase):
 def test_parking_not_permission(self): self.assertIsNone(classify({'amenity':'parking','motorhome':'yes'}))
 def test_explicit_overnight(self): self.assertEqual(classify({'amenity':'parking','overnight':'yes'}),'overnight')
 def test_prohibition(self): self.assertIsNone(classify({'amenity':'parking','overnight':'yes','camping':'no'}))
 def test_private(self): self.assertIsNone(classify({'tourism':'camp_site','access':'private'}))
 def test_pub(self): self.assertEqual(classify({'amenity':'pub','overnight':'yes','access':'customers'}),'overnight')
 def test_pitch(self): self.assertEqual(classify({'tourism':'camp_pitch'}),'camp')
 def test_toilet(self): self.assertEqual(classify({'amenity':'toilets'}),'facility')
 def test_private_water(self): self.assertIsNone(classify({'amenity':'drinking_water','access':'customers'}))
 def test_tags(self):
  _,r=record('node',1,{'tourism':'camp_site','maxheight':'2.5','fee:conditional':'yes','unknown':'x'},51,-4)
  self.assertEqual(r['tags']['maxheight'],'2.5'); self.assertNotIn('unknown',r['tags'])
 def test_bad_coords(self): self.assertIsNone(record('node',1,{'tourism':'camp_site'},math.nan,-4))
 def test_outside(self): self.assertIsNone(record('node',1,{'tourism':'camp_site'},10,0))
 def test_guard(self):
  with tempfile.TemporaryDirectory() as d:
   p=os.path.join(d,'db.json'); write_snapshot(p,{'elements':[1]*100},1)
   with self.assertRaises(AssertionError): write_snapshot(p,{'elements':[1]*50},1)
   with open(p) as f: self.assertEqual(len(json.load(f)['elements']),100)
if __name__=='__main__': unittest.main()

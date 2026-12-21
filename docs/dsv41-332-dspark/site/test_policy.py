import sys,unittest,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import policy
class GuardTest(unittest.TestCase):
 def test_thresholds(self):
  self.assertIsNone(policy.danger(4<<30,0,0,[0],0))
  self.assertIsNone(policy.danger((4<<30)-1,0,0,[0],0))
  self.assertIsNone(policy.danger(3<<30,0,0,[0],0))
  self.assertEqual(policy.danger((3<<30)-1,0,0,[0],0),'available below 3 GiB')
  self.assertEqual(policy.danger(8<<30,1,0,[0],0),'OOM kill')
  self.assertIsNone(policy.danger(7<<30,0,0,[8<<20,0,0],0))
  self.assertEqual(policy.danger(7<<30,0,0,[1<<20,1<<20,1<<20],0),'sustained swap-out')
  self.assertEqual(policy.danger(7<<30,0,0,[64<<20],0),'swap-out burst')
  self.assertEqual(policy.danger(7<<30,0,1,[0],0),'GPU or storage error')
  self.assertEqual(policy.danger(7<<30,0,0,[0],6),'sustained memory pressure')
 def test_pressure_window_in_low_band(self):
  available=(3<<30)+(512<<20)
  for ticks in range(6):
   self.assertIsNone(policy.danger(available,0,0,[0]*6,ticks))
  self.assertEqual(policy.danger(available,0,0,[0]*6,6),'sustained memory pressure')
 def test_independent_guards_in_low_band(self):
  available=(4<<30)-1
  self.assertEqual(policy.danger(available,1,0,[],0),'OOM kill')
  self.assertEqual(policy.danger(available,0,1,[],0),'GPU or storage error')
  self.assertEqual(policy.danger(available,0,0,[64<<20],0),'swap-out burst')
  self.assertEqual(policy.danger(available,0,0,[1<<20]*3,0),'sustained swap-out')
  self.assertEqual(policy.danger(available,0,0,[4096]*6,0),'sustained swap-out')
  self.assertIsNone(policy.danger(available,0,0,[4096]*5,0))
  self.assertIsNone(policy.danger(available,0,0,[4096]*5+[0],0))
if __name__=='__main__':unittest.main()

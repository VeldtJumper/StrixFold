import sys,unittest,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import policy
class GuardTest(unittest.TestCase):
 def test_thresholds(self):
  self.assertIsNone(policy.danger(4<<30,0,0,[0],0))
  self.assertEqual(policy.danger((4<<30)-1,0,0,[0],0),'available below 4 GiB')
  self.assertEqual(policy.danger(8<<30,1,0,[0],0),'OOM kill')
  self.assertIsNone(policy.danger(7<<30,0,0,[8<<20,0,0],0))
  self.assertEqual(policy.danger(7<<30,0,0,[1<<20,1<<20,1<<20],0),'sustained swap-out')
  self.assertEqual(policy.danger(7<<30,0,0,[64<<20],0),'swap-out burst')
  self.assertEqual(policy.danger(7<<30,0,1,[0],0),'GPU or storage error')
  self.assertEqual(policy.danger(7<<30,0,0,[0],6),'sustained memory pressure')
if __name__=='__main__':unittest.main()

import math, unittest
from fitness.rig_math import angle, rotate_point, CYCLE
class HandRigTests(unittest.TestCase):
    def test_wrist_to_hand_length_constant(self):
        for i in range(360):
            a=angle(i/30,1); p=(35,20)
            wrist=rotate_point((45,205),p,a); hand=rotate_point((47,235),p,a)
            self.assertAlmostEqual(math.dist(wrist,hand),math.dist((45,205),(47,235)),places=9)
    def test_shoulder_stays_attached(self):
        for i in range(360):
            self.assertEqual(rotate_point((35,20),(35,20),angle(i/30,1)),(35,20))
    def test_continuous_periodic_opposed_arms(self):
        for i in range(360):
            t=i/30
            self.assertAlmostEqual(angle(t,1),-angle(t,-1))
            self.assertAlmostEqual(angle(t,1),angle(t+CYCLE,1))
            self.assertLess(abs(angle(t+1/30,1)-angle(t,1)),1.5)
if __name__=="__main__": unittest.main()

import importlib.util, math, unittest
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
    def test_front_view_one_fist_inward_other_outward(self):
        # At the first raised-knee beat, left-screen fist comes toward center.
        for side,shoulder,hand in [(1,(0,0),(0,200)),(-1,(100,0),(100,200))]:
            p=rotate_point(hand,shoulder,-side*angle(.3,side))
            self.assertGreater(p[0],hand[0])
            self.assertAlmostEqual(math.dist(p,shoulder),200)
    @unittest.skipUnless(importlib.util.find_spec("PIL"),"Pillow available on cloud render worker")
    def test_actual_affine_keeps_shoulder_and_wrist_markers(self):
        from PIL import Image, ImageDraw
        from fitness.hand_fix import arm_layer
        image=Image.new("RGBA",(30,60))
        draw=ImageDraw.Draw(image)
        draw.ellipse((8,8,12,12),fill=(255,0,0,255))
        draw.ellipse((8,48,12,52),fill=(0,0,255,255))
        for a in (-8,0,8):
            frame=arm_layer(image,(60,30),(10,10),a,(120,120))
            shoulder=frame.getpixel((60,30))
            self.assertGreater(shoulder[0],200)
            wrist=rotate_point((10,50),(10,10),a)
            x,y=round(wrist[0]-10+60),round(wrist[1]-10+30)
            self.assertGreater(max(frame.getpixel((x+dx,y+dy))[2]
                for dx in (-1,0,1) for dy in (-1,0,1)),200)
if __name__=="__main__": unittest.main()

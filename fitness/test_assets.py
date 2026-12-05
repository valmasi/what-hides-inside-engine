import tempfile, unittest
from pathlib import Path
from fitness.assets import approved_asset, assemble, digest

class AssetTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        asset=self.root/"march.mp4"; asset.write_bytes(b"fixture-not-video")
        self.hash=digest(asset)
        self.entry={"file":"march.mp4","sha256":self.hash,"producer":"producer",
            "reviews":{k:{"sha256":self.hash,"approved":True,"reviewer":"reviewer"}
            for k in ("rights","exercise_form","visual_quality")}}
    def test_hash_change_invalidates_review(self):
        (self.root/"march.mp4").write_bytes(b"changed")
        with self.assertRaises(ValueError): approved_asset(self.root,"march",self.entry)
    def test_self_review_refused(self):
        self.entry["reviews"]["exercise_form"]["reviewer"]="producer"
        with self.assertRaises(ValueError): approved_asset(self.root,"march",self.entry)
    def test_unapproved_refused(self):
        self.entry["reviews"]["rights"]["approved"]=False
        with self.assertRaises(ValueError): approved_asset(self.root,"march",self.entry)
    def test_path_escape_refused(self):
        self.entry["file"]="../outside.mp4"
        with self.assertRaises(ValueError): approved_asset(self.root,"march",self.entry)
    def test_assembly_only_after_reviews(self):
        cmd=assemble({"kind":"routine","moves":["march"]},{"march":self.entry},self.root,"out.mp4")
        self.assertIn("-filter_complex",cmd)
        self.assertIn("concat=n=2:v=1:a=0[out]"," ".join(cmd))
    def test_short_requires_separate_composition(self):
        with self.assertRaises(ValueError):
            assemble({"kind":"short","moves":["march"]},{"march":self.entry},self.root,"out.mp4")

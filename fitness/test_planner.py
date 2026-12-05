import unittest
from datetime import date
from fitness.planner import plan, launch_blockers

class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.config = {"timezone":"Europe/London","slots":[
            {"hour":7,"kind":"routine"},{"hour":18,"kind":"short"}]}
    def test_idempotent_two_per_day(self):
        jobs=plan(self.config,date(2026,12,6))
        self.assertEqual(jobs,plan(self.config,date(2026,12,6)))
        self.assertEqual(len(jobs),14)
        self.assertEqual(len({j["job_id"] for j in jobs}),14)
    def test_overlapping_windows_match(self):
        wide=plan(self.config,date(2026,12,6),7)
        narrow=plan(self.config,date(2026,12,8),2)
        self.assertEqual([j for j in wide if j["date"] in {"2026-12-08","2026-12-09"}],narrow)
    def test_dst(self):
        jobs=plan(self.config,date(2027,3,28),1)
        self.assertEqual(jobs[0]["publish_at"],"2027-03-28T06:00:00+00:00")
    def test_missing_and_wrong_channel_fail_closed(self):
        self.assertIn("channel_mismatch_or_missing",launch_blockers({},None))
        self.assertIn("channel_mismatch_or_missing",launch_blockers({"channel_id":"new"},"old"))
    def test_mainset_duration(self):
        jobs=plan(self.config,date(2026,12,6),1)
        self.assertEqual(len(jobs[0]["moves"])*(jobs[0]["work_seconds"]+
            jobs[0]["recovery_seconds"]),300)
    def test_bound(self):
        with self.assertRaises(ValueError): plan(self.config,date(2026,12,6),61)

if __name__ == "__main__": unittest.main()

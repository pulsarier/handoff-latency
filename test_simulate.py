import json
import subprocess
import sys
import unittest
from pathlib import Path
from scripts.simulate import simulate

root = Path(__file__).resolve().parent


def sample(name):
    return json.loads((root / "examples" / (name + ".json")).read_text())


class HandoffTests(unittest.TestCase):
    def test_cli(self):
        for name, elapsed in dict(baseline=3960, earlier=3660, holiday=5400,
                                  spring=120, fall=120).items():
            with self.subTest(name=name):
                report = json.loads(subprocess.check_output([
                    sys.executable, root / "scripts/simulate.py", root / "examples" / (name + ".json")]))
                self.assertEqual(report["elapsed"], elapsed)
                self.assertEqual(sum(report[k] for k in ("work", "initial_wait", "paused", "handoff_wait")), elapsed)

    def test_weekend(self):
        self.assertEqual([s["wait"] for s in simulate(sample("baseline"))["steps"]], [0, 3840, 0])

    def test_savings(self):
        self.assertEqual(simulate(sample("earlier"))["finish_utc"], "2026-01-12T04:00:00+00:00")
        self.assertEqual(simulate(sample("baseline"))["finish_utc"], "2026-01-12T10:00:00+00:00")

    def test_holiday(self):
        self.assertEqual(simulate(sample("holiday"))["handoff_wait"], 5280)

    def test_spring(self):
        self.assertEqual(simulate(sample("spring"))["steps"][0]["finish"], "2026-03-08T04:00:00-04:00")

    def test_fall(self):
        self.assertEqual(simulate(sample("fall"))["steps"][0]["finish"], "2026-11-01T02:00:00-05:00")

    def test_paused(self):
        job = sample("baseline")
        job["steps"] = job["steps"][:1]
        job["start"] = "2026-01-09T16:30-05:00"
        result = simulate(job)
        self.assertEqual(result["paused"], 3840)
        self.assertEqual(result["handoff_wait"], 0)

    def test_initial(self):
        job = sample("baseline")
        job["start"] = "2026-01-09T08:00-05:00"
        self.assertEqual(simulate(job)["initial_wait"], 60)

    def test_invalid(self):
        for change in ({"days":[]}, {"minutes":False}, {"close":"08:00"}):
            job = sample("baseline")
            job["steps"][0].update(change)
            with self.assertRaises(ValueError):
                simulate(job)

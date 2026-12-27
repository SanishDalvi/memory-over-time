# -*- coding: utf-8 -*-
"""Wilson CI and offline sqlite-graph-memory temporal probe tests."""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "code"))
import make_numbers as M  # noqa: E402


class TestMakeNumbersAndProbes(unittest.TestCase):
    def test_wilson_ci(self):
        if os.environ.get("BROKEN"):
            M.wilson = lambda k, n, z=1.96: (k / n, k / n - 0.01, k / n + 0.01)
        cases = [
            ((81, 263), (0.2553, 0.3662)),  # Wilson 1927 / Newcombe 1998 worked example
            ((0, 10), (0.0, 0.2775)),
            ((30, 30), (0.8865, 1.0)),
        ]
        for (k, n), (lo, hi) in cases:
            _, a, b = M.wilson(k, n)
            self.assertLess(abs(a - lo), 5e-4, f"lo mismatch for ({k}, {n}): {a} vs {lo}")
            self.assertLess(abs(b - hi), 5e-4, f"hi mismatch for ({k}, {n}): {b} vs {hi}")

    def test_fact_history_sqlite_probes_offline(self):
        proc = subprocess.run(
            [sys.executable, str(REPO / "code" / "bench_mot.py"), "fact-history-sqlite"],
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )
        metrics = json.loads(proc.stdout)
        self.assertEqual(metrics["system"], "fact-history-sqlite")
        for key in ("as_of_accuracy", "late_fact_accuracy", "retraction_accuracy"):
            self.assertIn(key, metrics)
            self.assertEqual(metrics[key], 1.0)
        self.assertEqual(metrics["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
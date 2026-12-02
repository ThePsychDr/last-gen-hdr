"""Stdlib-only unit tests for tools/pq_read_closeness.py."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import pq_read_closeness as pq


class TestPqReadCloseness(unittest.TestCase):
    def test_pq_eotf_endpoints_and_monotonic(self):
        self.assertEqual(pq.pq_eotf(0.0), 0.0)
        self.assertAlmostEqual(pq.pq_eotf(1.0), 10000.0, places=2)
        # ST 2084 mid-range sanity (~100 nits is near code 0.508)
        n100 = pq.pq_eotf(0.5080784215)
        self.assertAlmostEqual(n100, 100.0, delta=0.5)
        vals = [pq.pq_eotf(i / 20) for i in range(21)]
        self.assertEqual(vals, sorted(vals))

    def test_generic_curves_mid_grey_match_documented_nits(self):
        # README table: Hable ~30, ACES ~36, Reinhard ~43 nits at 18% grey, gamma 2.2
        hable_nits = pq.pq_eotf(pq.gamma_code(pq.hable, 2.2)(0.18))
        aces_nits = pq.pq_eotf(pq.gamma_code(pq.aces_fit, 2.2)(0.18))
        reinhard_nits = pq.pq_eotf(pq.gamma_code(pq.reinhard, 2.2)(0.18))
        self.assertAlmostEqual(hable_nits, 30.1, delta=0.2)
        self.assertAlmostEqual(aces_nits, 35.9, delta=0.2)
        self.assertAlmostEqual(reinhard_nits, 42.7, delta=0.2)

    def test_load_curve_interpolates_deduplicates_and_clamps(self):
        csv_text = """# comment line
        scene_x,code_v
        0.18,0.40
        0.18,0.44
        0.72,0.70
        bad_row_only_one_col
        -1.0,0.0
        """
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as tf:
            tf.write(csv_text)
            path = tf.name
        try:
            fn = pq.load_curve(path)
            # Duplicate 0.18 rows averaged: (0.40 + 0.44) / 2 = 0.42
            self.assertAlmostEqual(fn(0.18), 0.42, places=6)
            # Midpoint in log2 x between 0.18 and 0.72 is 0.36 -> midpoint (0.42 + 0.70)/2 = 0.56
            self.assertAlmostEqual(fn(0.36), 0.56, places=6)
            # Clamped flat past ends
            self.assertAlmostEqual(fn(0.01), 0.42, places=6)
            self.assertAlmostEqual(fn(10.0), 0.70, places=6)
        finally:
            os.unlink(path)

    def test_load_curve_rejects_empty_csv(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as tf:
            tf.write("# only comments\nscene_x,code_v\n")
            path = tf.name
        try:
            with self.assertRaises(ValueError):
                pq.load_curve(path)
        finally:
            os.unlink(path)

    def test_clip_point_and_cli_smoke(self):
        cx = pq.clip_point(pq.gamma_code(pq.hable, 2.2))
        self.assertIsNotNone(cx)
        self.assertAlmostEqual(cx, 5.53, delta=0.1)
        r = subprocess.run([sys.executable, str(REPO / "tools" / "pq_read_closeness.py")],
                           capture_output=True, text=True, check=True)
        self.assertIn("Hable filmic, gamma 2.2", r.stdout)
        r_bad = subprocess.run([sys.executable, str(REPO / "tools" / "pq_read_closeness.py"), "--gamma", "0"],
                               capture_output=True, text=True)
        self.assertNotEqual(r_bad.returncode, 0)


if __name__ == "__main__":
    unittest.main()

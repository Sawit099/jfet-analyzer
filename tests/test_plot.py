"""Tests for the transfer-curve plot output."""

import tempfile
import unittest
from pathlib import Path

from src.plotting import plot_transfer_curve
from src.self_bias import solve_q_point


class PlotTransferCurveTest(unittest.TestCase):

    def test_writes_a_png_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "transfer_curve.png"
            returned = plot_transfer_curve(8.0, -4.0, -4.0, 0.0, 101, out)
            self.assertEqual(Path(returned), out)
            self.assertTrue(out.exists())
            self.assertGreater(out.stat().st_size, 5000)
            self.assertEqual(out.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")

    def test_creates_missing_parent_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "nested" / "dir" / "curve.png"
            plot_transfer_curve(8.0, -4.0, -4.0, 0.0, 11, out)
            self.assertTrue(out.exists())

    def test_accepts_a_q_point_marker(self):
        q_point = solve_q_point(15.0, 2.0, 1.0, 8.0, -4.0)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "with_q.png"
            plot_transfer_curve(8.0, -4.0, -4.0, 0.0, 101, out, q_point=q_point)
            self.assertTrue(out.exists())


if __name__ == "__main__":
    unittest.main()

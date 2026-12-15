"""Tests for the Shockley transfer model (Step 5)."""

import math
import unittest

from src.jfet_model import transfer_current, transfer_curve


class TransferCurrentTest(unittest.TestCase):
    """ID = IDSS(1 - VGS/VP)^2 for VP <= VGS <= 0."""

    IDSS = 8.0  # mA
    VP = -4.0  # V

    def test_at_vgs_zero_current_equals_idss(self):
        """J1: VGS = 0 V -> ID = IDSS."""
        self.assertAlmostEqual(transfer_current(self.IDSS, self.VP, 0.0), 8.0, places=6)

    def test_at_vgs_equal_vp_current_is_zero(self):
        """J2: VGS = VP -> ID = 0 (cutoff boundary)."""
        self.assertAlmostEqual(transfer_current(self.IDSS, self.VP, -4.0), 0.0, places=6)

    def test_below_vp_current_clamps_to_zero(self):
        """Below pinch-off the model must not return a negative current."""
        self.assertAlmostEqual(transfer_current(self.IDSS, self.VP, -6.0), 0.0, places=6)

    def test_at_vgs_minus_two_current_is_two_mA(self):
        """J3: ID = 8(1 - (-2/-4))^2 = 2.000 mA."""
        self.assertAlmostEqual(transfer_current(self.IDSS, self.VP, -2.0), 2.0, places=6)

    def test_changing_idss_scales_the_current(self):
        """Same VGS with IDSS = 12 mA must give 3.000 mA."""
        self.assertAlmostEqual(transfer_current(12.0, self.VP, -2.0), 3.0, places=6)

    def test_positive_vgs_is_rejected(self):
        """VGS > 0 is outside the N-channel JFET model and must raise."""
        with self.assertRaises(ValueError):
            transfer_current(self.IDSS, self.VP, 0.5)


class TransferCurveTest(unittest.TestCase):

    IDSS = 8.0
    VP = -4.0

    def test_curve_has_requested_number_of_points(self):
        vgs, cur = transfer_curve(self.IDSS, self.VP, self.VP, 0.0, 101)
        self.assertEqual(len(vgs), 101)
        self.assertEqual(len(cur), 101)

    def test_curve_starts_at_vp_with_zero_current(self):
        vgs, cur = transfer_curve(self.IDSS, self.VP, self.VP, 0.0, 101)
        self.assertAlmostEqual(vgs[0], self.VP, places=9)
        self.assertAlmostEqual(cur[0], 0.0, places=9)

    def test_curve_ends_at_zero_vgs_with_idss(self):
        vgs, cur = transfer_curve(self.IDSS, self.VP, self.VP, 0.0, 101)
        self.assertAlmostEqual(vgs[-1], 0.0, places=9)
        self.assertAlmostEqual(cur[-1], self.IDSS, places=9)

    def test_curve_matches_analytic_value_at_minus_two_volts(self):
        vgs, cur = transfer_curve(self.IDSS, self.VP, self.VP, 0.0, 101)
        index = min(range(len(vgs)), key=lambda i: abs(vgs[i] - (-2.0)))
        self.assertAlmostEqual(cur[index], 2.0, places=6)

    def test_curve_is_monotonic_increasing(self):
        _, cur = transfer_curve(self.IDSS, self.VP, self.VP, 0.0, 101)
        self.assertTrue(all(b >= a for a, b in zip(cur, cur[1:])))

    def test_curve_rejects_fewer_than_two_points(self):
        with self.assertRaises(ValueError):
            transfer_curve(self.IDSS, self.VP, self.VP, 0.0, 1)


if __name__ == "__main__":
    unittest.main()

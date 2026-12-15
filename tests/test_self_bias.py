"""Tests for the DC self-bias Q-point solver (Step 6)."""

import unittest

from src.jfet_model import transfer_current
from src.self_bias import (
    CUTOFF,
    NO_PHYSICAL_ROOT,
    SATURATION_FAIL,
    VALID,
    check_region,
    solve_q_point,
)


class SolveQPointTest(unittest.TestCase):

    def test_j4_normal_bias_returns_valid_q_point(self):
        """J4: VDD=15, RD=2k, RS=1k, IDSS=8 mA, VP=-4 V -> IDQ=2, VGSQ=-2, VDSQ=9."""
        q = solve_q_point(vdd_v=15.0, rd_kohm=2.0, rs_kohm=1.0, idss_ma=8.0, vp_v=-4.0)
        self.assertAlmostEqual(q.idq_ma, 2.0, places=6)
        self.assertAlmostEqual(q.vgsq_v, -2.0, places=6)
        self.assertAlmostEqual(q.vdsq_v, 9.0, places=6)
        self.assertEqual(q.status, VALID)

    def test_j4_rejects_the_non_physical_root(self):
        """The 8 mA root would need VGS = -8 V, beyond VP = -4 V, so it must not win."""
        q = solve_q_point(vdd_v=15.0, rd_kohm=2.0, rs_kohm=1.0, idss_ma=8.0, vp_v=-4.0)
        self.assertNotAlmostEqual(q.idq_ma, 8.0, places=3)

    def test_j4_q_point_is_self_consistent(self):
        """VGSQ = -IDQ*RS and IDQ must lie on the transfer curve."""
        q = solve_q_point(vdd_v=15.0, rd_kohm=2.0, rs_kohm=1.0, idss_ma=8.0, vp_v=-4.0)
        self.assertAlmostEqual(q.vgsq_v, -q.idq_ma * 1.0, places=9)
        self.assertAlmostEqual(
            q.idq_ma, transfer_current(8.0, -4.0, q.vgsq_v), places=9
        )

    def test_j5_low_vdd_reports_saturation_failure(self):
        """J5: VDD=6 V gives VDS=0 V < VGS-VP=2 V, so it must not report success."""
        q = solve_q_point(vdd_v=6.0, rd_kohm=2.0, rs_kohm=1.0, idss_ma=8.0, vp_v=-4.0)
        self.assertAlmostEqual(q.vdsq_v, 0.0, places=6)
        self.assertEqual(q.status, SATURATION_FAIL)
        self.assertTrue(q.message)

    def test_invalid_input_is_rejected_before_solving(self):
        """A positive VP is not an N-channel JFET."""
        with self.assertRaises(ValueError):
            solve_q_point(vdd_v=15.0, rd_kohm=2.0, rs_kohm=1.0, idss_ma=8.0, vp_v=4.0)


class CheckRegionTest(unittest.TestCase):

    def test_saturation_holds_when_vds_at_least_vgs_minus_vp(self):
        self.assertEqual(check_region(2.0, -2.0, 9.0, -4.0), VALID)

    def test_saturation_boundary_is_inclusive(self):
        self.assertEqual(check_region(2.0, -2.0, 2.0, -4.0), VALID)

    def test_below_saturation_is_flagged(self):
        self.assertEqual(check_region(2.0, -2.0, 1.999, -4.0), SATURATION_FAIL)

    def test_zero_current_is_cutoff(self):
        self.assertEqual(check_region(0.0, -4.0, 5.0, -4.0), CUTOFF)

    def test_no_root_in_physical_range(self):
        self.assertEqual(check_region(float("nan"), float("nan"), float("nan"), -4.0), NO_PHYSICAL_ROOT)


if __name__ == "__main__":
    unittest.main()

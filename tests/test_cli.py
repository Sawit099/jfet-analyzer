"""End-to-end tests for the CLI contract (Step 5-7 cases)."""

import contextlib
import io
import unittest

from main import main


def run_cli(argv):
    """Run the CLI in-process and return (exit_code, stdout)."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = main(argv)
    return code, buffer.getvalue()


J4 = ["--idss", "8", "--vp", "-4", "--vdd", "15", "--rd", "2", "--rs", "1"]
J5 = ["--idss", "8", "--vp", "-4", "--vdd", "6", "--rd", "2", "--rs", "1"]


class CliSuccessTest(unittest.TestCase):

    def test_j4_prints_the_expected_q_point(self):
        code, out = run_cli(J4 + ["--no-plot"])
        self.assertEqual(code, 0)
        self.assertIn("IDQ = 2.000 mA", out)
        self.assertIn("VGSQ = -2.000 V", out)
        self.assertIn("VDSQ = 9.000 V", out)
        self.assertIn("VALID", out)

    def test_j5_low_vdd_reports_saturation_failure(self):
        code, out = run_cli(J5 + ["--no-plot"])
        self.assertEqual(code, 0)
        self.assertIn("SATURATION_FAIL", out)
        self.assertIn("VDSQ = 0.000 V", out)

    def test_transfer_table_covers_j1_to_j3(self):
        code, out = run_cli(
            J4 + ["--no-plot", "--points", "5"]
        )
        self.assertEqual(code, 0)
        # 5 points from -4 V to 0 V: -4, -3, -2, -1, 0
        self.assertIn("0.000", out)
        self.assertIn("2.000", out)
        self.assertIn("8.000", out)


class CliInvalidInputTest(unittest.TestCase):

    def test_positive_vp_reports_invalid_input_without_traceback(self):
        code, out = run_cli(
            ["--idss", "8", "--vp", "4", "--vdd", "15", "--rd", "2", "--rs", "1",
             "--no-plot"]
        )
        self.assertEqual(code, 2)
        self.assertIn("INVALID_INPUT", out)
        self.assertIn("VP", out)
        self.assertNotIn("Traceback", out)

    def test_zero_rs_reports_invalid_input(self):
        code, out = run_cli(
            ["--idss", "8", "--vp", "-4", "--vdd", "15", "--rd", "2", "--rs", "0",
             "--no-plot"]
        )
        self.assertEqual(code, 2)
        self.assertIn("INVALID_INPUT", out)
        self.assertIn("RS", out)

    def test_vgs_start_below_vp_reports_invalid_input(self):
        code, out = run_cli(J4 + ["--no-plot", "--vgs-start", "-5"])
        self.assertEqual(code, 2)
        self.assertIn("INVALID_INPUT", out)

    def test_single_point_is_rejected(self):
        code, out = run_cli(J4 + ["--no-plot", "--points", "1"])
        self.assertEqual(code, 2)
        self.assertIn("INVALID_INPUT", out)


if __name__ == "__main__":
    unittest.main()

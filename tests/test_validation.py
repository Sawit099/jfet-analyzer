"""Tests for input validation and the INVALID_INPUT status."""

import unittest

from src.validation import (
    ValidationError,
    validate_self_bias_params,
    validate_transfer_params,
)


class ValidateTransferParamsTest(unittest.TestCase):

    def valid(self, **overrides):
        params = dict(
            idss_ma=8.0, vp_v=-4.0, vgs_start_v=-4.0, vgs_stop_v=0.0, points=101
        )
        params.update(overrides)
        return params

    def test_accepts_the_documented_defaults(self):
        validate_transfer_params(**self.valid())

    def test_rejects_positive_vp(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(**self.valid(vp_v=4.0))

    def test_rejects_zero_vp(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(**self.valid(vp_v=0.0))

    def test_rejects_non_positive_idss(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(**self.valid(idss_ma=0.0))

    def test_rejects_start_below_vp(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(**self.valid(vgs_start_v=-5.0))

    def test_rejects_stop_above_zero(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(**self.valid(vgs_stop_v=1.0))

    def test_rejects_inverted_range(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(**self.valid(vgs_start_v=0.0, vgs_stop_v=-4.0))

    def test_rejects_single_point(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(**self.valid(points=1))

    def test_rejects_more_than_1000_points(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(**self.valid(points=1001))

    def test_error_message_names_the_offending_field(self):
        with self.assertRaises(ValidationError) as ctx:
            validate_transfer_params(**self.valid(vp_v=4.0))
        self.assertIn("VP", str(ctx.exception))


class ValidateSelfBiasParamsTest(unittest.TestCase):

    def valid(self, **overrides):
        params = dict(vdd_v=15.0, rd_kohm=2.0, rs_kohm=1.0, idss_ma=8.0, vp_v=-4.0)
        params.update(overrides)
        return params

    def test_accepts_the_j4_case(self):
        validate_self_bias_params(**self.valid())

    def test_rejects_non_positive_vdd(self):
        with self.assertRaises(ValidationError):
            validate_self_bias_params(**self.valid(vdd_v=0.0))

    def test_rejects_zero_rd(self):
        with self.assertRaises(ValidationError):
            validate_self_bias_params(**self.valid(rd_kohm=0.0))

    def test_rejects_zero_rs(self):
        with self.assertRaises(ValidationError):
            validate_self_bias_params(**self.valid(rs_kohm=0.0))

    def test_rejects_positive_vp(self):
        with self.assertRaises(ValidationError):
            validate_self_bias_params(**self.valid(vp_v=0.5))

    def test_rejects_non_positive_idss(self):
        with self.assertRaises(ValidationError):
            validate_self_bias_params(**self.valid(idss_ma=-1.0))


if __name__ == "__main__":
    unittest.main()

"""Input validation shared by the CLI and the calculation modules.

Every rule required by the design contract lives here so the `INVALID_INPUT`
status is produced from a single place.
"""

from __future__ import annotations

import math


class ValidationError(ValueError):
    """Raised when an input violates the documented contract."""


def _require_finite(name: str, value: float) -> None:
    if not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValidationError(f"{name} ต้องเป็นตัวเลขที่จำกัด (ได้รับ {value!r})")


def _require_positive(name: str, value: float, unit: str = "") -> None:
    _require_finite(name, value)
    if value <= 0:
        suffix = f" {unit}" if unit else ""
        raise ValidationError(f"{name} ต้องมากกว่า 0{suffix} (ได้รับ {value})")


def validate_transistor(idss_ma: float, vp_v: float) -> None:
    """IDSS > 0 and VP < 0 for an N-channel JFET."""
    _require_positive("IDSS", idss_ma, "mA")
    _require_finite("VP", vp_v)
    if vp_v >= 0:
        raise ValidationError(
            f"VP ต้องติดลบสำหรับ N-channel JFET (ได้รับ {vp_v} V)"
        )


def validate_transfer_params(
    idss_ma: float,
    vp_v: float,
    vgs_start_v: float,
    vgs_stop_v: float,
    points: int,
) -> None:
    """Validate IDSS, VP and the sampled VGS range."""
    validate_transistor(idss_ma, vp_v)
    _require_finite("VGS_start", vgs_start_v)
    _require_finite("VGS_stop", vgs_stop_v)
    if vgs_start_v < vp_v:
        raise ValidationError(
            f"VGS_start ต้องไม่ต่ำกว่า VP = {vp_v} V (ได้รับ {vgs_start_v} V)"
        )
    if vgs_stop_v > 0:
        raise ValidationError(
            f"VGS_stop ต้องไม่มากกว่า 0 V (ได้รับ {vgs_stop_v} V)"
        )
    if vgs_start_v >= vgs_stop_v:
        raise ValidationError(
            f"VGS_start ต้องน้อยกว่า VGS_stop (ได้รับ {vgs_start_v} และ {vgs_stop_v} V)"
        )
    if not isinstance(points, int) or isinstance(points, bool):
        raise ValidationError(f"points ต้องเป็นจำนวนเต็ม (ได้รับ {points!r})")
    if not 2 <= points <= 1000:
        raise ValidationError(f"points ต้องอยู่ระหว่าง 2 ถึง 1000 (ได้รับ {points})")


def validate_self_bias_params(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
) -> None:
    """Validate the self-bias circuit values."""
    validate_transistor(idss_ma, vp_v)
    _require_positive("VDD", vdd_v, "V")
    _require_positive("RD", rd_kohm, "kΩ")
    _require_positive("RS", rs_kohm, "kΩ")

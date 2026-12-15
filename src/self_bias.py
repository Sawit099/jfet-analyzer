"""DC self-bias Q-point solver for an N-channel JFET.

Units: currents in mA, voltages in V, resistances in kOhm.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from src.validation import validate_self_bias_params

VALID = "VALID"
CUTOFF = "CUTOFF"
SATURATION_FAIL = "SATURATION_FAIL"
NO_PHYSICAL_ROOT = "NO_PHYSICAL_ROOT"
INVALID_INPUT = "INVALID_INPUT"

_MESSAGES = {
    VALID: "จุดทำงานอยู่ในย่าน Saturation",
    CUTOFF: "JFET อยู่ในย่าน Cutoff (ID = 0 mA)",
    SATURATION_FAIL: "VDS ต่ำกว่า VGS - VP แบบจำลอง Shockley ใช้ไม่ได้ในย่านนี้",
    NO_PHYSICAL_ROOT: "ไม่พบรากที่อยู่ในช่วง VP ≤ VGS ≤ 0",
    INVALID_INPUT: "ค่าอินพุตไม่ถูกต้อง",
}

_TOL = 1e-9


@dataclass(frozen=True)
class QPoint:
    """Result of a self-bias calculation."""

    idq_ma: float
    vgsq_v: float
    vdsq_v: float
    status: str
    message: str


def check_region(idq_ma: float, vgsq_v: float, vdsq_v: float, vp_v: float) -> str:
    """Classify the operating region from IDQ, VGSQ and VDSQ."""
    if not all(math.isfinite(value) for value in (idq_ma, vgsq_v, vdsq_v)):
        return NO_PHYSICAL_ROOT
    if idq_ma <= _TOL:
        return CUTOFF
    if vdsq_v < (vgsq_v - vp_v) - _TOL:
        return SATURATION_FAIL
    return VALID


def solve_q_point(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
) -> QPoint:
    """Solve VGS = -ID*RS together with the Shockley equation.

    Returns the root that satisfies VP <= VGS <= 0. When no root is physical
    the returned Q-point carries NaNs and status ``NO_PHYSICAL_ROOT``.
    """
    validate_self_bias_params(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v)

    # ID = IDSS*(1 + ID*RS/VP)^2  ->  a*ID^2 + b*ID + c = 0
    a = idss_ma * (rs_kohm / vp_v) ** 2
    b = 2.0 * idss_ma * (rs_kohm / vp_v) - 1.0
    c = idss_ma
    discriminant = b * b - 4.0 * a * c

    roots: list[float] = []
    if discriminant >= 0:
        sqrt_d = math.sqrt(discriminant)
        roots = [(-b + sqrt_d) / (2.0 * a), (-b - sqrt_d) / (2.0 * a)]

    for idq in roots:
        if not math.isfinite(idq) or idq < -_TOL:
            continue
        vgsq = -idq * rs_kohm
        if vp_v - _TOL <= vgsq <= 0.0 + _TOL:
            vdsq = vdd_v - idq * (rd_kohm + rs_kohm)
            status = check_region(idq, vgsq, vdsq, vp_v)
            return QPoint(idq, vgsq, vdsq, status, _MESSAGES[status])

    nan = float("nan")
    return QPoint(nan, nan, nan, NO_PHYSICAL_ROOT, _MESSAGES[NO_PHYSICAL_ROOT])

"""Shockley transfer model for an N-channel JFET (DC only).

All currents are in mA, all voltages in V, and resistances are handled by the
caller in kOhm so that mA * kOhm = V stays consistent.
"""

from __future__ import annotations


def transfer_current(idss_ma: float, vp_v: float, vgs_v: float) -> float:
    """Return ID (mA) for a given VGS (V).

    ``ID = IDSS * (1 - VGS / VP) ** 2`` is only valid for ``VP <= VGS <= 0``.
    Below pinch-off the current is clamped to zero; a positive VGS is outside
    the N-channel JFET model and raises ``ValueError``.
    """
    if vgs_v > 0:
        raise ValueError(f"VGS ต้องไม่มากกว่า 0 V (ได้รับ {vgs_v} V)")
    if vgs_v <= vp_v:
        return 0.0
    ratio = 1.0 - vgs_v / vp_v
    return idss_ma * ratio * ratio


def transfer_curve(
    idss_ma: float,
    vp_v: float,
    vgs_start_v: float,
    vgs_stop_v: float,
    points: int,
) -> tuple[list[float], list[float]]:
    """Return (VGS list, ID list) sampled evenly from start to stop."""
    if points < 2:
        raise ValueError(f"จำนวนจุดต้องมีอย่างน้อย 2 จุด (ได้รับ {points})")
    step = (vgs_stop_v - vgs_start_v) / (points - 1)
    vgs_values = [vgs_start_v + step * index for index in range(points)]
    currents = [transfer_current(idss_ma, vp_v, vgs) for vgs in vgs_values]
    return vgs_values, currents

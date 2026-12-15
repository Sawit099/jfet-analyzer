"""Matplotlib rendering of the Shockley transfer characteristic."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless rendering so the CLI works on any machine

import matplotlib.pyplot as plt  # noqa: E402  (must follow matplotlib.use)

from src.jfet_model import transfer_curve  # noqa: E402


def plot_transfer_curve(
    idss_ma: float,
    vp_v: float,
    vgs_start_v: float,
    vgs_stop_v: float,
    points: int,
    out_path: str | Path,
    q_point=None,
) -> Path:
    """Plot ID (mA) against VGS (V) and save it as a PNG file."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    vgs_values, currents = transfer_curve(
        idss_ma, vp_v, vgs_start_v, vgs_stop_v, points
    )

    figure, axes = plt.subplots(figsize=(7.5, 4.8))
    axes.plot(
        vgs_values,
        currents,
        color="#1f6feb",
        linewidth=2.0,
        label=f"Shockley: IDSS = {idss_ma:.3f} mA, VP = {vp_v:.3f} V",
    )

    if q_point is not None and math.isfinite(q_point.idq_ma):
        axes.plot(
            [q_point.vgsq_v],
            [q_point.idq_ma],
            marker="o",
            markersize=7,
            color="#d1242f",
            linestyle="none",
            label=(
                f"Q-point: IDQ = {q_point.idq_ma:.3f} mA, "
                f"VGSQ = {q_point.vgsq_v:.3f} V ({q_point.status})"
            ),
        )
        axes.annotate(
            f"VDSQ = {q_point.vdsq_v:.3f} V",
            xy=(q_point.vgsq_v, q_point.idq_ma),
            xytext=(12, 12),
            textcoords="offset points",
            fontsize=9,
        )

    axes.set_xlabel("VGS (V)")
    axes.set_ylabel("ID (mA)")
    axes.set_title("N-channel JFET Transfer Characteristic")
    axes.grid(True, alpha=0.3)
    axes.legend(loc="lower right", fontsize=9)
    figure.tight_layout()
    figure.savefig(out, dpi=150)
    plt.close(figure)

    return out

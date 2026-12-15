"""CLI entry point for the N-channel JFET transfer and self-bias analyzer.

Example:
    python main.py --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.jfet_model import transfer_curve
from src.self_bias import INVALID_INPUT, solve_q_point
from src.validation import (
    ValidationError,
    validate_self_bias_params,
    validate_transfer_params,
)

DEFAULT_OUT = "outputs/transfer_curve.png"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="วิเคราะห์ Transfer Curve และ DC Self-Bias Q-Point ของ N-channel JFET"
    )
    parser.add_argument("--idss", type=float, required=True, help="IDSS (mA)")
    parser.add_argument("--vp", type=float, required=True, help="VP (V) ต้องติดลบ")
    parser.add_argument("--vdd", type=float, required=True, help="VDD (V)")
    parser.add_argument("--rd", type=float, required=True, help="RD (kΩ)")
    parser.add_argument("--rs", type=float, required=True, help="RS (kΩ)")
    parser.add_argument(
        "--vgs-start", type=float, default=None, help="VGS เริ่มต้น (V), ค่าเริ่มต้น = VP"
    )
    parser.add_argument(
        "--vgs-stop", type=float, default=None, help="VGS สิ้นสุด (V), ค่าเริ่มต้น = 0"
    )
    parser.add_argument(
        "--points", type=int, default=101, help="จำนวนจุดบนกราฟ (2-1000)"
    )
    parser.add_argument(
        "--out", default=DEFAULT_OUT, help=f"ไฟล์กราฟ (ค่าเริ่มต้น {DEFAULT_OUT})"
    )
    parser.add_argument("--no-plot", action="store_true", help="ไม่บันทึกกราฟ")
    return parser


def format_transfer_table(vgs_values: list[float], currents: list[float]) -> str:
    lines = ["VGS (V)    ID (mA)", "--------   --------"]
    for vgs, current in zip(vgs_values, currents):
        lines.append(f"{vgs:8.3f}   {current:8.3f}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    vgs_start = args.vp if args.vgs_start is None else args.vgs_start
    vgs_stop = 0.0 if args.vgs_stop is None else args.vgs_stop

    try:
        validate_transfer_params(args.idss, args.vp, vgs_start, vgs_stop, args.points)
        validate_self_bias_params(args.vdd, args.rd, args.rs, args.idss, args.vp)
    except ValidationError as error:
        print(f"สถานะ: {INVALID_INPUT} — {error}")
        return 2

    vgs_values, currents = transfer_curve(
        args.idss, args.vp, vgs_start, vgs_stop, args.points
    )

    print("=== Transfer Characteristic (Shockley) ===")
    print(f"IDSS = {args.idss:.3f} mA")
    print(f"VP = {args.vp:.3f} V")
    print(format_transfer_table(vgs_values, currents))

    q_point = solve_q_point(args.vdd, args.rd, args.rs, args.idss, args.vp)

    print()
    print("=== Self-Bias Q-Point ===")
    print(f"VDD = {args.vdd:.3f} V")
    print(f"RD = {args.rd:.3f} kΩ")
    print(f"RS = {args.rs:.3f} kΩ")
    print(f"IDQ = {q_point.idq_ma:.3f} mA")
    print(f"VGSQ = {q_point.vgsq_v:.3f} V")
    print(f"VDSQ = {q_point.vdsq_v:.3f} V")
    print(f"สถานะ: {q_point.status} — {q_point.message}")

    if not args.no_plot:
        from src.plotting import plot_transfer_curve

        path = plot_transfer_curve(
            args.idss,
            args.vp,
            vgs_start,
            vgs_stop,
            args.points,
            Path(args.out),
            q_point=q_point,
        )
        print(f"บันทึกกราฟ: {path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

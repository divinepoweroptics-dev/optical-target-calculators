#!/usr/bin/env python3
"""USAF 1951 resolution & camera calibration target sizing calculator.

MIT License
Reference guide: https://photo-reticle.com/en/resources/usaf-1951-resolution-reading.html
Maintained by TL OPTIK (https://photo-reticle.com/).
Zero external dependencies (Python 3 standard library only).
"""

from __future__ import annotations

import argparse
import math
import sys
from typing import Tuple


def usaf_lp_per_mm(group: int, element: int) -> float:
    """Return spatial frequency in line pairs per millimeter (lp/mm)."""
    if not (1 <= element <= 6):
        raise ValueError(f"Element must be between 1 and 6, got {element}")
    return float(2 ** (group + (element - 1) / 6.0))


def usaf_metrics(group: int, element: int) -> Tuple[float, float, float]:
    """Return (lp_per_mm, bar_width_um, period_um) for a USAF 1951 pair."""
    lp_mm = usaf_lp_per_mm(group, element)
    bar_um = 500.0 / lp_mm
    period_um = 1000.0 / lp_mm
    return lp_mm, bar_um, period_um


def nearest_group_element(line_width_um: float) -> Tuple[int, int, float, float, float]:
    """Reverse-lookup nearest USAF 1951 (group, element) for a single bar width in um."""
    if line_width_um <= 0:
        raise ValueError(f"line_width_um must be positive, got {line_width_um}")
    target_lp_mm = 500.0 / line_width_um
    raw_steps = round(6.0 * math.log2(target_lp_mm))
    group = raw_steps // 6
    element = (raw_steps % 6) + 1
    lp_mm, bar_um, period_um = usaf_metrics(group, element)
    return group, element, lp_mm, bar_um, period_um


def recommend_calibration_active_area(fov_spec: str) -> Tuple[float, float, float, float, float, float]:
    """Return guideline active pattern dimensions covering 65%-85% of a rectangular FOV (mm)."""
    cleaned = fov_spec.lower().replace("mm", "").replace("*", "x").replace("×", "x").strip()
    parts = [p.strip() for p in cleaned.split("x") if p.strip()]
    if len(parts) == 1:
        w = h = float(parts[0])
    elif len(parts) == 2:
        w, h = float(parts[0]), float(parts[1])
    else:
        raise ValueError(f"Invalid --fov-mm format '{fov_spec}'. Use WxH (e.g. 120x90) or single side.")
    if w <= 0 or h <= 0:
        raise ValueError("FOV dimensions must be positive.")
    return w, h, w * 0.65, h * 0.65, w * 0.85, h * 0.85


def print_table(min_group: int = -2, max_group: int = 7) -> None:
    print(f"{'Group':>5} {'Elem':>5} {'lp/mm':>12} {'Bar (um)':>12} {'Period (um)':>12}")
    print("-" * 50)
    for g in range(min_group, max_group + 1):
        for e in range(1, 7):
            lp_mm, bar_um, period_um = usaf_metrics(g, e)
            print(f"{g:>5d} {e:>5d} {lp_mm:>12.2f} {bar_um:>12.2f} {period_um:>12.2f}")


def run_self_test() -> None:
    lp_01, bar_01, per_01 = usaf_metrics(0, 1)
    assert math.isclose(lp_01, 1.0, rel_tol=1e-9), lp_01
    assert math.isclose(bar_01, 500.0, rel_tol=1e-9), bar_01
    assert math.isclose(per_01, 1000.0, rel_tol=1e-9), per_01

    lp_m21, bar_m21, _ = usaf_metrics(-2, 1)
    assert math.isclose(lp_m21, 0.25, rel_tol=1e-9), lp_m21
    assert math.isclose(bar_m21, 2000.0, rel_tol=1e-9), bar_m21

    lp_76, bar_76, per_76 = usaf_metrics(7, 6)
    assert math.isclose(lp_76, 228.070068, rel_tol=1e-5), lp_76
    assert math.isclose(bar_76, 2.192309, rel_tol=1e-5), bar_76
    assert math.isclose(per_76, 4.384617, rel_tol=1e-5), per_76

    g, e, lp_r, bar_r, _ = nearest_group_element(2.1923)
    assert (g, e) == (7, 6), (g, e, lp_r, bar_r)

    g2, e2, lp_r2, bar_r2, _ = nearest_group_element(5.0)
    assert (g2, e2) == (6, 5), (g2, e2, lp_r2, bar_r2)
    assert math.isclose(lp_r2, 101.593667, rel_tol=1e-5), lp_r2
    assert math.isclose(bar_r2, 4.921567, rel_tol=1e-5), bar_r2

    w, h, mw, mh, xw, xh = recommend_calibration_active_area("120x90")
    assert (w, h) == (120.0, 90.0)
    assert math.isclose(mw, 78.0) and math.isclose(mh, 58.5)
    assert math.isclose(xw, 102.0) and math.isclose(xh, 76.5)

    print("SELF_TEST_OK")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="USAF 1951 resolution & camera calibration target sizing calculator (TL OPTIK)."
    )
    parser.add_argument("--group", type=int, help="USAF 1951 group number (e.g. -2 to 9)")
    parser.add_argument("--element", type=int, help="USAF 1951 element number (1 to 6)")
    parser.add_argument(
        "--line-width-um",
        type=float,
        help="Reverse-lookup nearest Group/Element for a single bar width in micrometers",
    )
    parser.add_argument(
        "--fov-mm",
        type=str,
        help="Camera FOV in mm (e.g. 120x90) to estimate recommended active pattern area (65%-85% guideline)",
    )
    parser.add_argument("--table", action="store_true", help="Print USAF 1951 Group -2 to Group 7 lookup table")
    parser.add_argument("--self-test", action="store_true", help="Run built-in formula assertions")
    args = parser.parse_args(argv)

    if args.self_test:
        run_self_test()
        return 0

    did_work = False

    if args.group is not None or args.element is not None:
        if args.group is None or args.element is None:
            parser.error("Provide both --group and --element together.")
        lp_mm, bar_um, period_um = usaf_metrics(args.group, args.element)
        print(
            f"USAF 1951 Group {args.group}, Element {args.element}: "
            f"{lp_mm:.2f} lp/mm | bar width {bar_um:.2f} µm | period {period_um:.2f} µm"
        )
        print("Guide: https://photo-reticle.com/en/resources/usaf-1951-resolution-reading.html")
        did_work = True

    if args.line_width_um is not None:
        g, e, lp_mm, bar_um, period_um = nearest_group_element(args.line_width_um)
        print(
            f"Nearest to {args.line_width_um:.2f} µm bar width: "
            f"Group {g}, Element {e} ({lp_mm:.2f} lp/mm | bar {bar_um:.2f} µm | period {period_um:.2f} µm)"
        )
        print("Targets: https://photo-reticle.com/en/products/usaf-1951-resolution-targets.html")
        did_work = True

    if args.fov_mm is not None:
        w, h, min_w, min_h, max_w, max_h = recommend_calibration_active_area(args.fov_mm)
        print(
            f"FOV {w:.1f} x {h:.1f} mm -> guideline active pattern area: "
            f"{min_w:.1f} x {min_h:.1f} mm (65%) to {max_w:.1f} x {max_h:.1f} mm (85%)"
        )
        print("Note: Leave blank border margin around the active area for mounting and full corner detection.")
        print("Guide: https://photo-reticle.com/en/resources/checkerboard-camera-calibration.html")
        did_work = True

    if args.table:
        print_table()
        did_work = True

    if not did_work:
        parser.print_help()
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

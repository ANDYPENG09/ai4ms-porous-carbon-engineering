"""Window sensitivity for the Zn polymer in Zenodo 15525104 v1."""
import argparse
import csv
import json
import math
from pathlib import Path

from bet_analysis import bet

DATA = Path(__file__).with_name("adsorption.csv")
SAMPLE = "Zn_polymer"
RUN = "Zn_polymer-Portref"


def read_adsorption(path=DATA):
    """Read only the ten positive-pressure ADS rows through p/p0 = 0.30."""
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        rows = list(reader)
    if header != "sample_id measurement_id adsorptive branch source_line p_rel v_cm3_g_stp".split():
        raise ValueError("Unexpected columns or uptake basis")
    if len(rows) != 10:
        raise ValueError("Expected CSV source lines 46–55")
    points = []
    for line, row in enumerate(rows, 46):
        if len(row) != 7 or row[:5] != [SAMPLE, RUN, "N2", "adsorption", str(line)]:
            raise ValueError(f"Incorrect identity, gas, branch or source line at {line}")
        p, v = map(float, row[5:])
        if not (0 < p <= 0.30 and math.isfinite(v) and v > 0):
            raise ValueError(f"Invalid pressure or uptake at {line}")
        if points and p <= points[-1][0]:
            raise ValueError("Expected increasing ADS pressures")
        points.append((p, v))
    return points


def check_window(points, first_line):
    """Interpolate pressure only for the consistency check, never for the fit."""
    fit = bet(points, low=points[0][0], high=points[-1][0])
    vm, predicted = fit["Vm_cm3_stp_g"], fit["monolayer_p_rel"]
    rising = all(v * (1-p) < w * (1-q)
                 for (p, v), (q, w) in zip(points, points[1:]))
    read = error = None
    if rising and vm is not None:
        for (p, v), (q, w) in zip(points, points[1:]):
            if v <= vm <= w:
                read = p + (q-p) * (vm-v) / (w-v)
                break
    if read is not None and predicted is not None:
        error = abs(predicted - read) / read
    consistent = (fit["fit_status"] != "FAIL" and rising
                  and error is not None and error <= 0.20
                  and points[0][0] <= predicted <= points[-1][0])
    return dict(fit, source_lines=[first_line, first_line + len(points) - 1],
                rising=rising, p_at_vm=read, relative_error=error, consistent=consistent)


def summarize(points, include_windows=False):
    windows = [check_window(points[i:j], 46+i)
               for i in range(len(points)) for j in range(i+5, len(points)+1)]
    baseline = bet(points)
    fixed = next((w for w in windows if w["pressure_points"] == baseline["pressure_points"]), None)
    if fixed is None:
        raise ValueError("Expected at least five points in the fixed window")
    valid = [w for w in windows if w["consistent"]]
    areas = [w["S_m2_g"] for w in valid]
    ranked = [w for w in windows if w["R2"] is not None]
    result = {
        "measurement_id": RUN, "sample_id": SAMPLE,
        "fixed_0.05_to_0.30": fixed,
        "highest_R2": max(ranked, key=lambda w: w["R2"], default=None),
        "windows_tested": len(windows), "consistent": len(valid),
        "consistent_without_tool_warnings": sum(w["fit_status"] == "PASS" for w in valid),
        "consistent_area_range_m2_g": [min(areas), max(areas)] if areas else None,
    }
    if include_windows:
        result["windows"] = windows
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--windows", action="store_true", help="show all contiguous fits")
    parser.add_argument("--source-dir", type=Path, help="verify local BET.zip and XRD.zip")
    parser.add_argument("--converter", type=Path, help="also round-trip XY using pinned HTML and Node")
    args = parser.parse_args()
    if args.converter and not args.source_dir:
        parser.error("--converter requires --source-dir")
    try:
        points = read_adsorption()
        report = {"doi": "10.5281/zenodo.15525104", "bet": summarize(points, args.windows)}
        if args.source_dir:
            from .verify import verify
            report["source_check"] = verify(args.source_dir, points, args.converter)
        print(json.dumps(report, indent=2, allow_nan=False))
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

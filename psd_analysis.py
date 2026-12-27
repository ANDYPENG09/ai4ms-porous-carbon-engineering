"""Extract features from standardized instrument PSD exports, without interpolation."""
import argparse
import csv
import json
import math
from collections import defaultdict


def summarize(points, basis="dVdD"):
    """points: (width_or_diameter_nm, cumulative_cm3_g, differential).
    Missing cumulative/differential values are None. Never mix model geometries.
    """
    if basis not in {"dVdD", "dVdlog10D", "none"}:
        raise ValueError("Unsupported differential basis")
    pts = sorted(points, key=lambda point: point[0])
    if len(pts) < 2 or any(not math.isfinite(p[0]) or p[0] <= 0 for p in pts):
        raise ValueError("Need at least two positive finite pore coordinates")
    if len({p[0] for p in pts}) != len(pts):
        raise ValueError("Duplicate pore coordinates")
    for _, cv, dv in pts:
        if any(v is not None and (not math.isfinite(v) or v < 0) for v in (cv, dv)):
            raise ValueError("Negative or nonfinite PSD value")
    flags = []
    cum = [p[1] for p in pts]
    complete_cum = all(v is not None for v in cum)
    if complete_cum and any(b < a for a, b in zip(cum, cum[1:])):
        flags.append("nonmonotonic_cumulative")
    total = cum[-1] if complete_cum and not flags else None
    diff = [p[2] for p in pts]
    complete_diff = basis != "none" and all(v is not None for v in diff)
    integrated = peak = None
    if complete_diff:
        grid = [math.log10(p[0]) if basis == "dVdlog10D" else p[0] for p in pts]
        integrated = sum((b-a)*(u+v)/2 for a,b,u,v in zip(grid,grid[1:],diff,diff[1:]))
        peak = pts[max(range(len(pts)), key=lambda i: diff[i])][0] if max(diff)>0 else None
    # Compare differential integral to the increment over the same measured grid,
    # not to the terminal cumulative value (which may include a first-bin mass).
    span = cum[-1] - cum[0] if total is not None else None
    delta = (integrated-span)/span*100 if integrated is not None and span and span>0 else None
    if (delta is not None and abs(delta)>5) or (span == 0 and integrated is not None and integrated > 0):
        flags.append("differential_cumulative_mismatch")
    # Bounds rather than invented values at unmeasured thresholds.
    bounds = {}
    for cut in (2.0, 5.0, 10.0, 50.0):
        lower = [p for p in pts if p[0]<=cut]
        upper = [p for p in pts if p[0]>=cut]
        bounds[str(cut)] = {"lower_point": list(lower[-1][:2]) if total is not None and lower else None,
                            "upper_point": list(upper[0][:2]) if total is not None and upper else None}
    if not complete_cum:
        flags.append("missing_cumulative")
    if not complete_diff:
        flags.append("missing_or_unsupported_differential")
    return {"n_points":len(pts), "range_nm":[pts[0][0],pts[-1][0]],
            "cumulative_terminal_cm3_g":total, "cumulative_grid_span_cm3_g":span,
            "differential_grid_integral_cm3_g":integrated,
            "integral_vs_span_pct":delta, "peak_nm":peak,
            "cumulative_threshold_brackets":bounds, "flags":flags}


def analyze(path):
    groups = defaultdict(list)
    identity = ("measurement_id","model","branch","geometry","coordinate_kind","differential_basis")
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = csv.DictReader(f)
        fields = rows.fieldnames or []
        required = {*identity, "pore_nm", "cumulative_cm3_g", "differential"}
        if not required.issubset(fields) or len(set(fields)) != len(fields):
            raise ValueError("Missing or duplicate PSD columns")
        for row in rows:
            if None in row or any(row[k] is None for k in required):
                raise ValueError(f"Malformed PSD row at line {rows.line_num}")
            key = tuple(row[k].strip() for k in identity)
            if any(not x for x in key):
                raise ValueError("Missing PSD identity or method field")
            def optional(k):
                v = row[k].strip()
                return float(v) if v else None
            groups[key].append((float(row["pore_nm"]), optional("cumulative_cm3_g"), optional("differential")))
    return [dict(zip(identity, key), **summarize(pts,key[-1])) for key,pts in sorted(groups.items())]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv")
    try:
        print(json.dumps(analyze(p.parse_args().csv),indent=2,allow_nan=False))
    except (OSError, ValueError, csv.Error) as error:
        p.error(str(error))

"""Conservative identity gates and matched-step isotherm diagnostics."""
import math
from statistics import mean, stdev


def mapping_gate(status, evidence, report_measurement_id, target_sample_id):
    """Similarity is never identity. Confirmed joins require recorded evidence."""
    if status not in {"confirmed", "candidate", "rejected", "unknown"}:
        raise ValueError("Unknown mapping status")
    return bool(status=="confirmed" and evidence.strip() and report_measurement_id.strip()
                and target_sample_id.strip())


def compare_matched_steps(reference, candidate, max_pressure_difference=0.003):
    """Input maps step ID -> (actual P/P0, uptake cm3 STP/g).
    One branch at a time, matched explicitly by step; no interpolation.
    Zero/negative uptake excluded from ratio and fit with reason.
    """
    if not math.isfinite(max_pressure_difference) or max_pressure_difference<0:
        raise ValueError("Invalid pressure tolerance")
    pairs, excluded = [], []
    for key in sorted(reference.keys() | candidate.keys()):
        if key not in reference or key not in candidate:
            excluded.append((key,"unmatched_step"))
            continue
        p,x=reference[key]
        q,y=candidate[key]
        if not all(math.isfinite(v) for v in (p,q,x,y)) or not (0<p<1 and 0<q<1):
            excluded.append((key,"invalid_measurement"))
        elif abs(p-q)>max_pressure_difference:
            excluded.append((key,"pressure_mismatch"))
        elif x<=0 or y<=0:
            excluded.append((key,"nonpositive_uptake"))
        else:
            pairs.append({"step":key,"p_reference":p,"p_candidate":q,"delta_p":q-p,
                          "reference_uptake":x,"candidate_uptake":y,"ratio":y/x})
    if len(pairs)<2:
        return {"n":len(pairs),"pairs":pairs,"excluded":excluded,"status":"INSUFFICIENT"}
    xs=[r["reference_uptake"] for r in pairs]
    ys=[r["candidate_uptake"] for r in pairs]
    ratios=[r["ratio"] for r in pairs]
    xm,ym=mean(xs),mean(ys)
    sy=sum((y-ym)**2 for y in ys)
    sx=sum((x-xm)**2 for x in xs)
    def model(k,b):
        residuals=[y-k*x-b for x,y in zip(xs,ys)]
        sse=sum(e*e for e in residuals)
        return {"k":k,"intercept":b,"centered_R2":1-sse/sy if sy else None,
                "RMSE_cm3_stp_g":math.sqrt(sse/len(xs)),"residuals":residuals}
    k=sum(x*y for x,y in zip(xs,ys))/sum(x*x for x in xs)
    a=sum((x-xm)*(y-ym) for x,y in zip(xs,ys))/sx if sx else None
    return {"n":len(pairs),"pairs":pairs,"excluded":excluded,"ratio_mean":mean(ratios),
            "ratio_sd":stdev(ratios),"ratio_cv_pct":100*stdev(ratios)/mean(ratios),
            "multiplicative":model(k,0),"affine":model(a,ym-a*xm) if a is not None else None,
            "status":"DIAGNOSTIC_ONLY"}


def specific_activity_mA_cm2(ma_A_mg_Pt, ecsa_m2_g_Pt):
    """Unit check only; input units must be verified independently."""
    if not math.isfinite(ma_A_mg_Pt) or not math.isfinite(ecsa_m2_g_Pt) or ecsa_m2_g_Pt<=0:
        raise ValueError("Invalid activity or ECSA")
    return 100*ma_A_mg_Pt/ecsa_m2_g_Pt

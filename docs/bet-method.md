# BET calculation and quality checks

The migrated prototype processes standardized nitrogen isotherm CSVs. Each row has `measurement_id,branch,p_rel,v_cm3_g_stp`. Branch is `adsorption` or `desorption`. Relative pressure is dimensionless and uptake is in cm³(STP)/g. Confirm that the specific uptake, adsorptive and STP convention match before using the conversion factors.

```bash
python bet_analysis.py examples/synthetic_isotherm.csv
python -m unittest -v test_bet_analysis
```

## Implemented

- Fit actual adsorption points in the fixed range `0.05 ≤ P/P₀ ≤ 0.30` by ordinary least squares. Require at least three distinct pressures and record the fitted points.
- Calculate slope, intercept, monolayer uptake, apparent BET area, BET constant C and R² with the prototype's nitrogen conversion factors.
- Flag physically invalid fits and apply screening flags for low C, low R², nonmonotonic uptake × (1 − P/P₀), and calculated monolayer pressure outside the measured fit range. The C and R² thresholds are prototype screening settings. A numerical area on a failed fit is diagnostic only.
- Report liquid-equivalent uptake at an exact, unique, measured adsorption point with `P/P₀ = 0.95`, even if the low-pressure fit fails. The field stays null if that pressure is absent or ambiguous. The accompanying `4V/S` equivalent diameter requires both that uptake and a usable fit.

The fixed-window calculation provides a reproducible comparison baseline. Its checks cover only part of BET consistency assessment. A fixed window can fail for strongly microporous carbons, and apparent BET area should be interpreted with the isotherm shape and chosen fit window. [IUPAC physisorption technical report](https://doi.org/10.1515/pac-2014-1117)

## Planned measurement reconciliation

Preserve the isotherm, instrument report and PSD export under the actual measurement ID. Record the sample, instrument, mass, degassing and units alongside file references or hashes. Cross-check measurement identifiers and pressure/uptake points before combining exports. Assess a uniform uptake scaling difference together with sample preparation and the instrument's normalization record.

Store the fixed-window fit, the instrument-reported fit or actual reported points, and any future consistency-selected fit as distinct results. Keep the method, selected points, units, fit diagnostics and quality status with each result. Record the adsorption model, branch, pore geometry and distribution basis for each PSD result. An adsorption-model pore width and a BJH pore diameter carry different definitions. [PSD integration checks](research-cases.md#psd-method) work on standardized exports. [BET measurement template](../data/templates/bet_measurements.csv)

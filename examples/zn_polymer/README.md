# Zinc polymer | BET window choice and powder XRD export

**Keep the BET area provisional.** Of 21 windows tested in this N₂ run, the one with the highest R² misses the monolayer. The repository's fixed window gives **34.47 m²/g** with two warnings. Depending on the window, the same measurements support a spread of 30.48–35.85 m²/g under the consistency checks below. At fixed metal content, an areal density proportional to 1/area would vary by a factor of 1.176 across those endpoints. A comparison based on a single area would need the original fit interval and STP definition.

**Keep all 3,750 diffraction points.** Cutting the export at the nominal stop would drop 14 recorded rows. The exported intensity is consistent with counts per second. Treating it as counts would introduce a factor of 229.2 before rounding.

## Reproduce

From the repository root, use Python 3.10+ with the standard library. The [ten adsorption points](adsorption.csv) are enough for all the fits. Tests independently solve the normal equations with decimal arithmetic.

```sh
python3 -m examples.zn_polymer.replay
python3 -m examples.zn_polymer.replay --windows
python3 -m unittest -v test_zn_polymer
```

To check against the deposit, put [BET.zip](https://zenodo.org/api/records/15525104/files/BET.zip/content) and [XRD.zip](https://zenodo.org/api/records/15525104/files/XRD.zip/content) in a directory outside the repository, here `../zenodo-15525104`. Leave them compressed. The [verifier](verify.py) checks SHA-256 for both archives and each selected member before parsing, reads the full isotherm and compares the paired diffraction files row by row. No downloads run automatically.

```sh
python3 -m examples.zn_polymer.replay --source-dir ../zenodo-15525104
```

For the optional converter check, use Node.js and the exact [XRD-FileConventor HTML at d01425c](https://github.com/ANDYPENG09/XRD-FileConventor/blob/d01425c53dd4a963a0b0d3d5b630ca3ac0361a85/XRD-FileConventor.html). The [adapter](roundtrip.cjs) verifies its digest and runs the original XY parser and writer with the chart stubbed out. All numeric pairs must survive. Only the Python verifier reads BRML.

```sh
python3 -m examples.zn_polymer.replay --source-dir ../zenodo-15525104 \
  --converter ../XRD-FileConventor/XRD-FileConventor.html
```

## What the identifiers support

[Schmidt et al., *Advanced Materials* 37, 2507627 (2025)](https://doi.org/10.1002/adma.202507627), §2.1, calls the zinc coordination polymer Zn-P and describes the Metal-P naming scheme. The paper's Data Availability statement links the deposit. Its N₂ result at 77 K spans 13–63 m²/g across the library (Fig. S7a), with areas used for metal density in Fig. S7b. Our fixed-window value lies within that range. The range cannot verify an individual fit.

| Measurement | Deposited identifier | Date | Evidence |
|---|---|---|---|
| Gas sorption | Sample `Zn_polymer`, data file `Zn_polymer-Portref` | 2024-08-13 | CSV lines 1, 8, 18 |
| Powder XRD | SampleName `Zn polymer` | 2024-06-06 | BRML XML lines 5, 3875. XY header has an empty Id. |

The sample names differ by one separator. These labels support comparison at the zinc polymer material level only. The two runs have no demonstrated common specimen or batch ID. The paired BRML and XY are two representations of one scan. No independent preparation or activity result is established here. Fig. 4 addresses Cu-P, Co-P and Pd-P, so those responses stay separate.

## BET from measured uptake

`BET/Zn_polymer.csv` is a BELSORP-maxII export, despite the deposit description mentioning XLSX. Line numbers start at 1 and include blanks. Lines 2–4, 19–20, 25–26 and 39 give the instrument, mass 0.0714 g, comment `12h 125C`, N₂ at 77.355 K and molecular cross section 0.1620 nm². The comment alone leaves the pretreatment atmosphere unspecified. Line 41 has a zero area field without a fitted interval. We have no verified instrument BET result for this run.

- Lines 36–37 and 43–79 contain both branches. ADS has 22 rows (45–66) including the zero origin. DES has 12 (68–79). The verifier checks mask values and compares each reported pressure ratio with its own equilibrium and saturation pressures in kPa to within 0.00005. Saturation pressure was updated continuously (line 31).
- Keep only positive ADS rows through 0.30 (46–55). Copy columns 4–5 as dimensionless relative pressure and cm³(STP)/g, retaining source lines, gas and IDs. Uptake is already per gram. The full ADS branch has no exact 0.95 point, so no liquid volume or equivalent diameter is calculated.
- [The existing BET routine](../../bet_analysis.py) fits the linearized equation by ordinary least squares. It multiplies fitted monolayer capacity by 4.3535 for N₂. The source specifies STP without a molar volume. Areas here use the repository convention throughout.

| Fit | CSV lines | Measured P/P₀ | C | R² | Apparent m²/g |
|---|---|---|---:|---:|---:|
| Fixed 0.05–0.30 | 48–55 | 0.068269–0.2567 | 48.11 | 0.999281 | 34.47 |
| Highest R², rejected | 51–55 | 0.1320–0.2567 | 47.03 | 0.999432 | 34.57 |

For sensitivity, enumerate every contiguous window of at least five points up to the prototype's upper bound. Five leaves three residual degrees of freedom. Require a positive intercept, C and capacity, strictly increasing V(1−P/P₀), and both monolayer pressures in range. Linearly interpolate the pressure at fitted capacity between adjacent measured uptakes for this diagnostic only. Require its relative difference from 1/(1+√C) to be at most 20%, using the interpolated pressure as denominator. See [IUPAC guidance](https://doi.org/10.1515/pac-2014-1117) and the [consistency criteria A–D](https://doi.org/10.1021/acs.langmuir.2c00753).

The fixed fit gives 7.918 cm³(STP)/g and pressures 0.12967 (interpolated) and 0.12601 (model), a 2.82% difference. The highest-R² fit predicts 0.12726, below its first pressure, and its fitted capacity is below the first uptake. **20 of 21** windows pass the stated physical checks. The extrema come from lines 46–50 and 50–54. This spread describes window sensitivity, with no replicate uncertainty estimate. All 20 trigger the [prototype's](../../docs/bet-method.md) R² < 0.9995 warning. The fixed fit also triggers C < 50. These thresholds and window choices belong to this analysis.

## Reconciling the diffraction files

Compare `XRD/Zn polymer.brml` → `Experiment0/RawData0.xml` with `XRD/Zn polymer_exported.xy`. XML lines 27–32 and 52 give the theoretical 2θ axis in degrees, nominal stop 75.0564° and 3,750 measured steps. Lines 3808–3839 define the fields. Compare measured-route Datum lines 54–3803 with XY lines 2–3751 in order.

- Field 3 spans 1.0000–75.3255° in the scan. The first row past the nominal stop is XY line 3738 at 75.0678°. Exactly 23 angles differ between files, by one last decimal place (0.0001°). Preserve the listed coordinates.
- Field 5 is detector counts. Divide by field 1 (MeasuredTime, 229.2 s, also in the XY header). Field 2 is unity. The maximum discrepancy is 0.00049913 counts/s, within half a displayed increment. For example, XML line 776 has 1,103 counts at 15.3139°. XY line 724 has 4.812 at 15.3140°.
- The tube is Cu with Kα₁ 1.5406 Å and Kα₂ 1.54439 Å (lines 3935–3937, 3945). No wavelength conversion, zero correction or instrumental broadening correction was applied. The tolerances describe export precision. This check establishes neither angular calibration nor phase identity, crystallite size or atomic dispersion.

## Attribution and integrity

Jaques-Christopher Schmidt and Jan Romano-deGea, EPFL, [Data for Polycondensation as a universal method for preparing high-density single atom catalyst libraries](https://doi.org/10.5281/zenodo.15525104), Zenodo **v1**, 27 May 2025. [Record and checksums](https://zenodo.org/records/15525104) · [license metadata](https://zenodo.org/api/records/15525104). The selected measurements and their adaptation here are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include selection, column naming, unit checks, fitting, count-rate conversion and comparison. No endorsement is implied.

| File | Published MD5 |
|---|---|
| BET.zip | `bbf513a039d44b14daf54a7cde0c40c9` |
| XRD.zip | `e4a46aee35c1929360b3eee8d19bccb5` |

[SHA-256 pins](verify.py) cover downloaded ZIP bytes, CSV, BRML, nested XML and XY member bytes before text decoding. No archives, images or full scans are included.

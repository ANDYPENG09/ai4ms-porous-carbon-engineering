# XPS N 1s workbench

Download [index.html](index.html) and open it in a current Chromium-based browser. The page starts with a synthetic demonstration and works offline. Select a sample to compare surface nitrogen in at.% with the fitted N 1s component fractions. The spectrum shows measured points, the fit, background, components and optional residuals.

**Open an XPS review archive** to display an existing analysis. The viewer reads outputs from a completed fit. The experiment and analysis files stay on the local device.

A compatible ZIP has these CSV files. File names and required column names are case-sensitive.

| File | Required fields |
| --- | --- |
| `sample_metadata.csv` | `original_sample_number`, `sample_name`, `carbon_support`, `acid_treatment` |
| `element_quantification.csv` | `sample`, `element_region`, `instrument_at_pct` |
| `nominal_components.csv` | `sample`, `candidate_code`, `center_eV`, `FWHM_eV`, `N1s_area_pct`, `near_bound` |
| `N1s_point_data.csv` | `sample`, `binding_energy_calibrated_eV`, `measured_cps`, `in_fit`, `effective_background_cps`, `fit_cps`, `residual_cps`, `PN_net_cps`, `PY_net_cps`, `G_net_cps`, `OX_net_cps` |
| `sensitivity_models.csv` | `sample`, `selected_peak_count`, `num_peaks` |

Codes are `PN` (pyridinic), `PY` (pyrrolic or defect), `G` (graphitic), and `OX` (oxidized). Labels are candidate binding-energy assignments. Surface at.% uses the elemental quantification from the instrument. The component shares use fitted N 1s peak area. Model checks flag changes in selected peak count or nominal fit parameters near a bound.

Use one metadata record per sample ID and one `N1s` quantification per sample. All other tables must reference those IDs. Use each component code at most once per sample, with positive FWHM. The viewer highlights a mismatch between the selected peak count and the nominal components. A local archive carries no guarantee of experimental origin.

From the repository root, run `node --test xps/test_viewer.cjs` to check the offline table parser, demo and sample labels. This test uses a minimal DOM and omits canvas drawing.

# CO₂ etching and carbon-support pore development

**Matched catalyst-support data are pending.** For a separate example with measured burn-off and BET area, see the [bamboo-char process replay](../examples/co2_activation/README.md). Register the untreated parent material, any thermal controls and each independently activated support before comparing their adsorption records.

| Record | Fields to capture |
| --- | --- |
| Material | `support_sample_id`, parent support, material batch, series ID and treatment role |
| Activation run | Run and reactor IDs, measured temperature, hold time, ramp rate, CO₂ flow and mole fraction |
| Yield | Comparable dry input and recovered masses, the mass basis and calculated burn-off |
| Gas adsorption | `measurement_id`, instrument and method, degassing, sample mass, isotherm, BET output and fit flags |
| Pore structure | Liquid-equivalent uptake, PSD kernel and branch, pore width or diameter, and pore-volume metrics with units |

Capture the CO₂ flow reference conditions and whether run settings are measured or nominal in the method metadata. For valid masses on the same dry basis, calculate burn-off as `100 × (input mass − recovered mass) / input mass`. Leave it blank when the mass basis or recovery is uncertain. Keep the untreated control linked to its own support ID.

Compare changes within the same parent-support series before combining series. Retain measurement replicates and carry uncertainty in BET area, pore volume and PSD summaries when they are available. Identify normalization or export-provenance issues before fitting process–structure relationships.

[Activation run template](../data/templates/activation_runs.csv) · [BET measurement template](../data/templates/bet_measurements.csv) · [BET method](bet-method.md) · [Data lineage](data-lineage.md)

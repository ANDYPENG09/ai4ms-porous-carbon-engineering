# Three complementary research workstreams

The code supports external datasets. Examples include synthetic inputs and a [published ORR unit check](electrochemistry.md#published-orr-unit-check). Private observations, sample IDs, matched-report identifiers and confidential conditions are excluded.

| Workstream | Research question | Evidence required |
| --- | --- | --- |
| Pore engineering | How do support BET and pore structure relate to Pt utilization and ORR performance? | Original paired support/catalyst summary, confirmed measurement mapping, activation conditions, independent synthesis/electrode repeats |
| Nitrogen surface chemistry | How does precursor molecular structure relate to retained nitrogen and accessible porosity? | Verified precursor chemical form and loading, parent support, thermal history, elemental analysis, confirmed adsorption measurements |
| Scientific data quality | Can provenance errors, unsuitable BET windows and normalization anomalies be flagged reproducibly? | Measurement IDs, source hashes, raw measurements, metadata and explicit matched steps |

## Evidence tiers

- A: Original paired summary values, with verified units and lineage, can support descriptive analysis.
- B: Confirmed original instrumental exports can add pore features after fit and PSD QC.
- C: Candidate matches based on similar or identical BET numbers are **not** confirmed identities; keep them in a separate table. They may exercise the parsing and QC software, but cannot serve as verified structure–activity training pairs.
- D: Rejected or unresolved measurements remain auditable and outside supervised training.

A report and CSV may be individually valid but originate from different measurements. Use the sample log, source measurement ID and file identity to resolve that distinction. Do not infer material identity from a small BET difference, and do not automatically choose the candidate that best fits the expected trend.

## PSD method

Normalize instrument exports to the header-only PSD template. Preserve model, branch, geometry, coordinate kind, units and differential basis. For dV/dD, integrate over pore coordinate; for dV/dlog10D, integrate over log10 coordinate. Compare to the cumulative increment over the same grid, not to a terminal cumulative value including pre-grid contributions. The code returns measured brackets around pore thresholds, not interpolated values. Do not use unspecified HK ordinate units, a failed t-plot, or an incompatible NLDFT kernel as quantitative evidence. It does not fit adsorption kernels or calculate BJH/HK from scratch.

## Descriptor method

RDKit is optional. Explicitly curate precursor SMILES, salt stoichiometry and chemical form before calculation. Theoretical N fraction is a molecular descriptor, not measured retained nitrogen. Carbonization yield, precursor loading, parent material and processing may confound any observed relation. No chemical mechanism follows from correlation alone.

## Modeling guardrails

Start with descriptive plots, unit checks and transparent linear baselines. Keep repeated measurements grouped at material or synthesis-batch level. Do not pool unrelated material series as exchangeable training rows. With small samples, avoid high-dimensional fitted models, feature selection leakage and claims of predictive generalization. Use prospective or grouped validation only when there are enough independent samples. Process-to-structure optimization requires actual process parameters and yield; until then, a BET-to-activity association is not a CO2 activation recipe. Any BO recommendation is a hypothesis requiring scientist review and independent validation.

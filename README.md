# Porous Carbon Engineering · AI4M/S

[![Python tests](https://github.com/ANDYPENG09/ai4ms-porous-carbon-engineering/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ANDYPENG09/ai4ms-porous-carbon-engineering/actions/workflows/ci.yml)

How do changes in carbon-support pore structure affect catalyst particle size and the electrochemical performance of the resulting catalyst?

**Focus: experimental materials R&D and AI-enabled research workflows.** This project provides the experimental data and analysis foundation: it makes BET surface area, pore-size distributions, and XPS results easier to reproduce and review, so researchers can decide what to test next.

The Python prototype recalculates BET area, flags consistency failures, and records liquid-equivalent uptake at an exact measured pressure. The case study is designed to link each carbon support to its catalyst batches and follow-up tests. The current tools do not train or run AI models, perform DFT, or simulate molecules.

## Experimental methodology and literature

**[Measured zinc polymer isotherm and powder XRD](examples/zn_polymer/README.md)** · Recalculate BET area from an EPFL N₂ run, see why the highest-R² fit misses the monolayer, and check the diffraction export against 3,750 recorded points. The two measurements share a material label only.

**[CO₂ activation and material loss](examples/co2_activation/README.md)** · Compare nine published bamboo-char runs by hold time, temperature, BET area and burn-off. Run a constrained replay with the companion Bayesian planner, then check its choice against three withheld conditions. This is a separate lab-scale process study.

[Read the methodology and evidence map](docs/methodology-and-evidence.md): CO₂ activation controls, BET and pore-size reporting, Pt dispersion, MEA transport, and the limits of N 1s interpretation. It distinguishes evidence from published experiments, hypotheses to test, and synthetic examples. No proprietary measurements are included.

## 60-second case: CO₂-etched carbon supports

**Synthetic demonstration only.** This is a fuel-cell catalyst-support workflow, not sodium-ion hard-carbon validation.

![Synthetic comparison: BET area and cumulative pore-volume curves for a control and CO₂-etched support](docs/assets/co2-etching-synthetic-comparison.svg)

1. **Compare structure.** For the illustrative control and etched support, compare BET area and cumulative pore-volume curves on the same basis. Pore width is not catalyst particle size. Larger BET area alone does not establish better catalyst performance.
2. **Trace the samples.** Keep `SYN-CTRL` and `SYN-ETCH` distinct. Link each support to its catalyst batch and electrode; retain adsorption method, branch and pore model with the measurement.
3. **Decide what to test next.** Compare Pt particle size and dispersion by TEM at comparable Pt loading. Then validate transport and performance in an MEA under matched conditions. These are proposed tests; no TEM or MEA outcomes are shown here.

The baseline values are drawn from the repository's [synthetic isotherm](examples/synthetic_isotherm.csv) and [synthetic PSD](examples/synthetic_psd.csv). The paired “etched” values are illustrative, not real outcomes. [Reproduce the baseline calculations](#run-the-synthetic-example).

| Workstream | Current scope | Entry point |
| --- | --- | --- |
| CO₂ etching and pore development | BET recalculation and initial QC are implemented. Standardized PSD feature extraction and measurement QC are implemented as prototypes; verified process parameters, yield and linked pore–activity data remain pending. | [CO₂ etching](docs/co2-activation.md) · [BET method](docs/bet-method.md) |
| Nitrogen surface chemistry | RDKit precursor descriptors and an offline XPS N 1s viewer for surface nitrogen, fitted components and candidate fractions. | [XPS workbench](xps/) · [XPS evidence and theory](docs/first-principles.md) |
| Literature-informed surface chemistry | Published DFT as mechanistic prior; optional future independent DFT; binding-energy bookkeeping prototype only. No quantum calculations yet. | [First-principles extension](docs/first-principles.md) |
| Scientific data QC | Conservative identity gate, matched-step scaling diagnostics and activity unit checks. | [Research cases](docs/research-cases.md) |
| Catalyst particle TEM | Input fields for calibrated images, particle counts and size distributions are defined. Images and results are pending. | [TEM](docs/tem.md) |
| Electrochemical performance | RDE records and normalization metadata are defined. Performance data are pending. | [Electrochemistry](docs/electrochemistry.md) |

The data model links `support_sample_id` → `catalyst_sample_id` → `electrode_id`. Each adsorption run, TEM field and electrochemical run has a measurement ID for provenance and repeatability. Matched controls and independent batches will be needed to evaluate the process–structure–performance hypothesis. [Data lineage and comparison plan](docs/data-lineage.md)

## Run the synthetic example

Python 3.10 or newer. The BET prototype uses the standard library.

```bash
python bet_analysis.py examples/synthetic_isotherm.csv
python psd_analysis.py examples/synthetic_psd.csv
python -m unittest discover -v
```

The generated isotherm has a monolayer capacity of 100 cm³(STP)/g and a BET constant of 100. The expected area is 435.35 m²/g under the implemented conversion. [Synthetic CSV](examples/synthetic_isotherm.csv)

### Published ORR unit check

Two [public Pt/C measurements](examples/meier_2014_orr.csv) from [Meier et al., Table 1](https://doi.org/10.3762/bjnano.5.5) exercise the conversion from mass activity and ECSA to specific activity. See [conditions, extraction and CC BY 2.0 attribution](docs/electrochemistry.md#published-orr-unit-check). Run `python -m unittest test_carbon_workflows.QCTests.test_published_pt_activity_normalization -v`. These experiments are independent of the synthetic supports shown above.

## Research modules

| Module | Function |
| --- | --- |
| [First-principles bookkeeping](first_principles.py) | Binding energy per Pt cluster and atom from independently verified total energies; not a DFT solver |
| [BET](bet_analysis.py) | Fixed-window BET fit and preliminary physical diagnostics |
| [PSD](psd_analysis.py) | Cumulative endpoints, differential integral and measured threshold brackets |
| [Data QC](quality_control.py) | Evidence-based mapping gate, scale/offset diagnostics and MA/SA unit check |
| [Molecular descriptors](molecular_descriptors.py) | Optional RDKit descriptors from curated precursor SMILES |

Optional descriptor demo (install RDKit separately in an isolated Python environment):

```bash
python -m pip install rdkit
python molecular_descriptors.py examples/synthetic_precursors.csv
```

[Three research cases and scientific limitations](docs/research-cases.md). The new code is prototype-level and is not a validated instrument parser or a trained predictive model. Candidate sample mappings are excluded from supervised training until independently confirmed.

## Mechanism-driven research and XPS evidence

The [XPS workbench](xps/) displays sample-level total surface nitrogen, measured and fitted N 1s spectra, residuals, candidate component area fractions, and sensitivity to model choice. Open its HTML locally to use the synthetic demonstration or load a fitted-results ZIP in the browser.

The research approach connects literature-informed physicochemical hypotheses, polymerization-derived carbon precursors, surface chemistry, controlled synthesis and experimental characterization. High-resolution N 1s XPS peak deconvolution can identify plausible nitrogen chemical states (pyridinic, graphitic, pyrrolic or oxidized N, depending on the spectrum and fit). Report baseline, calibration, peak shape, FWHM, integrated area, fractions, uncertainty and alternative assignments. XPS core-level binding energy is not Pt–support binding energy and cannot quantify surface charge or Pt anchoring energy directly. Experimental spectra and fit results are private and not included. Published electronic-structure calculations are literature-derived mechanistic priors, not measured sample labels; independent DFT is optional future work, not a completion requirement.

## Physics-informed extension

The project connects polymerization-derived carbon precursor chemistry, surface modification, Pt anchoring, pore structure and electrochemical performance. The primary workflow combines experimental descriptors with traceable literature-derived theoretical insights; independent electronic-structure calculations are optional future work when representative structures and validation resources are available. The first-principles branch records theoretical descriptors separately from measured values; integration into BO requires verified sample mapping and held-out validation. [Calculation matrix, scientific limitations and acceptance gates](docs/first-principles.md).

```bash
python first_principles.py  # synthetic arithmetic only
python -m unittest test_first_principles -v
```

## Data and related work

The repository contains source code, header-only [data templates](data/templates), synthetic examples, a [measured adsorption subset](examples/zn_polymer/README.md) and independent published summaries of carbon activation and ORR measurements. Keep private experimental records, images and source identifiers outside version control. Use a local directory under `data/` for private work.

The initial BET implementation comes from the earlier characterization prototype. Bayesian optimization and its electrocatalyst case studies live in the separate BO repository. [BET source snapshot](https://github.com/ANDYPENG09/bayesian-optimization-electrocatalyst/tree/7efe6cba4e482902c85d579c223d4c497a3deea9/research_tools/bet) · [Bayesian Optimization for Electrocatalyst R&D](https://github.com/ANDYPENG09/bayesian-optimization-electrocatalyst)

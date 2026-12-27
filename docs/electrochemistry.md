# Electrochemical performance

**Electrochemical test data pending.** Start with matched catalyst batches and a common RDE protocol. Use a distinct electrode ID for independent electrode preparations and a measurement ID for each test run.

| Record | Fields to capture |
| --- | --- |
| Identity and preparation | `catalyst_sample_id`, `electrode_id`, `electrochem_measurement_id`, protocol, replicate type, ink formulation and electrode loading |
| Test conditions | Electrolyte, temperature, gas, reference electrode and potential scale, rotation rate, scan rate, background and iR correction |
| Pt-based RDE endpoints | CV-derived ECSA, ORR mass activity and specific activity at the declared potential, and relevant quality flags |
| Later characterization | Support or catalyst-layer conductivity, durability and MEA performance with their own test protocols |

Record whether activity was normalized by geometric electrode area, measured Pt mass, or electrochemically active Pt area. An ORR record may reference its paired ECSA measurement from the same electrode and test sequence. Document the Pt loading source and the relevant CV integration or ORR kinetic-current method.

Track MEA performance as a distinct platform if available. For electronic conductivity, capture material identity, sample form, geometry, compaction pressure where applicable and measurement method. Those data can help evaluate transport and contact effects alongside the electrochemical results.

[RDE test template](../data/templates/rde_runs.csv) · [Existing Electrochemistry Analyzer](https://github.com/ANDYPENG09/PEMFC-Electrocatalyst-Activity-Analyzer)

## Published ORR unit check

[Two reported Pt/C results](../examples/meier_2014_orr.csv) come from Josef C. Meier et al., [Design criteria for stable Pt/C fuel cell catalysts](https://doi.org/10.3762/bjnano.5.5), *Beilstein J. Nanotechnol.* 5 (2014), 44–67. [Table 1, p. 48](https://beilstein-journals.org/bjnano/content/pdf/2190-4286-5-5.pdf#page=5) and Experimental, pp. 63–64. [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), license on p. 67. We manually transcribed central values from the authors’ Pt/Vulcan (5–6 nm) and Pt@HGS (1–2 nm) rows, retaining the HClO₄ columns only. Headers and range formatting changed. Uncertainties are omitted from this arithmetic check and remain in Table 1.

The thin-film RDE used a 0.196 cm² glassy carbon disk in O₂-saturated 0.1 M HClO₄ at room temperature. The authors evaluated the positive sweep at 0.9 V vs RHE, 1,600 rpm and 0.05 V/s with Ar background subtraction and resistance compensation. They measured Pt ECSA by CO stripping at multiple loadings and derived mass activity from ECSA and specific activity. The CSV preserves TEM size ranges in nm, Pt content in wt%, ECSA in m²/g Pt, mass activity in A/mg Pt and specific activity in mA/cm² Pt.

The unit check recovers specific activity as `100 × mass activity / ECSA` within 0.01 mA/cm² Pt of both rounded table entries. This tolerance accommodates rounding only. The check cannot independently validate activity measurements or a causal effect of pore size. No raw scans, BET isotherms or measurements of the synthetic examples are implied.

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

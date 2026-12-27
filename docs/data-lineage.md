# Linking supports, particles and performance

The experimental question is whether controlled changes to carbon-support porosity alter particle dispersion, electrochemically accessible area and activity. The diagram shows sample lineage and measurement relationships.

```mermaid
flowchart TD
    P["Parent carbon"] --> S["Support sample"]
    S --> B["BET and pore features"]
    S --> C["Catalyst batch"]
    C --> T["TEM measurements"]
    C --> E["Prepared electrode"]
    E --> R["Electrochemical runs"]
```

| Entity | Key and link | Repeat handling |
| --- | --- | --- |
| Carbon support | `support_sample_id`, optional `parent_support_sample_id` and activation run | A control or an independent activation output has a material ID. Adsorption repeats point to that same material ID. |
| BET measurement | `measurement_id` → `support_sample_id` | Keep each run and its fit methods, conditions and flags. |
| Catalyst batch | `catalyst_sample_id` → `support_sample_id` | Independent catalyst preparations have distinct sample and batch IDs. Aliquots share the catalyst sample lineage. |
| TEM field result | `tem_measurement_id` → `catalyst_sample_id` | Keep fields and particle-level data when available. Summarize representative fields at the catalyst level. |
| Electrochemical run | `electrochem_measurement_id` → `electrode_id` → `catalyst_sample_id` | Keep repeat scans and independent electrode preparations distinguishable. |

## First matched comparison

1. Compare the untreated control and the CO₂ series within each parent-support family. Treat differences in synthesis batch or gas-adsorption conditions as recorded context.
2. Prepare catalyst batches under a matched deposition protocol. Record measured metal loading, TEM size distribution and field coverage, then evaluate matched ECSA and ORR endpoints from independently prepared electrodes.
3. Summarize each modality at its native level before joining. An unrestricted join between multiple TEM fields and electrode repeats can inflate the sample count. Preserve absent values, failed fits and unmatched samples so comparisons can be audited.
4. Test whether support features track particle size, then whether particle metrics track ECSA or activity under matched conditions. Consider composition, wettability, conductivity and electrode preparation as potential competing explanations. If modeling becomes feasible, hold out entire parent-support families or batches and report uncertainty.

The [lineage templates](../data/templates) contain headers only. The [bamboo activation runs](../examples/co2_activation/README.md) and [Pt/C electrode summaries](electrochemistry.md#published-orr-unit-check) come from independent studies. Neither dataset supplies a mapping between support and electrode. Use source DOI and table row to trace these examples, and retain laboratory mappings locally.

[CO₂ etching](co2-activation.md) · [TEM](tem.md) · [Electrochemistry](electrochemistry.md)

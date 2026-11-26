# Catalyst particle TEM

**Experimental images and particle results pending.** Register every analyzed field under the catalyst batch made from a known carbon support. Keep the image and analysis IDs so measurements can be audited or repeated.

| Record | Fields to capture |
| --- | --- |
| Catalyst identity | `catalyst_sample_id`, `support_sample_id`, synthesis batch, deposition protocol, loading and loading basis |
| Image and calibration | Image and field IDs, pixel scale in nm/px, calibration source, imaging session and field-selection method |
| Particle analysis | Segmentation settings and version, exclusions, counted particles and equivalent circular diameter (ECD) quantiles |
| Optional extensions | Particle-level size and position, HRTEM lattice spacing, elemental maps, and support-localization evidence |

Sample multiple representative fields and record particle counts per field. Preserve particle-level outputs where possible so pooled distributions can be calculated on an explicit weighting basis. How a particle projects in one image limits spatial interpretation. Any geometric dispersion estimate should retain its geometry and composition assumptions and be evaluated alongside measured ECSA.

[Catalyst batch template](../data/templates/catalyst_batches.csv) · [TEM field template](../data/templates/tem_fields.csv) · [Existing TNLA prototype](https://github.com/ANDYPENG09/bayesian-optimization-electrocatalyst/tree/main/research_tools/tem)

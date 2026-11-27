# First-principles extension: carbon surface chemistry and Pt anchoring

Status: research plan and energy-bookkeeping prototype; **no DFT calculations or experimental validation claimed**.

## Scientific questions

1. How do graphitic N, pyridinic N at a vacancy, O/S functional groups and carbon defects change local electronic structure and Pt anchoring?
2. How do precursor adsorption (aqueous, pH-dependent), metal nucleation and reduced-metal anchoring differ?
3. Can site-specific computed descriptors complement verified BET/PSD, elemental analysis, TEM and electrochemical descriptors?

## Minimal calculation matrix

Start with periodic pristine graphene, substitutional graphitic N, a carbon vacancy, and a chemically explicit pyridinic-N vacancy model. Compare multiple initial Pt adsorption geometries, relax structures and record the lowest converged geometry per model. Extend to O/S configurations and Pt clusters only after validating the baseline. Model choices are hypotheses, not a representation of a measured disordered carbon support.

Use ASE/pymatgen to build and track structures; Quantum ESPRESSO (pw.x) or licensed VASP for spin-polarized DFT. Choose a consistent exchange-correlation functional, scalar-relativistic Pt pseudopotential and dispersion treatment; document versions, pseudopotential hashes, cutoffs, k-point grid, vacuum, cell size, smearing and convergence. Check cell size, k-points, cutoff and vacuum sensitivity, and consider spin states; use an appropriately converged isolated spin-polarized Pt reference. For clusters use a separately relaxed same-size Pt cluster reference. Do not compare inconsistent settings or unconverged energies. Check dipole correction for asymmetric slabs where appropriate.

## Descriptor definitions

- E_bind = E(Pt_n/support) - E(support) - E(Pt_n), in eV per cluster; negative means favorable binding under the selected reference. Report n, site and reference geometry.
- Charge redistribution: rho(combined) - rho(support) - rho(Pt_n), with fragments at combined geometry on the same grid. Bader charge convention must be recorded.
- Work function = vacuum potential - Fermi energy; DOS/pDOS, spin, local coordination and optional diffusion barriers from converged NEB.
- Formation energy needs explicit elemental reservoirs and stoichiometric accounting; do not equate it to binding energy.

SEA: surface protonation/deprotonation, PZC and aqueous precursor speciation control initial adsorption. Vacuum Pt atom binding energy does not quantify aqueous chloroplatinate adsorption or electrostatic uptake. Explicit solvent/implicit solvation, charge compensation and appropriate chemical potentials are a separate later study. BET NLDFT is not electronic DFT.

## Integration and data governance

Register structure_id, site_id, calculation_id, model composition, Pt count, reference states, method_id, convergence and raw-output hash. Keep descriptors as theoretical records; only join to support_sample_id after site identity and composition have independent evidence. Many models may map to one heterogeneous experimental material; use uncertainty-aware aggregation rather than assuming an exact match. Hold out independent synthesis batches to test value added over experimental-only models. Never train on synthetic examples or treat predicted energy as a measured label.

Workflow: structure models -> converged DFT -> curated descriptors -> verified experiment linkage -> feature ablation / BO -> experimental validation. Related polymerization-derived supports: RDKit precursor descriptors characterize molecular inputs, not the final carbonized surface; do not assume a molecular descriptor is an electronic structure result.

## Acceptance gates

- Reproduce a public reference calculation with documented settings.
- Verify convergence, geometry, energy units, atom counts and reference consistency.
- Compare site rankings and uncertainty to independent literature; test against available matched XPS/TEM/control experiments.
- Keep all real company data and identifiers outside this public repo.

## Resources

- ASE: https://ase-lib.org/
- Quantum ESPRESSO: https://www.quantum-espresso.org/
- pymatgen: https://pymatgen.org/
- VASP Wiki: https://www.vasp.at/wiki/

The included helper performs arithmetic on three already computed, verified energies; it does not run a quantum solver. Synthetic example: complex -105.5 eV, support -100 eV, Pt -4 eV gives -1.5 eV per cluster.

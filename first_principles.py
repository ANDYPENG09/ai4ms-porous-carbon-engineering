"""Binding energy bookkeeping, not a DFT solver."""
import math

def binding_energy(complex_ev: float, support_ev: float, pt_reference_ev: float, *, pt_count: int = 1) -> tuple[float, float]:
    """Return (eV per cluster, eV per Pt atom); negative = favorable.

    Inputs must be converged total energies with consistent method and
    reference states. Caller must independently verify provenance.
    """
    if isinstance(pt_count, bool) or not isinstance(pt_count, int) or pt_count < 1:
        raise ValueError("pt_count must be a positive integer")
    if not all(math.isfinite(x) for x in (complex_ev, support_ev, pt_reference_ev)):
        raise ValueError("energies must be finite")
    energy = math.fsum((complex_ev, -support_ev, -pt_reference_ev))
    return energy, energy / pt_count

if __name__ == "__main__":
    print("Synthetic arithmetic only:", binding_energy(-105.5, -100.0, -4.0))

# Ancillary Verification Artifacts (`23-percolation-mimicry-handover`)

## Contents

1. `verify_and_plot_handover.py`: Deterministic standard-library Python 3 verifier and vector PDF figure generator.
   - Verifies heavy-atom Euclidean distances from RCSB PDB Model 1 coordinates (`2A19` phosphorylated human PKR dimer + eIF2alpha + `TPO 446`; `5U1D` human TAP1/TAP2 + HSV-1 ICP47 plug).
   - Integrates the pan-cancer percolation-to-mimicry ODE system across MSS-CRC, KRAS-mutant PDAC, and malignant GBM, including a `-48 h` to `+192 h` onset delay sweep (`certificate_handover.json`).
   - Regenerates `../draft/figures/fig1_pkr_tap_gates.pdf` and `../draft/figures/fig2_handover_timing_curves.pdf`.
2. `lean/` (`PercolationHandover`): Zero-dependency Lean 4.35.0 (`Init` only) formalization of Theorems 1, 2, and 3 (`percolation_amplification_iff`, `pkr_clamp_inflates_percolation_floor`, `simultaneous_mimicry_aborts_supercritical_tumor`, `witness_pkr_abort_band`, `sub_percolation_strict_decay`, `sub_percolation_cumulative_ceiling`, `sub_percolation_impulse_bounded_by_bolus`, `staged_handover_strictly_dominates_simultaneous`, `staged_handover_strictly_dominates_virus_only`, and `zalpha_decoupling_pareto_optimal`).

## Reproduction

```bash
python3 anc/verify_and_plot_handover.py
cd anc/lean && lake build && lake env lean AxiomAudit.lean
```

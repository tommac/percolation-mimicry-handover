# Ancillary Verification Artifacts (Paper 23, v2)

## Contents

1. `verify_and_plot_handover.py`: Deterministic standard-library Python 3 verifier and vector PDF figure generator.
   - **Default read-only check mode** (`python3 anc/verify_and_plot_handover.py`): Recomputes all Model-1 heavy-atom proximity counts (separating N/O heavy-atom proximity `<= 3.5 A` from hydrogen-bond assignment, and reporting both whole-chain and PKR helix-alphaG `486..498` subsets) and direct-lookup Euclidean distances from `pdb_interface_coords_23.json` (`PDB: 2A19` and `PDB: 5U1D`), integrates the displayed four-state well-mixed mass-action ODE system via knot-aligned fourth-order Runge-Kutta (RK4) across hypothetical Presets A, B, and C (including the controlled 14-day pulse sweep `-48 h` to `+192 h` with unfloored step-halving relative-error checks and zero artificial extinction cutoffs), and asserts exact equality against committed `certificate_handover.json` and `MANIFEST.sha256.txt` without overwriting any file on disk.
   - **Regeneration mode** (`python3 anc/verify_and_plot_handover.py --write`): Regenerates `certificate_handover.json`, `MANIFEST.sha256.txt`, `../draft/figures/fig1_pkr_tap_gates.pdf`, and `../draft/figures/fig2_handover_timing_curves.pdf`.
2. `MANIFEST.sha256.txt`: Immutable SHA-256 digests of `pdb_interface_coords_23.json`, `certificate_handover.json`, `lean/PercolationHandover/Basic.lean`, `lean/AxiomAudit.lean`, and `lean/AxiomAudit-output.txt`.
3. `lean/` (`PercolationHandover`): Zero-dependency Lean 4.35.0 (`Init` only, 15 theorems) formalization of instantaneous per-virion sign equivalences (`amplification_rate_pos_iff`, `amplification_rate_nonpos_iff`, `amplification_rate_neg_iff`), cross-multiplied threshold inflation (`clamped_capacity_inflates_threshold_cross`), half-open versus strict interior abort bands (`abort_band_nonpositive_at_closed_boundary`, `abort_band_strict_decay_interior`), exact `10^6`-scaled initial preset rates (`preset_initial_rates_exact`), subthreshold strict decay (`subthreshold_strict_decay`), non-degenerate time-step-scaled telescoping contraction (`subthreshold_scaled_telescoping_ceiling`, `subthreshold_scaled_exposure_bound`, `witness_gradual_positive_contraction`), and two-epoch Boolean surrogate score comparisons (`staged_score_exceeds_clamped_iff`, `staged_score_exceeds_open_only_iff`, `joint_gate_upper_bounds_all_pairs`, `joint_gate_strictly_exceeds_alternatives`).

## Non-destructive Verification

```bash
python3 anc/verify_and_plot_handover.py
cd anc/lean && lake build && lake env lean AxiomAudit.lean
```

import PercolationHandover

/-!
  Run `lake env lean AxiomAudit.lean`.
  Every theorem must report `does not depend on any axioms` or only standard core axioms.
-/

open PercolationHandover

#print axioms amplification_rate_pos_iff
#print axioms amplification_rate_nonpos_iff
#print axioms amplification_rate_neg_iff
#print axioms clamped_capacity_inflates_threshold_cross
#print axioms abort_band_nonpositive_at_closed_boundary
#print axioms abort_band_strict_decay_interior
#print axioms preset_initial_rates_exact
#print axioms subthreshold_strict_decay
#print axioms subthreshold_scaled_telescoping_ceiling
#print axioms subthreshold_scaled_exposure_bound
#print axioms witness_gradual_positive_contraction
#print axioms staged_score_exceeds_clamped_iff
#print axioms staged_score_exceeds_open_only_iff
#print axioms joint_gate_upper_bounds_all_pairs
#print axioms joint_gate_strictly_exceeds_alternatives

import PercolationHandover

/-!
  Run `lake env lean AxiomAudit.lean`.
  Every theorem must report `does not depend on any axioms` or only standard core axioms.
-/

open PercolationHandover

#print axioms percolation_amplification_iff
#print axioms pkr_clamp_inflates_percolation_floor
#print axioms simultaneous_mimicry_aborts_supercritical_tumor
#print axioms witness_pkr_abort_band
#print axioms sub_percolation_strict_decay
#print axioms sub_percolation_cumulative_ceiling
#print axioms sub_percolation_impulse_bounded_by_bolus
#print axioms staged_handover_strictly_dominates_simultaneous
#print axioms staged_handover_strictly_dominates_virus_only
#print axioms zalpha_decoupling_pareto_optimal

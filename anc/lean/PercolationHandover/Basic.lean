/-!
  PercolationHandover/Basic.lean

  Zero-dependency Lean 4.35.0 formalization of:
  1. Instantaneous mass-action per-virion net replication sign equivalences,
     cross-multiplied threshold comparison under reduced translational capacity,
     closed-boundary nonpositive growth versus strict interior decay, and exact
     10^6-scaled integer initial-rate embeddings of Presets A, B, and C.
  2. Subthreshold per-virion strict decay and non-degenerate time-step-scaled
     telescoping cumulative exposure bounds (`D * V(k+1) + delta * V(k) <= D * V(k)`
     with `0 < delta <= D`), with a concrete multi-step strictly positive witness.
  3. Algebraic comparisons and finite-lattice maximization of a stipulated
     two-epoch additive surrogate score over Boolean gate pairs.

  Note on scope: The package identifier `PercolationHandover` is retained for
  repository continuity with v1; all declarations formalize well-mixed algebraic
  and discrete-sequence inequalities (not spatial graph percolation, continuous
  ODE integration, or biological gate realizability).
  Uses Lean 4 core (`Init`) only and strict 7-bit ASCII source.
-/

namespace PercolationHandover

/-! ### Section 1: Instantaneous Mass-Action Net Replication Rate and Thresholds -/

/-- Scaled instantaneous per-virion net replication rate:
    `b * phi * beta * x - (gamma + alphaAb)`. -/
def viralNetRate (b phi beta x gamma alphaAb : Int) : Int :=
  b * phi * beta * x - (gamma + alphaAb)

/-- Positive instantaneous per-virion growth holds iff `gamma + alphaAb < b * phi * beta * x`. -/
theorem amplification_rate_pos_iff (b phi beta x gamma alphaAb : Int) :
    0 < viralNetRate b phi beta x gamma alphaAb <->
      gamma + alphaAb < b * phi * beta * x := by
  unfold viralNetRate
  omega

/-- Nonpositive instantaneous per-virion growth holds iff `b * phi * beta * x <= gamma + alphaAb`. -/
theorem amplification_rate_nonpos_iff (b phi beta x gamma alphaAb : Int) :
    viralNetRate b phi beta x gamma alphaAb <= 0 <->
      b * phi * beta * x <= gamma + alphaAb := by
  unfold viralNetRate
  omega

/-- Strict instantaneous per-virion decay holds iff `b * phi * beta * x < gamma + alphaAb`. -/
theorem amplification_rate_neg_iff (b phi beta x gamma alphaAb : Int) :
    viralNetRate b phi beta x gamma alphaAb < 0 <->
      b * phi * beta * x < gamma + alphaAb := by
  unfold viralNetRate
  omega

/-- Cross-multiplied reciprocal threshold inflation:
    For positive parameters `0 < b`, `0 < beta`, `0 < phiClamp < phiOpen`, and
    `0 < gamma + alphaAb`, reducing translational capacity from `phiOpen` to `phiClamp`
    strictly reduces the effective replication slope `b * phi * beta`, yielding
    `(gamma + alphaAb) * (b * phiClamp * beta) < (gamma + alphaAb) * (b * phiOpen * beta)`.
    Dividing by `(b * phiOpen * beta) * (b * phiClamp * beta) > 0` over an ordered field
    gives `(gamma + alphaAb) / (b * phiOpen * beta) < (gamma + alphaAb) / (b * phiClamp * beta)`. -/
theorem clamped_capacity_inflates_threshold_cross
    (b phiClamp phiOpen beta gamma alphaAb : Int)
    (hb : 0 < b)
    (hbeta : 0 < beta)
    (_hclamp_pos : 0 < phiClamp)
    (hphi : phiClamp < phiOpen)
    (hclear : 0 < gamma + alphaAb) :
    (gamma + alphaAb) * (b * phiClamp * beta) <
      (gamma + alphaAb) * (b * phiOpen * beta) := by
  have hd : 0 < phiOpen - phiClamp := by omega
  have hbp : 0 < b * (phiOpen - phiClamp) := Int.mul_pos hb hd
  have hbpb : 0 < b * (phiOpen - phiClamp) * beta := Int.mul_pos hbp hbeta
  have htot : 0 < (gamma + alphaAb) * (b * (phiOpen - phiClamp) * beta) :=
    Int.mul_pos hclear hbpb
  have hexpand :
      (gamma + alphaAb) * (b * (phiOpen - phiClamp) * beta) =
        (gamma + alphaAb) * (b * phiOpen * beta) -
          (gamma + alphaAb) * (b * phiClamp * beta) := by
    rw [Int.mul_sub, Int.sub_mul, Int.mul_sub]
  omega

/-- Half-open abort band (closed upper boundary):
    When `gamma + alphaAb < b * phiOpen * beta * x` and `b * phiClamp * beta * x <= gamma + alphaAb`,
    the open-capacity rate is strictly positive while the clamped rate is nonpositive (`<= 0`),
    vanishing at the upper boundary `b * phiClamp * beta * x = gamma + alphaAb`. -/
theorem abort_band_nonpositive_at_closed_boundary
    (b phiClamp phiOpen beta x gamma alphaAb : Int)
    (hopen : gamma + alphaAb < b * phiOpen * beta * x)
    (hclamp : b * phiClamp * beta * x <= gamma + alphaAb) :
    0 < viralNetRate b phiOpen beta x gamma alphaAb /\
    viralNetRate b phiClamp beta x gamma alphaAb <= 0 := by
  unfold viralNetRate
  omega

/-- Open abort band (strict interior):
    When `gamma + alphaAb < b * phiOpen * beta * x` and `b * phiClamp * beta * x < gamma + alphaAb`,
    the open-capacity rate is strictly positive while the clamped rate is strictly negative (`< 0`). -/
theorem abort_band_strict_decay_interior
    (b phiClamp phiOpen beta x gamma alphaAb : Int)
    (hopen : gamma + alphaAb < b * phiOpen * beta * x)
    (hclamp : b * phiClamp * beta * x < gamma + alphaAb) :
    0 < viralNetRate b phiOpen beta x gamma alphaAb /\
    viralNetRate b phiClamp beta x gamma alphaAb < 0 := by
  unfold viralNetRate
  omega

/-- Exact 10^6-scaled integer embedding of initial (`t = 0`, `alphaAb = 0`) per-virion
    rates across the three illustrative ODE parameter presets at `x(0) = 2.5e7` cells
    (`b = 65`, `phi_scaled = 100 * phi`, `beta_scaled = 10^10 * beta`, `x_scaled = x(0) / 10^6 = 25`,
    `gamma_scaled = 10^6 * 1.1 = 1100000`):
    - Preset A (`beta = 4.4e-9`, `phiClamp = 0.12`): open `+6050000 > 0`, clamped `-242000 < 0` (in strict abort band).
    - Preset B (`beta = 3.8e-9`, `phiClamp = 0.20`): open `+5075000 > 0`, clamped `+135000 > 0` (above clamped threshold).
    - Preset C (`beta = 4.8e-9`, `phiClamp = 0.14`): open `+6700000 > 0`, clamped `-8000 < 0` (in strict abort band). -/
theorem preset_initial_rates_exact :
    viralNetRate 65 100 44 25 1100000 0 = 6050000 /\
    viralNetRate 65 12 44 25 1100000 0 = -242000 /\
    viralNetRate 65 100 38 25 1100000 0 = 5075000 /\
    viralNetRate 65 20 38 25 1100000 0 = 135000 /\
    viralNetRate 65 100 48 25 1100000 0 = 6700000 /\
    viralNetRate 65 14 48 25 1100000 0 = -8000 := by
  decide

/-! ### Section 2: Subthreshold Per-Virion Decay and Scaled Telescoping Exposure Bound -/

/-- Subthreshold strict decay:
    Whenever `b * phi * beta * x <= gamma - delta` with `0 < delta` and `0 <= alphaAb`,
    the instantaneous net rate satisfies `viralNetRate <= -delta` and is strictly negative. -/
theorem subthreshold_strict_decay
    (b phi beta x gamma alphaAb delta : Int)
    (hdelta : 0 < delta)
    (hab : 0 <= alphaAb)
    (hsub : b * phi * beta * x <= gamma - delta) :
    viralNetRate b phi beta x gamma alphaAb <= -delta /\
    viralNetRate b phi beta x gamma alphaAb < 0 := by
  unfold viralNetRate
  omega

/-- Partial sum `sum_{k=0}^N V(k)` of discrete sequence values. -/
def viralSum (V : Nat -> Int) : Nat -> Int
  | 0 => V 0
  | n + 1 => viralSum V n + V (n + 1)

/-- Time-step-scaled division-free telescoping contraction bound:
    Suppose a nonnegative sequence `V : Nat -> Int` satisfies the fractional step
    contraction `D * V (k + 1) + delta * V k <= D * V k` for every step `k`, where
    `0 < D`, `0 < delta`, and `delta <= D` (corresponding over rationals/reals to
    `V_{k+1} <= (1 - delta / D) * V_k` with step size `dt = 1 / D` and per-step decay
    fraction `delta / D in (0, 1]`). Then for every horizon `N : Nat`,
    `delta * viralSum V N + D * V (N + 1) <= D * V 0`. -/
theorem subthreshold_scaled_telescoping_ceiling
    (V : Nat -> Int) (D delta : Int)
    (_hD : 0 < D)
    (_hdelta : 0 < delta)
    (_hstep : delta <= D)
    (_hnonneg : forall k, 0 <= V k)
    (hdecay : forall k, D * V (k + 1) + delta * V k <= D * V k) :
    forall N : Nat, delta * viralSum V N + D * V (N + 1) <= D * V 0 := by
  intro N
  induction N with
  | zero =>
    unfold viralSum
    have h0 := hdecay 0
    omega
  | succ m ihm =>
    unfold viralSum
    rw [Int.mul_add]
    have hm := hdecay (m + 1)
    omega

/-- Corollary (Discrete cumulative exposure ceiling):
    Under the hypotheses of `subthreshold_scaled_telescoping_ceiling`, nonnegativity
    `0 <= V (N + 1)` and `0 < D` imply `0 <= D * V (N + 1)`, so
    `delta * viralSum V N <= D * V 0` for all `N : Nat` (i.e. `(1 / D) * sum_{k=0}^N V_k <= V_0 / delta`). -/
theorem subthreshold_scaled_exposure_bound
    (V : Nat -> Int) (D delta : Int)
    (hD : 0 < D)
    (hdelta : 0 < delta)
    (hstep : delta <= D)
    (hnonneg : forall k, 0 <= V k)
    (hdecay : forall k, D * V (k + 1) + delta * V k <= D * V k) :
    forall N : Nat, delta * viralSum V N <= D * V 0 := by
  intro N
  have htel := subthreshold_scaled_telescoping_ceiling V D delta hD hdelta hstep hnonneg hdecay N
  have hrem : 0 <= D * V (N + 1) := Int.mul_nonneg (by omega) (hnonneg (N + 1))
  omega

/-- Concrete multi-step strictly positive sequence (`1000, 800, 640, 512, 0, ...`)
    demonstrating that `D * V(k+1) + delta * V(k) <= D * V(k)` with `D = 10, delta = 2`
    (`20%` per-step decay) is non-vacuous and non-degenerate across multiple positive steps. -/
def gradualDecaySeq : Nat -> Int
  | 0 => 1000
  | 1 => 800
  | 2 => 640
  | 3 => 512
  | _ + 4 => 0

/-- Machine-checked non-degeneracy witness for `subthreshold_scaled_exposure_bound`. -/
theorem witness_gradual_positive_contraction :
    0 < gradualDecaySeq 0 /\
    0 < gradualDecaySeq 1 /\
    0 < gradualDecaySeq 2 /\
    0 < gradualDecaySeq 3 /\
    (forall k, 0 <= gradualDecaySeq k) /\
    (forall k, 10 * gradualDecaySeq (k + 1) + 2 * gradualDecaySeq k <= 10 * gradualDecaySeq k) /\
    2 * viralSum gradualDecaySeq 3 <= 10 * gradualDecaySeq 0 := by
  refine And.intro (by decide) (And.intro (by decide) (And.intro (by decide) (And.intro (by decide) ?_)))
  refine And.intro ?_ (And.intro ?_ (by decide))
  · intro k
    match k with
    | 0 | 1 | 2 | 3 => decide
    | m + 4 =>
      change 0 <= (0 : Int)
      omega
  · intro k
    match k with
    | 0 | 1 | 2 | 3 => decide
    | m + 4 =>
      change 10 * (0 : Int) + 2 * (0 : Int) <= 10 * (0 : Int)
      omega

/-! ### Section 3: Algebraic Comparisons of the Stipulated Two-Epoch Surrogate Score -/

/-- Formal two-bit gate pair `(gateOpen, mimicryOn)` indexing the four admissible states
    of the stipulated reduced two-epoch additive surrogate functional. -/
structure GatePair where
  gateOpen  : Bool
  mimicryOn : Bool
  deriving Repr, DecidableEq

/-- Translational capacity parameter assigned to a `GatePair`. -/
def gatePhi (s : GatePair) (phiOpen phiClamp : Int) : Int :=
  if s.gateOpen then phiOpen else phiClamp

/-- Nonviral mimicry/necroptosis term assigned to a `GatePair`. -/
def gateKappa (s : GatePair) (kappaMax : Int) : Int :=
  if s.mimicryOn then kappaMax else 0

/-- Stipulated time-free two-epoch additive surrogate functional:
    `J(s1, s2) = (alpha1 * phi1 + kap1) + (betaH * phi1 + alpha2 * phi2 + kap2)`. -/
def twoEpochScore
    (alpha1 betaH alpha2 phiOpen phiClamp kappaMax : Int)
    (s1 s2 : GatePair) : Int :=
  let phi1 := gatePhi s1 phiOpen phiClamp
  let phi2 := gatePhi s2 phiOpen phiClamp
  let kap1 := gateKappa s1 kappaMax
  let kap2 := gateKappa s2 kappaMax
  (alpha1 * phi1 + kap1) + (betaH * phi1 + alpha2 * phi2 + kap2)

/-- Named elements of `GatePair`:
    - `clampedMimicry`: `gateOpen = false, mimicryOn = true`,
    - `openNoMimicry`: `gateOpen = true, mimicryOn = false`,
    - `jointOpenMimicry`: `gateOpen = true, mimicryOn = true` (componentwise top element). -/
def clampedMimicry : GatePair := { gateOpen := false, mimicryOn := true }
def openNoMimicry : GatePair := { gateOpen := true, mimicryOn := false }
def jointOpenMimicry : GatePair := { gateOpen := true, mimicryOn := true }

/-- Exact comparison 3a (Staged `(openNoMimicry, clampedMimicry)` vs. constant `clampedMimicry`):
    The staged pair exceeds constant `clampedMimicry` on `twoEpochScore` if and only if
    `kappaMax < (alpha1 + betaH) * (phiOpen - phiClamp)`. -/
theorem staged_score_exceeds_clamped_iff
    (alpha1 betaH alpha2 phiOpen phiClamp kappaMax : Int) :
    twoEpochScore alpha1 betaH alpha2 phiOpen phiClamp kappaMax
      clampedMimicry clampedMimicry <
    twoEpochScore alpha1 betaH alpha2 phiOpen phiClamp kappaMax
      openNoMimicry clampedMimicry <->
    kappaMax < (alpha1 + betaH) * (phiOpen - phiClamp) := by
  unfold twoEpochScore clampedMimicry openNoMimicry gatePhi gateKappa
  dsimp
  have halg :
      (alpha1 + betaH) * (phiOpen - phiClamp) =
        alpha1 * phiOpen + betaH * phiOpen -
          (alpha1 * phiClamp + betaH * phiClamp) := by
    rw [Int.add_mul, Int.mul_sub, Int.mul_sub]
    omega
  omega

/-- Exact comparison 3b (Staged `(openNoMimicry, clampedMimicry)` vs. constant `openNoMimicry`):
    The staged pair exceeds constant `openNoMimicry` on `twoEpochScore` if and only if
    `alpha2 * (phiOpen - phiClamp) < kappaMax`. -/
theorem staged_score_exceeds_open_only_iff
    (alpha1 betaH alpha2 phiOpen phiClamp kappaMax : Int) :
    twoEpochScore alpha1 betaH alpha2 phiOpen phiClamp kappaMax
      openNoMimicry openNoMimicry <
    twoEpochScore alpha1 betaH alpha2 phiOpen phiClamp kappaMax
      openNoMimicry clampedMimicry <->
    alpha2 * (phiOpen - phiClamp) < kappaMax := by
  unfold twoEpochScore clampedMimicry openNoMimicry gatePhi gateKappa
  dsimp
  have halg : alpha2 * (phiOpen - phiClamp) = alpha2 * phiOpen - alpha2 * phiClamp := by
    rw [Int.mul_sub]
  omega

/-- Finite-lattice maximization of `twoEpochScore`:
    For nonnegative weights `0 <= alpha1, betaH, alpha2`, `phiClamp <= phiOpen`, and
    `0 <= kappaMax`, `(jointOpenMimicry, jointOpenMimicry)` upper-bounds EVERY pair
    `(s1, s2)` in `GatePair x GatePair`. -/
theorem joint_gate_upper_bounds_all_pairs
    (alpha1 betaH alpha2 phiOpen phiClamp kappaMax : Int)
    (ha1 : 0 <= alpha1) (hbh : 0 <= betaH) (ha2 : 0 <= alpha2)
    (hphi : phiClamp <= phiOpen) (hkap : 0 <= kappaMax)
    (s1 s2 : GatePair) :
    twoEpochScore alpha1 betaH alpha2 phiOpen phiClamp kappaMax s1 s2 <=
    twoEpochScore alpha1 betaH alpha2 phiOpen phiClamp kappaMax
      jointOpenMimicry jointOpenMimicry := by
  have hd : 0 <= phiOpen - phiClamp := by omega
  have hp1 : 0 <= alpha1 * (phiOpen - phiClamp) := Int.mul_nonneg ha1 hd
  have hp2 : 0 <= betaH * (phiOpen - phiClamp) := Int.mul_nonneg hbh hd
  have hp3 : 0 <= alpha2 * (phiOpen - phiClamp) := Int.mul_nonneg ha2 hd
  rw [Int.mul_sub] at hp1 hp2 hp3
  cases s1 with
  | mk g1 m1 =>
    cases s2 with
    | mk g2 m2 =>
      cases g1 <;> cases m1 <;> cases g2 <;> cases m2 <;>
        (unfold twoEpochScore jointOpenMimicry gatePhi gateKappa; dsimp; omega)

/-- Strict scalar dominance of `(jointOpenMimicry, jointOpenMimicry)` over the three
    non-joint regimens when `0 < alpha1, betaH, alpha2`, `phiClamp < phiOpen`, and `0 < kappaMax`. -/
theorem joint_gate_strictly_exceeds_alternatives
    (alpha1 betaH alpha2 phiOpen phiClamp kappaMax : Int)
    (ha1 : 0 < alpha1) (hbh : 0 < betaH) (ha2 : 0 < alpha2)
    (hphi : phiClamp < phiOpen) (hkap : 0 < kappaMax) :
    twoEpochScore alpha1 betaH alpha2 phiOpen phiClamp kappaMax
      clampedMimicry clampedMimicry <
    twoEpochScore alpha1 betaH alpha2 phiOpen phiClamp kappaMax
      jointOpenMimicry jointOpenMimicry /\
    twoEpochScore alpha1 betaH alpha2 phiOpen phiClamp kappaMax
      openNoMimicry openNoMimicry <
    twoEpochScore alpha1 betaH alpha2 phiOpen phiClamp kappaMax
      jointOpenMimicry jointOpenMimicry /\
    twoEpochScore alpha1 betaH alpha2 phiOpen phiClamp kappaMax
      openNoMimicry clampedMimicry <
    twoEpochScore alpha1 betaH alpha2 phiOpen phiClamp kappaMax
      jointOpenMimicry jointOpenMimicry := by
  unfold twoEpochScore clampedMimicry openNoMimicry jointOpenMimicry gatePhi gateKappa
  dsimp
  have hd : 0 < phiOpen - phiClamp := by omega
  have hp1 : 0 < alpha1 * (phiOpen - phiClamp) := Int.mul_pos ha1 hd
  have hp2 : 0 < betaH * (phiOpen - phiClamp) := Int.mul_pos hbh hd
  have hp3 : 0 < alpha2 * (phiOpen - phiClamp) := Int.mul_pos ha2 hd
  rw [Int.mul_sub] at hp1 hp2 hp3
  exact And.intro (by omega) (And.intro (by omega) (by omega))

end PercolationHandover

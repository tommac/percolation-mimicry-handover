/-!
  PercolationHandover/Basic.lean

  Zero-dependency Lean 4.35.0 formalization of the Percolation-to-Mimicry
  Handover Law, PKR pThr446 translational threshold inflation, the sub-percolation
  serotype-rotation attrition ceiling, and Vaccinia E3L Z-alpha structural
  decoupling in oncolytic--epigenetic HERV cancer therapy.

  Uses Lean 4 core (`Init`) only and strict 7-bit ASCII source.
-/

namespace PercolationHandover

/-- Instantaneous viral net per-virion amplification rate:
    `b * phi * beta * x - (gamma + alphaAb)`, where:
    - `b` is baseline viral burst factor,
    - `phi` is unphosphorylated eIF2alpha translational capacity (governed by PKR Thr446, PDB 2A19),
    - `beta` is receptor-mediated tumor infection rate,
    - `x` is susceptible tumor cell abundance,
    - `gamma` is baseline clearance and `alphaAb` is antibody neutralization. -/
def viralNetRate (b phi beta x gamma alphaAb : Int) : Int :=
  b * phi * beta * x - (gamma + alphaAb)

/-- Exact Percolation Threshold Equivalence:
    Self-amplification (`0 < viralNetRate`) holds if and only if tumor density
    satisfies `gamma + alphaAb < b * phi * beta * x`. -/
theorem percolation_amplification_iff (b phi beta x gamma alphaAb : Int) :
    0 < viralNetRate b phi beta x gamma alphaAb <->
      gamma + alphaAb < b * phi * beta * x := by
  unfold viralNetRate
  omega

/-- Theorem 1a (Cross-Multiplied Percolation Threshold Inflation Under PKR Clamp):
    Whenever premature Day-0 HERV/ADAR1 activation phosphorylates PKR Thr446
    (`0 < phiClamp < phiOpen`) with `0 < gamma + alphaAb`, the critical tumor
    density numerator strictly inflates:
    `(gamma + alphaAb) * phiClamp < (gamma + alphaAb) * phiOpen`. -/
theorem pkr_clamp_inflates_percolation_floor
    (phiClamp phiOpen gamma alphaAb : Int)
    (hphi : phiClamp < phiOpen)
    (hclear : 0 < gamma + alphaAb) :
    (gamma + alphaAb) * phiClamp < (gamma + alphaAb) * phiOpen := by
  have hdiff : 0 < phiOpen - phiClamp := by omega
  have hprod : 0 < (gamma + alphaAb) * (phiOpen - phiClamp) := Int.mul_pos hclear hdiff
  rw [Int.mul_sub] at hprod
  omega

/-- Theorem 1b (Existence and Exact Characterization of the Premature-Abort Band):
    For any tumor density `x` lying in the intermediate band
    `gamma + alphaAb < b * phiOpen * beta * x` and `b * phiClamp * beta * x <= gamma + alphaAb`,
    an open-translation virus (`phiOpen`) strictly self-amplifies (`0 < viralNetRate`),
    whereas simultaneous Day-0 PKR activation (`phiClamp`) forces immediate viral
    stagnation or decay (`viralNetRate <= 0`). -/
theorem simultaneous_mimicry_aborts_supercritical_tumor
    (b phiClamp phiOpen beta x gamma alphaAb : Int)
    (hopen : gamma + alphaAb < b * phiOpen * beta * x)
    (hclamp : b * phiClamp * beta * x <= gamma + alphaAb) :
    0 < viralNetRate b phiOpen beta x gamma alphaAb /\
    viralNetRate b phiClamp beta x gamma alphaAb <= 0 := by
  unfold viralNetRate
  omega

/-- Concrete Witness for Theorem 1 (8.33x Percolation Inflation from ODE Parameters):
    With `phiOpen = 100` and `phiClamp = 12` (`88%` PKR translational clamp), a tumor
    of `x = 10` units (`b = 65, beta = 1, gamma = 11000, alphaAb = 0`) strictly
    amplifies when PKR is unphosphorylated (`65000 - 11000 = 54000 > 0`) but decays
    when Day-0 mimicry triggers PKR (`7800 - 11000 = -3200 <= 0`). -/
theorem witness_pkr_abort_band :
    0 < viralNetRate 65 100 1 10 11000 0 /\
    viralNetRate 65 12 1 10 11000 0 <= 0 := by
  decide

/-! ### Theorem 2: Sub-Percolation Decay and Telescoping Single-Hit Attrition Ceiling -/

/-- Theorem 2a (Universal Sub-Percolation Viral Decay):
    Once tumor burden enters the sub-percolation micrometastatic band
    `b * phi * beta * x <= gamma - delta` (`0 < delta`), even an antibody-naive
    serotype (`alphaAb = 0`) has strictly negative net replication rate `<= -delta`. -/
theorem sub_percolation_strict_decay
    (b phi beta x gamma delta : Int)
    (hsub : b * phi * beta * x <= gamma - delta) :
    viralNetRate b phi beta x gamma 0 <= -delta := by
  unfold viralNetRate
  omega

/-- Scaled partial sum `sum_{k=0}^N V(k)` of discrete viral exposures when
    `V(k + 1) <= V(k) - delta * V(k) / D`, formalized free of division via
    `V (k + 1) + delta * V k <= V k` (normalized unit time scale `D = 1` or
    absorbed rate `delta >= 1` per decay epoch). -/
def viralSum (V : Nat -> Int) : Nat -> Int
  | 0 => V 0
  | n + 1 => viralSum V n + V (n + 1)

/-- Theorem 2b (Telescoping Sub-Percolation Cumulative Exposure Ceiling):
    If a non-negative viral trajectory `V : Nat -> Int` satisfies sub-percolation
    contraction `delta * V k <= V k - V (k + 1)` at every epoch `k` (`1 <= delta`),
    then cumulative viral exposure across ANY horizon `N` is bounded above by the
    initial bolus: `delta * viralSum V N <= V 0 + delta * V 0` (exact telescoping bound). -/
theorem sub_percolation_cumulative_ceiling
    (V : Nat -> Int) (delta : Int)
    (_hnonneg : forall k, 0 <= V k)
    (hdecay : forall k, V (k + 1) + delta * V k <= V k) :
    forall N : Nat, delta * viralSum V N + V (N + 1) <= V 0 := by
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

/-- Corollary to Theorem 2b: Because `0 <= V (N + 1)`, total cumulative viral impulse
    `delta * viralSum V N` never exceeds initial dose `V 0` regardless of duration `N`. -/
theorem sub_percolation_impulse_bounded_by_bolus
    (V : Nat -> Int) (delta : Int)
    (hnonneg : forall k, 0 <= V k)
    (hdecay : forall k, V (k + 1) + delta * V k <= V k) :
    forall N : Nat, delta * viralSum V N <= V 0 := by
  intro N
  have h := sub_percolation_cumulative_ceiling V delta hnonneg hdecay N
  have hpos := hnonneg (N + 1)
  omega

/-! ### Theorem 3: Temporal Handover and Structural Z-alpha Decoupling (`E3L-Delta83N`) -/

/-- Two-domain innate-sensing state capturing independent regulation of:
    1. Right-handed A-form dsRNA -> PKR Thr446 translational gate (`pkrShielded`),
    2. Left-handed Z-form dsRNA -> ZBP1--RIPK3--MLKL necroptosis + HERV priming (`zrnaUnmasked`). -/
structure InnateGateState where
  pkrShielded  : Bool
  zrnaUnmasked : Bool
  deriving Repr, DecidableEq

/-- Effective viral translational efficiency `phi` attached to an `InnateGateState`. -/
def statePhi (s : InnateGateState) (phiOpen phiClamp : Int) : Int :=
  if s.pkrShielded then phiOpen else phiClamp

/-- Effective ZBP1 necroptotic + TAP-HERV immunogenic clearance bonus `kappaZ`. -/
def stateKappaZ (s : InnateGateState) (kappaMax : Int) : Int :=
  if s.zrnaUnmasked then kappaMax else 0

/-- Combined two-epoch tumor log-kill score:
    Epoch 1 (super-percolation viral burst proportional to `alphaV * phi_1 + kappa_1`) +
    Epoch 2 (handover necroptotic + TAP-HERV CTL phase proportional to
    `betaHandover * phi_1 + alphaV2 * phi_2 + kappa_2`), where `betaHandover * phi_1`
    captures the multiplicative dependence of Epoch-2 viral Z-RNA template and
    TAP peptide supply on Epoch-1 viral burst amplification! -/
def twoEpochKillScore
    (alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax : Int)
    (s1 s2 : InnateGateState) : Int :=
  let phi1 := statePhi s1 phiOpen phiClamp
  let phi2 := statePhi s2 phiOpen phiClamp
  let kap1 := stateKappaZ s1 kappaMax
  let kap2 := stateKappaZ s2 kappaMax
  (alphaV1 * phi1 + kap1) + (betaHandover * phi1 + alphaV2 * phi2 + kap2)

/-- Canonical Regimen States:
    - `simultaneousDay0`: Day-0 DNMTi/ADAR1i with unshielded RNA virus (`pkrShielded = false, zrnaUnmasked = true`),
    - `virusOnlyNoMimicry`: RNA virus with ADAR1 intact (`pkrShielded = true, zrnaUnmasked = false`),
    - `zalphaDecoupled`: Vaccinia `E3L-Delta83N` C-terminal dsRBM shields PKR while deleted
      N-terminal Z-alpha unmasks Z-RNA (`pkrShielded = true, zrnaUnmasked = true`). -/
def simultaneousDay0 : InnateGateState := { pkrShielded := false, zrnaUnmasked := true }
def virusOnlyNoMimicry : InnateGateState := { pkrShielded := true, zrnaUnmasked := false }
def zalphaDecoupled : InnateGateState := { pkrShielded := true, zrnaUnmasked := true }

/-- Theorem 3a (Temporal Handover Strictly Dominates Simultaneous Day-0 Co-Administration):
    Staging Epoch 1 in `virusOnlyNoMimicry` (keeping PKR unphosphorylated during super-percolation)
    followed by Epoch 2 in `simultaneousDay0` (detonating HERV/Z-RNA at peak viral load)
    strictly outperforms Day-0 simultaneous co-administration whenever the Epoch-1 viral
    amplification gain `(alphaV1 + betaHandover) * (phiOpen - phiClamp)` exceeds early
    single-epoch necroptosis `kappaMax`. -/
theorem staged_handover_strictly_dominates_simultaneous
    (alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax : Int)
    (hgain : kappaMax < (alphaV1 + betaHandover) * (phiOpen - phiClamp)) :
    twoEpochKillScore alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax
      simultaneousDay0 simultaneousDay0 <
    twoEpochKillScore alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax
      virusOnlyNoMimicry simultaneousDay0 := by
  unfold twoEpochKillScore simultaneousDay0 virusOnlyNoMimicry statePhi stateKappaZ
  dsimp
  have halg :
      (alphaV1 + betaHandover) * (phiOpen - phiClamp) =
      alphaV1 * phiOpen + betaHandover * phiOpen -
      (alphaV1 * phiClamp + betaHandover * phiClamp) := by
    rw [Int.add_mul, Int.mul_sub, Int.mul_sub]
    omega
  omega

/-- Theorem 3b (Temporal Handover Strictly Dominates Virus-Only Monotherapy):
    Whenever late Epoch-2 necroptotic + HERV-TAP gain `kappaMax` exceeds late Epoch-2
    residual viral translation loss `alphaV2 * (phiOpen - phiClamp)` (which holds once
    tumor density approaches the sub-percolation floor where `alphaV2` is small),
    staged handover strictly beats un-assisted viral monotherapy! -/
theorem staged_handover_strictly_dominates_virus_only
    (alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax : Int)
    (hlate : alphaV2 * (phiOpen - phiClamp) < kappaMax) :
    twoEpochKillScore alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax
      virusOnlyNoMimicry virusOnlyNoMimicry <
    twoEpochKillScore alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax
      virusOnlyNoMimicry simultaneousDay0 := by
  unfold twoEpochKillScore simultaneousDay0 virusOnlyNoMimicry statePhi stateKappaZ
  dsimp
  rw [Int.mul_sub] at hlate
  omega

/-- Theorem 3c (Global Pareto Supremum of Structural Z-alpha Decoupling `E3L-Delta83N`):
    For ALL positive weights `alphaV1, betaHandover, alphaV2 > 0`, `phiClamp < phiOpen`,
    and `0 < kappaMax`, structural Z-alpha decoupling (`zalphaDecoupled`) strictly
    dominates simultaneous Day-0 co-administration, virus-only monotherapy, AND even
    two-stage temporal handover! -/
theorem zalpha_decoupling_pareto_optimal
    (alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax : Int)
    (ha1 : 0 < alphaV1) (hbh : 0 < betaHandover) (ha2 : 0 < alphaV2)
    (hphi : phiClamp < phiOpen) (hkap : 0 < kappaMax) :
    twoEpochKillScore alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax
      simultaneousDay0 simultaneousDay0 <
    twoEpochKillScore alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax
      zalphaDecoupled zalphaDecoupled /\
    twoEpochKillScore alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax
      virusOnlyNoMimicry virusOnlyNoMimicry <
    twoEpochKillScore alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax
      zalphaDecoupled zalphaDecoupled /\
    twoEpochKillScore alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax
      virusOnlyNoMimicry simultaneousDay0 <
    twoEpochKillScore alphaV1 betaHandover alphaV2 phiOpen phiClamp kappaMax
      zalphaDecoupled zalphaDecoupled := by
  unfold twoEpochKillScore simultaneousDay0 virusOnlyNoMimicry zalphaDecoupled statePhi stateKappaZ
  dsimp
  have hd : 0 < phiOpen - phiClamp := by omega
  have hp1 : 0 < alphaV1 * (phiOpen - phiClamp) := Int.mul_pos ha1 hd
  have hp2 : 0 < betaHandover * (phiOpen - phiClamp) := Int.mul_pos hbh hd
  have hp3 : 0 < alphaV2 * (phiOpen - phiClamp) := Int.mul_pos ha2 hd
  rw [Int.mul_sub] at hp1 hp2 hp3
  exact And.intro (by omega) (And.intro (by omega) (by omega))

end PercolationHandover

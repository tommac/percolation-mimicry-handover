# Conditional Amplification Thresholds, Subthreshold Exposure Bounds, and Two-Epoch Gate Comparisons in a Mathematical Model of Oncolytic–Epigenetic Combination Therapy

**Tom Maciejewski** · Preprint, 2026 · [Read the paper (PDF)](paper.pdf) · [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25183706.svg)](https://doi.org/10.5281/zenodo.25183706)

## Abstract

Combining replicating oncolytic viruses with epigenetic derepression of endogenous retroviruses or modulation of innate RNA-sensing pathways creates a quantitative trade-off between viral replication capacity and host antiviral or immunogenic responses. This modeling note studies that trade-off at two delimited levels: a static heavy-atom coordinate-proximity audit of RCSB PDB \texttt{2A19} and \texttt{5U1D}, and conditional inequalities for a well-mixed four-state mass-action ODE system paired with a stipulated two-epoch additive score. In human Protein Kinase R (PKR) bound to eIF2$\alpha$ (\texttt{PDB: 2A19}), phosphothreonine \texttt{TPO 446} forms four ion-pair contacts ($\le 3.14$ \AA{}) with \texttt{Arg413}, \texttt{Arg307}, and \texttt{Lys304}, while the \texttt{eIF2$\alpha$}–PKR interface spans $27$ residue pairs within $4.0$ \AA{} ($22$ on PKR helix $\alpha$G, residues $486$–$498$). In human TAP1/TAP2 trapped by HSV-1 ICP47 (\texttt{PDB: 5U1D}), ICP47 contacts $9$ TAP1 and $51$ TAP2 residues within $4.0$ \AA{}. Analytically, we derive: (i) an instantaneous per-virion growth threshold $x_{\mathrm{thresh}}(\phi, t)$ scaling inversely with translational capacity $\phi \in (0, 1]$, separating nonpositive boundary growth from strict interior decay; (ii) a single-bolus exposure bound under uniform subthreshold confinement, plus a conditional positive lower bound on model tumor abundance; and (iii) conditional comparisons for a time-free two-epoch score over four Boolean gate states. Fifteen integer and scaled-sequence counterparts—including fractional contraction $D V_{k+1} + \delta V_k \le D V_k$ ($0 < \delta \le D$)—are checked in Lean 4.35.0, and fourth-order Runge–Kutta trajectories across three hypothetical parameter presets illustrate preset-dependent thresholds without extinction cutoffs, experimental validation, or clinical scheduling claims.

## What was done

- Direct Model-1 heavy-atom coordinate-proximity audit on RCSB PDB 2A19 and 5U1D (`anc/pdb_interface_coords_23.json`, `anc/verify_and_plot_handover.py`), separating N/O heavy-atom proximity (<= 3.5 A) from angle-validated hydrogen bonding and reporting both whole-chain (27 pairs <= 4.0 A; 32 <= 4.2 A) and PKR helix-alphaG (22 pairs <= 4.0 A) interface subsets alongside direct-lookup distances.
- Conditional well-mixed mass-action ODE inequalities (Theorems 1-2): characterizes instantaneous viral amplification threshold inflation `phi_open / phi_clamp` (distinguishing closed-boundary nonpositive growth from strict interior decay under `alpha_Ab(0) = 0`), single-bolus cumulative lytic exposure bounds under uniform future subthreshold confinement, and a conditional positive lower bound on model cell abundance `x(T)` when nonviral loss does not exceed minimum logistic growth.
- Algebraic comparisons and componentwise finite-lattice maximization of a stipulated time-free two-epoch additive surrogate score over Boolean gate pairs (Theorem 3), paired with knot-aligned fourth-order Runge-Kutta integrations of the exact displayed four-state ODE system across three hypothetical presets (`Preset_A`, `Preset_B`, `Preset_C`) and a controlled 14-day fixed-duration pulse sweep (`-48 h` to `+192 h`) with step-halving relative error <= 4.18e-8 and zero artificial extinction cutoffs.
- Zero-dependency Lean 4.35.0 formalization (`anc/lean/`, package `PercolationHandover`, 15 theorems, core `Init` only, zero `sorry`, zero custom axioms) mapped in a four-column evidence ledger, with read-only certificate and SHA-256 manifest verification (`anc/certificate_handover.json`, `anc/MANIFEST.sha256.txt`).

## Contents

| File | What it is |
|---|---|
| [`paper.pdf`](paper.pdf) | The paper (13 pages) |
| [`paper.tex`](paper.tex) | Its LaTeX source |
| [`figures/`](figures/) | Vector PDF figures included by `paper.tex` (`fig1_pkr_tap_gates.pdf`, `fig2_handover_timing_curves.pdf`). |
| [`anc/lean/`](anc/lean/) | Zero-dependency Lean 4.35.0 formalization (`PercolationHandover`, 15 theorems) and `#print axioms` audit (`AxiomAudit.lean`, `AxiomAudit-output.txt`). |
| [`anc/MANIFEST.sha256.txt`](anc/MANIFEST.sha256.txt) | SHA-256 integrity digests of the coordinate slice, committed computational certificate, and Lean source/axiom-audit artifacts. |
| [`anc/verify_and_plot_handover.py`](anc/verify_and_plot_handover.py) | Standalone Python 3 verifier (standard library only; read-only check mode by default, `--write` to regenerate) recomputing all 2A19 and 5U1D coordinate-proximity metrics, knot-aligned RK4 trajectories and step-halving convergence bounds, `anc/certificate_handover.json`, and `anc/MANIFEST.sha256.txt`. |
| [`anc/verification-output.txt`](anc/verification-output.txt) | What the scripts printed when this version was built |

## Checking the computations

```bash
python3 anc/verify_and_plot_handover.py
```

## Citing this paper

```bibtex
@misc{maciejewski2026handover,
  author = {Maciejewski, Tom},
  title  = {Conditional {Amplification} {Thresholds}, {Subthreshold} {Exposure} {Bounds}, and {Two-Epoch} {Gate} {Comparisons} in a {Mathematical} {Model} of {Oncolytic}–Epigenetic {Combination} {Therapy}},
  year   = {2026},
  note   = {Preprint},
  doi    = {10.5281/zenodo.25183706},
}
```

## Status

This is a preprint and has not been peer reviewed. If you find an error, please open an issue.

## License

The paper is licensed under [CC BY 4.0](LICENSE). The code in `anc/` and `figures/` is under the [MIT License](LICENSE-CODE).

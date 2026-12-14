# The Percolation-to-Mimicry Handover Law: Temporal PKR–ZBP1 Gating and Z-alpha Decoupling in Oncolytic–Epigenetic Cancer Therapy

**Tom Maciejewski** · Preprint, 2026 · [Read the paper (PDF)](paper.pdf) · [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25180087.svg)](https://doi.org/10.5281/zenodo.25180087)

## Abstract

Derepression of dormant Human Endogenous Retroviruses (HERVs) via DNA methyltransferase inhibitors (DNMTis) and blockade of the RNA-editing enzyme ADAR1 aim to inflame immunologically cold, low-mutational-burden solid tumors, yet combining epigenetic “viral mimicry” directly with replicating oncolytic viruses yields conflicting outcomes. Here we resolve this paradox by uniting crystal and Cryo-EM atomic geometry (RCSB PDB 2A19 and 5U1D) with analytical mass-action percolation dynamics across microsatellite-stable colorectal cancer (MSS-CRC), KRAS-mutant pancreatic ductal adenocarcinoma (PDAC), and malignant glioblastoma (GBM). In phosphorylated human Protein Kinase R (PKR) bound to eIF2$\alpha$ (PDB 2A19), phosphothreonine TPO 446 forms a four-bond electrostatic hub (Arg413 at $2.67$ \AA{}, Arg307 at $2.91$ \AA{}, Lys304 at $3.14$ \AA{}) that aligns PKR helix $\alpha$G to dock eIF2$\alpha$ (Tyr32–Ser492 at $2.58$ \AA{}) and halt viral translation. Three theorems, machine-checked in Lean 4.35.0, govern viral-epigenetic scheduling. First, simultaneous Day-0 HERV/ADAR1 activation phosphorylates PKR Thr446, inflating the critical tumor density required for viral percolation ($x_{\mathrm{crit}}$) $>8$-fold and collapsing peak viral titers $19\times$–$254\times$. Second, once oncolysis reduces any lesion below $x_{\mathrm{crit}} \approx 3.8\times 10^6$ cells, even antibody-naive serotype rotation suffers negative net growth and a telescoping single-bolus attrition ceiling. Third, delaying HERV/ADAR1–ZBP1 ignition by $72$–$96$ hours—or structurally decoupling PKR shielding from Z-RNA exposure via Z$\alpha$-deleted poxviral E3L (E3L-$\Delta$83N)—bridges super-percolation burst to ZBP1 necroptosis and TAP-exported (PDB 5U1D) HERV clearance.

## What was done

- Model-1 heavy-atom coordinate verification on RCSB PDB 2A19 and 5U1D (`anc/pdb_interface_coords_23.json`, `anc/verify_and_plot_handover.py`) quantifying the PKR pThr446 electrostatic hub, the 27-pair (<= 4.0 A), 10-hydrogen-bond PKR-eIF2alpha pedestal, and the 60-pair (9 TAP1 + 51 TAP2), 24-hydrogen-bond HSV-1 ICP47 plug blocking human TAP1/TAP2.
- Critical percolation inflation and sub-percolation ceiling theorems (Theorems 1-2): proves premature PKR Thr446 phosphorylation inflates x_crit(phi_PKR) inversely with unphosphorylated eIF2alpha capacity (trapping 10^6-3e7-cell clinical lesions in immediate viral decay), while sub-x_crit residual disease forces a telescoping cumulative single-bolus ceiling across all antibody-naive viral serotypes.
- Temporal +72-96 h handover dominance and Z-alpha structural decoupling Pareto optimality (Theorem 3): proves staged super-percolation burst followed by HERV/ADAR1-ZBP1 necroptosis strictly dominates simultaneous Day-0 co-administration and viral monotherapy, while Z-alpha-deleted poxviral E3L (`E3L-Delta83N`) achieves the two-gate Pareto supremum across MSS-CRC, PDAC, and GBM.
- Zero-dependency Lean 4.35.0 formalization (`anc/lean/`, package `PercolationHandover`, 10 theorems, core `Init` only, zero `sorry`, zero custom axioms) with recorded `#print axioms` audit (`AxiomAudit-output.txt`).

## Contents

| File | What it is |
|---|---|
| [`paper.pdf`](paper.pdf) | The paper (9 pages) |
| [`paper.tex`](paper.tex) | Its LaTeX source |
| [`figures/`](figures/) | Vector PDF figures included by `paper.tex` (`fig1_pkr_tap_gates.pdf`, `fig2_handover_timing_curves.pdf`). |
| [`anc/lean/`](anc/lean/) | Zero-dependency Lean 4.35.0 formalization (`PercolationHandover`, 10 theorems) and `#print axioms` audit (`AxiomAudit.lean`, `AxiomAudit-output.txt`). |
| [`anc/verify_and_plot_handover.py`](anc/verify_and_plot_handover.py) | Standalone Python 3 verifier (standard library only; ~1 second) recomputing all 2A19 and 5U1D heavy-atom interface counts from `anc/pdb_interface_coords_23.json`, pan-cancer scheduling trajectories and delay sweeps, `anc/certificate_handover.json`, and vector PDF figures. |
| [`anc/verification-output.txt`](anc/verification-output.txt) | What the scripts printed when this version was built |

## Checking the computations

```bash
python3 anc/verify_and_plot_handover.py
```

## Citing this paper

```bibtex
@misc{maciejewski2026handover,
  author = {Maciejewski, Tom},
  title  = {The {Percolation-to-Mimicry} {Handover} {Law}: {Temporal} {PKR}–ZBP1 {Gating} and {Z-alpha} {Decoupling} in {Oncolytic}–Epigenetic {Cancer} {Therapy}},
  year   = {2026},
  note   = {Preprint},
  doi    = {10.5281/zenodo.25180087},
}
```

## Status

This is a preprint and has not been peer reviewed. If you find an error, please open an issue.

## License

The paper is licensed under [CC BY 4.0](LICENSE). The code in `anc/` and `figures/` is under the [MIT License](LICENSE-CODE).

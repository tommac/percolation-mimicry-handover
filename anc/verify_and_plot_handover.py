#!/usr/bin/env python3
"""Deterministic coordinate-proximity auditor, knot-aligned 4th-order Runge-Kutta
(RK4) ODE solver, read-only certificate/manifest verifier, and vector PDF figure
generator for Paper 23 (v2).

Uses Python 3 standard library only (zero external dependencies).

Default mode (no flags, used in CI and sandboxed replay):
  python3 anc/verify_and_plot_handover.py
  -> Recomputes all coordinate proximity metrics, direct atom-lookup distances,
     preset amplification thresholds, RK4 trajectories, step-halving convergence
     bounds, and SHA-256 manifest digests in memory, and asserts exact equality
     against committed anc/certificate_handover.json and anc/MANIFEST.sha256.txt
     WITHOUT overwriting any file on disk.

Authoring regeneration mode:
  python3 anc/verify_and_plot_handover.py --write
  -> Writes anc/certificate_handover.json, draft/figures/*.pdf, and anc/MANIFEST.sha256.txt.
"""
import hashlib
import json
import math
import os
import sys


class VectorPDF:
    def __init__(self, width_pt, height_pt):
        self.w = float(width_pt)
        self.h = float(height_pt)
        self.cmds = []

    @staticmethod
    def _rgb(hex_color):
        h = hex_color.lstrip("#")
        return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)

    @staticmethod
    def _esc(text):
        return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    def rect_fill(self, x, y, w, h, color):
        r, g, b = self._rgb(color)
        self.cmds.append(f"q {r:.3f} {g:.3f} {b:.3f} rg {x:.2f} {y:.2f} {w:.2f} {h:.2f} re f Q")

    def line(self, x1, y1, x2, y2, color="#0b0b0b", lw=1.0, dash=None):
        r, g, b = self._rgb(color)
        d_cmd = f"[{dash[0]} {dash[1]}] 0 d " if dash else ""
        self.cmds.append(
            f"q {lw:.2f} w {d_cmd}{r:.3f} {g:.3f} {b:.3f} RG {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S Q"
        )

    def polyline(self, pts, color="#2a78d6", lw=1.8, dash=None):
        if len(pts) < 2:
            return
        r, g, b = self._rgb(color)
        d_cmd = f"[{dash[0]} {dash[1]}] 0 d " if dash else ""
        path = f"{pts[0][0]:.2f} {pts[0][1]:.2f} m " + " ".join(f"{x:.2f} {y:.2f} l" for x, y in pts[1:])
        self.cmds.append(f"q {lw:.2f} w 1 J 1 j {d_cmd}{r:.3f} {g:.3f} {b:.3f} RG {path} S Q")

    def circle(self, cx, cy, rad, fill_color, stroke_color=None, lw=0.8):
        r, g, b = self._rgb(fill_color)
        k = 0.55228475 * rad
        p = (
            f"{cx + rad:.2f} {cy:.2f} m "
            f"{cx + rad:.2f} {cy + k:.2f} {cx + k:.2f} {cy + rad:.2f} {cx:.2f} {cy + rad:.2f} c "
            f"{cx - k:.2f} {cy + rad:.2f} {cx - rad:.2f} {cy + k:.2f} {cx - rad:.2f} {cy:.2f} c "
            f"{cx - rad:.2f} {cy - k:.2f} {cx - k:.2f} {cy - rad:.2f} {cx:.2f} {cy - rad:.2f} c "
            f"{cx + k:.2f} {cy - rad:.2f} {cx + rad:.2f} {cy - k:.2f} {cx + rad:.2f} {cy:.2f} c"
        )
        if stroke_color:
            sr, sg, sb = self._rgb(stroke_color)
            self.cmds.append(f"q {lw:.2f} w {r:.3f} {g:.3f} {b:.3f} rg {sr:.3f} {sg:.3f} {sb:.3f} RG {p} B Q")
        else:
            self.cmds.append(f"q {r:.3f} {g:.3f} {b:.3f} rg {p} f Q")

    def text(self, x, y, s, size=8.5, color="#0b0b0b", bold=False, align="left", rotate90=False):
        r, g, b = self._rgb(color)
        font = "/F2" if bold else "/F1"
        est_w = len(s) * size * (0.54 if bold else 0.50)
        if rotate90:
            dy = -est_w * 0.5 if align == "center" else 0.0
            self.cmds.append(
                f"q {r:.3f} {g:.3f} {b:.3f} rg BT {font} {size:.1f} Tf 0 1 -1 0 {x:.2f} {y + dy:.2f} Tm ({self._esc(s)}) Tj ET Q"
            )
            return
        dx = 0.0
        if align == "center":
            dx = -est_w * 0.5
        elif align == "right":
            dx = -est_w
        self.cmds.append(
            f"q {r:.3f} {g:.3f} {b:.3f} rg BT {font} {size:.1f} Tf {x + dx:.2f} {y:.2f} Td ({self._esc(s)}) Tj ET Q"
        )

    def to_bytes(self):
        stream = "\n".join(self.cmds).encode("ascii")
        objs = [
            b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
            b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
            (
                f"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.w:.1f} {self.h:.1f}] "
                f"/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>\nendobj\n"
            ).encode("ascii"),
            b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
            b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n",
            f"6 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream\nendobj\n",
        ]
        out = bytearray(b"%PDF-1.4\n")
        offsets = []
        for o in objs:
            offsets.append(len(out))
            out.extend(o)
        xref_pos = len(out)
        out.extend(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("ascii"))
        for off in offsets:
            out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
        out.extend(
            f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
        )
        return bytes(out)

    def save(self, filepath):
        data = self.to_bytes()
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "wb") as fh:
            fh.write(data)
        return len(data)


# ---------------------------------------------------------------------------
# 1. Direct Coordinate-Slice Audit of RCSB PDB 2A19 and 5U1D
# ---------------------------------------------------------------------------
POS_ATOMS = {("ARG", "NH1"), ("ARG", "NH2"), ("ARG", "NE"), ("LYS", "NZ"), ("HIS", "ND1"), ("HIS", "NE2")}
NEG_ATOMS = {
    ("ASP", "OD1"), ("ASP", "OD2"), ("GLU", "OE1"), ("GLU", "OE2"),
    ("TPO", "O1P"), ("TPO", "O2P"), ("TPO", "O3P"),
}

# Every witness pair is looked up directly by (chain, resname, resseq, atom) in pdb_interface_coords_23.json
NAMED_WITNESS_SPECS = {
    "2A19": [
        {"label": "eIF2a_TYR32.OH -- PKR_SER492.OG", "a1": ("A", "TYR", "32", "OH"), "a2": ("B", "SER", "492", "OG"), "expected": 2.58, "kind": "N/O proximity"},
        {"label": "PKR_TPO446.O2P -- PKR_ARG413.NH1", "a1": ("B", "TPO", "446", "O2P"), "a2": ("B", "ARG", "413", "NH1"), "expected": 2.67, "kind": "ion-pair candidate"},
        {"label": "eIF2a_GLU28.OE2 -- PKR_LEU452.N", "a1": ("A", "GLU", "28", "OE2"), "a2": ("B", "LEU", "452", "N"), "expected": 2.68, "kind": "N/O proximity"},
        {"label": "PKR_TPO446.O1P -- PKR_ARG413.NH2", "a1": ("B", "TPO", "446", "O1P"), "a2": ("B", "ARG", "413", "NH2"), "expected": 2.86, "kind": "ion-pair candidate"},
        {"label": "PKR_TPO446.O3P -- PKR_ARG307.NH2", "a1": ("B", "TPO", "446", "O3P"), "a2": ("B", "ARG", "307", "NH2"), "expected": 2.91, "kind": "ion-pair candidate"},
        {"label": "eIF2a_LYS79.NZ -- PKR_GLU490.OE1", "a1": ("A", "LYS", "79", "NZ"), "a2": ("B", "GLU", "490", "OE1"), "expected": 2.94, "kind": "ion-pair candidate"},
        {"label": "eIF2a_LYS79.NZ -- PKR_ASP486.OD1", "a1": ("A", "LYS", "79", "NZ"), "a2": ("B", "ASP", "486", "OD1"), "expected": 3.00, "kind": "ion-pair candidate"},
        {"label": "PKR_TPO446.O3P -- PKR_LYS304.NZ", "a1": ("B", "TPO", "446", "O3P"), "a2": ("B", "LYS", "304", "NZ"), "expected": 3.14, "kind": "ion-pair candidate"},
    ],
    "5U1D": [
        {"label": "ICP47_ARG26.NH1 -- TAP2_ASP432.OD2", "a1": ("X", "ARG", "26", "NH1"), "a2": ("B", "ASP", "432", "OD2"), "expected": 2.65, "kind": "ion-pair candidate"},
        {"label": "ICP47_ARG26.NH1 -- TAP2_ASN436.OD1", "a1": ("X", "ARG", "26", "NH1"), "a2": ("B", "ASN", "436", "OD1"), "expected": 2.68, "kind": "N/O proximity"},
        {"label": "ICP47_PRO55.O -- TAP2_TYR477.OH", "a1": ("X", "PRO", "55", "O"), "a2": ("B", "TYR", "477", "OH"), "expected": 2.72, "kind": "N/O proximity"},
        {"label": "ICP47_ALA40.O -- TAP2_ASN250.ND2", "a1": ("X", "ALA", "40", "O"), "a2": ("B", "ASN", "250", "ND2"), "expected": 2.73, "kind": "N/O proximity"},
        {"label": "ICP47_ASN14.ND2 -- TAP1_GLN456.OE1", "a1": ("X", "ASN", "14", "ND2"), "a2": ("A", "GLN", "456", "OE1"), "expected": 2.89, "kind": "N/O proximity"},
        {"label": "ICP47_LEU51.O -- TAP1_SER372.O", "a1": ("X", "LEU", "51", "O"), "a2": ("A", "SER", "372", "O"), "expected": 3.00, "kind": "O...O proximity (non-H-bond)"},
        {"label": "ICP47_LYS31.NZ -- TAP1_SER298.OG", "a1": ("X", "LYS", "31", "NZ"), "a2": ("A", "SER", "298", "OG"), "expected": 3.33, "kind": "N/O proximity"},
    ],
}


def audit_coordinates(coords_path):
    with open(coords_path, "rb") as fh:
        raw_bytes = fh.read()
    slice_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    blob = json.loads(raw_bytes.decode("utf-8"))
    ats2 = blob["structures"]["2A19"]["atoms"]
    ats5 = blob["structures"]["5U1D"]["atoms"]

    def count_metrics(g1, g2, d_cut=4.0):
        res_pairs, no_prox, res_ion = set(), set(), set()
        for a in g1:
            for b in g2:
                if a[0] == b[0] and a[2] == b[2]:
                    continue
                d = math.sqrt((a[5] - b[5]) ** 2 + (a[6] - b[6]) ** 2 + (a[7] - b[7]) ** 2)
                if d <= d_cut:
                    rk = ((a[0], a[1], a[2]), (b[0], b[1], b[2]))
                    ak = ((a[0], a[1], a[2], a[3]), (b[0], b[1], b[2], b[3]))
                    res_pairs.add(rk)
                    if d <= 3.5 and a[4] in {"N", "O"} and b[4] in {"N", "O"}:
                        no_prox.add(ak)
                    if ((a[1], a[3]) in POS_ATOMS and (b[1], b[3]) in NEG_ATOMS) or (
                        (b[1], b[3]) in POS_ATOMS and (a[1], a[3]) in NEG_ATOMS
                    ):
                        res_ion.add(rk)
        return {
            "res_pairs_within_cutoff": len(res_pairs),
            "no_heavy_atom_pairs_3p5A": len(no_prox),
            "ion_pair_res_candidates_within_cutoff": len(res_ion),
        }

    tbl = {
        "2A19_TPO446_intramolecular_4p0A": count_metrics(
            [a for a in ats2 if a[0] == "B" and a[2] == "446"],
            [a for a in ats2 if a[0] == "B" and abs(int(a[2]) - 446) > 1],
            4.0,
        ),
        "2A19_eIF2a_chainA_vs_PKR_chainB_whole_4p0A": count_metrics(
            [a for a in ats2 if a[0] == "A"],
            [a for a in ats2 if a[0] == "B"],
            4.0,
        ),
        "2A19_eIF2a_chainA_vs_PKR_chainB_whole_4p2A": count_metrics(
            [a for a in ats2 if a[0] == "A"],
            [a for a in ats2 if a[0] == "B"],
            4.2,
        ),
        "2A19_eIF2a_chainA_vs_PKR_helix_alphaG_486_498_4p0A": count_metrics(
            [a for a in ats2 if a[0] == "A"],
            [a for a in ats2 if a[0] == "B" and 486 <= int(a[2]) <= 498],
            4.0,
        ),
        "5U1D_ICP47_chainX_vs_TAP1_chainA_4p0A": count_metrics(
            [a for a in ats5 if a[0] == "X"],
            [a for a in ats5 if a[0] == "A"],
            4.0,
        ),
        "5U1D_ICP47_chainX_vs_TAP2_chainB_4p0A": count_metrics(
            [a for a in ats5 if a[0] == "X"],
            [a for a in ats5 if a[0] == "B"],
            4.0,
        ),
    }

    if tbl["2A19_TPO446_intramolecular_4p0A"] != {
        "res_pairs_within_cutoff": 6, "no_heavy_atom_pairs_3p5A": 5, "ion_pair_res_candidates_within_cutoff": 3
    }:
        raise RuntimeError(f"Unexpected 2A19 TPO446 counts: {tbl['2A19_TPO446_intramolecular_4p0A']}")
    if tbl["2A19_eIF2a_chainA_vs_PKR_chainB_whole_4p0A"] != {
        "res_pairs_within_cutoff": 27, "no_heavy_atom_pairs_3p5A": 10, "ion_pair_res_candidates_within_cutoff": 2
    }:
        raise RuntimeError(f"Unexpected 2A19 whole-chain 4.0A counts: {tbl['2A19_eIF2a_chainA_vs_PKR_chainB_whole_4p0A']}")
    if tbl["2A19_eIF2a_chainA_vs_PKR_chainB_whole_4p2A"]["res_pairs_within_cutoff"] != 32:
        raise RuntimeError("Unexpected 2A19 whole-chain 4.2A count")
    if tbl["2A19_eIF2a_chainA_vs_PKR_helix_alphaG_486_498_4p0A"] != {
        "res_pairs_within_cutoff": 22, "no_heavy_atom_pairs_3p5A": 7, "ion_pair_res_candidates_within_cutoff": 2
    }:
        raise RuntimeError(f"Unexpected 2A19 helix-alphaG counts: {tbl['2A19_eIF2a_chainA_vs_PKR_helix_alphaG_486_498_4p0A']}")
    if tbl["5U1D_ICP47_chainX_vs_TAP1_chainA_4p0A"] != {
        "res_pairs_within_cutoff": 9, "no_heavy_atom_pairs_3p5A": 5, "ion_pair_res_candidates_within_cutoff": 0
    }:
        raise RuntimeError("Unexpected 5U1D TAP1 counts")
    if tbl["5U1D_ICP47_chainX_vs_TAP2_chainB_4p0A"] != {
        "res_pairs_within_cutoff": 51, "no_heavy_atom_pairs_3p5A": 19, "ion_pair_res_candidates_within_cutoff": 4
    }:
        raise RuntimeError("Unexpected 5U1D TAP2 counts")

    # Verify unmodeled residues 49..56 in 2A19 Chain A directly from coordinate slice
    modeled_a = sorted({int(a[2]) for a in ats2 if a[0] == "A"})
    missing_45_60 = [r for r in range(45, 61) if r not in set(modeled_a)]
    if missing_45_60 != [49, 50, 51, 52, 53, 54, 55, 56]:
        raise RuntimeError(f"Unexpected unmodeled gap in 2A19 Chain A: {missing_45_60}")

    # Direct atom lookup for all named distance witnesses (no separate hardcoded coordinates)
    witnesses = {}
    for sid, specs in NAMED_WITNESS_SPECS.items():
        idx = {(a[0], a[1], a[2], a[3]): a for a in blob["structures"][sid]["atoms"]}
        rows = []
        for sp in specs:
            if sp["a1"] not in idx or sp["a2"] not in idx:
                raise RuntimeError(f"Atom missing from {sid} slice: {sp}")
            p1, p2 = idx[sp["a1"]], idx[sp["a2"]]
            d = math.sqrt((p1[5] - p2[5]) ** 2 + (p1[6] - p2[6]) ** 2 + (p1[7] - p2[7]) ** 2)
            d_r2 = round(d, 2)
            if d_r2 != sp["expected"]:
                raise RuntimeError(f"Distance mismatch on {sp['label']}: {d_r2} vs {sp['expected']}")
            rows.append({
                "pair": sp["label"],
                "distance_A": d_r2,
                "distance_exact_4dp": round(d, 4),
                "classification": sp["kind"],
            })
        witnesses[sid] = rows

    provenance = {
        "coordinate_slice_file": "anc/pdb_interface_coords_23.json",
        "coordinate_slice_sha256": slice_sha256,
        "selection_note": blob["selection_note"],
        "2A19_rcsb_mmcif_sha256": blob["structures"]["2A19"]["rcsb_mmcif_sha256"],
        "2A19_slice_atom_count": len(ats2),
        "2A19_chainA_unmodeled_residues_in_45_60": missing_45_60,
        "5U1D_rcsb_mmcif_sha256": blob["structures"]["5U1D"]["rcsb_mmcif_sha256"],
        "5U1D_slice_atom_count": len(ats5),
    }
    return provenance, tbl, witnesses


# ---------------------------------------------------------------------------
# 2. Exact Knot-Aligned 4-State RK4 Dynamical System (Matching Displayed Equations)
# ---------------------------------------------------------------------------
SHARED_PARAMS = {
    "x0": 2.5e7,          # initial viable tumor cell abundance (cells)
    "K": 5.0e8,           # carrying capacity (cells)
    "V0": 1.2e6,          # viral bolus administered at t = 0 (virions)
    "Tc0": 0.04,          # initial effector T-cell state (dimensionless units)
    "Ab0": 0.0,           # initial neutralizing antibody state at t0 (dimensionless units)
    "b": 65.0,            # intrinsic viral burst factor (virions / infected cell)
    "phi_open": 1.0,      # unclamped translational capacity fraction
    "gamma": 1.1,         # baseline viral clearance rate (day^-1)
    "W_pulse": 14.0,      # fixed pulse width W (days) for controlled timing sweep
    "kappa_Ab": 10.0,     # neutralizing antibody clearance coefficient (day^-1)
    "k_Ab": 0.55,         # antibody maturation rate after t_Ab (day^-1)
    "A_max": 3.2,         # asymptotic antibody level (dimensionless)
    "t_Ab": 7.5,          # antibody maturation onset post-virus (days)
    "t_PD1": 6.5,         # checkpoint multiplier onset post-virus (days)
    "Pi_max": 2.6,        # checkpoint multiplier level for t >= t_PD1
    "H0": 0.18,           # baseline antigen presentation weight
    "V_Z": 8.0e7,         # half-saturation viral load for Z-RNA rate term (virions)
    "eta_T": 0.095,       # effector killing coefficient (day^-1)
    "M": 1.2e8,           # effector killing half-saturation abundance (cells)
    "sigma_T": 0.26,      # effector expansion coefficient (day^-1)
    "S_V": 2.5e7,         # lytic immunogenic scaling constant (cells)
    "S_Z": 1.2e7,         # necroptotic immunogenic scaling constant (cells)
    "T_sat": 15.0,        # effector self-regulation half-saturation
    "delta_T": 0.035,     # effector turnover rate (day^-1)
}

# Hypothetical illustrative parameter presets (exact match to Lean preset_initial_rates_exact)
ILLUSTRATIVE_PRESETS = {
    "Preset_A": {
        "description": "High translational clamp preset (MSS-CRC-motivated hypothetical parameters)",
        "r": 0.18, "beta": 4.4e-9, "phi_clamp": 0.12, "H_mim": 3.8, "kZ0": 0.025, "kZV": 0.65,
    },
    "Preset_B": {
        "description": "Moderate translational clamp preset (PDAC-motivated hypothetical parameters)",
        "r": 0.17, "beta": 3.8e-9, "phi_clamp": 0.20, "H_mim": 3.4, "kZ0": 0.025, "kZV": 0.65,
    },
    "Preset_C": {
        "description": "Intermediate translational clamp preset (GBM-motivated hypothetical parameters)",
        "r": 0.15, "beta": 4.8e-9, "phi_clamp": 0.14, "H_mim": 3.3, "kZ0": 0.024, "kZV": 0.60,
    },
}


def compute_preset_thresholds():
    out = {}
    b = SHARED_PARAMS["b"]
    po = SHARED_PARAMS["phi_open"]
    gam = SHARED_PARAMS["gamma"]
    x0 = SHARED_PARAMS["x0"]
    for pk, cp in ILLUSTRATIVE_PRESETS.items():
        beta = cp["beta"]
        pc = cp["phi_clamp"]
        x_open = gam / (b * po * beta)
        x_clamp = gam / (b * pc * beta)
        rate_open = b * po * beta * x0 - gam
        rate_clamp = b * pc * beta * x0 - gam
        out[pk] = {
            "x_thresh_open_cells": round(x_open, 1),
            "x_thresh_clamp_cells": round(x_clamp, 1),
            "threshold_inflation_ratio": round(po / pc, 4),
            "initial_per_virion_rate_open_per_day": round(rate_open, 6),
            "initial_per_virion_rate_clamp_per_day": round(rate_clamp, 6),
            "x0_inside_strict_abort_band": bool(x_open < x0 < x_clamp),
        }
    if not (out["Preset_A"]["x0_inside_strict_abort_band"] and out["Preset_C"]["x0_inside_strict_abort_band"]):
        raise RuntimeError("Presets A and C must place x0 inside their strict abort band")
    if out["Preset_B"]["x0_inside_strict_abort_band"]:
        raise RuntimeError("Preset B has x0 > x_thresh_clamp and must NOT be labeled inside the abort band")
    return out


def _rhs(y, cp, u_clamp, u_Z, ab_on, pd1_mult):
    x, v, tc, ab = y
    sp = SHARED_PARAMS
    phi = cp["phi_clamp"] if u_clamp else sp["phi_open"]
    kz = (cp["kZ0"] + cp["kZV"] * (v / (v + sp["V_Z"]))) if u_Z else 0.0
    H = sp["H0"] + (cp["H_mim"] if u_Z else 0.0)
    inf = cp["beta"] * v * x
    ctl = sp["eta_T"] * H * pd1_mult * tc * x / (1.0 + x / sp["M"])
    dx = cp["r"] * x * (1.0 - x / sp["K"]) - inf - kz * x - ctl
    dv = (sp["b"] * phi * cp["beta"] * x - sp["gamma"] - sp["kappa_Ab"] * ab) * v
    icd = (inf / sp["S_V"]) + (kz * x / sp["S_Z"])
    dtc = sp["sigma_T"] * icd * H * pd1_mult / (1.0 + tc / sp["T_sat"]) - sp["delta_T"] * tc
    dab = (sp["k_Ab"] * (sp["A_max"] - ab)) if ab_on else 0.0
    return (dx, dv, dtc, dab)


def integrate_rk4(preset_key, mode, tau_days=0.0, dt_max=0.005, t_end=45.0, record_step=0.25):
    """Knot-aligned classical 4th-order Runge-Kutta integrator for (x, V, Tc, Ab).
    Records initial state at t = t0 BEFORE stepping, aligns exact knots at all
    indicator discontinuities {t0, 0, tau, tau + W, t_PD1, t_Ab, t_end}, and
    applies zero artificial extinction cutoffs (x(t) > 0 for all finite t).
    """
    cp = ILLUSTRATIVE_PRESETS[preset_key]
    sp = SHARED_PARAMS
    W = sp["W_pulse"]
    t0 = min(0.0, tau_days) if mode == "timed_pulse" else 0.0

    knots = {t0, 0.0, sp["t_PD1"], sp["t_Ab"], t_end}
    if mode == "timed_pulse":
        if t0 <= tau_days <= t_end:
            knots.add(tau_days)
        if t0 <= tau_days + W <= t_end:
            knots.add(tau_days + W)
    elif mode == "decoupled_pulse":
        knots.add(W)
    if record_step is not None:
        n_rec = int(round((t_end - 0.0) / record_step))
        for k in range(n_rec + 1):
            tk = round(k * record_step, 6)
            if t0 <= tk <= t_end:
                knots.add(tk)
    knots = sorted(k for k in knots if t0 <= k <= t_end)

    y = (sp["x0"], sp["V0"] if t0 == 0.0 else 0.0, sp["Tc0"], sp["Ab0"])
    peak_v = y[1]
    t_peak_v = 0.0
    series = []
    if record_step is not None and t0 == 0.0:
        series.append({"t": 0.0, "x": y[0], "v": y[1], "tc": y[2], "ab": y[3]})

    for i in range(len(knots) - 1):
        a, b_end = knots[i], knots[i + 1]
        if b_end <= a:
            continue
        if a == 0.0 and t0 < 0.0:
            y = (y[0], sp["V0"], y[2], y[3])
            if y[1] > peak_v:
                peak_v = y[1]
                t_peak_v = 0.0
            if record_step is not None:
                series.append({"t": 0.0, "x": y[0], "v": y[1], "tc": y[2], "ab": y[3]})

        t_mid = 0.5 * (a + b_end)
        if mode == "virus_only":
            u_clamp, u_Z = False, False
        elif mode == "timed_pulse":
            in_pulse = (tau_days <= t_mid < tau_days + W)
            u_clamp, u_Z = in_pulse, in_pulse
        elif mode == "decoupled_pulse":
            in_pulse = (0.0 <= t_mid < W)
            u_clamp, u_Z = False, in_pulse
        else:
            raise ValueError(f"Unknown mode: {mode}")

        ab_on = (t_mid >= sp["t_Ab"])
        pd1_mult = sp["Pi_max"] if (t_mid >= sp["t_PD1"]) else 1.0

        n_steps = max(1, int(math.ceil((b_end - a) / dt_max - 1e-12)))
        h = (b_end - a) / n_steps
        for s in range(n_steps):
            k1 = _rhs(y, cp, u_clamp, u_Z, ab_on, pd1_mult)
            y2 = (y[0] + 0.5 * h * k1[0], y[1] + 0.5 * h * k1[1], y[2] + 0.5 * h * k1[2], y[3] + 0.5 * h * k1[3])
            k2 = _rhs(y2, cp, u_clamp, u_Z, ab_on, pd1_mult)
            y3 = (y[0] + 0.5 * h * k2[0], y[1] + 0.5 * h * k2[1], y[2] + 0.5 * h * k2[2], y[3] + 0.5 * h * k2[3])
            k3 = _rhs(y3, cp, u_clamp, u_Z, ab_on, pd1_mult)
            y4 = (y[0] + h * k3[0], y[1] + h * k3[1], y[2] + h * k3[2], y[3] + h * k3[3])
            k4 = _rhs(y4, cp, u_clamp, u_Z, ab_on, pd1_mult)
            y = (
                y[0] + (h / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0]),
                y[1] + (h / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1]),
                y[2] + (h / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2]),
                y[3] + (h / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3]),
            )
            if not (y[0] > 0.0 and y[1] >= 0.0 and y[2] >= 0.0 and y[3] >= 0.0):
                raise RuntimeError(f"Positivity invariant violated at {preset_key} {mode}: {y}")
            if y[1] > peak_v:
                peak_v = y[1]
                t_peak_v = a + (s + 1) * h

        if record_step is not None and b_end >= 0.0:
            q = b_end / record_step
            if abs(q - round(q)) < 1e-7:
                series.append({"t": round(b_end, 4), "x": y[0], "v": y[1], "tc": y[2], "ab": y[3]})

    return {
        "series": series,
        "peak_v": peak_v,
        "t_peak_v_hours": t_peak_v * 24.0,
        "day45_x": y[0],
        "day45_v": y[1],
        "day45_tc": y[2],
        "day45_ab": y[3],
        "log10_ratio_x0_over_x45": math.log10(sp["x0"] / y[0]),
    }


# ---------------------------------------------------------------------------
# 3. Publication Vector PDF Figures
# ---------------------------------------------------------------------------
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e6e5e1"


def draw_fig1(witnesses, out_pdf):
    pdf = VectorPDF(512, 228)
    # Panel A: Coordinate-derived heavy-atom N/O proximity distances (PDB 2A19 & 5U1D)
    ax_x, ax_y, ax_w, ax_h = 158, 36, 136, 162
    pdf.text(ax_x - 146, ax_y + ax_h + 12, "a  Coordinate N/O proximity distances (2A19 & 5U1D)", size=8.5, bold=True)
    for xv in [2.0, 2.5, 3.0, 3.5]:
        px = ax_x + (xv - 2.0) / 1.65 * ax_w
        pdf.line(px, ax_y, px, ax_y + ax_h, color=GRID, lw=0.6)
        pdf.text(px, ax_y - 11, f"{xv:.1f}", size=7.3, color=MUTED, align="center")
    px35 = ax_x + (3.5 - 2.0) / 1.65 * ax_w
    pdf.line(px35, ax_y, px35, ax_y + ax_h, color=MUTED, lw=0.8, dash=(3, 2))
    pdf.line(ax_x, ax_y, ax_x + ax_w, ax_y, color=MUTED, lw=0.8)
    pdf.line(ax_x, ax_y, ax_x, ax_y + ax_h, color=MUTED, lw=0.8)
    pdf.text(ax_x + ax_w * 0.5, ax_y - 24, "Heavy-atom Euclidean distance (A)", size=7.8, align="center")

    d2 = {w["pair"]: w["distance_A"] for w in witnesses["2A19"]}
    d5 = {w["pair"]: w["distance_A"] for w in witnesses["5U1D"]}
    bars = [
        ("2A19 Tyr32-Ser492", d2["eIF2a_TYR32.OH -- PKR_SER492.OG"], BLUE),
        ("2A19 TPO446-Arg413(NH1)*", d2["PKR_TPO446.O2P -- PKR_ARG413.NH1"], YELLOW),
        ("2A19 Glu28-Leu452", d2["eIF2a_GLU28.OE2 -- PKR_LEU452.N"], BLUE),
        ("2A19 TPO446-Arg413(NH2)*", d2["PKR_TPO446.O1P -- PKR_ARG413.NH2"], YELLOW),
        ("2A19 TPO446-Arg307*", d2["PKR_TPO446.O3P -- PKR_ARG307.NH2"], YELLOW),
        ("2A19 Lys79-Glu490*", d2["eIF2a_LYS79.NZ -- PKR_GLU490.OE1"], BLUE),
        ("2A19 TPO446-Lys304*", d2["PKR_TPO446.O3P -- PKR_LYS304.NZ"], YELLOW),
        ("5U1D Arg26-Asp432*", d5["ICP47_ARG26.NH1 -- TAP2_ASP432.OD2"], ORANGE),
        ("5U1D Arg26-Asn436", d5["ICP47_ARG26.NH1 -- TAP2_ASN436.OD1"], ORANGE),
        ("5U1D Pro55-Tyr477", d5["ICP47_PRO55.O -- TAP2_TYR477.OH"], ORANGE),
        ("5U1D Asn14-Gln456", d5["ICP47_ASN14.ND2 -- TAP1_GLN456.OE1"], ORANGE),
        ("5U1D Lys31-Ser298", d5["ICP47_LYS31.NZ -- TAP1_SER298.OG"], ORANGE),
    ]
    row_h = ax_h / len(bars)
    for idx, (lbl, dval, col) in enumerate(reversed(bars)):
        yc = ax_y + (idx + 0.5) * row_h
        bw = (dval - 2.0) / 1.65 * ax_w
        pdf.rect_fill(ax_x, yc - row_h * 0.30, bw, row_h * 0.60, col)
        pdf.text(ax_x - 4, yc - 2.3, lbl, size=6.5, color=INK, align="right")
        pdf.text(ax_x + bw + 3, yc - 2.3, f"{dval:.2f}", size=6.4, color=MUTED)

    # Panel B: Preset-dependent initial amplification threshold x_thresh(phi, 0)
    bx_x, bx_y, bx_w, bx_h = 342, 36, 154, 162
    pdf.text(bx_x - 10, bx_y + bx_h + 12, "b  Preset thresholds x_thresh(phi, 0) vs x(0)", size=8.5, bold=True)
    for pv in [0.1, 0.25, 0.5, 0.75, 1.0]:
        px = bx_x + ((pv - 0.08) / 0.92) * bx_w
        pdf.line(px, bx_y, px, bx_y + bx_h, color=GRID, lw=0.6)
        pdf.text(px, bx_y - 11, f"{pv:.2f}", size=7.1, color=MUTED, align="center")
    ymin, ymax = 6.2, 8.0
    for lv in [6.5, 7.0, 7.5, 8.0]:
        py = bx_y + ((lv - ymin) / (ymax - ymin)) * bx_h
        pdf.line(bx_x, py, bx_x + bx_w, py, color=GRID, lw=0.6)
        pdf.text(bx_x - 4, py - 2.5, f"10^{lv:.1f}", size=6.7, color=MUTED, align="right")

    # Reference line at x(0) = 2.5e7 cells
    py_x0 = bx_y + ((math.log10(SHARED_PARAMS["x0"]) - ymin) / (ymax - ymin)) * bx_h
    pdf.line(bx_x, py_x0, bx_x + bx_w, py_x0, color=INK, lw=0.8, dash=(3, 2))
    pdf.text(bx_x + bx_w - 3, py_x0 + 3.5, "x(0) = 2.5e7 cells", size=6.5, color=INK, align="right")

    pdf.line(bx_x, bx_y, bx_x + bx_w, bx_y, color=MUTED, lw=0.8)
    pdf.line(bx_x, bx_y, bx_x, bx_y + bx_h, color=MUTED, lw=0.8)
    pdf.text(bx_x + bx_w * 0.5, bx_y - 24, "Translational capacity parameter phi", size=7.5, align="center")
    pdf.text(bx_x - 32, bx_y + bx_h * 0.5, "Amplification threshold (cells)", size=7.4, align="center", rotate90=True)

    p_styles = [("Preset_A", BLUE, "Preset A (phi_c=0.12)"), ("Preset_B", ORANGE, "Preset B (phi_c=0.20)"), ("Preset_C", AQUA, "Preset C (phi_c=0.14)")]
    for idx, (pk, col, lbl) in enumerate(p_styles):
        cp = ILLUSTRATIVE_PRESETS[pk]
        pts = []
        for k in range(93):
            phi = 0.08 + k * 0.01
            xt = SHARED_PARAMS["gamma"] / (SHARED_PARAMS["b"] * phi * cp["beta"])
            px = bx_x + ((phi - 0.08) / 0.92) * bx_w
            py = bx_y + ((math.log10(xt) - ymin) / (ymax - ymin)) * bx_h
            pts.append((px, py))
        pdf.polyline(pts, color=col, lw=1.6)
        pc = cp["phi_clamp"]
        xt_c = SHARED_PARAMS["gamma"] / (SHARED_PARAMS["b"] * pc * cp["beta"])
        px_c = bx_x + ((pc - 0.08) / 0.92) * bx_w
        py_c = bx_y + ((math.log10(xt_c) - ymin) / (ymax - ymin)) * bx_h
        pdf.circle(px_c, py_c, 2.8, col, "#ffffff", lw=0.7)
        ly = bx_y + bx_h - 14 - idx * 10.5
        pdf.line(bx_x + bx_w - 86, ly + 2.3, bx_x + bx_w - 74, ly + 2.3, color=col, lw=1.6)
        pdf.text(bx_x + bx_w - 71, ly, lbl, size=6.5, color=INK)

    pdf.save(out_pdf)


def draw_fig2(runs_a, delay_sweeps, out_pdf):
    pdf = VectorPDF(512, 214)
    # Panel A: Preset A 45-day RK4 trajectories (strictly positive continuum values)
    ax_x, ax_y, ax_w, ax_h = 48, 38, 196, 142
    pdf.text(ax_x - 4, ax_y + ax_h + 11, "a  Preset A RK4 trajectories (x(0) = 2.5e7)", size=8.5, bold=True)
    for tv in [0, 15, 30, 45]:
        px = ax_x + (tv / 45.0) * ax_w
        pdf.line(px, ax_y, px, ax_y + ax_h, color=GRID, lw=0.6)
        pdf.text(px, ax_y - 11, str(tv), size=7.2, color=MUTED, align="center")
    ymin_a, ymax_a = 2.5, 8.5
    for lv in [3, 4, 5, 6, 7, 8]:
        py = ax_y + ((lv - ymin_a) / (ymax_a - ymin_a)) * ax_h
        pdf.line(ax_x, py, ax_x + ax_w, py, color=GRID, lw=0.6)
        pdf.text(ax_x - 4, py - 2.5, f"10^{lv}", size=6.8, color=MUTED, align="right")

    # Open threshold x_thresh(1.0, 0) = 3.85e6 cells (log10 = 6.585)
    pyc = ax_y + ((math.log10(3.8461538e6) - ymin_a) / (ymax_a - ymin_a)) * ax_h
    pdf.line(ax_x, pyc, ax_x + ax_w, pyc, color=MUTED, lw=0.7, dash=(2, 2))
    pdf.text(ax_x + ax_w - 3, pyc + 3, "x_thresh(phi_open)", size=6.3, color=MUTED, align="right")

    pdf.line(ax_x, ax_y, ax_x + ax_w, ax_y, color=MUTED, lw=0.8)
    pdf.line(ax_x, ax_y, ax_x, ax_y + ax_h, color=MUTED, lw=0.8)
    pdf.text(ax_x + ax_w * 0.5, ax_y - 24, "Time t post-viral bolus (days)", size=7.6, align="center")
    pdf.text(ax_x - 33, ax_y + ax_h * 0.5, "Model cell abundance x(t)", size=7.5, align="center", rotate90=True)

    reg_styles = [
        ("virus_only", MUTED, (3, 2), "Virus only (u_clamp=0, u_Z=0)"),
        ("simultaneous_0h", ORANGE, None, "Simultaneous 0h 14d pulse"),
        ("staged_24h", BLUE, None, "Staged +24h 14d pulse"),
        ("decoupled_pulse_0h", AQUA, None, "Decoupled gate (u_clamp=0, u_Z=pulse)"),
    ]
    for idx, (rk, col, dsh, lbl) in enumerate(reg_styles):
        pts = []
        for r in runs_a[rk]["series"]:
            lv = math.log10(r["x"])
            pts.append((ax_x + (r["t"] / 45.0) * ax_w, ax_y + ((lv - ymin_a) / (ymax_a - ymin_a)) * ax_h))
        pdf.polyline(pts, color=col, lw=1.7, dash=dsh)
        ly = ax_y + 38 - idx * 9.8
        pdf.line(ax_x + 6, ly + 2.3, ax_x + 17, ly + 2.3, color=col, lw=1.7, dash=dsh)
        pdf.text(ax_x + 20, ly, lbl, size=6.3, color=INK)

    # Panel B: Controlled fixed-width (W=14d) pulse onset timing sweep (-48h to +192h)
    bx_x, bx_y, bx_w, bx_h = 296, 38, 200, 142
    pdf.text(bx_x - 2, bx_y + bx_h + 11, "b  Controlled 14d pulse onset sweep (tau)", size=8.5, bold=True)
    for hv in [-48, 0, 48, 96, 144, 192]:
        px = bx_x + ((hv + 48.0) / 240.0) * bx_w
        pdf.line(px, bx_y, px, bx_y + bx_h, color=GRID, lw=0.6)
        pdf.text(px, bx_y - 11, f"{hv:+d}h" if hv != 0 else "0h", size=7.0, color=MUTED, align="center")
    ymin_b, ymax_b = -0.7, 2.5
    for yv in [-0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5]:
        py = bx_y + ((yv - ymin_b) / (ymax_b - ymin_b)) * bx_h
        pdf.line(bx_x, py, bx_x + bx_w, py, color=GRID, lw=0.6)
        pdf.text(bx_x - 4, py - 2.5, f"{yv:+.1f}" if yv != 0 else "0.0", size=6.8, color=MUTED, align="right")
    py0 = bx_y + ((0.0 - ymin_b) / (ymax_b - ymin_b)) * bx_h
    pdf.line(bx_x, py0, bx_x + bx_w, py0, color=MUTED, lw=0.7, dash=(2, 2))

    pdf.line(bx_x, bx_y, bx_x + bx_w, bx_y, color=MUTED, lw=0.8)
    pdf.line(bx_x, bx_y, bx_x, bx_y + bx_h, color=MUTED, lw=0.8)
    pdf.text(bx_x + bx_w * 0.5, bx_y - 24, "Pulse onset tau relative to viral bolus (hours)", size=7.5, align="center")
    pdf.text(bx_x - 32, bx_y + bx_h * 0.5, "log10(x(0) / x(45))", size=7.5, align="center", rotate90=True)

    c_cols = [("Preset_A", BLUE, "Preset A"), ("Preset_B", ORANGE, "Preset B"), ("Preset_C", AQUA, "Preset C")]
    for idx, (ck, col, tag) in enumerate(c_cols):
        pts = []
        best_h, best_lk = 0, -1e9
        for row in delay_sweeps[ck]:
            h_hr = row["tau_hours"]
            lk = row["log10_ratio_x0_over_x45"]
            if lk > best_lk:
                best_h, best_lk = h_hr, lk
            px = bx_x + ((h_hr + 48.0) / 240.0) * bx_w
            py = bx_y + ((lk - ymin_b) / (ymax_b - ymin_b)) * bx_h
            pts.append((px, py))
        pdf.polyline(pts, color=col, lw=1.7)
        ox = bx_x + ((best_h + 48.0) / 240.0) * bx_w
        oy = bx_y + ((best_lk - ymin_b) / (ymax_b - ymin_b)) * bx_h
        pdf.circle(ox, oy, 2.7, col, "#ffffff", lw=0.7)
        ly = bx_y + bx_h - 14 - idx * 10.5
        pdf.line(bx_x + bx_w - 86, ly + 2.3, bx_x + bx_w - 74, ly + 2.3, color=col, lw=1.7)
        pdf.text(bx_x + bx_w - 71, ly, f"{tag} (max {best_h:+d}h)", size=6.6, color=INK)

    pdf.save(out_pdf)


def sha256_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def build_expected_certificate(here):
    coords_path = os.path.join(here, "pdb_interface_coords_23.json")
    provenance, interface_table, witnesses = audit_coordinates(coords_path)
    thresholds = compute_preset_thresholds()

    regimen_specs = [
        ("virus_only", "virus_only", 0.0),
        ("pretreat_minus48h", "timed_pulse", -2.0),
        ("simultaneous_0h", "timed_pulse", 0.0),
        ("staged_24h", "timed_pulse", 1.0),
        ("staged_84h", "timed_pulse", 3.5),
        ("decoupled_pulse_0h", "decoupled_pulse", 0.0),
    ]

    regimen_summary = {}
    runs_a = {}
    max_rel_err_x = 0.0
    max_rel_err_v = 0.0

    for pk in ["Preset_A", "Preset_B", "Preset_C"]:
        regimen_summary[pk] = {}
        for rname, mode, tau in regimen_specs:
            rec = 0.25 if (pk == "Preset_A" and rname in {"virus_only", "simultaneous_0h", "staged_24h", "decoupled_pulse_0h"}) else None
            r_coarse = integrate_rk4(pk, mode, tau_days=tau, dt_max=0.01, record_step=None)
            r_std = integrate_rk4(pk, mode, tau_days=tau, dt_max=0.005, record_step=rec)
            r_fine = integrate_rk4(pk, mode, tau_days=tau, dt_max=0.0025, record_step=None)

            # Unfloored relative error checks across ALL endpoints (including low cell counts) and peak titers
            rel_x = abs(r_std["day45_x"] - r_fine["day45_x"]) / r_fine["day45_x"]
            rel_v = abs(r_std["peak_v"] - r_fine["peak_v"]) / r_fine["peak_v"]
            rel_x_c = abs(r_coarse["day45_x"] - r_std["day45_x"]) / r_std["day45_x"]
            if rel_x > 1e-5 or rel_x_c > 1e-4 or rel_v > 1e-4:
                raise RuntimeError(
                    f"RK4 convergence tolerance exceeded on {pk} {rname}: rel_x={rel_x:.2e}, rel_v={rel_v:.2e}"
                )
            max_rel_err_x = max(max_rel_err_x, rel_x)
            max_rel_err_v = max(max_rel_err_v, rel_v)

            if rec is not None:
                if r_std["series"][0]["t"] != 0.0 or r_std["series"][-1]["t"] != 45.0:
                    raise RuntimeError("Time-series endpoints must start at exact t=0.0 and end at exact t=45.0")
                runs_a[rname] = r_std

            regimen_summary[pk][rname] = {
                "peak_viral_load": round(r_std["peak_v"], 2),
                "t_peak_viral_hours": round(r_std["t_peak_v_hours"], 2),
                "day45_x_cells": round(r_std["day45_x"], 4),
                "log10_ratio_x0_over_x45": round(r_std["log10_ratio_x0_over_x45"], 4),
                "rk4_rel_err_day45_x_dt0p005_vs_0p0025": float(f"{rel_x:.3e}"),
            }

    # Controlled fixed-width (W = 14 d) timing sweep across tau in [-48 h, +192 h] every 6 h (41 points, stored in full)
    delay_sweeps = {}
    max_sweep_rel_err_x = 0.0
    for pk in ["Preset_A", "Preset_B", "Preset_C"]:
        sw = []
        for h_hr in range(-48, 193, 6):
            tau_d = h_hr / 24.0
            r_std = integrate_rk4(pk, "timed_pulse", tau_days=tau_d, dt_max=0.005, record_step=None)
            r_fine = integrate_rk4(pk, "timed_pulse", tau_days=tau_d, dt_max=0.0025, record_step=None)
            rel_x = abs(r_std["day45_x"] - r_fine["day45_x"]) / r_fine["day45_x"]
            if rel_x > 1e-5:
                raise RuntimeError(f"Sweep RK4 convergence error on {pk} tau={h_hr}h: {rel_x:.2e}")
            max_sweep_rel_err_x = max(max_sweep_rel_err_x, rel_x)
            sw.append({
                "tau_hours": h_hr,
                "peak_viral_load": round(r_std["peak_v"], 2),
                "day45_x_cells": round(r_std["day45_x"], 4),
                "log10_ratio_x0_over_x45": round(r_std["log10_ratio_x0_over_x45"], 4),
            })
        delay_sweeps[pk] = sw

    cert = {
        "schema_version": "2.0.0",
        "coordinate_provenance": provenance,
        "interface_proximity_counts": interface_table,
        "direct_lookup_atomic_distances": witnesses,
        "shared_ode_parameters": SHARED_PARAMS,
        "illustrative_presets": ILLUSTRATIVE_PRESETS,
        "preset_amplification_thresholds": thresholds,
        "numerical_method_audit": {
            "integrator": "knot-aligned classical 4th-order Runge-Kutta (RK4)",
            "artificial_extinction_cutoff": None,
            "strict_positivity_verified": True,
            "dt_standard_days": 0.005,
            "dt_refinement_days": 0.0025,
            "max_rel_err_day45_x_regimens": float(f"{max_rel_err_x:.3e}"),
            "max_rel_err_peak_v_regimens": float(f"{max_rel_err_v:.3e}"),
            "max_rel_err_day45_x_full_sweep": float(f"{max_sweep_rel_err_x:.3e}"),
        },
        "illustrative_regimen_summary": regimen_summary,
        "controlled_14d_pulse_timing_sweeps": delay_sweeps,
    }
    return cert, runs_a


MANIFEST_REL_FILES = [
    "pdb_interface_coords_23.json",
    "certificate_handover.json",
    "lean/PercolationHandover/Basic.lean",
    "lean/AxiomAudit.lean",
    "lean/AxiomAudit-output.txt",
]


def write_manifest(here, manifest_path):
    lines = []
    for rel in MANIFEST_REL_FILES:
        p = os.path.join(here, rel)
        if not os.path.isfile(p):
            raise RuntimeError(f"Missing required artifact file for manifest: {rel}")
        lines.append(f"{sha256_file(p)}  {rel}")
    with open(manifest_path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def verify_manifest(here, manifest_path):
    if not os.path.isfile(manifest_path):
        raise RuntimeError("Missing committed anc/MANIFEST.sha256.txt")
    recorded = {}
    for line in open(manifest_path):
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 2:
            raise RuntimeError(f"Malformed manifest line: {line!r}")
        recorded[parts[1]] = parts[0]
    for rel in MANIFEST_REL_FILES:
        p = os.path.join(here, rel)
        if rel not in recorded:
            raise RuntimeError(f"Manifest missing entry for {rel}")
        actual = sha256_file(p)
        if actual != recorded[rel]:
            raise RuntimeError(f"SHA-256 mismatch on {rel}: expected {recorded[rel]}, got {actual}")
    return recorded


def main():
    write_mode = "--write" in sys.argv[1:]
    here = os.path.dirname(os.path.abspath(__file__))
    paper_dir = os.path.dirname(here)
    cert_path = os.path.join(here, "certificate_handover.json")
    manifest_path = os.path.join(here, "MANIFEST.sha256.txt")

    expected_cert, runs_a = build_expected_certificate(here)

    if write_mode:
        with open(cert_path, "w") as fh:
            json.dump(expected_cert, fh, indent=2)
            fh.write("\n")
        if os.path.isdir(os.path.join(paper_dir, "draft")):
            fig_dir = os.path.join(paper_dir, "draft", "figures")
        else:
            fig_dir = os.path.join(paper_dir, "figures")
        fig1 = os.path.join(fig_dir, "fig1_pkr_tap_gates.pdf")
        fig2 = os.path.join(fig_dir, "fig2_handover_timing_curves.pdf")
        draw_fig1(expected_cert["direct_lookup_atomic_distances"], fig1)
        draw_fig2(runs_a, expected_cert["controlled_14d_pulse_timing_sweeps"], fig2)
        write_manifest(here, manifest_path)

    # Always perform strict read-only verification against committed certificate & SHA-256 manifest
    if not os.path.isfile(cert_path):
        raise RuntimeError("Missing committed anc/certificate_handover.json (run with --write first)")
    on_disk = json.load(open(cert_path))
    if on_disk != expected_cert:
        raise RuntimeError("Read-only certificate check FAILED: recomputed values differ from anc/certificate_handover.json")
    manifest_hashes = verify_manifest(here, manifest_path)

    print("Read-only verification PASSED (zero files overwritten in check mode):")
    print("  certificate_handover.json sha256:", manifest_hashes["certificate_handover.json"])
    print("  Basic.lean sha256               :", manifest_hashes["lean/PercolationHandover/Basic.lean"])
    print("  interface_proximity_counts      :", json.dumps(expected_cert["interface_proximity_counts"]))
    print("  preset_amplification_thresholds :", json.dumps(expected_cert["preset_amplification_thresholds"]))
    print("  numerical_method_audit          :", json.dumps(expected_cert["numerical_method_audit"]))
    print("  illustrative_regimen_summary    :", json.dumps(expected_cert["illustrative_regimen_summary"], indent=2))


if __name__ == "__main__":
    main()

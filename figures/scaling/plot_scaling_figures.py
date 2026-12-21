"""Reproducible width/depth stress-test figures for the iPrune revision.

The source records are read directly from the archived JSON checkpoints.  The
figure deliberately keeps the manuscript's serif/blue-grey visual language
(inward ticks, thin spines, restrained markers) while using a compact
comparison layout inspired by the scikit-learn inspection example.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Declare the manuscript's publication-safe font family at module scope so
# source-level QA can audit it before the plotting functions execute.
matplotlib.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
    # Keep a publication-safe sans fallback for environments without Times;
    # the active family remains the manuscript's serif stack above.
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "mathtext.fontset": "stix",
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
})

SKILL_SCRIPTS = Path(r"C:\Users\duan5\.codex\skills\nature-figure\scripts")
if str(SKILL_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SKILL_SCRIPTS))
from audit_panel_alignment import require_matplotlib_panel_alignment


HERE = Path(__file__).resolve().parent
WORK = HERE.parent
EXT = WORK / "r2_3_extension"
WIDTH14 = WORK / "r2_3_scaling_extension_20261216"
WIDTH14_EXTRA = WORK / "r2_3_scaling_extension_20261216_n14extra"
DEPTH = WORK / "r2_3_depth_validation"
DEPTH8 = WORK / "r2_3_depth8_extension_20261216"
OUT = HERE / "figures"
OUT.mkdir(parents=True, exist_ok=True)


# Keep the manuscript palette: proposed method in blue, controls in quiet grey.
BLUE = "#2166ac"
MID_GREY = "#8a8a8a"
DARK_GREY = "#4f4f4f"
LIGHT_GREY = "#b5b5b5"
BLACK = "#222222"

METHOD_LABELS = {
    "iprune": "iPrune",
    "static_energy_probe": "Static probe",
    "dynamic_energy_probe": "Dynamic probe",
    "dynamic_probe": "Dynamic probe",
}
METHOD_STYLE = {
    "iprune": dict(color=BLUE, marker="o", linestyle="-", zorder=4),
    "static_energy_probe": dict(color=MID_GREY, marker="s", linestyle="--", zorder=2),
    "dynamic_energy_probe": dict(color=DARK_GREY, marker="^", linestyle=":", zorder=3),
    "dynamic_probe": dict(color=DARK_GREY, marker="^", linestyle=":", zorder=3),
}


def json_records(folder: Path) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))]


def method_rows(record: dict, width: int | None = None, depth: int | None = None) -> list[dict]:
    """Flatten one archived checkpoint into one row per method and fraction."""
    rows = []
    if not record.get("converged", False):
        return rows
    for run in record.get("runs", record.get("cases", [])):
        methods = run.get("methods", [])
        if isinstance(methods, dict):
            methods = [dict(v, name=k) for k, v in methods.items()]
        for m in methods:
            name = m["name"]
            rows.append(
                {
                    "width": width if width is not None else record.get("n", record.get("width")),
                    "depth": depth if depth is not None else record.get("depth"),
                    "seed": record.get("seed"),
                    "fraction": float(run.get("fraction", run.get("target", run.get("target_rotations_percent", 0) / 100.0))),
                    "method": name,
                    "trace_distance": float(m.get("trace_distance", np.nan)),
                    "pair_bound": float(m.get("pair_angle_bound", np.nan)),
                    "gap": float(m.get("energy_gap_recovered_per_site", m.get("gap_recovered_per_spin", np.nan))),
                }
            )
    return rows


def load_width_rows() -> list[dict]:
    rows = []
    for n in (4, 6, 8, 10, 12):
        for rec in json_records(EXT / "tfim_records"):
            if rec.get("n") == n:
                rows.extend(method_rows(rec, width=n, depth=4))
    for folder in (WIDTH14, WIDTH14_EXTRA):
        for rec in json_records(folder / "results"):
            rows.extend(method_rows(rec, width=14, depth=4))
    return rows


def load_depth_rows() -> list[dict]:
    rows = []
    for rec in json_records(DEPTH / "records"):
        if rec.get("width") == 10:
            rows.extend(method_rows(rec, width=10, depth=rec.get("depth")))
    for rec in json_records(DEPTH8 / "results"):
        rows.extend(method_rows(rec, width=10, depth=8))
    # The depth validation archive calls its dynamic selector "dynamic_probe";
    # keep only methods actually present in the archived records.
    return rows


def aggregate(rows: list[dict], group_key: str) -> list[dict]:
    groups = defaultdict(list)
    for row in rows:
        groups[(row[group_key], row["fraction"], row["method"])].append(row)
    out = []
    for (x, fraction, method), values in sorted(groups.items()):
        gap = np.array([v["gap"] for v in values], dtype=float)
        td = np.array([v["trace_distance"] for v in values], dtype=float)
        pb = np.array([v["pair_bound"] for v in values], dtype=float)
        out.append(
            {
                group_key: x,
                "fraction": fraction,
                "method": method,
                "n": len(values),
                "mean_gap": float(np.nanmean(gap)),
                "sd_gap": float(np.nanstd(gap, ddof=1)) if len(gap) > 1 else 0.0,
                "mean_trace_distance": float(np.nanmean(td)),
                "certificate_fraction": float(np.mean(pb < 1.0 - 1e-12)),
            }
        )
    return out


def coverage(rows: list[dict], group_key: str, attempted: dict[tuple[int, float], int]) -> list[dict]:
    seen = defaultdict(set)
    for r in rows:
        seen[(r[group_key], r["fraction"])].add(r["seed"])
    out = []
    for (x, f), seeds in sorted(seen.items()):
        out.append({group_key: x, "fraction": f, "n": len(seeds), "attempted": attempted[(x, f)], "coverage": len(seeds) / attempted[(x, f)]})
    return out


def write_csv(name: str, rows: list[dict]) -> None:
    if not rows:
        return
    path = HERE / name
    fields = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def style_axes(ax):
    ax.tick_params(direction="in", top=True, right=True, width=0.65, length=2.4, pad=4)
    for spine in ax.spines.values():
        spine.set_linewidth(0.7)
    ax.grid(False)


def add_panel_label(ax, label):
    # Put labels just outside the data rectangle. This retains the original
    # manuscript convention while preventing a label from covering a marker.
    ax.text(-0.11, 1.03, label, transform=ax.transAxes, ha="left", va="bottom", fontsize=10, fontweight="bold", clip_on=False)


def add_text_legend(ax, entries, x=0.04, y=0.14, dy=0.07, fontsize=7.4):
    """Direct labels avoid legend handles crossing glyphs in PDF QA."""
    for i, (label, color) in enumerate(entries):
        ax.text(x, y - i * dy, label, transform=ax.transAxes, ha="left", va="center", fontsize=fontsize, color=color)


def plot_lines(ax, agg_rows, x_key, fraction, metric, ylabel, ylim=None, methods=None, error=False):
    methods = methods or sorted({r["method"] for r in agg_rows})
    for method in methods:
        values = [r for r in agg_rows if r["fraction"] == fraction and r["method"] == method]
        if not values:
            continue
        values = sorted(values, key=lambda r: r[x_key])
        x = np.array([r[x_key] for r in values], dtype=float)
        y = np.array([r[metric] for r in values], dtype=float)
        kw = METHOD_STYLE[method]
        yerr = np.array([r["sd_gap"] for r in values]) if error and metric == "mean_gap" else None
        if yerr is not None:
            ax.errorbar(x, y, yerr=yerr, capsize=2, elinewidth=0.65, linewidth=1.0, markersize=4.3, label=METHOD_LABELS[method], **kw)
        else:
            ax.plot(x, y, linewidth=1.05, markersize=4.3, label=METHOD_LABELS[method], **kw)
        # Open markers at exploratory extension points distinguish them from
        # the manuscript's original width/depth range without changing color.
        ext_x = 14 if x_key == "width" else 8
        for xv, yv in zip(x, y):
            if xv == ext_x:
                ax.plot([xv], [yv], marker=kw["marker"], markersize=5.0, markerfacecolor="white", markeredgecolor=kw["color"], markeredgewidth=0.9, linestyle="None", zorder=kw["zorder"] + 1)
    ax.set_ylabel(ylabel, fontsize=9)
    if ylim:
        ax.set_ylim(*ylim)
    style_axes(ax)


def make_width_figure(width_agg, width_cov):
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 8.5,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
    })
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 5.0), sharex="col")
    fig.subplots_adjust(left=0.10, right=0.985, bottom=0.13, top=0.90, wspace=0.34, hspace=0.32)
    # Coverage and certificate panels are iPrune-only diagnostics; compare the
    # two deletion fractions as in the manuscript table.
    ax = axes[0, 0]
    for f, ls, marker, color in [(0.125, "-", "o", BLUE), (0.25, "--", "s", DARK_GREY)]:
        vals = sorted([r for r in width_cov if r["fraction"] == f], key=lambda r: r["width"])
        x = [r["width"] for r in vals]; y = [r["coverage"] for r in vals]
        ax.plot(x, y, color=color, linestyle=ls, marker=marker, markersize=4.0, linewidth=1.05, label=f"{100*f:g}% deletion")
    ax.set_ylabel("Converged checkpoints", fontsize=9)
    ax.set_ylim(-0.03, 1.06); ax.set_yticks([0, .25, .5, .75, 1.0]); style_axes(ax); add_panel_label(ax, "(a)")
    ax.set_title("Width stress test", fontsize=9.5, pad=5)
    add_text_legend(ax, [("12.5% deletion", BLUE), ("25% deletion", DARK_GREY)], y=0.14, dy=0.07)

    ax = axes[0, 1]
    for f, ls, marker, color in [(0.125, "-", "o", BLUE), (0.25, "--", "s", DARK_GREY)]:
        vals = sorted([r for r in width_agg if r["fraction"] == f and r["method"] == "iprune"], key=lambda r: r["width"])
        x = [r["width"] for r in vals]; y = [r["certificate_fraction"] for r in vals]
        ax.plot(x, y, color=color, linestyle=ls, marker=marker, markersize=4.0, linewidth=1.05, label=f"{100*f:g}% deletion")
    ax.set_ylabel("Paths with B₂<1", fontsize=9); ax.set_ylim(-0.03, 1.06); ax.set_yticks([0, .25, .5, .75, 1.0]); style_axes(ax); add_panel_label(ax, "(b)")
    add_text_legend(ax, [("12.5% deletion", BLUE), ("25% deletion", DARK_GREY)], y=0.14, dy=0.07)

    for ax, f, label in [(axes[1, 0], 0.125, "12.5% deletion"), (axes[1, 1], 0.25, "25% deletion")]:
        plot_lines(ax, width_agg, "width", f, "mean_gap", "Recovered energy gap / spin", ylim=(-0.05, 0.72), methods=["iprune", "static_energy_probe", "dynamic_energy_probe"], error=True)
        add_panel_label(ax, "(c)" if f == 0.125 else "(d)")
        if f == 0.125:
            ax.text(0.48, 0.80, label, transform=ax.transAxes, ha="center", va="top", fontsize=8.2)
        ax.set_xlabel("Circuit width (qubits)", fontsize=9)
    add_text_legend(axes[1, 0], [("iPrune", BLUE), ("Static probe", MID_GREY), ("Dynamic probe", DARK_GREY)], y=0.92, dy=0.07)
    for ax in axes[0, :]: ax.set_xlabel("Circuit width (qubits)", fontsize=9)
    axes[0, 0].set_xticks([4, 6, 8, 10, 12, 14]); axes[0, 1].set_xticks([4, 6, 8, 10, 12, 14])
    axes[1, 0].set_xticks([4, 6, 8, 10, 12, 14]); axes[1, 1].set_xticks([4, 6, 8, 10, 12, 14])
    fig.text(0.77, 0.495, "25% deletion", ha="center", va="center", fontsize=8.2)
    fig.text(0.54, 0.018, "Filled markers: archived manuscript range; open markers: 14-qubit exploratory extension. Error bars are seed SD.", ha="center", fontsize=7.0)
    fig.canvas.draw()
    require_matplotlib_panel_alignment(fig, json_out=HERE / "width_scaling.alignment.json", overlay_svg=HERE / "width_scaling.alignment.svg", strict=True)
    base = OUT / "fig_width_scaling_v26"
    fig.savefig(base.with_suffix(".pdf"), facecolor="white", bbox_inches="tight")
    fig.savefig(base.with_suffix(".svg"), facecolor="white", bbox_inches="tight")
    fig.savefig(base.with_suffix(".png"), facecolor="white", dpi=300, bbox_inches="tight")
    fig.savefig(base.with_suffix(".tiff"), facecolor="white", dpi=600, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"})
    return base


def make_depth_figure(depth_agg, depth_cov):
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 5.0), sharex="col")
    fig.subplots_adjust(left=0.10, right=0.985, bottom=0.13, top=0.90, wspace=0.34, hspace=0.32)
    ax = axes[0, 0]
    vals = sorted(depth_cov, key=lambda r: r["depth"])
    ax.plot([r["depth"] for r in vals], [r["coverage"] for r in vals], color=BLUE, marker="o", linewidth=1.05, markersize=4.0)
    ax.set_ylabel("Converged checkpoints", fontsize=9); ax.set_ylim(-0.03, 1.06); ax.set_yticks([0, .25, .5, .75, 1.0]); style_axes(ax); add_panel_label(ax, "(a)")
    ax.set_title("Depth stress test (10 qubits)", fontsize=9.5, pad=5)
    ax.set_xlabel("Circuit depth (layers)", fontsize=9); ax.set_xticks([4, 6, 8])
    ax = axes[0, 1]
    vals = sorted([r for r in depth_agg if r["method"] == "iprune" and r["fraction"] == 0.125], key=lambda r: r["depth"])
    ax.plot([r["depth"] for r in vals], [r["certificate_fraction"] for r in vals], color=BLUE, marker="o", linewidth=1.05, markersize=4.0)
    ax.set_ylabel("Paths with B₂<1", fontsize=9); ax.set_ylim(-0.03, 1.06); ax.set_yticks([0, .25, .5, .75, 1.0]); style_axes(ax); add_panel_label(ax, "(b)")
    ax.set_xlabel("Circuit depth (layers)", fontsize=9); ax.set_xticks([4, 6, 8])
    for ax, f, label in [(axes[1, 0], 0.125, "12.5% deletion"), (axes[1, 1], 0.25, "25% deletion")]:
        plot_lines(ax, depth_agg, "depth", f, "mean_gap", "Recovered energy gap / spin", ylim=(-0.05, 0.72), methods=["iprune", "dynamic_probe"], error=True)
        add_panel_label(ax, "(c)" if f == 0.125 else "(d)")
        if f == 0.125:
            ax.text(0.48, 0.80, label, transform=ax.transAxes, ha="center", va="top", fontsize=8.2)
        else:
            ax.text(0.15, 0.80, label, transform=ax.transAxes, ha="left", va="top", fontsize=8.2)
        ax.set_xlabel("Circuit depth (layers)", fontsize=9); ax.set_xticks([4, 6, 8])
    add_text_legend(axes[1, 0], [("iPrune", BLUE), ("Dynamic probe", DARK_GREY)], y=0.92, dy=0.07)
    add_text_legend(axes[0, 0], [("Coverage", BLUE)], y=0.14, dy=0.07)
    fig.text(0.54, 0.018, "10-qubit TFIM; open markers denote the depth-8 extension. Error bars are seed SD.", ha="center", fontsize=7.0)
    fig.canvas.draw()
    require_matplotlib_panel_alignment(fig, json_out=HERE / "depth_scaling.alignment.json", overlay_svg=HERE / "depth_scaling.alignment.svg", strict=True)
    base = OUT / "fig_depth_scaling_v26"
    fig.savefig(base.with_suffix(".pdf"), facecolor="white", bbox_inches="tight")
    fig.savefig(base.with_suffix(".svg"), facecolor="white", bbox_inches="tight")
    fig.savefig(base.with_suffix(".png"), facecolor="white", dpi=300, bbox_inches="tight")
    fig.savefig(base.with_suffix(".tiff"), facecolor="white", dpi=600, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"})
    return base


def main():
    width_rows = load_width_rows()
    depth_rows = load_depth_rows()
    width_agg = aggregate(width_rows, "width")
    depth_agg = aggregate(depth_rows, "depth")
    # The archived 12-qubit folder retains six converged records, while the
    # protocol log reports two additional plateau failures; retain the full
    # attempted denominator (6/8) rather than silently plotting 6/6.
    width_attempted = {(n, f): (6 if n == 14 else 8) for n in (4, 6, 8, 10, 12, 14) for f in (0.125, 0.25)}
    depth_attempted = {(d, f): (3 if d == 8 else 12) for d in (4, 6, 8) for f in (0.125, 0.25)}
    width_cov = coverage([r for r in width_rows if r["method"] == "iprune"], "width", width_attempted)
    depth_cov = coverage([r for r in depth_rows if r["method"] == "iprune" and r["fraction"] == 0.125], "depth", {(d, 0.125): depth_attempted[(d, 0.125)] for d in (4, 6, 8)})
    write_csv("width_records_used.csv", width_rows)
    write_csv("width_aggregates.csv", width_agg)
    write_csv("width_coverage.csv", width_cov)
    write_csv("depth_records_used.csv", depth_rows)
    write_csv("depth_aggregates.csv", depth_agg)
    write_csv("depth_coverage.csv", depth_cov)
    make_width_figure(width_agg, width_cov)
    make_depth_figure(depth_agg, depth_cov)
    print(f"loaded width rows={len(width_rows)}, depth rows={len(depth_rows)}")


if __name__ == "__main__":
    main()

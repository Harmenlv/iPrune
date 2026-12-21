"""Combine certificate coverage and paired TFIM outcomes at matched counts.

The top panels show the fraction of matched iPrune paths with B2 < 1.
The lower panels show the mean and sample SD of paired recovered-energy
differences. Only the dynamic probe is present across all configurations.
Tick labels report matched/attempted independent training seeds.
"""

import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter

from plot_scaling_figures import (
    DEPTH, DEPTH8, EXT, HERE, WIDTH14, WIDTH14_EXTRA,
    json_records, method_rows, require_matplotlib_panel_alignment, style_axes,
)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 8.5,
    "axes.labelsize": 9,
    "axes.titlesize": 9,
    "legend.fontsize": 8.3,
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
})
WIDTHS = [(n, 4) for n in (4, 6, 8, 10, 12, 14)]
DEPTHS = [(6, 4), (6, 6), (10, 4), (10, 6), (10, 8)]
ATTEMPTS = {
    "Width": [8, 8, 8, 8, 8, 6],
    "Depth": [12, 12, 12, 12, 3],
}
TARGETS = (0.125, 0.25)
STYLES = (("#2166ac", "o", "-"), ("#555555", "s", "--"))


def read_cohort():
    groups = defaultdict(dict)
    archived = (
        ("Width", EXT / "tfim_records", 4),
        ("Width", WIDTH14 / "results", 4),
        ("Width", WIDTH14_EXTRA / "results", 4),
        ("Depth", DEPTH / "records", None),
        ("Depth", DEPTH8 / "results", 8),
    )
    for cohort, directory, fixed_depth in archived:
        for record in json_records(directory):
            if not record.get("converged", False):
                continue
            cases = record.get("runs", record.get("cases", []))
            if len(cases) != 2 or not all(case["matched"] for case in cases):
                raise ValueError(f"Unexpected unmatched case in {directory.name}, seed {record['seed']}")
            for row in method_rows(record, depth=fixed_depth):
                method = row["method"]
                if method == "static_energy_probe":
                    continue
                if method != "iprune":
                    method = "dynamic"
                key = (cohort, (row["width"], row["depth"]), row["fraction"], row["seed"])
                if method in groups[key]:
                    raise ValueError(f"Duplicate method in {key}")
                groups[key][method] = row
    by_setting = defaultdict(list)
    source_rows = []
    for (cohort, (width, depth), fraction, seed), methods in sorted(groups.items()):
        iprune, dynamic = methods["iprune"], methods["dynamic"]
        row = {
            "cohort": cohort, "qubits": width, "layers": depth,
            "deletion_fraction": fraction, "seed": seed, "iprune_pair_bound": iprune["pair_bound"],
            "iprune_gap_per_spin": iprune["gap"], "dynamic_gap_per_spin": dynamic["gap"],
            "paired_gap_per_spin": iprune["gap"] - dynamic["gap"],
        }
        source_rows.append(row)
        by_setting[cohort, (width, depth), fraction].append(row)
    with (HERE / "scaling_comparison_source.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(source_rows[0]))
        writer.writeheader()
        writer.writerows(source_rows)
    return by_setting


def make_figure(groups):
    fig, axes = plt.subplots(2, 2, figsize=(6.02, 4.4), sharex="col", sharey="row")
    fig.subplots_adjust(left=0.12, right=0.982, bottom=0.135, top=0.84, wspace=0.24, hspace=0.26)
    panel_limit = 0.0
    for col, (cohort, configs) in enumerate((("Width", WIDTHS), ("Depth", DEPTHS))):
        x = list(range(len(configs)))
        coverage = []
        for j, (fraction, (color, marker, line)) in enumerate(zip(TARGETS, STYLES)):
            samples = [groups[cohort, config, fraction] for config in configs]
            counts = [len(rows) for rows in samples]
            if coverage and coverage != counts:
                raise ValueError("Mismatched checkpoint coverage between targets")
            coverage = counts
            proportion = [mean(row["iprune_pair_bound"] < 1 for row in rows) for rows in samples]
            diffs = [[row["paired_gap_per_spin"] for row in rows] for rows in samples]
            centers, spread = [mean(values) for values in diffs], [stdev(values) for values in diffs]
            panel_limit = max(panel_limit, max(abs(c) + s for c, s in zip(centers, spread)))
            offset = (j - 0.5) * 0.17
            # Connect conditions within the width series, or within a fixed-qubit depth series.
            chunks = (slice(None),) if col == 0 else (slice(0, 2), slice(2, None))
            for chunk in chunks:
                pos = [v + offset for v in x[chunk]]
                axes[0, col].plot(pos, proportion[chunk], color=color, marker=marker,
                                  linestyle=line, lw=1.1, ms=4)
                axes[1, col].errorbar(pos, centers[chunk], yerr=spread[chunk], color=color, marker=marker,
                                      linestyle=line, lw=1.1, ms=4, capsize=2.4)
        ticks = [str(n) if col == 0 else f"{n}/{d}" for n, d in configs]
        axes[1, col].set_xticks(x, [f"{tick}\n({n}/{all_n})" for tick, n, all_n in
                                   zip(ticks, coverage, ATTEMPTS[cohort])])
        axes[1, col].set_xlabel("Qubits" if col == 0 else "Qubits/layers")
        axes[0, col].set_title("Width at four layers" if col == 0 else "Depth within fixed width", pad=8)
        axes[0, col].set_ylim(-0.065, 1.065)
        axes[0, col].set_yticks([0, 0.25, 0.5, 0.75, 1])
        axes[0, col].yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
        axes[1, col].axhline(0, color="#a0a0a0", linewidth=0.65, zorder=0)
        axes[0, col].set_xlim(-0.38, x[-1] + 0.38)
        for row in range(2):
            ax = axes[row, col]
            style_axes(ax)
            ax.annotate(
                f"({chr(97+2*row+col)})", (0, 1), xycoords="axes fraction",
                xytext=(0, 5), textcoords="offset points", ha="left", va="bottom",
                fontweight="bold", fontsize=9,
            )
    axes[0, 0].set_ylabel("Paths with B₂ < 1")
    axes[1, 0].set_ylabel("Paired energy gap/spin")
    axes[1, 0].set_ylim(-1.1 * panel_limit, 1.1 * panel_limit)
    handles = [Line2D([], [], color=color, marker=marker, linestyle=line, lw=1.1, ms=4)
               for color, marker, line in STYLES]
    fig.legend(handles, ["12.5% deletion", "25% deletion"], ncol=2,
               loc="upper center", bbox_to_anchor=(0.55, 0.986), frameon=False)
    base = HERE / "figures" / "fig_scaling_comparison"
    require_matplotlib_panel_alignment(fig, json_out=base.with_suffix(".alignment.json"),
                                       tolerance_pt=1.5, gutter_tolerance_pt=1.5, strict=True)
    fig.savefig(base.with_suffix(".pdf"))
    fig.savefig(base.with_suffix(".svg"))
    fig.savefig(base.with_suffix(".png"), dpi=300)
    fig.savefig(base.with_suffix(".tiff"), dpi=600, pil_kwargs={"compression": "tiff_lzw"})


if __name__ == "__main__":
    make_figure(read_cohort())

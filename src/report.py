"""
PDF report generation for ATE yield analysis.
"""

import os
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

FAILURE_COLORS = {
    "open": "red",
    "short": "orange",
    "parametric": "steelblue",
    "unknown": "grey",
}


def _page1_kpi_summary(pdf: PdfPages, yield_summary: dict) -> None:
    fig, ax = plt.subplots(figsize=(8.5, 11))
    ax.axis("off")

    lines = [
        "=" * 52,
        "  ATE YIELD TRACKER — OVERALL KPI SUMMARY",
        "=" * 52,
        "",
        f"  Total Boards Tested : {yield_summary['total_boards']:>8}",
        f"  Boards Passed       : {yield_summary['passed']:>8}",
        f"  Boards Failed       : {yield_summary['failed']:>8}",
        f"  First-Pass Yield    : {yield_summary['yield_pct']:>7.2f}%",
        "",
        "=" * 52,
        f"  Report Generated    : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 52,
    ]
    text = "\n".join(lines)
    ax.text(
        0.1, 0.65, text,
        transform=ax.transAxes,
        fontsize=13,
        verticalalignment="top",
        fontfamily="monospace",
        bbox=dict(boxstyle="round,pad=0.6", facecolor="#f0f4f8", edgecolor="#4a90d9", linewidth=1.5),
    )
    ax.set_title("Page 1 — Overall KPI Summary", fontsize=10, color="grey", pad=8)
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def _page2_yield_by_type(pdf: PdfPages, yield_by_type) -> None:
    fig, ax = plt.subplots(figsize=(8.5, 6))
    board_types = yield_by_type.index.tolist()
    yield_pcts = yield_by_type["yield_pct"].tolist()

    bars = ax.bar(board_types, yield_pcts, color="steelblue", edgecolor="white", width=0.5)
    for bar, pct in zip(bars, yield_pcts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5,
            f"{pct:.2f}%",
            ha="center", va="bottom", fontsize=11, fontweight="bold",
        )

    ax.set_ylim(0, 110)
    ax.set_xlabel("Board Type", fontsize=12)
    ax.set_ylabel("Yield (%)", fontsize=12)
    ax.set_title("Yield % by Board Type", fontsize=14, fontweight="bold")
    ax.yaxis.grid(True, linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)
    fig.suptitle("Page 2 — Yield by Board Type", fontsize=9, color="grey", y=0.02)
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def _page3_defect_rank(pdf: PdfPages, defect_rank_df) -> None:
    fig, ax = plt.subplots(figsize=(8.5, 6))
    labels = defect_rank_df["failure_class"].tolist()
    counts = defect_rank_df["count"].tolist()
    colors = [FAILURE_COLORS.get(lbl, "grey") for lbl in labels]

    bars = ax.barh(labels, counts, color=colors, edgecolor="white")
    for bar, count in zip(bars, counts):
        ax.text(
            bar.get_width() + 0.2,
            bar.get_y() + bar.get_height() / 2,
            str(count),
            va="center", fontsize=11, fontweight="bold",
        )

    ax.set_xlabel("Failure Count", fontsize=12)
    ax.set_ylabel("Failure Class", fontsize=12)
    ax.set_title("Defect Rank by Failure Class", fontsize=14, fontweight="bold")
    ax.xaxis.grid(True, linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)
    fig.suptitle("Page 3 — Defect Rank", fontsize=9, color="grey", y=0.02)
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def _page4_failures_table(pdf: PdfPages, failures_by_step_df) -> None:
    fig, ax = plt.subplots(figsize=(8.5, 6))
    ax.axis("off")

    display_df = failures_by_step_df[["test_step", "failure_class", "count"]].copy()
    col_labels = ["Test Step", "Failure Class", "Count"]
    table_data = [display_df.columns.tolist()] + display_df.values.tolist()

    table = ax.table(
        cellText=display_df.values.tolist(),
        colLabels=col_labels,
        cellLoc="center",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.4, 1.8)

    for (row, col), cell in table.get_celld().items():
        if row == 0:
            cell.set_facecolor("#4a90d9")
            cell.set_text_props(color="white", fontweight="bold")
        elif row % 2 == 0:
            cell.set_facecolor("#e8f0fe")
        cell.set_edgecolor("#cccccc")

    ax.set_title("Failures by Test Step", fontsize=14, fontweight="bold", pad=20)
    fig.suptitle("Page 4 — Failures by Test Step", fontsize=9, color="grey", y=0.02)
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def generate_report(
    yield_summary: dict,
    yield_by_type,
    failures_by_step_df,
    defect_rank_df,
    output_path: str = "output/yield_report.pdf",
) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with PdfPages(output_path) as pdf:
        _page1_kpi_summary(pdf, yield_summary)
        _page2_yield_by_type(pdf, yield_by_type)
        _page3_defect_rank(pdf, defect_rank_df)
        _page4_failures_table(pdf, failures_by_step_df)
    print(f"PDF report saved to: {output_path}")

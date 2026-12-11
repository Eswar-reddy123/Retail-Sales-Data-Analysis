"""Executive-grade Matplotlib visualizations generated from warehouse KPIs."""

import logging
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config.settings import FIGURES_DIR, PALETTE

logger = logging.getLogger(__name__)

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.8,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
)


def generate_all_charts(kpis: dict[str, Any], output_dir: Path = FIGURES_DIR) -> list[Path]:
    """Generate and save high-DPI executive PNG charts from computed KPIs."""
    output_dir.mkdir(parents=True, exist_ok=True)
    saved_paths: list[Path] = []

    # 1. Monthly Revenue & Order Volume Trend (2023 full year; annotate 2024-01 partial day)
    monthly_df = pd.DataFrame(kpis["monthly_trend"])
    fig, ax1 = plt.subplots(figsize=(11, 5.2))
    x = np.arange(len(monthly_df))
    bars = ax1.bar(
        x,
        monthly_df["revenue"],
        color=[
            PALETTE["neutral"] if ym == "2024-01" else PALETTE["primary"]
            for ym in monthly_df["year_month"]
        ],
        alpha=0.88,
        width=0.6,
        label="Monthly Revenue ($)",
    )
    ax1.set_xticks(x)
    ax1.set_xticklabels(monthly_df["year_month"], rotation=35, ha="right")
    ax1.set_ylabel("Revenue ($)", color=PALETTE["primary"], fontweight="bold")
    ax1.yaxis.set_major_formatter("${x:,.0f}")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.set_axisbelow(True)

    for bar, rev in zip(bars, monthly_df["revenue"]):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 900,
            f"${rev/1000:.1f}k",
            ha="center",
            va="bottom",
            fontsize=8,
            color="#1E293B",
        )

    ax2 = ax1.twinx()
    ax2.plot(
        x,
        monthly_df["orders"],
        color=PALETTE["accent"],
        marker="o",
        linewidth=2.2,
        label="Orders",
    )
    ax2.set_ylabel("Transactions", color=PALETTE["accent"], fontweight="bold")
    ax2.set_ylim(0, max(monthly_df["orders"]) * 1.25)

    plt.title("Monthly Retail Revenue & Order Volume (2024-01 = Partial Single Day)", pad=14)
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=True)
    plt.tight_layout()
    p1 = output_dir / "monthly_revenue_trend.png"
    fig.savefig(p1, dpi=180)
    plt.close(fig)
    saved_paths.append(p1)

    # 2. Product Category Performance & Gender Split
    cat_df = pd.DataFrame(kpis["by_category"])
    gc_df = pd.DataFrame(kpis["by_gender_category"])
    fig, (ax_left, ax_right) = plt.subplots(1, 2, figsize=(12, 4.8))

    cat_colors = [PALETTE["categories"].get(c, PALETTE["primary"]) for c in cat_df["product_category"]]
    bars_cat = ax_left.barh(cat_df["product_category"], cat_df["revenue"], color=cat_colors, height=0.55)
    ax_left.invert_yaxis()
    ax_left.xaxis.set_major_formatter("${x:,.0f}")
    ax_left.set_title("Revenue by Product Category")
    ax_left.set_xlabel("Total Revenue ($)")
    ax_left.grid(axis="x", linestyle="--", alpha=0.35)
    ax_left.set_axisbelow(True)
    for bar, (_, row) in zip(bars_cat, cat_df.iterrows()):
        ax_left.text(
            bar.get_width() - 5000,
            bar.get_y() + bar.get_height() / 2,
            f"${row['revenue']:,.0f} ({row['revenue_share_pct']}%)",
            va="center",
            ha="right",
            color="white",
            fontweight="bold",
            fontsize=9,
        )

    pivot_gc = gc_df.pivot(index="product_category", columns="gender", values="revenue").loc[
        cat_df["product_category"]
    ]
    y_pos = np.arange(len(pivot_gc.index))
    h = 0.34
    ax_right.barh(y_pos - h / 2, pivot_gc["Female"], height=h, color=PALETTE["genders"]["Female"], label="Female")
    ax_right.barh(y_pos + h / 2, pivot_gc["Male"], height=h, color=PALETTE["genders"]["Male"], label="Male")
    ax_right.set_yticks(y_pos)
    ax_right.set_yticklabels(pivot_gc.index)
    ax_right.invert_yaxis()
    ax_right.xaxis.set_major_formatter("${x:,.0f}")
    ax_right.set_title("Category Revenue by Gender")
    ax_right.set_xlabel("Total Revenue ($)")
    ax_right.legend(loc="lower right")
    ax_right.grid(axis="x", linestyle="--", alpha=0.35)
    ax_right.set_axisbelow(True)

    plt.tight_layout()
    p2 = output_dir / "category_performance.png"
    fig.savefig(p2, dpi=180)
    plt.close(fig)
    saved_paths.append(p2)

    # 3. Demographic Heatmap (Age Group x Gender Revenue)
    demo_df = pd.DataFrame(kpis["by_demographic"])
    age_order = ["18-25", "26-35", "36-45", "46-55", "56+"]
    heat_df = demo_df.pivot(index="age_group", columns="gender", values="revenue").reindex(age_order)
    fig, ax = plt.subplots(figsize=(7.5, 5.0))
    im = ax.imshow(heat_df.values, cmap="YlGnBu", aspect="auto")
    ax.set_xticks(np.arange(len(heat_df.columns)))
    ax.set_xticklabels(heat_df.columns, fontweight="bold")
    ax.set_yticks(np.arange(len(heat_df.index)))
    ax.set_yticklabels(heat_df.index, fontweight="bold")
    ax.set_title("Revenue Heatmap: Age Group vs Gender", pad=12)

    median_val = np.median(heat_df.values)
    for i in range(len(heat_df.index)):
        for j in range(len(heat_df.columns)):
            val = heat_df.values[i, j]
            text_color = "white" if val > median_val else "#0F172A"
            ax.text(j, i, f"${val:,.0f}", ha="center", va="center", color=text_color, fontweight="bold")

    fig.colorbar(im, ax=ax, label="Revenue ($)")
    plt.tight_layout()
    p3 = output_dir / "demographic_heatmap.png"
    fig.savefig(p3, dpi=180)
    plt.close(fig)
    saved_paths.append(p3)

    # 4. Price Tier Pareto Mix (Orders vs Revenue Share)
    tier_df = pd.DataFrame(kpis["by_price_tier"])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    x_t = np.arange(len(tier_df))
    w = 0.35
    b1 = ax.bar(x_t - w / 2, tier_df["order_share_pct"], width=w, color=PALETTE["secondary"], label="Share of Orders (%)")
    b2 = ax.bar(x_t + w / 2, tier_df["revenue_share_pct"], width=w, color=PALETTE["primary"], label="Share of Revenue (%)")
    ax.set_xticks(x_t)
    ax.set_xticklabels([f"{t}\n(AOV: ${aov:,.0f})" for t, aov in zip(tier_df["price_tier"], tier_df["aov"])])
    ax.set_ylabel("Percentage (%)")
    ax.set_ylim(0, 100)
    ax.set_title("Price Tier Contribution: Order Volume vs Revenue Share")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.legend()
    for bar in list(b1) + list(b2):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{bar.get_height():.1f}%",
            ha="center",
            fontsize=9,
            fontweight="bold",
        )
    plt.tight_layout()
    p4 = output_dir / "price_tier_mix.png"
    fig.savefig(p4, dpi=180)
    plt.close(fig)
    saved_paths.append(p4)

    # 5. Day-of-Week Revenue & AOV
    dow_df = pd.DataFrame(kpis["by_day_of_week"])
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    colors = [
        PALETTE["accent"] if dt == "Weekend" else PALETTE["primary"]
        for dt in dow_df["day_type"]
    ]
    bars_d = ax.bar(dow_df["day_name"], dow_df["revenue"], color=colors, width=0.6)
    ax.yaxis.set_major_formatter("${x:,.0f}")
    ax.set_title("Revenue by Day of Week (Amber = Weekend)")
    ax.set_ylabel("Total Revenue ($)")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    for bar, (_, row) in zip(bars_d, dow_df.iterrows()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 900,
            f"${row['revenue']/1000:.1f}k\n({row['orders']} tx)",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.set_ylim(0, max(dow_df["revenue"]) * 1.18)
    plt.tight_layout()
    p5 = output_dir / "day_of_week_analysis.png"
    fig.savefig(p5, dpi=180)
    plt.close(fig)
    saved_paths.append(p5)

    logger.info("Generated %d charts in %s", len(saved_paths), output_dir)
    return saved_paths

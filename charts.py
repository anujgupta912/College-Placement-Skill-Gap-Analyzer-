import matplotlib.pyplot as plt
import pandas as pd


def plot_branch_placement(branch_df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(6, 4))
    if branch_df.empty:
        ax.text(0.5, 0.5, "No branch data available", ha="center", va="center")
        ax.axis("off")
        return fig

    bars = ax.bar(branch_df["Branch"], branch_df["Placement_Rate_Pct"], color="#2563EB", width=0.55)
    ax.set_title("Placement Rate by Branch (%)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Placement Rate (%)")
    ax.set_ylim(0, 110)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + 2,
            f"{height:.1f}%",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    fig.tight_layout()
    return fig


def plot_package_by_role(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(6.5, 4))
    placed_df = df[(df["Placed"] == "Yes") & (df["Package_LPA"] > 0)]

    if placed_df.empty:
        ax.text(0.5, 0.5, "No placed salary records available", ha="center", va="center")
        ax.axis("off")
        return fig

    roles = sorted(placed_df["Role"].unique().tolist())
    data_groups = [placed_df.loc[placed_df["Role"] == r, "Package_LPA"].to_numpy() for r in roles]

    box = ax.boxplot(data_groups, patch_artist=True)
    for patch in box["boxes"]:
        patch.set_facecolor("#93C5FD")
        patch.set_edgecolor("#1D4ED8")
    for median in box["medians"]:
        median.set_color("#1E3A8A")
        median.set_linewidth(2)

    ax.set_xticks(range(1, len(roles) + 1))
    ax.set_xticklabels(roles, rotation=20, ha="right", fontsize=9)
    ax.set_title("Package Distribution by Job Role (LPA)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Package (LPA)")
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    fig.tight_layout()
    return fig


def plot_skill_demand(skill_df: pd.DataFrame, title: str = "Top In-Demand Skills"):
    fig, ax = plt.subplots(figsize=(7, 4.2))
    if skill_df.empty:
        ax.text(0.5, 0.5, "No skill records available", ha="center", va="center")
        ax.axis("off")
        return fig

    top_df = skill_df.head(10).sort_values("Demand_Pct", ascending=True)
    bars = ax.barh(top_df["Skill"], top_df["Demand_Pct"], color="#0D9488")
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlabel("Share of Placed Students (%)")
    ax.set_xlim(0, 110)
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    for bar in bars:
        width = bar.get_width()
        ax.text(width + 1.5, bar.get_y() + bar.get_height() / 2, f"{width:.1f}%", va="center", fontsize=9)

    fig.tight_layout()
    return fig


def plot_missing_skills(missing_df: pd.DataFrame, target_role: str):
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    if missing_df.empty:
        ax.text(0.5, 0.5, "No core skill gaps detected!", ha="center", va="center", fontsize=11)
        ax.axis("off")
        return fig

    plot_df = missing_df.head(8).sort_values("Demand_Pct", ascending=True)
    bars = ax.barh(plot_df["Skill"], plot_df["Demand_Pct"], color="#DC2626")
    ax.set_title(f"Priority Missing Skills for {target_role}", fontsize=12, fontweight="bold")
    ax.set_xlabel("Appears in % of Historical Hires")
    ax.set_xlim(0, 110)
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    for bar in bars:
        width = bar.get_width()
        ax.text(width + 1.5, bar.get_y() + bar.get_height() / 2, f"{width:.1f}%", va="center", fontsize=9)

    fig.tight_layout()
    return fig

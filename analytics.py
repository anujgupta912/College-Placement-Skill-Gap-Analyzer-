import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {
    "Student_ID",
    "Branch",
    "CGPA",
    "Skills",
    "Placed",
    "Role",
    "Package_LPA",
}


def load_and_clean_data(source) -> pd.DataFrame:
    df = pd.read_csv(source)
    df.columns = [col.strip() for col in df.columns]

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")

    for col in ["Branch", "Placed", "Role", "Skills"]:
        df[col] = df[col].fillna("").astype(str).str.strip()

    df["Placed"] = df["Placed"].str.capitalize()
    df["CGPA"] = pd.to_numeric(df["CGPA"], errors="coerce").fillna(0.0)
    df["Package_LPA"] = pd.to_numeric(df["Package_LPA"], errors="coerce").fillna(0.0)
    return df


def get_kpi_summary(df: pd.DataFrame) -> dict:
    total = len(df)
    placed_df = df[df["Placed"] == "Yes"]
    placed_count = len(placed_df)
    placement_rate = round((placed_count / total) * 100, 1) if total > 0 else 0.0

    pkgs = placed_df["Package_LPA"].to_numpy()
    pkgs = pkgs[pkgs > 0]

    return {
        "total_students": total,
        "placed_count": placed_count,
        "placement_rate": placement_rate,
        "avg_package": float(np.round(np.mean(pkgs), 2)) if len(pkgs) else 0.0,
        "median_package": float(np.round(np.median(pkgs), 2)) if len(pkgs) else 0.0,
        "max_package": float(np.round(np.max(pkgs), 2)) if len(pkgs) else 0.0,
    }


def get_branch_summary(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(
            columns=["Branch", "Total_Students", "Placed_Count", "Placement_Rate_Pct", "Avg_Package_LPA"]
        )

    summary = df.groupby("Branch", as_index=False).agg(
        Total_Students=("Student_ID", "count"),
        Placed_Count=("Placed", lambda s: int((s == "Yes").sum())),
    )

    placed_pkg = (
        df[df["Placed"] == "Yes"]
        .groupby("Branch", as_index=False)["Package_LPA"]
        .mean()
        .rename(columns={"Package_LPA": "Avg_Package_LPA"})
    )

    summary = summary.merge(placed_pkg, on="Branch", how="left")
    summary["Avg_Package_LPA"] = summary["Avg_Package_LPA"].fillna(0.0).round(2)
    summary["Placement_Rate_Pct"] = (
        (summary["Placed_Count"] / summary["Total_Students"]) * 100
    ).round(1)
    return summary.sort_values("Placement_Rate_Pct", ascending=False).reset_index(drop=True)


def get_all_unique_skills(df: pd.DataFrame) -> list[str]:
    skills = df["Skills"].dropna().str.split(",").explode().str.strip()
    skills = skills[skills != ""]
    return sorted(skills.unique().tolist())


def get_skill_demand(df: pd.DataFrame, role: str | None = None) -> pd.DataFrame:
    placed_df = df[df["Placed"] == "Yes"]
    if role and role != "All Roles":
        placed_df = placed_df[placed_df["Role"] == role]

    total_hires = len(placed_df)
    if total_hires == 0:
        return pd.DataFrame(columns=["Skill", "Count", "Demand_Pct"])

    skills_series = placed_df["Skills"].dropna().str.split(",").explode().str.strip()
    skills_series = skills_series[skills_series != ""]

    counts = skills_series.value_counts().reset_index()
    counts.columns = ["Skill", "Count"]
    counts["Demand_Pct"] = ((counts["Count"] / total_hires) * 100).round(1)
    return counts


def analyze_student_gap(
    df: pd.DataFrame,
    target_role: str,
    student_cgpa: float,
    student_skills: list[str],
) -> dict | None:
    role_df = df[(df["Placed"] == "Yes") & (df["Role"] == target_role)]
    if role_df.empty:
        return None

    cgpas = role_df["CGPA"].to_numpy()
    cgpa_percentile = float(np.round(np.mean(cgpas <= student_cgpa) * 100, 1))
    role_avg_cgpa = float(np.round(np.mean(cgpas), 2))
    role_median_pkg = float(np.round(np.median(role_df["Package_LPA"].to_numpy()), 2))

    skill_demand = get_skill_demand(df, role=target_role)
    # Focus on skills held by at least 15% of hired students for this role
    core_skills = skill_demand[skill_demand["Demand_Pct"] >= 15.0].copy()
    if core_skills.empty:
        core_skills = skill_demand.copy()

    student_set = {s.strip().lower() for s in student_skills}
    core_skills["Has_Skill"] = core_skills["Skill"].str.lower().isin(student_set)

    # Weighted match score: higher-demand skills carry more weight
    total_weight = core_skills["Demand_Pct"].sum()
    matched_weight = core_skills.loc[core_skills["Has_Skill"], "Demand_Pct"].sum()
    match_score = float(np.round((matched_weight / total_weight) * 100, 1)) if total_weight > 0 else 0.0

    matched_skills = core_skills.loc[core_skills["Has_Skill"], "Skill"].tolist()
    missing_skills_df = (
        core_skills.loc[~core_skills["Has_Skill"], ["Skill", "Demand_Pct"]]
        .sort_values("Demand_Pct", ascending=False)
        .reset_index(drop=True)
    )

    return {
        "match_score": match_score,
        "cgpa_percentile": cgpa_percentile,
        "role_avg_cgpa": role_avg_cgpa,
        "role_median_pkg": role_median_pkg,
        "matched_skills": matched_skills,
        "missing_skills_df": missing_skills_df,
    }


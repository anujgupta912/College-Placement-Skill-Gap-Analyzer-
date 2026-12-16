import matplotlib.pyplot as plt
import streamlit as st

from analytics import (
    analyze_student_gap,
    get_all_unique_skills,
    get_branch_summary,
    get_kpi_summary,
    get_skill_demand,
    load_and_clean_data,
)
from charts import (
    plot_branch_placement,
    plot_missing_skills,
    plot_package_by_role,
    plot_skill_demand,
)

st.set_page_config(page_title="College Placement & Skill-Gap Analyzer", layout="wide")
st.title("College Placement & Skill-Gap Analyzer")
st.caption("Analyze campus placement trends and benchmark student skills against historical hires.")

# Sidebar: Data Source & Filters
st.sidebar.header("Data & Filters")
uploaded_file = st.sidebar.file_uploader("Upload Placement CSV (optional)", type=["csv"])

try:
    source = uploaded_file if uploaded_file is not None else "data/placements.csv"
    df = load_and_clean_data(source)
except Exception as err:
    st.error(f"Could not load dataset: {err}")
    st.info("Run `python generate_data.py` first or upload a valid CSV file.")
    st.stop()

branches = sorted(df["Branch"].unique().tolist())
selected_branches = st.sidebar.multiselect("Filter by Branch", options=branches, default=branches)
filtered_df = df[df["Branch"].isin(selected_branches)]

if filtered_df.empty:
    st.warning("Select at least one branch in the sidebar to view analytics.")
    st.stop()

placed_roles = sorted(filtered_df.loc[filtered_df["Placed"] == "Yes", "Role"].unique().tolist())

tab_dashboard, tab_student = st.tabs(["Placement Analytics Dashboard", "Student Skill-Gap Checker"])

# --- TAB 1: PLACEMENT DASHBOARD ---
with tab_dashboard:
    kpis = get_kpi_summary(filtered_df)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Placement Rate", f"{kpis['placement_rate']}%", f"{kpis['placed_count']}/{kpis['total_students']} students")
    c2.metric("Average Package", f"{kpis['avg_package']} LPA")
    c3.metric("Median Package", f"{kpis['median_package']} LPA")
    c4.metric("Highest Package", f"{kpis['max_package']} LPA")

    st.divider()

    col_left, col_right = st.columns(2)
    branch_summary = get_branch_summary(filtered_df)

    with col_left:
        fig_branch = plot_branch_placement(branch_summary)
        st.pyplot(fig_branch)
        plt.close(fig_branch)

    with col_right:
        fig_pkg = plot_package_by_role(filtered_df)
        st.pyplot(fig_pkg)
        plt.close(fig_pkg)

    st.subheader("Skill Demand Breakdown")
    role_filter = st.selectbox("Inspect skill demand by role", options=["All Roles"] + placed_roles)
    skill_demand_df = get_skill_demand(filtered_df, role=role_filter)

    col_skill_chart, col_branch_table = st.columns([1.3, 1])
    with col_skill_chart:
        fig_skills = plot_skill_demand(skill_demand_df, title=f"Top Skills: {role_filter}")
        st.pyplot(fig_skills)
        plt.close(fig_skills)

    with col_branch_table:
        st.markdown("**Branch Performance Table**")
        st.dataframe(branch_summary, use_container_width=True, hide_index=True)
        csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Filtered Placement Report (CSV)",
            data=csv_bytes,
            file_name="filtered_placement_report.csv",
            mime="text/csv",
        )

# --- TAB 2: STUDENT SKILL-GAP CHECKER ---
with tab_student:
    st.subheader("Benchmark Your Profile Against Placed Seniors")

    all_skills = get_all_unique_skills(df)
    if not placed_roles:
        st.warning("No placed roles found in the current branch filter.")
    else:
        in_col1, in_col2 = st.columns(2)
        with in_col1:
            target_role = st.selectbox("Target Job Role", options=placed_roles)
            student_cgpa = st.slider("Your Current CGPA", min_value=5.0, max_value=10.0, value=7.8, step=0.1)
        with in_col2:
            student_skills = st.multiselect(
                "Select Your Current Skills",
                options=all_skills,
                default=[s for s in ["Python", "SQL", "Git"] if s in all_skills],
            )

        result = analyze_student_gap(df, target_role, student_cgpa, student_skills)

        if result:
            m1, m2, m3 = st.columns(3)
            m1.metric("Weighted Skill Match", f"{result['match_score']}%")
            m2.metric(
                "Your CGPA Percentile",
                f"{result['cgpa_percentile']}th",
                f"Role avg: {result['role_avg_cgpa']}",
            )
            m3.metric("Target Role Median Package", f"{result['role_median_pkg']} LPA")

            if result["match_score"] >= 75:
                st.success(f"Strong alignment for {target_role}. Focus on mock interviews and system/project depth.")
            elif result["match_score"] >= 45:
                st.info(f"Moderate alignment for {target_role}. Closing the top 2-3 missing skills below will significantly raise your chances.")
            else:
                st.warning(f"Early-stage match for {target_role}. Prioritize the highest-demand missing skills below first.")

            res_col1, res_col2 = st.columns([1.3, 1])
            with res_col1:
                fig_gap = plot_missing_skills(result["missing_skills_df"], target_role)
                st.pyplot(fig_gap)
                plt.close(fig_gap)

            with res_col2:
                st.markdown("**Matched Skills**")
                if result["matched_skills"]:
                    st.write(", ".join(result["matched_skills"]))
                else:
                    st.write("None yet.")

                st.markdown("**Recommended Learning Priority**")
                if not result["missing_skills_df"].empty:
                    st.dataframe(result["missing_skills_df"], use_container_width=True, hide_index=True)
                    roadmap_csv = result["missing_skills_df"].to_csv(index=False).encode("utf-8")
                    st.download_button(
                        label="Download Skill-Gap Roadmap (CSV)",
                        data=roadmap_csv,
                        file_name=f"{target_role.lower().replace(' ', '_')}_skill_gap.csv",
                        mime="text/csv",
                    )
                else:
                    st.write("You already cover every core skill for this role.")
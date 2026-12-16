import os
import numpy as np
import pandas as pd

def create_sample_dataset(n_students: int = 200, seed: int = 42) -> None:
    rng = np.random.default_rng(seed)

    branches = ["CSE", "IT", "ECE", "ME"]
    branch_weights = [0.40, 0.25, 0.20, 0.15]

    role_skills = {
        "Software Engineer": ["Python", "Java", "C++", "DSA", "SQL", "Git", "Docker", "System Design"],
        "Data Analyst": ["Python", "SQL", "Pandas", "Excel", "Power BI", "Statistics", "Matplotlib", "Tableau"],
        "Web Developer": ["HTML/CSS", "JavaScript", "React", "Node.js", "SQL", "Git", "REST API", "MongoDB"],
        "ML Engineer": ["Python", "NumPy", "Pandas", "Scikit-learn", "SQL", "Statistics", "Deep Learning", "Git"],
        "QA Engineer": ["Python", "Selenium", "SQL", "Manual Testing", "Git", "REST API", "Jira"],
    }
    role_pkg_means = {
        "Software Engineer": 9.5,
        "Data Analyst": 7.2,
        "Web Developer": 7.8,
        "ML Engineer": 11.0,
        "QA Engineer": 6.0,
    }
    roles = list(role_skills.keys())
    all_skills = sorted({s for skills in role_skills.values() for s in skills})

    rows = []
    for i in range(1, n_students + 1):
        branch = rng.choice(branches, p=branch_weights)
        cgpa = float(np.round(np.clip(rng.normal(7.6, 0.9), 5.5, 9.8), 2))
        internships = int(rng.choice([0, 1, 2], p=[0.40, 0.45, 0.15]))
        projects = int(rng.integers(1, 5))

        # Placement likelihood increases with CGPA, internships, and projects
        score = (cgpa - 6.0) * 0.22 + internships * 0.18 + projects * 0.05
        prob_placed = float(np.clip(score, 0.15, 0.95))
        placed = "Yes" if rng.random() < prob_placed else "No"

        if placed == "Yes":
            role = str(rng.choice(roles))
            core_pool = role_skills[role]
            n_core = int(rng.integers(4, len(core_pool) + 1))
            chosen = list(rng.choice(core_pool, size=n_core, replace=False))
            # Add 0-1 extra skill for realism
            if rng.random() < 0.4:
                chosen.append(str(rng.choice(all_skills)))
            skills_str = ", ".join(sorted(set(chosen)))

            base_pkg = role_pkg_means[role] + (cgpa - 7.5) * 1.1 + internships * 0.9
            pkg = float(np.round(np.clip(rng.normal(base_pkg, 1.4), 3.5, 24.0), 2))
        else:
            role = "Not Placed"
            n_rand = int(rng.integers(2, 5))
            chosen = list(rng.choice(all_skills, size=n_rand, replace=False))
            skills_str = ", ".join(sorted(set(chosen)))
            pkg = 0.0

        rows.append({
            "Student_ID": f"STU{i:03d}",
            "Branch": branch,
            "CGPA": cgpa,
            "Internships": internships,
            "Projects": projects,
            "Skills": skills_str,
            "Placed": placed,
            "Role": role,
            "Package_LPA": pkg,
        })

    os.makedirs("data", exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv("data/placements.csv", index=False)
    print(f"Saved {len(df)} records to data/placements.csv")

if __name__ == "__main__":
    create_sample_dataset()
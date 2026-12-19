"""Creates a realistic synthetic campus-placement dataset (data/placement_data.csv).
Swap with a Kaggle dataset if you like; keep the same column names."""
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
N = 1500
branches = ["CSE", "IT", "ECE", "EEE", "MECH", "CIVIL"]
df = pd.DataFrame({
    "student_id": [f"S{1000+i}" for i in range(N)],
    "branch": rng.choice(branches, N, p=[.3, .2, .2, .1, .1, .1]),
    "cgpa": np.clip(rng.normal(7.2, 1.0, N), 4, 10).round(2),
    "tenth_pct": np.clip(rng.normal(78, 9, N), 50, 100).round(1),
    "twelfth_pct": np.clip(rng.normal(76, 10, N), 50, 100).round(1),
    "internships": np.clip(rng.poisson(1.0, N), 0, 5),
    "projects": np.clip(rng.poisson(2.5, N), 0, 8),
    "certifications": np.clip(rng.poisson(1.5, N), 0, 6),
    "coding_score": np.clip(rng.normal(60, 20, N), 0, 100).round(0),
    "communication_score": np.clip(rng.normal(65, 15, N), 0, 100).round(0),
    "backlogs": rng.choice([0, 1, 2, 3], N, p=[.75, .15, .07, .03]),
    "tech_skills_count": np.clip(rng.poisson(5, N), 0, 15),
})
branch_bonus = df.branch.map({"CSE": .6, "IT": .6, "ECE": .2, "EEE": 0, "MECH": -.2, "CIVIL": -.3})
logit = (-9 + 0.7*df.cgpa + 0.02*df.coding_score + 0.015*df.communication_score
         + 0.45*df.internships + 0.15*df.projects + 0.12*df.certifications
         + 0.08*df.tech_skills_count - 0.9*df.backlogs + branch_bonus
         + rng.normal(0, .6, N))
df["placed"] = (rng.random(N) < 1/(1+np.exp(-logit))).astype(int)

lpa = (2.5 + 0.35*(df.cgpa-6) + 0.04*df.coding_score + 0.5*df.internships
       + 0.15*df.tech_skills_count + branch_bonus*1.5 + rng.normal(0, 1, N))
df["salary_lpa"] = np.where(df.placed == 1, lpa.clip(2.5, 30).round(1), 0)
df["salary_band"] = np.where(df.placed == 0, "None",
                    np.where(df.salary_lpa < 5, "Low",
                    np.where(df.salary_lpa < 9, "Mid", "High")))
df.to_csv("data/placement_data.csv", index=False)
print(df.placed.mean().round(2), "placement rate;", len(df), "rows saved")

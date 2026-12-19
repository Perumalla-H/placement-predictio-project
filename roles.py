"""Role -> required skills, skill list, and learning resources."""
ROLES = {
    "Data Analyst": ["python", "sql", "excel", "pandas", "power bi", "tableau", "statistics"],
    "Backend Developer": ["python", "java", "sql", "rest api", "django", "flask", "git", "docker"],
    "ML Engineer": ["python", "machine learning", "deep learning", "tensorflow", "pytorch", "pandas", "scikit-learn", "sql"],
    "Frontend Developer": ["html", "css", "javascript", "react", "git", "typescript"],
    "Full Stack Developer": ["javascript", "react", "node.js", "sql", "mongodb", "html", "css", "git"],
    "DevOps Engineer": ["linux", "docker", "kubernetes", "aws", "git", "ci/cd", "python"],
    "Embedded Engineer": ["c", "c++", "embedded", "microcontroller", "rtos", "python"],
}
ALL_SKILLS = sorted({s for v in ROLES.values() for s in v})

RESOURCES = {
    "python": "Python for Everybody (Coursera, free to audit)", "sql": "SQLBolt + Mode SQL Tutorial",
    "excel": "ExcelJet tutorials", "pandas": "Kaggle Learn: Pandas", "power bi": "Microsoft Learn: Power BI",
    "tableau": "Tableau Public training videos", "statistics": "Khan Academy Statistics",
    "java": "Java Programming (MOOC.fi)", "rest api": "FastAPI / REST tutorial (official docs)",
    "django": "Django official tutorial", "flask": "Flask official quickstart", "git": "Git & GitHub crash course (freeCodeCamp)",
    "docker": "Docker Getting Started (docs.docker.com)", "machine learning": "Andrew Ng's ML Specialization",
    "deep learning": "fast.ai Practical Deep Learning", "tensorflow": "TensorFlow tutorials",
    "pytorch": "PyTorch official tutorials", "scikit-learn": "scikit-learn user guide",
    "html": "MDN Web Docs", "css": "MDN CSS / Flexbox Froggy", "javascript": "javascript.info",
    "react": "react.dev Learn", "typescript": "TypeScript Handbook", "node.js": "Node.js official guides",
    "mongodb": "MongoDB University (free)", "linux": "Linux Journey", "kubernetes": "Kubernetes basics (kubernetes.io)",
    "aws": "AWS Cloud Practitioner Essentials", "ci/cd": "GitHub Actions docs", "c": "CS50 / K&R C",
    "c++": "learncpp.com", "embedded": "Embedded Systems (NPTEL)", "microcontroller": "Arduino / STM32 project tutorials",
    "rtos": "FreeRTOS getting started",
}

def recommend(skills, top=3):
    have = {s.lower() for s in skills}
    out = []
    for role, req in ROLES.items():
        match = [s for s in req if s in have]
        out.append({"role": role, "match": round(100*len(match)/len(req)),
                    "have": match, "missing": [s for s in req if s not in have]})
    return sorted(out, key=lambda r: -r["match"])[:top]

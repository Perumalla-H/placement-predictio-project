"""Resume parsing + scoring (keyword/regex NLP, no paid APIs)."""
import re, io
from roles import ALL_SKILLS

EXTRA_SKILLS = ["java", "c", "c++", "html", "css", "excel", "git", "aws", "linux"]
SECTIONS = {"education": r"education|academic", "experience": r"experience|internship|work history",
            "projects": r"projects?", "skills": r"skills|technologies|tech stack",
            "certifications": r"certifications?|courses|achievements"}
VERBS = ["developed", "built", "designed", "implemented", "led", "created", "optimized", "deployed", "analyzed", "improved"]

def extract_text(file):
    name = file.name.lower()
    data = file.read()
    if name.endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    if name.endswith(".docx"):
        import docx
        return "\n".join(p.text for p in docx.Document(io.BytesIO(data)).paragraphs)
    return data.decode("utf-8", errors="ignore")

def find_skills(text):
    t = text.lower(); found = []
    for s in sorted(set(ALL_SKILLS + EXTRA_SKILLS)):
        if re.search(r"(?<![a-z0-9+#])" + re.escape(s) + r"(?![a-z0-9+#])", t):
            found.append(s)
    return found

def analyze(text):
    t = text.lower(); fb = []; score = 0
    sec = {k: bool(re.search(v, t)) for k, v in SECTIONS.items()}
    for k, ok in sec.items():                       # 5 sections x 8 = 40
        score += 8 if ok else 0
        if not ok: fb.append(f"Add a '{k.title()}' section.")
    skills = find_skills(text)
    score += min(len(skills), 10) * 2                # up to 20
    if len(skills) < 5: fb.append("List more relevant technical skills (aim for 8+).")
    contact = 0
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text): contact += 5
    else: fb.append("Add a professional email address.")
    if re.search(r"(\+?\d[\d\s-]{9,})", text): contact += 5
    else: fb.append("Add a phone number.")
    if re.search(r"linkedin|github", t): contact += 5
    else: fb.append("Add LinkedIn / GitHub links.")
    score += contact                                 # up to 15
    verbs = sum(v in t for v in VERBS); score += min(verbs, 5) * 2   # up to 10
    if verbs < 3: fb.append("Start bullet points with action verbs (built, developed, optimized...).")
    if len(re.findall(r"\d+%|\d+\+|\d{2,}", text)) >= 3: score += 10
    else: fb.append("Quantify impact with numbers (e.g., 'improved accuracy by 12%').")
    words = len(text.split())
    if 250 <= words <= 900: score += 5
    else: fb.append(f"Resume length is {words} words; aim for 250-900 (1 page for freshers).")
    return {"score": min(score, 100), "skills": skills, "sections": sec, "feedback": fb, "words": words}

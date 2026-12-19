import json, os, re, pandas as pd, plotly.express as px, streamlit as st
import db, ml, resume as rs
from roles import recommend, RESOURCES, ROLES

st.set_page_config(page_title="AI Career Intelligence", page_icon="🎯", layout="wide")
db.init()
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)+$")
if not os.path.exists("models/model.joblib"):
    st.error("Model not found. Run:  python generate_data.py && python train.py"); st.stop()

# ---------------- Auth ----------------
if "user" not in st.session_state:
    st.title("🎯 AI Career Intelligence & Placement Prediction")
    t1, t2 = st.tabs(["Login", "Register (student)"])
    with t1:
        u = st.text_input("Email", key="lu", placeholder="you@example.com"); p = st.text_input("Password", type="password", key="lp")
        if st.button("Login"):
            user = db.login(u, p)
            if user: st.session_state.user = user; st.rerun()
            else: st.error("Invalid credentials")
        st.caption("Demo logins: admin / admin123 · student / student123 (or use your registered email)")
    with t2:
        n = st.text_input("Full name")
        ru = st.text_input("Email", key="ru", placeholder="you@gmail.com / you@college.edu.in / any email")
        rp = st.text_input("Password", type="password", key="rp")
        if st.button("Create account"):
            email = ru.strip().lower()
            if not EMAIL_RE.match(email): st.warning("Please enter a valid email address (any domain is accepted).")
            elif len(rp) < 6: st.warning("Password must be at least 6 characters.")
            elif db.add_user(email, rp, "student", n): st.success("Account created. Please log in.")
            else: st.error("This email is already registered.")
    st.stop()

user = st.session_state.user
st.sidebar.title(f"👋 {user['name']}"); st.sidebar.caption(user["role"].title())
if st.sidebar.button("Logout"): st.session_state.clear(); st.rerun()

# ---------------- Student ----------------
def student_view():
    page = st.sidebar.radio("Menu", ["Dashboard", "Placement Prediction", "Resume Analyzer", "Career Roles & Skill Gap"])
    ss = st.session_state

    if page == "Placement Prediction":
        st.header("Placement Prediction")
        with st.form("f"):
            c1, c2, c3 = st.columns(3)
            branch = c1.selectbox("Branch", ["CSE", "IT", "ECE", "EEE", "MECH", "CIVIL"])
            cgpa = c1.number_input("CGPA", 0.0, 10.0, 7.0, 0.1)
            tenth = c1.number_input("10th %", 0.0, 100.0, 80.0)
            twelfth = c2.number_input("12th %", 0.0, 100.0, 78.0)
            intern = c2.number_input("Internships", 0, 10, 1)
            proj = c2.number_input("Projects", 0, 15, 2)
            cert = c3.number_input("Certifications", 0, 15, 1)
            coding = c3.slider("Coding skill score", 0, 100, 60)
            comm = c3.slider("Communication score", 0, 100, 65)
            back = c1.number_input("Active backlogs", 0, 10, 0)
            nskills = c2.number_input("Number of technical skills", 0, 30, len(ss.get("skills", [])) or 5)
            go = st.form_submit_button("Predict")
        if go:
            row = dict(branch=branch, cgpa=cgpa, tenth_pct=tenth, twelfth_pct=twelfth, internships=intern, projects=proj,
                       certifications=cert, coding_score=coding, communication_score=comm, backlogs=back, tech_skills_count=nskills)
            prob, placed, band, expl = ml.predict(row)
            ss.pred = dict(prob=prob, placed=placed, band=band)
            db.save_prediction(user["id"], prob, placed, band, ss.get("resume", {}).get("score"))
            a, b, c = st.columns(3)
            a.metric("Placement probability", f"{prob*100:.1f}%"); b.metric("Label", "Placed ✅" if placed else "Not placed ❌")
            c.metric("Salary band", band)
            st.progress(min(prob, 1.0))
            st.subheader("Why this prediction?")
            d = expl.reset_index(); d.columns = ["factor", "impact"]
            fig = px.bar(d, x="impact", y="factor", orientation="h", color=d.impact > 0,
                         color_discrete_map={True: "#2e9e5b", False: "#d9534f"}, labels={"impact": "Effect on placement chance"})
            fig.update_layout(showlegend=False); st.plotly_chart(fig, use_container_width=True)
            st.caption("Green pushes the chance up, red pulls it down.")
        with st.expander("Model comparison"):
            m = json.load(open("models/metrics.json"))
            st.write(f"Best model: **{m['best']}**")
            st.dataframe(pd.DataFrame({k: {x: round(y, 3) for x, y in v.items() if x != "confusion_matrix"}
                                       for k, v in m["results"].items()}).T)
            for k, v in m["results"].items():
                st.write(k, "confusion matrix [[TN, FP],[FN, TP]]:", v["confusion_matrix"])

    elif page == "Resume Analyzer":
        st.header("Resume Analyzer")
        f = st.file_uploader("Upload PDF / DOCX / TXT", type=["pdf", "docx", "txt"])
        if f:
            try:
                text = rs.extract_text(f)
                if len(text.strip()) < 50: st.warning("Couldn't read enough text (scanned PDF?)."); return
                r = rs.analyze(text); ss.resume = r; ss.skills = r["skills"]
                st.metric("Resume score", f"{r['score']}/100"); st.progress(r["score"] / 100)
                c1, c2 = st.columns(2)
                c1.subheader("Sections found")
                for k, v in r["sections"].items(): c1.write(("✅ " if v else "❌ ") + k.title())
                c2.subheader("Skills detected"); c2.write(", ".join(r["skills"]) or "None detected")
                st.subheader("Feedback")
                for x in r["feedback"] or ["Great resume! Keep it updated."]: st.write("•", x)
            except Exception as e:
                st.error(f"Could not process the file: {e}")

    elif page == "Career Roles & Skill Gap":
        st.header("Career Recommendations")
        default = ", ".join(ss.get("skills", []))
        txt = st.text_area("Your skills (comma-separated; auto-filled from your resume)", default)
        skills = [s.strip().lower() for s in txt.split(",") if s.strip()]
        if skills:
            for r in recommend(skills):
                with st.container(border=True):
                    st.subheader(f"{r['role']} — {r['match']}% match"); st.progress(r["match"] / 100)
                    st.write("✅ Have:", ", ".join(r["have"]) or "—")
                    if r["missing"]:
                        st.write("📚 Roadmap for missing skills:")
                        for s in r["missing"]: st.write(f"- **{s}** → {RESOURCES.get(s, 'search official docs')}")
        else: st.info("Upload a resume or type skills to get recommendations.")

    else:
        st.header("My Dashboard")
        p, r = ss.get("pred"), ss.get("resume")
        c1, c2, c3 = st.columns(3)
        c1.metric("Placement chance", f"{p['prob']*100:.0f}%" if p else "—")
        c2.metric("Resume score", f"{r['score']}/100" if r else "—")
        c3.metric("Skills detected", len(ss.get("skills", [])))
        if ss.get("skills"):
            st.subheader("Top roles"); st.dataframe(pd.DataFrame(recommend(ss.skills))[["role", "match", "missing"]])
        h = db.history(user["id"])
        if not h.empty:
            st.subheader("Prediction history"); st.dataframe(h)
            st.plotly_chart(px.line(h.iloc[::-1], x="created", y="probability", markers=True), use_container_width=True)

# ---------------- Admin ----------------
def admin_view():
    st.header("Placement Officer Dashboard")
    df = pd.read_csv("data/placement_data.csv")
    df["probability"] = ml.predict_many(df)
    a, b, c, d = st.columns(4)
    a.metric("Students", len(df)); b.metric("Placement rate", f"{df.placed.mean()*100:.1f}%")
    c.metric("Avg CGPA", f"{df.cgpa.mean():.2f}"); d.metric("Avg package (LPA)", f"{df[df.placed==1].salary_lpa.mean():.1f}")
    br = df.groupby("branch").agg(students=("placed", "size"), placed_pct=("placed", "mean"), avg_lpa=("salary_lpa", lambda s: s[s > 0].mean())).reset_index()
    br["placed_pct"] = (br.placed_pct * 100).round(1)
    c1, c2 = st.columns(2)
    c1.plotly_chart(px.bar(br, x="branch", y="placed_pct", title="Branch-wise placement %"), use_container_width=True)
    c2.plotly_chart(px.histogram(df[df.placed == 1], x="salary_lpa", nbins=25, title="Salary distribution (LPA)"), use_container_width=True)
    c3_, c4_ = st.columns(2)
    c3_.plotly_chart(px.scatter(df, x="cgpa", y="coding_score", color=df.placed.map({1: "Placed", 0: "Not placed"}),
                                title="CGPA vs coding score", opacity=.6), use_container_width=True)
    demand = pd.Series([s for v in ROLES.values() for s in v]).value_counts().head(12).reset_index()
    demand.columns = ["skill", "roles_requiring"]
    c4_.plotly_chart(px.bar(demand, x="roles_requiring", y="skill", orientation="h", title="Skill demand (across tracked roles)"), use_container_width=True)
    st.subheader("⚠️ At-risk students (placement probability < 40%)")
    risk = df[df.probability < 0.4].sort_values("probability")
    sel = st.multiselect("Filter by branch", sorted(df.branch.unique()))
    if sel: risk = risk[risk.branch.isin(sel)]
    st.dataframe(risk[["student_id", "branch", "cgpa", "coding_score", "internships", "backlogs", "probability"]].round(2), use_container_width=True)
    st.download_button("Download at-risk list (CSV)", risk.to_csv(index=False), "at_risk_students.csv")

(student_view if user["role"] == "student" else admin_view)()

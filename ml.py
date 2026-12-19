"""Model loading, prediction and explanation helpers."""
import joblib, numpy as np, pandas as pd

NUM = ["cgpa", "tenth_pct", "twelfth_pct", "internships", "projects", "certifications",
       "coding_score", "communication_score", "backlogs", "tech_skills_count"]
CAT = ["branch"]
FEATURES = NUM + CAT
_bundle = None

def bundle():
    global _bundle
    if _bundle is None:
        _bundle = joblib.load("models/model.joblib")
    return _bundle

def predict(row: dict):
    b = bundle()
    X = pd.DataFrame([row])[FEATURES]
    Xt = b["pre"].transform(X)
    prob = float(b["model"].predict_proba(Xt)[0, 1])
    placed = prob >= 0.5
    band = b["salary_model"].predict(Xt)[0] if placed else "None"
    return prob, placed, band, explain(Xt)

def predict_many(df: pd.DataFrame):
    b = bundle()
    return b["model"].predict_proba(b["pre"].transform(df[FEATURES]))[:, 1]

def explain(Xt):
    """Top factors pushing the prediction up/down (SHAP for tree models, coef otherwise)."""
    b = bundle(); names = b["feature_names"]; model = b["model"]
    try:
        if hasattr(model, "feature_importances_"):
            import shap
            sv = shap.TreeExplainer(model).shap_values(Xt)
            if isinstance(sv, list): sv = sv[1]
            sv = np.array(sv)
            vals = sv[0, :, 1] if sv.ndim == 3 else sv[0]
        else:
            vals = model.coef_[0] * np.asarray(Xt)[0]
    except Exception:
        vals = np.asarray(model.feature_importances_) * np.asarray(Xt)[0]
    s = pd.Series(vals, index=names).sort_values(key=abs, ascending=False).head(6)
    return s.sort_values()

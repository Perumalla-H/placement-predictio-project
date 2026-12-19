"""Trains LR / RF / XGBoost, compares them, saves the best + a salary-band model."""
import json, joblib, numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from ml import NUM, CAT, FEATURES
try:
    from xgboost import XGBClassifier
    xgb = XGBClassifier(n_estimators=250, max_depth=4, learning_rate=0.08, eval_metric="logloss", random_state=42)
except ImportError:
    xgb = GradientBoostingClassifier(random_state=42)   # fallback

df = pd.read_csv("data/placement_data.csv")
X, y = df[FEATURES], df.placed
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

pre = ColumnTransformer([("num", StandardScaler(), NUM),
                         ("cat", OneHotEncoder(handle_unknown="ignore"), CAT)])
Xtr_t, Xte_t = pre.fit_transform(Xtr), pre.transform(Xte)
names = NUM + list(pre.named_transformers_["cat"].get_feature_names_out(CAT))

models = {"Logistic Regression": LogisticRegression(max_iter=1000),
          "Random Forest": RandomForestClassifier(n_estimators=300, random_state=42),
          "XGBoost": xgb}
results, fitted = {}, {}
for n, m in models.items():
    m.fit(Xtr_t, ytr); p = m.predict(Xte_t); fitted[n] = m
    results[n] = {"accuracy": accuracy_score(yte, p), "precision": precision_score(yte, p),
                  "recall": recall_score(yte, p), "f1": f1_score(yte, p),
                  "confusion_matrix": confusion_matrix(yte, p).tolist()}
    print(f"{n:20s}", {k: round(v, 3) for k, v in results[n].items() if k != "confusion_matrix"})

best = max(results, key=lambda k: results[k]["f1"])
print("Best model:", best)

# Salary band model (only for placed students)
placed = df[df.placed == 1]
sal = RandomForestClassifier(n_estimators=200, random_state=42).fit(pre.transform(placed[FEATURES]), placed.salary_band)

joblib.dump({"pre": pre, "model": fitted[best], "salary_model": sal, "feature_names": names, "best": best},
            "models/model.joblib")
json.dump({"best": best, "results": results}, open("models/metrics.json", "w"), indent=2)

# AI-Powered Career Intelligence & Placement Prediction System

## Run
```
pip install -r requirements.txt
python generate_data.py     # creates data/placement_data.csv
python train.py             # trains 3 models, saves models/model.joblib
streamlit run app.py
```
Logins: admin / admin123 · student / student123 (or register a new student).

## Architecture
```mermaid
flowchart LR
  UI[Streamlit UI] --> Auth[db.py SQLite auth]
  UI --> ML[ml.py predict + SHAP]
  UI --> RS[resume.py analyzer]
  UI --> RC[roles.py recommender]
  ML --> M[(models/model.joblib)]
  T[train.py] --> M
  G[generate_data.py] --> D[(placement_data.csv)] --> T
```
## Future scope
LLM career chatbot (Claude API), job-portal API integration, spaCy NER for resumes, real college data, email alerts for at-risk students.

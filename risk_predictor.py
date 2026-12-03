"""Student Academic Risk Predictor (scikit-learn).

Trains Logistic Regression, Random Forest and Gradient Boosting (XGBoost is used
instead if installed), prints precision / recall / F1 / confusion matrix / ROC-AUC,
then predicts for one student and suggests actions.

  python risk_predictor.py                       # train on synthetic demo data
  python risk_predictor.py --csv students.csv    # train on a real dataset
The CSV needs the FEATURES columns below plus a 'risk' column (Low/Medium/High).
"""
import argparse

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ["attendance", "gpa", "assignments", "quiz", "study_hours", "mentoring", "internet"]
LABELS = ["Low", "Medium", "High"]
TIPS = {
    "attendance": "Aim for 85% attendance or more and ask for the notes you missed.",
    "gpa": "Book a remedial session for the subjects that pulled the GPA down.",
    "assignments": "Submit every assignment on time; partial work still earns marks.",
    "quiz": "Revise past quizzes weekly and form a small study group.",
    "study_hours": "Fix a daily study slot and build towards 10 hours a week.",
    "mentoring": "Meet a mentor.",
    "internet": "Use the library or a lab for reliable internet.",
}


def synthetic_data(n=1500, seed=42):
    """Demo data only. Replace with a real dataset (e.g. from Kaggle) for the report."""
    r = np.random.default_rng(seed)
    df = pd.DataFrame({
        "attendance": r.normal(78, 14, n).clip(20, 100),
        "gpa": r.normal(7, 1.3, n).clip(2, 10),
        "assignments": r.normal(75, 18, n).clip(10, 100),
        "quiz": r.normal(60, 17, n).clip(5, 100),
        "study_hours": r.normal(8, 4, n).clip(0, 30),
        "mentoring": r.integers(0, 2, n),
        "internet": (r.random(n) < .85).astype(int),
    })
    short = lambda t, x: np.maximum(0, t - x) / t
    s = (short(85, df.attendance) * 25 + short(7.5, df.gpa) * 25 + short(90, df.assignments) * 20
         + short(70, df.quiz) * 15 + short(10, df.study_hours) * 10
         + (1 - df.mentoring) * 3 + (1 - df.internet) * 2 + r.normal(0, 3, n))
    df["risk"] = pd.cut(s, [-np.inf, 12, 25, np.inf], labels=LABELS).astype(str)
    return df


def get_models():
    models = {
        "Logistic Regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42),
    }
    try:
        from xgboost import XGBClassifier  # optional
        models["XGBoost"] = XGBClassifier(n_estimators=200, eval_metric="mlogloss")
    except ImportError:
        models["Gradient Boosting"] = GradientBoostingClassifier(random_state=42)
    return models


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv")
    ap.add_argument("--student", nargs=7, type=float, metavar=tuple(FEATURES),
                    default=[72, 6.8, 65, 48, 6, 0, 1])
    a = ap.parse_args()

    df = pd.read_csv(a.csv) if a.csv else synthetic_data()
    y = df["risk"].map({l: i for i, l in enumerate(LABELS)})
    Xtr, Xte, ytr, yte = train_test_split(df[FEATURES], y, test_size=.25, stratify=y, random_state=42)

    best, best_f1 = None, -1
    for name, m in get_models().items():
        m.fit(Xtr, ytr)
        pred = m.predict(Xte)
        rep = classification_report(yte, pred, target_names=LABELS, output_dict=True, zero_division=0)
        auc = roc_auc_score(yte, m.predict_proba(Xte), multi_class="ovr")
        print(f"\n=== {name} ===\naccuracy {rep['accuracy']:.3f} | macro F1 {rep['macro avg']['f1-score']:.3f} "
              f"| ROC-AUC {auc:.3f}")
        print(classification_report(yte, pred, target_names=LABELS, zero_division=0))
        print("Confusion matrix (rows = actual, cols = predicted):")
        print(confusion_matrix(yte, pred))
        if rep["macro avg"]["f1-score"] > best_f1:
            best, best_f1, best_name = m, rep["macro avg"]["f1-score"], name

    print(f"\nBest model by macro F1: {best_name}")
    if hasattr(best, "feature_importances_"):
        imp = sorted(zip(FEATURES, best.feature_importances_), key=lambda p: -p[1])
        print("Feature importance:", ", ".join(f"{k} {v:.2f}" for k, v in imp))

    student = pd.DataFrame([a.student], columns=FEATURES)
    probs = best.predict_proba(student)[0]
    print(f"\nPrediction for {dict(zip(FEATURES, a.student))}")
    print("Risk level:", LABELS[int(np.argmax(probs))], {l: round(float(p), 2) for l, p in zip(LABELS, probs)})
    weak = [f for f, ok in [("attendance", a.student[0] < 85), ("gpa", a.student[1] < 7.5),
                            ("assignments", a.student[2] < 90), ("quiz", a.student[3] < 70),
                            ("study_hours", a.student[4] < 10), ("mentoring", a.student[5] == 0),
                            ("internet", a.student[6] == 0)] if ok]
    print("Suggested actions:", *("\n - " + TIPS[f] for f in weak[:3]) or ["none"])


if __name__ == "__main__":
    main()

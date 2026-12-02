"""End-to-end customer churn analytics pipeline."""
from pathlib import Path
import json
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, classification_report

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/customer_churn.csv"
PROCESSED = ROOT / "data/processed"
REPORTS = ROOT / "reports"
DB = ROOT / "customer_churn.db"
PROCESSED.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

def main():
    df = pd.read_csv(RAW)
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.drop_duplicates(subset=["customer_id"]).copy()
    numeric = df.select_dtypes(include="number").columns
    for col in numeric:
        df[col] = df[col].fillna(df[col].median())
    df["churn_status"] = np.where(df["churned"].eq(1), "Churned", "Retained")
    df["recency_group"] = pd.cut(
        df["recency_days"], bins=[-1, 30, 60, 90, 180],
        labels=["0-30 days", "31-60 days", "61-90 days", "91-180 days"]
    ).astype(str)
    df["tenure_group"] = pd.cut(
        df["tenure_months"], bins=[0, 12, 24, 48, 72],
        labels=["0-12 months", "13-24 months", "25-48 months", "49-72 months"]
    ).astype(str)
    df["customer_value_band"] = pd.qcut(
        df["monetary_value"].rank(method="first"), q=4,
        labels=["Low", "Medium", "High", "Very High"]
    ).astype(str)

    df.to_csv(PROCESSED / "customers_cleaned.csv", index=False)

    # Aggregated datasets for Power BI and SQL validation
    overall = pd.DataFrame([{
        "total_customers": len(df),
        "churned_customers": int(df["churned"].sum()),
        "retained_customers": int((df["churned"] == 0).sum()),
        "churn_rate_pct": round(df["churned"].mean()*100, 2),
        "avg_tenure_months": round(df["tenure_months"].mean(), 2),
        "avg_monetary_value": round(df["monetary_value"].mean(), 2)
    }])
    overall.to_csv(PROCESSED / "overall_kpis.csv", index=False)

    for col, filename in [
        ("recency_group", "churn_by_recency.csv"),
        ("tenure_group", "churn_by_tenure.csv"),
        ("customer_value_band", "churn_by_value_band.csv")
    ]:
        summary = df.groupby(col, observed=False).agg(
            customers=("customer_id","count"),
            churned_customers=("churned","sum"),
            churn_rate=("churned","mean")
        ).reset_index()
        summary["churn_rate_pct"] = (summary["churn_rate"]*100).round(2)
        summary.to_csv(PROCESSED/filename, index=False)

    # Customer-level risk model. The target is synthetic in this demo dataset.
    features = ["tenure_months","recency_days","frequency_orders","monetary_value",
                "monthly_spend","support_tickets","satisfaction_score",
                "discount_user","payment_delays"]
    X, y = df[features], df["churned"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    numeric_features = [c for c in features if c != "discount_user"]
    categorical_features = ["discount_user"]
    pre = ColumnTransformer([
        ("num", Pipeline([("imputer",SimpleImputer(strategy="median")),
                          ("scale",StandardScaler())]), numeric_features),
        ("cat", SimpleImputer(strategy="most_frequent"), categorical_features)
    ])
    model = Pipeline([("preprocess",pre),("classifier",LogisticRegression(max_iter=1000,class_weight="balanced"))])
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    proba = model.predict_proba(X_test)[:,1]
    metrics = {
        "note": "Demonstration model trained on synthetic data; metrics are not evidence of real-world predictive performance.",
        "accuracy": round(float(accuracy_score(y_test,pred)),4),
        "precision": round(float(precision_score(y_test,pred,zero_division=0)),4),
        "recall": round(float(recall_score(y_test,pred,zero_division=0)),4),
        "f1_score": round(float(f1_score(y_test,pred,zero_division=0)),4),
        "roc_auc": round(float(roc_auc_score(y_test,proba)),4)
    }
    (REPORTS/"model_metrics.json").write_text(json.dumps(metrics,indent=2))
    cm = confusion_matrix(y_test,pred)
    pd.DataFrame(cm,index=["Actual_Retained","Actual_Churned"],
                 columns=["Predicted_Retained","Predicted_Churned"]).to_csv(REPORTS/"confusion_matrix.csv")

    # Score all customers for an illustrative risk prioritization list.
    df["churn_probability"] = model.predict_proba(X)[:,1]
    df["risk_band"] = pd.cut(df["churn_probability"], bins=[-0.001,0.30,0.60,1.0],
                             labels=["Low","Medium","High"]).astype(str)
    df[["customer_id","churn_probability","risk_band","churn_status"]].to_csv(
        PROCESSED/"customer_risk_scores.csv",index=False
    )

    # SQLite database for SQL practice / BI connection.
    with sqlite3.connect(DB) as conn:
        df.to_sql("customers", conn, if_exists="replace", index=False)
        overall.to_sql("overall_kpis", conn, if_exists="replace", index=False)

    # Charts
    counts = df["churn_status"].value_counts().reindex(["Retained", "Churned"], fill_value=0)
    plt.figure(figsize=(7,4))
    plt.bar(counts.index, counts.values)
    plt.ylabel("Customers")
    plt.title("Customer Retention vs Churn")
    plt.tight_layout()
    plt.savefig(REPORTS/"churn_distribution.png",dpi=160)
    plt.close()

    order=["0-30 days","31-60 days","61-90 days","91-180 days"]
    recency_rates = df.groupby("recency_group", observed=False)["churned"].mean().reindex(order)
    plt.figure(figsize=(8,4))
    plt.bar(recency_rates.index.astype(str), recency_rates.values)
    plt.ylabel("Churn rate")
    plt.xlabel("Days since last activity")
    plt.title("Churn Rate by Customer Recency")
    plt.tight_layout()
    plt.savefig(REPORTS/"churn_by_recency.png",dpi=160)
    plt.close()

    print("Pipeline completed.")
    print(json.dumps(metrics,indent=2))
    print(f"SQLite database: {DB}")

if __name__ == "__main__":
    main()

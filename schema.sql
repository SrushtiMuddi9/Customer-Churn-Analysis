-- SQLite schema is created automatically by src/pipeline.py.
-- This file documents the main analytical table.
CREATE TABLE IF NOT EXISTS customers (
    customer_id TEXT PRIMARY KEY,
    tenure_months INTEGER,
    recency_days INTEGER,
    frequency_orders INTEGER,
    monetary_value REAL,
    monthly_spend REAL,
    support_tickets INTEGER,
    satisfaction_score REAL,
    discount_user INTEGER,
    payment_delays INTEGER,
    churned INTEGER,
    churn_status TEXT,
    recency_group TEXT,
    tenure_group TEXT,
    customer_value_band TEXT,
    churn_probability REAL,
    risk_band TEXT
);

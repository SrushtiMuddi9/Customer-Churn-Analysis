# Power BI Dashboard Guide

## Import
Import `data/processed/customers_cleaned.csv` and `data/processed/customer_risk_scores.csv`.
Relate both tables on `customer_id` (one-to-one for this generated dataset), or use the cleaned customer table alone because it already contains risk scores.

## Suggested page layout

### Page 1 — Executive Overview
- KPI cards: Total Customers, Churned Customers, Churn Rate, Retention Rate, High Risk Customers.
- Donut chart: Churn Status.
- Bar chart: Churn Rate by Tenure Group.
- Bar chart: Churn Rate by Recency Group.
- Slicers: Tenure Group, Customer Value Band, Risk Band.

### Page 2 — Churn Drivers
- Churn rate by support ticket count.
- Average satisfaction by churn status.
- Churn rate by payment delays.
- Scatter plot: Recency Days vs Satisfaction Score, legend = Churn Status.

### Page 3 — Retention Action List
- Table: Customer ID, Churn Probability, Risk Band, Tenure, Recency, Support Tickets.
- Filter Risk Band to High.
- Sort by Churn Probability descending.

## Design
Use a consistent 16:9 canvas, clear titles, readable labels, and restrained colors.
Add a note to the report: "This portfolio dataset is synthetic and is intended for demonstration and learning."

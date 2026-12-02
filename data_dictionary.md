# Data Dictionary

| Column | Description |
|---|---|
| customer_id | Unique synthetic customer identifier |
| tenure_months | Months since customer relationship began |
| recency_days | Days since most recent customer activity |
| frequency_orders | Number of orders in the observation period |
| monetary_value | Total customer spend in the observation period |
| monthly_spend | Derived monthly spend estimate |
| support_tickets | Number of support tickets |
| satisfaction_score | Survey-style score from 1 to 10 |
| discount_user | 1 if customer uses discounts, otherwise 0 |
| payment_delays | Count of payment delays |
| churned | Target label: 1 churned, 0 retained |
| churn_status | Text version of churn label |
| recency_group | Recency band |
| tenure_group | Tenure band |
| customer_value_band | Quartile-based customer value band |
| churn_probability | Model-estimated probability in this demo |
| risk_band | Low, Medium, or High model risk band |

**Important:** The data is synthetic. It does not represent real customers or a real company's churn outcomes. The churn label is generated using simulated behavior patterns.

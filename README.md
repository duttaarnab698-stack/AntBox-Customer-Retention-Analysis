# AntBox Customer Retention Analysis

A data science and Streamlit project that studies customer behaviour, builds a leak-free churn prediction workflow, compares retention targeting strategies, and estimates customer-level profit opportunities.

## Project Overview

This project contains five analysis notebooks and a public-ready Streamlit dashboard.

The workflow covers:

1. Data inspection
2. Duplicate, missing-value and cancellation cleaning
3. Customer-level analysis
4. Chronological churn backtesting and model evaluation
5. Profit-based retention targeting
6. Interactive dashboard deployment

The final dashboard allows users to change retention assumptions and compare different ways of selecting customers.

## Business Problem

Customer retention campaigns have a cost. Businesses need to decide which customers should receive an offer, because targeting every customer may not produce a positive return.

This project uses:

- Customer recency
- Historical purchase behaviour
- A churn probability
- A 25% save rate
- A 30% gross margin
- A retention cost of £15
- A £15,000 example budget

The goal is to estimate expected profit and compare several simple targeting policies.

## Dataset

The source dataset is:

- `data/online_retail_II.xlsx`
- Online Retail II transaction records
- Monetary values are represented in GBP

Prepared datasets include:

- `data/cleaned_online_retail.csv`
- `data/customer_transactions_online_retail.csv`

The cleaned transaction dataset is used for historical analysis. Customer-level outputs are stored in `outputs/`.

## Data Cleaning

Notebook 02:

- Combines both Excel worksheets
- Removes exact duplicate rows
- Counts missing values
- Identifies cancelled invoices
- Identifies negative-quantity transactions
- Removes invalid positive-sales values
- Calculates revenue
- Creates transaction-level and valid-Customer-ID datasets

The cleaned dataset retains missing-Customer-ID transactions for transaction-level analysis. It creates a separate customer transaction dataset for customer-level work.

## Customer Analysis

Notebook 03 creates one customer-level summary row per Customer ID using:

- Total spending
- Distinct order count
- Total quantity
- First purchase date
- Last purchase date
- Average order value
- Recency
- Frequency
- Monetary

Wholesale customers and high-value segments are identified for investigation but are not automatically removed.

## Churn Prediction and Leak-Free Backtesting

Notebook 04 uses chronological backtesting rather than random train-test splitting.

The active-customer rule uses the 365 days before each cutoff. A customer is labelled as churned when no purchase occurs during the following 90 days.

Features are created only from information available on or before the cutoff:

- Recency
- Frequency
- Monetary
- Average order value
- Total quantity

Historical features are separated from the future outcome period. The notebook also includes cutoff-boundary and leakage validation checks.

## Targeting Strategies

Notebook 05 compares three targeting policies:

### Recency-Based

Ranks all test customers by highest Recency first.

### Churn-Only

Ranks all test customers by highest predicted churn probability first.

### Expected-Value-Based

Keeps only customers with positive expected net profit, then ranks them by highest NetProfit.

## Profit Analysis

The profit calculation uses the last 90 days of customer spending:

```text
ExpectedRevenue = Last90DaySpend × ChurnProbability × SaveRate
ExpectedProfit = ExpectedRevenue × GrossMargin
NetProfit = ExpectedProfit - RetentionCost
```

These values are estimates, not realised revenue or guaranteed profit.

## Streamlit Dashboard

The dashboard is in `app/app.py`.

It provides:

- Retention budget slider
- Retention cost slider
- Gross margin slider
- Save rate slider
- Three targeting policy comparisons
- Net profit and ROI KPIs
- Customer lookup
- Target or Skip recommendations
- Responsive policy tables and charts

The app uses pre-computed CSV outputs and does not retrain the churn model.

## Project Structure

```text
AntBox_Data_Science_Assignment/
├── app/
│   └── app.py
├── data/
│   ├── online_retail_II.xlsx
│   ├── cleaned_online_retail.csv
│   └── customer_transactions_online_retail.csv
├── notebooks/
│   ├── 01_data_inspection.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_customer_analysis.ipynb
│   ├── 04_leak_free_backtesting_and_churn_model.ipynb
│   └── 05_profit_analysis.ipynb
├── outputs/
│   ├── backtesting_results.csv
│   ├── customer_analysis.csv
│   ├── customer_predictions.csv
│   ├── model_comparison.csv
│   ├── profit_analysis.csv
│   ├── profit_strategy_comparison.csv
│   ├── retention_offers.csv
│   ├── reliability_chart.png
│   ├── profit_strategy_comparison.png
│   └── top_profit_customers.png
├── src/
├── requirements.txt
└── README.md
```

## Installation

Python 3.10 or newer is recommended.

```powershell
cd AntBox_Data_Science_Assignment
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

For a public deployment, Streamlit Cloud or another Python-hosting platform can install packages from `requirements.txt`.

## Run the Streamlit Application

From the project root:

```powershell
python -m streamlit run app/app.py
```

The dashboard is usually available at:

```text
http://localhost:8501
```

## Reproduce the Notebooks

Open the notebooks in VS Code or Jupyter and run them in number order:

```text
01_data_inspection.ipynb
02_data_cleaning.ipynb
03_customer_analysis.ipynb
04_leak_free_backtesting_and_churn_model.ipynb
05_profit_analysis.ipynb
```

## Output Results

The June test-window prediction table contains 4,326 unique customers.

Verified model metrics:

- RFM Baseline PR-AUC: 0.8391
- RFM Baseline ROC-AUC: 0.7932
- RFM Baseline Brier Score: 0.1877
- Logistic Regression PR-AUC: 0.8266
- Logistic Regression ROC-AUC: 0.7929
- Logistic Regression Brier Score: 0.1740

Verified profit targeting results under the updated Notebook 05 assumptions:

| Strategy | Customers selected | Retention cost | Net profit |
|---|---:|---:|---:|
| Recency-based | 1,000 | £15,000 | -£15,000 |
| Churn-only | 1,000 | £15,000 | -£15,000 |
| Expected-value-based | 762 | £11,430 | £15,035.66 |

Example model and targeting outputs can be viewed in:

- `outputs/model_comparison.csv`
- `outputs/profit_strategy_comparison.csv`
- `outputs/customer_predictions.csv`
- `outputs/profit_analysis.csv`
- `outputs/retention_offers.csv`

Actual values should be read from these files rather than manually copied into application code.

## Limitations

- RFM and churn probability are exploratory and historical, not guarantees of future behaviour.
- Cancellation matching in the raw workbook is approximate because the dataset does not provide an official original-invoice relationship.
- The £15 cost and £15,000 budget are example business assumptions.
- The profit results are estimates, not realised revenue or actual campaign returns.
- No deployment of a real retention campaign is included.

# Canadian Market Risk Analytics

A market risk analytics project that evaluates a simulated CAD 10 million Canadian investment portfolio using Value at Risk (VaR), backtesting, stress testing, and asset-level risk analysis.

The project combines Python, PostgreSQL, SQL, and Power BI to demonstrate an end-to-end risk analytics workflow, from market data processing and risk calculation to database storage and interactive visualization.

## Dashboard Preview

### Market Risk Overview

![Market Risk Overview](images/market_risk_overview.png)

### VaR Model Analysis

![VaR Model Analysis](images/var_model_analysis.png)

## Key Findings

- The portfolio has an annualized volatility of approximately **13.28%**.
- Average **99% Historical VaR** is approximately **CAD 245K**.
- Historical VaR produced **27 breaches**, compared with **19.1 expected breaches** at the 99% confidence level.
- Parametric VaR produced **40 breaches**, substantially more than Historical VaR.
- The difference between the two models was particularly pronounced during the **2020 market shock**, when Historical VaR increased significantly more than Parametric VaR.
- **XIU** is the largest contributor to portfolio risk, accounting for approximately **28% of total risk**.
- Despite representing 25% of the portfolio, **XBB contributes only approximately 4% of total risk**, demonstrating its diversification benefit.
- Under the hypothetical scenarios considered, a **Severe Equity Selloff** generates the largest portfolio loss at approximately **CAD 1.85M**.

## Risk Methodology

### Historical VaR

Historical VaR estimates potential portfolio losses using the empirical distribution of historical portfolio returns.

A rolling historical window is used to estimate the 99th percentile loss without imposing a normal distribution assumption on returns.

### Parametric VaR

Parametric VaR estimates portfolio risk using portfolio volatility and a normal distribution assumption.

The model provides a useful benchmark against Historical VaR and allows comparison of model performance during normal and stressed market conditions.

### VaR Backtesting

VaR estimates are compared with realized daily portfolio losses.

A breach occurs when:

> Actual Loss > Estimated VaR

At a 99% confidence level, approximately 1% of observations would theoretically be expected to exceed the VaR estimate.

The sample produced:

| Model | Average 99% VaR | Actual Breaches |
|---|---:|---:|
| Historical VaR | CAD 245K | 27 |
| Parametric VaR | CAD 175K | 40 |
| Expected | — | 19.1 |

Both models experienced more breaches than theoretically expected, while Historical VaR produced fewer breaches than Parametric VaR in this sample.

## Stress Testing

The portfolio was evaluated under several hypothetical stress scenarios:

- Severe Equity Selloff
- Canadian Recession
- Interest Rate Shock
- Oil Price Shock

The Severe Equity Selloff generated the largest estimated portfolio loss at approximately **CAD 1.85M**.

Stress testing complements VaR by examining portfolio behavior under extreme scenarios that may not be adequately represented by standard risk models.

## Risk Contribution

Asset-level risk contribution analysis was used to identify the positions responsible for the largest share of overall portfolio risk.

The analysis highlights differences between **portfolio allocation** and **risk contribution**, demonstrating how diversification can reduce the risk impact of individual positions.

## Technology Stack

- **Python** — data processing, portfolio return calculations, VaR, backtesting, and risk analytics
- **PostgreSQL** — storage of processed market and risk data
- **SQL** — querying and transforming risk analytics data
- **Power BI** — dashboard development and risk visualization
- **Git/GitHub** — version control and project documentation

## Project Structure

```text
Canadian-Market-Risk-Analytics/
│
├── dashboard/          # Power BI dashboard
├── data/               # Project datasets
├── images/             # Dashboard screenshots
├── notebooks/          # Exploratory analysis
├── sql/                # SQL queries
├── src/                # Python source code
├── .gitignore
├── README.md
└── requirements.txt
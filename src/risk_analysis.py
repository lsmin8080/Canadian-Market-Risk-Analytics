from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm


# ---------------------------------------------------------
# File paths
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

RETURNS_PATH = PROCESSED_DATA_DIR / "asset_returns_daily.csv"


# ---------------------------------------------------------
# Portfolio assumptions
# ---------------------------------------------------------

PORTFOLIO_VALUE = 10_000_000  # CAD 10 million

PORTFOLIO_WEIGHTS = {
    "XIU": 0.25,
    "RY": 0.15,
    "TD": 0.15,
    "SU": 0.10,
    "CNR": 0.10,
    "XBB": 0.25,
}


# ---------------------------------------------------------
# Load returns
# ---------------------------------------------------------

def load_returns():
    print("Loading processed daily returns...")

    returns = pd.read_csv(
        RETURNS_PATH,
        index_col="Date",
        parse_dates=True
    )

    asset_columns = list(PORTFOLIO_WEIGHTS.keys())

    returns = returns[asset_columns].copy()

    returns = returns.dropna()

    print(f"Rows loaded: {len(returns):,}")
    print(f"Start date: {returns.index.min().date()}")
    print(f"End date: {returns.index.max().date()}")

    return returns


# ---------------------------------------------------------
# Portfolio returns
# ---------------------------------------------------------

def calculate_portfolio_returns(returns):
    print("\nCalculating portfolio returns...")

    weights = pd.Series(PORTFOLIO_WEIGHTS)

    portfolio_returns = returns.dot(weights)

    portfolio_returns.name = "Portfolio_Return"

    return portfolio_returns


# ---------------------------------------------------------
# Portfolio P&L
# ---------------------------------------------------------

def calculate_portfolio_pnl(portfolio_returns):
    portfolio_pnl = portfolio_returns * PORTFOLIO_VALUE

    portfolio_pnl.name = "Portfolio_PnL"

    return portfolio_pnl


# ---------------------------------------------------------
# Historical VaR
# ---------------------------------------------------------

def historical_var(portfolio_returns, confidence_level):
    alpha = 1 - confidence_level

    quantile_return = portfolio_returns.quantile(alpha)

    var = -quantile_return * PORTFOLIO_VALUE

    return var


# ---------------------------------------------------------
# Historical Expected Shortfall
# ---------------------------------------------------------

def historical_es(portfolio_returns, confidence_level):
    alpha = 1 - confidence_level

    quantile_return = portfolio_returns.quantile(alpha)

    tail_losses = portfolio_returns[
        portfolio_returns <= quantile_return
    ]

    es = -tail_losses.mean() * PORTFOLIO_VALUE

    return es


# ---------------------------------------------------------
# Parametric VaR
# ---------------------------------------------------------

def parametric_var(portfolio_returns, confidence_level):
    mean_return = portfolio_returns.mean()
    volatility = portfolio_returns.std()

    z_score = norm.ppf(1 - confidence_level)

    var_return = mean_return + z_score * volatility

    var = -var_return * PORTFOLIO_VALUE

    return var

# ---------------------------------------------------------
# Monte Carlo VaR and Expected Shortfall
# ---------------------------------------------------------

def monte_carlo_risk(
    returns,
    confidence_level,
    simulations=100_000,
    random_seed=42
):
    weights = np.array(
        [PORTFOLIO_WEIGHTS[col] for col in returns.columns]
    )

    mean_returns = returns.mean().values
    covariance_matrix = returns.cov().values

    rng = np.random.default_rng(random_seed)

    simulated_asset_returns = rng.multivariate_normal(
        mean=mean_returns,
        cov=covariance_matrix,
        size=simulations
    )

    simulated_portfolio_returns = (
        simulated_asset_returns @ weights
    )

    alpha = 1 - confidence_level

    quantile_return = np.quantile(
        simulated_portfolio_returns,
        alpha
    )

    monte_carlo_var = (
        -quantile_return * PORTFOLIO_VALUE
    )

    tail_returns = simulated_portfolio_returns[
        simulated_portfolio_returns <= quantile_return
    ]

    monte_carlo_es = (
        -tail_returns.mean() * PORTFOLIO_VALUE
    )

    return monte_carlo_var, monte_carlo_es
# ---------------------------------------------------------
# Risk summary
# ---------------------------------------------------------

def print_risk_summary(
    returns,
    portfolio_returns,
    portfolio_pnl
):
    print("\n" + "=" * 60)
    print("PORTFOLIO RISK SUMMARY")
    print("=" * 60)

    daily_mean = portfolio_returns.mean()
    daily_volatility = portfolio_returns.std()

    annualized_volatility = daily_volatility * np.sqrt(252)

    print(f"Portfolio value: CAD {PORTFOLIO_VALUE:,.0f}")

    print(
        f"Average daily return: "
        f"{daily_mean:.4%}"
    )

    print(
        f"Daily volatility: "
        f"{daily_volatility:.4%}"
    )

    print(
        f"Annualized volatility: "
        f"{annualized_volatility:.2%}"
    )

    print(
        f"Worst daily P&L: "
        f"CAD {portfolio_pnl.min():,.0f}"
    )

    print("\n" + "-" * 60)

    for confidence in [0.95, 0.99]:
        hist_var = historical_var(
            portfolio_returns,
            confidence
        )

        hist_es = historical_es(
            portfolio_returns,
            confidence
        )

        para_var = parametric_var(
            portfolio_returns,
            confidence
        )
        mc_var, mc_es = monte_carlo_risk(
            returns,
            confidence
        )
        print(
            f"\n{int(confidence * 100)}% Confidence"
        )

        print(
            f"Historical VaR: "
            f"CAD {hist_var:,.0f}"
        )

        print(
            f"Historical ES: "
            f"CAD {hist_es:,.0f}"
        )

        print(
            f"Parametric VaR: "
            f"CAD {para_var:,.0f}"
        )
        print(
            f"Monte Carlo VaR: "
            f"CAD {mc_var:,.0f}"
        )

        print(
            f"Monte Carlo ES: "
            f"CAD {mc_es:,.0f}"
        )

# ---------------------------------------------------------
# Save portfolio results
# ---------------------------------------------------------

def save_portfolio_results(
    portfolio_returns,
    portfolio_pnl
):
    output = pd.concat(
        [
            portfolio_returns,
            portfolio_pnl
        ],
        axis=1
    )

    output_path = (
        PROCESSED_DATA_DIR
        / "portfolio_daily_risk.csv"
    )

    output.to_csv(output_path)

    print(
        f"\nPortfolio daily risk data saved to:\n"
        f"{output_path}"
    )


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

if __name__ == "__main__":

    returns = load_returns()

    portfolio_returns = calculate_portfolio_returns(
        returns
    )

    portfolio_pnl = calculate_portfolio_pnl(
        portfolio_returns
    )

    print_risk_summary(
    returns,
    portfolio_returns,
    portfolio_pnl
)

    save_portfolio_results(
        portfolio_returns,
        portfolio_pnl
    )

    print(
        "\nRisk analysis completed successfully."
    )
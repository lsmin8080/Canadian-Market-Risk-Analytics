from pathlib import Path

import numpy as np
import pandas as pd


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

PROCESSED_DATA_DIR = (
    PROJECT_ROOT / "data" / "processed"
)

RETURNS_PATH = (
    PROCESSED_DATA_DIR / "asset_returns_daily.csv"
)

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

    print("Loading asset returns...")

    returns = pd.read_csv(
        RETURNS_PATH,
        index_col="Date",
        parse_dates=True
    )

    asset_columns = list(
        PORTFOLIO_WEIGHTS.keys()
    )

    returns = returns[
        asset_columns
    ].dropna()

    print(
        f"Observations loaded: "
        f"{len(returns):,}"
    )

    return returns


# ---------------------------------------------------------
# Calculate volatility risk contribution
# ---------------------------------------------------------

def calculate_risk_contribution(returns):

    print("\nCalculating risk contributions...")

    asset_names = list(
        PORTFOLIO_WEIGHTS.keys()
    )

    weights = np.array(
        [
            PORTFOLIO_WEIGHTS[asset]
            for asset in asset_names
        ]
    )

    covariance_matrix = (
        returns.cov().values
    )

    portfolio_variance = (
        weights.T
        @ covariance_matrix
        @ weights
    )

    portfolio_volatility = (
        np.sqrt(portfolio_variance)
    )

    marginal_contribution = (
        covariance_matrix
        @ weights
        / portfolio_volatility
    )

    component_contribution = (
        weights
        * marginal_contribution
    )

    percentage_contribution = (
        component_contribution
        / portfolio_volatility
    )

    results = pd.DataFrame(
        {
            "Weight": weights,
            "Marginal_Risk_Contribution":
                marginal_contribution,
            "Component_Risk_Contribution":
                component_contribution,
            "Percentage_Risk_Contribution":
                percentage_contribution,
        },
        index=asset_names
    )

    results[
        "Annualized_Component_Risk"
    ] = (
        results[
            "Component_Risk_Contribution"
        ]
        * np.sqrt(252)
    )

    results[
        "Annualized_Portfolio_Volatility"
    ] = (
        portfolio_volatility
        * np.sqrt(252)
    )

    return (
        results,
        portfolio_volatility
    )


# ---------------------------------------------------------
# Print summary
# ---------------------------------------------------------

def print_summary(
    results,
    portfolio_volatility
):

    print(
        "\n" + "=" * 70
    )

    print(
        "PORTFOLIO RISK CONTRIBUTION"
    )

    print(
        "=" * 70
    )

    print(
        f"Daily portfolio volatility: "
        f"{portfolio_volatility:.4%}"
    )

    print(
        f"Annualized portfolio volatility: "
        f"{portfolio_volatility * np.sqrt(252):.2%}"
    )

    display = results[
        [
            "Weight",
            "Percentage_Risk_Contribution",
            "Annualized_Component_Risk",
        ]
    ].copy()

    display[
        "Weight"
    ] = (
        display["Weight"]
        * 100
    )

    display[
        "Percentage_Risk_Contribution"
    ] = (
        display[
            "Percentage_Risk_Contribution"
        ]
        * 100
    )

    display = display.sort_values(
        "Percentage_Risk_Contribution",
        ascending=False
    )

    print(
        "\nAsset risk contribution:"
    )

    print(
        display.rename(
            columns={
                "Weight":
                    "Weight_%",
                "Percentage_Risk_Contribution":
                    "Risk_Contribution_%",
            }
        ).round(3)
    )

    print(
        "\nTotal risk contribution: "
        f"{results['Percentage_Risk_Contribution'].sum():.2%}"
    )


# ---------------------------------------------------------
# Save results
# ---------------------------------------------------------

def save_results(results):

    output_path = (
        PROCESSED_DATA_DIR
        / "risk_contribution.csv"
    )

    results.to_csv(
        output_path
    )

    print(
        f"\nRisk contribution results saved to:\n"
        f"{output_path}"
    )


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

if __name__ == "__main__":

    returns = load_returns()

    results, portfolio_volatility = (
        calculate_risk_contribution(
            returns
        )
    )

    print_summary(
        results,
        portfolio_volatility
    )

    save_results(
        results
    )

    print(
        "\nRisk contribution analysis "
        "completed successfully."
    )
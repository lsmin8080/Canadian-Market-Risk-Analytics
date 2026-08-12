from pathlib import Path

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

PORTFOLIO_VALUE = 10_000_000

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
# Historical stress test
# ---------------------------------------------------------

def historical_stress_test(returns):

    print("\nRunning historical stress tests...")

    weights = pd.Series(
        PORTFOLIO_WEIGHTS
    )

    portfolio_returns = (
        returns.dot(weights)
    )

    historical_results = []

    # COVID stress period
    covid_period = portfolio_returns.loc[
        "2020-02-20":"2020-04-30"
    ]

    if not covid_period.empty:

        worst_day = covid_period.idxmin()
        worst_return = covid_period.min()
        worst_loss = (
            -worst_return
            * PORTFOLIO_VALUE
        )

        historical_results.append(
            {
                "Scenario":
                    "COVID Market Shock",
                "Date":
                    worst_day,
                "Portfolio_Return":
                    worst_return,
                "Portfolio_Loss_CAD":
                    worst_loss,
            }
        )

    # 2022 tightening / market stress
    rate_period = portfolio_returns.loc[
        "2022-01-01":"2022-12-31"
    ]

    if not rate_period.empty:

        worst_day = rate_period.idxmin()
        worst_return = rate_period.min()
        worst_loss = (
            -worst_return
            * PORTFOLIO_VALUE
        )

        historical_results.append(
            {
                "Scenario":
                    "2022 Rate-Hike Stress",
                "Date":
                    worst_day,
                "Portfolio_Return":
                    worst_return,
                "Portfolio_Loss_CAD":
                    worst_loss,
            }
        )

    results = pd.DataFrame(
        historical_results
    )

    return results


# ---------------------------------------------------------
# Hypothetical stress scenarios
# ---------------------------------------------------------

def hypothetical_stress_test():

    print(
        "\nRunning hypothetical "
        "stress scenarios..."
    )

    scenarios = {
        "Canadian Recession": {
            "XIU": -0.15,
            "RY": -0.20,
            "TD": -0.20,
            "SU": -0.12,
            "CNR": -0.12,
            "XBB": 0.04,
        },

        "Oil Price Shock": {
            "XIU": -0.08,
            "RY": -0.06,
            "TD": -0.06,
            "SU": -0.30,
            "CNR": -0.08,
            "XBB": 0.02,
        },

        "Interest Rate Shock": {
            "XIU": -0.08,
            "RY": -0.10,
            "TD": -0.10,
            "SU": -0.05,
            "CNR": -0.06,
            "XBB": -0.08,
        },

        "Severe Equity Selloff": {
            "XIU": -0.25,
            "RY": -0.28,
            "TD": -0.28,
            "SU": -0.25,
            "CNR": -0.22,
            "XBB": 0.03,
        },
    }

    results = []

    for scenario_name, shocks in scenarios.items():

        portfolio_return = 0

        for asset, weight in PORTFOLIO_WEIGHTS.items():

            asset_shock = shocks[asset]

            portfolio_return += (
                weight
                * asset_shock
            )

        portfolio_loss = (
            -portfolio_return
            * PORTFOLIO_VALUE
        )

        row = {
            "Scenario":
                scenario_name,
            "Portfolio_Return":
                portfolio_return,
            "Portfolio_Loss_CAD":
                portfolio_loss,
        }

        for asset, shock in shocks.items():

            row[
                f"{asset}_Shock"
            ] = shock

        results.append(row)

    return pd.DataFrame(
        results
    )


# ---------------------------------------------------------
# Print results
# ---------------------------------------------------------

def print_results(
    historical_results,
    hypothetical_results
):

    print(
        "\n" + "=" * 75
    )

    print(
        "STRESS TESTING SUMMARY"
    )

    print(
        "=" * 75
    )

    print(
        "\nHISTORICAL STRESS TESTS"
    )

    print(
        "-" * 75
    )

    if historical_results.empty:

        print(
            "No historical stress "
            "observations found."
        )

    else:

        for _, row in historical_results.iterrows():

            print(
                f"\nScenario: "
                f"{row['Scenario']}"
            )

            print(
                f"Date: "
                f"{row['Date'].date()}"
            )

            print(
                f"Portfolio return: "
                f"{row['Portfolio_Return']:.2%}"
            )

            print(
                f"Portfolio loss: "
                f"CAD "
                f"{row['Portfolio_Loss_CAD']:,.0f}"
            )

    print(
        "\nHYPOTHETICAL STRESS TESTS"
    )

    print(
        "-" * 75
    )

    for _, row in hypothetical_results.iterrows():

        print(
            f"\nScenario: "
            f"{row['Scenario']}"
        )

        print(
            f"Portfolio return: "
            f"{row['Portfolio_Return']:.2%}"
        )

        print(
            f"Portfolio loss: "
            f"CAD "
            f"{row['Portfolio_Loss_CAD']:,.0f}"
        )


# ---------------------------------------------------------
# Save results
# ---------------------------------------------------------

def save_results(
    historical_results,
    hypothetical_results
):

    historical_path = (
        PROCESSED_DATA_DIR
        / "historical_stress_results.csv"
    )

    hypothetical_path = (
        PROCESSED_DATA_DIR
        / "hypothetical_stress_results.csv"
    )

    historical_results.to_csv(
        historical_path,
        index=False
    )

    hypothetical_results.to_csv(
        hypothetical_path,
        index=False
    )

    print(
        "\nStress test results saved:"
    )

    print(
        historical_path
    )

    print(
        hypothetical_path
    )


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

if __name__ == "__main__":

    returns = load_returns()

    historical_results = (
        historical_stress_test(
            returns
        )
    )

    hypothetical_results = (
        hypothetical_stress_test()
    )

    print_results(
        historical_results,
        hypothetical_results
    )

    save_results(
        historical_results,
        hypothetical_results
    )

    print(
        "\nStress testing "
        "completed successfully."
    )
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, chi2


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

WINDOW_SIZE = 250

PORTFOLIO_WEIGHTS = {
    "XIU": 0.25,
    "RY": 0.15,
    "TD": 0.15,
    "SU": 0.10,
    "CNR": 0.10,
    "XBB": 0.25,
}


# ---------------------------------------------------------
# Load portfolio returns
# ---------------------------------------------------------

def load_portfolio_returns():

    print("Loading portfolio returns...")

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

    weights = pd.Series(
        PORTFOLIO_WEIGHTS
    )

    portfolio_returns = (
        returns.dot(weights)
    )

    portfolio_returns.name = (
        "Portfolio_Return"
    )

    print(
        f"Observations loaded: "
        f"{len(portfolio_returns):,}"
    )

    return portfolio_returns


# ---------------------------------------------------------
# Rolling historical VaR
# ---------------------------------------------------------

def rolling_historical_var(
    portfolio_returns,
    confidence_level
):

    alpha = 1 - confidence_level

    rolling_var = (
        portfolio_returns
        .rolling(WINDOW_SIZE)
        .quantile(alpha)
    )

    rolling_var = (
        -rolling_var * PORTFOLIO_VALUE
    )

    return rolling_var


# ---------------------------------------------------------
# Rolling parametric VaR
# ---------------------------------------------------------

def rolling_parametric_var(
    portfolio_returns,
    confidence_level
):

    rolling_mean = (
        portfolio_returns
        .rolling(WINDOW_SIZE)
        .mean()
    )

    rolling_std = (
        portfolio_returns
        .rolling(WINDOW_SIZE)
        .std()
    )

    z_score = norm.ppf(
        1 - confidence_level
    )

    var_return = (
        rolling_mean
        + z_score * rolling_std
    )

    rolling_var = (
        -var_return
        * PORTFOLIO_VALUE
    )

    return rolling_var


# ---------------------------------------------------------
# Build backtesting dataset
# ---------------------------------------------------------

def build_backtest(
    portfolio_returns
):

    print(
        "\nBuilding 250-day rolling "
        "VaR backtest..."
    )

    results = pd.DataFrame(
        index=portfolio_returns.index
    )

    results["Portfolio_Return"] = (
        portfolio_returns
    )

    results["Actual_Loss"] = (
        -portfolio_returns
        * PORTFOLIO_VALUE
    )

    for confidence in [0.95, 0.99]:

        label = int(
            confidence * 100
        )

        historical = (
            rolling_historical_var(
                portfolio_returns,
                confidence
            )
        )

        parametric = (
            rolling_parametric_var(
                portfolio_returns,
                confidence
            )
        )

        # Shift VaR one day forward:
        # today's forecast must only use
        # information available yesterday.
        results[
            f"Historical_VaR_{label}"
        ] = historical.shift(1)

        results[
            f"Parametric_VaR_{label}"
        ] = parametric.shift(1)

        results[
            f"Historical_Breach_{label}"
        ] = (
            results["Actual_Loss"]
            >
            results[
                f"Historical_VaR_{label}"
            ]
        )

        results[
            f"Parametric_Breach_{label}"
        ] = (
            results["Actual_Loss"]
            >
            results[
                f"Parametric_VaR_{label}"
            ]
        )

    results = results.dropna()

    return results

# ---------------------------------------------------------
# Kupiec Proportion of Failures Test
# ---------------------------------------------------------

def kupiec_pof_test(
    breaches,
    observations,
    confidence_level
):
    expected_breach_prob = 1 - confidence_level

    if breaches == 0 or breaches == observations:
        return np.nan, np.nan

    observed_breach_prob = (
        breaches / observations
    )

    likelihood_null = (
        (1 - expected_breach_prob)
        ** (observations - breaches)
        *
        expected_breach_prob
        ** breaches
    )

    likelihood_alt = (
        (1 - observed_breach_prob)
        ** (observations - breaches)
        *
        observed_breach_prob
        ** breaches
    )

    lr_stat = -2 * np.log(
        likelihood_null
        / likelihood_alt
    )

    p_value = 1 - chi2.cdf(
        lr_stat,
        df=1
    )

    return lr_stat, p_value
# ---------------------------------------------------------
# Backtest summary
# ---------------------------------------------------------

def print_backtest_summary(
    results
):

    print(
        "\n" + "=" * 65
    )

    print(
        "VAR BACKTESTING SUMMARY"
    )

    print(
        "=" * 65
    )

    print(
        f"Backtesting observations: "
        f"{len(results):,}"
    )

    for confidence in [0.95, 0.99]:

        label = int(
            confidence * 100
        )

        expected_rate = (
            1 - confidence
        )

        print(
            f"\n{label}% VaR"
        )

        print("-" * 40)

        for model in [
            "Historical",
            "Parametric"
        ]:

            breach_column = (
                f"{model}_Breach_{label}"
            )

            breaches = (
                results[
                    breach_column
                ].sum()
            )
            lr_stat, p_value = kupiec_pof_test(
                breaches=breaches,
                observations=len(results),
                confidence_level=confidence
            )

            breach_rate = (
                breaches
                / len(results)
            )

            expected_breaches = (
                expected_rate
                * len(results)
            )

            print(
                f"{model}:"
            )

            print(
                f"  Actual breaches: "
                f"{breaches}"
            )

            print(
                f"  Expected breaches: "
                f"{expected_breaches:.1f}"
            )

            print(
                f"  Actual breach rate: "
                f"{breach_rate:.2%}"
            )

            print(
                f"  Expected breach rate: "
                f"{expected_rate:.2%}"
            )
            print(
                f"  Kupiec LR statistic: "
                f"{lr_stat:.3f}"
            )

            print(
                f"  Kupiec p-value: "
                f"{p_value:.4f}"
            )

            if p_value >= 0.05:
                result = "PASS"
            else:
                result = "FAIL"

            print(
                f"  Kupiec test result: "
                f"{result}"
            )


# ---------------------------------------------------------
# Save results
# ---------------------------------------------------------

def save_backtest(
    results
):

    output_path = (
        PROCESSED_DATA_DIR
        / "var_backtesting_results.csv"
    )

    results.to_csv(
        output_path
    )

    print(
        f"\nBacktesting results saved to:\n"
        f"{output_path}"
    )


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

if __name__ == "__main__":

    portfolio_returns = (
        load_portfolio_returns()
    )

    backtest_results = (
        build_backtest(
            portfolio_returns
        )
    )

    print_backtest_summary(
        backtest_results
    )

    save_backtest(
        backtest_results
    )

    print(
        "\nVaR backtesting "
        "completed successfully."
    )
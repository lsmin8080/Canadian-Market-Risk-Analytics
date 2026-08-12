from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


# ---------------------------------------------------------
# Paths
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
IMAGES_DIR = PROJECT_ROOT / "images"

IMAGES_DIR.mkdir(parents=True, exist_ok=True)

PRICES_PATH = PROCESSED_DATA_DIR / "asset_prices_clean.csv"
RETURNS_PATH = PROCESSED_DATA_DIR / "asset_returns_daily.csv"
BACKTEST_PATH = PROCESSED_DATA_DIR / "var_backtesting_results.csv"
RISK_CONTRIBUTION_PATH = PROCESSED_DATA_DIR / "risk_contribution.csv"
STRESS_PATH = PROCESSED_DATA_DIR / "hypothetical_stress_results.csv"


# ---------------------------------------------------------
# Load data
# ---------------------------------------------------------

def load_data():

    prices = pd.read_csv(
        PRICES_PATH,
        index_col="Date",
        parse_dates=True
    )

    returns = pd.read_csv(
        RETURNS_PATH,
        index_col="Date",
        parse_dates=True
    )

    backtest = pd.read_csv(
        BACKTEST_PATH,
        index_col="Date",
        parse_dates=True
    )

    risk_contribution = pd.read_csv(
        RISK_CONTRIBUTION_PATH,
        index_col=0
    )

    stress = pd.read_csv(
        STRESS_PATH
    )

    return (
        prices,
        returns,
        backtest,
        risk_contribution,
        stress
    )


# ---------------------------------------------------------
# Portfolio cumulative performance
# ---------------------------------------------------------

def plot_portfolio_performance(backtest):

    portfolio_returns = backtest["Portfolio_Return"]

    cumulative = (
        (1 + portfolio_returns).cumprod()
    )

    plt.figure(figsize=(11, 6))

    plt.plot(
        cumulative.index,
        cumulative.values
    )

    plt.title(
        "Canadian Multi-Asset Portfolio "
        "Cumulative Performance"
    )

    plt.xlabel("Date")
    plt.ylabel("Growth of CAD 1")

    plt.grid(alpha=0.3)

    output_path = (
        IMAGES_DIR
        / "portfolio_cumulative_performance.png"
    )

    plt.tight_layout()
    plt.savefig(
        output_path,
        dpi=300
    )

    plt.close()


# ---------------------------------------------------------
# VaR backtesting chart
# ---------------------------------------------------------

def plot_var_backtesting(backtest):

    plt.figure(figsize=(12, 6))

    plt.plot(
        backtest.index,
        backtest["Actual_Loss"],
        label="Actual Loss"
    )

    plt.plot(
        backtest.index,
        backtest["Historical_VaR_99"],
        label="99% Historical VaR"
    )

    breach_mask = (
        backtest["Historical_Breach_99"]
        == True
    )

    breach_points = backtest[
        breach_mask
    ]

    plt.scatter(
        breach_points.index,
        breach_points["Actual_Loss"],
        label="VaR Breach",
        s=20
    )

    plt.title(
        "99% Historical VaR Backtesting"
    )

    plt.xlabel("Date")
    plt.ylabel("CAD Loss")

    plt.legend()
    plt.grid(alpha=0.3)

    output_path = (
        IMAGES_DIR
        / "historical_var_backtesting.png"
    )

    plt.tight_layout()
    plt.savefig(
        output_path,
        dpi=300
    )

    plt.close()


# ---------------------------------------------------------
# Risk contribution chart
# ---------------------------------------------------------

def plot_risk_contribution(
    risk_contribution
):

    data = (
        risk_contribution[
            "Percentage_Risk_Contribution"
        ]
        .sort_values(
            ascending=False
        )
        * 100
    )

    plt.figure(figsize=(9, 6))

    data.plot(
        kind="bar"
    )

    plt.title(
        "Portfolio Risk Contribution by Asset"
    )

    plt.xlabel("Asset")
    plt.ylabel("Risk Contribution (%)")

    plt.xticks(rotation=0)
    plt.grid(
        axis="y",
        alpha=0.3
    )

    output_path = (
        IMAGES_DIR
        / "risk_contribution.png"
    )

    plt.tight_layout()
    plt.savefig(
        output_path,
        dpi=300
    )

    plt.close()


# ---------------------------------------------------------
# Stress loss chart
# ---------------------------------------------------------

def plot_stress_losses(stress):

    data = (
        stress[
            [
                "Scenario",
                "Portfolio_Loss_CAD"
            ]
        ]
        .sort_values(
            "Portfolio_Loss_CAD",
            ascending=False
        )
    )

    plt.figure(figsize=(10, 6))

    plt.bar(
        data["Scenario"],
        data["Portfolio_Loss_CAD"]
    )

    plt.title(
        "Hypothetical Stress Test Losses"
    )

    plt.xlabel("Scenario")
    plt.ylabel("Portfolio Loss (CAD)")

    plt.xticks(
        rotation=20,
        ha="right"
    )

    plt.grid(
        axis="y",
        alpha=0.3
    )

    output_path = (
        IMAGES_DIR
        / "stress_test_losses.png"
    )

    plt.tight_layout()
    plt.savefig(
        output_path,
        dpi=300
    )

    plt.close()


# ---------------------------------------------------------
# Correlation matrix
# ---------------------------------------------------------

def plot_correlation_matrix(returns):

    asset_columns = [
        "XIU",
        "RY",
        "TD",
        "SU",
        "CNR",
        "XBB"
    ]

    corr = (
        returns[
            asset_columns
        ]
        .corr()
    )

    plt.figure(figsize=(8, 7))

    image = plt.imshow(
        corr,
        aspect="auto"
    )

    plt.colorbar(image)

    plt.xticks(
        range(len(corr.columns)),
        corr.columns,
        rotation=45
    )

    plt.yticks(
        range(len(corr.index)),
        corr.index
    )

    for i in range(len(corr.index)):
        for j in range(len(corr.columns)):
            plt.text(
                j,
                i,
                f"{corr.iloc[i, j]:.2f}",
                ha="center",
                va="center"
            )

    plt.title(
        "Asset Return Correlation Matrix"
    )

    output_path = (
        IMAGES_DIR
        / "correlation_matrix.png"
    )

    plt.tight_layout()
    plt.savefig(
        output_path,
        dpi=300
    )

    plt.close()


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

if __name__ == "__main__":

    (
        prices,
        returns,
        backtest,
        risk_contribution,
        stress
    ) = load_data()

    plot_portfolio_performance(
        backtest
    )

    plot_var_backtesting(
        backtest
    )

    plot_risk_contribution(
        risk_contribution
    )

    plot_stress_losses(
        stress
    )

    plot_correlation_matrix(
        returns
    )

    print(
        "Visualization files "
        "created successfully."
    )
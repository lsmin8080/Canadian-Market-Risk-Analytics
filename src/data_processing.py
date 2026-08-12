from pathlib import Path

import pandas as pd


# ---------------------------------------------------------
# File paths
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

MARKET_DATA_PATH = RAW_DATA_DIR / "canadian_market_data.csv"
BOC_DATA_PATH = RAW_DATA_DIR / "bank_of_canada_data.csv"


# ---------------------------------------------------------
# Portfolio tickers
# ---------------------------------------------------------

TICKER_NAMES = {
    "XIU.TO": "XIU",
    "RY.TO": "RY",
    "TD.TO": "TD",
    "SU.TO": "SU",
    "CNR.TO": "CNR",
    "XBB.TO": "XBB",
}


# ---------------------------------------------------------
# Load market data
# ---------------------------------------------------------

def load_market_data():
    print("Loading raw market data...")

    data = pd.read_csv(
        MARKET_DATA_PATH,
        header=[0, 1],
        index_col=0,
        parse_dates=True
    )

    data.index.name = "Date"

    print(f"Raw market rows: {len(data):,}")

    return data


# ---------------------------------------------------------
# Extract adjusted close prices
# ---------------------------------------------------------

def extract_adjusted_close(data):
    print("\nExtracting adjusted close prices...")

    if "Adj Close" in data.columns.get_level_values(0):
        prices = data["Adj Close"].copy()

    elif "Close" in data.columns.get_level_values(0):
        print(
            "Adjusted Close not found. "
            "Using Close prices instead."
        )
        prices = data["Close"].copy()

    else:
        raise ValueError(
            "Neither Adj Close nor Close prices were found."
        )

    prices = prices.rename(columns=TICKER_NAMES)

    prices = prices.sort_index()

    print("\nPrice columns:")
    print(list(prices.columns))

    print("\nMissing price values:")
    print(prices.isna().sum())

    return prices


# ---------------------------------------------------------
# Calculate daily returns
# ---------------------------------------------------------

def calculate_returns(prices):
    print("\nCalculating daily returns...")

    returns = prices.pct_change(
        fill_method=None
    )

    returns = returns.dropna(
        how="all"
    )

    print(f"Return rows: {len(returns):,}")

    return returns


# ---------------------------------------------------------
# Load Bank of Canada FX data
# ---------------------------------------------------------

def load_boc_data():
    print("\nLoading Bank of Canada data...")

    boc = pd.read_csv(
        BOC_DATA_PATH,
        index_col="Date",
        parse_dates=True
    )

    boc = boc.sort_index()

    print(f"BoC rows: {len(boc):,}")

    print("\nBoC missing values:")
    print(boc.isna().sum())

    return boc


# ---------------------------------------------------------
# Calculate FX returns
# ---------------------------------------------------------

def calculate_fx_returns(boc):
    print("\nCalculating USD/CAD returns...")

    fx = boc[["USD_CAD"]].copy()

    fx["USD_CAD_RETURN"] = fx["USD_CAD"].pct_change(
        fill_method=None
    )

    return fx


# ---------------------------------------------------------
# Merge market and FX data
# ---------------------------------------------------------

def merge_datasets(prices, returns, fx):
    print("\nMerging datasets...")

    prices_output = prices.copy()

    prices_output = prices_output.join(
        fx[["USD_CAD"]],
        how="left"
    )

    returns_output = returns.copy()

    returns_output = returns_output.join(
        fx[["USD_CAD_RETURN"]],
        how="left"
    )

    # Align Bank of Canada business-day data
    # with TSX trading dates.
    prices_output["USD_CAD"] = (
        prices_output["USD_CAD"].ffill()
    )

    returns_output["USD_CAD_RETURN"] = (
        returns_output["USD_CAD_RETURN"].fillna(0)
    )

    print("\nMerged price dataset missing values:")
    print(prices_output.isna().sum())

    print("\nMerged return dataset missing values:")
    print(returns_output.isna().sum())

    return prices_output, returns_output


# ---------------------------------------------------------
# Save processed data
# ---------------------------------------------------------

def save_processed_data(prices, returns):
    prices_path = (
        PROCESSED_DATA_DIR
        / "asset_prices_clean.csv"
    )

    returns_path = (
        PROCESSED_DATA_DIR
        / "asset_returns_daily.csv"
    )

    prices.to_csv(prices_path)
    returns.to_csv(returns_path)

    print("\nProcessed files saved:")
    print(prices_path)
    print(returns_path)


# ---------------------------------------------------------
# Data quality summary
# ---------------------------------------------------------

def print_data_summary(prices, returns):
    print("\n" + "=" * 60)
    print("DATA QUALITY SUMMARY")
    print("=" * 60)

    print(
        f"Price observations: "
        f"{len(prices):,}"
    )

    print(
        f"Return observations: "
        f"{len(returns):,}"
    )

    print(
        f"Start date: "
        f"{prices.index.min().date()}"
    )

    print(
        f"End date: "
        f"{prices.index.max().date()}"
    )

    print(
        f"Number of assets/risk factors: "
        f"{len(prices.columns)}"
    )

    print("\nReturn descriptive statistics:")
    print(
        returns.describe().T[
            ["mean", "std", "min", "max"]
        ]
    )


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

if __name__ == "__main__":

    market_data = load_market_data()

    prices = extract_adjusted_close(
        market_data
    )

    returns = calculate_returns(
        prices
    )

    boc_data = load_boc_data()

    fx = calculate_fx_returns(
        boc_data
    )

    clean_prices, clean_returns = merge_datasets(
        prices,
        returns,
        fx
    )

    save_processed_data(
        clean_prices,
        clean_returns
    )

    print_data_summary(
        clean_prices,
        clean_returns
    )

    print(
        "\nData processing completed successfully."
    )
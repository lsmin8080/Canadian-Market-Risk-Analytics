from pathlib import Path

import pandas as pd
import requests
import yfinance as yf


# ---------------------------------------------------------
# Project configuration
# ---------------------------------------------------------

START_DATE = "2018-01-01"
END_DATE = None  # None = download through the latest available date

TICKERS = {
    "XIU.TO": "Canadian Equity Market",
    "RY.TO": "Royal Bank of Canada",
    "TD.TO": "Toronto-Dominion Bank",
    "SU.TO": "Suncor Energy",
    "CNR.TO": "Canadian National Railway",
    "XBB.TO": "Canadian Bonds",
}


# ---------------------------------------------------------
# File paths
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------
# Download market data
# ---------------------------------------------------------

def download_market_data():
    print("Downloading Canadian market data...")

    data = yf.download(
        tickers=list(TICKERS.keys()),
        start=START_DATE,
        end=END_DATE,
        auto_adjust=False,
        progress=False,
    )

    if data.empty:
        raise ValueError("No market data was downloaded.")

    print("Download complete.")
    print(f"Rows downloaded: {len(data):,}")
    print(f"Start date: {data.index.min().date()}")
    print(f"End date: {data.index.max().date()}")

    return data


# ---------------------------------------------------------
# Save raw market data
# ---------------------------------------------------------

def save_market_data(data):
    output_path = RAW_DATA_DIR / "canadian_market_data.csv"

    data.to_csv(output_path)

    print(f"\nRaw market data saved to:")
    print(output_path)

# ---------------------------------------------------------
# Download Bank of Canada data
# ---------------------------------------------------------

BOC_SERIES = {
    "FXUSDCAD": "USD_CAD",
}

def download_boc_data():
    print("\nDownloading Bank of Canada data...")

    all_series = []

    for series_id, column_name in BOC_SERIES.items():

        url = (
            f"https://www.bankofcanada.ca/valet/"
            f"observations/{series_id}/json"
        )

        params = {
            "start_date": START_DATE
        }

        print(f"Downloading {column_name}...")

        response = requests.get(
            url,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        json_data = response.json()

        records = []

        for obs in json_data["observations"]:

            value = obs.get(series_id, {}).get("v")

            records.append(
                {
                    "Date": obs["d"],
                    column_name: (
                        float(value)
                        if value not in (None, "")
                        else None
                    ),
                }
            )

        series_df = pd.DataFrame(records)

        series_df["Date"] = pd.to_datetime(
            series_df["Date"]
        )

        series_df = series_df.set_index("Date")

        all_series.append(series_df)

    data = pd.concat(
        all_series,
        axis=1
    ).sort_index()

    print("\nBank of Canada download complete.")
    print(f"Rows downloaded: {len(data):,}")
    print(f"Start date: {data.index.min().date()}")
    print(f"End date: {data.index.max().date()}")

    print("\nMissing values:")
    print(data.isna().sum())

    return data

# ---------------------------------------------------------
# Save Bank of Canada data
# ---------------------------------------------------------

def save_boc_data(data):
    output_path = RAW_DATA_DIR / "bank_of_canada_data.csv"

    data.to_csv(output_path)

    print("\nBank of Canada data saved to:")
    print(output_path)
# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

if __name__ == "__main__":

    # Market data
    market_data = download_market_data()
    save_market_data(market_data)

    # Bank of Canada data
    boc_data = download_boc_data()
    save_boc_data(boc_data)

    print("\nAll data collection completed successfully.")
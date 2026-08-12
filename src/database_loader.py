from pathlib import Path
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# ---------------------------------------------------------
# Paths
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

PROCESSED_DATA_DIR = (
    PROJECT_ROOT / "data" / "processed"
)

load_dotenv(PROJECT_ROOT / ".env")


# ---------------------------------------------------------
# Database connection
# ---------------------------------------------------------

def create_database_engine():

    required_variables = [
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
    ]

    missing_variables = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing_variables:
        raise ValueError(
            "Missing database environment variables: "
            + ", ".join(missing_variables)
        )

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        database=os.getenv("DB_NAME"),
    )

    engine = create_engine(
        connection_url,
        pool_pre_ping=True
    )

    return engine


# ---------------------------------------------------------
# Test database connection
# ---------------------------------------------------------

def test_connection(engine):

    print("Testing PostgreSQL connection...")

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT current_database();")
        )

        database_name = result.scalar()

    print(
        f"Connected successfully to: "
        f"{database_name}"
    )


# ---------------------------------------------------------
# Table configuration
# ---------------------------------------------------------

TABLE_FILES = {
    "asset_prices":
        "asset_prices_clean.csv",

    "asset_returns":
        "asset_returns_daily.csv",

    "portfolio_daily_risk":
        "portfolio_daily_risk.csv",

    "var_backtesting":
        "var_backtesting_results.csv",

    "risk_contribution":
        "risk_contribution.csv",

    "historical_stress":
        "historical_stress_results.csv",

    "hypothetical_stress":
        "hypothetical_stress_results.csv",
}


# ---------------------------------------------------------
# Load CSV
# ---------------------------------------------------------

def load_csv(file_name):

    file_path = (
        PROCESSED_DATA_DIR / file_name
    )

    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    data = pd.read_csv(file_path)

    return data


# ---------------------------------------------------------
# Clean column names for SQL
# ---------------------------------------------------------

def clean_column_names(data):

    data = data.copy()

    data.columns = [
        column.strip()
        .lower()
        .replace(" ", "_")
        .replace("%", "pct")
        .replace("/", "_")
        for column in data.columns
    ]

    if "unnamed:_0" in data.columns:
        data = data.rename(
            columns={"unnamed:_0": "asset"}
        )

    return data


# ---------------------------------------------------------
# Upload tables
# ---------------------------------------------------------

def upload_tables(engine):

    print("\nUploading analytical tables...")

    upload_summary = []

    for table_name, file_name in TABLE_FILES.items():

        print(
            f"\nLoading {file_name}..."
        )

        data = load_csv(
            file_name
        )

        data = clean_column_names(
            data
        )

        data.to_sql(
            name=table_name,
            con=engine,
            if_exists="replace",
            index=False,
            method="multi",
            chunksize=1000
        )

        upload_summary.append(
            {
                "table": table_name,
                "rows": len(data),
                "columns": len(data.columns),
            }
        )

        print(
            f"Uploaded {table_name}: "
            f"{len(data):,} rows"
        )

    return pd.DataFrame(
        upload_summary
    )


# ---------------------------------------------------------
# Validate database tables
# ---------------------------------------------------------

def validate_tables(engine):

    print(
        "\n" + "=" * 65
    )

    print(
        "DATABASE VALIDATION"
    )

    print(
        "=" * 65
    )

    for table_name in TABLE_FILES.keys():

        query = text(
            f"""
            SELECT COUNT(*)
            FROM {table_name};
            """
        )

        with engine.connect() as connection:

            row_count = connection.execute(
                query
            ).scalar()

        print(
            f"{table_name:<25} "
            f"{row_count:>8,} rows"
        )


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

if __name__ == "__main__":

    engine = create_database_engine()

    test_connection(
        engine
    )

    summary = upload_tables(
        engine
    )

    validate_tables(
        engine
    )

    print(
        "\nUpload summary:"
    )

    print(
        summary.to_string(
            index=False
        )
    )

    print(
        "\nPostgreSQL database load "
        "completed successfully."
    )
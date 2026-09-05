import pandas as pd
from pathlib import Path


# =====================================================
# CONFIG
# =====================================================

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# =====================================================
# LOAD RAW FILES
# =====================================================

def load_raw_files():

    files = list(RAW_DIR.glob("*_transactions.csv"))

    dataframes = []

    for file in files:

        df = pd.read_csv(file)

        wallet_label = file.stem.replace("_transactions", "")

        df["wallet_label"] = wallet_label

        dataframes.append(df)

        print(
            f"Loaded {file.name}: {len(df)} rows"
        )

    if not dataframes:
        raise FileNotFoundError(
            "No transaction CSV files found in data/raw"
        )

    combined_df = pd.concat(
        dataframes,
        ignore_index=True
    )

    return combined_df


# =====================================================
# CLEAN DATA
# =====================================================

def clean_transactions(df):

    print(
        f"\nRows before cleaning: {len(df)}"
    )

    # Remove duplicate transactions
    if "hash" in df.columns:

        before = len(df)

        df = df.drop_duplicates(
            subset=["hash"]
        )

        removed = before - len(df)

        print(
            f"Duplicate transactions removed: {removed}"
        )

    # Convert timestamp
    if "timeStamp" in df.columns:

        df["timestamp"] = pd.to_datetime(
            pd.to_numeric(
                df["timeStamp"],
                errors="coerce"
            ),
            unit="s",
            errors="coerce",
            utc=True
        )

    # Convert numeric columns
    numeric_columns = [
        "blockNumber",
        "value",
        "gas",
        "gasPrice",
        "gasUsed",
        "confirmations",
        "nonce",
        "transactionIndex",
        "isError"
    ]

    for column in numeric_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # Convert Wei to ETH
    if "value" in df.columns:

        df["value_eth"] = (
            df["value"] / 1e18
        )

    # Calculate transaction fee in ETH
    if (
        "gasUsed" in df.columns
        and "gasPrice" in df.columns
    ):

        df["transaction_fee_eth"] = (
            df["gasUsed"]
            * df["gasPrice"]
            / 1e18
        )

    # Normalize addresses
    for column in ["from", "to"]:

        if column in df.columns:

            df[column] = (
                df[column]
                .astype("string")
                .str.lower()
            )

    # Create success flag
    if "isError" in df.columns:

        df["is_success"] = (
            df["isError"] == 0
        )

    # Remove original timestamp field
    if "timeStamp" in df.columns:

        df = df.drop(
            columns=["timeStamp"]
        )

    print(
        f"Rows after cleaning: {len(df)}"
    )

    return df


# =====================================================
# VALIDATION
# =====================================================

def validate_data(df):

    print("\n--- DATA VALIDATION ---")

    print(
        f"Total rows: {len(df)}"
    )

    print(
        f"Total columns: {len(df.columns)}"
    )

    print(
        f"Missing values: {df.isna().sum().sum()}"
    )

    if "hash" in df.columns:

        print(
            f"Unique transactions: {df['hash'].nunique()}"
        )

    if "wallet_label" in df.columns:

        print("\nTransactions by wallet:")

        print(
            df["wallet_label"].value_counts()
        )


# =====================================================
# SAVE PROCESSED DATA
# =====================================================

def save_data(df):

    output_file = (
        PROCESSED_DIR /
        "transactions_clean.csv"
    )

    df.to_csv(
        output_file,
        index=False
    )

    print(
        f"\nSaved -> {output_file}"
    )


# =====================================================
# MAIN
# =====================================================

def main():

    print("Loading raw transaction files...")

    df = load_raw_files()

    df = clean_transactions(df)

    validate_data(df)

    save_data(df)

    print(
        "\nCleaning pipeline completed successfully."
    )


if __name__ == "__main__":
    main()
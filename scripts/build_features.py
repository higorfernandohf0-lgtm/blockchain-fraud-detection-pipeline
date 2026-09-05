import pandas as pd
from pathlib import Path


# =====================================================
# CONFIG
# =====================================================

INPUT_FILE = Path("data/processed/transactions_clean.csv")
OUTPUT_DIR = Path("data/processed")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# =====================================================
# LOAD DATA
# =====================================================

def load_data():

    df = pd.read_csv(
        INPUT_FILE,
        parse_dates=["timestamp"]
    )

    print(f"Loaded transactions: {len(df)}")

    return df


# =====================================================
# BUILD WALLET FEATURES
# =====================================================

def build_wallet_features(df):

    feature_rows = []

    for wallet_label, wallet_df in df.groupby("wallet_label"):

        wallet_df = wallet_df.copy()

        total_transactions = len(wallet_df)

        total_volume_eth = wallet_df["value_eth"].sum()

        avg_transaction_value_eth = wallet_df["value_eth"].mean()

        median_transaction_value_eth = wallet_df["value_eth"].median()

        max_transaction_value_eth = wallet_df["value_eth"].max()

        min_transaction_value_eth = wallet_df["value_eth"].min()

        total_fees_eth = wallet_df["transaction_fee_eth"].sum()

        avg_fee_eth = wallet_df["transaction_fee_eth"].mean()

        failed_transactions = (
            wallet_df["is_success"] == False
        ).sum()

        failed_tx_ratio = (
            failed_transactions / total_transactions
            if total_transactions > 0
            else 0
        )

        unique_senders = (
            wallet_df["from"]
            .dropna()
            .nunique()
        )

        unique_receivers = (
            wallet_df["to"]
            .dropna()
            .nunique()
        )

        first_activity = wallet_df["timestamp"].min()

        last_activity = wallet_df["timestamp"].max()

        activity_span_days = (
            last_activity - first_activity
        ).total_seconds() / 86400

        active_days = (
            wallet_df["timestamp"]
            .dt.date
            .nunique()
        )

        tx_per_active_day = (
            total_transactions / active_days
            if active_days > 0
            else 0
        )

        zero_value_transactions = (
            wallet_df["value_eth"] == 0
        ).sum()

        zero_value_ratio = (
            zero_value_transactions / total_transactions
            if total_transactions > 0
            else 0
        )

        # -------------------------------------------------
        # HIGH-VALUE TRANSACTIONS
        # -------------------------------------------------

        positive_value_tx = wallet_df[
            wallet_df["value_eth"] > 0
        ]

        if len(positive_value_tx) > 0:

            high_value_threshold = (
                positive_value_tx["value_eth"]
                .quantile(0.95)
            )

            high_value_transactions = (
                wallet_df["value_eth"]
                >= high_value_threshold
            ).sum()

        else:

            high_value_threshold = 0
            high_value_transactions = 0

        high_value_ratio = (
            high_value_transactions / total_transactions
            if total_transactions > 0
            else 0
        )

        feature_rows.append({
            "wallet_label": wallet_label,
            "tx_count": total_transactions,
            "total_volume_eth": total_volume_eth,
            "avg_tx_value_eth": avg_transaction_value_eth,
            "median_tx_value_eth": median_transaction_value_eth,
            "max_tx_value_eth": max_transaction_value_eth,
            "min_tx_value_eth": min_transaction_value_eth,
            "total_fees_eth": total_fees_eth,
            "avg_fee_eth": avg_fee_eth,
            "failed_tx_count": failed_transactions,
            "failed_tx_ratio": failed_tx_ratio,
            "unique_senders": unique_senders,
            "unique_receivers": unique_receivers,
            "first_activity": first_activity,
            "last_activity": last_activity,
            "activity_span_days": activity_span_days,
            "active_days": active_days,
            "tx_per_active_day": tx_per_active_day,
            "zero_value_tx_count": zero_value_transactions,
            "zero_value_ratio": zero_value_ratio,
            "high_value_threshold_eth": high_value_threshold,
            "high_value_tx_count": high_value_transactions,
            "high_value_tx_ratio": high_value_ratio
        })

    features_df = pd.DataFrame(feature_rows)

    return features_df


# =====================================================
# VALIDATION
# =====================================================

def validate_features(features_df):

    print("\n--- FEATURE VALIDATION ---")

    print(
        f"Wallets: {len(features_df)}"
    )

    print(
        f"Features: {len(features_df.columns)}"
    )

    print(
        f"Missing values: {features_df.isna().sum().sum()}"
    )

    print("\nHigh-value validation:")

    print(
        features_df[
            [
                "wallet_label",
                "high_value_threshold_eth",
                "high_value_tx_count",
                "high_value_tx_ratio"
            ]
        ].to_string(index=False)
    )


# =====================================================
# SAVE
# =====================================================

def save_features(features_df):

    output_file = (
        OUTPUT_DIR /
        "wallet_features.csv"
    )

    features_df.to_csv(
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

    print("Loading cleaned transaction dataset...")

    df = load_data()

    print("\nBuilding wallet features...")

    features_df = build_wallet_features(df)

    validate_features(features_df)

    save_features(features_df)

    print(
        "\nFeature engineering completed successfully."
    )


if __name__ == "__main__":
    main()
import pandas as pd
from pathlib import Path


# =====================================================
# CONFIG
# =====================================================

INPUT_FILE = Path("data/processed/network_edges.csv")
OUTPUT_FILE = Path("data/processed/network_metrics.csv")


# =====================================================
# LOAD DATA
# =====================================================

def load_network():

    df = pd.read_csv(
        INPUT_FILE,
        parse_dates=[
            "first_interaction",
            "last_interaction"
        ]
    )

    print(f"Loaded network edges: {len(df)}")

    return df


# =====================================================
# BUILD NETWORK METRICS
# =====================================================

def build_network_metrics(df):

    metric_rows = []

    for wallet_label, wallet_df in df.groupby("wallet_label"):

        wallet_df = wallet_df.copy()

        total_edges = len(wallet_df)

        unique_counterparties = (
            wallet_df["counterparty"]
            .nunique()
        )

        total_transactions = (
            wallet_df["transaction_count"]
            .sum()
        )

        total_value_eth = (
            wallet_df["total_value_eth"]
            .sum()
        )

        incoming_edges = (
            wallet_df["direction"] == "incoming"
        ).sum()

        outgoing_edges = (
            wallet_df["direction"] == "outgoing"
        ).sum()

        incoming_transactions = (
            wallet_df.loc[
                wallet_df["direction"] == "incoming",
                "transaction_count"
            ]
            .sum()
        )

        outgoing_transactions = (
            wallet_df.loc[
                wallet_df["direction"] == "outgoing",
                "transaction_count"
            ]
            .sum()
        )

        # -------------------------------------------------
        # TRANSACTION CONCENTRATION
        # -------------------------------------------------

        counterparty_tx = (
            wallet_df
            .groupby("counterparty")["transaction_count"]
            .sum()
            .sort_values(ascending=False)
        )

        top1_tx_count = (
            counterparty_tx.iloc[0]
            if len(counterparty_tx) > 0
            else 0
        )

        top1_tx_share = (
            top1_tx_count / total_transactions
            if total_transactions > 0
            else 0
        )

        top5_tx_count = (
            counterparty_tx.head(5).sum()
        )

        top5_tx_share = (
            top5_tx_count / total_transactions
            if total_transactions > 0
            else 0
        )

        # -------------------------------------------------
        # VALUE CONCENTRATION
        # -------------------------------------------------

        counterparty_value = (
            wallet_df
            .groupby("counterparty")["total_value_eth"]
            .sum()
            .sort_values(ascending=False)
        )

        top1_value_eth = (
            counterparty_value.iloc[0]
            if len(counterparty_value) > 0
            else 0
        )

        top1_value_share = (
            top1_value_eth / total_value_eth
            if total_value_eth > 0
            else 0
        )

        top5_value_eth = (
            counterparty_value.head(5).sum()
        )

        top5_value_share = (
            top5_value_eth / total_value_eth
            if total_value_eth > 0
            else 0
        )

        metric_rows.append({
            "wallet_label": wallet_label,
            "network_edges": total_edges,
            "unique_counterparties": unique_counterparties,
            "total_network_transactions": total_transactions,
            "total_network_value_eth": total_value_eth,
            "incoming_edges": incoming_edges,
            "outgoing_edges": outgoing_edges,
            "incoming_transactions": incoming_transactions,
            "outgoing_transactions": outgoing_transactions,
            "top1_counterparty_tx_count": top1_tx_count,
            "top1_counterparty_tx_share": top1_tx_share,
            "top5_counterparty_tx_count": top5_tx_count,
            "top5_counterparty_tx_share": top5_tx_share,
            "top1_counterparty_value_eth": top1_value_eth,
            "top1_counterparty_value_share": top1_value_share,
            "top5_counterparty_value_eth": top5_value_eth,
            "top5_counterparty_value_share": top5_value_share
        })

    metrics_df = pd.DataFrame(metric_rows)

    return metrics_df


# =====================================================
# VALIDATION
# =====================================================

def validate_metrics(metrics_df):

    print("\n--- NETWORK METRICS VALIDATION ---")

    print(f"Wallets: {len(metrics_df)}")

    print(
        f"Metrics: {len(metrics_df.columns)}"
    )

    print(
        f"Missing values: "
        f"{metrics_df.isna().sum().sum()}"
    )

    print("\nNetwork concentration summary:")

    print(
        metrics_df[
            [
                "wallet_label",
                "unique_counterparties",
                "top1_counterparty_tx_share",
                "top5_counterparty_tx_share",
                "top1_counterparty_value_share",
                "top5_counterparty_value_share"
            ]
        ].to_string(index=False)
    )


# =====================================================
# SAVE
# =====================================================

def save_metrics(metrics_df):

    metrics_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print(
        f"\nSaved -> {OUTPUT_FILE}"
    )


# =====================================================
# MAIN
# =====================================================

def main():

    print("Loading network dataset...")

    df = load_network()

    print("\nBuilding network metrics...")

    metrics_df = build_network_metrics(df)

    validate_metrics(metrics_df)

    save_metrics(metrics_df)

    print(
        "\nNetwork metrics completed successfully."
    )


if __name__ == "__main__":
    main()
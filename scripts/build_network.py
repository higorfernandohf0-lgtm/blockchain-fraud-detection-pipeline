import pandas as pd
from pathlib import Path


# =====================================================
# CONFIG
# =====================================================

TRANSACTIONS_FILE = Path("data/processed/transactions_clean.csv")
WALLETS_FILE = Path("config/wallets.csv")
OUTPUT_FILE = Path("data/processed/network_edges.csv")


# =====================================================
# LOAD DATA
# =====================================================

def load_data():

    transactions = pd.read_csv(
        TRANSACTIONS_FILE,
        parse_dates=["timestamp"]
    )

    wallets = pd.read_csv(WALLETS_FILE)

    print(f"Loaded transactions: {len(transactions)}")
    print(f"Loaded monitored wallets: {len(wallets)}")

    return transactions, wallets


# =====================================================
# BUILD NETWORK EDGES
# =====================================================

def build_network_edges(transactions, wallets):

    wallet_map = dict(
        zip(
            wallets["label"],
            wallets["wallet_address"].str.lower()
        )
    )

    edge_rows = []

    for wallet_label, wallet_df in transactions.groupby("wallet_label"):

        focal_wallet = wallet_map.get(wallet_label)

        if not focal_wallet:
            print(
                f"Warning: wallet address not found for "
                f"{wallet_label}"
            )
            continue

        wallet_df = wallet_df.copy()

        wallet_df["from"] = (
            wallet_df["from"]
            .fillna("")
            .str.lower()
        )

        wallet_df["to"] = (
            wallet_df["to"]
            .fillna("")
            .str.lower()
        )

        for _, tx in wallet_df.iterrows():

            sender = tx["from"]
            receiver = tx["to"]

            # -----------------------------------------
            # OUTGOING
            # -----------------------------------------

            if sender == focal_wallet and receiver:

                edge_rows.append({
                    "wallet_label": wallet_label,
                    "wallet_address": focal_wallet,
                    "counterparty": receiver,
                    "direction": "outgoing",
                    "value_eth": tx["value_eth"],
                    "transaction_fee_eth": tx["transaction_fee_eth"],
                    "is_success": tx["is_success"],
                    "timestamp": tx["timestamp"],
                    "tx_hash": tx["hash"]
                })

            # -----------------------------------------
            # INCOMING
            # -----------------------------------------

            elif receiver == focal_wallet and sender:

                edge_rows.append({
                    "wallet_label": wallet_label,
                    "wallet_address": focal_wallet,
                    "counterparty": sender,
                    "direction": "incoming",
                    "value_eth": tx["value_eth"],
                    "transaction_fee_eth": tx["transaction_fee_eth"],
                    "is_success": tx["is_success"],
                    "timestamp": tx["timestamp"],
                    "tx_hash": tx["hash"]
                })

    edges_df = pd.DataFrame(edge_rows)

    return edges_df


# =====================================================
# AGGREGATE NETWORK
# =====================================================

def aggregate_network(edges_df):

    if edges_df.empty:
        return pd.DataFrame()

    network_df = (
        edges_df
        .groupby(
            [
                "wallet_label",
                "wallet_address",
                "counterparty",
                "direction"
            ],
            as_index=False
        )
        .agg(
            transaction_count=("tx_hash", "count"),
            total_value_eth=("value_eth", "sum"),
            avg_value_eth=("value_eth", "mean"),
            failed_transactions=(
                "is_success",
                lambda x: (~x.astype(bool)).sum()
            ),
            first_interaction=("timestamp", "min"),
            last_interaction=("timestamp", "max")
        )
    )

    network_df["failed_tx_ratio"] = (
        network_df["failed_transactions"]
        / network_df["transaction_count"]
    )

    return network_df


# =====================================================
# VALIDATION
# =====================================================

def validate_network(network_df):

    print("\n--- NETWORK VALIDATION ---")

    print(f"Network edges: {len(network_df)}")

    if network_df.empty:
        print("No network edges generated.")
        return

    print(
        f"Unique counterparties: "
        f"{network_df['counterparty'].nunique()}"
    )

    print("\nEdges by wallet:")

    print(
        network_df
        .groupby("wallet_label")
        .size()
    )

    print("\nEdges by direction:")

    print(
        network_df
        .groupby("direction")
        .size()
    )


# =====================================================
# SAVE
# =====================================================

def save_network(network_df):

    network_df.to_csv(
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

    print("Loading transaction data...")

    transactions, wallets = load_data()

    print("\nBuilding transaction network...")

    edges_df = build_network_edges(
        transactions,
        wallets
    )

    print(
        f"Raw transaction relationships: "
        f"{len(edges_df)}"
    )

    print("\nAggregating counterparties...")

    network_df = aggregate_network(
        edges_df
    )

    validate_network(
        network_df
    )

    save_network(
        network_df
    )

    print(
        "\nNetwork analysis dataset completed successfully."
    )


if __name__ == "__main__":
    main()
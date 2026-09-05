import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# =====================================================
# CONFIG
# =====================================================

RISK_FILE = Path("data/processed/wallet_risk_scores.csv")
NETWORK_FILE = Path("data/processed/network_metrics.csv")

CHARTS_DIR = Path("charts")
CHARTS_DIR.mkdir(parents=True, exist_ok=True)


# =====================================================
# LOAD DATA
# =====================================================

def load_data():

    risk_df = pd.read_csv(RISK_FILE)
    network_df = pd.read_csv(NETWORK_FILE)

    print(f"Loaded risk rows: {len(risk_df)}")
    print(f"Loaded network rows: {len(network_df)}")

    return risk_df, network_df


# =====================================================
# CHART 1 — RISK SCORE
# =====================================================

def plot_risk_score(risk_df):

    df = (
        risk_df[
            [
                "wallet_label",
                "risk_score"
            ]
        ]
        .sort_values(
            "risk_score",
            ascending=False
        )
    )

    plt.figure(figsize=(9, 5))

    plt.bar(
        df["wallet_label"],
        df["risk_score"]
    )

    plt.title(
        "Wallet Heuristic Risk Score"
    )

    plt.xlabel(
        "Wallet"
    )

    plt.ylabel(
        "Risk Score (0-100)"
    )

    plt.ylim(
        0,
        100
    )

    plt.tight_layout()

    output_file = (
        CHARTS_DIR /
        "wallet_risk_scores.png"
    )

    plt.savefig(
        output_file,
        dpi=300
    )

    plt.close()

    print(
        f"Saved -> {output_file}"
    )


# =====================================================
# CHART 2 — RISK COMPONENTS
# =====================================================

def plot_risk_components(risk_df):

    df = (
        risk_df[
            [
                "wallet_label",
                "activity_risk",
                "value_risk",
                "counterparty_risk"
            ]
        ]
        .set_index("wallet_label")
    )

    ax = df.plot(
        kind="bar",
        figsize=(10, 6)
    )

    ax.set_title(
        "Risk Score Components by Wallet"
    )

    ax.set_xlabel(
        "Wallet"
    )

    ax.set_ylabel(
        "Risk Points"
    )

    plt.xticks(
        rotation=0
    )

    plt.tight_layout()

    output_file = (
        CHARTS_DIR /
        "risk_components.png"
    )

    plt.savefig(
        output_file,
        dpi=300
    )

    plt.close()

    print(
        f"Saved -> {output_file}"
    )


# =====================================================
# CHART 3 — COUNTERPARTY CONCENTRATION
# =====================================================

def plot_network_concentration(network_df):

    df = (
        network_df[
            [
                "wallet_label",
                "top1_counterparty_tx_share",
                "top5_counterparty_tx_share"
            ]
        ]
        .copy()
    )

    df[
        "top1_counterparty_tx_share"
    ] = (
        df[
            "top1_counterparty_tx_share"
        ] * 100
    )

    df[
        "top5_counterparty_tx_share"
    ] = (
        df[
            "top5_counterparty_tx_share"
        ] * 100
    )

    df = df.set_index(
        "wallet_label"
    )

    ax = df.plot(
        kind="bar",
        figsize=(10, 6)
    )

    ax.set_title(
        "Counterparty Transaction Concentration"
    )

    ax.set_xlabel(
        "Wallet"
    )

    ax.set_ylabel(
        "Share of Transactions (%)"
    )

    plt.xticks(
        rotation=0
    )

    plt.tight_layout()

    output_file = (
        CHARTS_DIR /
        "counterparty_concentration.png"
    )

    plt.savefig(
        output_file,
        dpi=300
    )

    plt.close()

    print(
        f"Saved -> {output_file}"
    )


# =====================================================
# MAIN
# =====================================================

def main():

    print("Loading processed datasets...")

    risk_df, network_df = load_data()

    print(
        "\nGenerating risk score chart..."
    )

    plot_risk_score(
        risk_df
    )

    print(
        "\nGenerating risk components chart..."
    )

    plot_risk_components(
        risk_df
    )

    print(
        "\nGenerating network concentration chart..."
    )

    plot_network_concentration(
        network_df
    )

    print(
        "\nCharts generated successfully."
    )


if __name__ == "__main__":
    main()
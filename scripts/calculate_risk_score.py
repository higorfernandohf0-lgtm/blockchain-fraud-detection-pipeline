import json
import pandas as pd
from pathlib import Path


# =====================================================
# CONFIG
# =====================================================

INPUT_FILE = Path("data/processed/wallet_features.csv")
OUTPUT_FILE = Path("data/processed/wallet_risk_scores.csv")
RULES_FILE = Path("config/risk_rules.json")


# =====================================================
# LOAD DATA
# =====================================================

def load_features():

    df = pd.read_csv(INPUT_FILE)

    print(f"Loaded wallets: {len(df)}")
    print(f"Loaded features: {len(df.columns)}")

    return df


def load_risk_rules():

    with open(RULES_FILE, "r", encoding="utf-8") as file:
        rules = json.load(file)

    print(f"Loaded risk rules from: {RULES_FILE}")

    return rules


# =====================================================
# RISK CLASSIFICATION
# =====================================================

def classify_risk(score, rules):

    medium_threshold = rules["risk_levels"]["medium"]
    high_threshold = rules["risk_levels"]["high"]

    if score >= high_threshold:
        return "HIGH"

    if score >= medium_threshold:
        return "MEDIUM"

    return "LOW"


# =====================================================
# CALCULATE RISK SCORE
# =====================================================

def calculate_wallet_risk(row, rules):

    activity_risk = 0
    value_risk = 0
    counterparty_risk = 0

    signals = []


    # -------------------------------------------------
    # ACTIVITY RISK
    # -------------------------------------------------

    failed_ratio = row["failed_tx_ratio"]
    failed_rules = rules["failed_tx_ratio"]

    if failed_ratio >= failed_rules["high"]["threshold"]:

        activity_risk += failed_rules["high"]["score"]
        signals.append("high_failed_tx_ratio")

    elif failed_ratio >= failed_rules["moderate"]["threshold"]:

        activity_risk += failed_rules["moderate"]["score"]
        signals.append("moderate_failed_tx_ratio")


    zero_ratio = row["zero_value_ratio"]
    zero_rules = rules["zero_value_ratio"]

    if zero_ratio >= zero_rules["extreme"]["threshold"]:

        activity_risk += zero_rules["extreme"]["score"]
        signals.append("extreme_zero_value_activity")

    elif zero_ratio >= zero_rules["high"]["threshold"]:

        activity_risk += zero_rules["high"]["score"]
        signals.append("high_zero_value_activity")


    tx_frequency = row["tx_per_active_day"]
    frequency_rules = rules["tx_per_active_day"]

    if tx_frequency >= frequency_rules["extreme"]["threshold"]:

        activity_risk += frequency_rules["extreme"]["score"]
        signals.append("extreme_transaction_frequency")

    elif tx_frequency >= frequency_rules["high"]["threshold"]:

        activity_risk += frequency_rules["high"]["score"]
        signals.append("high_transaction_frequency")


    # -------------------------------------------------
    # VALUE RISK
    # -------------------------------------------------

    max_tx = row["max_tx_value_eth"]
    max_tx_rules = rules["max_tx_value_eth"]

    if max_tx >= max_tx_rules["extreme"]["threshold"]:

        value_risk += max_tx_rules["extreme"]["score"]
        signals.append("extreme_single_transaction")

    elif max_tx >= max_tx_rules["large"]["threshold"]:

        value_risk += max_tx_rules["large"]["score"]
        signals.append("large_single_transaction")


    total_volume = row["total_volume_eth"]
    volume_rules = rules["total_volume_eth"]

    if total_volume >= volume_rules["extreme"]["threshold"]:

        value_risk += volume_rules["extreme"]["score"]
        signals.append("extreme_total_volume")

    elif total_volume >= volume_rules["high"]["threshold"]:

        value_risk += volume_rules["high"]["score"]
        signals.append("high_total_volume")


    # -------------------------------------------------
    # COUNTERPARTY RISK
    # -------------------------------------------------

    receivers = row["unique_receivers"]
    receiver_rules = rules["unique_receivers"]

    if receivers >= receiver_rules["very_high"]["threshold"]:

        counterparty_risk += receiver_rules["very_high"]["score"]
        signals.append("very_high_receiver_diversity")


    # -------------------------------------------------
    # FINAL SCORE
    # -------------------------------------------------

    risk_score = (
        activity_risk
        + value_risk
        + counterparty_risk
    )

    risk_score = min(risk_score, 100)

    risk_level = classify_risk(
        risk_score,
        rules
    )

    return pd.Series({
        "activity_risk": activity_risk,
        "value_risk": value_risk,
        "counterparty_risk": counterparty_risk,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "risk_signals": (
            ";".join(signals)
            if signals
            else "none"
        )
    })


# =====================================================
# APPLY RISK ENGINE
# =====================================================

def build_risk_scores(df, rules):

    risk_results = df.apply(
        lambda row: calculate_wallet_risk(
            row,
            rules
        ),
        axis=1
    )

    result_df = pd.concat(
        [df, risk_results],
        axis=1
    )

    return result_df


# =====================================================
# VALIDATION
# =====================================================

def validate_results(df):

    print("\n--- RISK ENGINE VALIDATION ---")

    print(f"Wallets scored: {len(df)}")

    print(
        f"Missing values in risk score: "
        f"{df['risk_score'].isna().sum()}"
    )

    print("\nRisk results:")

    print(
        df[
            [
                "wallet_label",
                "activity_risk",
                "value_risk",
                "counterparty_risk",
                "risk_score",
                "risk_level",
                "risk_signals"
            ]
        ].to_string(index=False)
    )


# =====================================================
# SAVE
# =====================================================

def save_results(df):

    df.to_csv(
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

    print("Loading wallet features...")

    df = load_features()

    print("\nLoading risk rules...")

    rules = load_risk_rules()

    print("\nCalculating heuristic risk scores...")

    result_df = build_risk_scores(
        df,
        rules
    )

    validate_results(result_df)

    save_results(result_df)

    print(
        "\nRisk scoring pipeline completed successfully."
    )

    print(
        "\nIMPORTANT: Risk scores represent heuristic "
        "behavioral signals, not proof of fraud."
    )


if __name__ == "__main__":
    main()
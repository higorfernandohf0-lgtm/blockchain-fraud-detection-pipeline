import os
import time
import logging
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv


# =====================================================
# CONFIG
# =====================================================

load_dotenv()

API_KEY = os.getenv("ETHERSCAN_API_KEY")

# Etherscan API V2
BASE_URL = "https://api.etherscan.io/v2/api"

# Ethereum Mainnet
CHAIN_ID = "1"

PAGE_SIZE = 1000

OUTPUT_DIR = Path("data/raw")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)


# =====================================================
# LOGGING
# =====================================================

logging.basicConfig(
    filename=LOG_DIR / "fetch_transactions.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# =====================================================
# LOAD WALLETS
# =====================================================

def load_wallets():
    wallets = pd.read_csv("config/wallets.csv")
    return wallets


# =====================================================
# ETHERSCAN REQUEST
# =====================================================

def get_transactions(wallet):
    page = 1
    all_transactions = []

    while True:

        params = {
            "chainid": CHAIN_ID,
            "module": "account",
            "action": "txlist",
            "address": wallet,
            "startblock": 0,
            "endblock": 99999999,
            "page": page,
            "offset": PAGE_SIZE,
            "sort": "asc",
            "apikey": API_KEY
        }

        try:

            response = requests.get(
                BASE_URL,
                params=params,
                timeout=30
            )

            response.raise_for_status()

            data = response.json()

            result = data.get("result", [])

            if not isinstance(result, list):
                print(f"Etherscan API error: {result}")
                logging.error(
                    f"Etherscan API error for {wallet}: {result}"
                )
                break

            if not result:
                break

            all_transactions.extend(result)

            logging.info(
                f"{wallet} | page {page} | rows={len(result)}"
            )

            print(
                f"{wallet} | page {page} | rows={len(result)}"
            )

            if len(result) < PAGE_SIZE:
                break

            page += 1

            # Respect API rate limits
            time.sleep(0.25)

        except Exception as e:

            logging.error(
                f"Wallet {wallet} failed: {e}"
            )

            print(
                f"ERROR: {wallet} -> {e}"
            )

            break

    return all_transactions


# =====================================================
# SAVE DATA
# =====================================================

def save_transactions(df, wallet_label):

    filename = (
        OUTPUT_DIR /
        f"{wallet_label}_transactions.csv"
    )

    df.to_csv(filename, index=False)

    logging.info(
        f"Saved {filename}"
    )

    print(
        f"Saved -> {filename}"
    )


# =====================================================
# MAIN
# =====================================================

def main():

    if not API_KEY:
        print("ERROR: ETHERSCAN_API_KEY was not found in the .env file.")
        return

    wallets_df = load_wallets()

    total_rows = 0

    for _, row in wallets_df.iterrows():

        wallet = row["wallet_address"]
        label = row["label"]

        print(
            f"\nCollecting {label}"
        )

        transactions = get_transactions(wallet)

        if len(transactions) == 0:

            logging.warning(
                f"No transactions found for {wallet}"
            )

            continue

        df = pd.DataFrame(transactions)

        save_transactions(df, label)

        total_rows += len(df)

        print(
            f"{label}: {len(df)} transactions"
        )

    print(
        f"\nTotal transactions collected: {total_rows}"
    )

    logging.info(
        f"Total transactions collected: {total_rows}"
    )


if __name__ == "__main__":
    main()
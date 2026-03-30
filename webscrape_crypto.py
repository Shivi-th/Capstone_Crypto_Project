import requests
import pandas as pd
import time

BASE_URL = "https://api.coingecko.com/api/v3/coins/markets"

all_rows = []

session = requests.Session()

# Agar tumhare paas CoinGecko Demo API key hai to yahan add karo
# session.headers.update({"x_cg_demo_api_key": "YOUR_DEMO_API_KEY"})

for page in range(1, 5):  # 250 * 4 = 1000 rows
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": 250,
        "page": page,
        "sparkline": "false",
        "price_change_percentage": "24h",
    }

    max_retries = 5
    success = False

    for attempt in range(max_retries):
        try:
            response = session.get(BASE_URL, params=params, timeout=30)

            if response.status_code == 429:
                wait_time = 20 + (attempt * 15)
                print(f"Rate limit hit on page {page}. Waiting {wait_time} sec...")
                time.sleep(wait_time)
                continue

            response.raise_for_status()
            data = response.json()

            for coin in data:
                all_rows.append(
                    {
                        "coin_id": coin.get("id"),
                        "coin_name": coin.get("name"),
                        "symbol": coin.get("symbol"),
                        "current_price": coin.get("current_price"),
                        "market_cap": coin.get("market_cap"),
                        "market_cap_rank": coin.get("market_cap_rank"),
                        "total_volume": coin.get("total_volume"),
                        "circulating_supply": coin.get("circulating_supply"),
                        "total_supply": coin.get("total_supply"),
                        "ath": coin.get("ath"),
                        "atl": coin.get("atl"),
                        "price_change_percentage_24h": coin.get(
                            "price_change_percentage_24h"
                        ),
                        "last_updated": coin.get("last_updated"),
                    }
                )

            print(f"Page {page} done, records collected: {len(all_rows)}")
            success = True
            break

        except requests.exceptions.RequestException as e:
            wait_time = 15 + (attempt * 10)
            print(f"Error on page {page}: {e}")
            print(f"Retrying in {wait_time} sec...")
            time.sleep(wait_time)

    if not success:
        print(f"Skipping page {page} after multiple retries.")

    # extra delay between successful pages
    time.sleep(10)

df = pd.DataFrame(all_rows)

df.drop_duplicates(subset=["coin_id"], inplace=True)
df["symbol"] = df["symbol"].astype(str).str.upper()

numeric_cols = [
    "current_price",
    "market_cap",
    "market_cap_rank",
    "total_volume",
    "circulating_supply",
    "total_supply",
    "ath",
    "atl",
    "price_change_percentage_24h",
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df.to_csv("crypto_top_1000_coins.csv", index=False, encoding="utf-8-sig")

print("CSV saved successfully.")
print("Total rows:", len(df))

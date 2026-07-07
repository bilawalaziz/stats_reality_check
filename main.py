import os
from pathlib import Path
import pandas as pd
import yfinance as yf

from src.factory import BatchRunner


def get_data_with_fallback(symbol="AAPL"):
    BASE_DIR = Path(__file__).resolve().parent
    DATA_DIR = BASE_DIR / "data"
    filename = f"{symbol}_data.parquet"
    load_path = DATA_DIR / filename
    if os.path.exists(load_path):
        print("Loading existing data from disk...")
        return pd.read_parquet(load_path)
    else:
        print("Data not found. Downloading new data...")
        data = yf.download(symbol, start="2020-01-01")
        data.to_parquet(load_path)
        return data


def get_batchdata_with_fallback(symbol=["AAPL", "MSFT"]):
    BASE_DIR = Path(__file__).resolve().parent
    DATA_DIR = BASE_DIR / "data"
    filename = "market_data.parquet"
    load_path = DATA_DIR / filename
    if os.path.exists(load_path):
        print("Loading existing data from disk...")
        return pd.read_parquet(load_path)
    else:
        print("Data not found. Downloading new data...")
        data = yf.download(symbol, start="2020-01-01")
        data.to_parquet(load_path)
        return data


def main():
    print("Hello from statistical-reality-check!")
    # df = get_data_with_fallback()
    all_data = get_batchdata_with_fallback()
    all_data = all_data.ffill().bfill()
    print(all_data.head())
    print(all_data.tail())
    print(all_data.columns)
    batch_runner = BatchRunner(["AAPL", "MSFT"])
    processed_tickers = batch_runner.process_all()
    print(f"performance matrix : {processed_tickers}")


if __name__ == "__main__":
    main()

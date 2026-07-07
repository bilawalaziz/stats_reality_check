import os
from pathlib import Path
import pandas as pd
import yfinance as yf

from data_processor import MarketDataProcessor
from backtester import Backtester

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

def main():
    print("Hello from statistical-reality-check!")
    df = get_data_with_fallback()
    #generate data
    #dates = pd.date_range(start='2025-01-01', periods=100)
    #df = pd.DataFrame({'Close': np.arange(100), 'Open': np.arange(100)}, index=dates)
    ticker_symbl = "AAPL"
    if df.empty:
        df = MarketDataProcessor.load_processed_data(filename=f"{ticker_symbl}_data.parquet")
    print(df.head())
    processsor = MarketDataProcessor(df=df)
    df_processed = processsor.add_technical_indicators()
    print(f" data processed shape: {df_processed.shape}")
    print(df_processed.head())
    print(df_processed.tail())
    processsor.save_processed_data(filename=f"cleaned_{ticker_symbl}_data.parquet")
    backtester = Backtester(processsor)
    backtester.run()
    performance = backtester.get_performance_metrics()
    print(f"performance matrix : {performance}")

if __name__ == "__main__":
    main()

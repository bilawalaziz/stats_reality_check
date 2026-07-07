from pathlib import Path

import pandas as pd
from scipy import stats


class MarketDataProcessor:
    BASE_DIR = Path(__file__).resolve().parent.parent
    DATA_DIR = BASE_DIR / "data"

    def __init__(self, df: pd.DataFrame):
        self.DATA_DIR.mkdir(exist_ok=True)

        if not isinstance(df, pd.DataFrame) or df.empty:
            raise ValueError("Invalid input data required series datatype.")
        self.data = df

    def get_ticker_data(self, ticker):
        return self.data.xs(ticker, axis=1, level=1)

    def get_rolling_stats(self, ticker, window=30):
        return self.data.rolling(window=window).mean()

    def add_indicator(self, indicator_name, indicator_df):

        indicator_df.columns = pd.MultiIndex.from_product(
            [[indicator_name], indicator_df.columns], names=["Price", "Ticker"]
        )
        self.data = pd.concat([self.data, indicator_df], axis=1)

    def check_normality(self):
        cleaned_data = self.data.dropna()
        if len(cleaned_data) < 3:
            return {"statistic": None, "p_value": None, "error": "Insufficient data"}
        result = stats.shapiro(cleaned_data)
        return {"statistic": result.statistic, "p_value": result.pvalue}

    def add_technical_indicators(self):
        closes = self.data.xs("Close", axis=1, level="Price")
        sma_50 = closes.rolling(window=50).mean()
        sma_200 = closes.rolling(window=200, min_periods=1).mean()
        signal = (sma_50 > sma_200).astype(int)
        prev_signal = signal.shift(1)

        self.add_indicator("SMA50", sma_50)
        self.add_indicator("SMA200", sma_200)
        self.add_indicator("Signal", signal)
        self.add_indicator("Prev_Signal", prev_signal)
        self.data.dropna(inplace=True)
        return self.data

    def save_processed_data(self, filename="market_data.parquet"):
        save_path = self.DATA_DIR / filename
        self.data.to_parquet(save_path, engine="pyarrow")
        print(f"Data saved to {filename}")

    def flatten_columns(self, df):
        if isinstance(df.columns, pd.MultiIndex):
            df = df.stack(level="Ticker", future_stack=True).reset_index()
            df.columns.name = None
        print(f"dataframe columns are {df.columns}")
        return df

    @classmethod
    def load_processed_data(cls, filename="market_data.parquet"):
        load_path = cls.DATA_DIR / filename
        print(f"Data loading path: {load_path}")
        return pd.read_parquet(load_path, engine="pyarrow")

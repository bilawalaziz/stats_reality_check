from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

class MarketDataProcessor:
    BASE_DIR = Path(__file__).resolve().parent
    DATA_DIR = BASE_DIR / "data"
    REQUIRED_COLS = {'Open', 'Close'}

    def __init__(self, df: pd.DataFrame):
        self.DATA_DIR.mkdir(exist_ok=True)

        if not isinstance(df, pd.DataFrame) or df.empty:
            raise ValueError("Invalid input data required series datatype.")
        self.data = self.flatten_columns(df.copy())
        if not self.REQUIRED_COLS.issubset(self.data.columns):
            raise ValueError(f" data columns missing required: {self.REQUIRED_COLS}")  

    def get_rolling_stats(self, window=30):
        return self.data.rolling(window=window).mean()
    
    def check_normality(self):
        cleaned_data = self.data.dropna()
        if len(cleaned_data) < 3:
            return {"statistic": None, "p_value": None, "error": "Insufficient data"}
        result = stats.shapiro(cleaned_data)
        return {"statistic": result.statistic, "p_value": result.pvalue}
    
    def add_technical_indicators(self):
        self.data['SMA50'] = self.data['Close'].rolling(window=50).mean()
        self.data['SMA200'] = self.data['Close'].rolling(window=200, min_periods=1).mean()
        self.data['Signal'] = np.where(self.data['SMA50'] > self.data['SMA200'], 1, 0)
        self.data['Prev_Signal'] = self.data['Signal'].shift(1)
        self.data.dropna(inplace=True)
        return self.data
    
    def save_processed_data(self, filename="market_data.parquet"):
        save_path = self.DATA_DIR / filename
        self.data.to_parquet(save_path, engine='pyarrow')
        print(f"Data saved to {filename}")
    
    def flatten_columns(self, df):
        if isinstance(df.columns, pd.MultiIndex):
            df  = (df.stack(level="Ticker", future_stack=True).reset_index())
            df.columns.name = None
        print(f"dataframe columns are {df.columns}")
        return df

    @classmethod
    def load_processed_data(cls, filename="market_data.parquet"):
        load_path = cls.DATA_DIR / filename
        print(f"Data loading path: {load_path}")
        return pd.read_parquet(load_path, engine='pyarrow')
    
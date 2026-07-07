import pandas as pd
import numpy as np


class Backtester:
    def __init__(self, data_processor, initial_capital=10000.0):
        self.data = data_processor.data
        self.capital = initial_capital
        self.cash = {}
        self.position = {}
        self.commission = 1
        self.equity_curve = []

    def run(self):
        tickers = self.data.columns.get_level_values("Ticker").unique()
        self.position = {ticker: 0 for ticker in tickers}
        self.cash = {ticker: self.capital / len(tickers) for ticker in tickers}

        for i in range(len(self.data)):
            row = self.data.iloc[i]
            for ticker in tickers:
                open_price = row[("Open", ticker)]
                close_price = row[("Close", ticker)]
                signal = row["Prev_Signal", ticker]

                if signal == 1 and self.position[ticker] == 0:
                    num_of_shares = (self.cash[ticker] - self.commission) // open_price
                    if num_of_shares > 0:
                        self.position[ticker] = num_of_shares
                        self.cash[ticker] -= (
                            num_of_shares * open_price
                        ) + self.commission
                elif signal == 0 and self.position[ticker] > 0:
                    self.cash[ticker] += (
                        self.position[ticker] * open_price
                    ) - self.commission
                    self.position[ticker] = 0

                current_equity = self.cash[ticker] + (
                    self.position[ticker] * close_price
                )
                self.equity_curve.append(current_equity)

    def get_performance_metrics(self):
        performance_curve = pd.Series(self.equity_curve)
        returns = performance_curve.pct_change().dropna()
        print(f"Mean Return: {returns.mean()}")
        print(f"Volatility (Std): {returns.std()}")
        if returns.std() == 0:
            return 0.0
        sharpe = (returns.mean() / returns.std()) * np.sqrt(252)
        return sharpe

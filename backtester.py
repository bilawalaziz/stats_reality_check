import pandas as pd
import numpy as np
class Backtester:
    def __init__(self, data_processor, initial_capital=10000.0):
        self.data = data_processor.data
        self.cash = initial_capital
        self.position = 0
        self.commission = 1
        self.equity_curve = []

    def run(self):
        for i in range(len(self.data)):
            row = self.data.iloc[i]
            if row['Prev_Signal'] == 1 and self.position == 0:
                num_of_shares = (self.cash - self.commission) // row['Open']
                if num_of_shares > 0:
                    self.position = num_of_shares
                    self.cash -= (num_of_shares * row['Open']) + self.commission
            elif row['Prev_Signal'] == 0 and self.position > 0:
                self.cash += (self.position* row['Open']) - self.commission
                self.position = 0

            current_equity = self.cash + (self.position * row['Close'])
            self.equity_curve.append(current_equity)


    def get_performance_metrics(self):
        performance_curve = pd.Series(self.equity_curve)
        returns = performance_curve.pct_change().dropna()
        print(f"Mean Return: {returns.mean()}")
        print(f"Volatility (Std): {returns.std()}")
        if returns.std() == 0:
            return 0.0
        sharpe = (returns.mean()/returns.std())* np.sqrt(252)
        return sharpe
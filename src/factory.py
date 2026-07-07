from src.data_processor import MarketDataProcessor
from src.backtester import Backtester


class BatchRunner:
    def __init__(self, tickers):
        self.tickers = tickers
        self.results = {}

    def process_all(self):
        print("Hello from statistical-reality-check")
        df = MarketDataProcessor.load_processed_data()
        print(df.head())
        processsor = MarketDataProcessor(df=df)
        df_processed = processsor.add_technical_indicators()
        print(f" data processed shape: {df_processed.shape}")
        print(df_processed.head())
        print(df_processed.tail())
        processsor.save_processed_data(filename="cleaned_market_data.parquet")
        backtester = Backtester(processsor)
        backtester.run()
        performance = backtester.get_performance_metrics()
        # print(f"performance matrix : {performance}")
        self.results = performance
        return self.results

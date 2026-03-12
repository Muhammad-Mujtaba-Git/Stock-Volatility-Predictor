import yfinance as yf
import pandas as pd
import logging

logger = logging.getLogger(__name__)

class YahooFinanceData:
    """
    A class to fetch historical stock data from Yahoo Finance and calculate 
    winsorized daily returns.

    """
    def __init__(self, ticker: str, period: str = "10y", clip_quantiles: tuple = (0.005, 0.995)) -> None:
        """
        Initializes the YahooFinance.

        Args:
            ticker (str): The stock ticker symbol (e.g., 'SYS.KA').
            period (str): The historical time period to fetch. Defaults to '10y'.
            clip_quantiles (tuple): The lower and upper quantiles for winsorizing returns.
        """
        self.ticker = ticker
        self.period = period
        self.clip_lower, self.clip_upper = clip_quantiles

    def get_data(self) -> pd.Series:
        """
        Downloads historical data, calculates percentage returns, clips outliers, 
        and drops NaNs.

        Returns:
            pd.Series: A pandas Series containing the cleaned, winsorized daily returns.
            
        Raises:
            ValueError: If the downloaded data is empty or invalid.
        """
        try:
            df = yf.download(self.ticker, period=self.period, auto_adjust=True)
            if df.empty:
                raise ValueError(f"No data found for ticker '{self.ticker}'. It may be invalid or delisted.")
            
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            df.sort_index(ascending=True, inplace=True)

            df["return"] = df["Close"].pct_change()*100

            lower_bound, upper_bound = df['return'].quantile([self.clip_lower, self.clip_upper])
            df['return'] = df['return'].clip(lower=lower_bound, upper=upper_bound)

            returns = df["return"].dropna()

            return returns
        except Exception as e:

            logger.error(f"Failed to fetch or process data for {self.ticker}: {e}")
            raise
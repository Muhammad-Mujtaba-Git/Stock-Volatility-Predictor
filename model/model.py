import pandas as pd
from arch import arch_model
from model.model_params import PRE_TRAINED_PARMS

class GarchModel:
    def __init__(self, ticker: str, data: pd.Series) -> None:
        self.data = data
        self.model = None
        self.ticker = ticker

    def fit(self) -> None:
        """Fit a GARCH(1,1) model to `self.data` and attach it to `self.model`.

        If the ticker matches a pre-trained entry in PRE_TRAINED_PARMS, the 
        saved parameters are loaded directly without refitting. Otherwise, a 
        new GARCH model is fitted from scratch.

        Returns
        -------
        None
        """
        if self.ticker in PRE_TRAINED_PARMS:
            self.model = arch_model(self.data, p=1, q=1, dist="t", rescale=False)
            pre_trained = self.model.fix(list(PRE_TRAINED_PARMS[self.ticker].values()))
            self.model = pre_trained
        else:
            self.model = arch_model(self.data, p=1, q=1, rescale=False).fit(disp=0)

    def __clean_prediction(self, prediction: pd.DataFrame) -> dict:
        """Reformat raw variance forecast into a date-indexed dictionary.

        Parameters
        ----------
        prediction : pd.DataFrame
            Variance forecast from an `ARCHModelForecast` object.

        Returns
        -------
        dict
            Forecast of volatility. Each key is a business date in ISO 8601 
            format. Each value is the predicted volatility (square root of variance).
        """
        start = prediction.index[0] + pd.DateOffset(days=1)
        prediction_dates = pd.bdate_range(start=start, periods=prediction.shape[1])
        prediction_index = [d.isoformat() for d in prediction_dates]
        data = prediction.values.flatten() ** 0.5
        prediction_formatted = pd.Series(data, index=prediction_index)
        return prediction_formatted.to_dict()

    def predict_volatility(self, horizon: int) -> dict:
        """Generate a volatility forecast over a given horizon.

        Parameters
        ----------
        horizon : int
            Number of business days to forecast ahead.

        Returns
        -------
        dict
            Forecast of volatility. Each key is a business date in ISO 8601 
            format. Each value is the predicted volatility.

        Raises
        ------
        RuntimeError
            If `fit()` has not been called before this method.
        """
        if self.model is None:
            raise RuntimeError("Model has not been fitted yet. Call fit() first.")

        prediction = self.model.forecast(horizon=horizon, reindex=False).variance
        prediction_formatted = self.__clean_prediction(prediction)
        return prediction_formatted
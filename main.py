from fastapi import FastAPI ,HTTPException
from schemas.userinput import UserInput
from model.model import GarchModel
from data import YahooFinanceData

import logging
from datetime import datetime

logger = logging.getLogger(__name__)

app = FastAPI()


@app.get("/",status_code =200)
def hello():
    """Return dictionary with greeting message."""
    return {"message":"Hello world!"}


@app.post("/predict", status_code=200)
def predict(user_input: UserInput):
    try:
        
        fetcher = YahooFinanceData(ticker=user_input.ticker, period=user_input.period)
        returns = fetcher.get_data()

        model = GarchModel(ticker=user_input.ticker, data=returns)
        model.fit()

        prediction = model.predict_volatility(horizon=user_input.horizon)

        return {
            "ticker": user_input.ticker,
            "prediction": prediction,
        }

    except ValueError as e:
        logger.error(f"Prediction failed for {user_input.ticker}: {e}")
        raise HTTPException(status_code=400, detail=str(e)) 
    except Exception as e:
        logger.error(f"Prediction failed for {user_input.ticker}: {e}")
        raise HTTPException(status_code=500, detail=str(e))  
    

@app.get("/ping", status_code=200)
async def ping():
    """Health check endpoint to keep the server awake."""
    return {"status": "awake", "timestamp": datetime.now().isoformat()}
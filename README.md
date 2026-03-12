📈 Stock Volatility Predictor (Full-Stack)

<div align="center">
  
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)
![Pandas](https://img.shields.io/badge/pandas-%23150458.svg?style=for-the-badge&logo=pandas&logoColor=white)

</div>

A robust, full-stack microservices application for forecasting stock market volatility. This project features a high-performance **FastAPI** backend that runs econometric models (GARCH) and a sleek, terminal-style **Streamlit** frontend for interactive data visualization.

While optimized with pre-trained parameters for specific Pakistan Stock Exchange (PSX) assets, the system dynamically fetches and models data for *any* valid Yahoo Finance ticker globally.

### 🌐 Live Demos
* **Frontend UI (Streamlit):** [Launch Terminal](https://huggingface.co/spaces/MuhammadMujtabaAIML/StockVolatilityPredictorStreamlit)
* **Backend API (FastAPI):** [View Swagger Docs](https://huggingface.co/spaces/MuhammadMujtabaAIML/StockVolatilityPredictor/+/docs) *(Append `/docs` to the space URL)*

---

## 🚀 Features

### Frontend (The Terminal)
* **Professional UI:** Custom "Bloomberg terminal" aesthetic using CSS and Plotly for high-quality, interactive spline charts.
* **Dynamic Risk Assessment:** Automatically categorizes forecasted volatility into Low, Medium, or High risk tiers.
* **Responsive Visuals:** Daily forecast breakdowns with interactive hover-tooltips.

### Backend (The Engine)
* **Live Data Fetching:** Directly integrates with `yfinance` to pull historical market data up to the present day.
* **Intelligent Pre-processing:** Automatically calculates percentage returns and winsorizes extreme outliers (0.5% and 99.5% quantiles) to stabilize model training.
* **Hybrid Inference System:** * Uses **pre-trained GARCH parameters** for optimized, zero-latency predictions on select PSX tickers (`SYS.KA`, `TRG.KA`, `ENGRO.KA`, `LUCK.KA`).
  * **Dynamically trains** a new GARCH(1,1) model from scratch for any other user-supplied ticker.
* **Built-in Validation:** Leverages `Pydantic` to ensure clean, strictly typed incoming payload requests.

---

## 🛠️ Local Installation & Development

This project uses a microservices architecture. You will need to run the backend and frontend in separate terminal windows.

Ensure you have **Python 3.11+** installed.

### 1. Clone the Repository
git clone https://github.com/Muhammad-Mujtaba-Git/Stock-Volatility-Predictor.git
cd Stock-Volatility-Predictor
2. Start the FastAPI Backend
Open a terminal and navigate to your backend folder (if separated), or run from the root:


# Install backend dependencies
pip install fastapi uvicorn pydantic yfinance pandas arch

# Start the server locally
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
The API will now be running at http://localhost:8000.

3. Start the Streamlit Frontend
Open a new terminal window and run:


# Install frontend dependencies
pip install streamlit requests plotly

# Start the UI
streamlit run streamlit_app.py
The UI will automatically open in your browser.

📡 API Endpoints (Backend)
1. Predict Volatility (POST /predict)
Generates a daily volatility forecast over a specified future horizon.

Payload Structure:

JSON
{
  "ticker": "SYS.KA", 
  "period": "10y",     
  "horizon": 5         
}
ticker (str): Valid Yahoo finance ticker (automatically converted to uppercase).

period (str): Historical data span. Allowed values: "5y", "10y", "max".

horizon (int): Forecast horizon in years (1 to 5). Note: The API converts this to business days internally.

Response:

JSON
{
  "ticker": "SYS.KA",
  "prediction": {
    "2026-03-13": 0.0245,
    "2026-03-14": 0.0247,
    "...": "..."
  }
}
2. Health Check (GET /ping)
Returns the current server status and ISO timestamp. Useful for keeping the server awake in containerized environments.


👨‍💻 Author
Muhammad Mujtaba
•	LinkedIn: [muhammad-mujtaba-ml](https://www.linkedin.com/in/muhammad-mujtaba-ml/)
•	GitHub: [Muhammad-Mujtaba-Git](https://github.com/Muhammad-Mujtaba-Git/)


📚 Technical Stack
Frontend Framework: Streamlit, Plotly, requests

Backend Framework: FastAPI, Uvicorn

Data & ML Engine: Pandas, yfinance, arch (GARCH modeling)

Data Validation: Pydantic

Deployment: Docker, Hugging Face Spaces

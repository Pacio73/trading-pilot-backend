from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf
from datetime import datetime

app = FastAPI(title="Trading Pilot Backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "service": "Trading Pilot Backend",
        "status": "ok",
        "time": datetime.now().isoformat(timespec="seconds")
    }

@app.get("/price/{ticker}")
def get_price(ticker: str):
    ticker = ticker.strip().upper()

    if ticker == "CASH":
        return {
            "ticker": ticker,
            "price": 1.0,
            "currency": "EUR",
            "source": "cash",
            "time": datetime.now().isoformat(timespec="seconds")
        }

    obj = yf.Ticker(ticker)
    info = obj.fast_info

    price = None
    currency = None

    try:
        price = info.get("last_price", None)
    except Exception:
        price = None

    try:
        currency = info.get("currency", None)
    except Exception:
        currency = None

    if price is None:
        hist = obj.history(period="5d", interval="1d")
        if hist is not None and not hist.empty:
            price = float(hist["Close"].dropna().iloc[-1])

    if price is None:
        return {
            "ticker": ticker,
            "ok": False,
            "error": "Prezzo non disponibile"
        }

    return {
        "ticker": ticker,
        "ok": True,
        "price": round(float(price), 4),
        "currency": currency or "UNK",
        "source": "yfinance",
        "time": datetime.now().isoformat(timespec="seconds")
    }

@app.get("/prices")
def get_prices(tickers: str):
    items = [t.strip().upper() for t in tickers.split(",") if t.strip()]
    results = {}

    for ticker in items:
        try:
            data = get_price(ticker)
            results[ticker] = data
        except Exception as e:
            results[ticker] = {
                "ticker": ticker,
                "ok": False,
                "error": str(e)
            }

    return {
        "ok": True,
        "count": len(results),
        "results": results,
        "time": datetime.now().isoformat(timespec="seconds")
    }

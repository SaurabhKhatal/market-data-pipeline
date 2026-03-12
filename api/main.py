from fastapi import FastAPI, HTTPException
import random
from datetime import datetime

app = FastAPI()

INSTRUMENTS = ["AAPL", "BTC-USD", "TSLA", "ETH-USD", "GOOG"]

@app.get("/v1/market-data")
def market_data():

    chaos = random.random()

    # 2.5% chance of server error
    if chaos < 0.025:
        raise HTTPException(status_code=500, detail="Internal Server Error")

    data = []

    for _ in range(10):

        instrument = random.choice(INSTRUMENTS)

        # malformed data (2.5%)
        if chaos < 0.05:
            price = "invalid_price"
        else:
            price = round(random.uniform(100, 500), 2)

        record = {
            "instrument_id": instrument,
            "price": price,
            "volume": round(random.uniform(10, 1000), 2),
            "timestamp": datetime.utcnow().isoformat()
        }

        data.append(record)

    return data
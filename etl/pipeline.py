import requests
import psycopg2
import logging
import time
import statistics
from models import MarketData

API_URL = "http://api:8000/v1/market-data"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def fetch_data():
    try:
        response = requests.get(API_URL, timeout=5)
        if response.status_code != 200:
            logging.warning("API returned non-200 response")
            return []
        return response.json()
    except Exception as e:
        logging.error(f"API request failed: {e}")
        return []


def validate_records(records):
    valid = []
    dropped = 0

    for r in records:
        try:
            valid.append(MarketData(**r))
        except Exception:
            dropped += 1

    return valid, dropped


def detect_outliers(records):
    prices = {}

    for r in records:
        prices.setdefault(r.instrument_id, []).append(r.price)

    avg_price = {k: statistics.mean(v) for k, v in prices.items()}

    outliers = []

    for r in records:
        avg = avg_price[r.instrument_id]
        if abs(r.price - avg) / avg > 0.15:
            outliers.append(r)

    return outliers


def calculate_vwap(records):
    vwap = {}

    for r in records:
        vwap.setdefault(r.instrument_id, {"pv": 0, "vol": 0})
        vwap[r.instrument_id]["pv"] += r.price * r.volume
        vwap[r.instrument_id]["vol"] += r.volume

    result = {
        k: v["pv"] / v["vol"]
        for k, v in vwap.items()
        if v["vol"] != 0
    }

    return result


def insert_db(records):

    conn = psycopg2.connect(
        host="db",
        database="market",
        user="postgres",
        password="postgres"
    )

    cur = conn.cursor()

    for r in records:

        cur.execute(
            """
            INSERT INTO market_data
            (instrument_id, price, volume, timestamp)
            VALUES (%s,%s,%s,%s)
            ON CONFLICT DO NOTHING
            """,
            (r.instrument_id, r.price, r.volume, r.timestamp)
        )

    conn.commit()
    cur.close()
    conn.close()


def run_pipeline():

    start = time.time()

    raw_data = fetch_data()

    valid_records, dropped = validate_records(raw_data)

    outliers = detect_outliers(valid_records)

    vwap = calculate_vwap(valid_records)

    insert_db(valid_records)

    execution_time = time.time() - start

    logging.info(f"Records processed: {len(valid_records)}")
    logging.info(f"Records dropped: {dropped}")
    logging.info(f"Outliers detected: {len(outliers)}")
    logging.info(f"VWAP: {vwap}")
    logging.info(f"Execution time: {execution_time:.2f}s")


while True:
    run_pipeline()
    time.sleep(5)
CREATE TABLE market_data (

    id SERIAL PRIMARY KEY,
    instrument_id TEXT NOT NULL,
    price FLOAT NOT NULL,
    volume FLOAT NOT NULL,
    timestamp TIMESTAMP NOT NULL,

    UNIQUE(instrument_id, timestamp)
);
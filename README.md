Market Data Pipeline – Data Engineering Challenge

Overview

This project implements a small end-to-end data pipeline. The goal is to simulate a simple market data ingestion system using containerized services.

The system has three components:

1. FastAPI service that generates synthetic market data
2. Python ETL pipeline that processes the data
3. PostgreSQL database that stores the records

All services run inside Docker containers and are started using Docker Compose.

---

System Flow

FastAPI API
↓
ETL Pipeline
↓
PostgreSQL Database

The ETL pipeline continuously reads data from the API, validates it, performs simple calculations, and inserts it into the database.

---

API Service

The FastAPI application simulates a real-time market data feed.

Endpoint

GET /v1/market-data

Example response

{
"instrument_id": "AAPL",
"price": 182.21,
"volume": 300.5,
"timestamp": "2026-03-12T10:21:00"
}

Fault Injection

To simulate unstable APIs and bad data:

* Around 2–3% of requests return HTTP 500 errors
* Around 2–3% return malformed data

This helps test how resilient the ETL pipeline is.

---
System Architecture

<p align="center">
  <img src="https://raw.githubusercontent.com/SaurabhKhatal/market-data-pipeline/main/images/Architecture.png" width="650">
</p>

---
ETL Pipeline

The ETL service runs continuously and performs the following steps.

Extraction

The pipeline polls the API every few seconds and retrieves market data.
It also handles connection errors and failed API responses.

Transformation

Incoming records are validated using Pydantic.

Invalid records are automatically dropped.

The pipeline also performs two calculations:

VWAP Calculation

VWAP = sum(price × volume) / sum(volume)

This is calculated for each instrument in the batch.

Outlier Detection

A record is considered an outlier if its price deviates by more than 15% from the average price of that instrument in the current batch.

Loading

Validated records are inserted into PostgreSQL.

The table uses a unique constraint on:

(instrument_id, timestamp)

This prevents duplicate records from being inserted.

---

Logging

Each pipeline run logs useful information such as:

Records processed
Records dropped
Number of detected outliers
Execution time

Example log output:

Records processed: 10
Records dropped: 1
Outliers detected: 3
Execution time: 0.02s

---

Running the Project

Requirements

Docker
Docker Compose

Start the system

Run the following command from the project root:

docker compose up --build

This will start:

FastAPI API
PostgreSQL database
ETL worker

---

Testing the API

Market data endpoint

http://localhost:8000/v1/market-data

Swagger documentation

http://localhost:8000/docs

---

Checking Data in the Database

Connect to PostgreSQL:

docker exec -it market_db psql -U postgres -d market

Example query:

SELECT * FROM market_data LIMIT 10;

---

Scaling Considerations

If this system needed to process a much larger volume of events (for example billions of records per day), the architecture would likely change to a streaming system.

A typical production architecture could look like:

API Producers
↓
Kafka
↓
Stream Processing (Spark / Flink)
↓
Data Warehouse

This would allow distributed processing and horizontal scaling.

---

Monitoring

In production environments, monitoring tools would be used such as:

Prometheus for metrics
Grafana for dashboards
Health check endpoints for services

These tools help detect pipeline failures or processing delays.

---

Idempotency and Recovery

To prevent duplicate data during failures:

The database enforces a unique constraint on (instrument_id, timestamp).

If the pipeline retries a failed batch, duplicate records will automatically be ignored.

---

Technologies Used

Python
FastAPI
Pydantic
PostgreSQL
Docker
Docker Compose

---

Summary

This project demonstrates a simple but realistic data pipeline that includes API ingestion, validation, transformation logic, and containerized infrastructure.

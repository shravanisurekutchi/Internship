Objective:
Read a CSV of expenses by city, enrich each row using public web APIs, and return JSON with extra details.

Data flow: Input CSV → Geocode API → Weather API → FX conversion → Enriched JSON

-----------------------------------------
APIs Used
-----------------------------------------
- Geocoding: Open-Meteo Geocoding (https://open-meteo.com/)
- Weather: Open-Meteo Forecast (https://open-meteo.com/)
- FX Rates: Frankfurter API (https://www.frankfurter.app/)

-----------------------------------------
Input Format
-----------------------------------------
expenses.csv (must have headers):

city,country_code,local_currency,amount
Bengaluru,IN,INR,1250.50
Berlin,DE,EUR,89.90
San Francisco,US,USD,42.00
Tokyo,JP,JPY,3600

-----------------------------------------
Setup
-----------------------------------------
1. Create & activate venv:
   python -m venv assignment
   assignment\Scripts\activate 

2. Install dependencies:
   pip install fastapi uvicorn python-multipart

-----------------------------------------
Run the app
-----------------------------------------
python main.py

Swagger docs:
   http://127.0.0.1:8001/docs

-----------------------------------------
Usage
-----------------------------------------
1. Go to /docs
2. Find POST /enrich-expenses/
3. Click "Try it out", upload expenses.csv, then "Execute"

Example Response:

{
  "data": [
    {
      "city": "Bengaluru",
      "country_code": "IN",
      "local_currency": "INR",
      "amount_local": 1250.5,
      "fx_rate_to_usd": null,
      "amount_usd": null,
      "latitude": 12.97194,
      "longitude": 77.59369,
      "temperature_c": 23.7,
      "wind_speed_mps": 3.5,
      "retrieved_at": "2025-09-22T04:42:31.474051Z"
    },
    {
      "city": "Berlin",
      "country_code": "DE",
      "local_currency": "EUR",
      "amount_local": 89.9,
      "fx_rate_to_usd": null,
      "amount_usd": null,
      "latitude": 52.52437,
      "longitude": 13.41053,
      "temperature_c": 12.5,
      "wind_speed_mps": 1.8611111111111112,
      "retrieved_at": "2025-09-22T04:42:32.500729Z"
    },
    {
      "city": "San Francisco",
      "country_code": "US",
      "local_currency": "USD",
      "amount_local": 42,
      "fx_rate_to_usd": null,
      "amount_usd": null,
      "latitude": 37.77493,
      "longitude": -122.41942,
      "temperature_c": 16.1,
      "wind_speed_mps": 1.3888888888888888,
      "retrieved_at": "2025-09-22T04:42:33.510504Z"
    },
    {
      "city": "Tokyo",
      "country_code": "JP",
      "local_currency": "JPY",
      "amount_local": 3600,
      "fx_rate_to_usd": null,
      "amount_usd": null,
      "latitude": 35.6895,
      "longitude": 139.69171,
      "temperature_c": 25.6,
      "wind_speed_mps": 1.9166666666666667,
      "retrieved_at": "2025-09-22T04:42:34.515172Z"
    }
  ]
}

# main.py
from fastapi import FastAPI, UploadFile, File, HTTPException
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
import csv, json, time

app = FastAPI()

USER_AGENT = "ExpenseEnricher/1.0"
HTTP_TIMEOUT = 8

def quantize_money(d: Decimal) -> Decimal:
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def geocode(city: str, country_code: str):
    params = {"name": city, "country": country_code, "count": 1}
    url = "https://geocoding-api.open-meteo.com/v1/search?" + urlencode(params)
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=HTTP_TIMEOUT) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    results = data.get("results") or []
    if not results:
        return None, None
    return float(results[0]["latitude"]), float(results[0]["longitude"])

def current_weather(lat: float, lon: float):
    params = {"latitude": lat, "longitude": lon, "current_weather": "true"}
    url = "https://api.open-meteo.com/v1/forecast?" + urlencode(params)
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=HTTP_TIMEOUT) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    cw = data.get("current_weather") or {}
    if "temperature" not in cw:
        return None, None
    return cw["temperature"], float(cw["windspeed"]) / 3.6

def fx_to_usd(local_ccy: str, amount: Decimal):
    params = {"from": local_ccy, "to": "USD", "amount": str(amount)}
    url = "https://api.exchangerate.host/convert?" + urlencode(params)
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=HTTP_TIMEOUT) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    result = data.get("result")
    rate = (data.get("info") or {}).get("rate")
    if result is None or rate is None:
        return None, None
    return Decimal(str(result)), Decimal(str(rate))


@app.post("/enrich-expenses/")
async def enrich_expenses(file: UploadFile = File(...)):
    try:
        content = await file.read()
        text = content.decode("utf-8")
        rows = list(csv.DictReader(text.splitlines()))
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid CSV file")

    enriched = []
    for r in rows:
        try:
            city = r["city"].strip()
            cc = r["country_code"].strip()
            ccy = r["local_currency"].strip()
            amt = Decimal(r["amount"])

            lat, lon = geocode(city, cc)
            temp, wind = (None, None)
            if lat and lon:
                temp, wind = current_weather(lat, lon)

            usd, rate = fx_to_usd(ccy, amt)

            record = {
                "city": city,
                "country_code": cc,
                "local_currency": ccy,
                "amount_local": float(quantize_money(amt)),
                "fx_rate_to_usd": float(rate) if rate else None,
                "amount_usd": float(quantize_money(usd)) if usd else None,
                "latitude": lat,
                "longitude": lon,
                "temperature_c": temp,
                "wind_speed_mps": wind,
                "retrieved_at": datetime.now(timezone.utc).isoformat().replace("+00:00","Z")
            }
            enriched.append(record)
        except Exception as e:
            enriched.append({"error": str(e), "row": r})

    return {"data": enriched}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)

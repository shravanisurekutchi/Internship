from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
import os
import requests
import logging

load_dotenv()   

app = FastAPI()

logging.basicConfig(filename='api.log',level=logging.INFO,format='%(asctime)s - %(levelname)s - %(message)s')

HTTP_TIMEOUT = 8

@app.get("/get_github_user")
def get_github_user(username: str):
    url = f"https://api.github.com/users/{username}"
    resp = requests.get(url)

    if resp.status_code == 404:
        raise HTTPException(status_code=404, detail="GitHub user not found")
    
    if resp.status_code == 403:
        try:
            err = resp.json()
            msg = (err.get("message") or "").lower()
        except Exception:
            msg = resp.text.lower()

        if "rate limit" in msg:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        raise HTTPException(status_code=502, detail=f"GitHub error: {msg}")

    data = resp.json()

    gitHub_result = {
        "login": data.get("login"),
        "name": data.get("name"),
        "public_repos": data.get("public_repos"),
        "followers": data.get("followers"),
        "following": data.get("following"),
    }

    return gitHub_result

@app.get("/get_weather/{city}")
def get_weather(city: str):
    api_key = os.getenv("api_key")
    if not api_key:
        raise HTTPException(status_code=500, detail="API key not found")

    geo_url = "http://api.openweathermap.org/geo/1.0/direct"
    geo_params = {"q": city, "limit": 1, "appid": api_key}

    try:
        geo_resp = requests.get(geo_url, params=geo_params, timeout=HTTP_TIMEOUT)
        geo_resp.raise_for_status()
        geo_list = geo_resp.json()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Geocoding API error: {str(e)}")
    
    if not geo_list:
        raise HTTPException(status_code=404, detail="City not found")

    first = geo_list[0]
    lat, lon = first.get("lat"), first.get("lon")
    city_name = first.get("name") or city

    weather_url = "https://api.openweathermap.org/data/2.5/weather"
    weather_params = {"lat": lat, "lon": lon, "appid": api_key, "units": "metric"}

    try:
        weather_resp = requests.get(weather_url, params=weather_params, timeout=HTTP_TIMEOUT)
        weather_resp.raise_for_status()
        weather = weather_resp.json()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Weather API error: {str(e)}")

    main_block = weather.get("main", {})
    temp_c = main_block.get("temp")
    description = weather.get("weather", [{}])[0].get("description")

    return {
        "city": city_name,
        "temperature": temp_c,
        "weather_description": description,
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0",port=3400,reload=True)



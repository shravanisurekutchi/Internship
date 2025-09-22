Objective:
Build two HTTP GET endpoints in Python using FastAPI that call external APIs and return JSON results.

- /get_github_user → fetches GitHub user info
- /get_weather/{city} → fetches current weather for a city

-----------------------------------------
Setup
-----------------------------------------
1. Create & activate a virtual environment:
   python -m venv assignment
   assignment\Scripts\activate

2. Install dependencies:
   pip install fastapi
   pip install uvicorn
   pip install requests
   pip install python-dotenv

3. (For weather API) get an API key from OpenWeather (https://openweathermap.org/api) 
   and save it in a .env file:
   api_key=api_key

-----------------------------------------
Run the app
-----------------------------------------
python main.py

Server runs at http://127.0.0.1:3400

-----------------------------------------
Usage
-----------------------------------------
Swagger UI (interactive docs):
   http://127.0.0.1:3400/docs

1. GitHub user endpoint
   GET /get_github_user?username=shravanisurekutchi

   Example Response:
   {
     "login": "shravanisurekutchi",
      "name": null,
      "public_repos": 1,
      "followers": 0,
      "following": 0
   }

2. Weather endpoint
   GET /get_weather/Fairfax

   Example Response:
   {
      "city": "Fairfax",
      "temperature": 18.39,
      "weather_description": "broken clouds"
   }
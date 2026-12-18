
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import requests

app = FastAPI(title="ClearAir AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def home():
    return {"message": "ClearAir AI Backend is running!"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/air-quality")
def air_quality(city: str = "Hyderabad"):
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"

    geo_response = requests.get(
        geo_url,
        params={
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json"
        },
        timeout=15
    )
    geo_response.raise_for_status()
    geo = geo_response.json()

    if not geo.get("results"):
        return {"error": "City not found"}

    place = geo["results"][0]
    lat = place["latitude"]
    lon = place["longitude"]

    air_response = requests.get(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "us_aqi,pm2_5,pm10,ozone",
            "timezone": "auto"
        },
        timeout=15
    )
    air_response.raise_for_status()
    air_data = air_response.json()
    air = air_data.get("current", {})

    if air.get("us_aqi") is None:
        return {"error": "AQI data unavailable"}

    aqi = air["us_aqi"]

    if aqi <= 50:
        category = "Good"
        advice = "Outdoor activities are generally suitable."
    elif aqi <= 100:
        category = "Moderate"
        advice = "Most people can enjoy outdoor activities."
    elif aqi <= 150:
        category = "Unhealthy for Sensitive Groups"
        advice = "Sensitive individuals should reduce prolonged outdoor activity."
    elif aqi <= 200:
        category = "Unhealthy"
        advice = "Reduce outdoor activities and consider staying indoors."
    elif aqi <= 300:
        category = "Very Unhealthy"
        advice = "Avoid outdoor activities."
    else:
        category = "Hazardous"
        advice = "Stay indoors and follow official health guidance."

    weather_response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
            "timezone": "auto"
        },
        timeout=15
    )
    weather_response.raise_for_status()
    weather_data = weather_response.json()
    weather = weather_data.get("current", {})

    return {
        "city": place["name"],
        "country": place.get("country"),
        "aqi": aqi,
        "category": category,
        "pm2_5": air.get("pm2_5"),
        "pm10": air.get("pm10"),
        "ozone": air.get("ozone"),
        "advice": advice,
        "weather": {
            "temperature": weather.get("temperature_2m"),
            "feels_like": weather.get("apparent_temperature"),
            "humidity": weather.get("relative_humidity_2m"),
            "wind_speed": weather.get("wind_speed_10m"),
            "weather_code": weather.get("weather_code"),
            "time": weather.get("time")
        },
        "source": "Open-Meteo Air Quality and Weather APIs"
    }

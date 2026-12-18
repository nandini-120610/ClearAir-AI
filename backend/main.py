
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
import time
import threading

app = FastAPI(title="ClearAir AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Cache storage
city_cache = {}
result_cache = {}

cache_lock = threading.Lock()

CACHE_DURATION = 600
CITY_CACHE_DURATION = 86400


@app.get("/")
def home():
    return {"message": "ClearAir AI Backend is running!"}


@app.get("/health")
def health():
    return {"status": "healthy"}


def get_city_coordinates(city):
    key = city.lower().strip()
    now = time.time()

    with cache_lock:
        cached = city_cache.get(key)

        if cached and now - cached["time"] < CITY_CACHE_DURATION:
            return cached["data"]

    response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json"
        },
        timeout=15
    )

    response.raise_for_status()
    data = response.json()

    if not data.get("results"):
        raise HTTPException(
            status_code=404,
            detail="City not found. Please enter a valid city name."
        )

    place = data["results"][0]

    with cache_lock:
        city_cache[key] = {
            "time": now,
            "data": place
        }

    return place


@app.get("/air-quality")
def air_quality(city: str = "Hyderabad"):

    city = city.strip()

    if not city:
        raise HTTPException(
            status_code=400,
            detail="Please enter a city name."
        )

    key = city.lower()
    now = time.time()

    # Return fresh cached result if available
    with cache_lock:
        cached = result_cache.get(key)

        if cached and now - cached["time"] < CACHE_DURATION:
            return cached["data"]

    try:
        place = get_city_coordinates(city)

        lat = place["latitude"]
        lon = place["longitude"]

        # Fetch air quality
        air_response = requests.get(
            "https://air-quality-api.open-meteo.com/v1/air-quality",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "us_aqi,pm2_5,pm10,ozone",
                "timezone": "auto"
            },
            timeout=20
        )

        air_response.raise_for_status()
        air_data = air_response.json()
        air = air_data.get("current", {})

        if air.get("us_aqi") is None:
            raise HTTPException(
                status_code=503,
                detail="Air quality information is temporarily unavailable."
            )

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

        # Fetch weather
        weather_response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": (
                    "temperature_2m,relative_humidity_2m,"
                    "apparent_temperature,weather_code,wind_speed_10m"
                ),
                "timezone": "auto"
            },
            timeout=20
        )

        weather_response.raise_for_status()
        weather_data = weather_response.json()
        weather = weather_data.get("current", {})

        result = {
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

        # Save successful response
        with cache_lock:
            result_cache[key] = {
                "time": time.time(),
                "data": result
            }

        return result

    except HTTPException:
        raise

    except requests.exceptions.RequestException as error:

        # If API fails, use previously cached data if available
        with cache_lock:
            cached = result_cache.get(key)

        if cached:
            return cached["data"]

        status_code = getattr(
            getattr(error, "response", None),
            "status_code",
            None
        )

        if status_code == 429:
            message = (
                "Open-Meteo is temporarily limiting requests. "
                "Please try again later."
            )
        else:
            message = (
                "Unable to retrieve air quality or weather data "
                "right now. Please try again later."
            )

        raise HTTPException(
            status_code=503,
            detail=message
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected backend error occurred."
        )

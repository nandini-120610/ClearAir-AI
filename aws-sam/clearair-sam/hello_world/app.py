
import json
import urllib.request
import urllib.parse


def get_data(url, params):
    full_url = url + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        full_url,
        headers={"User-Agent": "ClearAir-AI"}
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode())


def lambda_handler(event, context):
    params = event.get("queryStringParameters") or {}

    city = params.get("city", "Hyderabad")

    try:
        geo = get_data(
            "https://geocoding-api.open-meteo.com/v1/search",
            {
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json"
            }
        )

        if not geo.get("results"):
            return {
                "statusCode": 404,
                "body": json.dumps({"error": "City not found"})
            }

        place = geo["results"][0]
        lat = place["latitude"]
        lon = place["longitude"]

        air_data = get_data(
            "https://air-quality-api.open-meteo.com/v1/air-quality",
            {
                "latitude": lat,
                "longitude": lon,
                "current": "us_aqi,pm2_5,pm10,ozone",
                "timezone": "auto"
            }
        )

        air = air_data.get("current", {})
        aqi = air.get("us_aqi")

        if aqi is None:
            raise ValueError("AQI data unavailable")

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

        weather_data = get_data(
            "https://api.open-meteo.com/v1/forecast",
            {
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
                "timezone": "auto"
            }
        )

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
            "source": "Open-Meteo Air Quality and Weather APIs",
            "aws_service": "AWS Lambda"
        }

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps(result)
        }

    except Exception as error:
        return {
            "statusCode": 502,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({"error": str(error)})
        }

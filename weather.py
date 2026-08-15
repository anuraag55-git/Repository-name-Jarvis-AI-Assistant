import requests


# ============================================================
# GEOCODE CITY
# ============================================================

def get_coordinates(city):

    try:

        url = "https://geocoding-api.open-meteo.com/v1/search"

        params = {
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json"
        }

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        results = data.get("results")

        if not results:

            return None

        location = results[0]

        return (
            location["latitude"],
            location["longitude"],
            location["name"],
            location.get("country", "")
        )

    except Exception as e:

        print(
            "Geocoding Error:",
            e
        )

        return None


# ============================================================
# WEATHER DESCRIPTION
# ============================================================

def weather_description(code):

    descriptions = {

        0: "clear sky",

        1: "mainly clear",
        2: "partly cloudy",
        3: "overcast",

        45: "foggy",
        48: "foggy",

        51: "light drizzle",
        53: "moderate drizzle",
        55: "heavy drizzle",

        61: "light rain",
        63: "moderate rain",
        65: "heavy rain",

        71: "light snow",
        73: "moderate snow",
        75: "heavy snow",

        80: "light rain showers",
        81: "moderate rain showers",
        82: "heavy rain showers",

        95: "thunderstorm",
        96: "thunderstorm with hail",
        99: "thunderstorm with heavy hail",
    }

    return descriptions.get(
        code,
        "unknown conditions"
    )


# ============================================================
# GET WEATHER
# ============================================================

def get_weather(city):

    city = city.strip()

    if not city:

        return (
            "Please tell me which city "
            "you want the weather for."
        )

    location = get_coordinates(city)

    if not location:

        return (
            f"I couldn't find the city {city}."
        )

    latitude, longitude, name, country = location

    try:

        url = (
            "https://api.open-meteo.com/v1/forecast"
        )

        params = {

            "latitude": latitude,

            "longitude": longitude,

            "current": (
                "temperature_2m,"
                "relative_humidity_2m,"
                "apparent_temperature,"
                "weather_code,"
                "wind_speed_10m"
            ),

            "daily": (
                "temperature_2m_max,"
                "temperature_2m_min,"
                "precipitation_probability_max"
            ),

            "timezone": "auto",

            "forecast_days": 1,
        }

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        current = data["current"]

        daily = data["daily"]

        temperature = current[
            "temperature_2m"
        ]

        feels_like = current[
            "apparent_temperature"
        ]

        humidity = current[
            "relative_humidity_2m"
        ]

        wind = current[
            "wind_speed_10m"
        ]

        weather_code = current[
            "weather_code"
        ]

        description = weather_description(
            weather_code
        )

        max_temp = daily[
            "temperature_2m_max"
        ][0]

        min_temp = daily[
            "temperature_2m_min"
        ][0]

        rain_probability = daily[
            "precipitation_probability_max"
        ][0]

        return (
            f"In {name}, {country}, "
            f"the weather is {description}. "
            f"It is {temperature} degrees Celsius, "
            f"feels like {feels_like} degrees. "
            f"Humidity is {humidity} percent. "
            f"Wind speed is {wind} kilometers per hour. "
            f"Today's high is {max_temp} degrees "
            f"and the low is {min_temp} degrees. "
            f"Rain probability is {rain_probability} percent."
        )

    except Exception as e:

        print(
            "Weather Error:",
            e
        )

        return (
            "I couldn't get the weather right now."
        )
import requests
from config.config import API_KEY, BASE_URL, REQUEST_TIMEOUT, MAX_RETRIES


def fetch_weather(city):
    if not API_KEY:
        raise RuntimeError("OPENWEATHER_API_KEY is not set. Add it to your .env file.")

    params = {"q": city, "appid": API_KEY, "units": "metric"}
    last_error = None

    for _ in range(MAX_RETRIES):
        try:
            response = requests.get(BASE_URL, params=params, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            last_error = error

    raise RuntimeError(f"Failed to fetch weather for {city}: {last_error}")
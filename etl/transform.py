from config.config import MIN_TEMP, MAX_TEMP


def transform_weather(raw_weather):
    temperature = float(raw_weather["main"]["temp"])
    if temperature < MIN_TEMP or temperature > MAX_TEMP:
        raise ValueError(f"Temperature out of range: {temperature}")

    weather_info = raw_weather.get("weather", [{}])[0]

    return {
        "city": raw_weather.get("name", ""),
        "country": raw_weather.get("sys", {}).get("country", ""),
        "main": weather_info.get("main", ""),
        "description": weather_info.get("description", ""),
        "temperature": temperature,
        "feels_like": float(raw_weather["main"].get("feels_like", temperature)),
        "humidity": int(raw_weather["main"].get("humidity", 0)),
        "pressure": int(raw_weather["main"].get("pressure", 0)),
        "wind_speed": float(raw_weather.get("wind", {}).get("speed", 0)),
    }
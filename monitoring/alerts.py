from config.config import HIGH_TEMP_ALERT, LOW_TEMP_ALERT, HIGH_HUMIDITY_ALERT


def check_alerts(weather):
    temperature = weather["temperature"]
    humidity = weather.get("humidity", 0)
    city = weather.get("city", "Unknown")

    if temperature >= HIGH_TEMP_ALERT:
        print(f"ALERT: High temperature in {city}: {temperature}°C")
    elif temperature <= LOW_TEMP_ALERT:
        print(f"ALERT: Low temperature in {city}: {temperature}°C")

    if humidity >= HIGH_HUMIDITY_ALERT:
        print(f"ALERT: High humidity in {city}: {humidity}%")
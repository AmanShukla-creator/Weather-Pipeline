import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")
DATABASE_PATH = os.getenv("DATABASE_PATH", "weather.db")

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
REQUEST_TIMEOUT = 10
MAX_RETRIES = 3

CITIES = ["Lucknow", "Delhi"]

MIN_TEMP = -100
MAX_TEMP = 100
HIGH_TEMP_ALERT = 40
LOW_TEMP_ALERT = 0
HIGH_HUMIDITY_ALERT = 75

SCHEDULE_INTERVAL_MINUTES = 60

LOG_FILE = "pipeline.log"
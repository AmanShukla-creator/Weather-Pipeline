from database.db import get_connection
from etl.extract import fetch_weather
from etl.transform import transform_weather
from etl.load import load_to_db
from monitoring.logger import get_logger
from monitoring.alerts import check_alerts

logger = get_logger()


def run_pipeline(city):
    try:
        raw = fetch_weather(city)
        cleaned = transform_weather(raw)

        conn = get_connection()
        load_to_db(conn, cleaned)
        conn.close()

        check_alerts(cleaned)
        logger.info(f"Success for {city}")
        return True
    except Exception as error:
        logger.error(f"Pipeline failed for {city}: {error}")
        return False
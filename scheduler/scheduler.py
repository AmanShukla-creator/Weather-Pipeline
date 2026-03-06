import time
from datetime import datetime

from etl.pipeline import run_pipeline
from config.config import CITIES, SCHEDULE_INTERVAL_MINUTES
from reports.report_generator import generate_system_dashboard


def start_scheduler():
    interval_seconds = max(int(SCHEDULE_INTERVAL_MINUTES * 60), 1)
    next_run_by_city = {city: time.time() for city in CITIES}

    while True:
        now = time.time()
        attempted = 0
        successes = 0
        for city in CITIES:
            if now >= next_run_by_city[city]:
                attempted += 1
                if run_pipeline(city=city):
                    successes += 1
                next_run_by_city[city] = now + interval_seconds

        if attempted:
            status = "Successful" if successes == attempted else "Completed with errors"
            next_run = datetime.fromtimestamp(min(next_run_by_city.values()))
            print()
            print(
                generate_system_dashboard(
                    status=status,
                    records_processed=successes,
                    last_run=datetime.now(),
                    next_run=next_run,
                )
            )
        time.sleep(30)
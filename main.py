import argparse
from datetime import datetime, timedelta

from config.config import CITIES
from database.db import initialize_database
from etl.pipeline import run_pipeline
from monitoring.logger import get_logger
from reports.report_generator import generate_system_dashboard
from scheduler.scheduler import start_scheduler


def run_once(logger, city=None):
    target_cities = [city] if city else CITIES
    total = len(target_cities)
    success_count = 0

    for index, city_name in enumerate(target_cities, start=1):
        logger.info(f"[{index}/{total}] Running pipeline for {city_name}...")
        if run_pipeline(city=city_name):
            success_count += 1
        logger.info(f"[{index}/{total}] Finished pipeline for {city_name}.")

    return total, success_count

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--schedule",
        action="store_true",
        help="Run continuously using the scheduler.",
    )
    parser.add_argument(
        "--city",
        type=str,
        help="Run only one city in one-cycle mode.",
    )
    args = parser.parse_args()

    logger = get_logger()
    initialize_database()

    if args.city and args.city not in CITIES:
        logger.error(f"Invalid --city '{args.city}'. Valid options: {', '.join(CITIES)}")
        raise SystemExit(2)

    if args.schedule:
        logger.info("Starting scheduler mode. Press Ctrl+C to stop.")
        try:
            start_scheduler()
        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user.")
    else:
        logger.info("Running one pipeline cycle.")
        total, success_count = run_once(logger=logger, city=args.city)
        status = "Successful" if success_count == total else "Completed with errors"
        dashboard = generate_system_dashboard(
            status=status,
            records_processed=success_count,
            last_run=datetime.now(),
            next_run=datetime.now() + timedelta(hours=1),
        )
        print()
        print(dashboard)
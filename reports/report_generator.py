from datetime import datetime
from pathlib import Path

from config.config import CITIES, HIGH_HUMIDITY_ALERT, HIGH_TEMP_ALERT, LOG_FILE
from database.db import get_connection


def _format_timestamp(value):
    if not value:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    return str(value)


def _find_last_error():
    log_path = Path(LOG_FILE)
    if not log_path.exists():
        return "None"

    last_error = "None"
    with log_path.open("r", encoding="utf-8") as log_file:
        for line in log_file:
            if " - ERROR - " in line:
                last_error = line.strip()

    return last_error


def _get_latest_weather(limit=5):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            l.city_name,
            w.temperature,
            w.humidity,
            COALESCE(wc.description, 'Unknown')
        FROM weather_data w
        JOIN locations l ON w.location_id = l.id
        LEFT JOIN weather_conditions wc ON w.condition_id = wc.id
        WHERE w.id IN (
            SELECT MAX(id)
            FROM weather_data
            GROUP BY location_id
        )
        ORDER BY l.city_name
        LIMIT ?
        """,
        (limit,),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def _get_database_stats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM weather_data")
    total_records = int(cursor.fetchone()[0])

    cursor.execute("SELECT COUNT(*) FROM locations")
    cities_tracked = int(cursor.fetchone()[0])

    conn.close()

    configured_cities = max(len(CITIES), 1)
    data_coverage = min((cities_tracked / configured_cities) * 100.0, 100.0)
    return total_records, cities_tracked, data_coverage


def _build_alerts(latest_weather):
    alerts = []

    for city_name, temperature, humidity, _ in latest_weather:
        if temperature is not None and float(temperature) > float(HIGH_TEMP_ALERT):
            alerts.append(
                f"• High temperature alert: {city_name} ({float(temperature):.1f}°C > {HIGH_TEMP_ALERT}°C threshold)"
            )
        if humidity is not None and int(humidity) > int(HIGH_HUMIDITY_ALERT):
            alerts.append(
                f"• High humidity alert: {city_name} ({int(humidity)}% > {HIGH_HUMIDITY_ALERT}% threshold)"
            )

    return alerts


def generate_system_dashboard(
    status="Successful",
    records_processed=0,
    last_run=None,
    next_run=None,
):
    latest_weather = _get_latest_weather(limit=5)
    total_records, cities_tracked, data_coverage = _get_database_stats()
    alerts = _build_alerts(latest_weather)
    last_error = _find_last_error()

    lines = [
        "WEATHER DATA PIPELINE SYSTEM",
        "=============================",
        "",
        "📊 SYSTEM STATUS: RUNNING",
        f"⏰ Last Run: {_format_timestamp(last_run)}",
        f"✅ Status: {status}",
        f"📈 Records Processed: {int(records_processed)} cities",
        "",
        "🌤️ CURRENT WEATHER SNAPSHOT:",
        "---------------------------------",
    ]

    if latest_weather:
        for city_name, temperature, humidity, description in latest_weather:
            weather_line = (
                f"📍 {city_name}: {float(temperature):.1f}°C, {int(humidity)}% humidity, "
                f"{str(description).capitalize()}"
            )
            lines.append(weather_line)
    else:
        lines.append("No weather data available yet.")

    lines.extend(["", "📅 TODAY'S ALERTS:"])
    if alerts:
        lines.extend(alerts)
    else:
        lines.append("• None")

    lines.extend(
        [
            "",
            "📊 DATABASE STATISTICS:",
            f"• Total records: {total_records:,}",
            f"• Cities tracked: {cities_tracked}",
            f"• Data coverage: {data_coverage:.1f}%",
            f"• Last error: {last_error}",
            "",
            f"🔄 NEXT SCHEDULED RUN: {_format_timestamp(next_run) if next_run else 'Not scheduled'}",
        ]
    )

    return "\n".join(lines)

# Weather Data Pipeline System

A modular Python ETL pipeline that collects weather data from OpenWeather, validates and stores it in SQLite, evaluates alerts, and prints an operational dashboard summary for each run.

## Overview

This project is designed as a lightweight, production-style data pipeline with clear separation of concerns:

- `extract`: fetches weather data from the OpenWeather API
- `transform`: validates and normalizes API payloads
- `load`: persists normalized records into SQLite
- `monitoring`: handles alerts and structured logging
- `reports`: generates a terminal-friendly system dashboard
- `scheduler`: runs periodic pipeline cycles

The system can run in two modes:

- One-cycle mode: process all configured cities once
- Scheduler mode: run continuously at a configured interval

## Features

- API extraction with retry logic and request timeout
- Data quality check for temperature range
- Relational SQLite schema with normalization (`locations`, `weather_conditions`, `weather_data`)
- Configurable temperature and humidity alert thresholds
- File and console logging
- Professional dashboard output containing:
  - System status and run metadata
  - Current weather snapshot
  - Alert summary
  - Database statistics
  - Last error details (from log)

## Tech Stack

- Python 3.11+
- SQLite
- OpenWeather API
- `requests`
- `python-dotenv`

## Project Structure

```text
Weather-Pipeline/
|-- main.py
|-- requirements.txt
|-- config/
|   `-- config.py
|-- database/
|   |-- db.py
|   `-- schema.sql
|-- etl/
|   |-- extract.py
|   |-- transform.py
|   |-- load.py
|   `-- pipeline.py
|-- monitoring/
|   |-- alerts.py
|   `-- logger.py
|-- reports/
|   `-- report_generator.py
`-- scheduler/
  `-- scheduler.py
```

## Data Flow

1. `main.py` initializes database schema.
2. For each target city, `etl.pipeline.run_pipeline(city)` is executed.
3. `etl.extract.fetch_weather` retrieves live weather data.
4. `etl.transform.transform_weather` validates and standardizes fields.
5. `etl.load.load_to_db` inserts/links normalized records.
6. `monitoring.alerts.check_alerts` prints threshold-based warnings.
7. `reports.report_generator.generate_system_dashboard` prints run summary.

## Database Schema

### `locations`

- `id` (PK)
- `city_name`
- `country`
- Unique on (`city_name`, `country`)

### `weather_conditions`

- `id` (PK)
- `main`
- `description`
- Unique on (`main`, `description`)

### `weather_data`

- `id` (PK)
- `location_id` (FK -> `locations.id`)
- `condition_id` (FK -> `weather_conditions.id`)
- `temperature`, `feels_like`, `humidity`, `pressure`, `wind_speed`
- `recorded_at` (defaults to current timestamp)

## Setup

### 1. Clone repository

```bash
git clone <your-repo-url>
cd Weather-Pipeline
```

### 2. Create and activate virtual environment

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Windows (cmd):

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

Linux/macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
OPENWEATHER_API_KEY=your_openweather_api_key_here
DATABASE_PATH=weather.db
```

`DATABASE_PATH` is optional. If omitted, `weather.db` in project root is used.

## Configuration

All runtime settings are in `config/config.py`.

Key options:

- `CITIES`: list of cities to process
- `REQUEST_TIMEOUT`: API timeout (seconds)
- `MAX_RETRIES`: API retry attempts
- `MIN_TEMP`, `MAX_TEMP`: validation bounds
- `HIGH_TEMP_ALERT`, `LOW_TEMP_ALERT`: temperature alert thresholds
- `HIGH_HUMIDITY_ALERT`: humidity alert threshold
- `SCHEDULE_INTERVAL_MINUTES`: scheduler interval
- `LOG_FILE`: log output file path

## Running the Pipeline

### One-cycle mode (all configured cities)

```bash
python main.py
```

### One-cycle mode (single city)

```bash
python main.py --city Delhi
```

### Continuous scheduler mode

```bash
python main.py --schedule
```

Stop scheduler mode with `Ctrl+C`.

## Example Dashboard Output

```text
WEATHER DATA PIPELINE SYSTEM
=============================

SYSTEM STATUS: RUNNING
Last Run: 2026-03-06 12:14:16
Status: Successful
Records Processed: 2 cities

CURRENT WEATHER SNAPSHOT:
---------------------------------
- Delhi: 33.2C, 12% humidity, Clear sky
- Lucknow: 33.5C, 12% humidity, Clear sky

TODAY'S ALERTS:
- None

DATABASE STATISTICS:
- Total records: 24
- Cities tracked: 2
- Data coverage: 100.0%
- Last error: None

NEXT SCHEDULED RUN: 2026-03-06 13:14:16
```

Note: Actual output includes symbols and reflects live API data.

## Logging and Monitoring

- Logs are written to console and `pipeline.log`.
- Pipeline failures are captured as `ERROR` log entries.
- The dashboard extracts the latest error line from the log to show operational health.

## Error Handling

The pipeline handles common failure conditions:

- Missing API key (`OPENWEATHER_API_KEY`)
- Network/API request failures with retries
- Out-of-range temperatures rejected in transform step
- Per-city pipeline errors do not crash the whole run

## Troubleshooting

### `OPENWEATHER_API_KEY is not set`

- Ensure `.env` exists in project root.
- Confirm variable name is exactly `OPENWEATHER_API_KEY`.

### `401 Unauthorized` from API

- Verify API key validity.
- Confirm key is activated in your OpenWeather account.

### `Invalid --city` error

- Use a city defined in `config/config.py` under `CITIES`.

### No dashboard weather rows shown

- Ensure at least one successful run inserted data into `weather_data`.

## Development Notes

- Use `database/schema.sql` for schema changes.
- Keep transformation and load keys aligned (`main`, `description`, etc.).
- If you add new metrics, update both ETL and dashboard generator.

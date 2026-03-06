def load_to_db(conn, weather):
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT OR IGNORE INTO locations (city_name, country)
        VALUES (?, ?)
        """,
        (weather["city"], weather["country"]),
    )
    cursor.execute(
        """
        SELECT id FROM locations WHERE city_name = ? AND country = ?
        """,
        (weather["city"], weather["country"]),
    )
    location_id = cursor.fetchone()[0]

    cursor.execute(
        """
        INSERT OR IGNORE INTO weather_conditions (main, description)
        VALUES (?, ?)
        """,
        (weather["main"], weather["description"]),
    )
    cursor.execute(
        """
        SELECT id FROM weather_conditions WHERE main = ? AND description = ?
        """,
        (weather["main"], weather["description"]),
    )
    condition_id = cursor.fetchone()[0]

    cursor.execute(
        """
        INSERT INTO weather_data (
            location_id, condition_id, temperature, feels_like,
            humidity, pressure, wind_speed
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            location_id,
            condition_id,
            weather["temperature"],
            weather["feels_like"],
            weather["humidity"],
            weather["pressure"],
            weather["wind_speed"],
        ),
    )

    conn.commit()
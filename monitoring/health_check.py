from database.db import get_connection


def health_check():
    try:
        conn = get_connection()
        conn.execute("SELECT 1")
        conn.close()
        return "Healthy"
    except Exception:
        return "Database Down"
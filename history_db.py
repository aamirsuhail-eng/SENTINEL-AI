import sqlite3

DB_NAME = "sentinel_history.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scan_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scan_time TEXT,
            message TEXT,
            score INTEGER,
            verdict TEXT,
            level TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_scan(scan):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO scan_history (scan_time, message, score, verdict, level)
        VALUES (?, ?, ?, ?, ?)
    """, (
        scan["time"],
        scan["message"],
        scan["score"],
        scan["verdict"],
        scan["level"]
    ))

    conn.commit()
    conn.close()


def get_scans():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT scan_time, message, score, verdict, level
        FROM scan_history
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "time": row[0],
            "message": row[1],
            "score": row[2],
            "verdict": row[3],
            "level": row[4]
        }
        for row in rows
    ]


def clear_scans():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM scan_history")
    conn.commit()
    conn.close()
import json
import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).with_name("clouds.sqlite3")


def save_cloud(filename, points, stats):
    with closing(sqlite3.connect(DB_PATH)) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS clouds (
                id INTEGER PRIMARY KEY,
                filename TEXT NOT NULL,
                valid_points INTEGER NOT NULL,
                skipped_lines INTEGER NOT NULL,
                bounding_box TEXT NOT NULL,
                centroid TEXT NOT NULL,
                points TEXT NOT NULL
            )
        """)
        cursor = db.execute(
            """
            INSERT INTO clouds (
                filename, valid_points, skipped_lines, bounding_box, centroid, points
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                filename,
                stats["valid_points"],
                stats["skipped_lines"],
                json.dumps(stats["bounding_box"]),
                json.dumps(stats["centroid"]),
                json.dumps(points),
            ),
        )
        db.commit()
        return cursor.lastrowid

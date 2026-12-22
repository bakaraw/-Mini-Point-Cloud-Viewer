import json
import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).with_name("clouds.sqlite3")


def init_db():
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


def save_cloud(filename, points, stats):
    with closing(sqlite3.connect(DB_PATH)) as db:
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

def cloud_summary(row):
    return {
        "id": row["id"],
        "filename": row["filename"],
        "valid_points": row["valid_points"],
        "skipped_lines": row["skipped_lines"],
        "bounding_box": json.loads(row["bounding_box"]),
        "centroid": json.loads(row["centroid"]),
    }


def load_clouds():
    with closing(sqlite3.connect(DB_PATH)) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute("""
            SELECT id, filename, valid_points, skipped_lines, bounding_box, centroid
            FROM clouds
            ORDER BY id DESC
        """).fetchall()
    return [cloud_summary(row) for row in rows]


def load_cloud(cloud_id):
    with closing(sqlite3.connect(DB_PATH)) as db:
        db.row_factory = sqlite3.Row
        row = db.execute("SELECT * FROM clouds WHERE id = ?", (cloud_id,)).fetchone()

    if row is None:
        return None

    cloud = cloud_summary(row)
    cloud["points"] = json.loads(row["points"])
    return cloud

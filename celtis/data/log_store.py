import json
from datetime import datetime


class LogStore:
    def __init__(self, db):
        self.db = db
        self._ensure_table()

    def _ensure_table(self):
        """Create test_log if it doesn't exist yet."""
        try:
            self.db.execute(
                """CREATE TABLE IF NOT EXISTS test_log (
                       id        INTEGER PRIMARY KEY AUTOINCREMENT,
                       stored_at TEXT NOT NULL,
                       category  TEXT NOT NULL,
                       label     TEXT,
                       data_json TEXT NOT NULL
                   )"""
            )
            self.db.commit()
        except Exception as e:
            print(f"[LogStore] could not create test_log: {e}")

    def save(self, category, label, data):
        """Insert one record. ``data`` should be a dict — json.dumps() is
        applied here, so do NOT pass a pre-serialized string."""
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.db.execute(
            "INSERT INTO test_log (stored_at, category, label, data_json) "
            "VALUES (?,?,?,?)",
            (ts, category, label, json.dumps(data)),
        )
        self.db.commit()
        return ts

    def load(self, category, limit=100):
        try:
            self.db.execute(
                "SELECT id, stored_at, label, data_json FROM test_log "
                "WHERE category=? ORDER BY stored_at DESC LIMIT ?",
                (category, limit),
            )
            return self.db.fetchall()
        except Exception as e:
            print(f"[LogStore] load failed for {category!r}: {e}")
            return []

    def delete(self, rid):
        self.db.execute("DELETE FROM test_log WHERE id=?", (rid,))
        self.db.commit()

    def delete_all(self, category):
        self.db.execute("DELETE FROM test_log WHERE category=?", (category,))
        self.db.commit()
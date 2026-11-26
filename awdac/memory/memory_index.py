import json
import sqlite3
from contextlib import closing
from pathlib import Path


class Memory:
    def __init__(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with closing(sqlite3.connect(path)) as connection, connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS records (task TEXT, kind TEXT, id TEXT, body TEXT, PRIMARY KEY(task, kind, id))"
            )

    def write(self, task, identifier, records):
        rows = [
            (task, kind, identifier, json.dumps(body, allow_nan=False))
            for kind, body in records
        ]
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.executemany(
                "INSERT OR REPLACE INTO records VALUES (?, ?, ?, ?)", rows
            )

    def recent(self, task, kind, limit=10):
        with closing(sqlite3.connect(self.path)) as connection:
            rows = connection.execute(
                "SELECT body FROM records WHERE task=? AND kind=? ORDER BY rowid DESC LIMIT ?",
                (task, kind, limit),
            )
            return [json.loads(body) for (body,) in rows]

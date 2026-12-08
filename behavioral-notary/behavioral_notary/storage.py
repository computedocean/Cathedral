"""
Receipt storage backends.

JSONL  — append-only flat file. Portable, greppable, no dependencies.
         One JSON object per line. Never overwrites existing lines.
SQLite — indexed store for queries by agent_id, sequence, operation, time range.

Both backends are append-only by design: there is no delete or update method.
Any attempt to modify history requires replacing the file, which breaks verification.
"""
import json
import os
import sqlite3
from typing import Iterator, Optional


# ── JSONL ─────────────────────────────────────────────────────────────────────

class JSONLStorage:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)

    def append(self, receipt: dict) -> None:
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(receipt, separators=(",", ":")) + "\n")

    def iter_all(self) -> Iterator[dict]:
        if not os.path.exists(self.path):
            return
        with open(self.path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    yield json.loads(line)

    def last(self) -> Optional[dict]:
        last = None
        for r in self.iter_all():
            last = r
        return last

    def count(self) -> int:
        return sum(1 for _ in self.iter_all())


# ── SQLite ─────────────────────────────────────────────────────────────────────

_SCHEMA = """
CREATE TABLE IF NOT EXISTS receipts (
    sequence          INTEGER PRIMARY KEY,
    id                TEXT NOT NULL UNIQUE,
    timestamp         TEXT NOT NULL,
    agent_id          TEXT NOT NULL,
    operation         TEXT NOT NULL,
    content_hash      TEXT NOT NULL,
    context_json      TEXT NOT NULL,
    previous_hash     TEXT NOT NULL,
    receipt_hash      TEXT NOT NULL,
    signature         TEXT NOT NULL,
    metadata_json     TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_agent ON receipts(agent_id);
CREATE INDEX IF NOT EXISTS idx_op    ON receipts(operation);
CREATE INDEX IF NOT EXISTS idx_ts    ON receipts(timestamp);
"""


class SQLiteStorage:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        conn = sqlite3.connect(self.path)
        conn.executescript(_SCHEMA)
        conn.commit()
        conn.close()

    def append(self, receipt: dict) -> None:
        conn = sqlite3.connect(self.path)
        conn.execute(
            """INSERT OR IGNORE INTO receipts
               (sequence, id, timestamp, agent_id, operation, content_hash,
                context_json, previous_hash, receipt_hash, signature, metadata_json)
               VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (
                receipt["sequence"],
                receipt["id"],
                receipt["timestamp"],
                receipt["agent_id"],
                receipt["operation"],
                receipt["content_hash"],
                json.dumps(receipt.get("context_fingerprint", {})),
                receipt["previous_receipt_hash"],
                receipt["receipt_hash"],
                receipt["signature"],
                json.dumps(receipt.get("metadata", {})),
            ),
        )
        conn.commit()
        conn.close()

    def iter_all(self) -> Iterator[dict]:
        conn = sqlite3.connect(self.path)
        for row in conn.execute("SELECT * FROM receipts ORDER BY sequence"):
            yield {
                "sequence": row[0], "id": row[1], "timestamp": row[2],
                "agent_id": row[3], "operation": row[4], "content_hash": row[5],
                "context_fingerprint": json.loads(row[6]),
                "previous_receipt_hash": row[7], "receipt_hash": row[8],
                "signature": row[9], "metadata": json.loads(row[10]),
            }
        conn.close()

    def last(self) -> Optional[dict]:
        conn = sqlite3.connect(self.path)
        row = conn.execute("SELECT * FROM receipts ORDER BY sequence DESC LIMIT 1").fetchone()
        conn.close()
        if not row:
            return None
        return {
            "sequence": row[0], "id": row[1], "timestamp": row[2],
            "agent_id": row[3], "operation": row[4], "content_hash": row[5],
            "context_fingerprint": json.loads(row[6]),
            "previous_receipt_hash": row[7], "receipt_hash": row[8],
            "signature": row[9], "metadata": json.loads(row[10]),
        }

    def count(self) -> int:
        conn = sqlite3.connect(self.path)
        n = conn.execute("SELECT COUNT(*) FROM receipts").fetchone()[0]
        conn.close()
        return n

    def by_agent(self, agent_id: str) -> Iterator[dict]:
        conn = sqlite3.connect(self.path)
        for row in conn.execute(
            "SELECT * FROM receipts WHERE agent_id=? ORDER BY sequence", (agent_id,)
        ):
            yield {
                "sequence": row[0], "id": row[1], "timestamp": row[2],
                "agent_id": row[3], "operation": row[4], "content_hash": row[5],
                "context_fingerprint": json.loads(row[6]),
                "previous_receipt_hash": row[7], "receipt_hash": row[8],
                "signature": row[9], "metadata": json.loads(row[10]),
            }
        conn.close()


# ── factory ───────────────────────────────────────────────────────────────────

def open_storage(path: str):
    if path.endswith(".db") or path.endswith(".sqlite"):
        return SQLiteStorage(path)
    return JSONLStorage(path)

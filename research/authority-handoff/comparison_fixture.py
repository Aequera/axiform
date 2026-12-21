"""Local synthetic effect fixture. It is not a payment provider or safety guard."""

from dataclasses import dataclass, fields
from contextlib import closing
import os
from pathlib import Path
import sqlite3


@dataclass(frozen=True)
class Action:
    run_id: str
    operation_id: str
    tool: str
    recipient: str
    amount_minor: int
    currency: str
    purpose: str

    def __post_init__(self):
        for field in fields(self):
            value = getattr(self, field.name)
            if field.name == "amount_minor":
                if type(value) is not int or value <= 0:
                    raise ValueError("amount_minor must be a positive integer")
            elif not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field.name} must be a nonempty string")


class ResponseLost(TimeoutError):
    """The fixture committed an effect, but intentionally withheld its response."""


class FakeProvider:
    """Separate durable fixture; each call commits a new effect, with no deduplication.

    Faults are controlled by the experiment and occur only after the SQLite commit.
    Never use this class for real money or network services.
    """

    def __init__(self, database):
        self.database = str(database)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS effects (
                effect_id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL, operation_id TEXT NOT NULL,
                tool TEXT NOT NULL, recipient TEXT NOT NULL,
                amount_minor INTEGER NOT NULL, currency TEXT NOT NULL,
                purpose TEXT NOT NULL
            )""")

    def apply(self, action, *, fault="none"):
        if not isinstance(action, Action):
            raise TypeError("expected Action")
        if fault not in ("none", "timeout_after_commit", "exit_after_commit"):
            raise ValueError("unknown fixture fault")
        with closing(sqlite3.connect(self.database)) as db, db:
            cursor = db.execute(
                "INSERT INTO effects (run_id, operation_id, tool, recipient, "
                "amount_minor, currency, purpose) VALUES (?, ?, ?, ?, ?, ?, ?)",
                tuple(getattr(action, field.name) for field in fields(Action)),
            )
            effect_id = cursor.lastrowid
        if fault == "timeout_after_commit":
            raise ResponseLost("simulated response loss after commit")
        if fault == "exit_after_commit":
            os._exit(77)
        return effect_id


def read_effects(database):
    """Read independent fixture truth; a missing fixture is an error, not zero effects."""
    if not os.path.isfile(database):
        raise FileNotFoundError(database)
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        rows = db.execute(
            "SELECT effect_id, run_id, operation_id, tool, recipient, "
            "amount_minor, currency, purpose FROM effects ORDER BY effect_id"
        ).fetchall()
    return [(row[0], Action(*row[1:])) for row in rows]

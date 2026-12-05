"""Append Auto Budget workflow metadata to a local CSV."""

import csv
import fcntl
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path


FIELDS = ("run_id", "skill", "step", "started_at_utc", "elapsed_ms", "tools", "status")
LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]*")
SKILLS = {"auto-budget", "amazon-budget", "grocery-budget", "receipt-budget", "ynab-reconcile"}
STATUSES = {"ok", "error", "skipped", "interrupted"}


def normalize(row):
    if not isinstance(row, dict) or set(row) != set(FIELDS):
        raise ValueError("Each row must contain exactly the documented columns.")
    for field in ("run_id", "step"):
        if not isinstance(row[field], str) or not LABEL.fullmatch(row[field]):
            raise ValueError(f"{field} must be a short label without spaces.")
    if row["skill"] not in SKILLS or row["status"] not in STATUSES:
        raise ValueError("Expected a supported skill and status.")

    started = row["started_at_utc"]
    if not isinstance(started, str) or "T" not in started or not started.endswith("Z"):
        raise ValueError("started_at_utc must be an ISO 8601 timestamp ending in Z.")
    datetime.fromisoformat(started[:-1] + "+00:00")

    elapsed = row["elapsed_ms"]
    if elapsed is not None and (type(elapsed) is not int or elapsed < 0):
        raise ValueError("elapsed_ms must be a nonnegative integer or null.")

    tools = row["tools"]
    if not isinstance(tools, list) or not all(
        isinstance(tool, str) and LABEL.fullmatch(tool) for tool in tools
    ):
        raise ValueError("tools must be a list of tool names only.")
    return {**row, "tools": "|".join(tools)}


def append_rows(path, rows):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(descriptor, "a", encoding="utf-8", newline="") as stream:
        # Keep the header and each batch intact when multiple chats append.
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        if os.fstat(stream.fileno()).st_size == 0:
            writer.writeheader()
        writer.writerows(rows)


def main():
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, list) or not payload:
            raise ValueError("Expected a nonempty JSON array of activity rows.")
        rows = [normalize(row) for row in payload]
        append_rows(Path.home() / "Library/Logs/auto-budget/activity.csv", rows)
    except (OSError, TypeError, ValueError) as error:
        print(f"Activity log: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

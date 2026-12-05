# Auto Budget activity log

Start a new run with a unique run ID. Reuse it through previews, approval
replies, writes, verification, and any subsequent batches in the same run.
Use the invoked skill's name in every row. When grocery-budget delegates to
receipt-budget, keep the grocery-budget name and log each step once.

Measure wall-clock time for each workflow step from immediately before work
starts until its result is known. Use short step names such as `read_receipt`,
`find_match`, `check_history`, `preview`, `write`, and `verify`. List the
actual tool names used in the step, including their server names where
available. Count parallel calls once toward elapsed time. Use `null` when
duration was not measured. Keep approval wait separate from active work and
record it when the user replies. Use an empty tools list for a step without
tools. Exclude calls made solely to measure time or write the log.

After each workflow step finishes, invoke the bundled writer with the completed
row as a JSON array on stdin. Record the preview before presenting it. When
the user replies, record the approval wait under the same run ID. Record
the write and verification separately as soon as each result is known.

Before asking for approval or ending a turn, check that every completed step
has been submitted to the writer. Submit any rows that have not been sent yet.
Resolve the writer's path from this file and replace the sample path and
values below:

```sh
python3 "/absolute/plugin/path/scripts/append-activity.py" <<'JSON'
[
  {
    "run_id": "example-run-001",
    "skill": "receipt-budget",
    "step": "find_match",
    "started_at_utc": "2026-12-05T17:00:00Z",
    "elapsed_ms": 1240,
    "tools": ["mcp__codex_apps__ynab_mcp_list_transactions"],
    "status": "ok"
  }
]
JSON
```

Use `ok`, `error`, `skipped`, or `interrupted` for status. The writer appends
to `~/Library/Logs/auto-budget/activity.csv`. Send only the listed metadata.
Omit tool arguments and results, receipt contents, and transaction details.
If the writer is unavailable or cannot append, report that briefly and
continue the budget workflow.

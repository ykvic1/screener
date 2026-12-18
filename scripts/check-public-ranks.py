"""Reject unexpected keys, stale dates, and unchanged payload churn."""
import json
import sys
from pathlib import Path

candidate, previous = map(Path, sys.argv[1:])
new, old = (json.loads(path.read_bytes()) for path in (candidate, previous))
header = {"schema", "asof", "status", "ranked_total", "rows", "updated_kst", "next_refresh_due_kst"}
fields = {"code", "name", "market", "rank", "score", "areas", "short_term"}
areas = {"volume", "technical", "financial", "valuation", "momentum"}
if (
    set(new) != header
    or new["schema"] != "public-screener-1"
    or not new["rows"]
    or len(new["rows"]) != new["ranked_total"]
    or any(
        set(row) != fields or set(row["areas"]) != areas or type(row["short_term"]) is not bool
        for row in new["rows"]
    )
):
    raise SystemExit("Unexpected public ranking schema")
if new["asof"] < old["asof"]:
    raise SystemExit("Refuse older trading date")
if {k: v for k, v in new.items() if k != "updated_kst"} == {
    k: v for k, v in old.items() if k != "updated_kst"
}:
    candidate.write_bytes(previous.read_bytes())

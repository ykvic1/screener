"""Prepare the public scores and the existing short-term search flag."""
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import exchange_calendars


def main():
    source, out = (Path(argument).resolve() for argument in sys.argv[1:])
    sys.path.insert(0, str(source))
    from public_v1_export import KST, REQUIRED, atomic_write, preopen_window, verified_projection
    from verify_public_operating_scores import download

    docs = source / "docs"
    asof, deadline = preopen_window(
        datetime.now(KST).date(), exchange_calendars.get_calendar("XKRX")
    )
    result = verified_projection(docs, asof, REQUIRED | {"areas"}, served=download)
    codes = set(json.loads(subprocess.check_output([
        "node", str(Path(__file__).with_name("short-term-codes.cjs")),
        str(docs / "short-term.js"), str(docs / "data.json"),
    ])))
    for row in result["rows"]:
        row["short_term"] = row["code"] in codes
    result["next_refresh_due_kst"] = deadline
    atomic_write(out / "ranks.json", result)
    shutil.copyfile(Path(__file__).resolve().parents[1] / "index.html", out / "index.html")
    print(
        f"{asof}: {result['ranked_total']} rankings, "
        f"{sum(row['short_term'] for row in result['rows'])} ranked short-term candidates"
    )


if __name__ == "__main__":
    main()

"""Capture real GitHub review evidence, redacting signed CodeRabbit link tokens."""
import datetime
import json
from pathlib import Path
import re
import subprocess

DESTINATION = Path(__file__).resolve().parent
REPO = "Rxd3/week-06-habit-tracker"


def capture(args):
    raw = subprocess.check_output(["gh", *args], text=True, encoding="utf-8")
    safe, count = re.subn(r"scope=ghh_[A-Za-z0-9]+", "scope=REDACTED_SIGNED_LINK_TOKEN", raw)
    return json.loads(safe), count


for number in (1, 2):
    data, redactions = capture(["pr", "view", str(number), "--repo", REPO, "--json", "number,url,state,headRefOid,comments,reviews,statusCheckRollup,commits"])
    record = {"captured_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "redactions": {"signed_coderabbit_link_tokens": redactions}, "pull_request": data}
    (DESTINATION / f"pr-{number}-snapshot.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    for suffix, filename in (("comments", "inline-comments"), ("reviews", "reviews")):
        pages, _ = capture(["api", "--paginate", "--slurp", f"repos/{REPO}/pulls/{number}/{suffix}"])
        flattened = [entry for page in pages for entry in page]
        (DESTINATION / f"pr-{number}-{filename}.json").write_text(json.dumps(flattened, indent=2), encoding="utf-8")
    summaries = [{"author": comment["author"]["login"], "url": comment["url"],
                  "in_progress": "review in progress" in comment["body"],
                  "no_actionable_comments": "No actionable comments" in comment["body"]}
                 for comment in data["comments"] if comment["author"]["login"] == "coderabbitai"]
    reviews = [{"author": item["author"]["login"], "state": item["state"],
                "commit": item["commit"]["oid"]} for item in data["reviews"]]
    print(json.dumps({"pr": number, "reviews": reviews, "comments": summaries}))

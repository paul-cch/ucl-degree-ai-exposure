"""
Download UCL's public programme catalogue.

    python3 scripts/fetch_ucl.py

UCL's prospectus pages sit behind a bot challenge, so this reads the same
catalogue from UCL's own public site-search index (search.ucl.ac.uk), which
feeds the "find a degree" search boxes on ucl.ac.uk. Three collections hold
one record per programme page: undergraduate, graduate taught and graduate
research. Each record carries the title, award, department, faculty, subject,
study mode and (for undergraduate) length.

Writes data/sources/ucl_programme_feed_2026.json.
"""
import datetime
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sources" / "ucl_programme_feed_2026.json"
ENDPOINT = "https://search.ucl.ac.uk/s/search.json"
COLLECTIONS = {
    "UG": "drupal-push-ug-undergraduate_programme_page",
    "PGT": "drupal-pgt-degrees",
    "PGR": "drupal-pgr-degrees",
}


def fetch(collection):
    rows, start = [], 1
    while True:
        q = urllib.parse.urlencode(dict(collection=collection, query="!padrenull", num_ranks=200, start_rank=start))
        req = urllib.request.Request(f"{ENDPOINT}?{q}", headers={"User-Agent": "ucl-degree-ai-exposure (research script)"})
        with urllib.request.urlopen(req, timeout=120) as r:
            packet = json.load(r)["response"]["resultPacket"]
        for x in packet["results"]:
            md = x.get("metaData") or x.get("listMetadata") or {}
            split = lambda v: [s for s in (v or "").split("|") if s and s != "Not applicable"]
            rows.append(dict(
                url=x["liveUrl"],
                title=md.get("FeedTitle"),
                award=md.get("ProgrammeDegreeType"),
                dept=md.get("ProgrammeDepartment"),
                faculty=md.get("ProgrammeFaculty"),
                subject=md.get("ProgrammeSubject"),
                modes=split(md.get("ProgrammeMode")),
                duration=(split(md.get("ProgrammeDuration")) or [None])[0],
                entry=md.get("ProgrammeYear"),
                summary=md.get("c"),
            ))
        start = packet["resultsSummary"]["nextStart"]
        if not start:
            return sorted(rows, key=lambda r: r["url"])
        time.sleep(1)


if __name__ == "__main__":
    out = {"_source": dict(endpoint=ENDPOINT, collections=COLLECTIONS,
                           retrieved=datetime.date.today().isoformat(),
                           note="UCL public site-search index; one record per programme page on "
                                "ucl.ac.uk/prospective-students.")}
    for level, coll in COLLECTIONS.items():
        out[level] = fetch(coll)
        print(level, len(out[level]))
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote", OUT)

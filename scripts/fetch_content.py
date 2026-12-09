"""
Download each UCL programme page's content.

    python3 scripts/fetch_content.py

UCL's prospectus pages sit behind a bot challenge, so this reads the copy of
each page that UCL's own public site-search service keeps and serves
(search.ucl.ac.uk/s/cache). From each page it keeps the parts that say what
the course is and where it leads:

  * duration    - the "Duration" entries of the key-information box
  * about       - "Course overview" (undergraduate) or "About this degree"
  * teaching    - "Teaching and learning", which holds the module lists
                  (or the research areas of a research degree)
  * careers     - "The foundation of your career" and "Employability"

Writes data/sources/ucl_course_content_2026.json, keyed by page URL. Pages
already in that file are skipped, so the script can be re-run after a failure.
Needs beautifulsoup4.
"""
import datetime
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
FEED = ROOT / "data" / "sources" / "ucl_programme_feed_2026.json"
OUT = ROOT / "data" / "sources" / "ucl_course_content_2026.json"
CACHE = "https://search.ucl.ac.uk/s/cache"
LIMITS = {"about": 2200, "teaching": 2200, "careers": 1600}
SECTIONS = {"course overview": "about", "about this degree": "about", "teaching and learning": "teaching",
            "the foundation of your career": "careers"}
BOILERPLATE = [
    r"Please note that the list of modules given here is indicative\..*?(?=Compulsory|Optional|Year 1|$)",
    r"This information is published a long time in advance of enrolment and module content and availability (is|are) subject to change\.",
    r"Modules that are in use for the current academic year are linked for further information\.",
    r"Where no link is present, further information is not yet available\.",
    r"A 30-credit module is considered equivalent to 15 credits in the European Credit Transfer System \(ECTS\)\.",
    r"The department will endeavour to make reasonable adjustments.*",
    r"Details of the accessibility of UCL buildings.*",
]


def clean(text):
    text = re.sub(r"\s+", " ", text).strip()
    for rx in BOILERPLATE:
        text = re.sub(rx, "", text)
    return re.sub(r"\s+", " ", text).strip()


def extract(html):
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "noscript", "svg", "form"]):
        t.decompose()
    main = soup.find("main") or soup.body
    if main is None:
        return None
    for h in main.find_all("h2"):
        h.string = f"\n@@H2@@{h.get_text(' ', strip=True)}@@\n"
    text = main.get_text(" ", strip=True)
    head, *parts = text.split("@@H2@@")
    out = {}
    m = re.search(r"Duration (.*?) (?:UK tuition|Programme starts|Applications? |UCAS)", re.sub(r"\s+", " ", head))
    if m:
        out["duration"] = re.findall(r"\d+(?:\.\d+)? (?:academic |calendar )?(?:years?|months?|weeks?)", m.group(1))
    for part in parts:
        title, _, body = part.partition("@@")
        key = SECTIONS.get(title.strip().lower())
        if key:
            body = clean(body)
            if len(body) > LIMITS[key]:
                body = body[: LIMITS[key]].rsplit(" ", 1)[0] + " …"
            out[key] = body
    return out


def fetch(collection, url):
    q = urllib.parse.urlencode(dict(collection=collection, url=url, profile="_default"))
    req = urllib.request.Request(f"{CACHE}?{q}", headers={"User-Agent": "ucl-degree-ai-exposure (research script)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode("utf-8", errors="replace")


if __name__ == "__main__":
    feed = json.load(open(FEED, encoding="utf-8"))
    collections = feed["_source"]["collections"]
    store = json.load(open(OUT, encoding="utf-8")) if OUT.exists() else {}
    pages = store.setdefault("pages", {})
    todo = [(lv, c["url"]) for lv in ("UG", "PGT", "PGR") for c in feed[lv] if c["url"] not in pages]
    print(f"{len(pages)} pages already saved, {len(todo)} to fetch", flush=True)
    failed = []
    for i, (level, url) in enumerate(todo, 1):
        try:
            got = extract(fetch(collections[level], url))
            if not got or not (got.get("about") or got.get("teaching") or got.get("careers")):
                raise ValueError("no course sections found")
            pages[url] = got
        except Exception as e:  # keep going; report at the end
            failed.append((url, str(e)))
        if i % 50 == 0 or i == len(todo):
            store["_source"] = dict(endpoint=CACHE, retrieved=datetime.date.today().isoformat(),
                                    note="Text of each programme page on ucl.ac.uk/prospective-students, read from "
                                         "the copy held by UCL's public site-search service. Sections are trimmed.")
            OUT.write_text(json.dumps(store, indent=1, ensure_ascii=False), encoding="utf-8")
            print(f"  {i}/{len(todo)} fetched, {len(failed)} failed", flush=True)
        time.sleep(0.4)
    for url, err in failed:
        print("FAILED", url, err, file=sys.stderr)
    print(f"{len(pages)} pages saved to {OUT}")

"""
Write the review packets used to set each programme's job mix from its course page.

    python3 scripts/build_data.py       # first: writes the rule-based draft mixes
    python3 scripts/make_packets.py     # then: writes work/packets/*.json

Each packet holds one faculty's programmes (split when a faculty is large).
For every programme it gives the title, awards, level, department, the draft
job mix from the title rules in scripts/mapping.py, and the text of the course
page (data/sources/ucl_course_content_2026.json). A reviewer (here: Claude)
reads the page and writes the programme's job mix to data/mixes/<packet>.json:

    {"programmes": {"<id>": {"mix": {"<occupation>": share, ...},
                             "changed": true | false, "note": "evidence from the page"}},
     "missing": ["jobs the catalogue lacks"]}

build_data.py then uses those mixes in place of the drafts.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "work" / "packets"
MAX_PER_PACKET = 60
TRIM = {"about": 1300, "teaching": 1300, "careers": 1300}

data = json.load(open(ROOT / "data" / "programmes.json", encoding="utf-8"))
pages = json.load(open(ROOT / "data" / "sources" / "ucl_course_content_2026.json", encoding="utf-8"))["pages"]
occupations = {k: dict(label=o["label"], family=o["family"]) for k, o in data["occupations"].items()}

by_faculty = {}
for p in data["programmes"]:
    # a merged mark covers several catalogue pages: use the first one that has content
    page_url = next((u for u in p["urls"] if any(pages.get(u, {}).get(k) for k in TRIM)), p["url"])
    page = pages.get(page_url) or {}
    by_faculty.setdefault(p["faculty"], []).append(dict(
        id=p["id"], title=p["title"], awards=p["awards"], level=p["level"], dept=p["dept"],
        covers=p["variants"][:8] + ([f"... {len(p['variants']) - 8} more"] if len(p["variants"]) > 8 else []),
        draft_mix={k: w for k, w in p["draft"]},
        page_url=page_url,
        page={k: (page[k] if len(page[k]) <= n else page[k][:n].rsplit(" ", 1)[0] + " …")
              for k, n in TRIM.items() if page.get(k)},
    ))

OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob("*.json"):
    f.unlink()
for faculty, progs in sorted(by_faculty.items()):
    progs.sort(key=lambda p: (p["dept"], p["level"], p["title"]))
    n = -(-len(progs) // MAX_PER_PACKET)
    size = -(-len(progs) // n)
    slug = re.sub(r"[^a-z]+", "-", faculty.lower().split(" (")[0]).strip("-")
    for i in range(n):
        name = f"{slug}-{i + 1}" if n > 1 else slug
        chunk = progs[i * size:(i + 1) * size]
        (OUT / f"{name}.json").write_text(json.dumps(
            dict(packet=name, faculty=faculty, occupations=occupations, programmes=chunk),
            indent=1, ensure_ascii=False), encoding="utf-8")
        nopage = sum(not p["page"] for p in chunk)
        print(f"{name:<40} {len(chunk):>3} programmes, {nopage} without page text")

"""
Build data.js (and data/programmes.json) for the UCL map and explorer.

    python3 scripts/build_data.py            # build
    python3 scripts/build_data.py --review   # also print every programme's blend

Inputs (all in data/sources/):
  * microsoft_ai_applicability_scores_v1.1.csv  - Tomlinson et al., "Working with AI" (CC BY 4.0)
  * microsoft_physical_share.csv                - physical share of each occupation's work activities
  * ons_ashe_2026p_table14_7a_fulltime.json     - ONS ASHE 2026 provisional, Table 14.7a, full-time
                                                  gross annual pay by SOC 2020 (Open Government Licence v3.0)
  * ons_ashe_jobs_2021_2026.csv                 - ONS ASHE job counts by SOC 2020
  * ucl_programme_feed_2026.json                - UCL's public programme catalogue (scripts/fetch_ucl.py)
Assumptions: scripts/mapping.py

Adapted from imperial/scripts/build_data.py in sthsci/cooked-whatif (MIT).
"""
import csv
import json
import math
import re
import statistics
import sys
from collections import OrderedDict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import mapping as mp  # noqa: E402

SRC = ROOT / "data" / "sources"
REVIEW = "--review" in sys.argv

# ------------------------------------------------------------------ sources
ai = {r["SOC Code"]: (r["title"], float(r["ai_applicability_score"]))
      for r in csv.DictReader(open(SRC / "microsoft_ai_applicability_scores_v1.1.csv", encoding="utf-8"))}
ashe = json.load(open(SRC / "ons_ashe_2026p_table14_7a_fulltime.json", encoding="utf-8"))
ashe.pop("_source", None)
feed = json.load(open(SRC / "ucl_programme_feed_2026.json", encoding="utf-8"))
FEED_SOURCE = feed.pop("_source")
physical = {r["soc2018"]: float(r["physical_share"])
            for r in csv.DictReader(open(SRC / "microsoft_physical_share.csv", encoding="utf-8"))}
jobs = {}
for r in csv.DictReader(open(SRC / "ons_ashe_jobs_2021_2026.csv", encoding="utf-8")):
    f = lambda v: float(v) if v not in ("", None) else None
    jobs[r["soc2020"]] = (f(r["jobs_all_2021r_thousands"]), f(r["jobs_all_2026p_thousands"]), f(r["jobs_female_2026p_thousands"]))

CONTENT_FILE = SRC / "ucl_course_content_2026.json"
# The full page text is not kept in the repository (it is UCL's copy). The build
# only needs each page's duration, which is saved in a small file beside it.
DURATION_FILE = SRC / "ucl_course_durations_2026.json"
if CONTENT_FILE.exists():
    content = json.load(open(CONTENT_FILE, encoding="utf-8"))["pages"]
    json.dump({u: p["duration"] for u, p in sorted(content.items()) if p.get("duration")},
              open(DURATION_FILE, "w", encoding="utf-8"), indent=0, ensure_ascii=False)
else:
    content = {u: dict(duration=d) for u, d in json.load(open(DURATION_FILE, encoding="utf-8")).items()}
# Per-programme job mixes written after reading each course page (data/mixes/*.json).
# They replace the rule-based mix for the programmes they cover.
page_mixes = {}
for f in sorted((ROOT / "data" / "mixes").glob("*.json")):
    for pid, rec in json.load(open(f, encoding="utf-8"))["programmes"].items():
        page_mixes[pid] = rec

UK_MEDIAN_PAY = ashe["All employees"]["median"]
MEDIAN_AI = statistics.median(s for _, s in ai.values())


def uk_stat(code, key):
    """A full-time pay statistic for a SOC 2020 unit group, falling back to its minor group
    (3-digit) and then sub-major group (2-digit) when ONS suppresses the estimate."""
    for c in (code, code[:3], code[:2]):
        v = ashe.get(c)
        if v and v.get(key):
            return v[key], c, v["desc"]
    raise KeyError(code)


def uk_jobs(code):
    """(jobs 2026 in thousands, female share 2026), each falling back to the parent group
    when ONS suppresses a unit-group count."""
    size = women = None
    for c in (code, code[:3], code[:2]):
        j21, j26, f26 = jobs.get(c, (None, None, None))
        if size is None and (j26 or j21):
            size = j26 or j21
        if women is None and j26 and f26 is not None:
            women = f26 / j26
    return size, women


def ai_score(codes):
    missing = [c for c in codes if c not in ai]
    if missing:
        raise KeyError(f"No AI applicability score for {missing}")
    return sum(ai[c][1] for c in codes) / len(codes)


# ------------------------------------------------------------------ occupations
occ = OrderedDict()
for key, (label, us, uk) in mp.OCCUPATIONS.items():
    pay, used, desc = uk_stat(uk, "median")
    size, women = uk_jobs(uk)
    occ[key] = dict(key=key, label=label, x=round(ai_score(us), 4), y=round(pay),
                    family=mp.FAMILY[key],
                    p75=round(uk_stat(uk, "p75")[0]),
                    physical=round(sum(physical[c] for c in us) / len(us), 4),
                    jobsK=size, women=round(women, 4),
                    us=[dict(code=c, title=ai[c][0], score=round(ai[c][1], 4)) for c in us],
                    uk=dict(code=uk, used=used, desc=desc, median=round(pay)))

refs = []
for label, (us, uk) in mp.REFERENCE_JOBS.items():
    pay, used, desc = uk_stat(uk, "median")
    refs.append(dict(label=label, x=round(ai_score(us), 4), y=round(pay), uk=desc, ukCode=used,
                     us=", ".join(ai[c][0] for c in us)))

for name, b in mp.BLOCKS.items():
    for k in list(b["mix"]) + [b["lect"], b["sci"]]:
        if k not in occ:
            raise KeyError(f"block {name}: unknown occupation {k}")
    total = sum(b["mix"].values())
    if abs(total - 1) > 0.031:
        print(f"  note: block {name} sums to {total:.3f}; normalising", file=sys.stderr)
    b["mix"] = {k: v / total for k, v in b["mix"].items()}

# ------------------------------------------------------------------ catalogue -> programmes
LEVEL_OF = {"UG": "UG", "PGT": "PGT", "PGR": "PGR"}
DEPT_ALIASES = {"Risk and Disaster Reduction": "Institute for Risk and Disaster Reduction",
                "Arts and Sciences BASc": "Arts and Sciences", "Laws": "Faculty of Laws",
                "Division of Infection and Immunity": "Division of Infection and Immunity"}
MINOR_AWARDS = {"PG Cert", "PG Dip", "Grad Dip"}


def strip_award(title, award):
    if award and title.endswith(" " + award):
        return title[: -len(award) - 1]
    return title


def base_title(title):
    for rx in mp.VARIANT_WORDS:
        title = re.sub(rx, "", title)
    return re.sub(r"\s+", " ", title.replace("–", "-").replace("’", "'")).strip()


def language_pattern(title):
    for lang in mp.LANGUAGES:
        title = title.replace(lang, "[L]")
    return title


def slug_of(url):
    return re.sub(r"-20\d\d$", "", url.rstrip("/").split("/")[-1])


def page_years(url):
    """Shortest length on the course page's key-information box, in years (the full-time route comes first)."""
    d = (content.get(url) or {}).get("duration") or []
    if not d:
        return None
    n, unit = float(d[0].split()[0]), d[0].split()[-1]
    yrs = n if unit.startswith("year") else n / 12 if unit.startswith("month") else n / 52
    return round(yrs * 4) / 4 if yrs >= 0.25 else round(yrs, 2)


groups = OrderedDict()
n_entries = 0
for feed_level in ("UG", "PGT", "PGR"):
    for c in feed[feed_level]:
        if c["title"] in mp.SKIP_TITLES:
            continue
        n_entries += 1
        award = c["award"] or ""
        level = "MRES" if (feed_level == "PGT" and award == "MRes") else LEVEL_OF[feed_level]
        base = base_title(strip_award(c["title"], award))
        dept = DEPT_ALIASES.get(c["dept"], c["dept"])
        lang = None
        if feed_level == "UG" and (c["subject"] or "").startswith("Languages and Culture"):
            pat = language_pattern(base)
            if pat in mp.LANGUAGE_PATTERNS:
                lang = pat
        key = ("UG", "lang", lang) if lang else (level, dept, base)
        g = groups.setdefault(key, dict(level=level, base=base, lang=lang, members=[]))
        g["members"].append(dict(c, dept=dept, award=award))

progs = []
for key, g in groups.items():
    ms = g["members"]
    first = ms[0]
    awards = []
    for m in ms:
        if m["award"] and m["award"] not in awards:
            awards.append(m["award"])
    awards.sort(key=lambda a: a in MINOR_AWARDS)
    depts = []
    for m in ms:
        if m["dept"] not in depts:
            depts.append(m["dept"])
    faculty = mp.FACULTY_NAMES[first["faculty"]]
    if g["lang"]:
        title, blend = mp.LANGUAGE_PATTERNS[g["lang"]]
        pid = "languages-" + re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
        dept = "Modern languages (SELCS, SSEES, Hebrew and Jewish Studies)" if len(depts) > 1 else depts[0]
    else:
        title, blend, pid, dept = g["base"], None, slug_of(first["url"]), depts[0]
    if g["level"] == "UG":
        yrs = [int(m["duration"].split()[0]) for m in ms if m.get("duration")]
        years, years_max = (min(yrs), max(yrs)) if yrs else (None, None)
        years_basis = "catalogue"
    else:
        years = years_max = page_years(next((m for m in ms if m["award"] == awards[0]), first)["url"])
        years_basis = "page"
        if years is None:
            years = years_max = mp.AWARD_YEARS[awards[0]]
            years_basis = "typical for the award"
    modes = sorted({x.capitalize() for m in ms for x in m["modes"]})
    subjects = sorted({m["subject"] for m in ms if m["subject"]})
    summary = first.get("summary") if len(ms) == 1 or not g["lang"] else None
    progs.append(dict(
        id=pid, title=title, awards=awards, dept=dept, depts=depts, faculty=faculty, level=g["level"],
        url=first["url"], urls=[m["url"] for m in ms], ids=[slug_of(m["url"]) for m in ms],
        variants=[m["title"] for m in ms] if len(ms) > 1 else [],
        modes=modes, subjects=subjects, years=years, yearsMax=years_max, yearsBasis=years_basis,
        _blend=blend, _match=(g["base"] + " " + " ".join(awards)).lower(),
        _titles=" | ".join(m["title"] for m in ms).lower(),
    ))

for p in progs:
    p["title"] = mp.TITLE_OVERRIDES.get(p["id"], p["title"])

# ids must be unique (the page uses them in the URL hash)
seen_ids = {}
for p in progs:
    seen_ids.setdefault(p["id"], []).append(p)
for pid, ps in seen_ids.items():
    if len(ps) > 1:
        for p in ps:
            p["id"] = f"{pid}-{p['level'].lower()}"
assert len({p["id"] for p in progs}) == len(progs), "duplicate programme ids"

# Same title in more than one place: add the award (and the department if that is still not enough).
by_title = {}
for p in progs:
    by_title.setdefault(("PG" if p["level"] in ("PGT", "MRES") else p["level"], p["title"]), []).append(p)
for (lv, t), ps in by_title.items():
    if len(ps) > 1:
        for p in ps:
            p["title"] = f"{t} ({'/'.join(p['awards'])})"
        if len({p["title"] for p in ps}) < len(ps):
            for p in ps:
                p["title"] = f"{t} ({p['dept']})"


# ------------------------------------------------------------------ blends and job mixes
def parse_blend(s):
    pro, out = False, {}
    for tok in s.split():
        if tok == "_pro":
            pro = True
            continue
        name, _, w = tok.partition(":")
        if name not in mp.BLOCKS:
            raise KeyError(f"unknown block {name!r} in blend {s!r}")
        out[name] = float(w) if w else 1.0
    total = sum(out.values())
    return {k: v / total for k, v in out.items()}, pro


def assign(p):
    if p["_blend"]:
        blend, pro = parse_blend(p["_blend"])
        rule = "language pattern"
    else:
        dept = p["dept"].lower()
        for dept_rx, title_rules in mp.RULES:
            if re.search(dept_rx, dept):
                break
        else:
            raise KeyError(f"No rules for department {p['dept']!r} ({p['title']})")
        for rule_ in title_rules:
            rx, spec = rule_[0], rule_[1]
            levels = rule_[2].split() if len(rule_) > 2 else None
            if (levels is None or p["level"] in levels) and re.search(rx, p["_match"]):
                blend, pro = parse_blend(spec)
                rule = rx or "(department default)"
                break
        else:
            raise KeyError(f"No rule matched {p['title']!r} in {p['dept']!r}")
    tilts = []
    for rx, block, share in mp.TILTS:
        if block not in blend and re.search(rx, p["_titles"]):
            blend = {k: v * (1 - share) for k, v in blend.items()}
            blend[block] = share
            tilts.append(block)
    return blend, pro, rule, tilts


MAX_JOBS, MIN_SHARE = 12, 0.025


def job_mix(blend, level, pro):
    m = {}
    for name, w in blend.items():
        for k, v in mp.BLOCKS[name]["mix"].items():
            m[k] = m.get(k, 0) + w * v
    shift = 0 if pro else mp.RESEARCH_SHIFT.get(level, 0)
    if shift:
        m = {k: v * (1 - shift) for k, v in m.items()}
        a, s, t = mp.RESEARCH_TRACK
        for name, w in blend.items():
            b = mp.BLOCKS[name]
            for k, v in ((b["lect"], a), (b["sci"], s), ("rnd_mgr" if b["stem"] else "policy", t)):
                m[k] = m.get(k, 0) + shift * w * v
    # keep the main destinations: at most MAX_JOBS jobs, each at least MIN_SHARE of the cohort
    top = sorted(m.items(), key=lambda kv: -kv[1])
    top = [kv for kv in top if kv[1] >= MIN_SHARE][:MAX_JOBS] or top[:MAX_JOBS]
    total = sum(v for _, v in top)
    return OrderedDict((k, v / total) for k, v in top)


# ------------------------------------------------------------------ explorer dimensions
ON_ALWAYS = {"Academia", "School teaching"}
SCI_ENG = {"Engineering", "Physical science", "Life science", "Environment", "Clinical & health", "Software",
           "Data & maths"}


def rating(p, blend):
    a = sum(w * mp.BLOCKS[b]["applied"] for b, w in blend.items())
    m = sum(w * mp.BLOCKS[b]["maths"] for b, w in blend.items())
    t = p["_match"]
    for rx, da, dm in mp.RATING_KEYWORDS:
        if re.search(rx, t):
            a += da; m += dm
    da, dm = mp.LEVEL_RATING.get(p["level"], (0, 0)); a += da; m += dm
    clamp = lambda v: int(max(0, min(100, round(v))))
    return clamp(a), clamp(m)


def dimensions(p, m, blend):
    home = set()
    for b, w in blend.items():
        if w >= 0.2:
            home.update(mp.BLOCKS[b]["home"])
    fam_w = {}
    for k, w in m.items():
        fam_w[occ[k]["family"]] = fam_w.get(occ[k]["family"], 0) + w

    def on(f):
        return f in home or f in ON_ALWAYS or (f == "R&D management" and home & SCI_ENG)
    entropy = -sum(w * math.log(w) for w in fam_w.values() if w > 0)
    applied, maths = rating(p, blend)
    wsum = lambda key: sum(w * occ[k][key] for k, w in m.items())
    return dict(
        ai=round(wsum("x"), 4),
        pay=round(wsum("y")),
        upside=round(wsum("p75")),
        market=round(math.exp(sum(w * math.log(occ[k]["jobsK"]) for k, w in m.items())), 1),
        women=round(100 * wsum("women"), 1),
        physical=round(100 * wsum("physical"), 1),
        breadth=round(math.exp(entropy), 2),
        pivot=round(100 * sum(w for f, w in fam_w.items() if not on(f)), 1),
        city=round(100 * (fam_w.get("Finance", 0) + m.get("consultant", 0)), 1),
        academia=round(100 * fam_w.get("Academia", 0), 1),
        applied=applied,
        maths=maths,
        years=p.get("years"),
        field=mp.FIELD_OF_FACULTY[p["faculty"]],
        home=sorted(home),
    )


review = []
for p in progs:
    blend, pro, rule, tilts = assign(p)
    m = job_mix(blend, p["level"], pro)
    p["draft"] = [[k, round(w, 4)] for k, w in m.items()]
    rec = page_mixes.get(p["id"])
    p["basis"], p["note"] = "title rules", ""
    if rec and not rec.get("note", "").startswith("No course page content"):
        bad = [k for k in rec["mix"] if k not in occ]
        if bad:
            raise KeyError(f"{p['id']}: unknown occupation(s) {bad} in data/mixes")
        total = sum(rec["mix"].values())
        m = OrderedDict((k, v / total) for k, v in sorted(rec["mix"].items(), key=lambda kv: -kv[1]) if v > 0)
        p["basis"], p["note"] = ("course page", rec.get("note", ""))
        p["changed"] = bool(rec.get("changed", True))
    p["x"] = round(sum(w * occ[k]["x"] for k, w in m.items()), 4)
    p["y"] = round(sum(w * occ[k]["y"] for k, w in m.items()))
    p["mix"] = [[k, round(w, 4)] for k, w in m.items()]
    p["blend"] = [[b, round(w, 3)] for b, w in sorted(blend.items(), key=lambda kv: -kv[1])]
    p["dims"] = dimensions(p, m, blend)
    review.append((p["faculty"], p["dept"], p["level"], p["title"], p["blend"], rule, tilts, len(p["variants"])))
    for k in [k for k in p if k.startswith("_")]:
        del p[k]

LEVEL_ORDER = {"UG": 0, "PGT": 1, "MRES": 2, "PGR": 3}

# ------------------------------------------------------------------ PCA
# Standardised PCA over the continuous dimensions. Pay and market size are logged first.
# Pay upside is left out because it is almost collinear with typical pay (it would count pay twice).
PCA_DIMS = ["ai", "pay", "market", "women", "physical", "breadth", "pivot", "city", "academia", "applied", "maths"]
PCA_LOG = {"pay", "market"}
X = np.array([[math.log(p["dims"][k]) if k in PCA_LOG else p["dims"][k] for k in PCA_DIMS] for p in progs], dtype=float)
mu, sd = X.mean(axis=0), X.std(axis=0)
Z = (X - mu) / sd
U, S, Vt = np.linalg.svd(Z, full_matrices=False)
explained = (S ** 2) / (S ** 2).sum()
V = Vt.T
for j in range(V.shape[1]):  # sign convention: the biggest loading of each component is positive
    if V[np.argmax(np.abs(V[:, j])), j] < 0:
        V[:, j] *= -1
scores = Z @ V
for i, p in enumerate(progs):
    for j in range(3):
        p["dims"][f"pc{j + 1}"] = round(float(scores[i, j]), 3)
corr = np.corrcoef(Z, rowvar=False)
PCA = dict(
    dims=PCA_DIMS, logDims=sorted(PCA_LOG), n=len(progs),
    explained=[round(float(e), 4) for e in explained],
    loadings=[{k: round(float(V[d, j]), 4) for d, k in enumerate(PCA_DIMS)} for j in range(4)],
    corr=[[round(float(c), 3) for c in row] for row in corr],
)
progs.sort(key=lambda p: (LEVEL_ORDER[p["level"]], p["title"]))

retrieved = FEED_SOURCE["retrieved"]
meta = dict(
    built=retrieved,
    ukMedianPay=round(UK_MEDIAN_PAY),
    medianAI=round(MEDIAN_AI, 4),
    aiAll=sorted(round(sc, 4) for _, sc in ai.values()),
    counts={lv: sum(p["level"] == lv for p in progs) for lv in LEVEL_ORDER},
    catalogueEntries=n_entries,
    pageMixes=sum(p["basis"] == "course page" for p in progs),
    families=sorted(set(mp.FAMILY.values())),
    blocks={k: dict(home=b["home"], applied=b["applied"], maths=b["maths"]) for k, b in mp.BLOCKS.items()},
    pca=PCA,
    sources=dict(
        ai="Tomlinson, Jaffe, Wang, Counts & Suri (2025). Working with AI: Measuring the Applicability of "
           "Generative AI to Occupations. arXiv:2507.07935. Data v1.1, github.com/microsoft/working-with-ai (CC BY 4.0).",
        pay="Office for National Statistics, Annual Survey of Hours and Earnings 2026 (provisional), Table 14.7a: "
            "gross annual pay of full-time employees by SOC 2020 unit group. Open Government Licence v3.0.",
        courses="UCL undergraduate, graduate taught and graduate research programme pages "
                f"(ucl.ac.uk/prospective-students), 2026 entry, read from UCL's public site-search index on {retrieved}.",
    ),
)

out = dict(meta=meta, occupations=occ, references=refs, programmes=progs)
(ROOT / "data" / "programmes.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
(ROOT / "data.js").write_text("window.COOKED = " + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n",
                              encoding="utf-8")

# ------------------------------------------------------------------ report
print(f"{n_entries} catalogue entries -> {len(progs)} programmes: {meta['counts']}  | median AI {MEDIAN_AI:.3f} "
      f"| UK median pay £{UK_MEDIAN_PAY:,.0f}")
for k, o in occ.items():
    if o["uk"]["used"] != o["uk"]["code"]:
        print(f"  pay fallback: {k} {o['uk']['code']} -> {o['uk']['used']} ({o['uk']['desc']}) £{o['y']:,}")
unknown = sorted(set(page_mixes) - {p["id"] for p in progs})
if unknown:
    print(f"  note: {len(unknown)} ids in data/mixes match no programme: {unknown[:8]}", file=sys.stderr)
print(f"  job mixes from course pages: {sum(p['basis'] == 'course page' for p in progs)} of {len(progs)}"
      f" | lengths from pages: {sum(p.get('yearsBasis') == 'page' for p in progs)}")
print("  PCA explained:", [round(float(e), 3) for e in explained[:4]])
if REVIEW:
    last = None
    for fac, dept, level, title, blend, rule, tilts, nvar in sorted(review):
        if (fac, dept) != last:
            print(f"\n[{fac} / {dept}]")
            last = (fac, dept)
        b = " ".join(f"{k}:{w:g}" for k, w in blend)
        extra = (f" +tilt {','.join(tilts)}" if tilts else "") + (f" x{nvar}" if nvar else "")
        print(f"  {level:<4} {title}  ->  {b}{extra}")

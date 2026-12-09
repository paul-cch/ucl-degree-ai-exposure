# How exposed to AI is your UCL degree?

A UCL replication of the Imperial study that Felix (Imperial's student paper) covered in December 2026: [How cooked is your Imperial degree with the rise of AI?](https://felixonline.co.uk/articles/how-cooked-is-your-imperial-degree-with-the-rise-of-ai-find-out-here/).

Every UCL programme sits on two axes: how much of its typical graduate jobs' work AI can already do (→ "AI exposure") and what those jobs pay in the UK (↑). The explorer page adds 15 dimensions and a PCA.

![The UCL map](docs/map.png)

> **Credit.** The idea, axes and look come from the chart **"How cooked is your job?" by @Ananth7e**. The method, both pages and most of the code come from the Imperial edition by sthsci, [sthsci/cooked-whatif](https://github.com/sthsci/cooked-whatif) (MIT). This edition applies them to UCL and was built with Claude. It is not affiliated with or endorsed by UCL, @Ananth7e, sthsci or Felix.

## Run it

```
python3 -m http.server 8000      # from this folder
```

Open `http://localhost:8000/` for the map and `http://localhost:8000/explore.html` for the explorer. Both load D3 7.9.0 from cdnjs. All the data is in `data.js`.

## What came out

Built on 9 December 2026 from UCL's 2026-entry catalogue: 1,114 catalogue entries, drawn as 789 marks (145 undergraduate, 491 taught postgraduate, 28 MRes, 125 doctoral).

- **Almost every UCL programme sits right of the line.** 767 of 789 (97%) lead to jobs more AI-exposed than the median occupation (0.143). The median UCL programme scores 0.25, higher than 79% of the 785 scored occupations. That is what a university is: it trains people for desk work, and the score measures desk work.
- **The 22 programmes left of the line are all clinical and hands-on:** the Eastman's dentistry degrees (0.07 to 0.12), orthoptics, ophthalmology, surgery, perioperative medicine and paediatric intensive care.
- **The most exposed are the translation degrees** (0.38 to 0.40), because interpreters and translators top Microsoft's list at 0.49. Languages, publishing, science communication and area studies follow.
- **By faculty** (mean AI exposure, mean typical pay):

| Faculty | Marks | AI exposure | Typical pay |
|---|---|---|---|
| Arts and Humanities | 114 | 0.29 | £46,400 |
| Mathematical and Physical Sciences | 70 | 0.26 | £52,400 |
| Social and Historical Sciences | 80 | 0.26 | £45,400 |
| Engineering Sciences | 125 | 0.25 | £52,900 |
| Built Environment (The Bartlett) | 86 | 0.25 | £47,900 |
| Life Sciences | 38 | 0.23 | £49,700 |
| IOE (Education and Society) | 78 | 0.23 | £47,100 |
| Brain Sciences | 71 | 0.22 | £50,400 |
| Population Health Sciences | 57 | 0.21 | £55,300 |
| Laws | 8 | 0.20 | £53,500 |
| Medical Sciences | 62 | 0.17 | £54,200 |

- **PCA.** The first component (27% of variance) runs from broad, launch-pad degrees with high AI exposure (humanities, social sciences) to vocational, hands-on ones (dentistry, medicine, therapies). The second (24%) runs from maths-heavy, better-paid careers in big job markets, which are mostly male, to education, care and heritage careers. The third (14%) picks out the academic track.

- **Reading the course pages changed individual programmes more than the overall picture.** 503 of 789 mixes were rewritten and 127 programmes moved by more than 0.02 on the AI axis, but faculty averages moved by under 0.01. The largest shifts were courses whose title misled the rules: Designing Audio Experiences MA (0.24 to 0.15, sound and installation work, not journalism), Musculoskeletal Science and Medical Engineering MSc (0.24 to 0.17, a cohort of clinicians), Social Science Research Methods PG Dip (0.30 to 0.21, working teachers and charity staff, not data scientists).

Read these as the output of the assumptions below, not as measurements of UCL graduates.

## Method

The method is the Imperial edition's: one job mix per programme, written from its course page. Because UCL is four times the size, the mixes start from rule-based drafts (see "Graduate jobs").

| | Source | Notes |
|---|---|---|
| **Programmes** | UCL's undergraduate, graduate taught and graduate research programme pages, 2026 entry | Read by `scripts/fetch_ucl.py` from UCL's public site-search index (`search.ucl.ac.uk`), because the prospectus pages sit behind a bot challenge. One record per programme page: title, award, department, faculty, subject, study mode and (undergraduate only) length. |
| **Course content** | Each programme's UCL course page: overview, modules and careers sections, and its duration | Read by `scripts/fetch_content.py` from the same search service's stored copy of each page. 1,092 of 1,115 pages have content; the rest say only that the course is not running this year. The page text is UCL's, so it is not kept in this repository: `fetch_content.py` writes it to `data/sources/ucl_course_content_2026.json` locally, and only each page's duration is committed (`ucl_course_durations_2026.json`). |
| **Graduate jobs** | `data/mixes/` (final), `scripts/mapping.py` (drafts) | Judgement calls made by Claude from each course page, not survey data. See below. |
| **AI exposure (x)** | Microsoft Research, [*Working with AI*](https://arxiv.org/abs/2507.07935) (Tomlinson et al.), AI applicability scores, [data v1.1](https://github.com/microsoft/working-with-ai) | The share-weighted mean of the mix's job scores (US SOC 2018). The median across all 785 occupations is 0.143 (vertical line). The maximum is 0.49. |
| **Typical pay (y)** | ONS [ASHE 2026 provisional, Table 14.7a](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/occupation4digitsoc2010ashetable14) | The share-weighted mean of the full-time median gross annual pay of the UK equivalent of each job (SOC 2020). The UK median, £40,911, is the horizontal line. Where ONS suppresses a unit group, its parent group is used. Log scale. |

The Microsoft and ONS files in `data/sources/` are the copies shipped with the Imperial edition.

### Merging catalogue entries

- Versions of one course share a mark: BSc and MSci, BEng and MEng, year-abroad, placement, distance-learning and apprenticeship variants, and an MSc with its PG Dip and PG Cert. An MRes keeps its own mark.
- UCL lists every pairing of its modern languages as its own degree (187 of them, from Bulgarian and Czech to Ukrainian and Yiddish). They would share one job mix, so each *pattern* gets one mark ("Two modern languages", "A modern language with Film Studies", and so on) and its card lists the pairings.
- The Engineering Foundation Year is left out because it is not a degree.

### Graduate jobs

The Imperial edition wrote one job mix by hand for each of its 265 programmes. UCL has four times as many, so this edition first drafts each mix by rule (steps 1 to 3) and then revises it against the programme's own course page (step 4):

1. **Career blocks.** 151 blocks, each a mix of destination jobs for one kind of graduate: a computer scientist, a historian, a dentist, a town planner. The science and engineering blocks follow the Imperial edition's mixes. The job catalogue has 198 occupations: Imperial's 102, 74 that UCL needs (law, architecture and planning, teaching, arts and heritage, social research, therapies, dentistry), and 22 that the course pages named and the catalogue lacked (see step 5).
2. **Department rules.** Every UCL department has an ordered list of title patterns, each giving a blend of blocks. "Philosophy and Economics BA" is half philosophy, half economics; "Crime Science with Cybercrime MSc" is 60% crime science, 40% information security. Titles with "with Management Studies", "with Economics" and similar get a tilt on top.
3. **Research shift.** An MRes moves 20% of the cohort, and a doctorate 45%, from the block's graduate jobs to its research track: 45% academic post, 40% the field's research job, 15% R&D management (science and engineering) or policy work (everything else). Professional doctorates (DClinPsy, DEdPsy, EdD and so on) keep their practitioner mix.

4. **Course-page review.** For each of the 789 marks, Claude read the course page's overview, modules and careers sections alongside the draft, and rewrote the mix where the page pointed elsewhere: named graduate destinations and published destination percentages first, then what the modules train people to do. Reviewers were not shown AI or pay scores. 786 marks were reviewed this way: after both passes 503 mixes differ from the draft and 283 were kept because the page supported the draft or said nothing specific. Three marks had no page content and keep the draft. Each entry in `data/mixes/*.json` carries a one-line note of the page evidence, shown on the programme's card. A merged mark (say, 40 language pairings) was reviewed against the first of its pages that has content.
5. **Filling catalogue gaps.** The first review flagged 65 destination jobs with no close match. The 22 that could be tied to both a scored US occupation and a UK pay group were added (urban designer, sustainability consultant, building-services and systems engineer, catastrophe modeller, tax adviser, occupational therapist, radiographer, midwife, youth worker, arts manager, game designer, hospitality and retail manager and others). A second review then moved shares onto them in 109 programmes, taking them from the stand-in job.

The mix keeps the main destinations: 5 to 12 jobs, each at least 2.5% of the cohort.

Run `python3 scripts/build_data.py --review` to print every programme's draft blend and the rule that set it. To redo the review, `scripts/make_packets.py` writes one packet per faculty to `work/packets/` and `scripts/check_mixes.py` validates the results.

### Explorer dimensions

The same 15 dimensions as the Imperial explorer. Three differ in how they are built:

- **Off-curriculum share** uses the draft blend's "home" job families (21 families) in place of Imperial's subject tags.
- **Applied ↔ basic** and **maths intensity** are the blend-weighted mean of each block's rating, adjusted by title words and level.
- **Length** is UCL's catalogue figure for undergraduate degrees and the full-time duration on the course page for postgraduate ones (635 marks). Nine marks whose page gives none use the usual length for the award (`AWARD_YEARS` in `scripts/mapping.py`).

## Limits

- The AI applicability score measures how much of a job's work people already do successfully with a chatbot. Its authors warn it is *not* a measure of job replacement. This is why the pages say "AI exposure", not "cooked".
- The scores come from US Bing Copilot use in 2024, linked to UK jobs by hand.
- Pay is for all ages across the UK, not for UCL graduates. Degree level does not change pay.
- A programme's position depends entirely on its assumed job mix. The mixes now rest on each course page, but those pages are marketing: careers sections name the destinations a department is proudest of, and only some give survey percentages. The shares are still one reader's judgement. The 789 marks occupy 705 distinct positions (461 before the page review).
- The job catalogue still has gaps. 31 destination jobs named on course pages have no close match and use the nearest occupation (clinical embryologist, formulation scientist, art dealer, humanitarian aid worker, armed forces officer and others; the last has no Microsoft score at all). They are listed under `missing` in each `data/mixes/*.json`.
- The applied/basic and maths ratings still come from the title rules, not the course pages.
- ONS publishes no 2026 pay figure for dental practitioners. Dentists fall back to "Other health professionals" (£48,854), which understates their pay, so the Eastman's programmes sit too low on the pay axis. Eight other jobs (among them actors, musicians and insurance brokers) use a parent group for the same reason; the build prints them.
- The catalogue is 2026 entry, as listed on 9 December 2026. The Imperial edition used 2027 entry.

## Rebuilding

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/fetch_ucl.py      # refresh the catalogue (optional)
.venv/bin/python scripts/fetch_content.py  # refresh the course-page text (optional, about 20 minutes)
.venv/bin/python scripts/build_data.py     # writes data.js and data/programmes.json
```

```
index.html                  the AI exposure × pay map
explore.html                the 15-dimension explorer (1D / 2D / 3D) with PCA
assets/figure.js            figure style panel, PNG / SVG / PDF export
assets/site.css             shared page furniture
data.js                     generated data for both pages
data/programmes.json        the same data, readable
data/sources/               Microsoft scores and physical shares, ONS ASHE pay and job counts,
                            UCL catalogue feed, UCL course durations
data/mixes/                 each programme's job mix and the page evidence for it
scripts/fetch_ucl.py        downloads the UCL catalogue
scripts/fetch_content.py    downloads each course page's overview, modules and careers text
scripts/make_packets.py     writes the per-faculty review packets
scripts/check_mixes.py      validates data/mixes/
scripts/mapping.py          job catalogue, career blocks, department rules (drafts), ratings
scripts/build_data.py       builds data.js
```

## Licences and credits

- Code: MIT (see `LICENSE`). `index.html`, `explore.html`, `assets/` and `scripts/build_data.py` are adapted from [sthsci/cooked-whatif](https://github.com/sthsci/cooked-whatif), © 2026 Jiggle Marsian, MIT.
- Concept and design: "How cooked is your job?" by @Ananth7e.
- AI applicability scores: Kiran Tomlinson, Sonia Jaffe, Will Wang, Scott Counts and Siddharth Suri, *Working with AI: Measuring the Applicability of Generative AI to Occupations*, CC BY 4.0.
- Pay: Office for National Statistics, Annual Survey of Hours and Earnings, Open Government Licence v3.0.
- Programme names and links: ucl.ac.uk.

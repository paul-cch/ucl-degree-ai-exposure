"""
Editable assumptions for the "How exposed to AI is your UCL degree?" map.

Three tables live here:

1. OCCUPATIONS - the destination jobs. Each one is linked to
   * one or more US 2018 SOC codes, whose Microsoft "AI applicability" scores
     are averaged to give the job's x position, and
   * one UK SOC 2020 unit group, whose ONS ASHE full-time median annual pay
     gives the job's y position.
   The first block is the catalogue from the Imperial edition
   (sthsci/cooked-whatif, MIT). The second block adds the jobs UCL needs and
   Imperial does not: law, the built environment, education, arts, heritage,
   social research, therapies and dentistry.

2. BLOCKS - career blocks. Each is a mix of destination jobs for one kind of
   graduate (a computer scientist, a historian, a dentist), with the job
   families that count as "using the degree", two 0-100 ratings (applied,
   maths) and the academic and research jobs used for research degrees.

3. RULES - for every UCL department, an ordered list of (title pattern, blend
   of blocks). The first pattern that matches a programme's title wins; the
   last entry of each department is its default.

A programme's job mix is the weighted blend of its blocks, then TILTS ("with
Management Studies" and so on), then the research shift for MRes and doctoral
degrees. All of the shares are judgement calls made with Claude, not survey
data. Weights are normalised by the build script, so they only need to be
roughly right. To move a programme, edit its rule or block and rebuild.
"""

# key: (label, [US SOC 2018 codes], UK SOC 2020 code)
OCCUPATIONS = {
    # ===================== catalogue from the Imperial edition =====================
    # --- software, data, AI
    "swe":          ("Software developer",                 ["15-1252"], "2134"),
    "ml_eng":       ("Machine-learning engineer",          ["15-1252", "15-2051"], "2134"),
    "ai_res":       ("AI / computer-science researcher",   ["15-1221"], "2139"),
    "data_sci":     ("Data scientist",                     ["15-2051"], "2433"),
    "data_an":      ("Data analyst",                       ["15-2051"], "3544"),
    "cyber":        ("Cyber-security specialist",          ["15-1212"], "2135"),
    "sys_arch":     ("IT systems analyst / architect",     ["15-1211", "15-1241"], "2133"),
    "ux":           ("UX / digital product designer",      ["15-1255"], "2141"),
    "product_mgr":  ("Product / project manager",          ["13-1082"], "2440"),
    # --- finance, business, policy
    "quant":        ("Quantitative analyst",               ["13-2099"], "2422"),
    "fin_an":       ("Financial / investment analyst",     ["13-2051"], "2422"),
    "risk":         ("Financial risk analyst",             ["13-2054"], "2422"),
    "trader":       ("Trader / securities sales",          ["41-3031"], "3531"),
    "wealth":       ("Wealth / financial adviser",         ["13-2052"], "2422"),
    "actuary":      ("Actuary",                            ["15-2011"], "2433"),
    "statistician": ("Statistician",                       ["15-2041"], "2433"),
    "economist":    ("Economist",                          ["19-3011"], "2433"),
    "accountant":   ("Accountant / auditor",               ["13-2011"], "2421"),
    "consultant":   ("Management consultant",              ["13-1111"], "2431"),
    "fin_mgr":      ("Finance manager / director",         ["11-3031"], "1131"),
    "exec":         ("Senior manager",                     ["11-1021"], "1139"),
    "ceo":          ("Chief executive",                    ["11-1011"], "1111"),
    "marketing_mgr":("Marketing manager",                  ["11-2021"], "2432"),
    "marketing":    ("Marketing / market-research specialist", ["13-1161"], "2434"),
    "bizdev":       ("Business development / sales",       ["41-4011", "11-2022"], "3556"),
    "founder":      ("Start-up founder",                   ["11-1011"], "1259"),
    "supply":       ("Supply chain / logistics",           ["13-1081"], "1243"),
    "policy":       ("Policy analyst",                     ["19-3099"], "3560"),
    "patent":       ("Patent attorney",                    ["23-1011"], "2412"),
    "regulatory":   ("Regulatory / quality professional",  ["13-1041"], "2482"),
    # --- engineering
    "aero":         ("Aerospace engineer",                 ["17-2011"], "2126"),
    "mech":         ("Mechanical engineer",                ["17-2141"], "2122"),
    "civil":        ("Civil / structural engineer",        ["17-2051"], "2121"),
    "env_eng":      ("Environmental engineer",             ["17-2081"], "2129"),
    "water":        ("Hydrologist / water engineer",       ["19-2043", "17-2081"], "2129"),
    "transport_eng":("Transport planner",                  ["19-3051"], "2452"),
    "construction_pm": ("Construction project manager",    ["11-9021"], "2455"),
    "chem_eng":     ("Chemical / process engineer",        ["17-2041"], "2125"),
    "materials_eng":("Materials engineer",                 ["17-2131"], "2129"),
    "biomed_eng":   ("Biomedical engineer",                ["17-2031"], "2129"),
    "nuclear":      ("Nuclear engineer",                   ["17-2161"], "2129"),
    "energy_eng":   ("Energy / renewables engineer",       ["17-2199"], "2129"),
    "robotics":     ("Robotics / control engineer",        ["17-2199", "17-3024"], "2129"),
    "mining":       ("Mining / geological engineer",       ["17-2151"], "2129"),
    "petroleum":    ("Subsurface / petroleum engineer",    ["17-2171"], "2129"),
    "elec_eng":     ("Electrical / power engineer",        ["17-2071"], "2123"),
    "electronics":  ("Electronics engineer",               ["17-2072"], "2124"),
    "hw_eng":       ("Chip / hardware engineer",           ["17-2061"], "2124"),
    "industrial":   ("Industrial / operations engineer",   ["17-2112"], "2125"),
    "design":       ("Product / industrial designer",      ["27-1021"], "3429"),
    "eng_mgr":      ("Engineering manager",                ["11-9041"], "2127"),
    "rnd_mgr":      ("R&D manager",                        ["11-9121"], "2161"),
    # --- science
    "chemist":      ("Chemist",                            ["19-2031"], "2111"),
    "biochemist":   ("Biochemist / biophysicist",          ["19-1021"], "2113"),
    "biologist":    ("Biological scientist",               ["19-1029"], "2112"),
    "microbio":     ("Microbiologist",                     ["19-1022"], "2112"),
    "ecologist":    ("Ecologist / wildlife biologist",     ["19-1023"], "2112"),
    "conservation": ("Conservation scientist",             ["19-1031"], "2151"),
    "env_sci":      ("Environmental scientist / consultant", ["19-2041"], "2152"),
    "plant_sci":    ("Plant / soil scientist",             ["19-1013"], "2112"),
    "food_sci":     ("Food scientist",                     ["19-1012"], "2112"),
    "physicist":    ("Physicist",                          ["19-2012"], "2114"),
    "astro":        ("Astronomer / space scientist",       ["19-2011"], "2114"),
    "climate":      ("Climate / atmospheric scientist",    ["19-2021"], "2114"),
    "geosci":       ("Geoscientist",                       ["19-2042"], "2114"),
    "materials_sci":("Materials scientist",                ["19-2032"], "2114"),
    "mathematician":("Mathematician",                      ["15-2021"], "2433"),
    "med_sci":      ("Medical / biomedical scientist",     ["19-1042"], "2113"),
    "epi":          ("Epidemiologist",                     ["19-1041"], "2113"),
    "lab_tech":     ("Laboratory technician",              ["19-4021"], "3111"),
    "clin_res":     ("Clinical research / trials",         ["11-9121", "19-1042"], "2119"),
    "psych":        ("Clinical psychologist",              ["19-3033"], "2225"),
    # --- health
    "gp":           ("GP / junior doctor",                 ["29-1215", "29-1216"], "2211"),
    "specialist":   ("Hospital specialist doctor",         ["29-1211", "29-1212", "29-1213", "29-1214", "29-1217",
                                                            "29-1218", "29-1221", "29-1222", "29-1223", "29-1224",
                                                            "29-1229"], "2212"),
    "surgeon":      ("Surgeon",                            ["29-1241", "29-1242", "29-1243"], "2212"),
    "sonographer":  ("Sonographer / clinical physiologist", ["29-2032", "29-2031"], "2254"),
    "med_physicist":("Medical physicist / clinical scientist", ["29-2036", "19-2012"], "2119"),
    "nurse_spec":   ("Specialist nurse / advanced practitioner", ["29-1171", "29-1141"], "2233"),
    "health_mgr":   ("Healthcare manager",                 ["11-9111"], "1171"),
    "public_health":("Public-health specialist",           ["19-1041", "21-1091"], "2259"),
    "dietitian":    ("Dietitian / nutritionist",           ["29-1031"], "2229"),
    # --- media, education
    "sci_writer":   ("Science writer",                     ["27-3043", "27-3042"], "3412"),
    "journalist":   ("Journalist",                         ["27-3023"], "2492"),
    "editor":       ("Editor",                             ["27-3041"], "2491"),
    "pr":           ("PR / communications",                ["27-3031"], "2493"),
    "producer":     ("Media producer",                     ["27-2012"], "3416"),
    "museum":       ("Museum curator / outreach",          ["25-4012"], "2472"),
    "translator":   ("Translator / interpreter",           ["27-3091"], "3412"),
    "teacher":      ("Secondary-school teacher",           ["25-2031"], "2313"),
    # --- academia (UK pay: higher-education teaching professionals)
    "lect_eng":     ("Lecturer / academic (engineering)",  ["25-1032"], "2311"),
    "lect_cs":      ("Lecturer / academic (computing)",    ["25-1021"], "2311"),
    "lect_math":    ("Lecturer / academic (maths)",        ["25-1022"], "2311"),
    "lect_bio":     ("Lecturer / academic (biology)",      ["25-1042"], "2311"),
    "lect_chem":    ("Lecturer / academic (chemistry)",    ["25-1052"], "2311"),
    "lect_phys":    ("Lecturer / academic (physics)",      ["25-1054"], "2311"),
    "lect_earth":   ("Lecturer / academic (earth science)", ["25-1051"], "2311"),
    "lect_env":     ("Lecturer / academic (environment)",  ["25-1053"], "2311"),
    "lect_health":  ("Lecturer / academic (medicine)",     ["25-1071"], "2311"),
    "lect_bus":     ("Lecturer / academic (business)",     ["25-1011"], "2311"),
    "lect_econ":    ("Lecturer / academic (economics)",    ["25-1063"], "2311"),
    "lect_comm":    ("Lecturer / academic (communication)", ["25-1122"], "2311"),
    "lect_lang":    ("Lecturer / academic (languages)",    ["25-1124"], "2311"),

    # ===================== added for UCL =====================
    # --- law, government, social research
    "solicitor":    ("Solicitor / lawyer",                 ["23-1011"], "2412"),
    "barrister":    ("Barrister / judge",                  ["23-1011", "23-1023"], "2411"),
    "paralegal":    ("Paralegal / legal assistant",        ["23-2011"], "3520"),
    "civil_servant":("Civil servant / public administrator", ["13-1199", "11-3012"], "3560"),
    "pol_sci":      ("Political / international-affairs analyst", ["19-3094"], "2115"),
    "social_res":   ("Social researcher",                  ["19-3041", "19-3022"], "2115"),
    "ngo":          ("Charity / NGO programme officer",    ["11-9151", "13-1131"], "3560"),
    "geographer":   ("Geographer",                         ["19-3092"], "2115"),
    "anthropologist": ("Anthropologist / ethnographer",    ["19-3091"], "2115"),
    # --- business
    "hr":           ("HR / people specialist",             ["13-1071"], "3571"),
    "project_officer": ("Project / programme officer",     ["13-1199"], "3543"),
    "underwriter":  ("Insurance underwriter",              ["13-2053"], "3532"),
    # --- built environment
    "architect":    ("Architect",                          ["17-1011"], "2451"),
    "landscape":    ("Landscape architect",                ["17-1012"], "2451"),
    "arch_tech":    ("Architectural / BIM technologist",   ["17-3011"], "3120"),
    "planner":      ("Town / urban planner",               ["19-3051"], "2452"),
    "surveyor":     ("Chartered surveyor / property manager", ["11-9141"], "2454"),
    "qs":           ("Quantity surveyor / cost consultant", ["13-1051"], "2453"),
    "land_surveyor":("Land / hydrographic surveyor",       ["17-1022"], "2454"),
    "gis":          ("GIS / geospatial analyst",           ["17-1021"], "3544"),
    "marine":       ("Marine engineer / naval architect",  ["17-2121"], "2129"),
    "network":      ("Network / telecoms engineer",        ["15-1241", "15-1244"], "2137"),
    # --- arts, heritage, media
    "artist":       ("Fine artist",                        ["27-1013"], "3411"),
    "graphic":      ("Graphic designer",                   ["27-1024"], "2142"),
    "animator":     ("Animator / 3D and games artist",     ["27-1014"], "2142"),
    "exhibit":      ("Exhibition / set designer",          ["27-1027"], "3429"),
    "film":         ("Film / video maker",                 ["27-4032", "27-4031"], "3417"),
    "sound":        ("Sound designer / audio producer",    ["27-4014", "27-4011"], "3417"),
    "author":       ("Writer / author",                    ["27-3043"], "3412"),
    "conservator":  ("Conservator",                        ["25-4013"], "2472"),
    "archivist":    ("Archivist / records manager",        ["25-4011"], "2472"),
    "librarian":    ("Librarian / information professional", ["25-4022"], "2471"),
    "archaeologist":("Archaeologist",                      ["19-3091"], "2115"),
    "historian":    ("Historian / heritage researcher",    ["19-3093"], "2115"),
    # --- education
    "primary_teacher": ("Primary-school teacher",          ["25-2021"], "2314"),
    "early_years":  ("Early-years teacher",                ["25-2011", "25-2012"], "2315"),
    "sen_teacher":  ("Special-needs teacher",              ["25-2052", "25-2057", "25-2058"], "2316"),
    "head":         ("Head teacher / school leader",       ["11-9032"], "2321"),
    "edu_mgr":      ("Education manager / university administrator", ["11-9033"], "2322"),
    "edu_adviser":  ("Education adviser / learning designer", ["25-9031"], "2323"),
    "tefl":         ("English-language (TESOL) teacher",   ["25-3011"], "2317"),
    # --- psychology, therapy, care
    "edu_psych":    ("Educational psychologist",           ["19-3034"], "2226"),
    "psych_res":    ("Research / assistant psychologist",  ["19-3039"], "2226"),
    "behav":        ("Behavioural / occupational psychologist", ["19-3032"], "2226"),
    "therapist":    ("Psychotherapist / CBT therapist",    ["21-1013", "21-1018"], "2224"),
    "counsellor":   ("Wellbeing practitioner / counsellor", ["21-1018"], "3224"),
    "social_worker":("Social worker",                      ["21-1021", "21-1022"], "2461"),
    # --- clinical professions
    "dentist":      ("Dentist",                            ["29-1021"], "2253"),
    "dental_spec":  ("Specialist dentist",                 ["29-1022", "29-1023", "29-1024"], "2253"),
    "pharmacist":   ("Pharmacist",                         ["29-1051"], "2251"),
    "physio":       ("Physiotherapist",                    ["29-1123"], "2221"),
    "slt":          ("Speech and language therapist",      ["29-1127"], "2223"),
    "audiologist":  ("Audiologist",                        ["29-1181"], "2259"),
    "orthoptist":   ("Orthoptist / optometrist",           ["29-1041"], "2259"),
    "exercise":     ("Sport and exercise scientist",       ["29-1128"], "2259"),
    "bioinf":       ("Bioinformatician / computational biologist", ["15-2051", "19-1029"], "2113"),
    # --- public safety
    "police":       ("Police officer / detective",         ["33-3051", "33-3021"], "3312"),
    "intel":        ("Intelligence / crime analyst",       ["33-3021"], "3319"),
    "forensic":     ("Forensic scientist",                 ["19-4092"], "2119"),
    "emergency":    ("Emergency / disaster-risk planner",  ["11-9161"], "3319"),
    # --- academia
    "lect_law":     ("Lecturer / academic (law)",          ["25-1112"], "2311"),
    "lect_hist":    ("Lecturer / academic (history)",      ["25-1125"], "2311"),
    "lect_lit":     ("Lecturer / academic (English)",      ["25-1123"], "2311"),
    "lect_phil":    ("Lecturer / academic (philosophy)",   ["25-1126"], "2311"),
    "lect_art":     ("Lecturer / academic (art)",          ["25-1121"], "2311"),
    "lect_edu":     ("Lecturer / academic (education)",    ["25-1081"], "2311"),
    "lect_soc":     ("Lecturer / academic (sociology)",    ["25-1067"], "2311"),
    "lect_pol":     ("Lecturer / academic (politics)",     ["25-1065"], "2311"),
    "lect_psy":     ("Lecturer / academic (psychology)",   ["25-1066"], "2311"),
    "lect_anth":    ("Lecturer / academic (anthropology and archaeology)", ["25-1061"], "2311"),
    "lect_geog":    ("Lecturer / academic (geography)",    ["25-1064"], "2311"),
    "lect_arch":    ("Lecturer / academic (architecture)", ["25-1031"], "2311"),
    "lect_area":    ("Lecturer / academic (area studies)", ["25-1062"], "2311"),
    "lect_lib":     ("Lecturer / academic (information studies)", ["25-1082"], "2311"),

    # ===================== added after the course-page review =====================
    # Destinations that course pages named and the catalogue lacked.
    "actor":        ("Actor / performer",                  ["27-2011"], "3413"),
    "musician":     ("Musician / music teacher",           ["27-2042", "25-3021"], "3415"),
    "arts_mgr":     ("Arts / heritage manager",            ["11-9072", "13-1011"], "3416"),
    "game_designer":("Game / interactive-experience designer", ["15-1255", "27-1014"], "2141"),
    "clergy":       ("Faith / community leader",           ["21-2011"], "2463"),
    "youth_worker": ("Youth / community / family support worker", ["21-1093"], "3221"),
    "hosp_mgr":     ("Hospitality / tourism manager",      ["11-9081", "11-9051"], "1221"),
    "retail_mgr":   ("Retail manager",                     ["41-1011"], "1150"),
    "facilities_mgr": ("Facilities / built-asset manager", ["11-3013"], "1251"),
    "housing_officer": ("Housing officer",                 ["11-9141", "21-1093"], "3223"),
    "urban_designer": ("Urban designer",                   ["19-3051", "17-1012"], "2452"),
    "sustainability": ("Sustainability consultant / manager", ["13-1199", "19-2041"], "2152"),
    "bldg_services":("Building-services engineer",         ["17-2141", "17-2071"], "2129"),
    "systems_eng":  ("Systems engineer",                   ["17-2112", "17-2199"], "2129"),
    "cat_model":    ("Catastrophe modeller / risk analyst (insurance)", ["15-2011", "13-2054"], "2433"),
    "ins_broker":   ("Insurance broker",                   ["41-3021"], "3531"),
    "tax_adviser":  ("Tax adviser",                        ["13-2082", "13-2011"], "2423"),
    "occ_therapist":("Occupational therapist",             ["29-1122"], "2222"),
    "radiographer": ("Radiographer",                       ["29-2034", "29-2035"], "2254"),
    "midwife":      ("Midwife",                            ["29-1161"], "2231"),
    "arts_therapist": ("Music / arts therapist",           ["29-1129"], "2229"),
    "osteopath":    ("Osteopath / chiropractor",           ["29-1011"], "2229"),
}

# Reference jobs from the original chart, drawn as faint context markers.
REFERENCE_JOBS = {
    "Translator": (["27-3091"], "3412"),
    "Customer service": (["43-4051"], "7211"),
    "Writer": (["27-3043"], "3412"),
    "Software developer": (["15-1252"], "2134"),
    "Data scientist": (["15-2051"], "2433"),
    "Pharmacist": (["29-1051"], "2251"),
    "Accountant": (["13-2011"], "2421"),
    "Teacher": (["25-2031"], "2313"),
    "Hospital doctor": (["29-1216"], "2212"),
    "Nurse": (["29-1141"], "2237"),
    "Paramedic": (["29-2043"], "2255"),
    "Electrician": (["47-2111"], "5241"),
    "Nursing assistant": (["31-1131"], "6131"),
    "Cashier": (["41-2011"], "7112"),
}

# Job families, used for career breadth, the off-curriculum share and the
# finance/consulting and academic shares.
FAMILY = {
    **{k: "Software" for k in ["swe", "ml_eng", "ai_res", "cyber", "sys_arch"]},
    **{k: "Data & maths" for k in ["data_sci", "data_an", "statistician", "mathematician", "actuary"]},
    **{k: "Finance" for k in ["quant", "fin_an", "risk", "trader", "wealth", "accountant", "fin_mgr", "underwriter"]},
    **{k: "Business" for k in ["consultant", "exec", "ceo", "marketing_mgr", "marketing", "bizdev", "founder",
                               "supply", "product_mgr", "hr", "project_officer"]},
    **{k: "Policy & social research" for k in ["policy", "economist", "civil_servant", "pol_sci", "social_res", "ngo",
                                               "geographer", "anthropologist"]},
    **{k: "Law & regulation" for k in ["patent", "regulatory", "solicitor", "barrister", "paralegal"]},
    **{k: "Engineering" for k in ["aero", "mech", "civil", "env_eng", "water", "transport_eng", "construction_pm",
                                  "chem_eng", "materials_eng", "biomed_eng", "nuclear", "energy_eng", "robotics",
                                  "mining", "petroleum", "elec_eng", "electronics", "hw_eng", "industrial", "eng_mgr",
                                  "marine", "network"]},
    **{k: "Built environment" for k in ["architect", "landscape", "arch_tech", "planner", "surveyor", "qs",
                                        "land_surveyor", "gis"]},
    **{k: "Design" for k in ["design", "ux", "graphic", "animator", "exhibit"]},
    "rnd_mgr": "R&D management",
    **{k: "Physical science" for k in ["chemist", "physicist", "astro", "geosci", "materials_sci"]},
    **{k: "Life science" for k in ["biochemist", "biologist", "microbio", "plant_sci", "food_sci", "med_sci", "epi",
                                   "lab_tech", "clin_res", "bioinf"]},
    **{k: "Environment" for k in ["ecologist", "conservation", "env_sci", "climate"]},
    **{k: "Clinical & health" for k in ["gp", "specialist", "surgeon", "sonographer", "med_physicist", "nurse_spec",
                                        "health_mgr", "public_health", "dietitian", "dentist", "dental_spec",
                                        "pharmacist", "physio", "slt", "audiologist", "orthoptist", "exercise"]},
    **{k: "Psychology & care" for k in ["psych", "edu_psych", "psych_res", "behav", "therapist", "counsellor",
                                        "social_worker"]},
    **{k: "Media" for k in ["sci_writer", "journalist", "editor", "pr", "producer", "translator", "film", "sound",
                            "author"]},
    **{k: "Arts & heritage" for k in ["artist", "museum", "conservator", "archivist", "librarian", "archaeologist",
                                      "historian"]},
    **{k: "School teaching" for k in ["teacher", "primary_teacher"]},
    **{k: "Education" for k in ["early_years", "sen_teacher", "head", "edu_mgr", "edu_adviser", "tefl"]},
    **{k: "Public safety" for k in ["police", "intel", "forensic", "emergency"]},
    **{k: "Academia" for k in OCCUPATIONS if k.startswith("lect_")},
    **{k: "Arts & heritage" for k in ["actor", "musician", "arts_mgr"]},
    "game_designer": "Design",
    **{k: "Psychology & care" for k in ["clergy", "youth_worker"]},
    **{k: "Business" for k in ["hosp_mgr", "retail_mgr", "facilities_mgr"]},
    **{k: "Built environment" for k in ["housing_officer", "urban_designer"]},
    "sustainability": "Environment",
    **{k: "Engineering" for k in ["bldg_services", "systems_eng"]},
    **{k: "Finance" for k in ["cat_model", "ins_broker", "tax_adviser"]},
    **{k: "Clinical & health" for k in ["occ_therapist", "radiographer", "midwife", "arts_therapist", "osteopath"]},
}

# =============================================================================
# Career blocks
# =============================================================================
BLOCKS = {}


def B(name, home, applied, maths, lect, sci, stem, **mix):
    """home: job families that count as using the degree. applied / maths: 0-100 ratings.
    lect, sci: the academic and the research job that research degrees shift towards.
    stem: research degrees also feed R&D management (True) or policy work (False)."""
    BLOCKS[name] = dict(mix=mix, home=home.split("|"), applied=applied, maths=maths, lect=lect, sci=sci, stem=stem)


# --- computing, data, maths
B("cs", "Software|Data & maths", 70, 78, "lect_cs", "ai_res", True,
  swe=.50, ml_eng=.10, quant=.08, fin_an=.05, data_sci=.07, consultant=.05, product_mgr=.05, founder=.03, cyber=.03, sys_arch=.04)
B("ai", "Software|Data & maths", 68, 88, "lect_cs", "ai_res", True,
  swe=.30, ml_eng=.30, ai_res=.08, data_sci=.14, quant=.08, product_mgr=.04, consultant=.04, founder=.02)
B("datasci", "Data & maths|Software", 65, 85, "lect_math", "statistician", True,
  data_sci=.35, data_an=.15, ml_eng=.12, swe=.10, statistician=.08, quant=.08, consultant=.07, fin_an=.05)
B("stats", "Data & maths|Finance", 45, 95, "lect_math", "statistician", True,
  statistician=.20, data_sci=.22, actuary=.12, quant=.10, fin_an=.10, data_an=.10, risk=.05, consultant=.06, swe=.05)
B("maths", "Data & maths|Finance", 30, 98, "lect_math", "mathematician", True,
  quant=.15, fin_an=.12, actuary=.10, data_sci=.12, swe=.10, consultant=.08, accountant=.06, economist=.04,
  statistician=.06, teacher=.07, mathematician=.05, risk=.05)
B("security", "Software", 80, 65, "lect_cs", "ai_res", True,
  cyber=.50, swe=.15, sys_arch=.10, consultant=.10, network=.08, risk=.04, intel=.03)
B("hci", "Design|Software|Psychology & care", 75, 40, "lect_cs", "psych_res", True,
  ux=.50, product_mgr=.15, swe=.12, psych_res=.05, data_an=.06, design=.07, consultant=.05)
B("robotics", "Engineering|Software", 75, 82, "lect_eng", "ai_res", True,
  robotics=.30, ml_eng=.20, swe=.20, electronics=.06, mech=.06, ai_res=.06, product_mgr=.04, founder=.04, quant=.04)
# --- finance, economics, business
B("finmath", "Finance|Data & maths", 70, 92, "lect_math", "mathematician", True,
  quant=.35, risk=.15, fin_an=.20, trader=.08, data_sci=.08, actuary=.06, swe=.08)
B("finance", "Finance", 85, 60, "lect_bus", "economist", False,
  fin_an=.35, risk=.08, accountant=.12, consultant=.12, trader=.06, wealth=.06, fin_mgr=.06, quant=.05, data_an=.05, bizdev=.05)
B("accounting", "Finance", 90, 50, "lect_bus", "economist", False,
  accountant=.50, fin_an=.15, fin_mgr=.10, consultant=.10, risk=.05, data_an=.05, wealth=.05)
B("fintech", "Finance|Software", 82, 65, "lect_bus", "economist", True,
  fin_an=.22, swe=.18, data_sci=.12, product_mgr=.10, risk=.08, quant=.08, consultant=.10, founder=.06, cyber=.03, regulatory=.03)
B("econ", "Policy & social research|Finance", 50, 75, "lect_econ", "economist", False,
  economist=.15, fin_an=.22, consultant=.15, accountant=.08, data_an=.10, policy=.08, quant=.05, risk=.05,
  civil_servant=.05, data_sci=.04, marketing=.03)
B("mgmt", "Business", 85, 40, "lect_bus", "economist", False,
  consultant=.25, marketing=.12, bizdev=.12, product_mgr=.12, fin_an=.10, accountant=.05, hr=.05, founder=.06,
  supply=.05, data_an=.04, exec=.04)
B("mba", "Business", 95, 40, "lect_bus", "economist", False,
  exec=.30, consultant=.22, fin_mgr=.10, marketing_mgr=.10, product_mgr=.10, founder=.10, ceo=.04, bizdev=.04)
B("entrepreneurship", "Business", 90, 35, "lect_bus", "economist", False,
  founder=.30, product_mgr=.18, bizdev=.15, consultant=.15, marketing=.10, fin_an=.07, exec=.05)
B("marketing", "Business", 88, 45, "lect_bus", "economist", False,
  marketing=.35, marketing_mgr=.12, data_an=.13, pr=.08, bizdev=.10, consultant=.10, product_mgr=.07, ux=.05)
B("analytics", "Business|Data & maths", 85, 70, "lect_bus", "statistician", False,
  data_an=.25, data_sci=.22, consultant=.18, product_mgr=.08, marketing=.08, fin_an=.08, swe=.05, supply=.06)
B("hrblock", "Business|Psychology & care", 88, 45, "lect_bus", "behav", False,
  hr=.40, consultant=.20, data_an=.15, behav=.10, exec=.05, product_mgr=.10)
B("projmgmt", "Business|Engineering", 88, 40, "lect_bus", "economist", False,
  product_mgr=.35, construction_pm=.15, consultant=.15, eng_mgr=.15, exec=.08, supply=.07, project_officer=.05)
B("techmgmt", "Business|Engineering", 88, 50, "lect_bus", "economist", True,
  eng_mgr=.28, product_mgr=.25, consultant=.15, industrial=.08, sys_arch=.08, exec=.06, supply=.05, founder=.05)
# --- physical sciences
B("physics", "Physical science", 28, 92, "lect_phys", "physicist", True,
  physicist=.12, swe=.15, data_sci=.12, quant=.12, fin_an=.08, consultant=.07, teacher=.06, ml_eng=.06,
  electronics=.05, energy_eng=.05, astro=.03, med_physicist=.04, accountant=.05)
B("space", "Physical science|Engineering", 60, 85, "lect_phys", "astro", True,
  aero=.25, astro=.12, physicist=.10, electronics=.12, swe=.12, data_sci=.08, eng_mgr=.06, robotics=.05, consultant=.05, product_mgr=.05)
B("chem", "Physical science|Life science", 40, 55, "lect_chem", "chemist", True,
  chemist=.25, lab_tech=.08, chem_eng=.05, materials_sci=.06, regulatory=.06, patent=.04, data_an=.06, fin_an=.07,
  consultant=.07, accountant=.06, teacher=.07, sci_writer=.03, med_sci=.06, bizdev=.04)
B("earth", "Physical science|Environment|Engineering", 55, 60, "lect_earth", "geosci", True,
  geosci=.28, env_sci=.15, mining=.06, petroleum=.05, water=.06, climate=.05, data_an=.08, energy_eng=.06,
  consultant=.07, fin_an=.05, teacher=.05, civil=.04)
B("materials", "Physical science|Engineering", 65, 62, "lect_eng", "materials_sci", True,
  materials_sci=.25, materials_eng=.22, chemist=.08, energy_eng=.10, rnd_mgr=.06, data_sci=.07, consultant=.08,
  patent=.04, fin_an=.05, industrial=.05)
B("nano", "Physical science|Engineering", 62, 75, "lect_eng", "materials_sci", True,
  materials_sci=.22, electronics=.18, physicist=.12, hw_eng=.10, materials_eng=.10, rnd_mgr=.06, data_sci=.06,
  consultant=.06, patent=.04, biomed_eng=.06)
# --- life sciences
B("bio", "Life science|Environment", 38, 35, "lect_bio", "biologist", True,
  biologist=.18, med_sci=.12, lab_tech=.10, ecologist=.06, biochemist=.06, clin_res=.06, sci_writer=.04, teacher=.08,
  consultant=.07, data_an=.07, fin_an=.05, regulatory=.04, marketing=.04, env_sci=.03)
B("biochem", "Life science", 40, 42, "lect_bio", "biochemist", True,
  biochemist=.22, med_sci=.15, lab_tech=.10, clin_res=.07, regulatory=.06, patent=.03, data_an=.07, consultant=.08,
  fin_an=.06, teacher=.06, sci_writer=.04, biologist=.06)
B("biomed", "Life science|Clinical & health", 50, 35, "lect_health", "med_sci", True,
  med_sci=.25, biochemist=.08, lab_tech=.12, clin_res=.12, regulatory=.06, gp=.06, data_an=.06, consultant=.07,
  health_mgr=.05, sci_writer=.04, teacher=.04, bizdev=.05)
B("neuro", "Life science|Psychology & care", 42, 40, "lect_bio", "med_sci", True,
  med_sci=.25, psych_res=.08, lab_tech=.10, clin_res=.10, data_sci=.08, gp=.05, consultant=.07, sci_writer=.04,
  regulatory=.04, teacher=.04, biologist=.08, data_an=.07)
B("drug", "Life science|Physical science", 60, 40, "lect_health", "med_sci", True,
  med_sci=.22, chemist=.10, clin_res=.15, regulatory=.12, biochemist=.08, lab_tech=.08, patent=.04, consultant=.07,
  bizdev=.06, data_an=.04, pharmacist=.04)
B("pharmareg", "Life science|Law & regulation", 88, 35, "lect_health", "med_sci", True,
  regulatory=.50, clin_res=.15, med_sci=.10, pharmacist=.10, chemist=.08, industrial=.07)
B("bioinf", "Life science|Data & maths", 55, 75, "lect_bio", "bioinf", True,
  bioinf=.35, data_sci=.18, med_sci=.15, biologist=.08, swe=.10, statistician=.07, clin_res=.07)
B("ecology", "Environment|Life science", 50, 35, "lect_bio", "ecologist", True,
  ecologist=.30, conservation=.22, env_sci=.15, biologist=.08, policy=.06, ngo=.06, data_an=.05, teacher=.04, sci_writer=.04)
B("bioanth", "Life science|Policy & social research|Arts & heritage", 35, 30, "lect_anth", "anthropologist", False,
  anthropologist=.15, biologist=.10, archaeologist=.08, museum=.06, med_sci=.08, lab_tech=.06, data_an=.08, teacher=.07,
  sci_writer=.05, consultant=.07, public_health=.07, social_res=.06, policy=.07)
# --- clinical professions
B("medicine", "Clinical & health", 92, 25, "lect_health", "clin_res", True,
  gp=.45, specialist=.40, surgeon=.10, lect_health=.03, public_health=.02)
B("clinical", "Clinical & health|Life science", 85, 30, "lect_health", "clin_res", True,
  specialist=.55, gp=.15, surgeon=.10, clin_res=.08, lect_health=.07, health_mgr=.05)
B("surgery", "Clinical & health", 90, 28, "lect_health", "clin_res", True,
  surgeon=.55, specialist=.25, clin_res=.08, lect_health=.07, gp=.05)
B("ophthal", "Clinical & health|Life science", 85, 30, "lect_health", "med_sci", True,
  specialist=.50, orthoptist=.15, surgeon=.15, clin_res=.10, med_sci=.10)
B("dentistry", "Clinical & health", 92, 25, "lect_health", "clin_res", True,
  dental_spec=.55, dentist=.35, lect_health=.06, health_mgr=.04)
B("pharmacy", "Clinical & health|Life science", 92, 35, "lect_health", "med_sci", True,
  pharmacist=.78, regulatory=.05, clin_res=.05, med_sci=.04, health_mgr=.04, bizdev=.04)
B("nursing", "Clinical & health", 92, 25, "lect_health", "clin_res", True,
  nurse_spec=.70, health_mgr=.12, specialist=.08, clin_res=.05, lect_health=.05)
B("physio", "Clinical & health", 90, 25, "lect_health", "clin_res", True,
  physio=.75, exercise=.05, health_mgr=.08, lect_health=.06, clin_res=.06)
B("sportmed", "Clinical & health|Life science", 75, 30, "lect_health", "exercise", True,
  physio=.25, exercise=.25, specialist=.15, gp=.10, med_sci=.08, health_mgr=.05, teacher=.04, clin_res=.08)
B("slt", "Clinical & health", 92, 15, "lect_health", "psych_res", False,
  slt=.85, edu_adviser=.05, lect_health=.05, health_mgr=.05)
B("audiology", "Clinical & health", 90, 35, "lect_health", "med_sci", True,
  audiologist=.75, med_physicist=.05, health_mgr=.07, lect_health=.05, clin_res=.08)
B("orthoptics", "Clinical & health", 92, 25, "lect_health", "med_sci", True,
  orthoptist=.85, health_mgr=.05, clin_res=.05, lect_health=.05)
B("dietetics", "Clinical & health", 92, 30, "lect_health", "med_sci", True,
  dietitian=.80, public_health=.08, health_mgr=.05, food_sci=.07)
B("nutrition", "Clinical & health|Life science", 70, 30, "lect_health", "med_sci", True,
  dietitian=.35, public_health=.20, food_sci=.12, med_sci=.10, clin_res=.08, health_mgr=.05, marketing=.05, sci_writer=.05)
# --- population health
B("pubhealth", "Clinical & health|Life science|Policy & social research", 68, 55, "lect_health", "epi", True,
  public_health=.28, epi=.18, policy=.12, health_mgr=.12, ngo=.08, data_an=.08, clin_res=.06, statistician=.04, consultant=.04)
B("epi", "Life science|Clinical & health|Data & maths", 62, 75, "lect_health", "epi", True,
  epi=.25, statistician=.18, data_sci=.22, public_health=.10, clin_res=.10, data_an=.10, health_mgr=.05)
B("globalhealth", "Clinical & health|Policy & social research", 70, 40, "lect_health", "epi", False,
  public_health=.25, ngo=.22, policy=.15, epi=.10, health_mgr=.10, consultant=.06, pol_sci=.06, clin_res=.06)
B("healthmgmt", "Clinical & health|Business", 88, 40, "lect_bus", "economist", False,
  health_mgr=.40, consultant=.22, fin_an=.06, product_mgr=.08, bizdev=.08, exec=.08, policy=.04, data_an=.04)
B("healthecon", "Policy & social research|Clinical & health|Data & maths", 70, 75, "lect_econ", "economist", False,
  economist=.35, data_an=.12, statistician=.12, consultant=.15, policy=.10, public_health=.08, regulatory=.08)
B("clintrials", "Life science|Clinical & health", 80, 60, "lect_health", "clin_res", True,
  clin_res=.50, statistician=.12, regulatory=.15, med_sci=.08, data_an=.07, health_mgr=.08)
B("medphys", "Clinical & health|Physical science|Engineering", 70, 78, "lect_phys", "med_physicist", True,
  med_physicist=.40, biomed_eng=.18, physicist=.05, sonographer=.07, data_sci=.08, ml_eng=.07, swe=.07, regulatory=.04, consultant=.04)
B("biomedeng", "Engineering|Clinical & health", 70, 62, "lect_eng", "biomed_eng", True,
  biomed_eng=.35, med_physicist=.08, mech=.07, regulatory=.08, swe=.08, data_sci=.07, consultant=.08, product_mgr=.05,
  clin_res=.05, rnd_mgr=.04, fin_an=.05)
B("healthai", "Software|Data & maths|Clinical & health|Life science", 72, 82, "lect_cs", "ai_res", True,
  ml_eng=.25, data_sci=.25, swe=.12, biomed_eng=.10, med_physicist=.06, bioinf=.08, clin_res=.05, product_mgr=.05, health_mgr=.04)
# --- psychology and language sciences
B("psych", "Psychology & care", 50, 40, "lect_psy", "psych_res", False,
  psych=.12, psych_res=.12, therapist=.08, counsellor=.08, edu_psych=.04, hr=.10, marketing=.08, teacher=.06,
  social_worker=.05, data_an=.07, consultant=.06, behav=.04, ux=.05, project_officer=.05)
B("clinpsych", "Psychology & care", 95, 30, "lect_psy", "psych_res", False,
  psych=.88, lect_psy=.05, health_mgr=.07)
B("edpsychpro", "Psychology & care|Education", 95, 30, "lect_psy", "psych_res", False,
  edu_psych=.88, lect_psy=.05, edu_adviser=.07)
B("therapy", "Psychology & care", 92, 15, "lect_psy", "psych_res", False,
  therapist=.45, counsellor=.35, psych=.08, social_worker=.06, health_mgr=.06)
B("cogneuro", "Psychology & care|Life science|Data & maths", 40, 55, "lect_psy", "psych_res", True,
  psych_res=.20, med_sci=.15, data_sci=.15, ux=.08, psych=.08, ml_eng=.06, clin_res=.08, consultant=.06, behav=.06, data_an=.08)
B("behaviour", "Psychology & care|Policy & social research|Clinical & health", 72, 40, "lect_psy", "behav", False,
  behav=.20, public_health=.18, policy=.15, consultant=.15, marketing=.10, ux=.08, psych_res=.08, hr=.06)
B("linguistics", "Media|Education|School teaching", 30, 30, "lect_lang", "psych_res", False,
  slt=.06, tefl=.08, teacher=.10, translator=.08, editor=.08, marketing=.10, data_an=.08, swe=.06, pr=.07,
  edu_adviser=.05, hr=.05, project_officer=.07, psych_res=.06, civil_servant=.06)
B("langsci", "Psychology & care|Clinical & health|Education", 45, 40, "lect_psy", "psych_res", False,
  slt=.15, psych_res=.20, audiologist=.05, data_sci=.10, ml_eng=.08, teacher=.08, edu_adviser=.08, clin_res=.08,
  tefl=.05, data_an=.08, sen_teacher=.05)
# --- engineering
B("civil", "Engineering|Built environment", 80, 70, "lect_eng", "civil", True,
  civil=.45, construction_pm=.10, env_eng=.07, water=.06, transport_eng=.05, consultant=.07, fin_an=.06, eng_mgr=.05,
  qs=.03, product_mgr=.03, energy_eng=.03)
B("mech", "Engineering", 78, 78, "lect_eng", "mech", True,
  mech=.38, aero=.06, energy_eng=.07, robotics=.06, industrial=.06, eng_mgr=.05, consultant=.08, fin_an=.08, swe=.06,
  product_mgr=.05, design=.03, marine=.02)
B("chemeng", "Engineering|Physical science", 75, 75, "lect_eng", "chem_eng", True,
  chem_eng=.40, energy_eng=.10, industrial=.07, env_eng=.05, consultant=.10, fin_an=.08, data_an=.05, eng_mgr=.05,
  regulatory=.04, supply=.03, materials_eng=.03)
B("biochemeng", "Engineering|Life science", 75, 62, "lect_eng", "biochemist", True,
  chem_eng=.25, biochemist=.12, med_sci=.10, regulatory=.12, industrial=.08, clin_res=.05, consultant=.08, bizdev=.06,
  rnd_mgr=.05, fin_an=.05, product_mgr=.04)
B("eee", "Engineering|Software", 75, 85, "lect_eng", "electronics", True,
  electronics=.22, elec_eng=.15, hw_eng=.10, swe=.15, network=.08, ml_eng=.06, robotics=.05, consultant=.07, fin_an=.07, product_mgr=.05)
B("telecom", "Engineering|Software", 80, 78, "lect_eng", "electronics", True,
  network=.35, electronics=.20, swe=.15, hw_eng=.05, product_mgr=.08, consultant=.07, data_sci=.05, sys_arch=.05)
B("marine", "Engineering", 85, 75, "lect_eng", "marine", True,
  marine=.55, mech=.15, eng_mgr=.08, energy_eng=.07, consultant=.05, product_mgr=.05, design=.05)
B("energy", "Engineering|Environment|Policy & social research", 72, 60, "lect_env", "energy_eng", True,
  energy_eng=.30, env_eng=.10, elec_eng=.08, data_sci=.10, consultant=.12, policy=.10, economist=.06, env_sci=.06,
  product_mgr=.04, fin_an=.04)
B("transport", "Engineering|Built environment", 80, 60, "lect_eng", "transport_eng", True,
  transport_eng=.45, planner=.15, civil=.10, data_sci=.10, consultant=.10, policy=.05, supply=.05)
B("geospatial", "Built environment|Engineering|Data & maths", 80, 65, "lect_geog", "gis", True,
  gis=.35, land_surveyor=.25, data_sci=.10, swe=.10, civil=.08, arch_tech=.06, consultant=.06)
# --- policy, security, risk
B("stepp", "Policy & social research", 75, 30, "lect_pol", "pol_sci", False,
  policy=.30, civil_servant=.15, consultant=.15, pol_sci=.10, env_sci=.05, product_mgr=.07, ngo=.08, economist=.05, regulatory=.05)
B("crime", "Public safety|Policy & social research", 75, 40, "lect_soc", "social_res", False,
  police=.15, intel=.25, cyber=.08, policy=.10, data_an=.10, civil_servant=.10, forensic=.06, consultant=.06, risk=.05, social_res=.05)
B("policing", "Public safety", 92, 20, "lect_soc", "social_res", False,
  police=.60, intel=.15, civil_servant=.10, policy=.08, social_res=.07)
B("forensic", "Public safety|Life science|Physical science", 80, 45, "lect_chem", "forensic", True,
  forensic=.40, police=.12, intel=.15, lab_tech=.10, chemist=.08, data_an=.05, civil_servant=.05, regulatory=.05)
B("disaster", "Public safety|Environment|Policy & social research", 70, 50, "lect_geog", "geographer", False,
  emergency=.25, policy=.12, ngo=.15, env_sci=.10, risk=.08, underwriter=.08, geosci=.08, consultant=.07, data_an=.07)
B("humanitarian", "Policy & social research|Public safety", 75, 20, "lect_pol", "pol_sci", False,
  ngo=.40, policy=.15, emergency=.12, public_health=.10, pol_sci=.08, civil_servant=.08, journalist=.03, consultant=.04)
# --- built environment
B("arch", "Built environment|Design", 80, 35, "lect_arch", "architect", False,
  architect=.62, arch_tech=.08, design=.05, planner=.05, landscape=.03, construction_pm=.05, graphic=.03, exhibit=.03,
  animator=.03, ux=.03)
B("archdesign", "Built environment|Design|Arts & heritage", 65, 45, "lect_arch", "architect", False,
  architect=.35, design=.12, animator=.10, ux=.08, swe=.08, arch_tech=.08, artist=.06, exhibit=.05, lect_arch=.04, robotics=.04)
B("archhistory", "Built environment|Arts & heritage", 35, 10, "lect_arch", "historian", False,
  architect=.15, historian=.12, conservator=.12, museum=.10, editor=.08, journalist=.06, planner=.08, lect_arch=.08,
  policy=.06, teacher=.05, project_officer=.10)
B("landscape", "Built environment|Environment", 85, 25, "lect_arch", "landscape", False,
  landscape=.65, planner=.12, env_sci=.08, architect=.05, conservation=.05, design=.05)
B("planning", "Built environment|Policy & social research", 78, 30, "lect_geog", "geographer", False,
  planner=.50, surveyor=.10, policy=.10, transport_eng=.06, consultant=.07, civil_servant=.06, env_sci=.04,
  construction_pm=.04, gis=.03)
B("realestate", "Built environment|Finance", 88, 50, "lect_bus", "economist", False,
  surveyor=.35, fin_an=.25, planner=.08, consultant=.10, qs=.05, bizdev=.07, fin_mgr=.05, construction_pm=.05)
B("construction", "Built environment|Engineering|Business", 88, 45, "lect_eng", "civil", False,
  construction_pm=.38, qs=.20, civil=.08, consultant=.10, eng_mgr=.08, product_mgr=.06, fin_an=.05, surveyor=.05)
B("infrafin", "Finance|Built environment|Policy & social research", 85, 60, "lect_bus", "economist", False,
  fin_an=.35, consultant=.15, economist=.10, construction_pm=.12, surveyor=.08, policy=.08, risk=.07, fin_mgr=.05)
B("builtenv", "Engineering|Built environment|Environment", 78, 60, "lect_eng", "energy_eng", True,
  energy_eng=.25, env_eng=.15, mech=.10, architect=.08, arch_tech=.07, consultant=.10, data_sci=.08, construction_pm=.07,
  env_sci=.06, policy=.04)
B("urbanstudies", "Built environment|Policy & social research", 50, 25, "lect_geog", "geographer", False,
  planner=.22, policy=.15, social_res=.10, geographer=.08, civil_servant=.10, ngo=.08, consultant=.10, journalist=.04,
  gis=.05, surveyor=.04, project_officer=.04)
B("spatial", "Data & maths|Built environment|Software", 65, 75, "lect_geog", "geographer", True,
  data_sci=.28, gis=.22, swe=.12, planner=.10, data_an=.10, consultant=.08, transport_eng=.05, policy=.05)
B("development", "Policy & social research|Built environment", 70, 25, "lect_geog", "geographer", False,
  ngo=.28, policy=.18, planner=.15, pol_sci=.08, consultant=.08, civil_servant=.08, social_res=.07, economist=.04, env_sci=.04)
B("prosperity", "Policy & social research|Business", 60, 25, "lect_soc", "social_res", False,
  policy=.22, ngo=.20, consultant=.15, social_res=.10, founder=.10, economist=.08, civil_servant=.08, pol_sci=.07)
B("heritage", "Arts & heritage|Built environment", 60, 15, "lect_anth", "historian", False,
  conservator=.22, museum=.20, archivist=.08, archaeologist=.08, planner=.08, policy=.08, project_officer=.10,
  historian=.06, ngo=.05, teacher=.05)
# --- social sciences
B("politics", "Policy & social research|Law & regulation", 45, 25, "lect_pol", "pol_sci", False,
  policy=.15, civil_servant=.14, pol_sci=.10, consultant=.12, journalist=.06, pr=.07, ngo=.08, solicitor=.07,
  fin_an=.07, marketing=.05, social_res=.04, teacher=.03, paralegal=.02)
B("publicpolicy", "Policy & social research", 75, 35, "lect_pol", "pol_sci", False,
  policy=.30, civil_servant=.20, consultant=.15, pol_sci=.08, economist=.07, ngo=.08, pr=.04, social_res=.05, data_an=.03)
B("ir", "Policy & social research|Public safety", 60, 20, "lect_pol", "pol_sci", False,
  pol_sci=.18, policy=.18, civil_servant=.15, intel=.10, ngo=.12, consultant=.10, journalist=.06, risk=.05, pr=.06)
B("humanrights", "Policy & social research|Law & regulation", 65, 10, "lect_law", "pol_sci", False,
  ngo=.30, solicitor=.12, policy=.15, pol_sci=.10, paralegal=.08, civil_servant=.08, journalist=.06, social_res=.06, barrister=.05)
B("legaltheory", "Law & regulation|Policy & social research", 35, 10, "lect_law", "pol_sci", False,
  solicitor=.22, policy=.15, pol_sci=.10, ngo=.10, barrister=.08, civil_servant=.10, journalist=.05, consultant=.07,
  lect_law=.05, paralegal=.08)
B("sociology", "Policy & social research|Psychology & care", 40, 30, "lect_soc", "social_res", False,
  social_res=.18, policy=.12, civil_servant=.10, ngo=.10, marketing=.10, hr=.08, social_worker=.06, teacher=.06,
  journalist=.05, data_an=.07, consultant=.05, pr=.03)
B("socdata", "Policy & social research|Data & maths", 55, 65, "lect_soc", "social_res", False,
  social_res=.25, data_an=.20, data_sci=.15, policy=.12, statistician=.08, civil_servant=.08, marketing=.07, consultant=.05)
B("youth", "Psychology & care|Policy & social research|Education", 60, 15, "lect_soc", "social_res", False,
  social_worker=.15, ngo=.18, policy=.14, edu_adviser=.08, social_res=.12, teacher=.08, counsellor=.07, civil_servant=.08,
  early_years=.05, project_officer=.05)
B("anthropology", "Policy & social research|Arts & heritage", 35, 15, "lect_anth", "anthropologist", False,
  anthropologist=.10, social_res=.12, ngo=.12, ux=.10, policy=.08, marketing=.10, museum=.06, journalist=.06,
  civil_servant=.07, teacher=.05, consultant=.06, hr=.04, producer=.04)
B("medanth", "Policy & social research|Clinical & health", 50, 15, "lect_anth", "anthropologist", False,
  anthropologist=.12, public_health=.20, ngo=.15, social_res=.12, policy=.12, health_mgr=.08, clin_res=.05, ux=.06,
  journalist=.04, consultant=.06)
B("digitalanth", "Policy & social research|Design", 60, 20, "lect_anth", "anthropologist", False,
  ux=.35, anthropologist=.08, marketing=.15, product_mgr=.10, social_res=.10, consultant=.08, journalist=.04, producer=.05, data_an=.05)
B("geography", "Environment|Policy & social research|Built environment", 40, 40, "lect_geog", "geographer", False,
  geographer=.06, env_sci=.10, planner=.10, gis=.07, policy=.08, civil_servant=.07, consultant=.10, fin_an=.07,
  marketing=.07, teacher=.08, surveyor=.05, data_an=.06, ngo=.05, conservation=.04)
B("envsci", "Environment|Physical science", 60, 50, "lect_env", "env_sci", True,
  env_sci=.28, conservation=.12, ecologist=.10, climate=.10, policy=.10, gis=.06, consultant=.08, ngo=.06, data_an=.05, water=.05)
B("climatepolicy", "Policy & social research|Environment", 70, 30, "lect_env", "env_sci", False,
  policy=.28, env_sci=.15, consultant=.14, ngo=.12, civil_servant=.10, economist=.06, climate=.05, pol_sci=.05, pr=.05)
B("remote", "Environment|Built environment|Data & maths", 70, 70, "lect_geog", "geographer", True,
  gis=.30, env_sci=.18, data_sci=.15, climate=.08, geosci=.06, swe=.08, conservation=.05, consultant=.05, land_surveyor=.05)
# --- law
B("law", "Law & regulation", 85, 15, "lect_law", "solicitor", False,
  solicitor=.58, barrister=.10, paralegal=.08, regulatory=.05, civil_servant=.05, consultant=.05, fin_an=.05, policy=.04)
B("lawfinance", "Law & regulation|Finance", 88, 45, "lect_law", "economist", False,
  solicitor=.35, fin_an=.25, regulatory=.12, risk=.08, consultant=.08, barrister=.04, fin_mgr=.04, accountant=.04)
# --- humanities
B("history", "Arts & heritage|Media", 20, 8, "lect_hist", "historian", False,
  historian=.04, teacher=.10, solicitor=.10, civil_servant=.10, policy=.07, journalist=.07, editor=.06, museum=.05,
  archivist=.04, marketing=.08, consultant=.08, fin_an=.06, pr=.06, project_officer=.05, librarian=.02, paralegal=.02)
B("classics", "Arts & heritage|Media", 15, 8, "lect_hist", "historian", False,
  teacher=.14, solicitor=.10, civil_servant=.09, editor=.07, journalist=.06, museum=.06, archivist=.04, marketing=.08,
  consultant=.08, fin_an=.07, pr=.05, project_officer=.06, historian=.04, librarian=.03, author=.03)
B("arthistory", "Arts & heritage|Media", 25, 5, "lect_art", "historian", False,
  museum=.18, conservator=.05, editor=.07, journalist=.06, marketing=.10, pr=.08, teacher=.07, artist=.04, exhibit=.04,
  project_officer=.08, solicitor=.05, consultant=.06, archivist=.04, historian=.04, civil_servant=.04)
B("archaeology", "Arts & heritage", 40, 20, "lect_anth", "archaeologist", False,
  archaeologist=.28, museum=.10, conservator=.07, archivist=.04, planner=.05, teacher=.07, civil_servant=.07, gis=.04,
  project_officer=.08, marketing=.06, consultant=.05, policy=.05, historian=.04)
B("archsci", "Arts & heritage|Physical science|Life science", 50, 40, "lect_anth", "archaeologist", True,
  archaeologist=.30, lab_tech=.12, conservator=.12, forensic=.05, materials_sci=.06, museum=.08, data_an=.07,
  geosci=.05, env_sci=.07, teacher=.04, project_officer=.04)
B("consheritage", "Arts & heritage", 85, 25, "lect_anth", "conservator", False,
  conservator=.65, museum=.15, archivist=.05, artist=.03, lab_tech=.05, project_officer=.07)
B("museum", "Arts & heritage|Media", 80, 10, "lect_anth", "historian", False,
  museum=.45, conservator=.08, archivist=.08, exhibit=.07, edu_adviser=.06, marketing=.08, pr=.06, project_officer=.07, teacher=.05)
B("english", "Media|Arts & heritage", 20, 5, "lect_lit", "author", False,
  editor=.12, author=.06, journalist=.10, teacher=.13, marketing=.10, pr=.09, solicitor=.07, civil_servant=.07,
  librarian=.03, producer=.04, consultant=.06, project_officer=.07, tefl=.03, fin_an=.03)
B("langs", "Media|Education", 25, 5, "lect_lang", "translator", False,
  translator=.10, teacher=.12, tefl=.05, marketing=.10, pr=.07, consultant=.09, fin_an=.07, civil_servant=.09,
  journalist=.06, editor=.05, solicitor=.06, bizdev=.06, ngo=.04, pol_sci=.04)
B("translation", "Media", 80, 5, "lect_lang", "translator", False,
  translator=.60, editor=.10, project_officer=.08, tefl=.05, marketing=.05, lect_lang=.04, author=.04, producer=.04)
B("area", "Policy & social research|Media", 30, 15, "lect_area", "pol_sci", False,
  pol_sci=.10, policy=.12, civil_servant=.12, journalist=.08, ngo=.08, consultant=.10, fin_an=.08, translator=.05,
  teacher=.06, marketing=.06, pr=.05, risk=.04, social_res=.03, solicitor=.03)
B("philosophy", "Media|Policy & social research", 15, 25, "lect_phil", "author", False,
  solicitor=.10, consultant=.10, civil_servant=.10, policy=.08, teacher=.09, journalist=.07, editor=.06, fin_an=.08,
  marketing=.07, swe=.05, author=.04, pr=.05, ngo=.05, project_officer=.06)
B("sts", "Policy & social research|Media|Arts & heritage", 35, 15, "lect_soc", "social_res", False,
  sci_writer=.14, policy=.14, journalist=.08, museum=.08, pr=.10, civil_servant=.10, teacher=.07, consultant=.08,
  editor=.05, social_res=.05, marketing=.06, solicitor=.05)
B("scicomm", "Media|Arts & heritage", 78, 10, "lect_comm", "sci_writer", False,
  sci_writer=.28, pr=.18, museum=.15, journalist=.10, producer=.08, policy=.08, editor=.06, teacher=.04, marketing=.03)
# --- arts, media, information
B("fineart", "Arts & heritage|Design", 60, 0, "lect_art", "artist", False,
  artist=.45, graphic=.08, exhibit=.07, museum=.07, teacher=.10, lect_art=.05, animator=.04, film=.05, marketing=.04, project_officer=.05)
B("creative", "Media|Business", 55, 10, "lect_comm", "journalist", False,
  marketing=.16, pr=.16, journalist=.10, producer=.12, film=.06, editor=.06, graphic=.05, ux=.05, marketing_mgr=.04,
  data_an=.04, author=.03, project_officer=.07, hr=.03, bizdev=.03)
B("digitalmedia", "Media|Design", 75, 20, "lect_comm", "producer", False,
  producer=.20, film=.15, animator=.10, ux=.12, graphic=.10, marketing=.10, swe=.05, teacher=.08, edu_adviser=.05, pr=.05)
B("filmblock", "Media|Arts & heritage", 82, 5, "lect_comm", "film", False,
  film=.35, producer=.30, journalist=.08, sound=.05, artist=.05, marketing=.05, anthropologist=.04, pr=.04, teacher=.04)
B("audio", "Media", 82, 10, "lect_comm", "sound", False,
  sound=.30, producer=.30, journalist=.15, author=.05, marketing=.08, pr=.07, editor=.05)
B("publishing", "Media", 88, 10, "lect_comm", "editor", False,
  editor=.55, marketing=.15, author=.05, pr=.07, project_officer=.08, graphic=.04, bizdev=.06)
B("library", "Arts & heritage", 90, 20, "lect_lib", "librarian", False,
  librarian=.65, archivist=.10, edu_mgr=.05, data_an=.05, project_officer=.05, museum=.05, lect_lib=.05)
B("archives", "Arts & heritage", 90, 15, "lect_lib", "archivist", False,
  archivist=.70, librarian=.08, museum=.08, civil_servant=.06, data_an=.04, project_officer=.04)
B("infostudies", "Arts & heritage|Data & maths|Design", 60, 45, "lect_lib", "librarian", False,
  data_an=.20, librarian=.10, ux=.12, swe=.08, archivist=.06, museum=.06, project_officer=.08, data_sci=.08, editor=.06,
  marketing=.08, consultant=.08)
B("creativehealth", "Clinical & health|Arts & heritage|Psychology & care", 70, 10, "lect_health", "public_health", False,
  public_health=.22, ngo=.18, counsellor=.10, artist=.10, health_mgr=.10, museum=.08, edu_adviser=.07, social_res=.07, project_officer=.08)
# --- education
B("education", "Education|School teaching|Policy & social research", 75, 15, "lect_edu", "edu_adviser", False,
  teacher=.14, primary_teacher=.18, edu_adviser=.10, edu_mgr=.10, head=.06, early_years=.05, sen_teacher=.05,
  policy=.07, ngo=.06, social_res=.05, hr=.04, project_officer=.06, social_worker=.04)
B("teaching", "Education|School teaching", 90, 20, "lect_edu", "edu_adviser", False,
  teacher=.55, head=.10, edu_adviser=.12, edu_mgr=.08, primary_teacher=.08, lect_edu=.07)
B("mathsteach", "Education|School teaching", 95, 70, "lect_edu", "edu_adviser", False,
  teacher=.90, edu_adviser=.05, head=.05)
B("primary", "Education|School teaching", 92, 15, "lect_edu", "edu_adviser", False,
  primary_teacher=.65, head=.08, early_years=.07, edu_adviser=.08, sen_teacher=.07, edu_mgr=.05)
B("earlyyears", "Education|School teaching|Psychology & care", 88, 10, "lect_edu", "edu_adviser", False,
  early_years=.50, primary_teacher=.18, social_worker=.06, edu_adviser=.08, edu_mgr=.08, policy=.05, ngo=.05)
B("sen", "Education|School teaching|Psychology & care", 90, 12, "lect_edu", "edu_adviser", False,
  sen_teacher=.50, teacher=.10, primary_teacher=.10, edu_psych=.08, edu_adviser=.10, slt=.04, social_worker=.04, head=.04)
B("edleadership", "Education|School teaching", 92, 20, "lect_edu", "edu_adviser", False,
  head=.40, edu_mgr=.25, edu_adviser=.12, teacher=.10, primary_teacher=.08, policy=.05)
B("highered", "Education|Policy & social research", 75, 15, "lect_edu", "edu_adviser", False,
  edu_mgr=.50, edu_adviser=.15, policy=.10, lect_edu=.10, social_res=.08, hr=.07)
B("eddev", "Education|Policy & social research", 70, 15, "lect_edu", "edu_adviser", False,
  ngo=.32, policy=.18, edu_adviser=.12, teacher=.08, edu_mgr=.08, civil_servant=.08, social_res=.06, pol_sci=.04, public_health=.04)
B("tesol", "Education|School teaching|Media", 88, 8, "lect_lang", "edu_adviser", False,
  tefl=.50, teacher=.18, edu_adviser=.08, edu_mgr=.07, lect_lang=.06, translator=.04, editor=.04, primary_teacher=.03)
B("edtech", "Education|Design|Software", 78, 30, "lect_edu", "edu_adviser", False,
  edu_adviser=.30, ux=.15, product_mgr=.12, teacher=.15, edu_mgr=.08, swe=.06, data_an=.06, producer=.04, founder=.04)
B("edpsych", "Psychology & care|Education|School teaching", 65, 30, "lect_psy", "psych_res", False,
  psych_res=.18, edu_psych=.15, teacher=.12, sen_teacher=.10, edu_adviser=.10, counsellor=.08, primary_teacher=.07,
  social_worker=.05, social_res=.07, therapist=.04, policy=.04)
B("arted", "Education|School teaching|Arts & heritage", 80, 5, "lect_art", "edu_adviser", False,
  teacher=.45, artist=.10, museum=.10, edu_adviser=.10, primary_teacher=.08, lect_art=.06, project_officer=.06, edu_mgr=.05)

# =============================================================================
# Programme -> blend of blocks
# =============================================================================
# Blends are written "block" or "block:.6 other:.4". "_pro" marks a professional
# doctorate: it keeps its practitioner mix and takes no research shift.
#
# Each entry: (department pattern, [(title pattern, blend[, levels]), ...]).
# Patterns are regular expressions matched against the lower-cased department
# and the lower-cased "title award" string. Within a department the first title
# pattern that matches wins, so specific rules come first and "" is the default.
RULES = [
    # ---------------------------------------------------------------- Brain Sciences
    (r"division of psychology and language sciences", [
        (r"clinical psychology dclinpsy", "clinpsych _pro"),
        (r"psychotherapy dpsych", "therapy _pro"),
        (r"speech and language therapy", "slt"),
        (r"human-computer interaction|interaction centre", "hci"),
        (r"wellbeing practi|psychological trainings|mental health practitioner|low intensity|supervision:", "therapy"),
        (r"psychology and trauma", "therapy:.6 psych:.4"),
        (r"psychoanalytic", "therapy:.5 psych:.5"),
        (r"behaviour change", "behaviour"),
        (r"cognitive neuroscience|neuroscience of language|developmental neuroscience|cognitive and decision|social cognition", "cogneuro"),
        (r"computational linguistics|technology of language", "linguistics:.5 ai:.5"),
        (r"sign language|development of language|principles of language|speech, hearing|language and cognition", "langsci"),
        (r"psychology and language", "psych:.6 linguistics:.4"),
        (r"linguistics", "linguistics"),
        (r"developmental psychology and clinical|early child development", "psych:.5 therapy:.3 earlyyears:.2"),
        (r"", "psych"),
    ]),
    (r"division of psychiatry", [(r"", "psych:.5 neuro:.3 pubhealth:.2")]),
    (r"ear institute", [
        (r"audiovestibular medicine", "clinical:.6 audiology:.4"),
        (r"mphil", "audiology:.4 neuro:.6"),
        (r"", "audiology"),
    ]),
    (r"institute of ophthalmology", [
        (r"orthoptics", "orthoptics"),
        (r"ophthalmology msc", "ophthal"),
        (r"innovation and enterprise", "drug:.5 entrepreneurship:.5"),
        (r"bioscience", "biomed:.6 drug:.4"),
        (r"", "neuro:.6 ophthal:.4"),
    ]),
    (r"institute of neurology", [
        (r"neurosurgery", "surgery"),
        (r"clinical neuroscience|stroke|dementia|neuromuscular", "clinical:.5 neuro:.5"),
        (r"neuroimaging", "medphys:.5 neuro:.5"),
        (r"", "neuro"),
    ]),
    # ---------------------------------------------------------------- Built Environment
    (r"bartlett school of architecture", [
        (r"landscape", "landscape"),
        (r"architectural history|historic urban|history and theory", "archhistory"),
        (r"computation|bio-integrated|design for manufacture|performance and interaction|cinematic|digital theory", "archdesign"),
        (r"situated practice", "fineart:.5 archdesign:.5"),
        (r"space syntax", "spatial:.5 planning:.5"),
        (r"urban design", "arch:.5 planning:.5"),
        (r"interdisciplinary studies", "arch:.4 creative:.2 planning:.2 mgmt:.2"),
        (r"engineering and architectural design", "arch:.4 civil:.4 builtenv:.2"),
        (r"", "arch"),
    ]),
    (r"environment, energy and resources", [
        (r"sustainable heritage \(data", "heritage:.5 datasci:.5"),
        (r"heritage", "heritage"),
        (r"business and sustainability", "mgmt:.5 climatepolicy:.5"),
        (r"economics and policy|sustainable resources", "energy:.4 econ:.3 climatepolicy:.3"),
        (r"data analytics", "energy:.5 datasci:.5"),
        (r"light and lighting", "builtenv:.7 arch:.3"),
        (r"energy institute", "energy"),
        (r"", "builtenv"),
    ]),
    (r"bartlett school of planning", [
        (r"real estate", "realestate:.6 planning:.4"),
        (r"urban studies", "urbanstudies"),
        (r"transport", "transport:.5 planning:.5"),
        (r"infrastructure", "planning:.5 infrafin:.3 construction:.2"),
        (r"", "planning"),
    ]),
    (r"sustainable construction", [
        (r"economics and investment|real estate", "realestate"),
        (r"infrastructure investment", "infrafin"),
        (r"healthcare facilities", "construction:.5 healthmgmt:.5"),
        (r"digital", "construction:.5 techmgmt:.3 datasci:.2"),
        (r"sustainable education", "construction:.5 arch:.3 education:.2"),
        (r"mba|strategic management|project and enterprise", "projmgmt:.6 construction:.4"),
        (r"", "construction"),
    ]),
    (r"centre for advanced spatial analysis", [
        (r"connected environments", "spatial:.4 eee:.3 cs:.3"),
        (r"", "spatial"),
    ]),
    (r"development planning unit", [
        (r"building and urban design", "development:.5 arch:.25 planning:.25"),
        (r"economic", "development:.6 econ:.4"),
        (r"health", "development:.5 globalhealth:.5"),
        (r"environment", "development:.6 climatepolicy:.4"),
        (r"", "development"),
    ]),
    (r"institute for global prosperity", [
        (r"entrepreneurship", "prosperity:.5 entrepreneurship:.5"),
        (r"", "prosperity"),
    ]),
    (r"innovation and public purpose", [
        (r"economic policy", "publicpolicy:.5 econ:.5"),
        (r"", "publicpolicy"),
    ]),
    (r"urban laboratory", [(r"", "urbanstudies")]),
    # ---------------------------------------------------------------- Engineering
    (r"^biochemical engineering", [
        (r"synthetic biology", "biochem:.5 biochemeng:.5"),
        (r"stem cell", "biochemeng:.5 drug:.5"),
        (r"bioprocessing of new medicines", "biochemeng:.6 mgmt:.4"),
        (r"", "biochemeng"),
    ]),
    (r"^chemical engineering", [
        (r"natural resources", "chemeng:.3 earth:.3 mgmt:.4"),
        (r"advanced materials", "materials:.6 chemeng:.4"),
        (r"", "chemeng"),
    ]),
    (r"civil, environmental and geomatic", [
        (r"banking|responsible finance|venture capital|finance and technology", "fintech"),
        (r"spatio-temporal", "geospatial:.4 datasci:.6"),
        (r"geospatial", "geospatial"),
        (r"transport", "transport:.6 civil:.4"),
        (r"environmental systems", "civil:.4 envsci:.3 energy:.3"),
        (r"international development", "civil:.5 development:.5"),
        (r"urban sustainability", "civil:.4 planning:.3 envsci:.3"),
        (r"engineering sciences phd", "civil:.34 mech:.33 eee:.33"),
        (r"", "civil"),
    ]),
    (r"^computer science", [
        (r"computational finance|financial risk", "finmath:.6 cs:.4"),
        (r"financial technology", "fintech"),
        (r"information security", "security"),
        (r"robotics", "robotics"),
        (r"biomedicine and healthcare", "healthai"),
        (r"sustainable development", "ai:.6 development:.2 climatepolicy:.2"),
        (r"graphics, vision", "ai:.5 cs:.5"),
        (r"machine learning|artificial intelligence|data science|computational statistics", "ai:.6 datasci:.4"),
        (r"disability, design", "hci:.5 biomedeng:.3 development:.2"),
        (r"emerging digital", "cs:.5 fintech:.25 techmgmt:.25"),
        (r"internet of things", "cs:.6 eee:.4"),
        (r"computer science and mathematics", "cs:.6 maths:.4"),
        (r"", "cs"),
    ]),
    (r"electronic and electrical", [
        (r"machine learning", "ai:.5 eee:.5"),
        (r"telecom|internet engineering|wireless", "telecom"),
        (r"nanotech", "nano"),
        (r"photonic", "eee:.6 nano:.4"),
        (r"", "eee"),
    ]),
    (r"^mechanical engineering", [
        (r"marine|naval", "marine"),
        (r"biomaterials", "biomedeng:.6 materials:.4"),
        (r"nanoscale|manufactur", "mech:.5 materials:.2 techmgmt:.3"),
        (r"power systems", "mech:.5 energy:.5"),
        (r"digital health", "healthai:.6 biomedeng:.4"),
        (r"", "mech"),
    ]),
    (r"medical physics and biomedical engineering", [
        (r"medical robotics", "robotics:.5 biomedeng:.5"),
        (r"artificial intelligence|medical imaging", "healthai:.5 medphys:.5"),
        (r"^biomedical engineering", "biomedeng"),
        (r"physics with medical physics", "physics:.6 medphys:.4"),
        (r"", "medphys"),
    ]),
    (r"science, technology, engineering and public policy", [
        (r" dpa$", "stepp _pro"),
        (r"health", "stepp:.6 pubhealth:.4"),
        (r"climate", "stepp:.5 climatepolicy:.5"),
        (r"development", "stepp:.6 development:.4"),
        (r"digital", "stepp:.7 cs:.3"),
        (r"urban", "stepp:.6 planning:.4"),
        (r"social change", "stepp:.4 mech:.2 datasci:.2 mgmt:.2"),
        (r"", "stepp"),
    ]),
    (r"security and crime science", [
        (r"forensic", "forensic"),
        (r"cybercrime", "crime:.6 security:.4"),
        (r"data science", "crime:.6 datasci:.4"),
        (r"extremist|organised", "crime:.7 ir:.3"),
        (r"policing", "policing"),
        (r"", "crime"),
    ]),
    (r"school of management", [
        (r"mba", "mba"),
        (r"marketing science", "analytics:.5 marketing:.5"),
        (r"business analytics", "analytics"),
        (r"finance with data science", "finance:.6 datasci:.4"),
        (r"accounting", "accounting:.7 finance:.3"),
        (r"financial economics", "finance:.5 econ:.5"),
        (r"finance", "finance"),
        (r"entrepreneurship", "entrepreneurship"),
        (r"people analytics", "hrblock"),
        (r"digital innovation|technology and innovation|information management", "mgmt:.5 techmgmt:.25 cs:.25"),
        (r"creativity, innovation", "mgmt:.6 entrepreneurship:.4"),
        (r"management science", "mgmt:.5 analytics:.3 finance:.2"),
        (r"social change", "mgmt:.6 prosperity:.4"),
        (r"", "mgmt"),
    ]),
    # ---------------------------------------------------------------- IOE
    (r"culture, communication and media", [
        (r" edd$", "teaching:.4 edleadership:.3 highered:.3 _pro"),
        (r"tesol|teaching english", "tesol"),
        (r"applied linguistics|intercultural", "tesol:.4 linguistics:.6"),
        (r"digital media: production", "digitalmedia"),
        (r"digital media: education|education and technology", "edtech"),
        (r"digital media", "creative"),
        (r"museums and galleries", "arted:.5 museum:.5"),
        (r"art education|music education", "arted"),
        (r"english education", "teaching"),
        (r"communications ba|media ba", "creative"),
        (r"", "education:.5 creative:.5"),
    ]),
    (r"curriculum, pedagogy and assessment", [
        (r" edd$", "teaching:.5 edleadership:.3 highered:.2 _pro"),
        (r"apprenticeship", "mathsteach"),
        (r"youth, society", "youth"),
        (r"global learning", "eddev:.5 teaching:.5"),
        (r"", "teaching"),
    ]),
    (r"education, practice and society", [
        (r" edd$", "edleadership:.4 highered:.3 teaching:.3 _pro"),
        (r"international development|comparative education|educational planning", "eddev"),
        (r"higher education", "highered"),
        (r"engineering and education", "teaching:.4 highered:.3 mech:.3"),
        (r"philosophy of education|sociology of education|social justice|policy studies", "education:.6 sociology:.4"),
        (r"", "education"),
    ]),
    (r"learning and leadership", [
        (r" edd$", "edleadership:.7 teaching:.3 _pro"),
        (r"early", "earlyyears"),
        (r"leadership \(", "edleadership"),
        (r"primary|literacy", "primary"),
        (r"", "edleadership:.5 education:.5"),
    ]),
    (r"psychology and human development", [
        (r"dedpsy", "edpsychpro _pro"),
        (r" edd$", "edpsych:.5 teaching:.3 edleadership:.2 _pro"),
        (r"special|specific learning|dyslexia", "sen"),
        (r"neuroscience", "edpsych:.6 cogneuro:.4"),
        (r"psychology with education", "psych"),
        (r"child development", "edpsych:.6 earlyyears:.4"),
        (r"", "edpsych"),
    ]),
    (r"social research institute", [
        (r" edd$", "socdata:.4 highered:.3 edleadership:.3 _pro"),
        (r"data science", "socdata"),
        (r"research methods|evidence synthesis|social policy", "socdata:.5 publicpolicy:.5"),
        (r"childhood", "youth"),
        (r"", "sociology"),
    ]),
    (r"ucl institute of education", [
        (r"research", "socdata"),
        (r"", "education"),
    ]),
    # ---------------------------------------------------------------- Laws
    (r"faculty of laws", [
        (r"law and finance", "lawfinance"),
        (r"", "law"),
    ]),
    # ---------------------------------------------------------------- Life Sciences
    (r"division of biosciences", [
        (r"biochem|structural and molecular", "biochem"),
        (r"biomedical", "biomed"),
        (r"neuroscience", "neuro"),
        (r"pharmacology", "drug"),
        (r"human sciences", "bioanth"),
        (r"ecology and data science", "ecology:.6 datasci:.4"),
        (r"urban engineering", "ecology:.5 civil:.25 planning:.25"),
        (r"climate change and health", "ecology:.4 pubhealth:.3 envsci:.3"),
        (r"biodiversity|ecology", "ecology"),
        (r"genetics of human disease", "biomed:.5 bioinf:.5"),
        (r"genetics, evolution", "bio:.6 bioinf:.4"),
        (r"", "bio"),
    ]),
    (r"laboratory for molecular cell biology", [
        (r"computational", "bioinf:.5 biochem:.5"),
        (r"", "biochem"),
    ]),
    (r"gatsby", [(r"", "ai:.6 neuro:.4")]),
    (r"sainsbury wellcome", [(r"", "neuro:.7 ai:.3")]),
    (r"school of pharmacy", [
        (r"mpharm|pharmacy practice|clinical pharmacy", "pharmacy"),
        (r"quality and regulation", "pharmareg"),
        (r"pharma management|entrepreneurship", "drug:.5 mgmt:.5"),
        (r"mphil", "drug:.7 pharmacy:.3"),
        (r"", "drug"),
    ]),
    # ---------------------------------------------------------------- Mathematical and Physical Sciences
    (r"^chemistry", [
        (r"materials", "materials:.6 chem:.4"),
        (r"drug discovery", "chem:.5 drug:.5"),
        (r"analytical", "chem:.8 forensic:.2"),
        (r"", "chem"),
    ]),
    (r"^earth sciences", [
        (r"insurers", "disaster:.5 earth:.5"),
        (r"hazard", "earth:.6 disaster:.4"),
        (r"environmental geoscience", "earth:.6 envsci:.4"),
        (r"", "earth"),
    ]),
    (r"risk and disaster reduction", [
        (r"humanitarian", "humanitarian"),
        (r"", "disaster"),
    ]),
    (r"faculty of mathematical and physical sciences", [
        (r"enterprise", "materials:.6 entrepreneurship:.4"),
        (r"data-driven", "materials:.6 datasci:.4"),
        (r"energy storage|sustainab", "materials:.6 energy:.4"),
        (r"", "materials"),
    ]),
    (r"^mathematics", [
        (r"financial mathematics", "finmath"),
        (r"mathematics and physics", "maths:.5 physics:.5"),
        (r"statistical science", "maths:.5 stats:.5"),
        (r"modelling", "maths:.6 datasci:.4"),
        (r"", "maths"),
    ]),
    (r"^natural sciences", [(r"", "physics:.3 chem:.25 bio:.25 earth:.1 maths:.1")]),
    (r"physics and astronomy", [
        (r"astro", "physics:.7 space:.3"),
        (r"quantum", "physics:.5 nano:.25 cs:.25"),
        (r"scientific and data intensive computing", "datasci:.5 cs:.3 physics:.2"),
        (r"", "physics"),
    ]),
    (r"science and technology studies", [
        (r"communication", "scicomm"),
        (r"", "sts"),
    ]),
    (r"space and climate physics", [
        (r"management of complex projects|systems engineering management|technology management", "techmgmt:.6 projmgmt:.4"),
        (r"space science and engineering", "space"),
        (r"", "space:.6 physics:.4"),
    ]),
    (r"statistical science", [
        (r"medical statistics", "stats:.5 epi:.5"),
        (r"data science", "datasci:.7 stats:.3"),
        (r"economics and statistics|statistics, economics", "stats:.5 econ:.3 finance:.2"),
        (r"management for business", "stats:.6 mgmt:.4"),
        (r"", "stats"),
    ]),
    # ---------------------------------------------------------------- Medical Sciences
    (r"cancer institute", [(r"", "biomed:.7 drug:.3")]),
    (r"infection", [(r"", "biomed:.8 pubhealth:.2")]),
    (r"division of medicine", [
        (r"eating disorders", "nutrition:.6 therapy:.2 clinical:.2"),
        (r"nutrition", "nutrition"),
        (r"dietetics", "dietetics"),
        (r"clinical drug", "drug:.6 clintrials:.4"),
        (r"drug", "drug"),
        (r"imaging", "medphys:.6 biomed:.4"),
        (r"genetics and multiomics|precision medicine", "bioinf:.5 biomed:.5"),
        (r"respiratory", "clinical:.5 biomed:.5"),
        (r"tissue repair", "biomed:.7 biomedeng:.3"),
        (r"medicine mphil", "biomed:.6 clinical:.4"),
        (r"", "biomed"),
    ]),
    (r"surgery and interventional science", [
        (r"aesthetic surgery|burns, plastic", "surgery"),
        (r"minimally-invasive aesthetics", "clinical:.5 surgery:.3 nursing:.2"),
        (r"perioperative|pain management", "clinical:.7 nursing:.3"),
        (r"critical care practice", "nursing"),
        (r"physical therapy", "physio"),
        (r"sport|performing arts medicine", "sportmed"),
        (r"rehabilitation engineering|medical engineering", "biomedeng:.7 physio:.3"),
        (r"regenerative", "biomedeng:.4 biomed:.4 nano:.2"),
        (r"innovation and enterprise", "biomed:.5 entrepreneurship:.3 mgmt:.2"),
        (r"", "biomed:.5 surgery:.3 biomedeng:.2"),
    ]),
    (r"eastman dental", [
        (r"ddent", "dentistry _pro"),
        (r"mphil", "dentistry:.6 biomed:.4"),
        (r"", "dentistry"),
    ]),
    (r"ucl medical school", [
        (r"mbbs", "medicine"),
        (r"", "clinical:.6 highered:.4"),
    ]),
    # ---------------------------------------------------------------- Population Health Sciences
    (r"global business school for health", [
        (r"dba", "healthmgmt:.5 mba:.5 _pro"),
        (r"mba", "healthmgmt:.5 mba:.5"),
        (r"biotech", "drug:.4 healthmgmt:.3 mgmt:.3"),
        (r"digital health", "healthmgmt:.4 entrepreneurship:.3 healthai:.3"),
        (r"analytics", "healthmgmt:.6 analytics:.4"),
        (r"finance", "healthmgmt:.6 finance:.4"),
        (r"business and health", "healthmgmt:.5 mgmt:.5"),
        (r"", "healthmgmt"),
    ]),
    (r"institute for global health", [
        (r"epidemiology", "epi:.7 globalhealth:.3"),
        (r"economics", "healthecon"),
        (r"", "globalhealth"),
    ]),
    (r"cardiovascular", [(r"", "biomed:.6 clinical:.4")]),
    (r"clinical trials", [
        (r"mphil", "clintrials:.6 stats:.4"),
        (r"", "clintrials"),
    ]),
    (r"epidemiology and health care", [
        (r"dental public health", "pubhealth:.6 dentistry:.4"),
        (r"health psychology|behavioural science", "behaviour:.5 psych:.5"),
        (r"humanitarian", "humanitarian"),
        (r"data science", "epi:.6 datasci:.4"),
        (r"epidemiology", "epi"),
        (r"primary care", "pubhealth:.5 clinical:.5"),
        (r"", "pubhealth"),
    ]),
    (r"health informatics", [
        (r"artificial intelligence", "healthai"),
        (r"", "epi:.5 healthai:.5"),
    ]),
    (r"women's health", [(r"", "biomed:.5 clinical:.5")]),
    (r"institute of child health", [
        (r"physiotherapy", "physio"),
        (r"clinical paediatric neuropsychology", "clinpsych"),
        (r"neuropsychology", "psych:.6 clinpsych:.4"),
        (r"mental health", "therapy:.5 psych:.5"),
        (r"cell, gene", "biomed:.5 drug:.5"),
        (r"molecular and genomic", "biomed:.5 bioinf:.5"),
        (r"global child health|community child health", "clinical:.5 globalhealth:.5"),
        (r"paediatrics", "clinical"),
        (r"", "biomed:.6 clinical:.4"),
    ]),
    # ---------------------------------------------------------------- Social and Historical Sciences
    (r"^anthropology", [
        (r"medical", "medanth"),
        (r"digital", "digitalanth"),
        (r"documentary|film|immersive", "filmblock"),
        (r"audio", "audio"),
        (r"creative and collaborative enterprise", "creative:.5 entrepreneurship:.5"),
        (r"human evolution", "bioanth"),
        (r"environmental", "anthropology:.5 envsci:.5"),
        (r"material and visual", "anthropology:.5 museum:.5"),
        (r"", "anthropology"),
    ]),
    (r"^economics", [
        (r"data science and public policy", "socdata:.4 publicpolicy:.3 econ:.3"),
        (r"", "econ"),
    ]),
    (r"^geography", [
        (r"aquatic", "ecology:.6 envsci:.4"),
        (r"^conservation", "ecology"),
        (r"climate|environmental modelling", "envsci"),
        (r"remote sensing", "remote"),
        (r"data science", "spatial"),
        (r"urban studies", "urbanstudies"),
        (r"environment, politics", "climatepolicy"),
        (r"geography and economics", "geography:.5 econ:.5"),
        (r"", "geography"),
    ]),
    (r"^history$", [
        (r"public history", "history:.5 museum:.5"),
        (r"", "history"),
    ]),
    (r"^history of art", [
        (r"conservation", "consheritage"),
        (r"", "arthistory"),
    ]),
    (r"institute of archaeology", [
        (r"palaeoanthropology", "archsci:.5 bioanth:.5"),
        (r"forensic", "archsci:.6 forensic:.4"),
        (r"science|environmental archaeology", "archsci"),
        (r"conservation", "consheritage"),
        (r"museum", "museum"),
        (r"heritage|managing archaeological sites", "heritage"),
        (r"archaeology and anthropology", "archaeology:.5 anthropology:.5"),
        (r"classical", "archaeology:.5 classics:.5"),
        (r"", "archaeology"),
    ]),
    (r"institute of the americas", [
        (r"development", "development:.6 area:.4"),
        (r"international relations", "ir:.6 area:.4"),
        (r"", "area:.5 history:.25 politics:.25"),
    ]),
    (r"^political science", [
        (r"philosophy, politics and economics", "philosophy:.3 politics:.35 econ:.35"),
        (r"public policy|public management", "publicpolicy"),
        (r"climate", "climatepolicy"),
        (r"human rights", "humanrights"),
        (r"legal and political theory", "legaltheory"),
        (r"security|global governance", "ir"),
        (r"political economy", "politics:.5 econ:.5"),
        (r"", "politics"),
    ]),
    # ---------------------------------------------------------------- Arts and Humanities
    (r"^arts and sciences", [
        (r"creative health", "creativehealth"),
        (r"creative arts and humanities", "creative:.4 english:.3 fineart:.3"),
        (r"interdisciplinary societies", "sociology:.4 english:.3 sts:.3"),
        (r"", "mgmt:.2 politics:.15 econ:.15 cs:.1 english:.1 bio:.1 creative:.1 sociology:.1"),
    ]),
    (r"multidisciplinary and intercultural inquiry", [
        (r"translation", "translation"),
        (r"film", "creative:.5 english:.5"),
        (r"economics of health", "philosophy:.3 publicpolicy:.3 healthecon:.4"),
        (r"health humanities", "pubhealth:.3 english:.3 sts:.2 philosophy:.2"),
        (r"european", "area"),
        (r"gender|race", "sociology:.6 english:.4"),
        (r"creative critical", "english:.7 fineart:.3"),
        (r"early modern", "english:.5 history:.5"),
        (r"", "english"),
    ]),
    (r"english language and literature", [
        (r"linguistics", "linguistics"),
        (r"", "english"),
    ]),
    (r"greek and latin", [(r"", "classics")]),
    (r"hebrew and jewish studies", [
        (r"ancient languages", "classics:.6 langs:.4"),
        (r"history", "history:.6 area:.4"),
        (r"", "langs:.5 area:.25 history:.25"),
    ]),
    (r"information studies", [
        (r"archives", "archives"),
        (r"library", "library"),
        (r"publishing", "publishing"),
        (r"knowledge, information and data", "datasci:.5 infostudies:.5"),
        (r"", "infostudies"),
    ]),
    (r"^philosophy", [
        (r"computer science", "philosophy:.5 cs:.5"),
        (r"economics", "philosophy:.5 econ:.5"),
        (r"history of art", "philosophy:.5 arthistory:.5"),
        (r"logic, and artificial", "philosophy:.5 ai:.5"),
        (r"public policy", "philosophy:.5 publicpolicy:.5"),
        (r"", "philosophy"),
    ]),
    (r"european and international social and political studies", [(r"", "politics:.4 langs:.3 area:.3")]),
    (r"european languages, culture and society", [
        (r"comparative literature", "english"),
        (r"german history", "history:.6 langs:.4"),
        (r"language, culture and history", "langs:.7 area:.3"),
        (r"", "langs"),
    ]),
    (r"slavonic and east european", [
        (r"economics and business|comparative business economics|comparative economics", "econ:.5 mgmt:.2 area:.3"),
        (r"history, politics and economics", "history:.3 politics:.35 econ:.35"),
        (r"economy, state and society: economics", "econ:.5 area:.5"),
        (r"politics and economics of eastern europe", "politics:.3 econ:.3 area:.4"),
        (r"politic|economy, state and society", "politics:.4 area:.6"),
        (r"history", "history:.6 area:.4"),
        (r"literature and culture", "english:.5 langs:.5"),
        (r"", "langs", "UG"),
        (r"", "area"),
    ]),
    (r"slade school of fine art", [
        (r"art and technology", "fineart:.5 digitalmedia:.3 cs:.2"),
        (r"", "fineart"),
    ]),
]

# UCL lists every pairing of its modern languages as its own degree (about 200
# of them). They share one job mix, so the map draws one mark per pattern and
# lists the pairings inside it. A title is reduced to its pattern by replacing
# each language name with "[L]"; the patterns below give the mark's title and
# blend. Language entries that match no pattern keep their own mark and take
# their department's rules.
LANGUAGES = ["Serbian / Croatian", "Serbian/Croatian", "Czech (with Slovak)", "Scandinavian Studies", "Bulgarian",
             "Czech", "Danish", "Dutch", "Finnish", "French", "German", "Hebrew", "Hungarian", "Icelandic", "Italian",
             "Norwegian", "Polish", "Portuguese", "Romanian", "Russian", "Spanish", "Swedish", "Ukrainian", "Yiddish"]
LANGUAGE_PATTERNS = {
    "[L]": ("One modern language", "langs"),
    "[L] and [L]": ("Two modern languages", "langs"),
    "[L] and East European Studies": ("A language and East European Studies", "langs:.6 area:.4"),
    "[L] with Film Studies": ("A modern language with Film Studies", "langs"),
    "[L] with Management Studies": ("A modern language with Management Studies", "langs"),
    "[L] and Management Studies": ("A modern language and Management Studies", "langs:.7 mgmt:.3"),
    "[L] and History of Art": ("A modern language and History of Art", "langs:.5 arthistory:.5"),
    "[L] and Philosophy": ("A modern language and Philosophy", "langs:.5 philosophy:.5"),
    "[L] and Latin": ("A modern language and Latin", "langs:.5 classics:.5"),
    "[L] and English": ("A modern language and English", "langs:.5 english:.5"),
    "[L] and History": ("Russian and History", "langs:.5 history:.5"),
    "[L] with an East European Language": ("Russian with an East European Language", "langs"),
    "[L] Studies": ("Russian Studies", "langs:.6 area:.4"),
    "[L] and Latin American Studies": ("Spanish and Latin American Studies", "langs:.6 area:.4"),
    "Viking and Old Norse Studies": ("Viking and Old Norse Studies", "langs:.5 history:.5"),
    "Language and Culture": ("Language and Culture", "langs"),
}

# Tilts applied on top of a blend when the title says "with ...":
# (title pattern, block, share of the cohort that shifts). Skipped when the
# blend already holds that block.
TILTS = [
    (r"(with|and) management studies|with business finance|with business\b", "mgmt", .30),
    (r"with film studies", "creative", .20),
    (r"with economics", "econ", .30),
    (r"with mathematics\b", "maths", .25),
    (r"with mathematical physics", "physics", .25),
    (r"with modern languages|and a language", "langs", .12),
    (r"with education", "education", .30),
    (r"with data science", "datasci", .30),
    (r"with finance", "finance", .30),
    (r"with innovation and (entrepreneurship|enterprise)", "entrepreneurship", .30),
    (r"with disaster management", "disaster", .25),
]

# Research degrees shift part of the cohort from the block's graduate jobs to
# its research track: 45% academic post, 40% the field's research job, 15% R&D
# management (science and engineering) or policy work (everything else).
RESEARCH_SHIFT = {"MRES": .20, "PGR": .45}
RESEARCH_TRACK = (.45, .40, .15)

# Titles that read badly once the award is taken off the end.
TITLE_OVERRIDES = {
    "health-mba": "Health MBA",
    "executive-programme-health-mba": "Executive Health MBA",
    "business-administration-mba": "Business Administration (MBA)",
    "major-infrastructure-delivery-mba": "Major Infrastructure Delivery MBA",
    "master-public-health-mph": "Master of Public Health",
    "bachelor-laws-ucl-and-bachelor-laws-hku-llb": "Law: dual LLB with the University of Hong Kong",
}

# Catalogue entries that are not degree programmes.
SKIP_TITLES = {"Engineering Foundation Year"}

# Title words dropped before merging: they mark a delivery variant of the same course.
VARIANT_WORDS = [
    r"\s*\(International Programme\)", r"\s+with (a )?(Year|Study) Abroad", r"\s+with a Placement Year",
    r":\s*Dual Degree", r"\s+with Integrated Foundation Training", r"\s+by distance learning", r"\s*\(by DL\)",
    r"\s*\(Distance Learning\)", r"\s*\(IGDP\)", r"\s*\(Advanced Training\)", r"\s+Degree Apprenticeship(?= MSc)",
    r"\s+with Extended Placement", r"\s*\(?with integrated research methods training\)?", r"\s*\(4 Year Programme\)",
    r"\s*\(4 years\)", r"\s*\(Clinical Experience\)", r"\s*\(practice-related\)", r"\s*\(ESDA\)",
]

# Typical full-time length in years where the catalogue feed gives none (all
# postgraduate entries). These are the usual lengths for each award, not read
# from each course page.
AWARD_YEARS = {
    "MSc": 1, "MA": 1, "MRes": 1, "LLM": 1, "MPH": 1, "MPA": 1, "MBA": 1, "MASc": 1, "MS": 1, "Grad Dip": 1,
    "PG Dip": 1, "PG Cert": 1, "MA (International)": 2, "MFA": 2, "MLA": 2, "MPlan": 2, "MArch": 1,
    "MArch (ARB/RIBA Part 2)": 2, "MClinDent": 3,
    "MPhil/PhD": 3, "PhD": 4, "MPhil": 2, "MPhil Stud": 2, "MRes + MPhil/PhD": 4, "PGR": 3,
    "EdD": 4, "DBA": 4, "DPA": 4, "DClinPsy": 3, "DEdPsy": 3, "DPsych": 4, "DDent": 3,
}

# Rating adjustments on top of the blocks' base ratings (applied, maths).
RATING_KEYWORDS = [  # (regex on title, applied change, maths change)
    (r"\bpure\b", -25, 2),
    (r"theoretical|theory", -15, 5),
    (r"\bapplied\b|practice|practitioner|professional", 10, 0),
    (r"clinical|healthcare", 8, -3),
    (r"management|business|entrepreneur|leadership|mba", 8, -5),
    (r"data science|machine learning|analytics|informatics|artificial intelligence|computational|computation", 3, 10),
    (r"statistic|mathemat", 0, 8),
    (r"history|philosophy", -5, 0),
]
LEVEL_RATING = {"PGR": (-12, 0), "MRES": (-6, 0)}

FACULTY_NAMES = {
    "Faculty of Arts and Humanities": "Arts and Humanities",
    "Faculty of Brain Sciences": "Brain Sciences",
    "Faculty of the Built Environment": "Built Environment (The Bartlett)",
    "UCL Bartlett Faculty of the Built Environment": "Built Environment (The Bartlett)",
    "Faculty of Engineering Sciences": "Engineering Sciences",
    "IOE": "IOE (Education and Society)",
    "Institute of Education": "IOE (Education and Society)",
    "Faculty of Laws": "Laws",
    "Faculty of Life Sciences": "Life Sciences",
    "Faculty of Mathematical and Physical Sciences": "Mathematical and Physical Sciences",
    "Faculty of Medical Sciences": "Medical Sciences",
    "Faculty of Population Health Sciences": "Population Health Sciences",
    "Faculty of Social and Historical Sciences": "Social and Historical Sciences",
}
FIELD_OF_FACULTY = {
    "Arts and Humanities": "Arts & Humanities",
    "Social and Historical Sciences": "Social Sciences",
    "Laws": "Social Sciences",
    "IOE (Education and Society)": "Social Sciences",
    "Engineering Sciences": "Engineering & Built Env.",
    "Built Environment (The Bartlett)": "Engineering & Built Env.",
    "Mathematical and Physical Sciences": "Science",
    "Life Sciences": "Science",
    "Medical Sciences": "Health & Medicine",
    "Brain Sciences": "Health & Medicine",
    "Population Health Sciences": "Health & Medicine",
}

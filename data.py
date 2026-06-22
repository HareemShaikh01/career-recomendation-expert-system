# data.py
# ─────────────────────────────────────────────────────────────
# This file is the KNOWLEDGE BASE of the expert system.
# It contains no logic — just pure data that other files use.
# Think of it as the "brain's memory".
# ─────────────────────────────────────────────────────────────


# ── 1. DOMAINS ───────────────────────────────────────────────
# The 10 CS fields a student can choose from in the UI.
# Used in: App.py (dropdown), facts_builder.py (validation)

DOMAINS = [
    "AI",
    "Data Science",
    "Web Development",
    "Software Development",
    "Cybersecurity",
    "Cloud Computing",
    "Mobile App Development",
    "Database Management",
    "Computer Graphics",
    "Software Engineering",
]


# ── 2. SKILL LEVELS ──────────────────────────────────────────
# The three levels a student can rate their skills at.
# Used in: App.py (dropdowns for Python, SQL, Java)

SKILL_LEVELS = ["weak", "medium", "strong"]


# ── 3. SKILL SCORES ──────────────────────────────────────────
# Converts skill level (text) → number so the engine can
# do math on them (e.g. compare, subtract, divide).
#
# Example: student has "medium" python (score=5)
#          career needs "strong" python (score=10)
#          engine gives 50% partial credit instead of 0%
#
# Used in: engine.py (scoring), facts_builder.py (strength calc)

SKILL_SCORES = {
    "weak":   0,
    "medium": 5,
    "strong": 10,
}


# ── 4. CAREER SKILL WEIGHTS ──────────────────────────────────
# How important each skill is FOR EACH specific career (1–10).
# A higher number = that skill matters more for that career.
#
# Example: SQL weight is 10 for Data Analyst (very important)
#          but only 2 for Machine Learning Engineer (less important)
#
# This makes scoring fair — strong SQL should boost a Data Analyst
# recommendation more than it boosts an ML Engineer recommendation.
#
# Used in: engine.py (calculate_career_score)

CAREER_SKILL_WEIGHTS = {
    "Machine Learning Engineer":  {"python": 10, "sql": 4,  "java": 2},
    "NLP Engineer":               {"python": 10, "sql": 3,  "java": 2},
    "Computer Vision Engineer":   {"python": 10, "sql": 2,  "java": 2},
    "Data Scientist":             {"python": 9,  "sql": 8,  "java": 3},
    "Data Analyst":               {"sql": 10,    "python": 7, "java": 2},
    "Backend Software Engineer":  {"java": 9,    "sql": 8,  "python": 6},
    "Frontend Developer":         {"java": 3,    "sql": 2,  "python": 3},
    "Full Stack Developer":       {"java": 8,    "sql": 7,  "python": 6},
    "Cybersecurity Analyst":      {"python": 8,  "sql": 5,  "java": 5},
    "Database Administrator":     {"sql": 10,    "python": 4, "java": 3},
    "Cloud Engineer":             {"sql": 7,     "python": 6, "java": 5},
    "Mobile App Developer":       {"java": 10,   "sql": 4,  "python": 3},
    "Game Developer":             {"java": 5,    "python": 4, "sql": 2},
    "DevOps Engineer":            {"python": 8,  "sql": 6,  "java": 5},
    "General Software Developer": {"java": 5,    "python": 5, "sql": 5},
}


# ── 5. CAREER INFO ───────────────────────────────────────────
# A short description of each career shown to the user in the UI.
# Used in: App.py (expander cards), engine.py (recommendations)

CAREER_INFO = {
    "Machine Learning Engineer":  "Builds predictive AI models and intelligent systems. Requires strong math and Python.",
    "NLP Engineer":               "Builds chatbot and language understanding systems. Focus on text processing.",
    "Computer Vision Engineer":   "Builds image recognition and object detection systems. Requires math & Python.",
    "Data Scientist":             "Analyses complex data and builds advanced predictive models. Needs statistics.",
    "Data Analyst":               "Analyses data and builds dashboards and reports. SQL is crucial.",
    "Backend Software Engineer":  "Builds APIs, servers, and backend systems. Java/SQL expertise needed.",
    "Frontend Developer":         "Designs user interfaces and web experiences. Focus on UI/UX.",
    "Full Stack Developer":       "Works across frontend and backend of web applications.",
    "Cybersecurity Analyst":      "Monitors and defends systems from cyber threats. Security knowledge is key.",
    "Database Administrator":     "Designs and manages database systems. SQL mastery required.",
    "Cloud Engineer":             "Designs and manages cloud infrastructure. AWS/Azure knowledge needed.",
    "Mobile App Developer":       "Builds Android and iOS mobile applications. Java/Kotlin/Swift required.",
    "Game Developer":             "Builds games and interactive graphics applications. Unity expertise valuable.",
    "DevOps Engineer":            "Manages CI/CD pipelines and deployment infrastructure. Automation focus.",
    "General Software Developer": "General software development across domains. Good foundation role.",
}


# ── 6. PRODUCTION RULES ──────────────────────────────────────
# The core IF-THEN rules of the expert system.
# Each rule says: "IF student is in this domain AND has these
# skills AND these projects THEN recommend this career."
#
# Fields explained:
#   career     → career to recommend if this rule fires
#   domain     → student's selected domain (must match exactly)
#   conditions → skills and project keywords required
#   weight     → rule importance bonus added to final score (0–10)
#
# NOTE: "alternative_skills" was removed — it was defined in the
# original data but never actually read by the engine, so it was
# dead code.
#
# Used in: engine.py (recommend, calculate_career_score)

PRODUCTION_RULES = {
    1: {
        "career": "Machine Learning Engineer",
        "domain": "ai",
        "conditions": {
            "python":   "strong",
            "projects": ["machine learning", "ml", "predictive modeling", "ai model"],
        },
        "weight": 10,
    },
    2: {
        "career": "NLP Engineer",
        "domain": "ai",
        "conditions": {
            "python":   "strong",
            "projects": ["nlp", "chatbot", "language model", "text processing"],
        },
        "weight": 10,
    },
    3: {
        "career": "Computer Vision Engineer",
        "domain": "ai",
        "conditions": {
            "python":   "strong",
            "projects": ["image recognition", "computer vision", "object detection", "opencv"],
        },
        "weight": 10,
    },
    4: {
        "career": "Data Scientist",
        "domain": "data science",
        "conditions": {
            "python":   "strong",
            "sql":      "strong",
            "projects": ["data analysis", "prediction", "machine learning", "statistics"],
        },
        "weight": 10,
    },
    5: {
        "career": "Data Analyst",
        "domain": "data science",
        "conditions": {
            "sql":      "strong",
            "projects": ["data analysis", "dashboard", "reporting", "visualization"],
        },
        "weight": 9,
    },
    6: {
        "career": "Backend Software Engineer",
        "domain": "software development",
        "conditions": {
            "java":     "strong",
            "sql":      "strong",
            "projects": ["api", "backend", "server", "database"],
        },
        "weight": 10,
    },
    7: {
        "career": "Frontend Developer",
        "domain": "web development",
        "conditions": {
            "projects": ["ui", "frontend", "react", "angular", "vue", "html/css"],
        },
        "weight": 8,
    },
    8: {
        "career": "Full Stack Developer",
        "domain": "web development",
        "conditions": {
            "java":     "strong",
            "sql":      "strong",
            "projects": ["full stack", "web app", "fullstack", "end to end"],
        },
        "weight": 9,
    },
    9: {
        "career": "Cybersecurity Analyst",
        "domain": "cybersecurity",
        "conditions": {
            "projects": ["network security", "security", "penetration testing", "vulnerability"],
        },
        "weight": 9,
    },
    10: {
        "career": "Database Administrator",
        "domain": "database management",
        "conditions": {
            "sql":      "strong",
            "projects": ["dbms", "database", "data modeling", "sql optimization"],
        },
        "weight": 10,
    },
    11: {
        "career": "Cloud Engineer",
        "domain": "cloud computing",
        "conditions": {
            "projects": ["aws", "cloud deployment", "azure", "gcp", "docker", "kubernetes"],
        },
        "weight": 9,
    },
    12: {
        "career": "Mobile App Developer",
        "domain": "mobile app development",
        "conditions": {
            "projects": ["android app", "mobile app", "ios", "swift", "kotlin", "react native"],
        },
        "weight": 10,
    },
    13: {
        "career": "Game Developer",
        "domain": "computer graphics",
        "conditions": {
            "projects": ["game development", "unity", "unreal", "3d graphics", "game design"],
        },
        "weight": 10,
    },
    14: {
        "career": "DevOps Engineer",
        "domain": "software engineering",
        "conditions": {
            "projects": ["devops", "ci/cd", "jenkins", "docker", "kubernetes", "automation"],
        },
        "weight": 9,
    },
}


# ── 7. PROJECT SYNONYMS ──────────────────────────────────────
# Maps standard project keywords → list of alternate ways to
# say the same thing.
#
# Used in TWO places:
#   facts_builder.py → expand_projects_with_synonyms()
#                      adds all synonyms to the student's project
#                      list so matching is more generous
#   engine.py        → normalize_project() Step 2
#                      maps a user phrase back to the standard keyword

PROJECT_SYNONYMS = {
    "machine learning": ["ml", "predictive modeling", "ai model", "deep learning"],
    "nlp":              ["natural language processing", "text analysis", "language model",
                         "text classification", "sentiment analysis", "text mining"],
    "chatbot":          ["conversational ai", "virtual assistant", "chat bot"],
    "computer vision":  ["image recognition", "object detection", "opencv", "facial recognition"],
    "data analysis":    ["analytics", "data mining", "exploratory analysis"],
    "api":              ["rest api", "web api", "microservice"],
    "backend":          ["server side", "backend development", "business logic"],
    "frontend":         ["client side", "ui development", "user interface"],
    "full stack":       ["fullstack", "frontend backend", "end to end"],
    "security":         ["cybersecurity", "info security", "vulnerability assessment"],
    "dbms":             ["database", "data storage", "sql database"],
    "aws":              ["amazon web services", "ec2", "s3", "lambda"],
    "devops":           ["ci/cd", "continuous integration", "continuous delivery", "automation"],
}


# ── 8. DOMAIN REQUIREMENTS ───────────────────────────────────
# Lists which skills are relevant/expected for each domain.
# Used only in facts_builder.check_missing() to generate
# helpful warning messages in the UI (e.g. "SQL is important
# for Data Science — consider strengthening it").
# Does NOT block recommendations — just advisory.

DOMAIN_REQUIREMENTS = {
    "ai":                     ["python", "projects"],
    "data science":           ["python", "sql", "projects"],
    "web development":        ["projects"],
    "software development":   ["java", "sql", "projects"],
    "cybersecurity":          ["python", "projects"],
    "cloud computing":        ["sql", "projects"],
    "mobile app development": ["java", "projects"],
    "database management":    ["sql", "projects"],
    "computer graphics":      ["projects"],
    "software engineering":   ["python", "projects"],
}


# ── 9. PROJECT KEYWORDS ──────────────────────────────────────
# Master flat list of every project keyword the system knows.
#
# Used in TWO NLP functions:
#   facts_builder.extract_projects_from_text()
#     → TF-IDF corpus: user's free text is compared against
#       every keyword in this list to find matches
#   engine.CareerRecommendationEngine.__init__()
#     → pre-builds a TF-IDF matrix from this list once at
#       startup, used by normalize_project() for fuzzy matching

PROJECT_KEYWORDS = [
    "machine learning", "ml", "nlp", "chatbot", "computer vision", "image recognition",
    "data analysis", "prediction", "api", "backend", "frontend", "full stack",
    "web app", "security", "network security", "dbms", "aws", "cloud deployment",
    "android app", "mobile app", "game development", "unity", "devops", "ci/cd",
    "react", "angular", "vue", "docker", "kubernetes", "statistics",
]
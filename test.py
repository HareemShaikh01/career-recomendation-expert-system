# test_nlp.py — Tests for the two NLP additions
#
# Run with:  python test_nlp.py
# Requires:  pip install scikit-learn experta

import sys

# ─────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────

PASS = "✅ PASS"
FAIL = "❌ FAIL"

def section(title):
    print(f"\n{'='*55}")
    print(f"  {title}")
    print('='*55)

def check(label, condition):
    status = PASS if condition else FAIL
    print(f"  {status}  {label}")
    return condition


# ─────────────────────────────────────────────────────────────────
# TEST BLOCK 1 — facts_builder.extract_projects_from_text()
# ─────────────────────────────────────────────────────────────────

section("NLP #1 · extract_projects_from_text()  [facts_builder.py]")
print("  What it tests: free-text input → matched project keywords via TF-IDF\n")

from facts_builder import extract_projects_from_text, build_facts_from_text

# Test 1a — obvious AI sentence
text1  = "I built a machine learning model and worked on a chatbot"
result1 = extract_projects_from_text(text1)
print(f"  Input : '{text1}'")
print(f"  Output: {result1}")
check("'machine learning' extracted", "machine learning" in result1)
check("'chatbot' extracted",          "chatbot"          in result1)

# Test 1b — data science sentence
text2  = "My projects include data analysis and prediction dashboards"
result2 = extract_projects_from_text(text2)
print(f"\n  Input : '{text2}'")
print(f"  Output: {result2}")
check("'data analysis' extracted", "data analysis" in result2)
check("'prediction' extracted",    "prediction"    in result2)

# Test 1c — cloud keywords
text3  = "I deployed apps on AWS using docker and kubernetes"
result3 = extract_projects_from_text(text3)
print(f"\n  Input : '{text3}'")
print(f"  Output: {result3}")
check("'aws' extracted",        "aws"        in result3)
check("'docker' extracted",     "docker"     in result3)
check("'kubernetes' extracted", "kubernetes" in result3)

# Test 1d — empty input edge case
result4 = extract_projects_from_text("")
print(f"\n  Input : '' (empty)")
print(f"  Output: {result4}")
check("Empty input returns empty list", result4 == [])

# Test 1e — full pipeline: build_facts_from_text
print(f"\n  -- build_facts_from_text() pipeline --")
facts = build_facts_from_text(
    domain        = "AI",
    python_skill  = "strong",
    sql_skill     = "weak",
    java_skill    = "weak",
    project_text  = "I have done machine learning and nlp projects"
)
print(f"  Facts built: {facts}")
check("domain normalised to 'ai'",      facts["domain"]  == "ai")
check("python set correctly",           facts["python"]  == "strong")
check("projects list is non-empty",     len(facts["projects"]) > 0)
check("'machine learning' in projects", "machine learning" in facts["projects"])


# ─────────────────────────────────────────────────────────────────
# TEST BLOCK 2 — engine.normalize_project()   [engine.py]
# ─────────────────────────────────────────────────────────────────

section("NLP #2 · normalize_project()  [engine.py]")
print("  What it tests: fuzzy phrase → standard keyword via TF-IDF fallback\n")

from engine import CareerRecommendationEngine

eng = CareerRecommendationEngine()

cases = [
    # (input_phrase,          expected_output,       description)
    ("machine learning",      "machine learning",    "exact keyword match"),
    ("ml",                    "ml",                  "exact short alias"),
    ("nlp",                   "nlp",                 "exact NLP keyword"),
    ("natural language processing", "nlp",           "synonym dict lookup"),
    ("amazon web services",   "aws",                 "synonym → aws"),
    ("ci/cd",                 "ci/cd",               "exact keyword with slash"),
    ("deep learning model",   "machine learning",    "TF-IDF fuzzy: deep learning → ml"),
    ("text classification",   "nlp",                 "TF-IDF fuzzy: text work → nlp"),
]

for phrase, expected, desc in cases:
    result = eng.normalize_project(phrase)
    print(f"  Input : '{phrase}'")
    print(f"  Output: '{result}'   (expected: '{expected}')")
    check(desc, result == expected)
    print()


# ─────────────────────────────────────────────────────────────────
# TEST BLOCK 3 — End-to-end: text input → recommendation
# ─────────────────────────────────────────────────────────────────

section("End-to-end: free text → recommendation")
print("  Simulates a real user typing their project experience\n")

from facts_builder import build_facts_from_text
from engine        import CareerRecommendationEngine

engine = CareerRecommendationEngine()

# Profile 1 — AI student
facts_ai = build_facts_from_text(
    domain       = "AI",
    python_skill = "strong",
    sql_skill    = "weak",
    java_skill   = "weak",
    project_text = "I have built machine learning models and worked on nlp chatbot"
)
results_ai = engine.recommend(facts_ai)
print(f"  Profile : AI / strong Python / '{facts_ai['projects']}'")
print(f"  Top pick: {results_ai[0]['career']}  ({results_ai[0]['score']}%)")
check("Top pick is an AI career",
      results_ai[0]["career"] in ["Machine Learning Engineer", "NLP Engineer", "Computer Vision Engineer"])

# Profile 2 — Web student
facts_web = build_facts_from_text(
    domain       = "Web Development",
    python_skill = "weak",
    sql_skill    = "medium",
    java_skill   = "strong",
    project_text = "built a full stack web app with react and angular frontend"
)
results_web = engine.recommend(facts_web)
print(f"\n  Profile : Web Dev / strong Java / '{facts_web['projects']}'")
print(f"  Top pick: {results_web[0]['career']}  ({results_web[0]['score']}%)")
check("Top pick is a web career",
      results_web[0]["career"] in ["Full Stack Developer", "Frontend Developer", "Backend Software Engineer"])

# Profile 3 — weak profile → fallback
facts_weak = build_facts_from_text(
    domain       = "Cybersecurity",
    python_skill = "weak",
    sql_skill    = "weak",
    java_skill   = "weak",
    project_text = ""
)
results_weak = engine.recommend(facts_weak)
print(f"\n  Profile : Cybersecurity / all weak / no projects")
print(f"  Top pick: {results_weak[0]['career']}  ({results_weak[0]['score']}%)")
check("Weak profile returns fallback", results_weak[0]["career"] == "General Software Developer")


# ─────────────────────────────────────────────────────────────────
# Summary
# ─────────────────────────────────────────────────────────────────
section("Done")
print("  All tests finished. Fix any ❌ before wiring NLP into App.py\n")
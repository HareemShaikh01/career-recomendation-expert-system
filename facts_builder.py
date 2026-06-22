# facts_builder.py
# ─────────────────────────────────────────────────────────────
# This file has two jobs:
#   1. BUILD FACTS — turn raw user inputs into a structured
#      dictionary the engine can work with
#   2. VALIDATE — check for missing/weak inputs and return
#      helpful warning messages for the UI
#
# NLP is added here to support free-text project input.
# ─────────────────────────────────────────────────────────────

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from data import DOMAIN_REQUIREMENTS, PROJECT_KEYWORDS, PROJECT_SYNONYMS


# ── NLP: Extract projects from free text ─────────────────────
# The user types naturally, e.g.:
#   "I built a chatbot and deployed on AWS using Docker"
#
# How it works:
#   1. Build a corpus = all PROJECT_KEYWORDS + user's sentence
#   2. TF-IDF vectorize the whole corpus
#   3. Compare user sentence vector vs every keyword vector
#   4. Return keywords whose similarity >= threshold
#   5. Substring fallback — if a keyword appears literally in
#      the text, include it even if TF-IDF score was low
#      (handles short/exact phrases that TF-IDF underscores)

def extract_projects_from_text(user_text, threshold=0.15):
    if not user_text or not user_text.strip():
        return []

    user_text_clean = user_text.lower().strip()

    # Corpus: every keyword is one "document", user text is last
    corpus       = PROJECT_KEYWORDS + [user_text_clean]
    tfidf_matrix = TfidfVectorizer().fit_transform(corpus)

    user_vector     = tfidf_matrix[-1]       # last row = user sentence
    keyword_vectors = tfidf_matrix[:-1]      # all other rows = keywords

    similarities = cosine_similarity(user_vector, keyword_vectors)[0]

    # Collect by TF-IDF score
    matched = [PROJECT_KEYWORDS[i] for i, score in enumerate(similarities)
               if score >= threshold]

    # Substring fallback — catch exact phrases TF-IDF may miss
    for keyword in PROJECT_KEYWORDS:
        if keyword in user_text_clean and keyword not in matched:
            matched.append(keyword)

    return matched


# ── Expand projects with synonyms ────────────────────────────
# After extracting keywords, add all their known synonyms.
# This makes engine matching more generous.
#
# Example: "nlp" → also adds "natural language processing",
#          "text analysis", "language model", etc.
# So if a rule checks for "natural language processing",
# it still matches even though the user only said "nlp".

def expand_projects_with_synonyms(projects):
    expanded = list(projects)

    for project in projects:
        for standard, synonyms in PROJECT_SYNONYMS.items():
            if project in synonyms:
                expanded.append(standard)       # synonym → add standard
            if project == standard:
                expanded.extend(synonyms)       # standard → add all synonyms

    # Remove duplicates while preserving order
    seen, unique = set(), []
    for p in expanded:
        if p not in seen:
            seen.add(p)
            unique.append(p)
    return unique


# ── Build facts (select mode) ────────────────────────────────
# Original function — used when student picks projects from
# a dropdown list in the UI.
# Returns a clean dictionary ready for the engine.

def build_facts(domain, python_skill, sql_skill, java_skill, selected_projects):
    return {
        "domain":   domain.lower().strip(),
        "python":   python_skill.lower().strip(),
        "sql":      sql_skill.lower().strip(),
        "java":     java_skill.lower().strip(),
        "projects": [p.lower().strip() for p in selected_projects],
    }


# ── Build facts (NLP / free-text mode) ──────────────────────
# NLP wrapper — used when student types project description
# freely in the UI text box.
# Calls extract → expand → build_facts internally.

def build_facts_from_text(domain, python_skill, sql_skill, java_skill, project_text):
    extracted = extract_projects_from_text(project_text)
    expanded  = expand_projects_with_synonyms(extracted)
    return build_facts(domain, python_skill, sql_skill, java_skill, expanded)


# ── Validation warnings ──────────────────────────────────────
# Checks the facts dict against what the selected domain
# typically needs, and returns advisory messages for the UI.
# These are WARNINGS only — they never block recommendations.

def check_missing(facts):
    warnings     = []
    domain       = facts.get("domain", "")
    requirements = DOMAIN_REQUIREMENTS.get(domain, [])

    if not domain:
        warnings.append("⚠️ Please select a domain to get better recommendations.")
        return warnings

    if "python" in requirements:
        level = facts.get("python", "weak")
        if level == "weak":
            warnings.append(f"💡 Python skills would help for {domain.title()}.")
        elif level == "medium":
            warnings.append(f"📈 Strengthening Python to 'strong' would open more opportunities.")

    if "sql" in requirements:
        level = facts.get("sql", "weak")
        if level == "weak":
            warnings.append(f"💡 SQL knowledge is valuable for {domain.title()}.")
        elif level == "medium":
            warnings.append(f"📈 Advanced SQL would be a plus.")

    if "java" in requirements:
        if facts.get("java", "weak") == "weak":
            warnings.append(f"💡 Java/OOP skills are helpful for {domain.title()}.")

    if "projects" in requirements and not facts.get("projects"):
        warnings.append("⚠️ Adding project keywords helps us give more accurate recommendations!")
    elif len(facts.get("projects", [])) < 2:
        suggestions = get_valid_projects_for_domain(domain)[:3]
        warnings.append(f"💡 Consider adding more projects, e.g.: {', '.join(suggestions)}")

    return warnings


# ── Valid projects per domain ────────────────────────────────
# Returns relevant project keywords for a given domain.
# Used in two places:
#   • App.py  → populates the multiselect dropdown options
#   • check_missing() → suggests relevant projects in warnings

def get_valid_projects_for_domain(domain):
    domain_project_map = {
        "ai":                     ["machine learning", "ml", "nlp", "chatbot", "image recognition", "computer vision", "deep learning"],
        "data science":           ["data analysis", "prediction", "statistics", "machine learning"],
        "web development":        ["ui", "frontend", "full stack", "web app", "react", "angular", "vue"],
        "software development":   ["api", "backend", "database", "system design"],
        "cybersecurity":          ["network security", "security", "penetration testing", "vulnerability"],
        "cloud computing":        ["aws", "cloud deployment", "docker", "kubernetes"],
        "mobile app development": ["android app", "mobile app", "ios", "react native"],
        "database management":    ["dbms", "database", "sql optimization", "data modeling"],
        "computer graphics":      ["game development", "unity", "3d graphics", "unreal"],
        "software engineering":   ["devops", "ci/cd", "automation", "system design"],
    }
    return domain_project_map.get(domain.lower().strip(), PROJECT_KEYWORDS)


# ── Skill strength score ─────────────────────────────────────
# Returns an overall skill score (0–100) based on Python/SQL/Java.
# Shown as a metric in the UI dashboard.
# Uses a simple fixed scale: weak=20, medium=60, strong=100
# (not 0/5/10 — scaled up so the UI percentage looks meaningful)

def calculate_skill_strength(facts):
    scale = {"weak": 20, "medium": 60, "strong": 100}
    total = sum(scale.get(facts.get(s, "weak"), 0) for s in ["python", "sql", "java"])
    return total // 3


# ── Project coverage score ───────────────────────────────────
# Returns what % of the domain's relevant projects the student
# has covered. Shown as a metric in the UI dashboard.
# Synonyms get 0.5 credit (partial match).

def get_project_coverage(facts, domain):
    user_projects     = facts.get("projects", [])
    relevant_projects = get_valid_projects_for_domain(domain)

    if not relevant_projects:
        return 0

    matched = 0
    for project in user_projects:
        if project in relevant_projects:
            matched += 1
        else:
            for standard, synonyms in PROJECT_SYNONYMS.items():
                if project in synonyms and standard in relevant_projects:
                    matched += 0.5
                    break

    return min(100, int((matched / len(relevant_projects)) * 100))
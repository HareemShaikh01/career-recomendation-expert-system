# engine.py
# ─────────────────────────────────────────────────────────────
# This file is the BRAIN of the expert system.
# It takes a student's facts and scores every career rule,
# then returns the top matching careers with explanations.
# ─────────────────────────────────────────────────────────────

from experta import *
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from data import (
    SKILL_SCORES, CAREER_SKILL_WEIGHTS, PRODUCTION_RULES,
    PROJECT_SYNONYMS, CAREER_INFO, PROJECT_KEYWORDS
)


# ── Experta Fact class ───────────────────────────────────────
# Experta (the expert system library) requires facts to be
# defined as classes that inherit from Fact.
# We define Student here even though scoring is done manually,
# because KnowledgeEngine expects at least one Fact class.

class Student(Fact):
    pass


# ── Main Engine ──────────────────────────────────────────────

class CareerRecommendationEngine(KnowledgeEngine):

    def __init__(self):
        super().__init__()

        # NLP: fit a TF-IDF model on all project keywords ONCE at startup.
        # This matrix is reused every time normalize_project() is called,
        # so we don't rebuild it on every comparison — much faster.
        self._kw_vectorizer = TfidfVectorizer()
        self._kw_matrix     = self._kw_vectorizer.fit_transform(PROJECT_KEYWORDS)


    # ── NLP: Project Normalisation ───────────────────────────
    # Converts any project phrase the student types into a
    # standard keyword the rules can match against.
    #
    # Example:  "natural language processing" → "nlp"
    #           "deep learning model"         → "machine learning"
    #           "aws"                         → "aws"  (already standard)

    def normalize_project(self, project):
        project_lower = project.lower().strip()

        # Step 1 — already a standard keyword, return immediately
        if project_lower in PROJECT_KEYWORDS:
            return project_lower

        # Step 2 — check synonym dictionary (e.g. "ml" → "machine learning")
        for standard, synonyms in PROJECT_SYNONYMS.items():
            if project_lower == standard or project_lower in synonyms:
                return standard

        # Step 3 — NLP fallback: TF-IDF cosine similarity
        # Converts the phrase to a vector and finds the closest
        # keyword in the pre-built matrix
        try:
            project_vector = self._kw_vectorizer.transform([project_lower])
            sims           = cosine_similarity(project_vector, self._kw_matrix)[0]
            best_idx       = sims.argmax()
            if sims[best_idx] >= 0.15:              # similarity threshold
                return PROJECT_KEYWORDS[best_idx]
        except Exception:
            pass

        # Step 4 — nothing matched, return as-is
        return project_lower


    # ── Condition Matching ───────────────────────────────────
    # Checks how well a student's value meets one condition
    # in a rule, and returns a score out of 100.
    #
    # Handles two types of conditions:
    #   • Skill level  → "python": "strong"
    #   • Project list → "projects": ["ml", "chatbot", ...]

    def check_condition_match(self, user_value, required_value, skill_name=""):

        # ── Skill level comparison (with partial credit) ─────
        # Example: student has "medium" (score 5), rule needs "strong" (score 10)
        #          → 50% partial credit instead of 0
        if skill_name and skill_name in SKILL_SCORES:
            user_score     = SKILL_SCORES.get(user_value, 0)
            required_score = SKILL_SCORES.get(required_value, 10)

            if user_score >= required_score:
                return (100, 100, f"{skill_name} is {user_value} (meets requirement)")
            elif user_score >= required_score * 0.5:
                partial = int((user_score / required_score) * 100)
                return (partial, 100, f"{skill_name} is {user_value} (partially meets {required_value})")
            else:
                return (0, 100, f"{skill_name} is {user_value} (needs {required_value})")

        # ── Project list comparison ───────────────────────────
        # Normalises each student project, then counts how many
        # of the rule's required projects the student has.
        # Score = (matched / total required) × 100
        if isinstance(required_value, list):
            user_projects_norm = [self.normalize_project(p)
                                  for p in (user_value if isinstance(user_value, list) else [user_value])]
            matched = [req for req in required_value if req in user_projects_norm]

            if matched:
                score = int((len(matched) / len(required_value)) * 100)
                return (score, 100, f"Matched projects: {', '.join(matched)}")
            else:
                return (0, 100, f"No matching projects (needs: {', '.join(required_value[:3])}...)")

        # ── Exact match fallback ──────────────────────────────
        if user_value == required_value:
            return (100, 100, f"Exact match: {user_value}")
        return (0, 100, f"Expected {required_value}, got {user_value}")


    # ── Career Scoring ───────────────────────────────────────
    # Scores ONE career rule against the student's facts.
    # Returns a final score (0–100) and explanation string.
    #
    # Formula:
    #   For each condition → get match score × skill weight
    #   final = (total weighted score / total possible) × 100
    #   then add rule's weight bonus (up to +10)

    def calculate_career_score(self, rule, student_facts):
        career      = rule["career"]
        conditions  = rule["conditions"]
        rule_weight = rule.get("weight", 10)

        # Domain must match — if not, skip this rule entirely
        if student_facts.get("domain") != rule["domain"]:
            return 0, "Domain mismatch"

        total_score    = 0
        total_possible = 0
        explanations   = []

        for skill, required in conditions.items():
            user_value = (student_facts.get("projects", [])
                          if skill == "projects"
                          else student_facts.get(skill, "weak"))

            match_score, max_score, explanation = self.check_condition_match(
                user_value, required, skill
            )

            # Multiply by skill weight — more important skills affect score more
            weight          = CAREER_SKILL_WEIGHTS.get(career, {}).get(skill, 5)
            total_score    += match_score * weight
            total_possible += max_score   * weight
            explanations.append(explanation)

        final_score = int((total_score / total_possible) * 100) if total_possible > 0 else 0
        final_score = min(100, final_score + rule_weight)   # cap at 100

        return final_score, " | ".join(explanations)


    # ── Fallback ─────────────────────────────────────────────
    # Called when no rule scores above 40%.
    # Instead of returning nothing, it looks at the student's
    # strongest skill and project themes to give a general suggestion.

    def get_fallback(self, student_facts):
        domain    = student_facts.get("domain", "")
        skills    = {k: student_facts.get(k, "weak") for k in ["python", "sql", "java"]}
        strongest = max(skills.items(), key=lambda x: SKILL_SCORES.get(x[1], 0))

        projects = student_facts.get("projects", [])
        themes   = []
        if any(p in ["machine learning", "nlp", "computer vision"] for p in projects):
            themes.append("AI/ML")
        if any(p in ["data analysis", "prediction"] for p in projects):
            themes.append("Data")
        if any(p in ["api", "backend", "frontend", "full stack"] for p in projects):
            themes.append("Web/Software")
        if any(p in ["security", "network security"] for p in projects):
            themes.append("Security")
        if any(p in ["aws", "cloud deployment", "devops", "ci/cd"] for p in projects):
            themes.append("Cloud/DevOps")

        explanation = f"Based on your {strongest[0].upper()} skill ({strongest[1]})"
        if themes:
            explanation += f" and {', '.join(themes)} projects"
        explanation += f" in {domain.title()} domain."

        if strongest[1] == "strong" and themes:
            confidence, advice = 70, "Strong foundations! Focus on specialised projects."
        elif strongest[1] == "medium":
            confidence, advice = 50, "Good start! Strengthen core skills and build more projects."
        else:
            confidence, advice = 30, "Consider strengthening technical skills through courses first."

        return {
            "career":      "General Software Developer",
            "score":       confidence,
            "explanation": explanation,
            "advice":      advice,
        }


    # ── Main Recommend ───────────────────────────────────────
    # Entry point — called from App.py.
    # Scores all 14 rules, sorts by score, returns top 3.

    def recommend(self, student_facts):
        scored_careers = []

        for rule in PRODUCTION_RULES.values():
            score, explanation = self.calculate_career_score(rule, student_facts)
            if score > 0:
                scored_careers.append({
                    "career":      rule["career"],
                    "score":       score,
                    "explanation": explanation,
                    "description": CAREER_INFO.get(rule["career"], ""),
                })

        scored_careers.sort(key=lambda x: x["score"], reverse=True)

        # If best match is below 40%, no rule fired well — use fallback
        if not scored_careers or scored_careers[0]["score"] < 40:
            return [self.get_fallback(student_facts)]

        # Top 3 careers with score >= 20%
        top_careers = [c for c in scored_careers if c["score"] >= 20][:3]

        # Identify skill gaps only for the #1 recommendation
        if top_careers:
            top_careers[0]["skill_gaps"] = self.identify_skill_gaps(
                top_careers[0]["career"], student_facts
            )

        return top_careers


    # ── Skill Gap Finder ─────────────────────────────────────
    # For the top recommended career, finds:
    #   • Which skill levels the student is missing
    #   • Which required project types they haven't done
    # Shown in the UI as "Areas to Improve"

    def identify_skill_gaps(self, career, student_facts):
        rule = next((r for r in PRODUCTION_RULES.values() if r["career"] == career), None)
        if not rule:
            return []

        gaps       = []
        conditions = rule["conditions"]

        # Check skill gaps
        for skill, required in conditions.items():
            if skill == "projects":
                continue
            current = student_facts.get(skill, "weak")
            if current != required:
                gaps.append({
                    "skill":    skill,
                    "current":  current,
                    "required": required,
                    "priority": "High" if required == "strong" else "Medium",
                })

        # Check project gaps
        user_projects    = [self.normalize_project(p) for p in student_facts.get("projects", [])]
        missing_projects = [p for p in conditions.get("projects", []) if p not in user_projects]
        if missing_projects:
            gaps.append({
                "skill":    "projects",
                "current":  f"{len(user_projects)} projects",
                "required": f"Projects in: {', '.join(missing_projects[:3])}",
                "priority": "High",
            })

        return gaps


    # ── Detailed Advice ──────────────────────────────────────
    # Builds a structured advice dict for the top career.
    # Used by App.py to display strengths, gaps, and next steps.

    def get_detailed_advice(self, career_match):
        score = career_match["score"]
        gaps  = career_match.get("skill_gaps", [])

        # Parse matched projects from explanation string for strengths
        explanation = career_match.get("explanation", "")
        strengths   = []
        if "Matched projects:" in explanation:
            strengths.append(explanation.split("Matched projects:")[1].split("|")[0].strip())

        next_steps = (
            [
                "📚 Take online courses for missing skills",
                "🛠️ Build projects that demonstrate required skills",
                "📝 Update portfolio with relevant keywords",
            ] if gaps else [
                "✅ You're well-qualified! Start applying for junior positions",
                "🎯 Focus on advanced certifications in your domain",
            ]
        )
        if score < 60:
            next_steps.append("💪 Consider an internship or entry-level role to gain experience")

        return {
            "career":            career_match["career"],
            "match_percentage":  score,
            "confidence":        "High" if score >= 80 else "Medium" if score >= 60 else "Low",
            "description":       CAREER_INFO.get(career_match["career"], ""),
            "strengths":         strengths,
            "improvement_areas": [f"Improve {g['skill'].upper()}: {g['current']} → {g['required']}" for g in gaps],
            "next_steps":        next_steps,
        }
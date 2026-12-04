"""Transparent, reproducible match scoring.

Method (documented in README, no hidden weights):
  1. Tokenise the job description into normalised keywords: lowercase
     alphanumeric tokens, length >= 2, minus a stopword list.
  2. matching = JD keywords present in the resume text.
  3. score = 100 * |matching| / |JD keywords|.
  4. skill_coverage = the same ratio restricted to JD keywords that
     appear in a curated technical-skill lexicon; if the JD contains
     no lexicon terms, skill coverage falls back to the overall score.

This is a keyword-overlap heuristic, NOT a real employer's ATS score.
The frontend says so next to the number.
"""
import re

STOPWORDS = {
    "the", "and", "for", "with", "you", "your", "our", "are", "will", "have",
    "has", "this", "that", "from", "into", "about", "work", "team", "role",
    "job", "candidate", "ideal", "looking", "join", "based", "able", "also",
    "more", "than", "per", "all", "any", "its", "who", "what", "when",
    "where", "how", "why", "not", "but", "can", "should", "would", "must",
    "may", "using", "use", "used", "including", "experience", "years",
    "year", "strong", "good", "great", "excellent", "responsible",
    "ensure", "help", "support", "provide", "working",
}

# Curated lexicon — deliberately small and visible, not a hidden model.
SKILL_TERMS = {
    "python", "javascript", "typescript", "java", "go", "golang", "rust",
    "react", "nextjs", "next", "node", "nodejs", "fastapi", "django",
    "flask", "sql", "postgresql", "mysql", "mongodb", "redis", "aws",
    "azure", "gcp", "docker", "kubernetes", "terraform", "git", "github",
    "ci", "cd", "rest", "graphql", "api", "html", "css", "tailwind",
    "vue", "angular", "pandas", "numpy", "machine", "learning", "ai",
    "llm", "nlp", "tensorflow", "pytorch", "spark", "kafka", "linux",
    "agile", "scrum", "figma", "excel", "power", "tableau", "testing",
    "pytest", "jest", "cypress", "selenium", "devops", "microservices",
    "serverless", "lambda", "s3", "ec2", "nginx", "webpack", "vite",
    "prisma", "supabase", "firebase", "vercel", "render", "heroku",
    "ruby", "rails", "php", "laravel", "swift", "kotlin", "flutter",
    "dart", "scala", "airflow", "dbt", "snowflake", "bigquery",
}

_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9+#.-]*")


def extract_keywords(text: str) -> set[str]:
    tokens = _TOKEN_RE.findall(text.lower())
    return {t for t in tokens if len(t) >= 2 and t not in STOPWORDS}


def _score_for(resume_text: str, jd_keywords: set[str]) -> tuple[float, list[str], list[str]]:
    resume_keywords = extract_keywords(resume_text)
    matching = sorted(jd_keywords & resume_keywords)
    missing = sorted(jd_keywords - resume_keywords)
    score = round(100.0 * len(matching) / len(jd_keywords), 1) if jd_keywords else 0.0
    return score, matching, missing


def compute_scores(original_text: str, customized_text: str, job_description: str) -> dict:
    jd_keywords = extract_keywords(job_description)
    original_score, _, _ = _score_for(original_text, jd_keywords)
    customized_score, matching, missing = _score_for(customized_text, jd_keywords)

    tech_in_jd = {k for k in jd_keywords if k in SKILL_TERMS}
    if tech_in_jd:
        matched_tech = tech_in_jd & extract_keywords(customized_text)
        skill_coverage = round(100.0 * len(matched_tech) / len(tech_in_jd), 1)
    else:
        skill_coverage = customized_score

    return {
        "original_score": original_score,
        "customized_score": customized_score,
        "matching_keywords": matching,
        "missing_keywords": missing,
        "skill_coverage": skill_coverage,
    }

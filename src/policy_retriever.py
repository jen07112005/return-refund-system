from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


PROJECT_ROOT = Path(__file__).resolve().parents[1]
POLICY_FILE = PROJECT_ROOT / "policy.md"


def load_policy_sections():
    text = POLICY_FILE.read_text(encoding="utf-8")

    sections = []
    current_heading = None
    current_body = []

    for line in text.splitlines():
        heading_line = line.strip()

        if heading_line.startswith("## "):
            if current_heading is not None:
                sections.append({
                    "heading": current_heading,
                    "text": "\n".join(current_body).strip(),
                })

            current_heading = heading_line[3:].strip()
            current_body = []

        elif current_heading is not None:
            current_body.append(line)

    if current_heading is not None:
        sections.append({
            "heading": current_heading,
            "text": "\n".join(current_body).strip(),
        })

    return sections

def get_section(number):
    """Return the policy section with this number, or None."""
    for section in load_policy_sections():
        if section["heading"].startswith(f"{number}."):
            return section
    return None


def retrieve_policy_clauses(query, top_k=3):
    """Rank policy sections against the query with TF-IDF similarity."""
    sections = load_policy_sections()
    if not sections:
        return []

    documents = [f"{s['heading']} {s['text']}" for s in sections]
    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform(documents + [query])
    scores = cosine_similarity(vectors[-1], vectors[:-1])[0]
    ranked = scores.argsort()[::-1][:top_k]

    return [
        {**sections[i], "score": round(float(scores[i]), 3)}
        for i in ranked if scores[i] > 0
    ]

import re
from difflib import SequenceMatcher

STOP_WORDS = {"the", "and", "with", "for", "from", "near", "was", "were", "this", "that",
              "item", "my", "a", "an", "is", "in", "on", "at", "to", "of"}


def tokens(value):
    words = re.findall(r"[a-z0-9]+", (value or "").lower())
    return {word for word in words if word not in STOP_WORDS and len(word) > 1}


def similarity(left, right):
    a, b = " ".join(sorted(tokens(left))), " ".join(sorted(tokens(right)))
    if not a or not b:
        return 0.0
    seq_score = SequenceMatcher(None, a, b).ratio()
    set_a, set_b = tokens(left), tokens(right)
    overlap = len(set_a & set_b) / len(set_a | set_b) if set_a | set_b else 0
    return max(seq_score, overlap)


def find_matches(report, candidates, limit=5):
    """Score opposite-type reports using transparent weighted text signals."""
    scored = []
    for candidate in candidates:
        if candidate["id"] == report["id"]:
            continue
        name_score = similarity(report["item_name"], candidate["item_name"])
        category_score = 1.0 if report["category"].lower() == candidate["category"].lower() else 0.0
        location_score = similarity(report["location"], candidate["location"])
        description_score = similarity(report["description"], candidate["description"])
        # Category is a strong signal; name and location carry most of the remaining weight.
        total = (name_score * 0.40 + category_score * 0.25 +
                 location_score * 0.20 + description_score * 0.15)
        percent = round(total * 100)
        if percent >= 18:
            result = dict(candidate)
            result["match_percentage"] = percent
            scored.append(result)
    return sorted(scored, key=lambda item: item["match_percentage"], reverse=True)[:limit]

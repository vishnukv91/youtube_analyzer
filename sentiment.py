import unicodedata
from collections import Counter

from transformers import pipeline


MODEL_NAME = "cardiffnlp/twitter-roberta-base-sentiment-latest"

_classifier = None


def get_classifier():
    """Load the model once, on first use, then reuse it."""
    global _classifier
    if _classifier is None:
        _classifier = pipeline(
            "sentiment-analysis",
            model=MODEL_NAME,
            truncation=True,   # cut off comments that are too long
            max_length=512,
        )
    return _classifier

def clean(text: str) -> str:
    """Turn fancy Unicode letters (like 𝚃𝚑𝚎) into plain ones."""
    return unicodedata.normalize("NFKC", text)
def analyze_sentiment(comments: list[str]) -> dict:
    """Classify each comment as positive, neutral or negative."""
    summary = {
        "total": len(comments),
        "counts": {"positive": 0, "neutral": 0, "negative": 0},
        "percentages": {"positive": 0.0, "neutral": 0.0, "negative": 0.0},
        "results": [],
    }
    if not comments:
        return summary

    # predictions = get_classifier()(comments, batch_size=16)
    cleaned = [clean(c) for c in comments]
    predictions = get_classifier()(cleaned, batch_size=16)

    for text, pred in zip(comments, predictions):
        summary["results"].append(
            {"text": text, "label": pred["label"].lower(), "score": pred["score"]}
        )

    counts = Counter(r["label"] for r in summary["results"])
    for label in summary["counts"]:
        summary["counts"][label] = counts.get(label, 0)
        summary["percentages"][label] = counts.get(label, 0) / len(comments)

    return summary
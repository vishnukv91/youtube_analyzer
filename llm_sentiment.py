import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
_api_key = os.getenv("OPENAI_API_KEY")
if not _api_key:
    raise RuntimeError("OPENAI_API_KEY is not set. Add it to your .env file.")

client = OpenAI(api_key=_api_key)

# Check platform.openai.com/docs/models for their current cheap small model
# and change this if needed.
MODEL = "gpt-4o-mini"

SYSTEM_PROMPT = """You classify YouTube comments by the viewer's attitude toward the video and its creator.
The channel is a gaming channel. Gaming slang that sounds violent (kill, execute, destroy, feast, cook)
is normal and is usually praise when aimed at opponents inside the game.

For each comment, return a label: "positive", "neutral" or "negative", and a reason of at most 12 words.

Respond with JSON only, in this exact shape:
{"results": [{"id": 0, "label": "positive", "reason": "..."}, ...]}
Return exactly one result per comment, using the id given."""


def analyze_sentiment_llm(comments: list[str], batch_size: int = 25) -> dict:
    """Classify comments with an LLM. Returns the same shape as analyze_sentiment."""
    summary = {
        "total": len(comments),
        "counts": {"positive": 0, "neutral": 0, "negative": 0},
        "percentages": {"positive": 0.0, "neutral": 0.0, "negative": 0.0},
        "results": [],
    }
    if not comments:
        return summary

    labels = {}  # id -> (label, reason)

    for start in range(0, len(comments), batch_size):
        batch = comments[start : start + batch_size]
        payload = [{"id": start + i, "text": c[:500]} for i, c in enumerate(batch)]

        response = client.chat.completions.create(
            model=MODEL,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
            ],
        )

        try:
            data = json.loads(response.choices[0].message.content)
            for r in data.get("results", []):
                label = str(r.get("label", "neutral")).lower()
                if label not in summary["counts"]:
                    label = "neutral"
                labels[int(r["id"])] = (label, r.get("reason", ""))
        except (json.JSONDecodeError, KeyError, ValueError):
            pass  # a bad batch falls back to "neutral" below

    for i, text in enumerate(comments):
        label, reason = labels.get(i, ("neutral", "no answer from model"))
        summary["results"].append({"text": text, "label": label, "reason": reason})
        summary["counts"][label] += 1

    for label in summary["counts"]:
        summary["percentages"][label] = summary["counts"][label] / len(comments)

    return summary
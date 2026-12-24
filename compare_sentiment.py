from llm_sentiment import analyze_sentiment_llm
from sentiment import analyze_sentiment
from youtube_api import get_comments

video_id = "PASTE_YOUR_VIDEO_ID_HERE"  # the video with the "feasted on them" comment

comments = get_comments(video_id, max_comments=50)
print(f"Fetched {len(comments)} comments\n")

small = analyze_sentiment(comments)
llm = analyze_sentiment_llm(comments)

disagreements = 0
for s, l in zip(small["results"], llm["results"]):
    mark = "  " if s["label"] == l["label"] else "!!"
    if mark == "!!":
        disagreements += 1
    print(f"{mark} RoBERTa: {s['label']:8} | LLM: {l['label']:8} | {s['text'][:70]}")
    if mark == "!!":
        print(f"     LLM reason: {l['reason']}")

print(f"\nDisagreements: {disagreements} of {len(comments)}")
print("RoBERTa:", small["counts"])
print("LLM:    ", llm["counts"])
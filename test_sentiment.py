
from sentiment import analyze_sentiment
from youtube_api import get_comments

video_id = "i2Fq7L60wvU"

comments = get_comments(video_id, max_comments=50)
print(f"Fetched {len(comments)} comments")

summary = analyze_sentiment(comments)

for r in summary["results"][:20]:
    print(f"[{r['label']:8} {r['score']:.2f}] {r['text'][:80]}")

print("\nSummary:")
for label, count in summary["counts"].items():
    print(f"  {label:8} {count:3}  ({summary['percentages'][label]:.0%})")
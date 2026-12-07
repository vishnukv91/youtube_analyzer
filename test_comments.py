from youtube_api import get_comments

comments = get_comments("eefUOWsvn7U", max_comments=20)
print(f"Fetched {len(comments)} comments\n")
for c in comments:
    print("-", c[:100])
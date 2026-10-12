import csv

CSV_FIELDS = [
    "title",
    "views",
    "likes",
    "comments",
    "like_rate",
    "comment_rate",
    "was_live",
    "duration",
    "duration_seconds",
    "published_at",
    "video_id",
]


def fmt(n) -> str:
    """Format a count that may be a string, None, or missing."""
    try:
        return f"{int(n):,}"
    except (TypeError, ValueError):
        return "Hidden"


def _print_video(label: str, video: dict) -> None:
    print(f"\n{label}:")
    print(f"  Title:      {video['title']}")
    print(f"  Views:      {video['views']:,}")
    print(f"  Likes:      {video['likes']:,} ({video['like_rate']:.2%})")
    print(f"  Duration:   {video['duration']}")
    print(f"  Published:  {video['published_at'][:10]}")


def print_report(report: dict) -> None:
    print("\n===== CHANNEL REPORT =====")
    print(f"Channel: {report['channel_title']}")

    if "subscriber_count" in report:
        print(f"Subscribers: {fmt(report['subscriber_count'])}")

    videos = report["videos"]
    print(f"Videos analyzed: {len(videos)}")

    if not videos:
        print("\nNo videos found.")
        return

    print(f"Total views:   {report['total_views']:,}")
    print(f"Average views: {round(report['average_views']):,}")
    print(f"Median views:  {round(report['median_views']):,}")

    _print_video("Best video", report["best_video"])
    _print_video("Worst video", report["worst_video"])


def export_csv(report: dict, filename: str = "channel_report.csv") -> None:
    videos = sorted(report["videos"], key=lambda v: v["views"], reverse=True)

    with open(filename, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(videos)

    print(f"\nCSV exported successfully as '{filename}'")
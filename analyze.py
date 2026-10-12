import re
from statistics import median

DURATION_RE = re.compile(
    r"P(?:(?P<days>\d+)D)?T?(?:(?P<hours>\d+)H)?(?:(?P<minutes>\d+)M)?(?:(?P<seconds>\d+)S)?"
)


def parse_duration(duration: str) -> int:
    """Convert an ISO 8601 duration (e.g. 'PT1H2M3S') to total seconds."""
    match = DURATION_RE.fullmatch(duration or "")
    if not match:
        return 0
    parts = {k: int(v) for k, v in match.groupdict(default="0").items()}
    return parts["days"] * 86400 + parts["hours"] * 3600 + parts["minutes"] * 60 + parts["seconds"]


def format_duration(total_seconds: int) -> str:
    hours, rem = divmod(total_seconds, 3600)
    minutes, seconds = divmod(rem, 60)
    parts = [f"{hours}h" if hours else "", f"{minutes}m" if minutes else "", f"{seconds}s" if seconds else ""]
    return " ".join(p for p in parts if p) or "0s"


def parse_video(item: dict) -> dict:
    stats = item.get("statistics", {})
    views = int(stats.get("viewCount", 0))
    likes = int(stats.get("likeCount", 0))
    comments = int(stats.get("commentCount", 0))
    duration_seconds = parse_duration(item["contentDetails"]["duration"])

    return {
        "video_id": item["id"],
        "title": item["snippet"]["title"],
        "published_at": item["snippet"]["publishedAt"],
        "views": views,
        "likes": likes,
        "comments": comments,
        "like_rate": likes / views if views else 0,
        "comment_rate": comments / views if views else 0,
        "was_live": "liveStreamingDetails" in item,
        "duration_seconds": duration_seconds,
        "duration": format_duration(duration_seconds),
    }


def analyze_videos(stats_response: dict, channel_title: str) -> dict:
    videos = [parse_video(item) for item in stats_response.get("items", [])]

    report = {
        "channel_title": channel_title,
        "videos": videos,
        "total_views": 0,
        "average_views": 0,
        "median_views": 0,
        "best_video": None,
        "worst_video": None,
    }
    if not videos:
        return report

    views = [v["views"] for v in videos]
    report.update(
        total_views=sum(views),
        average_views=sum(views) / len(videos),
        median_views=median(views),
        best_video=max(videos, key=lambda v: v["views"]),
        worst_video=min(videos, key=lambda v: v["views"]),
    )
    return report
import re


def format_duration(duration):
    hours = re.search(r"(\d+)H", duration)
    minutes = re.search(r"(\d+)M", duration)
    seconds = re.search(r"(\d+)S", duration)

    hours = int(hours.group(1)) if hours else 0
    minutes = int(minutes.group(1)) if minutes else 0
    seconds = int(seconds.group(1)) if seconds else 0

    parts = []

    if hours:
        parts.append(f"{hours}h")

    if minutes:
        parts.append(f"{minutes}m")

    if seconds:
        parts.append(f"{seconds}s")

    return " ".join(parts)
def analyze_videos(stats_response, channel_title):
    videos = []
 

    for item in stats_response.get("items", []):
        print(item["contentDetails"])
        title = item["snippet"]["title"]
        views = int(item["statistics"]["viewCount"])
        likes = int(item["statistics"].get("likeCount", 0))
        comments = int(item["statistics"].get("commentCount", 0))
        is_live = bool(item.get("liveStreamingDetails"))
        published_at = item["snippet"]["publishedAt"]
        video_id = item["id"]
        # duration = item["contentDetails"]["duration"]
        duration = format_duration(item["contentDetails"]["duration"]
)
        videos.append({
        "title": title,
        "views": views,
        "likes": likes,
        "comments":comments,
        "is_live": is_live,
        "duration":duration,
        "published_at": published_at,
        "video_id": video_id
        })
    if not videos:
        return {
        "channel_title": channel_title,
        "videos": [],
        "total_views": 0,
        "average_views": 0,
        "best_video": None,
        "worst_video": None
    }
    total_views = sum(video["views"] for video in videos)

    average_views = total_views / len(videos)
    # print("Average Views:", round(average_views))
    best_video = max(
    videos,
    key=lambda video: video["views"]
    )
    # print(best_video["title"])
    # print(best_video["views"])
    worst_video = min(
    videos,
    key=lambda video: video["views"]
)
    report = {
    "channel_title": channel_title,
    "videos": videos,
    "total_views": total_views,
    "average_views": average_views,
    "best_video": best_video,
    "worst_video": worst_video
    }

    return report

    # return videos,total_views, average_views, best_video, worst_video


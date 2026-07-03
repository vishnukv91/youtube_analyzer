def analyze_videos(stats_response):
    videos = []
    for item in stats_response.get("items", []):
        title = item["snippet"]["title"]
        views = int(item["statistics"]["viewCount"])
        likes = int(item["statistics"].get("likeCount", 0))
        comments = int(item["statistics"].get("commentCount", 0))
        is_live = bool(item.get("liveStreamingDetails"))
        videos.append({
        "title": title,
        "views": views,
        "likes": likes,
        "comments":comments,
        "is_live": is_live
        })
    total_views = sum(video["views"] for video in videos)

    average_views = total_views / len(videos)
    print("Average Views:", round(average_views))
    best_video = max(
    videos,
    key=lambda video: video["views"]
    )
    print(best_video["title"])
    print(best_video["views"])
    worst_video = min(
    videos,
    key=lambda video: video["views"]
)
    return videos,total_views, average_views, best_video, worst_video


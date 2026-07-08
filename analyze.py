def analyze_videos(stats_response, channel_title):
    videos = []
 

    for item in stats_response.get("items", []):
        title = item["snippet"]["title"]
        views = int(item["statistics"]["viewCount"])
        likes = int(item["statistics"].get("likeCount", 0))
        comments = int(item["statistics"].get("commentCount", 0))
        is_live = bool(item.get("liveStreamingDetails"))
        published_at = item["snippet"]["publishedAt"]
        video_id = item["id"]
        videos.append({
        "title": title,
        "views": views,
        "likes": likes,
        "comments":comments,
        "is_live": is_live,
        "published_at": published_at,
        "video_id": video_id
        })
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


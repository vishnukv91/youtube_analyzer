from youtube_api import(
    get_channel,
    get_channel_details,
    get_video_ids,
    get_channel_stats
)
channel_id, channel_title = get_channel("vehementsinner")
(
    channel_title,
    subscriber_count,
    playlist_id,
    view_count,
    video_count
) = get_channel_details(channel_id)
video_ids = get_video_ids(playlist_id)
stats_response = get_channel_stats(video_ids)
from analyze import analyze_video
(videos, total_view, average_views, best_video, worst_video) = analyze_video(stats_response)
from report import print_report
print_report(
    channel_title,
    videos,
    average_views,
    best_video,
    worst_video
)
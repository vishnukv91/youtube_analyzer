import sys

from analyze import analyze_videos
from report import export_csv, print_report
from youtube_api import (
    get_channel,
    get_channel_details,
    get_video_ids,
    get_video_stats,
)


def main(handle: str) -> None:
    channel_id, _ = get_channel(handle)
    if not channel_id:
        sys.exit(f"Channel not found: {handle}")

    (
        channel_title,
        subscriber_count,
        playlist_id,
        view_count,
        video_count,
    ) = get_channel_details(channel_id)

    video_ids = get_video_ids(playlist_id)
    stats_response = get_video_stats(video_ids)

    report = analyze_videos(stats_response, channel_title)
    report.update(
        subscriber_count=subscriber_count,
        channel_view_count=view_count,
        channel_video_count=video_count,
    )

    print_report(report)
    export_csv(report)


if __name__ == "__main__":
    handle = sys.argv[1] if len(sys.argv) > 1 else "vehementsinner"
    main(handle)
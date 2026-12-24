from analyze import parse_video
from youtube_api import get_channel_subscribers, search_videos


def find_outliers(queries, region="IN", days=14, max_results=50,
                  min_subs=200, max_subs=200_000) -> list[dict]:
    """Rank videos by views per subscriber across several search queries."""
    if isinstance(queries, str):
        queries = [queries]

    # Search each query and de-duplicate by video id
    items_by_id = {}
    for q in queries:
        response = search_videos(q, region=region, days=days, max_results=max_results)
        for item in response["items"]:
            items_by_id[item["id"]] = item
    items = list(items_by_id.values())

    subs = get_channel_subscribers([i["snippet"]["channelId"] for i in items])

    videos = []
    for item in items:
        v = parse_video(item)
        v["channel_title"] = item["snippet"]["channelTitle"]
        v["subscribers"] = subs.get(item["snippet"]["channelId"])
        v["tags"] = item["snippet"].get("tags", [])
        v["description"] = item["snippet"].get("description", "")

        if (
            v["subscribers"]
            and min_subs <= v["subscribers"] <= max_subs
            and v["duration_seconds"] > 60
            and v["title"].isascii()  # crude filter for Latin-script titles
        ):
            v["outlier_score"] = v["views"] / v["subscribers"]
            videos.append(v)

    return sorted(videos, key=lambda v: v["outlier_score"], reverse=True)
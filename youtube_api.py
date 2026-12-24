import os
import streamlit as st
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from googleapiclient.discovery import build 
from googleapiclient.errors import HttpError



load_dotenv()
API_KEY = os.getenv("YOUTUBE_API_KEY")
if not API_KEY:
    try:
        API_KEY = st.secrets["YOUTUBE_API_KEY"]
    except Exception:
        API_KEY = None
if not API_KEY:
    raise RuntimeError("YOUTUBE_API_KEY is not set. Add it to your .env file or Streamlit Secrets.")

youtube = build("youtube", "v3", developerKey=API_KEY)

PAGE_SIZE = 50  # API maximum for playlistItems.list and videos.list

def get_channel(channel_name: str):
    """Return (channel_id, channel_title), or (None, None) if not found."""
    name = channel_name.strip()
    handle = name if name.startswith("@") else f"@{name}"

    # Exact handle lookup: 1 quota unit
    response = youtube.channels().list(part="snippet", forHandle=handle).execute()
    items = response.get("items", [])
    if items:
        return items[0]["id"], items[0]["snippet"]["title"]

    # Fallback to fuzzy search for display names: 100 quota units
    response = youtube.search().list(
        q=name, part="snippet", type="channel", maxResults=1
    ).execute()
    items = response.get("items", [])
    if not items:
        return None, None
    return items[0]["id"]["channelId"], items[0]["snippet"]["title"]


def get_channel_details(channel_id: str):
    response = youtube.channels().list(
        part="snippet,statistics,contentDetails", id=channel_id
    ).execute()

    items = response.get("items", [])
    if not items:
        raise ValueError(f"No channel found for id {channel_id}")

    item = items[0]
    stats = item.get("statistics", {})
    return (
        item["snippet"]["title"],
        stats.get("subscriberCount"),  # None if the channel hides it
        item["contentDetails"]["relatedPlaylists"]["uploads"],
        stats.get("viewCount"),
        stats.get("videoCount"),
    )

def get_video_ids(playlist_id: str, max_videos: int = 200) -> list[str]:
    """Collect video IDs from the uploads playlist, newest first."""
    video_ids = []
    page_token = None

    while len(video_ids) < max_videos:
        try:
            response = youtube.playlistItems().list(
                part="contentDetails",
                playlistId=playlist_id,
                maxResults=min(PAGE_SIZE, max_videos - len(video_ids)),
                pageToken=page_token,
            ).execute()
        except HttpError as e:
            if e.resp.status == 404:  # empty or missing uploads playlist
                return video_ids
            raise

        video_ids.extend(
            item["contentDetails"]["videoId"] for item in response.get("items", [])
        )

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return video_ids


def get_video_stats(video_ids: list[str]) -> dict:
    """Fetch details for any number of videos, 50 IDs per request.

    Returns {"items": [...]} so it plugs straight into analyze_videos.
    """
    items = []
    for i in range(0, len(video_ids), PAGE_SIZE):
        chunk = video_ids[i : i + PAGE_SIZE]
        response = youtube.videos().list(
            part="statistics,snippet,contentDetails,liveStreamingDetails",
            id=",".join(chunk),
        ).execute()
        items.extend(response.get("items", []))

    return {"items": items}
def get_comments(video_id: str, max_comments: int = 100) -> list[str]:
    """Fetch top-level comments for a video. Returns a list of comment texts."""
    comments = []
    page_token = None

    while len(comments) < max_comments:
        try:
            response = youtube.commentThreads().list(
                part="snippet",
                videoId=video_id,
                maxResults=min(100, max_comments - len(comments)),
                order="relevance",
                textFormat="plainText",
                pageToken=page_token,
            ).execute()
        except HttpError as e:
            # Comments disabled on this video returns a 403
            if e.resp.status == 403:
                return comments
            raise

        for item in response.get("items", []):
            snippet = item["snippet"]["topLevelComment"]["snippet"]
            comments.append(snippet["textDisplay"])

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return comments
def search_videos(query: str, region: str | None = "IN", days: int = 30,
                  max_results: int = 20, event_type: str | None = None,
                  language: str | None = None) -> dict:
    """Top videos for a keyword in the last `days` days, with full stats.

    region: a country code like "IN", or None for worldwide.
    language: optional hint like "en" (YouTube treats it as a hint, not a filter).
    event_type: None (all), "live" (live now), "completed" (past live streams).
    Returns {"items": [...]} like get_video_stats.
    """
    published_after = (
        datetime.now(timezone.utc) - timedelta(days=days)
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    params = dict(
        q=query,
        part="id",
        type="video",
        order="viewCount",
        publishedAfter=published_after,
        maxResults=min(max_results, 50),
    )
    if region:
        params["regionCode"] = region
    if language:
        params["relevanceLanguage"] = language
    if event_type:
        params["eventType"] = event_type

    response = youtube.search().list(**params).execute()
    ids = [item["id"]["videoId"] for item in response.get("items", [])]

    stats = get_video_stats(ids)
    stats["items"].sort(key=lambda i: int(i["statistics"].get("viewCount", 0)), reverse=True)
    return stats
def get_channel_subscribers(channel_ids: list[str]) -> dict[str, int | None]:
    """Map channel_id -> subscriber count (None if hidden). 1 quota unit per 50 channels."""
    result = {}
    unique_ids = list(dict.fromkeys(channel_ids))
    for i in range(0, len(unique_ids), PAGE_SIZE):
        chunk = unique_ids[i : i + PAGE_SIZE]
        response = youtube.channels().list(
            part="statistics", id=",".join(chunk)
        ).execute()
        for item in response.get("items", []):
            stats = item.get("statistics", {})
            count = stats.get("subscriberCount")
            result[item["id"]] = None if stats.get("hiddenSubscriberCount") else int(count or 0)
    return result
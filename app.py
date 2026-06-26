from googleapiclient.discovery import build
from dotenv import load_dotenv
import os
load_dotenv()
api_key = os.getenv("YOUTUBE_API_KEY")

youtube = build("youtube", "v3", developerKey=api_key)
response = youtube.search().list( q= "vehementsinner", part = "snippet", type = "channel", maxResults = 1).execute()
for item in response.get("items",[]):
    channel_id = item["id"]["channelId"]
    channel_title = item["snippet"]["title"]
    print(f"Channel ID: {channel_id}, Channel Title: {channel_title}")
channel_response = youtube.channels().list(part="snippet,statistics,contentDetails", id=channel_id).execute()
# print(channel_response)
for item in channel_response.get("items", []):
    channel_title = item["snippet"]["title"]
    subscriber_count = item["statistics"]["subscriberCount"]
    playlist_id = item["contentDetails"]["relatedPlaylists"]["uploads"]
    view_count = item["statistics"]["viewCount"]
    video_count = item["statistics"]["videoCount"]
    
    print(f"channel_title: {channel_title}, subscriber_count: {subscriber_count}, playlist_id: {playlist_id}, view_count: {view_count}, video_count:{video_count}")

    # print(item["contentDetails"])
    
playlist_response = youtube.playlistItems().list(
    part="snippet",
    playlistId=playlist_id,
    maxResults=10
).execute()

for item in playlist_response["items"]:
    print(item["snippet"]["title"])
# import json
# print(json.dumps(playlist_response, indent=4))
video_ids = []

for item in playlist_response["items"]:

    title = item["snippet"]["title"]

    video_id = item["snippet"]["resourceId"]["videoId"]

    video_ids.append(video_id)

    print("Title:", title)
    print("Video ID:", video_id)
    print("-" * 40)
stats_response = youtube.videos().list(
    part="statistics,snippet,liveStreamingDetails",
    id=",".join(video_ids)
).execute()
# print(stats_response)
for item in stats_response.get("items", []):
    title = item["snippet"]["title"]
    view_count = item["statistics"]["viewCount"]
    like_count = item["statistics"].get("likeCount", "N/A")
    comment_count = item["statistics"].get("commentCount", "N/A")
    live_streaming_details = item.get("liveStreamingDetails", {})
    print(f"Title: {title}")
    print(f"View Count: {view_count}")
    print(f"Like Count: {like_count}")
    print(f"Comment Count: {comment_count}")
    print(f"Live Streaming Details: {live_streaming_details}")
    print("-" * 40) 
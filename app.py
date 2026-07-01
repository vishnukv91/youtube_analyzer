from googleapiclient.discovery import build
from dotenv import load_dotenv
import os
load_dotenv()
api_key = os.getenv("YOUTUBE_API_KEY")

youtube = build("youtube", "v3", developerKey=api_key)
def get_channel(channel_name):
    response = youtube.search().list( q= channel_name, part = "snippet", type = "channel", maxResults = 1).execute()
    
    item = response ["items"][0]
    channel_id = item["id"]["channelId"]
    channel_title = item["snippet"]["title"]
    return channel_id,channel_title
channel_id, channel_title = get_channel("vehementsinner")
def get_channel_details(channel_id):
    channel_response = youtube.channels().list(part="snippet,statistics,contentDetails", id=channel_id).execute()

    item = channel_response["items"][0]
    return (item["snippet"]["title"],
     item["statistics"]["subscriberCount"],
     item["contentDetails"]["relatedPlaylists"]["uploads"],
     item["statistics"]["viewCount"],
     item["statistics"]["videoCount"]
    )
(
    channel_title,
    subscriber_count,
    playlist_id,
    view_count,
    video_count
) = get_channel_details(channel_id)

def get_video_ids(playlist_id):     
    playlist_response = youtube.playlistItems().list(
    part="snippet",
    playlistId=playlist_id,
    maxResults=10
    ).execute()

    # for item in playlist_response["items"]:
        # print(item["snippet"]["title"])

    video_ids = []

    for item in playlist_response["items"]:

        title = item["snippet"]["title"]

        video_id = item["snippet"]["resourceId"]["videoId"]

        video_ids.append(video_id)

        print("Title:", title)
        print("Video ID:", video_id)
        print("-" * 40)
    return video_ids
video_ids = get_video_ids(playlist_id)
# print(video_ids)
# print(type(video_ids))
def get_channel_stats(video_ids):
    stats_response = youtube.videos().list(
    part="statistics,snippet,liveStreamingDetails",
    id=",".join(video_ids)
    ).execute()
# print(stats_response)
# day 3 create a video list, make a report on the videos best vs worst 
    
    return stats_response

stats_response = get_channel_stats(video_ids)

def analyze_video(stats_response):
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
(videos, total_view, average_views, best_video, worst_video) = analyze_video(stats_response)

def report():
    print("\n===== CHANNEL REPORT =====")
    print("Channel:", channel_title)    
    print("Videos Analyzed:", len(videos))
    print("Average Views:", round(average_views))
    print("\nBest Video:")
    print(best_video["title"])
    print(best_video["views"])
    print("\nWorst Video:")
    print(worst_video["title"])
    print(worst_video["views"])
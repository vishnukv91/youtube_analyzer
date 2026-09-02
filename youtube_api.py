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

def get_channel_details(channel_id):
    channel_response = youtube.channels().list(part="snippet,statistics,contentDetails", id=channel_id).execute()

    item = channel_response["items"][0]
    return (item["snippet"]["title"],
     item["statistics"]["subscriberCount"],
     item["contentDetails"]["relatedPlaylists"]["uploads"],
     item["statistics"]["viewCount"],
     item["statistics"]["videoCount"]
    )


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

# print(video_ids)
# print(type(video_ids))
def get_channel_stats(video_ids):
    stats_response = youtube.videos().list(
    part="statistics,snippet,contentDetails,liveStreamingDetails",
    id=",".join(video_ids)
    ).execute()
# print(stats_response)
# day 3 create a video list, make a report on the videos best vs worst 
    
    return stats_response
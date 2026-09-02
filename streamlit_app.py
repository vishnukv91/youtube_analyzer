import streamlit as st

from youtube_api import (
    get_channel,
    get_channel_details,
    get_video_ids,
    get_channel_stats
)

from analyze import analyze_videos
# import streamlit as st

st.title("🎥 YouTube Channel Analyzer")

channel_name = st.text_input("Enter Channel Name")

if st.button("Analyze"):
    st.write(f"You entered: {channel_name}")
    channel_id, channel_title = get_channel(channel_name)
    (
    channel_title,
    subscriber_count,
    playlist_id,
    view_count,
    video_count
) = get_channel_details(channel_id)

    video_ids = get_video_ids(playlist_id)

    stats_response = get_channel_stats(video_ids)

    report = analyze_videos(stats_response, channel_title)

    st.header(channel_title)

    st.write("Subscribers:", subscriber_count)

    st.write("Videos Analyzed:", len(report["videos"]))

    st.write("Average Views:", round(report["average_views"]))
    st.subheader("🏆 Best Video")

    st.write(report["best_video"]["title"])

    st.write("Views:", report["best_video"]["views"])
    st.subheader("📉 Worst Video")

    st.write(report["worst_video"]["title"])

    st.write("Views:", report["worst_video"]["views"])
    st.subheader("Videos")

    for video in report["videos"]:
        st.write(video["title"])
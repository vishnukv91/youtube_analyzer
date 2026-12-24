import pandas as pd
import streamlit as st
from googleapiclient.errors import HttpError

from analyze import analyze_videos
from sentiment import analyze_sentiment
from youtube_api import (
    get_channel,
    get_channel_details,
    get_comments,
    get_video_ids,
    get_video_stats,
)

st.set_page_config(page_title="YouTube Channel Analyzer", page_icon="🎥", layout="wide")


def fmt(n) -> str:
    """Format a count that may be a string, None, or missing."""
    try:
        return f"{int(n):,}"
    except (TypeError, ValueError):
        return "Hidden"


@st.cache_data(ttl=3600, show_spinner=False)
def load_report(handle: str, max_videos: int):
    """Fetch and analyze a channel. Cached for 1 hour to save API quota."""
    channel_id, _ = get_channel(handle)
    if not channel_id:
        return None

    (
        channel_title,
        subscriber_count,
        playlist_id,
        view_count,
        video_count,
    ) = get_channel_details(channel_id)

    video_ids = get_video_ids(playlist_id, max_videos)
    stats_response = get_video_stats(video_ids)

    report = analyze_videos(stats_response, channel_title)
    report.update(
        subscriber_count=subscriber_count,
        channel_view_count=view_count,
        channel_video_count=video_count,
    )
    return report


@st.cache_data(ttl=3600, show_spinner=False)
def load_sentiment(video_id: str, max_comments: int):
    """Fetch comments and classify them. Cached so reruns are instant."""
    comments = get_comments(video_id, max_comments)
    return analyze_sentiment(comments)


def show_video(label: str, video: dict) -> None:
    st.subheader(label)
    st.write(video["title"])
    st.caption(
        f"{video['views']:,} views · {video['likes']:,} likes · "
        f"{video['duration']} · {video['published_at'][:10]}"
    )


def show_sentiment(video: dict, max_comments: int) -> None:
    """Show the sentiment chart and the individual comments for one video."""
    try:
        summary = load_sentiment(video["video_id"], max_comments)
    except HttpError as e:
        st.error(f"Could not fetch comments: {e}")
        return

    if summary["total"] == 0:
        st.info("No comments found (they may be turned off).")
        return

    st.caption(f"Based on {summary['total']} top comments")

    chart_df = pd.DataFrame(
        {"share": [summary["percentages"][k] for k in ("positive", "neutral", "negative")]},
        index=["positive", "neutral", "negative"],
    )
    st.bar_chart(chart_df, y="share")

    with st.expander("See individual comments"):
        results_df = pd.DataFrame(summary["results"])
        results_df["uncertain"] = results_df["score"] < 0.6
        st.dataframe(
            results_df[["text", "label", "score", "uncertain"]],
            column_config={
                "text": "Comment",
                "label": "Label",
                "score": st.column_config.NumberColumn("Confidence", format="%.2f"),
                "uncertain": "Low confidence",
            },
            hide_index=True,
            use_container_width=True,
        )


st.title("🎥 YouTube Channel Analyzer")

handle = st.text_input("Enter channel handle", placeholder="e.g. vehementsinner")
max_videos = st.slider("Videos to analyze", min_value=10, max_value=500, value=100, step=10)

if st.button("Analyze", type="primary"):
    if not handle.strip():
        st.warning("Please enter a channel name.")
        st.stop()

    try:
        with st.spinner("Fetching channel data..."):
            report = load_report(handle.strip(), max_videos)
    except HttpError as e:
        status = e.resp.status
        if status == 403:
            st.error("YouTube API quota exceeded or access denied. Try again tomorrow.")
        elif status == 404:
            st.error("Channel or playlist not found.")
        else:
            st.error(f"YouTube API error (code {status}). Please try again.")
        st.stop()
    except Exception:
        st.error("Something went wrong. Please try again.")
        st.stop()

    if report is None:
        st.error(f"Channel not found: {handle}")
        st.stop()

    # Keep the report across reruns so later widgets don't wipe the page
    st.session_state["report"] = report

report = st.session_state.get("report")

if report:
    st.header(report["channel_title"])

    if not report["videos"]:
        st.info("This channel has no videos to analyze.")
        st.stop()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Subscribers", fmt(report["subscriber_count"]))
    c2.metric("Videos analyzed", len(report["videos"]))
    c3.metric("Average views", fmt(round(report["average_views"])))
    c4.metric("Median views", fmt(round(report["median_views"])))

    left, right = st.columns(2)
    with left:
        show_video("🏆 Best video", report["best_video"])
    with right:
        show_video("📉 Worst video", report["worst_video"])

    # ---- Comment sentiment ----
    st.subheader("💬 Comment sentiment")
    run_sentiment = st.checkbox(
        "Analyze comment sentiment for best and worst video "
        "(the first run downloads the model, so it can take a while)"
    )
    max_comments = st.slider("Comments per video", 20, 200, 100, step=20)

    if run_sentiment:
        s_left, s_right = st.columns(2)
        with s_left:
            st.markdown("**Best video**")
            with st.spinner("Analyzing comments..."):
                show_sentiment(report["best_video"], max_comments)
        with s_right:
            st.markdown("**Worst video**")
            with st.spinner("Analyzing comments..."):
                show_sentiment(report["worst_video"], max_comments)

    # ---- Charts and table ----
    df = pd.DataFrame(report["videos"])
    df["published_at"] = pd.to_datetime(df["published_at"])

    st.subheader("Views over time")
    st.line_chart(df.set_index("published_at")["views"])

    st.subheader("All videos")
    st.dataframe(
        df.sort_values("views", ascending=False)[
            ["title", "views", "likes", "comments", "like_rate", "duration", "published_at"]
        ],
        column_config={
            "like_rate": st.column_config.NumberColumn("Like rate", format="percent"),
            "published_at": st.column_config.DatetimeColumn("Published", format="YYYY-MM-DD"),
        },
        hide_index=True,
        use_container_width=True,
    )

    st.download_button(
        "Download CSV",
        df.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"{report['channel_title']}_report.csv",
        mime="text/csv",
    )
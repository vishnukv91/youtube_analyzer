
def print_report(
        channel_title,
        videos,
        average_views,
        best_video,
        worst_video
):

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
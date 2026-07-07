def print_report(report):

    print("\n===== CHANNEL REPORT =====")

    print("Channel:", report["channel_title"])

    print("Videos Analyzed:", len(report["videos"]))

    print("Average Views:", round(report["average_views"]))

    print("\nBest Video:")
    print("Title:", report["best_video"]["title"])
    print("Views:", report["best_video"]["views"])

    print("\nWorst Video:")
    print("Title:", report["worst_video"]["title"])
    print("Views:", report["worst_video"]["views"])
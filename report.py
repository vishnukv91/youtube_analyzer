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
import csv

def export_csv(report, filename="channel_report.csv"):

    with open(filename, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "title",
                "views",
                "likes",
                "comments",
                "is_live",
                "video_id",
                "published_at",
                "duration"
            ]
        )

        writer.writeheader()

        writer.writerows(report["videos"])

    print(f"\nCSV exported successfully as '{filename}'")
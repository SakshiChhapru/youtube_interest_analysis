"""Prepare a YouTube Takeout export and chart repeat activity by channel."""

import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

import matplotlib.pyplot as plt


# Change this filename to analyse another account's export.
project_folder = Path(__file__).resolve().parent
file_path = project_folder / "Data" / "raw" / "watch-history-other-account.json"

with file_path.open(encoding="utf-8") as file:
    history = json.load(file)

if not isinstance(history, list) or not history:
    raise ValueError(
        "The input must be a JSON list containing history records.")

print("Input file:", file_path.name)
print("Number of records:", len(history))
print("First record fields:", list(history[0].keys()))


# Count all activity before selecting the events used in this analysis.
platform_counts = Counter()
youtube_videos = []

for record in history:
    platform = record.get("header", "Unknown")
    platform_counts[platform] += 1
    url = record.get("titleUrl") or ""

    if platform == "YouTube" and urlsplit(url).path == "/watch":
        youtube_videos.append(record)

print("\nActivity by platform:")
for platform, count in platform_counts.items():
    print(f"{platform}: {count}")

print("\nYouTube video events:", len(youtube_videos))
print("Other YouTube events:",
      platform_counts["YouTube"] - len(youtube_videos))

if not youtube_videos:
    raise ValueError("No YouTube video events matched the filtering rule.")


# In this export, 'subtitles' holds the channel details.
# Keep missing details as None so those events remain in the CSV.
rows = []

for record in youtube_videos:
    channels = record.get("subtitles") or []
    channel = channels[0] if channels else {}

    rows.append({
        "time_utc": record.get("time"),
        "video_title": record.get("title"),
        "video_url": record.get("titleUrl"),
        "channel_name": channel.get("name"),
        "channel_url": channel.get("url")
    })

timestamps = [datetime.fromisoformat(row["time_utc"]) for row in rows]
missing_channels = sum(not row["channel_url"] for row in rows)

print("\nRows prepared:", len(rows))
print("First prepared row:")
print(json.dumps(rows[0], indent=2))
print("\nEarliest video event (UTC):", min(timestamps).date())
print("Latest video event (UTC):", max(timestamps).date())
print("Video events missing a channel URL:", missing_channels)


# Group by channel URL to keep channels with the same name separate.
# A set counts each active date once, regardless of the number of events.
channel_counts = Counter()
channel_days = defaultdict(set)
channel_names = {}

for row, timestamp in zip(rows, timestamps):
    channel_url = row["channel_url"]

    if not channel_url:
        continue

    channel_counts[channel_url] += 1
    channel_days[channel_url].add(timestamp.date())
    channel_names[channel_url] = row["channel_name"] or channel_url

print("\nChannels identified:", len(channel_counts))
print("Video events linked to channels:", sum(channel_counts.values()))

print("\nTop 20 channels by recorded video events:")
for channel_url, count in channel_counts.most_common(20):
    print(f"{channel_names[channel_url]}: {count}")

# Match SQL's ordering: most active days, then name, then URL.
top_channels = sorted(
    channel_days,
    key=lambda channel: (
        -len(channel_days[channel]),
        channel_names[channel],
        channel
    )
)[:10]

print("\nTop 10 channels by distinct active days (UTC):")
for channel in top_channels:
    print(f"{channel_names[channel]}: {len(channel_days[channel])} days")


# Export every retained video event, including events missing a channel URL.
processed_folder = project_folder / "Data" / "processed"
processed_folder.mkdir(parents=True, exist_ok=True)
csv_path = processed_folder / f"{file_path.stem}_cleaned_events.csv"

with csv_path.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print("\nCSV saved to:", csv_path)
print("Rows exported:", len(rows))


# Save the chart before opening its window, which pauses the script.
labels = [channel_names[channel] for channel in top_channels]
active_days = [len(channel_days[channel]) for channel in top_channels]
start_date = min(timestamps).strftime("%d %b %Y")
end_date = max(timestamps).strftime("%d %b %Y")

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(range(len(labels)), active_days, color="#2F6B8A")
ax.set_yticks(range(len(labels)), labels=labels)
ax.invert_yaxis()
ax.set_xlabel("Distinct days with recorded video activity (UTC)")
ax.set_title(f"Top 10 channels by active days\n{start_date} to {end_date}")
ax.set_xlim(0, max(active_days) + 5)
ax.bar_label(bars, padding=4)
fig.tight_layout()

output_folder = project_folder / "outputs"
output_folder.mkdir(exist_ok=True)
chart_path = output_folder / f"{file_path.stem}_active_days.png"
fig.savefig(chart_path, dpi=200, bbox_inches="tight")

print("\nChart saved to:", chart_path)
plt.show()

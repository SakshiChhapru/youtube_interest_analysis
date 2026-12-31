import csv
from datetime import date, timedelta
from pathlib import Path

import matplotlib.pyplot as plt

project_folder = Path(__file__).resolve().parent
csv_path = (
    project_folder / "Data" / "processed"
    / "channel_weekly_comparison.csv"
)

with csv_path.open(encoding="utf-8-sig", newline="") as file:
    weekly_rows = list(csv.DictReader(file))

channels = {
    row["channel_url"]: row["channel_name"]
    for row in weekly_rows
}

weekly_counts = {
    (row["channel_url"], date.fromisoformat(row["week_start"])):
        int(row["active_days"])
    for row in weekly_rows
}

# Complete weeks within our verified export window.
first_week = date(2026, 8, 17)
last_week = date(2026, 10, 12)

weeks = []
current_week = first_week

while current_week <= last_week:
    weeks.append(current_week)
    current_week += timedelta(days=7)

fig, ax = plt.subplots(figsize=(10, 5))

for channel_url, channel_name in channels.items():
    active_days = [
        weekly_counts.get((channel_url, week), 0)
        for week in weeks
    ]

    is_aromatix = channel_name == "AROMATIX"

    ax.plot(
        weeks,
        active_days,
        label=channel_name,
        color="#2F6B8A" if is_aromatix else "#C27B2A",
        marker="o" if is_aromatix else "s",
        linestyle="-" if is_aromatix else "--",
        linewidth=2
    )

    print(f"{channel_name}: {sum(active_days)} active days")

ax.set_xticks(weeks)
ax.set_xticklabels(
    [week.strftime("%d %b") for week in weeks],
    rotation=45,
    ha="right"
)

ax.set_ylim(0, 7)
ax.set_yticks(range(8))
ax.set_ylabel("Distinct active days")
ax.set_xlabel("Week starting Monday (UTC)")
ax.set_title(
    "Recurring activity versus a concentrated phase\n"
    "Complete weeks, 17 Aug–18 Oct 2026"
)
ax.legend()
ax.grid(axis="y", alpha=0.25)

fig.text(
    0.01, 0.01,
    "Zero = no identified channel activity. Partial boundary weeks excluded.",
    fontsize=9
)
fig.tight_layout(rect=[0, 0.05, 1, 1])

output_folder = project_folder / "outputs"
output_folder.mkdir(exist_ok=True)

chart_path = output_folder / "weekly_channel_comparison.png"
fig.savefig(chart_path, dpi=200, bbox_inches="tight")

print("Chart saved to:", chart_path)
plt.show()

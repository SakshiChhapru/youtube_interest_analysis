import csv
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt

project_folder = Path(__file__).resolve().parent
csv_path = project_folder / "Data" / "processed" / "channel_return_gaps.csv"

with csv_path.open(encoding="utf-8-sig", newline="") as file:
    gap_rows = list(csv.DictReader(file))

gap_rows.sort(
    key=lambda row: int(row["inactive_gap_days"]),
    reverse=True
)

labels = [
    f"{row['channel_name']} — return "
    f"{date.fromisoformat(row['return_date']).strftime('%d %b')}"
    for row in gap_rows
]

gap_days = [int(row["inactive_gap_days"]) for row in gap_rows]

fig, ax = plt.subplots(figsize=(12, 7))

bars = ax.barh(range(len(labels)), gap_days, color="#2F6B8A")
ax.set_yticks(range(len(labels)), labels=labels)
ax.invert_yaxis()

ax.set_xlim(0, max(gap_days) + 5)
ax.bar_label(bars, padding=4)
ax.set_xlabel("UTC dates without recorded activity between visits")
ax.set_title(
    "Ten longest recorded gaps before a return\n"
    "16 Aug–19 Oct 2026"
)

fig.text(
    0.01, 0.01,
    "Each bar represents one gap. Channels with at least 5 active days only.",
    fontsize=9
)
fig.tight_layout(rect=[0, 0.05, 1, 1])

output_folder = project_folder / "outputs"
output_folder.mkdir(exist_ok=True)

chart_path = output_folder / "channel_return_gaps.png"
fig.savefig(chart_path, dpi=200, bbox_inches="tight")

print("Gap rows loaded:", len(gap_rows))
print("Longest gap:", max(gap_days), "days")
print("Chart saved to:", chart_path)

plt.show()

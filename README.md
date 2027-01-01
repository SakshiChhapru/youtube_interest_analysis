# YouTube Interests: Recurring Activity, Concentrated Phases and Returns

This project uses Google Takeout history to explore a personal question: which YouTube channels receive recurring visits, which appear in concentrated phases, and which receive a return after a break?

The analysis describes recorded behaviour within a limited observation window. It does not measure watch duration or establish permanent changes in interest.

## Start here: a guide for recruiters and reviewers

You can understand the findings without installing Python, accessing BigQuery or opening the private history data.

1. Read the three findings below.
2. View the charts embedded beneath the three findings. The published chart images are stored in the repository's main folder.
3. Read the methods and limitations to understand how the measures were defined.
4. To review the implementation, start with inspect_history.py, then inspect the saved SQL queries and the plotting scripts.

The work demonstrates JSON inspection, filtering and data preparation in Python; channel-level aggregation and date analysis in SQL; and visual communication with Matplotlib. Python prepares a reusable event table, while BigQuery provides a separate SQL workflow for analysing that table. The dataset is small enough to analyse in Python alone; BigQuery was included to practise SQL and check results across tools.

## Dataset
The results below refer to one account's watch-history-other-account.json export.
| Check | Result |
| --- | --- |
| Earliest retained event date, UTC | 16 August 2026 |
| Latest retained event date, UTC | 19 October 2026 |
| Retained YouTube video events | 3,479 |
| Events with a channel URL | 3,416 |
| Events without a channel URL | 63, approximately 1.8% |


These dates describe the observed event range, rather than proving that every activity during the period was recorded. YouTube Music and other YouTube activity types were excluded from the analysis.

## Finding 1: repeat activity changes how channels rank

**Chart: “Top 10 channels by active days.”**

AROMATIX and FBFragrances each had activity on 38 distinct UTC dates. Anthony Mantello followed with 36. Their recorded event totals were 64, 66 and 67 respectively.

This comparison shows why event counts and active-day counts answer different questions. Anthony Mantello had the most recorded events of these three channels, while AROMATIX and FBFragrances appeared on more separate dates. Several events on one date increase the event count but contribute only one active day.

Active days are useful for identifying channels that repeatedly appear in the history. They do not reveal whether those dates are spread across the observation window or clustered together. That requires examining the timing, as in the next finding.

![Top 10 channels by distinct active days](watch-history-other-account_active_days.png)

**Interpretation:** AROMATIX and FBFragrances received frequent repeat activity during this observation window. This does not establish which channel received the most viewing time or was the viewer's favourite.

## Finding 2: AROMATIX shows recurring activity, while King Tafah shows a concentrated phase

**Chart: “Recurring activity versus a concentrated phase.”**

The comparison covers nine complete Monday-to-Sunday weeks, from 17 August to 18 October 2026.

AROMATIX had recorded activity in all nine weeks. Weekly active days were 6, 4, 5, 6, 5, 4, 4, 1 and 3. Activity declined in early October but appeared again on three dates in the final complete week.

King Tafah had 31 recorded events across eight active dates, from 29 August to 8 September: an inclusive span of 11 calendar dates. Those dates fell across three weeks, with 2, 5 and 1 active days respectively. No further identified activity for that channel appeared through 19 October, the end of the observed event range.

**Interpretation:** AROMATIX is an example of recurring activity across the window. King Tafah is a candidate for a short-lived phase within the same window. The comparison shows how the timing of activity adds information that a total event count cannot provide.

The examples were selected for illustration. Exploratory phase candidates had at least five active days, an inclusive first-to-last observed span of no more than 14 days, and a last observed date at least 14 days before the dataset's end. These thresholds are analysis choices, not validated definitions of an interest ending.

A zero on the weekly chart means no identified recorded activity for that channel in that week. It does not establish that the viewer had no interest or watched nothing outside the available history.

![Weekly active days for AROMATIX and King Tafah](weekly_channel_comparison.png)

## Finding 3: some channels receive returns after substantial recorded gaps

**Chart: “Ten longest recorded gaps before a return.”**

'Padho with Pratyush' had an event on 19 August and a subsequent return on 9 October. There were 50 intervening UTC dates without identified activity for that channel. Other examples included Matt Pocock, with a 37-day gap, and Connor Sinann, with a 36-day gap.

Each bar represents one completed gap between consecutive active dates for a channel. A channel may therefore appear more than once. Only channels with at least five active days were eligible for this chart.

![Ten longest recorded gaps before a return](channel_return_gaps.png)

**Interpretation:** A long absence from the recorded history can be followed by a return. This is a reason to avoid describing King Tafah's final recorded visit as permanent abandonment. The absence of a return before the dataset ends leaves the later outcome unknown.

The gap calculation counts the dates strictly between visits: return date - previous active date - 1. Activity on consecutive dates therefore has a gap of zero. These are calendar-date gaps, not exact elapsed 24-hour periods or a measure of complete inactivity on YouTube.

## Methods

1. Inspect the JSON structure and count activity types before selecting analytical fields.
2. Retain records with header == "YouTube" and a titleUrl whose parsed path is /watch.
3. Export five columns: time_utc, video_title, video_url, channel_name and channel_url.
4. Keep all retained events in the cleaned CSV, including repeat records and events missing a channel URL. No deduplication was performed.
5. Exclude missing channel URLs from channel-level calculations. Group by channel URL, using channel names as display labels.
6. Count distinct UTC dates for active days. Multiple events for a channel on one date count as one active day.
7. Use complete Monday-to-Sunday weeks for the weekly comparison. Exclude the partial boundary weeks and include zero-activity weeks for the selected channels.
8. Calculate internal gaps between consecutive distinct active dates and identify returns within the observed range.

Python and BigQuery checks agreed on the retained row count, missing channel URLs, date range and channel active-day results. Channel ties in the Python active-day ranking are ordered by name and then URL.

## Limitations

- Recorded events are not watch duration. They do not establish that a video was completed, watched attentively or watched for a particular number of minutes.
- The window is short. Roughly two months of history can show recurrence within that period, but cannot establish lasting interests over years.
- Observation boundaries matter. A channel's first appearance here is not necessarily its true discovery date. Its final appearance does not prove the viewer stopped returning permanently.
- Missing channel information affects attribution. The 63 events without channel URLs cannot be assigned to the channels shown in the charts.
- History may be incomplete. Deleted history, paused recording, activity on another account and other unrecorded activity could affect the patterns. This analysis does not establish whether these occurred.
- Dates use UTC. They may differ from the viewer's local Australian calendar dates. UTC was retained for consistency across Python and SQL.
- Selection rules affect the examples. The phase thresholds and five-active-day gap filter narrow the analysis. The gap chart describes selected return events, rather than a typical gap or an account-wide return rate.
- One account cannot represent all viewers. The findings are descriptive examples, not evidence about YouTube users generally or the causes of their behaviour.

## Reproduce the workflow

The private input JSON and cleaned event-level CSV are deliberately excluded from this repository. The published charts can be reviewed without them. To run the workflow yourself, use an authorised Google Takeout export. Another account or observation window will produce different results.

### 1. Prepare the data in Python

The project was developed with Python 3.14.2 and Matplotlib. All other Python imports are from the standard library.

Open a terminal in the project folder and install Matplotlib if needed:

```powershell
py -m pip install matplotlib
```

Create `Data/raw` and place your export at `Data/raw/watch-history-other-account.json`. To use another filename, update `file_path` in `inspect_history.py`.

```powershell
py inspect_history.py
```

The script exports `Data/processed/watch-history-other-account_cleaned_events.csv`, saves `outputs/watch-history-other-account_active_days.png`, and opens the chart window. Close that window before entering the next terminal command. Re-running the script replaces its generated files for the same input filename.

For the account analysed here, the checks were 3,479 exported rows, 63 missing channel URLs and 3,416 events linked to channels. These are comparison results for the original private export, not expected counts for a different export.

### 2. Import the CSV and run the SQL

The original BigQuery table was `youtube-interest-analytics.youtube_history.watch_events_other_account`. Create a table in your own project and replace that table reference in the SQL files. Use `TIMESTAMP` for `time_utc` and `STRING` for the other four columns. Import the CSV with its header row skipped.

The SQL files are in the repository's main folder:

| File | Purpose |
| --- | --- |
| `01_validate_import.sql` | Check row count, missing channel URLs and observed dates |
| `02_channel_active_days.sql` | Rank channels by distinct active dates |
| `03_aromatix_weekly_activity.sql` | Earlier single-channel weekly exploration; optional |
| `04_channel_activity_gaps.sql` | Find the ten longest eligible gaps and their return dates |
| `05_gap_endpoints.sql` | Standalone endpoint query; returns the same result as query 04 |
| `06_phase_candidates.sql` | Find concentrated-activity examples using the stated exploratory thresholds |
| `07_weekly_comparison.sql` | Produce the weekly AROMATIX and King Tafah comparison |

Run query 01 first and compare its results with the Python checks. Query 02 supports finding 1, queries 06 and 07 support finding 2, and query 04 supports finding 3. Query 05 is an alternative to query 04; it is not an additional required step.

Queries 03 and 07 select the example channels by their display names and then group by channel URL. If you reuse these queries for other examples, inspect the channel URLs and names before changing the selections.

### 3. Export query results and plot them

Download the results as CSV directly from BigQuery, retaining the column headers and ISO dates such as `2026-10-09`:

| Query result | Save as |
| --- | --- |
| `07_weekly_comparison.sql` | `Data/processed/channel_weekly_comparison.csv` |
| `04_channel_activity_gaps.sql` | `Data/processed/channel_return_gaps.csv` |

The weekly CSV needs `channel_url`, `channel_name`, `week_start` and `active_days`. The gap CSV needs `channel_name`, `return_date` and `inactive_gap_days`. Other exported columns can remain in the CSVs.

```powershell
py plot_weekly_activity.py
py plot_return_gaps.py
```

Close each chart window to allow the terminal to finish the command. The scripts save `outputs/weekly_channel_comparison.png` and `outputs/channel_return_gaps.png` before displaying them.

**Reuse limitation:** the weekly plot's `first_week`, `last_week` and title, and the gap plot's title, are fixed to this analysis period. For a different export, verify its observation boundaries and update those dates. The SQL weekly export contains observed channel-weeks; Python fills missing weeks with zeros and selects the complete weeks used here.

The published chart PNGs currently sit beside the README. Re-generated chart files are written into `outputs`. If you replace the published charts with files inside `outputs`, update the README image paths to match. The older `aromatix_weekly_active_days.png` is supplementary; the three embedded charts are the main deliverables.

The workflow includes manual BigQuery import and query-result export steps. The cleaning script alone produces the active-day ranking chart, not all three charts. Raw history and cleaned event-level files should remain private when publishing an updated repository.

## Conclusion

This account shows three distinct patterns: repeated activity across many dates, a concentrated period followed by no further identified activity, and returns after long recorded gaps. The history supports these descriptions of behaviour within the observed window. A longer observation period would be needed to assess whether the patterns persist.

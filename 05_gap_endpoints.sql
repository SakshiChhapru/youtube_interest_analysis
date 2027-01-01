-- Standalone return-gap endpoint query.
-- This returns the same ten gap events as 04_channel_activity_gaps.sql.
-- Run either query 04 or this query when exporting channel_return_gaps.csv.

WITH active_dates AS (
  SELECT
    channel_url,
    ANY_VALUE(channel_name) AS channel_name,
    DATE(time_utc, 'UTC') AS activity_date
  FROM `youtube-interest-analytics.youtube_history.watch_events_other_account`
  WHERE channel_url IS NOT NULL
    AND channel_url != ''
  GROUP BY channel_url, activity_date
),

date_gaps AS (
  SELECT
    *,
    LAG(activity_date) OVER (
      PARTITION BY channel_url
      ORDER BY activity_date
    ) AS previous_active_date
  FROM active_dates
)

SELECT
  channel_url,
  channel_name,
  previous_active_date AS last_activity_before_gap,
  activity_date AS return_date,
  DATE_DIFF(activity_date, previous_active_date, DAY) - 1
    AS inactive_gap_days
FROM date_gaps
WHERE previous_active_date IS NOT NULL
  AND channel_url IN (
    SELECT channel_url
    FROM active_dates
    GROUP BY channel_url
    HAVING COUNT(*) >= 5
  )
ORDER BY inactive_gap_days DESC, channel_url, return_date
LIMIT 10;
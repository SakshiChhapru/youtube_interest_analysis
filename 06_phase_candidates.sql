WITH channel_activity AS (
  SELECT
    channel_url,
    ANY_VALUE(channel_name) AS channel_name,
    COUNT(*) AS recorded_video_events,
    COUNT(DISTINCT DATE(time_utc, 'UTC')) AS active_days,
    MIN(DATE(time_utc, 'UTC')) AS first_observed_date,
    MAX(DATE(time_utc, 'UTC')) AS last_observed_date
  FROM `youtube-interest-analytics.youtube_history.watch_events_other_account`
  WHERE channel_url IS NOT NULL
    AND channel_url != ''
  GROUP BY channel_url
),

export_bounds AS (
  SELECT
    MAX(DATE(time_utc, 'UTC')) AS export_end
  FROM `youtube-interest-analytics.youtube_history.watch_events_other_account`
)

SELECT
  channel_activity.*,
  DATE_DIFF(last_observed_date, first_observed_date, DAY) + 1
    AS observed_span_days,
  DATE_DIFF(export_end, last_observed_date, DAY)
    AS days_to_export_end
FROM channel_activity
CROSS JOIN export_bounds
WHERE active_days >= 5
  AND DATE_DIFF(last_observed_date, first_observed_date, DAY) + 1 <= 14
  AND DATE_DIFF(export_end, last_observed_date, DAY) >= 14
ORDER BY active_days DESC, recorded_video_events DESC, channel_url
LIMIT 10;
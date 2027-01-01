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
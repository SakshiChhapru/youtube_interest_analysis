SELECT
  channel_url,
  ANY_VALUE(channel_name) AS channel_name,
  DATE_TRUNC(DATE(time_utc, 'UTC'), WEEK(MONDAY)) AS week_start,
  COUNT(*) AS recorded_video_events,
  COUNT(DISTINCT DATE(time_utc, 'UTC')) AS active_days
FROM `youtube-interest-analytics.youtube_history.watch_events_other_account`
WHERE channel_name IN ('AROMATIX', 'King Tafah')
  AND channel_url IS NOT NULL
  AND channel_url != ''
GROUP BY channel_url, week_start
ORDER BY channel_name, week_start;
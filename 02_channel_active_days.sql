SELECT
  channel_url,
  ANY_VALUE(channel_name) AS channel_name,
  COUNT(*) AS recorded_video_events,
  COUNT(DISTINCT DATE(time_utc, 'UTC')) AS active_days
FROM `youtube-interest-analytics.youtube_history.watch_events_other_account`
WHERE channel_url IS NOT NULL
  AND channel_url != ''
GROUP BY channel_url
ORDER BY active_days DESC, channel_name ASC, channel_url ASC
LIMIT 10;
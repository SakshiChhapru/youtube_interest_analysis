SELECT
  COUNT(*) AS total_video_events,
  COUNTIF(channel_url IS NULL OR channel_url = '') AS missing_channel_urls,
  MIN(DATE(time_utc, 'UTC')) AS earliest_date,
  MAX(DATE(time_utc, 'UTC')) AS latest_date
FROM `youtube-interest-analytics.youtube_history.watch_events_other_account`;
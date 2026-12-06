-- Q7: Quais hashtags acompanham o tema?
SELECT trim(h) AS hashtag, COUNT(*) AS posts
FROM bluesky.silver_posts
LATERAL VIEW explode(hashtags) x AS h
WHERE relevante = true AND trim(h) <> ''
GROUP BY trim(h)
ORDER BY posts DESC
LIMIT 20;

-- Q3: Em que horas do dia (Brasilia) as pessoas mais falam sobre o tema?
SELECT hour(evento_em_brt) AS hora, COUNT(*) AS posts
FROM bluesky.silver_posts
WHERE relevante = true
GROUP BY hour(evento_em_brt)
ORDER BY hora;

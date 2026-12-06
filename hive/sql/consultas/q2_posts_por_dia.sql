-- Q2: Como evolui o assunto ao longo dos dias (horario de Brasilia)?
SELECT dt_brt AS dia, COUNT(*) AS posts
FROM bluesky.silver_posts
WHERE relevante = true
GROUP BY dt_brt
ORDER BY dia;

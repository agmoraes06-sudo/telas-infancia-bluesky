-- Q5: Em que contexto de infancia/escola o assunto aparece?
SELECT trim(termo) AS termo, COUNT(*) AS posts
FROM bluesky.silver_posts
LATERAL VIEW explode(termos_crianca) x AS termo
WHERE relevante = true AND trim(termo) <> ''
GROUP BY trim(termo)
ORDER BY posts DESC
LIMIT 20;

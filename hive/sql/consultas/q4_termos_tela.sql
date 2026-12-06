-- Q4: Quais dispositivos/conteudos de tela sao mais citados?
SELECT trim(termo) AS termo, COUNT(*) AS posts
FROM bluesky.silver_posts
LATERAL VIEW explode(termos_tela) x AS termo
WHERE relevante = true AND trim(termo) <> ''
GROUP BY trim(termo)
ORDER BY posts DESC
LIMIT 20;

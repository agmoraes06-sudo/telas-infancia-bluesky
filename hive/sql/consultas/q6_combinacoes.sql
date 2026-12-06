-- Q6: Quais combinacoes "tela + crianca/escola" aparecem juntas com mais frequencia?
SELECT trim(t) AS termo_tela, trim(c) AS termo_crianca, COUNT(*) AS posts
FROM bluesky.silver_posts
LATERAL VIEW explode(termos_tela) a AS t
LATERAL VIEW explode(termos_crianca) b AS c
WHERE relevante = true AND trim(t) <> '' AND trim(c) <> ''
GROUP BY trim(t), trim(c)
ORDER BY posts DESC
LIMIT 20;

-- Q1: Funil da coleta: quantos posts foram coletados e quantos sao realmente do tema?
SELECT COUNT(*) AS total_coletados,
       SUM(CASE WHEN relevante THEN 1 ELSE 0 END) AS total_relevantes,
       ROUND(100 * SUM(CASE WHEN relevante THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_relevantes,
       COUNT(DISTINCT CASE WHEN relevante THEN autor_hash END) AS autores_distintos,
       MIN(CASE WHEN relevante THEN evento_em_brt END) AS primeiro_post_brt,
       MAX(CASE WHEN relevante THEN evento_em_brt END) AS ultimo_post_brt,
       ROUND(AVG(CASE WHEN relevante THEN length(texto) END), 0) AS tamanho_medio_texto
FROM bluesky.silver_posts;

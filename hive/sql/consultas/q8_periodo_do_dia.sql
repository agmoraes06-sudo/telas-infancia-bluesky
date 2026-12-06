-- Q8: Em qual periodo do dia (Brasilia) o assunto aparece mais?
SELECT CASE WHEN hour(evento_em_brt) < 6  THEN '1 - Madrugada (0h-5h)'
            WHEN hour(evento_em_brt) < 12 THEN '2 - Manha (6h-11h)'
            WHEN hour(evento_em_brt) < 18 THEN '3 - Tarde (12h-17h)'
            ELSE '4 - Noite (18h-23h)' END AS periodo,
       COUNT(*) AS posts
FROM bluesky.silver_posts
WHERE relevante = true
GROUP BY CASE WHEN hour(evento_em_brt) < 6  THEN '1 - Madrugada (0h-5h)'
              WHEN hour(evento_em_brt) < 12 THEN '2 - Manha (6h-11h)'
              WHEN hour(evento_em_brt) < 18 THEN '3 - Tarde (12h-17h)'
              ELSE '4 - Noite (18h-23h)' END
ORDER BY periodo;

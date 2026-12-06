-- SILVER: campos extraidos, marcacao de relevancia, sem duplicatas (mesmo post_id), horario de Brasilia (UTC-3).
-- O autor ja chega como hash (autor_hash); o DID e a URI nunca foram guardados.
USE bluesky;

CREATE TABLE IF NOT EXISTS silver_posts (
  post_id STRING, autor_hash STRING, texto STRING, idioma STRING,
  hashtags ARRAY<STRING>, termos_tela ARRAY<STRING>, termos_crianca ARRAY<STRING>,
  evento_em_utc TIMESTAMP, evento_em_brt TIMESTAMP, dt_brt STRING, origem STRING,
  relevante BOOLEAN
) STORED AS PARQUET;

INSERT OVERWRITE TABLE silver_posts
SELECT post_id, autor_hash, texto, idioma, hashtags, termos_tela, termos_crianca,
       evento_em_utc,
       evento_em_utc - INTERVAL '3' HOUR,
       date_format(evento_em_utc - INTERVAL '3' HOUR, 'yyyy-MM-dd'),
       origem,
       -- RELEVANTE = fala de tela/dispositivo E de crianca/familia/escola, sem xingamento "filho da p...".
       -- A coleta (Bronze) usa uma rede ampla; aqui a Silver refina para aumentar a precisao.
       ( concat_ws(',', termos_tela) RLIKE '(^|,)(tela|telas|telinha|telinhas|tempo de tela|ecra|ecras|tempo de ecra|celular|celulares|smartphone|smartphones|tablet|tablets|ipad|videogame|videogames|video game|roblox|fortnite|minecraft|youtube kids|desenho animado|desenhos animados)(,|$)'
         AND concat_ws(',', termos_crianca) RLIKE '(^|,)(crianca|criancas|filho|filha|filhos|filhas|bebe|bebes|infantil|infantis|creche|pre-escola|pre escola|escola|escolas)(,|$)'
         AND NOT (translate(lower(texto), 'áàâãäéèêëíìîïóòôõöúùûüç', 'aaaaaeeeeiiiiooooouuuuc') RLIKE 'filhos? d[aeo]s? (uma )?puta|filho da p( |$)')
       ) AS relevante
FROM (
  SELECT t.*, ROW_NUMBER() OVER (PARTITION BY post_id ORDER BY evento_em_utc) AS rn
  FROM (
    SELECT
      get_json_object(linha, '$.post_id')    AS post_id,
      get_json_object(linha, '$.autor_hash') AS autor_hash,
      get_json_object(linha, '$.texto')      AS texto,
      get_json_object(linha, '$.idioma')     AS idioma,
      split(regexp_replace(coalesce(get_json_object(linha, '$.hashtags'), ''), '[\\[\\]"]', ''), ',') AS hashtags,
      split(regexp_replace(coalesce(get_json_object(linha, '$.termos_tela'), ''), '[\\[\\]"]', ''), ',') AS termos_tela,
      split(regexp_replace(coalesce(get_json_object(linha, '$.termos_crianca'), ''), '[\\[\\]"]', ''), ',') AS termos_crianca,
      CAST(regexp_replace(substr(get_json_object(linha, '$.evento_em'), 1, 19), 'T', ' ') AS TIMESTAMP) AS evento_em_utc,
      get_json_object(linha, '$.origem')     AS origem
    FROM bronze_posts
  ) t
  WHERE t.post_id IS NOT NULL AND t.texto IS NOT NULL AND length(trim(t.texto)) > 0
        AND t.evento_em_utc IS NOT NULL
) d
WHERE rn = 1;

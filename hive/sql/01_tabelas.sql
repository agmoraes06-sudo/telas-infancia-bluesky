-- BRONZE: o JSON de cada post fica numa unica coluna de texto (schema-on-read).
CREATE DATABASE IF NOT EXISTS bluesky;
USE bluesky;

CREATE EXTERNAL TABLE IF NOT EXISTS bronze_posts (linha STRING)
PARTITIONED BY (dt STRING)
STORED AS TEXTFILE
LOCATION '/data/bronze/bluesky/posts';

MSCK REPAIR TABLE bronze_posts;

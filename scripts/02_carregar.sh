#!/bin/bash
# Envia os arquivos do coletor para o HDFS e cria as tabelas Bronze e Silver.
cd "$(dirname "$0")/.."
BEE="docker compose exec -T hive beeline -u jdbc:hive2://localhost:10000 --silent=true"
echo ">> Enviando dados para o HDFS..."
docker compose exec -T namenode bash -c '
  hdfs dfs -mkdir -p /data/bronze/bluesky/posts &&
  ls /entrada/bronze/bluesky/posts/ >/dev/null &&
  hdfs dfs -put -f /entrada/bronze/bluesky/posts/dt=* /data/bronze/bluesky/posts/ &&
  hdfs dfs -ls -R /data/bronze | tail -5' || { echo "ERRO: nao achei os dados do coletor. Confira a pasta (veja o LEIA-ME)."; exit 1; }
echo ">> Criando tabelas (Bronze)..."
$BEE -f /sql/01_tabelas.sql || { echo "ERRO na etapa Bronze"; exit 1; }
echo ">> Limpando e organizando (Silver)..."
$BEE -f /sql/02_silver.sql || { echo "ERRO na etapa Silver"; exit 1; }
echo ">> Pronto. Posts na Silver:"
$BEE --outputformat=csv2 -e "select count(*) as posts from bluesky.silver_posts;"

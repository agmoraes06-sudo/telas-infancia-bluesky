#!/bin/bash
# Sobe HDFS + Hive e espera ficarem prontos (pode levar 2-4 minutos).
cd "$(dirname "$0")/.."
docker compose up -d || { echo "ERRO: o Docker nao subiu. O Docker Desktop esta aberto?"; exit 1; }
echo ">> Esperando o HDFS..."
for i in $(seq 1 60); do
  docker compose exec -T namenode hdfs dfs -ls / >/dev/null 2>&1 && break; sleep 5
done
docker compose exec -T namenode hdfs dfs -ls / >/dev/null 2>&1 || { echo "ERRO: HDFS nao respondeu. Rode: docker compose logs namenode"; exit 1; }
echo ">> HDFS ok. Esperando o Hive (demora um pouco)..."
for i in $(seq 1 90); do
  docker compose exec -T hive beeline -u jdbc:hive2://localhost:10000 -e "show databases;" >/dev/null 2>&1 && { echo ">> Hive ok. Tudo pronto!"; exit 0; }
  sleep 5
done
echo "ERRO: Hive nao respondeu. Rode: docker compose logs hive"; exit 1

#!/bin/bash
# Roda as 7 consultas HiveQL e salva os resultados em resultados/*.csv
cd "$(dirname "$0")/.."
mkdir -p resultados
for f in hive/sql/consultas/q*.sql; do
  nome=$(basename "$f" .sql)
  echo ">> $nome"
  docker compose exec -T hive beeline -u jdbc:hive2://localhost:10000 --silent=true \
     --outputformat=csv2 -f "/sql/consultas/$nome.sql" > "resultados/$nome.csv" 2> "resultados/$nome.erro.txt"
  [ -s "resultados/$nome.csv" ] && rm -f "resultados/$nome.erro.txt" || echo "   (sem resultado ou erro: veja resultados/$nome.erro.txt)"
done
echo ">> Consultas concluidas. Arquivos em resultados/"

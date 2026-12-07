# Telas na infância no Bluesky — Projeto Integrador V-B (PUC Goiás)

Análise de publicações **públicas** do Bluesky em português sobre o uso de telas por crianças,
em parceria com a **Escola Cristã de Trindade** (Trindade, Goiás). Pergunta do projeto: *o que as pessoas
falam sobre celular, tablet e telas com crianças, e quando falam?* O resultado apoia a comunicação
da escola com as famílias.

> Este repositório contém **código, scripts HiveQL e instruções**. **Nenhum dado coletado é versionado.**

## Arquitetura

```
Bluesky (Jetstream, WebSocket)
        │  posts públicos em português
        ▼
Coletor Python ── filtro por tema ── pseudonimiza autor ──► arquivos JSON Lines (Bronze)
        ▼
HDFS (Hadoop)  /data/bronze/bluesky/posts/dt=AAAA-MM-DD/
        ▼
Hive (HiveQL)  Bronze → Silver (limpa, sem duplicatas, horário de Brasília, marca "relevante")
        ▼
7 consultas HiveQL ──► resultados/*.csv
        ▼
Dashboard Streamlit (somente contagens)
```

| Etapa | Tecnologia | Onde |
|---|---|---|
| Coleta | Python + WebSocket (Jetstream do Bluesky) | `ingestion/` |
| Armazenamento | Hadoop HDFS (Docker) | `docker-compose.yml` |
| Análise | Apache Hive 3.1.3, modo local | `hive/sql/` |
| Dashboard | Streamlit + pandas | `dashboard/` |

## Estrutura

```
ingestion/      coletor (collector.py, parser_posts.py, keywords.py, hdfs_writer.py) e testes
hive/conf/      configuração do Hive
hive/sql/       01_tabelas.sql, 02_silver.sql e consultas/q1..q7 (HiveQL)
scripts/        00_coletor.sh, 01_subir.sh, 02_carregar.sh, 03_consultas.sh, 04_dashboard.sh
dashboard/      app.py e dados_exemplo/ (FICTÍCIOS, só para demonstrar o painel)
resultados/     CSVs gerados pelas consultas (não versionados)
```

## Como executar

Requisitos: Python 3.10+ e Docker (Docker Desktop, ou GitHub Codespaces — há `.devcontainer/`).

1. **Coleta** (deixe rodando; Ctrl+C para parar):
   ```
   cp ingestion/src/.env.example ingestion/src/.env     # troque AUTHOR_SALT por um texto secreto seu
   bash scripts/00_coletor.sh
   ```
   Os posts ficam em `ingestion/src/data/` (não versionado). Com `BACKFILL_HOURS=72` o coletor recupera
   as últimas 72 h na primeira execução e depois retoma de onde parou (`cursor.txt`).
2. **Subir HDFS e Hive:** `bash scripts/01_subir.sh`
3. **Carregar no HDFS e criar tabelas Bronze/Silver:** `bash scripts/02_carregar.sh`
4. **Rodar as 7 consultas HiveQL:** `bash scripts/03_consultas.sh` (gera `resultados/*.csv`)
5. **Dashboard:** `bash scripts/04_dashboard.sh` → http://localhost:8501
   (sem `resultados/`, o painel mostra dados fictícios de exemplo com aviso).

Para desligar o ambiente: `docker compose down`. Interfaces: HDFS em http://localhost:9870.

Se o `01_subir.sh` falhar com "container with given ID already exists", rode `docker compose down`
(ou `docker rm -f namenode datanode hive`) e repita.

## Consultas HiveQL (`hive/sql/consultas/`)

| Arquivo | Pergunta |
|---|---|
| q1_resumo | Quantos posts foram coletados e quantos são do tema? |
| q2_posts_por_dia | Como o assunto evolui por dia? |
| q3_posts_por_hora | Em que horas (Brasília) mais se fala do tema? |
| q4_termos_tela | Quais telas/conteúdos são mais citados? |
| q5_termos_crianca | Em que contexto de infância/escola aparece? |
| q6_combinacoes | Quais combinações tela + criança/escola são mais frequentes? |
| q7_periodo_do_dia | Em qual período do dia o tema aparece mais? |

## Resultados da coleta final (04 a 06/12/2026)

| Indicador | Valor |
|---|---|
| Posts coletados (após filtro por idioma e tema) | 150 |
| Posts relevantes (tela/dispositivo **e** criança/família/escola) | 36 (24,0%) |
| Autores distintos entre os relevantes (anônimos) | 32 |
| Dispositivo/tela mais citado | celular (13 posts), depois tela (7), tablet (5) e videogame (5) |
| Termo de infância mais frequente | criança (11), crianças (8), escola (6), filho (6) |
| Período do dia com mais posts | manhã (16), seguida de tarde (9), noite (7) e madrugada (4) |

Os valores acima vêm de `resultados/q1..q7` gerados pelo Hive. A amostra é pequena; leia-os como
indícios, não como retrato da população.

## Privacidade e LGPD

- Só dados **públicos** do Bluesky; sem dados de alunos, famílias ou funcionários da escola.
- **Minimização:** filtro por idioma (português) e por tema; o **DID e a URI do autor nunca são guardados**.
  Links e menções (@) são removidos ou substituídos no texto.
- **Pseudonimização:** autor e post viram *hashes com sal* secreto (`AUTHOR_SALT`, no `.env`, fora do Git).
- O painel mostra **somente contagens**; textos de publicações não são exibidos.
- O texto bruto ainda é dado de pessoas e pode conter nomes: por isso fica apenas no ambiente local de análise.

## Limitações

- **Volume pequeno:** o Bluesky tem poucos posts em português sobre o tema (cerca de 150 coletados em ~2,5 dias,
  36 considerados relevantes); resultados são indicativos, não representativos. Em amostra tão pequena,
  gráficos por hora variam muito.
- **Ruído do filtro:** a busca por palavras-chave captura posts que citam telas e crianças sem tratar do tema
  (por exemplo, memórias de infância e menções casuais). A Silver aplica uma regra de relevância para reduzir
  isso, mas ela não foi validada por revisão manual de todos os posts; trate a contagem de "relevantes" como
  estimativa.
- **Viés da plataforma:** o Bluesky tem público específico e não representa as famílias da escola.
- Hive em modo local (sem YARN), um único DataNode e sem autenticação: uso acadêmico.
- Horários convertidos de UTC para Brasília (UTC-3); a data de criação informada pelo cliente pode divergir.
- Hashtags foram coletadas, mas quase não aparecem nos posts do tema (1 em 36 relevantes); por isso a
  análise por hashtag foi retirada.

## Interação com a organização parceira

A proposta foi apresentada à coordenação da Escola Cristã de Trindade em 26/11/2026; o registro está na ata
anexada ao relatório técnico.

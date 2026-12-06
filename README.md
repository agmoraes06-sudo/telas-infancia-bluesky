# Telas na infância no Bluesky — Projeto Integrador V-B (PUC Goiás)

Análise de publicações **públicas** do Bluesky em português sobre o uso de telas por crianças,
em parceria com a **Escola Cristã de Trindade**. Pergunta do projeto: *o que as pessoas falam
sobre celular, tablet e telas com crianças, e quando falam?* O resultado apoia a comunicação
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
8 consultas HiveQL ──► resultados/*.csv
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
hive/sql/       01_tabelas.sql, 02_silver.sql e consultas/q1..q8 (HiveQL)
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
4. **Rodar as 8 consultas HiveQL:** `bash scripts/03_consultas.sh` (gera `resultados/*.csv`)
5. **Dashboard:** `bash scripts/04_dashboard.sh` → http://localhost:8501
   (sem `resultados/`, o painel mostra dados fictícios de exemplo com aviso).

Para desligar o ambiente: `docker compose down`. Interfaces: HDFS em http://localhost:9870.

## Consultas HiveQL (`hive/sql/consultas/`)

| Arquivo | Pergunta |
|---|---|
| q1_resumo | Quantos posts foram coletados e quantos são do tema? |
| q2_posts_por_dia | Como o assunto evolui por dia? |
| q3_posts_por_hora | Em que horas (Brasília) mais se fala do tema? |
| q4_termos_tela | Quais telas/conteúdos são mais citados? |
| q5_termos_crianca | Em que contexto de infância/escola aparece? |
| q6_combinacoes | Quais combinações tela + criança/escola são mais frequentes? |
| q7_hashtags | Quais hashtags acompanham o tema? |
| q8_periodo_do_dia | Em qual período do dia o tema aparece mais? |

## Privacidade e LGPD

- Só dados **públicos** do Bluesky; sem dados de alunos, famílias ou funcionários da escola.
- **Minimização:** filtro por idioma (português) e por tema; o **DID e a URI do autor nunca são guardados**.
- **Pseudonimização:** autor e post viram *hashes com sal* secreto (`AUTHOR_SALT`, no `.env`, fora do Git).
- O painel mostra **somente contagens**; textos de publicações não são exibidos.
- O texto bruto ainda é dado de pessoas e pode conter nomes: por isso fica apenas no ambiente local de análise.

## Limitações

- Volume pequeno: o Bluesky tem poucos posts em português sobre o tema; resultados são indicativos, não representativos.
- Filtro por palavras-chave gera ruído; por isso a Silver aplica uma regra de relevância e a precisão é estimada por revisão manual de amostra.
- Hive em modo local (sem YARN), um único DataNode e sem autenticação: uso acadêmico.
- Horários convertidos de UTC para Brasília (UTC-3); a data de criação informada pelo cliente pode divergir.

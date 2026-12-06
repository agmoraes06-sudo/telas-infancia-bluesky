# -*- coding: utf-8 -*-
"""Dashboard: uso de telas na infancia no Bluesky (parceria: Escola Crista de Trindade)."""
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent
REAL = RAIZ / "resultados"
EXEMPLO = Path(__file__).resolve().parent / "dados_exemplo"

st.set_page_config(page_title="Telas na infância – Bluesky", layout="wide")
st.title("Uso de telas na infância: o que se fala no Bluesky")
st.caption("Projeto Integrador V-B · PUC Goiás · Parceria: Escola Cristã de Trindade · "
           "Publicações públicas em português, sem identificação de autores.")

tem_real = (REAL / "q1_resumo.csv").exists() and (REAL / "q1_resumo.csv").stat().st_size > 0
base = REAL if tem_real else EXEMPLO
if tem_real:
    st.success("Exibindo dados REAIS coletados do Bluesky.")
else:
    st.warning("Exibindo DADOS DE EXEMPLO (fictícios), só para demonstrar o painel. "
               "Rode as consultas para ver os dados reais.")


def ler(nome):
    p = base / f"{nome}.csv"
    return pd.read_csv(p) if p.exists() and p.stat().st_size > 0 else pd.DataFrame()


resumo = ler("q1_resumo")
if not resumo.empty:
    r = resumo.iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Posts coletados", int(r["total_coletados"]))
    c2.metric("Posts do tema (relevantes)", int(r["total_relevantes"]))
    c3.metric("% relevantes", f"{r['pct_relevantes']}%")
    c4.metric("Autores distintos (anônimos)", int(r["autores_distintos"]))
    st.caption(f"Período dos posts relevantes (horário de Brasília): "
               f"{r['primeiro_post_brt']}  →  {r['ultimo_post_brt']}. "
               "A coleta usa uma rede ampla de palavras-chave; o Hive refina para os posts que "
               "falam de telas/dispositivos E de crianças, família ou escola.")

st.header("Quando as pessoas falam sobre o tema?")
a, b = st.columns(2)
dia = ler("q2_posts_por_dia")
if not dia.empty:
    a.subheader("Por dia")
    a.line_chart(dia.set_index("dia")["posts"])
hora = ler("q3_posts_por_hora")
if not hora.empty:
    b.subheader("Por hora do dia (Brasília)")
    h = hora.set_index("hora")["posts"].reindex(range(24), fill_value=0)
    b.bar_chart(h)
per = ler("q8_periodo_do_dia")
if not per.empty:
    st.subheader("Por período do dia")
    st.bar_chart(per.set_index("periodo")["posts"])

st.header("O que se fala?")
c, d = st.columns(2)
tela = ler("q4_termos_tela")
if not tela.empty:
    c.subheader("Telas e conteúdos mais citados")
    c.bar_chart(tela.set_index("termo")["posts"])
cri = ler("q5_termos_crianca")
if not cri.empty:
    d.subheader("Contexto de infância e escola")
    d.bar_chart(cri.set_index("termo")["posts"])
comb = ler("q6_combinacoes")
if not comb.empty:
    st.subheader("Combinações mais frequentes (tela + criança/escola)")
    st.dataframe(comb, use_container_width=True, hide_index=True)
tags = ler("q7_hashtags")
if not tags.empty:
    st.subheader("Hashtags")
    st.bar_chart(tags.set_index("hashtag")["posts"])

st.divider()
st.caption("Privacidade (LGPD): o painel mostra só contagens. Textos das publicações não são exibidos; "
           "o identificador do autor é um hash com sal e o DID/URI nunca foram armazenados.")

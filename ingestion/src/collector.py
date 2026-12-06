# -*- coding: utf-8 -*-
"""Coletor de publicacoes publicas do Bluesky (Jetstream) sobre uso de telas na infancia."""
import asyncio
import json
import logging
import os
import ssl
import time
from collections import Counter, OrderedDict
from pathlib import Path
from urllib.parse import urlencode

import certifi
import websockets

import keywords
from hdfs_writer import Escritor
from parser_posts import Filtro, processar_evento

log = logging.getLogger("collector")


def carregar_env(caminho=".env"):
    """Le um arquivo .env simples (CHAVE=valor), sem sobrescrever o ambiente."""
    p = Path(caminho)
    if not p.exists():
        return
    for linha in p.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha and not linha.startswith("#") and "=" in linha:
            chave, valor = linha.split("=", 1)
            os.environ.setdefault(chave.strip(), valor.strip())


def env(nome, padrao):
    return os.environ.get(nome, padrao)


def contexto_ssl():
    """Usa os certificados do pacote certifi (resolve CERTIFICATE_VERIFY_FAILED no macOS)."""
    return ssl.create_default_context(cafile=certifi.where())


class Coletor:
    def __init__(self):
        self.ssl = contexto_ssl()
        self.url = env("JETSTREAM_URL", "wss://jetstream2.us-east.bsky.network/subscribe")
        self.tamanho_lote = int(env("BATCH_SIZE", "100"))
        self.segundos_lote = int(env("BATCH_SECONDS", "300"))
        self.backfill_horas = float(env("BACKFILL_HOURS", "0"))
        self.sal = env("AUTHOR_SALT", "troque-este-sal")
        self.aceitar_sem_idioma = env("ACCEPT_NO_LANG", "false").lower() == "true"
        saida = env("OUTPUT_DIR", "data")
        self.arquivo_cursor = Path(saida) / "cursor.txt"
        self.escritor = Escritor(saida, env("HDFS_WEBHDFS_URL", ""),
                                 env("HDFS_BASE", "/data/bronze/bluesky/posts"),
                                 env("HDFS_USER", "root"))
        self.filtro = Filtro(keywords.TERMOS_TELA, keywords.TERMOS_CRIANCA_ESCOLA, keywords.TERMOS_EXCLUSAO)
        self.vistos = OrderedDict()
        self.lote = []
        self.stats = Counter()
        self.ultimo_time_us = None
        self.ultimo_flush = time.monotonic()
        self.ultimo_log = time.monotonic()
        self.ultimo_cursor = time.monotonic()

    # ---- cursor ----
    def _ler_cursor(self):
        if self.arquivo_cursor.exists():
            try:
                return int(self.arquivo_cursor.read_text().strip()) - 5_000_000  # volta 5 s
            except ValueError:
                pass
        if self.backfill_horas > 0:
            return int((time.time() - self.backfill_horas * 3600) * 1_000_000)
        return None

    def _salvar_cursor(self):
        if self.ultimo_time_us:
            self.arquivo_cursor.parent.mkdir(parents=True, exist_ok=True)
            self.arquivo_cursor.write_text(str(self.ultimo_time_us))
            self.ultimo_cursor = time.monotonic()

    def _montar_url(self, cursor):
        params = [("wantedCollections", "app.bsky.feed.post")]
        if cursor:
            params.append(("cursor", str(cursor)))
        return f"{self.url}?{urlencode(params)}"

    def _opcoes_conexao(self, url):
        opcoes = {"max_size": None, "ping_interval": 20, "ping_timeout": 20}
        if url.startswith("wss://"):
            opcoes["ssl"] = self.ssl
        return opcoes

    # ---- gravacao ----
    def descarregar(self):
        if self.lote:
            gravados = self.escritor.gravar_lote(self.lote)
            self.stats["gravados"] += gravados
            log.info("Lote gravado: %d publicacoes", gravados)
            self.lote = []
        self.ultimo_flush = time.monotonic()
        self._salvar_cursor()  # so avanca o cursor quando nada ficou pendente

    def _tratar(self, mensagem):
        self.stats["recebidos"] += 1
        evento = json.loads(mensagem)
        if isinstance(evento, dict) and isinstance(evento.get("time_us"), int):
            self.ultimo_time_us = evento["time_us"]
        registro = processar_evento(evento, self.filtro, self.sal, self.aceitar_sem_idioma)
        if registro is not None:
            if registro["post_id"] in self.vistos:
                self.stats["duplicados"] += 1
            else:
                self.vistos[registro["post_id"]] = True
                if len(self.vistos) > 50_000:
                    self.vistos.popitem(last=False)
                self.lote.append(registro)
                self.stats["aceitos"] += 1
        agora = time.monotonic()
        if len(self.lote) >= self.tamanho_lote or (self.lote and agora - self.ultimo_flush >= self.segundos_lote):
            self.descarregar()
        elif not self.lote and agora - self.ultimo_cursor >= 30:
            self._salvar_cursor()
        if agora - self.ultimo_log >= 60:
            log.info("Estatisticas: %s", dict(self.stats))
            self.ultimo_log = agora

    # ---- laco principal ----
    async def executar(self):
        espera = 1
        try:
            while True:
                url = self._montar_url(self._ler_cursor())
                log.info("Conectando: %s", url)
                try:
                    async with websockets.connect(url, **self._opcoes_conexao(url)) as ws:
                        espera = 1
                        async for mensagem in ws:
                            self._tratar(mensagem)
                except (websockets.exceptions.WebSocketException, OSError, asyncio.TimeoutError) as erro:
                    log.warning("Conexao caiu (%s). Nova tentativa em %ds.", erro, espera)
                self.descarregar()
                await asyncio.sleep(espera)
                espera = min(espera * 2, 60)
        finally:
            self.descarregar()


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    carregar_env()
    coletor = Coletor()
    if coletor.sal == "troque-este-sal":
        log.warning("AUTHOR_SALT padrao em uso: defina um valor proprio no .env.")
    try:
        asyncio.run(coletor.executar())
    except KeyboardInterrupt:
        pass
    finally:
        coletor.descarregar()
        log.info("Encerrado. Estatisticas finais: %s", dict(coletor.stats))


if __name__ == "__main__":
    main()

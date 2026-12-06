# -*- coding: utf-8 -*-
"""Grava lotes em JSON Lines: sempre em disco local e, se configurado, no HDFS (WebHDFS)."""
import json
import logging
import time
import uuid
from collections import defaultdict
from pathlib import Path

log = logging.getLogger("hdfs_writer")


class Escritor:
    def __init__(self, pasta_saida, webhdfs_url="", hdfs_base="/data/bronze/bluesky/posts", usuario="root"):
        self.pasta_saida = Path(pasta_saida)
        self.pasta_local = self.pasta_saida / "bronze" / "bluesky" / "posts"
        self.webhdfs_url = webhdfs_url.rstrip("/")
        self.hdfs_base = hdfs_base.rstrip("/")
        self.usuario = usuario
        self._n = 0

    def gravar_lote(self, registros):
        por_dia = defaultdict(list)
        for r in registros:
            por_dia[r["dt"]].append(r)
        total = 0
        for dt, itens in por_dia.items():
            conteudo = ("\n".join(json.dumps(i, ensure_ascii=False) for i in itens) + "\n").encode("utf-8")
            nome = f"part-{time.strftime('%Y%m%dT%H%M%S', time.gmtime())}-{self._n:04d}-{uuid.uuid4().hex[:6]}.jsonl"
            self._n += 1
            pasta = self.pasta_local / f"dt={dt}"
            pasta.mkdir(parents=True, exist_ok=True)
            caminho = pasta / nome
            caminho.write_bytes(conteudo)
            total += len(itens)
            if self.webhdfs_url:
                self._enviar(f"{self.hdfs_base}/dt={dt}/{nome}", conteudo, caminho)
        return total

    def _enviar(self, caminho_hdfs, conteudo, caminho_local):
        import requests  # so e necessario quando o HDFS esta configurado
        try:
            url = f"{self.webhdfs_url}/webhdfs/v1{caminho_hdfs}"
            params = {"op": "CREATE", "overwrite": "false", "user.name": self.usuario}
            r = requests.put(url, params=params, allow_redirects=False, timeout=30)
            if r.status_code == 307:
                r = requests.put(r.headers["Location"], data=conteudo, timeout=60,
                                 headers={"Content-Type": "application/octet-stream"})
            r.raise_for_status()
            log.info("HDFS ok: %s", caminho_hdfs)
        except Exception as erro:  # o arquivo local continua guardado
            log.warning("Falha ao enviar ao HDFS (%s). Fica em %s para reenvio.", erro, caminho_local)
            with open(self.pasta_saida / "pendentes_hdfs.txt", "a", encoding="utf-8") as f:
                f.write(f"{caminho_local}\t{caminho_hdfs}\n")

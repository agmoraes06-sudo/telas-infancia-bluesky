# -*- coding: utf-8 -*-
"""Leitura, filtro e minimizacao de eventos do Jetstream (sem dependencias externas)."""
import hashlib
import re
import unicodedata
from datetime import datetime, timezone

COLECAO_POSTS = "app.bsky.feed.post"
TIPO_TAG = "app.bsky.richtext.facet#tag"

RE_URL = re.compile(r"https?://\S+")
RE_MENCAO = re.compile(r"@[\w.\-]+")
RE_HASHTAG = re.compile(r"(?<!\w)#(\w+)")


def normalizar(texto):
    """Minusculas e sem acento."""
    decomposto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in decomposto if not unicodedata.combining(c)).lower()


def _compilar(termos):
    ordenados = sorted({normalizar(t) for t in termos}, key=len, reverse=True)
    if not ordenados:
        return None
    alternativas = "|".join(re.escape(t) for t in ordenados)
    return re.compile(r"(?<!\w)(?:" + alternativas + r")(?!\w)")


class Filtro:
    """Tela E crianca/escola, e nenhum termo de exclusao."""

    def __init__(self, tela, crianca, exclusao):
        self._tela = _compilar(tela)
        self._crianca = _compilar(crianca)
        self._exclusao = _compilar(exclusao)

    def avaliar(self, texto):
        norm = normalizar(texto)
        if self._exclusao and self._exclusao.search(norm):
            return None
        tela = sorted(set(self._tela.findall(norm)))
        if not tela:
            return None
        crianca = sorted(set(self._crianca.findall(norm)))
        if not crianca:
            return None
        return tela, crianca


def limpar_texto(texto):
    """Minimizacao: remove links e @menções (podem identificar pessoas)."""
    texto = RE_URL.sub("[link]", texto)
    texto = RE_MENCAO.sub("@usuario", texto)
    return re.sub(r"\s+", " ", texto).strip()


def _data_iso(valor):
    try:
        dt = datetime.fromisoformat(valor.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds")


def _hashtags(registro, texto_bruto):
    tags = set()
    for faceta in registro.get("facets") or []:
        for item in (faceta or {}).get("features") or []:
            if isinstance(item, dict) and item.get("$type") == TIPO_TAG and item.get("tag"):
                tags.add(normalizar(str(item["tag"])))
    for tag in RE_HASHTAG.findall(texto_bruto):
        tags.add(normalizar(tag))
    return sorted(tags)[:20]


def _hash(sal, valor, tamanho):
    return hashlib.sha256((sal + valor).encode("utf-8")).hexdigest()[:tamanho]


def processar_evento(evento, filtro, sal, aceitar_sem_idioma=False):
    """Devolve o registro (dict) da camada Bronze ou None se o evento nao serve.

    O DID do autor e a URI nunca sao guardados: so hashes com sal.
    """
    if not isinstance(evento, dict) or evento.get("kind") != "commit":
        return None
    commit = evento.get("commit") or {}
    if commit.get("operation") != "create" or commit.get("collection") != COLECAO_POSTS:
        return None
    did, rkey, time_us = evento.get("did"), commit.get("rkey"), evento.get("time_us")
    if not did or not rkey or not isinstance(time_us, int):
        return None

    registro = commit.get("record") or {}
    texto_bruto = registro.get("text")
    if not isinstance(texto_bruto, str):
        return None

    idiomas = [str(i).lower() for i in (registro.get("langs") or [])]
    if idiomas:
        if not any(i == "pt" or i.startswith("pt-") for i in idiomas):
            return None
        idioma = "pt"
    elif aceitar_sem_idioma:
        idioma = "indefinido"
    else:
        return None

    texto = limpar_texto(texto_bruto)
    if not texto:
        return None
    resultado = filtro.avaliar(texto)
    if resultado is None:
        return None
    tela, crianca = resultado

    evento_em = datetime.fromtimestamp(time_us / 1_000_000, tz=timezone.utc)
    uri = f"at://{did}/{COLECAO_POSTS}/{rkey}"
    return {
        "post_id": _hash(sal, uri, 24),
        "autor_hash": _hash(sal, did, 16),
        "texto": texto,
        "idioma": idioma,
        "hashtags": _hashtags(registro, texto_bruto),
        "termos_tela": tela,
        "termos_crianca": crianca,
        "criado_em": _data_iso(registro.get("createdAt")),
        "evento_em": evento_em.isoformat(timespec="seconds"),
        "dt": evento_em.strftime("%Y-%m-%d"),
        "origem": "real",
    }

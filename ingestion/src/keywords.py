# -*- coding: utf-8 -*-
"""
LISTA DE PALAVRAS-CHAVE DO FILTRO  (revisada)

Regra: uma publicacao so e guardada se tiver
  (1) pelo menos um termo de TERMOS_TELA            E
  (2) pelo menos um termo de TERMOS_CRIANCA_ESCOLA  E
  (3) nenhum termo de TERMOS_EXCLUSAO.

Escreva os termos em minusculas e SEM acento: o filtro ignora acentos e
maiusculas no texto. Cada termo so casa como palavra inteira.

Mudancas da revisao:
  - "abuso" saiu da exclusao (casava com "abuso de telas", que e o tema);
    entraram "abuso sexual", "abuso infantil", "abusador", "abusadores".
  - Entraram termos de familia (neto, sobrinho), faixa etaria (pequenos,
    menino, menina) e saude/escola (pediatra, pre-escola, alfabetizacao).
  - Entraram "ecra" (portugues de Portugal), netflix, reels, shorts e desenho.
"""

TERMOS_TELA = [
    "tela", "telas", "telinha", "telinhas", "tempo de tela",
    "ecra", "ecras", "tempo de ecra",
    "celular", "celulares", "smartphone", "smartphones",
    "tablet", "tablets", "ipad",
    "videogame", "videogames", "video game", "games",
    "jogo online", "jogos online",
    "youtube", "youtube kids", "tiktok", "roblox", "minecraft",
    "fortnite", "free fire", "netflix", "reels", "shorts",
    "desenho animado", "desenhos animados",
    "internet", "redes sociais", "eletronicos", "dispositivos",
    "tv", "televisao",
]

TERMOS_CRIANCA_ESCOLA = [
    "crianca", "criancas", "criancada", "filho", "filha", "filhos", "filhas",
    "neto", "neta", "netos", "netas",
    "sobrinho", "sobrinha", "sobrinhos", "sobrinhas",
    "bebe", "bebes", "infantil", "infantis", "infancia",
    "menino", "menina", "meninos", "meninas",
    "pequeno", "pequena", "pequenos", "pequenas",
    "pediatra", "pre-escola", "pre escola", "alfabetizacao",
    "creche", "maternal", "escola", "escolas", "sala de aula",
    "educacao infantil", "ensino fundamental",
]

TERMOS_EXCLUSAO = [
    # "tela" com outro sentido (informatica)
    "tela azul", "tela cheia", "tela de login", "tela de bloqueio",
    "tela inicial", "tela dividida", "tela quebrada", "troca de tela",
    "pelicula de vidro",
    # conteudo adulto
    "porn", "porno", "pornografia", "nsfw", "onlyfans", "xvideos",
    "nude", "nudes", "sexo", "putaria",
    # assuntos criminais sensiveis envolvendo menores (fora do escopo)
    "abuso sexual", "abuso infantil", "abusador", "abusadores",
    "estupro", "pedofilia", "pedofilo",
    # propaganda / spam
    "cupom", "promocao", "oferta", "compre", "link na bio", "sorteio",
]

import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import keywords
from parser_posts import Filtro, processar_evento

F = Filtro(keywords.TERMOS_TELA, keywords.TERMOS_CRIANCA_ESCOLA, keywords.TERMOS_EXCLUSAO)
SAL = "teste"


def ev(texto, langs=("pt",), op="create", colecao="app.bsky.feed.post", facets=None):
    rec = {"text": texto, "createdAt": "2026-12-05T18:40:00.123Z"}
    if langs is not None:
        rec["langs"] = list(langs)
    if facets:
        rec["facets"] = facets
    return {"did": "did:plc:abc123", "time_us": 1780000000000000, "kind": "commit",
            "commit": {"operation": op, "collection": colecao, "rkey": "3kxyz", "record": rec}}


class TesteFiltro(unittest.TestCase):
    def test_aceita_e_minimiza(self):
        r = processar_evento(ev("Meu filho passa o dia no celular! #Telas https://x.com/a @maria.bsky.social"), F, SAL)
        self.assertIsNotNone(r)
        self.assertEqual(r["origem"], "real")
        self.assertIn("celular", r["termos_tela"])
        self.assertIn("filho", r["termos_crianca"])
        self.assertIn("telas", r["hashtags"])
        self.assertNotIn("did:plc", str(r))
        self.assertNotIn("x.com", r["texto"])
        self.assertNotIn("maria", r["texto"])

    def test_acentos_e_maiusculas(self):
        self.assertIsNotNone(processar_evento(ev("CRIANÇAS e TELAS: um desafio"), F, SAL))

    def test_sem_crianca(self):
        self.assertIsNone(processar_evento(ev("Meu celular quebrou hoje"), F, SAL))

    def test_exclusao(self):
        self.assertIsNone(processar_evento(ev("Meu filho viu a tela azul no computador"), F, SAL))

    def test_idioma(self):
        self.assertIsNone(processar_evento(ev("My kid uses the tablet", langs=("en",)), F, SAL))
        self.assertIsNone(processar_evento(ev("Meu filho usa o tablet", langs=None), F, SAL))
        self.assertIsNotNone(processar_evento(ev("Meu filho usa o tablet", langs=None), F, SAL, aceitar_sem_idioma=True))

    def test_operacao_e_colecao(self):
        self.assertIsNone(processar_evento(ev("Meu filho no celular", op="delete"), F, SAL))
        self.assertIsNone(processar_evento(ev("Meu filho no celular", colecao="app.bsky.feed.like"), F, SAL))

    def test_palavra_inteira(self):
        self.assertIsNone(processar_evento(ev("Minha filha adora novela"), F, SAL))

    def test_hashtag_por_faceta(self):
        fac = [{"features": [{"$type": "app.bsky.richtext.facet#tag", "tag": "Educação"}]}]
        r = processar_evento(ev("Crianças e tablets", facets=fac), F, SAL)
        self.assertIn("educacao", r["hashtags"])


if __name__ == "__main__":
    unittest.main()

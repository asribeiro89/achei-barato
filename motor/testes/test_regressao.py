#!/usr/bin/env python3
"""Testes de regressão das correções da revisão GPT 6.3 (27/12/2026).

Uso: python3 motor/testes/test_regressao.py
Cada teste reproduz uma contraprova do revisor e exige que a trava
barre. Sem dependências além da biblioteca padrão.
"""
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

MOTOR = pathlib.Path(__file__).resolve().parent.parent
RAIZ = MOTOR.parent
sys.path.insert(0, str(MOTOR))
import validar_ofertas
import validar_tamandua

DADOS = json.loads((MOTOR / "ofertas.json").read_text(encoding="utf-8"))
REGISTRO = json.loads((MOTOR / "verificacoes.json").read_text(encoding="utf-8"))
CSS = (RAIZ / "estilo.css").read_text(encoding="utf-8")


def dados_e_registro():
    return copy.deepcopy(DADOS), copy.deepcopy(REGISTRO)


class TestAB01PrecoVerificado(unittest.TestCase):
    def test_vitrine_atual_passa(self):
        dados, registro = dados_e_registro()
        self.assertEqual(validar_ofertas.problemas(dados, registro), [])

    def test_preco_sem_fonte_barra(self):
        dados, registro = dados_e_registro()
        dados["ofertas"][0]["fonte"] = ""
        probs = validar_ofertas.problemas(dados, registro)
        self.assertTrue(any("sem fonte" in p for p in probs), probs)

    def test_preco_sem_data_barra(self):
        dados, registro = dados_e_registro()
        dados["ofertas"][0]["verificado_em"] = ""
        probs = validar_ofertas.problemas(dados, registro)
        self.assertTrue(any("verificado_em" in p for p in probs), probs)

    def test_verificacao_de_2001_barra(self):
        dados, registro = dados_e_registro()
        dados["ofertas"][0]["verificado_em"] = "2001-01-01"
        registro[dados["ofertas"][0]["id"]]["verificado_em"] = "2001-01-01"
        probs = validar_ofertas.problemas(dados, registro)
        self.assertTrue(any("verificação vencida" in p for p in probs), probs)

    def test_queda_falsa_barra(self):
        # Contraprova do GPT: anunciar R$ 179,92 como queda sobre R$ 112,90.
        dados, registro = dados_e_registro()
        oferta = dados["ofertas"][0]
        oferta["preco"] = "179,92"
        oferta["preco_anterior"] = "112,90"
        reg = registro[oferta["id"]]
        reg["preco_centavos"] = 17992
        reg["preco_anterior_centavos"] = 11290
        probs = validar_ofertas.problemas(dados, registro)
        self.assertTrue(any("sem queda real" in p for p in probs), probs)

    def test_preco_alterado_sem_registro_barra(self):
        dados, registro = dados_e_registro()
        dados["ofertas"][0]["preco"] = "59,90"  # registro continua 79,90
        probs = validar_ofertas.problemas(dados, registro)
        self.assertTrue(any("diverge" in p for p in probs), probs)

    def test_sem_registro_barra(self):
        dados, registro = dados_e_registro()
        del registro[dados["ofertas"][0]["id"]]
        probs = validar_ofertas.problemas(dados, registro)
        self.assertTrue(any("sem registro" in p for p in probs), probs)


class TestAB03ContratoMascote(unittest.TestCase):
    def test_paginas_atuais_passam(self):
        self.assertEqual(validar_tamandua.validar(RAIZ), [])

    def test_segundo_hero_barra(self):
        pagina = (RAIZ / "index.html").read_text(encoding="utf-8")
        adulterada = pagina.replace(
            "</main>", '<section class="hero"><div class="hero-box"></div></section></main>'
        )
        probs = validar_tamandua.problemas_pagina(adulterada, "index.html")
        self.assertTrue(any("hero" in p for p in probs), probs)

    def test_mascote_escondido_por_css_barra(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = pathlib.Path(tmp)
            (raiz / "estilo.css").write_text(
                CSS + '\n.hero:not(.hero-compact) .hero-box::after{display:none}\n',
                encoding="utf-8",
            )
            probs = validar_tamandua.problemas_visibilidade_css(raiz)
        self.assertTrue(any("esconde o mascote do hero" in p for p in probs), probs)

    def test_marca_escondida_fora_da_excecao_barra(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = pathlib.Path(tmp)
            (raiz / "estilo.css").write_text(
                CSS + "\n.top .brand::before{visibility:hidden}\n", encoding="utf-8"
            )
            probs = validar_tamandua.problemas_visibilidade_css(raiz)
        self.assertTrue(any("esconde o mascote da marca" in p for p in probs), probs)

    def test_asset_do_mascote_em_js_barra(self):
        pagina = (RAIZ / "buscar" / "index.html").read_text(encoding="utf-8")
        # Recria a brecha antiga: JS da busca volta a aceitar o asset
        # do mascote como imagem de produto.
        adulterada = pagina + "<script>const x='/tamandua-busca.webp';</script>"
        probs = validar_tamandua.problemas_pagina(adulterada, "buscar/index.html")
        self.assertTrue(any("fora do estilo.css" in p for p in probs), probs)

    def test_busca_json_sem_mascote_como_imagem(self):
        self.assertEqual(validar_tamandua.problemas_busca_json(RAIZ), [])


class TestAB04HtmlDeterministico(unittest.TestCase):
    def _gerar(self, destino):
        resultado = subprocess.run(
            [sys.executable, str(MOTOR / "gerar.py"), "--out", str(destino)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        return (pathlib.Path(destino) / "baixou-hoje.html").read_bytes()

    def test_duas_geracoes_identicas(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            self.assertEqual(self._gerar(a), self._gerar(b))

    def test_gerado_igual_ao_versionado(self):
        with tempfile.TemporaryDirectory() as tmp:
            gerado = self._gerar(tmp)
        versionado = (RAIZ / "baixou-hoje.html").read_bytes()
        self.assertEqual(
            gerado,
            versionado,
            "baixou-hoje.html versionado diverge do gerado a partir de "
            "motor/ofertas.json: regenere com motor/gerar.py e versione os dois",
        )


class TestAB02WorkflowBloqueante(unittest.TestCase):
    def test_workflow_publica_somente_o_artefato_validado(self):
        workflow = (RAIZ / ".github" / "workflows" / "publicar.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("needs: validar", workflow)
        self.assertIn("actions/deploy-pages", workflow)
        self.assertIn("sha256", workflow)
        antigo = RAIZ / ".github" / "workflows" / "tamandua.yml"
        self.assertFalse(
            antigo.exists(), "workflow antigo e independente precisa sair"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

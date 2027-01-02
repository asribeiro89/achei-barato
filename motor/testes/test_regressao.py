#!/usr/bin/env python3
"""Testes de regressão das correções da revisão GPT 6.3 (27/12/2026).

Uso: python3 motor/testes/test_regressao.py
Cada teste reproduz uma contraprova do revisor e exige que a trava
barre. Sem dependências além da biblioteca padrão.
"""
import datetime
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
import gerar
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


    def test_janela_local_da_edicao(self):
        dados, registro = dados_e_registro()
        oferta = dados["ofertas"][0]
        dados["ofertas"] = [oferta]
        dados["atualizado_em"] = "2026-12-27"
        agora = datetime.datetime(2026, 12, 27, 14, tzinfo=validar_ofertas.FUSO)
        for data, aceita in [
            ("2026-12-27", True),
            ("2026-12-27T03:00:00Z", True),
            ("2026-12-27T02:59:59Z", False),
            ("2026-12-26", False),
            ("2026-11-26", False),
            ("2026-12-27T14:01:00-03:00", False),
            ("2026-12-28", False),
        ]:
            with self.subTest(data=data):
                registro[oferta["id"]]["verificado_em"] = oferta["verificado_em"] = data
                self.assertEqual(not validar_ofertas.problemas(
                    dados, registro, agora=agora), aceita)
        dados["atualizado_em"] = "2026-12-28"
        self.assertTrue(validar_ofertas.problemas(dados, registro, agora=agora))

    def test_id_unico(self):
        dados, registro = dados_e_registro()
        dados["ofertas"].append(copy.deepcopy(dados["ofertas"][0]))
        erros = validar_ofertas.problemas(dados, registro)
        self.assertTrue(any("duplicado" in p for p in erros))

    def test_registro_invalido_preserva_anterior(self):
        import shutil
        with tempfile.TemporaryDirectory() as pasta:
            motor = pathlib.Path(pasta) / "motor"
            shutil.copytree(MOTOR, motor)
            destino = motor / "verificacoes.json"
            anterior = destino.read_bytes()
            dados, _ = dados_e_registro()
            removida = dados["ofertas"].pop()
            ativa = dados["ofertas"][0]
            ativa["verificado_em"] = "2001-01-01"
            def registrar():
                (motor / "ofertas.json").write_text(json.dumps(dados), encoding="utf-8")
                return subprocess.run([sys.executable, str(motor / "registrar_verificacoes.py")],
                                      capture_output=True).returncode
            self.assertNotEqual(registrar(), 0)
            self.assertEqual(destino.read_bytes(), anterior)
            ativa["verificado_em"] = dados["atualizado_em"]
            self.assertEqual(registrar(), 0)
            self.assertEqual(json.loads(destino.read_bytes())[removida["id"]],
                             REGISTRO[removida["id"]])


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


class TestPaginaDoProduto(unittest.TestCase):
    def test_preco_da_pagina_igual_ao_da_vitrine(self):
        for o in DADOS["ofertas"]:
            with self.subTest(id=o["id"]):
                pagina = (RAIZ / "p" / f"{o['id']}.html").read_text(encoding="utf-8")
                self.assertTrue(
                    gerar.pagina_produto(pagina, o) == pagina,
                    f"p/{o['id']}.html com preço diferente da vitrine: "
                    "rode motor/gerar.py e versione a página junto",
                )

    def test_preco_novo_troca_so_o_produto(self):
        o = {**DADOS["ofertas"][0], "preco": "1.234,56", "preco_anterior": "2.000,00",
             "verificado_em": "2027-02-03"}
        antes = (RAIZ / "p" / f"{o['id']}.html").read_text(encoding="utf-8")
        depois = gerar.pagina_produto(antes, o)
        self.assertEqual(depois.count("1.234,56"), 4)
        self.assertEqual(depois.count("03/02/2027"), 3)
        self.assertEqual(antes.split("Veja também")[1], depois.split("Veja também")[1])
        self.assertEqual(gerar.pagina_produto(depois, o), depois)

    def test_titulo_sem_escape_duplo(self):
        o = {**DADOS["ofertas"][0], "titulo": "TV 75&quot; Lava &amp; Seca <b>"}
        self.assertIn("TV 75&quot; Lava &amp; Seca &lt;b&gt;", gerar.card(o))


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

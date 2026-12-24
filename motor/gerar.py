#!/usr/bin/env python3
"""Achei motor reconstruído: gera baixou-hoje.html a partir de motor/ofertas.json.

Uso: python3 motor/gerar.py
Alimentação: editar motor/ofertas.json com ofertas verificadas no dia
(preço, preço anterior, imagem, categoria, título, id da página p/<id>.html
e verificado_em). Nunca inventar preço: sem verificação, manter a data antiga.
O mascote Tamanduá vem do estilo.css (hero e marca); nunca remover esse bloco ao regenerar.
Trava: antes de escrever qualquer arquivo, motor/validar_tamandua.py confere o
bloco no estilo.css, os assets e a referência na página gerada. Se algo sumiu,
o motor falha alto e não publica nada.
"""
import html
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validar_tamandua

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DADOS = json.loads((RAIZ / "motor" / "ofertas.json").read_text(encoding="utf-8"))
OFERTAS = DADOS["ofertas"]
ATUALIZADO = DADOS["atualizado_em"]
SITE = "https://acheibaratohoje.com.br"

NAV = [
    ("baixou-hoje.html", "Baixou hoje"),
    ("c/eletrodomesticos.html", "Eletrodomésticos"),
    ("c/calcados-femininos.html", "Calçados femininos"),
    ("c/casa-e-decoracao.html", "Casa e decoração"),
    ("c/informatica.html", "Informática e acessórios"),
    ("c/audio.html", "Áudio"),
    ("c/esporte-e-lazer.html", "Esporte e lazer"),
    ("c/beleza.html", "Beleza"),
    ("c/mamae-e-bebe.html", "Mamãe e bebê"),
    ("c/hobbies.html", "Hobbies e coleções"),
    ("c/relogios.html", "Relógios"),
    ("c/bolsas.html", "Bolsas femininas"),
    ("c/calcados-masculinos.html", "Calçados masculinos"),
    ("c/moda-feminina.html", "Moda feminina"),
    ("c/moda-masculina.html", "Moda masculina"),
    ("c/moda-infantil.html", "Moda infantil"),
]


def preco_tag(preco: str) -> str:
    inteiro, _, centavos = preco.partition(",")
    return (
        f'<span class="tag" role="img" aria-label="R$ {preco}">'
        f'<span aria-hidden="true"><small>R$</small>{inteiro}'
        f"<sup>,{centavos}</sup></span></span>"
    )


def card(o: dict) -> str:
    return (
        f'<li class="tile"><a href="{SITE}/p/{o["id"]}.html">'
        f'<span class="ph"><img src="{html.escape(o["imagem"])}" alt="" '
        f'loading="lazy" decoding="async" onerror="this.dataset.err=1">'
        f'{preco_tag(o["preco"])}</span>'
        f'<span class="card-body"><span class="cat">{html.escape(o["categoria"])}</span>'
        f'<span class="t">{html.escape(o["titulo"])}</span>'
        f'<span class="drop">Baixou de R$ {o["preco_anterior"]}</span>'
        f'<span class="card-cta">Ver preço conferido</span></span></a></li>'
    )


def main() -> None:
    # Trava do mascote, parte 1: CSS e assets íntegros antes de gerar.
    validar_tamandua.exigir(RAIZ)
    nav = "".join(
        f'<a href="{SITE}/{href}"{" aria-current=page" if href == "baixou-hoje.html" else ""}>{nome}</a>'
        for href, nome in NAV
    )
    cards = "".join(card(o) for o in OFERTAS)
    pagina = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Baixou hoje | Achei Barato</title><meta name="description" content="Baixou hoje: {len(OFERTAS)} achados da Shopee com preço anotado todo dia no Achei Barato."><meta property="og:site_name" content="Achei Barato"><meta property="og:type" content="website"><meta property="og:title" content="Baixou hoje | Achei Barato"><meta property="og:description" content="Baixou hoje: {len(OFERTAS)} achados da Shopee com preço anotado todo dia no Achei Barato."><meta property="og:url" content="{SITE}/baixou-hoje.html"><link rel="canonical" href="{SITE}/baixou-hoje.html"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800&display=swap"><link rel="stylesheet" href="{SITE}/estilo.css?v=20261224-tamandua"></head><body><header class="top"><div class="wrap"><a class="brand" href="{SITE}/">Achei <span>Barato</span></a><nav class="nav" aria-label="Seções">{nav}</nav></div></header><main class="wrap"><section class="hero hero-compact"><div class="hero-box"><h1>Baixou hoje</h1><p>{len(OFERTAS)} achados, com preço anotado todo dia. Atualizado em {ATUALIZADO}.</p></div></section><ul class="grid">{cards}</ul></main></body></html>
"""
    # Trava do mascote, parte 2: a página gerada precisa referenciar o
    # estilo.css com marca/hero. Só escreve depois de validar.
    validar_tamandua.exigir(RAIZ, pagina_gerada=pagina)
    (RAIZ / "baixou-hoje.html").write_text(pagina, encoding="utf-8")
    print(f"baixou-hoje.html gerado com {len(OFERTAS)} ofertas, atualizado_em={ATUALIZADO}")


if __name__ == "__main__":
    main()

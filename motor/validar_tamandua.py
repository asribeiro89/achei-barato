#!/usr/bin/env python3
"""Trava do mascote: falha alto se o Tamanduá sumir do site.

Uso: python3 motor/validar_tamandua.py
Roda na regeneração (motor/gerar.py importa daqui) e no CI
(.github/workflows/tamandua.yml). Sem o mascote, nada é publicado:
o processo sai com código 1 e mensagem clara.

Histórico: em 19 e 20/12/2026 as regenerações sobrescreveram o
estilo.css e apagaram o bloco do Tamanduá. Esta trava impede repetir.
Em 26/12/2026 a página de busca exibia o mascote DUPLICADO: além do
::after do estilo.css, ela embutia um <img> do mesmo asset no hero.
Por isso a trava também fixa o hash dos assets aprovados (arte com
um único Tamanduá) e proíbe <img> do mascote nas páginas: o hero
mostra o Tamanduá uma única vez, só pelo estilo.css.
"""
import hashlib
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent

# Trechos que precisam existir no estilo.css para o mascote aparecer:
# o bloco nomeado, o Tamanduá junto da marca e o do hero da home.
OBRIGATORIOS_CSS = [
    "Tamanduá da vitrine",
    ".top .brand::before",
    'url("tamandua.webp")',
    ".hero:not(.hero-compact) .hero-box::after",
    'url("tamandua-busca.webp")',
]
ASSETS = ["tamandua.webp", "tamandua-busca.webp"]
# Hash SHA-256 dos assets aprovados, conferidos visualmente com um
# único Tamanduá no padrão oficial. Trocar a arte exige conferir a
# nova e atualizar o hash aqui no mesmo commit.
HASHES_ESPERADOS = {
    "tamandua.webp": "add0e37701b70721ee59d38c110b687d04853ee31f8a344d54b8ed1ff4155a5f",
    "tamandua-busca.webp": "4fcdd470b0459f98025120ab92fedfd18df16749a249641223eafa8ea70eb4e4",
}
# Páginas que exibem o mascote via estilo.css (marca e/ou hero).
PAGINAS = ["index.html", "baixou-hoje.html", "buscar/index.html"]


def problemas_css_e_assets(raiz: pathlib.Path = RAIZ) -> list:
    problemas = []
    css = raiz / "estilo.css"
    if not css.is_file():
        return ["estilo.css não existe"]
    texto = css.read_text(encoding="utf-8", errors="replace")
    for trecho in OBRIGATORIOS_CSS:
        if trecho not in texto:
            problemas.append(f"estilo.css perdeu o bloco do Tamanduá: falta {trecho!r}")
    for asset in ASSETS:
        ocorrencias = texto.count(f'url("{asset}")')
        if ocorrencias != 1:
            problemas.append(
                f"estilo.css deve referenciar {asset} exatamente 1 vez "
                f"(hero/marca), achou {ocorrencias}: risco de mascote duplicado ou ausente"
            )
    for asset in ASSETS:
        caminho = raiz / asset
        if not caminho.is_file() or caminho.stat().st_size == 0:
            problemas.append(f"asset do mascote sumiu ou está vazio: {asset}")
            continue
        cabecalho = caminho.read_bytes()[:12]
        if cabecalho[:4] != b"RIFF" or cabecalho[8:12] != b"WEBP":
            problemas.append(f"asset do mascote não é um WebP válido: {asset}")
            continue
        esperado = HASHES_ESPERADOS[asset]
        atual = hashlib.sha256(caminho.read_bytes()).hexdigest()
        if atual != esperado:
            problemas.append(
                f"asset do mascote foi trocado: {asset} (sha256 {atual[:12]}... "
                f"!= aprovado {esperado[:12]}...). Confira se a arte nova tem um "
                "único Tamanduá no padrão e atualize HASHES_ESPERADOS no mesmo commit."
            )
    return problemas


def problemas_pagina(html_texto: str, nome: str) -> list:
    """A página só mostra o mascote se carregar o estilo.css e tiver
    a marca ou o hero onde o bloco do Tamanduá se pendura."""
    problemas = []
    if "estilo.css" not in html_texto:
        problemas.append(f"{nome} não referencia estilo.css, o Tamanduá não aparece")
    if 'class="brand"' not in html_texto and 'class="hero' not in html_texto:
        problemas.append(f"{nome} perdeu a marca e o hero onde o Tamanduá aparece")
    if re.search(r"<img[^>]*tamandua", html_texto, re.IGNORECASE):
        problemas.append(
            f"{nome} embute o mascote num <img> além do bloco do estilo.css: "
            "Tamanduá duplicado. O hero mostra o mascote uma única vez, só pelo CSS."
        )
    return problemas


def validar(raiz: pathlib.Path = RAIZ, pagina_gerada: str = None) -> list:
    problemas = problemas_css_e_assets(raiz)
    for nome in PAGINAS:
        caminho = raiz / nome
        if nome == "baixou-hoje.html" and pagina_gerada is not None:
            problemas += problemas_pagina(pagina_gerada, nome + " (gerado)")
        elif caminho.is_file():
            problemas += problemas_pagina(
                caminho.read_text(encoding="utf-8", errors="replace"), nome
            )
        else:
            problemas.append(f"página sumiu: {nome}")
    return problemas


def exigir(raiz: pathlib.Path = RAIZ, pagina_gerada: str = None) -> None:
    problemas = validar(raiz, pagina_gerada)
    if problemas:
        print("ERRO: trava do Tamanduá barrou a publicação.", file=sys.stderr)
        for p in problemas:
            print(f"  - {p}", file=sys.stderr)
        print(
            "Restaure o bloco Tamanduá da vitrine no estilo.css e os assets "
            "tamandua.webp e tamandua-busca.webp aprovados antes de regenerar, "
            "sem <img> do mascote nas páginas (duplica o hero). "
            "Nada foi escrito nem publicado.",
            file=sys.stderr,
        )
        raise SystemExit(1)


if __name__ == "__main__":
    exigir()
    print("Tamanduá presente: bloco no estilo.css, assets válidos e páginas referenciando.")

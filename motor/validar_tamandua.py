#!/usr/bin/env python3
"""Trava do mascote: falha alto se o Tamanduá sumir do site.

Uso: python3 motor/validar_tamandua.py
Roda na regeneração (motor/gerar.py importa daqui) e no CI
(.github/workflows/publicar.yml). Sem o mascote, nada é publicado:
o processo sai com código 1 e mensagem clara.

Histórico: em 19 e 20/12/2026 as regenerações sobrescreveram o
estilo.css e apagaram o bloco do Tamanduá. Esta trava impede repetir.
Em 26/12/2026 a página de busca exibia o mascote DUPLICADO: além do
::after do estilo.css, ela embutia um <img> do mesmo asset no hero.
Por isso a trava também fixa o hash dos assets aprovados (arte com
um único Tamanduá) e proíbe <img> do mascote nas páginas: o hero
mostra o Tamanduá uma única vez, só pelo estilo.css.

Contrato do mascote (AB-03 da revisão GPT 6.3, 27/12/2026) — UMA
representação visível do Tamanduá por página, nunca cortado:
  - cada página coberta tem exatamente 1 hero (e 1 hero-box);
  - os arquivos dos assets (tamandua.webp, tamandua-busca.webp) só
    podem ser referenciados pelo estilo.css — nunca em HTML nem em
    JavaScript das páginas, nem como "imagem de produto" em
    busca.json (a busca criava <img> do mascote via JS para o item
    55568492536; cartão de resultado não é exceção);
  - nenhuma regra do estilo.css pode esconder o mascote do hero
    (.hero-box::after) nem trocar seu fundo; a marca (.brand::before)
    só pode ser ocultada pela regra intencional
    body:has(.hero .search) — quando o hero com busca está presente,
    quem aparece é o mascote do hero, mantendo 1 por página.
"""
import hashlib
from collections import Counter
from html.parser import HTMLParser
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


class _Classes(HTMLParser):
    """Conte elementos pelas classes reais, sem supor ordem ou aspas."""
    def __init__(self):
        super().__init__()
        self.total = Counter()

    def handle_starttag(self, tag, attrs):
        self.total.update(set((dict(attrs).get("class") or "").split()))


def problemas_pagina(html_texto: str, nome: str) -> list:
    """A página só mostra o mascote se carregar o estilo.css e tiver
    a marca ou o hero onde o bloco do Tamanduá se pendura."""
    problemas = []
    if "estilo.css" not in html_texto:
        problemas.append(f"{nome} não referencia estilo.css, o Tamanduá não aparece")
    classes = _Classes()
    classes.feed(html_texto)
    classes.close()
    if classes.total["brand"] != 1:
        problemas.append(f"{nome} precisa de exatamente uma marca")
    if re.search(r"<img[^>]*tamandua", html_texto, re.IGNORECASE):
        problemas.append(
            f"{nome} embute o mascote num <img> além do bloco do estilo.css: "
            "Tamanduá duplicado. O hero mostra o mascote uma única vez, só pelo CSS."
        )
    # Contrato AB-03: exatamente 1 hero por página coberta.
    for classe in ("hero", "hero-box"):
        if classes.total[classe] != 1:
            problemas.append(f"{nome} tem {classes.total[classe]} {classe}, esperado 1")
    # Contrato AB-03: os assets do mascote só vivem no estilo.css.
    # Referência em HTML ou em JavaScript da página (inclusive a que
    # vira <img> depois do carregamento) duplica o mascote.
    for asset in ASSETS:
        if asset in html_texto:
            problemas.append(
                f"{nome} referencia {asset} fora do estilo.css (HTML ou JS): "
                "o mascote é uma representação por página, só pelo CSS"
            )
    return problemas


def problemas_visibilidade_css(raiz: pathlib.Path = RAIZ) -> list:
    """Nenhuma regra pode esconder o mascote nem trocar o fundo dele.

    Exceção intencional e única: `body:has(.hero .search)` oculta a
    marca quando o hero com busca está na página — nesse caso o
    mascote visível é o do hero, e a contagem continua 1 por página.
    """
    problemas = []
    css = raiz / "estilo.css"
    if not css.is_file():
        return problemas
    texto = css.read_text(encoding="utf-8", errors="replace")
    texto = re.sub(r"/\*.*?\*/", "", texto, flags=re.DOTALL)
    for seletor, declaracoes in re.findall(r"([^{}]+)\{([^{}]*)\}", texto):
        sel = " ".join(seletor.split())
        hero = re.search(r"\.hero-box::?after\b", sel)
        marca = re.search(r"\.brand::?before\b", sel)
        if not (hero or marca):
            continue
        alvo = "do hero" if hero else "da marca"
        excecao = "body:has(.hero .search) .top .brand::before"
        for par in declaracoes.split(";"):
            prop, _, valor = par.partition(":")
            prop = prop.strip().lower()
            valor = re.sub(r"\s*!\s*important\s*$", "", valor.strip().lower())
            if sel == excecao and prop == "display" and valor == "none":
                continue
            if ((prop == "display" and valor == "none")
                    or (prop == "visibility" and valor in ("hidden", "collapse"))
                    or (prop == "content" and valor in ("none", "normal"))
                    or (prop == "opacity" and re.fullmatch(r"0+(?:\.0+)?%?", valor))):
                problemas.append(f"estilo.css esconde o mascote {alvo}: {sel} ({prop})")
            esperado = "tamandua-busca.webp" if hero else "tamandua.webp"
            if prop in ("background", "background-image") and esperado not in valor:
                problemas.append(f"estilo.css troca o fundo do mascote {alvo}: {sel}")
    return problemas


def problemas_busca_json(raiz: pathlib.Path = RAIZ) -> list:
    """Nenhum item de busca.json pode usar o mascote como imagem."""
    problemas = []
    caminho = raiz / "busca.json"
    if not caminho.is_file():
        return ["busca.json sumiu"]
    try:
        import json

        itens = json.loads(caminho.read_text(encoding="utf-8"))
    except Exception as erro:
        return [f"busca.json ilegível: {erro}"]
    for item in itens if isinstance(itens, list) else []:
        imagem = str(item.get("i", ""))
        if any(asset in imagem for asset in ASSETS):
            problemas.append(
                f"busca.json usa o mascote como imagem do item {item.get('id')}: "
                "cartão de resultado não é exceção ao contrato de 1 mascote por página"
            )
    return problemas


def validar(raiz: pathlib.Path = RAIZ, pagina_gerada: str = None) -> list:
    problemas = problemas_css_e_assets(raiz)
    problemas += problemas_visibilidade_css(raiz)
    problemas += problemas_busca_json(raiz)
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

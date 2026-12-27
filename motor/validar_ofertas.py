#!/usr/bin/env python3
"""Trava de preço verificado (AB-01 da revisão GPT 6.3, 27/12/2026).

Uso: python3 motor/validar_ofertas.py
Roda dentro de motor/gerar.py antes de escrever qualquer arquivo e no
CI (.github/workflows/publicar.yml). Sem comprovação, nada é gerado:
o processo sai com código 1 e mensagem clara.

Regra: preço publicado é inseparável da verificação dele. Cada oferta
de motor/ofertas.json precisa trazer, juntos:
  - preco e preco_anterior em reais (formato "1.851,91");
  - fonte não vazia (onde o preço foi conferido);
  - verificado_em: data (ou data/hora ISO) da conferência, em
    America/Sao_Paulo, não futura e no mesmo dia da edição
    indicado em `atualizado_em`;
  - registro idêntico em motor/verificacoes.json (preço em centavos,
    preço anterior em centavos, verificado_em e fonte).

Mudar o preço em ofertas.json sem atualizar o registro invalida a
comprovação e barra a geração: preço novo exige verificação nova,
registrada com `python3 motor/registrar_verificacoes.py` DEPOIS de
conferir o preço na fonte (nunca clicar no próprio link comissionado).

"Baixou" só existe com queda real: preco_anterior precisa ser maior
que o preco, em centavos, na oferta e no registro. Preço anterior
igual ou menor barra a geração (nada de anunciar R$ 179,92 como
queda sobre R$ 112,90).

Contraprovas da revisão que esta trava barra (viraram testes em
motor/testes/test_regressao.py):
  - preço sem fonte ou sem verificado_em;
  - verificado_em em 2001 (fora da janela de frescura);
  - "queda" com preço anterior menor que o preço atual;
  - preço alterado sem registro de verificação correspondente.
"""
import datetime
import json
import pathlib
import re
import sys

try:
    from zoneinfo import ZoneInfo

    FUSO = ZoneInfo("America/Sao_Paulo")
except Exception:  # pragma: no cover - ambientes sem tzdata
    FUSO = datetime.timezone(datetime.timedelta(hours=-3))

RAIZ = pathlib.Path(__file__).resolve().parent.parent

_RE_PRECO = re.compile(r"^\d{1,3}(\.\d{3})*,\d{2}$|^\d+,\d{2}$")


def preco_centavos(texto):
    """'1.851,91' -> 185191. Levanta ValueError se o formato fugir."""
    if not isinstance(texto, str) or not _RE_PRECO.match(texto.strip()):
        raise ValueError(f"preço fora do formato '1.851,91': {texto!r}")
    return int(texto.strip().replace(".", "").replace(",", ""))


def _data_verificacao(valor, agora):
    """Aceita '2026-12-27' ou ISO com hora; devolve date em São Paulo."""
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError("verificado_em vazio")
    texto = valor.strip()
    try:
        return datetime.date.fromisoformat(texto)
    except ValueError:
        pass
    try:
        instante = datetime.datetime.fromisoformat(texto.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError(f"verificado_em não é data ISO válida: {valor!r}")
    if instante.tzinfo is None:
        instante = instante.replace(tzinfo=FUSO)
    if instante > agora:
        raise ValueError("horário de verificação futuro")
    return instante.astimezone(FUSO).date()


def problemas(dados, registro, *, agora=None):
    """dados = conteúdo de ofertas.json; registro = verificacoes.json."""
    problemas = []
    if not isinstance(dados, dict) or not isinstance(dados.get("ofertas"), list):
        return ["ofertas.json sem a lista 'ofertas'"]
    try:
        atualizado = datetime.date.fromisoformat(str(dados.get("atualizado_em")))
    except ValueError:
        return ["ofertas.json sem 'atualizado_em' em data ISO válida"]
    if not isinstance(registro, dict):
        return ["verificacoes.json inválido: esperado objeto id -> registro"]

    agora = (agora or datetime.datetime.now(FUSO)).astimezone(FUSO)
    if atualizado > agora.date():
        problemas.append("data da edição no futuro")
    vistos = set()
    for oferta in dados["ofertas"]:
        if not isinstance(oferta, dict):
            problemas.append("oferta inválida")
            continue
        oid = str(oferta.get("id", ""))
        if not re.fullmatch(r"[1-9][0-9]*", oid) or oid in vistos:
            problemas.append(f"id inválido ou duplicado: {oid!r}")
            continue
        vistos.add(oid)
        rotulo = f"oferta {oid}"
        fonte = oferta.get("fonte")
        if not isinstance(fonte, str) or not fonte.strip():
            problemas.append(f"{rotulo}: preço sem fonte de verificação")
        try:
            verificado = _data_verificacao(oferta.get("verificado_em"), agora)
        except ValueError as erro:
            problemas.append(f"{rotulo}: {erro}")
            verificado = None
        if verificado is not None:
            if verificado > atualizado:
                problemas.append(
                    f"{rotulo}: verificado_em {verificado} está no futuro "
                    f"em relação a atualizado_em {atualizado}"
                )
            elif verificado < atualizado:
                problemas.append(
                    f"{rotulo}: verificação vencida para esta edição "
                    f"({verificado} < {atualizado}). Reconfira ou retire a oferta do dia."
                )
        try:
            preco = preco_centavos(oferta.get("preco"))
            anterior = preco_centavos(oferta.get("preco_anterior"))
        except ValueError as erro:
            problemas.append(f"{rotulo}: {erro}")
            continue
        if anterior <= preco:
            problemas.append(
                f"{rotulo}: anuncia 'Baixou de R$ {oferta.get('preco_anterior')}' "
                f"mas o preço atual é R$ {oferta.get('preco')}: sem queda real, "
                "não há alegação de queda"
            )
        reg = registro.get(str(oid))
        if not isinstance(reg, dict):
            problemas.append(
                f"{rotulo}: sem registro em motor/verificacoes.json; "
                "preço sem comprovação registrada não publica"
            )
            continue
        esperado = {
            "preco_centavos": preco,
            "preco_anterior_centavos": anterior,
            "verificado_em": oferta.get("verificado_em"),
            "fonte": fonte,
        }
        for campo, valor in esperado.items():
            if type(reg.get(campo)) is not type(valor) or reg.get(campo) != valor:
                problemas.append(
                    f"{rotulo}: registro de verificação diverge em {campo} "
                    f"(registro={reg.get(campo)!r}, oferta={valor!r}); "
                    "preço alterado invalida a verificação anterior: "
                    "reconfira na fonte e rode motor/registrar_verificacoes.py"
                )
    return problemas


def carregar(raiz=RAIZ):
    dados = json.loads((raiz / "motor" / "ofertas.json").read_text(encoding="utf-8"))
    caminho_registro = raiz / "motor" / "verificacoes.json"
    if not caminho_registro.is_file():
        return dados, None
    registro = json.loads(caminho_registro.read_text(encoding="utf-8"))
    return dados, registro


def validar(raiz=RAIZ):
    dados, registro = carregar(raiz)
    if registro is None:
        return ["motor/verificacoes.json não existe: nenhuma oferta tem comprovação registrada"]
    return problemas(dados, registro)


def exigir(raiz=RAIZ):
    # Entregar ao chamador a própria entrada validada, sem nova leitura.
    dados, registro = carregar(raiz)
    problemas_encontrados = problemas(dados, registro)
    if problemas_encontrados:
        print("ERRO: trava de preço verificado barrou a publicação.", file=sys.stderr)
        for p in problemas_encontrados:
            print(f"  - {p}", file=sys.stderr)
        print(
            "Preço só publica vinculado a fonte + verificado_em frescos e ao "
            "registro em motor/verificacoes.json. Nada foi escrito nem publicado.",
            file=sys.stderr,
        )
        raise SystemExit(1)
    return dados


if __name__ == "__main__":
    exigir()
    print("Preços verificados: fonte, data fresca, registro e queda real conferidos.")

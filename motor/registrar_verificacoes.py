#!/usr/bin/env python3
"""Regenera motor/verificacoes.json a partir de motor/ofertas.json.

Uso: python3 motor/registrar_verificacoes.py

ATENÇÃO, operador: só rode DEPOIS de conferir cada preço na fonte
(página direta da Shopee, sem clicar no próprio link comissionado) e
de atualizar `preco`, `preco_anterior`, `fonte` e `verificado_em` em
motor/ofertas.json. Este script é o ato de registrar a verificação; a
trava (motor/validar_ofertas.py) garante que ofertas.json e o registro
nunca divirjam em silêncio: mudou o preço sem registrar, não publica.
"""
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validar_ofertas

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def main() -> None:
    dados = json.loads((RAIZ / "motor" / "ofertas.json").read_text(encoding="utf-8"))
    registro = {}
    for oferta in dados["ofertas"]:
        registro[str(oferta["id"])] = {
            "preco_centavos": validar_ofertas.preco_centavos(oferta["preco"]),
            "preco_anterior_centavos": validar_ofertas.preco_centavos(
                oferta["preco_anterior"]
            ),
            "verificado_em": oferta["verificado_em"],
            "fonte": oferta["fonte"],
        }
    erros = validar_ofertas.problemas(dados, registro)
    if erros:
        raise SystemExit("\n".join(erros))
    destino = RAIZ / "motor" / "verificacoes.json"
    # Não apagar evidências de itens que saíram da vitrine do dia.
    if destino.exists():
        anterior = json.loads(destino.read_text(encoding="utf-8"))
        if not isinstance(anterior, dict):
            raise SystemExit("registro anterior inválido")
        registro = {**anterior, **registro}
    with tempfile.TemporaryDirectory(dir=destino.parent) as pasta:
        tmp = pathlib.Path(pasta) / destino.name
        tmp.write_text(
            json.dumps(registro, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        tmp.replace(destino)
    print(f"verificacoes.json registrado com {len(registro)} ofertas.")
    print("Registro confere com ofertas.json.")


if __name__ == "__main__":
    main()

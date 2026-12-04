"""Confere a correspondência entre os intermediários sem imprimir texto do lote."""
import argparse
from collections import Counter
from pathlib import Path
import sys

from tools.translation_qa import TABLES, TAGS, TOKENS, read


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def envelope(doc, extra=()):
    require(isinstance(doc, dict) and set(doc) == {"versao", "lote", "itens", *extra},
            "Envelope inválido")
    require(type(doc["versao"]) is int and doc["versao"] == 1 and text(doc["lote"]),
            "Versão ou lote inválido")
    require(isinstance(doc["itens"], list) and doc["itens"], "Lista de itens vazia ou inválida")


def validate(source, proposal, review=None):
    envelope(source, ("termos", "estilo"))
    for name in ("termos", "estilo"):
        require(isinstance(source[name], list) and all(map(text, source[name])), f"Recorte inválido: {name}")
    identities = set()
    for pos, row in enumerate(source["itens"], 1):
        require(isinstance(row, dict) and set(row) == {"tabela","id","contexto","zh","en"},
                f"Campos de entrada inválidos: item {pos}")
        require(row["tabela"] in TABLES and text(row["id"]) and text(row["contexto"]),
                f"Identidade/contexto inválido: item {pos}")
        key = (row["tabela"], row["id"])
        require(key not in identities, f"Identidade duplicada: item {pos}")
        identities.add(key)
        require(all(isinstance(row[k], str) for k in ("zh","en")) and
                any(text(row[k]) for k in ("zh","en")), f"Fonte inválida: item {pos}")

    stages = [(proposal, ("proposta","duvida"))]
    if review is not None:
        stages.append((review, ("aceitar","corrigir","duvida")))
    for doc, states in stages:
        envelope(doc)
        require(doc["lote"] == source["lote"] and len(doc["itens"]) == len(identities),
                "Lote ou quantidade divergente")
        for pos, (orig, item) in enumerate(zip(source["itens"],doc["itens"])):
            where = f"item {pos + 1}"
            require(isinstance(item, dict) and set(item) == {"tabela","id","estado","pt","motivo"},
                    f"Campos de saída inválidos: {where}")
            require(all(item[k] == orig[k] for k in ("tabela","id")), f"Identidade divergente: {where}")
            state = item["estado"]
            require(state in states and isinstance(item["motivo"], str), f"Estado/motivo inválido: {where}")
            if state in ("corrigir","duvida"):
                require(text(item["motivo"]), f"Falta motivo: {where}")
            if state == "aceitar":
                require(proposal["itens"][pos]["estado"] == "proposta", f"Aceite sem proposta: {where}")
            if state in ("duvida","aceitar"):
                require(item["pt"] is None, f"Texto inesperado: {where}")
                continue
            require(text(item["pt"]), f"Falta texto: {where}")
            for pattern in (TOKENS, TAGS):
                result = Counter(pattern.findall(item["pt"]))
                require(any(result == Counter(pattern.findall(orig[k])) for k in ("zh","en") if text(orig[k])),
                        f"Tokens ou tags divergentes: {where}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("proposta", type=Path)
    parser.add_argument("parecer", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        review = read(args.parecer) if args.parecer else None
        require(not args.parecer or review is not None, "Parecer nulo")
        validate(read(args.entrada), read(args.proposta), review)
    except (ValueError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

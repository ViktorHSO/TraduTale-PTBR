"""Etapa 14: constrói a versão híbrida (completa, leve, manifesto, lote e codificada).

Regra de construção do pipeline: completa = base completa autorizada + decisões;
leve = registros cujo `en` difere do inglês oficial, na ordem da completa.
Determinístico: a mesma entrada gera os mesmos bytes. Não toca no jogo nem no mod instalado.

Uso:
  python tools/hibrida.py --jogo DIR --base DIR --manifesto ARQ --decisoes ARQ --saida DIR
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exportacao  # noqa: E402
import translation_qa  # noqa: E402

TABLES = ("LocalText", "RoleLogLocal", "BattleSkillPrefixName")
BS = "\\"


def real_breaks(text):
    """\\n literal vira quebra real; barras restantes ficam duplas, como no chinês."""
    text = text.replace(BS + "n", "\n")
    return text.replace(BS + BS, BS).replace(BS, BS + BS)


def build(official, base, manifest, decisions):
    full, light, records = {}, {}, []
    etapa = decisions.get("etapa", 14)
    ajustado = f"ajustado_etapa{etapa}"
    by_key = {(r["tabela"], str(r["id"])): r for r in manifest["registros"]}
    for table in TABLES:
        off = {str(r["id"]): r for r in official[table]}
        rows = [dict(r) for r in base[table]]
        idx = {str(r["id"]): r for r in rows}
        revert = decisions.get("reverter_oficial", {}).get(table, {})
        adjust = decisions.get("ajustes", {}).get(table, {})
        breaks = decisions.get("quebras_reais", {}).get(table, {})
        for key in [*revert, *adjust, *breaks]:
            if key not in idx or key not in off:
                raise ValueError(f"Decisão para ID inexistente: {table}/{key}")
        for key in revert:
            idx[key]["en"] = off[key]["en"]
        for key, change in adjust.items():
            idx[key]["en"] = change["en"]
        for key in breaks:
            idx[key]["en"] = real_breaks(idx[key]["en"])
        full[table] = rows
        # As 3 teclas protegidas (translation_qa.KEYS) ficam na leve mesmo iguais ao oficial.
        keys = translation_qa.KEYS if table == "LocalText" else {}
        light[table] = [r for r in rows if r["en"] != off[str(r["id"])]["en"] or str(r["id"]) in keys]
        touched = set(revert) | set(adjust) | set(breaks)
        for key in sorted({k for t, k in by_key if t == table} | touched, key=int):
            old = by_key.get((table, key), {})
            novo = idx[key]["en"]
            if key in revert:
                estado, motivo = "revertido_oficial", revert[key]
            elif key in adjust:
                estado, motivo = ajustado, adjust[key]["motivo"]
            elif key in breaks:
                estado, motivo = ajustado, breaks[key]
            elif novo == off[key]["en"] and old.get("estado") == "revertido_oficial":
                estado, motivo = "revertido_oficial", old.get("motivo")
            elif novo == off[key]["en"]:
                estado, motivo = "equivalente_oficial", "Igual ao inglês oficial; a geração leve omite."
            else:
                estado = old.get("estado", "adicionado")
                motivo = old.get("motivo") or "Experimental 01 aprovado."
            records.append(dict(tabela=table, id=key, contexto=old.get("contexto"),
                                estado=estado, estado_etapa12=old.get("estado"),
                                motivo=motivo, oficial=off[key]["en"], novo=novo))
    lote = {t: [r["id"] for r in records if r["tabela"] == t] for t in TABLES}
    return full, light, dict(produto=f"TraduTale-PTBR Híbrida Etapa {etapa}", registros=records), lote


def load_dir(path):
    return {t: json.loads((path / f"{t}.json").read_bytes().decode("utf-8-sig")) for t in TABLES}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("jogo", "base", "manifesto", "decisoes", "saida"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    if a.saida.exists() and any(a.saida.iterdir()):
        print("Saída já contém arquivos; nada foi gravado.")
        return 2
    read = lambda f: json.loads(f.read_bytes().decode("utf-8-sig"))
    full, light, manifest, lote = build(load_dir(a.jogo), load_dir(a.base),
                                        read(a.manifesto), read(a.decisoes))
    for sub, data in (("completa", full), ("leve", light)):
        (a.saida / sub).mkdir(parents=True)
        for t in TABLES:
            (a.saida / sub / f"{t}.json").write_bytes(exportacao.serialize(data[t]))
    enc = a.saida / "codificado" / "ModExcel"
    enc.mkdir(parents=True)
    for t in TABLES:
        plain = exportacao.serialize(light[t])
        coded = exportacao.encode(plain)
        if exportacao.decode(coded) != plain or json.loads(exportacao.decode(coded)) != light[t]:
            raise SystemExit(f"Ida e volta divergente: {t}")
        (enc / f"{t}.json").write_bytes(coded)
    dump = lambda o: json.dumps(o, ensure_ascii=False, indent=2) + "\n"
    (a.saida / "manifesto-hibrida.json").write_text(dump(manifest), encoding="utf-8")
    (a.saida / "lote-hibrida.json").write_text(dump(lote), encoding="utf-8")
    for t in TABLES:
        print(t, "completa", len(full[t]), "leve", len(light[t]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

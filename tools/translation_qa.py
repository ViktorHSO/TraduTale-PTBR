"""Barreira de QA somente leitura. Relatório JSON em stdout; 0=passou, 1=crítico, 2=entrada inválida."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

TABLES = ("LocalText", "RoleLogLocal", "BattleSkillPrefixName")
# Só no modo reprodução o light histórico pode omitir estas linhas públicas.
KEYS = {"53808": ("handlekey_A", "A"), "53810": ("handlekey_Y", "Y"),
        "53823": ("handlekey_Home", "HOME")}
OPENING = {
    "publica": "76369a5b9f5dc60e68ce9059c44d33179e1bf2f8372195e60677371d6a9c66f5",
    "historica": "4351f979b3d712efb8aac31b30bb11c2f3c7d6edc4c85f7285a1b13f2aa99b5a",
    "privada": "2e970162ddcd5b4c3389cf783516634bc45f1e7296831262dfb00aed5f22a6e1",
    # Abertura da v1.1 RC1 autorizada pelo usuário (Etapa 19). Única aceita fora do modo reprodução.
    "rc1": "2e51c8e8dfc899135b6722e44a56106907c3529214355a2d699f6ba9f51c783b",
}
# Assinatura de [inglês oficial, chinês, destino]; C4/C4b aguardam teste no jogo.
C4 = {
    "120121": "ed316038b0e29e269c194c24d4e9dde3f1a0a646831eecf857ca35b1361fc238",
    "121422": "5753e24045822275f97f765e79eb4f2819563b08e25dce5c7a956347bd6fc1e5",
    "1101158": "02a95ba2899d91f713959ec68434f7a76c475663a4d1c368d18a8b016cfaddeb",
}
# Etapa 19: defeitos comprovados na própria fonte oficial (chinês e inglês), corrigidos na tradução.
# Assinatura de [inglês oficial, chinês, destino]: qualquer outro texto, ou o mesmo texto em outro ID, segue crítico.
# 13771: o requisito do Núcleo Dourado G5 exige 三花丹 (14328, 4062, 8394); a fonte repete o link 1011531 (云中丹)
#        e a tradução usa 1011541 (六品三花丹). 37299: a fonte abre <r> e fecha </g>; a tradução fecha </r>.
FONTE_CORRIGIDA = {
    "LocalText/13771": "a358f62fdefbe77333128f4e472c2b6a192aca2186858876bcfff0b067d6ba38",
    "LocalText/37299": "56e7c62872f594bde616f21f861f1cff6e35fa2b56714923e65bb0d55d667faa",
}
TOKENS = re.compile(r"\{[^{}]*\}|&[^&\s]+&|\$[^$\s]+\$")
TAGS = re.compile(r"<[^<>\n]+>")
TAG = re.compile(r"<(/?)([a-z][\w-]*)(?:[ =][^<>]*)?>", re.I)
PAIRED = {"b", "i", "size", "color", "g", "r"}
# Etapa 14: marcadores especiais do inglês oficial ({#kong} oculta o rótulo) e rótulos de grau
# compactos (G1–G6, padrão dos nomes de itens) não podem ser trocados por texto livre.
MARKERS = re.compile(r"\{#[^{}]*\}")
GRADE = re.compile(r"G[1-6]")


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def strict_pairs(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Propriedade JSON duplicada")
    return obj


def read(path):
    def invalid(value):
        raise ValueError(f"Valor JSON inválido: {value}")
    return json.loads(path.read_bytes().decode("utf-8-sig"), object_pairs_hook=strict_pairs,
                      parse_constant=invalid)


def index(rows):
    if not isinstance(rows, list):
        raise ValueError("Esperada uma lista de registros")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or type(row.get("id")) not in (int, str) or not str(row["id"]).strip():
            raise ValueError("Registro sem ID válido")
        key = str(row["id"])
        if key in result or not isinstance(row.get("en"), str):
            raise ValueError(f"ID duplicado ou en inválido: {key}")
        result[key] = row
    return result


def nesting_error(tags, paired):
    stack = []
    for raw in tags:
        match = TAG.fullmatch(raw)
        if not match or raw.endswith("/>"):
            continue
        close, name = match.groups()
        name = name.lower()
        if name not in paired:
            continue
        if not close:
            stack.append(name)
        elif not stack or stack.pop() != name:
            return True
    return bool(stack)


def validate_text(table, key, text, source, baseline, emit):
    en = source["en"]
    ch = source.get("ch", source.get("text", ""))
    if not isinstance(ch, str):
        raise ValueError(f"Fonte chinesa inválida: {table}/{key}")
    sources = (en, ch)
    signature = digest(json.dumps([en, ch, text], ensure_ascii=False, separators=(",", ":")))
    fonte_corrigida = FONTE_CORRIGIDA.get(f"{table}/{key}") == signature
    tokens = Counter(TOKENS.findall(text))
    if all(tokens != Counter(TOKENS.findall(s)) for s in sources):
        if table == "RoleLogLocal" and C4.get(key) == signature:
            emit("excecao", "C4_C4b_pendente_de_jogo", key)
        elif fonte_corrigida:
            emit("excecao", "correcao_de_fonte", key)
        else:
            emit("critico", "placeholders", key)
    if text.count("{") != text.count("}") and en.count("{") == en.count("}"):
        emit("critico", "chaves", key)
    if text.count("&") % 2 and not en.count("&") % 2:
        emit("critico", "delimitador_ampersand", key)
    if "\\ n" in text or "\ufffd" in text:
        emit("critico", "quebra_ou_caractere_corrompido", key)
    # Convenção vigente: textos traduzidos usam quebra real; "\n" literal só é herança tolerada.
    if "\\n" in text:
        emit("aviso" if text == baseline else "critico", "quebra_literal", key)
    # Sem inglês oficial, o chinês é a referência dos marcadores (ex.: 54717 {#areaName4}).
    if Counter(MARKERS.findall(text)) != Counter(MARKERS.findall(en if en.strip() else ch)):
        emit("aviso" if text == baseline else "critico", "marcador_especial", key)
    if GRADE.fullmatch(en) and text != en:
        emit("aviso" if text == baseline else "critico", "rotulo_grau", key)
    if not text.strip() and any(s.replace("\\n", "").strip() for s in sources):
        emit("aviso" if text == baseline else "critico", "destino_vazio", key)
    tags = TAGS.findall(text)
    ref_tags = [TAGS.findall(s) for s in sources]
    paired = PAIRED | {t[2:-1].lower() for seq in [tags, *ref_tags] for t in seq if t.startswith("</")}
    if nesting_error(tags, paired):
        # Tags idênticas às da fonte oficial: o erro vem do jogo (ex.: 37299 <r>…</g>), não da tradução.
        inherited = tags in ref_tags
        emit("aviso" if inherited else "critico", "aninhamento", key)
    elif all(Counter(tags) != Counter(seq) for seq in ref_tags):
        # Divergência herdada: o texto mudou, mas as tags continuam exatamente as da versão aprovada anterior
        # (ex.: 36574, emoticons ">_<" lidos como tag). Qualquer tag nova, removida ou alterada segue crítica.
        inherited = isinstance(baseline, str) and tags == TAGS.findall(baseline)
        if fonte_corrigida:
            emit("excecao", "correcao_de_fonte", key)
        else:
            emit("aviso" if text == baseline or inherited else "critico", "inventario_tags", key)


def validate_table(table, source, full, light, public, allowed, reproduction):
    findings = []

    def emit(level, reason, key):
        findings.append(dict(nivel=level, motivo=reason, tabela=table, id=key))

    expected_light = []
    if not source:
        raise ValueError(f"Referência vazia: {table}")
    for key in sorted(source.keys() ^ full.keys()):
        emit("critico", "id_completa", key)
    if list(source) != list(full) and source.keys() == full.keys():
        emit("critico", "ordem_completa", None)
    for key in allowed - source.keys():
        emit("critico", "id_autorizado_desconhecido", key)
    for key in public.keys() - source.keys():
        emit("critico", "id_publico_desconhecido", key)
    for key, row in full.items():
        if key not in source:
            continue
        orig = source[key]
        pub = public.get(key)
        baseline = pub["en"] if pub is not None else orig["en"]
        text = row["en"]
        if {k:v for k,v in row.items() if k != "en"} != {k:v for k,v in orig.items() if k not in ("en","kr")}:
            emit("critico", "campos_completa", key)
        if pub is not None and {k:v for k,v in pub.items() if k != "en"} != {k:v for k,v in row.items() if k != "en"}:
            emit("critico", "campos_vs_publica", key)
        keep = text != orig["en"]
        if table == "LocalText" and key in KEYS:
            expected = KEYS[key]
            if (orig.get("key"), orig["en"]) != expected or text != expected[1] or pub != row:
                emit("critico", "tecla_protegida", key)
            elif reproduction:
                emit("excecao", "tecla_omitida_pelo_light_v10", key)
            keep = not reproduction
        if keep:
            expected_light.append(key)
        if table == "LocalText" and key == "20377":
            # Reprodução: base pública 1.0 e texto histórico exatos. Candidata: só a abertura RC1 exata,
            # sobre a base pública 1.0 ou sobre a própria RC1 (branch de release). Qualquer outro texto é crítico.
            if reproduction:
                ok = digest(baseline) == OPENING["publica"] and digest(text) == OPENING["historica"]
            else:
                ok = digest(baseline) in (OPENING["publica"], OPENING["rc1"]) and digest(text) == OPENING["rc1"]
            if pub is None or not ok:
                emit("critico", "abertura_protegida", key)
            elif reproduction:
                emit("excecao", "abertura_historica_v10", key)
                # Variante reconhecida pelo hash integral, inclusive suas tags.
                baseline = text
            elif text != baseline:
                emit("excecao", "abertura_rc1_autorizada", key)
                baseline = text
        elif table == "RoleLogLocal" and key in C4 and text != baseline:
            emit("critico", "C4_C4b_pendente_de_jogo", key)
        elif text != baseline and key not in allowed:
            emit("critico", "mudanca_fora_do_lote", key)
        validate_text(table, key, text, orig, baseline, emit)
    expected_set = set(expected_light)
    for key in sorted(expected_set ^ light.keys()):
        emit("critico", "id_leve", key)
    if list(light) != expected_light and expected_set == light.keys():
        emit("critico", "ordem_leve", None)
    for key in light.keys() & full.keys():
        if light[key] != full[key]:
            emit("critico", "conteudo_leve", key)
    return findings


def validate_manifest(table, records, source, full, light):
    """Confere o manifesto de alterações contra as saídas geradas (Etapa 14)."""
    findings = []

    def emit(level, reason, key):
        findings.append(dict(nivel=level, motivo=reason, tabela=table, id=key))

    for rec in records:
        key, new = str(rec["id"]), rec["novo"]
        if key not in source or key not in full:
            emit("critico", "manifesto_id_desconhecido", key)
            continue
        if full[key]["en"] != new:
            emit("critico", "manifesto_nao_aplicado", key)
        elif new == source[key]["en"]:
            # A geração leve omite, corretamente, texto igual ao inglês oficial.
            if rec.get("estado") in ("adicionado", "modificado"):
                emit("aviso", "manifesto_estado_incoerente", key)
            emit("info", "manifesto_igual_oficial_omitido_leve", key)
        elif key not in light:
            emit("critico", "manifesto_perdido_na_leve", key)
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("jogo", "completa", "leve", "publica"):
        parser.add_argument("--" + name, required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reproducao", action="store_true", help="Somente comparação v10; nunca autoriza integração")
    mode.add_argument("--lote", type=Path, help='Manifesto independente autorizado: {"LocalText":["123"]}')
    parser.add_argument("--manifesto", type=Path,
                        help='Opcional: manifesto de alterações {"registros":[{"tabela","id","novo","estado"}]}')
    args = parser.parse_args()
    findings = []
    try:
        records = read(args.manifesto)["registros"] if args.manifesto else []
        if not isinstance(records, list) or any(
                not isinstance(r, dict) or r.get("tabela") not in TABLES or not isinstance(r.get("novo"), str)
                for r in records):
            raise ValueError("Manifesto de alterações inválido")
        allowed = read(args.lote) if args.lote else {}
        if not isinstance(allowed, dict) or allowed.keys() - set(TABLES):
            raise ValueError("Tabela de lote inválida")
        for ids in allowed.values():
            if not isinstance(ids, list) or not all(isinstance(i,str) and i.strip() for i in ids) or len(set(ids)) != len(ids):
                raise ValueError("Lista de IDs do lote inválida")
        for directory in (args.completa, args.leve):
            extra = {p.name for p in directory.iterdir()} - {t+".json" for t in TABLES}
            if extra:
                raise ValueError("Arquivo alheio à tradução no staging: " + ", ".join(sorted(extra)))
        for table in TABLES:
            data = [index(read(d / (table+".json"))) for d in
                    (args.jogo, args.completa, args.leve, args.publica)]
            findings.extend(validate_table(table, *data, set(allowed.get(table, [])), args.reproducao))
            findings.extend(validate_manifest(table, [r for r in records if r["tabela"] == table],
                                              data[0], data[1], data[2]))
    except (OSError, ValueError, KeyError) as exc:
        print(json.dumps({"nivel":"critico","entrada_invalida":str(exc),"integravel":False}))
        return 2
    counts = Counter(r["nivel"] for r in findings)
    print(json.dumps(dict(integravel=not args.reproducao and not counts["critico"],
                          contagens=counts, ocorrencias=findings)))
    return int(bool(counts["critico"]))


if __name__ == "__main__":
    sys.exit(main())

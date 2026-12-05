"""Auditoria local e staging privado da Etapa 8.

Não modifica fontes nem JSON públicos. O staging é escrito somente no caminho
privado informado pelo operador. Nenhum texto é enviado a provedor.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sqlite3
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

try:
    from tools.memoria import CJK_RE, NUM_RE, TAG_RE, carregar_json, ids_publicos
except ModuleNotFoundError:
    from memoria import CJK_RE, NUM_RE, TAG_RE, carregar_json, ids_publicos

TABELAS = ("LocalText", "RoleLogLocal", "BattleSkillPrefixName")
RAIZ_PROJETO = Path(__file__).resolve().parents[1]


def _cofre_configurado() -> Path:
    """Lê a chave Git local indicada no AGENTS.md, sem procurar outros cofres."""
    try:
        saida = subprocess.check_output(
            ["git", "-C", str(RAIZ_PROJETO), "config", "--local",
             "--get", "tradutale.cofre"],
            text=True, stderr=subprocess.DEVNULL,
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return Path()
    return Path(saida) if saida else Path()


COFRE = _cofre_configurado()
SEM_COFRE = Path("__tradutale_sem_cofre__")
NOMES_PADRAO = COFRE.parent / "03_GLOSSARIO_NOMES.tsv" if COFRE else SEM_COFRE
GLOSSARIO_PADRAO = COFRE / "Glossário.md" if COFRE else SEM_COFRE

# Marcas de português. É um filtro conservador: não prova qualidade, apenas
# separa texto com sinais de PT-BR de inglês/pinyin/código.
PT_RE = re.compile(
    r"[ãõçáéíóúâêôàÃÕÇÁÉÍÓÚÂÊÔÀ]|"
    r"\b(não|uma|você|para|com|que|dos|das|pelo|pela|seu|sua|está|foi|ser|"
    r"como|mais|mas|aqui|agora|mundo|cultivo|espada|pedra|mestre|senhor|"
    r"senhora|bambu|carpa|perene|raso|céu|alma|estação|nós|somos|raiz|"
    r"litígio|destino|habilidade|técnica|artes|marcial|vida|mente|tribulação|"
    r"santuário|título|cabaça|mítica|rei|rainha|filho|filha|irmão|irmã)\b",
    re.I,
)

# Padrões de tradução literal de nomes observados na auditoria. Não julgam
# qualidade: apenas rebaixam o caso para revisão humana explícita.
LITERAL_RE = re.compile(
    r"^(Espada |Canção |Você |Nós somos|-- Para|Raiz |alma d|sogra |dobro dobro|"
    r"Grite |Grito )",
    re.I,
)


def db(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def json_write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1), encoding="utf-8")


def norm(texto: str) -> str:
    return re.sub(r"\s+", " ", texto or "").strip()


def sem_cjk_subcategoria(texto: str) -> str:
    resto = TAG_RE.sub("", texto or "").strip()
    if not resto:
        return "placeholder"
    if NUM_RE.fullmatch(resto):
        return "numerico_ou_pontuacao"
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9_ /+_.-]*", resto):
        return "latim_tecnico_ou_rotulo"
    if re.fullmatch(r"[\W_]+", resto, re.UNICODE):
        return "pontuacao"
    return "mistura_sem_cjk"


def carregar_nomes(caminho: Path = NOMES_PADRAO) -> dict[str, tuple[str, str, str]]:
    nomes: dict[str, tuple[str, str, str]] = {}
    if not caminho.exists():
        return nomes
    with caminho.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            zh = (row.get("chinês") or "").strip()
            if not zh:
                continue
            nomes[zh] = (
                (row.get("inglês oficial") or "").strip(),
                (row.get("português (atual)") or "").strip(),
                (row.get("categoria") or "").strip(),
            )
    return nomes


def carregar_glossario(caminho: Path = GLOSSARIO_PADRAO) -> list[tuple[str, str]]:
    termos: list[tuple[str, str]] = []
    if not caminho.exists():
        return termos
    for line in caminho.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        zh, pt = cells[0], cells[1]
        if not CJK_RE.search(zh) or not pt:
            continue
        # Termos com parênteses, barra ou reticências são definições compostas;
        # compará-los ao texto corrido produz falso positivo. Ficam fora.
        if any(ch in pt for ch in "()…/") or len(pt) > 40:
            continue
        termos.append((zh, pt))
    return termos


def classificar_traducao(zh: str, en: str, pt: str, tipo: str,
                         nomes: dict[str, tuple[str, str, str]]) -> tuple[str, int]:
    """Classe mecânica e nota 0-3. Não é aprovação de qualidade."""
    t, z, e = norm(pt), norm(zh), norm(en)
    if not t:
        return "vazio", 0
    if CJK_RE.search(t):
        return "cjk_nao_traduzido", 0
    if t == z:
        return "igual_original", 0
    dado = nomes.get(z)
    if dado and dado[1] and t == norm(dado[1]):
        if e and t == e:
            return "nome_glossario_igual_en", 2
        return "nome_no_glossario", 3
    if e and t == e:
        return "igual_ingles_oficial", 0
    if dado and dado[0] and t == norm(dado[0]):
        return "igual_ingles_oficial", 0
    if re.fullmatch(r"[A-Za-z0-9#@!?%&*+|_=/\\.,:;\-()\[\]{}<>~`'\" ]{1,2}", t):
        return "rotulo_curto", 0
    if LITERAL_RE.search(t):
        return "pt_literal_suspeita", 1
    if PT_RE.search(t):
        return "pt_provavel", 2
    if len(z) <= 4 and re.fullmatch(r"[A-Za-z][A-Za-z' .-]*", t):
        return "nome_latim", 2
    return "latim_outro", 1


def tags_preservadas(zh: str, pt: str) -> bool:
    return sorted(TAG_RE.findall(zh)) == sorted(TAG_RE.findall(pt))


def consultar_recuperaveis(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute(
        """SELECT t.tabela, t.entrada_id, e.zh, e.en_oficial, e.tipo_texto,
                  e.contexto, tr.texto, f.tipo AS fonte_tipo,
                  r.permite_reuso, r.contextos_no_grupo
           FROM triagem t
           JOIN entradas e ON e.tabela=t.tabela AND e.id=t.entrada_id
           JOIN traducoes tr ON tr.tabela=t.tabela AND tr.entrada_id=t.entrada_id
                            AND tr.hash_zh=e.hash_zh
           JOIN fontes f ON f.id=tr.fonte_id
           JOIN reaproveitamento r ON r.tabela=t.tabela AND r.entrada_id=t.entrada_id
           WHERE t.categoria='recuperavel'"""
    )
    return [dict(r) for r in rows]


def auditar(conn: sqlite3.Connection, public_dir: Path, original_dir: Path,
            audit_path: Path | None = None,
            nomes_path: Path = NOMES_PADRAO,
            glossario_path: Path = GLOSSARIO_PADRAO) -> dict:
    nomes = carregar_nomes(nomes_path)
    glossario = carregar_glossario(glossario_path)

    triagem = Counter()
    for r in conn.execute("SELECT categoria, regra, COUNT(*) n FROM triagem GROUP BY categoria, regra"):
        triagem[f"{r['categoria']}:{r['regra']}"] = r["n"]

    sem_cjk = Counter()
    for r in conn.execute(
        """SELECT e.zh FROM entradas e JOIN triagem t
           ON t.tabela=e.tabela AND t.entrada_id=e.id
           WHERE t.categoria='nao_necessita'"""
    ):
        sem_cjk[sem_cjk_subcategoria(r["zh"])] += 1

    # Universo e divergência de nove registros.
    publicos = ids_publicos(conn)
    linhas = conn.execute("SELECT * FROM entradas").fetchall()
    omitidas = [r for r in linhas if r["id"] not in publicos.get(r["tabela"], set())]
    nonempty = [r for r in omitidas if r["zh"].strip()]
    sem_placeholder = [r for r in nonempty if TAG_RE.sub("", r["zh"]).strip()]
    universo = [r for r in sem_placeholder if not NUM_RE.fullmatch(TAG_RE.sub("", r["zh"]).strip())]
    placeholders = [r for r in nonempty if not TAG_RE.sub("", r["zh"]).strip()]
    grupos_placeholder = Counter(re.sub(r"\d+", "N", r["zh"]) for r in placeholders)
    grupos_nove = [g for g, n in grupos_placeholder.items() if n == 9]
    com_cjk = [r for r in nonempty if CJK_RE.search(r["zh"])]
    com_cjk_com_traducao = [
        r for r in com_cjk
        if conn.execute(
            """SELECT 1 FROM traducoes tr WHERE tr.tabela=? AND tr.entrada_id=?
               AND tr.hash_zh=? LIMIT 1""",
            (r["tabela"], r["id"], r["hash_zh"]),
        ).fetchone()
    ]
    divergencia = {
        "historico_informado": 2151,
        "reproduzido": len(universo),
        "diferenca": 2151 - len(universo),
        "funil": {
            "ids_omitidos": len(omitidas),
            "origem_nao_vazia": len(nonempty),
            "sem_placeholder_puro": len(sem_placeholder),
            "nao_exclusivamente_numerico": len(universo),
        },
        "grupos_placeholder_com_nove": grupos_nove,
        "entradas_omitidas_com_cjk": len(com_cjk),
        "entradas_omitidas_com_cjk_e_traducao": len(com_cjk_com_traducao),
        "hipotese": (
            "2.151 = 2.142 + 9. Existem dois grupos de exatamente nove placeholders "
            "({#battle_unit_nameN} e {#buildingNName_N}); qualquer um deles explica "
            "a diferença. Ambos são tokens de runtime, não texto traduzível. Como "
            "todas as entradas omitidas com CJK já possuem tradução de hash "
            "correspondente, não há indício de nove textos reais ocultos."
        ),
        "confirmado": False,
    }

    # Qualidade das 1.440 recuperáveis.
    recuperaveis = consultar_recuperaveis(conn)
    qualidade = Counter()
    qualidade_itens = []
    for r in recuperaveis:
        classe, nota = classificar_traducao(
            r["zh"], r["en_oficial"], r["texto"], r["tipo_texto"], nomes
        )
        qualidade[classe] += 1
        qualidade_itens.append({
            "tabela": r["tabela"],
            "id": r["entrada_id"],
            "classe": classe,
            "nota": nota,
            "tipo_texto": r["tipo_texto"],
            "permite_reuso": r["permite_reuso"],
            "contextos_no_grupo": r["contextos_no_grupo"],
            "tags_preservadas": tags_preservadas(r["zh"], r["texto"]),
            "fonte": r["fonte_tipo"],
        })

    # Residual real nas tabelas públicas: só conta como residual quando o
    # original tem CJK e o destino continua em chinês.
    publicas = [dict(r) for r in conn.execute(
        """SELECT tr.tabela, tr.entrada_id, tr.texto pt, e.zh, e.tc,
                  e.en_oficial, e.tipo_texto
           FROM traducoes tr
           JOIN fontes f ON f.id=tr.fonte_id
           JOIN entradas e ON e.tabela=tr.tabela AND e.id=tr.entrada_id
           WHERE f.tipo='publica' AND tr.hash_zh=e.hash_zh"""
    )]
    residual = Counter()
    residual_amostra = []
    for r in publicas:
        zh, pt, tc = norm(r["zh"]), norm(r["pt"]), norm(r["tc"])
        if not zh or not CJK_RE.search(zh):
            continue
        motivo = None
        if pt == zh:
            motivo = "igual_zh"
        elif tc and pt == tc:
            motivo = "igual_tc"
        elif CJK_RE.search(pt):
            motivo = "cjk_no_destino"
        if motivo:
            residual[motivo] += 1
            if len(residual_amostra) < 30:
                residual_amostra.append({
                    "tabela": r["tabela"], "id": r["entrada_id"],
                    "motivo": motivo, "tipo_texto": r["tipo_texto"],
                    "zh": zh[:120], "pt": pt[:120],
                })
    iguais_en = [
        r for r in publicas
        if norm(r["en_oficial"]) and norm(r["pt"]) == norm(r["en_oficial"])
    ]

    # Glossário: apenas termos simples, agregados por termo. Não corrige nada.
    gloss_hits: dict[tuple[str, str], list[tuple[str, str]]] = defaultdict(list)
    gloss_count: Counter = Counter()
    for r in publicas:
        zh, pt = norm(r["zh"]), norm(r["pt"])
        if not zh or not pt:
            continue
        for termo, esperado in glossario:
            if termo in zh and esperado.lower() not in pt.lower():
                chave = (termo, esperado)
                gloss_count[chave] += 1
                if len(gloss_hits[chave]) < 5:
                    gloss_hits[chave].append((r["tabela"], r["entrada_id"]))
    glossario_resumo = [
        {
            "termo": termo,
            "esperado": esperado,
            "ocorrencias_divergentes": gloss_count[(termo, esperado)],
            "exemplos": gloss_hits[(termo, esperado)],
        }
        for (termo, esperado), _ in sorted(
            gloss_count.items(), key=lambda kv: -kv[1]
        )[:20]
    ]

    # Texto direto fora das três tabelas principais.
    fora_campos: Counter = Counter()
    fora_amostra: dict[tuple[str, str], str] = {}
    fora_arquivos: Counter = Counter()
    fora_linhas: Counter = Counter()
    for p in original_dir.glob("*.json"):
        if p.name in {t + ".json" for t in TABELAS}:
            continue
        try:
            data = carregar_json(p)
        except (OSError, ValueError):
            continue
        if not isinstance(data, list):
            continue
        for row in data:
            if not isinstance(row, dict):
                continue
            vistos = set()
            for campo, valor in row.items():
                if isinstance(valor, str) and CJK_RE.search(valor):
                    chave = (p.name, campo)
                    fora_campos[chave] += 1
                    fora_amostra.setdefault(chave, valor[:80])
                    vistos.add(campo)
            if vistos:
                fora_linhas[p.name] += 1

    fora = {
        "arquivos_com_texto_direto": len(fora_arquivos),
        "campos": [
            {"arquivo": fn, "campo": campo, "ocorrencias": n,
             "exemplo": fora_amostra[(fn, campo)]}
            for (fn, campo), n in fora_campos.most_common(20)
        ],
        "componentes_de_nome": {
            "NpcNameLast": fora_linhas.get("NpcNameLast.json", 0),
            "NpcNameFirst": fora_linhas.get("NpcNameFirst.json", 0),
            "HerdNPCNameFirst": fora_linhas.get("HerdNPCNameFirst.json", 0),
        },
        "tabelas_publicas_extra": {
            name: {
                "linhas": len(carregar_json(public_dir / f"{name}.json")),
                "com_texto_direto": sum(
                    1 for row in carregar_json(public_dir / f"{name}.json")
                    if isinstance(row, dict) and any(
                        isinstance(v, str) and CJK_RE.search(v) for v in row.values()
                    )
                ),
            }
            for name in ("ItemProps", "TaskBase")
            if (public_dir / f"{name}.json").exists()
        },
    }

    # Avisos herdados e alterações de original.
    historico = {}
    if audit_path and audit_path.exists():
        doc = carregar_json(audit_path)
        historico = {
            "contagens": doc.get("contagens", {}),
            "motivos": dict(Counter(x.get("motivo") for x in doc.get("ocorrencias", []))),
        }

    return {
        "triagem": dict(triagem),
        "universo": {
            "ids_omitidos": len(omitidas),
            "origem_nao_vazia": len(nonempty),
            "sem_placeholder_puro": len(sem_placeholder),
            "triado": len(universo),
        },
        "divergencia_nove": divergencia,
        "recuperaveis": {
            "total": len(recuperaveis),
            "por_classe": dict(qualidade),
            "por_fonte": dict(Counter(r["fonte_tipo"] for r in recuperaveis)),
            "por_tabela": dict(Counter(r["tabela"] for r in recuperaveis)),
            "reuso_permitido": sum(1 for r in recuperaveis if r["permite_reuso"]),
            "reuso_bloqueado_por_contexto": sum(
                1 for r in recuperaveis if not r["permite_reuso"]
            ),
            "itens": qualidade_itens,
        },
        "residuais_publicos": {
            "tabelas_analisadas": len(publicas),
            "por_motivo": dict(residual),
            "total": sum(residual.values()),
            "amostra": residual_amostra,
            "destino_igual_ingles_oficial": {
                "total": len(iguais_en),
                "amostra": [
                    {"tabela": r["tabela"], "id": r["entrada_id"],
                     "zh": norm(r["zh"])[:60], "pt": norm(r["pt"])[:60]}
                    for r in iguais_en[:20]
                ],
            },
        },
        "glossario": glossario_resumo,
        "fora_tabelas_principais": fora,
        "avisos": {
            r["nivel"]: r["n"] for r in conn.execute(
                "SELECT nivel, COUNT(*) n FROM fila_avisos GROUP BY nivel"
            )
        },
        "auditoria_historica": historico,
        "alteracoes_originais": conn.execute(
            "SELECT COUNT(*) FROM alteracoes_originais"
        ).fetchone()[0],
        "traducoes_com_hash_desatualizado": conn.execute(
            "SELECT COUNT(*) FROM traducoes tr JOIN entradas e "
            "ON e.tabela=tr.tabela AND e.id=tr.entrada_id WHERE tr.hash_zh<>e.hash_zh"
        ).fetchone()[0],
    }


def selecionar_lote(conn: sqlite3.Connection, saida: Path, quantidade: int = 50,
                    nomes_path: Path = NOMES_PADRAO) -> dict:
    nomes = carregar_nomes(nomes_path)
    recuperaveis = consultar_recuperaveis(conn)
    for r in recuperaveis:
        classe, nota = classificar_traducao(
            r["zh"], r["en_oficial"], r["texto"], r["tipo_texto"], nomes
        )
        r["classe"] = classe
        r["nota"] = nota
        r["tags_ok"] = tags_preservadas(r["zh"], r["texto"])

    # Propostas: nota 2/3, reuso permitido, tags preservadas e texto diferente
    # do inglês oficial. Dúvidas: nota 1 ou qualquer bloqueio de contexto/tags.
    propostas = [
        r for r in recuperaveis
        if r["nota"] >= 2 and r["permite_reuso"] and r["tags_ok"]
    ]
    duvidas = [
        r for r in recuperaveis
        if r["nota"] <= 1 or not r["permite_reuso"] or not r["tags_ok"]
    ]

    def espalhar(lista: list[dict], limite: int, zh_usados: set[str]) -> list[dict]:
        por_chave: dict[tuple[str, str], list[dict]] = defaultdict(list)
        for r in lista:
            if r["zh"] not in zh_usados:
                por_chave[(r["tabela"], r["tipo_texto"])].append(r)
        chaves = sorted(por_chave, key=lambda k: (k[0] != "LocalText", k[1]))
        escolhidos: list[dict] = []
        while len(escolhidos) < limite and chaves:
            mudou = False
            for chave in list(chaves):
                if por_chave[chave]:
                    r = por_chave[chave].pop(0)
                    if r["zh"] in zh_usados:
                        continue
                    escolhidos.append(r)
                    zh_usados.add(r["zh"])
                    mudou = True
                    if len(escolhidos) >= limite:
                        break
                if not por_chave[chave]:
                    chaves.remove(chave)
            if not mudou:
                break
        return escolhidos

    zh_usados: set[str] = set()
    # Prioriza PT provável e nomes confirmados; completa com o outro grupo.
    pt = [r for r in propostas if r["classe"] == "pt_provavel"]
    nomes_ok = [r for r in propostas if r["classe"] in ("nome_no_glossario", "nome_glossario_igual_en", "nome_latim")]
    escolhidos = espalhar(pt, 15, zh_usados)
    escolhidos += espalhar(nomes_ok, 25, zh_usados)
    if len(escolhidos) < quantidade:
        escolhidos += espalhar(propostas, quantidade - len(escolhidos), zh_usados)
    escolhidos = escolhidos[:quantidade]
    if len(escolhidos) < quantidade:
        escolhidos += espalhar(duvidas, quantidade - len(escolhidos), zh_usados)[: quantidade - len(escolhidos)]
    # Representatividade: se não houver RoleLogLocal, troca até cinco propostas
    # por casos RoleLog marcados como dúvida (o acervo dessa tabela é quase todo
    # inglês oficial, e isso precisa aparecer no lote).
    if not any(r["tabela"] == "RoleLogLocal" for r in escolhidos):
        role = [r for r in duvidas if r["tabela"] == "RoleLogLocal"
                and r["zh"] not in zh_usados][:5]
        if role:
            retirar = [r for r in reversed(escolhidos) if r["tabela"] == "LocalText"][:len(role)]
            for r in retirar:
                escolhidos.remove(r)
                zh_usados.discard(r["zh"])
            for r in role:
                escolhidos.append(r)
                zh_usados.add(r["zh"])
    revisao_ids = {(r["tabela"], r["entrada_id"]) for r in duvidas}
    for r in escolhidos:
        r["estado"] = "duvida" if (r["tabela"], r["entrada_id"]) in revisao_ids else "proposta"

    entrada = {
        "versao": 1,
        "lote": f"etapa8-recuperacao-{quantidade:03d}",
        "termos": [
            "correspondência exata de hash não equivale a tradução aprovada",
            "classes mecânicas: nome_no_glossario, pt_provavel, nome_latim, "
            "igual_ingles_oficial, cjk_nao_traduzido, rotulo_curto, latim_outro",
        ],
        "estilo": ["preservar contexto, tags, variáveis e IDs"],
        "itens": [
            {"tabela": r["tabela"], "id": r["entrada_id"], "contexto": r["contexto"],
             "zh": r["zh"], "en": r["en_oficial"] or ""}
            for r in escolhidos
        ],
    }
    proposta = {"versao": 1, "lote": entrada["lote"], "itens": []}
    auditoria_itens = []
    for r in escolhidos:
        estado = r["estado"]
        motivos = []
        if r["classe"] == "igual_ingles_oficial":
            motivos.append("texto igual ao inglês oficial; não é PT-BR")
        elif r["classe"] == "cjk_nao_traduzido":
            motivos.append("texto ainda contém chinês")
        elif r["classe"] == "rotulo_curto":
            motivos.append("rótulo/código curto; contexto insuficiente")
        elif r["classe"] == "latim_outro":
            motivos.append("texto latino sem sinal claro de PT-BR; revisar")
        elif r["classe"] == "nome_no_glossario":
            motivos.append("nome confirmado no glossário; revisão humana obrigatória")
        elif r["classe"] == "nome_glossario_igual_en":
            motivos.append("nome confirmado no glossário, forma igual ao inglês oficial; revisão humana")
        elif r["classe"] == "pt_provavel":
            motivos.append("texto com sinais de PT-BR; revisão humana obrigatória")
        elif r["classe"] == "pt_literal_suspeita":
            motivos.append("provável tradução literal de nome; revisar")
        elif r["classe"] == "nome_latim":
            motivos.append("nome/pinyin sem confirmação no glossário; revisão humana")
        if not r["permite_reuso"]:
            motivos.append("mesmo original em contextos distintos; reuso bloqueado")
        if not r["tags_ok"]:
            motivos.append("tags/variáveis não coincidem com o original")
        motivo = "; ".join(motivos) or "recuperação local exata; requer revisão humana"
        proposta["itens"].append({
            "tabela": r["tabela"], "id": r["entrada_id"],
            "estado": estado,
            "pt": r["texto"] if estado == "proposta" else None,
            "motivo": motivo,
        })
        auditoria_itens.append({
            "tabela": r["tabela"], "id": r["entrada_id"],
            "tipo_texto": r["tipo_texto"], "classe": r["classe"], "nota": r["nota"],
            "estado": estado, "fonte": r["fonte_tipo"],
            "permite_reuso": bool(r["permite_reuso"]),
            "contextos_no_grupo": r["contextos_no_grupo"],
            "tags_preservadas": r["tags_ok"],
            "texto_recuperado": r["texto"],
            "motivo": motivo,
        })

    json_write(saida / "entrada.json", entrada)
    json_write(saida / "proposta-recuperada.json", proposta)
    manifest = {
        "lote": entrada["lote"],
        "quantidade": len(escolhidos),
        "estados": dict(Counter(r["estado"] for r in escolhidos)),
        "classes": dict(Counter(r["classe"] for r in escolhidos)),
        "tabelas": dict(Counter(r["tabela"] for r in escolhidos)),
        "tipos": dict(Counter(r["tipo_texto"] for r in escolhidos)),
        "fontes": dict(Counter(r["fonte_tipo"] for r in escolhidos)),
        "ids": [[r["tabela"], r["entrada_id"]] for r in escolhidos],
        "nao_integrar": True,
    }
    json_write(saida / "manifesto.json", manifest)
    json_write(saida / "auditoria-staging.json", {
        "lote": entrada["lote"],
        "confianca": "mecânica; nenhuma tradução aprovada",
        "revisao_humana_obrigatoria": True,
        "motivo": "existência na memória não equivale a revisão ou aprovação",
        "itens": auditoria_itens,
    })
    return manifest


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("auditar")
    p.add_argument("--db", type=Path, required=True)
    p.add_argument("--publica", type=Path, required=True)
    p.add_argument("--originais", type=Path, required=True)
    p.add_argument("--auditoria", type=Path)
    p.add_argument("--nomes", type=Path, default=NOMES_PADRAO)
    p.add_argument("--glossario", type=Path, default=GLOSSARIO_PADRAO)
    p.add_argument("--saida", type=Path, required=True)
    p = sub.add_parser("lote")
    p.add_argument("--db", type=Path, required=True)
    p.add_argument("--nomes", type=Path, default=NOMES_PADRAO)
    p.add_argument("--quantidade", type=int, default=50)
    p.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args(argv)
    conn = db(args.db)
    if args.cmd == "auditar":
        json_write(args.saida, auditar(
            conn, args.publica, args.originais, args.auditoria,
            args.nomes, args.glossario,
        ))
    else:
        print(json.dumps(
            selecionar_lote(conn, args.saida, args.quantidade, args.nomes),
            ensure_ascii=False, indent=1,
        ))
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

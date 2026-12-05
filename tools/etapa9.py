"""Preparação da fila de revisão da Etapa 9.

Somente leitura no banco e nos JSON públicos. Escreve exclusivamente no
diretório privado informado. Não traduz, não aprova e não integra.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

try:
    from tools.etapa8 import (
        GLOSSARIO_PADRAO,
        NOMES_PADRAO,
        carregar_glossario,
        carregar_nomes,
        classificar_traducao,
        consultar_recuperaveis,
        tags_preservadas,
    )
    from tools.memoria import CJK_RE, TAG_RE
except ModuleNotFoundError:
    from etapa8 import (
        GLOSSARIO_PADRAO,
        NOMES_PADRAO,
        carregar_glossario,
        carregar_nomes,
        classificar_traducao,
        consultar_recuperaveis,
        tags_preservadas,
    )
    from memoria import CJK_RE, TAG_RE

REVIEW_CLASSES = ("pt_provavel", "pt_literal_suspeita")
PROSA = {"dialogo", "item", "habilidade", "missao"}
PLACEHOLDER_RE = re.compile(r"\{[^{}]*\}")


def norm(texto: str) -> str:
    return re.sub(r"\s+", " ", texto or "").strip()


def db(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def json_write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1), encoding="utf-8")


def grupo_contexto(contexto: str, tipo_texto: str) -> str:
    ctx = contexto or ""
    if ctx.endswith(":startGameTipDesc"):
        return "notas_de_patch"
    if "wenjuan" in ctx:
        return "questionario"
    if ctx.endswith(":mod_tiaokuan"):
        return "juridico"
    if ctx.endswith(":gamePlan"):
        return "roadmap"
    if ctx.endswith(":dress_custom"):
        return "credito_autor"
    if ctx.endswith(":mod_jineng"):
        return "tutorial_tecnico"
    if tipo_texto == "dialogo":
        return "dialogo"
    if tipo_texto == "item":
        return "item"
    if tipo_texto == "habilidade":
        return "habilidade"
    if tipo_texto == "missao":
        return "missao"
    if tipo_texto == "interface":
        return "interface"
    if tipo_texto == "nome":
        return "nome"
    return "outro"


def _contador_numeros(texto: str) -> Counter:
    return Counter(re.findall(r"\d+", TAG_RE.sub("", texto or "")))


def _contador_placeholders(texto: str) -> Counter:
    return Counter(PLACEHOLDER_RE.findall(texto or ""))


def checagens_locais(zh: str, en: str, pt: str,
                     nomes: dict[str, tuple[str, str, str]],
                     glossario: list[tuple[str, str]]) -> dict:
    """Checagem mecânica. Não verifica sentido nem aprova tradução."""
    z, e, p = norm(zh), norm(en), norm(pt)
    nucleo = norm(TAG_RE.sub("", z))
    tags_ok = tags_preservadas(z, p)
    numeros_ok = _contador_numeros(z) == _contador_numeros(p)
    placeholders_ok = _contador_placeholders(z) == _contador_placeholders(p)
    conflitos = []
    if not CJK_RE.search(p):
        for termo, esperado in glossario:
            if termo in z and esperado.lower() not in p.lower():
                conflitos.append({"termo": termo, "esperado": esperado})
                if len(conflitos) >= 5:
                    break
    proporcao = (len(p) / len(z)) if z else 0.0
    dado = nomes.get(nucleo)
    return {
        "tags_ok": tags_ok,
        "placeholders_ok": placeholders_ok,
        "numeros_ok": numeros_ok,
        "cjk_no_destino": bool(CJK_RE.search(p)),
        "proporcao_pt_zh": round(proporcao, 3),
        "tamanho_suspeito": bool(
            z and CJK_RE.search(z) and not CJK_RE.search(p)
            and (proporcao < 0.35 or proporcao > 4.0)
        ),
        "glossario_conflito": conflitos,
        "nome_no_glossario": (
            {"en": dado[0], "pt": dado[1], "categoria": dado[2]} if dado else None
        ),
        "veredito_mecanico": (
            "falha_estrutural" if not (tags_ok and numeros_ok and placeholders_ok)
            else "ok_mecanico"
        ),
        "limite": "sentido, naturalidade e ambientação exigem revisor humano",
    }


def tipo_revisao(classe: str, tipo_texto: str, zh: str,
                 nomes: dict[str, tuple[str, str, str]]) -> str:
    if classe == "pt_literal_suspeita":
        return "correcao_linguistica"
    if classe != "pt_provavel":
        return "fora_da_fila"
    nucleo = norm(TAG_RE.sub("", zh))
    if tipo_texto == "nome" or nucleo in nomes:
        return "decisao_de_nome"
    return "correcao_linguistica"


def recomendacao(classe: str, tipo_texto: str, zh: str, en: str, pt: str,
                 nomes: dict[str, tuple[str, str, str]]) -> dict:
    """Sugestão determinística; nunca é aprovação."""
    nucleo = norm(TAG_RE.sub("", zh))
    dado = nomes.get(nucleo)
    if classe == "pt_literal_suspeita":
        if dado and dado[1]:
            return {
                "acao": "substituir_por_glossario",
                "texto": dado[1],
                "base": "03_GLOSSARIO_NOMES.tsv",
                "confianca": "alta_mecanica",
            }
        if norm(en):
            return {
                "acao": "substituir_por_ingles_oficial",
                "texto": norm(en),
                "base": "ingles_oficial",
                "confianca": "media_mecanica",
            }
        return {
            "acao": "revisar_sem_proposta",
            "texto": None,
            "base": None,
            "confianca": "humana",
        }
    if tipo_revisao(classe, tipo_texto, zh, nomes) == "decisao_de_nome" and dado:
        opcoes = [{"rotulo": "manter texto atual", "texto": norm(pt)}]
        if dado[1] and norm(dado[1]) != norm(pt):
            opcoes.append({"rotulo": "adotar forma do glossário", "texto": dado[1]})
        return {
            "acao": "decidir_nome",
            "texto": None,
            "opcoes": opcoes,
            "base": "03_GLOSSARIO_NOMES.tsv",
            "confianca": "decisao_humana",
        }
    if classe == "pt_provavel":
        return {
            "acao": "manter_candidato_para_revisao",
            "texto": norm(pt),
            "base": "memoria_comunitaria",
            "confianca": "baixa_ate_revisao",
        }
    return {"acao": "revisar_sem_proposta", "texto": None, "base": None,
            "confianca": "humana"}


def consultar_publicas(conn: sqlite3.Connection) -> list[dict]:
    return [dict(r) for r in conn.execute(
        """SELECT tr.tabela, tr.entrada_id, e.zh, e.tc, e.en_oficial,
                  e.tipo_texto, e.contexto, tr.texto pt
           FROM traducoes tr
           JOIN fontes f ON f.id=tr.fonte_id
           JOIN entradas e ON e.tabela=tr.tabela AND e.id=tr.entrada_id
           WHERE f.tipo='publica' AND tr.hash_zh=e.hash_zh"""
    )]


def residuais_publicos(publicas: list[dict]) -> list[dict]:
    saida = []
    for r in publicas:
        zh, pt, tc = norm(r["zh"]), norm(r["pt"]), norm(r["tc"])
        if not zh or not CJK_RE.search(zh):
            continue
        if pt == zh:
            motivo = "igual_zh"
        elif tc and pt == tc:
            motivo = "igual_tc"
        elif CJK_RE.search(pt):
            motivo = "cjk_no_destino"
        else:
            continue
        item = dict(r)
        item["motivo"] = motivo
        item["cjk_spans"] = CJK_RE.findall(pt)[:12]
        saida.append(item)
    return saida


def _estado_aprovacao() -> dict:
    return {
        "estrutural": "nao_validado_neste_item",
        "linguistico": "pendente",
        "humano": "pendente",
        "integracao": "nao_autorizada",
        "jogo": "nao_testado",
    }


def _item_fila(fila_id: str, prioridade: str, revisao: str, tabela: str,
               entrada_id: str, zh: str, en: str, pt: str, contexto: str,
               tipo_texto: str, origem: str, classe: str | None,
               motivo: str, checks: dict, rec: dict,
               permite_reuso: bool | None = None,
               contextos_no_grupo: int | None = None) -> dict:
    justificativa = [motivo]
    if classe:
        justificativa.append(f"classe mecânica: {classe}")
    if not checks["tags_ok"]:
        justificativa.append("tags/variáveis não coincidem com o original")
    if not checks["placeholders_ok"]:
        justificativa.append("placeholders não coincidem com o original")
    if not checks["numeros_ok"]:
        justificativa.append("números não coincidem com o original")
    if checks["cjk_no_destino"]:
        justificativa.append("destino ainda contém caracteres chineses")
    if checks["glossario_conflito"]:
        justificativa.append(
            "termos do glossário sem a forma esperada: "
            + ", ".join(x["termo"] for x in checks["glossario_conflito"])
        )
    if checks["tamanho_suspeito"]:
        justificativa.append("proporção de tamanho fora da faixa de triagem")
    if permite_reuso is False:
        justificativa.append("mesmo original em contextos distintos; reuso bloqueado")
    return {
        "fila_id": fila_id,
        "prioridade": prioridade,
        "tipo_revisao": revisao,
        "tabela": tabela,
        "id": str(entrada_id),
        "contexto": contexto,
        "grupo_contexto": grupo_contexto(contexto, tipo_texto),
        "tipo_texto": tipo_texto,
        "origem": origem,
        "classe_mecanica": classe,
        "zh": zh,
        "en": en,
        "pt_atual": pt,
        "proposta": rec,
        "justificativa": justificativa,
        "permite_reuso": permite_reuso,
        "contextos_no_grupo": contextos_no_grupo,
        "verificacao_local": checks,
        "estado_aprovacao": _estado_aprovacao(),
        "elegivel_para_integracao": False,
    }


def preparar(conn: sqlite3.Connection, saida: Path,
             nomes_path: Path = NOMES_PADRAO,
             glossario_path: Path = GLOSSARIO_PADRAO) -> dict:
    nomes = carregar_nomes(nomes_path)
    glossario = carregar_glossario(glossario_path)
    recuperaveis = consultar_recuperaveis(conn)
    for r in recuperaveis:
        r["classe"], r["nota"] = classificar_traducao(
            r["zh"], r["en_oficial"], r["texto"], r["tipo_texto"], nomes
        )

    publicas = consultar_publicas(conn)
    residuais = residuais_publicos(publicas)

    fila: list[dict] = []
    for r in recuperaveis:
        if r["classe"] not in REVIEW_CLASSES:
            continue
        revisao = tipo_revisao(r["classe"], r["tipo_texto"], r["zh"], nomes)
        checks = checagens_locais(r["zh"], r["en_oficial"], r["texto"],
                                  nomes, glossario)
        rec = recomendacao(r["classe"], r["tipo_texto"], r["zh"],
                           r["en_oficial"], r["texto"], nomes)
        if revisao == "decisao_de_nome":
            prioridade = "P2_decisao_de_nome"
        elif r["classe"] == "pt_literal_suspeita":
            prioridade = "P1_correcao_linguistica"
        else:
            prioridade = "P2_verificar_termo"
        fila.append(_item_fila(
            "", prioridade, revisao, r["tabela"], r["entrada_id"],
            r["zh"], r["en_oficial"] or "", r["texto"], r["contexto"],
            r["tipo_texto"], "memoria_comunitaria", r["classe"],
            "entrada recuperável com sinal de PT-BR ou tradução literal",
            checks, rec, bool(r["permite_reuso"]), r["contextos_no_grupo"],
        ))

    for r in residuais:
        grupo = grupo_contexto(r["contexto"], r["tipo_texto"])
        checks = checagens_locais(r["zh"], r["en_oficial"], r["pt"],
                                  nomes, glossario)
        rec = {
            "acao": "traduzir_ou_congelar",
            "texto": None,
            "base": None,
            "confianca": "humana",
            "observacao": "resíduo real; decidir por contexto antes de traduzir",
        }
        if grupo in ("juridico", "roadmap", "tutorial_tecnico"):
            prioridade = "P2_residuo_ativo"
        elif grupo in ("historico", "notas_de_patch"):
            prioridade = "P3_residuo_historico"
        elif grupo == "questionario":
            prioridade = "P3_residuo_questionario"
        elif grupo == "credito_autor":
            prioridade = "P3_residuo_credito"
        else:
            prioridade = "P2_residuo_ativo"
        fila.append(_item_fila(
            "", prioridade, f"residuo_{grupo}", r["tabela"],
            r["entrada_id"], r["zh"], r["en_oficial"] or "", r["pt"],
            r["contexto"], r["tipo_texto"], "json_publico", None,
            f"resíduo público: {r['motivo']}", checks, rec,
        ))

    ordem = {"P1_correcao_linguistica": 0, "P2_verificar_termo": 1,
             "P2_decisao_de_nome": 2, "P2_residuo_ativo": 3,
             "P3_residuo_historico": 4, "P3_residuo_questionario": 5,
             "P3_residuo_credito": 6}
    fila.sort(key=lambda x: (ordem.get(x["prioridade"], 9),
                             x["tabela"], int(x["id"]) if x["id"].isdigit() else 0))
    for i, item in enumerate(fila, 1):
        item["fila_id"] = f"F9-{i:04d}"

    # Lotes futuros: 932 iguais ao inglês e 65 ainda em chinês.
    def lote(classe: str, filtro=None) -> list[dict]:
        itens = []
        for r in recuperaveis:
            if r["classe"] != classe:
                continue
            if filtro and not filtro(r):
                continue
            itens.append({
                "tabela": r["tabela"], "id": str(r["entrada_id"]),
                "contexto": r["contexto"], "tipo_texto": r["tipo_texto"],
                "zh": r["zh"], "en": r["en_oficial"] or "",
                "pt_atual": r["texto"],
                "permite_reuso": bool(r["permite_reuso"]),
                "contextos_no_grupo": r["contextos_no_grupo"],
            })
        return itens

    en = lote("igual_ingles_oficial")
    cjk = lote("cjk_nao_traduzido")
    en_prosa = [x for x in en if x["tipo_texto"] in PROSA]
    en_interface = [x for x in en if x["tipo_texto"] == "interface"]
    en_nomes = [x for x in en if x["tipo_texto"] in ("nome", "desconhecido")]
    cjk_patch = [x for x in cjk if (x["contexto"] or "").endswith(":startGameTipDesc")]
    cjk_outros = [x for x in cjk if x not in cjk_patch]

    def resumo_lote(itens: list[dict], natureza: str) -> dict:
        return {
            "natureza": natureza,
            "entradas": len(itens),
            "zh_unicos": len({norm(x["zh"]) for x in itens}),
            "tipos": dict(Counter(x["tipo_texto"] for x in itens)),
            "contextos": dict(Counter(x["contexto"] for x in itens)),
            "itens": itens,
        }

    lotes_futuros = {
        "governanca": {
            "nao_integrar": True,
            "aprovacao_automatica": False,
            "observacao": "listas para tradução futura; nenhum texto foi traduzido",
        },
        "lote_932_igual_ingles": {
            "total": len(en),
            "sub_lotes": {
                "prosa": resumo_lote(
                    en_prosa, "prosa e conteúdo funcional; prioridade alta"
                ),
                "interface": resumo_lote(
                    en_interface, "rótulos de interface; revisar antes de traduzir"
                ),
                "nomes_e_desconhecidos": resumo_lote(
                    en_nomes,
                    "nomes próprios; decidir política de nomes antes de traduzir",
                ),
            },
        },
        "lote_65_cjk": {
            "total": len(cjk),
            "sub_lotes": {
                "notas_de_patch": resumo_lote(
                    cjk_patch, "notas históricas; menor prioridade e possível congelamento"
                ),
                "outros": resumo_lote(
                    cjk_outros, "texto isolado; revisar contexto antes de traduzir"
                ),
            },
        },
        "fora_dos_lotes_de_prosa": {
            "nomes_confirmados_no_glossario": sum(
                1 for r in recuperaveis if r["classe"] == "nome_glossario_igual_en"
            ),
            "nomes_latim_sem_confirmacao": sum(
                1 for r in recuperaveis if r["classe"] == "nome_latim"
            ),
            "latim_outro": sum(1 for r in recuperaveis if r["classe"] == "latim_outro"),
            "rotulos_curtos": sum(1 for r in recuperaveis if r["classe"] == "rotulo_curto"),
            "observacao": "decisão de política de nomes; não são prosa para tradução em massa",
        },
    }

    # Terminologia: ocorrências por termo e por grupo de contexto.
    termos = []
    for termo, esperado in glossario:
        ocorrencias = [r for r in publicas if termo in norm(r["zh"])]
        if not ocorrencias:
            continue
        divergentes = [r for r in ocorrencias if esperado.lower() not in norm(r["pt"]).lower()]
        if not divergentes:
            continue
        grupos: dict[str, dict] = {}
        exatos: dict[str, dict] = {}
        for r in ocorrencias:
            grupo = grupo_contexto(r["contexto"], r["tipo_texto"])
            g = grupos.setdefault(grupo, {"total": 0, "divergentes": 0, "amostras": []})
            g["total"] += 1
            e = exatos.setdefault(r["contexto"], {"total": 0, "divergentes": 0})
            e["total"] += 1
            if r in divergentes:
                g["divergentes"] += 1
                e["divergentes"] += 1
                if len(g["amostras"]) < 5:
                    g["amostras"].append({
                        "tabela": r["tabela"], "id": str(r["entrada_id"]),
                        "contexto": r["contexto"], "tipo_texto": r["tipo_texto"],
                        "pt": norm(r["pt"])[:160],
                    })
        termos.append({
            "termo": termo,
            "esperado": esperado,
            "total_com_termo": len(ocorrencias),
            "total_divergente": len(divergentes),
            "por_grupo": grupos,
            "por_contexto_exato": dict(sorted(
                exatos.items(), key=lambda kv: -kv[1]["divergentes"]
            )),
            "acao": "revisar_por_contexto_sem_substituicao_global",
        })
    termos.sort(key=lambda x: -x["total_divergente"])

    # Resumo das checagens mecânicas feitas na fila.
    verificacao = Counter()
    for item in fila:
        c = item["verificacao_local"]
        verificacao["tags_falha"] += 0 if c["tags_ok"] else 1
        verificacao["placeholders_falha"] += 0 if c["placeholders_ok"] else 1
        verificacao["numeros_falha"] += 0 if c["numeros_ok"] else 1
        verificacao["cjk_destino"] += 1 if c["cjk_no_destino"] else 0
        verificacao["tamanho_suspeito"] += 1 if c["tamanho_suspeito"] else 0
        verificacao["glossario_conflito"] += 1 if c["glossario_conflito"] else 0
        verificacao["ok_mecanico"] += 1 if c["veredito_mecanico"] == "ok_mecanico" else 0

    # Sobreposições e duplicidades.
    by_classe: dict[str, list[dict]] = defaultdict(list)
    for r in recuperaveis:
        by_classe[r["classe"]].append(r)
    review = [r for r in recuperaveis if r["classe"] in REVIEW_CLASSES]
    ids_review = {(r["tabela"], str(r["entrada_id"])) for r in review}
    ids_res = {(r["tabela"], str(r["entrada_id"])) for r in residuais}
    zh_review = {norm(r["zh"]) for r in review}
    zh_res = {norm(r["zh"]) for r in residuais}
    avisos = [(r["tabela"], str(r["entrada_id"]), r["nivel"], r["motivo"])
              for r in conn.execute(
                  "SELECT tabela, entrada_id, nivel, motivo FROM fila_avisos"
              )]
    excecoes = [x for x in avisos if x[2] == "excecao"]
    avisos_comuns = [x for x in avisos if x[2] != "excecao"]

    def contar_ids_em(filtro) -> int:
        return sum(1 for a in avisos_comuns if filtro(a))

    grupos_repetidos = []
    for classe, itens in by_classe.items():
        if classe not in REVIEW_CLASSES:
            continue
        grupos: dict[str, list[dict]] = defaultdict(list)
        for r in itens:
            grupos[norm(r["zh"])].append(r)
        for zh, grupo in grupos.items():
            if len(grupo) > 1:
                grupos_repetidos.append({
                    "classe": classe, "zh": zh, "entradas": len(grupo),
                    "ids": [str(x["entrada_id"]) for x in grupo],
                    "pt_distintos": sorted({norm(x["texto"]) for x in grupo}),
                })

    sobreposicoes = {
        "por_id": {
            "review_x_residual": len(ids_review & ids_res),
            "review_x_932": len(ids_review & {(r["tabela"], str(r["entrada_id"])) for r in by_classe["igual_ingles_oficial"]}),
            "review_x_65": len(ids_review & {(r["tabela"], str(r["entrada_id"])) for r in by_classe["cjk_nao_traduzido"]}),
            "residual_x_932": len(ids_res & {(r["tabela"], str(r["entrada_id"])) for r in by_classe["igual_ingles_oficial"]}),
            "residual_x_65": len(ids_res & {(r["tabela"], str(r["entrada_id"])) for r in by_classe["cjk_nao_traduzido"]}),
            "932_x_65": len({(r["tabela"], str(r["entrada_id"])) for r in by_classe["igual_ingles_oficial"]} & {(r["tabela"], str(r["entrada_id"])) for r in by_classe["cjk_nao_traduzido"]}),
        },
        "por_zh": {
            "review_unicos": len(zh_review),
            "residual_unicos": len(zh_res),
            "review_x_residual": len(zh_review & zh_res),
            "residual_x_932": len(zh_res & {norm(r["zh"]) for r in by_classe["igual_ingles_oficial"]}),
            "residual_x_65": len(zh_res & {norm(r["zh"]) for r in by_classe["cjk_nao_traduzido"]}),
            "932_x_65": len({norm(r["zh"]) for r in by_classe["igual_ingles_oficial"]} & {norm(r["zh"]) for r in by_classe["cjk_nao_traduzido"]}),
        },
        "avisos": {
            "total": len(avisos_comuns),
            "review": contar_ids_em(lambda a: (a[0], a[1]) in ids_review),
            "residual": contar_ids_em(lambda a: (a[0], a[1]) in ids_res),
            "cjk_65": contar_ids_em(lambda a: (a[0], a[1]) in {(r["tabela"], str(r["entrada_id"])) for r in by_classe["cjk_nao_traduzido"]}),
            "motivos": dict(Counter(a[3] for a in avisos_comuns)),
        },
        "excecoes_preservadas": [
            {"tabela": a[0], "id": a[1], "motivo": a[3]} for a in excecoes
        ],
        "grupos_repetidos_na_fila": grupos_repetidos,
    }

    def grupos_do_lote(itens: list[dict], limite: int = 10) -> list[dict]:
        grupos: dict[str, list[dict]] = defaultdict(list)
        for r in itens:
            grupos[norm(r["zh"])].append(r)
        top = sorted(
            ((zh, g) for zh, g in grupos.items() if len(g) > 1),
            key=lambda kv: -len(kv[1]),
        )[:limite]
        return [{
            "zh": zh,
            "entradas": len(g),
            "ids": [str(x["entrada_id"]) for x in g],
            "pt_distintos": sorted({norm(x["texto"]) for x in g}),
        } for zh, g in top]

    sobreposicoes["duplicidade"] = {
        "review": {
            "entradas": len(review),
            "zh_unicos": len(zh_review),
            "ids_que_repetem_original": len(review) - len(zh_review),
        },
        "residual": {
            "entradas": len(residuais),
            "zh_unicos": len(zh_res),
            "ids_que_repetem_original": len(residuais) - len(zh_res),
        },
        "igual_ingles_932": {
            "entradas": len(by_classe["igual_ingles_oficial"]),
            "zh_unicos": len({norm(r["zh"]) for r in by_classe["igual_ingles_oficial"]}),
            "ids_que_repetem_original": len(by_classe["igual_ingles_oficial"]) - len({norm(r["zh"]) for r in by_classe["igual_ingles_oficial"]}),
        },
        "cjk_65": {
            "entradas": len(by_classe["cjk_nao_traduzido"]),
            "zh_unicos": len({norm(r["zh"]) for r in by_classe["cjk_nao_traduzido"]}),
            "ids_que_repetem_original": 0,
        },
        "top_repetidos_932": grupos_do_lote(by_classe["igual_ingles_oficial"]),
    }

    prioridades = Counter(x["prioridade"] for x in fila)
    revisoes = Counter(x["tipo_revisao"] for x in fila)
    resumo = {
        "etapa": 9,
        "nao_integrar": True,
        "aprovacao_automatica": False,
        "fila_revisao": {
            "itens": len(fila),
            "zh_unicos": len({norm(x["zh"]) for x in fila}),
            "por_prioridade": dict(prioridades),
            "zh_unicos_por_prioridade": {
                k: len({norm(x["zh"]) for x in fila if x["prioridade"] == k})
                for k in sorted(prioridades)
            },
            "por_tipo_revisao": dict(revisoes),
            "pt_provavel": len(by_classe["pt_provavel"]),
            "literais_suspeitos": len(by_classe["pt_literal_suspeita"]),
            "residuais": len(residuais),
        },
        "lotes_futuros": {
            "igual_ingles": len(en),
            "igual_ingles_zh_unicos": len({norm(x["zh"]) for x in en}),
            "cjk": len(cjk),
            "cjk_zh_unicos": len({norm(x["zh"]) for x in cjk}),
        },
        "terminologia_divergente": len(termos),
        "verificacao_local_resumo": dict(verificacao),
        "sobreposicoes": sobreposicoes,
        "governanca": {
            "estrutural": "ver validacao.json",
            "linguistico": "pendente de revisor humano",
            "humano": "pendente",
            "integracao": "nao_autorizada",
            "jogo": "nao_testado",
        },
        "decisoes_pendentes": [
            "política de nomes: manter tradução semântica ou adotar forma do glossário",
            "tratamento das notas de patch históricas",
            "prioridade do questionário de hardware (wenjuan)",
            "revisão jurídica de mod_tiaokuan",
            "autorização para tradução por modelo externo ou revisor humano",
        ],
    }

    # Validação interna da fila.
    problemas = []
    vistos = set()
    for item in fila:
        chave = (item["tabela"], item["id"])
        if chave in vistos:
            problemas.append({"tipo": "duplicado", "tabela": item["tabela"],
                              "id": item["id"]})
        vistos.add(chave)
        linha = conn.execute(
            "SELECT zh, en_oficial FROM entradas WHERE tabela=? AND id=?",
            (item["tabela"], item["id"]),
        ).fetchone()
        if linha is None:
            problemas.append({"tipo": "id_inexistente", "tabela": item["tabela"],
                              "id": item["id"]})
        else:
            if norm(linha["zh"]) != norm(item["zh"]):
                problemas.append({"tipo": "zh_divergente", "tabela": item["tabela"],
                                  "id": item["id"]})
    validacao = {
        "ok": not problemas,
        "problemas": problemas,
        "itens_na_fila": len(fila),
        "itens_unicos": len(vistos),
        "excecoes_preservadas": len(excecoes),
        "avisos_preservados": len(avisos_comuns),
        "json_publico_alterado": False,
        "observacao": "validação de referência e unicidade; não é aprovação linguística",
    }

    json_write(saida / "fila-revisao.json", {
        "versao": 1,
        "lote": "etapa9-fila-revisao",
        "governanca": resumo["governanca"],
        "itens": fila,
    })
    json_write(saida / "lotes-futuros.json", lotes_futuros)
    json_write(saida / "terminologia-contexto.json", {
        "termos": termos,
        "observacao": "sem substituição global; cada grupo de contexto exige decisão própria",
    })
    json_write(saida / "sobreposicoes.json", sobreposicoes)
    json_write(saida / "resumo.json", resumo)
    json_write(saida / "validacao.json", validacao)

    cabecalho = [
        "fila_id", "prioridade", "tipo_revisao", "tabela", "id", "contexto",
        "tipo_texto", "origem", "classe_mecanica", "zh", "en", "pt_atual",
        "recomendacao_acao", "recomendacao_texto", "justificativa",
        "estado_estrutural", "estado_linguistico", "estado_humano",
        "estado_integracao", "estado_jogo",
    ]
    with (saida / "fila-revisao.tsv").open("w", encoding="utf-8-sig",
                                           newline="") as fh:
        writer = csv.writer(fh, delimiter="\t")
        writer.writerow(cabecalho)
        for x in fila:
            writer.writerow([
                x["fila_id"], x["prioridade"], x["tipo_revisao"], x["tabela"],
                x["id"], x["contexto"], x["tipo_texto"], x["origem"],
                x["classe_mecanica"] or "", x["zh"], x["en"], x["pt_atual"],
                x["proposta"].get("acao", ""),
                (x["proposta"].get("texto") or "") + (
                    " | opções: " + " / ".join(
                        f"{o['rotulo']}: {o['texto']}"
                        for o in x["proposta"].get("opcoes", [])
                    ) if x["proposta"].get("opcoes") else ""
                ),
                "; ".join(x["justificativa"]),
                x["estado_aprovacao"]["estrutural"],
                x["estado_aprovacao"]["linguistico"],
                x["estado_aprovacao"]["humano"],
                x["estado_aprovacao"]["integracao"],
                x["estado_aprovacao"]["jogo"],
            ])
    return resumo


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("preparar")
    p.add_argument("--db", type=Path, required=True)
    p.add_argument("--nomes", type=Path, default=NOMES_PADRAO)
    p.add_argument("--glossario", type=Path, default=GLOSSARIO_PADRAO)
    p.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args(argv)
    conn = db(args.db)
    try:
        resumo = preparar(conn, args.saida, args.nomes, args.glossario)
    finally:
        conn.close()
    print(json.dumps(resumo, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Memória de tradução e triagem determinística do TraduTale.

O banco fica fora do Git. O módulo não traduz, não chama modelo e não altera
os JSON públicos: apenas importa origens, preserva histórico e classifica.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

TABELAS = ("LocalText", "RoleLogLocal", "BattleSkillPrefixName")
ESTADOS_FONTE = {
    "publica": "publica",
    "comunitaria": "comunitaria",
    "historico": "historico",
    "runtime": "runtime",
}
CATEGORIAS = (
    "necessita_traducao",
    "nao_necessita",
    "recuperavel",
    "tecnico",
    "nome_proprio",
    "ambiguo",
    "investigar",
)

TAG_RE = re.compile(r"\{[^{}]*\}|&[^&]*&|\$[^$]*\$|<[^<>]*>")
NUM_RE = re.compile(r"[\d\s.,:;%+\-*/()\[\]<>|_=#@!?~`'\"\\]*")
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
TECH_RE = re.compile(
    r"(?:[A-Za-z]:\\|https?://|www\.|%[sd]|\\n|\b[A-Za-z_][A-Za-z0-9_]*\.(?:json|txt|png|jpg|xml|csv|dll)\b)",
    re.I,
)
LONG_RE = re.compile(r"\{[^{}]*\}")


def agora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFC", texto or "")
    return texto.replace("\r\n", "\n").replace("\r", "\n")


def hash_texto(texto: str) -> str:
    return hashlib.sha256(normalizar(texto).encode("utf-8")).hexdigest()


def hash_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as fh:
        for bloco in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(bloco)
    return h.hexdigest()


def chave_linha(tabela: str, row: dict) -> str:
    return str(row.get("key") or row.get("keyID") or row.get("index") or "")


def contexto_linha(tabela: str, row: dict) -> str:
    chave = chave_linha(tabela, row)
    if not chave:
        return f"{tabela}:sem_chave"
    if tabela == "LocalText":
        base = re.sub(r"\d+$", "", chave).strip("_") or chave
    elif tabela == "RoleLogLocal":
        m = re.match(r"[A-Za-z_]+", chave)
        base = (m.group(0) if m else chave).strip("_") or chave
    else:
        base = tabela
    return f"{tabela}:{base}"


def tipo_texto(tabela: str, row: dict) -> str:
    chave = chave_linha(tabela, row).lower()
    for marca, tipo in (
        ("drama", "dialogo"),
        ("dialog", "dialogo"),
        ("talk", "dialogo"),
        ("skill", "habilidade"),
        ("ability", "habilidade"),
        ("item", "item"),
        ("prop", "item"),
        ("task", "missao"),
        ("mission", "missao"),
        ("name", "nome"),
        ("title", "nome"),
        ("common", "interface"),
        ("tip", "interface"),
        ("desc", "interface"),
        ("ui", "interface"),
    ):
        if marca in chave:
            return tipo
    return "desconhecido"


def texto_fonte(tabela: str, row: dict) -> str:
    if tabela == "BattleSkillPrefixName":
        return normalizar(row.get("text") or "")
    return normalizar(row.get("ch") or "")


def texto_traducao(row: dict) -> str:
    return normalizar(row.get("en") or "")


def sem_cjk(texto: str) -> bool:
    return not CJK_RE.search(texto or "")


def so_placeholder(texto: str) -> bool:
    return TAG_RE.sub("", texto or "").strip() == ""


def so_numerico(texto: str) -> bool:
    resto = TAG_RE.sub("", texto or "").strip()
    return bool(resto) and NUM_RE.fullmatch(resto) is not None


def carregar_json(caminho: Path):
    with caminho.open("r", encoding="utf-8-sig") as fh:
        return json.load(fh)


def conectar(db: Path) -> sqlite3.Connection:
    db.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db), timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn


ESQUEMA = """
CREATE TABLE IF NOT EXISTS meta (
    chave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS fontes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('original','publica','comunitaria','historico','runtime')),
    caminho TEXT NOT NULL,
    data_ref TEXT,
    sha256 TEXT NOT NULL,
    linhas INTEGER NOT NULL DEFAULT 0,
    importado_em TEXT NOT NULL,
    UNIQUE (nome, sha256)
);
CREATE TABLE IF NOT EXISTS entradas (
    tabela TEXT NOT NULL,
    id TEXT NOT NULL,
    chave TEXT,
    contexto TEXT NOT NULL,
    tipo_texto TEXT NOT NULL DEFAULT 'desconhecido',
    zh TEXT NOT NULL,
    tc TEXT,
    en_oficial TEXT,
    hash_zh TEXT NOT NULL,
    origem TEXT NOT NULL,
    orfa INTEGER NOT NULL DEFAULT 0,
    criado_em TEXT NOT NULL,
    atualizado_em TEXT NOT NULL,
    PRIMARY KEY (tabela, id)
);
CREATE TABLE IF NOT EXISTS traducoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tabela TEXT NOT NULL,
    entrada_id TEXT NOT NULL,
    fonte_id INTEGER NOT NULL REFERENCES fontes(id),
    texto TEXT NOT NULL,
    estado TEXT NOT NULL CHECK (estado IN ('publica','comunitaria','historico','runtime')),
    hash_zh TEXT NOT NULL,
    criado_em TEXT NOT NULL,
    UNIQUE (tabela, entrada_id, fonte_id, texto),
    FOREIGN KEY (tabela, entrada_id) REFERENCES entradas(tabela, id)
);
CREATE INDEX IF NOT EXISTS ix_traducoes_entrada ON traducoes(tabela, entrada_id);
CREATE INDEX IF NOT EXISTS ix_traducoes_hash ON traducoes(hash_zh);
CREATE TABLE IF NOT EXISTS aprovacoes (
    tabela TEXT NOT NULL,
    entrada_id TEXT NOT NULL,
    texto TEXT NOT NULL,
    hash_zh TEXT NOT NULL,
    aprovado_por TEXT NOT NULL,
    aprovado_em TEXT NOT NULL,
    PRIMARY KEY (tabela, entrada_id),
    FOREIGN KEY (tabela, entrada_id) REFERENCES entradas(tabela, id)
);
CREATE TABLE IF NOT EXISTS historico_aprovacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tabela TEXT NOT NULL,
    entrada_id TEXT NOT NULL,
    texto_anterior TEXT NOT NULL,
    hash_anterior TEXT NOT NULL,
    texto_novo TEXT NOT NULL,
    hash_novo TEXT NOT NULL,
    alterado_por TEXT NOT NULL,
    alterado_em TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS alteracoes_originais (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tabela TEXT NOT NULL,
    entrada_id TEXT NOT NULL,
    zh_anterior TEXT,
    zh_novo TEXT,
    hash_anterior TEXT NOT NULL,
    hash_novo TEXT NOT NULL,
    fonte_id INTEGER REFERENCES fontes(id),
    detectado_em TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS triagem (
    tabela TEXT NOT NULL,
    entrada_id TEXT NOT NULL,
    categoria TEXT NOT NULL CHECK (categoria IN (
        'necessita_traducao','nao_necessita','recuperavel','tecnico',
        'nome_proprio','ambiguo','investigar')),
    tipo_texto TEXT,
    regra TEXT NOT NULL,
    evidencia TEXT,
    confianca REAL NOT NULL,
    revisao TEXT NOT NULL DEFAULT 'pendente',
    atualizado_em TEXT NOT NULL,
    PRIMARY KEY (tabela, entrada_id),
    FOREIGN KEY (tabela, entrada_id) REFERENCES entradas(tabela, id)
);
CREATE TABLE IF NOT EXISTS fila_avisos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT NOT NULL,
    nivel TEXT NOT NULL,
    tabela TEXT,
    entrada_id TEXT,
    motivo TEXT,
    origem TEXT,
    detalhe TEXT,
    status TEXT NOT NULL DEFAULT 'aberto',
    UNIQUE (tipo, tabela, entrada_id, motivo)
);
CREATE TABLE IF NOT EXISTS execucao (
    etapa TEXT PRIMARY KEY,
    fonte TEXT,
    ultimo_indice INTEGER NOT NULL DEFAULT 0,
    ultimo_id TEXT,
    estado TEXT NOT NULL DEFAULT 'pendente',
    atualizado_em TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reaproveitamento (
    tabela TEXT NOT NULL,
    entrada_id TEXT NOT NULL,
    grupo TEXT NOT NULL,
    contexto TEXT NOT NULL,
    contextos_no_grupo INTEGER NOT NULL,
    permite_reuso INTEGER NOT NULL,
    motivo TEXT,
    PRIMARY KEY (tabela, entrada_id),
    FOREIGN KEY (tabela, entrada_id) REFERENCES entradas(tabela, id)
);
CREATE TABLE IF NOT EXISTS memoria_textual (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fonte_id INTEGER NOT NULL REFERENCES fontes(id),
    tipo TEXT NOT NULL DEFAULT 'exato',
    origem_texto TEXT NOT NULL,
    texto_pt TEXT NOT NULL,
    hash_origem TEXT NOT NULL,
    criado_em TEXT NOT NULL,
    UNIQUE (fonte_id, tipo, hash_origem, texto_pt)
);
CREATE TRIGGER IF NOT EXISTS trg_traducao_aprovada_update
BEFORE UPDATE ON traducoes
WHEN NEW.texto <> OLD.texto
 AND EXISTS (SELECT 1 FROM aprovacoes a
             WHERE a.tabela = OLD.tabela AND a.entrada_id = OLD.entrada_id)
BEGIN
    SELECT RAISE(ABORT, 'Tradução aprovada protegida contra sobrescrita');
END;
CREATE TRIGGER IF NOT EXISTS trg_traducao_aprovada_delete
BEFORE DELETE ON traducoes
WHEN EXISTS (SELECT 1 FROM aprovacoes a
             WHERE a.tabela = OLD.tabela AND a.entrada_id = OLD.entrada_id)
BEGIN
    SELECT RAISE(ABORT, 'Tradução aprovada protegida contra remoção');
END;
CREATE TRIGGER IF NOT EXISTS trg_aprovacao_historico
AFTER UPDATE ON aprovacoes
BEGIN
    INSERT INTO historico_aprovacoes (
        tabela, entrada_id, texto_anterior, hash_anterior,
        texto_novo, hash_novo, alterado_por, alterado_em)
    VALUES (
        OLD.tabela, OLD.entrada_id, OLD.texto, OLD.hash_zh,
        NEW.texto, NEW.hash_zh, NEW.aprovado_por, NEW.aprovado_em);
END;
"""


def criar_esquema(conn: sqlite3.Connection) -> None:
    conn.executescript(ESQUEMA)
    conn.execute(
        "INSERT OR IGNORE INTO meta(chave, valor) VALUES ('versao', '1')"
    )
    conn.commit()


def registrar_fonte(conn: sqlite3.Connection, fonte: dict, sha256: str, linhas: int) -> int:
    conn.execute(
        """INSERT INTO fontes(nome, tipo, caminho, data_ref, sha256, linhas, importado_em)
           VALUES (?,?,?,?,?,?,?)
           ON CONFLICT(nome, sha256) DO UPDATE SET
             linhas=excluded.linhas, importado_em=excluded.importado_em""",
        (
            fonte["nome"],
            fonte["tipo"],
            str(fonte["caminho"]),
            fonte.get("data"),
            sha256,
            linhas,
            agora(),
        ),
    )
    return conn.execute(
        "SELECT id FROM fontes WHERE nome=? AND sha256=?", (fonte["nome"], sha256)
    ).fetchone()["id"]


def upsert_entrada(conn: sqlite3.Connection, tabela: str, row: dict, origem: str,
                   fonte_id: int) -> str:
    ident = str(row.get("id") or "")
    zh = texto_fonte(tabela, row)
    tc = normalizar(row.get("tc") or "")
    en = normalizar(row.get("en") or "")
    h = hash_texto(zh)
    atual = conn.execute(
        "SELECT zh, hash_zh FROM entradas WHERE tabela=? AND id=?", (tabela, ident)
    ).fetchone()
    if atual is None:
        conn.execute(
            """INSERT INTO entradas
               (tabela,id,chave,contexto,tipo_texto,zh,tc,en_oficial,hash_zh,
                origem,orfa,criado_em,atualizado_em)
               VALUES (?,?,?,?,?,?,?,?,?,?,0,?,?)""",
            (
                tabela, ident, chave_linha(tabela, row), contexto_linha(tabela, row),
                tipo_texto(tabela, row), zh, tc, en, h, origem, agora(), agora(),
            ),
        )
        return h
    if atual["hash_zh"] != h:
        conn.execute(
            """INSERT INTO alteracoes_originais
               (tabela,entrada_id,zh_anterior,zh_novo,hash_anterior,hash_novo,
                fonte_id,detectado_em)
               VALUES (?,?,?,?,?,?,?,?)""",
            (tabela, ident, atual["zh"], zh, atual["hash_zh"], h, fonte_id, agora()),
        )
        conn.execute(
            """UPDATE entradas SET zh=?, tc=?, en_oficial=?, hash_zh=?,
               contexto=?, tipo_texto=?, atualizado_em=? WHERE tabela=? AND id=?""",
            (
                zh, tc, en, h, contexto_linha(tabela, row), tipo_texto(tabela, row),
                agora(), tabela, ident,
            ),
        )
    return h


def registrar_traducao(conn: sqlite3.Connection, tabela: str, ident: str,
                       texto: str, estado: str, fonte_id: int, hash_zh: str) -> bool:
    if not texto.strip():
        return False
    cur = conn.execute(
        """INSERT OR IGNORE INTO traducoes
           (tabela,entrada_id,fonte_id,texto,estado,hash_zh,criado_em)
           VALUES (?,?,?,?,?,?,?)""",
        (tabela, ident, fonte_id, texto, estado, hash_zh, agora()),
    )
    return cur.rowcount > 0


def importar_tabela(conn: sqlite3.Connection, fonte: dict, tabela: str,
                    limite: int | None, consumidos: list[int]) -> dict:
    caminho = Path(fonte["caminho"]) / f"{tabela}.json"
    if not caminho.exists():
        return {"tabela": tabela, "linhas": 0, "traducoes": 0, "ignorada": True}
    sha = hash_arquivo(caminho)
    dados = carregar_json(caminho)
    if not isinstance(dados, list):
        raise ValueError(f"{caminho}: esperava lista")
    fonte_id = registrar_fonte(conn, fonte, sha, len(dados))
    etapa = f"importar:{fonte['nome']}:{sha[:12]}:{tabela}"
    estado = conn.execute(
        "SELECT ultimo_indice, estado FROM execucao WHERE etapa=?", (etapa,)
    ).fetchone()
    inicio = 0
    if estado and estado["estado"] == "em_andamento":
        inicio = estado["ultimo_indice"]
    elif estado and estado["estado"] == "concluido":
        return {"tabela": tabela, "linhas": 0, "traducoes": 0, "retomada": "concluida"}

    traducoes = 0
    indice = inicio
    for indice in range(inicio, len(dados)):
        row = dados[indice]
        if not isinstance(row, dict):
            continue
        ident = str(row.get("id") or "")
        if not ident:
            continue
        h = upsert_entrada(conn, tabela, row, fonte["nome"], fonte_id)
        if fonte["tipo"] != "original":
            if registrar_traducao(
                conn, tabela, ident, texto_traducao(row),
                ESTADOS_FONTE[fonte["tipo"]], fonte_id, h,
            ):
                traducoes += 1
        consumidos[0] += 1
        if consumidos[0] % 500 == 0:
            conn.execute(
                """INSERT INTO execucao(etapa,fonte,ultimo_indice,ultimo_id,estado,atualizado_em)
                   VALUES (?,?,?,?,?,?)
                   ON CONFLICT(etapa) DO UPDATE SET
                     ultimo_indice=excluded.ultimo_indice,
                     ultimo_id=excluded.ultimo_id,
                     estado=excluded.estado,
                     atualizado_em=excluded.atualizado_em""",
                (etapa, fonte["nome"], indice + 1, ident, "em_andamento", agora()),
            )
            conn.commit()
        if limite is not None and consumidos[0] >= limite:
            conn.execute(
                """INSERT INTO execucao(etapa,fonte,ultimo_indice,ultimo_id,estado,atualizado_em)
                   VALUES (?,?,?,?,?,?)
                   ON CONFLICT(etapa) DO UPDATE SET
                     ultimo_indice=excluded.ultimo_indice,
                     ultimo_id=excluded.ultimo_id,
                     estado=excluded.estado,
                     atualizado_em=excluded.atualizado_em""",
                (etapa, fonte["nome"], indice + 1, ident, "em_andamento", agora()),
            )
            conn.commit()
            return {"tabela": tabela, "linhas": indice + 1 - inicio,
                    "traducoes": traducoes, "interrompida": True}
    conn.execute(
        """INSERT INTO execucao(etapa,fonte,ultimo_indice,ultimo_id,estado,atualizado_em)
           VALUES (?,?,?,?,?,?)
           ON CONFLICT(etapa) DO UPDATE SET
             ultimo_indice=excluded.ultimo_indice,
             ultimo_id=excluded.ultimo_id,
             estado=excluded.estado,
             atualizado_em=excluded.atualizado_em""",
        (etapa, fonte["nome"], len(dados), "", "concluido", agora()),
    )
    conn.commit()
    return {"tabela": tabela, "linhas": len(dados) - inicio, "traducoes": traducoes}


def importar_runtime(conn: sqlite3.Connection, fonte: dict, limite: int | None,
                     consumidos: list[int]) -> dict:
    inseridos = 0
    for arquivo in sorted(Path(fonte["caminho"]).glob("*.txt")):
        if arquivo.name.startswith("_"):
            continue
        sha = hash_arquivo(arquivo)
        fonte_id = registrar_fonte(conn, fonte, sha, 0)
        for linha in arquivo.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            linha = linha.strip()
            if not linha or linha.startswith("//") or "=" not in linha:
                continue
            esquerda, direita = linha.split("=", 1)
            tipo = "exato"
            if esquerda.startswith('r:"') and esquerda.endswith('"'):
                esquerda = esquerda[3:-1]
                tipo = "regex"
            if not esquerda.strip() or not direita.strip() or esquerda == direita:
                continue
            cur = conn.execute(
                """INSERT OR IGNORE INTO memoria_textual
                   (fonte_id,tipo,origem_texto,texto_pt,hash_origem,criado_em)
                   VALUES (?,?,?,?,?,?)""",
                (fonte_id, tipo, esquerda, direita, hash_texto(esquerda), agora()),
            )
            if cur.rowcount > 0:
                inseridos += 1
            consumidos[0] += 1
            if consumidos[0] % 2000 == 0:
                conn.commit()
            if limite is not None and consumidos[0] >= limite:
                conn.commit()
                return {"arquivo": arquivo.name, "inseridos": inseridos, "interrompida": True}
        conn.commit()
    return {"arquivo": "runtime", "inseridos": inseridos}


def importar(conn: sqlite3.Connection, fontes: list[dict], limite: int | None = None) -> dict:
    consumidos = [0]
    resumo = []
    for fonte in fontes:
        if fonte["tipo"] == "runtime":
            resumo.append({"fonte": fonte["nome"], **importar_runtime(conn, fonte, limite, consumidos)})
            continue
        for tabela in TABELAS:
            if limite is not None and consumidos[0] >= limite:
                break
            resumo.append({
                "fonte": fonte["nome"],
                **importar_tabela(conn, fonte, tabela, limite, consumidos),
            })
        if limite is not None and consumidos[0] >= limite:
            break
    return {"consumidos": consumidos[0], "fontes": resumo}


def carregar_nomes(caminho: Path) -> set[str]:
    nomes = set()
    if not caminho.exists():
        return nomes
    linhas = caminho.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    for linha in linhas[1:]:
        partes = linha.split("\t")
        if len(partes) >= 2 and partes[1].strip():
            nomes.add(partes[1].strip())
    return nomes


def ids_publicos(conn: sqlite3.Connection) -> dict[str, set[str]]:
    resultado = {t: set() for t in TABELAS}
    for row in conn.execute(
        """SELECT DISTINCT t.tabela, t.entrada_id
           FROM traducoes t JOIN fontes f ON f.id=t.fonte_id
           WHERE f.tipo='publica'"""
    ):
        resultado.setdefault(row["tabela"], set()).add(row["entrada_id"])
    return resultado


def construir_grupos(conn: sqlite3.Connection) -> tuple[dict, dict]:
    validos = defaultdict(set)
    contextos = defaultdict(set)
    for row in conn.execute(
        """SELECT e.hash_zh, e.contexto, t.texto
           FROM traducoes t JOIN entradas e
             ON e.tabela=t.tabela AND e.id=t.entrada_id
           WHERE t.hash_zh = e.hash_zh"""
    ):
        validos[row["hash_zh"]].add(row["texto"])
        contextos[row["hash_zh"]].add(row["contexto"])
    return validos, contextos


def classificar(entrada: sqlite3.Row, validos: dict, contextos: dict,
                nomes: set[str], tem_traducao_desatualizada: bool,
                tem_traducao: bool, tem_valida_propria: bool,
                traducoes_proprias: list[str]) -> tuple[str, str, str, float, str]:
    """Devolve (categoria, tipo_texto, regra, confianca, evidencia)."""
    zh = entrada["zh"] or ""
    h = entrada["hash_zh"]
    tipo = entrada["tipo_texto"] or "desconhecido"
    if so_placeholder(zh):
        return ("nao_necessita", tipo, "placeholder_puro", 0.95, "somente tags/variáveis")
    if so_numerico(zh):
        return ("nao_necessita", "numerico", "numerico_puro", 0.95, "sem conteúdo textual")
    if sem_cjk(zh):
        return ("nao_necessita", tipo, "sem_cjk", 0.90, "texto sem caracteres chineses")
    if tem_valida_propria:
        if len(set(traducoes_proprias)) > 1:
            return ("ambiguo", tipo, "fontes_divergem", 0.55,
                    f"{len(set(traducoes_proprias))} traduções distintas para o mesmo original")
        return ("recuperavel", tipo, "traducao_historica", 0.85,
                "tradução existente com o mesmo hash do original")
    if tem_traducao_desatualizada:
        return ("investigar", tipo, "original_alterado", 0.60,
                "há tradução, mas o original mudou")
    if validos.get(h) and len(contextos.get(h, ())) > 1:
        return ("ambiguo", tipo, "contexto_distinto", 0.50,
                f"mesmo texto em {len(contextos[h])} contextos; reuso automático bloqueado")
    if validos.get(h):
        return ("recuperavel", tipo, "grupo_mesmo_contexto", 0.80,
                "texto idêntico em outro item do mesmo contexto")
    if tem_traducao_desatualizada:
        return ("investigar", tipo, "original_alterado", 0.60,
                "há tradução, mas o original mudou")
    if TECH_RE.search(zh):
        return ("tecnico", "tecnico", "marcador_tecnico", 0.70,
                "caminho, URL, formato ou nome de arquivo")
    if zh.strip() in nomes:
        return ("nome_proprio", "nome", "nome_no_glossario", 0.80,
                "nome listado em 03_GLOSSARIO_NOMES.tsv")
    nucleo = TAG_RE.sub("", zh).strip()
    if len(CJK_RE.findall(nucleo)) <= 2:
        return ("ambiguo", tipo, "texto_curto", 0.50,
                "um ou dois caracteres chineses, sem contexto suficiente")
    if len(zh) > 400:
        return ("investigar", tipo, "texto_longo", 0.45,
                "texto longo; exige contexto antes de traduzir")
    if len(CJK_RE.findall(zh)) * 3 < len(zh) and len(zh) > 12:
        return ("investigar", "misto", "misto_cjk_ascii", 0.50,
                "original mistura chinês e latim de forma relevante")
    return ("necessita_traducao", tipo, "sem_traducao", 0.75,
            "texto chinês sem tradução conhecida")


def triar(conn: sqlite3.Connection, nomes: set[str], universo: str = "omitidas",
           limite: int | None = None) -> dict:
    publicos = ids_publicos(conn)
    validos, contextos = construir_grupos(conn)
    consulta = "SELECT * FROM entradas"
    linhas = conn.execute(consulta).fetchall()
    if universo == "omitidas":
        linhas = [
            r for r in linhas
            if r["id"] not in publicos.get(r["tabela"], set())
            and r["zh"].strip()
            and not so_placeholder(r["zh"])
            and not so_numerico(r["zh"])
        ]
    etapa = f"triagem:{universo}"
    estado = conn.execute(
        "SELECT ultimo_indice, estado FROM execucao WHERE etapa=?", (etapa,)
    ).fetchone()
    inicio = 0
    if estado and estado["estado"] == "em_andamento":
        inicio = estado["ultimo_indice"]
    processados = 0
    for pos in range(inicio, len(linhas)):
        e = linhas[pos]
        traducoes = conn.execute(
            "SELECT texto, hash_zh FROM traducoes WHERE tabela=? AND entrada_id=?",
            (e["tabela"], e["id"]),
        ).fetchall()
        tem = bool(traducoes)
        desatualizada = any(t["hash_zh"] != e["hash_zh"] for t in traducoes)
        validas = [t["texto"] for t in traducoes if t["hash_zh"] == e["hash_zh"]]
        categoria, tipo, regra, confianca, evidencia = classificar(
            e, validos, contextos, nomes, desatualizada, tem, bool(validas), validas
        )
        conn.execute(
            """INSERT INTO triagem
               (tabela,entrada_id,categoria,tipo_texto,regra,evidencia,confianca,
                revisao,atualizado_em)
               VALUES (?,?,?,?,?,?,?, 'pendente', ?)
               ON CONFLICT(tabela,entrada_id) DO UPDATE SET
                 categoria=excluded.categoria, tipo_texto=excluded.tipo_texto,
                 regra=excluded.regra, evidencia=excluded.evidencia,
                 confianca=excluded.confianca, atualizado_em=excluded.atualizado_em""",
            (e["tabela"], e["id"], categoria, tipo, regra, evidencia, confianca, agora()),
        )
        grupo = contextos.get(e["hash_zh"], set())
        permite = int(len(grupo) <= 1)
        conn.execute(
            """INSERT INTO reaproveitamento
               (tabela,entrada_id,grupo,contexto,contextos_no_grupo,permite_reuso,motivo)
               VALUES (?,?,?,?,?,?,?)
               ON CONFLICT(tabela,entrada_id) DO UPDATE SET
                 contextos_no_grupo=excluded.contextos_no_grupo,
                 permite_reuso=excluded.permite_reuso, motivo=excluded.motivo""",
            (
                e["tabela"], e["id"], e["hash_zh"], e["contexto"], len(grupo), permite,
                "mesmo contexto" if permite else "contextos distintos; revisão obrigatória",
            ),
        )
        processados += 1
        if processados % 500 == 0:
            conn.execute(
                """INSERT INTO execucao(etapa,ultimo_indice,ultimo_id,estado,atualizado_em)
                   VALUES (?,?,?,?,?)
                   ON CONFLICT(etapa) DO UPDATE SET
                     ultimo_indice=excluded.ultimo_indice,
                     ultimo_id=excluded.ultimo_id,
                     estado=excluded.estado,
                     atualizado_em=excluded.atualizado_em""",
                (etapa, pos + 1, e["id"], "em_andamento", agora()),
            )
            conn.commit()
        if limite is not None and processados >= limite:
            conn.execute(
                """INSERT INTO execucao(etapa,ultimo_indice,ultimo_id,estado,atualizado_em)
                   VALUES (?,?,?,?,?)
                   ON CONFLICT(etapa) DO UPDATE SET
                     ultimo_indice=excluded.ultimo_indice,
                     ultimo_id=excluded.ultimo_id,
                     estado=excluded.estado,
                     atualizado_em=excluded.atualizado_em""",
                (etapa, pos + 1, e["id"], "em_andamento", agora()),
            )
            conn.commit()
            return {"universo": universo, "processados": processados, "interrompida": True}
    conn.execute(
        """INSERT INTO execucao(etapa,ultimo_indice,ultimo_id,estado,atualizado_em)
           VALUES (?,?,?,?,?)
           ON CONFLICT(etapa) DO UPDATE SET
             ultimo_indice=excluded.ultimo_indice,
             ultimo_id=excluded.ultimo_id,
             estado=excluded.estado,
             atualizado_em=excluded.atualizado_em""",
        (etapa, len(linhas), "", "concluido", agora()),
    )
    conn.commit()
    return {"universo": universo, "processados": processados}


def registrar_avisos(conn: sqlite3.Connection, qa_json: Path) -> dict:
    doc = carregar_json(qa_json)
    inseridos = 0
    for ocorrencia in doc.get("ocorrencias", []):
        nivel = ocorrencia.get("nivel")
        if nivel not in ("aviso", "excecao"):
            continue
        cur = conn.execute(
            """INSERT OR IGNORE INTO fila_avisos
               (tipo,nivel,tabela,entrada_id,motivo,origem,detalhe,status)
               VALUES (?,?,?,?,?,?,?, 'aberto')""",
            (
                nivel, nivel, ocorrencia.get("tabela"), str(ocorrencia.get("id") or ""),
                ocorrencia.get("motivo"), qa_json.name, json.dumps(ocorrencia, ensure_ascii=False),
            ),
        )
        if cur.rowcount > 0:
            inseridos += 1
    conn.commit()
    return {"inseridos": inseridos, "avisos": doc.get("contagens", {})}


def relatorio(conn: sqlite3.Connection) -> dict:
    publicos = ids_publicos(conn)
    total_entradas = conn.execute("SELECT COUNT(*) FROM entradas").fetchone()[0]
    por_tabela = {
        row["tabela"]: row["n"] for row in conn.execute(
            "SELECT tabela, COUNT(*) AS n FROM entradas GROUP BY tabela"
        )
    }
    omitidas = sum(
        1 for r in conn.execute("SELECT tabela, id FROM entradas")
        if r["id"] not in publicos.get(r["tabela"], set())
    )
    categorias = {
        row["categoria"]: row["n"] for row in conn.execute(
            "SELECT categoria, COUNT(*) AS n FROM triagem GROUP BY categoria"
        )
    }
    regras = {
        row["regra"]: row["n"] for row in conn.execute(
            "SELECT regra, COUNT(*) AS n FROM triagem GROUP BY regra ORDER BY n DESC"
        )
    }
    fontes = [
        dict(row) for row in conn.execute(
            "SELECT nome, tipo, data_ref, linhas, sha256 FROM fontes ORDER BY id"
        )
    ]
    traducoes = conn.execute("SELECT COUNT(*) FROM traducoes").fetchone()[0]
    aprovacoes = conn.execute("SELECT COUNT(*) FROM aprovacoes").fetchone()[0]
    alteracoes = conn.execute("SELECT COUNT(*) FROM alteracoes_originais").fetchone()[0]
    avisos = conn.execute(
        "SELECT nivel, COUNT(*) AS n FROM fila_avisos GROUP BY nivel"
    ).fetchall()
    grupos = conn.execute(
        """SELECT COUNT(DISTINCT grupo) FROM reaproveitamento"""
    ).fetchone()[0]
    grupos_bloqueados = conn.execute(
        """SELECT COUNT(DISTINCT grupo) FROM reaproveitamento WHERE permite_reuso=0"""
    ).fetchone()[0]
    traducoes_repetidas = conn.execute(
        """SELECT COUNT(*) FROM (
             SELECT texto FROM traducoes
             GROUP BY texto HAVING COUNT(DISTINCT tabela || ':' || entrada_id) > 1
           )"""
    ).fetchone()[0]
    reaproveitaveis = categorias.get("recuperavel", 0)
    pendentes = categorias.get("necessita_traducao", 0)
    indeterminados = categorias.get("ambiguo", 0) + categorias.get("investigar", 0)
    nao_necessita = categorias.get("nao_necessita", 0)
    return {
        "gerado_em": agora(),
        "entradas_importadas": total_entradas,
        "entradas_por_tabela": por_tabela,
        "entradas_omitidas": omitidas,
        "universo_triado": sum(categorias.values()),
        "categorias": categorias,
        "regras": regras,
        "traducoes_importadas": traducoes,
        "traducoes_reaproveitaveis": reaproveitaveis,
        "textos_pendentes": pendentes,
        "textos_indeterminados": indeterminados,
        "nao_necessita": nao_necessita,
        "tecnicos": categorias.get("tecnico", 0),
        "nomes_proprios": categorias.get("nome_proprio", 0),
        "grupos_repetidos": grupos,
        "grupos_com_contexto_distinto": grupos_bloqueados,
        "traducoes_repetidas": traducoes_repetidas,
        "aprovacoes": aprovacoes,
        "alteracoes_originais": alteracoes,
        "avisos": {row["nivel"]: row["n"] for row in avisos},
        "fontes": fontes,
    }


def verificar(conn: sqlite3.Connection) -> dict:
    problemas = []
    integridade = conn.execute("PRAGMA integrity_check").fetchone()[0]
    if integridade != "ok":
        problemas.append(f"integrity_check: {integridade}")
    problemas.extend(
        f"foreign_key: {tuple(row)}" for row in conn.execute("PRAGMA foreign_key_check")
    )
    for row in conn.execute("SELECT tabela, id, zh, hash_zh FROM entradas"):
        if row["hash_zh"] != hash_texto(row["zh"]):
            problemas.append(f"hash divergente: {row['tabela']}/{row['id']}")
    orfas = conn.execute(
        """SELECT COUNT(*) FROM traducoes t LEFT JOIN entradas e
             ON e.tabela=t.tabela AND e.id=t.entrada_id WHERE e.id IS NULL"""
    ).fetchone()[0]
    if orfas:
        problemas.append(f"traducoes sem entrada: {orfas}")
    sem_triagem = conn.execute(
        """SELECT COUNT(*) FROM entradas e LEFT JOIN triagem t
             ON t.tabela=e.tabela AND t.entrada_id=e.id WHERE t.entrada_id IS NULL"""
    ).fetchone()[0]
    return {
        "ok": not problemas,
        "problemas": problemas,
        "entradas": conn.execute("SELECT COUNT(*) FROM entradas").fetchone()[0],
        "traducoes": conn.execute("SELECT COUNT(*) FROM traducoes").fetchone()[0],
        "sem_triagem": sem_triagem,
        "aprovacoes": conn.execute("SELECT COUNT(*) FROM aprovacoes").fetchone()[0],
    }


def escrever_relatorio(dados: dict, saida: Path) -> None:
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "relatorio-etapa7.json").write_text(
        json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    linhas = [
        "# Etapa 7 — memória de tradução e triagem",
        "",
        f"Gerado em {dados['gerado_em']}.",
        "",
        "## Números",
        f"- Entradas importadas: **{dados['entradas_importadas']}**",
        f"- Entradas omitidas do mod público: **{dados['entradas_omitidas']}**",
        f"- Universo triado: **{dados['universo_triado']}**",
        f"- Traduções importadas: **{dados['traducoes_importadas']}**",
        f"- Traduções reaproveitáveis: **{dados['traducoes_reaproveitaveis']}**",
        f"- Textos pendentes: **{dados['textos_pendentes']}**",
        f"- Textos indeterminados: **{dados['textos_indeterminados']}**",
        f"- Não necessitam de tradução: **{dados['nao_necessita']}**",
        f"- Técnicos: **{dados['tecnicos']}**",
        f"- Nomes próprios: **{dados['nomes_proprios']}**",
        f"- Grupos repetidos: **{dados['grupos_repetidos']}** "
        f"({dados['grupos_com_contexto_distinto']} com contexto distinto)",
        f"- Textos de tradução repetidos em mais de uma entrada: **{dados['traducoes_repetidas']}**",
        f"- Avisos herdados: **{dados['avisos'].get('aviso', 0)}**",
        f"- Exceções conhecidas: **{dados['avisos'].get('excecao', 0)}**",
        "",
        "## Categorias",
        "| Categoria | Entradas |",
        "|---|---:|",
    ]
    for categoria, n in sorted(dados["categorias"].items(), key=lambda x: -x[1]):
        linhas.append(f"| `{categoria}` | {n} |")
    linhas += ["", "## Regras", "| Regra | Entradas |", "|---|---:|"]
    for regra, n in dados["regras"].items():
        linhas.append(f"| `{regra}` | {n} |")
    linhas += ["", "## Fontes", "| Fonte | Tipo | Data | Linhas |", "|---|---|---|---:|"]
    for fonte in dados["fontes"]:
        linhas.append(
            f"| {fonte['nome']} | {fonte['tipo']} | {fonte['data_ref'] or '—'} | {fonte['linhas']} |"
        )
    (saida / "relatorio-etapa7.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("init")
    p.add_argument("--db", type=Path, required=True)

    p = sub.add_parser("importar")
    p.add_argument("--db", type=Path, required=True)
    p.add_argument("--fontes", type=Path, required=True)
    p.add_argument("--limite", type=int)

    p = sub.add_parser("triar")
    p.add_argument("--db", type=Path, required=True)
    p.add_argument("--nomes", type=Path, required=True)
    p.add_argument("--universo", choices=("omitidas", "todas"), default="omitidas")
    p.add_argument("--limite", type=int)

    p = sub.add_parser("avisos")
    p.add_argument("--db", type=Path, required=True)
    p.add_argument("--qa-json", type=Path, required=True)

    p = sub.add_parser("relatorio")
    p.add_argument("--db", type=Path, required=True)
    p.add_argument("--saida", type=Path, required=True)

    p = sub.add_parser("verificar")
    p.add_argument("--db", type=Path, required=True)

    args = parser.parse_args(argv)
    if args.comando == "init":
        criar_esquema(conectar(args.db))
        print(json.dumps({"db": str(args.db), "esquema": "criado"}, ensure_ascii=False))
        return 0

    conn = conectar(args.db)
    criar_esquema(conn)
    if args.comando == "importar":
        fontes = carregar_json(args.fontes)
        print(json.dumps(importar(conn, fontes, args.limite), ensure_ascii=False))
    elif args.comando == "triar":
        nomes = carregar_nomes(args.nomes)
        print(json.dumps(triar(conn, nomes, args.universo, args.limite), ensure_ascii=False))
    elif args.comando == "avisos":
        print(json.dumps(registrar_avisos(conn, args.qa_json), ensure_ascii=False))
    elif args.comando == "relatorio":
        dados = relatorio(conn)
        escrever_relatorio(dados, args.saida)
        print(json.dumps(dados, ensure_ascii=False, indent=1))
    elif args.comando == "verificar":
        print(json.dumps(verificar(conn), ensure_ascii=False, indent=1))
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

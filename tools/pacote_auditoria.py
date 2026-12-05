"""Monta o pacote da auditoria independente da v4 (somente leitura das fontes; escreve só em <saida>).
Compara, registro a registro: chinês original, inglês oficial, PT da versão pública 1.0 (ModExcel no Git) e PT da v4.
Uso: python -B tools/pacote_auditoria.py --repo . --jogo <tabelas> --v4 <hibrida> --notas <obsidian> --saida <pasta>
Caminhos de usuário em Mecânicas.md são trocados por %USERPROFILE%."""
import json, sys, os, re, csv, shutil, collections, random
sys.stdout.reconfigure(encoding="utf-8")
import argparse
ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True, help="repositório Git (ModExcel = versão pública 1.0)")
ap.add_argument("--jogo", required=True, help="tabelas oficiais decodificadas")
ap.add_argument("--v4", required=True, help="pasta da híbrida v4 (completa/, manifesto-hibrida.json, qa/)")
ap.add_argument("--notas", required=True, help="pasta das notas do Obsidian (Glossário.md, Mecânicas.md)")
ap.add_argument("--saida", required=True)
a = ap.parse_args()
G, OUT = a.repo, a.saida
J, V4, OBS = a.jogo.rstrip("/\\") + "/", a.v4.rstrip("/\\") + "/", a.notas.rstrip("/\\") + "/"
sys.path.insert(0, G)
from tools import exportacao as ex
TABS = ("LocalText", "RoleLogLocal", "BattleSkillPrefixName")
os.makedirs(OUT + "/dados", exist_ok=True); os.makedirs(OUT + "/referencia", exist_ok=True)


def load(path):
    b = open(path, "rb").read()
    try:
        rows = json.loads(b.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        rows = json.loads(ex.decode(b))
    return {str(x["id"]): x for x in rows}


man = collections.defaultdict(dict)
for r in json.load(open(V4 + "manifesto-hibrida.json", encoding="utf-8"))["registros"]:
    man[r["tabela"]][str(r["id"])] = r
estat = collections.Counter(); linhas = []
for t in TABS:
    off, pub, v4 = load(J + t + ".json"), load(G + "/ModExcel/" + t + ".json"), load(V4 + "completa/" + t + ".json")
    for i, x in v4.items():
        o = off[i]; p = pub.get(i, {}).get("en", o["en"])
        if x["en"] == p:
            continue
        m = man[t].get(i, {})
        etapa = m.get("estado") or "base-etapa14 (sem registro no manifesto)"
        linhas.append({"tabela": t, "id": i, "chave": o.get("key") or "", "origem": etapa,
                       "motivo": m.get("motivo") or m.get("estado") or "", "ch": o.get("ch", o.get("text", "")),
                       "en_oficial": o["en"], "pt_publica_1_0": p, "pt_v4": x["en"]})
        estat[(t, etapa)] += 1
with open(OUT + "/dados/diferencas-publica-v4.jsonl", "w", encoding="utf-8") as f:
    for l in linhas:
        f.write(json.dumps(l, ensure_ascii=False) + "\n")
with open(OUT + "/dados/diferencas-publica-v4.tsv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0]), delimiter="\t")
    w.writeheader()
    for l in linhas:
        w.writerow({k: str(v).replace("\t", " ").replace("\n", "\\n") for k, v in l.items()})
# Amostra fixa (semente 17): todas as decisões das Etapas 15–17 + 400 do restante, estratificadas por prefixo de chave
random.seed(17)
alvo = [l for l in linhas if l["origem"] in ("ajustado_etapa15", "ajustado_etapa16", "ajustado_etapa17")]
resto = [l for l in linhas if l not in alvo]
grupos = collections.defaultdict(list)
for l in resto:
    grupos[(l["tabela"], l["chave"].rstrip("0123456789"))].append(l)
amostra, chaves = [], sorted(grupos)
while len(amostra) < min(400, len(resto)):
    for g in chaves:
        if grupos[g] and len(amostra) < 400:
            amostra.append(grupos[g].pop(random.randrange(len(grupos[g]))))
with open(OUT + "/dados/amostra-estratificada.jsonl", "w", encoding="utf-8") as f:
    for l in amostra:
        f.write(json.dumps(l, ensure_ascii=False) + "\n")
for n in ("Glossário.md", "Mecânicas.md"):
    txt = open(OBS + n, encoding="utf-8").read()
    txt = re.sub(r"C:\\Users\\[^\\]+\\", r"%USERPROFILE%\\", txt)
    open(OUT + "/referencia/" + n, "w", encoding="utf-8", newline="\n").write(txt)
for n in ("etapa14-versao-hibrida.md", "etapa15-padronizacao.md", "etapa16-traducao.md", "etapa17-padronizacao.md"):
    shutil.copy(G + "/docs/" + n, OUT + "/referencia/" + n)
shutil.copy(V4 + "qa/translation-qa-v4.json", OUT + "/referencia/translation-qa-v4.json")
resumo = {"total_diferencas": len(linhas), "etapas_15_17": len(alvo), "amostra_restante": len(amostra),
          "por_tabela_origem": {f"{t}|{e}": n for (t, e), n in sorted(estat.items())}}
json.dump(resumo, open(OUT + "/dados/resumo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(resumo, ensure_ascii=False, indent=1))

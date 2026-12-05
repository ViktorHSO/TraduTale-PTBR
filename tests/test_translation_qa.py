import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools import translation_qa as qa


class Tables(unittest.TestCase):
    def setUp(self):
        self.source = {"1": {"id": "1", "ch": "甲{0}", "en": "First {0}"},
                       "2": {"id": "2", "ch": "乙", "en": "Second"}}
        self.full = {k: dict(v) for k,v in self.source.items()}
        self.full["1"]["en"] = "Primeiro {0}"
        self.light = {"1": dict(self.full["1"])}
        self.public = {"1": dict(self.full["1"])}

    def check(self, table="LocalText", ids=(), reproduction=False):
        return [(r["nivel"],r["motivo"]) for r in qa.validate_table(
            table,self.source,self.full,self.light,self.public,set(ids),reproduction)]

    def test_omissao_legitima_na_leve(self):
        self.assertEqual(self.check(), [])

    def test_omissao_em_ambas_as_saidas(self):
        del self.full["2"]
        self.assertIn(("critico","id_completa"),self.check())
        self.light.clear()
        self.assertIn(("critico","id_leve"),self.check())

    def test_leve_mesmos_ids_conteudo_diferente(self):
        self.light["1"]["en"] = "Outro"
        self.assertIn(("critico","conteudo_leve"),self.check())

    def test_ordem_e_campos_imutaveis(self):
        self.full["1"] = self.full.pop("1")
        self.full["1"]["ch"] = "Outro"
        self.assertIn(("critico","ordem_completa"),self.check())
        self.assertIn(("critico","campos_completa"),self.check())

    def test_lote_nao_autoriza_outros_ids(self):
        self.full["2"]["en"] = "Segundo"
        self.light["2"] = dict(self.full["2"])
        self.assertIn(("critico","mudanca_fora_do_lote"),self.check(ids=["1"]))
        self.assertEqual(self.check(ids=["2"]),[])

    def test_tags_cruzadas_com_mesmo_inventario(self):
        self.source["2"]["en"] = "<b><i>text</i></b>"
        self.full["2"]["en"] = "<b><i>texto</b></i>"
        self.light["2"] = self.full["2"]
        self.assertIn(("critico","aninhamento"),self.check(ids=["2"]))

    def test_tags_quebradas_herdadas_da_fonte(self):  # LocalText 37299 <r>…</g>
        self.source["2"]["en"] = "<r>text</g>"
        self.full["2"]["en"] = "<r>texto novo</g>"
        self.light["2"] = self.full["2"]
        result = self.check(ids=["2"])
        self.assertIn(("aviso","aninhamento"),result)
        self.assertNotIn(("critico","aninhamento"),result)

    def test_tags_quebradas_da_fonte_nao_aceitam_nova_estrutura(self):
        # A tolerância vale só para a sequência idêntica à da fonte; qualquer outra quebra segue crítica.
        self.source["2"]["en"] = "<r>text</g>"
        for novo in ("<r>texto</r></g>", "<g>texto</r>", "<r>texto</g></g>", "</g>texto<r>"):
            self.full["2"]["en"] = novo
            self.light["2"] = self.full["2"]
            self.assertIn(("critico","aninhamento"),self.check(ids=["2"]),novo)

    def test_inventario_herdado_da_versao_anterior(self):  # LocalText 36574 (">_<" lido como tag)
        self.source["2"]["en"] = "<x>text"
        self.public["2"] = {"id": "2", "ch": "乙", "en": "<y>antigo"}
        self.full["2"]["en"] = "<y>novo"
        self.light["2"] = self.full["2"]
        self.assertIn(("aviso","inventario_tags"),self.check(ids=["2"]))
        for novo in ("<z>novo", "<x><z>novo", "<y><y>novo", "<y>novo<q>"):
            self.full["2"]["en"] = novo
            self.light["2"] = self.full["2"]
            self.assertIn(("critico","inventario_tags"),self.check(ids=["2"]),novo)

    def test_placeholder_e_texto_vazio(self):
        self.full["1"]["en"] = ""
        self.light["1"] = self.full["1"]
        self.assertIn(("critico","placeholders"),self.check(ids=["1"]))
        self.assertIn(("critico","destino_vazio"),self.check(ids=["1"]))

    def test_tokens_do_chines_podem_divergir_do_ingles(self):
        for rows in (self.source, self.full, self.public):
            rows["1"]["ch"] = "{nome}"
        self.full["1"]["en"] = "Primeiro {nome}"
        self.light["1"] = self.full["1"]
        self.assertEqual(self.check(ids=["1"]),[])

    def test_excecao_c4_nao_e_carta_branca(self):
        self.public["1"]["en"] = self.full["1"]["en"] = "Antes"
        self.light["1"] = self.full["1"]
        sig = qa.digest(json.dumps(["First {0}","甲{0}","Antes"],ensure_ascii=False,separators=(",",":")))
        with patch.dict(qa.C4, {"1":sig}):
            self.assertEqual(self.check("RoleLogLocal"),[("excecao","C4_C4b_pendente_de_jogo")])
            self.full["1"]["en"] = "Outro"
            self.assertIn(("critico","placeholders"),self.check("RoleLogLocal",ids=["1"]))
            self.full["1"]["en"] = "Outro {0}"
            self.assertIn(("critico","C4_C4b_pendente_de_jogo"),self.check("RoleLogLocal",ids=["1"]))

    def test_correcao_de_fonte_exige_assinatura_exata(self):  # Etapa 19: LocalText 13771 (link) e 37299 (tag)
        self.source["1"] = {"id": "1", "ch": "<r>甲</g>{a}", "en": "<r>First</g> {a}"}
        self.full["1"] = dict(self.source["1"], en="<r>Primeiro</r> {b}")
        self.light["1"] = self.full["1"]
        self.public["1"] = dict(self.source["1"], en="<r>Primeiro</g> {a}")
        sig = qa.digest(json.dumps(["<r>First</g> {a}", "<r>甲</g>{a}", "<r>Primeiro</r> {b}"],
                                   ensure_ascii=False, separators=(",", ":")))
        sem = self.check(ids=["1"])
        self.assertIn(("critico", "placeholders"), sem)
        self.assertIn(("critico", "inventario_tags"), sem)
        with patch.dict(qa.FONTE_CORRIGIDA, {"LocalText/1": sig}):
            r = self.check(ids=["1"])
            self.assertEqual([x for x in r if x[0] == "critico"], [])
            self.assertIn(("excecao", "correcao_de_fonte"), r)
            # Outro texto no mesmo ID: a exceção não vale.
            self.full["1"]["en"] = "<r>Outro</r> {b}"
            self.assertIn(("critico", "placeholders"), self.check(ids=["1"]))
            # A mesma assinatura não autoriza outra tabela.
            self.full["1"]["en"] = "<r>Primeiro</r> {b}"
            self.assertIn(("critico", "placeholders"), self.check("RoleLogLocal", ids=["1"]))

    def test_assinaturas_de_fonte_corrigida_registradas(self):
        self.assertEqual(sorted(qa.FONTE_CORRIGIDA), ["LocalText/13771", "LocalText/37299"])

    def test_teclas_excecao_apenas_no_modo_historico(self):
        for key,(name,text) in qa.KEYS.items():
            row = {"id":key,"key":name,"en":text}
            self.source[key] = self.full[key] = self.public[key] = row
        self.assertEqual(self.check(reproduction=True).count(("excecao","tecla_omitida_pelo_light_v10")),3)
        self.assertEqual(self.check().count(("critico","id_leve")),3)

    def test_abertura_nao_selecionavel_pelo_lote(self):
        k = "20377"
        self.source[k] = {"id":k,"en":"Source"}
        self.full[k] = self.light[k] = {"id":k,"en":"Original histórica"}
        self.public[k] = {"id":k,"en":"Pública"}
        with patch.dict(qa.OPENING, publica=qa.digest("Pública"), historica=qa.digest("Original histórica")):
            self.assertIn(("excecao","abertura_historica_v10"),self.check(reproduction=True))
            self.assertIn(("critico","abertura_protegida"),self.check(ids=[k]))
            self.full[k]["en"] = "Privada"
            self.assertIn(("critico","abertura_protegida"),self.check(reproduction=True))

    def test_abertura_rc1_exige_texto_exato(self):
        k = "20377"
        self.source[k] = {"id":k,"en":"Source"}
        self.public[k] = {"id":k,"en":"Pública"}
        digs = dict(publica=qa.digest("Pública"), historica=qa.digest("Histórica"), rc1=qa.digest("RC1"))
        with patch.dict(qa.OPENING, digs):
            for texto, publica, repro, esperado in (
                    ("RC1", "Pública", False, ("excecao","abertura_rc1_autorizada")),
                    ("RC1 ", "Pública", False, ("critico","abertura_protegida")),
                    ("Pública", "Pública", False, ("critico","abertura_protegida")),
                    ("RC1", "Outra", False, ("critico","abertura_protegida")),
                    ("RC1", "Pública", True, ("critico","abertura_protegida"))):
                self.full[k] = self.light[k] = {"id":k,"en":texto}
                self.public[k] = {"id":k,"en":publica}
                self.assertIn(esperado, self.check(ids=[k], reproduction=repro), (texto, publica, repro))
            # Base pública já na RC1 (branch de release): aceita sem exceção nem crítico.
            self.full[k] = self.light[k] = self.public[k] = {"id":k,"en":"RC1"}
            r = self.check(ids=[k])
            self.assertNotIn(("critico","abertura_protegida"), r)
            self.assertNotIn(("excecao","abertura_rc1_autorizada"), r)
            # Sem linha pública continua crítico.
            del self.public[k]
            self.assertIn(("critico","abertura_protegida"), self.check(ids=[k]))

    def test_abertura_rc1_registrada(self):
        self.assertEqual(sorted(qa.OPENING), ["historica","privada","publica","rc1"])
        self.assertEqual(qa.OPENING["rc1"], qa.digest(
            "TraduTale-PTBR — v1.1 RC1 · Tradução PT-BR por <g>ViktorHSO</g> · "
            "Atualizações: <g>https://github.com/ViktorHSO/TraduTale-PTBR</g>"))


class Etapa14(unittest.TestCase):
    """Regressões comprovadas na auditoria do Experimental 01."""

    def setUp(self):
        self.source = {"1": {"id": "1", "ch": "境", "en": "{#kong}"},
                       "2": {"id": "2", "ch": "一品", "en": "G1"},
                       "3": {"id": "3", "ch": "甲\\n乙", "en": "A\\nB"}}
        self.full = {k: dict(v) for k,v in self.source.items()}
        self.light, self.public = {}, {}

    def change(self, key, text):
        self.full[key]["en"] = text
        self.light[key] = self.full[key]

    def check(self, ids=("1","2","3")):
        return [(r["nivel"],r["motivo"]) for r in qa.validate_table(
            "LocalText",self.source,self.full,self.light,self.public,set(ids),False)]

    def test_marcador_kong_preservado(self):  # ID 12711
        self.change("1", "Reino")
        self.assertIn(("critico","marcador_especial"),self.check())

    def test_marcador_usa_chines_sem_ingles_oficial(self):  # ID 54717
        self.source["4"] = {"id": "4", "ch": "在{#areaName4}谷中", "en": ""}
        self.full["4"] = dict(self.source["4"])
        self.change("4", "No vale, em {#areaName4}.")
        self.assertNotIn(("critico","marcador_especial"),self.check(("4",)))
        self.change("4", "No vale.")
        self.assertIn(("critico","marcador_especial"),self.check(("4",)))

    def test_rotulo_grau_preservado(self):  # IDs 13578–13583 e 53688–53693
        self.change("2", "Primeiro grau")
        self.assertIn(("critico","rotulo_grau"),self.check())

    def test_quebra_literal_nova_e_critica(self):  # IDs 47075 e 26388
        self.change("3", "Um\\nDois")
        self.assertIn(("critico","quebra_literal"),self.check())
        self.change("3", "Um\nDois")
        self.assertEqual(self.check(),[])

    def test_quebra_literal_herdada_e_aviso(self):
        self.public["3"] = dict(self.source["3"], en="Um\\nDois")
        self.change("3", "Um\\nDois")
        self.assertIn(("aviso","quebra_literal"),self.check())
        self.assertNotIn(("critico","quebra_literal"),self.check())

    def manifest(self, records):
        return [(r["nivel"],r["motivo"]) for r in qa.validate_manifest(
            "LocalText",records,self.source,self.full,self.light)]

    def test_manifesto_igual_ao_oficial_nao_e_adicao(self):  # 30 "adicionados" ausentes
        found = self.manifest([{"id":"2","novo":"G1","estado":"adicionado"}])
        self.assertIn(("aviso","manifesto_estado_incoerente"),found)
        self.assertIn(("info","manifesto_igual_oficial_omitido_leve"),found)

    def test_manifesto_nao_aplicado_ou_perdido(self):
        self.assertIn(("critico","manifesto_nao_aplicado"),
                      self.manifest([{"id":"1","novo":"Outro","estado":"adicionado"}]))
        self.full["1"]["en"] = "Outro"
        self.assertIn(("critico","manifesto_perdido_na_leve"),
                      self.manifest([{"id":"1","novo":"Outro","estado":"adicionado"}]))
        self.assertIn(("critico","manifesto_id_desconhecido"),
                      self.manifest([{"id":"9","novo":"X","estado":"adicionado"}]))


class Command(unittest.TestCase):
    def test_barreira_pelo_codigo_e_relatorio(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cmd = [sys.executable,"-B",qa.__file__]
            for folder in ("jogo","completa","leve","publica"):
                path = root/folder
                path.mkdir()
                cmd.extend(["--"+folder,str(path)])
                for table in qa.TABLES:
                    rows = [{"id":"1","en":"A"}] if folder in ("jogo","completa") else []
                    (path/(table+".json")).write_text(json.dumps(rows),encoding="utf8")
            manifest = root/"lote.json"
            manifest.write_text("{}",encoding="utf8")

            def run(args,code,integrable):
                proc = subprocess.run(cmd+args,capture_output=True,text=True,check=False)
                self.assertEqual(proc.returncode,code,proc.stdout+proc.stderr)
                self.assertIs(json.loads(proc.stdout)["integravel"],integrable)

            batch = ["--lote",str(manifest)]
            run(batch,0,True)
            run(["--reproducao"],0,False)
            target = root/"completa/LocalText.json"
            target.write_text("[]",encoding="utf8")
            run(batch,1,False)
            for bad in [b'[{"id":"1","id":"2","en":"A"}]',b'[{"id":"1","en":"A"},{"id":"1","en":"B"}]',b"\xff",b"["]:
                target.write_bytes(bad)
                run(batch,2,False)


if __name__ == "__main__":
    unittest.main()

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

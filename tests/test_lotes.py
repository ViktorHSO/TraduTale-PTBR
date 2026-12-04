import json
from pathlib import Path
import unittest

from tools.lotes import validate


class Lote(unittest.TestCase):
    def setUp(self):
        envelope = {"versao":1,"lote":"sintetico"}
        identity = {"tabela":"LocalText","id":"007"}
        self.input = dict(envelope, termos=[], estilo=[], itens=[
            dict(identity,contexto="Painel de teste",zh="",en="<b>Value {0}</b>")])
        self.proposal = dict(envelope,itens=[dict(identity,estado="proposta",pt="<b>Valor {0}</b>",motivo="")])
        self.review = dict(envelope,itens=[dict(identity,estado="aceitar",pt=None,motivo="")])

    def test_completo(self):
        validate(self.input,self.proposal,self.review)

    def test_perda(self):
        for target, field, bad in [(self.proposal,"id","7"),(self.proposal,"pt","Valor"),
                                   (self.proposal,"pt","Valor {0}"),(self.review,"estado","aprovado")]:
            with self.subTest(field=field):
                row = target["itens"][0]
                previous = row[field]
                row[field] = bad
                with self.assertRaises(ValueError):
                    validate(self.input,self.proposal,self.review)
                row[field] = previous

    def test_duvida_nao_pode_ser_aceita(self):
        self.proposal["itens"][0].update(estado="duvida",pt=None,motivo="Contexto insuficiente")
        with self.assertRaises(ValueError):
            validate(self.input,self.proposal,self.review)

    def test_lote_trocado(self):
        self.review["lote"] = "outro"
        with self.assertRaises(ValueError):
            validate(self.input,self.proposal,self.review)


class Perfis(unittest.TestCase):
    def test_lista_exata_de_permissoes_e_modelos(self):
        root = Path(__file__).resolve().parents[1]
        agents = json.loads((root/"opencode.json").read_bytes())["agents"]
        for role, model, skill, result in [
            ("tradutor-ptbr","deepseek-v4.1-flash-free","xianxia-translation","proposta"),
            ("revisor-ptbr","mimo-v2.6-flash-free","translation-review","parecer"),
        ]:
            agent = agents[role]
            self.assertIs(agent["disabled"],True)
            self.assertEqual(agent["mode"],"subagent")
            self.assertEqual(agent["model"],"opencode/"+model)
            rules = agent["permissions"]
            self.assertEqual(rules[0],{"action":"*","resource":"*","effect":"deny"})
            allowed = [("skill",skill),("read","docs/lotes.md"),("read",".lotes/ativo/entrada.json")]
            if role == "revisor-ptbr":
                allowed.append(("read",".lotes/ativo/proposta.json"))
            allowed.append(("edit",f".lotes/ativo/{result}.json"))
            self.assertEqual(rules[1:], [dict(action=a,resource=r,effect="allow") for a,r in allowed])
            self.assertTrue((root/".opencode/skills"/skill/"SKILL.md").is_file())

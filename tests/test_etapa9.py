import unittest

from tools.etapa9 import (
    checagens_locais,
    grupo_contexto,
    recomendacao,
    tipo_revisao,
)


NOMES = {
    "剑一": ("Jianyi", "Jianyi", "Imortal"),
    "当康": ("Dangkang", "Dangkang", "Item"),
}


class Etapa9FilaTest(unittest.TestCase):
    def test_grupo_contexto(self):
        self.assertEqual(
            grupo_contexto("LocalText:startGameTipDesc", "interface"),
            "notas_de_patch",
        )
        self.assertEqual(grupo_contexto("LocalText:wenjuan31", "desconhecido"),
                         "questionario")
        self.assertEqual(grupo_contexto("RoleLogLocal:drama_dialogue", "dialogo"),
                         "dialogo")

    def test_checagens_preservam_tags_numeros_e_placeholders(self):
        checks = checagens_locais(
            "<g>攻击+20</g> {0}", "", "<g>Ataque+20</g> {0}", {}, []
        )
        self.assertTrue(checks["tags_ok"])
        self.assertTrue(checks["numeros_ok"])
        self.assertTrue(checks["placeholders_ok"])
        self.assertEqual(checks["veredito_mecanico"], "ok_mecanico")

    def test_checagens_detectam_numero_ausente(self):
        checks = checagens_locais("攻击+20", "", "Ataque", {}, [])
        self.assertFalse(checks["numeros_ok"])
        self.assertEqual(checks["veredito_mecanico"], "falha_estrutural")

    def test_checagens_detectam_cjk_no_destino(self):
        checks = checagens_locais("攻击", "ATK", "攻击+1", {}, [])
        self.assertTrue(checks["cjk_no_destino"])

    def test_literal_vira_correcao(self):
        self.assertEqual(
            tipo_revisao("pt_literal_suspeita", "nome", "剑一", NOMES),
            "correcao_linguistica",
        )
        rec = recomendacao("pt_literal_suspeita", "nome", "剑一",
                           "Jianyi", "Espada um", NOMES)
        self.assertEqual(rec["acao"], "substituir_por_glossario")
        self.assertEqual(rec["texto"], "Jianyi")

    def test_nome_com_duas_opcoes_nao_e_aprovado(self):
        self.assertEqual(
            tipo_revisao("pt_provavel", "nome", "当康", NOMES),
            "decisao_de_nome",
        )
        rec = recomendacao("pt_provavel", "nome", "当康", "Dangkang",
                           "Raso", NOMES)
        self.assertEqual(rec["acao"], "decidir_nome")
        self.assertIsNone(rec["texto"])
        self.assertEqual(len(rec["opcoes"]), 2)

    def test_literal_sem_glossario_usa_ingles(self):
        rec = recomendacao("pt_literal_suspeita", "nome", "幕客", "Muke",
                           "Nós somos", {})
        self.assertEqual(rec["acao"], "substituir_por_ingles_oficial")
        self.assertEqual(rec["texto"], "Muke")


if __name__ == "__main__":
    unittest.main()

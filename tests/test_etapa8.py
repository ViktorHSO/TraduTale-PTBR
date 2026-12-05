import unittest

from tools.etapa8 import classificar_traducao, tags_preservadas


class Etapa8QualidadeTest(unittest.TestCase):
    def test_texto_igual_ao_ingles_oficial_nao_e_pt(self):
        self.assertEqual(
            classificar_traducao("攻击", "ATK", "ATK", "interface", {}),
            ("igual_ingles_oficial", 0),
        )

    def test_texto_ainda_em_chines(self):
        self.assertEqual(
            classificar_traducao("攻击", "ATK", "ATK+1 攻击", "interface", {}),
            ("cjk_nao_traduzido", 0),
        )

    def test_sinal_de_portugues(self):
        self.assertEqual(
            classificar_traducao("天", "Sky", "Céu", "nome", {}),
            ("pt_provavel", 2),
        )

    def test_nome_confirmado_no_glossario(self):
        nomes = {"天": ("Sky", "Céu", "nome")}
        self.assertEqual(
            classificar_traducao("天", "Sky", "Céu", "nome", nomes),
            ("nome_no_glossario", 3),
        )

    def test_literal_suspeito(self):
        self.assertEqual(
            classificar_traducao("剑一", "Sword One", "Espada um", "nome", {}),
            ("pt_literal_suspeita", 1),
        )

    def test_tags_preservadas(self):
        self.assertTrue(tags_preservadas("<g>普通</g>", "<g>Fácil</g>"))
        self.assertFalse(tags_preservadas("攻击：{0}", "Ataque"))


if __name__ == "__main__":
    unittest.main()

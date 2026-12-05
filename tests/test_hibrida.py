import unittest

from tools import hibrida

BS = "\\"


class Hibrida(unittest.TestCase):
    def test_quebras_reais_e_barras_do_caminho(self):
        text = "A" + BS + "nB pasta X" + BS + "Y e Z" + BS + BS + "W"
        self.assertEqual(hibrida.real_breaks(text), "A\nB pasta X" + BS + BS + "Y e Z" + BS + BS + "W")

    def build(self):
        off = [{"id": "1", "ch": "境", "en": "{#kong}"}, {"id": "2", "ch": "甲", "en": "Name"},
               {"id": "3", "ch": "乙", "en": "Old"}, {"id": "53808", "key": "handlekey_A", "ch": "A", "en": "A"}]
        base = [dict(r) for r in off]
        base[0]["en"], base[2]["en"] = "Reino", "Um" + BS + "nDois"
        official = {t: off if t == "LocalText" else [] for t in hibrida.TABLES}
        bases = {t: base if t == "LocalText" else [] for t in hibrida.TABLES}
        manifest = {"registros": [{"tabela": "LocalText", "id": "2", "estado": "adicionado", "novo": "Name"}]}
        decisions = {"reverter_oficial": {"LocalText": {"1": "x"}},
                     "quebras_reais": {"LocalText": {"3": "y"}}}
        return hibrida.build(official, bases, manifest, decisions)

    def test_decisoes_leve_e_manifesto(self):
        full, light, manifest, lote = self.build()
        self.assertEqual(full["LocalText"][0]["en"], "{#kong}")
        self.assertEqual([r["id"] for r in light["LocalText"]], ["3", "53808"])
        self.assertEqual(light["LocalText"][0]["en"], "Um\nDois")
        states = {r["id"]: r["estado"] for r in manifest["registros"]}
        self.assertEqual(states, {"1": "revertido_oficial", "2": "equivalente_oficial", "3": "ajustado_etapa14"})
        self.assertEqual(lote["LocalText"], ["1", "2", "3"])

    def test_decisao_para_id_inexistente(self):
        with self.assertRaises(ValueError):
            hibrida.build({t: [] for t in hibrida.TABLES}, {t: [] for t in hibrida.TABLES},
                          {"registros": []}, {"ajustes": {"LocalText": {"9": {"en": "x", "motivo": "m"}}}})


if __name__ == "__main__":
    unittest.main()

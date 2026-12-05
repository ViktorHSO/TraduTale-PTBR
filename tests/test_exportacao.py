import unittest

from tools import exportacao as ex


class Exportacao(unittest.TestCase):
    def test_ida_e_volta(self):
        plain = ex.serialize([{"id": "1", "en": "Ação\nComeço {0} 境"}])
        coded = ex.encode(plain)
        self.assertTrue(coded.startswith(ex.HEADER))
        self.assertNotIn(b'"id"', coded)
        self.assertEqual(ex.decode(coded), plain)

    def test_prefixo_conhecido_da_exportacao(self):
        # Os arquivos instalados começam com estes bytes para '[\n  {\n    "id": "'.
        self.assertEqual(ex.encode(b'[\n  {')[:26], ex.HEADER + bytes([0x87, 0x38, 0x5f, 0x5c, 0xdc]))

    def test_cabecalho_obrigatorio(self):
        with self.assertRaises(ValueError):
            ex.decode(b"[]")

    def test_estilo_do_editor(self):
        self.assertEqual(ex.serialize([{"a": "é"}]), '[\n  {\n    "a": "é"\n  }\n]'.encode())


if __name__ == "__main__":
    unittest.main()

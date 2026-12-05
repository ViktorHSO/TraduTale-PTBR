import tempfile
import unittest
from pathlib import Path

from tools.memoria import (
    criar_esquema,
    conectar,
    hash_texto,
    registrar_traducao,
    upsert_entrada,
    verificar,
)


class MemoriaTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.conn = conectar(Path(self.tmp.name) / "memoria.sqlite3")
        criar_esquema(self.conn)
        self.conn.execute(
            """INSERT INTO fontes(nome,tipo,caminho,sha256,linhas,importado_em)
               VALUES ('teste','original','teste','x',1,'agora')"""
        )
        self.fonte = self.conn.execute("SELECT id FROM fontes").fetchone()[0]

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    def test_importa_entrada_e_preserva_origem(self):
        row = {
            "id": "1",
            "key": "common_yes",
            "ch": "是",
            "tc": "是",
            "en": "Yes",
        }
        digest = upsert_entrada(self.conn, "LocalText", row, "teste", self.fonte)
        self.assertEqual(digest, hash_texto("是"))
        saved = self.conn.execute(
            "SELECT tabela,id,chave,contexto,zh,en_oficial,origem FROM entradas"
        ).fetchone()
        self.assertEqual(tuple(saved), (
            "LocalText", "1", "common_yes", "LocalText:common_yes",
            "是", "Yes", "teste",
        ))

    def test_detecta_alteracao_do_original(self):
        row = {"id": "1", "key": "x", "ch": "甲", "en": "A"}
        upsert_entrada(self.conn, "LocalText", row, "teste", self.fonte)
        row["ch"] = "乙"
        upsert_entrada(self.conn, "LocalText", row, "teste", self.fonte)
        self.assertEqual(
            self.conn.execute("SELECT COUNT(*) FROM alteracoes_originais").fetchone()[0],
            1,
        )

    def test_aprovacao_bloqueia_sobrescrita(self):
        row = {"id": "1", "key": "x", "ch": "甲", "en": ""}
        digest = upsert_entrada(self.conn, "LocalText", row, "teste", self.fonte)
        self.assertTrue(
            registrar_traducao(
                self.conn, "LocalText", "1", "Primeiro", "historico",
                self.fonte, digest,
            )
        )
        self.conn.execute(
            """INSERT INTO aprovacoes
               (tabela,entrada_id,texto,hash_zh,aprovado_por,aprovado_em)
               VALUES ('LocalText','1','Primeiro',?,'humano','agora')""",
            (digest,),
        )
        with self.assertRaisesRegex(Exception, "protegida"):
            self.conn.execute(
                """UPDATE traducoes SET texto='Segundo'
                   WHERE tabela='LocalText' AND entrada_id='1'"""
            )

    def test_integridade(self):
        self.assertTrue(verificar(self.conn)["ok"])


if __name__ == "__main__":
    unittest.main()

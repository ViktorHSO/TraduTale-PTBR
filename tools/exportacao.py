"""Formato da exportação do jogo (ModExportData, excelEncrypt=true, exportVer 13).

Engenharia reversa verificada na Etapa 14: cabeçalho fixo de 21 bytes seguido do JSON UTF-8
somado byte a byte (mod 256) a uma chave fixa de 23 bytes repetida. A ida e volta reproduz
byte a byte os 5 arquivos instalados de Mod_a21Qjs.

Uso: python tools/exportacao.py decodificar|codificar ORIGEM DESTINO
(ORIGEM e DESTINO são pastas; processa apenas *.json; DESTINO não pode existir com arquivos.)
"""
import json
from pathlib import Path
import sys

HEADER = b"1b8bg-/%ePe]P[-/921CG"
KEY = bytes([44, 46, 63, 60, 97, 72, 46, 53, 58, 46, 76, 59, 95, 61, 45, 65,
             37, 75, 47, 68, 70, 52, 115])


def encode(plain: bytes) -> bytes:
    return HEADER + bytes((b + KEY[i % len(KEY)]) % 256 for i, b in enumerate(plain))


def decode(data: bytes) -> bytes:
    if not data.startswith(HEADER):
        raise ValueError("Cabeçalho de exportação ausente")
    body = data[len(HEADER):]
    return bytes((b - KEY[i % len(KEY)]) % 256 for i, b in enumerate(body))


def serialize(rows) -> bytes:
    """Mesmo estilo dos JSON exportados pelo editor (indent=2, UTF-8 sem escape)."""
    return json.dumps(rows, ensure_ascii=False, indent=2).encode("utf-8")


def main(argv):
    if len(argv) != 3 or argv[0] not in ("decodificar", "codificar"):
        print(__doc__)
        return 2
    mode, src, dst = argv[0], Path(argv[1]), Path(argv[2])
    if dst.exists() and any(dst.iterdir()):
        print("Destino já contém arquivos; nada foi gravado.")
        return 2
    dst.mkdir(parents=True, exist_ok=True)
    for path in sorted(src.glob("*.json")):
        raw = path.read_bytes()
        out = decode(raw) if mode == "decodificar" else encode(raw)
        back = encode(out) if mode == "decodificar" else decode(out)
        if back != raw:
            raise SystemExit(f"Ida e volta divergente: {path.name}")
        json.loads((out if mode == "decodificar" else raw).decode("utf-8"))
        (dst / path.name).write_bytes(out)
        print(path.name, len(raw), "->", len(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

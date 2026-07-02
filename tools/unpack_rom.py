#!/usr/bin/env python3
"""Extrai a ROM de Hong Kong 97 do zip No-Intro para work/hk97.sfc.

Valida o SHA1 para garantir que as demais ferramentas trabalham sobre o
dump esperado. A ROM nao e versionada (work/ esta no .gitignore).
"""
import hashlib
import sys
import zipfile
from pathlib import Path

ZIP_PATH = Path(r"S:\Roms\No-Intro\Nintendo - Super Nintendo Entertainment System"
                r"\Hong Kong '97 (Japan) (En,Ja,Zh-Hant) (CM) (Unl).zip")
EXPECTED_SHA1 = "6b518a19acea46ec62b7d7ce6604013f62a6906e"
OUT = Path(__file__).resolve().parent.parent / "work" / "hk97.sfc"


def main() -> int:
    if OUT.exists():
        data = OUT.read_bytes()
        if hashlib.sha1(data).hexdigest() == EXPECTED_SHA1:
            print(f"ok (ja existe): {OUT}")
            return 0
        print("work/hk97.sfc existe mas com SHA1 errado; re-extraindo")

    with zipfile.ZipFile(ZIP_PATH) as z:
        name = next(n for n in z.namelist() if n.lower().endswith(".sfc"))
        data = z.read(name)

    sha1 = hashlib.sha1(data).hexdigest()
    if sha1 != EXPECTED_SHA1:
        print(f"ERRO: SHA1 inesperado {sha1} (esperado {EXPECTED_SHA1})")
        return 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(data)
    print(f"ok: {OUT} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

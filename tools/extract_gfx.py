#!/usr/bin/env python3
"""Extrai os graficos do HK97 para PNG em res/gfx/ (referencia + rescomp).

Cada "tela" simula o que o jogo faz: paletas descomprimidas para a shadow
CGRAM (em camadas, offset = linha*32), tiles para VRAM, mapa sequencial
(32x28, foto linear) ou mapa comprimido. Ver docs/mapping.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hk97 import (bgr555_palette, decompress, load_rom, render_map)

OUT = Path(__file__).resolve().parent.parent / "res" / "gfx"

# paleta base carregada no boot (BG 0-7 e OBJ 8-15)
PAL_BASE = 0x84A725
PAL_LINE0 = 0x84D4E7

# fotos full-screen: (nome, tiles, paleta 16 cores, linha da paleta no mapa)
PHOTOS = [
    ("intro1",   0x84A829, 0x84D483, 1),
    ("intro2",   0x84D516, 0x84D4F3, 1),
    ("intro5",   0x86CB82, 0x86CB5E, 1),
    ("gameover", 0x87AD9A, 0x87AD76, 1),
    ("gamebg0",  0x89D1A5, 0x89D181, 1),
    ("gamebg1",  0x899BA1, 0x899B7D, 1),
    ("gamebg2",  0x8A8C6D, 0x8A8C49, 1),
    ("gamebg3",  0x8AED01, 0x8AECDD, 1),
    ("gamebg4",  0x8BBC7E, 0x8BBC5A, 1),
    ("gamebg5",  0x8BEB49, 0x8BEB25, 1),
]


def seq_map(count: int, base: int) -> list[int]:
    return [base + i for i in range(count)]


def make_shadow(rom: bytes, layers: list[tuple[int, int]]) -> bytes:
    """Aplica streams de paleta (addr, offset_bytes) na shadow de 0x200."""
    shadow = bytearray(0x200)
    for addr, off in layers:
        d = decompress(rom, addr)
        shadow[off:off + len(d)] = d
    return bytes(shadow)


def main() -> int:
    rom = load_rom()
    OUT.mkdir(parents=True, exist_ok=True)

    # --- fotos 256x224 (BG2: tiles a partir da palavra $2000, mapa
    #     sequencial 32x28 com entrada = 0x200+i e paleta na linha 1)
    for name, tiles_a, pal_a, palline in PHOTOS:
        tiles = decompress(rom, tiles_a)
        shadow = make_shadow(rom, [(PAL_BASE, 0), (pal_a, palline * 0x20)])
        pal = bgr555_palette(shadow)
        # como no jogo (rect $B757): indice de tile = posicao (0..0x37F),
        # relativo a base de chars do BG2 — indices cabem nos 10 bits.
        tmap = seq_map(32 * 28, palline << 10)
        img = render_map(tiles, tmap, pal, 32, 28, tile_base_word=0)
        img.save(OUT / f"{name}.png")
        print(f"{name}.png  ({len(tiles):#x} bytes de tiles)")

    # --- tileset de sprites/titulo ($84:8600 -> VRAM $0000, 16KB, 512 tiles)
    #     folha 32x16 tiles com a paleta OBJ linha 8 (= A725 linha 0)
    tiles = decompress(rom, 0x848600)
    shadow = make_shadow(rom, [(PAL_LINE0, 0), (PAL_BASE, 0), (PAL_BASE, 0x100)])
    pal = bgr555_palette(shadow)
    n = len(tiles) // 32
    for pl in (8, 9, 10, 11):
        tmap = seq_map(n, 0x000 | (pl << 10))
        img = render_map(tiles, tmap, pal, 32, (n + 31) // 32,
                         tile_base_word=0)
        img.save(OUT / f"sprites_pal{pl}.png")
    print(f"sprites_pal8..11.png  ({n} tiles)")

    # --- paletas de referencia (dump texto)
    with open(OUT / "palettes.txt", "w") as f:
        for name, _, pal_a, _ in PHOTOS:
            d = decompress(rom, pal_a)
            cols = bgr555_palette(d)
            f.write(f"{name}: " + " ".join(
                f"#{r:02x}{g:02x}{b:02x}" for r, g, b in cols) + "\n")
    print("palettes.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())

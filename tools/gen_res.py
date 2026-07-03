#!/usr/bin/env python3
"""Converte os assets extraidos para os formatos do rescomp em res/md/.

- fotos (fundos de jogo e telas compostas): PNG indexado <=16 cores
- camadas de texto: PNG indexado 4 cores (indice 0 = transparente)
- folhas de sprite por anim (frames em faixa horizontal, celula fixa,
  paleta compartilhada de 16 cores, indice 0 transparente)
- digitos do placar (10 x 16x16, da tabela $B601)
Roda depois de extract_gfx/extract_screens/extract_anims.
"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hk97 import bgr555_palette, decompress, load_rom, lorom, snes_tile_4bpp

ROOT = Path(__file__).resolve().parent.parent
GFX = ROOT / "res" / "gfx"
MD = ROOT / "res" / "md"


def to_indexed(img: Image.Image, ncol: int, transparent0: bool
               ) -> Image.Image:
    """RGB(A) -> P com <= ncol cores; se transparent0, indice 0 = furo."""
    rgb = img.convert("RGB")
    if transparent0:
        # pixels transparentes/pretos viram indice 0
        mask = None
        if img.mode == "RGBA":
            mask = img.getchannel("A").point(lambda a: 255 if a else 0)
        q = rgb.quantize(colors=ncol - 1, method=Image.Quantize.FASTOCTREE)
        # re-monta com indice deslocado em +1 e 0 reservado
        pal = q.getpalette()[: (ncol - 1) * 3]
        out = Image.new("P", img.size, 0)
        out.putpalette([255, 0, 255] + pal + [0] * (768 - 3 - len(pal)))
        qpx = q.load()
        opx = out.load()
        mpx = mask.load() if mask else None
        for y in range(img.height):
            for x in range(img.width):
                opaque = mpx[x, y] if mpx else (rgb.getpixel((x, y))
                                                != (0, 0, 0))
                if opaque:
                    opx[x, y] = qpx[x, y] + 1
        return out
    n = len(set(rgb.getdata()))
    q = rgb.quantize(colors=min(ncol, max(n, 2)),
                     method=Image.Quantize.FASTOCTREE)
    return q


def main() -> int:
    MD.mkdir(parents=True, exist_ok=True)
    rom = load_rom()

    # ---- fundos do jogo (16 cores exatas). Durante o gameplay o original
    # subtrai COLDATA (R=24,G=16,B=8 em 5 bits) do BG2 (CGADSUB $82) —
    # baka a subtracao na paleta. A paleta crua vira strip PNG p/ o flash
    # do boss (que modula essa subtracao).
    SUB = (24 * 8, 16 * 8, 8 * 8)
    photos = ["gamebg0", "gamebg1", "gamebg2", "gamebg3", "gamebg4",
              "gamebg5"]
    for name in photos:
        img = Image.open(GFX / f"{name}.png")
        idx = to_indexed(img, 16, False)
        pal = idx.getpalette()[:48]
        raw = Image.new("P", (16, 1))
        raw.putpalette(pal + [0] * (768 - 48))
        raw.putdata(list(range(16)))
        raw.save(MD / f"{name}_rawpal.png")
        dark = [max(0, v - SUB[i % 3]) for i, v in enumerate(pal)]
        idx.putpalette(dark + [0] * (768 - 48))
        idx.save(MD / f"{name}.png")
    screens = ["intro1", "intro2_l0", "intro3_l0", "intro4_l0", "intro5_l0",
               "lang3_1", "lang3_2", "gameover1"]
    for name in screens:
        img = Image.open(GFX / "screens" / "layers" / f"{name}_photo.png")
        to_indexed(img, 16, False).save(MD / f"{name.replace('_l0','')}_photo.png")

    # ---- camadas de texto (4 cores, indice 0 transparente)
    texts = (["langselect"]
             + [f"story{p}_l{l}" for p in (1, 2, 3) for l in (0, 1, 2)]
             + [f"intro{p}_l{l}" for p in (2, 3, 4, 5) for l in (0, 1, 2)]
             + ["intro1", "lang3_1", "lang3_2",
                "gameover1", "gameover2", "gameover3", "game_hud_bg0"])
    for name in texts:
        img = Image.open(GFX / "screens" / "layers" / f"{name}_text.png")
        # magenta -> transparente
        rgba = img.convert("RGBA")
        px = rgba.load()
        for y in range(rgba.height):
            for x in range(rgba.width):
                if px[x, y][:3] == (255, 0, 255):
                    px[x, y] = (0, 0, 0, 0)
        to_indexed(rgba, 4, True).save(MD / f"txt_{name}.png")

    # ---- folhas de sprite por anim (paleta compartilhada)
    meta = json.loads((ROOT / "docs" / "anims.json").read_text())["shared"]
    frames_by_anim = {}
    allcolors: set = set()
    for a, frames in meta["anims"].items():
        imgs = []
        for fi in range(len(frames)):
            im = Image.open(GFX / "anim" / f"a{int(a):02X}_f{fi}.png")
            imgs.append(im.convert("RGBA"))
            for p in im.convert("RGBA").getdata():
                if p[3]:
                    allcolors.add(p[:3])
        frames_by_anim[int(a)] = imgs
    print(f"cores unicas de sprites: {len(allcolors)}")
    # paleta compartilhada
    palimg = Image.new("RGB", (len(allcolors), 1))
    palimg.putdata(list(allcolors))
    if len(allcolors) > 15:
        palimg = palimg.quantize(colors=15,
                                 method=Image.Quantize.FASTOCTREE
                                 ).convert("RGB")
    shared = list(dict.fromkeys(palimg.getdata()))[:15]

    def nearest(c):
        return min(range(len(shared)),
                   key=lambda i: sum((a - b) ** 2
                                     for a, b in zip(shared[i], c))) + 1

    lut: dict = {}
    for a, imgs in sorted(frames_by_anim.items()):
        cw = max((im.width + 7) // 8 * 8 for im in imgs)
        ch = max((im.height + 7) // 8 * 8 for im in imgs)
        sheet = Image.new("P", (cw * len(imgs), ch), 0)
        flat = [v for c in shared for v in c]
        sheet.putpalette([255, 0, 255] + flat
                         + [0] * (768 - 3 - len(flat)))
        spx = sheet.load()
        for fi, im in enumerate(imgs):
            ipx = im.load()
            for y in range(im.height):
                for x in range(im.width):
                    r, g, b, alpha = ipx[x, y]
                    if alpha:
                        key = (r, g, b)
                        if key not in lut:
                            lut[key] = nearest(key)
                        spx[fi * cw + x, y] = lut[key]
        sheet.save(MD / f"spr_a{a:02X}.png")
        print(f"spr_a{a:02X}.png  celula {cw}x{ch}, {len(imgs)} frames")

    # ---- "PRESS START" (menu agora confirma so com Start)
    from PIL import ImageDraw, ImageFont
    try:
        fnt = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14)
    except OSError:
        fnt = ImageFont.load_default()
    tmp = Image.new("RGB", (160, 16), (0, 0, 0))
    dr = ImageDraw.Draw(tmp)
    msg = "PRESS  START"
    box = dr.textbbox((0, 0), msg, font=fnt)
    tw = ((box[2] - box[0]) + 7) // 8 * 8
    # indice 2 = branco (mesmo indice do texto do menu na paleta PAL2)
    ps = Image.new("P", (tw, 16), 0)
    ps.putpalette([255, 0, 255, 0, 0, 0, 255, 255, 255] + [0] * (768 - 9))
    psd = ImageDraw.Draw(ps)
    psd.text((0, 1), msg, fill=2, font=fnt)
    ps.save(MD / "press_start.png")
    print("press_start.png")

    # ---- digitos do placar (tabela $B601: 4 words por digito, 2x2 tiles)
    # entradas usam a linha de paleta 5 (ex.: $1402 -> pal=(e>>10)&7 = 5)
    tiles = decompress(rom, 0x848600)
    palraw = decompress(rom, 0x84A725)
    pal = bgr555_palette(palraw)[5 * 16:6 * 16]
    dig = Image.new("P", (16 * 10, 16), 0)
    flat = [v for c in pal[:16] for v in c]
    dig.putpalette(flat + [0] * (768 - len(flat)))
    dpx = dig.load()
    for d in range(10):
        o = lorom(0x80B601) + d * 8
        entries = [rom[o + i * 2] | rom[o + i * 2 + 1] << 8
                   for i in range(4)]
        for pos, e in enumerate(entries):
            # ordem $B561: TL, TL+? -> (addr,+1,+0x20,+0x21) = TL,TR,BL,BR
            tx = (pos & 1) * 8
            ty = (pos >> 1) * 8
            px8 = snes_tile_4bpp(tiles, (e & 0x3FF) * 32)
            for y in range(8):
                for x in range(8):
                    c = px8[y][x]
                    dpx[d * 16 + tx + x, ty + y] = c
    dig.save(MD / "digits.png")
    print("digits.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())

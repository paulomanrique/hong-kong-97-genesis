#!/usr/bin/env python3
"""Gera os assets do "modo cheteiro" (easter egg, mesmo do xevious-genesis).

Entradas (res/egg/, assets do canal): avatar.jpg, logo.png, sound.mp3.
Saidas:
  res/md/egg_avatar.png   avatar 128x128, 16 cores (plano B, PAL0)
  res/md/egg_overlay.png  256x224: logo topo + frase embaixo, indice 0
                          transparente (plano A, PAL2)
  res/music/cheteiro.wav  jingle 8kHz mono (via ffmpeg)
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
EGG = ROOT / "res" / "egg"
MD = ROOT / "res" / "md"
MUS = ROOT / "res" / "music"


def main() -> int:
    MD.mkdir(parents=True, exist_ok=True)
    MUS.mkdir(parents=True, exist_ok=True)

    # ---- avatar central 128x128, 15 cores + indice 0 = PRETO (o indice 0
    # da paleta vira a cor de backdrop da tela -> precisa ser preto)
    av = Image.open(EGG / "avatar.jpg").convert("RGB")
    av = av.resize((128, 128), Image.LANCZOS)
    q = av.quantize(colors=15, method=Image.Quantize.MEDIANCUT)
    pal15 = q.getpalette()[:45]
    out_av = Image.new("P", av.size, 0)
    out_av.putpalette([0, 0, 0] + pal15 + [0] * (768 - 3 - len(pal15)))
    qp = q.load()
    op = out_av.load()
    for y in range(128):
        for x in range(128):
            op[x, y] = qp[x, y] + 1
    out_av.save(MD / "egg_avatar.png")
    print("egg_avatar.png")

    # ---- overlay 256x224: logo (topo) + "Eu sou cheteiro!!!" (base)
    ov = Image.new("RGBA", (256, 224), (0, 0, 0, 0))
    logo = Image.open(EGG / "logo.png").convert("RGBA")
    # o PNG do logo tem fundo cinza-claro opaco: chroma key (claro e
    # dessaturado -> transparente)
    lp = logo.load()
    for y in range(logo.height):
        for x in range(logo.width):
            r, g, b, a = lp[x, y]
            if min(r, g, b) > 150 and max(r, g, b) - min(r, g, b) < 40:
                lp[x, y] = (0, 0, 0, 0)
    lw = 200
    lh = round(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    ov.alpha_composite(logo, ((256 - lw) // 2, 10))
    draw = ImageDraw.Draw(ov)
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    msg = "Eu sou cheteiro!!!"
    box = draw.textbbox((0, 0), msg, font=font)
    tw = box[2] - box[0]
    draw.text(((256 - tw) // 2, 192), msg, fill=(255, 222, 0), font=font)

    # indexado com 0 transparente
    rgb = ov.convert("RGB")
    q = rgb.quantize(colors=15, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[:45]
    out = Image.new("P", ov.size, 0)
    out.putpalette([255, 0, 255] + pal + [0] * (768 - 3 - len(pal)))
    qpx = q.load()
    opx = out.load()
    apx = ov.getchannel("A").load()
    for y in range(224):
        for x in range(256):
            if apx[x, y] > 64:
                opx[x, y] = qpx[x, y] + 1
    out.save(MD / "egg_overlay.png")
    print("egg_overlay.png")

    # ---- jingle: mp3 -> wav 8kHz mono s16
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
                    "-i", str(EGG / "sound.mp3"),
                    "-ar", "8000", "-ac", "1", "-c:a", "pcm_s16le",
                    str(MUS / "cheteiro.wav")], check=True)
    print("cheteiro.wav")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Generate the easter-egg assets (channel-branded, like xevious-genesis).

Inputs (res/egg/, channel assets): avatar.jpg, logo.png, sound.mp3.
Outputs:
  res/md/egg_avatar.png      128x128 avatar, 16 colors (plane B, PAL0)
  res/md/egg_overlay.png     256x224: logo on top + catchphrase below,
                             index 0 transparent (plane A, PAL2)
  res/music/egg_jingle.wav   8kHz mono jingle (via ffmpeg)
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
EGG = ROOT / "res" / "egg"
MD = ROOT / "res" / "md"
MUS = ROOT / "res" / "music"

# displayed catchphrase (channel content, intentionally kept as-is)
CATCHPHRASE = "Eu sou cheteiro!!!"


def main() -> int:
    MD.mkdir(parents=True, exist_ok=True)
    MUS.mkdir(parents=True, exist_ok=True)

    # ---- 128x128 center avatar, 15 colors + index 0 = BLACK (palette
    # index 0 becomes the screen backdrop color -> must be black)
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

    # ---- 256x224 overlay: logo (top) + catchphrase (bottom)
    ov = Image.new("RGBA", (256, 224), (0, 0, 0, 0))
    logo = Image.open(EGG / "logo.png").convert("RGBA")
    # the logo PNG has an opaque light-gray background: chroma key it
    # (bright and desaturated -> transparent)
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
    box = draw.textbbox((0, 0), CATCHPHRASE, font=font)
    tw = box[2] - box[0]
    draw.text(((256 - tw) // 2, 192), CATCHPHRASE, fill=(255, 222, 0),
              font=font)

    # indexed with 0 transparent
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

    # ---- jingle: mp3 -> 8kHz mono s16 wav
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
                    "-i", str(EGG / "sound.mp3"),
                    "-ar", "8000", "-ac", "1", "-c:a", "pcm_s16le",
                    str(MUS / "egg_jingle.wav")], check=True)
    print("egg_jingle.wav")
    return 0


if __name__ == "__main__":
    sys.exit(main())

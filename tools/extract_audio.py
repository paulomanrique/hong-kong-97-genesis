#!/usr/bin/env python3
"""Extrai e decodifica o sample BRR da musica do HK97 -> WAV.

O jogo tem um unico sample (loop infinito da musica), sem SFX.
Upload IPL: driver em APU $0800, DIR em $3C00 (start=loop=$3C10),
dados BRR em $3C10 (0x60AE bytes). Taxa: 8000 Hz — medida por
autocorrelacao do audio dumpado do SNES no BizHawk (loop de 5.61s,
44000 samples => 7846 Hz ~ nominal 8000).

Uso: python tools/extract_audio.py [--rate 8000]
"""
import argparse
import struct
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hk97 import load_rom

BRR_FILE_OFF = 0x78C9E          # dados do bloco IPL (header 4 bytes antes)
BRR_LEN = 0x60AE
OUT_DIR = Path(__file__).resolve().parent.parent / "res" / "music"


def decode_brr(data: bytes) -> list[int]:
    """Decodifica blocos BRR de 9 bytes (filtros 0-3) para PCM 16-bit."""
    out: list[int] = []
    p1 = p2 = 0
    for boff in range(0, len(data) - 8, 9):
        hdr = data[boff]
        shift = hdr >> 4
        filt = (hdr >> 2) & 3
        for i in range(8):
            byte = data[boff + 1 + i]
            for nib in (byte >> 4, byte & 0xF):
                s = nib - 16 if nib >= 8 else nib
                if shift <= 12:
                    v = (s << shift) >> 1
                else:
                    v = (-2048 if s < 0 else 0)  # shift invalido
                if filt == 1:
                    v += p1 + (-p1 >> 4)
                elif filt == 2:
                    v += (p1 << 1) + ((-((p1 << 1) + p1)) >> 5) \
                        - p2 + (p2 >> 4)
                elif filt == 3:
                    v += (p1 << 1) + ((-(p1 + (p1 << 2) + (p1 << 3))) >> 6) \
                        - p2 + (((p2 << 1) + p2) >> 4)
                v = max(-32768, min(32767, v))
                # wrap de 15 bits do hardware (clamp ja cobre o audivel)
                p2, p1 = p1, v
                out.append(v)
        if hdr & 1:                      # flag END
            break
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rate", type=int, default=8000)
    args = ap.parse_args()

    rom = load_rom()
    pcm = decode_brr(rom[BRR_FILE_OFF:BRR_FILE_OFF + BRR_LEN])
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    wav_path = OUT_DIR / "music.wav"
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(args.rate)
        w.writeframes(struct.pack(f"<{len(pcm)}h", *pcm))
    dur = len(pcm) / args.rate
    print(f"{wav_path}  ({len(pcm)} samples @ {args.rate} Hz = {dur:.2f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# Hong Kong 97 — Sega Mega Drive / Genesis Port

A complete port of *Hong Kong 97* (SNES, HappySoft, 1995) to the Mega
Drive, written in **C with SGDK 2.11** and reimplemented from a custom
disassembly of the original ROM.

**▶ Download the ready-to-play ROM:**
https://sirvh.itch.io/hong-kong-97-genesis

> **This repository contains no bytes of the original ROM.** Graphics,
> music and tables are extracted from your own copy of the game at build
> time by a Python pipeline. Without the original ROM, the project does
> not compile.

## The port

Everything the original does, the port does — including the things it
does wrong, on purpose:

- The 6 gameplay background photos, all the story/intro/game-over screens
  in **3 languages** (日本語 / 中文 / English) and the hidden screens of
  the menu's 4th option.
- Gameplay **color math** (the dark-blue tint of the backgrounds) baked
  into the palettes, with the screen flash on the boss's entrance.
- A boss faithful to the disassembly: it hovers, sweeps the screen, dives
  when aligned with the player, climbs back and repeats. 32 HP.
- Enemy spawner driven by the original tables (positions, types, delays),
  trap items included.
- Per-animation hitboxes with the exact edges from the original tables.
- Music: the 5.5s loop extracted from the SPC's BRR and played at 8 kHz —
  a rate **measured** from hardware by autocorrelation, not guessed. No
  sound effects, faithful to the original (it has none).
- Score in Chinese numerals that counts **in base 9**, with the digit
  3→4 carry bug preserved. Jank is heritage.

## Controls

| Where | Button | Action |
|---|---|---|
| Language menu | D-pad ↑↓ | pick language |
| | A/B/C/Start | confirm |
| Title screen | Start | begin |
| Stories/intro | any button | advance |
| Game | D-pad | move Chin |
| | A/B/C | shoot (max 4 on screen) |

## Building from scratch

Prerequisites: [SGDK 2.11](https://github.com/Stephane-D/SGDK) at
`C:\SGDK`, Python 3 + Pillow, a JDK (for rescomp), ffmpeg, and your own
copy of the original SNES ROM.

### The correct ROM

The pipeline validates the SHA-1 and rejects any other dump. It is the
**No-Intro** dump (Nintendo - Super Nintendo Entertainment System):

| Field | Value |
|---|---|
| Name (No-Intro) | `Hong Kong '97 (Japan) (En,Ja,Zh-Hant) (CM) (Unl).sfc` |
| Size | 524,288 bytes (4 Mbit, LoROM, no copier header) |
| CRC32 | `C6A95816` |
| MD5 | `0C9D4BCF530DC77E07308B7FD201389C` |
| SHA-1 | `6B518A19ACEA46EC62B7D7CE6604013F62A6906E` |

Point the zip path in `tools/unpack_rom.py` at your copy (it accepts the
No-Intro zip with the `.sfc` inside).

```powershell
python tools\unpack_rom.py        # extract/validate the ROM -> work/
python tools\trace65816.py work\hk97.sfc -o disasm\hk97_trace.asm
python tools\extract_gfx.py       # background photos (exact 16 colors)
python tools\extract_screens.py   # every screen, pixel-perfect
python tools\extract_anims.py     # 61 sprite frames + metadata
python tools\extract_audio.py     # BRR -> 8kHz WAV
python tools\gen_res.py           # indexed PNGs for rescomp
python tools\gen_tables.py        # gameplay tables -> C
python tools\gen_egg.py           # channel-branded extras
.\build.ps1                       # -> out/Hong Kong 97 Genesis - Beta 01.bin
```

## Automated tests

The Lua scripts under `tools/bh_*.lua` run the ROM in BizHawk (not
bundled; extract it into `tools/bizhawk/`), walking menu → stories →
title → game → game over with a screenshot at each milestone:

```powershell
tools\bizhawk\EmuHawk.exe --lua=tools\bh_test.lua work\rom.gen
```

Note: the ROM must have a `.gen`/`.md` extension — with `.bin`, BizHawk
opens a platform-selection dialog and stalls the automation. `bh_ref.lua`
runs the original SNES ROM for side-by-side comparison.

## Layout

```
src/        port C code (main = screen flow, game = gameplay)
src/boot/   ROM header
tools/      65816 tracer, LZSS decompressor, extractors, Lua tests
res/        resources.res + author-owned assets; md/ and music/ are generated
docs/       mapping.md (disassembly -> port), anims.json, lessons learned
disasm/     generated trace (not versioned)
```

## How it was made

Method summary (details in [`docs/mapping.md`](docs/mapping.md) and
lessons in [`docs/lessons-next-port.md`](docs/lessons-next-port.md)):

1. **Custom 65816 tracer** (`tools/trace65816.py`): recursive-descent
   disassembly from the vectors, tracking REP/SEP to size immediates,
   with jump tables fed in manually.
2. **Reverse-engineered the formats**: custom 4-mode LZSS compressor,
   48-slot object system, screen scripts, a text renderer that uses a
   2bpp plane as a framebuffer, the SPC700 sound driver.
3. **Python screen simulator**: emulates VRAM/CGRAM/WRAM and the game's
   load primitives to generate every screen pixel-perfect — which become
   the rescomp assets.
4. **Reimplementation in C** using the constants and tables extracted
   from the ROM (never eyeballed values).
5. **Side-by-side verification** against the SNES ROM running in the same
   emulator, down to audio measurement by autocorrelation of dumped WAV.

## License and legal

The code in this repository (reimplementation, tools, scripts) is **MIT**
— see [`LICENSE`](LICENSE). Use it however you like.

*Hong Kong 97* is the work of its original authors. This repository does
not contain or redistribute any of the game's assets: graphics, music and
tables are extracted from **your** copy of the ROM at build time. A few
author-owned, channel-branded assets under `res/` are trademarks of the
port's author and are not covered by the MIT license.

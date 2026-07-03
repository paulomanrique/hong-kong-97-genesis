# Hong Kong 97 — Port para Sega Mega Drive / Genesis

Conversão de *Hong Kong 97* (SNES, HappySoft 1995, unlicensed) para Mega
Drive, em **C com SGDK 2.11**, reimplementada a partir do disassembly da ROM
original. Uso pessoal; a ROM original e os assets extraídos dela **não são
versionados** (os scripts leem o zip No-Intro e geram tudo em build).

- Fonte de verdade: `disasm/hk97_trace.asm` (gerado) + `docs/mapping.md`
  (mapa completo: fluxo, sistema de objetos, spawner, colisões, formatos).
- Vídeo: H32 (256×224), foto no Plane B (PAL0), texto pré-renderizado no
  Plane A (PAL2), sprites (PAL1), placar em numerais chineses (PAL3).
- Áudio: o único áudio do jogo é o loop de 2,75s da música, extraído do
  BRR do SPC e tocado via driver PCM do SGDK em loop infinito. Sem SFX
  (fiel ao original).

## Build (do zero)

```powershell
python tools\unpack_rom.py        # extrai/valida a ROM (SHA1) p/ work/
python tools\trace65816.py work\hk97.sfc -o disasm\hk97_trace.asm
python tools\extract_gfx.py       # fotos 16 cores -> res/gfx/
python tools\extract_screens.py   # 29 telas pixel-perfect + camadas
python tools\extract_anims.py     # 61 frames de sprite + docs/anims.json
python tools\extract_audio.py     # BRR -> res/music/music.wav
python tools\gen_res.py           # PNGs indexados p/ rescomp em res/md/
python tools\gen_tables.py        # tabelas de gameplay -> src/game_tables.h
python tools\gen_egg.py           # modo cheteiro (res/egg -> md/, usa ffmpeg)
.\build.ps1                       # SGDK -> out/rom.bin
```

Pré-requisitos: SGDK em `C:\SGDK`, Python 3 + Pillow, JDK.

## Teste automatizado

```powershell
Copy-Item out\rom.bin work\rom.gen
tools\bizhawk\EmuHawk.exe --lua=tools\bh_test.lua work\rom.gen
```

Percorre menu → histórias → intro → gameplay → game over tirando
screenshots em `work/bh_*.png`. (BizHawk em `tools/bizhawk/`, gitignored;
a extensão precisa ser `.gen`/`.md`, `.bin` abre diálogo de plataforma.)

## Estrutura

```
src/        C do port (main = telas/fluxo, game = gameplay)
res/        resources.res + md/ music/ gerados (gitignored)
tools/      tracer 65816, descompressor LZSS, extratores, Lua de teste
docs/       mapping.md (disasm -> port), anims.json
disasm/     trace gerado (gitignored)
```

## Status / TODO

Funcional de ponta a ponta: menu de idiomas (4 opções, incl. telas "CM"),
3 histórias × 3 idiomas, 5 páginas de intro com fotos, gameplay (spawner
fiel às tabelas, 3 tipos de inimigo, veículo, boss com 32 HP e flash de
COLDATA, itens troll, placar base-9 com o bug original do dígito 3, color
math dos fundos, hitboxes exatas), game over com as 3 telas, música a
8 kHz (taxa medida do SNES). Extra: **modo cheteiro** — código Konami
(U U D D L R L R B A) na tela de idiomas mostra o egg do canal e liga
Chin invisível + turbo no A + invulnerável. TODO: paleta dedicada p/
sprites do boss (92 cores quantizadas em 15).

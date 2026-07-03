# Hong Kong 97 — Port para Sega Mega Drive / Genesis

Conversão completa de *Hong Kong 97* (SNES, HappySoft, 1995) para Mega
Drive, escrita em **C com SGDK 2.11** e reimplementada a partir de um
disassembly próprio da ROM original.

> **Este repositório não contém nenhum byte da ROM original.** Gráficos,
> música e tabelas são extraídos da sua cópia do jogo em tempo de build,
> por um pipeline em Python. Sem a ROM original, o projeto não compila.

## O port

Tudo que o original faz, o port faz — incluindo o que ele faz de errado,
de propósito:

- As 6 fotos de fundo do gameplay, todas as telas de história/intro/game
  over nos **3 idiomas** (日本語 / 中文 / English) e as telas secretas da
  4ª opção do menu.
- **Color math** do gameplay (o tom azul-escuro dos fundos) bakado nas
  paletas, com o flash de tela na entrada do boss.
- Boss fiel ao disassembly: paira, varre a tela, mergulha quando alinha
  com o player, volta e repete. 32 de HP.
- Spawner de inimigos dirigido pelas tabelas originais (posições, tipos,
  delays), itens-armadilha inclusos.
- Hitboxes por animação com as bordas exatas das tabelas originais.
- Música: o loop de 5,5s extraído do BRR do SPC e tocado a 8 kHz — taxa
  **medida** do hardware por autocorrelação, não chutada. Sem efeitos
  sonoros, fiel ao original (não há nenhum).
- Placar em numerais chineses que conta **em base 9**, com o bug de
  carry do dígito 3→4 preservado. Jank é patrimônio.

E um extra que o original não tem:

## Modo cheteiro 🥚

Na tela de título (a do logo, com PRESS START piscando):

```
↑ ↑ ↓ ↓ ← → ← → B A
```

Toca o jingle, mostra quem manda, e liga: **invencibilidade** + **turbo
segurando A**. A tela de título volta a cada game over, então nunca é
tarde para trapacear.

## Controles

| Onde | Botão | Ação |
|---|---|---|
| Menu de idiomas | D-pad ↑↓ | escolhe idioma |
| | A/B/C/Start | confirma |
| Tela de título | Start | começa |
| Histórias/intro | qualquer botão | avança |
| Jogo | D-pad | move o Chin |
| | A/B/C | atira (máx. 4 na tela) |
| | A segurado | turbo (só no modo cheteiro) |

## Compilando do zero

Pré-requisitos: [SGDK 2.11](https://github.com/Stephane-D/SGDK) em
`C:\SGDK`, Python 3 + Pillow, JDK (para o rescomp), ffmpeg (só para o
easter egg), e a sua cópia da ROM original do SNES.

### A ROM correta

O pipeline valida o SHA1 e recusa qualquer outro dump. É o dump do
conjunto **No-Intro** (Nintendo - Super Nintendo Entertainment System):

| Campo | Valor |
|---|---|
| Nome (No-Intro) | `Hong Kong '97 (Japan) (En,Ja,Zh-Hant) (CM) (Unl).sfc` |
| Tamanho | 524.288 bytes (4 Mbit, LoROM, sem copier header) |
| CRC32 | `C6A95816` |
| MD5 | `0C9D4BCF530DC77E07308B7FD201389C` |
| SHA-1 | `6B518A19ACEA46EC62B7D7CE6604013F62A6906E` |

Ajuste o caminho do zip em `tools/unpack_rom.py` para onde estiver a sua
cópia (aceita o zip do No-Intro com o `.sfc` dentro).

```powershell
python tools\unpack_rom.py        # extrai/valida a ROM -> work/
python tools\trace65816.py work\hk97.sfc -o disasm\hk97_trace.asm
python tools\extract_gfx.py       # fotos de fundo (16 cores exatas)
python tools\extract_screens.py   # todas as telas, pixel-perfect
python tools\extract_anims.py     # 61 frames de sprite + metadados
python tools\extract_audio.py     # BRR -> WAV 8kHz
python tools\gen_res.py           # PNGs indexados p/ o rescomp
python tools\gen_tables.py        # tabelas de gameplay -> C
python tools\gen_egg.py           # assets do modo cheteiro
.\build.ps1                       # -> out/Hong Kong 97 Genesis - Beta 01.bin
```

## Testes automatizados

Os scripts Lua em `tools/bh_*.lua` rodam a ROM no BizHawk (não incluso;
extraia em `tools/bizhawk/`) percorrendo menu → histórias → título →
jogo → game over com screenshots em cada marco:

```powershell
tools\bizhawk\EmuHawk.exe --lua=tools\bh_test.lua work\rom.gen
```

Atenção: a ROM precisa ter extensão `.gen`/`.md` — com `.bin` o BizHawk
abre um diálogo de escolha de plataforma e trava a automação. O
`bh_ref.lua` roda a ROM SNES original para comparação lado a lado, e o
`bh_egg.lua` valida o modo cheteiro.

## Estrutura

```
src/        C do port (main = fluxo de telas, game = gameplay)
src/boot/   header da ROM
tools/      tracer 65816, descompressor LZSS, extratores, testes Lua
res/        resources.res + egg/ (assets do canal); md/ e music/ são gerados
docs/       mapping.md (disassembly -> port), anims.json, lições aprendidas
disasm/     trace gerado (não versionado)
```

## Como foi feito

Resumo do método (detalhes em [`docs/mapping.md`](docs/mapping.md) e
lições em [`docs/recado-proximo-port.md`](docs/recado-proximo-port.md)):

1. **Tracer 65816 próprio** (`tools/trace65816.py`): disassembly por
   descida recursiva a partir dos vetores, rastreando REP/SEP para
   dimensionar imediatos, com jump tables alimentadas manualmente.
2. **Engenharia reversa dos formatos**: compressor LZSS custom de 4
   modos, sistema de objetos de 48 slots, scripts de tela, renderer de
   texto que usa um plano 2bpp como framebuffer, driver de som SPC700.
3. **Simulador de telas em Python**: emula VRAM/CGRAM/WRAM e os
   primitivos de carga do jogo para gerar cada tela pixel-perfect — que
   viram os assets do rescomp.
4. **Reimplementação em C** usando as constantes e tabelas extraídas do
   ROM (nunca valores "de olho").
5. **Verificação lado a lado** com a ROM SNES rodando no mesmo emulador,
   até medição de áudio por autocorrelação de WAV dumpado.

## Licença e legal

O código deste repositório (reimplementação, ferramentas, scripts) é
**MIT** — veja [`LICENSE`](LICENSE). Use como quiser.

*Hong Kong 97* é obra de seus autores originais. Este repositório não
contém nem redistribui nenhum asset do jogo: gráficos, música e tabelas
são extraídos da **sua** cópia da ROM em tempo de build. Os arquivos em
`res/egg/` (avatar, logo e jingle do canal pixelpuro) são marca do autor
do port e não fazem parte da licença MIT.

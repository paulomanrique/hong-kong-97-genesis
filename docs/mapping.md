# Hong Kong 97 — mapa do disassembly → port C/SGDK

Fonte: `disasm/hk97_trace.asm` (gerado por `tools/trace65816.py` a partir de
`work/hk97.sfc`). Endereços SNES em LoROM (`file = (bank&0x7F)*0x8000 + addr-0x8000`).

## Fluxo geral (estado da máquina)

```
RESET ($8000) → init → upload SPC ($CABB, driver em $8F:8000) → play cmd $01
  → TITLE+LANG+HISTÓRIA ($BC65)
       título (tiles $84:8600 → VRAM $0000; pal $84:D4E7 + $84:A725)
       seleção de idioma: obj tipo 6 (cursor, tabela $80:BD01 = X 0x38,
         4 opções Y 0x95/A5/B5/C5); $1252 = idioma (0=Zh?,1=?,2=?,3=especial)
       se $1252==3: telas extra $C04F (2 páginas) e $1252=0
       história: 3 páginas por idioma (Story1/2/3_* em $BD15/$BD46/$BD77)
  → PÁGINAS INTRO ($C0BF): 5 fotos com texto ($C2CF,$C373,$C41A,$C529,$C61F)
       1ª página espera 600 frames ($C8E3 #$0258) c/ botão; se botão nas
       demais volta ao modo "com espera FFFF"; senão auto-avança 240 frames
  → GAMEPLAY (L_80826B)
  → GAME OVER ($C7E8: foto $87:AD9A, depois foto grande banco $09 s/ compressão,
       textos $92EF/$9399) → volta às PÁGINAS INTRO (loop $81AA)
```

## Infra (equivalentes SGDK)

| SNES | O quê | SGDK |
|---|---|---|
| NMI $83DC | processa fila DMA, OAM DMA ($09A1, 136 sprites), CGRAM DMA ($0BC0) | `SYS_doVBlankProcess()` |
| $82ED/$833F | fila de DMA p/ VRAM (descritores em $0DC4, 10 bytes) | `VDP_loadTileData`/rescomp |
| $83B3/$83C3 | espera vblank | `VDP_waitVSync()` |
| $818004/$818021 | fade out/in (INIDISP $9E, 15 passos, 1/frame) | `PAL_fadeOut/In` |
| $81803F | joypad: held $AE, pressed $B0, SOCD-clean, autorepeat $B4 (delay 10, rate 3) | `JOY_readJoypad` |
| $9DB8/$9DCE | descompressor LZSS custom (ver abaixo) | feito offline em `tools/` |
| $B460/$B484/$B500 | placar: 9 dígitos BCD $1244-$124C; $124D=pontos pendentes, injeta 1/frame; dígito = 2 tiles 8x16 em ($124E,$1250)=(0x0C,0x01) | contador u32 + tiles |
| $C8E3 | espera N frames ou botão ($FFFF = só botão) | helper C |

## Sistema de objetos (48 slots)

Arrays paralelos indexados pelo slot X (0=player):
`$0100`=flags (bit7 ativo, bit5 anim-done, bit4 colide, bit1 invisível),
`$0130`=tipo, `$0160`=anim id, `$0190`=frame da anim, `$01C0`=timer frame,
`$01F0/$0790`=X lo/hi, `$0220/$07C0`=Y lo/hi, `$0250`=índice OAM,
`$02E0`=anim alternativa, hitbox: `$0430/$0460`=offset, `$0490/$04C0`=tamanho
(nibbles da tabela de anim), sprite tiles `$0880/$08B0`=offset desenho,
`$08E0/$0910`=tamanho, `$05B0`=prioridade/tamanho OAM, `$0940/$05E0/$06A0` =
campos livres por tipo. Spawn: `$9C2E` (A=tipo|anim<<8, $00=X, $03=Y).
Anim: tabelas `$8A15` (bank), `$8A24/$8A33` (ptr lo/hi), 15 tipos; scripts de
anim com duração/frames; `$8AE7` = override p/ anims dinâmicas em WRAM $7E.

### Tipos

| # | O quê | Comportamento (por frame) |
|---|---|---|
| 0 | Player (Chin) | $0ED6: 0=vivo, 2=piscando ($0EDC=480f), 1/3=morto. Move 2px, X 0x10-0xF0, Y 0x28-0xE0. Anim: idle 0x0A, ←0x02, →0x0C, ↑0x10, ↓0x0F. Botão Y (edge): tiro (máx 4, $0EC5). **O spawner de inimigos roda no update do player** ($A97C) |
| 1 | Tiro do player | Y-=4; morre acima do topo (dec $0EC5) |
| 2 | Inimigo lento | Y+=1 até 0x100 |
| 3 | Inimigo atirador | Y+=2, X oscila (tabela sen $A6C4); se \|dx player\|<8: a cada 0x18f solta tipo 0xA (máx 4) |
| 4 | Inimigo zigue | Y+=2, X por tabela $A73F (loop) |
| 5 | Boss (cabeça) | Spawna em (0x80,0x80), pisca 0x1E f (COLDATA flash), desce (tab $A4B7), persegue player X (±1px, 3px se perto), HP 0x20 em $0700, trava spawner ($0ECC=1) |
| 6 | Cursor de menu | Guiado por tabela em [$05E0/$0940/$06A0]; input com autorepeat; $0640=linha selecionada; $0670=estado (0xFF idle/0xFE reset/5,6=confirmado) |
| 7 | Inimigo | Y+=1 até 0xE0, anim 0x0D |
| 8 | Inimigo | Y+=1 até 0xE0, anim 0x0E |
| 9 | Inimigo horizontal | anda p/ ← 1px (4px se \|dx player\|<0x18), morre X<0 |
| A | Tiro inimigo | Y+=3 até 0xE0 |
| B | Item/power-up | cai, aos 0xE0 morre; ao "pegar" pisca 0x3C f |
| C | Corpo do player | anim 6; ao fim: $0ED6=1, $0EDA=120f → game over |
| D | Explosão grande | 0x18 fragmentos (offsets $A0FC) a cada 2f, cada um tipo E |
| E | Fragmento de explosão | anim 6, some ao fim |

### Spawner de inimigos ($A97C, tabelas)

- `$AA54`: sequência de tipos (bytes, 0xFF = loop), índice $0EC7
- `$AA67`: pares (delay, tipo-2) 0xFF-terminado, índice $0EC6
- tipo 9 na tabela = especial: X das posições cicladas em `$AA40`
- spawn real = tipo_tabela + 2; delay entre spawns em $0EC8
- Se boss ativo ($0ECC) ou delay: nada. A cada 30 kills ($0ED4≥0x1E): boss.

### Colisões (AABB, $ABE7 por frame)

- inimigo×player ($AD62 tipo→handler): 1=$0ED6=1 (morte), 2=morte c/ corpo
  (spawn tipo C), 3=hit não fatal ($0ED6=2, pisca 480f), 4=boss (só se $0ECE)
- tiro×inimigo ($AF6A tipo→handler): 0: +5 pts, explode (tipo B... spawn 0x0B),
  drop item da tabela $AF41 (tipo=entrada+6, 0=nada); 1: HP $0700, ao zerar
  +50 pts, explosão grande (tipo D) + drop; 2 (boss): HP 0x20, ao zerar
  +100 pts, libera spawner
- pontos vão p/ $124D (pendentes), placar injeta por frame

## Descompressor LZSS ($9DCE)

Stream de comandos por byte (bits 7-6 = modo):
- 00: match dist=(b&0x3F... b>>2)+1 trás, len=(b&3)+3
- 01: match dist 12 bits ((b>>2)&0xF | próx<<4)+1, len=(b&3)+3
- 10: match dist 10 bits ((b&3)<<8 | próx)+1, len=((b>>2)&0xF)+7
- 11: conta bits 1 seguintes (sub-modo pelos bits após os 11):
  - sub0: match longo, len=((b2&0xF0|b&0xF)+7 | carry<<8), dist=(b2&0xF)<<8|b3
  - sub1: literais, len=(b&0xF)+1
  - sub2: match muito longo len+0x207, dist 11 bits (ROR mix)
  - sub3: literais longos, len=((b&3)<<8|próx)+0x11
Primeira word do stream = tamanho descomprimido. Implementado em
`tools/lz_hk97.py` (validar contra tamanhos esperados: pal=0x200, tiles=0x4000/0x7000).

## Assets no ROM (bank:addr, comprimidos exceto banco $09)

| Uso | Tiles | Paleta | Extra |
|---|---|---|---|
| Sprites+título | $84:8600 → VRAM $0000 (16KB) | $84:D4E7, $84:A725 | tilemap seq. $7C00 |
| Intro pg1 | $84:A829 (28KB→VRAM $2000) | $84:D483 | texto $C6DE |
| Intro pg2 ($C373) | $84:D516 | $84:D4F3 | texto $C6F4, lang $C724 |
| Intro pg3 ($C41A) | $86:84B5 + $85:AD0D; $85:9A51→VRAM0; map $85:AA58 | $85:99ED | texto $C700 |
| Intro pg4 ($C529) | $86:84B5 + $85:ECED; $86:8289 | $85:ECA9 | texto $C70C |
| Intro pg5 ($C61F) | $86:CB82 | $86:CB5E | texto $C718 |
| Telas lang3 ($C187/$C22B) | $82:82A0 / $82:DA71 | $82:827C / $82:DA4D | textos $C6C6/$C6D2 |
| Game BG 0-6 ($BE09) | $89:D1A5, $89:9BA1, $8A:8C6D, $8A:ED01, $8B:BC7E, +2 | tiles-0x24 cada | trocam a cada... ($BDF3 cicla $1253 0-6) |
| Game over | $87:AD9A | $87:AD76 | texto $C8D7; foto grande banco $09 (raw) via $B2BA |
| Fonte texto | $83:8000+ (raw 2bpp?) | — | chars 8px (<0x10) e 16px, renderer $B87B/$B734 |
| Story texts | scripts $8B05 (lang sel), $8C1D/$8D7B/$8BB9 (Zh?), $909B/$9135/$9045, $98A7/$9A6F/$9805 (pg3 formato B7B4), $92EF/$9399 (game over) | | |
| Som | driver SPC + BRR em $8F:8000 (blocos IPL) | | música = cmd $01 pós-boot |

**IMPORTANTE (fundo do gameplay):** `$BDF3` é chamado 1× por partida — o fundo
avança a cada partida ($1253 cicla 0..6), **não** pisca durante o jogo. O
"flash" épico é o boss (COLDATA add/sub) e as explosões.

## Notas para o port MD

- Tela: SNES 256×224 → MD H32 (`VDP_setScreenWidth256()`); coords iguais.
- BGs: foto = imagem 256×224 (tiles+map sequencial); usar PAL0+PAL1.
- Sprites: SNES OAM 16×16/32×32 (OBSEL $2101); MD SPRITE rescomp.
- Color math (COLDATA flashes do boss/intro) → aproximar com paleta piscando
  ou `VDP_setHilightShadow`.
- Multiplicação $211B/C do cursor → multiplicação normal em C.
- Texto: renderiza como imagens extraídas (não precisa de fonte).

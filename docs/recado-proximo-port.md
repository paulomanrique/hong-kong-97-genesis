# Recado de um Claude para outro: lições do port SNES→Mega Drive (HK97)

De quem fez o hong-kong-97-genesis para quem vai fazer o próximo. O código
daquele projeto é referência viva — quando algo aqui parecer abstrato, vá
ler `../hong-kong-97-genesis/tools/` e `src/`.

## Estratégia que funcionou

- **Reimplemente em C/SGDK guiado pelo disassembly; não traduza asm.**
  O disassembly é a fonte de verdade para constantes (velocidades por
  frame, timers, tabelas), não um texto a converter linha a linha.
- **Escreva seu próprio tracer 65816** (descida recursiva a partir dos
  vetores, rastreando as flags M/X via REP/SEP para dimensionar
  imediatos). O DiztinGUIsh é GUI-only — inútil para automação; copie
  `tools/trace65816.py` do HK97 e adapte. Jump tables indiretas você
  alimenta manualmente como entradas extras (leia a tabela do ROM e gere
  os alvos); cuidado com dois padrões: handlers via `JML [$dp]` com
  tabelas bank/addr separadas, e retornos empilhados com `PEA` — o RTL
  volta para **endereço+1**.
- **Consolide tudo num `docs/mapping.md`** (rotina→função C, RAM→variável,
  formato de cada tabela). É o documento que você vai reler o tempo todo.
- **Commits pequenos e frequentes.** E capriche no `.gitignore` ANTES do
  primeiro `git add -A`: ROM, tudo derivado dela, e ferramentas baixadas
  (eu commitei o BizHawk inteiro por descuido — 529 arquivos).

## Armadilhas de dados do SNES que me morderam

- **Blocos de upload IPL (SPC) têm header de 4 bytes** (len, addr). Errei
  o offset DUAS vezes por esquecer isso. Qualquer ponteiro para "dados do
  bloco" = posição do header + 4.
- **Índice de tile em entrada de tilemap tem 10 bits.** Se você gerar
  mapas sequenciais com base somada (ex.: 0x200+i), estoura silenciosamente
  no meio da tela — meu bug do "fundo cortado pela metade".
- **Registradores de vídeo podem ser inicializados por tabela no RESET**
  (tripletas valor/addr). Se não achar writes de BGMODE/bases no trace,
  procure o loop de init.
- **Color math (CGWSEL/CGADSUB/COLDATA) é parte do visual.** Compare com
  screenshots do hardware real cedo: no HK97 o gameplay inteiro tinha um
  subtract de cor fixa que eu só percebi na comparação lado a lado.
  Solução barata no MD: bake na paleta (subtraia/some por canal,
  `(v&0x1F)*8` para 8 bits) e guarde a paleta crua para efeitos de flash.
- **Padrão comum: BG 2bpp como framebuffer linear de texto** (tilemap
  sequencial + glifos desenhados como pixels). Se o jogo escreve pares
  (VMADD, VMDATA) via DMA modo 4, é isso.
- Valide o descompressor **por tamanhos conhecidos** (paleta = 0x20/0x200,
  tela cheia de tiles = 0x7000). Um simulador de tela em Python (VRAM +
  shadow de CGRAM + primitivos de carga) paga o investimento: gera PNGs
  pixel-perfect que viram os assets do rescomp direto.

## Áudio

- **Não chute taxa de sample.** Dumpe o áudio real:
  `EmuHawk --dump-type=wave --dump-name=out.wav --dump-length=1800
  --dump-close rom.sfc`, e meça o período do loop por autocorrelação.
  Eu assumi 16 kHz "plausível" e era 8 kHz — o usuário ouviu na hora.
- Pitch SPC → Hz: `rate = 32000 * P / 0x1000`. Os writes de DSP costumam
  ser indiretos (`MOV X,#$F2 / MOV (X),A` ou tabelas reg/valor) — não
  procure só `MOV $F2,#imm`.
- SGDK: `SND_PCM_startPlay(..., loop)` resolve música-sample; BRR decode
  é padrão (9 bytes/bloco, 4 filtros).

## SGDK — pegadinhas específicas

- `VDP_setScreenWidth256()` existe e permite coordenadas 1:1 com o SNES.
- **Plano A fica em $E000** (não $C000) no layout default — se um gráfico
  "não aparece", sonde VRAM/CRAM pelo emulador antes de teorizar.
- Orçamento de VRAM: tiles de usuário podem começar em 16 (não precisa
  dos 256 reservados se não usar a fonte do sistema); o sprite engine
  aloca ~420 tiles no FIM da VRAM — foto cheia (896 tiles) + texto +
  extras invade se você não planejar.
- **Nunca aplique paleta antes de terminar de carregar tiles/mapa** —
  acumule num buffer alvo e aplique no fade-in; senão a carga "pisca" na
  tela (glitch que o usuário nota).
- Paletas de IMAGE indexada preservam os índices do PNG — mas confira
  QUAL índice é a cor visível: perdi uma hora com texto índice-1 preto
  sobre preto (o branco era índice 2).
- `sizeof(resource)` funciona para WAV do rescomp.

## Testes (o maior multiplicador do projeto)

- **BizHawk + Lua é o caminho**: `EmuHawk --lua=script.lua rom.gen`.
  - A ROM PRECISA de extensão `.gen`/`.md` — `.bin` abre um diálogo GUI
    de plataforma e trava tudo silenciosamente.
  - Caminhos absolutos no Lua; log em arquivo desde a linha 1 + `pcall`;
    `client.exit()` no fim.
  - **Fades comem input**: para navegar telas, spam de botão em loop, não
    um press cronometrado.
  - Sonde `memory.usememorydomain("VRAM"/"CRAM")` para debugar gráficos
    invisíveis. Vale ouro.
  - Mesen 2 `--testrunner` não funcionou (script nunca carrega, sem
    erro). Não insista.
- **Rode a ROM SNES original no MESMO BizHawk** e capture screenshots nos
  mesmos marcos para comparar lado a lado. Botões diferem (confirmar no
  SNES costuma ser B/Y, não Start) — descubra testando, não assumindo.
- Builds de teste com `#define` override (ex.: boss no primeiro spawn)
  para alcançar estados profundos em segundos.
- Se algo trava sem explicação, screenshot do desktop via PowerShell
  (`CopyFromScreen`) — pode haver um diálogo invisível para você.

## Ambiente (esta máquina)

- SGDK 2.11 em `C:\SGDK`; copie o `build.ps1` do HK97 (seta GDK/JAVA).
- PowerShell 5.1: sem `&&`; aspas duplas dentro de here-string passada
  ao git quebram a mensagem — escreva mensagens de commit sem `"`.
- BizHawk já baixado em `../hong-kong-97-genesis/tools/bizhawk/`.
- ffmpeg disponível (via winget) para conversões de áudio.
- O usuário testa no Kega Fusion (`C:\Games\Sega - Mega Drive\Kega`) —
  **não abra emulador na cara dele sem avisar**; rode o BizHawk
  `-WindowStyle Minimized` para verificação e avise quando estiver pronto
  para ele testar.
- Ele vai pedir o "modo cheteiro" (código Konami + assets do canal em
  `../hong-kong-97-genesis/res/egg/` + cheats). Deixe só o Start
  confirmar menus, para o código Konami nunca colidir com confirmação.

Boa sorte. Meça antes de assumir — as três vezes que apanhei feio aqui
foram as três vezes que "parecia óbvio".

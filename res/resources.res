// Recursos gerados a partir do ROM original por tools/ (gitignored).
// Rode: unpack_rom, extract_gfx, extract_screens, extract_anims,
//       gen_res, extract_audio, gen_tables antes do make.

// ---- fundos do gameplay (16 cores exatas)
IMAGE bg_game0 "md/gamebg0.png" BEST
IMAGE bg_game1 "md/gamebg1.png" BEST
IMAGE bg_game2 "md/gamebg2.png" BEST
IMAGE bg_game3 "md/gamebg3.png" BEST
IMAGE bg_game4 "md/gamebg4.png" BEST
IMAGE bg_game5 "md/gamebg5.png" BEST
// paletas cruas (sem o subtract de COLDATA) p/ o flash do boss
PALETTE pal_raw0 "md/gamebg0_rawpal.png"
PALETTE pal_raw1 "md/gamebg1_rawpal.png"
PALETTE pal_raw2 "md/gamebg2_rawpal.png"
PALETTE pal_raw3 "md/gamebg3_rawpal.png"
PALETTE pal_raw4 "md/gamebg4_rawpal.png"
PALETTE pal_raw5 "md/gamebg5_rawpal.png"

// ---- fotos das telas
IMAGE img_intro1 "md/intro1_photo.png" BEST
IMAGE img_intro2 "md/intro2_photo.png" BEST
IMAGE img_intro3 "md/intro3_photo.png" BEST
IMAGE img_intro4 "md/intro4_photo.png" BEST
IMAGE img_intro5 "md/intro5_photo.png" BEST
IMAGE img_lang3a "md/lang3_1_photo.png" BEST
IMAGE img_lang3b "md/lang3_2_photo.png" BEST
IMAGE img_gover "md/gameover1_photo.png" BEST

// ---- camadas de texto (indice 0 transparente)
IMAGE txt_lang "md/txt_langselect.png" BEST
IMAGE txt_s1_l0 "md/txt_story1_l0.png" BEST
IMAGE txt_s1_l1 "md/txt_story1_l1.png" BEST
IMAGE txt_s1_l2 "md/txt_story1_l2.png" BEST
IMAGE txt_s2_l0 "md/txt_story2_l0.png" BEST
IMAGE txt_s2_l1 "md/txt_story2_l1.png" BEST
IMAGE txt_s2_l2 "md/txt_story2_l2.png" BEST
IMAGE txt_s3_l0 "md/txt_story3_l0.png" BEST
IMAGE txt_s3_l1 "md/txt_story3_l1.png" BEST
IMAGE txt_s3_l2 "md/txt_story3_l2.png" BEST
IMAGE txt_i1 "md/txt_intro1.png" BEST
IMAGE txt_i2_l0 "md/txt_intro2_l0.png" BEST
IMAGE txt_i2_l1 "md/txt_intro2_l1.png" BEST
IMAGE txt_i2_l2 "md/txt_intro2_l2.png" BEST
IMAGE txt_i3_l0 "md/txt_intro3_l0.png" BEST
IMAGE txt_i3_l1 "md/txt_intro3_l1.png" BEST
IMAGE txt_i3_l2 "md/txt_intro3_l2.png" BEST
IMAGE txt_i4_l0 "md/txt_intro4_l0.png" BEST
IMAGE txt_i4_l1 "md/txt_intro4_l1.png" BEST
IMAGE txt_i4_l2 "md/txt_intro4_l2.png" BEST
IMAGE txt_i5_l0 "md/txt_intro5_l0.png" BEST
IMAGE txt_i5_l1 "md/txt_intro5_l1.png" BEST
IMAGE txt_i5_l2 "md/txt_intro5_l2.png" BEST
IMAGE txt_lang3a "md/txt_lang3_1.png" BEST
IMAGE txt_lang3b "md/txt_lang3_2.png" BEST
IMAGE txt_gover1 "md/txt_gameover1.png" BEST
IMAGE txt_gover2 "md/txt_gameover2.png" BEST
IMAGE txt_gover3 "md/txt_gameover3.png" BEST
IMAGE txt_hud "md/txt_game_hud_bg0.png" BEST

// ---- "PRESS START" da tela de titulo (indice 0 transparente)
IMAGE img_pstart "md/press_start.png" BEST

// ---- placar (10 digitos de 16x16 = 2x2 tiles, cortados em linha)
TILESET ts_digits "md/digits.png" NONE
PALETTE pal_digits "md/digits.png"

// ---- sprites (folhas horizontais, celulas fixas por anim)
SPRITE spr_a00 "md/spr_a00.png" 8 4 NONE
SPRITE spr_a01 "md/spr_a01.png" 12 12 NONE
SPRITE spr_a02 "md/spr_a02.png" 4 4 NONE
SPRITE spr_a03 "md/spr_a03.png" 2 5 NONE
SPRITE spr_a04 "md/spr_a04.png" 2 5 NONE
SPRITE spr_a05 "md/spr_a05.png" 2 5 NONE
SPRITE spr_a06 "md/spr_a06.png" 4 4 NONE
SPRITE spr_a07 "md/spr_a07.png" 11 12 NONE
SPRITE spr_a08 "md/spr_a08.png" 1 1 NONE
SPRITE spr_a09 "md/spr_a09.png" 1 1 NONE
SPRITE spr_a0A "md/spr_a0A.png" 2 5 NONE
SPRITE spr_a0B "md/spr_a0B.png" 2 5 NONE
SPRITE spr_a0C "md/spr_a0C.png" 4 4 NONE
SPRITE spr_a0D "md/spr_a0D.png" 2 2 NONE
SPRITE spr_a0E "md/spr_a0E.png" 2 2 NONE
SPRITE spr_a0F "md/spr_a0F.png" 2 5 NONE
SPRITE spr_a10 "md/spr_a10.png" 2 5 NONE
PALETTE pal_sprites "md/spr_a01.png"

// ---- musica (loop unico do jogo, sem SFX no original; 8kHz medidos)
WAV snd_music "music/music.wav" PCM 8000

// ---- "modo cheteiro" (easter egg do canal, igual ao xevious-genesis)
IMAGE img_egg_avatar "md/egg_avatar.png" BEST
IMAGE img_egg_txt "md/egg_overlay.png" BEST
WAV snd_cheteiro "music/cheteiro.wav" PCM 8000

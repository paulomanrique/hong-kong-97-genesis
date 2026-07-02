// GERADO por tools/gen_tables.py - nao editar a mao.
// Tabelas de gameplay extraidas do ROM original (docs/mapping.md).
#ifndef GAME_TABLES_H
#define GAME_TABLES_H

static const u8 SPAWN_TYPE_SEQ[18] = {
    10, 90, 180, 150, 120, 50, 100, 230, 60, 210, 200, 40,
    230, 90, 150, 180, 210, 110,
};
static const u8 SPAWN_DELAY[30] = {
    70, 40, 20, 20, 25, 55, 5, 50, 20, 25, 60, 70,
    70, 20, 60, 10, 10, 10, 40, 70, 25, 55, 25, 20,
    70, 70, 10, 60, 20, 20,
};
static const u8 SPAWN_PARAM[30] = {
    0, 0, 2, 0, 1, 2, 0, 0, 1, 1, 0, 0,
    0, 9, 1, 0, 0, 1, 0, 2, 0, 0, 1, 1,
    0, 0, 0, 1, 0, 9,
};
static const u16 SPAWN9_X[9] = {
    200, 64, 128, 200, 64, 128, 200, 64, 128,
};
static const u8 WOBBLE3[28] = {
    0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0,
    1, 1, 1, 1, 2, 1, 1, 1, 2, 1, 2, 1,
    2, 2, 2, 2,
};
static const s16 ZIGZAG4[41] = {
    -1, -1, -1, -1, -2, -2, -2, -2, -4, -4, -4, -4,
    -2, -2, -2, -2, -1, -1, -1, -1, 1, 1, 1, 1,
    2, 2, 2, 2, 4, 4, 4, 4, 2, 2, 2, 2,
    1, 1, 1, 1, 0,
};
static const s8 BOSS_DESC[32] = {
    24, 24, 12, 12, 12, 6, 6, 6, 4, 4, 4, 2,
    2, 2, 1, 1, 1, 76, -61, -93, -62, 48, -100, -50,
    14, -62, 32, -91, 33, -123, 0, -91,
};
static const u8 ITEM_DROPS[40] = {
    0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0,
    0, 0, 0, 2, 1, 0, 1, 0, 0, 1, 0, 0,
    0, 0, 0, 0, 0, 1, 1, 0, 2, 0, 0, 0,
    1, 0, 1, 0,
};
static const s16 BIGEXP_OFF[48] = {
    16, 32, 32, -16, 0, 16, -32, -16, 16, 0, 32, 0,
    -32, 16, -16, -16, -32, 0, 32, -32, 16, 16, -16, -32,
    -16, 32, -32, -32, 0, -16, 0, 32, -16, 0, 16, -32,
    0, 0, 32, 16, -32, 32, 0, -32, 16, -16, -16, 16,
};
static const u8 MENU_CURSOR[10] = {
    1, 4, 56, 149, 56, 165, 56, 181, 56, 197,
};
static const u8 ANIMDUR_00[1] = {
    10,
};
static const u8 ANIMDUR_01[4] = {
    4, 4, 4, 4,
};
static const u8 ANIMDUR_02[7] = {
    6, 4, 2, 2, 2, 4, 6,
};
static const u8 ANIMDUR_03[2] = {
    8, 8,
};
static const u8 ANIMDUR_04[2] = {
    8, 8,
};
static const u8 ANIMDUR_05[2] = {
    8, 8,
};
static const u8 ANIMDUR_06[5] = {
    4, 4, 4, 4, 4,
};
static const u8 ANIMDUR_07[1] = {
    255,
};
static const u8 ANIMDUR_08[4] = {
    4, 4, 4, 4,
};
static const u8 ANIMDUR_09[1] = {
    10,
};
static const u8 ANIMDUR_0A[1] = {
    10,
};
static const u8 ANIMDUR_0B[1] = {
    10,
};
static const u8 ANIMDUR_0C[8] = {
    6, 4, 2, 2, 2, 2, 4, 6,
};
static const u8 ANIMDUR_0D[6] = {
    4, 4, 4, 4, 4, 4,
};
static const u8 ANIMDUR_0E[12] = {
    4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4,
};
static const u8 ANIMDUR_0F[2] = {
    8, 8,
};
static const u8 ANIMDUR_10[2] = {
    8, 8,
};
static const u8* const ANIM_DURS[] = {
    ANIMDUR_00, ANIMDUR_01, ANIMDUR_02, ANIMDUR_03, ANIMDUR_04, ANIMDUR_05, ANIMDUR_06, ANIMDUR_07, ANIMDUR_08, ANIMDUR_09, ANIMDUR_0A, ANIMDUR_0B, ANIMDUR_0C, ANIMDUR_0D, ANIMDUR_0E, ANIMDUR_0F, ANIMDUR_10,
};
static const u8 ANIM_NFRAMES[17] = {
    1, 4, 7, 2, 2, 2, 5, 1, 4, 1, 1, 1,
    8, 6, 12, 2, 2,
};
static const u16 ANIM_HITBOX_WH[17] = {
    514, 514, 514, 514, 514, 514, 514, 514, 514, 514, 514, 514,
    514, 514, 514, 514, 514,
};

#endif // GAME_TABLES_H

// Header da ROM (o SGDK usa este arquivo do projeto; titulos = 48 chars).
#include "genesis.h"

__attribute__((externally_visible))
const ROMHeader rom_header = {
    "SEGA MEGA DRIVE ",
    "(C)PIXELPURO 26 ",
    "HONG KONG 97                                    ",
    "HONG KONG 97                                    ",
    "GM HK970000-01",
    0x000,
    "J               ",
    0x00000000,
    0x000FFFFF,
    0xE0FF0000,
    0xE0FFFFFF,
    "RA",
    0xF820,
    0x00200000,
    0x0020FFFF,
    "            ",
    "PORT DO SNES / MODO CHETEIRO INCLUSO    ",
    "JUE             "
};

#ifndef MAIN_H
#define MAIN_H

#include <genesis.h>
#include "game_tables.h"

extern u16 g_lang;
extern u16 g_tileNext;

void screenClear(void);
void drawPhoto(const Image *img);
void drawText(const Image *img);
bool waitFramesOrButton(u16 frames);
void showFadeIn(void);
void showFadeOut(void);

void runGame(void);

#endif

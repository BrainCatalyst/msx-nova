/**
 * ui.h - STEAM HOUND UI Panel Rendering (Right 4x12 Blocks / 8x24 Characters)
 */

#ifndef UI_H
#define UI_H

#include "msx.h"

void ui_init_panel(void);
void ui_update_status(void);
void ui_print_text(uint8_t cx, uint8_t cy, const char *str);
void ui_print_num(uint8_t cx, uint8_t cy, uint16_t num, uint8_t digits);
void ui_draw_debug_menu(uint8_t stage_sel, uint8_t sound_track);
void ui_erase_debug_menu(void);

#endif /* UI_H */

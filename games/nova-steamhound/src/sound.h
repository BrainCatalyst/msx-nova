/**
 * sound.h - MSX1 AY-3-8910 PSG Music & Steampunk BGM Sequencer
 * Supports 4 selectable Steampunk Title BGM Proposals (keys 1-4 on Title Screen)
 */

#ifndef SOUND_H
#define SOUND_H

#include <stdint.h>

/* Steampunk BGM Track IDs (0..4) */
#define BGM_TITLE_MAIN          0   /* Title BGM (Proposal 1): "BRASS & BOILERS" (Industrial Steampunk March) */
#define BGM_STAGE_WALTZ         1   /* Stage BGM A (Proposal 2): "CLOCKWORK WALTZ" (3/4 Mechanical Waltz, tempo-adjusted) */
#define BGM_STAGE_LOCOMOTIVE    2   /* Stage BGM B (Proposal 3): "STEAM LOCOMOTIVE" (Mid-tempo Chugging Groove) */
#define BGM_STAGE_NOCTURNE      3   /* Stage BGM C (Proposal 4): "NOCTURNE IN IRON" (Neo-Victorian Fugue, tempo-adjusted) */
#define BGM_HURRY_OVERHEAT      4   /* Hurry-Up BGM: "BOILER OVERHEAT!" (Fast 200 BPM Emergency Locomotive Rush) */
#define BGM_STAGE_CLEAR         5   /* Stage Clear Fanfare: "VICTORY STEAM FANFARE" (16-step 3-channel Brass Fanfare) */
#define BGM_STAGE_START         6   /* Stage Start Jingle (12-step upbeat ready fanfare) */
#define BGM_GAME_OVER           7   /* Game Over Jingle (16-step descending minor fanfare) */

/* Backward-compatible aliases */
#define BGM_TITLE_PROPOSAL_1    BGM_TITLE_MAIN
#define BGM_TITLE_PROPOSAL_2    BGM_STAGE_WALTZ
#define BGM_TITLE_PROPOSAL_3    BGM_STAGE_LOCOMOTIVE
#define BGM_TITLE_PROPOSAL_4    BGM_STAGE_NOCTURNE
#define BGM_TITLE_COUNT         8

/* Sound Effect (SE) IDs (Played on PSG Channel C + Noise, overriding bass briefly) */
#define SE_NONE                 0
#define SE_JUMP                 1   /* Springy upward pitch sweep ("ピョーン！") */
#define SE_SWITCH               2   /* Mechanical valve/switch toggle ("カチャッ・プシュッ！") */
#define SE_PUSH_BLOCK           3   /* Heavy iron block slide ("ゴゴッ…") */
#define SE_ENGINE_START         4   /* Steam Engine ignition & Door open ("プシューッ・ピup・ポー！") */
#define SE_DAMAGE               5   /* Crunchy descending damage impact ("ガガガッ！") */
#define SE_ITEM_COIN            6   /* Crisp metallic coin/treasure chime ("チャリーン！") */
#define SE_POTION               7   /* Bubbly rising 2x steam potion power-up */

void sound_init(void);
void sound_stop(void);
void sound_set_bgm(uint8_t track_id);
uint8_t sound_get_bgm(void);
void sound_play_se(uint8_t se_id);
void sound_update(void);

#endif /* SOUND_H */

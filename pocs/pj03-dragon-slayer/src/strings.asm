; =============================================================================
; src/strings.asm - Shared English UI Strings (Bank 2)
;   Each main_scX.asm defines StrTitle6 and StrTopBanner for its edition tag.
; =============================================================================

StrTitle1:      db "DRAGON SLAYER", 0
StrTitle2:      db "PC-8801 LEVEL 2.0 PORT", 0
StrTitle4:      db "START STAGE:", 0
StrTitle5:      db "UP/DN:STAGE  SPACE:PLAY", 0
StrBotHint:     db "ARROWS/JOY:MV SPC:ITM J-F:MAGIC ", 0
StrLblStg:      db "STG", 0
StrLblHp:       db "HP", 0
StrLblStr:      db "STR", 0
StrLblMag:      db "MAG", 0
StrLblExp:      db "EXP", 0
StrLblGld:      db "GLD", 0
StrLblCrw:      db "CRW", 0
StrLblItm:      db "ITEM", 0
StrLblMgc:      db "MAGIC", 0
StrMagic1:      db "J R M C", 0
StrMagic2:      db "X Z L F", 0
StrMagic7_1:    db "J:JUMP   R:RET  ", 0
StrMagic7_2:    db "M:MAP    C:CHG  ", 0
StrMagic7_3:    db "X:BREAK  Z:FRZ  ", 0
StrMagic7_4:    db "L:HEAL   F:FLSH ", 0
StrItmNone:     db "NONE  ", 0
StrItmSword:    db "SWORD ", 0
StrItmKey:      db "KEY   ", 0
StrItmCross:    db "CROSS ", 0
StrItmPStone:   db "STONE ", 0
StrItmRing:     db "RING  ", 0
StrItmCrown:    db "CROWN ", 0
StrMsgNoSword:  db "EQUIP SWORD TO ATTACK!          ", 0
StrMsgKill:     db "MONSTER DEFEATED! EXP UP!       ", 0
StrMsgDragHit:  db "STRUCK THE DRAGON!              ", 0
StrMsgDragDie:  db "DRAGON SLAIN! 4 CROWNS APPEAR!  ", 0
StrMsgChest:    db "OPENED CHEST WITH KEY!          ", 0
StrMsgWarp:     db "WARPED BACK TO HOME!            ", 0
StrMsgStrUp:    db "POWER STONE DELIVERED! STR +5!  ", 0
StrMsgCrown:    db "CROWN BROUGHT HOME!             ", 0
StrMsgHeal:     db "HP RESTORED! (100G->MAX HP+10)  ", 0
StrMsgDead:     db "DEFEATED! REVIVED AT HOME...    ", 0
StrMsgSteal:    db "GHOST STOLE YOUR ITEM!          ", 0
StrMsgCrownMgc: db "CANNOT USE MAGIC WITH CROWN!    ", 0
StrMsgNoMag:    db "NOT ENOUGH MAGIC POWER!         ", 0
StrMsgJump:     db "CAST JUMP -> HOME!              ", 0
StrMsgRetSet:   db "RETURN POINT MARKED!            ", 0
StrMsgRetGo:    db "CAST RETURN!                    ", 0
StrMsgMap:      db "RADAR (WHT=HOME RED=DRAGON)     ", 0
StrMsgChange:   db "CAST CHANGE -> WALLS CLEARED!   ", 0
StrMsgBreak:    db "CAST BREAK -> ROCKS SHATTERED!  ", 0
StrMsgFreeze:   db "CAST FREEZE -> FOES FROZEN!     ", 0
StrMsgFlash:    db "CAST FLASH -> SCREEN CLEARED!   ", 0
StrEnd1:        db "CONGRATULATIONS!!", 0
StrEnd2:        db "ALL 20 MAZES CONQUERED!", 0
StrEnd3:        db "PRESS SPACE TO RESTART", 0

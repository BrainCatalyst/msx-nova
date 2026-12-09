
set renderer none
set throttle off

proc dump_vram {path} {
    set f [open $path "wb"]
    puts -nonewline $f [debug read_block "VRAM" 0x0000 0x4000]
    close $f
}

proc log_msg {msg} {
    set f [open "/Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/assets_ref/screenshots/report.txt" "a"]
    puts $f $msg
    close $f
}

file delete -force "/Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/assets_ref/screenshots/report.txt"

after time 3.5 {
    dump_vram "/Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/assets_ref/screenshots/01_title_screen.vram"
    set f0 [peek 0xC422]
    after time 0.5 {
        set f1 [peek 0xC422]
        log_msg [format "1. TITLE SCREEN: STATE=%d FPS=%d STAGE_IDX=%d" [peek 0xC420] [expr {(($f1 - $f0) & 0xFF) * 2}] [peek 0xC42D]]

        # Press SPACE (Row 8 bit 0 = 1) to start Puzzle Mode Stage 01
        keymatrixdown 8 1
        after time 0.15 {
            keymatrixup 8 1
            after time 0.35 {
                dump_vram "/Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/assets_ref/screenshots/02_puzzle_stage01_start.vram"
                log_msg [format "2. PUZZLE STAGE 01 START: STATE=%d MODE=%d BOARD=0x%02X%02X%02X HAND_N=%d" [peek 0xC420] [peek 0xC421] [peek 0xC402] [peek 0xC401] [peek 0xC400] [peek 0xC438]]

                # Move 1: P0(F0@(3,1)) -> Set form=1, press M to rotate back to Form 0 at (3,1), press SPACE!
                poke 0xC430 3
                poke 0xC431 1
                poke 0xC433 1
                keymatrixdown 4 4
                after time 0.10 {
                    keymatrixup 4 4
                    after time 0.10 {
                        keymatrixdown 8 1
                        after time 0.06 {
                            dump_vram "/Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/assets_ref/screenshots/02b_nova_staff_swing.vram"
                            keymatrixup 8 1
                            after time 0.55 {
                                log_msg [format "3. AFTER MOVE 1 (P0 F0@(3,1)): MOVES_DONE=%d HAND_USED=%d BOARD=0x%02X%02X%02X" [peek 0xC441] [peek 0xC43F] [peek 0xC402] [peek 0xC401] [peek 0xC400]]

                                # Test UNDO ('U' key: Row 5 bit 2 = 4)
                                keymatrixdown 5 4
                                after time 0.10 {
                                    keymatrixup 5 4
                                    after time 0.20 {
                                        log_msg [format "3b. AFTER UNDO: MOVES_DONE=%d HAND_USED=%d BOARD=0x%02X%02X%02X" [peek 0xC441] [peek 0xC43F] [peek 0xC402] [peek 0xC401] [peek 0xC400]]

                                        # Re-apply Move 1: P0(F0@(3,1))
                                        poke 0xC430 3
                                        poke 0xC431 1
                                        poke 0xC433 1
                                        keymatrixdown 4 4
                                        after time 0.10 {
                                            keymatrixup 4 4
                                            after time 0.10 {
                                                keymatrixdown 8 1
                                                after time 0.10 {
                                                    keymatrixup 8 1
                                                    after time 0.55 {
                                                        # Move 2: P0(F0@(2,2))
                                                        poke 0xC430 2
                                                        poke 0xC431 2
                                                        poke 0xC433 1
                                                        keymatrixdown 4 4
                                                        after time 0.10 {
                                                            keymatrixup 4 4
                                                            after time 0.10 {
                                                                keymatrixdown 8 1
                                                                after time 0.10 {
                                                                    keymatrixup 8 1
                                                                    after time 0.55 {
                                                                        # Move 3 (Final Winning Move!): P0(F0@(1,3))
                                                                        poke 0xC430 1
                                                                        poke 0xC431 3
                                                                        poke 0xC433 1
                                                                        keymatrixdown 4 4
                                                                        after time 0.10 {
                                                                            keymatrixup 4 4
                                                                            after time 0.10 {
                                                                                keymatrixdown 8 1
                                                                                after time 0.08 {
                                                                                    keymatrixup 8 1
                                                                                    # Capture during STATE_FLASH (16 frames)!
                                                                                    after time 0.08 {
                                                                                        dump_vram "/Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/assets_ref/screenshots/03_puzzle_line_flash.vram"
                                                                                        log_msg [format "4. LINE CLEAR FLASH: STATE=%d LINES_TURN=%d CLEAR_MASK=0x%02X%02X%02X" [peek 0xC420] [peek 0xC453] [peek 0xC40E] [peek 0xC40D] [peek 0xC40C]]
                                                                                        after time 0.70 {
                                                                                            dump_vram "/Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/assets_ref/screenshots/04_puzzle_stage01_clear.vram"
                                                                                            log_msg [format "5. STAGE 01 CLEAR: STATE=%d BOARD=0x%02X%02X%02X" [peek 0xC420] [peek 0xC402] [peek 0xC401] [peek 0xC400]]

                                                                                            # Jump to Stage 17 (index 16: 2 Sealed Pillars + 2 Eternal Flames) and press SPACE to load it!
                                                                                            poke 0xC42D 15
                                                                                            keymatrixdown 8 1
                                                                                            after time 0.12 {
                                                                                                keymatrixup 8 1
                                                                                                after time 0.30 {
                                                                                                    # Try pressing Left 5 times and Up 5 times on Stage 17 to verify Mode A clamping keeps all 3 runes on board!
                                                                                                    keymatrixdown 8 48
                                                                                                    after time 0.08 {
                                                                                                        keymatrixup 8 48
                                                                                                        after time 0.08 {
                                                                                                            keymatrixdown 8 48
                                                                                                            after time 0.08 {
                                                                                                                keymatrixup 8 48
                                                                                                                after time 0.12 {
                                                                                                                    dump_vram "/Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/assets_ref/screenshots/05_puzzle_gimmicks_pillars_flames.vram"
                                                                                                                    log_msg [format "6. STAGE 17 GIMMICKS + CLAMPED EDGE CURSOR (CUR=%d,%d PT0..2=%d,%d,%d): STAGE_IDX=%d BLOCKED=0x%02X%02X%02X ANCHOR=0x%02X%02X%02X" [peek 0xC430] [peek 0xC431] [peek 0xC435] [peek 0xC436] [peek 0xC437] [peek 0xC42D] [peek 0xC406] [peek 0xC405] [peek 0xC404] [peek 0xC40A] [peek 0xC409] [peek 0xC408]]

                                                                                                                    # Return to Title ('Q': Row 4 bit 6 = 64), select ENDLESS MODE, and start Endless Mode!
                                                                                                                    keymatrixdown 4 64
                                                                                                                    after time 0.12 {
                                                                                                                        keymatrixup 4 64
                                                                                                                        after time 0.25 {
                                                                                                                            # Down arrow (Row 8 bit 6 = 64) to select ENDLESS MODE
                                                                                                                            keymatrixdown 8 64
                                                                                                                            after time 0.12 {
                                                                                                                                keymatrixup 8 64
                                                                                                                                after time 0.15 {
                                                                                                                                    # SPACE to start Endless Mode
                                                                                                                                    keymatrixdown 8 1
                                                                                                                                    after time 0.12 {
                                                                                                                                        keymatrixup 8 1
                                                                                                                                        after time 0.30 {
                                                                                                                                            # Activate 1 Imp on the board & test STOCK swap (M key)
                                                                                                                                            poke 0xC458 1
                                                                                                                                            poke 0xC459 4
                                                                                                                                            keymatrixdown 4 4
                                                                                                                                            after time 0.12 {
                                                                                                                                                keymatrixup 4 4
                                                                                                                                                after time 0.25 {
                                                                                                                                                    dump_vram "/Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/assets_ref/screenshots/06_endless_mode_imps.vram"
                                                                                                                                                    log_msg [format "7. ENDLESS MODE + IMP + STOCK SWAP: MODE=%d MOVES=%d STOCK_FRM=%d IMP0_ACTIVE=%d IMP0_CELL=%d" [peek 0xC421] [peek 0xC448] [peek 0xC446] [peek 0xC458] [peek 0xC459]]
                                                                                                                                                    exit
                                                                                                                                                }
                                                                                                                                            }
                                                                                                                                        }
                                                                                                                                    }
                                                                                                                                }
                                                                                                                            }
                                                                                                                        }
                                                                                                                    }
                                                                                                                }
                                                                                                            }
                                                                                                        }
                                                                                                    }
                                                                                                }
                                                                                            }
                                                                                        }
                                                                                    }
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

#!/usr/bin/env python3
"""
generate_graphics.py - Generates graphics_data.h with 2048-byte pattern and color tables
for MSX1 SCREEN 2:
  - 8x8 Single-Char Pipes (6px tube on pure Black 0x01 outer background, vertical slit shading)
  - 8x8 Inline Round Valve Body + 8x8 Upper T-Handle (0xFC / 0xFD)
  - Large 32x32 (2x2 Blocks = 4x4 Chars) Industrial Boiler (Dome, Sight Glass, 3 Firebox Windows)
  - Large 32x32 (2x2 Blocks = 4x4 Chars) Steam Engine (Governor, Red Steam Cylinder, Giant Spoked Flywheel)
  - Compact 8x8 Nozzle (=]) & Jet Spray (彡)
"""

def generate():
    patterns = bytearray(2048)
    colors = bytearray(2048)

    for i in range(2048):
        colors[i] = 0xF1

    # 0x00-0x03: EMPTY (Black on Black 0x11)
    for c in range(4):
        for line in range(8):
            colors[c * 8 + line] = 0x11

    def set_char(cid, pat, col):
        if isinstance(col, int):
            col = [col] * 8
        for line in range(8):
            patterns[cid * 8 + line] = pat[line]
            colors[cid * 8 + line] = col[line]

    def set_block(base_id, tl, tr, bl, br, col_tl, col_tr=None, col_bl=None, col_br=None):
        if col_tr is None: col_tr = col_tl
        if col_bl is None: col_bl = col_tl
        if col_br is None: col_br = col_bl
        set_char(base_id + 0, tl, col_tl)
        set_char(base_id + 1, tr, col_tr)
        set_char(base_id + 2, bl, col_bl)
        set_char(base_id + 3, br, col_br)

    col_empty = [0x11] * 8
    pat_empty = [0x00] * 8

    # =========================================================================
    # 0xC4-0xDB: 8x8 SINGLE-CHARACTER PIPE PRIMITIVES (Smooth 6px Single-Color Tube!)
    # +0: H(━), +1: V(┃), +2: TL(┏), +3: TR(┓), +4: BL(┗), +5: BR(┛), +6: TD(┳), +7: TU(┻)
    # Completely smooth (no bumps/flanges) and single-color so elbows & T-joints connect seamlessly!
    # =========================================================================
    p8_patterns = [
        [0x00, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x00], # +0: H  (━) Smooth 6px horizontal pipe (rows 1..6)
        [0x7E, 0x7E, 0x7E, 0x7E, 0x7E, 0x7E, 0x7E, 0x7E], # +1: V  (┃) Smooth 6px vertical pipe (cols 1..6)
        [0x00, 0x3F, 0x7F, 0x7F, 0x7F, 0x7F, 0x7F, 0x7E], # +2: TL (┏) Smooth 6px top-left elbow
        [0x00, 0xFC, 0xFE, 0xFE, 0xFE, 0xFE, 0xFE, 0x7E], # +3: TR (┓) Smooth 6px top-right elbow
        [0x7E, 0x7F, 0x7F, 0x7F, 0x7F, 0x7F, 0x3F, 0x00], # +4: BL (┗) Smooth 6px bottom-left elbow
        [0x7E, 0xFE, 0xFE, 0xFE, 0xFE, 0xFE, 0xFC, 0x00], # +5: BR (┛) Smooth 6px bottom-right elbow
        [0x00, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x7E], # +6: TD (┳) Smooth 6px T-joint down
        [0x7E, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x00], # +7: TU (┻) Smooth 6px T-joint up
    ]

    def set_pipe8_set(base_cid, c_pipe):
        col_single = [(c_pipe << 4) | 1] * 8
        for idx, pat in enumerate(p8_patterns):
            set_char(base_cid + idx, pat, col_single)

    # Unified Single-Color Industrial Pipe (14 = Gray Steel Pipe)
    PIPE_COLOR = 14
    set_pipe8_set(0xC4, PIPE_COLOR)
    set_pipe8_set(0xD4, PIPE_COLOR)

    # 0xCC-0xCF: BG Enemy Frame A (16x16 Cute Clockwork Minion Robot - Magenta/White/Red)
    bge_a_tl = [0x00, 0x06, 0x0F, 0x1F, 0x3D, 0x3F, 0x7F, 0x3F]
    bge_a_tr = [0x00, 0x60, 0xF0, 0xF8, 0xBC, 0xFC, 0xFE, 0xFC]
    bge_a_bl = [0x1F, 0x3F, 0x3F, 0x1E, 0x0C, 0x1C, 0x38, 0x00]
    bge_a_br = [0xF8, 0xFC, 0xFC, 0x78, 0x30, 0x38, 0x1C, 0x00]
    bge_col_t = [0x11, 0xF1, 0xD1, 0xD1, 0xF1, 0xD1, 0x81, 0xD1]
    bge_col_b = [0xD1, 0xD1, 0x91, 0xD1, 0xE1, 0xE1, 0xF1, 0x11]
    set_block(0xCC, bge_a_tl, bge_a_tr, bge_a_bl, bge_a_br, bge_col_t, bge_col_t, bge_col_b, bge_col_b)

    # 0xD0-0xD3: BG Enemy Frame B (16x16 Walking step pose)
    bge_b_tl = [0x00, 0x0C, 0x1F, 0x3F, 0x3D, 0x7F, 0x7F, 0x3F]
    bge_b_tr = [0x00, 0x30, 0xF8, 0xFC, 0xBC, 0xFE, 0xFE, 0xFC]
    bge_b_bl = [0x1F, 0x3F, 0x3F, 0x1E, 0x18, 0x18, 0x1C, 0x00]
    bge_b_br = [0xF8, 0xFC, 0xFC, 0x78, 0x18, 0x18, 0x38, 0x00]
    set_block(0xD0, bge_b_tl, bge_b_tr, bge_b_bl, bge_b_br, bge_col_t, bge_col_t, bge_col_b, bge_col_b)

    # 0xD8-0xDB: MAGICAL BALL (16x16 Comical Sparkling Magic Crystal Orb!)
    sb_tl = [0x03, 0x0F, 0x1F, 0x33, 0x67, 0x7F, 0xFF, 0xFF]
    sb_tr = [0xC0, 0xF0, 0xF8, 0xFC, 0xEE, 0xDE, 0xFF, 0xFF]
    sb_bl = [0xFF, 0xFF, 0x7F, 0x77, 0x3F, 0x1F, 0x0F, 0x03]
    sb_br = [0xFF, 0xFF, 0xFE, 0xEE, 0xFC, 0xF8, 0xF0, 0xC0]
    sb_col_t = [0xB1, 0xF1, 0xF1, 0x71, 0xF1, 0x71, 0x71, 0xF1]
    sb_col_b = [0x71, 0xD1, 0xD1, 0xF1, 0xD1, 0x51, 0xB1, 0xB1]
    set_block(0xD8, sb_tl, sb_tr, sb_bl, sb_br, sb_col_t, sb_col_t, sb_col_b, sb_col_b)

    pipe_col = [(PIPE_COLOR << 4) | 1] * 8

    # 0x04-0x07: COMICAL BUBBLY MAGIC POTION FLASK (Steam Range Up!)
    st_tl = [0x02, 0x03, 0x07, 0x03, 0x0F, 0x1F, 0x3B, 0x37]
    st_tr = [0x04, 0xC0, 0xE0, 0xC0, 0xF0, 0xF8, 0xFC, 0xEC]
    st_bl = [0x3F, 0x3F, 0x3F, 0x1F, 0x1F, 0x0F, 0x00, 0x00]
    st_br = [0xFC, 0xFC, 0xF4, 0xF8, 0xF8, 0xF0, 0x00, 0x00]
    st_col_t = [0xF1, 0xA1, 0xA1, 0xF1, 0x71, 0xF1, 0x71, 0x71]
    st_col_b = [0x71, 0x51, 0x71, 0x51, 0x51, 0x41, 0x11, 0x11]
    set_block(0x04, st_tl, st_tr, st_bl, st_br, st_col_t, st_col_t, st_col_b, st_col_b)

    # =========================================================================
    # STEAM PISTON SHUTTER GATES (Color-Linked Open/Close Doors)
    #   0x14: Red Shutter CLOSED    | 0x18: Red Shutter OPEN (Raised Cap)
    #   0x24: Blue Shutter CLOSED   | 0x28: Blue Shutter OPEN (Raised Cap)
    #   0x70: Green Shutter CLOSED  | (0x72..0x73: Green Shutter OPEN Cap)
    # =========================================================================
    def make_shutter_gate(base_close, base_open, c_dark, c_bright):
        # Closed: Full 16x16 vertical pneumatic piston barrier with colored warning chevrons
        sh_tl = [0xFF, 0x7E, 0x5A, 0x5A, 0x7E, 0x5A, 0x5A, 0x7E]
        sh_tr = [0xFF, 0x7E, 0x5A, 0x5A, 0x7E, 0x5A, 0x5A, 0x7E]
        sh_bl = [0x5A, 0x5A, 0x7E, 0x5A, 0x5A, 0x7E, 0xFF, 0x00]
        sh_br = [0x5A, 0x5A, 0x7E, 0x5A, 0x5A, 0x7E, 0xFF, 0x00]
        col_cl_t = [0xF1, (c_bright<<4)|1, (c_bright<<4)|15, (c_dark<<4)|1,
                    (c_bright<<4)|1, (c_bright<<4)|15, (c_dark<<4)|1, (c_bright<<4)|1]
        col_cl_b = [(c_bright<<4)|15, (c_dark<<4)|1, (c_bright<<4)|1, (c_bright<<4)|15,
                    (c_dark<<4)|1, (c_bright<<4)|1, 0xF1, 0x11]
        set_block(base_close, sh_tl, sh_tr, sh_bl, sh_br, col_cl_t, col_cl_t, col_cl_b, col_cl_b)

        # Open: Retracted top header frame (top 3px only) so player can walk right through!
        op_tl = [0xFF, 0x7E, 0x3C, 0x00, 0x00, 0x00, 0x00, 0x00]
        op_tr = [0xFF, 0x7E, 0x3C, 0x00, 0x00, 0x00, 0x00, 0x00]
        col_op = [0xF1, (c_bright<<4)|1, (c_dark<<4)|1, 0x11, 0x11, 0x11, 0x11, 0x11]
        set_block(base_open, op_tl, op_tr, pat_empty, pat_empty, col_op, col_op, col_empty, col_empty)

    make_shutter_gate(0x14, 0x18, 8, 9)   # Red Shutter Gate (Closed=0x14, Open=0x18)
    make_shutter_gate(0x24, 0x28, 4, 7)   # Blue Shutter Gate (Closed=0x24, Open=0x28)
    make_shutter_gate(0x70, 0xD4, 2, 3)   # Green Shutter Gate (Closed=0x70, Open=0xD4)

    # =========================================================================
    # 0x08-0x0B: TILE_BLOCK (Movable Iron/Steel Weight Block)
    # =========================================================================
    blk_tl = [0xFF, 0x81, 0xBD, 0xA5, 0xBD, 0xA1, 0xA5, 0xA1]
    blk_tr = [0xFF, 0x81, 0xBD, 0xA5, 0xBD, 0x85, 0xA5, 0x85]
    blk_bl = [0xA1, 0xA5, 0xA1, 0xBD, 0xA5, 0xBD, 0x81, 0xFF]
    blk_br = [0x85, 0xA5, 0x85, 0xBD, 0xA5, 0xBD, 0x81, 0xFF]
    blk_col = [0xF1, 0xE1, 0xF1, 0xE1, 0xE1, 0xE1, 0xF1, 0xE1]
    set_block(0x08, blk_tl, blk_tr, blk_bl, blk_br, blk_col)

    # =========================================================================
    # Remote Control Consoles (Red=0x0C/0x10, Blue=0x1C/0x20, Green=0x98/0x9C)
    # 8x8 Industrial Floor Push-Switch sitting on top of the Girder:
    #   - State A (Raised / Pop-up: 凸): Tall 7px mushroom plunger dome on exposed steel stem
    #   - State B (Depressed / Pushed-in: 凹): Squashed 3px flat base with bright contact spark
    # =========================================================================
    def make_remote_sw(base_id, fg_off, fg_on):
        # State A (Raised / Unpressed): Tall 7px mushroom plunger dome
        sw_off_pat = [
            0x00, # ........
            0x3C, # ..####.. (Plunger cap top: Color)
            0x7E, # .######. (Plunger cap highlight: White)
            0x7E, # .######. (Plunger cap body: Color)
            0x18, # ...##... (Plunger stem: Steel Gray)
            0x18, # ...##... (Plunger stem: Steel Gray)
            0x3C, # ..####.. (Plunger base collar: Steel Gray)
            0xFF, # ######## (Base plate bolted to girder: Steel Gray)
        ]
        sw_off_col = [
            0x11,
            (fg_off << 4) | 1,
            0xF1,
            (fg_off << 4) | 1,
            0xE1,
            0xE1,
            0xE1,
            0xE1,
        ]

        # State B (Depressed / Pushed flat): 3px flat squashed base + contact spark
        sw_on_pat = [
            0x00, # ........
            0x00, # ........
            0x00, # ........
            0x00, # ........
            0x24, # ..#..#.. (Contact spark rays: White)
            0x7E, # .######. (Button squashed flat into base: Bright Color)
            0x7E, # .######. (Base collar: Steel Gray)
            0xFF, # ######## (Base plate: Steel Gray)
        ]
        sw_on_col = [
            0x11,
            0x11,
            0x11,
            0x11,
            0xF1,
            (fg_on << 4) | 1,
            0xE1,
            0xE1,
        ]

        set_char(base_id + 0, sw_off_pat, sw_off_col)
        set_char(base_id + 1, pat_empty,  col_empty)
        set_char(base_id + 2, pat_empty,  col_empty)
        set_char(base_id + 3, pat_empty,  col_empty)

        set_char(base_id + 4, sw_on_pat,  sw_on_col)
        set_char(base_id + 5, pat_empty,  col_empty)
        set_char(base_id + 6, pat_empty,  col_empty)
        set_char(base_id + 7, pat_empty,  col_empty)

    make_remote_sw(0x0C, 8, 9)  # Red Remote Switch (Medium Red -> Light Red)
    make_remote_sw(0x1C, 4, 7)  # Blue Remote Switch (Dark Blue -> Cyan)
    make_remote_sw(0x98, 2, 3)  # Green Remote Switch (Medium Green -> Light Green)

    # =========================================================================
    # 0x74-0x7F & 0xC0-0xC3: COMPACT 8x8 NOZZLE (=]) & JET SPRAY (彡)
    # =========================================================================
    noz_r_tl = [0x00, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x00]
    noz_r_tr = [0xE0, 0xF3, 0xF3, 0xF3, 0xF3, 0xF3, 0xE0, 0x00]
    noz_col_l = [(PIPE_COLOR << 4) | 1] * 8
    noz_col_r = [0xE1, 0xF1, 0xE1, 0xE1, 0xE1, 0xE1, 0xE1, 0x11]
    set_block(0x74, noz_r_tl, noz_r_tr, pat_empty, pat_empty, noz_col_l, noz_col_r, col_empty, col_empty)

    noz_l_tl = [0x07, 0xCF, 0xCF, 0xCF, 0xCF, 0xCF, 0x07, 0x00]
    noz_l_tr = [0x00, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x00]
    set_block(0x7C, noz_l_tl, noz_l_tr, pat_empty, pat_empty, noz_col_r, noz_col_l, col_empty, col_empty)

    # Comical MAGICAL BEAM (16x16 Sparkling Starlight Energy Beam!)
    jet_r_tl = [0x00, 0x10, 0x38, 0x10, 0xFF, 0xFF, 0xFF, 0xFF]
    jet_r_tr = [0x00, 0x04, 0x0E, 0x1F, 0xFF, 0xFE, 0xFF, 0xFE]
    jet_r_bl = [0xFF, 0xFF, 0x04, 0x0E, 0x04, 0x00, 0x00, 0x00]
    jet_r_br = [0xFC, 0xF0, 0x20, 0x70, 0x20, 0x00, 0x00, 0x00]
    jet_col_t = [0x11, 0xB1, 0xB1, 0x71, 0x71, 0xF1, 0xF1, 0xF1]
    jet_col_b = [0x71, 0xD1, 0xB1, 0xF1, 0xB1, 0x11, 0x11, 0x11]
    set_block(0x78, jet_r_tl, jet_r_tr, jet_r_bl, jet_r_br, jet_col_t, jet_col_t, jet_col_b, jet_col_b)

    jet_l_tl = [0x00, 0x20, 0x70, 0xF8, 0xFF, 0x7F, 0xFF, 0x7F]
    jet_l_tr = [0x00, 0x08, 0x1C, 0x08, 0xFF, 0xFF, 0xFF, 0xFF]
    jet_l_bl = [0x3F, 0x0F, 0x04, 0x0E, 0x04, 0x00, 0x00, 0x00]
    jet_l_br = [0xFF, 0xFF, 0x20, 0x70, 0x20, 0x00, 0x00, 0x00]
    set_block(0xC0, jet_l_tl, jet_l_tr, jet_l_bl, jet_l_br, jet_col_t, jet_col_t, jet_col_b, jet_col_b)

    # =========================================================================
    # 0x80-0x97 & 0xFC-0xFD: RADICAL FILL-CONTRAST 8x8 INLINE VALVES + 8x8 UPPER HANDLE
    #   - CLOSED (閉): [黒抜き / 背景同化] Dark colored body with 4x4 PURE BLACK VOID cutting pipe + Flat T-Bar (━)
    #   - OPEN   (開): [ベタ塗りつぶし] Blazing 100% SOLID WHITE STREAM connecting pipe + Tall Lever (┃) with Yellow Orb
    # =========================================================================
    # 0xFC: Handle CLOSED (Low flat horizontal T-bar with dark center stopper)
    set_char(0xFC, [0x00, 0x00, 0x00, 0x00, 0xC3, 0xFF, 0x18, 0x3C],
                   [0x11, 0x11, 0x11, 0x11, 0xF1, 0xE8, 0xE1, 0xE1])
    # 0xFD: Handle OPEN (Tall vertical lever raised high with glowing yellow/white orb!)
    set_char(0xFD, [0x3C, 0x7E, 0x3C, 0x18, 0x18, 0x18, 0x3C, 0x7E],
                   [0xB1, 0xF1, 0xB1, 0xF1, 0xE1, 0xE1, 0xE1, 0xF1])

    # 0xFE: Boiler Smokestack (煙突) Barrel & Flanged Crown Rim (sits right on Boiler Dome!)
    set_char(0xFE, [0xFF, 0xFF, 0x5E, 0x5E, 0x7E, 0x5E, 0x5E, 0x7E],
                   [0xF1, 0xE1, 0xE1, 0x61, 0xF1, 0xE1, 0x61, 0xF1])

    # 0x6D, 0x6E (Frame 1) & 0x6F, 0xFF (Frame 2): Animated Smoke Puffs above Smokestack!
    set_char(0x6D, [0x00, 0x0E, 0x1F, 0x3B, 0x3F, 0x1E, 0x3C, 0x18],
                   [0x11, 0xE1, 0xF1, 0xF1, 0xE1, 0xE1, 0xF1, 0xE1])
    set_char(0x6E, [0x1C, 0x3E, 0x7F, 0x6E, 0x3C, 0x80, 0x00, 0x00],
                   [0xE1, 0xF1, 0xE1, 0xE1, 0xE1, 0xE1, 0x11, 0x11])
    set_char(0x6F, [0x07, 0x1F, 0x3D, 0x1F, 0x0E, 0x1C, 0x3E, 0x18],
                   [0xE1, 0xF1, 0xF1, 0xE1, 0xE1, 0xF1, 0xE1, 0xE1])
    set_char(0xFF, [0x38, 0x7C, 0xFE, 0x7C, 0x38, 0xC0, 0x80, 0x00],
                   [0xF1, 0xE1, 0xE1, 0xE1, 0xE1, 0xE1, 0xE1, 0x11])

    def make_inline_valve(base_close, base_open, vcol_close, vcol_open):
        # CLOSED (閉): [黒抜き / 背景同化] 4x4 Pure Black void cutting right through the pipe!
        vc_tl = [
            0x7E, # .######. (Collar)
            0xFF, # ######## (Flange)
            0xC3, # ##....## (Pure black center 4px gap!)
            0xC3, # ##....## (Pure black center 4px gap!)
            0xC3, # ##....## (Pure black center 4px gap!)
            0xC3, # ##....## (Pure black center 4px gap!)
            0xFF, # ######## (Flange)
            0x7E, # .######. (Collar)
        ]
        col_vc = [(vcol_close << 4) | 1] * 8
        set_block(base_close, vc_tl, p8_patterns[0], pat_empty, pat_empty, col_vc, pipe_col, col_empty, col_empty)

        # OPEN (開): [ベタ塗りつぶし] Blazing 100% Solid Pure White stream filling pipe!
        vo_tl = [
            0x7E, # .######. (Collar: White rim)
            0xFF, # ######## (Flange: Bright color)
            0xFF, # ######## (Solid Pure White stream: 塗りつぶし!)
            0xFF, # ######## (Solid Pure White stream: 塗りつぶし!)
            0xFF, # ######## (Solid Pure White stream: 塗りつぶし!)
            0xFF, # ######## (Solid Pure White stream: 塗りつぶし!)
            0xFF, # ######## (Flange: Bright color)
            0x7E, # .######. (Collar: White rim)
        ]
        col_vo = [
            0xF1,                  # White top collar rim
            (vcol_open << 4) | 1,  # Bright color flange
            0xF1,                  # Solid White stream
            0xF1,                  # Solid White stream
            0xF1,                  # Solid White stream
            0xF1,                  # Solid White stream
            (vcol_open << 4) | 1,  # Bright color flange
            0xF1,                  # White bottom collar rim
        ]
        set_block(base_open, vo_tl, p8_patterns[0], pat_empty, pat_empty, col_vo, pipe_col, col_empty, col_empty)

    make_inline_valve(0x80, 0x84, 8, 9)   # Red Valve (Medium Red 8 closed -> Light Red 9 open)
    make_inline_valve(0x88, 0x8C, 4, 7)   # Blue Valve (Dark Blue 4 closed -> Cyan 7 open)
    make_inline_valve(0x90, 0x94, 2, 3)   # Green Valve (Medium Green 2 closed -> Light Green 3 open)

    # =========================================================================
    # 0x2C-0x2F: COMICAL TARGET ITEM (Smiling Sparkling Golden Star Core!)
    # =========================================================================
    tgt_tl = [0x01, 0x03, 0x07, 0x0F, 0x7F, 0xFF, 0x7B, 0x3B]
    tgt_tr = [0x80, 0xC0, 0xE0, 0xF0, 0xFE, 0xFF, 0xDE, 0xDC]
    tgt_bl = [0x1F, 0x3F, 0x3F, 0x7F, 0x7E, 0x38, 0x00, 0x00]
    tgt_br = [0xF8, 0xFC, 0xFC, 0xFE, 0x7E, 0x1C, 0x00, 0x00]
    fuel_top_col = [0xF1, 0xF1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xA1]
    fuel_bot_col = [0xA1, 0xA1, 0xA1, 0xA1, 0x91, 0x91, 0x11, 0x11]
    set_block(0x2C, tgt_tl, tgt_tr, tgt_bl, tgt_br, fuel_top_col, fuel_top_col, fuel_bot_col, fuel_bot_col)

    # 0x30-0x31: Foreground Industrial Steel Truss Girder / Catwalk (乗れる鉄骨足場)
    # Row 0: Steel Gray top rail (0xE1)
    # Rows 1-3: Diagonal steel truss web [/\ /\] (Blue-Steel 0x51 / Dark Blue 0x41)
    # Row 4: Solid lower steel flange (0x41)
    girder_l = [0xFF, 0x99, 0x5A, 0x3C, 0xFF, 0x00, 0x00, 0x00]
    girder_r = [0xFF, 0x99, 0x5A, 0x3C, 0xFF, 0x00, 0x00, 0x00]
    girder_col = [0xE1, 0x51, 0x41, 0x51, 0x41, 0x11, 0x11, 0x11]
    set_block(0x30, girder_l, girder_r, pat_empty, pat_empty, girder_col, girder_col, col_empty, col_empty)

    # =========================================================================
    # 0x34-0x3F: STEEL CATWALK GIRDER (0x36-0x37) & HUD
    # =========================================================================
    wire_h  = [0x00, 0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00, 0x00]
    wire_v  = [0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18]
    set_char(0x34, wire_h, 0xF1)
    set_char(0x35, wire_v, 0xF1)

    # 0x36-0x37: Foreground Steel Catwalk / Truss Girder (乗れる鉄骨足場)
    # Top rail (bright white 0xF1), diagonal truss web (light gray 0xE1), bottom flange (gray 0xE1)
    girder_pat = [0xFF, 0xAA, 0x55, 0xAA, 0xFF, 0x00, 0x00, 0x00]
    girder_col = [0xF1, 0xE1, 0xE1, 0xE1, 0xF1, 0x11, 0x11, 0x11]
    set_char(0x36, girder_pat, girder_col)
    set_char(0x37, girder_pat, girder_col)

    hud_chars = [
        (0x3A, [0xFB, 0xFB, 0xFB, 0x00, 0xDF, 0xDF, 0xDF, 0x00], 0xF1),
        (0x3B, [0xFB, 0xFB, 0xF3, 0x00, 0xDF, 0xDF, 0x9F, 0x00], 0xF1),
        (0x3C, [0x7A, 0x7A, 0x7A, 0x00, 0x5E, 0x5E, 0x5E, 0x00], 0xF1),
        (0x3D, [0x7B, 0x7B, 0x7B, 0x00, 0x5F, 0x5F, 0x5F, 0x00], 0xF1),
        (0x3E, [0x3C, 0x7E, 0x7E, 0x5A, 0x5A, 0x7E, 0x3C, 0x00], 0x31), # Cute NOVA/NORA Rounded-Hood Chibi Face Icon!
        (0x3F, [0x00, 0x00, 0x00, 0x7E, 0x7E, 0x00, 0x00, 0x00], 0xF1),
    ]
    for cid, pat, col in hud_chars:
        set_char(cid, pat, col)

    # =========================================================================
    # 0x40-0x6C: FONT & RADAR ICONS (TREASURE CHEST Custom Bold Font)
    # =========================================================================
    font_data = {
        0x41: [0x7C, 0xC6, 0xC6, 0xFE, 0xC6, 0xC6, 0xC6, 0x00], # A
        0x42: [0xF8, 0xCC, 0xCC, 0xFC, 0xC6, 0xC6, 0xFC, 0x00], # B
        0x43: [0x7C, 0xC6, 0xC0, 0xC0, 0xC6, 0xC6, 0x7C, 0x00], # C
        0x44: [0xF8, 0xCC, 0xC6, 0xE6, 0xC6, 0xCC, 0xF8, 0x00], # D
        0x45: [0xFE, 0xC0, 0xC0, 0xF8, 0xC0, 0xC0, 0xFE, 0x00], # E
        0x46: [0xFE, 0xC0, 0xC0, 0xF8, 0xC0, 0xC0, 0xC0, 0x00], # F
        0x47: [0x7C, 0xC6, 0xC0, 0xCE, 0xC6, 0xC6, 0x7C, 0x00], # G
        0x48: [0xC6, 0xC6, 0xC6, 0xFE, 0xC6, 0xC6, 0xC6, 0x00], # H
        0x49: [0x3C, 0x18, 0x18, 0x18, 0x18, 0x18, 0x3C, 0x00], # I
        0x4A: [0x1C, 0x0C, 0x0C, 0x0C, 0xCC, 0xCC, 0x78, 0x00], # J
        0x4B: [0xCC, 0xD8, 0xF0, 0xE0, 0xF0, 0xD8, 0xCE, 0x00], # K
        0x4C: [0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC6, 0xFE, 0x00], # L
        0x4D: [0xC6, 0xEE, 0xEE, 0xFE, 0xD6, 0xC6, 0xC6, 0x00], # M
        0x4E: [0xC6, 0xE6, 0xE6, 0xFE, 0xCE, 0xCE, 0xC6, 0x00], # N
        0x4F: [0x7C, 0xC6, 0xC6, 0xC6, 0xC6, 0xC6, 0x7C, 0x00], # O
        0x50: [0xFC, 0xC6, 0xC6, 0xFC, 0xC0, 0xC0, 0xE0, 0x00], # P
        0x51: [0x7C, 0xC6, 0xC6, 0xC6, 0xD6, 0xCE, 0x7C, 0x06], # Q
        0x52: [0xFC, 0xC6, 0xC6, 0xFC, 0xCC, 0xC6, 0xC6, 0x00], # R
        0x53: [0x7C, 0xC6, 0xC0, 0x7C, 0x06, 0xC6, 0x7C, 0x00], # S
        0x54: [0x7E, 0x5A, 0x18, 0x18, 0x18, 0x18, 0x3C, 0x00], # T
        0x55: [0xC6, 0xC6, 0xC6, 0xC6, 0xC6, 0xC6, 0x7C, 0x00], # U
        0x56: [0xC6, 0xC6, 0x44, 0x6C, 0x28, 0x38, 0x10, 0x00], # V
        0x57: [0xC6, 0xC6, 0xC6, 0xD6, 0xFE, 0xEE, 0xC6, 0x00], # W
        0x58: [0xC6, 0xC6, 0x6C, 0x38, 0x6C, 0xC6, 0xC6, 0x00], # X
        0x59: [0xC6, 0xC6, 0x6C, 0x38, 0x18, 0x18, 0x3C, 0x00], # Y
        0x5A: [0xFE, 0x06, 0x0C, 0x18, 0x30, 0x60, 0xFE, 0x00], # Z
        0x5B: [0x00, 0x18, 0x18, 0x00, 0x18, 0x18, 0x00, 0x00], # :
        0x5C: [0x06, 0x0C, 0x18, 0x30, 0x60, 0xC0, 0x80, 0x00], # /
        0x5D: [0x00, 0x00, 0x00, 0x7E, 0x7E, 0x00, 0x00, 0x00], # -
        0x5E: [0x18, 0x18, 0x18, 0x18, 0x18, 0x00, 0x18, 0x00], # !
        0x5F: [0x00, 0x00, 0x00, 0xFF, 0x00, 0x00, 0x00, 0x00], # =
        0x60: [0x7C, 0xC6, 0xCE, 0xD6, 0xE6, 0xC6, 0x7C, 0x00], # 0
        0x61: [0x18, 0x38, 0x18, 0x18, 0x18, 0x18, 0x3C, 0x00], # 1
        0x62: [0x7C, 0xC6, 0x06, 0x1C, 0x70, 0xC0, 0xFE, 0x00], # 2
        0x63: [0x7C, 0xC6, 0x06, 0x1C, 0x06, 0xC6, 0x7C, 0x00], # 3
        0x64: [0xC0, 0xCC, 0xCC, 0xCC, 0xFE, 0x0C, 0x0C, 0x00], # 4
        0x65: [0xFE, 0xC0, 0xFC, 0x06, 0xC6, 0xC6, 0x7C, 0x00], # 5
        0x66: [0x7C, 0xC6, 0xC0, 0xFC, 0xC6, 0xC6, 0x7C, 0x00], # 6
        0x67: [0xFE, 0xC6, 0x0C, 0x18, 0x30, 0x30, 0x30, 0x00], # 7
        0x68: [0x7C, 0xC6, 0xC6, 0x7C, 0xC6, 0xC6, 0x7C, 0x00], # 8
        0x69: [0x7C, 0xC6, 0xC6, 0x7E, 0x06, 0xC6, 0x7C, 0x00], # 9
    }
    for cid, pat in font_data.items():
        set_char(cid, pat, 0xF1)

    set_char(0x6A, [0x00, 0x7C, 0xBA, 0xD6, 0xFE, 0x7C, 0x38, 0x10], 0xA1)
    set_char(0x6B, [0x00, 0x00, 0x00, 0x00, 0x00, 0x18, 0x18, 0x00], 0xF1)
    set_char(0x6C, [0x00, 0x00, 0x60, 0x70, 0x78, 0x70, 0x60, 0x00], 0xA1)

    # =========================================================================
    # 0xA0-0xA7: WATER TANK & GAS TANK
    # =========================================================================
    wt_tl = [0x3F, 0x7F, 0xFF, 0xC0, 0xD1, 0xD5, 0xD5, 0xDB]
    wt_tr = [0xFC, 0xFE, 0xFF, 0x03, 0x8B, 0xAB, 0xAB, 0xDB]
    wt_bl = [0xC0, 0xFF, 0xAA, 0xFF, 0xFF, 0x7F, 0x3F, 0xFF]
    wt_br = [0x03, 0xFF, 0x55, 0xFF, 0xFF, 0xFE, 0xFC, 0xFF]
    wt_col_t = [0xE1, 0x71, 0xF4, 0xF4, 0xF4, 0xF4, 0xF4, 0xF4]
    wt_col_b = [0x74, 0xE4, 0xF5, 0x74, 0x54, 0x71, 0xE1, 0xE1]
    set_block(0xA0, wt_tl, wt_tr, wt_bl, wt_br, wt_col_t, wt_col_t, wt_col_b, wt_col_b)

    gt_tl = [0x3F, 0x7F, 0xFF, 0xC0, 0xCF, 0xD0, 0xD3, 0xCF]
    gt_tr = [0xFC, 0xFE, 0xFF, 0x03, 0xF3, 0x03, 0xCB, 0xF3]
    gt_bl = [0xC0, 0xFF, 0xDB, 0xFF, 0xFF, 0x7F, 0x3F, 0xFF]
    gt_br = [0x03, 0xFF, 0xDB, 0xFF, 0xFF, 0xFE, 0xFC, 0xFF]
    gt_col_t = [0xA1, 0xB1, 0xFA, 0xFA, 0xFA, 0xFA, 0xFA, 0xFA]
    gt_col_b = [0xBA, 0xBA, 0xFB, 0xBA, 0xA6, 0xA1, 0xE1, 0xE1]
    set_block(0xA4, gt_tl, gt_tr, gt_bl, gt_br, gt_col_t, gt_col_t, gt_col_b, gt_col_b)

    # =========================================================================
    # LARGE 32x32 (2x2 Blocks = 4x4 Chars) INDUSTRIAL BOILER
    #   Top-Left  (0xDC..0xDF): Riveted Dome Left + Water Level Sight Glass (Cyan)
    #   Top-Right (0xE0..0xE3): Riveted Dome Right + Pressure Gauge + Nameplate
    #   Bot-Left  OFF (0xA8..0xAB) / ON (0xAC..0xAF): Firebox Left + Heavy Base
    #   Bot-Right OFF (0xE4..0xE7) / ON (0xE8..0xEB): Firebox Right + Heavy Base
    # =========================================================================
    # Top-Left (0xDC): Boiler Dome Left + Smokestack Base Collar on b_tl_1!
    b_tl_0 = [0x0F, 0x1A, 0x3F, 0x6F, 0x7F, 0x00, 0x6D, 0x7F]
    b_tl_1 = [0x7E, 0xFF, 0xFC, 0xE7, 0xEF, 0x00, 0xB6, 0xFF]
    b_tl_2 = [0x5E, 0x7E, 0x5E, 0x7E, 0x5E, 0x7E, 0x00, 0x6D]
    b_tl_3 = [0xE7, 0xE0, 0xEB, 0xE0, 0xFF, 0xFF, 0x00, 0xB6]
    col_b_top_0 = [0xE1, 0xF1, 0xE1, 0xF1, 0xE1, 0xF1, 0xE1, 0xE1]
    col_b_top_2 = [0xE7, 0xE7, 0xE7, 0xE7, 0xE7, 0xE7, 0xF1, 0xE1] # Cyan sight glass!
    set_block(0xDC, b_tl_0, b_tl_1, b_tl_2, b_tl_3, col_b_top_0, col_b_top_0, col_b_top_2, col_b_top_2)

    # Top-Right (0xE0)
    b_tr_0 = [0xFF, 0xFF, 0x3F, 0xE7, 0xF7, 0x00, 0x6D, 0xFF]
    b_tr_1 = [0xF0, 0x58, 0xFC, 0xF6, 0xFE, 0x00, 0xB6, 0xFE]
    b_tr_2 = [0xFF, 0x07, 0x57, 0x07, 0xFF, 0xFF, 0x00, 0x6D]
    b_tr_3 = [0x7A, 0x7E, 0x7A, 0x7E, 0x7A, 0x7E, 0x00, 0xB6]
    set_block(0xE0, b_tr_0, b_tr_1, b_tr_2, b_tr_3, col_b_top_0, col_b_top_0, col_b_top_2, col_b_top_0)

    # Bottom-Left (0xA8 OFF / 0xAC ON) & Bottom-Right (0xE4 OFF / 0xE8 ON)
    b_bl_0 = [0x7F, 0x70, 0x67, 0x69, 0x67, 0x70, 0x00, 0x7F]
    b_bl_1 = [0xFF, 0xE3, 0xCC, 0x92, 0xCC, 0xE3, 0x00, 0xFF]
    b_bl_2 = [0x7F, 0x3F, 0x3F, 0x7F, 0xFF, 0x8F, 0xFF, 0x00]
    b_bl_3 = [0xFF, 0x03, 0x03, 0x07, 0xFF, 0xFF, 0xFF, 0x00]

    b_br_0 = [0xFF, 0xC7, 0x33, 0x49, 0x33, 0xC7, 0x00, 0xFF]
    b_br_1 = [0xFE, 0x0E, 0xE6, 0x96, 0xE6, 0x0E, 0x00, 0xFE]
    b_br_2 = [0xFF, 0xC0, 0xC0, 0xE0, 0xFF, 0xFF, 0xFF, 0x00]
    b_br_3 = [0xFE, 0xFC, 0xFC, 0xFE, 0xFF, 0xF1, 0xFF, 0x00]

    col_b_fire_off = [0x61, 0x61, 0x61, 0x61, 0x61, 0x61, 0xF1, 0xE1]
    col_b_fire_on  = [0x68, 0x6A, 0x8B, 0x8F, 0x8A, 0x68, 0xF1, 0xE1] # Glowing orange/yellow/white burner!
    col_b_pedestal = [0xE1, 0xE1, 0xE1, 0xE1, 0xF1, 0x86, 0x86, 0x11] # Integrates with Steam Pipe at row 6!

    set_block(0xA8, b_bl_0, b_bl_1, b_bl_2, b_bl_3, col_b_fire_off, col_b_fire_off, col_b_pedestal, col_b_pedestal)
    set_block(0xAC, b_bl_0, b_bl_1, b_bl_2, b_bl_3, col_b_fire_on,  col_b_fire_on,  col_b_pedestal, col_b_pedestal)
    set_block(0xE4, b_br_0, b_br_1, b_br_2, b_br_3, col_b_fire_off, col_b_fire_off, col_b_pedestal, col_b_pedestal)
    set_block(0xE8, b_br_0, b_br_1, b_br_2, b_br_3, col_b_fire_on,  col_b_fire_on,  col_b_pedestal, col_b_pedestal)

    # =========================================================================
    # LARGE 32x32 (2x2 Blocks = 4x4 Chars) STEAM ENGINE
    #   Top-Left  (0xB0..0xB3): Brass Governor + Horizontal Steam Cylinder Top
    #   Bot-Left  (0xB4..0xB7): Red-Brown Steam Cylinder + Piston Rod + Bedplate
    #   Top-Right OFF (0xEC..0xEF) / ON (0xF4..0xF7): Giant 16x24 Spoked Flywheel Top
    #   Bot-Right OFF (0xF0..0xF3) / ON (0xF8..0xFB): Giant 16x24 Spoked Flywheel Bot + Bedplate
    # =========================================================================
    # =========================================================================
    # TRUE 32x32 (4x4 Chars) STEAM ENGINE
    # Left Half (Cols 0..15):
    #   Top-Left (0xB0..0xB3): Governor (Rows 0..7) + Upper Cylinder (Rows 8..15)
    #   Bot-Left (0xB4..0xB7): Lower Cylinder + Piston Rod (Rows 16..23) + Bedplate (Rows 24..31)
    # Right Half (Cols 16..31):
    #   Top-Right (0xEC / 0xF4): Giant Flywheel Upper Half (Rows 0..15, Frame A/B)
    #   Bot-Right (0xF0 / 0xF8): Giant Flywheel Lower Half & Hub (Rows 16..31, Frame A/B)
    # =========================================================================
    import math

    def make_engine_32x32(spin_frame, gov_frame, is_on):
        grid = [[0]*32 for _ in range(32)]
        col  = [[0x11]*32 for _ in range(32)]

        # 1. Base Bedplate across bottom: rows 25..28, cols 1..30
        for r in range(25, 29):
            for c in range(1, 31):
                grid[r][c] = 1
                col[r][c] = 0xE1 if r in (25, 28) else 0x61 # Red-brown cast iron

        # 2. Giant Flywheel: Center cx=22, cy=18, Radius R=9.2 (cols 13..31)
        cx, cy, R = 22, 18, 9.2
        # Fixed smooth circular ring (identical across frames)
        for y in range(32):
            for x in range(32):
                d = math.hypot(x - cx, y - cy)
                if 8.2 <= d <= 9.8:
                    grid[y][x] = 1
                    col[y][x] = 0xF1 if (x + y) % 2 == 0 else 0xE1
                elif d <= 2.2:
                    grid[y][x] = 1
                    col[y][x] = 0x81 if d <= 1.2 else 0xF1 # Center Hub

        # Rotating spokes:
        angle_rad = 0 if spin_frame == 0 else math.pi / 4
        for i in range(4):
            a = angle_rad + i * (math.pi / 2)
            cosa = math.cos(a)
            sina = math.sin(a)
            for step in range(3, 9):
                sx = int(round(cx + cosa * step))
                sy = int(round(cy + sina * step))
                if 0 <= sx < 32 and 0 <= sy < 32:
                    grid[sy][sx] = 1
                    col[sy][sx] = 0xB1 if is_on else 0xE1

        # 3. Steel Piston rod connecting cylinder to hub: rows 17..18, cols 14..21
        for r in range(17, 19):
            for c in range(14, 22):
                grid[r][c] = 1
                col[r][c] = 0xF1 if r == 17 else 0xE1

        # 4. Horizontal Steam Cylinder (Option B: 14x9px, rows 14..22, cols 1..14)
        # Centerline aligns with piston rod (rows 17..18)
        for r in range(14, 23):
            row_col = 0xF1 if r in (14, 22) else (0x91 if r in (15, 21) else 0x81)
            for c in range(1, 15):
                grid[r][c] = 1
                col[r][c] = row_col
        # Gland packing collar where rod exits cylinder
        for r in range(16, 21):
            grid[r][14] = 1
            col[r][14] = 0xE1

        # 5. Centrifugal Governor sitting atop wide cylinder (rows 1..13, cols 1..15)
        # Central spindle: col 7, rows 1..13
        for r in range(1, 14):
            grid[r][7] = 1
            col[r][7] = 0xF1 if r <= 2 else 0xE1
        # Top brass cap: row 1, cols 6..8
        for c in range(6, 9):
            grid[1][c] = 1; col[1][c] = 0xB1

        if not is_on:
            # Stopped (OFF): Drooping narrow arms, balls hanging low near spindle
            grid[2][6] = 1; col[2][6] = 0xE1; grid[3][6] = 1; col[3][6] = 0xE1; grid[4][6] = 1; col[4][6] = 0xE1
            grid[2][8] = 1; col[2][8] = 0xE1; grid[3][8] = 1; col[3][8] = 0xE1; grid[4][8] = 1; col[4][8] = 0xE1
            for r in range(5, 7):
                grid[r][5] = 1; col[r][5] = 0xB1
                grid[r][9] = 1; col[r][9] = 0xB1
        elif gov_frame == 0:
            # Running Frame 1: Flung wide open! Centrifugal force!
            grid[2][6] = 1; col[2][6] = 0xE1; grid[3][5] = 1; col[3][5] = 0xE1
            grid[3][4] = 1; col[3][4] = 0xE1; grid[4][3] = 1; col[4][3] = 0xE1
            grid[2][8] = 1; col[2][8] = 0xE1; grid[3][9] = 1; col[3][9] = 0xE1
            grid[3][10] = 1; col[3][10] = 0xE1; grid[4][11] = 1; col[4][11] = 0xE1
            # Lower linkage back to sliding collar
            grid[5][4] = 1; col[5][4] = 0xE1; grid[6][5] = 1; col[6][5] = 0xE1; grid[7][6] = 1; col[7][6] = 0xE1
            grid[5][10] = 1; col[5][10] = 0xE1; grid[6][9] = 1; col[6][9] = 0xE1; grid[7][8] = 1; col[7][8] = 0xE1
            # Flying brass weights
            for r in range(4, 6):
                grid[r][2] = 1; col[r][2] = 0xB1
                grid[r][12] = 1; col[r][12] = 0xB1
        else:
            # Running Frame 2: Perspective spin! Angled weights
            grid[2][6] = 1; col[2][6] = 0xE1; grid[3][5] = 1; col[3][5] = 0xE1
            grid[2][8] = 1; col[2][8] = 0xE1; grid[3][9] = 1; col[3][9] = 0xE1
            grid[5][5] = 1; col[5][5] = 0xE1; grid[6][6] = 1; col[6][6] = 0xE1
            grid[5][9] = 1; col[5][9] = 0xE1; grid[6][8] = 1; col[6][8] = 0xE1
            # Angled rotating weights
            grid[3][4] = 1; col[3][4] = 0xB1; grid[4][4] = 1; col[4][4] = 0xB1
            grid[4][10] = 1; col[4][10] = 0xB1; grid[5][10] = 1; col[5][10] = 0xB1

        return grid, col

    def extract_4chars(grid, col, bx_off, by_off):
        # Extracts 4 8x8 chars (TL, TR, BL, BR) with MSX SCREEN 2 color format
        pats_out = []
        cols_out = []
        for cy_off in (0, 8):
            for cx_off in (0, 8):
                pat = []
                cbytes = []
                for r in range(8):
                    y = by_off + cy_off + r
                    p_byte = 0
                    fg_val = 0xF1
                    for c in range(8):
                        x = bx_off + cx_off + c
                        if grid[y][x]:
                            p_byte |= (0x80 >> c)
                            fg_val = col[y][x]
                    pat.append(p_byte)
                    cbytes.append(fg_val if p_byte != 0 else 0x11)
                pats_out.append(pat)
                cols_out.append(cbytes)
        return pats_out, cols_out

    # Generate Top-Left (Governor + Upper Cylinder)
    # Off: Governor Still (Drooping)
    g_off, c_off = make_engine_32x32(0, 0, False)
    p_tl_off, c_tl_off = extract_4chars(g_off, c_off, 0, 0)
    # On Frame 1: Governor Flung Wide Open
    g_on1, c_on1 = make_engine_32x32(0, 0, True)
    p_tl_on1, c_tl_on1 = extract_4chars(g_on1, c_on1, 0, 0)
    # On Frame 2: Governor Perspective Spin
    g_on2, c_on2 = make_engine_32x32(1, 1, True)
    p_tl_on2, c_tl_on2 = extract_4chars(g_on2, c_on2, 0, 0)

    # Store Top-Left default in 0xB0 (Off: Still Governor + Upper Cylinder)
    set_block(0xB0, p_tl_off[0], p_tl_off[1], p_tl_off[2], p_tl_off[3],
                    c_tl_off[0], c_tl_off[1], c_tl_off[2], c_tl_off[3])
    # Store Governor Spinning Frames in range 0x34-0x37 (Zero collisions!)
    set_char(0x34, p_tl_on1[0], c_tl_on1[0]) # Frame 1 Left
    set_char(0x35, p_tl_on1[1], c_tl_on1[1]) # Frame 1 Right
    set_char(0x36, p_tl_on2[0], c_tl_on2[0]) # Frame 2 Left
    set_char(0x37, p_tl_on2[1], c_tl_on2[1]) # Frame 2 Right

    # Bot-Left (Lower Cylinder + Piston Rod + Bedplate) -> 0xB4
    p_bl, c_bl = extract_4chars(g_off, c_off, 0, 16)
    set_block(0xB4, p_bl[0], p_bl[1], p_bl[2], p_bl[3],
                    c_bl[0], c_bl[1], c_bl[2], c_bl[3])

    # Top-Right: Flywheel Upper Half
    # Frame A (Plus spokes) -> 0xEC
    p_tr_a, c_tr_a = extract_4chars(g_on1, c_on1, 16, 0)
    set_block(0xEC, p_tr_a[0], p_tr_a[1], p_tr_a[2], p_tr_a[3],
                    c_tr_a[0], c_tr_a[1], c_tr_a[2], c_tr_a[3])
    # Frame B (Cross spokes) -> 0xF4
    p_tr_b, c_tr_b = extract_4chars(g_on2, c_on2, 16, 0)
    set_block(0xF4, p_tr_b[0], p_tr_b[1], p_tr_b[2], p_tr_b[3],
                    c_tr_b[0], c_tr_b[1], c_tr_b[2], c_tr_b[3])

    # Bot-Right: Flywheel Lower Half + Center Hub + Bedplate
    # Frame A -> 0xF0
    p_br_a, c_br_a = extract_4chars(g_on1, c_on1, 16, 16)
    set_block(0xF0, p_br_a[0], p_br_a[1], p_br_a[2], p_br_a[3],
                    c_br_a[0], c_br_a[1], c_br_a[2], c_br_a[3])
    # Frame B -> 0xF8
    p_br_b, c_br_b = extract_4chars(g_on2, c_on2, 16, 16)
    set_block(0xF8, p_br_b[0], p_br_b[1], p_br_b[2], p_br_b[3],
                    c_br_b[0], c_br_b[1], c_br_b[2], c_br_b[3])

    # =========================================================================
    # Exit Door CLOSED (0xB8) & OPEN (0xBC)
    # =========================================================================
    ex_c_tl = [0xFF, 0xC0, 0xDF, 0xC0, 0xDF, 0xC0, 0xDF, 0xC0]
    ex_c_tr = [0xFF, 0x03, 0xFB, 0x03, 0xFB, 0x03, 0xFB, 0x03]
    ex_c_bl = [0xDF, 0xC0, 0xDF, 0xC0, 0xDF, 0xC0, 0xDF, 0xFF]
    ex_c_br = [0xFB, 0x03, 0xFB, 0x03, 0xFB, 0x03, 0xFB, 0xFF]
    ex_c_col = [0xE1, 0xE1, 0x6F, 0xE1, 0x6F, 0xE1, 0x6F, 0xE1]
    set_block(0xB8, ex_c_tl, ex_c_tr, ex_c_bl, ex_c_br, ex_c_col)

    ex_o_tl = [0xFF, 0xFF, 0xDF, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0]
    ex_o_tr = [0xFF, 0xFF, 0xFB, 0x03, 0x03, 0x03, 0x03, 0x03]
    ex_o_bl = [0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xFF]
    ex_o_br = [0x03, 0x03, 0x03, 0x03, 0x03, 0x03, 0x03, 0xFF]
    ex_o_col_t = [0xF1, 0x31, 0x6F, 0xE1, 0xE1, 0xE1, 0xE1, 0xE1]
    ex_o_col_b = [0xE1, 0xE1, 0xE1, 0xE1, 0xE1, 0xE1, 0xE1, 0xF3]
    set_block(0xBC, ex_o_tl, ex_o_tr, ex_o_bl, ex_o_br, ex_o_col_t, ex_o_col_t, ex_o_col_b, ex_o_col_b)

    # 0xD4-0xD7 & 0xE4-0xE7: Armored Cat Enemy (placed at end so machinery tiles don't overwrite)
    arm_a_tl = [0x00, 0x1C, 0x3E, 0x3F, 0x7D, 0x7F, 0x7F, 0x7F]
    arm_a_tr = [0x00, 0x38, 0x7C, 0xFC, 0xBE, 0xFE, 0xFE, 0xFE]
    arm_a_bl = [0x7F, 0x3F, 0x3F, 0x1F, 0x1E, 0x1E, 0x3E, 0x00]
    arm_a_br = [0xFE, 0xFC, 0xFC, 0xF8, 0x78, 0x78, 0x7C, 0x00]
    arm_b_bl = [0x7F, 0x3F, 0x3F, 0x1F, 0x1C, 0x0E, 0x0E, 0x00]
    arm_b_br = [0xFE, 0xFC, 0xFC, 0xF8, 0x38, 0x70, 0x70, 0x00]
    arm_col_t = [0x11, 0xF1, 0xE1, 0xE1, 0x81, 0xE1, 0xB1, 0x51]
    arm_col_b = [0x51, 0xE1, 0xB1, 0x51, 0xE1, 0xE1, 0xF1, 0x11]
    set_block(0xD4, arm_a_tl, arm_a_tr, arm_a_bl, arm_a_br, arm_col_t, arm_col_t, arm_col_b, arm_col_b)
    set_block(0xE4, arm_a_tl, arm_a_tr, arm_b_bl, arm_b_br, arm_col_t, arm_col_t, arm_col_b, arm_col_b)

    # 0xEC-0xEF & 0xF0-0xF3: Green Charger Cat Enemy (Light Green / Medium Green / White)
    chg_col_t = [0x11, 0xF1, 0x31, 0x31, 0x81, 0x31, 0xB1, 0x21]
    chg_col_b = [0x21, 0x21, 0xB1, 0x21, 0xC1, 0xC1, 0xF1, 0x11]
    set_block(0xEC, bge_a_tl, bge_a_tr, bge_a_bl, bge_a_br, chg_col_t, chg_col_t, chg_col_b, chg_col_b)
    set_block(0xF0, bge_b_tl, bge_b_tr, bge_b_bl, bge_b_br, chg_col_t, chg_col_t, chg_col_b, chg_col_b)

    with open("src/data/graphics_data.h", "w") as f:
        f.write("/* Auto-generated graphics data (2048 bytes patterns, 2048 bytes colors) */\n\n")
        f.write("#ifndef GRAPHICS_DATA_H\n#define GRAPHICS_DATA_H\n\n#include <stdint.h>\n\n")

        f.write("static const uint8_t g_pat_table[2048] = {\n")
        for i in range(0, 2048, 16):
            chunk = ", ".join(f"0x{b:02X}" for b in patterns[i:i+16])
            f.write(f"    {chunk},\n")
        f.write("};\n\n")

        f.write("static const uint8_t g_col_table[2048] = {\n")
        for i in range(0, 2048, 16):
            chunk = ", ".join(f"0x{b:02X}" for b in colors[i:i+16])
            f.write(f"    {chunk},\n")
        f.write("};\n\n#endif\n")

    print("Successfully generated src/data/graphics_data.h (8x8 pipes + Large 32x32 Boiler & Steam Engine)")

if __name__ == "__main__":
    generate()

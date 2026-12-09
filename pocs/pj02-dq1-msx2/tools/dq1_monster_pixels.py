#!/usr/bin/env python3
"""
Hand-crafted 32x32 FC/MSX DQ1-Style Pixel Art Matrices for all 15 Monster Families.
Each 32x32 grid is scaled 2x cleanly (nearest-neighbor) to 64x64 for MSX2 SCREEN 5,
giving razor-sharp, authentic retro dot-art with proportional monster sizes and
full compatibility with all 40 16-byte Color LUT palette swaps!

Palette legend (DQ1 16-color V9938 palette):
  '.' : 0  Transparent
  'k' : 1  Outline black / deep navy
  'd' : 2  Dark shadow gray
  'w' : 3  Pure white
  'y' : 4  Gold / yellow
  'r' : 5  Crimson red
  'b' : 6  Royal / Slime blue
  'c' : 7  Ice cyan / light blue
  's' : 8  Skin / peach
  'n' : 9  Warm brown / brick light
  'o' : 10 Dark rock brown
  'g' : 11 Bright green
  'G' : 12 Deep green
  'm' : 13 Silver / stone light
  'p' : 14 Purple
  'P' : 15 Pink / magenta
"""

LEGEND = {
    ".": 0, "k": 1, "d": 2, "w": 3, "y": 4, "r": 5, "b": 6, "c": 7,
    "s": 8, "n": 9, "o": 10, "g": 11, "G": 12, "m": 13, "p": 14, "P": 15,
}


def decode_sprite_32x32_to_64x64(rows):
    """Parse a 32x32 ASCII pixel-art sprite (padding/validating) and scale 2x to 64x64."""
    assert len(rows) == 32, f"Expected 32 rows, got {len(rows)}"
    g32 = []
    for i, r in enumerate(rows):
        if len(r) < 32:
            r = r + "." * (32 - len(r))
        elif len(r) > 32:
            r = r[:32]
        g32.append([LEGEND[ch] for ch in r])

    # Auto-add 1px crisp black outline ('k'=1) around any non-zero pixel touching transparent
    out32 = [row[:] for row in g32]
    for y in range(32):
        for x in range(32):
            if g32[y][x] == 0:
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < 32 and 0 <= nx < 32 and g32[ny][nx] != 0:
                        out32[y][x] = 1
                        break

    # Clean 2x integer pixel scale -> 64x64
    g64 = [[0] * 64 for _ in range(64)]
    for y in range(32):
        for x in range(32):
            v = out32[y][x]
            g64[y * 2][x * 2] = v
            g64[y * 2][x * 2 + 1] = v
            g64[y * 2 + 1][x * 2] = v
            g64[y * 2 + 1][x * 2 + 1] = v
    return g64


# =============================================================================
# 1. SLIME (スライム / スライムベス / メタルスライム) — compact cute teardrop!
# =============================================================================
SPR_SLIME = [
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "...............b................",
    "...............b................",
    "..............bbb...............",
    "..............cbb...............",
    ".............ccbbb..............",
    "............ccbbbbb.............",
    "...........cwbbbbbbb............",
    "..........ccbbbbbbbbb...........",
    ".........ccbbbbbbbbbbb..........",
    "........ccbwkbbbbwkbbbb.........",
    "........cbbwwbbbbwwbbbb.........",
    "........cbbbbbbbbbbbbbb.........",
    "........bbbbbbbbbbbbbbb.........",
    "........bbbrbbbbbbbrbbb.........",
    ".........bbbrrrrrrrbbb..........",
    "..........bbbrrrrrbbb...........",
    "...........bbbbbbbbb............",
    ".............bbbbb..............",
    "................................",
    "................................",
]

# =============================================================================
# 2. DRAKEE (ドラキー / メイジドラキー / ドラキーマ) — classic bat with tongue!
# =============================================================================
SPR_DRAKEE = [
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "...........b........b...........",
    "...........bb......bb...........",
    "....b......bbb....bbb......b....",
    "...bbb....bbbbbbbbbbbb....bbb...",
    "..bpppbb..bccbbbbbbbbb..bbpppb..",
    "..bppppbb.bcbbbbbbbbbb.bbppppb..",
    "..bppppppbbcyybbbbbbyybbpppppb..",
    "...bpppppbbykybbbbbykybbppppb...",
    "....bppbbbbyyybbbbbyyybbbbpb....",
    ".....b..bbbbbbbbbbbbbbbb..b.....",
    "........bbbbkrrrrrrkbbbb........",
    ".........bbbwkrrrrkwbbb.........",
    "..........bbbbkrrkbbbb..........",
    "...........bbbbrrbbbb...........",
    "............bbbrrbbb............",
    "..............rrrr..............",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 3. GHOST (ゴースト / メトロゴースト / ヘルゴースト) — pointed cap & floating sheet!
# =============================================================================
SPR_GHOST = [
    "................................",
    "................................",
    "................................",
    "................................",
    "..................p.............",
    ".................pp.............",
    "...............pppp.............",
    "..............pppppp............",
    ".............pppppppp...........",
    "............pppppppppp..........",
    "..........yyyyyyyyyyyyyy........",
    "...........ccbbbbbbbbbb.........",
    "..........cccbbbbbbbbbbb........",
    ".........cccwkkbbbbwkkbbb.......",
    ".........cccykkbbbbykkbbb.......",
    "......cc.cccbbbbbbbbbbbbb.bb....",
    ".....cccccccbbbbbbbbbbbbbbbbb...",
    ".....cccccccbbkrrrrrkbbbbbbbb...",
    "......cc.cccbbkrwrrwkbbbb.bb....",
    ".........ccccbbkrrrkbbbbb.......",
    ".........ccccbbbkrkbbbbbb.......",
    ".........ccccbbbbbbbbbbbb.......",
    "........cccccbbbbbbbbbbbbb......",
    "........cccccbbbbbbbbbbbbb......",
    "........ccc.ccbbb.bbb.bbbb......",
    "........cc...cbb...bb..bbb......",
    "........c.....b.........b.......",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 4. WIZARD (まほうつかい / まどうし / だいまどう) — tall crooked hat, beard & staff!
# =============================================================================
SPR_WIZARD = [
    "................................",
    "................................",
    "..................pp............",
    ".................ppp............",
    "...............ppppp............",
    "..............ppppppp...........",
    ".............ppppppppp..........",
    "............cpppppppppp....y....",
    "...........ccpppppppppp...ywy...",
    "..........yyyyyyyyyyyyyy..yyy...",
    "........pppppppppppppppp...n....",
    "..........ssskksskksss.....n....",
    "..........ssswksswksss.....n....",
    "...........ssssssssss......n....",
    "...........swwwwwwwws......n....",
    "..........bbwmwwwwmbbb.....n....",
    ".........cbbbwwwwwwbbbb...yn....",
    "........ccbbbbmwwmbbbbbb..nn....",
    ".......ccbbbybbwwbbybbbbb.sn....",
    ".......ccbbbyybbbbyybbbbbb.n....",
    ".......cbbbbyybbbbyybbbbbb.n....",
    "........bbbbyybbbbyybbbbb..n....",
    "........bbbbyybbbbyybbbbb..n....",
    ".......cbbbbyybbbbyybbbbbb.n....",
    ".......cbbbbyybbbbyybbbbbb.n....",
    "......ccbbbbyybbbbyybbbbbbb.....",
    "......ccbbbbyybbbbyybbbbbbb.....",
    "......yyyyyyyyyyyyyyyyyyyyy.....",
    "........oooo........oooo........",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 5. SCORPION (おおさそり / てつのさそり / しのさそり) — arched stinger & giant claws!
# =============================================================================
SPR_SCORPION = [
    "................................",
    "................................",
    "................................",
    "..............nnnn..............",
    "............nnnnnnno............",
    "...........rr....nnno...........",
    "..........rwr.....nnno..........",
    "..........rr.......nnno.........",
    "...................nnno.........",
    "....rr.............nnno...rr....",
    "...rrr............nnnno..rrr....",
    "..rrr.r..........nnnno..r.rrr...",
    "..rrrrr..........nnno...rrrrr...",
    "..rrrrr.........nnno....rrrrr...",
    "...rrr..n......nnno....n.rrr....",
    "....nn..nn....nnno....nn.nn.....",
    ".....nn..nnnnnnnnno..nn.nn......",
    "......nnnnkynnnnyknoonn.........",
    ".......nnnyknnnnyknnoo..........",
    ".......nnnnnnnnnnnnooo..........",
    "......onnnkknnnnkknnooo.........",
    ".....ooonnnnnnnnnnnnoooo........",
    "....oo.oonnnnnnnnnnoo..oo.......",
    "...oo...oonnnnnnnnoo....oo......",
    "..oo..oo.oonnnnnnoo.oo...oo.....",
    ".....oo...oonnnnoo...oo.........",
    "....oo....oo....oo....oo........",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 6. MEDA (メーダ / メーダロード) — cyclops spiked shell & tentacles!
# =============================================================================
SPR_MEDA = [
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "...........gg....gg.............",
    "..........gggg..gggg............",
    "........gggggggggggggg..........",
    ".......ggggggggggggggGG.........",
    "......gggggwwwwwwggggGGG........",
    ".....ggggwwyyyyyywwgggGGG.......",
    ".....gggwwyyrrrrrywwggGGG.......",
    ".....gggwwyyrwkrrrywggGGG.......",
    ".....gggwwyyrrrrrywwggGGG.......",
    ".....ggggwwyyyyyywwgggGGG.......",
    "......gggggwwwwwwggggGGG........",
    ".......ggggggggggggGGGG.........",
    "........GGGggggggGGGGG..........",
    ".......pp.pp.pp.pp.pp...........",
    "......pp..pp.pp..pp.pp..........",
    ".....pp..pp..pp...pp.pp.........",
    "....pp...pp..pp....pp.pp........",
    "....pp..pp...pp.....pp.pp.......",
    ".....p..pp...pp......p..p.......",
    "........p.....p.................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 7. DROLL (ドロル / ドロルメイジ) — twin eyestalks & toothy slug!
# =============================================================================
SPR_DROLL = [
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    ".......yyy............yyy.......",
    "......yykyy..........yykyy......",
    "......yykyy..........yykyy......",
    ".......yyy............yyy.......",
    "........pp............pp........",
    ".........pp..........pp.........",
    "..........pp........pp..........",
    "..........pppppppppppp..........",
    "........ppPPPPpppppppppp........",
    ".......pPPPPPPppppppppppp.......",
    "......ppPPPPpppppppppppppp......",
    "......pppppppppppppppppppp......",
    ".....pppppkkkkkkkkkkkkppppp.....",
    ".....ppppkwkwwkwwkwwkpppppp.....",
    ".....ppppkrrrrrrrrrrkpppppp.....",
    ".....ppppkwwkwwkwwkwkpppppp.....",
    "......ppppkkkkkkkkkkpppppp......",
    "......pppppppppppppppppppp......",
    ".....gggggggggggggggggggggg.....",
    "....gggggggggggggggggggggggg....",
    ".....gggggggggggggggggggggg.....",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 8. SKELETON (がいこつ / しりょう / しりょうのきし) — skull, ribs, sword & shield!
# =============================================================================
SPR_SKEL = [
    "................................",
    "................................",
    "................................",
    ".............wwwwm..............",
    "......w.....wwwwmmm.............",
    "......w....wwwwwwmmm............",
    "......w....wwkkwwkkm............",
    "......w....wwkkwwkkm............",
    "......w....wwwwkwwmm............",
    "......w.....wkwwkwm.............",
    "......w......wwwww..............",
    "......w.......wmw...............",
    "......w....wwbbbbbww............",
    "......w...wwkbbbbbkww...........",
    "......w...w.wwwwwmm.w...bbbb....",
    "......w...w.wkwwwkm.w..bbrrbb...",
    ".....yyy..w.wwwwwmm.w..bbrrbb...",
    "......n...w..bbbbb..w..rrrrrr...",
    "......n...w.bbbbbbb.w..rrrrrr...",
    "......n.....bbbbbbb....bbrrbb...",
    "............bb...bb....bbrrbb...",
    "............ww...mm.....bbbb....",
    "............ww...mm......bb.....",
    "............wm...mm.............",
    "............ww...mm.............",
    "............ww...mm.............",
    "............ww...mm.............",
    "...........www...mmm............",
    "................................",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 9. WOLF / LYCANTHROPE (リカント / リカントマムル / キラーリカント) — snarling werewolf!
# =============================================================================
SPR_WOLF = [
    "................................",
    "................................",
    "................................",
    "..........nn......oo............",
    "..........nnn....ooo............",
    "..........nnnnnnnnno............",
    ".........nnnnnnnnnnoo...........",
    ".........nnrynnnyrnoo...........",
    ".........nnnnssssnnoo...........",
    "...w.w....nnsskkssno.....w.w....",
    "...nnn....nnwsssswno.....ooo....",
    "...nnnn....nssssssn.....oooo....",
    "....nnnn..nnnnnnnnno...oooo.....",
    ".....nnnnnnnnssssnnnoooooo......",
    "......nnnnnnssssssnnnoooo.......",
    ".......nnnnnssssssnnnooo........",
    "........nnnnssssssnnnoo.........",
    "........nnnnssssssnnnoo.........",
    "........nnnnnssssnnnooo.........",
    "........nnnnnnnnnnnnooo.........",
    "........nnnnnnnnnnnnooo.........",
    "........nnnnn....nnnooo.........",
    "........nnnn......nnooo.........",
    "........nnnn......nnooo.........",
    "........nnnn......nnooo.........",
    "........nnnn......nnooo.........",
    ".......wwnn........ooww.........",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 10. GOLEM (ゴールドマン / ゴーレム / ストーンマン) — towering brick colossus!
# =============================================================================
SPR_GOLEM = [
    "................................",
    "................................",
    "...........nndnndood............",
    "...........nnnnnnooo............",
    "..........ddddddddddd...........",
    "..........nnnyknnykoo...........",
    "..........nnnyknnykoo...........",
    "..........ddddddddddd...........",
    "..........nndnndnndoo...........",
    ".......ddddddddddddddddd........",
    "....nn.nnnndnnnndnnnoooo.oo.....",
    "...nnn.nnnnnnnnnnnnnoooo.ooo....",
    "...ddd.ddddddddddddddddd.ddd....",
    "...nnn.nndnnnndnnnndoooo.ooo....",
    "...nnn.nnnnnnnnnnnnnoooo.ooo....",
    "...ddd.ddddddddddddddddd.ddd....",
    "...nnn.nnnndnnnndnnnoooo.ooo....",
    "...nnn.nnnnnnnnnnnnnoooo.ooo....",
    "...ddd.ddddddddddddddddd.ddd....",
    "...nnn.nndnnnndnnnndoooo.ooo....",
    "...nnn.nnnnnnnnnnnnnoooo.ooo....",
    "...ddd..ddddddddddddddd..ddd....",
    "...nnn..nnnnnd...dooooo..ooo....",
    "........nnnnn.....ooooo.........",
    "........ddddd.....ddddd.........",
    "........nnndn.....oodoo.........",
    "........nnnnn.....ooooo.........",
    "........ddddd.....ddddd.........",
    ".......nnnnnn.....oooooo........",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 11. CHIMERA (キメラ / メイジキメラ / スターキメラ) — feathered bird-serpent!
# =============================================================================
SPR_CHIMERA = [
    "................................",
    "................................",
    "..............rrrr..............",
    ".............rrrrrr.............",
    "............gggggggg............",
    "...........ggwkggkwgg...........",
    "..rr.......ggggyygggg.......rr..",
    "..rrr......gggyyyyggg......rrr..",
    ".rryrr......ggyyyygg......rryrr.",
    ".rryrrr......ggyygg......rrryrr.",
    ".rryyrrr...gggggggggg...rrryyrr.",
    "..rryyrrr.ggggyyyygggg.rrryyrr..",
    "..rryyyrrrgggyyyyyygggrrryyyrr..",
    "...rryyyrrgggyyyyyygggrryyyrr...",
    "....rryyrrgggyyyyyygggrryyrr....",
    ".....rrrr.gggyyyyyyggg.rrrr.....",
    "...........gggyyyyggg...........",
    "............gggyyggg............",
    ".............ggggGG.............",
    "..............gggGG.............",
    "...............ggGGG............",
    "................ggGGG...........",
    ".................ggGG...........",
    "...............ggggGG...........",
    "............ggggggGG............",
    "..........ggggGGGG..............",
    "...........gggg.................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 12. ARMORED KNIGHT (よろいのきし / かげのきし / あくまのきし / しにがみのきし)
# =============================================================================
SPR_KNIGHT = [
    "................................",
    "..............rrrr..............",
    ".............rrrrrr.............",
    "............mmmmdddd............",
    "...........mmmmmmdddd...........",
    ".....mm....mmkrrkrrkd...........",
    "....mmm....mmkkkkkkkd...........",
    "...mmwmm...mmmmmmdddd...........",
    "...mmwmm....mmmddddd............",
    "....mwm...bbbbmmmmbbbb..........",
    ".....w...mmmbbmmmmbbddd.........",
    ".....w..mmmmmmmmmmmmdddd........",
    ".....w..mmmymmmmmmmmyddd..bbbb..",
    ".....w..mmmmyyyyyyyydddd.bbbybb.",
    ".....w..bmmmmmmmmmmmdddb.bbbybb.",
    "....yyy.bbmmmmmmmmmmddbb.byyyyb.",
    ".....n..bbmmyyyyyyymddbb.bbbybb.",
    ".....n..bbmmmmmmmmmmddbb.bbbybb.",
    ".....n..bbmmmd...ddmddbb..bbbb..",
    "........bbmmm.....ddddbb...bb...",
    "........bbmmm.....ddddbb........",
    "..........mmm.....dddd..........",
    "..........mmm.....dddd..........",
    "..........mmm.....dddd..........",
    "..........mmm.....dddd..........",
    "..........mmm.....dddd..........",
    ".........mmmm.....ddddd.........",
    ".........yyyy.....yyyyy.........",
    "................................",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 13. DRAGON (ドラゴン / キースドラゴン / ダースドラゴン) — classic roaring dragon!
# =============================================================================
SPR_DRAGON = [
    "................................",
    ".........y............y.........",
    "..........yw........wy..........",
    "...........gg......gg...........",
    "...r.......gggggggggg.......r...",
    "..rrr.....ggggggggggGG.....rrr..",
    ".rrrrr....ggrkggggkrGG....rrrrr.",
    ".rrGrrr...ggggggggggGG...rrrGrr.",
    ".rrGGrrr...gwkwwkwwkG...rrrGGrr.",
    "..rrGGrrr...ggkkkkgg...rrrGGrr..",
    "..rrGGGrrr..ggyyyygg..rrrGGGrr..",
    "...rrGGGrr.gggyyyyggg.rrGGGrr...",
    "...rrGGGGrrgggyyyygggrrGGGGrr...",
    "....rrGGGrrggynnnnyggrrGGGrr....",
    ".....rrrr.ggggyyyygggg.rrrr.....",
    "..........ggggyyyygggg..........",
    ".........ggggynnnnyggGG.........",
    ".........ggggyyyyyyggGG.........",
    "........gggggyyyyyygggGG........",
    "........ggggynnnnnnyggGG........",
    "........ggggyyyyyyyyggGG........",
    "........gggggyyyyyygggGG........",
    ".........ggggynnnnyggGG.........",
    ".........ggggg....gggGG.........",
    "........ggggg......gggGG........",
    "........gggg........ggGG........",
    ".......wwgww........wwGww.......",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 14. DRAGONLORD FORM 1 (りゅうおう変身前) — regal horned-crown dark sorcerer!
# =============================================================================
SPR_BOSS = [
    "................................",
    "..........yy........yy..........",
    "..........yyy......yyy..........",
    "..........yyyyyyyyyyyy..........",
    "..........pppppppppppp..........",
    "..........ppsssssssspp......c...",
    "..........ppsrksskrspp.....cwc..",
    "..........ppsssssssspp......c...",
    "..........ppsskkkksspp......n...",
    "...........ppsssssspp.......n...",
    ".........bbbppppppppbbb.....n...",
    "........bbbpppyrrpyppbbb....n...",
    ".......bbbppppprrpppppbbb...n...",
    ".......bbbppppyrrpypppbbb...y...",
    "......bbbppppppyrppppppbbb..n...",
    "......bbbpppppyrrpyppppbbb..n...",
    "......bbbppppppyrppppppbbb..n...",
    ".....bbbbpppppyrrpyppppbbbb.n...",
    ".....bbbbppppppyrppppppbbbb.n...",
    ".....bbbbpppppyrrpyppppbbbb.n...",
    "....bbbbbppppppyrppppppbbbbb....",
    "....bbbbbpppppyrrpyppppbbbbb....",
    "....bbbbbppppppyrppppppbbbbb....",
    "...bbbbbbpppppyrrpyppppbbbbbb...",
    "...bbbbbbppppppyrppppppbbbbbb...",
    "...bbbbbbpppppyrrpyppppbbbbbb...",
    "...yyyyyyyyyyyyyyyyyyyyyyyyyy...",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
]

# =============================================================================
# 15. TRUE DRAGONLORD FORM 2 (りゅうおう真の姿) — colossal full-32x32 winged dragon!
# =============================================================================
SPR_TRUEDL = [
    "........y..............y........",
    ".........yw..........wy.........",
    "..p.......yw........wy.......p..",
    ".ppp.......pppppppppp.......ppp.",
    ".ppcp.....pppppppppppp.....pcpp.",
    "ppccpp....pprkppppkrpp....ppccpp",
    "ppcbcpp...pprypppprypp...ppcbcpp",
    "ppcbccpp..ppwkwkkwkwpp..ppccbcpp",
    "ppbbbccpp..pprrrrrrpp..ppccbbbpp",
    ".pbbbbccpp..ppwkkwpp..ppccbbbbp.",
    ".pbbbbbbcpp.ppyyyypp.ppcbbbbbbp.",
    "..pbbbbbbcppppyyyypppppcbbbbbp..",
    "..pbbbbbbbpppymmmmmypppbbbbbp...",
    "...pbbbbbbpppyyyyyyypppbbbbp....",
    "...pbbbbbbpppymmmmmypppbbbbp....",
    "....pbbbbbpppyyyyyyypppbbbp.....",
    ".....ppppp.ppymmmmmypp.ppp......",
    "..........pppyyyyyyyppp.........",
    ".........ppppymmmmmypppp........",
    ".........ppppyyyyyyypppp........",
    "........pppppymmmmmyppppp.......",
    "........pppppyyyyyyyppppp.......",
    "........pppppymmmmmyppppp.......",
    "........pppppyyyyyyyppppp.......",
    ".........ppppymmmmmypppp........",
    ".........pppppyyyyyppppp........",
    "........ppppp.......ppppp.......",
    ".......pppppp.......pppppp......",
    "......wwpwwwp.......pwwwpww.....",
    "......w.w.w.w.......w.w.w.w.....",
    "................................",
    "................................",
]

ALL_MONSTER_SHAPES = {
    "slime":    SPR_SLIME,
    "drakee":   SPR_DRAKEE,
    "ghost":    SPR_GHOST,
    "wizard":   SPR_WIZARD,
    "scorpion": SPR_SCORPION,
    "meda":     SPR_MEDA,
    "droll":    SPR_DROLL,
    "skel":     SPR_SKEL,
    "wolf":     SPR_WOLF,
    "golem":    SPR_GOLEM,
    "chimera":  SPR_CHIMERA,
    "knight":   SPR_KNIGHT,
    "dragon":   SPR_DRAGON,
    "boss":     SPR_BOSS,
    "truedl":   SPR_TRUEDL,
}

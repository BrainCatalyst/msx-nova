#!/usr/bin/env python3
"""
NOVA: RUNE MATRIX — Reverse Stage Generator & Full Exhaustive DFS Solver
Target Hardware: MSX1 (Z80A @ 3.58MHz / 32KB ROM / SCREEN 1)

Implements Section 2 & Section 5 of the Specification:
1. 25-bit board representation (x in [0..4], y in [0..4], bit_idx = y * 5 + x)
2. 12 line clear masks (5 rows, 5 cols, 2 diagonals)
3. 5 piece types, 18 total rotation/mirror forms in 3x3 local coordinates
4. Reverse generation from state = anchor_mask with >= 1 reverse line-clear and N piece placements
5. Exhaustive DFS solver with memoization on (board, used_hand_bitmask, line_cleared_flag)
   Ensuring:
   - Condition 1: At least 1 clearing solution path exists (board == anchor_mask after all N pieces)
   - Condition 2: ZERO solution paths exist that solve the board WITHOUT triggering at least one 5-in-a-row line clear!
   - Condition 3: Solution ratio is bounded (not trivial/guessable; <= 5% of valid leaf paths)
6. Outputs C header (stages_data.h), binary (stages.bin), and Z80 assembly table (stages_data.inc)
"""

import os
import random
import struct
from typing import Dict, List, Set, Tuple

# =============================================================================
# 2.1 & 2.2: 25-Bit Board Constants & 12 Line Masks
# =============================================================================
LINES: List[int] = [
    # Horizontal Rows (5)
    0x000001F,  # Row 0: 0,1,2,3,4
    0x00003E0,  # Row 1: 5,6,7,8,9
    0x0007C00,  # Row 2: 10,11,12,13,14
    0x00F8000,  # Row 3: 15,16,17,18,19
    0x1F00000,  # Row 4: 20,21,22,23,24
    # Vertical Columns (5)
    0x0108421,  # Col 0: 0,5,10,15,20
    0x0210842,  # Col 1: 1,6,11,16,21
    0x0421084,  # Col 2: 2,7,12,17,22
    0x0842108,  # Col 3: 3,8,13,18,23
    0x1084210,  # Col 4: 4,9,14,19,24
    # Diagonals (2)
    0x1041041,  # Diag 0: 0,6,12,18,24
    0x0111110,  # Diag 1: 4,8,12,16,20
]

# =============================================================================
# 2.3: 5 Piece Types & All 18 Forms in 3x3 Local Bounding Box (dx, dy in 0..2)
# =============================================================================
PIECE_NAMES = [
    "I-LINE",   # Piece 0: Straight (2 forms)
    "L-CORNER", # Piece 1: L-shape (4 forms)
    "SLASH",    # Piece 2: Diagonal line (2 forms)
    "OBTUSE-V", # Piece 3: Obtuse V-bend (8 forms)
    "TRIANGLE", # Piece 4: Small triangle (2 forms)
]

PIECE_FORMS: List[List[Tuple[Tuple[int, int], Tuple[int, int], Tuple[int, int]]]] = [
    # Piece 0: Straight I (2 forms)
    [
        ((0, 1), (1, 1), (2, 1)),  # Form 0: Horizontal
        ((1, 0), (1, 1), (1, 2)),  # Form 1: Vertical
    ],
    # Piece 1: L-shape (4 forms)
    [
        ((0, 0), (0, 1), (1, 1)),  # Form 2
        ((1, 0), (2, 0), (1, 1)),  # Form 3
        ((1, 1), (2, 1), (2, 2)),  # Form 4
        ((1, 1), (0, 2), (1, 2)),  # Form 5
    ],
    # Piece 2: Diagonal Straight (2 forms)
    [
        ((0, 0), (1, 1), (2, 2)),  # Form 6: Down-Right
        ((2, 0), (1, 1), (0, 2)),  # Form 7: Down-Left
    ],
    # Piece 3: Obtuse V-shape (8 forms: 1 orthogonal edge + 1 diagonal edge in 4 rotations x 2 mirrors)
    [
        ((0, 0), (1, 1), (2, 1)),  # Form 8
        ((2, 0), (1, 0), (0, 1)),  # Form 9
        ((1, 0), (1, 1), (2, 2)),  # Form 10
        ((1, 0), (2, 1), (2, 2)),  # Form 11
        ((0, 1), (1, 1), (2, 2)),  # Form 12
        ((2, 1), (1, 2), (0, 2)),  # Form 13
        ((0, 0), (1, 1), (1, 2)),  # Form 14
        ((0, 0), (0, 1), (1, 2)),  # Form 15
    ],
    # Piece 4: Small Triangle (4 forms: all four 90-degree rotations in 3x3 local coordinates: Up, Right, Down, Left)
    [
        ((1, 0), (0, 1), (2, 1)),  # Form 16: Up (^)
        ((1, 0), (2, 1), (1, 2)),  # Form 17: Right (>)
        ((0, 1), (2, 1), (1, 2)),  # Form 18: Down (v)
        ((1, 0), (0, 1), (1, 2)),  # Form 19: Left (<)
    ],
]

# Flatten all 20 forms for quick indexing (0..19)
ALL_18_FORMS: List[Tuple[int, int, Tuple[Tuple[int, int], Tuple[int, int], Tuple[int, int]]]] = []
PIECE_FORM_START: List[int] = []
PIECE_FORM_COUNT: List[int] = []

for pid, forms in enumerate(PIECE_FORMS):
    PIECE_FORM_START.append(len(ALL_18_FORMS))
    PIECE_FORM_COUNT.append(len(forms))
    for fidx, pts in enumerate(forms):
        ALL_18_FORMS.append((pid, fidx, pts))

assert len(ALL_18_FORMS) == 20, f"Expected 20 forms, got {len(ALL_18_FORMS)}"


# Precompute valid board placement masks for each form at each anchor (cx, cy) in [-1..4] x [-1..4]
# Note: Following Section 2.3:
# "各構成点 (cx + dx, cy + dy) がすべて 0 <= x <= 4 かつ 0 <= y <= 4 に収まっていること"
# where cx, cy is the top-left of the 3x3 local bounding box (or cursor position).
# Let's check: in 3x3 local coords (dx, dy in 0..2), if cursor is at (cx, cy) where cx, cy in [-1..3],
# any point with 0 <= cx+dx <= 4 and 0 <= cy+dy <= 4 is valid!
# Specifically, on a 5x5 board, if the player moves a cursor (cx, cy) representing the center (dx=1, dy=1)
# or top-left (dx=0, dy=0):
# Wait: in Section 2.3: "各構成点 (cx + dx, cy + dy) がすべて 0 <= x <= 4 かつ 0 <= y <= 4 に収まっていること"
# Notice that form 0 is (0,1),(1,1),(2,1). If cx can be 0..2 and cy can be -1..3 (or if we center-offset by -1,
# so cursor is at board square (bx, by) in 0..4, and cx = bx - 1, cy = by - 1, then bx+dx-1 in 0..4)!
# Notice how if cx = bx - 1, cy = by - 1 (where bx, by in [0..4] is the cursor position on the 5x5 grid):
# Then for Form 0 ((0,1),(1,1),(2,1)), at by=0 (top row, cy=-1), the points are (bx-1, 0), (bx, 0), (bx+1, 0)!
# That allows placing the horizontal bar on Row 0 (y=0) and Row 4 (y=4) and Col 0 (x=0) and Col 4 (x=4)!
# If cx, cy were restricted to >= 0 without allowing cx=-1 or cy=-1, then Form 0 ((0,1),(1,1),(2,1)) could NEVER
# be placed on Row 0 (y=0) because dy=1 would mean y = cy + 1 >= 1!
# Therefore, allowing any placement (cx, cy) where all 3 points (cx + dx, cy + dy) satisfy 0 <= x <= 4 and 0 <= y <= 4
# (which corresponds to cursor center (bx, by) = (cx + 1, cy + 1) in [0..4] x [0..4]) is both mathematically
# complete and matches the 5x5 cursor movement!
FORM_PLACEMENTS: List[List[Tuple[int, int, int]]] = []  # form_id -> list of (bx, by, piece_mask)
PIECE_UNIQUE_MASKS: List[List[int]] = []  # pid -> list of unique 25-bit piece_masks across all rotations & positions

for form_id, (pid, fidx, pts) in enumerate(ALL_18_FORMS):
    placements = []
    for by in range(5):
        for bx in range(5):
            cx = bx - 1
            cy = by - 1
            mask = 0
            valid = True
            for dx, dy in pts:
                x = cx + dx
                y = cy + dy
                if 0 <= x <= 4 and 0 <= y <= 4:
                    mask |= 1 << (y * 5 + x)
                else:
                    valid = False
                    break
            if valid:
                placements.append((bx, by, mask))
    FORM_PLACEMENTS.append(placements)

for pid in range(5):
    seen_masks: List[int] = []
    start = PIECE_FORM_START[pid]
    count = PIECE_FORM_COUNT[pid]
    for fid in range(start, start + count):
        for _bx, _by, mask in FORM_PLACEMENTS[fid]:
            if mask not in seen_masks:
                seen_masks.append(mask)
    PIECE_UNIQUE_MASKS.append(seen_masks)


def apply_turn(board: int, piece_mask: int, anchor_mask: int) -> Tuple[int, int, int]:
    """
    Section 2.4: Strict 1-Turn Placement, XOR Inversion, and Line Clear Flow.
    Returns (new_board, clear_mask, lines_cleared).
    """
    # 1. XOR inversion
    board ^= piece_mask
    # 2. Force-maintain always-lit anchor squares
    board |= anchor_mask
    # 3. Simultaneous line detection
    clear_mask = 0
    lines_cleared = 0
    for line in LINES:
        if (board & line) == line:
            clear_mask |= line
            lines_cleared += 1
    # 4. Line clear execution & anchor re-application
    if lines_cleared > 0:
        board &= ~clear_mask
        board |= anchor_mask
    return board, clear_mask, lines_cleared


def has_any_line(board: int) -> bool:
    for line in LINES:
        if (board & line) == line:
            return True
    return False


# =============================================================================
# Section 5.3: Exhaustive DFS Solver with Memoization
# =============================================================================
def solve_stage_dfs(
    init_board: int,
    blocked_mask: int,
    anchor_mask: int,
    hand: List[int],
) -> Tuple[bool, int, int, int, List[Tuple[int, int, int, int]]]:
    """
    Exhaustively searches all permutations of hand order, rotation forms, and positions.
    Wait: Since hand pieces of the same piece ID are identical, we canonicalize hand ordering
    or branch over distinct available piece IDs at each step, OR branch over all valid
    unique (form, position) masks for each step.
    Let's check: in gameplay, the player picks an unused hand card i in [0..N-1], rotates to a form,
    and places at (bx, by).
    To make DFS super fast and exact:
    At each depth, we can either:
    - Branch over distinct piece IDs remaining in hand, and for each piece ID, branch over all valid
      piece_masks (where (piece_mask & blocked_mask) == 0).
    - Track:
      * can_win_with_clear: whether current state can reach board == anchor_mask with >= 1 line clear
      * can_win_without_clear: whether current state can reach board == anchor_mask with 0 line clears
      * win_paths: number of valid move sequences that clear the stage
      * total_paths: total number of valid move sequences of length N (or early dead-ends)
    Returns:
      (is_valid_stage, win_paths_with_clear, win_paths_no_clear, total_leaf_paths, sample_solution)
    """
    n_hand = len(hand)
    # Pre-filter valid unique masks per piece ID for this stage's blocked_mask
    valid_masks_by_pid: Dict[int, List[Tuple[int, int, int, int]]] = {}
    for pid in set(hand):
        plist = []
        seen_m = set()
        start = PIECE_FORM_START[pid]
        count = PIECE_FORM_COUNT[pid]
        for fid in range(start, start + count):
            for bx, by, mask in FORM_PLACEMENTS[fid]:
                if (mask & blocked_mask) == 0 and mask not in seen_m:
                    seen_m.add(mask)
                    plist.append((fid, bx, by, mask))
        valid_masks_by_pid[pid] = plist

    # Memoization table:
    # state = (board, remaining_counts_tuple, had_line_clear)
    # value = (win_with_clear_count, win_no_clear_count, total_paths_count)
    memo: Dict[Tuple[int, int, bool], Tuple[int, int, int]] = {}

    # Represent remaining hand as a canonical bitmask or base-7 integer of counts per pid (0..4)
    init_counts = [0] * 5
    for pid in hand:
        init_counts[pid] += 1

    def encode_counts(cts: List[int]) -> int:
        return cts[0] | (cts[1] << 3) | (cts[2] << 6) | (cts[3] << 9) | (cts[4] << 12)

    sample_moves: List[Tuple[int, int, int, int]] = []  # (pid, fid, bx, by)

    # Valid lines for this stage (lines with no blocked cells)
    valid_stage_lines = [line for line in LINES if (line & blocked_mask) == 0]
    # All non-empty combinations of 1 or 2 valid lines that could be cleared on the final move
    final_line_Masks: List[int] = [0]
    for i, l1 in enumerate(valid_stage_lines):
        final_line_Masks.append(l1)
        for l2 in valid_stage_lines[i + 1 :]:
            final_line_Masks.append(l1 | l2)

    # For rem_moves == 1: what boards can be solved in 1 move by each pid?
    # Instead of looping 100 masks at rem_moves == 1, we can precompute for each pid:
    # A set/dict of boards that can win in 1 move WITH a line clear, and boards that can win in 1 move WITHOUT a line clear!
    win1_clear_by_pid: Dict[int, Dict[int, int]] = {}
    win1_noclear_by_pid: Dict[int, Dict[int, int]] = {}
    win1_move_by_pid: Dict[int, Dict[int, Tuple[int, int, int, int]]] = {}

    for pid in set(hand):
        wc_map: Dict[int, int] = {}
        wnc_map: Dict[int, int] = {}
        m_map: Dict[int, Tuple[int, int, int, int]] = {}
        for fid, bx, by, mask in valid_masks_by_pid[pid]:
            # 1) What boards b before this move result in apply_turn(b, mask, anchor_mask) == anchor_mask?
            # Case A: 0 lines cleared on the final move -> after XOR and |= anchor_mask, board == anchor_mask.
            # This happens iff (b & ~anchor_mask) == (mask & ~anchor_mask), and b has no lines already formed.
            # Notice there could be subsets of anchor_mask, wait: on any reachable board after >=1 move (or init_board),
            # wait: if init_board doesn't have all anchor_mask bits set? No! anchor_mask is always ON!
            # So every board always has (board & anchor_mask) == anchor_mask!
            b_noclear = anchor_mask | (mask & ~anchor_mask)
            nb, _cm, lc = apply_turn(b_noclear, mask, anchor_mask)
            if nb == anchor_mask and lc == 0:
                wnc_map[b_noclear] = wnc_map.get(b_noclear, 0) + 1

            # Case B: 1 or 2 lines cleared on the final move -> after XOR and |= anchor_mask, the lit bits are
            # exactly clear_mask | anchor_mask!
            # So before XOR, (b ^ mask) | anchor_mask == clear_mask | anchor_mask.
            # For non-anchor cells, b ^ mask == clear_mask & ~anchor_mask (except for anchor cells overlapped by mask,
            # where b already has anchor_mask bits = 1, so whether mask overlaps anchor or not, wait:
            # if mask overlaps an anchor cell, in forward play (b ^ mask) turns that anchor cell to 0, and then
            # step 2 (board |= anchor_mask) turns it right back to 1 BEFORE step 3 (line detection)!
            # Therefore, for ANY mask, the board b (which has all anchor_mask bits = 1) that reaches
            # pre_clear = clear_mask | anchor_mask after `(b ^ mask) | anchor_mask` is uniquely:
            # b = anchor_mask | ((clear_mask ^ mask) & ~anchor_mask) !
            for cm in final_line_Masks[1:]:
                b_clear = anchor_mask | ((cm ^ mask) & ~anchor_mask)
                if not has_any_line(b_clear):
                    nb, _cm2, lc2 = apply_turn(b_clear, mask, anchor_mask)
                    if nb == anchor_mask and lc2 > 0:
                        wc_map[b_clear] = wc_map.get(b_clear, 0) + 1
                        if b_clear not in m_map:
                            m_map[b_clear] = (fid, bx, by, mask)
        win1_clear_by_pid[pid] = wc_map
        win1_noclear_by_pid[pid] = wnc_map
        win1_move_by_pid[pid] = m_map

    def dfs(board: int, cts_code: int, had_clear: bool, rem_moves: int) -> Tuple[int, int, int]:
        if rem_moves == 0:
            if board == anchor_mask:
                return (1, 0, 1) if had_clear else (0, 1, 1)
            return (0, 0, 1)

        if rem_moves == 1:
            # Direct O(1) lookup for the final piece!
            for pid in range(5):
                if ((cts_code >> (pid * 3)) & 7) > 0:
                    wc = win1_clear_by_pid[pid].get(board, 0)
                    wnc_raw = win1_noclear_by_pid[pid].get(board, 0)
                    if had_clear:
                        return (wc + wnc_raw, 0, 1)
                    else:
                        return (wc, wnc_raw, 1)
            return (0, 0, 1)

        key = (board, cts_code, had_clear)
        if key in memo:
            return memo[key]

        w_clear = 0
        w_noclear = 0
        tot = 0

        for pid in range(5):
            cnt = (cts_code >> (pid * 3)) & 7
            if cnt > 0:
                next_cts_code = cts_code - (1 << (pid * 3))
                for fid, bx, by, mask in valid_masks_by_pid[pid]:
                    next_board, _cmask, lines = apply_turn(board, mask, anchor_mask)
                    next_had_clear = had_clear or (lines > 0)
                    wc, wnc, t = dfs(next_board, next_cts_code, next_had_clear, rem_moves - 1)
                    w_clear += wc
                    w_noclear += wnc
                    tot += t

        res = (w_clear, w_noclear, tot)
        memo[key] = res
        return res

    init_code = encode_counts(init_counts)
    # Count exact total branching factor product for ratio calculation
    total_raw_paths = 1
    for pid in hand:
        total_raw_paths *= len(valid_masks_by_pid[pid])

    w_clear, w_noclear, _tot = dfs(init_board, init_code, False, n_hand)
    tot = total_raw_paths

    # Reconstruct one winning path if valid
    if w_clear > 0 and w_noclear == 0:
        curr_board = init_board
        curr_code = init_code
        curr_clear = False
        for step in range(n_hand):
            found_step = False
            for pid in range(5):
                cnt = (curr_code >> (pid * 3)) & 7
                if cnt > 0:
                    next_code = curr_code - (1 << (pid * 3))
                    for fid, bx, by, mask in valid_masks_by_pid[pid]:
                        next_board, _cmask, lines = apply_turn(curr_board, mask, anchor_mask)
                        next_clear = curr_clear or (lines > 0)
                        wc, wnc, _t = dfs(next_board, next_code, next_clear, n_hand - 1 - step)
                        if wc > 0 and wnc == 0:
                            sample_moves.append((pid, fid, bx, by))
                            curr_board = next_board
                            curr_code = next_code
                            curr_clear = next_clear
                            found_step = True
                            break
                if found_step:
                    break

    return (w_clear > 0 and w_noclear == 0), w_clear, w_noclear, tot, sample_moves


# =============================================================================
# Section 5.2: Reverse Generation Logic
# =============================================================================
def generate_stage(
    num_moves: int,
    num_blocked: int,
    num_anchor: int,
    max_win_ratio: float,
    rng: random.Random,
    seen_boards: Set[Tuple[int, int, int]],
) -> Dict:
    """
    Generates a single verified stage matching the parameters.
    Reverse generation logic:
    1. Place blocked_mask and anchor_mask without overlap, ensuring >= 3 valid lines without blocked squares.
    2. Start from state = anchor_mask.
    3. Perform at least 1 reverse line clear: state ^= (L & ~anchor_mask) on a valid line L,
       interleaved with N reverse piece applications (state ^= piece_mask), ensuring no intermediate
       forward state accidentally triggers an unintended early line clear that breaks the reverse path.
    4. Discard immediately if init_board already has a 5-in-a-row line formed.
    5. Verify with exhaustive DFS solver:
       - Condition 1: win_paths_with_clear >= 1
       - Condition 2: win_paths_no_clear == 0 (all solutions MUST use at least one 5-in-a-row line clear)
       - Condition 3: win_paths_with_clear / total_paths <= max_win_ratio
    """
    all_cells = list(range(25))
    while True:
        # 1. Pick blocked and anchor cells
        chosen = rng.sample(all_cells, num_blocked + num_anchor)
        blocked_cells = chosen[:num_blocked]
        anchor_cells = chosen[num_blocked:]

        blocked_mask = 0
        for c in blocked_cells:
            blocked_mask |= 1 << c
        anchor_mask = 0
        for c in anchor_cells:
            anchor_mask |= 1 << c

        # Ensure anchor_mask itself doesn't form a full line
        if has_any_line(anchor_mask):
            continue

        # Check valid lines (lines containing no blocked cells)
        valid_lines = [line for line in LINES if (line & blocked_mask) == 0]
        if len(valid_lines) < 3:
            continue

        # 2. Reverse generation from state = anchor_mask
        state = anchor_mask
        # CRITICAL HUMAN-PLAYABILITY RULE:
        #   - Step 0 in reverse generation is the FINAL move in forward play!
        #   - By ALWAYS including step 0 in `unclear_steps`, the final winning move of EVERY stage
        #     is guaranteed to complete a 5-in-a-row line (never an anti-climactic XOR-erasure!).
        #   - Furthermore, for 3-move stages (Stages 6..10), using 2 line clears across the 3 moves
        #     keeps the initial board clean and intuitive instead of requiring 2 moves of pure erasure.
        if num_moves <= 3:
            num_unclears = 2
        elif num_moves >= 6:
            num_unclears = 1
        else:
            num_unclears = 2 if rng.random() < 0.5 else 1
        other_steps = rng.sample(range(1, num_moves), num_unclears - 1)
        unclear_steps = {0} | set(other_steps)

        hand: List[int] = []
        valid_reverse = True

        for step in range(num_moves):
            if step in unclear_steps:
                # Pick 1 (or occasionally 2 intersecting) valid lines to un-clear
                line_L = rng.choice(valid_lines)
                state ^= (line_L & ~anchor_mask)
                if rng.random() < 0.25:
                    line_L2 = rng.choice(valid_lines)
                    if line_L2 != line_L:
                        state ^= (line_L2 & ~anchor_mask)

            # Pick a random piece ID and valid placement not overlapping blocked_mask
            # To make reverse exact, in forward play:
            # before_piece ^ piece_mask | anchor_mask == after_piece (which then clears lines if any).
            # Wait: if piece_mask touches an anchor cell, in forward play anchor stays 1,
            # so in reverse play piece_mask must NOT toggle anchor_mask!
            # And on steps that are NOT right before a forward line clear, before_piece must not have a line formed!
            pid = rng.randint(0, 4)
            candidates = [
                m for m in PIECE_UNIQUE_MASKS[pid]
                if (m & blocked_mask) == 0 and (m & anchor_mask) == 0
            ]
            if not candidates:
                valid_reverse = False
                break

            # Prefer piece masks that overlap with currently lit runes in `state` so the puzzle
            # requires constructive + destructive XOR interplay
            rng.shuffle(candidates)
            chosen_mask = None
            for m in candidates:
                prev_state = (state ^ m) | anchor_mask
                if not has_any_line(prev_state):
                    chosen_mask = m
                    state = prev_state
                    break

            if chosen_mask is None:
                valid_reverse = False
                break

            hand.append(pid)

        if not valid_reverse:
            continue

        init_board = state
        if has_any_line(init_board) or init_board == anchor_mask:
            continue

        sig = (init_board, blocked_mask, anchor_mask)
        if sig in seen_boards:
            continue

        # Sort hand for clean canonical presentation (player can pick in any order)
        hand.sort()

        # 3. Exhaustive DFS verification
        ok, w_clear, w_noclear, tot, sample_moves = solve_stage_dfs(
            init_board, blocked_mask, anchor_mask, hand
        )
        if not ok or tot == 0:
            continue

        ratio = w_clear / tot
        if ratio > max_win_ratio:
            continue

        # Double-check sample_moves forward execution
        test_b = init_board
        total_clears = 0
        for _pid, fid, bx, by in sample_moves:
            # Find mask
            pmask = 0
            for f_bx, f_by, f_m in FORM_PLACEMENTS[fid]:
                if f_bx == bx and f_by == by:
                    pmask = f_m
                    break
            assert pmask != 0 and (pmask & blocked_mask) == 0
            test_b, _cm, lc = apply_turn(test_b, pmask, anchor_mask)
            total_clears += lc
        assert test_b == anchor_mask and total_clears >= 1

        seen_boards.add(sig)
        return {
            "init_board": init_board,
            "blocked_mask": blocked_mask,
            "anchor_mask": anchor_mask,
            "num_moves": num_moves,
            "hand": hand,
            "win_paths": w_clear,
            "total_paths": tot,
            "win_ratio": ratio,
            "sample_moves": sample_moves,
        }


def build_curated_tutorial_stages(seen_boards: Set[Tuple[int, int, int]]) -> List[Dict]:
    """
    Hand-crafted, step-by-step 5-stage Tutorial curriculum (Stages 01..05),
    exhaustively verified by the same `solve_stage_dfs` solver!
      - Stage 01: 3 Horizontal 3-Bars (P0) into 3 parallel horizontal row gaps (Row 1, Row 2, Row 3).
      - Stage 02: 3 Straight 3-Bars (P0) teaching `X` (TURN/Rotate) & intersection order (Row 0 -> Col 2 -> Row 2).
      - Stage 03: 2 Straight 3-Bars (P0) + 1 Diagonal 3-Bar (P1) teaching Diagonal 5-in-a-row & `C` (CARD).
      - Stage 04: 2 Straight 3-Bars (P0) + 1 Corner-L (P2) teaching XOR overlap (erase 1 stray rune while completing Row 2!).
      - Stage 05: 1 Straight 3-Bar (P0) + 2 Corner-Ls (P2) teaching 2-piece XOR line construction!
    """
    def bits_of(coords: List[Tuple[int, int]]) -> int:
        m = 0
        for x, y in coords:
            m |= 1 << (y * 5 + x)
        return m

    specs = [
        # Stage 01: 3 Horizontal 3-Bars (P0) into 3 parallel horizontal row gaps (Row 1, Row 2, Row 3)
        (
            "TUTORIAL-1",
            bits_of([(0, 1), (1, 1), (0, 2), (4, 2), (3, 3), (4, 3)]),
            [0, 0, 0],
        ),
        # Stage 02: 3 Straight 3-Bars (P0) teaching `X` (TURN/Rotate) & intersection order (Row 0 -> Col 2 -> Row 2)
        (
            "TUTORIAL-2",
            bits_of([(0, 0), (1, 0), (2, 3), (2, 4), (0, 2), (4, 2)]),
            [0, 0, 0],
        ),
        # Stage 03: 2 Straight 3-Bars (P0) + 1 Diagonal Slash 3-Bar (P2) teaching Diagonal 5-in-a-row & `C` (CARD)
        (
            "TUTORIAL-3",
            bits_of([(0, 2), (1, 2), (2, 0), (2, 1), (0, 0), (4, 4)]),
            [0, 0, 2],
        ),
        # Stage 04: 2 Straight 3-Bars (P0) + 1 Corner-L (P1) teaching XOR overlap (erase stray rune (2,1) while filling (2,2),(3,2) on Row 2!)
        (
            "TUTORIAL-4",
            bits_of([(0, 0), (1, 0), (3, 4), (4, 4), (0, 2), (1, 2), (4, 2), (2, 1)]),
            [0, 0, 1],
        ),
        # Stage 05: 2 Straight 3-Bars (P0) + 1 Small Triangle (P4) teaching Triangle XOR bridge (erase stray rune (2,1) while bridging (1,2) & (3,2) in O.O.O on Row 2!)
        (
            "TUTORIAL-5",
            bits_of([(0, 0), (1, 0), (3, 4), (4, 4), (0, 2), (2, 2), (4, 2), (2, 1)]),
            [0, 0, 4],
        ),
    ]

    out: List[Dict] = []
    for idx, (tier, init_board, hand) in enumerate(specs, start=1):
        ok, w_clear, w_noclear, tot, sample_moves = solve_stage_dfs(init_board, 0, 0, hand)
        assert ok and w_clear > 0 and w_noclear == 0, f"Tutorial Stage {idx} failed DFS check!"
        seen_boards.add((init_board, 0, 0))
        ratio = w_clear / tot
        st = {
            "stage_num": idx,
            "tier": tier,
            "init_board": init_board,
            "blocked_mask": 0,
            "anchor_mask": 0,
            "num_moves": len(hand),
            "hand": hand,
            "win_paths": w_clear,
            "total_paths": tot,
            "win_ratio": ratio,
            "sample_moves": sample_moves,
        }
        out.append(st)
        print(
            f"  [Stage {idx:02d} | {tier:<15}] N={len(hand)} Blk=0 Anc=0 "
            f"| Board=0x{init_board:07X} Hand={hand} "
            f"| Solutions={w_clear}/{tot} ({ratio*100:.3f}%)"
        )
    return out


def generate_all_30_stages(seed: int = 20261125) -> List[Dict]:
    """
    Generates 30 curated stages progressing from step-by-step Tutorial (Stages 1..5)
    to Master (5-6 moves, blocked pillars + eternal flames, tight solution ratios).
    """
    rng = random.Random(seed)
    seen_boards: Set[Tuple[int, int, int]] = set()
    stages: List[Dict] = build_curated_tutorial_stages(seen_boards)

    # Curriculum schedule for remaining 25 stages (Stages 6..30):
    # (count, num_moves, num_blocked, num_anchor, max_win_ratio, tier_name)
    curriculum = [
        # Stages 6-10: Initiate (3 moves, introduce Anchor / Blocked gimmicks, < 2.0% win ratio)
        (2, 3, 0, 1, 0.020, "INITIATE-ANCHOR"),
        (3, 3, 1, 0, 0.020, "INITIATE-PILLAR"),
        # Stages 11-16: Adept (4 moves, mixed gimmicks, < 1.0% win ratio)
        (2, 4, 0, 0, 0.010, "ADEPT-PURE"),
        (2, 4, 1, 1, 0.010, "ADEPT-MIXED"),
        (2, 4, 2, 1, 0.010, "ADEPT-PILLARS"),
        # Stages 17-24: Magus (4-5 moves, tighter constraints, < 0.5% win ratio)
        (3, 4, 2, 2, 0.008, "MAGUS-4"),
        (3, 5, 1, 1, 0.005, "MAGUS-5A"),
        (2, 5, 2, 1, 0.005, "MAGUS-5B"),
        # Stages 25-30: Archmage / Grandmaster (5-6 moves, pillars + anchors, < 0.3% win ratio)
        (3, 5, 3, 2, 0.004, "ARCHMAGE-5"),
        (3, 6, 3, 2, 0.002, "GRANDMASTER-6"),
    ]

    for count, n_moves, n_blk, n_anc, max_ratio, tier in curriculum:
        for _ in range(count):
            idx = len(stages) + 1
            st = generate_stage(n_moves, n_blk, n_anc, max_ratio, rng, seen_boards)
            st["stage_num"] = idx
            st["tier"] = tier
            stages.append(st)
            print(
                f"  [Stage {idx:02d} | {tier:<15}] N={n_moves} Blk={n_blk} Anc={n_anc} "
                f"| Board=0x{st['init_board']:07X} Hand={st['hand']} "
                f"| Solutions={st['win_paths']}/{st['total_paths']} ({st['win_ratio']*100:.3f}%)"
            )

    return stages


def write_outputs(stages: List[Dict], base_dir: str) -> None:
    """
    Writes:
    1. src/stages_data.h (C header following Section 3.1: 13 + N bytes per stage)
    2. src/stages.bin (Raw packed binary)
    3. src/stages_data.inc (Z80 assembly include with offset table and packed records)
    """
    src_dir = os.path.join(base_dir, "src")
    os.makedirs(src_dir, exist_ok=True)

    bin_path = os.path.join(src_dir, "stages.bin")
    h_path = os.path.join(src_dir, "stages_data.h")
    inc_path = os.path.join(src_dir, "stages_data.inc")

    raw_bytes = bytearray()
    stage_offsets: List[int] = []

    for st in stages:
        stage_offsets.append(len(raw_bytes))
        n = st["num_moves"]
        rec = struct.pack(
            "<IIIB",
            st["init_board"],
            st["blocked_mask"],
            st["anchor_mask"],
            n,
        ) + bytes(st["hand"])
        assert len(rec) == 13 + n
        raw_bytes.extend(rec)

    with open(bin_path, "wb") as f:
        f.write(raw_bytes)

    # Write C Header (stages_data.h)
    h_lines = [
        "/* Auto-generated by generate_stages.py — DO NOT EDIT */",
        "#ifndef STAGES_DATA_H",
        "#define STAGES_DATA_H",
        "",
        "#include <stdint.h>",
        "",
        f"#define NUM_PUZZLE_STAGES {len(stages)}",
        f"#define STAGES_BLOB_SIZE {len(raw_bytes)}",
        "",
        "/* Each stage record is 13 + N bytes:",
        " * +0..+3  (uint32_t): init_board (LE, lower 25 bits)",
        " * +4..+7  (uint32_t): blocked_mask (LE, lower 25 bits)",
        " * +8..+11 (uint32_t): anchor_mask (LE, lower 25 bits)",
        " * +12     (uint8_t) : hand count N (3 <= N <= 6)",
        " * +13..   (uint8_t[N]): hand piece IDs (0..4)",
        " */",
        "static const uint16_t STAGE_OFFSETS[NUM_PUZZLE_STAGES] = {",
        "    " + ", ".join(f"0x{off:04X}" for off in stage_offsets),
        "};",
        "",
        "static const uint8_t STAGES_BLOB[STAGES_BLOB_SIZE] = {",
    ]

    offset = 0
    for st in stages:
        n = st["num_moves"]
        chunk = raw_bytes[offset : offset + 13 + n]
        offset += 13 + n
        hex_str = ", ".join(f"0x{b:02X}" for b in chunk)
        sol_str = " -> ".join(
            f"P{pid}(F{fid}@({bx},{by}))" for pid, fid, bx, by in st["sample_moves"]
        )
        h_lines.append(
            f"    /* Stage {st['stage_num']:02d} ({st['tier']}): N={n}, "
            f"win={st['win_paths']}/{st['total_paths']} ({st['win_ratio']*100:.2f}%), "
            f"sol: {sol_str} */"
        )
        h_lines.append(f"    {hex_str},")

    h_lines.extend([
        "};",
        "",
        "#endif /* STAGES_DATA_H */",
        "",
    ])
    with open(h_path, "w", encoding="utf-8") as f:
        f.write("\n".join(h_lines))

    # Write Z80 Assembly Include (stages_data.inc)
    inc_lines = [
        "; =============================================================================",
        "; Auto-generated by generate_stages.py — 30 Verified Puzzle Stages",
        "; Format per stage (13 + N bytes):",
        ";   +0..+3  : init_board (uint32_t LE, 25-bit mask)",
        ";   +4..+7  : blocked_mask (uint32_t LE, 25-bit mask)",
        ";   +8..+11 : anchor_mask (uint32_t LE, 25-bit mask)",
        ";   +12     : N (uint8_t, hand size 3..6)",
        ";   +13..   : hand[0..N-1] (uint8_t piece IDs 0..4)",
        "; =============================================================================",
        f"NUM_PUZZLE_STAGES EQU {len(stages)}",
        "",
        "STAGE_PTR_TABLE:",
    ]
    for st in stages:
        inc_lines.append(f"    DW STAGE_DATA_{st['stage_num']:02d}")
    inc_lines.append("")

    offset = 0
    for st in stages:
        n = st["num_moves"]
        chunk = raw_bytes[offset : offset + 13 + n]
        offset += 13 + n
        hex_str = ", ".join(f"${b:02X}" for b in chunk)
        sol_str = " -> ".join(
            f"P{pid}(F{fid}@({bx},{by}))" for pid, fid, bx, by in st["sample_moves"]
        )
        inc_lines.append(
            f"; Stage {st['stage_num']:02d} [{st['tier']}] N={n} "
            f"Win={st['win_paths']}/{st['total_paths']} ({st['win_ratio']*100:.2f}%) "
            f"Sol: {sol_str}"
        )
        inc_lines.append(f"STAGE_DATA_{st['stage_num']:02d}:")
        inc_lines.append(f"    DB {hex_str}")

    inc_lines.append("")
    with open(inc_path, "w", encoding="utf-8") as f:
        f.write("\n".join(inc_lines))

    print(f"\nSaved {len(stages)} stages ({len(raw_bytes)} bytes):")
    print(f"  - C Header : {h_path}")
    print(f"  - Binary   : {bin_path}")
    print(f"  - Z80 Inc  : {inc_path}")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print("Generating and exhaustively verifying 30 puzzle stages for NOVA: RUNE MATRIX...")
    stages = generate_all_30_stages()
    write_outputs(stages, base_dir)

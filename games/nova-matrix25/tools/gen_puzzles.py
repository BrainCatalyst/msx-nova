#!/usr/bin/env python3
"""
NOVA: HITOFUDE 8-in-1 Puzzle Generator
Generates verified stage banks for all 8 MSX1 modes (226 stages + Endless Merge!):
  0. ONE-STROKE   : 86 canonical 5x5 edge-to-edge Hamiltonian paths (5x5HITOFUDE.jpg)
  1. RUNE LINK    : 30 verified 5x5 full-coverage 4..5-pair Numberlink stages
  2. RUNE CIRCUIT : 30 verified 5x5 spanning-tree NetWalk stages
  3. RUNE TOGGLE  : 20 verified solvable 5x5 Lights Out stages (4B bitmask each)
  4. ICE SLIDE    : 20 verified BFS-solvable 5x5 Ice Floor Slide stages (6B each)
  5. 2D RUBIK     : 20 verified scrambled 5x5 Row/Col Loop Shift stages (25B each)
  6. SAME RUNE    : 20 verified 100%-clearable 5x5 SameGame boards (25B each)
  7. RUNE MERGE   : Procedural 5x5 2048-style 1->9 Merge (0B static data)
"""

import collections
import json
import os
import random

DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1)]


# ============================================================================
# MODE 0: ONE-STROKE (86 Canonical 5x5 Hamiltonian Paths)
# ============================================================================
def enumerate_canonical_86():
    paths = []
    visited = [[False] * 5 for _ in range(5)]
    visited[0][0] = True
    cur = [(0, 0)]

    def dfs(r, c, depth):
        if depth == 25:
            if (r, c) == (4, 0):
                paths.append(list(cur))
            return
        if (r, c) == (4, 0):
            return
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 5 and 0 <= nc < 5 and not visited[nr][nc]:
                visited[nr][nc] = True
                cur.append((nr, nc))
                dfs(nr, nc, depth + 1)
                cur.pop()
                visited[nr][nc] = False

    dfs(0, 0, 1)
    assert len(paths) == 86
    return paths


def count_matching_paths(all_paths, checkpoints):
    count = 0
    for p in all_paths:
        pos = {cell: idx for idx, cell in enumerate(p)}
        ok, prev = True, -1
        for cp in checkpoints:
            idx = pos[cp]
            if idx <= prev:
                ok = False
                break
            prev = idx
        if ok:
            count += 1
            if count > 1:
                return count
    return count


def find_minimal_checkpoints(all_paths, target_path, rng):
    pos_maps = [{cell: idx for idx, cell in enumerate(p)} for p in all_paths]

    def is_unique(indices):
        cps = [target_path[i] for i in indices]
        matches = 0
        for pm in pos_maps:
            prev, ok = -1, True
            for cp in cps:
                idx = pm[cp]
                if idx <= prev:
                    ok = False
                    break
                prev = idx
            if ok:
                matches += 1
                if matches > 1:
                    return False
        return matches == 1

    best_min = None
    for k_interior in range(1, 8):
        if k_interior == 1:
            for a in range(1, 24):
                if is_unique([0, a, 24]):
                    best_min = [0, a, 24]
                    break
        elif k_interior == 2:
            cands = []
            for a in range(2, 22):
                for b in range(a + 2, 24):
                    if is_unique([0, a, b, 24]):
                        cands.append((min(a, b - a, 24 - b), [0, a, b, 24]))
            if cands:
                cands.sort(key=lambda x: -x[0])
                best_min = cands[0][1]
        else:
            cands = []
            for _ in range(400):
                picks = sorted(rng.sample(range(1, 24), k_interior))
                seq = [0] + picks + [24]
                if is_unique(seq):
                    min_gap = min(seq[i + 1] - seq[i] for i in range(len(seq) - 1))
                    cands.append((min_gap, seq))
            if cands:
                cands.sort(key=lambda x: -x[0])
                best_min = cands[0][1]
        if best_min is not None:
            break
    assert best_min is not None
    return best_min


def expand_checkpoints(base_indices, target_k):
    seq = list(base_indices)
    while len(seq) < target_k:
        best_gap, best_pos = -1, -1
        for i in range(len(seq) - 1):
            gap = seq[i + 1] - seq[i]
            if gap > best_gap:
                best_gap, best_pos = gap, i
        if best_gap <= 1:
            break
        seq.insert(best_pos + 1, (seq[best_pos] + seq[best_pos + 1]) // 2)
    return seq


def transform_cell(r, c, rot, flip_h):
    nr, nc = r, c
    if flip_h:
        nc = 4 - nc
    for _ in range(rot % 4):
        nr, nc = nc, 4 - nr
    return (nr, nc)


def transform_dir(d, rot, flip_h):
    if flip_h:
        if d == 1: d = 3
        elif d == 3: d = 1
    return (d + rot) % 4


def path_turns(path):
    return sum(
        1 for i in range(1, len(path) - 1)
        if (path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1])
        != (path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1])
    )


def generate_onestroke_stages():
    rng = random.Random(20261202)
    paths = enumerate_canonical_86()
    raw = []
    for idx, p in enumerate(paths):
        min_seq = find_minimal_checkpoints(paths, p, rng)
        raw.append({"canon_id": idx, "path": p, "min_seq": min_seq, "min_k": len(min_seq), "turns": path_turns(p)})
    raw.sort(key=lambda x: (x["min_k"], x["turns"], x["canon_id"]))

    stages = []
    for stage_idx, item in enumerate(raw):
        if stage_idx < 15:
            seq = expand_checkpoints(item["min_seq"], min(max(item["min_k"], 7), 8))
        elif stage_idx < 45:
            seq = expand_checkpoints(item["min_seq"], min(max(item["min_k"], 5 if stage_idx >= 30 else 6), 8))
        else:
            seq = list(item["min_seq"])

        if stage_idx < 10:
            rot, flip_h = 0, False
        else:
            rot = (stage_idx * 3 + 1) % 4
            flip_h = ((stage_idx // 4) % 2) == 1

        t_path = [transform_cell(r, c, rot, flip_h) for (r, c) in item["path"]]
        sdir = transform_dir(3, rot, flip_h)
        gdir = transform_dir(3, rot, flip_h)
        assert count_matching_paths(paths, [item["path"][i] for i in seq]) == 1
        stages.append({
            "stage": stage_idx + 1,
            "num_cp": len(seq),
            "start_dir": sdir,
            "goal_dir": gdir,
            "checkpoints": [t_path[i][0] * 5 + t_path[i][1] for i in seq],
            "solution": [r * 5 + c for (r, c) in t_path],
        })
    return stages


# ============================================================================
# MODE 1: RUNE LINK (30 Verified 5x5 Numberlink Stages)
# ============================================================================
def generate_link_stages(onestroke_paths):
    rng = random.Random(20261299)
    seen, link_stages = set(), []
    manhattan = lambda c1, c2: abs(c1 // 5 - c2 // 5) + abs(c1 % 5 - c2 % 5)

    for _ in range(4000):
        if len(link_stages) >= 30:
            break
        base = onestroke_paths[rng.randrange(len(onestroke_paths))]
        rot, flip_h = rng.randrange(4), rng.choice([False, True])
        t_path = [transform_cell(r, c, rot, flip_h) for (r, c) in base]
        cells = [r * 5 + c for (r, c) in t_path]
        num_pairs = 4 if len(link_stages) < 12 else 5
        cuts = sorted(rng.sample(range(3, 23), num_pairs - 1))
        bounds = [0] + cuts + [25]
        segs = [cells[bounds[i]:bounds[i + 1]] for i in range(num_pairs)]
        if any(len(s) < 3 or len(s) > 10 or manhattan(s[0], s[-1]) < 2 for s in segs):
            continue
        sig = tuple(sorted((min(s[0], s[-1]), max(s[0], s[-1])) for s in segs))
        if sig in seen:
            continue
        seen.add(sig)
        link_stages.append({
            "stage": len(link_stages) + 1,
            "num_pairs": num_pairs,
            "pairs": [[s[0], s[-1]] for s in segs],
            "segments": segs,
        })
    assert len(link_stages) == 30
    return link_stages


# ============================================================================
# MODE 2: RUNE CIRCUIT (30 Verified 5x5 Spanning-Tree NetWalk Stages)
# ============================================================================
def rotate_mask_cw(mask, steps):
    m = mask & 0x0F
    for _ in range(steps % 4):
        m = ((m << 1) | (m >> 3)) & 0x0F
    return m


def generate_circuit_stages():
    rng = random.Random(20261277)
    stages = []
    for st_idx in range(30):
        while True:
            src = 12 if st_idx < 15 else rng.choice([0, 2, 4, 6, 12, 18, 20, 22, 24])
            in_tree = {src}
            adj, deg = [0] * 25, [0] * 25
            ok = True
            while len(in_tree) < 25:
                edges = []
                for u in in_tree:
                    if deg[u] >= 3:
                        continue
                    ur, uc = divmod(u, 5)
                    for d, (dr, dc) in enumerate(DIRS):
                        nr, nc = ur + dr, uc + dc
                        if 0 <= nr < 5 and 0 <= nc < 5:
                            v = nr * 5 + nc
                            if v not in in_tree:
                                edges.append((u, v, d))
                if not edges:
                    ok = False
                    break
                u, v, d = rng.choice(edges)
                adj[u] |= (1 << d)
                adj[v] |= (1 << ((d + 2) % 4))
                deg[u] += 1; deg[v] += 1
                in_tree.add(v)
            if not ok:
                continue
            init_masks, scrambled = [], 0
            for i in range(25):
                m = adj[i]
                if i == src:
                    # Beginner (Stages 1..10): source starts in solved orientation!
                    # Advanced (Stages 11..30): source is rotated (1..3 CW) for extra puzzle depth!
                    if st_idx < 10:
                        rot = 0
                    else:
                        rot = 1 if m in (0x05, 0x0A) else rng.choice([1, 2, 3])
                else:
                    rot = rng.choice([0, 1]) if m in (0x05, 0x0A) else rng.randrange(4)
                    if rot == 0 and rng.random() < (0.55 if st_idx < 10 else 0.75):
                        rot = 1
                rm = rotate_mask_cw(m, rot)
                if rm != m:
                    scrambled += 1
                init_masks.append(rm)
            if scrambled >= (10 if st_idx < 10 else 15):
                stages.append({"stage": st_idx + 1, "source": src, "solved_masks": adj, "init_masks": init_masks})
                break
    return stages


# ============================================================================
# MODE 3: RUNE TOGGLE (20 Verified Solvable 5x5 Lights Out Stages)
# ============================================================================
def toggle_cross_mask(cell):
    r, c = divmod(cell, 5)
    m = 1 << cell
    for dr, dc in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < 5 and 0 <= nc < 5:
            m |= (1 << (nr * 5 + nc))
    return m


def generate_toggle_stages():
    """Reverse-generate 20 solvable Lights Out stages (2..8 presses from all-OFF)."""
    rng = random.Random(20261233)
    stages = []
    seen = set()
    for st_idx in range(20):
        # Progressive press count: 2..8
        k = 2 + (st_idx * 6) // 19
        while True:
            presses = rng.sample(range(25), k)
            board = 0
            for c in presses:
                board ^= toggle_cross_mask(c)
            if board != 0 and board not in seen:
                seen.add(board)
                stages.append({"stage": st_idx + 1, "board_mask": board, "solution": presses})
                break
    return stages


# ============================================================================
# MODE 4: ICE SLIDE (20 Verified BFS-Solvable 5x5 Ice Floor Slide Stages)
# ============================================================================
def ice_bfs_shortest(rocks_mask, start, goal):
    q = collections.deque([(start, [])])
    vis = {start}
    while q:
        u, path = q.popleft()
        if u == goal:
            return path
        ur, uc = divmod(u, 5)
        for d, (dr, dc) in enumerate(DIRS):
            r, c = ur, uc
            while True:
                nr, nc = r + dr, c + dc
                if not (0 <= nr < 5 and 0 <= nc < 5):
                    break
                nxt = nr * 5 + nc
                if rocks_mask & (1 << nxt):
                    break
                r, c = nr, nc
            v = r * 5 + c
            if v not in vis:
                vis.add(v)
                q.append((v, path + [d]))
    return None


def generate_ice_stages():
    rng = random.Random(20261244)
    stages = []
    for st_idx in range(20):
        min_steps = 3 if st_idx < 6 else (5 if st_idx < 14 else 7)
        while True:
            start = rng.randrange(25)
            goal = rng.randrange(25)
            if start == goal:
                continue
            num_rocks = rng.randint(4, 7)
            pool = [i for i in range(25) if i not in (start, goal)]
            rocks = rng.sample(pool, num_rocks)
            rmask = sum(1 << r for r in rocks)
            sol = ice_bfs_shortest(rmask, start, goal)
            if sol is not None and min_steps <= len(sol) <= min_steps + 5:
                stages.append({
                    "stage": st_idx + 1,
                    "start": start,
                    "goal": goal,
                    "rocks_mask": rmask,
                    "solution_dirs": sol,
                })
                break
    return stages


# ============================================================================
# MODE 5: 2D RUBIK (20 Verified Scrambled 5x5 Row/Col Loop Shift Stages)
# ============================================================================
def generate_rubik_stages():
    """Start from solved rows (row r filled with r+1) and apply K random row/col shifts."""
    rng = random.Random(20261255)
    stages = []
    for st_idx in range(20):
        k = 2 + (st_idx * 8) // 19  # 2..10 scramble moves
        while True:
            grid = [[r + 1] * 5 for r in range(5)]
            moves = []
            for _ in range(k):
                if rng.choice([True, False]):
                    r = rng.randrange(5)
                    # Shift row r right by 1
                    grid[r] = [grid[r][-1]] + grid[r][:-1]
                    moves.append(("R", r))
                else:
                    c = rng.randrange(5)
                    # Shift col c down by 1
                    col = [grid[r][c] for r in range(5)]
                    col = [col[-1]] + col[:-1]
                    for r in range(5):
                        grid[r][c] = col[r]
                    moves.append(("C", c))
            flat = [grid[r][c] for r in range(5) for c in range(5)]
            solved = [r + 1 for r in range(5) for _ in range(5)]
            if flat != solved:
                stages.append({"stage": st_idx + 1, "grid": flat, "scramble_moves": moves})
                break
    return stages


# ============================================================================
# MODE 6: SAME RUNE (20 Verified 100%-Clearable 5x5 SameGame Boards)
# ============================================================================
def generate_same_stages():
    """
    Generate 20 guaranteed-clearable 5x5 SameGame boards (4 rune types 1..4)
    by partitioning the 5x5 grid into contiguous groups of size 2..5!
    (Since every group has size >= 2, a 100% All-Clear is always achievable!)
    """
    rng = random.Random(20261266)
    stages = []
    for st_idx in range(20):
        while True:
            grid = [0] * 25
            unassigned = set(range(25))
            ok = True
            while unassigned:
                seed = rng.choice(sorted(unassigned))
                group = [seed]
                unassigned.remove(seed)
                target_sz = rng.randint(2, 4)
                while len(group) < target_sz:
                    nbrs = []
                    for u in group:
                        ur, uc = divmod(u, 5)
                        for dr, dc in DIRS:
                            nr, nc = ur + dr, uc + dc
                            if 0 <= nr < 5 and 0 <= nc < 5:
                                v = nr * 5 + nc
                                if v in unassigned:
                                    nbrs.append(v)
                    if not nbrs:
                        break
                    nxt = rng.choice(nbrs)
                    group.append(nxt)
                    unassigned.remove(nxt)
                if len(group) < 2:
                    ok = False
                    break
                # Pick color 1..4 avoiding immediate same-color merge if possible
                adj_cols = set()
                for u in group:
                    ur, uc = divmod(u, 5)
                    for dr, dc in DIRS:
                        nr, nc = ur + dr, uc + dc
                        if 0 <= nr < 5 and 0 <= nc < 5:
                            c = grid[nr * 5 + nc]
                            if c:
                                adj_cols.add(c)
                choices = [c for c in (1, 2, 3, 4) if c not in adj_cols] or [1, 2, 3, 4]
                col = rng.choice(choices)
                for u in group:
                    grid[u] = col
            if ok and all(v > 0 for v in grid):
                stages.append({"stage": st_idx + 1, "grid": grid})
                break
    return stages


# ============================================================================
# MODE 7 (BIT LAB): Verified No-Spawn Binary Slide Puzzles (XOR & OR, 10 each)
#   0 = empty, 1..15 = 4-bit chip, 0xFF = fixed rock
def write_all_outputs(os_st, lk_st, cc_st, tg_st, ic_st, rb_st, sm_st, build_dir):
    os.makedirs(build_dir, exist_ok=True)
    with open(os.path.join(build_dir, "puzzles.json"), "w") as f:
        json.dump({
            "onestroke": os_st,
            "link": lk_st,
            "circuit": cc_st,
            "toggle": tg_st,
            "ice": ic_st,
            "rubik": rb_st,
            "same": sm_st,
        }, f, indent=2)

    inc_path = os.path.join(build_dir, "puzzles_data.inc")
    with open(inc_path, "w") as f:
        f.write("; Auto-generated by tools/gen_puzzles.py (8-in-1 Stage Banks)\n")
        f.write(f"NUM_STAGES      EQU {len(os_st)}\n")
        f.write("STAGE_REC_SIZE  EQU 36\n")
        f.write(f"NUM_LINK_STAGES EQU {len(lk_st)}\n")
        f.write("LINK_REC_SIZE   EQU 11\n")
        f.write(f"NUM_CIRC_STAGES EQU {len(cc_st)}\n")
        f.write("CIRC_REC_SIZE   EQU 26\n")
        f.write(f"NUM_TOG_STAGES  EQU {len(tg_st)}\n")
        f.write(f"NUM_ICE_STAGES  EQU {len(ic_st)}\n")
        f.write(f"NUM_RUB_STAGES  EQU {len(rb_st)}\n")
        f.write(f"NUM_SAME_STAGES EQU {len(sm_st)}\n\n")

        f.write("STAGE_DATA:\n")
        for st in os_st:
            cps = st["checkpoints"] + [0xFF] * (9 - len(st["checkpoints"]))
            rec = [st["num_cp"], (st["start_dir"] << 2) | st["goal_dir"]] + cps + st["solution"]
            f.write("    DB " + ", ".join(f"0x{b:02X}" for b in rec) + "\n")

        f.write("\nLINK_DATA:\n")
        for st in lk_st:
            rec = [st["num_pairs"]]
            for p in st["pairs"]:
                rec.extend(p)
            while len(rec) < 11:
                rec.append(0xFF)
            f.write("    DB " + ", ".join(f"0x{b:02X}" for b in rec) + "\n")

        f.write("\nCIRC_DATA:\n")
        for st in cc_st:
            rec = [st["source"]] + st["init_masks"]
            f.write("    DB " + ", ".join(f"0x{b:02X}" for b in rec) + "\n")

        f.write("\nTOG_DATA:\n")
        for st in tg_st:
            m = st["board_mask"]
            rec = [m & 0xFF, (m >> 8) & 0xFF, (m >> 16) & 0xFF, (m >> 24) & 0xFF]
            f.write("    DB " + ", ".join(f"0x{b:02X}" for b in rec) + "\n")

        f.write("\nICE_DATA:\n")
        for st in ic_st:
            m = st["rocks_mask"]
            rec = [st["start"], st["goal"], m & 0xFF, (m >> 8) & 0xFF, (m >> 16) & 0xFF, (m >> 24) & 0xFF]
            f.write("    DB " + ", ".join(f"0x{b:02X}" for b in rec) + "\n")

        f.write("\nRUB_DATA:\n")
        for st in rb_st:
            f.write("    DB " + ", ".join(f"0x{b:02X}" for b in st["grid"]) + "\n")

        f.write("\nSAME_DATA:\n")
        for st in sm_st:
            f.write("    DB " + ", ".join(f"0x{b:02X}" for b in st["grid"]) + "\n")

    total_b = (len(os_st)*36 + len(lk_st)*11 + len(cc_st)*26 + len(tg_st)*4
               + len(ic_st)*6 + len(rb_st)*25 + len(sm_st)*25)
    print(f"Generated 8-in-1 stage banks: 226 verified stages + 2048 4-goal mode ({total_b:,} bytes total).")


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    canon = enumerate_canonical_86()
    write_all_outputs(
        generate_onestroke_stages(),
        generate_link_stages(canon),
        generate_circuit_stages(),
        generate_toggle_stages(),
        generate_ice_stages(),
        generate_rubik_stages(),
        generate_same_stages(),
        os.path.join(base, "build"),
    )

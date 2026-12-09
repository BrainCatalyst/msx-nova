#!/usr/bin/env python3
"""
Stage Generator & Exact Puzzle-Tactics Solver for Arcadia Sanctuary (MSX1).
Verifies every stage is solvable within max_turns using the exact ROM rules,
and emits msx/src/stages_data.h.
"""
import heapq
from collections import deque
from pathlib import Path

OUT_H = Path(__file__).resolve().parent / "src" / "stages_data.h"

GRID_W = 9
GRID_H = 5

U_NONE = 0
U_SUMMONER = 1
U_WOLF = 2
U_GRIFFON = 3
U_BASILISK = 4
U_FENRIR = 5
U_PEGASUS = 6
U_HYDRA = 7
U_IMP = 8
U_GUARDIAN = 9
U_GHOST = 10
U_GARGOYLE = 11

TEAM_ALLY = 0
TEAM_ENEMY = 1

GOAL_GUARDIAN = 0
GOAL_ALL = 1

DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def is_wall(tile):
    return tile in ("#", "-", "L", "J", "r", "7")


def is_victory(goal_type, units):
    has_summoner = any(u[0] == U_SUMMONER for u in units)
    if not has_summoner:
        return False, True
    enemies = [u for u in units if u[1] == TEAM_ENEMY]
    guardians = [u for u in enemies if u[0] == U_GUARDIAN]
    if goal_type == GOAL_GUARDIAN and len(guardians) == 0:
        return True, False
    if goal_type == GOAL_ALL and len(enemies) == 0:
        return True, False
    return False, False


def unit_at(units, x, y):
    for i, u in enumerate(units):
        if u[2] == x and u[3] == y:
            return i
    return -1


def orb_at(orbs, x, y):
    for i, o in enumerate(orbs):
        if o == (x, y):
            return i
    return -1


def get_actions(grid, orbs, units, idx):
    """Returns (moves, attacks, swaps) for ally unit `idx`."""
    utype, team, ux, uy, evolved, acted, swapped = units[idx]
    if team != TEAM_ALLY or acted:
        return [], [], []

    move_max = 2
    fly = fly_wall = leap = pierce = False
    ranged = 0
    if utype == U_WOLF:
        move_max = 3
    elif utype == U_FENRIR:
        move_max = 4
        leap = True
    elif utype == U_GRIFFON:
        move_max = 3
        fly = True
    elif utype == U_PEGASUS:
        move_max = 3
        fly = True
        fly_wall = True
    elif utype == U_BASILISK:
        move_max = 2
        ranged = 2
    elif utype == U_HYDRA:
        move_max = 2
        ranged = 3
        pierce = True

    dist = {(ux, uy): 0}
    q = deque([(ux, uy, 0)])
    moves = []
    attacks = []

    while q:
        cx, cy, d = q.popleft()
        if d >= move_max:
            continue
        for dx, dy in DIRS:
            nx, ny = cx + dx, cy + dy
            if not (0 <= nx < GRID_W and 0 <= ny < GRID_H):
                continue
            tile = grid[ny][nx]
            occ = unit_at(units, nx, ny)
            if leap and (is_wall(tile) or tile == "O" or occ >= 0) and d + 2 <= move_max:
                lx, ly = nx + dx, ny + dy
                if 0 <= lx < GRID_W and 0 <= ly < GRID_H:
                    lt = grid[ly][lx]
                    lo = unit_at(units, lx, ly)
                    if not is_wall(lt) and lt != "O":
                        if lo >= 0 and units[lo][1] == TEAM_ENEMY:
                            if (lx, ly) not in attacks:
                                attacks.append((lx, ly))
                        elif lo < 0 and (lx, ly) not in dist:
                            dist[(lx, ly)] = d + 2
                            moves.append((lx, ly))
                            q.append((lx, ly, d + 2))
                continue
            if is_wall(tile):
                if fly_wall and (nx, ny) not in dist:
                    dist[(nx, ny)] = d + 1
                    q.append((nx, ny, d + 1))  # pass over wall without stopping
                continue
            if tile == "O" and not fly:
                continue
            if occ >= 0:
                if units[occ][1] == TEAM_ENEMY and utype != U_SUMMONER:
                    if (nx, ny) not in attacks:
                        attacks.append((nx, ny))
                continue
            if (nx, ny) not in dist:
                dist[(nx, ny)] = d + 1
                moves.append((nx, ny))
                q.append((nx, ny, d + 1))

    if ranged > 0:
        for r in range(1, ranged + 1):
            tx, ty = ux + r, uy
            if not (0 <= tx < GRID_W):
                break
            occ = unit_at(units, tx, ty)
            if occ >= 0 and units[occ][1] == TEAM_ENEMY:
                if (tx, ty) not in attacks:
                    attacks.append((tx, ty))
                if not pierce:
                    break

    swaps = []
    if utype == U_SUMMONER and not swapped:
        for dx, dy in DIRS:
            sx, sy = ux + dx, uy + dy
            if 0 <= sx < GRID_W and 0 <= sy < GRID_H:
                tu = unit_at(units, sx, sy)
                if (tu >= 0 and units[tu][1] == TEAM_ALLY) or orb_at(orbs, sx, sy) >= 0:
                    swaps.append((sx, sy))

    return moves, attacks, swaps


def run_enemy_turn(grid, units):
    units = [list(u) for u in units]
    for i in range(len(units)):
        if units[i][0] == U_NONE or units[i][1] != TEAM_ENEMY:
            continue
        ex, ey = units[i][2], units[i][3]
        allies = [(j, u) for j, u in enumerate(units) if u[0] != U_NONE and u[1] == TEAM_ALLY]
        if not allies:
            break
        best_j, best_d = min(
            ((j, abs(u[2] - ex) + abs(u[3] - ey)) for j, u in allies),
            key=lambda item: (item[1], item[0]),
        )
        if best_d == 1:
            if units[best_j][4]:
                if units[best_j][0] == U_FENRIR:
                    units[best_j][0] = U_WOLF
                elif units[best_j][0] == U_PEGASUS:
                    units[best_j][0] = U_GRIFFON
                elif units[best_j][0] == U_HYDRA:
                    units[best_j][0] = U_BASILISK
                units[best_j][4] = 0
            else:
                units[best_j][0] = U_NONE
                if not any(u[0] == U_SUMMONER for u in units):
                    break
        elif units[i][0] == U_GUARDIAN:
            pass  # Boss holds position & guards
        else:
            if units[i][0] == U_GARGOYLE:
                guards = [u for u in units if u[0] == U_GUARDIAN]
                if not guards:
                    continue
                g = min(guards, key=lambda u: abs(u[2] - ex) + abs(u[3] - ey))
                tx, ty = (g[2] - 1 if g[2] > 0 else g[2]), g[3]
                cur_d = abs(tx - ex) + abs(ty - ey)
            else:
                tx, ty = units[best_j][2], units[best_j][3]
                cur_d = best_d
            bx, by, bd = ex, ey, cur_d
            if bd > 0:
                for dx, dy in [(-1, 0), (0, 1), (0, -1), (1, 0)]:
                    nx, ny = ex + dx, ey + dy
                    if not (0 <= nx < GRID_W and 0 <= ny < GRID_H):
                        continue
                    if units[i][0] != U_GHOST and (is_wall(grid[ny][nx]) or grid[ny][nx] == "O"):
                        continue
                    if unit_at(units, nx, ny) >= 0:
                        continue
                    nd = abs(tx - nx) + abs(ty - ny)
                    if nd < bd:
                        bd = nd
                        bx, by = nx, ny
            units[i][2], units[i][3] = bx, by

    alive = []
    for u in units:
        if u[0] != U_NONE:
            u[5] = 0
            u[6] = 0
            alive.append(tuple(u))
    return tuple(alive)


def solve_stage(stage, max_states=400000):
    """Best-first search over turns to find a valid solution within max_turns."""
    grid = stage["map"]
    goal = stage["goal_type"]
    max_turns = stage["max_turns"]
    init_orbs = tuple(stage["orbs"])
    init_units = tuple(
        (t, tm, x, y, 1 if t in (U_FENRIR, U_PEGASUS, U_HYDRA) else 0, 0, 0)
        for t, tm, x, y in stage["units"]
    )

    def heuristic(units):
        enemies = [u for u in units if u[1] == TEAM_ENEMY]
        guards = [u for u in enemies if u[0] == U_GUARDIAN]
        allies = [u for u in units if u[1] == TEAM_ALLY and u[0] != U_SUMMONER]
        if not enemies:
            return 0
        targets = enemies
        min_d = min(
            (abs(a[2] - t[2]) + abs(a[3] - t[3]) for a in allies for t in targets),
            default=10,
        )
        evolved_bonus = -2 * sum(1 for a in allies if a[4])
        return len(guards) * 6 + len(enemies) * 6 + min_d + evolved_bonus

    visited = {(init_orbs, init_units)}
    uid = 0
    pq = [(heuristic(init_units), 1, uid, init_orbs, init_units, [])]

    while pq and len(visited) < max_states:
        _, turn, _, orbs, units, path = heapq.heappop(pq)
        vic, df = is_victory(goal, units)
        if vic:
            return turn, path
        if df or turn > max_turns:
            continue

        for idx, u in enumerate(units):
            if u[1] != TEAM_ALLY or u[5]:
                continue
            moves, attacks, swaps = get_actions(grid, orbs, units, idx)

            for sx, sy in swaps:
                nu = [list(x) for x in units]
                no = list(orbs)
                tu = unit_at(units, sx, sy)
                to = orb_at(orbs, sx, sy)
                if tu >= 0:
                    nu[idx][2], nu[idx][3], nu[tu][2], nu[tu][3] = sx, sy, u[2], u[3]
                elif to >= 0:
                    nu[idx][2], nu[idx][3] = sx, sy
                    no[to] = (u[2], u[3])
                nu[idx][6] = 1
                st_key = (tuple(no), tuple(tuple(x) for x in nu))
                if st_key not in visited:
                    visited.add(st_key)
                    uid += 1
                    heapq.heappush(pq, (turn * 10 + heuristic(st_key[1]), turn, uid, st_key[0], st_key[1], path + [f"T{turn}:SWAP->({sx},{sy})"]))

            for ax, ay in attacks:
                nu = [list(x) for x in units]
                no = list(orbs)
                ti = unit_at(units, ax, ay)
                if ti >= 0:
                    tgt = nu[ti]
                    if tgt[0] in (U_GUARDIAN, U_GARGOYLE) and not u[4]:
                        pass
                    else:
                        tgt[0] = U_NONE
                        if u[0] not in (U_BASILISK, U_HYDRA) and grid[ay][ax] != "O":
                            nu[idx][2], nu[idx][3] = ax, ay
                nu[idx][5] = 1
                oi = orb_at(no, nu[idx][2], nu[idx][3])
                if u[0] in (U_WOLF, U_GRIFFON, U_BASILISK) and not u[4] and oi >= 0:
                    no.pop(oi)
                    nu[idx][0] = {U_WOLF: U_FENRIR, U_GRIFFON: U_PEGASUS, U_BASILISK: U_HYDRA}[u[0]]
                    nu[idx][4] = 1
                    nu[idx][5] = 0
                alive = tuple(tuple(x) for x in nu if x[0] != U_NONE)
                st_key = (tuple(no), alive)
                if st_key not in visited:
                    visited.add(st_key)
                    uid += 1
                    heapq.heappush(pq, (turn * 10 + heuristic(alive), turn, uid, st_key[0], alive, path + [f"T{turn}:ATK({ax},{ay})"]))

            for mx, my in moves:
                nu = [list(x) for x in units]
                no = list(orbs)
                nu[idx][2], nu[idx][3] = mx, my
                nu[idx][5] = 1
                oi = orb_at(no, mx, my)
                if u[0] in (U_WOLF, U_GRIFFON, U_BASILISK) and not u[4] and oi >= 0:
                    no.pop(oi)
                    nu[idx][0] = {U_WOLF: U_FENRIR, U_GRIFFON: U_PEGASUS, U_BASILISK: U_HYDRA}[u[0]]
                    nu[idx][4] = 1
                    nu[idx][5] = 0
                st_key = (tuple(no), tuple(tuple(x) for x in nu))
                if st_key not in visited:
                    visited.add(st_key)
                    uid += 1
                    heapq.heappush(pq, (turn * 10 + heuristic(st_key[1]), turn, uid, st_key[0], st_key[1], path + [f"T{turn}:MOV({mx},{my})"]))

        if turn < max_turns:
            eu = run_enemy_turn(grid, units)
            st_key = (orbs, eu)
            if st_key not in visited:
                visited.add(st_key)
                uid += 1
                heapq.heappush(pq, ((turn + 1) * 10 + heuristic(eu), turn + 1, uid, orbs, eu, path + [f"T{turn}:END"]))

    return None, []


STAGES = [
    # Stage 1: Pixel-art Showcase (Normal vs Evolved side-by-side)
    {
        "skip_solve": True,
        "goal_type": GOAL_GUARDIAN, "max_turns": 4, "goal_text": "DEFEAT BOSS",
        "map": ["....#....", "..O..O...", ".........", "..O..O...", "....#...."],
        "orbs": [(4, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF,     TEAM_ALLY, 1, 1), (U_FENRIR,  TEAM_ALLY, 3, 1),
            (U_GRIFFON,  TEAM_ALLY, 1, 2), (U_PEGASUS, TEAM_ALLY, 3, 2),
            (U_BASILISK, TEAM_ALLY, 1, 3), (U_HYDRA,   TEAM_ALLY, 3, 3),
            (U_IMP,      TEAM_ENEMY, 6, 1), (U_GHOST, TEAM_ENEMY, 6, 3),
            (U_GARGOYLE, TEAM_ENEMY, 7, 1), (U_GUARDIAN, TEAM_ENEMY, 7, 2),
        ],
    },
    # Stage 2: Griffon flies over water moat + Basilisk ranged breath
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": ["..O...O..", "..O...O..", "....#....", "..O...O..", "..O...O.."],
        "orbs": [(3, 1)],
        "units": [(U_SUMMONER, TEAM_ALLY, 0, 2), (U_GRIFFON, TEAM_ALLY, 1, 1), (U_BASILISK, TEAM_ALLY, 1, 3), (U_IMP, TEAM_ENEMY, 5, 1), (U_IMP, TEAM_ENEMY, 5, 3), (U_GUARDIAN, TEAM_ENEMY, 8, 2)],
    },
    # Stage 3: All 3 Cool Beasts vs Warm Army
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 6, "goal_text": "DEFEAT BOSS",
        "map": ["...O.#...", "......O..", "......#..", ".O.......", "...#.O..."],
        "orbs": [(3, 2), (5, 2)],
        "units": [(U_SUMMONER, TEAM_ALLY, 0, 2), (U_WOLF, TEAM_ALLY, 1, 0), (U_GRIFFON, TEAM_ALLY, 1, 2), (U_BASILISK, TEAM_ALLY, 1, 4), (U_IMP, TEAM_ENEMY, 5, 1), (U_IMP, TEAM_ENEMY, 5, 3), (U_GUARDIAN, TEAM_ENEMY, 7, 1), (U_GUARDIAN, TEAM_ENEMY, 7, 3)],
    },
    # Stage 4: Swap Puzzle - NORA swaps Orb closer to Wolf across water
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 4, "goal_text": "DEFEAT BOSS",
        "map": [".O.....O.", ".O..#..O.", "....#....", ".O..#..O.", ".O.....O."],
        "orbs": [(2, 2)],
        "units": [(U_SUMMONER, TEAM_ALLY, 1, 2), (U_WOLF, TEAM_ALLY, 0, 2), (U_IMP, TEAM_ENEMY, 6, 1), (U_GUARDIAN, TEAM_ENEMY, 7, 2)],
    },
    # Stage 5: Dragon Piercing Line - Evolve Lizard and snipe through Imps
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 4, "goal_text": "DEFEAT BOSS",
        "map": ["..OOOOO..", "..O...O..", ".........", "..O...O..", "..OOOOO.."],
        "orbs": [(2, 2)],
        "units": [(U_SUMMONER, TEAM_ALLY, 0, 2), (U_BASILISK, TEAM_ALLY, 1, 2), (U_IMP, TEAM_ENEMY, 5, 2), (U_IMP, TEAM_ENEMY, 6, 2), (U_GUARDIAN, TEAM_ENEMY, 7, 2)],
    },
    # Stage 6: Water Islands - Horse & Wolf teamwork
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": ["..O...O..", "..O...O..", "..O.#.O..", "..O...O..", "..O...O.."],
        "orbs": [(4, 1)],
        "units": [(U_SUMMONER, TEAM_ALLY, 0, 2), (U_GRIFFON, TEAM_ALLY, 1, 1), (U_WOLF, TEAM_ALLY, 1, 3), (U_IMP, TEAM_ENEMY, 5, 2), (U_GUARDIAN, TEAM_ENEMY, 7, 2)],
    },
    # Stage 7: Twin Guardians - Two Orbs, tight 5-turn puzzle
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": ["....#....", ".....O...", "....#....", ".....O...", "....#...."],
        "orbs": [(3, 1), (3, 3)],
        "units": [(U_SUMMONER, TEAM_ALLY, 0, 2), (U_WOLF, TEAM_ALLY, 1, 1), (U_BASILISK, TEAM_ALLY, 1, 3), (U_GUARDIAN, TEAM_ENEMY, 7, 1), (U_GUARDIAN, TEAM_ENEMY, 7, 3)],
    },
    # Stage 8: Sanctuary Finale - All 3 beasts, 2 Guardians, 3 Imps
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 6, "goal_text": "DEFEAT BOSS",
        "map": ["..O...O..", "..#.#..#.", ".........", "..#.#..#.", "..O...O.."],
        "orbs": [(3, 2), (5, 2)],
        "units": [(U_SUMMONER, TEAM_ALLY, 0, 2), (U_WOLF, TEAM_ALLY, 1, 1), (U_GRIFFON, TEAM_ALLY, 1, 2), (U_BASILISK, TEAM_ALLY, 1, 3), (U_IMP, TEAM_ENEMY, 4, 2), (U_IMP, TEAM_ENEMY, 6, 1), (U_IMP, TEAM_ENEMY, 6, 3), (U_GUARDIAN, TEAM_ENEMY, 8, 1), (U_GUARDIAN, TEAM_ENEMY, 8, 3)],
    },
    # Stage 9: Fortress Defense Line (r / - / L slim walls, ranged breath & flying over walls)
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": [
            "....r--..",
            "....#....",
            "..O.#.O..",
            "....#....",
            "....L--..",
        ],
        "orbs": [(3, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_GRIFFON, TEAM_ALLY, 1, 1),
            (U_BASILISK, TEAM_ALLY, 1, 3),
            (U_IMP, TEAM_ENEMY, 5, 1),
            (U_IMP, TEAM_ENEMY, 5, 3),
            (U_GUARDIAN, TEAM_ENEMY, 7, 2),
        ],
    },
    # Stage 10: Gargoyle Shield - Gargoyle steps in front of Reaper
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 4, "goal_text": "DEFEAT BOSS",
        "map": [
            "...#.....",
            "...#...O.",
            ".........",
            "...#...O.",
            "...#.....",
        ],
        "orbs": [(2, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 2),
            (U_BASILISK, TEAM_ALLY, 1, 3),
            (U_GARGOYLE, TEAM_ENEMY, 6, 1),
            (U_IMP, TEAM_ENEMY, 5, 2),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 11: Ghost Corridor - Ghost phases through slim walls
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": [
            "..#...#..",
            "..#.O.#..",
            ".........",
            "..#.O.#..",
            "..#...#..",
        ],
        "orbs": [(4, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_GRIFFON, TEAM_ALLY, 1, 1),
            (U_WOLF, TEAM_ALLY, 1, 3),
            (U_GHOST, TEAM_ENEMY, 4, 0),
            (U_GHOST, TEAM_ENEMY, 4, 4),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 12: Pegasus Overpass - Evolve Horse to Pegasus and fly over fortress walls
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 4, "goal_text": "DEFEAT BOSS",
        "map": [
            ".....#...",
            "..O..#...",
            ".....#...",
            "..O..#...",
            ".....#...",
        ],
        "orbs": [(3, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_GRIFFON, TEAM_ALLY, 1, 2),
            (U_IMP, TEAM_ENEMY, 4, 1),
            (U_GARGOYLE, TEAM_ENEMY, 6, 2),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 13: Swap & Snipe - Nora swaps Orb/Hydra to pierce through Gargoyle
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 4, "goal_text": "DEFEAT BOSS",
        "map": [
            "..OOOOO..",
            "..O......",
            ".........",
            "..O......",
            "..OOOOO..",
        ],
        "orbs": [(2, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 1, 2),
            (U_BASILISK, TEAM_ALLY, 0, 2),
            (U_GARGOYLE, TEAM_ENEMY, 6, 2),
            (U_IMP, TEAM_ENEMY, 5, 2),
            (U_GUARDIAN, TEAM_ENEMY, 7, 2),
        ],
    },
    # Stage 14: Twin Gargoyle Phalanx
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 6, "goal_text": "DEFEAT BOSS",
        "map": [
            "...O.....",
            "...O..#..",
            "......#..",
            "...O..#..",
            "...O.....",
        ],
        "orbs": [(2, 1), (2, 3)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 1),
            (U_GRIFFON, TEAM_ALLY, 1, 3),
            (U_GARGOYLE, TEAM_ENEMY, 5, 1),
            (U_GARGOYLE, TEAM_ENEMY, 5, 3),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 15: Ghost & Gargoyle Pincer (Reaper Hideout Alcove)
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": [
            "..r--....",
            "..O...r-7",
            "......#..",
            "..O...L-J",
            "..L--....",
        ],
        "orbs": [(3, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 1),
            (U_BASILISK, TEAM_ALLY, 1, 3),
            (U_GHOST, TEAM_ENEMY, 6, 0),
            (U_GARGOYLE, TEAM_ENEMY, 7, 2),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 16: Arcadia Citadel Finale
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 6, "goal_text": "DEFEAT BOSS",
        "map": [
            "..O..#...",
            ".....#...",
            "..O......",
            ".....#...",
            "..O..#...",
        ],
        "orbs": [(3, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 1),
            (U_GRIFFON, TEAM_ALLY, 1, 2),
            (U_BASILISK, TEAM_ALLY, 1, 3),
            (U_IMP, TEAM_ENEMY, 4, 2),
            (U_GHOST, TEAM_ENEMY, 4, 0),
            (U_GARGOYLE, TEAM_ENEMY, 6, 1),
            (U_GARGOYLE, TEAM_ENEMY, 6, 3),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 17: Twin Bridges - Leap or fly across split pits
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": [
            "..O...O..",
            "..O...O..",
            ".........",
            "..O...O..",
            "..O...O..",
        ],
        "orbs": [(3, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 2),
            (U_GRIFFON, TEAM_ALLY, 1, 1),
            (U_IMP, TEAM_ENEMY, 5, 2),
            (U_GARGOYLE, TEAM_ENEMY, 7, 1),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 18: Flank L-Walls - Corner chambers channel Goblins while Wolf leaps
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": [
            "....r-7..",
            "..O.#.#..",
            ".........",
            "..O.#.#..",
            "....L-J..",
        ],
        "orbs": [(3, 1)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 1),
            (U_GRIFFON, TEAM_ALLY, 1, 3),
            (U_IMP, TEAM_ENEMY, 5, 1),
            (U_IMP, TEAM_ENEMY, 5, 3),
            (U_GARGOYLE, TEAM_ENEMY, 7, 2),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 19: Sniper Alley - Basilisk/Hydra horizontal line through moat
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 4, "goal_text": "DEFEAT BOSS",
        "map": [
            "...OOOO..",
            "...O.....",
            ".........",
            "...O.....",
            "...OOOO..",
        ],
        "orbs": [(2, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_BASILISK, TEAM_ALLY, 1, 2),
            (U_IMP, TEAM_ENEMY, 5, 2),
            (U_GARGOYLE, TEAM_ENEMY, 6, 2),
            (U_GUARDIAN, TEAM_ENEMY, 7, 2),
        ],
    },
    # Stage 20: Spectral Ambush - Ghosts from top/bottom while Gargoyle guards center
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": [
            "..#...#..",
            ".........",
            "..O...O..",
            ".........",
            "..#...#..",
        ],
        "orbs": [(4, 1)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 1),
            (U_BASILISK, TEAM_ALLY, 1, 3),
            (U_GHOST, TEAM_ENEMY, 4, 0),
            (U_GHOST, TEAM_ENEMY, 4, 4),
            (U_GARGOYLE, TEAM_ENEMY, 7, 2),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 21: Swap Relay - Nora swaps Lizard & Orb across the center gap
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": [
            ".O..#..O.",
            ".O..#..O.",
            ".........",
            ".O..#..O.",
            ".O..#..O.",
        ],
        "orbs": [(2, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 1, 2),
            (U_BASILISK, TEAM_ALLY, 0, 2),
            (U_GRIFFON, TEAM_ALLY, 2, 1),
            (U_IMP, TEAM_ENEMY, 5, 2),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 22: Sky Fortress - Pegasus flies over inner wall to strike Reaper
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": [
            "....#....",
            "..O.#.O..",
            "....#....",
            "..O.#.O..",
            "....#....",
        ],
        "orbs": [(3, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_GRIFFON, TEAM_ALLY, 1, 2),
            (U_WOLF, TEAM_ALLY, 1, 0),
            (U_GHOST, TEAM_ENEMY, 5, 1),
            (U_GARGOYLE, TEAM_ENEMY, 6, 2),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 23: Double Wall Keep - Slim walls & pits protect Twin Gargoyles
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 6, "goal_text": "DEFEAT BOSS",
        "map": [
            "..#...#..",
            "..#...#..",
            "....O....",
            "..#...#..",
            "..#...#..",
        ],
        "orbs": [(3, 1), (3, 3)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 1),
            (U_GRIFFON, TEAM_ALLY, 1, 3),
            (U_IMP, TEAM_ENEMY, 4, 1),
            (U_GARGOYLE, TEAM_ENEMY, 7, 1),
            (U_GARGOYLE, TEAM_ENEMY, 7, 3),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 24: Grand Arcadia Finale
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 6, "goal_text": "DEFEAT BOSS",
        "map": [
            "..O..r--.",
            ".........",
            "..O......",
            ".........",
            "..O..L--.",
        ],
        "orbs": [(3, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 1),
            (U_GRIFFON, TEAM_ALLY, 1, 2),
            (U_BASILISK, TEAM_ALLY, 1, 3),
            (U_IMP, TEAM_ENEMY, 4, 2),
            (U_GHOST, TEAM_ENEMY, 4, 0),
            (U_GARGOYLE, TEAM_ENEMY, 6, 1),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 25: Stone Maze - Dual slim r/L walls with Wolf leap & Dragon snipe
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": [
            "...r--...",
            "...#.....",
            "......O..",
            "...#.....",
            "...L--...",
        ],
        "orbs": [(4, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 1),
            (U_BASILISK, TEAM_ALLY, 1, 3),
            (U_IMP, TEAM_ENEMY, 5, 1),
            (U_GARGOYLE, TEAM_ENEMY, 7, 2),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 26: Moat Crossing - Pegasus + Fenrir pincer over wide pits
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": [
            "..OO...O.",
            "..O....O.",
            ".........",
            "..O....O.",
            "..OO...O.",
        ],
        "orbs": [(3, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_GRIFFON, TEAM_ALLY, 1, 1),
            (U_WOLF, TEAM_ALLY, 1, 3),
            (U_IMP, TEAM_ENEMY, 4, 2),
            (U_GHOST, TEAM_ENEMY, 6, 1),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 27: Ghost Sanctum - Ghosts phase from edges while Gargoyle blocks
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": [
            "..#...#..",
            ".........",
            "..#...#..",
            ".........",
            "..#...#..",
        ],
        "orbs": [(3, 1), (3, 3)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 1),
            (U_GRIFFON, TEAM_ALLY, 1, 3),
            (U_GHOST, TEAM_ENEMY, 4, 0),
            (U_GHOST, TEAM_ENEMY, 4, 4),
            (U_GARGOYLE, TEAM_ENEMY, 7, 2),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 28: Twin Reapers Bridge
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 6, "goal_text": "DEFEAT BOSS",
        "map": [
            "....#....",
            "..O.#.O..",
            ".........",
            "..O.#.O..",
            "....#....",
        ],
        "orbs": [(3, 1), (3, 3)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 1),
            (U_GRIFFON, TEAM_ALLY, 1, 3),
            (U_IMP, TEAM_ENEMY, 5, 2),
            (U_GUARDIAN, TEAM_ENEMY, 7, 1),
            (U_GUARDIAN, TEAM_ENEMY, 7, 3),
        ],
    },
    # Stage 29: Pegasus Dive - Enclosed L-wall sanctuary around Reaper
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 5, "goal_text": "DEFEAT BOSS",
        "map": [
            ".....r--7",
            "..O..#...",
            ".....#...",
            "..O..#...",
            ".....L--J",
        ],
        "orbs": [(3, 1)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_GRIFFON, TEAM_ALLY, 1, 1),
            (U_BASILISK, TEAM_ALLY, 1, 3),
            (U_GHOST, TEAM_ENEMY, 4, 2),
            (U_GARGOYLE, TEAM_ENEMY, 6, 1),
            (U_GARGOYLE, TEAM_ENEMY, 6, 3),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 30: True Final Arcadia Keep
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 6, "goal_text": "DEFEAT BOSS",
        "map": [
            "..O..#...",
            ".........",
            "..O......",
            ".........",
            "..O..#...",
        ],
        "orbs": [(3, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 1),
            (U_GRIFFON, TEAM_ALLY, 1, 2),
            (U_BASILISK, TEAM_ALLY, 1, 3),
            (U_IMP, TEAM_ENEMY, 4, 2),
            (U_GHOST, TEAM_ENEMY, 6, 0),
            (U_GARGOYLE, TEAM_ENEMY, 6, 2),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
    # Stage 31: FINAL STAGE - ARCADIA RUINS (L-Wall Sanctuary Finale)
    {
        "goal_type": GOAL_GUARDIAN, "max_turns": 6, "goal_text": "DEFEAT BOSS",
        "map": [
            "..O..r--7",
            ".....#...",
            "..O......",
            ".....#...",
            "..O..L--J",
        ],
        "orbs": [(3, 2)],
        "units": [
            (U_SUMMONER, TEAM_ALLY, 0, 2),
            (U_WOLF, TEAM_ALLY, 1, 1),
            (U_GRIFFON, TEAM_ALLY, 1, 2),
            (U_BASILISK, TEAM_ALLY, 1, 3),
            (U_IMP, TEAM_ENEMY, 4, 2),
            (U_GHOST, TEAM_ENEMY, 4, 0),
            (U_GARGOYLE, TEAM_ENEMY, 6, 1),
            (U_GUARDIAN, TEAM_ENEMY, 8, 2),
        ],
    },
]


def emit_header():
    lines = [
        "#ifndef STAGES_DATA_H",
        "#define STAGES_DATA_H",
        "",
        f"#define NUM_STAGES {len(STAGES)}",
        "",
        "static const StageDef STAGES[NUM_STAGES] = {",
    ]
    for idx, st in enumerate(STAGES):
        g_str = "GOAL_GUARDIAN" if st["goal_type"] == GOAL_GUARDIAN else "GOAL_ALL"
        lines.append(f"    /* STAGE {idx + 1:02d} */")
        lines.append("    {")
        lines.append(f'        {g_str}, {st["max_turns"]}, "{st["goal_text"]}",')
        lines.append("        {")
        for row in st["map"]:
            lines.append(f'            "{row}",')
        lines.append("        },")
        orbs_str = ", ".join(f"{{{ox}, {oy}}}" for ox, oy in st["orbs"])
        lines.append(f"        {len(st['orbs'])}, {{{orbs_str}}},")
        units_str = ",\n            ".join(f"{{{t}, {tm}, {x}, {y}}}" for t, tm, x, y in st["units"])
        lines.append(f"        {len(st['units'])}, {{\n            {units_str}\n        }}")
        lines.append("    },")
    lines.append("};")
    lines.append("")
    lines.append("#endif /* STAGES_DATA_H */")
    OUT_H.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    print("=== Arcadia Sanctuary Stage Solver ===")
    all_ok = True
    for i, st in enumerate(STAGES):
        if st.get("skip_solve"):
            print(f"Stage {i+1:02d}: SHOWCASE (Normal vs Evolved side-by-side)")
            continue
        turns, path = solve_stage(st)
        status = f"SOLVABLE in {turns}/{st['max_turns']} turns" if turns else "UNSOLVABLE!"
        print(f"Stage {i+1:02d}: {status} | sample: {' -> '.join(path[:5])}")
        if turns is None:
            all_ok = False
    if not all_ok:
        raise SystemExit(1)
    emit_header()
    print(f"Generated {OUT_H} ({len(STAGES)} verified stages)")


if __name__ == "__main__":
    main()

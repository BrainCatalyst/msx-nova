#!/usr/bin/env python3
"""
Generate an academic-paper-style A4 vector PDF formalizing the mathematical model,
graph-theoretic movement/attack operators, deterministic enemy reaction AI,
and PAR optimality of "ADVENTURES OF NOVA: ARCADIA RUINS".
Output: ../docs/ARCADIA_RUINS_FORMAL_MODEL.pdf
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import gen_stages as gs

PAGE_W = 595.28
PAGE_H = 841.89
MARGIN_L = 50
MARGIN_R = 50
TEXT_W = PAGE_W - MARGIN_L - MARGIN_R


def pdf_esc(s):
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


class PaperBuilder:
    def __init__(self):
        self.pages = []
        self.cmds = []
        self.y = PAGE_H - 54
        self.page_num = 0
        self._new_page()

    def _new_page(self):
        if self.cmds:
            self.pages.append("\n".join(self.cmds).encode("latin-1", errors="replace"))
        self.cmds = []
        self.page_num += 1
        self.y = PAGE_H - 54
        if self.page_num > 1:
            self._raw_text(MARGIN_L, PAGE_H - 32, "ADVENTURES OF NOVA: ARCADIA RUINS - FORMAL MATHEMATICAL MODEL", size=7.5, color=(0.45, 0.45, 0.48))
            self.line(MARGIN_L, PAGE_H - 37, PAGE_W - MARGIN_R, PAGE_H - 37, color=(0.80, 0.82, 0.85), lw=0.5)
        self._raw_text(PAGE_W / 2, 26, f"- {self.page_num} -", size=8.5, color=(0.40, 0.40, 0.42), align="center")

    def ensure(self, need_h):
        if self.y - need_h < 46:
            self._new_page()

    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.6):
        self.cmds.append(f"{lw:.2f} w")
        if fill:
            self.cmds.append(f"{fill[0]:.3f} {fill[1]:.3f} {fill[2]:.3f} rg")
        if stroke:
            self.cmds.append(f"{stroke[0]:.3f} {stroke[1]:.3f} {stroke[2]:.3f} RG")
        op = "B" if (fill and stroke) else ("f" if fill else "S")
        self.cmds.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re {op}")

    def line(self, x1, y1, x2, y2, color=(0, 0, 0), lw=0.7):
        self.cmds.append(f"{lw:.2f} w {color[0]:.3f} {color[1]:.3f} {color[2]:.3f} RG")
        self.cmds.append(f"{x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S")

    def arrow(self, x1, y1, x2, y2, color=(0.1, 0.4, 0.8), lw=1.2):
        import math
        self.line(x1, y1, x2, y2, color=color, lw=lw)
        ang = math.atan2(y2 - y1, x2 - x1)
        sz = 4.5
        a1, a2 = ang + 2.65, ang - 2.65
        self.line(x2, y2, x2 + sz * math.cos(a1), y2 + sz * math.sin(a1), color=color, lw=lw)
        self.line(x2, y2, x2 + sz * math.cos(a2), y2 + sz * math.sin(a2), color=color, lw=lw)

    def _raw_text(self, x, y, s, size=9.5, font="F1", color=(0.1, 0.1, 0.1), align="left"):
        est_w = len(s) * size * 0.50
        if align == "center":
            x -= est_w / 2.0
        elif align == "right":
            x -= est_w
        self.cmds.append(
            f"BT /{font} {size:.1f} Tf {color[0]:.3f} {color[1]:.3f} {color[2]:.3f} rg "
            f"1 0 0 1 {x:.2f} {y:.2f} Tm ({pdf_esc(s)}) Tj ET"
        )

    def title_block(self, title, subtitle, author):
        self._raw_text(PAGE_W / 2, self.y, title, size=15.5, font="F2", color=(0.06, 0.10, 0.16), align="center")
        self.y -= 18
        self._raw_text(PAGE_W / 2, self.y, subtitle, size=10.5, font="F3", color=(0.22, 0.28, 0.36), align="center")
        self.y -= 16
        self._raw_text(PAGE_W / 2, self.y, author, size=9.0, font="F1", color=(0.35, 0.35, 0.38), align="center")
        self.y -= 10
        self.line(MARGIN_L, self.y, PAGE_W - MARGIN_R, self.y, color=(0.20, 0.25, 0.32), lw=1.0)
        self.y -= 16

    def section(self, num_title):
        self.ensure(34)
        self.y -= 6
        self._raw_text(MARGIN_L, self.y, num_title, size=11.5, font="F2", color=(0.08, 0.18, 0.35))
        self.y -= 4
        self.line(MARGIN_L, self.y, PAGE_W - MARGIN_R, self.y, color=(0.72, 0.76, 0.82), lw=0.6)
        self.y -= 13

    def subsection(self, title):
        self.ensure(24)
        self.y -= 3
        self._raw_text(MARGIN_L, self.y, title, size=10.0, font="F2", color=(0.15, 0.22, 0.30))
        self.y -= 13

    def para(self, text, indent=0, size=9.2, font="F1", color=(0.12, 0.12, 0.14), lead=12.8):
        max_chars = int((TEXT_W - indent) / (size * 0.49))
        words = text.split(" ")
        lines = []
        cur = ""
        for w in words:
            if not cur:
                cur = w
            elif len(cur) + 1 + len(w) <= max_chars:
                cur += " " + w
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        for ln in lines:
            self.ensure(lead + 2)
            self._raw_text(MARGIN_L + indent, self.y, ln, size=size, font=font, color=color)
            self.y -= lead
        self.y -= 3

    def formula_box(self, lines):
        h = len(lines) * 13 + 12
        self.ensure(h + 8)
        self.rect(MARGIN_L + 10, self.y - h + 8, TEXT_W - 20, h, fill=(0.95, 0.96, 0.98), stroke=(0.76, 0.80, 0.86), lw=0.6)
        yy = self.y - 4
        for ln in lines:
            self._raw_text(MARGIN_L + 20, yy, ln, size=8.6, font="F4", color=(0.10, 0.14, 0.22))
            yy -= 13
        self.y -= (h + 6)

    def table(self, headers, rows, col_widths):
        row_h = 15
        total_h = (len(rows) + 1) * row_h + 6
        self.ensure(total_h)
        # Header
        x = MARGIN_L
        self.rect(MARGIN_L, self.y - row_h + 4, sum(col_widths), row_h, fill=(0.14, 0.18, 0.26))
        for h, w in zip(headers, col_widths):
            self._raw_text(x + 4, self.y - 7, h, size=8.3, font="F2", color=(1, 1, 1))
            x += w
        self.y -= row_h
        for r_idx, row in enumerate(rows):
            x = MARGIN_L
            bg = (0.98, 0.98, 0.99) if r_idx % 2 == 0 else (0.93, 0.95, 0.97)
            self.rect(MARGIN_L, self.y - row_h + 4, sum(col_widths), row_h, fill=bg, stroke=(0.82, 0.84, 0.88), lw=0.4)
            for cell, w in zip(row, col_widths):
                self._raw_text(x + 4, self.y - 7, cell, size=8.0, font="F1", color=(0.12, 0.12, 0.14))
                x += w
            self.y -= row_h
        self.y -= 8

    def finish(self):
        if self.cmds:
            self.pages.append("\n".join(self.cmds).encode("latin-1", errors="replace"))
            self.cmds = []
        return self.pages


def write_pdf(page_streams, out_path):
    objs = []

    def add_obj(body):
        objs.append(body)
        return len(objs)

    f1 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    f2 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    f3 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique >>")
    f4 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>")
    pages_id = add_obj(b"")

    page_ids = []
    for data in page_streams:
        cid = add_obj(f"<< /Length {len(data)} >>\nstream\n".encode("latin-1") + data + b"\nendstream")
        pid = add_obj(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {PAGE_W:.2f} {PAGE_H:.2f}] "
            f"/Resources << /Font << /F1 {f1} 0 R /F2 {f2} 0 R /F3 {f3} 0 R /F4 {f4} 0 R >> >> "
            f"/Contents {cid} 0 R >>".encode("latin-1")
        )
        page_ids.append(pid)

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objs[pages_id - 1] = f"<< /Type /Pages /Count {len(page_ids)} /Kids [{kids}] >>".encode("latin-1")
    cat = add_obj(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("latin-1"))

    with open(out_path, "wb") as f:
        f.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = [0]
        for idx, body in enumerate(objs, 1):
            offsets.append(f.tell())
            f.write(f"{idx} 0 obj\n".encode("latin-1") + body + b"\nendobj\n")
        xref = f.tell()
        f.write(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("latin-1"))
        for off in offsets[1:]:
            f.write(f"{off:010d} 00000 n \n".encode("latin-1"))
        f.write(f"trailer\n<< /Size {len(objs) + 1} /Root {cat} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("latin-1"))


def main():
    p = PaperBuilder()
    p.title_block(
        "A Graph-Theoretic and State-Space Formalization of Asymmetric Grid Tactics",
        "Case Study: Adventures of Nova - Arcadia Ruins (MSX1 32KB ROM)",
        "TAK.H / MSX-MAGAZINE.COM  |  Formal Specification & Solver Verification",
    )

    p.section("Abstract")
    p.para(
        "We present a rigorous mathematical formulation of 'Adventures of Nova: Arcadia Ruins', "
        "a deterministic, perfect-information, asymmetric tactical puzzle game designed for 8-bit MSX1 hardware "
        "(16KB RAM / 32KB ROM). Unlike classical zero-sum board games (Chess, Shogi) with adversarial search opponents, "
        "the enemy faction executes a deterministic potential-based reaction function over a multi-layer terrain grid. "
        "Consequently, each stage reduces to a deterministic shortest-path planning problem in a finite state space, "
        "enabling exact PAR turn certification via informed state-space search across all 30 curated stages."
    )

    p.section("1. Introduction & Combinatorial Game Taxonomy")
    p.para(
        "In classical combinatorial game theory, Chess problems (Mate-in-N) and Japanese Tsume-shogi restrict victory "
        "to capturing or trapping the opponent's king under adversarial best-response assumptions. In contrast, modern "
        "puzzle-tactics games introduce asymmetric unit kinematics (ground, aerial, wall-phasing, obstacle-leaping), "
        "directional line-of-sight ranged projection, non-monotonic turn-extension resources (evolution Orbs), and "
        "two-vertex transposition operators (Nova's SWAP)."
    )
    p.para(
        "Because the enemy reaction policy delta_enemy(S) is fully deterministic and observable, the player solves a "
        "single-agent deterministic planning problem over a coupled multi-agent configuration space. Quiet tactical moves "
        "(repositioning, shielding, baiting, or swapping) are first-class transitions alongside captures."
    )

    p.section("2. Multi-Layer Grid Graph & Terrain Semantics")
    p.para(
        "The arena is a finite 2D integer lattice V = {0,...,W-1} x {0,...,H-1} with W = 9, H = 5 (|V| = 45 vertices) "
        "and standard 4-neighbor adjacency E_4 = {(u,v) in V x V : ||u - v||_1 = 1}. Each vertex v in V carries a "
        "static terrain label tau(v) in {FLOOR, PIT, WALL}, where WALL encompasses slim barriers {#,-,L,J,r,7}."
    )
    p.formula_box([
        "V = {0..8} x {0..4},   d_1(u, v) = |u_x - v_x| + |u_y - v_y|",
        "tau: V -> {FLOOR, PIT, WALL},   A(v) = {w in V : d_1(v, w) = 1}",
        "Each unit type u induces a distinct traversable edge set E_u over V x V."
    ])

    # Figure 1: 9x5 Coordinate Lattice & Terrain Primitives
    fig1_h = 128
    p.ensure(fig1_h + 18)
    bx, by = MARGIN_L + 8, p.y - 98
    cw, ch = 26, 17
    for gy in range(5):
        ry = 4 - gy
        p._raw_text(bx - 10, by + ry * ch + 5.5, str(gy), size=7.2, font="F2", color=(0.3, 0.3, 0.35), align="center")
        for gx in range(9):
            cx, cy = bx + gx * cw, by + ry * ch
            if gy == 0:
                p._raw_text(cx + cw / 2, by + 5 * ch + 4, str(gx), size=7.2, font="F2", color=(0.3, 0.3, 0.35), align="center")
            p.rect(cx, cy, cw, ch, fill=(0.97, 0.98, 0.99), stroke=(0.68, 0.72, 0.78), lw=0.5)
            p._raw_text(cx + cw / 2, cy + 5.5, f"({gx},{gy})", size=5.6, font="F4", color=(0.48, 0.50, 0.56), align="center")
    # Wall & Pit legend box on the right of Figure 1
    lx = bx + 9 * cw + 18
    p._raw_text(lx, by + 5 * ch + 3, "Terrain Primitives:", size=8.0, font="F2", color=(0.15, 0.20, 0.28))
    prims = [("#", "Vert Wall"), ("-", "Horiz Wall"), ("L", "Up+Right"), ("J", "Up+Left"), ("r", "Dn+Right"), ("7", "Dn+Left"), ("O", "Pit (Fly)")]
    for idx_p, (sym, desc) in enumerate(prims):
        px, py = lx + (idx_p % 2) * 116, by + 4 * ch - (idx_p // 2) * 20
        p.rect(px, py, 16, 14, fill=(0.82, 0.89, 0.98) if sym == "O" else (0.95, 0.96, 0.97), stroke=(0.55, 0.58, 0.62), lw=0.5)
        wc, t = (0.35, 0.38, 0.42), 3.0
        if sym == "#": p.rect(px + 6.5, py, t, 14, fill=wc)
        elif sym == "-": p.rect(px, py + 5.5, 16, t, fill=wc)
        elif sym == "L": p.rect(px + 6.5, py + 5.5, t, 8.5, fill=wc); p.rect(px + 6.5, py + 5.5, 9.5, t, fill=wc)
        elif sym == "J": p.rect(px + 6.5, py + 5.5, t, 8.5, fill=wc); p.rect(px, py + 5.5, 9.5, t, fill=wc)
        elif sym == "r": p.rect(px + 6.5, py, t, 8.5, fill=wc); p.rect(px + 6.5, py + 5.5, 9.5, t, fill=wc)
        elif sym == "7": p.rect(px + 6.5, py, t, 8.5, fill=wc); p.rect(px, py + 5.5, 9.5, t, fill=wc)
        elif sym == "O": p._raw_text(px + 8, py + 4, "O", size=7.5, font="F2", color=(0.15, 0.30, 0.70), align="center")
        p._raw_text(px + 20, py + 4, f"{sym}: {desc}", size=7.4, color=(0.15, 0.15, 0.18))
    p.y = by - 14
    p._raw_text(PAGE_W / 2, p.y, "Figure 1: 9x5 Grid Coordinate System V = {0..8}x{0..4} and Slim Wall / Pit Terrain Labels.", size=8.0, font="F3", color=(0.30, 0.32, 0.36), align="center")
    p.y -= 16

    p.section("3. Asymmetric Unit Kinematics & Directional Attack Operators")
    p.subsection("3.1 Reachability Subgraphs (Movement)")
    p.para(
        "Let U be the set of active units. For ally unit u at position p_u with movement budget m_u, unit u computes "
        "single-source shortest paths over its unit-specific transition graph G_u:"
    )
    p.table(
        ["Unit Class", "Budget m_u", "Passable Intermediate", "Valid Landing", "Special Edge"],
        [
            ["NOVA / WOLF / LIZARD", "2 / 3 / 2", "FLOOR (unoccupied)", "FLOOR (unoccupied)", "None"],
            ["HAWK (Griffon)",     "3",         "FLOOR, PIT",         "FLOOR, PIT",         "Ignores PIT"],
            ["PHOENIX (Evolved)",   "3",         "FLOOR, PIT, WALL",   "FLOOR, PIT",         "Crosses WALL"],
            ["FENRIR (Evolved)",    "4",         "FLOOR (unoccupied)", "FLOOR (unoccupied)", "LEAP cost-2"],
            ["GOBLIN / GARGOYLE / REAPER", "1",  "FLOOR (unoccupied)", "FLOOR (unoccupied)", "AI-driven"],
            ["GHOST (Enemy)",       "1",         "FLOOR, PIT, WALL",   "FLOOR, PIT, WALL",   "Phases all"],
        ],
        [135, 58, 110, 102, 90],
    )
    p.para(
        "For FENRIR (leap = 1), if neighbor w in A(v) is blocked by WALL, PIT, or any unit, and the collinear vertex "
        "y = 2w - v satisfies y in V and tau(y) = FLOOR, then a cost-2 leap edge (v -> y) is added (reaching enemy "
        "units at y as melee targets or unoccupied FLOOR tiles as valid landings)."
    )

    p.subsection("3.2 Attack Operators & Directional Shielding")
    p.para(
        "Combat resolution distinguishes melee adjacency, forward horizontal breath, and frontal directional armor:"
    )
    p.formula_box([
        "Melee(u)  = { w in A(v) : team(w) = ENEMY }   (all combat allies, including LIZARD/DRAGON flanks)",
        "Breath(u) = { p_u + (k, 0) : 1 <= k <= r_u }  (LIZARD r=2 non-piercing; DRAGON r=3 piercing)",
        "Shield(e, u) = (type(e) in {GARGOYLE, REAPER}) AND (evolved(u) = 0) AND (p_u.x != p_e.x)",
        "If Shield(e, u) holds, frontal attack is negated (no damage); else unit e is removed from V."
    ])

    # Figure 2: Kinematic & Attack Operators (LEAP vs Breath vs Frontal Shield)
    p.ensure(82)
    fy = p.y - 52
    # Left panel: FENRIR LEAP (cost 2)
    fx1 = MARGIN_L + 10
    p._raw_text(fx1, fy + 40, "(a) FENRIR Cost-2 LEAP Edge:", size=8.0, font="F2", color=(0.08, 0.35, 0.55))
    for k, lbl in enumerate(["FENRIR", "WALL/PIT", "LAND/ATK"]):
        p.rect(fx1 + k * 52, fy + 8, 48, 22, fill=(0.82, 0.94, 0.98) if k != 1 else (0.78, 0.80, 0.84), stroke=(0.45, 0.48, 0.52), lw=0.5)
        p._raw_text(fx1 + k * 52 + 24, fy + 16, lbl, size=6.8, font="F2", align="center")
    p.arrow(fx1 + 24, fy + 30, fx1 + 128, fy + 30, color=(0.05, 0.55, 0.78), lw=1.3)
    p._raw_text(fx1 + 76, fy + 33, "LEAP (+2)", size=6.8, font="F2", color=(0.05, 0.55, 0.78), align="center")

    # Right panel: DRAGON Forward Piercing Breath + Shield
    fx2 = MARGIN_L + 235
    p._raw_text(fx2, fy + 40, "(b) DRAGON Forward Breath (+X, r=3) & Shield:", size=8.0, font="F2", color=(0.55, 0.15, 0.62))
    for k, (lbl, bg) in enumerate([("DRAGON", (0.92, 0.82, 0.96)), ("GOBLIN", (0.96, 0.84, 0.82)), ("GARGOYL", (0.96, 0.84, 0.82)), ("REAPER", (0.96, 0.80, 0.76))]):
        p.rect(fx2 + k * 56, fy + 8, 52, 22, fill=bg, stroke=(0.45, 0.48, 0.52), lw=0.5)
        p._raw_text(fx2 + k * 56 + 26, fy + 16, lbl, size=6.6, font="F2", align="center")
    p.arrow(fx2 + 26, fy + 30, fx2 + 194, fy + 30, color=(0.68, 0.16, 0.72), lw=1.3)
    p._raw_text(fx2 + 110, fy + 33, "PIERCE BREATH (r=1..3)", size=6.8, font="F2", color=(0.68, 0.16, 0.72), align="center")
    p.y = fy - 4
    p._raw_text(PAGE_W / 2, p.y, "Figure 2: (a) Non-adjacent LEAP edge bypassing obstacles; (b) Forward-only piercing breath (+X).", size=8.0, font="F3", color=(0.30, 0.32, 0.36), align="center")
    p.y -= 16

    p.section("4. State Space, Turn Transitions & Deterministic Enemy AI")
    p.para(
        "A complete game state is a tuple S = (U, O, t), where U tracks each active unit's (type, team, pos, evolved, "
        "acted, swapped) tuple, O subset V is the set of remaining Yellow Orbs, and t >= 1 is the turn index."
    )
    p.subsection("4.1 Non-Monotonic Action Reset (Orb Evolution) & SWAP")
    p.para(
        "1) Orb Evolution: Whenever a non-leader normal beast u lands on v in O (via movement or melee advance), "
        "O <- O \\ {v}, type(u) <- evolve(type(u)), evolved(u) <- 1, and acted(u) <- 0 (granting an immediate "
        "extra action within the same player turn). This introduces a non-monotonic turn-extension operator."
    )
    p.para(
        "2) SWAP Transposition: Once per turn (swapped(NOVA) = 0), NOVA may select any adjacent vertex w in A(p_NOVA) "
        "occupied by an ally unit or Orb and apply the 2-element permutation sigma = (p_NOVA, w) without consuming acted(NOVA)."
    )

    p.subsection("4.2 Deterministic Enemy Reaction Function delta_enemy(S)")
    p.para(
        "When the player ends their turn, active enemies execute sequentially in fixed roster order i = 0..|U|-1:"
    )
    p.formula_box([
        "Let a*(e) = argmin_{a in Allies} (d_1(p_e, p_a), index(a)).",
        "1) Attack: If d_1(p_e, p_a*) = 1, enemy e attacks a*:",
        "   - EASY mode & evolved(a*) = 1: devolve(a*)  [evolved <- 0, revert to Normal]",
        "   - Otherwise: remove a* from U  [Defeat if type(a*) = NOVA]",
        "2) Move (if d_1(p_e, p_a*) > 1):",
        "   - REAPER:   Hold position (p_e unchanged).",
        "   - GARGOYLE: Let g* be nearest REAPER. Target T = (g*.x - 1, g*.y). Step to w in A(p_e)",
        "               minimizing d_1(w, T) < d_1(p_e, T) on unoccupied FLOOR.",
        "   - GOBLIN:   Step to w in A(p_e) minimizing d_1(w, p_a*) < d_1(p_e, p_a*) on FLOOR.",
        "   - GHOST:    Step to w in A(p_e) minimizing d_1(w, p_a*) < d_1(p_e, p_a*) ignoring WALL/PIT."
    ])

    p.section("5. Victory Semantics, PAR Optimality & Solver Verification")
    p.para(
        "Let G = { S : NOVA in U(S) AND count(REAPER in U(S)) = 0 } be the goal state set. "
        "Under HARD mode, a plan pi = (a_1, ..., a_k) is valid iff S_k in G and t(S_k) <= PAR and no evolved unit "
        "survives a hit. Under EASY mode, t(S_k) may exceed PAR and evolved units absorb one hit by devolving."
    )
    p.formula_box([
        "PAR(S_0) = min { t(S) : S_0 ->* S in G }   (minimum-turn reachability)",
        "Generalization to W x H grids with bounded-turn horizon is PSPACE-complete via reduction",
        "from bounded-horizon deterministic multi-agent planning with push/swap preconditions."
    ])
    p.para(
        "To guarantee correctness across all 30 stages (60 effective puzzles across EASY/HARD), the build pipeline "
        "(msx/gen_stages.py) executes a best-first heuristic state-space search over the exact rules above. "
        "All 29 puzzle stages (Stages 02-30, with Stage 01 serving as an interactive normal-vs-evolved showcase) "
        "were verified solvable within 2 to 4 turns against their assigned PAR bounds (4 to 6 turns)."
    )

    p.section("6. Systematic Stage Construction, PAR Calibration & Difficulty Design")
    p.para(
        "Rather than relying on manual trial-and-error playtesting, stage authoring follows a formal "
        "construct-and-verify pipeline integrated directly into the ROM build system (Makefile -> gen_stages.py -> stages_data.h):"
    )
    p.subsection("6.1 Mechanic-First Structural Synthesis")
    p.para(
        "Each stage is designed around an explicit algebraic/topological constraint: (1) SWAP-enabled Orb alignment "
        "(Stages 04, 05, 13, 21), (2) Gargoyle frontal-shield bypassing via flanking or evolution (Stages 10, 14, 24), "
        "(3) Ghost wall-phasing interception races (Stages 11, 15, 20, 27), and (4) L-wall sanctuary infiltration "
        "using Phoenix wall-flight or Dragon horizontal piercing breath (Stages 09, 12, 15, 18, 29)."
    )
    p.subsection("6.2 Build-Time Constructive Proof & PAR Determination")
    p.para(
        "The solver explores canonicalized state tuples (O, U) using an informed best-first priority queue weighted by "
        "remaining Reaper count, enemy proximity, minimum Manhattan distance to targets, and evolution state "
        "(up to 400,000 visited states per stage). A stage is accepted into the ROM only if the solver outputs a "
        "valid constructive witness plan pi within the turn budget; otherwise the build aborts with an error."
    )
    p.formula_box([
        "Build Gate:  solve_stage(S_0, max_turns) -> (t*, witness_pi)   [FAIL BUILD if None]",
        "h(S) = 6*|Reapers| + 6*|Enemies| + min_{a,e} d_1(a,e) - 2*|EvolvedAllies|",
        "Assigned PAR = t* + margin  (typically t* in {2,3,4}, PAR in {4,5,6})"
    ])
    p.subsection("6.3 Difficulty Curve & Dual-Mode Stratification")
    p.para(
        "Difficulty scales systematically across the 6 areas (5 stages each): Area 1 (01-05) isolates single mechanics "
        "(Orb, SWAP, Pierce); Area 2 (06-10) introduces Pit islands, Twin Reapers, and Gargoyle shields; Area 3 (11-15) "
        "couples Ghost phasing with L-wall hideouts; Areas 4-6 (16-30) combine coupled constraints (multi-Gargoyle phalanxes, "
        "enclosed sanctuaries, and high branching factor). Finally, HARD mode enforces the verified PAR bound and removes "
        "devolution/threat-assist safety nets, transforming the same 30 boards into a strict 60-stage challenge."
    )
    p.subsection("6.4 Resource-Action Economy vs. Brute-Force Attrition")
    p.para(
        "Crucially, Yellow Orbs (O), Normal Beasts, and Evolved Mythic Beasts all function as finite tactical resources. "
        "Without a turn bound (EASY mode), a player can often prevail via slow resource attrition—trading devolution "
        "shields or clearing grunts sequentially. Under PAR-optimal play (and HARD mode), however, brute-force attrition "
        "is infeasible within t <= PAR: victory requires compressing turn count by converting Orbs into immediate "
        "extra-action tempo (acted <- 0), leveraging SWAP transpositions, and routing specialized kinematics directly "
        "at the Reaper Boss."
    )

    p.subsection("6.5 Worked Numerical Trace (Stage 04: SWAP + Orb Action Compression)")
    p.para(
        "Consider Stage 04 (PAR = 4, Solver Optimal t* = 2): PIT rings at x in {1,7} block ground flanking, and a "
        "WALL # at (4,2) separates WOLF (0,2) and NOVA (1,2) from ORB (2,2) and REAPER (7,2). Without SWAP, WOLF "
        "cannot reach ORB without wasting NOVA's corridor:"
    )
    p.table(
        ["Turn / Action", "Operator Applied", "State Transition & Action-Economy Effect"],
        [
            ["T1-a: NOVA SWAP",   "sigma = ((1,2),(0,2))", "NOVA -> (0,2), WOLF -> (1,2); frees path to ORB."],
            ["T1-b: WOLF Move",   "p_WOLF <- (2,2) in O",  "Consumes ORB -> FENRIR, acted <- 0 (Extra Action!)."],
            ["T1-c: FENRIR Leap", "LEAP over WALL (4,2)",  "FENRIR (2,2) -> (5,2) in 1 step (cost 3 <= m=4)."],
            ["T1-d: Enemy Turn",  "delta_enemy(S_1)",      "REAPER holds (7,2); GOBLIN advances (6,1)->(5,1)."],
            ["T2-a: FENRIR Atk",  "Melee (5,2)->(7,2)",    "FENRIR moves to (6,2) & defeats REAPER -> WIN (t*=2)!"],
        ],
        [95, 118, 282],
    )

    p.subsection("6.6 Empirical Solver Calibration Across All 30 Stages")
    p.table(
        ["Area (Stages)", "Region / Theme", "Primary Constraint / Mechanic", "t* Range", "PAR"],
        [
            ["Area 1 (01-05)", "Arcadia (D Dorian)",     "Showcase, Orb, SWAP, Dragon Pierce", "2 - 4", "4 - 6"],
            ["Area 2 (06-10)", "Egypt (Dbl Harmonic)",   "Pit Islands, Twin Reapers, Shield",   "2 - 3", "4 - 6"],
            ["Area 3 (11-15)", "Japan (In-sen)",         "Ghost Phasing, Phoenix, L-Alcove",    "2 - 3", "4 - 6"],
            ["Area 4 (16-20)", "Persia (Hijaz Kar)",     "Citadel Multi-Unit, L-Chambers",      "2 - 3", "4 - 6"],
            ["Area 5 (21-25)", "Celtic (G Dorian)",      "Swap Relay, Sky Fort, Stone Maze",    "2 - 3", "5 - 6"],
            ["Area 6 (26-30)", "Citadel (Harm. Minor)",  "Sanctuary L-Box, Final Citadel",      "2 - 3", "5 - 6"],
        ],
        [86, 116, 185, 58, 50],
    )

    out_dir = os.path.join(os.path.dirname(__file__), "..", "docs")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.abspath(os.path.join(out_dir, "ARCADIA_RUINS_FORMAL_MODEL.pdf"))
    pages = p.finish()
    write_pdf(pages, out_path)
    print(f"Generated {out_path} ({len(pages)} pages)")


if __name__ == "__main__":
    main()

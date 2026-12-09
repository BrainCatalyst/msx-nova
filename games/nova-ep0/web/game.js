import { MSX_PALETTE, flip16x16, toMsxSpriteBytes, formatBytes } from './msx_palette.js';
import { UNIT_SPRITES, BUST_SPRITES, WALK_SEQUENCE } from './sprites.js';
import { STAGES } from './stages.js';

const GRID_W = 9;
const GRID_H = 5;
const CELL_PX = 24;
const BOARD_X = 20; // 2.5 tiles = 20px left wall
const BOARD_Y = 44; // 18px top HUD + 26px temple back wall with pillars & torches

const EVOLVE_MAP = {
  wolf: 'fenrir',
  minotaur: 'giant',
  griffon: 'pegasus',
  basilisk: 'hydra',
};

const UNIT_STATS = {
  summoner: { move: 2, range: 0, fly: false, leap: false, knockback: 0, pierce: false, diag: false, desc: '非戦闘 / 隣接味方・オーブと位置入替(SWAP)' },
  wolf:     { move: 3, range: 1, fly: false, leap: false, knockback: 0, pierce: false, diag: false, desc: '移動3 / 高機動・一撃撃破' },
  fenrir:   { move: 4, range: 1, fly: false, leap: true,  knockback: 0, pierce: false, diag: false, desc: '移動4 / 跳躍突破（敵・穴・壁を越える）' },
  minotaur: { move: 2, range: 1, fly: false, leap: false, knockback: 1, pierce: false, diag: false, desc: '移動2 / ノックバック1マス（穴・壁激突）' },
  giant:    { move: 2, range: 1, fly: false, leap: false, knockback: 2, pierce: false, diag: false, breaksArmor: true, desc: '移動2 / 2マス吹飛ばし・重装正面破砕' },
  griffon:  { move: 3, range: 1, fly: true,  leap: false, knockback: 0, pierce: false, diag: false, desc: '移動3 / 飛行（奈落を通過・待機可）' },
  pegasus:  { move: 3, range: 1, fly: true,  leap: false, knockback: 1, pierce: false, diag: true,  desc: '移動3 / 全方向滑空・通過風圧1マス押出' },
  basilisk: { move: 2, range: 2, fly: false, leap: false, knockback: 0, pierce: false, diag: false, ranged: true, desc: '移動2 / 直線2マス遠隔ブレス' },
  hydra:    { move: 2, range: 3, fly: false, leap: false, knockback: 0, pierce: true,  diag: false, ranged: true, desc: '移動2 / 直線3マス貫通ブレス' },
  imp:      { move: 1, range: 1, fly: false, leap: false, knockback: 0, pierce: false, diag: false, desc: '敵 / 最寄り味方へ1歩接近・攻撃' },
  guardian: { move: 1, range: 1, fly: false, leap: false, knockback: 0, pierce: false, diag: false, heavy: true, desc: '重装ボス / 未進化の正面攻撃を弾く' },
};

// ============================================================
// Helper: Draw a 16x16 sprite pattern onto a 2D canvas context
// ============================================================
function drawSprite16(ctx, spriteDef, frameIdx, px, py, dir = 1, scale = 1, dim = false) {
  let rows = spriteDef.frames[frameIdx];
  if (dir < 0) rows = flip16x16(rows);
  ctx.save();
  if (dim) ctx.globalAlpha = 0.45;
  for (let y = 0; y < 16; y++) {
    const row = rows[y];
    for (let x = 0; x < 16; x++) {
      const ch = row[x];
      if (ch === '.') continue;
      let colorIdx = spriteDef.colorA;
      if (ch === '2') colorIdx = spriteDef.colorB || 15;
      if (ch === '3') colorIdx = 11;
      if (ch === '1') colorIdx = 15;
      ctx.fillStyle = MSX_PALETTE[colorIdx]?.hex || '#fff';
      ctx.fillRect(px + x * scale, py + y * scale, scale, scale);
    }
  }
  ctx.restore();
}

// ============================================================
// Main Application Controller
// ============================================================
class ArcadiaApp {
  constructor() {
    this.canvas = document.getElementById('msxScreen');
    this.ctx = this.canvas.getContext('2d');
    this.ctx.imageSmoothingEnabled = false;

    this.stageIdx = 0;
    this.undoStack = [];
    this.selectedUnitId = null;
    this.mode = 'MOVE'; // 'MOVE' | 'ATTACK' | 'SWAP'
    this.reachable = [];
    this.attackable = [];
    this.swappable = [];
    this.animatingUnit = null; // { id, fromX, fromY, toX, toY, progress }
    this.effects = []; // { x, y, text, color, timer }
    this.turnLock = false;
    this.gameStatus = 'PLAYING'; // 'PLAYING' | 'VICTORY' | 'DEFEAT'
    this.tick = 0;
    this.logLines = [];
    this.useBustIcons = true; // Default to face/bust icons for elemental beasts
    this.previewEvolve = false;

    // Lab state
    this.labSpriteId = 'summoner';
    this.labUseBust = false;
    this.labDir = 1;
    this.labPaused = false;
    this.labFrameStep = 0;
    this.labFps = 8;
    this.labZoom = 4;
    this.labEditFrame = 0;
    this.labBrush = '#';

    this.loadStage(0);
    this.initUI();
    this.initLab();
    this.startLoop();
  }

  log(msg) {
    this.logLines.unshift(msg);
    if (this.logLines.length > 6) this.logLines.pop();
    const el = document.getElementById('battleLog');
    if (el) el.innerHTML = this.logLines.map((l) => `<div>${l}</div>`).join('');
  }

  loadStage(idx) {
    this.stageIdx = idx;
    const st = STAGES[idx];
    this.map = st.map.map((r) => r.split(''));
    this.orbs = st.orbs.map((o) => ({ ...o }));
    this.units = st.units.map((u, i) => ({
      id: i + 1,
      type: u.type,
      team: u.team,
      x: u.x,
      y: u.y,
      dir: u.dir,
      evolved: false,
      acted: false,
      swappedThisTurn: false,
    }));
    this.turn = 1;
    this.maxTurns = st.maxTurns;
    this.goalType = st.goalType;
    this.goalText = st.goalText;
    this.undoStack = [];
    this.selectedUnitId = null;
    this.mode = 'MOVE';
    this.reachable = [];
    this.attackable = [];
    this.swappable = [];
    this.gameStatus = 'PLAYING';
    this.turnLock = false;
    this.logLines = [];
    this.log(`▶ ${st.name} 開始！`);
    this.log(`💡 ${st.hint}`);
    this.updateSidePanel();
  }

  cloneState() {
    return JSON.stringify({
      map: this.map,
      orbs: this.orbs,
      units: this.units,
      turn: this.turn,
      gameStatus: this.gameStatus,
    });
  }

  pushUndo() {
    this.undoStack.push(this.cloneState());
    if (this.undoStack.length > 8) this.undoStack.shift();
  }

  undo() {
    if (this.turnLock || this.undoStack.length === 0) return;
    const snap = JSON.parse(this.undoStack.pop());
    this.map = snap.map;
    this.orbs = snap.orbs;
    this.units = snap.units;
    this.turn = snap.turn;
    this.gameStatus = snap.gameStatus;
    this.selectedUnitId = null;
    this.reachable = [];
    this.attackable = [];
    this.swappable = [];
    this.log('↩ 1手戻しました (UNDO)');
    this.updateSidePanel();
  }

  getUnitAt(x, y) {
    return this.units.find((u) => u.x === x && u.y === y);
  }

  getOrbAt(x, y) {
    return this.orbs.find((o) => o.x === x && o.y === y);
  }

  inBounds(x, y) {
    return x >= 0 && x < GRID_W && y >= 0 && y < GRID_H;
  }

  computeActions(unit) {
    this.reachable = [];
    this.attackable = [];
    this.swappable = [];
    if (!unit || unit.team !== 'ally' || unit.acted) return;

    const stats = UNIT_STATS[unit.type];
    // BFS for movement
    const visited = new Map();
    const queue = [{ x: unit.x, y: unit.y, dist: 0 }];
    visited.set(`${unit.x},${unit.y}`, 0);

    const dirs = stats.diag
      ? [[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]
      : [[1,0],[-1,0],[0,1],[0,-1]];

    while (queue.length > 0) {
      const cur = queue.shift();
      if (cur.dist >= stats.move) continue;
      for (const [dx, dy] of dirs) {
        const nx = cur.x + dx;
        const ny = cur.y + dy;
        if (!this.inBounds(nx, ny)) continue;
        const tile = this.map[ny][nx];
        const occupant = this.getUnitAt(nx, ny);

        // Fenrir leap: can jump over 1 obstacle/pit/unit if landing tile is valid
        if (stats.leap && (tile === '#' || tile === 'O' || occupant)) {
          const lx = nx + dx;
          const ly = ny + dy;
          if (this.inBounds(lx, ly) && cur.dist + 2 <= stats.move) {
            const lTile = this.map[ly][lx];
            const lOcc = this.getUnitAt(lx, ly);
            if (lTile !== '#' && lTile !== 'O' && (!lOcc || lOcc.team === 'enemy')) {
              if (lOcc && lOcc.team === 'enemy') {
                if (!this.attackable.some((a) => a.x === lx && a.y === ly)) {
                  this.attackable.push({ x: lx, y: ly, dx, dy });
                }
              } else if (!visited.has(`${lx},${ly}`)) {
                visited.set(`${lx},${ly}`, cur.dist + 2);
                this.reachable.push({ x: lx, y: ly });
                queue.push({ x: lx, y: ly, dist: cur.dist + 2 });
              }
            }
          }
          continue;
        }

        if (tile === '#') continue;
        if (tile === 'O' && !stats.fly) continue;

        if (occupant) {
          if (occupant.team === 'enemy' && stats.range === 1 && !stats.ranged) {
            if (!this.attackable.some((a) => a.x === nx && a.y === ny)) {
              this.attackable.push({ x: nx, y: ny, dx, dy });
            }
          }
          continue;
        }

        const key = `${nx},${ny}`;
        if (!visited.has(key)) {
          visited.set(key, cur.dist + 1);
          this.reachable.push({ x: nx, y: ny });
          queue.push({ x: nx, y: ny, dist: cur.dist + 1 });
        }
      }
    }

    // Ranged breath (Basilisk / Hydra) from current position
    if (stats.ranged) {
      for (const [dx, dy] of [[1,0],[-1,0],[0,1],[0,-1]]) {
        for (let r = 1; r <= stats.range; r++) {
          const tx = unit.x + dx * r;
          const ty = unit.y + dy * r;
          if (!this.inBounds(tx, ty)) break;
          if (this.map[ty][tx] === '#') break;
          const occ = this.getUnitAt(tx, ty);
          if (occ && occ.team === 'enemy') {
            this.attackable.push({ x: tx, y: ty, dx, dy });
            if (!stats.pierce) break;
          }
        }
      }
    }

    // Summoner SWAP targets
    if (unit.type === 'summoner' && !unit.swappedThisTurn) {
      for (const [dx, dy] of [[1,0],[-1,0],[0,1],[0,-1]]) {
        const sx = unit.x + dx;
        const sy = unit.y + dy;
        if (!this.inBounds(sx, sy)) continue;
        const occ = this.getUnitAt(sx, sy);
        const orb = this.getOrbAt(sx, sy);
        if ((occ && occ.team === 'ally') || (!occ && orb)) {
          this.swappable.push({ x: sx, y: sy });
        }
      }
    }
  }

  addEffect(x, y, text, color = '#FFFFFF') {
    this.effects.push({ x, y, text, color, timer: 36 });
  }

  executeAttack(attacker, tx, ty, dx, dy) {
    const stats = UNIT_STATS[attacker.type];

    // Hydra piercing breath: hits all enemies on the line!
    if (stats.ranged && stats.pierce) {
      const hitList = [];
      for (let r = 1; r <= stats.range; r++) {
        const cx = attacker.x + dx * r;
        const cy = attacker.y + dy * r;
        if (!this.inBounds(cx, cy) || this.map[cy][cx] === '#') break;
        const t = this.getUnitAt(cx, cy);
        if (t && t.team === 'enemy') hitList.push(t);
      }
      for (const target of hitList) {
        this.defeatUnit(target, '貫通ブレス！');
      }
      attacker.acted = true;
      return;
    }

    const target = this.getUnitAt(tx, ty);
    if (!target) return;

    // Check Heavy Armor (Guardian)
    const targetStats = UNIT_STATS[target.type];
    const isFrontal = (dx !== 0 && Math.sign(dx) === -target.dir);
    if (targetStats.heavy && !attacker.evolved && !stats.breaksArmor && isFrontal && stats.knockback === 0) {
      this.addEffect(tx, ty, 'GUARD!', '#E6CE80');
      this.log('🛡 重装守護者は未進化の正面攻撃を弾いた！');
      attacker.acted = true;
      return;
    }

    // Knockback handling
    if (stats.knockback > 0) {
      const kdx = Math.sign(tx - attacker.x);
      const kdy = Math.sign(ty - attacker.y);
      let curX = tx;
      let curY = ty;
      let knockedOut = false;

      for (let step = 0; step < stats.knockback; step++) {
        const nx = curX + kdx;
        const ny = curY + kdy;
        if (!this.inBounds(nx, ny) || this.map[ny][nx] === '#') {
          this.defeatUnit(target, '壁激突！');
          knockedOut = true;
          break;
        }
        if (this.map[ny][nx] === 'O') {
          this.defeatUnit(target, '奈落落下！');
          knockedOut = true;
          break;
        }
        const other = this.getUnitAt(nx, ny);
        if (other && other.id !== target.id) {
          this.defeatUnit(target, '激突！');
          this.defeatUnit(other, '連鎖撃破！');
          knockedOut = true;
          break;
        }
        curX = nx;
        curY = ny;
      }

      if (!knockedOut) {
        target.x = curX;
        target.y = curY;
        this.addEffect(curX, curY, 'PUSH!', '#FC5554');
        this.log(`💥 ${UNIT_SPRITES[target.type].shortName} を弾き飛ばした！`);
        // If Guardian was hit from flank/back or by Flame Giant, defeat it too!
        if (!targetStats.heavy || attacker.evolved || stats.breaksArmor || !isFrontal) {
          this.defeatUnit(target, '撃破！');
        }
      }
      attacker.acted = true;
      return;
    }

    // Standard one-hit defeat
    this.defeatUnit(target, '撃破！');
    // Melee attackers advance into the defeated tile (except ranged)
    if (!stats.ranged && this.map[ty][tx] !== 'O') {
      attacker.x = tx;
      attacker.y = ty;
    }
    attacker.acted = true;
  }

  defeatUnit(unit, reason = '撃破！') {
    this.units = this.units.filter((u) => u.id !== unit.id);
    this.addEffect(unit.x, unit.y, 'BOOM!', '#FF7978');
    this.log(`⚔ ${UNIT_SPRITES[unit.type].shortName} ${reason}`);
  }

  checkOrbEvolution(unit) {
    if (unit.type === 'summoner' || unit.evolved) return false;
    const orbIdx = this.orbs.findIndex((o) => o.x === unit.x && o.y === unit.y);
    if (orbIdx !== -1 && EVOLVE_MAP[unit.type]) {
      this.orbs.splice(orbIdx, 1);
      unit.type = EVOLVE_MAP[unit.type];
      unit.evolved = true;
      unit.acted = false; // Instant extra action!
      this.addEffect(unit.x, unit.y, 'EVOLVE!', '#42EBF5');
      this.log(`✨ オーブ吸収！ ${UNIT_SPRITES[unit.type].name} に進化＆即時再行動！`);
      return true;
    }
    return false;
  }

  checkVictoryDefeat() {
    if (this.gameStatus !== 'PLAYING') return;
    const summoner = this.units.find((u) => u.type === 'summoner');
    if (!summoner) {
      this.gameStatus = 'DEFEAT';
      this.log('💀 主人公が倒れた… 敗北');
      return;
    }

    const enemies = this.units.filter((u) => u.team === 'enemy');
    const guardians = enemies.filter((u) => u.type === 'guardian');

    if (this.goalType === 'DEFEAT_GUARDIAN' && guardians.length === 0) {
      this.gameStatus = 'VICTORY';
      this.log('🏆 封印の守護者を撃破！ ステージクリア！');
      return;
    }
    if (this.goalType === 'DEFEAT_ALL' && enemies.length === 0) {
      this.gameStatus = 'VICTORY';
      this.log('🏆 敵軍を全滅させた！ ステージクリア！');
      return;
    }
  }

  handleBoardClick(gx, gy) {
    if (this.turnLock || this.gameStatus !== 'PLAYING') return;
    if (!this.inBounds(gx, gy)) return;

    const selected = this.units.find((u) => u.id === this.selectedUnitId);

    // 1. If in SWAP mode and clicked swappable
    if (selected && this.mode === 'SWAP' && this.swappable.some((s) => s.x === gx && s.y === gy)) {
      this.pushUndo();
      const targetUnit = this.getUnitAt(gx, gy);
      const targetOrb = this.getOrbAt(gx, gy);
      if (targetUnit) {
        const ox = selected.x, oy = selected.y;
        selected.x = targetUnit.x;
        selected.y = targetUnit.y;
        targetUnit.x = ox;
        targetUnit.y = oy;
        this.log(`🔄 ${UNIT_SPRITES[targetUnit.type].shortName} と位置を入れ替えた！`);
      } else if (targetOrb) {
        const ox = selected.x, oy = selected.y;
        selected.x = targetOrb.x;
        selected.y = targetOrb.y;
        targetOrb.x = ox;
        targetOrb.y = oy;
        this.log('🔄 進化のオーブと位置を入れ替えた！');
      }
      selected.swappedThisTurn = true;
      this.addEffect(selected.x, selected.y, 'SWAP!', '#5EDC78');
      this.mode = 'MOVE';
      this.computeActions(selected);
      this.updateSidePanel();
      return;
    }

    // 2. Attackable tile clicked
    const atk = this.attackable.find((a) => a.x === gx && a.y === gy);
    if (selected && atk) {
      this.pushUndo();
      if (gx !== selected.x) selected.dir = gx > selected.x ? 1 : -1;
      this.executeAttack(selected, gx, gy, atk.dx, atk.dy);
      this.checkOrbEvolution(selected);
      this.checkVictoryDefeat();
      if (!selected.acted && this.gameStatus === 'PLAYING') {
        this.computeActions(selected);
      } else {
        this.selectedUnitId = null;
        this.reachable = [];
        this.attackable = [];
        this.swappable = [];
      }
      this.updateSidePanel();
      this.autoCheckEndTurn();
      return;
    }

    // 3. Reachable tile clicked (Move)
    if (selected && this.reachable.some((r) => r.x === gx && r.y === gy)) {
      this.pushUndo();
      if (gx !== selected.x) selected.dir = gx > selected.x ? 1 : -1;

      // Pegasus wind push on adjacent/passed enemies
      const stats = UNIT_STATS[selected.type];
      const oldX = selected.x, oldY = selected.y;
      selected.x = gx;
      selected.y = gy;

      if (stats.diag && selected.type === 'pegasus') {
        // Push any adjacent enemy at destination by 1 away
        for (const [dx, dy] of [[1,0],[-1,0],[0,1],[0,-1]]) {
          const adj = this.getUnitAt(gx + dx, gy + dy);
          if (adj && adj.team === 'enemy') {
            const px = adj.x + dx;
            const py = adj.y + dy;
            if (!this.inBounds(px, py) || this.map[py][px] === '#' || this.map[py][px] === 'O') {
              this.defeatUnit(adj, '滑空風圧！');
            } else if (!this.getUnitAt(px, py)) {
              adj.x = px; adj.y = py;
              this.addEffect(px, py, 'WIND!', '#E6CE80');
            }
          }
        }
      }

      const evolved = this.checkOrbEvolution(selected);
      if (!evolved) {
        // Allow Summoner to still swap after moving if not swapped yet, otherwise mark acted
        if (selected.type === 'summoner' && !selected.swappedThisTurn) {
          selected.acted = true; // Move done; player can still click Summoner? Let's keep Summoner simple: acted=true unless evolved
        }
        selected.acted = true;
      }

      this.checkVictoryDefeat();
      if (!selected.acted && this.gameStatus === 'PLAYING') {
        this.computeActions(selected);
      } else {
        this.selectedUnitId = null;
        this.reachable = [];
        this.attackable = [];
        this.swappable = [];
      }
      this.updateSidePanel();
      this.autoCheckEndTurn();
      return;
    }

    // 4. Select an ally unit
    const clicked = this.getUnitAt(gx, gy);
    if (clicked && clicked.team === 'ally' && !clicked.acted) {
      this.selectedUnitId = clicked.id;
      this.mode = 'MOVE';
      this.computeActions(clicked);
      this.updateSidePanel();
      return;
    }

    // Deselect
    this.selectedUnitId = null;
    this.reachable = [];
    this.attackable = [];
    this.swappable = [];
    this.updateSidePanel();
  }

  autoCheckEndTurn() {
    if (this.gameStatus !== 'PLAYING') return;
    const anyReady = this.units.some((u) => u.team === 'ally' && !u.acted);
    if (!anyReady) {
      setTimeout(() => this.endPlayerTurn(), 300);
    }
  }

  endPlayerTurn() {
    if (this.turnLock || this.gameStatus !== 'PLAYING') return;
    this.turnLock = true;
    this.selectedUnitId = null;
    this.reachable = [];
    this.attackable = [];
    this.swappable = [];

    // Deterministic Enemy AI: sorted by X asc, then Y asc
    const enemies = this.units
      .filter((u) => u.team === 'enemy')
      .sort((a, b) => (a.x - b.x) || (a.y - b.y));

    let delay = 0;
    for (const enemy of enemies) {
      setTimeout(() => {
        if (this.gameStatus !== 'PLAYING') return;
        if (!this.units.includes(enemy)) return;
        this.runEnemyAI(enemy);
        this.checkVictoryDefeat();
        this.updateSidePanel();
      }, delay);
      delay += 260;
    }

    setTimeout(() => {
      if (this.gameStatus === 'PLAYING') {
        this.turn += 1;
        if (this.turn > this.maxTurns) {
          this.gameStatus = 'DEFEAT';
          this.log('⌛ 規定ターン超過… 敗北');
        } else {
          for (const u of this.units) {
            u.acted = false;
            u.swappedThisTurn = false;
          }
          this.log(`--- TURN ${this.turn}/${this.maxTurns} ---`);
        }
      }
      this.turnLock = false;
      this.updateSidePanel();
    }, delay + 120);
  }

  runEnemyAI(enemy) {
    const allies = this.units.filter((u) => u.team === 'ally');
    if (allies.length === 0) return;

    // 1. Check if already adjacent to any ally -> attack (prefer Summoner)
    const adjAllies = allies.filter((a) => Math.abs(a.x - enemy.x) + Math.abs(a.y - enemy.y) === 1);
    if (adjAllies.length > 0) {
      adjAllies.sort((a, b) => (a.type === 'summoner' ? -1 : 1));
      const target = adjAllies[0];
      if (target.x !== enemy.x) enemy.dir = target.x > enemy.x ? 1 : -1;
      this.defeatUnit(target, 'が敵の攻撃で倒れた！');
      return;
    }

    // 2. Move 1 step toward nearest ally (Manhattan distance)
    let bestTarget = allies[0];
    let bestDist = Infinity;
    for (const a of allies) {
      const d = Math.abs(a.x - enemy.x) + Math.abs(a.y - enemy.y);
      if (d < bestDist || (d === bestDist && a.type === 'summoner')) {
        bestDist = d;
        bestTarget = a;
      }
    }

    const candidates = [[1,0],[-1,0],[0,1],[0,-1]]
      .map(([dx, dy]) => ({ x: enemy.x + dx, y: enemy.y + dy }))
      .filter((p) =>
        this.inBounds(p.x, p.y) &&
        this.map[p.y][p.x] !== '#' &&
        this.map[p.y][p.x] !== 'O' &&
        !this.getUnitAt(p.x, p.y)
      );

    if (candidates.length > 0) {
      candidates.sort((a, b) => {
        const da = Math.abs(a.x - bestTarget.x) + Math.abs(a.y - bestTarget.y);
        const db = Math.abs(b.x - bestTarget.x) + Math.abs(b.y - bestTarget.y);
        return da - db;
      });
      const next = candidates[0];
      if (next.x !== enemy.x) enemy.dir = next.x > enemy.x ? 1 : -1;
      enemy.x = next.x;
      enemy.y = next.y;
    }
  }

  // ============================================================
  // MSX1 256x192 Renderer (Temple Arena + Classic White-Box HUD)
  // ============================================================
  drawMsxBox(ctx, x, y, w, h) {
    ctx.fillStyle = MSX_PALETTE[1].hex;
    ctx.fillRect(x, y, w, h);
    ctx.strokeStyle = MSX_PALETTE[15].hex;
    ctx.lineWidth = 1;
    ctx.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1);
  }

  renderGame() {
    const ctx = this.ctx;
    // Background Black (Color 1)
    ctx.fillStyle = MSX_PALETTE[1].hex;
    ctx.fillRect(0, 0, 256, 192);

    // --------------------------------------------------------
    // 1. Top HUD (Y = 0..17) - Classic MSX white-bordered boxes
    // --------------------------------------------------------
    this.drawMsxBox(ctx, 2, 1, 66, 16);
    this.drawMsxBox(ctx, 70, 1, 116, 16);
    this.drawMsxBox(ctx, 188, 1, 66, 16);

    ctx.font = 'bold 8px monospace';
    ctx.fillStyle = MSX_PALETTE[15].hex;
    ctx.fillText(`STAGE 0${this.stageIdx + 1}`, 8, 12);

    ctx.fillStyle = this.turnLock ? MSX_PALETTE[8].hex : MSX_PALETTE[7].hex;
    ctx.fillText(this.turnLock ? 'ENEMY PHASE' : 'PLAYER PHASE', 84, 12);

    ctx.fillStyle = MSX_PALETTE[11].hex;
    ctx.fillText(`TURN ${String(this.turn).padStart(2, '0')}/${String(this.maxTurns).padStart(2, '0')}`, 194, 12);

    // --------------------------------------------------------
    // 2. Temple Back Wall, Pillars, Doorway & Flickering Torches (Y = 18..43)
    // --------------------------------------------------------
    // Stone brick wall base
    ctx.fillStyle = '#2B2D38';
    ctx.fillRect(0, 18, 256, 26);
    // Brick horizontal mortar lines
    ctx.fillStyle = MSX_PALETTE[1].hex;
    for (let by = 22; by < 44; by += 6) {
      ctx.fillRect(0, by, 256, 1);
    }
    // Brick vertical mortar & highlights
    for (let bx = 0; bx < 256; bx += 16) {
      ctx.fillStyle = '#3C3F4E';
      ctx.fillRect(bx + 1, 19, 14, 3);
      ctx.fillRect(bx + 9, 25, 14, 3);
      ctx.fillStyle = MSX_PALETTE[1].hex;
      ctx.fillRect(bx, 18, 1, 6);
      ctx.fillRect(bx + 8, 24, 1, 6);
    }

    // Central Dark Temple Doorway (X = 114..141)
    ctx.fillStyle = '#181A24';
    ctx.fillRect(112, 20, 32, 24);
    ctx.fillStyle = MSX_PALETTE[14].hex;
    ctx.fillRect(112, 20, 32, 2);
    ctx.fillStyle = MSX_PALETTE[1].hex;
    ctx.fillRect(116, 23, 24, 21);

    // 4 Temple Pillars along back wall
    const pillarXs = [22, 82, 160, 220];
    for (const px of pillarXs) {
      ctx.fillStyle = '#3C3F4E';
      ctx.fillRect(px, 19, 12, 25);
      ctx.fillStyle = MSX_PALETTE[14].hex;
      ctx.fillRect(px + 2, 20, 2, 23);
      ctx.fillRect(px - 1, 19, 14, 3);
      ctx.fillRect(px - 1, 41, 14, 3);
      ctx.fillStyle = MSX_PALETTE[1].hex;
      ctx.fillRect(px + 10, 20, 2, 23);
    }

    // Flickering Torches (X = 56, 100, 148, 196)
    const flameFrame = Math.floor(this.tick / 6) % 2;
    for (const tx of [56, 100, 148, 196]) {
      ctx.fillStyle = MSX_PALETTE[6].hex; // wooden bracket
      ctx.fillRect(tx, 31, 3, 6);
      // flame
      ctx.fillStyle = MSX_PALETTE[8].hex;
      ctx.fillRect(tx - 1, 26 - flameFrame, 5, 5);
      ctx.fillStyle = MSX_PALETTE[11].hex;
      ctx.fillRect(tx, 27 - flameFrame, 3, 3);
      ctx.fillStyle = MSX_PALETTE[15].hex;
      ctx.fillRect(tx + 1, 28, 1, 2);
    }

    // Green temple vines/moss on wall
    ctx.fillStyle = MSX_PALETTE[2].hex;
    ctx.fillRect(38, 22, 4, 6);
    ctx.fillRect(42, 24, 3, 7);
    ctx.fillRect(178, 21, 5, 5);

    // --------------------------------------------------------
    // 3. Left & Right Temple Side Walls (X = 0..19, 236..255)
    // --------------------------------------------------------
    ctx.fillStyle = '#252834';
    ctx.fillRect(0, 44, 20, 120);
    ctx.fillRect(236, 44, 20, 120);
    for (let y = 44; y < 164; y += 12) {
      ctx.fillStyle = '#3C3F4E';
      ctx.fillRect(2, y + 1, 15, 9);
      ctx.fillRect(239, y + 1, 15, 9);
      ctx.fillStyle = MSX_PALETTE[1].hex;
      ctx.fillRect(0, y, 20, 1);
      ctx.fillRect(236, y, 20, 1);
      // Moss accent
      if (y % 24 === 20) {
        ctx.fillStyle = MSX_PALETTE[12].hex;
        ctx.fillRect(4, y + 3, 4, 3);
        ctx.fillRect(244, y + 4, 5, 3);
      }
    }

    // --------------------------------------------------------
    // 4. 9x5 Stone Arena Grid (24x24 per cell, warm temple stone)
    // --------------------------------------------------------
    for (let gy = 0; gy < GRID_H; gy++) {
      for (let gx = 0; gx < GRID_W; gx++) {
        const px = BOARD_X + gx * CELL_PX;
        const py = BOARD_Y + gy * CELL_PX;
        const tile = this.map[gy][gx];

        if (tile === '#') {
          // Temple Stone Pillar/Block
          ctx.fillStyle = '#3C3F4E';
          ctx.fillRect(px, py, CELL_PX, CELL_PX);
          ctx.fillStyle = MSX_PALETTE[14].hex;
          ctx.fillRect(px + 2, py + 2, CELL_PX - 4, 5);
          ctx.fillStyle = MSX_PALETTE[1].hex;
          ctx.strokeRect(px + 0.5, py + 0.5, CELL_PX - 1, CELL_PX - 1);
        } else if (tile === 'O') {
          // Pit / Abyss (dark chasm with stone rim)
          ctx.fillStyle = MSX_PALETTE[1].hex;
          ctx.fillRect(px, py, CELL_PX, CELL_PX);
          ctx.fillStyle = '#141626';
          ctx.fillRect(px + 2, py + 2, CELL_PX - 4, CELL_PX - 4);
          ctx.fillStyle = '#3C3F4E';
          ctx.fillRect(px, py, CELL_PX, 2); // top stone lip
        } else {
          // Warm Olive-Gray Temple Stone Tile (like mockup, MSX1-friendly)
          const checker = (gx + gy) % 2 === 0;
          ctx.fillStyle = checker ? '#5E5B4B' : '#535042';
          ctx.fillRect(px, py, CELL_PX, CELL_PX);
          // 1px dark mortar border
          ctx.fillStyle = MSX_PALETTE[1].hex;
          ctx.fillRect(px, py, CELL_PX, 1);
          ctx.fillRect(px, py, 1, CELL_PX);
          // Subtle top-left stone bevel
          ctx.fillStyle = '#75715E';
          ctx.fillRect(px + 1, py + 1, CELL_PX - 2, 1);
          ctx.fillRect(px + 1, py + 1, 1, CELL_PX - 2);
          // Occasional crack detail
          if ((gx * 3 + gy * 7) % 5 === 0) {
            ctx.fillStyle = '#3B392E';
            ctx.fillRect(px + 15, py + 16, 4, 1);
            ctx.fillRect(px + 18, py + 17, 2, 1);
          }
        }

        // Action Highlights
        if (this.reachable.some((r) => r.x === gx && r.y === gy)) {
          ctx.fillStyle = 'rgba(66, 235, 245, 0.28)';
          ctx.fillRect(px + 1, py + 1, CELL_PX - 2, CELL_PX - 2);
          ctx.strokeStyle = MSX_PALETTE[7].hex;
          ctx.strokeRect(px + 1.5, py + 1.5, CELL_PX - 3, CELL_PX - 3);
        }
        if (this.attackable.some((a) => a.x === gx && a.y === gy)) {
          ctx.fillStyle = 'rgba(252, 85, 84, 0.35)';
          ctx.fillRect(px + 1, py + 1, CELL_PX - 2, CELL_PX - 2);
          ctx.strokeStyle = MSX_PALETTE[8].hex;
          ctx.strokeRect(px + 1.5, py + 1.5, CELL_PX - 3, CELL_PX - 3);
        }
        if (this.swappable.some((s) => s.x === gx && s.y === gy) && this.mode === 'SWAP') {
          ctx.fillStyle = 'rgba(94, 220, 120, 0.35)';
          ctx.fillRect(px + 1, py + 1, CELL_PX - 2, CELL_PX - 2);
          ctx.strokeStyle = MSX_PALETTE[3].hex;
          ctx.strokeRect(px + 1.5, py + 1.5, CELL_PX - 3, CELL_PX - 3);
        }
      }
    }

    // --------------------------------------------------------
    // 5. Evolution Orbs (glowing pixel orb like mockup)
    // --------------------------------------------------------
    const blink = Math.floor(this.tick / 12) % 2 === 0;
    for (const orb of this.orbs) {
      const ox = BOARD_X + orb.x * CELL_PX + 7;
      const oy = BOARD_Y + orb.y * CELL_PX + 7;
      // Outer ring
      ctx.fillStyle = MSX_PALETTE[1].hex;
      ctx.fillRect(ox + 2, oy, 6, 10);
      ctx.fillRect(ox, oy + 2, 10, 6);
      // Green/Cyan aura
      ctx.fillStyle = blink ? MSX_PALETTE[3].hex : MSX_PALETTE[7].hex;
      ctx.fillRect(ox + 2, oy + 1, 6, 8);
      ctx.fillRect(ox + 1, oy + 2, 8, 6);
      // Magenta core + white highlight
      ctx.fillStyle = MSX_PALETTE[13].hex;
      ctx.fillRect(ox + 3, oy + 3, 4, 4);
      ctx.fillStyle = MSX_PALETTE[15].hex;
      ctx.fillRect(ox + 2, oy + 2, 2, 2);
    }

    // --------------------------------------------------------
    // 6. Units (16x16 centered in 24x24 cell -> +4px offset)
    // --------------------------------------------------------
    const walkFrame = WALK_SEQUENCE[Math.floor(this.tick / 8) % 4];
    for (const u of this.units) {
      const px = BOARD_X + u.x * CELL_PX + 4;
      const py = BOARD_Y + u.y * CELL_PX + 4;
      const isSelected = u.id === this.selectedUnitId;
      const displayType = (this.previewEvolve && EVOLVE_MAP[u.type]) ? EVOLVE_MAP[u.type] : u.type;
      const isEvolvedDisplay = u.evolved || (this.previewEvolve && !!EVOLVE_MAP[u.type]);
      const useBust = this.useBustIcons && BUST_SPRITES[displayType];
      const spr = useBust ? BUST_SPRITES[displayType] : UNIT_SPRITES[displayType];
      const frame = useBust ? 0 : (isSelected ? walkFrame : 0);
      const drawDir = useBust ? 1 : u.dir;
      drawSprite16(ctx, spr, frame, px, py, drawDir, 1, u.acted);

      if (isSelected) {
        ctx.strokeStyle = MSX_PALETTE[15].hex;
        ctx.strokeRect(px - 2.5, py - 2.5, 21, 21);
      }
      if (isEvolvedDisplay) {
        ctx.fillStyle = MSX_PALETTE[3].hex; // Lt Green badge for Green Army
        ctx.fillRect(px + 13, py - 2, 3, 3);
      }
    }

    // Floating Effects
    for (let i = this.effects.length - 1; i >= 0; i--) {
      const ef = this.effects[i];
      const ex = BOARD_X + ef.x * CELL_PX + 2;
      const ey = BOARD_Y + ef.y * CELL_PX + (ef.timer / 3) - 6;
      ctx.fillStyle = ef.color;
      ctx.font = 'bold 7px monospace';
      ctx.fillText(ef.text, ex, ey);
      ef.timer--;
      if (ef.timer <= 0) this.effects.splice(i, 1);
    }

    // --------------------------------------------------------
    // 7. Bottom HUD (Y = 164..191) - Classic MSX 3-panel layout
    // --------------------------------------------------------
    this.drawMsxBox(ctx, 2, 165, 114, 26);
    this.drawMsxBox(ctx, 118, 165, 64, 26);
    this.drawMsxBox(ctx, 184, 165, 70, 26);

    const sel = this.units.find((u) => u.id === this.selectedUnitId);
    if (sel) {
      const spr = UNIT_SPRITES[sel.type];
      drawSprite16(ctx, spr, 0, 5, 170, 1, 1, false);
      ctx.fillStyle = MSX_PALETTE[15].hex;
      ctx.font = 'bold 8px monospace';
      ctx.fillText(spr.shortName, 24, 176);
      ctx.fillStyle = sel.evolved ? MSX_PALETTE[11].hex : MSX_PALETTE[7].hex;
      ctx.font = '7px monospace';
      ctx.fillText(sel.evolved ? 'EVOLVED' : 'NORMAL', 24, 186);
    } else {
      drawSprite16(ctx, UNIT_SPRITES.summoner, 0, 5, 170, 1, 1, false);
      ctx.fillStyle = MSX_PALETTE[15].hex;
      ctx.font = 'bold 8px monospace';
      ctx.fillText('NORA', 24, 176);
      ctx.fillStyle = MSX_PALETTE[14].hex;
      ctx.font = '7px monospace';
      ctx.fillText('SELECT UNIT', 24, 186);
    }

    // Center Command List
    ctx.font = '7px monospace';
    ctx.fillStyle = this.mode === 'MOVE' ? MSX_PALETTE[11].hex : MSX_PALETTE[15].hex;
    ctx.fillText(`${this.mode === 'MOVE' ? '▶' : ' '}MOVE`, 122, 175);
    ctx.fillStyle = this.mode === 'SWAP' ? MSX_PALETTE[3].hex : MSX_PALETTE[15].hex;
    ctx.fillText(`${this.mode === 'SWAP' ? '▶' : ' '}SWAP`, 122, 185);
    ctx.fillStyle = MSX_PALETTE[14].hex;
    ctx.fillText('WAIT', 156, 175);
    ctx.fillText('END', 156, 185);

    // Right Goal & Undo Panel
    ctx.fillStyle = MSX_PALETTE[7].hex;
    ctx.font = '7px monospace';
    ctx.fillText(this.goalText.slice(0, 11), 189, 175);
    ctx.fillStyle = MSX_PALETTE[11].hex;
    ctx.fillText(`UNDO:${this.undoStack.length}/8`, 189, 185);

    // Victory / Defeat Overlay
    if (this.gameStatus !== 'PLAYING') {
      this.drawMsxBox(ctx, 28, 72, 200, 48);
      ctx.fillStyle = this.gameStatus === 'VICTORY' ? MSX_PALETTE[11].hex : MSX_PALETTE[8].hex;
      ctx.font = 'bold 12px monospace';
      ctx.fillText(this.gameStatus === 'VICTORY' ? 'STAGE CLEAR!' : 'GAME OVER', 78, 94);
      ctx.fillStyle = MSX_PALETTE[15].hex;
      ctx.font = '7px monospace';
      ctx.fillText('USE SIDEBAR TO RETRY OR NEXT STAGE', 46, 108);
    }
  }

  // ============================================================
  // UI & Sprite Lab Wiring
  // ============================================================
  initUI() {
    this.canvas.addEventListener('click', (e) => {
      const rect = this.canvas.getBoundingClientRect();
      const scaleX = 256 / rect.width;
      const scaleY = 192 / rect.height;
      const mx = (e.clientX - rect.left) * scaleX;
      const my = (e.clientY - rect.top) * scaleY;
      const gx = Math.floor((mx - BOARD_X) / CELL_PX);
      const gy = Math.floor((my - BOARD_Y) / CELL_PX);
      this.handleBoardClick(gx, gy);
    });

    const stageSel = document.getElementById('stageSelect');
    STAGES.forEach((s, i) => {
      const opt = document.createElement('option');
      opt.value = i;
      opt.textContent = s.name;
      stageSel.appendChild(opt);
    });
    stageSel.addEventListener('change', () => this.loadStage(Number(stageSel.value)));

    const btnPieceStyle = document.getElementById('btnPieceStyle');
    btnPieceStyle.addEventListener('click', () => {
      this.useBustIcons = !this.useBustIcons;
      btnPieceStyle.textContent = this.useBustIcons
        ? '🎭 駒: 顔アイコン'
        : '🐾 駒: 全身ポーズ';
      btnPieceStyle.classList.toggle('active-cmd', this.useBustIcons);
    });

    const btnPreviewEvolve = document.getElementById('btnPreviewEvolve');
    btnPreviewEvolve.addEventListener('click', () => {
      this.previewEvolve = !this.previewEvolve;
      btnPreviewEvolve.textContent = this.previewEvolve
        ? '✨ 進化表示: ON'
        : '✨ 進化表示テスト';
      btnPreviewEvolve.classList.toggle('active-cmd', this.previewEvolve);
    });

    document.getElementById('btnUndo').addEventListener('click', () => this.undo());
    document.getElementById('btnReset').addEventListener('click', () => this.loadStage(this.stageIdx));
    document.getElementById('btnEndTurn').addEventListener('click', () => this.endPlayerTurn());
    document.getElementById('btnSwap').addEventListener('click', () => {
      const sel = this.units.find((u) => u.id === this.selectedUnitId);
      if (sel && sel.type === 'summoner' && !sel.swappedThisTurn) {
        this.mode = this.mode === 'SWAP' ? 'MOVE' : 'SWAP';
        this.computeActions(sel);
        this.updateSidePanel();
      }
    });
    document.getElementById('btnWait').addEventListener('click', () => {
      const sel = this.units.find((u) => u.id === this.selectedUnitId);
      if (sel && !sel.acted) {
        this.pushUndo();
        sel.acted = true;
        this.selectedUnitId = null;
        this.reachable = [];
        this.attackable = [];
        this.swappable = [];
        this.updateSidePanel();
        this.autoCheckEndTurn();
      }
    });

    // Tab switching
    document.querySelectorAll('.tab-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
        document.querySelectorAll('.tab-panel').forEach((p) => p.classList.remove('active'));
        btn.classList.add('active');
        document.getElementById(btn.dataset.target).classList.add('active');
      });
    });
  }

  updateSidePanel() {
    const sel = this.units.find((u) => u.id === this.selectedUnitId);
    const btnSwap = document.getElementById('btnSwap');
    const btnWait = document.getElementById('btnWait');
    const btnUndo = document.getElementById('btnUndo');
    btnUndo.disabled = this.undoStack.length === 0 || this.turnLock;
    btnWait.disabled = !sel || sel.acted;
    btnSwap.disabled = !(sel && sel.type === 'summoner' && !sel.swappedThisTurn && this.swappable.length > 0);
    btnSwap.classList.toggle('active-cmd', this.mode === 'SWAP');

    const info = document.getElementById('selectedInfo');
    if (sel) {
      info.innerHTML = `<strong>${UNIT_SPRITES[sel.type].name}</strong><br>${UNIT_STATS[sel.type].desc}`;
    } else {
      info.textContent = '自軍ユニットをクリックして選択してください。';
    }
  }

  // ============================================================
  // Sprite & Walk Animation Lab
  // ============================================================
  initLab() {
    const list = document.getElementById('labSpriteList');
    const addLabBtn = (spr, isBust) => {
      const btn = document.createElement('button');
      btn.className = 'lab-sprite-btn' + (!isBust && spr.id === this.labSpriteId ? ' active' : '');
      btn.textContent = spr.name;
      btn.addEventListener('click', () => {
        this.labSpriteId = spr.id;
        this.labUseBust = isBust;
        document.querySelectorAll('.lab-sprite-btn').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        this.refreshLabExport();
      });
      list.appendChild(btn);
    };
    Object.values(UNIT_SPRITES).forEach((spr) => addLabBtn(spr, false));
    Object.values(BUST_SPRITES).forEach((spr) => addLabBtn(spr, true));

    document.getElementById('labDirBtn').addEventListener('click', (e) => {
      this.labDir *= -1;
      e.target.textContent = this.labDir > 0 ? '向き: 右 (原画)' : '向き: 左 (ビット反転)';
    });
    document.getElementById('labPauseBtn').addEventListener('click', (e) => {
      this.labPaused = !this.labPaused;
      e.target.textContent = this.labPaused ? '▶ 再生' : '⏸ 一時停止';
    });
    document.getElementById('labFps').addEventListener('input', (e) => {
      this.labFps = Number(e.target.value);
      document.getElementById('labFpsVal').textContent = `${this.labFps} fps`;
    });
    document.getElementById('labEditFrame').addEventListener('change', (e) => {
      this.labEditFrame = Number(e.target.value);
    });
    document.getElementById('labExportFmt').addEventListener('change', () => this.refreshLabExport());

    // Palette brush buttons
    document.querySelectorAll('#labPaletteBar button[data-brush]').forEach((btn) => {
      btn.addEventListener('click', () => {
        this.labBrush = btn.dataset.brush;
        document.querySelectorAll('#labPaletteBar button[data-brush]').forEach((b) => b.classList.remove('active-cmd'));
        btn.classList.add('active-cmd');
      });
    });

    // Interactive 16x16 pixel editor (click & drag + right-click erase)
    const editCanvas = document.getElementById('labEditorCanvas');
    let isPainting = false;
    let paintChar = '#';
    const paintAt = (e) => {
      const rect = editCanvas.getBoundingClientRect();
      const x = Math.floor(((e.clientX - rect.left) / rect.width) * 16);
      const y = Math.floor(((e.clientY - rect.top) / rect.height) * 16);
      if (x < 0 || x >= 16 || y < 0 || y >= 16) return;
      const spr = this.getLabSprite();
      const fIdx = Math.min(this.labEditFrame, spr.frames.length - 1);
      const row = spr.frames[fIdx][y].split('');
      if (row[x] !== paintChar) {
        row[x] = paintChar;
        spr.frames[fIdx][y] = row.join('');
        this.refreshLabExport();
      }
    };
    editCanvas.addEventListener('contextmenu', (e) => e.preventDefault());
    editCanvas.addEventListener('mousedown', (e) => {
      isPainting = true;
      paintChar = (e.button === 2) ? '.' : this.labBrush;
      paintAt(e);
    });
    window.addEventListener('mouseup', () => { isPainting = false; });
    editCanvas.addEventListener('mousemove', (e) => {
      if (isPainting) paintAt(e);
    });

    this.refreshLabExport();
  }

  getLabSprite() {
    return this.labUseBust ? BUST_SPRITES[this.labSpriteId] : UNIT_SPRITES[this.labSpriteId];
  }

  checkScreen2Rows(rows) {
    // Checks 24x24 centered segments: cols 0..3, 4..11, 12..15
    const bad = [];
    const segs = [[0, 4], [4, 12], [12, 16]];
    for (let y = 0; y < 16; y++) {
      for (const [s, e] of segs) {
        const uniq = new Set(rows[y].slice(s, e).split(''));
        if (uniq.size > 2) bad.push({ y, s, e });
      }
    }
    return bad;
  }

  refreshLabExport() {
    const spr = this.getLabSprite();
    const fmt = document.getElementById('labExportFmt').value;
    document.getElementById('labAnimNote').textContent = spr.animNote || '16×16 SCREEN 2 多色BG/スプライト';
    const editIdx = Math.min(this.labEditFrame, spr.frames.length - 1);
    const bad = this.checkScreen2Rows(spr.frames[editIdx]);
    const stEl = document.getElementById('labScreen2Status');
    if (stEl) {
      if (bad.length === 0) {
        stEl.textContent = '✅ SCREEN 2 (8×1 2色) OK';
        stEl.style.color = '#5EDC78';
      } else {
        stEl.textContent = `⚠️ 8×1 2色超過: 行${bad.map((b) => b.y).join(',')}`;
        stEl.style.color = '#FC5554';
      }
    }

    if (fmt === 'js') {
      const f = spr.frames[editIdx];
      document.getElementById('labExportCode').value =
        `frames: [[\n` + f.map((r) => `  '${r}',`).join('\n') + `\n]],`;
      return;
    }

    const out = [];
    spr.frames.forEach((f, idx) => {
      const bytesA = toMsxSpriteBytes(f, '#');
      out.push(formatBytes(bytesA, fmt, `SPR_${spr.id.toUpperCase()}${this.labUseBust ? '_BUST' : ''}_F${idx}_A`));
      if (spr.colorB) {
        const bytesB = toMsxSpriteBytes(f, '2');
        out.push(formatBytes(bytesB, fmt, `SPR_${spr.id.toUpperCase()}_F${idx}_B`));
      }
    });
    document.getElementById('labExportCode').value = out.join('\n\n');
  }

  renderLab() {
    const spr = this.getLabSprite();
    const animCanvas = document.getElementById('labAnimCanvas');
    const actx = animCanvas.getContext('2d');
    actx.imageSmoothingEnabled = false;
    actx.fillStyle = '#1B1F30';
    actx.fillRect(0, 0, animCanvas.width, animCanvas.height);

    const stepIdx = spr.frames.length === 1
      ? 0
      : (this.labPaused
        ? this.labEditFrame
        : WALK_SEQUENCE[Math.floor((this.tick / 60) * this.labFps) % 4]);

    // Draw 4x and 1x side by side
    drawSprite16(actx, spr, stepIdx, 16, 16, this.labDir, 4, false);
    drawSprite16(actx, spr, stepIdx, 96, 40, this.labDir, 1, false);

    // Draw 3 frames strip
    const stripCanvas = document.getElementById('labStripCanvas');
    const sctx = stripCanvas.getContext('2d');
    sctx.imageSmoothingEnabled = false;
    sctx.fillStyle = '#111420';
    sctx.fillRect(0, 0, stripCanvas.width, stripCanvas.height);
    for (let f = 0; f < spr.frames.length; f++) {
      drawSprite16(sctx, spr, f, 8 + f * 56, 8, this.labDir, 3, false);
      if (f === stepIdx) {
        sctx.strokeStyle = '#42EBF5';
        sctx.strokeRect(6 + f * 56, 6, 52, 52);
      }
    }

    // Draw 16x16 Interactive Editor
    const editCanvas = document.getElementById('labEditorCanvas');
    const ectx = editCanvas.getContext('2d');
    ectx.imageSmoothingEnabled = false;
    ectx.fillStyle = '#141724';
    ectx.fillRect(0, 0, 256, 256);
    const editIdx = Math.min(this.labEditFrame, spr.frames.length - 1);
    drawSprite16(ectx, spr, editIdx, 0, 0, 1, 16, false);
    ectx.strokeStyle = 'rgba(255,255,255,0.12)';
    for (let i = 0; i <= 16; i++) {
      ectx.beginPath();
      ectx.moveTo(i * 16, 0); ectx.lineTo(i * 16, 256);
      ectx.moveTo(0, i * 16); ectx.lineTo(256, i * 16);
      ectx.stroke();
    }
    // 24x24 centered 8px tile boundaries (x=4 and x=12 in 16x16 space)
    ectx.strokeStyle = 'rgba(66, 235, 245, 0.55)';
    ectx.beginPath();
    ectx.moveTo(4 * 16, 0); ectx.lineTo(4 * 16, 256);
    ectx.moveTo(12 * 16, 0); ectx.lineTo(12 * 16, 256);
    ectx.stroke();

    // Highlight any SCREEN 2 8x1 color-clash segments in red
    const badSegs = this.checkScreen2Rows(spr.frames[editIdx]);
    if (badSegs.length > 0) {
      ectx.strokeStyle = '#FC5554';
      ectx.lineWidth = 2;
      for (const b of badSegs) {
        ectx.strokeRect(b.s * 16 + 1, b.y * 16 + 1, (b.e - b.s) * 16 - 2, 14);
      }
      ectx.lineWidth = 1;
    }
  }

  startLoop() {
    const loop = () => {
      this.tick++;
      this.renderGame();
      this.renderLab();
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }
}

window.addEventListener('DOMContentLoaded', () => {
  new ArcadiaApp();
});

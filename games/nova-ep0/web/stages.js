/**
 * Stage definitions for the 9x5 asymmetric puzzle-tactics board game.
 *
 * Terrain legend:
 *   '.' = Stone Floor
 *   '#' = Temple Wall / Pillar (blocks movement, causes knockback collision)
 *   'O' = Pit / Abyss (奈落 - blocks ground movement, flying can cross, knockback = instant kill)
 *   'A' = Altar (祭壇 - goal tile for altar stages)
 *
 * Unit types:
 *   'summoner', 'wolf', 'minotaur', 'griffon', 'basilisk', 'imp', 'guardian'
 */

export const STAGES = [
  {
    id: 1,
    name: 'STAGE 01: 進化のオーブ',
    goalType: 'DEFEAT_GUARDIAN',
    goalText: 'DEFEAT GUARDIAN',
    maxTurns: 4,
    hint: '魔狼をオーブへ進めて「神狼フェンリル」に進化させ、即時再行動で守護者を撃破せよ！',
    map: [
      '....#....',
      '..O...O..',
      '.........',
      '..O...O..',
      '....#....',
    ],
    orbs: [
      { x: 3, y: 2 },
    ],
    units: [
      { type: 'summoner', team: 'ally', x: 0, y: 2, dir: 1 },
      { type: 'wolf',     team: 'ally', x: 1, y: 2, dir: 1 },
      { type: 'imp',      team: 'enemy', x: 5, y: 1, dir: -1 },
      { type: 'imp',      team: 'enemy', x: 5, y: 3, dir: -1 },
      { type: 'guardian', team: 'enemy', x: 7, y: 2, dir: -1 },
    ],
  },
  {
    id: 2,
    name: 'STAGE 02: 奈落と剛力',
    goalType: 'DEFEAT_ALL',
    goalText: 'DEFEAT ALL FOES',
    maxTurns: 4,
    hint: '幻獣使いの「SWAP」で巨獣を前線へ送り出し、敵を奈落や壁へ弾き飛ばせ！',
    map: [
      '...O.O...',
      '....#....',
      '...O.O...',
      '.........',
      '...O.O...',
    ],
    orbs: [
      { x: 4, y: 3 },
    ],
    units: [
      { type: 'summoner', team: 'ally', x: 1, y: 2, dir: 1 },
      { type: 'minotaur', team: 'ally', x: 0, y: 2, dir: 1 },
      { type: 'imp',      team: 'enemy', x: 4, y: 2, dir: -1 },
      { type: 'guardian', team: 'enemy', x: 6, y: 2, dir: -1 },
      { type: 'imp',      team: 'enemy', x: 7, y: 3, dir: -1 },
    ],
  },
  {
    id: 3,
    name: 'STAGE 03: 翼と貫通竜',
    goalType: 'DEFEAT_GUARDIAN',
    goalText: 'DEFEAT GUARDIAN',
    maxTurns: 5,
    hint: '翼獣は奈落を越えて飛び、小竜はオーブ進化で「多頭竜ヒュドラ」となり3マス貫通ブレスを放つ！',
    map: [
      '..O...O..',
      '..O.#.O..',
      '....O....',
      '..O.#.O..',
      '..O...O..',
    ],
    orbs: [
      { x: 3, y: 1 },
    ],
    units: [
      { type: 'summoner', team: 'ally', x: 0, y: 2, dir: 1 },
      { type: 'griffon',  team: 'ally', x: 1, y: 1, dir: 1 },
      { type: 'basilisk', team: 'ally', x: 1, y: 3, dir: 1 },
      { type: 'imp',      team: 'enemy', x: 5, y: 1, dir: -1 },
      { type: 'imp',      team: 'enemy', x: 6, y: 2, dir: -1 },
      { type: 'guardian', team: 'enemy', x: 8, y: 2, dir: -1 },
    ],
  },
  {
    id: 4,
    name: 'STAGE 04: アルカディアの試練',
    goalType: 'DEFEAT_ALL',
    goalText: 'DEFEAT ALL FOES',
    maxTurns: 6,
    hint: '4属性の幻獣と2つのオーブ、スワップを総動員して神殿の守護者たちを打ち破れ！',
    map: [
      '...O.#...',
      '.......O.',
      '..#...#..',
      '.O.......',
      '...#.O...',
    ],
    orbs: [
      { x: 3, y: 2 },
      { x: 5, y: 2 },
    ],
    units: [
      { type: 'summoner', team: 'ally', x: 0, y: 2, dir: 1 },
      { type: 'wolf',     team: 'ally', x: 1, y: 0, dir: 1 },
      { type: 'minotaur', team: 'ally', x: 1, y: 2, dir: 1 },
      { type: 'griffon',  team: 'ally', x: 1, y: 4, dir: 1 },
      { type: 'basilisk', team: 'ally', x: 0, y: 3, dir: 1 },
      { type: 'imp',      team: 'enemy', x: 5, y: 1, dir: -1 },
      { type: 'imp',      team: 'enemy', x: 5, y: 3, dir: -1 },
      { type: 'guardian', team: 'enemy', x: 7, y: 1, dir: -1 },
      { type: 'guardian', team: 'enemy', x: 7, y: 3, dir: -1 },
    ],
  },
];

/**
 * TMS9918A (MSX1) 15-color palette & 16x16 sprite pattern utilities.
 */

export const MSX_PALETTE = {
  0:  { name: 'Transparent', hex: 'transparent' },
  1:  { name: 'Black',       hex: '#000000' },
  2:  { name: 'Med Green',   hex: '#21C842' },
  3:  { name: 'Lt Green',    hex: '#5EDC78' },
  4:  { name: 'Dk Blue',     hex: '#5455ED' },
  5:  { name: 'Lt Blue',     hex: '#7D76FC' },
  6:  { name: 'Dk Red',      hex: '#D4524D' },
  7:  { name: 'Cyan',        hex: '#42EBF5' },
  8:  { name: 'Med Red',     hex: '#FC5554' },
  9:  { name: 'Lt Red',      hex: '#FF7978' },
  10: { name: 'Dk Yellow',   hex: '#D4C154' },
  11: { name: 'Lt Yellow',   hex: '#E6CE80' },
  12: { name: 'Dk Green',    hex: '#21B03B' },
  13: { name: 'Magenta',     hex: '#C95BBA' },
  14: { name: 'Gray',        hex: '#CCCCCC' },
  15: { name: 'White',       hex: '#FFFFFF' },
};

/**
 * Horizontally flips a 16x16 string-grid frame (simulating MSX1 runtime bit-flip).
 * @param {string[]} rows - 16 strings of length 16
 * @returns {string[]}
 */
export function flip16x16(rows) {
  return rows.map((row) => row.split('').reverse().join(''));
}

/**
 * Converts a 16x16 pattern (matching `charMatch`) into MSX1 TMS9918A 32-byte sprite format:
 *   0..7:   Top-Left 8x8
 *   8..15:  Bottom-Left 8x8
 *   16..23: Top-Right 8x8
 *   24..31: Bottom-Right 8x8
 * @param {string[]} rows
 * @param {string} charMatch
 * @returns {number[]} 32 bytes
 */
export function toMsxSpriteBytes(rows, charMatch = '#') {
  const bytes = new Array(32).fill(0);
  for (let y = 0; y < 16; y++) {
    const row = rows[y] || '................';
    let left = 0;
    let right = 0;
    for (let x = 0; x < 8; x++) {
      if (row[x] === charMatch) left |= 1 << (7 - x);
      if (row[x + 8] === charMatch) right |= 1 << (7 - x);
    }
    if (y < 8) {
      bytes[y] = left;
      bytes[16 + y] = right;
    } else {
      bytes[8 + (y - 8)] = left;
      bytes[24 + (y - 8)] = right;
    }
  }
  return bytes;
}

/**
 * Formats 32 bytes as Z80 ASM DB lines or C array.
 */
export function formatBytes(bytes, format = 'z80', label = 'SPR_DATA') {
  const hex = (b) => b.toString(16).toUpperCase().padStart(2, '0');
  if (format === 'c') {
    const lines = [];
    for (let i = 0; i < 32; i += 8) {
      lines.push('  ' + bytes.slice(i, i + 8).map((b) => `0x${hex(b)}`).join(', ') + (i < 24 ? ',' : ''));
    }
    return `const uint8_t ${label}[32] = {\n${lines.join('\n')}\n};`;
  }
  const lines = [`${label}:`];
  for (let i = 0; i < 32; i += 8) {
    lines.push('    DB ' + bytes.slice(i, i + 8).map((b) => `$${hex(b)}`).join(', '));
  }
  return lines.join('\n');
}

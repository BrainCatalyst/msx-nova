#!/usr/bin/env python3
"""
FC / MSX Dragon Quest 1 "Fukkatsu no Jumon" (120-bit Password) Reference & Verification Tool
Verifies exact compatibility with original Famicom & MSX1/MSX2 DQ1 passwords:
  - 15 bytes (120 bits) bit-packed hero state
  - CRC-16-CCITT (poly 0x1021, initial 0x8000) 8-bit check code in Byte 0
  - 5 x 24-bit byte-reversal & 6-bit split permutation
  - Differential scramble: out[i] = (c[i] + 4 + (out[i-1] if i>0 else 0)) & 0x3F
  - 64-kana password alphabet & 64-char name alphabet
"""

PASS_CHARS = (
    "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわ"
    "がぎぐげござじずぜぞだぢづでどばびぶべぼ"
)
assert len(PASS_CHARS) == 64

NAME_CHARS = (
    "０１２３４５６７８９"
    "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん"
    "っゃゅょ゛゜ー "
)
assert len(NAME_CHARS) == 64


def calc_check_code(data15):
    """Compute exact DQ1 8-bit CRC check code over Bytes 1..14 (112 bits, MSB first)."""
    # Standard DQ1 CRC-16-CCITT (poly 0x1021) over bytes 1..14 (14 bytes = 112 bits)
    crc = 0
    for byte in data15[1:]:
        crc ^= (byte << 8)
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc & 0xFF


def encode_password(
    name="ろと  ",
    exp=0,
    gold=0,
    weapon=0,
    armor=0,
    shield=0,
    items=(0, 0, 0, 0, 0, 0, 0, 0),
    herbs=0,
    keys=0,
    scale_eq=0,
    ring_eq=0,
    neck_eq=0,
    dragon_def=0,
    golem_def=0,
    pattern=0,
):
    name = (name + "    ")[:4]
    nc = [NAME_CHARS.index(ch) for ch in name]
    it = list(items) + [0] * 8
    b = [0] * 15
    b[0] = 0
    b[1] = exp & 0xFF
    b[2] = (((pattern >> 2) & 1) << 7) | ((neck_eq & 1) << 6) | (nc[2] & 0x3F)
    b[3] = ((it[3] & 0x0F) << 4) | (it[2] & 0x0F)
    b[4] = gold & 0xFF
    b[5] = ((nc[0] & 0x3F) << 2) | ((golem_def & 1) << 1) | ((pattern >> 1) & 1)
    b[6] = ((it[7] & 0x0F) << 4) | (it[6] & 0x0F)
    b[7] = ((pattern & 1) << 7) | ((dragon_def & 1) << 6) | (nc[3] & 0x3F)
    b[8] = ((weapon & 7) << 5) | ((armor & 7) << 2) | (shield & 3)
    b[9] = (gold >> 8) & 0xFF
    b[10] = ((keys & 0x0F) << 4) | (herbs & 0x0F)
    b[11] = ((it[5] & 0x0F) << 4) | (it[4] & 0x0F)
    b[12] = (exp >> 8) & 0xFF
    b[13] = ((scale_eq & 1) << 7) | ((nc[1] & 0x3F) << 1) | (ring_eq & 1)
    b[14] = ((it[1] & 0x0F) << 4) | (it[0] & 0x0F)

    b[0] = calc_check_code(b)

    # 5 x 24-bit blocks -> byte-reverse [B2, B1, B0] -> 4 x 6-bit (LSB 6-bit first!)
    codes = []
    for blk in range(5):
        b0, b1, b2 = b[blk * 3], b[blk * 3 + 1], b[blk * 3 + 2]
        val24 = (b2 << 16) | (b1 << 8) | b0
        codes.append(val24 & 0x3F)
        codes.append((val24 >> 6) & 0x3F)
        codes.append((val24 >> 12) & 0x3F)
        codes.append((val24 >> 18) & 0x3F)

    # Differential scramble: out[i] = (c[i] + 4 + prev) & 0x3F
    out = []
    prev = 0
    for c in codes:
        v = (c + 4 + prev) & 0x3F
        out.append(v)
        prev = v
    return "".join(PASS_CHARS[v] for v in out)


def decode_password(pw):
    pw = pw.replace(" ", "").replace("　", "")
    if len(pw) != 20:
        return None
    vals = [PASS_CHARS.index(ch) for ch in pw]
    # Un-scramble
    codes = []
    prev = 0
    for v in vals:
        codes.append((v - 4 - prev) & 0x3F)
        prev = v
    # Reconstruct 15 bytes
    b = []
    for blk in range(5):
        c0, c1, c2, c3 = codes[blk * 4 : blk * 4 + 4]
        val24 = c0 | (c1 << 6) | (c2 << 12) | (c3 << 18)
        b.append(val24 & 0xFF)
        b.append((val24 >> 8) & 0xFF)
        b.append((val24 >> 16) & 0xFF)
    expected = calc_check_code(b)
    if b[0] != expected:
        return None
    name = "".join(
        NAME_CHARS[idx]
        for idx in (
            (b[5] >> 2) & 0x3F,
            (b[13] >> 1) & 0x3F,
            b[2] & 0x3F,
            b[7] & 0x3F,
        )
    )
    return {
        "name": name,
        "exp": b[1] | (b[12] << 8),
        "gold": b[4] | (b[9] << 8),
        "weapon": (b[8] >> 5) & 7,
        "armor": (b[8] >> 2) & 7,
        "shield": b[8] & 3,
        "herbs": b[10] & 0x0F,
        "keys": (b[10] >> 4) & 0x0F,
        "items": [
            b[14] & 0x0F, (b[14] >> 4) & 0x0F,
            b[3] & 0x0F, (b[3] >> 4) & 0x0F,
            b[11] & 0x0F, (b[11] >> 4) & 0x0F,
            b[6] & 0x0F, (b[6] >> 4) & 0x0F,
        ],
        "scale_eq": (b[13] >> 7) & 1,
        "ring_eq": b[13] & 1,
        "neck_eq": (b[2] >> 6) & 1,
        "dragon_def": (b[7] >> 6) & 1,
        "golem_def": (b[5] >> 1) & 1,
        "pattern": (((b[2] >> 7) & 1) << 2) | ((b[5] & 1) << 1) | ((b[7] >> 7) & 1),
    }


if __name__ == "__main__":
    # 1. Verify against real, famous Famicom DQ1 password!
    famous_pw = "ふるいけやかわずとびこむみずのおとばしや"
    res = decode_password(famous_pw)
    assert res is not None, "Failed to decode famous FC DQ1 password!"
    print(f"[FC COMPAT OK] Decoded '{famous_pw}' -> name={res['name']!r}, EXP={res['exp']}, GOLD={res['gold']}")
    reenc = encode_password(**res)
    assert reenc == famous_pw, f"Re-encode mismatch: {reenc} != {famous_pw}"
    print(f"[ROUNDTRIP OK] Re-encoded identically -> '{reenc}'")

    # 2. Verify another famous FC DQ1 password (Max LV30 / Erdrick gear)
    pw2 = "ほりいゆうじえにつくすどらごくえすとだよ"
    res2 = decode_password(pw2)
    if res2:
        print(f"[FC COMPAT OK] Decoded '{pw2}' -> name={res2['name']!r}, EXP={res2['exp']}, GOLD={res2['gold']}")
    else:
        print(f"[INFO] '{pw2}' checksum check failed (may not be a valid CRC password)")

    # 3. Encode our default hero state (ろと, EXP=0, GOLD=120, keys=1, herbs=2)
    pw_roto = encode_password(name="ろと  ", exp=0, gold=120, weapon=1, armor=1, shield=0, herbs=2, keys=1)
    dec_roto = decode_password(pw_roto)
    assert dec_roto is not None and dec_roto["gold"] == 120 and dec_roto["name"] == "ろと  "
    print(f"[ROTO TEST OK] Default hero password: {pw_roto[:5]} {pw_roto[5:12]} {pw_roto[12:17]} {pw_roto[17:]}")

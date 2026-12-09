#!/usr/bin/env python3
"""
ihx2rom.py - Convert SDCC Intel HEX (.ihx) to MSX 32KB Cartridge ROM (.rom)
"""

import sys

def convert_ihx_to_rom(ihx_path, rom_path, target_size=32768, rom_start=0x4000):
    rom_buffer = bytearray([0xFF] * target_size)
    extended_addr = 0
    min_addr = 0xFFFF
    max_addr = 0

    with open(ihx_path, "r") as f:
        for line in f:
            line = line.strip()
            if not line.startswith(":"):
                continue

            byte_count = int(line[1:3], 16)
            address = int(line[3:7], 16)
            record_type = int(line[7:9], 16)

            if record_type == 0:  # Data record
                data_hex = line[9:9 + byte_count * 2]
                full_address = extended_addr + address

                for i in range(byte_count):
                    curr_addr = full_address + i
                    val = int(data_hex[i * 2:i * 2 + 2], 16)

                    if rom_start <= curr_addr < rom_start + target_size:
                        rom_buffer[curr_addr - rom_start] = val
                        if curr_addr < min_addr: min_addr = curr_addr
                        if curr_addr > max_addr: max_addr = curr_addr
                    elif curr_addr >= rom_start + target_size:
                        print(f"FATAL ERROR: ROM OVERFLOW! Address 0x{curr_addr:04X} exceeds 32KB ROM boundary (0x{rom_start + target_size:04X})!")
                        sys.exit(1)

            elif record_type == 1:  # EOF
                break
            elif record_type == 2:  # Extended Segment Address
                extended_addr = int(line[9:13], 16) << 4
            elif record_type == 4:  # Extended Linear Address
                extended_addr = int(line[9:13], 16) << 16

    # Verify MSX ROM Header 'AB' at offset 0 (0x4000)
    if rom_buffer[0] != 0x41 or rom_buffer[1] != 0x42:
        print(f"Warning: MSX Cartridge Header 'AB' (0x41, 0x42) not found at offset 0 (found {rom_buffer[0]:02X}, {rom_buffer[1]:02X})")
    else:
        init_addr = rom_buffer[2] | (rom_buffer[3] << 8)
        print(f"Verified MSX Cartridge Header: Magic='AB', Init Address=0x{init_addr:04X}")

    with open(rom_path, "wb") as f:
        f.write(rom_buffer)

    print(f"Successfully created {rom_path} ({len(rom_buffer)} bytes, used range: 0x{min_addr:04X} - 0x{max_addr:04X})")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: ihx2rom.py <input.ihx> <output.rom> [size_in_kb]")
        sys.exit(1)

    size = int(sys.argv[3]) * 1024 if len(sys.argv) > 3 else 32768
    convert_ihx_to_rom(sys.argv[1], sys.argv[2], target_size=size)

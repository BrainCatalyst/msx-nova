#!/usr/bin/env python3
"""
Master Build Script for Tower of the Sorcerer MSX MegaROM Port.
Executes:
1. Graphic Tile Conversion (tools/convert_graphics.py)
2. Map & Monster Parameter Extraction (tools/extract_parameters.py)
3. Z80 Assembly & 128KB MegaROM Cartridge Generation (tools/z80_assembler.py)
"""

import os
import sys
import subprocess

def run_step(desc, cmd):
    print(f"\n[BUILD STEP] {desc}...")
    res = subprocess.run(cmd, shell=True)
    if res.returncode != 0:
        print(f"[ERROR] Step failed with return code {res.returncode}: {cmd}")
        sys.exit(res.returncode)

def main():
    print("=================================================================")
    print("Building MSX Tower of the Sorcerer (魔塔) 128KB MegaROM Cartridge")
    print("=================================================================")
    
    os.makedirs("build", exist_ok=True)
    os.makedirs("build/assets", exist_ok=True)
    
    # 1. Convert Graphics
    run_step("Converting Tile Graphics to MSX SCREEN 2", "python3 tools/convert_graphics.py")
    
    # 2. Extract Parameters and Maps
    run_step("Extracting Monster Parameters & Maps to ASM", "python3 tools/extract_parameters.py")
    
    # 3. Assemble Z80 Source into MegaROM
    run_step("Assembling Z80 Source into 128KB MegaROM (tower.rom)", "python3 tools/z80_assembler.py src/main.asm build/tower.rom")
    
    print("\n=================================================================")
    print("Build SUCCESSFUL! Generated: build/tower.rom (131,072 bytes)")
    print("=================================================================")

if __name__ == "__main__":
    main()

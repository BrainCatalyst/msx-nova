# MSX1 Hyper-Engine Multi-Benchmark Project Makefile
# Targets: 32KB Plain ROM (default) or ASCII8 MegaROM (-DROM_MAPPER_ASCII8)

PROJECT := msx1_hyper_engine
BUILD_DIR := build
GEN_INC_DIR := include/generated
ROM_OUT := $(BUILD_DIR)/$(PROJECT).rom

# Options:
#   ROM_MAPPER_ASCII8=1  -> Enable ASCII 8KB MegaROM mapper
#   DEBUG_CPU_METER=1    -> Enable VDP Border raster CPU load meter
ROM_MAPPER_ASCII8 ?= 0
DEBUG_CPU_METER ?= 0

CC := sdcc
AS := sdasz80
PYTHON := python3
OPENMSX := openmsx

CFLAGS := -mz80 --std-sdcc99 --opt-code-size --no-std-crt0 -Iinclude -I$(GEN_INC_DIR)
ASFLAGS := -plosgff

ifeq ($(DEBUG_CPU_METER),1)
	CFLAGS += -DDEBUG_CPU_METER=1
endif

ifeq ($(ROM_MAPPER_ASCII8),1)
	CFLAGS += -DROM_MAPPER_ASCII8=1
	PACKER_FLAGS := --mapper ascii8
	CODE_LOC := 0x4080
else
	PACKER_FLAGS := --mapper plain32k
	CODE_LOC := 0x4080
endif

LDFLAGS := -mz80 --no-std-crt0 --code-loc $(CODE_LOC) --data-loc 0xE700

ASM_SRCS := \
	src/core/crt0_msx.s \
	src/core/vdp_asm.s

C_SRCS := \
	src/main.c \
	src/launcher.c \
	src/core/tile_pool.c \
	src/core/math_input.c \
	src/core/psg_driver.c \
	src/games/g1_sidescroll.c \
	src/games/g2_vscroll.c \
	src/games/g3_pseudo3d.c \
	src/games/g4_gridpuzzle.c

ASM_OBJS := $(patsubst src/%.s,$(BUILD_DIR)/%.rel,$(ASM_SRCS))
C_OBJS   := $(patsubst src/%.c,$(BUILD_DIR)/%.rel,$(C_SRCS))
OBJS     := $(ASM_OBJS) $(C_OBJS)
IHX_OUT  := $(BUILD_DIR)/$(PROJECT).ihx

.PHONY: all assets rom run clean test_assets

all: assets $(ROM_OUT)

assets:
	@mkdir -p $(GEN_INC_DIR) $(BUILD_DIR)
	$(PYTHON) tools/build_all_assets.py --root . --out $(GEN_INC_DIR)

$(BUILD_DIR)/%.rel: src/%.s | assets
	@mkdir -p $(dir $@)
	$(AS) $(ASFLAGS) -o $@ $<

$(BUILD_DIR)/%.rel: src/%.c | assets
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -c -o $@ $<

$(IHX_OUT): $(OBJS)
	$(CC) $(LDFLAGS) -o $@ $(OBJS)

$(ROM_OUT): $(IHX_OUT)
	$(PYTHON) tools/rom_packer.py $(PACKER_FLAGS) --input $(IHX_OUT) --output $(ROM_OUT)

rom: $(ROM_OUT)

run: $(ROM_OUT)
	$(OPENMSX) -machine National_CF-3300 -cart $(ROM_OUT)

test_assets:
	$(PYTHON) tools/build_all_assets.py --root . --out $(GEN_INC_DIR) --verify-only

clean:
	rm -rf $(BUILD_DIR) $(GEN_INC_DIR)

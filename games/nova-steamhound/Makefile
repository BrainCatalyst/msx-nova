# =============================================================================
# Makefile - STEAM HOUND (MSX1 32KB Cartridge ROM)
# =============================================================================

CC = sdcc
AS = sdasz80
PYTHON = python3

CFLAGS = -mz80 --opt-code-size --fverbose-asm --no-std-crt0 -Isrc
LDFLAGS = -mz80 --no-std-crt0 --code-loc 0x4000 --data-loc 0xC000

SRC_DIR = src
OBJ_DIR = build
DIST_DIR = dist
TOOLS_DIR = tools

TARGET_IHX = $(OBJ_DIR)/steamhound.ihx
TARGET_ROM = $(DIST_DIR)/steamhound.rom

OPENMSX = /Applications/openMSX.app/Contents/MacOS/openmsx

# C Sources
C_SRCS = $(SRC_DIR)/main.c \
         $(SRC_DIR)/game.c \
         $(SRC_DIR)/map.c \
         $(SRC_DIR)/player.c \
         $(SRC_DIR)/enemy.c \
         $(SRC_DIR)/ui.c \
         $(SRC_DIR)/vdp.c \
         $(SRC_DIR)/sound.c \
         $(SRC_DIR)/data/graphics.c \
         $(SRC_DIR)/data/title_data.c

# Asm Sources
ASM_SRCS = $(SRC_DIR)/crt0.s $(SRC_DIR)/bios.s $(SRC_DIR)/vdp_asm.s

# Object files
OBJS = $(OBJ_DIR)/crt0.rel \
       $(OBJ_DIR)/bios.rel \
       $(OBJ_DIR)/vdp_asm.rel \
       $(patsubst $(SRC_DIR)/%.c, $(OBJ_DIR)/%.rel, $(C_SRCS))

all: $(TARGET_ROM)

$(OBJ_DIR):
	mkdir -p $(OBJ_DIR) $(OBJ_DIR)/data $(DIST_DIR)

# Assemble ASM files
$(OBJ_DIR)/%.rel: $(SRC_DIR)/%.s | $(OBJ_DIR)
	$(AS) -plosgff -o $@ $<

# Compile C files
$(OBJ_DIR)/%.rel: $(SRC_DIR)/%.c $(SRC_DIR)/game.h $(SRC_DIR)/map.h $(SRC_DIR)/data/graphics.h $(SRC_DIR)/data/graphics_data.h $(SRC_DIR)/data/stage1.h | $(OBJ_DIR)
	$(CC) $(CFLAGS) -c -o $@ $<

# Link IHX
$(TARGET_IHX): $(OBJS)
	$(CC) $(LDFLAGS) -o $@ $(OBJS)

# Convert to 32KB ROM
$(TARGET_ROM): $(TARGET_IHX)
	$(PYTHON) $(TOOLS_DIR)/ihx2rom.py $(TARGET_IHX) $(TARGET_ROM) 32
	cp $(TARGET_ROM) $(DIST_DIR)/robodog.rom

run: $(TARGET_ROM)
	$(OPENMSX) -cart $(TARGET_ROM)

clean:
	rm -rf $(OBJ_DIR) $(DIST_DIR)

.PHONY: all run clean

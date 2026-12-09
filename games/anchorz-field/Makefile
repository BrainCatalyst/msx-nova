# ANCHORZ FIELD MSX2 — 32KB Flat ROM Makefile (SDCC + sdasz80)
SDCC     ?= sdcc
SDAS     ?= sdasz80
PYTHON   ?= python3

CFLAGS   = -mz80 --opt-code-size --no-std-crt0
LDFLAGS  = -mz80 --no-std-crt0 --code-loc 0x4010 --data-loc 0xC000

BUILD    = build
TARGET   = $(BUILD)/anchorz_msx2.rom

OBJS     = $(BUILD)/crt0_rom.rel $(BUILD)/main.rel $(BUILD)/vdp.rel $(BUILD)/game.rel $(BUILD)/assets_data.rel

all: $(TARGET)

$(BUILD):
	mkdir -p $(BUILD)

src/assets_data.c src/assets_data.h: tools/gen_assets.py
	$(PYTHON) tools/gen_assets.py

$(BUILD)/crt0_rom.rel: src/crt0_rom.s | $(BUILD)
	$(SDAS) -o $@ $<

$(BUILD)/assets_data.rel: src/assets_data.c src/assets_data.h | $(BUILD)
	$(SDCC) $(CFLAGS) -c $< -o $@

$(BUILD)/main.rel: src/main.c src/assets_data.h src/vdp.h src/game.h | $(BUILD)
	$(SDCC) $(CFLAGS) -c $< -o $@

$(BUILD)/vdp.rel: src/vdp.c src/assets_data.h src/vdp.h | $(BUILD)
	$(SDCC) $(CFLAGS) -c $< -o $@

$(BUILD)/game.rel: src/game.c src/assets_data.h src/vdp.h src/game.h | $(BUILD)
	$(SDCC) $(CFLAGS) -c $< -o $@

$(BUILD)/anchorz.ihx: $(OBJS)
	$(SDCC) $(LDFLAGS) $(OBJS) -o $@

$(TARGET): $(BUILD)/anchorz.ihx
	$(PYTHON) tools/ihx2rom.py $< $@

clean:
	rm -rf $(BUILD)/*.rel $(BUILD)/*.asm $(BUILD)/*.lst $(BUILD)/*.sym $(BUILD)/*.ihx $(BUILD)/*.bin $(BUILD)/*.lk $(BUILD)/*.map $(BUILD)/*.noi $(TARGET)

.PHONY: all clean

CC      = sdcc
AS      = sdasz80
CFLAGS  = -mz80 --opt-code-size --std-c11 -Isrc
LDFLAGS = -mz80 --no-std-crt0 --code-loc 0x4010 --data-loc 0xC000

BUILD   = build
TARGET  = $(BUILD)/arcadia.rom

OBJS    = $(BUILD)/crt0_msx32k.rel $(BUILD)/vdp.rel $(BUILD)/psg.rel $(BUILD)/main.rel

all: $(TARGET)

src/assets.h: ../web/sprites.js gen_assets.py
	python3 gen_assets.py

$(BUILD):
	mkdir -p $(BUILD)

$(BUILD)/crt0_msx32k.rel: src/crt0_msx32k.s | $(BUILD)
	$(AS) -o $@ $<

$(BUILD)/vdp.rel: src/vdp.c src/vdp.h | $(BUILD)
	$(CC) $(CFLAGS) -c -o $@ $<

$(BUILD)/psg.rel: src/psg.c src/psg.h | $(BUILD)
	$(CC) $(CFLAGS) -c -o $@ $<

src/stages_data.h: gen_stages.py
	python3 gen_stages.py

$(BUILD)/main.rel: src/main.c src/vdp.h src/psg.h src/assets.h src/stages_data.h | $(BUILD)
	$(CC) $(CFLAGS) -c -o $@ $<

$(BUILD)/arcadia.ihx: $(OBJS)
	$(CC) $(LDFLAGS) -o $@ $(OBJS)

$(TARGET): $(BUILD)/arcadia.ihx
	makebin -p -s 49152 $< $(BUILD)/tmp_full.bin
	python3 -c 'd=open("$(BUILD)/tmp_full.bin","rb").read()[16384:49152]; open("$@","wb").write(d + b"\xff"*(32768-len(d)))'
	rm -f $(BUILD)/tmp_full.bin
	@ls -lh $@

clean:
	rm -rf $(BUILD)

run: $(TARGET)
	open -a openMSX --args -cart $(CURDIR)/$(TARGET)

.PHONY: all clean run

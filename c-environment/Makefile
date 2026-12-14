TARGET 	  := app
BUILD_DIR := build
NASM 	  := nasm
CC        := cc

$(TARGET): main.c $(BUILD_DIR)/bf.o
	$(CC) $^ -o $@

$(BUILD_DIR)/bf.o: bf.asm | $(BUILD_DIR)
	$(NASM) -felf64 $< -o $@

$(BUILD_DIR):
	mkdir -p $@

run: $(TARGET)
	./$(TARGET)

clean:
	rm $(TARGET)
	rm -rf $(BUILD_DIR)

.PHONY: clean

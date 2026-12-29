LIB_TARGET 	  := bfcstd.a
BUILD_DIR     := build
CC            := cc

SRCS := $(wildcard *.c)
OBJS := $(patsubst %.c,$(BUILD_DIR)/%.o,$(SRCS))

all: $(LIB_TARGET)

.PHONY: all

$(LIB_TARGET): $(OBJS)
	ar rcs $@ $<

$(BUILD_DIR)/%.o: %.c | $(BUILD_DIR)
	$(CC) $^ -c -o $@
	

$(BUILD_DIR):
	mkdir -p $@

clean:
	rm $(LIB_TARGET)
	rm -rf $(BUILD_DIR)

.PHONY: clean

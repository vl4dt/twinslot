# TwinSlot — build entry points for host and QNX targets.
#
# Host builds never require QNX. Target builds require a sourced SDP
# environment (scripts/qnx-env.sh) and are handled by scripts/build-target.sh.

CC      ?= gcc
CFLAGS  ?= -std=c11 -Wall -Wextra -Werror -g -O2
CPPFLAGS?= -Iinclude -Ifirmware/third_party/tweetnacl
PYTHON  ?= python3
TARGET  ?= aarch64

BUILD_DIR := build/host
LIB_DIR   := $(BUILD_DIR)/lib
TEST_DIR  := $(BUILD_DIR)

LIB_SRC := $(wildcard firmware/lib/src/*.c)
LIB_OBJ := $(patsubst firmware/lib/src/%.c,$(LIB_DIR)/%.o,$(LIB_SRC))
TNA_SRC := firmware/third_party/tweetnacl/tweetnacl.c
TNA_OBJ := $(LIB_DIR)/tweetnacl.o
TEST_SRC := $(wildcard firmware/lib/test/test_*.c)
TEST_BIN := $(patsubst firmware/lib/test/%.c,$(TEST_DIR)/%,$(TEST_SRC))

.PHONY: all host-test c-test py-test fixtures clean target help test-%

all: host-test

help:
	@echo "make host-test   # C unit tests + Python tests (red until T01-T10 are done)"
	@echo "make c-test      # C unit tests only"
	@echo "make py-test     # Python tests only"
	@echo "make fixtures    # regenerate test bundles + trusted_key.c"
	@echo "make target      # cross-compile target binaries (needs QNX SDP)"
	@echo "make clean"

host-test: c-test py-test

$(LIB_DIR):
	@mkdir -p $@

$(TEST_DIR):
	@mkdir -p $@

$(LIB_DIR)/%.o: firmware/lib/src/%.c | $(LIB_DIR)
	$(CC) $(CFLAGS) $(CPPFLAGS) -MMD -MP -c $< -o $@

# TweetNaCl is third-party C from 2014; compile it warning-free without -Werror.
$(TNA_OBJ): $(TNA_SRC) | $(LIB_DIR)
	$(CC) -std=c11 -w -O2 $(CPPFLAGS) -c $< -o $@

$(TEST_DIR)/test_%: firmware/lib/test/test_%.c $(LIB_OBJ) $(TNA_OBJ) | $(TEST_DIR)
	$(CC) $(CFLAGS) $(CPPFLAGS) $< $(LIB_OBJ) $(TNA_OBJ) -o $@

c-test: $(TEST_BIN)
	@fail=0; for t in $(TEST_BIN); do \
		echo "== $$t"; \
		./$$t || fail=1; \
	done; \
	if [ $$fail -ne 0 ]; then echo "C tests FAILED (expected until T01-T10 are done)"; exit 1; fi

# `make test-journal` builds and runs exactly one C test binary.
test-%:
	@$(MAKE) --no-print-directory $(TEST_DIR)/test_$*
	@./$(TEST_DIR)/test_$*

py-test:
	$(PYTHON) -m pytest host/tests -q

fixtures:
	$(PYTHON) scripts/gen-fixtures.py
	$(PYTHON) scripts/gen-trusted-key.py

target:
	@bash scripts/build-target.sh "$(TARGET)"

clean:
	rm -rf build .pytest_cache host/**/__pycache__ host/tests/__pycache__

-include $(LIB_OBJ:.o=.d)

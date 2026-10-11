CXX      := g++
# CXX    := clang++

CXXFLAGS := -std=c++23 -Wall -Wextra -O2

SRC_DIR  := src
BIN_DIR  := bin

TARGETS  := target entropy_check crypt
BINS     := $(addprefix $(BIN_DIR)/,$(TARGETS))

all: $(BINS)

# bin/X is built from src/X.cpp; the bin dir is created first if missing
$(BIN_DIR)/%: $(SRC_DIR)/%.cpp | $(BIN_DIR)
	$(CXX) $(CXXFLAGS) $< -o $@

$(BIN_DIR):
	mkdir -p $@

clean:
	rm -rf $(BIN_DIR)

.PHONY: all clean

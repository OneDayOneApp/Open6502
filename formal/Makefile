# Open6502 formal model.
#
# `make` type-checks the whole Lean development and kernel-checks every proof;
# `make check-rtl` additionally proves that the emitted decode table agrees with
# the hand-written dispatch in rtl/cpu/open6502_cpu.sv.

LAKE ?= lake
PYTHON ?= python3

.PHONY: all build extract check-rtl check-alu check-cosim clean

all: build check-rtl check-alu check-cosim

build:
	$(LAKE) build

extract: build
	$(LAKE) exe open6502-extract export

check-rtl: extract
	$(PYTHON) scripts/check_rtl_sync.py \
	  --rtl ../rtl/cpu/open6502_cpu.sv --json export/decode.json

# Exhaustive equivalence between the generated open6502_alu.sv and the Lean ALU
# semantics (needs iverilog; about one minute).
check-alu: extract
	$(PYTHON) scripts/check_alu_equiv.py

# Co-simulate the Lean ISA model against the SystemVerilog RTL (needs iverilog).
check-cosim: build
	$(PYTHON) scripts/cosim.py

clean:
	rm -rf .lake build

#!/usr/bin/env python3
"""Exhaustive equivalence: exported `open6502_alu.sv` vs. the Lean ALU.

`lake exe open6502-extract export --vectors` regenerates the SystemVerilog and
writes every test vector (`op a m p y p_out`) from the Lean reference semantics
`Open6502.aluRef`.  The vectors cover:

  * ADC and SBC: all 2^16 operand pairs under four carry/decimal patterns;
  * AND/ORA/EOR: all pairs under two flag patterns;
  * ASL/LSR/ROL/ROR, INC/DEC: all 256 operands under both carry values;
  * CMP: all 2^16 operand pairs;
  * BIT: all pairs under two flag patterns.

The generated module is then simulated with Icarus Verilog and every vector is
compared, so any drift between the Lean equations and the emitted SV fails here.

Usage: python3 formal/scripts/check_alu_equiv.py
"""

import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FORMAL = os.path.join(ROOT, "formal")
BUILD = os.path.join(FORMAL, "build")


def run(cmd, cwd, **kwargs):
    return subprocess.run(cmd, cwd=cwd, check=True, **kwargs)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--iverilog", default="iverilog")
    ap.add_argument("--vvp", default="vvp")
    ap.add_argument("--skip-generate", action="store_true")
    args = ap.parse_args()

    os.makedirs(BUILD, exist_ok=True)

    if not args.skip_generate:
        run(["lake", "exe", "open6502-extract", "export", "--vectors"], FORMAL,
            stdout=subprocess.DEVNULL)

    vvp_file = os.path.join(BUILD, "alu_tb.vvp")
    run([args.iverilog, "-g2012", "-o", vvp_file,
         os.path.join("tb", "open6502_alu_tb.sv"),
         os.path.join("export", "open6502_alu.sv")], FORMAL)

    proc = run([args.vvp, vvp_file,
                f"+vectors={os.path.join(BUILD, 'alu_vectors.txt')}"],
               FORMAL, capture_output=True, text=True)
    out = proc.stdout + proc.stderr
    m = None
    for m in re.finditer(r"ALU equivalence: (\d+) vectors, (\d+) mismatches", out):
        pass
    if not m:
        print(out[-4000:])
        print("FAIL: could not parse ALU equivalence result")
        return 1

    vectors, mismatches = int(m.group(1)), int(m.group(2))
    if mismatches != 0:
        print(out[-4000:])
        print(f"FAIL: {mismatches} mismatches over {vectors} vectors")
        return 1
    if vectors < 1_000_000:
        print(f"FAIL: only {vectors} vectors were checked (expected >= 1,000,000)")
        return 1

    print(f"OK: {vectors} exhaustive ALU vectors match the generated SystemVerilog")
    return 0


if __name__ == "__main__":
    sys.exit(main())

// Exhaustive equivalence check: generated `open6502_alu.sv` against the vector
// file produced by `lake exe open6502-extract build --vectors`.
//
// Each line is `op a m p y p_out` in hex; the expected values come from the
// Lean reference semantics (`Open6502.aluRef`), so a mismatch means the emitted
// SystemVerilog disagrees with the proved Lean model.
`timescale 1ns/1ps
module open6502_alu_tb;
  logic [3:0] op;
  logic [7:0] a, m, p, y, p_out;

  open6502_alu dut (.op(op), .a(a), .m(m), .p(p), .y(y), .p_out(p_out));

  integer fd, n, errors;
  integer vop, va, vm, vp, vy, vpo;
  string path;

  initial begin
    if (!$value$plusargs("vectors=%s", path)) begin
      $display("FAIL: no +vectors=<file> plusarg");
      $fatal(1);
    end
    fd = $fopen(path, "r");
    if (fd == 0) begin
      $display("FAIL: cannot open %s", path);
      $fatal(1);
    end

    n = 0;
    errors = 0;
    while ($fscanf(fd, "%h %h %h %h %h %h\n", vop, va, vm, vp, vy, vpo) == 6) begin
      op = vop[3:0];
      a = va[7:0];
      m = vm[7:0];
      p = vp[7:0];
      #1;
      n = n + 1;
      if (y !== vy[7:0] || p_out !== vpo[7:0]) begin
        errors = errors + 1;
        if (errors <= 10)
          $display("MISMATCH op=%0d a=%02h m=%02h p=%02h: got y=%02h p=%02h, expected y=%02h p=%02h",
                   op, a, m, p, y, p_out, vy[7:0], vpo[7:0]);
      end
    end
    $fclose(fd);
    $display("ALU equivalence: %0d vectors, %0d mismatches", n, errors);
    if (errors != 0) $fatal(1, "ALU equivalence failed");
    $finish;
  end
endmodule

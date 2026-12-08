"""fw_cfg behavioral testbench: QEMU signature, selector reset, CPU/RAM keys, and DMA."""
import pathlib
import sys

out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
out.mkdir(parents=True, exist_ok=True)

(out / "FwcfgTb.bsv").write_text('''package FwcfgTb;

import RegIf::*;
import Fwcfg::*;

(* synthesize *)
module mkFwcfgTb(Empty);
  FwcfgIfc#(8, 32) dut <- mkFwcfg(FwcfgCfg { reserved: 0 });
  Reg#(Bit#(8)) cyc <- mkReg(0);
  Reg#(Bool) bad <- mkReg(False);

  rule tick;
    cyc <= cyc + 1;
  endrule

  rule run (cyc >= 2 && cyc[0] == 0);
    case (cyc >> 1)
      1: begin
        let rsp <- dut.regs.access(RegReq { addr: 8'hF4, write: False, wdata: 0, wstrb: 4'hF });
        if (rsp.rdata != 32'h0600_0044) begin $display("FAIL arch_id=%08h", rsp.rdata); bad <= True; end
        let _ <- dut.regs.access(RegReq { addr: 8'h08, write: True, wdata: 0, wstrb: 4'hF });
      end
      2: begin
        let rsp <- dut.regs.access(RegReq { addr: 8'h00, write: False, wdata: 0, wstrb: 4'hF });
        if (rsp.rdata != 32'h554D_4551) begin $display("FAIL sig=%08h", rsp.rdata); bad <= True; end
        let _ <- dut.regs.access(RegReq { addr: 8'h18, write: True, wdata: 4, wstrb: 4'hF });
      end
      3: begin
        let _ <- dut.regs.access(RegReq { addr: 8'h08, write: True, wdata: 5, wstrb: 4'hF });
      end
      4: begin
        let rsp <- dut.regs.access(RegReq { addr: 8'h00, write: False, wdata: 0, wstrb: 4'hF });
        if (rsp.rdata != 4) begin $display("FAIL nb_cpus=%0d", rsp.rdata); bad <= True; end
        let _ <- dut.regs.access(RegReq { addr: 8'h10, write: True, wdata: 32'h0000_0001, wstrb: 4'hF });
      end
      5: begin
        let _ <- dut.regs.access(RegReq { addr: 8'h14, write: True, wdata: 32'h8000_1000, wstrb: 4'hF });
      end
      6: begin
        if (dut.lastDmaAddr != 64'h0000_0001_8000_1000) begin
          $display("FAIL dma=%016h", dut.lastDmaAddr);
          bad <= True;
        end
      end
      default: if ((cyc >> 1) >= 7) begin
        if (bad) $finish(1);
        else begin $display("PASS FwcfgTb"); $finish(0); end
      end
    endcase
  endrule
endmodule

endpackage
''', encoding="utf-8")

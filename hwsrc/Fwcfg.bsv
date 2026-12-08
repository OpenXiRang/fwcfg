package Fwcfg;

import RegIf::*;
import FwcfgRegs::*;

typedef struct {
  Bit#(1) reserved;
} FwcfgCfg;

interface FwcfgIfc#(numeric type aw, numeric type dw);
  interface RegIf#(aw, dw) regs;
  (* always_ready *) method Bit#(64) lastDmaAddr;
endinterface

module mkFwcfg#(FwcfgCfg cfg)(FwcfgIfc#(aw, dw))
    provisos (Mul#(TDiv#(dw, 8), 8, dw), Add#(_a, 8, aw), Add#(_w0, 16, dw), Add#(_w1, 32, dw));

  FwcfgRegsIfc#(aw, dw) r <- mkFwcfgRegs;

  Reg#(Bit#(8))  wordIdxR <- mkReg(0);
  Reg#(Bit#(64)) dmaAddrR <- mkReg(0);
  Reg#(Bool)     clrDmaR  <- mkReg(False);

  function Bit#(32) currentWord(Bit#(16) sel, Bit#(8) idx);
    case (sel)
      16'h0000: return (idx == 0) ? 32'h554D_4551 : 0;
      16'h0001: return (idx == 0) ? 32'h0000_0003 : 0;
      16'h0005: return (idx == 0) ? r.nb_cpus : 0;
      16'h0008: return (idx == 0) ? (r.ram_mb << 20) : 0;
      16'h0019: return (idx == 0) ? 32'h0000_0001 : 32'h5F636667;
      default:  return 0;
    endcase
  endfunction

  rule drive_id;
    r.arch_id_in(32'h0600_0044);
    r.cap_in(32'h0000_0003);
    r.version_in(32'h0001_0000);
    r.data_in(currentWord(r.selector_key, wordIdxR));
    if (clrDmaR) begin
      r.dma_lo_in(0);
      clrDmaR <= False;
    end
  endrule

  interface RegIf regs;
    method ActionValue#(RegRsp#(dw)) access(RegReq#(aw, dw) req);
      Bit#(8) a = truncate(req.addr);
      if (!req.write && a == 8'h00) wordIdxR <= wordIdxR + 1;
      if (req.write && a == 8'h08)  wordIdxR <= 0;
      if (req.write && a == 8'h14) begin
        dmaAddrR <= { r.dma_hi, truncate(req.wdata) };
        clrDmaR  <= True;
      end
      let rsp <- r.regs.access(req);
      return rsp;
    endmethod
  endinterface

  method Bit#(64) lastDmaAddr = dmaAddrR;
endmodule

endpackage

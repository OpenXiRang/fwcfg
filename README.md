# fwcfg

QEMU `qemu,fw-cfg-mmio` firmware configuration selector, data stream, and DMA interface.

## Registers

| Offset | Name | Description |
| :---: | :---: | :---: |
| 0x00 | `data` | 32-bit auto-incrementing read stream for selected entry |
| 0x08 | `selector` | 16-bit key (`0x0000` signature `QEMU`, `0x0001` ID, `0x0005` CPUs, `0x0008` RAM) |
| 0x10 | `dma_hi` | DMA descriptor physical address high |
| 0x14 | `dma_lo` | DMA descriptor physical address low (triggers completion) |


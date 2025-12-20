from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

INSTR_SIZE_BYTES = 5
OP_MASK_7 = (1 << 7) - 1

@dataclass(frozen=True)
class IR:
    op: int
    b: Optional[int] = None

OP_LDC = 37
OP_RDM = 97
OP_WRM = 110
OP_ABS = 68

def _to_u40_le(word: int) -> bytes:
    if word < 0 or word >= (1 << 40):
        raise ValueError("Word out of 40-bit range")
    return word.to_bytes(5, "little", signed=False)

def _from_u40_le(raw5: bytes) -> int:
    if len(raw5) != 5:
        raise ValueError("Need exactly 5 bytes")
    return int.from_bytes(raw5, "little", signed=False)

def encode(ir: IR) -> bytes:
    op = ir.op & OP_MASK_7
    if op == OP_LDC:
        if ir.b is None or ir.b >= (1 << 29):
            raise ValueError("Invalid B for LDC")
        return _to_u40_le(op | (ir.b << 7))
    if op == OP_WRM:
        if ir.b is None or ir.b >= (1 << 25):
            raise ValueError("Invalid B for WRM")
        return _to_u40_le(op | (ir.b << 7))
    if op in (OP_RDM, OP_ABS):
        return _to_u40_le(op)
    raise ValueError("Unknown opcode")

def decode(raw5: bytes) -> IR:
    word = _from_u40_le(raw5)
    op = word & OP_MASK_7
    if op == OP_LDC:
        return IR(op, (word >> 7) & ((1 << 29) - 1))
    if op == OP_WRM:
        return IR(op, (word >> 7) & ((1 << 25) - 1))
    if op in (OP_RDM, OP_ABS):
        return IR(op)
    raise ValueError("Unknown opcode")

from __future__ import annotations

import argparse
from pathlib import Path
import yaml
from uvmlib import IR, encode, OP_LDC, OP_RDM, OP_WRM, OP_ABS

OPS = {
    "LDC": OP_LDC,
    "RDM": OP_RDM,
    "WRM": OP_WRM,
    "ABS": OP_ABS,
}

def main():
    ap = argparse.ArgumentParser(description="UVM assembler (variant 7)")
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--test", action="store_true")
    args = ap.parse_args()

    data = yaml.safe_load(Path(args.src).read_text(encoding="utf-8"))
    program = data["program"]

    blob = bytearray()
    for i, ins in enumerate(program):
        ir = IR(OPS[ins["op"]], ins.get("b"))
        code = encode(ir)
        blob += code
        if args.test:
            print(f"{i}: IR={ir} BYTES={[hex(b) for b in code]}")

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_bytes(blob)
    print(f"Commands: {len(program)}")
    print(f"Binary size: {len(blob)} bytes")

if __name__ == "__main__":
    main()

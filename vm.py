from __future__ import annotations

import argparse
import json
from pathlib import Path
from uvmlib import decode, OP_LDC, OP_RDM, OP_WRM, OP_ABS

MEM_SIZE = 65536

def main():
    ap = argparse.ArgumentParser(description="UVM interpreter (variant 7)")
    ap.add_argument("bin")
    ap.add_argument("dump")
    ap.add_argument("--range", nargs=2, type=int, required=True)
    ap.add_argument("--mem-init")
    ap.add_argument("--test", action="store_true")
    args = ap.parse_args()

    mem = [0] * MEM_SIZE
    if args.mem_init:
        init = json.loads(Path(args.mem_init).read_text())
        for k, v in init.items():
            mem[int(k)] = int(v)

    raw = Path(args.bin).read_bytes()
    acc = 0
    pc = 0

    while pc * 5 < len(raw):
        ir = decode(raw[pc*5:(pc+1)*5])
        if args.test:
            print(f"PC={pc} ACC={acc} IR={ir}")
        if ir.op == OP_LDC:
            acc = ir.b
        elif ir.op == OP_RDM:
            acc = mem[acc]
        elif ir.op == OP_WRM:
            mem[ir.b] = acc
        elif ir.op == OP_ABS:
            acc = abs(acc)
        pc += 1

    s, e = args.range
    dump = {str(i): mem[i] for i in range(s, e+1)}
    Path(args.dump).write_text(json.dumps(dump, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()

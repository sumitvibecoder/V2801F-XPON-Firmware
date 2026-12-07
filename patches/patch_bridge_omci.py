#!/usr/bin/env python3
"""Build the V2801F bridge OMCI binaries from a stock unsquashed rootfs.

Requires:
  - stock files extracted from V2801F_V1.9.0-201104.tar
  - Python 3 with Capstone (pip install capstone)

Patches:
  omci_app
    - VEIP entity id becomes 0x0001 (Nokia/Airtel OLT asks for that id)
    - MacBriPort Create of entity 0x0001 with TPType 0x0b (VEIP UNI) is
      stored as entity 0x0003 so the internet 802.1p mapper can still own
      entity 0x0001; the CreateRsp still reports 0x0001 to the OLT
  libomci_mib.so
    - if the VEIP ethernet port mask is empty, force switch port 0

Usage (from repo root after unsquashing stock firmware):

  python patches/patch_bridge_omci.py \\
      --stock-root /path/to/squashfs-root \\
      --out-dir patches
"""
from __future__ import print_function
import argparse
import os
import struct
import sys

from capstone import Cs, CS_ARCH_MIPS, CS_MODE_MIPS32, CS_MODE_BIG_ENDIAN


def u32(x):
    return struct.pack(">I", x & 0xFFFFFFFF)


def enc_r(op, rs, rt, rd, shamt, funct):
    return (op << 26) | (rs << 21) | (rt << 16) | (rd << 11) | (shamt << 6) | funct


def enc_i(op, rs, rt, imm):
    return (op << 26) | (rs << 21) | (rt << 16) | (imm & 0xFFFF)


def enc_j(target):
    return (2 << 26) | ((target >> 2) & 0x03FFFFFF)


def enc_b(op, rs, rt, pc, target):
    # Realtek MIPS: target = (branch_pc + 4) + (offset << 2)
    off = (target - (pc + 4)) >> 2
    if not -32768 <= off <= 32767:
        raise SystemExit("branch out of range %s -> %s" % (hex(pc), hex(target)))
    return enc_i(op, rs, rt, off)


ZERO, V0, V1, A0, T0, T1, S0, S1, SP = 0, 2, 3, 4, 8, 9, 16, 17, 29


def words(seq):
    return b"".join(u32(x) for x in seq)


def patch_load_size(blob, end_off):
    phoff = struct.unpack(">I", blob[28:32])[0]
    phentsize = struct.unpack(">H", blob[42:44])[0]
    phnum = struct.unpack(">H", blob[44:46])[0]
    for i in range(phnum):
        off = phoff + i * phentsize
        t, o, va, pa, fs, ms, fl, al = struct.unpack(">IIIIIIII", blob[off:off + 32])
        if t == 1 and fl & 1 and o <= 0x14148 < o + fs:
            if end_off >= 0x20000:
                raise SystemExit("cave overlaps the data segment")
            blob[off + 16:off + 24] = struct.pack(">II", end_off - o, end_off - o)
            return
    raise SystemExit("RX load not found")


def disasm(blob, va, file_off, n):
    md = Cs(CS_ARCH_MIPS, CS_MODE_MIPS32 + CS_MODE_BIG_ENDIAN)
    md.skipdata = True
    out = []
    for insn in md.disasm(blob[file_off:file_off + n * 4], va):
        out.append("0x%x:\t%s\t%s" % (insn.address, insn.mnemonic, insn.op_str))
    return out


def build_app(stock_app, app_out):
    blob = bytearray(open(stock_app, "rb").read())
    if blob[0x14148:0x1414C] != b"\x24\x02\x00\x06":
        raise SystemExit("VEIP slot instruction changed")
    blob[0x1414B] = 0x00

    cave1 = 0x41FBC0
    file1 = cave1 - 0x400000
    seq = []
    pc = cave1
    seq.append(enc_i(0x25, S0, S1, 0x0C))
    seq.append(enc_i(0x25, S0, V0, 0x0E))
    seq.append(enc_i(9, ZERO, T0, 47))
    br1 = pc + 12
    seq.append(0)
    seq.append(0)
    seq.append(enc_i(9, ZERO, T0, 1))
    br2 = pc + 24
    seq.append(0)
    seq.append(0)
    seq.append(enc_i(0x24, S0, T1, 0x13))
    seq.append(enc_i(9, ZERO, T0, 0x0B))
    br3 = pc + 40
    seq.append(0)
    seq.append(0)
    seq.append(enc_i(9, ZERO, V0, 3))
    seq.append(enc_i(0x29, S0, V0, 0x0E))
    out1 = pc + 56
    seq[3] = enc_b(5, S1, T0, br1, out1)
    seq[4] = 0
    seq[6] = enc_b(5, V0, T0, br2, out1)
    seq[7] = 0
    seq[10] = enc_b(5, T1, T0, br3, out1)
    seq[11] = 0
    seq.append(enc_j(0x40CA70))
    seq.append(0)
    if len(seq) != 16:
        raise SystemExit("cave1 insns %d" % len(seq))
    blob[file1:file1 + len(seq) * 4] = words(seq)

    if blob[0xCA68:0xCA70] != b"\x96\x11\x00\x0c\x96\x02\x00\x0e":
        raise SystemExit("hook1 bytes changed")
    blob[0xCA68:0xCA70] = words([enc_j(cave1), 0])

    cave2 = cave1 + 72
    file2 = cave2 - 0x400000
    seq = []
    pc = cave2
    seq.append(enc_i(0x25, A0, T0, 0x0C))
    seq.append(enc_i(9, ZERO, T1, 47))
    br1 = pc + 8
    seq.append(0)
    seq.append(0)
    seq.append(enc_i(0x25, A0, T0, 0x0E))
    seq.append(enc_i(9, ZERO, T1, 3))
    br2 = pc + 24
    seq.append(0)
    seq.append(0)
    seq.append(enc_i(0x24, A0, T0, 0x13))
    seq.append(enc_i(9, ZERO, T1, 0x0B))
    br3 = pc + 40
    seq.append(0)
    seq.append(0)
    seq.append(enc_i(9, ZERO, T0, 1))
    seq.append(enc_i(0x29, A0, T0, 0x0E))
    out2 = pc + 56
    seq[2] = enc_b(5, T0, T1, br1, out2)
    seq[3] = 0
    seq[6] = enc_b(5, T0, T1, br2, out2)
    seq[7] = 0
    seq[10] = enc_b(5, T0, T1, br3, out2)
    seq[11] = 0
    seq.append(enc_i(9, SP, SP, 0xFFC0))
    seq.append(enc_i(0x2B, SP, 31, 0x3C))
    seq.append(enc_j(0x40F820))
    seq.append(0)
    blob[file2:file2 + len(seq) * 4] = words(seq)
    end = file2 + len(seq) * 4
    if blob[0xF818:0xF820] != b"\x27\xbd\xff\xc0\xaf\xbf\x00\x3c":
        raise SystemExit("hook2 bytes changed")
    blob[0xF818:0xF820] = words([enc_j(cave2), 0])
    patch_load_size(blob, end)
    open(app_out, "wb").write(blob)
    print("APP", app_out, end)
    print("\n".join(disasm(blob, cave1, file1, 18)))
    print("---")
    print("\n".join(disasm(blob, cave2, file2, 17)))


def build_mib(stock_mib, mib_out):
    blob = bytearray(open(stock_mib, "rb").read())
    if blob[0x26250:0x26258] != b"\x00\x00\x10\x21\x8f\xbf\x00\x4c":
        raise SystemExit("mask site changed")
    cave = 0x348C0
    seq = []
    pc = cave
    seq.append(enc_i(0x23, S1, V1, 0))
    br = pc + 4
    seq.append(0)
    seq.append(0)
    seq.append(enc_i(9, ZERO, V1, 1))
    seq.append(enc_i(0x2B, S1, V1, 0))
    out = pc + 20
    seq[1] = enc_b(5, V1, ZERO, br, out)
    seq[2] = 0
    seq.append(enc_r(0, ZERO, ZERO, V0, 0, 0x21))
    ret = pc + 24
    seq.append(enc_b(4, ZERO, ZERO, ret, 0x26258))
    seq.append(0)
    blob[cave:cave + len(seq) * 4] = words(seq)
    blob[0x26250:0x26254] = u32(enc_b(4, ZERO, ZERO, 0x26250, cave))
    phoff = struct.unpack(">I", blob[28:32])[0]
    phentsize = struct.unpack(">H", blob[42:44])[0]
    phnum = struct.unpack(">H", blob[44:46])[0]
    for i in range(phnum):
        off = phoff + i * phentsize
        t, o, va, pa, fs, ms, fl, al = struct.unpack(">IIIIIIII", blob[off:off + 32])
        if t == 1 and o == 0 and (fl & 1):
            new = cave + len(seq) * 4
            if new > 0x35000:
                raise SystemExit("mib cave overlaps next segment")
            blob[off + 16:off + 24] = struct.pack(">II", new, new)
            break
    open(mib_out, "wb").write(blob)
    print("MIB", mib_out)
    print("\n".join(disasm(blob, cave, cave, 9)))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stock-root", required=True, help="unsquashed stock squashfs-root")
    ap.add_argument("--out-dir", default="patches", help="output directory")
    args = ap.parse_args()
    stock_app = os.path.join(args.stock_root, "bin", "omci_app")
    stock_mib = os.path.join(args.stock_root, "lib", "libomci_mib.so")
    if not os.path.isfile(stock_app) or not os.path.isfile(stock_mib):
        raise SystemExit("stock omci_app / libomci_mib.so not found under %s" % args.stock_root)
    os.makedirs(args.out_dir, exist_ok=True)
    build_app(stock_app, os.path.join(args.out_dir, "omci_app.bridge"))
    build_mib(stock_mib, os.path.join(args.out_dir, "libomci_mib.bridge.so"))


if __name__ == "__main__":
    main()

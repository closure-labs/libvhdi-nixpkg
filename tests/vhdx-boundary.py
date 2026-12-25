#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Build sparse MS-VHDX fixtures and exercise the installed reader at a BAT gap."""
from pathlib import Path
from struct import pack, pack_into
from subprocess import run
from tempfile import TemporaryDirectory
from uuid import UUID
import sys

KIB = 1024
MIB = 1024 * KIB
BLOCK = 2 * MIB
REGION_BAT = "2dc27766-f623-4200-9d64-115e9bfd4a08"
REGION_METADATA = "8b7ca206-4790-4b9a-b8fe-575f050f886e"


def guid(value):
    return UUID(value).bytes_le


def checksum(record):
    # MS-VHDX uses reflected CRC-32C with the checksum field zeroed.
    crc = 0xFFFFFFFF
    for byte in record:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0x82F63B78 if crc & 1 else 0)
    pack_into("<I", record, 4, crc ^ 0xFFFFFFFF)
    return record


def header(sequence):
    data = bytearray(4096)
    pack_into("<4sIQ16s16s16sHHIQ", data, 0, b"head", 0, sequence,
              UUID(int=1).bytes_le, UUID(int=2).bytes_le, bytes(16), 0, 1, MIB, MIB)
    return checksum(data)


def regions():
    data = bytearray(64 * KIB)
    pack_into("<4sIII", data, 0, b"regi", 0, 2, 0)
    pack_into("<16sQII", data, 16, guid(REGION_BAT), 3 * MIB, MIB, 1)
    pack_into("<16sQII", data, 48, guid(REGION_METADATA), 2 * MIB, MIB, 1)
    return checksum(data)


def metadata(size, sector, fixed):
    # File parameters, virtual size, virtual disk ID and sector sizes.
    entries = [
        ("caa16737-fa36-4d43-b3b6-33f0aa44e76b", pack("<II", BLOCK, int(fixed)), 4),
        ("2fa54224-cd1b-4876-b211-5dbed83bf4b8", pack("<Q", size), 6),
        ("beca12ab-b2e6-4523-93ef-c309e000c746", UUID(int=3).bytes_le, 6),
        ("8141bf1d-a96f-4709-ba47-f233a8faab5f", pack("<I", sector), 6),
        ("cda348c7-445d-4471-9cc9-e9885251c556", pack("<I", 4096), 6),
    ]
    data = bytearray(64 * KIB)
    pack_into("<8sHH", data, 0, b"metadata", 0, len(entries))
    for index, (key, value, flags) in enumerate(entries):
        pack_into("<16sIIII", data, 32 + 32 * index, guid(key), len(data), len(value), flags, 0)
        data.extend(value)
    return data


def fixture(path, sector, fixed):
    # One sector bitmap describes 2**23 logical sectors. Both fixed and
    # dynamic disks reserve a BAT slot for it between adjacent chunks.
    boundary = sector << 23
    size = boundary + 2 * BLOCK
    chunk = boundary // BLOCK
    payload = 4 * MIB
    with path.open("xb") as image:
        image.write(b"vhdxfile" + "Closure Labs".encode("utf-16-le"))
        for sequence in (1, 2):
            image.seek(sequence * 64 * KIB)
            image.write(header(sequence))
        table = regions()
        image.seek(192 * KIB)
        image.write(table * 2)
        image.seek(2 * MIB)
        image.write(metadata(size, sector, fixed))
        image.seek(3 * MIB)
        for i in range(size // BLOCK):
            if i == chunk:
                image.write(bytes(8))
            present = fixed or i >= chunk - 1
            image.write(pack("<Q", (payload + i * BLOCK) | 6 if present else 0))
        image.truncate(payload + size)
        for at, byte in [(boundary - sector, b"A"), (boundary, b"B"),
                         (boundary + BLOCK, b"C")]:
            image.seek(payload + at)
            image.write(byte * sector)
    if path.stat().st_blocks * 512 > 4 * MIB:
        raise RuntimeError("Fixture filesystem must support sparse files")


def main(reader):
    failed = []
    with TemporaryDirectory() as work:
        path = Path(work) / "boundary.vhdx"
        for fixed in (False, True):
            for sector in (512, 4096):
                fixture(path, sector, fixed)
                name = f"{'fixed' if fixed else 'dynamic'}, {sector}-byte sectors"
                result = run([reader, path, str(sector), "fixed" if fixed else "dynamic"])
                print(name, "PASS" if result.returncode == 0 else "FAIL", flush=True)
                if result.returncode:
                    failed.append(name)
                path.unlink()
    if failed:
        raise SystemExit("VHDX boundary regression: " + ", ".join(failed))


if __name__ == "__main__":
    main(sys.argv[1])

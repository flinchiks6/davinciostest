#!/usr/bin/env python3
"""Verify the davinci boot partition's size and AVB footer.

This is a structural check only. It does not establish that the phone has a
compatible partition layout or that the image will boot on hardware.
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

BOOT_PARTITION_SIZE = 134_217_728  # 128 MiB, davinci BOARD_BOOTIMAGE_PARTITION_SIZE
PAGE_SIZE = 4096


def u32le(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def u32be(data: bytes, offset: int) -> int:
    return struct.unpack_from(">I", data, offset)[0]


def u64be(data: bytes, offset: int) -> int:
    return struct.unpack_from(">Q", data, offset)[0]


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(f"usage: {argv[0]} boot.img", file=sys.stderr)
        return 2

    path = Path(argv[1])
    errors: list[str] = []

    def check(condition: bool, message: str) -> None:
        if not condition:
            errors.append(message)

    try:
        size = path.stat().st_size
        with path.open("rb") as image:
            header = image.read(PAGE_SIZE)
            check(len(header) >= 1660, "boot header is truncated")
            check(header[:8] == b"ANDROID!", "missing ANDROID! boot magic")
            if len(header) >= 1660:
                check(u32le(header, 36) == PAGE_SIZE,
                      f"expected page size {PAGE_SIZE}, got {u32le(header, 36)}")
                check(u32le(header, 40) == 2,
                      f"expected boot header v2, got {u32le(header, 40)}")
                check(u32le(header, 1648) > 0, "DTB is missing from boot header")

            check(size == BOOT_PARTITION_SIZE,
                  f"boot.img is {size} bytes; expected {BOOT_PARTITION_SIZE} "
                  "(128 MiB)")

            image.seek(-64, 2)
            footer = image.read(64)
            check(len(footer) == 64 and footer[:4] == b"AVBf",
                  "missing AVB hash footer (AVBf) at the end of boot.img")

            if len(footer) == 64 and footer[:4] == b"AVBf":
                original_size = u64be(footer, 12)
                vbmeta_offset = u64be(footer, 20)
                vbmeta_size = u64be(footer, 28)
                check(original_size > 0, "AVB footer has no original image size")
                check(vbmeta_offset >= original_size,
                      "AVB VBMeta starts before the original boot image")
                check(vbmeta_offset % PAGE_SIZE == 0,
                      "AVB VBMeta offset is not page aligned")
                check(vbmeta_size > 0, "AVB footer has no VBMeta size")

                padded_vbmeta_size = ((vbmeta_size + PAGE_SIZE - 1) // PAGE_SIZE) * PAGE_SIZE
                check(vbmeta_offset + padded_vbmeta_size + PAGE_SIZE <= size,
                      "AVB VBMeta/footer layout exceeds boot.img")

                if vbmeta_offset + 256 <= size:
                    image.seek(vbmeta_offset)
                    vbmeta = image.read(256)
                    check(vbmeta[:4] == b"AVB0",
                          "AVB footer does not point to an AVB0 VBMeta header")
                    if len(vbmeta) == 256 and vbmeta[:4] == b"AVB0":
                        algorithm = u32be(vbmeta, 28)
                        flags = u32be(vbmeta, 120)
                        print(f"embedded VBMeta: algorithm={algorithm}, flags=0x{flags:x}")
                else:
                    check(False, "AVB VBMeta offset is outside boot.img")
    except (OSError, struct.error) as exc:
        errors.append(f"could not parse {path}: {exc}")

    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1

    print(f"OK: {path} is {BOOT_PARTITION_SIZE} bytes with a valid AVB footer")
    print("Structural check only; hardware boot and partition layout are not verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

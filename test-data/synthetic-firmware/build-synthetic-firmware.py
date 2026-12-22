#!/usr/bin/env python3
"""Build synthetic, fully-free firmware images that prove a machine boots.

Most machines here need their manufacturer's ROM to reach a prompt, and that
ROM cannot be copied to a public CI runner. So the claim that matters most —
"does this machine start at all" — is the one public CI can least often
check.

A synthetic firmware image answers a weaker but real version of it. Every
machine crate takes its ROM as bytes, so the ROM socket can hold code this
project wrote. That proves the reset vector is fetched, the ROM is readable
where the memory map says it is, the CPU executes, the video chip takes its
programming, and a frame reaches the framebuffer.

**It does not prove the manufacturer's firmware boots.** That is a different
and stronger claim, available only where the real ROM may be distributed —
the Sinclair and Amstrad line, which boots its own firmware in CI. The two
should be worded differently wherever they are reported.

## The ZX81 images

A firmware image that generates a picture the way the hardware does, a
second image that shows which keyboard row is pressed, and a control image
that writes no display file and renders nothing.

`--check` rebuilds the images and compares them with the committed files
instead of writing, for CI.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).parent

def _sinclair_zx_rom(size: int, char_page: int, with_program: bool) -> bytes:
    """ZX81 (8 KiB, `I=$1E`), and the ZX80's control image.

    ## What this proves

    On real hardware the *CPU* generates the picture: the Z80 executes
    through the display file while the ULA forces NOPs and turns the fetched
    bytes into video. The ZX81 in this workspace does not model that yet —
    it renders the display file from the `D_FILE` pointer at `$400C` — so a
    ZX81 pass proves the CPU executed and those writes landed, not that
    display generation works.

    The ZX80 no longer uses this: it models the mechanism, so an image that
    writes a display file without executing one renders nothing at all. See
    `sinclair_zx80` for the image that drives it, and note that this
    function still builds the ZX80 *control*, whose whole job is to write no
    display file and render nothing.

    ## Why the program sets `I`

    Character bitmaps live at `I << 8 | char << 3 | line`, exactly as on
    hardware, so the firmware has to point `I` at a character set before
    anything legible appears. This image sets `I` to the page the real ROMs
    use, and the ROM is zero-filled there — so glyph 0 is blank, and the
    display file is written with `$80`: glyph 0 *inverted*, solid only
    because inverting blank sets every pixel.

    That makes the test depend on two separate things the firmware must do,
    setting `I` and writing the display file, and on neither of them being
    true by accident. A glyph that was already solid in ROM would light the
    screen with the CPU switched off.

    Before #1030 the character address was hardcoded to `$0000` and this
    image was built around that, putting a `jp` at `$0000` to keep a blank
    glyph nearby. It no longer needs the trick, and it exercises `I`
    instead.
    """
    rom = bytearray(b"\x00" * size)      # zero-filled: glyph 0 is blank
    if not with_program:
        rom[0:2] = bytes([0x18, 0xFE])    # jr $ — sets no I, writes no D_FILE
        return bytes(rom)
    code = bytearray()
    code += bytes([0xF3])                     # di
    code += bytes([0x3E, char_page])          # ld a,$1E / $0E
    code += bytes([0xED, 0x47])               # ld i,a
    code += bytes([0x21, 0x00, 0x41])         # ld hl,$4100
    code += bytes([0x22, 0x0C, 0x40])         # ld ($400C),hl    D_FILE pointer
    code += bytes([0x36, 0x76])               # ld (hl),$76      leading NEWLINE
    code += bytes([0x23])                     # inc hl
    code += bytes([0x06, 24])                 # ld b,24          rows
    row = len(code)
    code += bytes([0x0E, 32])                 # ld c,32          columns
    col = len(code)
    code += bytes([0x36, 0x80])               # ld (hl),$80      glyph 0 inverted
    code += bytes([0x23, 0x0D])               # inc hl ; dec c
    code += bytes([0x20, (col - (len(code) + 2)) & 0xFF])   # jr nz,col
    code += bytes([0x36, 0x76])               # ld (hl),$76      NEWLINE
    code += bytes([0x23])                     # inc hl
    code += bytes([0x10, (row - (len(code) + 2)) & 0xFF])   # djnz row
    code += bytes([0x18, 0xFE])               # jr $
    rom[0:len(code)] = code
    return bytes(rom)


# Assembled from `sinclair-zx81-display.asm` in this directory. To change the
# display routine, edit the assembly and regenerate:
#
#     asm198x asm --dialect pasmonext --cpu z80 sinclair-zx81-display.asm -o out.bin
#
# then paste the bytes here. The rendering assertions in
# `synthetic_firmware_boot.rs` are what catch a bad paste — a wrong byte here
# shows up as a blank or ragged screen.
_ZX81_DISPLAY_CODE = bytes([
    0xC3, 0x80, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xED, 0x45, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xF3, 0x31, 0x00, 0x70,
    0x3E, 0x1E, 0xED, 0x47, 0x21, 0x00, 0x5A, 0x06, 0x37, 0xCD, 0xCF, 0x00,
    0x21, 0x80, 0x5A, 0x06, 0x28, 0xCD, 0xCF, 0x00, 0x21, 0x00, 0x41, 0x36,
    0x76, 0x23, 0x06, 0xC0, 0x0E, 0x20, 0x36, 0x80, 0x23, 0x0D, 0x20, 0xFA,
    0x36, 0x76, 0x23, 0x10, 0xF3, 0x36, 0xC9, 0xD3, 0xFE, 0x21, 0x00, 0xDA,
    0xCD, 0xD7, 0x00, 0x21, 0x00, 0xC1, 0xCD, 0xD7, 0x00, 0x21, 0x80, 0xDA,
    0xCD, 0xD7, 0x00, 0xD3, 0xFD, 0xDB, 0xFE, 0x06, 0x64, 0x10, 0xFE, 0xD3,
    0xFF, 0x18, 0xE0, 0x36, 0x76, 0x23, 0x10, 0xFB, 0x36, 0xC9, 0xC9, 0xE9,
])


def sinclair_zx81() -> bytes:
    """ZX81 firmware that generates a picture the way the hardware does.

    ## What this proves

    The ZX81 has no frame buffer: the CPU executes through the display file
    while the ULA forces NOPs and turns the fetched bytes into pixels.
    Firmware that merely writes a display file and spins therefore renders
    **nothing at all** — which is what this image used to do, and why its
    test could pass against an emulator with no display generation in it.

    This one runs a real display routine, driven by the ULA's NMI line
    clock the way Sinclair's ROM is. See the assembly for the timing, which
    is measured rather than reasoned.

    The result is a solid 256x192 block: 24 rows of 32 glyphs, each `$80` —
    glyph 0 inverted. The ROM is zero-filled, so glyph 0 is blank and
    inverting it sets every pixel. A glyph already solid in ROM would light
    the screen with the CPU switched off; this way the test depends on `I`
    being set, on the display file being written, *and* on the CPU executing
    it through the ULA.
    """
    rom = bytearray(b"\x00" * 0x2000)     # zero-filled: glyph 0 is blank
    rom[0:len(_ZX81_DISPLAY_CODE)] = _ZX81_DISPLAY_CODE
    return bytes(rom)


# Assembled from `sinclair-zx81-keyboard.asm` in this directory, the same way
# as the display image beside it.
_ZX81_KEYBOARD_CODE = bytes([
    0xC3, 0x80, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xED, 0x45, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xF3, 0x31, 0x00, 0x70,
    0x3E, 0x1E, 0xED, 0x47, 0x21, 0x00, 0x5A, 0x06, 0x37, 0xCD, 0x1C, 0x01,
    0x21, 0x80, 0x5A, 0x06, 0x28, 0xCD, 0x1C, 0x01, 0x21, 0x00, 0x41, 0x36,
    0x76, 0x23, 0x06, 0xC0, 0x0E, 0x20, 0x36, 0x00, 0x23, 0x0D, 0x20, 0xFA,
    0x36, 0x76, 0x23, 0x10, 0xF3, 0x36, 0xC9, 0x3E, 0xFF, 0x32, 0x00, 0x5B,
    0xCD, 0xE4, 0x00, 0x3A, 0x00, 0x5B, 0xBA, 0x28, 0x07, 0x7A, 0x32, 0x00,
    0x5B, 0xCD, 0xFE, 0x00, 0xD3, 0xFE, 0x21, 0x00, 0xDA, 0xCD, 0x24, 0x01,
    0x21, 0x00, 0xC1, 0xCD, 0x24, 0x01, 0x21, 0x80, 0xDA, 0xCD, 0x24, 0x01,
    0xD3, 0xFD, 0xDB, 0xFE, 0x06, 0x64, 0x10, 0xFE, 0xD3, 0xFF, 0x18, 0xD0,
    0x01, 0xFE, 0xFE, 0x16, 0x00, 0x1E, 0x08, 0xED, 0x78, 0x2F, 0xE6, 0x1F,
    0x28, 0x03, 0x37, 0x18, 0x01, 0xB7, 0xCB, 0x12, 0xCB, 0x00, 0x1D, 0x20,
    0xEE, 0xC9, 0x21, 0x01, 0x41, 0x0E, 0x08, 0xCB, 0x12, 0x3E, 0x00, 0x30,
    0x02, 0x3E, 0x80, 0x06, 0x08, 0xC5, 0x06, 0x20, 0x77, 0x23, 0x10, 0xFC,
    0x23, 0xC1, 0x10, 0xF5, 0x0D, 0x20, 0xE8, 0xC9, 0x36, 0x76, 0x23, 0x10,
    0xFB, 0x36, 0xC9, 0xC9, 0xE9,
])


def sinclair_zx81_keyboard() -> bytes:
    """ZX81 firmware that shows which keyboard row is being pressed.

    #1041 was the ZX81 ignoring every key, and it was downstream of #1032:
    nothing was wrong with the keyboard code, but the ROM never reached the
    state where it processes input. Only an end-to-end test could see that,
    and the one that exists needs Sinclair's ROM, which cannot be staged on a
    runner. This is the part that can.

    One character row per keyboard row: press anything in row N and character
    row N goes solid. Row *selection* is what that tests — a machine
    returning the same byte for every row would light the wrong band, or all
    of them, and a test that only counted ink would pass it.
    """
    rom = bytearray(b"\x00" * 0x2000)     # zero-filled: glyph 0 is blank
    rom[0:len(_ZX81_KEYBOARD_CODE)] = _ZX81_KEYBOARD_CODE
    return bytes(rom)


def sinclair_zx81_control() -> bytes:
    return _sinclair_zx_rom(0x2000, 0x1E, False)


# name -> builder.
IMAGES = {
    "sinclair-zx81.rom": sinclair_zx81,
    "sinclair-zx81-control.rom": sinclair_zx81_control,
    "sinclair-zx81-keyboard.rom": sinclair_zx81_keyboard,
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=HERE)
    parser.add_argument(
        "--check",
        action="store_true",
        help="rebuild and compare with the committed images instead of writing",
    )
    args = parser.parse_args()

    drifted = []
    for name, builder in sorted(IMAGES.items()):
        path = args.out_dir / name
        image = builder()
        if args.check:
            current = path.read_bytes() if path.exists() else b""
            if current != image:
                drifted.append(name)
        else:
            path.write_bytes(image)
            print(f"wrote {path} ({len(image)} bytes)")

    if drifted:
        print(f"synthetic firmware images have drifted: {', '.join(drifted)}", file=sys.stderr)
        print(
            "Run `python3 test-data/synthetic-firmware/build-synthetic-firmware.py` and commit.",
            file=sys.stderr,
        )
        return 1
    if args.check:
        print(f"synthetic firmware images are current ({len(IMAGES)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

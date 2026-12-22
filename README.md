# sinclair-zx81

The Sinclair ZX81 family: shared wiring, the ZX81 and Timex TS1000 boards, and
a headless runtime, as Rust crates you can use on their own.

| Crate | Registry |
|---|---|
| [`emu198x-common-sinclair-zx81`](https://github.com/emu198x/sinclair-zx81/tree/main/crates/emu198x-common-sinclair-zx81) | [crates.io](https://crates.io/crates/emu198x-common-sinclair-zx81) |
| [`emu198x-machine-sinclair-zx81`](https://github.com/emu198x/sinclair-zx81/tree/main/crates/emu198x-machine-sinclair-zx81) | [crates.io](https://crates.io/crates/emu198x-machine-sinclair-zx81) |
| [`emu198x-machine-timex-ts1000`](https://github.com/emu198x/sinclair-zx81/tree/main/crates/emu198x-machine-timex-ts1000) | [crates.io](https://crates.io/crates/emu198x-machine-timex-ts1000) |
| [`emu198x-runtime-sinclair-zx81`](https://github.com/emu198x/sinclair-zx81/tree/main/crates/emu198x-runtime-sinclair-zx81) | [crates.io](https://crates.io/crates/emu198x-runtime-sinclair-zx81) |

Part of [Emu198x](https://emu198x.github.io/), a family of cycle-accurate
retro-computing emulators. The Emu198x ZX81 binary and the browser fleet use
these crates.

## What it models

This is a whole machine, not one chip. The ZX81 has no frame buffer and no
display chip in the ordinary sense. The ULA raises NMI once a scan line, the
ROM's handler executes a `HALT`, and the CPU then runs through the display
file while the ULA forces each byte to a `NOP` and shifts the character it
names out to the screen. The crates model that mechanism, including FAST and
SLOW mode, pseudo hi-res and WRX.

- **`emu198x-common-sinclair-zx81`** holds the shared wiring and state: a
  Z80A at 3.25 MHz, an 8 KB ROM, 1 KB of RAM or 16 KB with the RAM pack, the
  ULA's display generation and NMI generator, the 8 by 5 keyboard matrix, the
  cassette pulse encoding, and three true hi-res boards on the expansion
  edge: the Memotech HRG, the Quicksilva hi-res board and the G007. The ROM
  is supplied by the caller. The machine has no sound chip. Its sound is the
  one ULA pin that carries both video and tape output.
- **`emu198x-machine-sinclair-zx81`** fixes one physical board: the ZX81,
  50 Hz.
- **`emu198x-machine-timex-ts1000`** fixes the Timex TS1000, 60 Hz.
- **`emu198x-runtime-sinclair-zx81`** is the headless runtime: the three
  profiles (`sinclair-zx81`, `sinclair-zx81-16k` and `timex-ts1000`),
  snapshots, tape loading and typing.

The two boards differ by one strap, which the crates model. The ULA is the
same part. The ROM is the caller's, and I have not checked whether different
ROM versions behave differently.

The runtime recognises the ROMs in MAME's `zx81` and `ts1000` sets by checksum,
so it finds them in the ROM directory as zips or loose files under any name.

## Using it

```rust
use emu198x_machine_sinclair_zx81::Zx81;

// A blank 8 KB ROM and 1 KB of RAM. A real ZX81 ROM goes here.
let mut zx81 = Zx81::new(vec![0; 8192], 1024).expect("ROM is 8192 bytes");
zx81.run_frame();
assert_eq!(zx81.frame_count(), 1);
```

The [API documentation](https://docs.rs/emu198x-machine-sinclair-zx81) is on
docs.rs. The other crates are documented at
[`emu198x-common-sinclair-zx81`](https://docs.rs/emu198x-common-sinclair-zx81),
[`emu198x-machine-timex-ts1000`](https://docs.rs/emu198x-machine-timex-ts1000)
and
[`emu198x-runtime-sinclair-zx81`](https://docs.rs/emu198x-runtime-sinclair-zx81).

## How it is checked

Each row is a test file in the
[`tests/` folders](https://github.com/emu198x/sinclair-zx81/tree/main/crates).
No test here compares the crates with a recording from a real ZX81. Where a
row names another emulator, that is an implementation, not a measurement of
hardware. The manufacturer's ROM cannot be copied to a public runner, so
tests that need it are ignored or skip when none is staged.

| Area | Checked against |
|---|---|
| Boot with synthetic firmware, and keyboard row selection with a second synthetic image (common) | Project-owned firmware, built from `test-data/synthetic-firmware/`; proves the bus-driven display path and no hardware source |
| Boot to the power-on screen with the real ROM (common) | The real ROM's own behaviour; needs a ROM |
| Boot screen, golden frame (common) | A committed PNG of Emu198x output: a regression baseline, not an accuracy reference by itself |
| Boot screen text area, 256x192 (common) | MAME 0.289, pixel-identical; runs only when a capture is supplied |
| Boot screen, per scan line, and a generated WRX fixture (common) | ZEsarUX; runs only when a capture is supplied |
| WRX hi-res driven by a real program (common) | Structure only: 24 consecutive pages of `I` and a fully painted area. Needs a ROM and a WRX program |
| Sound, as the line sync and the `SAVE` waveform on one pin (common) | Thomasson, *The Ins and Outs of the TS1000 & ZX81*, page 13; needs a ROM |
| `SAVE` then `LOAD` round trip (common) | The ROM's own `SAVE` and `LOAD`; pulse timings were measured from the ROM saving an empty program; needs a ROM |
| CPU rate (common) | The cost of `NOP` against a known figure; no source named |
| Board identity and the 50 Hz or 60 Hz strap (machine crates) | Synthetic firmware and a probe program; no source named |
| RAM configurations, snapshot round trip, profile restore, variants, display region (runtime) | The crate's own behaviour; no source named |
| Original board states (runtime) | Output captured from the engine before it was split into these crates, replayed exactly. It freezes existing behaviour and does not certify it |

The tests that read a capture refer to scripts under `tools/` that are not
in this repository.

## Known accuracy bugs

Every Emu198x chip shares one issue tracker, in the
[emulator's repository](https://github.com/emu198x/emu198x/issues?q=is%3Aissue%20is%3Aopen%20label%3Achip%3Asinclair-zx81),
where this machine's issues carry the `chip:sinclair-zx81` label. This list
was last checked against it on 10 December 2026.

No accuracy bugs are open against these crates.

## Uncertainties

These are places where I don't know that the crates are right.

- **Which port bit carries the 50 Hz or 60 Hz strap.** Thomasson (page 42)
  puts it on bit 5 and calls bit 6 a "tape data available" flag. The shipped ROM
  moves `MARGIN` with bit 6 alone, so the crate follows the ROM.
- **The idle level of the cassette input.** The crate keeps the value the
  port has always returned. The source says the idle level is unverified.
- **Where the picture sits across the line.** MAME puts the ZX81 text at
  x=54. ZEsarUX puts it at x=50. The source calls this contradictory
  reference-emulator evidence. The crate keeps MAME's full 384-pixel line.
  Neither emulator is a measurement of hardware.
- **The hi-res boards.** No source in the reference library describes the
  Memotech HRG, the Quicksilva board or the G007; it only names them. The
  decode follows EightyOne, the one emulator that models all three. Where a
  detail is EightyOne's own reading and not a stated fact, the source says
  so. The boards' EPROM firmware is not supplied, and the tests drive the
  boards without it.
- **Pixel-exact WRX output.** The WRX test checks structure, not pixels. The
  source says pixel-exact correctness needs a reference, and MAME cannot be
  one because its ZX81 driver implements only the character path. A WRX
  comparison with ZEsarUX exists as an opt-in test that needs a capture.
- **The host frame budget.** The settled frame lengths (64,166 and 54,230
  T-states) were measured against the stock ROM in SLOW mode and nothing
  wider. A program that drives its own sync near the 52,000 T-state minimum
  would still double-step.

## Not modelled

- **The picture on the audio pin.** The pin carries the picture as well as
  sync and tape. The crate outputs the sync structure only, because the 6.5
  MHz pixel clock would alias against a 48 kHz sink.

## Reporting a difference from real hardware

Open an issue on
[emu198x/emu198x](https://github.com/emu198x/emu198x/issues/new/choose),
whether you use these crates on their own or inside the emulator. This
repository takes pull requests but not issues, so that every report is in
one place and nobody has to know which chip is at fault before filing.

The most useful reports name the ZX81 or TS1000 board and ROM, include the
program or key sequence, and say what real hardware does and how you know: a
manual page, a recording, or a measurement.

## Contributing

See the [contributing guide](https://github.com/emu198x/.github/blob/main/CONTRIBUTING.md).
A fix should cite the hardware source it follows and come with a test that
fails without it.

## Releases and licence

Each crate is versioned on its own and bumps only when it changes; see the
changelog in each crate's folder, for example the
[common crate's](https://github.com/emu198x/sinclair-zx81/blob/main/crates/emu198x-common-sinclair-zx81/CHANGELOG.md).
Releases go through release-plz: merging its release pull request tags the
crates and publishes them.

Licensed GPL-2.0-or-later.

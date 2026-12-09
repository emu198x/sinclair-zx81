# sinclair-zx81

The Sinclair ZX81 family: shared ZX81 wiring, the ZX81 and Timex TS1000 boards, and the headless runtime.

| Crate | Registry |
|---|---|
| [`emu198x-common-sinclair-zx81`](crates/emu198x-common-sinclair-zx81) | [crates.io](https://crates.io/crates/emu198x-common-sinclair-zx81) |
| [`emu198x-machine-sinclair-zx81`](crates/emu198x-machine-sinclair-zx81) | [crates.io](https://crates.io/crates/emu198x-machine-sinclair-zx81) |
| [`emu198x-machine-timex-ts1000`](crates/emu198x-machine-timex-ts1000) | [crates.io](https://crates.io/crates/emu198x-machine-timex-ts1000) |
| [`emu198x-runtime-sinclair-zx81`](crates/emu198x-runtime-sinclair-zx81) | [crates.io](https://crates.io/crates/emu198x-runtime-sinclair-zx81) |

Part of [Emu198x](https://github.com/emu198x/emu198x), a family of
cycle-accurate retro-computing emulators. Used by the Emu198x ZX81 binary and the browser fleet.

Each crate is versioned on its own and bumps only when it changes. Releases go
through release-plz: merging its release pull request tags the crate and
publishes it.

Licensed GPL-2.0-or-later.

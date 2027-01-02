# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.54.3](https://github.com/emu198x/sinclair-zx81/compare/emu198x-runtime-sinclair-zx81-v0.54.2...emu198x-runtime-sinclair-zx81-v0.54.3) - 2027-01-02

### Fixed

- type long lines into BASIC without losing characters

## [0.54.2](https://github.com/emu198x/sinclair-zx81/compare/emu198x-runtime-sinclair-zx81-v0.54.1...emu198x-runtime-sinclair-zx81-v0.54.2) - 2026-12-30

### Performance

- run the ZX81 with a fifth less processor time

## [0.54.1](https://github.com/emu198x/sinclair-zx81/compare/emu198x-runtime-sinclair-zx81-v0.54.0...emu198x-runtime-sinclair-zx81-v0.54.1) - 2026-12-30

### Performance

- run the ZX81 with 67% less processor time

## [0.54.0](https://github.com/emu198x/sinclair-zx81/compare/emu198x-runtime-sinclair-zx81-v0.53.3...emu198x-runtime-sinclair-zx81-v0.54.0) - 2026-12-22

### Added

- [**breaking**] recognise ROMs by checksum and move to shell 0.45

### Changed

- First release under the `emu198x-runtime-sinclair-zx81` name. Until now the crate was
  `runtime-sinclair-zx81`, versioned with the Emu198x suite and unpublished.
- Advance live-machine snapshots to version 3 and rehydrate the Z80 walker sequence before resumed execution; version 2 cannot preserve accepted interrupt response identity

## [0.2.0](https://github.com/emu198x/emu198x/releases/tag/runtime-sinclair-zx81-v0.2.0) - 2026-06-04

### Added

- Z80 group on the shared debug tools (9 machines + Sord M5)
- *(zx80, zx81)* operational parity — runtime crates, MCP servers, shell-backed scripts

### Other

- *(release)* independent per-machine versioning, baseline 0.2.0
- rustfmt the workspace clean
- workspace clippy autofix sweep

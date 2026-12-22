//! The published dumps of the ZX81 firmware, by chip, size and SHA-1.
//!
//! The names and checksums are those of MAME's ROM sets `zx81` and `ts1000`.
//! `emu198x-shell` finds a chip by them whatever its file is called, on its own
//! or in a set's zip.

use emu198x_shell::{DumpPart, KnownFirmware};

use crate::profiles::{Model, ROM_FIRMWARE_ID};

const FIRST: DumpPart = DumpPart::whole(
    "zx81.rom",
    0x2000,
    "a0ade36540561cc1691bb6f0c42ceae12484a102",
);
const SECOND: DumpPart = DumpPart::whole(
    "zx81a.rom",
    0x2000,
    "7b143ee964e9ada89d1f9e88f0bd48d919184cfc",
);
const THIRD: DumpPart = DumpPart::whole(
    "zx81b.rom",
    0x2000,
    "c6d8e06cb936989f6e1cc7a56d1f092da854a515",
);

/// Newest first.
const ZX81: &[KnownFirmware] = &[
    KnownFirmware::new(ROM_FIRMWARE_ID, &[THIRD]),
    KnownFirmware::new(ROM_FIRMWARE_ID, &[SECOND]),
    KnownFirmware::new(ROM_FIRMWARE_ID, &[FIRST]),
];

/// Timex's machine has the second revision.
const TS1000: &[KnownFirmware] = &[
    KnownFirmware::new(ROM_FIRMWARE_ID, &[SECOND]),
    KnownFirmware::new(ROM_FIRMWARE_ID, &[THIRD]),
    KnownFirmware::new(ROM_FIRMWARE_ID, &[FIRST]),
];

pub(crate) const fn known_firmware(model: Model) -> &'static [KnownFirmware] {
    match model {
        Model::Zx81 | Model::Zx81Ram16k => ZX81,
        Model::Ts1000 => TS1000,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_dump_is_for_an_image_its_model_takes() {
        for model in Model::ALL {
            let sources = model.firmware_sources();
            for entry in known_firmware(model) {
                assert!(
                    sources.iter().any(|source| source.id == entry.id),
                    "{model:?}: {}",
                    entry.id
                );
                assert_eq!(entry.image_size(), 0x2000, "{model:?}: {}", entry.id);
                for part in entry.parts {
                    assert!(part.offset + part.length <= part.size, "{}", part.chip);
                    assert_eq!(part.sha1.len(), 40, "{}", part.chip);
                }
            }
        }
    }
}

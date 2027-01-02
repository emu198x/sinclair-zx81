//! A program typed in one go arrives whole, through the real ROM
//! (emu198x/emu198x#3211).

use emu198x_runtime_sinclair_zx81::Zx81Runtime;
use emu198x_shell::{
    FamilyRuntime, FirmwareOverrides, HeadlessSession, ScriptObservation, ScriptStep, build_variant,
};

/// A number and the text that follows it.
type Line = (u16, String);

/// An assignment `length` characters long, which BASIC is slow to store.
fn expression(length: usize) -> String {
    format!("LA=B{}", "+C-D*E".repeat(length / 6))
}

/// Long lines, each followed by one that used to lose its first characters.
/// The last ones go in ahead of the rest, so BASIC has to move the program.
fn program() -> Vec<Line> {
    let remark = |text: &str| format!("E{text}");
    vec![
        (10, remark("ZQFIRST")),
        (20, expression(96)),
        (30, remark("ZQAFTERLONG")),
        (40, expression(48)),
        (50, remark("ZQAFTERHALF")),
        (2, remark("ZQINSERTED")),
        (5, expression(96)),
        (7, remark("ZQLAST")),
    ]
}

/// Letters as the ZX81 keeps them: `A` is 38.
fn code(letter: u8) -> u8 {
    letter - b'A' + 38
}

/// A `REM` line as BASIC keeps it: number, length, token, then the text.
fn stored(number: u16, text: &str) -> Vec<u8> {
    let [high, low] = number.to_be_bytes();
    let length = u8::try_from(text.len() + 2).expect("short line");
    [high, low, length, 0, 0xEA]
        .into_iter()
        .chain(text.bytes().map(code))
        .collect()
}

#[test]
#[ignore = "FIXTURE: needs the ZX81 ROM in ~/.emu198x/roms — run with --ignored"]
fn a_program_typed_in_one_go_arrives_whole() {
    let model = Zx81Runtime::model_from_id("sinclair-zx81-16k").expect("model");
    let runtime =
        build_variant::<Zx81Runtime>(model, &FirmwareOverrides::none()).expect("system ROM");
    let ticks = runtime.native_frame_ticks();
    let mut session = HeadlessSession::new(runtime, ticks);
    session.run_frames(300).expect("boots");
    let text = program()
        .iter()
        .map(|(number, text)| format!("{number}{text}\n"))
        .collect();
    ScriptStep::TypeString {
        text,
        hold_frames: None,
        settle_frames: Some(300),
    }
    .execute_collect(&mut session)
    .expect("types");

    let memory = (ScriptStep::MemoryRead {
        addr: 0,
        len: 0x1_0000,
    })
    .execute_collect(&mut session)
    .expect("reads");
    let Some(ScriptObservation::MemoryRead { bytes, .. }) = memory else {
        panic!("no memory came back");
    };
    let lost: Vec<Line> = program()
        .into_iter()
        .filter(|(_, text)| text.contains("ZQ"))
        .filter(|(number, text)| {
            let text = &text[text.find("ZQ").expect("marked")..];
            let line = stored(*number, text);
            !bytes.windows(line.len()).any(|window| window == line)
        })
        .collect();
    assert!(lost.is_empty(), "lost or damaged: {lost:?}");
}

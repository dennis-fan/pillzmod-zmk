# pillzmod-zmk

ZMK firmware for the **[Pillz Mod Pro](https://github.com/dcpedit/pillzmod)**
(Kinesis Advantage / Advantage2 replacement controller) with a **Nice!Nano v2**,
built on **upstream ZMK `main` (Zephyr 4.1)** instead of the Zephyr 3.5 fork
the stock `pro_zmk_studio.uf2` came from.

What it adds over the stock firmware:

- **My Glove80 layout, ported**: the layers, home-row mods, thumb keys and
  combos of a Glove80 [TailorKey](https://github.com/moergo-sc) macOS layout
  (HRM base, Typing, Cursor, Symbol, Gaming, Lower, Mouse), moved key by key
  onto the Kinesis with [`scripts/port_glove80.py`](scripts/port_glove80.py)
  and the map in [`docs/glove80-to-ka2.md`](docs/glove80-to-ka2.md)
- **Kinesis keys kept**: function row, Keypad layer, Program layer and pedals
- **Soft-off** on Program + F12 (hold 1 s); wake with the reset button
- **ZMK Studio** (live remapping over USB or Bluetooth, incl. the desktop app)
- A **local Docker build** and **automated tests** (simulated keyboard, no
  hardware needed) that run the same way in GitHub Actions

`port_glove80.py --check` fails if the keymap no longer matches the Glove80
export, and `scripts/check_keymap.py` fails if the Kinesis-only keys drift
from the stock layout without being listed as intentional.

## Using it

### Flash a release

1. Download `firmware.zip` from the latest successful
   [Actions run](../../actions) (or build locally, below).
2. Put the keyboard in bootloader mode: **Program + `-`**, or double-tap the
   reset button. A `NICENANO` drive appears.
3. Copy the `.uf2` for that board onto it. It ejects and reboots:

   | Board | File | Bluetooth name |
   |---|---|---|
   | LF | `pillzmod_pro-nice_nano-studio-lf.uf2` | `KA2-ZMK__LF` |
   | SEA | `pillzmod_pro-nice_nano-studio-sea.uf2` | `KA2-ZMK__SEA` |
   | REG | `pillzmod_pro-nice_nano-studio-reg.uf2` | `KA2-ZMK__REG` |

   The builds are identical apart from the name, set via `cmake-args` in `build.yaml`.

If Bluetooth or Studio acts up after switching from the stock firmware, flash
`settings_reset-nice_nano.uf2`, then the main firmware again, then remove and
re-pair the keyboard on your computer.

### Keys

| Keys | Action |
|---|---|
| Main block, bottom row, thumbs | Glove80 layout, see [`docs/glove80-to-ka2.md`](docs/glove80-to-ka2.md) |
| Hold `A` `S` `D` `F` | Ctrl / Alt / Cmd / Shift (left) |
| Hold `J` `K` `L` `;` | Shift / Cmd / Alt / Ctrl (right) |
| Left big thumbs | **Space** (hold: Cursor) · **Backspace** (hold: Symbol) |
| Right big thumbs | **Delete** (hold: Mouse) · **Enter** (hold: Symbol) |
| Caps Lock key | Esc (hold: Ctrl) |
| Function row | Esc, F1–F12, PrtSc, ScrLk, Pause (stock) |
| Keypad | Toggle numpad layer |
| Program + T / Program + H | Typing layer (no home-row mods) / back to the HRM layer |
| Program + Esc | Unlock ZMK Studio |
| Program + F1–F4 | Bluetooth profile 1–4 |
| Program + F9 | Clear all Bluetooth pairings |
| Program + F12 (hold 1 s) | Soft-off. **Press reset to turn back on** |
| Program + `-` | Bootloader (for flashing) |
| Pedals 1–3 | `A` `B` `C` (placeholders, same as stock) |

Home-row mods use TailorKey's per-finger timing: hold past 190 / 210 / 240 /
280 ms (index / middle / ring / pinky), then press a key on the **other**
hand (or a thumb key / pedal). Shorter presses and same-hand rolls stay
letters. The Kinesis Shift keys carry `=` and PgUp, as on the Glove80.

To change the layout, edit it in the Glove80 Layout Editor, export the
`.keymap`, and run `just port path/to/export.keymap`, then `just all`.
Don't edit the GENERATED block of `config/pillzmod_pro.keymap` by hand.

### Key positions

![Key positions](docs/positions.png)

Each key has a `POS_*` name in [`config/kinesis_positions.h`](config/kinesis_positions.h),
taken from its stock legend (`POS_F`, `POS_ESC`, ...). Thumb keys and pedals also have
names based on their shape, so layers can refer to them without stock legends:
`POS_LT_BIG_OUT`, `POS_RT_TOP_IN`, `POS_PED_L` and so on. IN means towards the middle
of the keyboard and OUT means towards the edge. Run `python3 scripts/draw_positions.py`
to redraw `docs/positions.svg` (`just check` verifies the shape names against the
physical layout).

### Remap with a GUI

Install the [ZMK Studio](https://zmk.studio/download) desktop app. It works
offline and over Bluetooth. Press **Program + Esc** to unlock. The home-row
mods show up under their TailorKey names (`HRM_left_index_v1_TKZ`, ...).
Studio edits sit on top of the ported layout; the next `just port` and
flash doesn't include them, so put lasting changes in the Glove80 layout.

Studio edits are stored **on the keyboard**, not in this repo, so reflashing
or a settings reset can drop them. For permanent changes, edit
`config/pillzmod_pro.keymap`.

## Building

Needs Docker (Docker Desktop, OrbStack or `brew install colima docker && colima start`)
and [just](https://github.com/casey/just).

```sh
just init      # first time: fetch pinned ZMK + Zephyr + modules (~few min)
just build     # -> firmware/*.uf2
just test      # behaviour tests on a simulated keyboard
just check     # static checks + generated-devicetree check
just flash lf  # waits for NICENANO and copies that board's firmware (lf|sea|reg)
just all       # build + test + check (what CI runs)
```

All recipes run inside `zmkfirmware/zmk-build-arm:4.1`, the same image CI
uses. GitHub Actions (`.github/workflows/ci.yml`) runs `just init`, the
checks, `just build` and `just test` on every push, and uploads the `.uf2`s.

## Layout of this repo

```
config/
  pillzmod_pro.keymap    keymap: GENERATED Glove80 port + Keypad/System layers
  pillzmod_pro.conf      Studio, soft-off, mouse keys
  kinesis_positions.h    POS_* names for all 89 keys + hand groups
  west.yml               pinned ZMK main, zmk-helpers, Zephyr modules
module/                  the pillzmod_pro shield, as a Zephyr module
  boards/shields/pillzmod_pro/
reference/dcpedit/       untouched original shield, the baseline for checks
reference/glove80/       the Glove80 export the layers are ported from
tests/                   ZMK behaviour tests (native_sim)
scripts/                 build / test / check / flash / port_glove80 helpers
docs/                    glove80-to-ka2.md/.html (key map), PLAN.md, TESTING.md
```

## Notes and known limitations

- **Key-press wake from soft-off isn't enabled.** The matrix columns are driven
  through a 74HC595 shift register. ZMK's wake-from-matrix sets column GPIOs
  active before power-off, and the 595 driver can't be reconfigured that
  way. Use the reset button. For the same reason idle deep sleep
  (`CONFIG_ZMK_SLEEP`) is left off.
- ZMK prints `warning: Deprecated symbol KSCAN is enabled` on every build. That
  comes from upstream ZMK, not this shield.
- The ported shield fixes a few things from the original: the `SYS_INIT`
  signature in `leds.c` (Zephyr ≥ 3.4) and a mismatched matrix-transform label.
  The matrix, pins, shift register and LEDs are otherwise identical to the
  original, which `scripts/check_shield.py` enforces.

## Credits

- [dcpedit/pillzmod](https://github.com/dcpedit/pillzmod) for the PCB and the
  original ZMK shield ([dcpedit/zmk@pillzmod](https://github.com/dcpedit/zmk/tree/pillzmod))
- [MoErgo](https://www.moergo.com/) / TailorKey for the Glove80 layout this
  keymap is ported from
- [urob/zmk-config](https://github.com/urob/zmk-config) for the home-row mod
  approach used before the Glove80 port
- [ZMK](https://zmk.dev)

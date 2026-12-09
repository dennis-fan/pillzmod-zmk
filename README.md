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
export, `scripts/check_keymap.py` fails if the Kinesis-only keys drift from
the stock layout without being listed as intentional, and
`scripts/check_essentials.py` fails unless the bootloader, Bluetooth
profiles 1–4 and Bluetooth clear stay reachable from the keyboard itself.

## Using it

### Flash a release

1. Download `firmware.zip` from the latest successful
   [Actions run](../../actions) (or build locally, below).
2. Put the keyboard in bootloader mode: **Program + Esc**, or double-tap the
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
| `-` + `` ` `` (both top corners) | Unlock ZMK Studio |
| `-` + 1–4 | Bluetooth profile 1–4 |
| `-` + 6 | Clear the current Bluetooth profile's pairing |
| `-` + 7 | Clear all Bluetooth pairings |
| Program + F12 (hold 1 s) | Soft-off. **Press reset to turn back on** |
| Program + Esc | Bootloader (for flashing) |

The `-` combos (press both keys together; `-` is the top-right corner key)
work on every layer. They only fire after a short pause in typing, so typing
`-1` or `-6` quickly still types normally.
| Pedals 1–3 | `A` `B` `C` (placeholders, same as stock) |

While the keyboard is plugged into a computer by USB, it always types over
USB, whichever Bluetooth profile is selected. Unplug it (or power it from a
charger) to type over Bluetooth.

Home-row mods use TailorKey's per-finger timing: hold past 190 / 210 / 240 /
280 ms (index / middle / ring / pinky), then press a key on the **other**
hand (or a thumb key / pedal). Shorter presses and same-hand rolls stay
letters. The Kinesis Shift keys carry `=` and PgUp, as on the Glove80.

To change the layout, edit it in the Glove80 Layout Editor, export the
`.keymap`, and run `just port path/to/export.keymap`, then `just all`.
Don't edit the GENERATED block of `config/pillzmod_pro.keymap` by hand.

### Layers

Open [`docs/layers.html`](docs/layers.html) in a browser for an interactive
view of every layer on the real key shapes: tap legends, hold labels
(modifier or layer), which keys reach each layer, and its combos. `just port`
redraws it, `just layers` redraws it after a hand edit, and `just check`
fails if it's out of date.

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
offline and over Bluetooth. Press **`-` + `` ` ``** (both top corners) to unlock. The home-row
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
scripts/                 build / test / check / flash / port_glove80 / draw_layers
docs/                    layers.html (layer view), glove80-to-ka2.md/.html (key map),
                         TODO.md (backlog), PLAN.md (original plan), TESTING.md
CLAUDE.md                how the repo works, for AI agents (and humans)
```

## Notes and known limitations

- **Key-press wake from soft-off and idle deep sleep (`CONFIG_ZMK_SLEEP`)
  isn't enabled yet; wake with the reset button.** The matrix columns are
  driven through a 74HC595 shift register. It holds its outputs as long as
  it has power (output-enable tied to GND, clear tied to VCC), but it is
  powered from the Nice!Nano's switched VCC (`EXT_POWER`, P0.13), which
  ZMK turns off when it powers down. With no column driven, no key can wake
  the board. On top of that, soft-off suspends the SPI bus to the 595 before
  it arms its wake sources. Marking the matrix and `EXT_POWER` as
  `wakeup-source` should allow any-key wake from idle sleep without
  hardware changes. That's untested, and a failed wake can only be fixed
  with the reset button. It's descoped: the estimated battery gain
  (roughly 10% to 1.5x, limited by LiPo self-discharge) isn't worth that
  risk.
- ZMK prints `warning: Deprecated symbol KSCAN is enabled` on every build. That
  comes from upstream ZMK, not this shield.
- The ported shield fixes a few things from the original: the `SYS_INIT`
  signature in `leds.c` (Zephyr ≥ 3.4) and a mismatched matrix-transform label.
  The matrix, pins, shift register and LEDs are otherwise identical to the
  original, which `scripts/check_shield.py` enforces.
- **The piezo buzzer (BZ1) can't work with a Nice!Nano.** On the Pro PCB it
  sits on pad 25 (`/BUZ`, Elite-C pin B7). The Nice!Nano has no pin there:
  its three extra pins (P1.01, P1.02, P1.07) drive the Caps/Num/Scroll LEDs.
  The keypad LED (pad 29) has the same problem.
- **Program can't be combined with F1, F4, F7, F10 or PrtSc (key masking).**
  Those five keys share matrix row 13 with Program, and the KA2's function-row
  switches evidently have no diodes (the masking says so; not checked by eye). The Pro PCB drives the columns straight from the
  74HC595 (no diodes between U2 and `COL_0`–`COL_6` in dcpedit's
  `pcb-pro/pcb-pro.kicad_sch`), and a 595 output is always driven high or low,
  never floating. So while Program is held, its column is driven low whenever
  another column is scanned. That pulls row 13 low and hides every other
  row-13 key. A USB debug log (2026-12-09) confirmed it: with Program held, F7
  and F10 never reached the firmware, while F8 (row 14) and F9 (row 12) did.
  The stock Kinesis controller leaves unscanned columns floating, which is why
  its own Program + F1/F4/F10 shortcuts work. The firmware can't fix this
  (the 595's output-enable switches all 8 outputs at once). This came with
  dcpedit's stock keymap, which also puts profiles on Program + F1–F4. Fixed
  in the keymap by moving Bluetooth and Studio unlock to `-` combos (Keys,
  above). Hardware options are in `docs/TODO.md`.
- **KeyPeek works on all three boards.** They all carry KeyPeek's Raw HID
  adapter. After flashing a build that adds or changes it, re-pair once (see
  Troubleshooting).
- **Foot pedals need no extra pins.** The J9 header feeds the matrix through
  D6-D8 on rows 0-2, so all three work on a Nice!Nano. Use normally-open
  pedals: a normally-closed one reads as a key held down forever, which also
  drains the battery.

## Troubleshooting

### Another keyboard repeats characters while a ZMK board is connected (macOS + Karabiner)

**Symptom:** a *different* keyboard, even a wired USB one, randomly types
bursts like `dddddddddd`, but only while a ZMK board is connected over
Bluetooth. The ZMK board itself types fine, and other Bluetooth keyboards
don't cause it.

**Cause:** [Karabiner-Elements](https://karabiner-elements.pqrs.org/) grabs
every keyboard and sends all their events through one queue. It also keeps
the Caps Lock LED in sync on each keyboard it grabs, and the ZMK board accepts
LED updates (`CONFIG_ZMK_HID_INDICATORS`, for the lock lights). ZMK lets the
board skip up to 30 Bluetooth check-ins in a row to save battery
(`CONFIG_BT_PERIPHERAL_PREF_LATENCY=30`), so an LED write from the Mac can
take about half a second to arrive. While Karabiner waits, other keyboards'
key releases are held up, and macOS auto-repeats the pressed key. The faster
your key repeat settings, the more often you'll see it.

**Fix:** Karabiner-Elements → Devices → `KA2-ZMK__*` → turn off
**Manipulate caps lock LED**. All three boards share the same vendor/product ID
(`0x1D50:0x615E`), so one setting covers them. The resulting entry in
`~/.config/karabiner/karabiner.json` is:

```json
{"identifiers": {"is_keyboard": true, "vendor_id": 7504, "product_id": 24926},
 "manipulate_caps_lock_led": false}
```

If that isn't enough, a firmware-side fix is
`CONFIG_BT_PERIPHERAL_PREF_LATENCY=0`, which makes the board accept writes
immediately but uses more battery.

**Ruled out while debugging:** a slower connection interval (15-30 ms,
which meets Apple's accessory guidelines), turning off ZMK battery reporting,
radio interference, and the ZMK board's own switches.

### KeyPeek: "Transport error: Please re-pair the keyboard to refresh the HID descriptor"

macOS reads a Bluetooth keyboard's HID descriptor once, when pairing, and
keeps it. A flash that changes the descriptor (like adding KeyPeek's Raw HID)
keeps the pairing, so the Mac still has the old descriptor. Fix: on the Mac,
**Forget This Device**. On the keyboard, select that Mac's profile and press
`-` + 6, then pair again. Over USB, KeyPeek works right away, because USB
reads the descriptor on every connect.

### A board shows its old name in Bluetooth settings

After flashing a different `KA2-ZMK__*` build, remove the keyboard from the
host's Bluetooth settings and pair again. The host caches the old name.

## Credits

- [dcpedit/pillzmod](https://github.com/dcpedit/pillzmod) for the PCB and the
  original ZMK shield ([dcpedit/zmk@pillzmod](https://github.com/dcpedit/zmk/tree/pillzmod))
- [MoErgo](https://www.moergo.com/) / TailorKey for the Glove80 layout this
  keymap is ported from
- [urob/zmk-config](https://github.com/urob/zmk-config) for the home-row mod
  approach used before the Glove80 port
- [ZMK](https://zmk.dev)

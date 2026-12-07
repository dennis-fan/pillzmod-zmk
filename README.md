# pillzmod-zmk

ZMK firmware for the **[Pillz Mod Pro](https://github.com/dcpedit/pillzmod)**
(Kinesis Advantage / Advantage2 replacement controller) with a **Nice!Nano v2**,
built on **upstream ZMK `main` (Zephyr 4.1)** instead of the Zephyr 3.5 fork
the stock `pro_zmk_studio.uf2` came from.

What it adds over the stock firmware:

- **urob's timeless home-row mods** on `A S D F` / `J K L ;`
  (Ctrl · Alt · Cmd · Shift, pinky → index)
- **Mac-friendly thumbs**: Cmd/Alt on the left, Space + Backspace on the left
  big keys, Enter on both right big keys
- **Soft-off** on Program + F12 (hold 1 s); wake with the reset button
- **ZMK Studio** (live remapping over USB or Bluetooth, incl. the desktop app)
- A **local Docker build** and **automated tests** (simulated keyboard, no
  hardware needed) that run the same way in GitHub Actions

Everything else matches the original layout, and `scripts/check_keymap.py`
fails if anything drifts from it without being listed as intentional.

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
| Hold `A` `S` `D` `F` | Ctrl / Alt / Cmd / Shift (left) |
| Hold `J` `K` `L` `;` | Shift / Cmd / Alt / Ctrl (right) |
| Left thumbs | Cmd, Alt · Home, End · **Space**, **Backspace** |
| Right thumbs | Cmd, Ctrl · PgUp, PgDn · **Enter**, **Enter** |
| Keypad | Toggle numpad layer |
| Program + Esc | Unlock ZMK Studio |
| Program + F1–F4 | Bluetooth profile 1–4 |
| Program + F9 | Clear all Bluetooth pairings |
| Program + F12 (hold 1 s) | Soft-off. **Press reset to turn back on** |
| Program + `-` | Bootloader (for flashing) |
| Pedals 1–3 | `A` `B` `C` (placeholders, same as stock) |

Home-row mods become modifiers only when combined with a key on the **other**
hand (or a thumb key / pedal), or when held over 280 ms. Same-hand rolls and
fast typing always produce letters. Tuning lives at the top of
`config/pillzmod_pro.keymap`.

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
mod behaviours show up as *HRM left* / *HRM right*.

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
  pillzmod_pro.keymap    keymap (layers, home-row mods, soft-off)
  pillzmod_pro.conf      Studio + soft-off
  kinesis_positions.h    POS_* names for all 89 keys + hand groups
  west.yml               pinned ZMK main, zmk-helpers, Zephyr modules
module/                  the pillzmod_pro shield, as a Zephyr module
  boards/shields/pillzmod_pro/
reference/dcpedit/       untouched original shield, the baseline for checks
tests/                   ZMK behaviour tests (native_sim)
scripts/                 build / test / check / flash helpers
docs/                    PLAN.md (port plan), TESTING.md (incl. hardware checklist)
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
- **The piezo buzzer (BZ1) can't work with a Nice!Nano.** On the Pro PCB it
  sits on pad 25 (`/BUZ`, Elite-C pin B7). The Nice!Nano has no pin there:
  its three extra pins (P1.01, P1.02, P1.07) drive the Caps/Num/Scroll LEDs.
  The keypad LED (pad 29) has the same problem.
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

### A board shows its old name in Bluetooth settings

After flashing a different `KA2-ZMK__*` build, remove the keyboard from the
host's Bluetooth settings and pair again. The host caches the old name.

## Credits

- [dcpedit/pillzmod](https://github.com/dcpedit/pillzmod) for the PCB and the
  original ZMK shield ([dcpedit/zmk@pillzmod](https://github.com/dcpedit/zmk/tree/pillzmod))
- [urob/zmk-config](https://github.com/urob/zmk-config) and
  [urob/zmk-helpers](https://github.com/urob/zmk-helpers) for timeless home-row mods
- [ZMK](https://zmk.dev)

# Testing

Two layers of tests:

1. **Automated** (`just all`, and GitHub Actions on every push). No hardware needed.
2. **Hardware checklist** (below). Run it after the first flash of every change
   that touches the shield, keymap behaviours or power settings.

Rule: don't flash a build whose automated checks fail.

## Automated

| Command | What it proves |
|---|---|
| `scripts/check_positions.py` | `config/kinesis_positions.h` covers positions 0–88 exactly once across left / right / thumbs+pedals, and agrees with the matrix transform, physical layout, every keymap layer and the stock legends. |
| `scripts/check_shield.py` | Matrix transform, row/column GPIOs, 74HC595 node, SPI chip select and LED pins are identical to dcpedit's original (`reference/dcpedit/`). |
| `scripts/check_keymap.py` | Every binding matches the original keymap unless the change is listed in `INTENTIONAL` in that script. |
| `just build` | Firmware builds on pinned ZMK `main` (Zephyr 4.1) for `nice_nano//zmk`. |
| `scripts/check_devicetree.py` | The *generated* devicetree really wires the 595 to `pro_micro_spi` (spi1, SCK P1.13 / MOSI P0.10 / MISO P1.11, CS D10), 15 rows, 7 shifter columns, lock LEDs on gpio1 1/2/7, and the needed Kconfig (SPI, GPIO_595, HID indicators, LED, Studio). Catches upstream board-definition changes. |
| `just test` | ZMK behaviour tests in `tests/`. Each one builds the **real** `config/pillzmod_pro.keymap` for a simulated keyboard, plays timed key presses and compares the HID output to a snapshot. |

Run one test: `just test hrm-roll`. After an intentional behaviour change:
`just test-accept <name>`, then **read the snapshot diff** before committing.

Mutation sanity check (do this when you change a check script): break
something on purpose (swap two keys, swap two matrix entries) and confirm the
check fails.

## Hardware checklist

Fill in the date/firmware commit as you go. Use a key tester such as
<https://www.keyboardtester.com> or `Karabiner-EventViewer` on macOS.

### Before porting: record what the old firmware does (Step 0)

- [ ] With `pro_zmk_studio.uf2` (dcpedit), every key and pedal output noted
- [ ] Program-layer shortcuts noted (Esc, F1–F4, F9, F10, `-`)
- [ ] Caps / Num / Scroll LEDs behaviour noted
- [ ] Bluetooth: pair, switch profiles 1–4, reconnect after idle

### Port (Step 1)

- [ ] Every key + 3 pedals produce the same output as before
- [ ] No dead keys, no double presses (doubles = 595/SPI timing problem)
- [ ] Caps / Num / Scroll LEDs light correctly over USB
- [ ] … and over Bluetooth, and follow the active BT profile
- [ ] Keypad key toggles the numpad layer
- [ ] Program + Esc unlocks ZMK Studio; Studio shows the right layout
- [ ] Program + F1–F4 select BT profiles, Program + F9 clears the current one
- [ ] Program + F10 clears all profiles (every host must re-pair)
- [ ] Plugged into a computer, typing goes over USB; unplugged, it goes to
      the active BT profile
- [ ] Program + Esc enters the bootloader (NICENANO drive appears)
- [ ] Battery % shows in the macOS Bluetooth menu and rises while charging

### Home-row mods (Step 3)

- [ ] Type a ~500-word passage at normal speed: **zero** accidental modifiers
- [ ] Cmd/Ctrl/Alt/Shift shortcuts with home-row mods work every time
      (e.g. hold `F` + tap `J`... cross-hand; hold `A` + `S` + tap `L`...)
- [ ] Same-hand rolls (`as`, `df`, `sad`, `fads`) never trigger mods
- [ ] Holding a home-row key + a thumb key (e.g. `F` + Enter) applies the mod
- [ ] Note anything that misfires with the exact words/keys - add it as a test

### Soft-off (Step 4)

- [ ] Program + F12 held for 1 s: keyboard disappears from Bluetooth
- [ ] Pressing keys does **not** wake it (expected - see README)
- [ ] Pressing the reset button turns it back on and it reconnects
- [ ] Current draw while off (multimeter in series with battery): µA range,
      vs mA while on

### Studio (Step 5)

- [ ] The TailorKey home-row mods (`HRM_left_index_v1_TKZ`, ...) show in Studio's behaviour list
- [ ] Remap a key in Studio, power-cycle: change persists
- [ ] Reflash the same firmware: note whether the Studio change survived
- [ ] Desktop Studio app works over Bluetooth with Wi-Fi off

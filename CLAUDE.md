# CLAUDE.md

Guide for agents working in this repo. Read this first; `README.md` is the
user-facing doc, `docs/TODO.md` is the backlog.

## What this is

ZMK firmware for three **Kinesis Advantage2** keyboards fitted with a
**Pillz Mod Pro** PCB and a **Nice!Nano v2** (nRF52840, Bluetooth), on upstream
ZMK `main` (Zephyr 4.1). The keymap is the owner's **Glove80 layout**
(TailorKey v4.2m, macOS), ported key by key to the KA2 by a script.

| Board | Build / firmware | Bluetooth name |
|---|---|---|
| LF | `pillzmod_pro-nice_nano-studio-lf` | `KA2-ZMK__LF` |
| SEA | `pillzmod_pro-nice_nano-studio-sea` | `KA2-ZMK__SEA` |
| REG | `pillzmod_pro-nice_nano-studio-reg` | `KA2-ZMK__REG` |

The three builds are identical except `CONFIG_ZMK_KEYBOARD_NAME` (set via
`cmake-args` in `build.yaml`, max 16 chars). All share USB VID:PID
`0x1D50:0x615E`.

## Toolchain

Everything runs in the `zmkfirmware/zmk-build-arm:4.1` container through
`just`; CI uses the same image. On the owner's Mac that means Colima.

- `colima start` after a reboot (Docker isn't running otherwise).
- `just init` once, to fetch ZMK/Zephyr into the repo (gitignored).
- The checks and the two generators are plain Python 3 (stdlib only) and run
  on the host.

| Command | Does |
|---|---|
| `just build [filter]` | Build `build.yaml` targets → `firmware/*.uf2` (~30 s each) |
| `just test [filter]` | ZMK behaviour tests on a simulated keyboard (`tests/`) |
| `just test-accept [filter]` | Re-record snapshots. **Review the diff first** |
| `just check` | All static checks, including the two drift checks below |
| `just all` | build + test + check (what CI runs) |
| `just port [export.keymap]` | Port a Glove80 export into the keymap, then redraw the layer page |
| `just layers` | Redraw `docs/layers.html` from the keymap |
| `just flash lf\|sea\|reg` | Wait for the `NICENANO` drive and copy that board's firmware |

## How the keymap is built

`config/pillzmod_pro.keymap` has two parts:

1. **GENERATED block**: everything between `/* BEGIN GENERATED` and
   `/* END GENERATED */`, written by `scripts/port_glove80.py` from
   `reference/glove80/glove80.keymap`. It holds the `LAYER_*` defines, the
   behaviours/macros the layers use (copied from the export), the combos and
   the ported layers. **Never edit it by hand**: change the export or the
   script, then `just port`. `port_glove80.py --check` fails if it drifts.
2. **Hand-written KA2-only parts**: the Keypad layer (`device_layer`), the
   System layer (`system_layer`, hold Program), soft-off.
   `scripts/check_keymap.py` checks these, plus the base layer's function
   row and pedals, against dcpedit's stock keymap; every deliberate
   difference is listed in its `INTENTIONAL` dict.

Layer order: the ported Glove80 layers (0 HRM_macOS … 6 Mouse), then
7 Keypad, 8 System.

### The key map (Glove80 G0–G79 → KA2 K0–K88)

- **G numbers** are Glove80 ZMK positions, **K numbers** are this repo's
  positions (`config/kinesis_positions.h`, drawn in `docs/positions.png`).
- The map lives in `MAP` in `scripts/port_glove80.py` **and** in the tables
  of `docs/glove80-to-ka2.md`. The script refuses to run if they disagree,
  so change both together. `docs/glove80-to-ka2.html` draws it as arrows.
- Not ported: Glove80 function row G0–G9 (except the Lower layer's media keys,
  which go onto K1–K5 / K9–K13 in that layer only), Magic key G64, PgDn G79,
  the Magic layer. KA2-only keys K0–K17 and the pedals K86–K88 keep their stock
  bindings on the base layer and are `&trans` on the other ported layers.
- Home-row mods use the export's per-finger timing. Their
  `hold-trigger-key-positions` are translated through the map, plus the pedals.
- Program + T / Program + H (System layer) replace the Magic layer's
  Typing/HRM switch.

### Re-porting a new export

```sh
just port ~/Downloads/<export>.keymap   # copies it to reference/glove80/, regenerates, redraws
git diff config/pillzmod_pro.keymap     # review; the block header lists every dropped binding
just all                                # build + tests + checks
```

- The script **fails loudly** instead of dropping things silently. It fails on an
  unknown behaviour, a binding that refers to a layer that isn't ported, a layer
  that doesn't have 80 keys, or a map that disagrees with the docs.
  Behaviours defined in the export are copied automatically. ZMK built-ins are
  listed in `BUILTIN`, so add one there if a new export uses another built-in.
- Rules are constants at the top of the script: `SKIP_LAYERS`,
  `KA2_ONLY_BASE`, `FN_EXTRA`, `EXTRA_TRIGGERS`, `BUILTIN`.
- If the export **adds, removes or reorders layers**, also update the
  hard-coded layer numbers in `scripts/check_keymap.py` (`&tog 7`, `&mo 8`,
  `&to 1`, `&to 0`) and re-accept test snapshots that print layer numbers
  (see `docs/TODO.md`; making these derived is on the list).
- If home-row timing changes, the `hrm-*` test snapshots change. Check the
  new decisions make sense before `just test-accept`.

## Layer visualizer

`scripts/draw_layers.py` → `docs/layers.html`: one self-contained page
(no network) showing every layer on the real key shapes, from the shield's
physical layout. It shows tap legends, coloured hold labels (⌃ green,
⌥ blue, ⌘ pink, ⇧ yellow, layers green), base-layer fall-through on `&trans`,
the keys that reach each layer, and per-layer combos. Bindings are turned into
legends in `describe()`, which knows the TailorKey behaviour names. Anything
unknown is shown as raw binding text, so extend `describe()` when a new
behaviour appears. `draw_layers.py --check` fails if the page is stale.

To eyeball it without a browser tool:
`"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --screenshot=out.png --window-size=1500,1050 "file://$PWD/docs/layers.html#Cursor"`

## KeyPeek live layer overlay (LF only, this branch)

[KeyPeek](https://github.com/srwi/keypeek) is a desktop overlay that follows
the active layer in real time. It reads the keymap from the board through
Studio, and the active layers and key presses over Raw HID.

**Works over USB only** (owner's Apple Silicon Mac, KeyPeek 0.11.1,
2026-12-07). Over Bluetooth, macOS does expose the Raw HID interface, and
KeyPeek lists the board ("ZMK BLE") and reports when Studio is locked. But
after unlocking, reading the keymap over Studio-over-BLE **freezes the
keyboard** until it's power-cycled. KeyPeek then shows "The keyboard did not
respond over Bluetooth". Raising the BLE TX buffers (10 × 251 bytes) and
turning off `ZMK_KEYPEEK_STUDIO_HID_RPC` didn't help. The owner dropped the
Bluetooth investigation. Untested next steps: try ZMK Studio's desktop app
over BLE to see whether it's KeyPeek or Studio-over-BLE in general, then a
USB-logging build with output forced to BLE.

- Modules (pinned in `config/west.yml`): `zzeneg/zmk-raw-hid`,
  `srwi/zmk-keypeek-layer-notifier`.
- `build.yaml`: LF builds with shield `pillzmod_pro raw_hid_adapter` and
  `-DCONFIG_ZMK_KEYPEEK_LAYER_NOTIFIER=y`. The notifier **defaults to on and
  selects Raw HID**, so it's turned off in `pillzmod_pro.conf`, for
  `settings_reset` and in test builds (`run_tests.py`). Without that, SEA,
  REG and `settings_reset` would get Raw HID with no USB HID device for it.
- To add a board: copy LF's shield and cmake-args. Optional:
  `CONFIG_ZMK_KEYPEEK_STUDIO_HID_RPC` (on by default) tunnels Studio over Raw
  HID.
- The notifier also sends a Raw HID report on every key press/release (for
  KeyPeek's key highlighting). That's a small extra BLE cost.


- `check_positions.py`: every position 0–88 named and in one hand group;
  thumb/pedal shape names match the physical layout.
- `port_glove80.py --check` / `draw_layers.py --check`: generated files
  match their sources.
- `check_shield.py`: matrix/pins/74HC595/LEDs identical to dcpedit's shield.
- `check_keymap.py`: KA2-only keys vs stock (see above).
- `check_essentials.py`: **recovery keys must always be reachable** from
  the base layer: `&bootloader`, `&bt BT_SEL 0`–`3` (profiles 1–4) and
  `&bt BT_CLR`. It follows the layer graph (hold/toggle/switch keys,
  including custom hold-taps and tap-dances), and a binding on the same key
  you hold to reach its layer doesn't count. Combos and Studio don't count.
  Today they're all on the System layer (hold Program): Program + `-`
  bootloader, F1–F4 profiles, F9 clear. Never remove or bury these: the
  reset button is hard to reach, so a keymap without them can only be
  recovered by opening the case.
- `check_devicetree.py`: generated devicetree of the last build (run after
  `just build`); keyboard name ≤ 16 chars.
- `tests/<case>/`: `native_sim.keymap` includes the real keymap and presses
  keys by `POS_*` name (`tests/common.h`); output is compared to
  `keycode_events.snapshot`. `hrm-*` cover home-row mods, `port-*` cover the
  port (Space/Cursor, Program+T/H, combos, Lower media keys, Gaming toggle).
  Test builds pass `-DCONFIG_ZMK_POINTING=y` (`scripts/run_tests.py`) for the
  Mouse layer.

## Flashing (owner's preferences)

- Flash **LF first**, use it, then SEA and REG.
- Enter the bootloader with **Program + `-`**. The reset button is inside the
  case and hard to reach. **Avoid `settings_reset`**: it has no keymap, so
  leaving it needs the reset button. To clear ZMK Studio keymap edits, use
  Program + Esc → Studio → *Restore Stock Settings* instead.
- Flashing normal firmware keeps the Bluetooth pairing, so there's no need to re-pair.

## Hardware facts and gotchas

- Matrix columns go through a 74HC595 shift register powered from the
  Nice!Nano's switched VCC (`EXT_POWER`). ZMK cuts that VCC on power-down,
  so today only the reset button wakes from soft-off, and idle deep sleep is
  off. A firmware-only fix probably exists (keep `EXT_POWER` on as a
  wakeup source; see the README note), but it's **descoped**: the battery
  gain was judged not worth it. **Don't enable sleep**: a failed wake
  can only be recovered with the reset button, which is inside the case.
- The piezo (BZ1) and keypad LED have no Nice!Nano pin. The three lock LEDs use
  P1.01/P1.02/P1.07. Pedals are matrix keys (rows 0–2), not extra pins. Details
  are in the README.
- **macOS + Karabiner-Elements:** another keyboard repeating characters while
  a ZMK board is connected comes from Karabiner's caps-lock LED writes to the
  board. The fix is *Manipulate caps lock LED* off for `0x1D50:0x615E` (README →
  Troubleshooting).
- `scripts/flash.sh` copies with `cp -X` and treats the drive ejecting as
  success.

## Where things are

```
config/pillzmod_pro.keymap    GENERATED Glove80 port + hand-written KA2 layers
config/pillzmod_pro.conf      Studio, soft-off, mouse keys (CONFIG_ZMK_POINTING)
config/kinesis_positions.h    POS_* names (stock legends + thumb/pedal shape names)
build.yaml                    build matrix (3 named boards + settings_reset)
module/                       the pillzmod_pro shield (Zephyr module)
reference/dcpedit/            stock shield + keymap (baseline for checks)
reference/glove80/            the Glove80 export the layers are ported from
scripts/                      port_glove80, draw_layers, checks, run_tests, build, flash
docs/glove80-to-ka2.md/.html  the G→K map and port decisions
docs/layers.html              generated layer visualizer
docs/TODO.md                  backlog and future enhancements
docs/PLAN.md, TESTING.md      original port plan (historical) and hardware checklist
```

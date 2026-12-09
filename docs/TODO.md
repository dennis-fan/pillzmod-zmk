# TODO and future enhancements

Status as of 2026-12-07. Newest decisions are in `docs/glove80-to-ka2.md`;
how things work is in `CLAUDE.md`.

Split by what each item needs:

- **Software:** firmware config, scripts, docs. It can be done and verified in
  the repo (`just all`) without touching a keyboard.
- **Hardware:** needs a physical board to flash or test on.

---

# Software

## Trial: KA2 keymap as its own source (branch `ka2-keymap`)

- [ ] Tune the KA2 keymap by hand for a while. Then either merge the trial
      (and retire or archive the drift check for good), or go back to the
      port and build a KA2 overrides file the script applies after each port.

## In flight

- [ ] Merge PR #2 (README troubleshooting: Karabiner key repeats, piezo,
      pedals) and PR #3 (Glove80 port).
- [ ] Commit branch `layer-visualizer` (on top of PR #3). It holds the layer
      visualizer, `check_essentials.py`, `CLAUDE.md`, this file, and the CI
      step that runs the drift and recovery-key checks.

## Make re-porting fully hands-off

The script already ports any export in one command. These are the places
that still need a manual touch when an export changes shape:

- [ ] **Derive layer numbers in `check_keymap.py`.** It hard-codes Keypad = 7,
      System = 8 and Program + T/H = `&to 1` / `&to 0`. Read them from the
      generated `LAYER_*` defines, so an export that adds or reorders layers
      doesn't break the check.
- [ ] **Layer numbers in test snapshots.** `program-layer`, `stock-layers`
      and the `port-*` tests print layer numbers, so adding a layer means
      re-accepting them. Either accept that, or map numbers to names in
      `events.patterns`.
- [ ] **One source for the map.** `MAP` (in the script) and the tables in
      `docs/glove80-to-ka2.md` are checked against each other but written
      twice. Have `port_glove80.py` generate the Markdown tables (and the
      arrow page) from `MAP`.
- [ ] **Program + T / H depend on layer names** `LAYER_Typing` and
      `LAYER_HRM_macOS`. A renamed layer fails the build loudly, but with a
      devicetree error rather than a clear message. Check for these names in
      the port script.
- [ ] **`SKIP_LAYERS` matches by name** (`layer_Magic`).
- [ ] **Studio names:** ported behaviours have no `display-name`, so Studio
      shows `HRM_left_index_v1_TKZ` etc. The generator could add friendly
      names.

## Checks

- [ ] Consider adding to `check_essentials.py`: soft-off (Program + F12),
      Studio unlock (Program + Esc, needed for *Restore Stock Settings*),
      Bluetooth profile 5 (ZMK has 5; only 1–4 have keys today).
- [ ] Self-test for `check_essentials.py`: a test that breaks a copy of the
      keymap and expects the check to fail. Today this was verified by hand.

## Program + row-13 keys are masked (owner to decide)

Program + F1, F4 and F10 can't work: they're masked by Program on matrix row 13
(README, "Notes and known limitations"). So Bluetooth profiles 1 and 4 and
"clear all" have no working key. Profiles 2 and 3 and Program + F9 do work.
Options, cheapest first:

- [ ] **Tap Program instead of holding it** (firmware only): a hold-tap with
      `&mo System` for hold and `&sl System` for tap. Tap Program, release, then
      tap F1/F4/F10. Keeps today's key positions.
- [ ] **Move the bindings off row 13**, e.g. profiles to Program + 1–4 and
      clear all to Program + F11. Update README and `check_essentials.py`
      expectations.
- [ ] **Per-key diodes** on the KA2 function-row switches (they are discrete
      switches): 1N4148 in series with Program, F1, F4, F7, F10 and PrtSc,
      anode on the column side. Both keys of a combo need one. Do it on all
      three boards. Judged too much work for now (2026-12-09).
- [ ] **Column diodes on the Pillz board**: cut the 7 traces from U2
      (74HC595) to `COL_0`–`COL_6` and bridge each with a Schottky diode
      (anode on the 595 side). Fixes masking on every row. Maybe add
      `CONFIG_ZMK_KSCAN_MATRIX_WAIT_BETWEEN_OUTPUTS`.
- [ ] `check_essentials.py` should treat a binding on Program's matrix row
      as unreachable via Program, so this can't pass silently again.

## Layout (owner to decide)

- [ ] Bindings dropped with unported Glove80 keys: Symbol `..` (G64), Cursor
      **Cmd+K** (G79), Mouse **App** (G79), Gaming's function row. Pick KA2
      keys for any that are missed.
- [ ] Mouse layer speed and acceleration over BLE: tune if it feels off
      (ZMK pointing settings).

## Visualizer

- [ ] Publish `docs/layers.html` somewhere viewable from a phone (GitHub
      Pages, or a CI artifact).
- [ ] Printable cheat sheet: all layers on one page or PDF.
- [ ] Side-by-side Glove80 view of the same layer, for learning the KA2
      thumbs.
- [ ] Key search across layers ("where is `{`?").
- [ ] Teach `describe()` new behaviours from future exports. Unknown ones
      show as raw binding text.


## Housekeeping

- [ ] Remove the now-unused `zmk-helpers` project from `config/west.yml`
      (the old home-row mods used it; nothing includes it now). This changes
      the CI cache key, so CI does a full re-fetch once.
- [ ] `docs/PLAN.md` describes the original port (timeless HRMs, since
      replaced). Keep it as history or trim it.
- [ ] Optionally make the board's Caps Lock LED work with Karabiner again:
      it's off via Karabiner's *Manipulate caps lock LED* to avoid key repeats.
      `CONFIG_BT_PERIPHERAL_PREF_LATENCY=0` might allow turning it back on, at
      some battery cost (would need the repeat test again).

---

# Hardware

## Flashing and on-device testing

- [x] LF flashed with the Glove80 port (2026-12-07); pairing kept.
- [ ] Use LF for a while, then flash SEA (`just flash sea`) and REG
      (`just flash reg`). They still run the pre-port firmware.
- [ ] Hardware checklist for the port in `docs/TESTING.md`: HRM feel at
      TailorKey timings, every layer's keys, combos, mouse keys over BLE,
      Studio, and the recovery keys (Program + `-`, F1–F4, F9).

Out of scope:
- anything that needs soldering (the piezo and keypad LED have no Nice!Nano pin)
- foot pedals (none fitted; they keep the stock placeholders). Option: bind
  them `&none` so a pedal plugged in by mistake can't type `A`/`B`/`C`
- key wake from sleep / idle deep sleep. A firmware-only route probably
  exists (README → Notes), but the estimated battery gain didn't justify the
  risk of a board that only the reset button can wake (2026-12-07).

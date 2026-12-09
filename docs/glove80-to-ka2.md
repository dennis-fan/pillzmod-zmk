# Glove80 → Kinesis Advantage2 key map

How to port a Glove80 keymap to this KA2 (Pillz Mod Pro) firmware: the
binding at Glove80 position **G*n*** moves to KA2 position **K*m***. Open
[`glove80-to-ka2.html`](glove80-to-ka2.html) in a browser to see the same
mapping drawn as arrows.

- **G numbers** are Glove80 ZMK key positions (0–79), in the order the
  Glove80 `.keymap` lists bindings: left to right, top to bottom, with the
  upper thumb arc in row 5 (G52–G57) and the lower thumb arc in row 6
  (G69–G74). *Assumed from the standard Glove80 layout; check it against
  the exported keymap before porting.*
- **K numbers** are this repo's KA2 keymap positions (0–88), named in
  [`config/kinesis_positions.h`](../config/kinesis_positions.h).
- "Base binding" is the Glove80 layer 0 legend from the Layout Editor
  screenshot this mapping was made from (2026-12-07).

## Rules

1. **Main block (G10–G51 and G58–G63) maps one to one** onto the KA2 number,
   QWERTY, home and bottom letter rows, so home-row mods stay on
   A S D F / J K L ;. The outer column keeps its position, even though the
   KA2 keycap legend there is different (EQL, TAB, CAPS, LSFT / MINS, BSLS,
   QUOT, RSFT).
2. **Bottom row:** the Glove80 has 5 keys per hand, the KA2 has 4. Columns
   line up from the inside; the extra outer key on each side is not ported.
3. **Thumbs:** the lower-arc outer and middle keys go to the KA2's tall keys;
   the upper-arc outer and inner keys go to the top pair; the upper-arc
   middle key goes to the inner column's middle key; the lower-arc inner key
   goes to the inner column's bottom key.
4. **Not ported, KA2 keeps its current bindings:**
   - Glove80 function row (G0–G9)
   - Glove80 Magic (G64) and PgDn (G79)
   - KA2 function row (K0–K17), including the **Program key (K17)**, which
     holds bootloader, Bluetooth and soft-off
   - KA2 foot pedals (K86–K88)

## Port decisions (2026-12-07)

- **Home-row mods:** TailorKey's per-finger settings (tap-preferred,
  190 / 210 / 240 / 280 ms, prior-idle 100 ms on index and 150 ms elsewhere,
  quick-tap 300 ms). Hold-trigger keys are the opposite hand and all thumbs,
  translated through this map, plus the KA2 pedals.
- **Shift keys:** follow the map, so K54 is `=` and K65 is PgUp.
- **Lower layer:** its Glove80 function-row media keys go onto the KA2
  function row in that layer only (G0–G4 → K1–K5, G5–G9 → K9–K13). Empty
  slots stay `&trans`, so F12 still works there.
- **Magic layer:** not ported. **Program + T** switches to Typing and
  **Program + H** back to the HRM base layer. Bluetooth, bootloader and
  soft-off stay on the KA2 System layer.
- **Keypad layer:** kept, alongside the Lower layer's numpad.
- **Enter's hold (K85):** Nav layer instead of Symbol (2026-12-09).
  Nav is hand-written: Cmd+1–9 on U I O / J K L / M , . and Ctrl+← / Ctrl+→
  on the Up / Down positions. Symbol is still on the Backspace hold (K81).
- **Dropped with the unported keys:** Symbol's `..` (G64), Cursor's
  Cmd+K (G79), Mouse's App key (G79), Gaming's function row, and the F11 /
  F12 combos. `scripts/port_glove80.py` lists everything it drops at the top
  of the GENERATED block.

## Thumbs

| Glove80 | Where | Base binding | → KA2 | KA2 name | KA2 stock legend |
|---|---|---|---|---|---|
| G52 | left thumb upper outer | ⌘ / Cursor | K74 | `POS_LT_TOP_OUT` | LCTL |
| G53 | left thumb upper middle (mod grave) | ⌘ | K78 | `POS_LT_MID` | HOME |
| G54 | left thumb upper inner | Lower | K75 | `POS_LT_TOP_IN` | LALT |
| G55 | right thumb upper inner | ⌃ | K76 | `POS_RT_TOP_IN` | RGUI |
| G56 | right thumb upper middle | ⌘ | K79 | `POS_RT_MID` | PGUP |
| G57 | right thumb upper outer (caps word) | Caps / Word | K77 | `POS_RT_TOP_OUT` | RCTL |
| G69 | left thumb lower outer | Space / Cursor | K80 | `POS_LT_BIG_OUT` | BSPC |
| G70 | left thumb lower middle | Bksp / Symbol | K81 | `POS_LT_BIG_IN` | DEL |
| G71 | left thumb lower inner | ⌘ | K82 | `POS_LT_LOW` | END |
| G72 | right thumb lower inner | ⌥ | K83 | `POS_RT_LOW` | PGDN |
| G73 | right thumb lower middle | Del / Mouse | K84 | `POS_RT_BIG_IN` | ENT |
| G74 | right thumb lower outer | Enter / Symbol | K85 | `POS_RT_BIG_OUT` | SPC |

## Bottom row

| Glove80 | Where | Base binding | → KA2 | KA2 name | KA2 stock legend |
|---|---|---|---|---|---|
| G65 | left bottom col 2 | ← | K66 | `POS_GRV` | GRV |
| G66 | left bottom col 3 | → | K67 | `POS_INS` | INS |
| G67 | left bottom col 4 (press-two) | 1 / ⏎ | K68 | `POS_LEFT` | LEFT |
| G68 | left bottom col 5 (mod-tab chord) | ⌘ / Cursor | K69 | `POS_RGHT` | RGHT |
| G75 | right bottom col 2 | ↑ | K70 | `POS_UP` | UP |
| G76 | right bottom col 3 | ↓ | K71 | `POS_DOWN` | DOWN |
| G77 | right bottom col 4 | [ { | K72 | `POS_LBRC` | LBRC |
| G78 | right bottom col 5 | ] } | K73 | `POS_RBRC` | RBRC |

## Main block

Outer-column keys (KA2 legend differs) are the col 1 / col 6 rows.

| Glove80 | Where | Base binding | → KA2 | KA2 name | KA2 stock legend |
|---|---|---|---|---|---|
| G10 | left row 1 col 1 | \` ~ | K18 | `POS_EQL` | EQL |
| G11 | left row 1 col 2 | 1 | K19 | `POS_N1` | N1 |
| G12 | left row 1 col 3 | 2 | K20 | `POS_N2` | N2 |
| G13 | left row 1 col 4 | 3 | K21 | `POS_N3` | N3 |
| G14 | left row 1 col 5 | 4 | K22 | `POS_N4` | N4 |
| G15 | left row 1 col 6 | 5 | K23 | `POS_N5` | N5 |
| G16 | right row 1 col 1 | 6 | K24 | `POS_N6` | N6 |
| G17 | right row 1 col 2 | 7 | K25 | `POS_N7` | N7 |
| G18 | right row 1 col 3 | 8 | K26 | `POS_N8` | N8 |
| G19 | right row 1 col 4 | 9 | K27 | `POS_N9` | N9 |
| G20 | right row 1 col 5 | 0 | K28 | `POS_N0` | N0 |
| G21 | right row 1 col 6 | - | K29 | `POS_MINS` | MINS |
| G22 | left row 2 col 1 | Tab | K30 | `POS_TAB` | TAB |
| G23 | left row 2 col 2 | Q | K31 | `POS_Q` | Q |
| G24 | left row 2 col 3 | W | K32 | `POS_W` | W |
| G25 | left row 2 col 4 | E | K33 | `POS_E` | E |
| G26 | left row 2 col 5 | R | K34 | `POS_R` | R |
| G27 | left row 2 col 6 | T | K35 | `POS_T` | T |
| G28 | right row 2 col 1 | Y | K36 | `POS_Y` | Y |
| G29 | right row 2 col 2 | U | K37 | `POS_U` | U |
| G30 | right row 2 col 3 | I | K38 | `POS_I` | I |
| G31 | right row 2 col 4 | O | K39 | `POS_O` | O |
| G32 | right row 2 col 5 | P | K40 | `POS_P` | P |
| G33 | right row 2 col 6 | \ | K41 | `POS_BSLS` | BSLS |
| G34 | left row 3 col 1 | Esc / ⌃ hold | K42 | `POS_CAPS` | CAPS |
| G35 | left row 3 col 2 | A / ⌃ hold | K43 | `POS_A` | A |
| G36 | left row 3 col 3 | S / ⌥ hold | K44 | `POS_S` | S |
| G37 | left row 3 col 4 | D / ⌘ hold | K45 | `POS_D` | D |
| G38 | left row 3 col 5 | F / ⇧ hold | K46 | `POS_F` | F |
| G39 | left row 3 col 6 | G | K47 | `POS_G` | G |
| G40 | right row 3 col 1 | H | K48 | `POS_H` | H |
| G41 | right row 3 col 2 | J / ⇧ hold | K49 | `POS_J` | J |
| G42 | right row 3 col 3 | K / ⌘ hold | K50 | `POS_K` | K |
| G43 | right row 3 col 4 | L / ⌥ hold | K51 | `POS_L` | L |
| G44 | right row 3 col 5 | ; / ⌃ hold | K52 | `POS_SCLN` | SCLN |
| G45 | right row 3 col 6 | ' | K53 | `POS_QUOT` | QUOT |
| G46 | left row 4 col 1 | = | K54 | `POS_LSFT` | LSFT |
| G47 | left row 4 col 2 | Z | K55 | `POS_Z` | Z |
| G48 | left row 4 col 3 | X | K56 | `POS_X` | X |
| G49 | left row 4 col 4 | C | K57 | `POS_C` | C |
| G50 | left row 4 col 5 | V | K58 | `POS_V` | V |
| G51 | left row 4 col 6 | B | K59 | `POS_B` | B |
| G58 | right row 4 col 1 | N | K60 | `POS_N` | N |
| G59 | right row 4 col 2 | M | K61 | `POS_M` | M |
| G60 | right row 4 col 3 | , | K62 | `POS_COMM` | COMM |
| G61 | right row 4 col 4 | . | K63 | `POS_DOT` | DOT |
| G62 | right row 4 col 5 | / | K64 | `POS_SLSH` | SLSH |
| G63 | right row 4 col 6 | PgUp | K65 | `POS_RSFT` | RSFT |

## Not ported

| Glove80 | Where | Base binding | Why |
|---|---|---|---|
| G0 | function row | F1 | Glove80 function row is ignored; the KA2 keeps K0–K17 |
| G1 | function row | F2 | Glove80 function row is ignored; the KA2 keeps K0–K17 |
| G2 | function row | F3 | Glove80 function row is ignored; the KA2 keeps K0–K17 |
| G3 | function row | F4 | Glove80 function row is ignored; the KA2 keeps K0–K17 |
| G4 | function row | F5 | Glove80 function row is ignored; the KA2 keeps K0–K17 |
| G5 | function row | F6 | Glove80 function row is ignored; the KA2 keeps K0–K17 |
| G6 | function row | F7 | Glove80 function row is ignored; the KA2 keeps K0–K17 |
| G7 | function row | F8 | Glove80 function row is ignored; the KA2 keeps K0–K17 |
| G8 | function row | F9 | Glove80 function row is ignored; the KA2 keeps K0–K17 |
| G9 | function row | F10 | Glove80 function row is ignored; the KA2 keeps K0–K17 |
| G64 | left bottom col 1 | Magic | No KA2 spot; the KA2 keeps its Program key (K17) and pedals |
| G79 | right bottom col 6 | PgDn | No KA2 spot; the KA2 keeps its Program key (K17) and pedals |

## Porting checklist

`just port path/to/export.keymap` does steps 2–4 and fails on anything it
can't place; this list is what it checks.

1. Export the keymap from the Glove80 Layout Editor (the `.keymap` or the
   layout JSON).
2. Check that it lists 80 bindings per layer and that G52–G57 / G69–G74 are
   the thumbs as in the tables above.
3. For each layer, build an 89-entry KA2 binding list: put Glove80 binding
   *n* at the KA2 position from this map, and fill K0–K17 and K86–K88 from
   the current `config/pillzmod_pro.keymap` (base layer) or `&trans`
   (other layers).
4. Port the custom behaviours the layout uses (home-row mods, mod-tab
   chords, Caps Word, press-two, the `SPACE_V3` / `THUMB_V2` thumb layer
   taps, Magic) to ZMK behaviours in this repo, and keep the
   `KEYS_L` / `KEYS_R` / `THUMBS` groups in `kinesis_positions.h` for the
   home-row mods' `hold-trigger-key-positions`.
5. Run `just all` and record the intentional changes so
   `scripts/check_keymap.py` passes.

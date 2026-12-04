# Reference: original firmware sources

`dcpedit/` is an unmodified copy of `app/boards/shields/pillzmod_pro/` from
[dcpedit/zmk@pillzmod](https://github.com/dcpedit/zmk/tree/pillzmod/app/boards/shields/pillzmod_pro)
(the ZMK fork, on Zephyr 3.5, that produced `pro_zmk_studio.uf2` in
[dcpedit/pillzmod](https://github.com/dcpedit/pillzmod)).

It is the baseline the checks compare against:

- `scripts/check_shield.py` - matrix, row/column pins, 74HC595, LEDs must match.
- `scripts/check_keymap.py` - every keymap difference must be listed as intentional.
- `scripts/check_positions.py` - position labels must agree with this keymap's stock legends.

Do not edit these files.

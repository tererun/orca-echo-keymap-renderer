"""Decode Keychron Launcher (Orca echo) JSON keycodes into compact Mac labels.

Values are 16-bit QMK keycodes (post-0.19 layout, see qmk_firmware
quantum/keycodes.h). Launcher names and Orca custom keys
are looked up offline in launcher.json; unknown codes stay hexadecimal.

Labels use "\n" to separate a two-legend keycap (shifted symbol on top), e.g.
``label(53) == "~\n`"``.
"""

import json
from pathlib import Path

__all__ = ["label", "LAUNCHER"]
_catalog = json.loads(Path(__file__).with_name('launcher.json').read_text(encoding='utf-8'))
LAUNCHER = {int(code): name for code, name in _catalog['codes'].items()}

# --- QMK ranges -------------------------------------------------------------
QK_MODS, QK_MODS_MAX = 0x0100, 0x1FFF
QK_MOD_TAP, QK_MOD_TAP_MAX = 0x2000, 0x3FFF
QK_LAYER_TAP, QK_LAYER_TAP_MAX = 0x4000, 0x4FFF
QK_LAYER_MOD, QK_LAYER_MOD_MAX = 0x5000, 0x51FF
QK_TAP_DANCE, QK_TAP_DANCE_MAX = 0x5700, 0x57FF
QK_MACRO, QK_MACRO_MAX = 0x7700, 0x777F
QK_KB, QK_KB_MAX = 0x7E00, 0x7E3F

# 0x5200-0x52FF: 8 blocks of 32 (layer / mod bits in the low 5 bits).
_LAYER_FUNCS = {
    0x5200: "TO",
    0x5220: "MO",
    0x5240: "DF",
    0x5260: "TG",
    0x5280: "OSL",
    0x52A0: "OSM",
    0x52C0: "TT",
    0x52E0: "PDF",
}

# --- Basic keycodes (0x00-0xFF) --------------------------------------------
# Unshifted / shifted legends for US-layout keys that carry two symbols.
_US_PAIRS = {
    0x1E: ("1", "!"),
    0x1F: ("2", "@"),
    0x20: ("3", "#"),
    0x21: ("4", "$"),
    0x22: ("5", "%"),
    0x23: ("6", "^"),
    0x24: ("7", "&"),
    0x25: ("8", "*"),
    0x26: ("9", "("),
    0x27: ("0", ")"),
    0x2D: ("-", "_"),
    0x2E: ("=", "+"),
    0x2F: ("[", "{"),
    0x30: ("]", "}"),
    0x31: ("\\", "|"),
    0x32: ("#", "~"),  # KC_NONUS_HASH
    0x33: (";", ":"),
    0x34: ("'", '"'),
    0x35: ("`", "~"),
    0x36: (",", "<"),
    0x37: (".", ">"),
    0x38: ("/", "?"),
    0x64: ("\\", "|"),  # KC_NONUS_BACKSLASH
}

_BASIC = {
    0x00: "—",  # KC_NO (disabled)
    0x01: "▽",  # KC_TRNS
    0x28: "Enter",
    0x29: "Esc",
    0x2A: "Backspace",
    0x2B: "Tab",
    0x2C: "Space",
    0x39: "Caps",
    0x46: "PrtSc",
    0x47: "ScrLk",
    0x48: "Pause",
    0x49: "Ins",
    0x4A: "Home",
    0x4B: "PgUp",
    0x4C: "Del",
    0x4D: "End",
    0x4E: "PgDn",
    0x4F: "→",
    0x50: "←",
    0x51: "↓",
    0x52: "↑",
    0x53: "NumLk",
    0x54: "KP /",
    0x55: "KP *",
    0x56: "KP -",
    0x57: "KP +",
    0x58: "KP Enter",
    0x63: "KP .",
    0x65: "Menu",
    0x66: "Power",
    0x67: "KP =",
    0x74: "Exec",
    0x75: "Help",
    0x76: "Menu",
    0x77: "Select",
    0x78: "Stop",
    0x79: "Again",
    0x7A: "Undo",
    0x7B: "Cut",
    0x7C: "Copy",
    0x7D: "Paste",
    0x7E: "Find",
    0x7F: "Mute",
    0x80: "Vol+",
    0x81: "Vol-",
    0x85: "KP ,",
    0x87: "ろ",  # KC_INT1 (JIS \_)
    0x88: "Kana",  # KC_INT2 (JIS katakana/hiragana)
    0x89: "¥",  # KC_INT3
    0x8A: "変換",  # KC_INT4
    0x8B: "無変換",  # KC_INT5
    0x90: "かな",  # KC_LNG1 (Mac kana)
    0x91: "英数",  # KC_LNG2 (Mac eisu)
    0xA5: "Power",
    0xA6: "Sleep",
    0xA7: "Wake",
    0xA8: "Mute",
    0xA9: "Vol+",
    0xAA: "Vol-",
    0xAB: "Next",
    0xAC: "Prev",
    0xAD: "Stop",
    0xAE: "Play",
    0xAF: "Media",
    0xB0: "Eject",
    0xB1: "Mail",
    0xB2: "Calc",
    0xB3: "My PC",
    0xB4: "Search",
    0xB5: "Web Home",
    0xB6: "Back",
    0xB7: "Forward",
    0xB8: "Web Stop",
    0xB9: "Refresh",
    0xBA: "Favorites",
    0xBB: "FFwd",
    0xBC: "Rewind",
    0xBD: "Bri+",
    0xBE: "Bri-",
    0xBF: "Ctrl Panel",
    0xC0: "Assistant",
    0xC1: "Mission Ctrl",
    0xC2: "Launchpad",
    0xCD: "Mouse ↑",
    0xCE: "Mouse ↓",
    0xCF: "Mouse ←",
    0xD0: "Mouse →",
    0xD9: "Wheel ↑",
    0xDA: "Wheel ↓",
    0xDB: "Wheel ←",
    0xDC: "Wheel →",
    0xDD: "Accel 0",
    0xDE: "Accel 1",
    0xDF: "Accel 2",
    0xE0: "Ctrl",
    0xE1: "Shift",
    0xE2: "Opt",
    0xE3: "Cmd",
    0xE4: "RCtrl",
    0xE5: "RShift",
    0xE6: "ROpt",
    0xE7: "RCmd",
}
for _i in range(26):  # KC_A..KC_Z
    _BASIC[0x04 + _i] = chr(ord("A") + _i)
for _i in range(12):  # KC_F1..KC_F12
    _BASIC[0x3A + _i] = f"F{_i + 1}"
for _i in range(12):  # KC_F13..KC_F24
    _BASIC[0x68 + _i] = f"F{_i + 13}"
for _i in range(9):  # KC_KP_1..KC_KP_9
    _BASIC[0x59 + _i] = f"KP {_i + 1}"
_BASIC[0x62] = "KP 0"
for _i in range(8):  # KC_MS_BTN1..KC_MS_BTN8
    _BASIC[0xD1 + _i] = f"Mouse Btn{_i + 1}"

_QUANTUM = {
    0x7C00: "Boot",
    0x7C01: "Reboot",
    0x7C02: "Debug",
    0x7C03: "EE Clr",
    0x7C16: "Esc\n`",  # QK_GESC
}

# Launcher assigns device keys by their position in customKeycodes.
_KEYCHRON = {QK_KB + i: item['label'] for i, item in enumerate(_catalog['custom'])}
for _code, _name in LAUNCHER.items():
    if _code <= 0xFF:
        _BASIC.setdefault(_code, _name.removeprefix('KC_'))

# Mod bit order follows Apple's ⌃⌥⇧⌘ convention.
_MOD_ORDER = ((0x01, "Ctrl"), (0x04, "Opt"), (0x02, "Shift"), (0x08, "Cmd"))


def _hex(value: int) -> str:
    return f"0x{value:04X}"


def _mods(bits: int) -> str:
    """5-bit QMK mod mask -> 'Ctrl+Shift'; bit 0x10 marks right-hand mods."""
    prefix = "R" if bits & 0x10 else ""
    names = [prefix + name for bit, name in _MOD_ORDER if bits & bit]
    return "+".join(names)


def _basic_single(code: int) -> str:
    """One-line name for a basic keycode (unshifted legend for symbol keys)."""
    if code in _US_PAIRS:
        return _US_PAIRS[code][0]
    return _BASIC.get(code, _hex(code))


def _basic(code: int) -> str:
    if code in _US_PAIRS:
        plain, shifted = _US_PAIRS[code]
        return f"{shifted}\n{plain}"
    return _BASIC.get(code, _hex(code))


def label(value: int) -> str:
    """Return a compact keycap label for a Keychron Launcher keycode value."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"keycode must be int, got {type(value).__name__}")
    if not 0 <= value <= 0xFFFF:
        raise ValueError(f"keycode out of 16-bit range: {value}")

    if value <= 0xFF:
        return _basic(value)

    if QK_MODS <= value <= QK_MODS_MAX:
        bits, code = (value >> 8) & 0x1F, value & 0xFF
        if bits & 0x0F == 0x02 and code in _US_PAIRS:  # S(kc) / RSFT(kc)
            return _US_PAIRS[code][1]
        return f"{_mods(bits)}+{_basic_single(code)}"

    if QK_MOD_TAP <= value <= QK_MOD_TAP_MAX:
        bits, code = (value >> 8) & 0x1F, value & 0xFF
        return f"{_basic_single(code)}\n{_mods(bits)}"

    if QK_LAYER_TAP <= value <= QK_LAYER_TAP_MAX:
        layer, code = (value >> 8) & 0x0F, value & 0xFF
        return f"{_basic_single(code)}\nMO({layer})"

    if QK_LAYER_MOD <= value <= QK_LAYER_MOD_MAX:
        layer, bits = (value >> 5) & 0x0F, value & 0x1F
        return f"LM({layer})\n{_mods(bits)}"

    base = value & 0xFFE0
    if base in _LAYER_FUNCS:
        name, arg = _LAYER_FUNCS[base], value & 0x1F
        if name == "OSM":
            return f"OSM({_mods(arg)})"
        return f"{name}({arg})"

    if QK_TAP_DANCE <= value <= QK_TAP_DANCE_MAX:
        return f"TD({value & 0xFF})"

    if QK_MACRO <= value <= QK_MACRO_MAX:
        return f"M({value & 0x7F})"

    if value in _QUANTUM:
        return _QUANTUM[value]

    if QK_KB <= value <= QK_KB_MAX and value in _KEYCHRON:
        return _KEYCHRON[value]

    return LAUNCHER.get(value, _hex(value))

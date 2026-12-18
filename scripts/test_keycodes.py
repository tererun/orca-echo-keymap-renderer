"""Tests for the Orca echo keycode label decoder (stdlib unittest).

Run: python3 -m unittest scripts/test_keycodes.py
"""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from keycodes import label  # noqa: E402

KEYMAP_JSON = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "tests", "keymap.json",
)


class ReferenceHtmlTest(unittest.TestCase):
    """Values confirmed by the Keychron Launcher HTML export."""

    def test_reference_values(self):
        cases = {
            0: "—",
            1: "▽",
            20: "Q",
            4: "A",
            29: "Z",
            42: "Backspace",
            76: "Del",
            53: "~\n`",
            45: "_\n-",
            51: ":\n;",
            54: "<\n,",
            55: ">\n.",
            56: "?\n/",
            224: "Ctrl",
            225: "Shift",
            209: "Mouse Btn1",
            210: "Mouse Btn2",
            338: "Ctrl+↑",
            21026: "MO(2)",
            32263: "Opt",
            32265: "Cmd",
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(label(value), expected)


class BasicKeycodeTest(unittest.TestCase):
    def test_letters_and_digits(self):
        self.assertEqual(label(0x04), "A")
        self.assertEqual(label(0x1D), "Z")
        self.assertEqual(label(0x1E), "!\n1")
        self.assertEqual(label(0x27), ")\n0")

    def test_us_symbols(self):
        self.assertEqual(label(0x2E), "+\n=")
        self.assertEqual(label(0x2F), "{\n[")
        self.assertEqual(label(0x30), "}\n]")
        self.assertEqual(label(0x31), "|\n\\")
        self.assertEqual(label(0x34), "\"\n'")

    def test_named_keys(self):
        self.assertEqual(label(40), "Enter")
        self.assertEqual(label(41), "Esc")
        self.assertEqual(label(43), "Tab")
        self.assertEqual(label(44), "Space")
        self.assertEqual(label(57), "Caps")
        self.assertEqual(label(58), "F1")
        self.assertEqual(label(69), "F12")
        self.assertEqual(label(0x68), "F13")
        self.assertEqual(label(73), "Ins")
        self.assertEqual(label(0x4A), "Home")
        self.assertEqual(label(0x4B), "PgUp")
        self.assertEqual(label(0x4D), "End")
        self.assertEqual(label(0x4E), "PgDn")
        self.assertEqual(label(79), "→")
        self.assertEqual(label(80), "←")
        self.assertEqual(label(81), "↓")
        self.assertEqual(label(82), "↑")
        self.assertEqual(label(87), "KP +")

    def test_japanese_ime_keys(self):
        self.assertEqual(label(144), "かな")
        self.assertEqual(label(145), "英数")

    def test_media_keys(self):
        # QMK: 0xA8 KC_MUTE, 0xA9 KC_VOLU, 0xAA KC_VOLD
        self.assertEqual(label(168), "Mute")
        self.assertEqual(label(169), "Vol+")
        self.assertEqual(label(170), "Vol-")
        self.assertEqual(label(0xAE), "Play")
        self.assertEqual(label(0xBD), "Bri+")
        self.assertEqual(label(0xBE), "Bri-")
        self.assertEqual(label(0xC1), "Mission Ctrl")
        self.assertEqual(label(0xC2), "Launchpad")

    def test_mouse_keys(self):
        self.assertEqual(label(0xCD), "Mouse ↑")
        self.assertEqual(label(0xD3), "Mouse Btn3")
        self.assertEqual(label(217), "Wheel ↑")
        self.assertEqual(label(218), "Wheel ↓")
        self.assertEqual(label(219), "Wheel ←")
        self.assertEqual(label(220), "Wheel →")

    def test_modifier_keys(self):
        self.assertEqual(label(0xE2), "Opt")
        self.assertEqual(label(0xE3), "Cmd")
        self.assertEqual(label(0xE4), "RCtrl")
        self.assertEqual(label(0xE7), "RCmd")


class ModifiedKeycodeTest(unittest.TestCase):
    def test_shifted_codes_render_as_symbol(self):
        expected = "!@#$%^&*()"
        for offset, char in enumerate(expected):
            with self.subTest(char=char):
                self.assertEqual(label(542 + offset), char)
        self.assertEqual(label(559), "{")
        self.assertEqual(label(560), "}")
        self.assertEqual(label(561), "|")
        self.assertEqual(label(564), "\"")
        self.assertEqual(label(0x0235), "~")
        # Right shift also yields the symbol.
        self.assertEqual(label(0x121E), "!")

    def test_shifted_letter(self):
        self.assertEqual(label(0x0204), "Shift+A")

    def test_mod_combos(self):
        self.assertEqual(label(336), "Ctrl+←")
        self.assertEqual(label(335), "Ctrl+→")
        self.assertEqual(label(337), "Ctrl+↓")
        self.assertEqual(label(801), "Ctrl+Shift+4")
        self.assertEqual(label(802), "Ctrl+Shift+5")
        self.assertEqual(label(817), "Ctrl+Shift+\\")
        self.assertEqual(label(2823), "Ctrl+Shift+Cmd+D")
        self.assertEqual(label(0x0F04), "Ctrl+Opt+Shift+Cmd+A")
        self.assertEqual(label(0x0806), "Cmd+C")
        self.assertEqual(label(0x1806), "RCmd+C")


class LayerKeycodeTest(unittest.TestCase):
    def test_layer_functions(self):
        self.assertEqual(label(20992), "TO(0)")
        self.assertEqual(label(20999), "TO(7)")
        self.assertEqual(label(21025), "MO(1)")
        self.assertEqual(label(21028), "MO(4)")
        self.assertEqual(label(0x5241), "DF(1)")
        self.assertEqual(label(0x5263), "TG(3)")
        self.assertEqual(label(0x5282), "OSL(2)")
        self.assertEqual(label(0x52A2), "OSM(Shift)")
        self.assertEqual(label(0x52C5), "TT(5)")
        self.assertEqual(label(0x52E1), "PDF(1)")

    def test_layer_tap_and_mod_tap(self):
        self.assertEqual(label(0x412C), "Space\nMO(1)")
        self.assertEqual(label(0x4228), "Enter\nMO(2)")
        self.assertEqual(label(0x2104), "A\nCtrl")
        self.assertEqual(label(0x2836), ",\nCmd")
        self.assertEqual(label(0x5022), "LM(1)\nShift")

    def test_misc_quantum(self):
        self.assertEqual(label(0x5703), "TD(3)")
        self.assertEqual(label(0x7700), "M(0)")
        self.assertEqual(label(0x7C00), "Boot")


class ProprietaryAndFallbackTest(unittest.TestCase):
    def test_orca_device_keys(self):
        self.assertEqual([label(0x7E00+i) for i in range(3)], ['BTH1', 'BTH2', 'BTH3'])
        self.assertEqual(label(0x7E1A), 'Tap/Hold')
        self.assertEqual(label(0x7E1E), 'Gesture')
        self.assertEqual(label(0x7E1F), '0x7E1F')
        for code in range(0x7E00, 0x7E1F):
            self.assertNotIn('0x', label(code))

    def test_launcher_codes(self):
        from keycodes import LAUNCHER
        self.assertEqual(len(LAUNCHER), 451)
        for code in LAUNCHER:
            self.assertNotIn('0x', label(code))
        self.assertEqual(label(0x7820), 'RGB_TOG')

    def test_unknown_values_use_hex(self):
        self.assertEqual(label(0x00F0), "0x00F0")
        self.assertEqual(label(0x7F00), "0x7F00")

    def test_invalid_input(self):
        for bad in (-1, 0x10000):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    label(bad)
        with self.assertRaises(TypeError):
            label("4")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            label(True)


class KeymapFileTest(unittest.TestCase):
    @unittest.skipUnless(os.path.exists(KEYMAP_JSON), "keymap JSON missing")
    def test_every_value_in_keymap_decodes(self):
        with open(KEYMAP_JSON, encoding="utf-8") as fh:
            data = json.load(fh)
        values = {entry["val"] for layer in data["keymap"] for entry in layer}
        for knob in data.get("knobs", []):
            values.update((knob["left"], knob["right"]))
        for th in data.get("tapHold", []):
            values.update((th["tap"], th["hold"]))
        for value in sorted(values):
            with self.subTest(value=value):
                text = label(value)
                self.assertIsInstance(text, str)
                self.assertTrue(text)


if __name__ == "__main__":
    unittest.main()
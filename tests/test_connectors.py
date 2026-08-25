from __future__ import annotations

import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

import editor_graphicus_ludorum as egl
from connectors.formats import (
    FORMAT_BY_KEY,
    FORMATS,
    bgr555_to_hex,
    decode_tile,
    encode_tile,
    megadrive_to_hex,
)
from connectors.systems import RomCandidate, guess_data_offset


def blank_pixels() -> list[list[int]]:
    return [[0 for _x in range(8)] for _y in range(8)]


def pixels_with_first_row(row: list[int]) -> list[list[int]]:
    pixels = blank_pixels()
    pixels[0] = row[:]
    return pixels


class FormatConnectorTests(unittest.TestCase):
    def assert_known_row_vector(self, format_key: str, row: list[int], checks: dict[int, int]) -> None:
        fmt = FORMAT_BY_KEY[format_key]
        raw = bytearray(fmt.bytes_per_tile)
        for offset, value in checks.items():
            raw[offset] = value

        decoded = decode_tile(format_key, bytes(raw))
        self.assertEqual(decoded[0], row, format_key)

        encoded = encode_tile(format_key, pixels_with_first_row(row))
        for offset, value in checks.items():
            self.assertEqual(encoded[offset], value, f"{format_key} byte {offset}")

    def test_known_console_vectors(self) -> None:
        vectors = [
            ("gb_2bpp", [0, 1, 2, 3, 0, 1, 2, 3], {0: 0x55, 1: 0x33}),
            ("nes_2bpp", [0, 1, 2, 3, 0, 1, 2, 3], {0: 0x55, 8: 0x33}),
            ("snes_4bpp", [0, 1, 2, 3, 4, 5, 6, 7], {0: 0x55, 1: 0x33, 16: 0x0F, 17: 0x00}),
            ("sms_4bpp", [0, 1, 2, 3, 4, 5, 6, 7], {0: 0x55, 1: 0x33, 2: 0x0F, 3: 0x00}),
            ("md_4bpp", [1, 2, 3, 4, 5, 6, 7, 8], {0: 0x12, 1: 0x34, 2: 0x56, 3: 0x78}),
            ("gba_4bpp", [1, 2, 3, 4, 5, 6, 7, 8], {0: 0x21, 1: 0x43, 2: 0x65, 3: 0x87}),
            ("n64_ci4", [1, 2, 3, 4, 5, 6, 7, 8], {0: 0x12, 1: 0x34, 2: 0x56, 3: 0x78}),
            ("n64_ci4_bswap", [1, 2, 3, 4, 5, 6, 7, 8], {0: 0x34, 1: 0x12, 2: 0x78, 3: 0x56}),
            ("linear_8bpp", [0, 1, 2, 3, 4, 5, 6, 7], {0: 0x00, 1: 0x01, 2: 0x02, 3: 0x03, 4: 0x04, 5: 0x05, 6: 0x06, 7: 0x07}),
            ("n64_ci8", [0, 1, 2, 3, 4, 5, 6, 7], {0: 0x00, 1: 0x01, 2: 0x02, 3: 0x03, 4: 0x04, 5: 0x05, 6: 0x06, 7: 0x07}),
            ("n64_ci8_bswap", [0, 1, 2, 3, 4, 5, 6, 7], {0: 0x01, 1: 0x00, 2: 0x03, 3: 0x02, 4: 0x05, 5: 0x04, 6: 0x07, 7: 0x06}),
            ("linear_4bpp", [1, 2, 3, 4, 5, 6, 7, 8], {0: 0x12, 1: 0x34, 2: 0x56, 3: 0x78}),
            ("linear_2bpp", [0, 1, 2, 3, 0, 1, 2, 3], {0: 0x1B, 1: 0x1B}),
            ("mono_1bpp", [1, 0, 1, 0, 1, 0, 1, 0], {0: 0xAA}),
        ]
        for format_key, row, checks in vectors:
            with self.subTest(format_key=format_key):
                self.assert_known_row_vector(format_key, row, checks)

    def test_decode_encode_roundtrip_for_every_format(self) -> None:
        for fmt in FORMATS:
            with self.subTest(format_key=fmt.key):
                pixels = [[(x + y * 3) % fmt.colors for x in range(8)] for y in range(8)]
                encoded = encode_tile(fmt.key, pixels)
                decoded = decode_tile(fmt.key, encoded)
                self.assertEqual(decoded, pixels)

    def test_gba_4bpp_uses_low_nibble_on_the_left(self) -> None:
        raw = bytes([0x12]) + bytes(31)
        pixels = decode_tile("gba_4bpp", raw)
        self.assertEqual(pixels[0][0:2], [2, 1])
        encoded = encode_tile("gba_4bpp", [[2, 1, 0, 0, 0, 0, 0, 0]] + [[0] * 8 for _ in range(7)])
        self.assertEqual(encoded[0], 0x12)

    def test_megadrive_4bpp_uses_high_nibble_on_the_left(self) -> None:
        raw = bytes([0x12]) + bytes(31)
        pixels = decode_tile("md_4bpp", raw)
        self.assertEqual(pixels[0][0:2], [1, 2])

    def test_n64_v64_byteswap_decodes_pairs_before_pixels(self) -> None:
        raw = bytes([0x34, 0x12]) + bytes(30)
        pixels = decode_tile("n64_ci4_bswap", raw)
        self.assertEqual(pixels[0][0:4], [1, 2, 3, 4])

    def test_palette_known_values(self) -> None:
        self.assertEqual(bgr555_to_hex(0x001F), "#ff0000")
        self.assertEqual(bgr555_to_hex(0x03E0), "#00ff00")
        self.assertEqual(megadrive_to_hex(0x000E), "#ff0000")


class SystemConnectorTests(unittest.TestCase):
    def test_known_headers_get_data_offsets(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            nes = temp / "sample.nes"
            nes.write_bytes(b"NES\x1a" + bytes(128))
            self.assertEqual(guess_data_offset(nes, nes.stat().st_size), 16)

            lynx = temp / "sample.lnx"
            lynx.write_bytes(b"LYNX" + bytes(128))
            self.assertEqual(guess_data_offset(lynx, lynx.stat().st_size), 64)


class ConnectorFailureTests(unittest.TestCase):
    def test_scan_survives_connector_decode_exception(self) -> None:
        data = bytes(range(256))
        formats = [FORMAT_BY_KEY["gb_2bpp"]]
        with patch.object(egl, "decode_tile", side_effect=RuntimeError("boom")):
            self.assertEqual(egl.scan_graphics_candidates(data, formats, 0), [])
            self.assertEqual(egl.scan_character_maps(data, formats, 0), [])


class EditorWorkflowTests(unittest.TestCase):
    def make_app(self) -> egl.EditorApp:
        try:
            app = egl.EditorApp()
        except tk.TclError as exc:
            self.skipTest(f"Tk not available: {exc}")
        app.root.withdraw()
        self.addCleanup(lambda: app.root.winfo_exists() and app.root.destroy())
        return app

    def test_open_modify_undo_redo_save_reopen(self) -> None:
        app = self.make_app()
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            rom = temp / "workflow.gb"
            original = bytes(FORMAT_BY_KEY["gb_2bpp"].bytes_per_tile * 4)
            rom.write_bytes(original)

            candidate = RomCandidate(rom, "Game Boy", rom.stat().st_size, "gb_2bpp", 0)
            self.assertTrue(app.load_rom(candidate))
            app.write_pixel(0, 1, 0, 3)
            edited = bytes(app.rom_data)
            self.assertNotEqual(edited, original)
            self.assertTrue(app.dirty)

            app.undo()
            self.assertEqual(bytes(app.rom_data), original)

            app.redo()
            self.assertEqual(bytes(app.rom_data), edited)

            output = temp / "workflow_edited.gb"
            digest = app.save_rom_copy(output)
            self.assertEqual(output.read_bytes(), edited)
            self.assertEqual(len(digest), 64)
            self.assertFalse(app.dirty)

            reopened = RomCandidate(output, "Game Boy", output.stat().st_size, "gb_2bpp", 0)
            self.assertTrue(app.load_rom(reopened))
            self.assertEqual(bytes(app.rom_data), edited)

    def test_empty_truncated_final_offset_and_raw_binary_do_not_crash(self) -> None:
        app = self.make_app()
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)

            empty = temp / "empty.gb"
            empty.write_bytes(b"")
            self.assertTrue(app.load_rom(RomCandidate(empty, "Game Boy", 0, "gb_2bpp", 0)))
            self.assertEqual(app.safe_offset(), 0)

            truncated = temp / "truncated.gb"
            truncated.write_bytes(b"\x12\x34\x56")
            self.assertTrue(app.load_rom(RomCandidate(truncated, "Game Boy", truncated.stat().st_size, "gb_2bpp", 0)))
            app.write_pixel(0, 0, 0, 1)
            self.assertFalse(app.dirty)

            final_offset = temp / "final_offset.gb"
            final_offset.write_bytes(bytes(48))
            self.assertTrue(app.load_rom(RomCandidate(final_offset, "Game Boy", final_offset.stat().st_size, "gb_2bpp", 0)))
            app.offset_var.set("0xFFFF")
            self.assertEqual(app.safe_offset(), 32)

            raw = temp / "font.bin"
            raw.write_bytes(bytes(64))
            raw_candidate = RomCandidate(raw, "Binari cru", raw.stat().st_size, "linear_4bpp", 0)
            self.assertTrue(app.load_rom(raw_candidate))
            self.assertEqual(app.current_candidate.system, "Binari cru")

    def test_render_and_edit_actions_survive_connector_exceptions(self) -> None:
        app = self.make_app()
        with tempfile.TemporaryDirectory() as temp_dir:
            rom = Path(temp_dir) / "broken_connector.gb"
            rom.write_bytes(bytes(64))
            self.assertTrue(app.load_rom(RomCandidate(rom, "Game Boy", rom.stat().st_size, "gb_2bpp", 0)))

            with patch.object(egl, "decode_tile", side_effect=RuntimeError("boom")):
                app.render()
                app.selected_tile_index = 0
                self.assertIsNone(app.selected_tile_pixels())

            with patch.object(egl, "encode_tile", side_effect=RuntimeError("boom")):
                app.selected_tile_index = 0
                app.replace_selected_tile(blank_pixels())
                app.write_pixel(0, 0, 0, 1)
                self.assertFalse(app.dirty)


if __name__ == "__main__":
    unittest.main()

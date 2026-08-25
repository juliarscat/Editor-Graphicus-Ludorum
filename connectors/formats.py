from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TileFormat:
    key: str
    label: str
    bytes_per_tile: int
    colors: int
    description: str


FORMATS = [
    TileFormat("gb_2bpp", "Game Boy / GBC 2bpp", 16, 4, "2 bits per pixel, two bytes per row"),
    TileFormat("nes_2bpp", "NES / FDS 2bpp", 16, 4, "2 separated bitplanes, 16 bytes per tile"),
    TileFormat("snes_4bpp", "SNES / PCE 4bpp planar", 32, 16, "4 bitplanes, common SNES-style format"),
    TileFormat("sms_4bpp", "Master System / Game Gear 4bpp", 32, 16, "4 bytes per row, bitplanes per row"),
    TileFormat("md_4bpp", "Mega Drive 4bpp linear", 32, 16, "4-bit nibbles, high nibble on the left"),
    TileFormat("gba_4bpp", "Game Boy Advance 4bpp linear", 32, 16, "4-bit nibbles, low nibble on the left"),
    TileFormat("n64_ci4", "N64 CI4 / I4 texture", 32, 16, "4-bit N64 texture data, high nibble on the left"),
    TileFormat("n64_ci4_bswap", "N64 CI4 / I4 texture (V64 byte-swap)", 32, 16, "4-bit N64 texture data with swapped byte pairs"),
    TileFormat("n64_ci8", "N64 CI8 / I8 texture", 64, 256, "8-bit N64 texture data"),
    TileFormat("n64_ci8_bswap", "N64 CI8 / I8 texture (V64 byte-swap)", 64, 256, "8-bit N64 texture data with swapped byte pairs"),
    TileFormat("linear_8bpp", "Raw linear 8bpp", 64, 256, "1 byte per pixel, raw view"),
    TileFormat("linear_4bpp", "Raw packed 4bpp", 32, 16, "2 pixels per byte, high nibble on the left"),
    TileFormat("linear_2bpp", "Raw packed 2bpp", 16, 4, "4 pixels per byte, raw view"),
    TileFormat("mono_1bpp", "Raw monochrome 1bpp", 8, 2, "1 bit per pixel, 8 bytes per tile"),
]

FORMAT_BY_KEY = {fmt.key: fmt for fmt in FORMATS}

PALETTES = {
    "Gris": [
        "#000000", "#555555", "#aaaaaa", "#ffffff",
        "#2b2b2b", "#6b6b6b", "#bdbdbd", "#f4f4f4",
        "#242424", "#4f4f4f", "#909090", "#d6d6d6",
        "#101010", "#707070", "#c8c8c8", "#ffffff",
    ],
    "DMG verd": [
        "#0f380f", "#306230", "#8bac0f", "#9bbc0f",
        "#173b1a", "#3f6b2f", "#87a922", "#c7d25f",
        "#102d12", "#2b4f22", "#6d8c1f", "#a8bb37",
        "#081808", "#24451c", "#7aa326", "#d7e27b",
    ],
    "NES fort": [
        "#000000", "#ffffff", "#7c7c7c", "#bc0000",
        "#188000", "#0058f8", "#f8b800", "#f87800",
        "#6844fc", "#d800cc", "#00a844", "#008888",
        "#f8d878", "#a81000", "#58d854", "#f8f8f8",
    ],
    "16 colors net": [
        "#000000", "#ffffff", "#7f7f7f", "#c3c3c3",
        "#8b1e3f", "#e84855", "#f9dc5c", "#f4a261",
        "#2a9d8f", "#43aa8b", "#277da1", "#4d96ff",
        "#6a4c93", "#b56576", "#264653", "#e9c46a",
    ],
}


def clamp(value: int, minimum: int, maximum: int) -> int:
    return max(minimum, min(maximum, value))


def bgr555_to_hex(word: int) -> str:
    r = (word & 0x1F) * 255 // 31
    g = ((word >> 5) & 0x1F) * 255 // 31
    b = ((word >> 10) & 0x1F) * 255 // 31
    return f"#{r:02x}{g:02x}{b:02x}"


def megadrive_to_hex(word: int) -> str:
    r = ((word >> 1) & 0x07) * 255 // 7
    g = ((word >> 5) & 0x07) * 255 // 7
    b = ((word >> 9) & 0x07) * 255 // 7
    return f"#{r:02x}{g:02x}{b:02x}"


def swap_byte_pairs(data: bytes) -> bytes:
    swapped = bytearray(data)
    for index in range(0, len(swapped) - 1, 2):
        swapped[index], swapped[index + 1] = swapped[index + 1], swapped[index]
    return bytes(swapped)


def decode_tile(format_key: str, raw: bytes) -> list[list[int]]:
    storage_key = format_key
    if format_key == "n64_ci4_bswap":
        format_key = "n64_ci4"
    elif format_key == "n64_ci8_bswap":
        format_key = "n64_ci8"
    fmt = FORMAT_BY_KEY[storage_key]
    data = bytes(raw[: fmt.bytes_per_tile]).ljust(fmt.bytes_per_tile, b"\x00")
    if storage_key != format_key:
        data = swap_byte_pairs(data)
    pixels = [[0 for _x in range(8)] for _y in range(8)]

    if format_key == "gb_2bpp":
        for y in range(8):
            lo = data[y * 2]
            hi = data[y * 2 + 1]
            for x in range(8):
                bit = 7 - x
                pixels[y][x] = ((lo >> bit) & 1) | (((hi >> bit) & 1) << 1)
        return pixels

    if format_key == "nes_2bpp":
        for y in range(8):
            lo = data[y]
            hi = data[y + 8]
            for x in range(8):
                bit = 7 - x
                pixels[y][x] = ((lo >> bit) & 1) | (((hi >> bit) & 1) << 1)
        return pixels

    if format_key == "snes_4bpp":
        for y in range(8):
            p0 = data[y * 2]
            p1 = data[y * 2 + 1]
            p2 = data[16 + y * 2]
            p3 = data[16 + y * 2 + 1]
            for x in range(8):
                bit = 7 - x
                pixels[y][x] = (
                    ((p0 >> bit) & 1)
                    | (((p1 >> bit) & 1) << 1)
                    | (((p2 >> bit) & 1) << 2)
                    | (((p3 >> bit) & 1) << 3)
                )
        return pixels

    if format_key == "sms_4bpp":
        for y in range(8):
            planes = data[y * 4 : y * 4 + 4]
            for x in range(8):
                bit = 7 - x
                value = 0
                for plane in range(4):
                    value |= ((planes[plane] >> bit) & 1) << plane
                pixels[y][x] = value
        return pixels

    if format_key in {"md_4bpp", "linear_4bpp", "n64_ci4"}:
        for y in range(8):
            row = data[y * 4 : y * 4 + 4]
            for x in range(8):
                byte = row[x // 2]
                pixels[y][x] = (byte >> 4) & 0x0F if x % 2 == 0 else byte & 0x0F
        return pixels

    if format_key == "gba_4bpp":
        for y in range(8):
            row = data[y * 4 : y * 4 + 4]
            for x in range(8):
                byte = row[x // 2]
                pixels[y][x] = byte & 0x0F if x % 2 == 0 else (byte >> 4) & 0x0F
        return pixels

    if format_key in {"linear_8bpp", "n64_ci8"}:
        for y in range(8):
            for x in range(8):
                pixels[y][x] = data[y * 8 + x]
        return pixels

    if format_key == "linear_2bpp":
        for y in range(8):
            row = data[y * 2 : y * 2 + 2]
            for x in range(8):
                byte = row[x // 4]
                shift = 6 - (x % 4) * 2
                pixels[y][x] = (byte >> shift) & 0x03
        return pixels

    if format_key == "mono_1bpp":
        for y in range(8):
            value = data[y]
            for x in range(8):
                pixels[y][x] = (value >> (7 - x)) & 1
        return pixels

    return pixels


def encode_tile(format_key: str, pixels: list[list[int]]) -> bytes:
    storage_key = format_key
    if format_key == "n64_ci4_bswap":
        format_key = "n64_ci4"
    elif format_key == "n64_ci8_bswap":
        format_key = "n64_ci8"
    fmt = FORMAT_BY_KEY[storage_key]
    max_color = fmt.colors - 1
    out = bytearray(fmt.bytes_per_tile)

    def finish(encoded: bytes) -> bytes:
        return swap_byte_pairs(encoded) if storage_key != format_key else encoded

    if format_key == "gb_2bpp":
        for y in range(8):
            lo = hi = 0
            for x in range(8):
                value = clamp(pixels[y][x], 0, max_color)
                bit = 7 - x
                lo |= (value & 1) << bit
                hi |= ((value >> 1) & 1) << bit
            out[y * 2] = lo
            out[y * 2 + 1] = hi
        return finish(bytes(out))

    if format_key == "nes_2bpp":
        for y in range(8):
            lo = hi = 0
            for x in range(8):
                value = clamp(pixels[y][x], 0, max_color)
                bit = 7 - x
                lo |= (value & 1) << bit
                hi |= ((value >> 1) & 1) << bit
            out[y] = lo
            out[y + 8] = hi
        return finish(bytes(out))

    if format_key == "snes_4bpp":
        for y in range(8):
            p0 = p1 = p2 = p3 = 0
            for x in range(8):
                value = clamp(pixels[y][x], 0, max_color)
                bit = 7 - x
                p0 |= (value & 1) << bit
                p1 |= ((value >> 1) & 1) << bit
                p2 |= ((value >> 2) & 1) << bit
                p3 |= ((value >> 3) & 1) << bit
            out[y * 2] = p0
            out[y * 2 + 1] = p1
            out[16 + y * 2] = p2
            out[16 + y * 2 + 1] = p3
        return finish(bytes(out))

    if format_key == "sms_4bpp":
        for y in range(8):
            planes = [0, 0, 0, 0]
            for x in range(8):
                value = clamp(pixels[y][x], 0, max_color)
                bit = 7 - x
                for plane in range(4):
                    planes[plane] |= ((value >> plane) & 1) << bit
            for plane in range(4):
                out[y * 4 + plane] = planes[plane]
        return finish(bytes(out))

    if format_key in {"md_4bpp", "linear_4bpp", "n64_ci4"}:
        for y in range(8):
            for x in range(0, 8, 2):
                left = clamp(pixels[y][x], 0, max_color)
                right = clamp(pixels[y][x + 1], 0, max_color)
                out[y * 4 + x // 2] = (left << 4) | right
        return finish(bytes(out))

    if format_key == "gba_4bpp":
        for y in range(8):
            for x in range(0, 8, 2):
                left = clamp(pixels[y][x], 0, max_color)
                right = clamp(pixels[y][x + 1], 0, max_color)
                out[y * 4 + x // 2] = left | (right << 4)
        return finish(bytes(out))

    if format_key in {"linear_8bpp", "n64_ci8"}:
        for y in range(8):
            for x in range(8):
                out[y * 8 + x] = clamp(pixels[y][x], 0, 255)
        return finish(bytes(out))

    if format_key == "linear_2bpp":
        for y in range(8):
            b0 = b1 = 0
            for x in range(4):
                b0 |= clamp(pixels[y][x], 0, max_color) << (6 - x * 2)
            for x in range(4, 8):
                b1 |= clamp(pixels[y][x], 0, max_color) << (6 - (x - 4) * 2)
            out[y * 2] = b0
            out[y * 2 + 1] = b1
        return finish(bytes(out))

    if format_key == "mono_1bpp":
        for y in range(8):
            value = 0
            for x in range(8):
                value |= (1 if pixels[y][x] else 0) << (7 - x)
            out[y] = value
        return finish(bytes(out))

    return finish(bytes(out))

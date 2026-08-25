#!/usr/bin/env python3
# Copyright (c) 2026 Júlia Rosell Saldaña
# SPDX-License-Identifier: MIT
"""
Editor Graphicus Ludorum

Editor gràfic de tiles per a ROMs clàssiques. No necessita dependències
externes: usa Tkinter i treballa directament amb una còpia en memòria de la ROM.
"""

from __future__ import annotations

import hashlib
import math
import os
import re
import threading
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from tkinter import colorchooser, filedialog, messagebox
import tkinter as tk
from tkinter import ttk

from connectors.formats import (
    FORMAT_BY_KEY,
    FORMATS,
    PALETTES,
    TileFormat,
    bgr555_to_hex,
    decode_tile,
    encode_tile,
    megadrive_to_hex,
)
from connectors.systems import (
    BIN_ROM_MARKERS,
    BIOS_MARKERS,
    CLASSIC_ROM_EXTENSIONS,
    DISC_AND_MODERN_EXTENSIONS,
    EXTENSION_SYSTEMS,
    SYSTEM_DEFAULT_FORMAT,
    SYSTEM_FORMAT_SUGGESTIONS,
    RomCandidate,
    guess_data_offset,
)


APP_NAME = "Editor Graphicus Ludorum"
VERSION = "1.0"
APP_DIR = Path(__file__).resolve().parent
TMP_DIR = APP_DIR / "Tmp"
EXPORT_DIR = APP_DIR / "Export"

BG = "#0F172A"
PANEL = "#152340"
PANEL_ALT = "#1B2C4F"
BORDER = "#27395C"
TEXT = "#E7F6FF"
MUTED = "#9FB6D4"
LINK = "#0177E3"
LINK_HOVER = "#2E96EE"
LINK_PRESSED = "#0161B8"
DISABLED = "#778FB0"
OK = "#3DD68C"
WARN = "#F2C14E"
ERROR = "#FF7A85"
FIELD_BG = "#0C1526"

DONATION_LINKS = (
    ("PayPal", "https://www.paypal.com/paypalme/crisles87"),
    (
        "GoFundMe",
        "https://www.gofundme.com/f/dona-suport-a-un-espai-de-pensament-lliure-i-creacio-"
        "critica?attribution_id=sl:45a5ad02-f20a-415f-9acc-cc2bc6aa5eb3",
    ),
    ("Stripe", "https://donate.stripe.com/8x2cN53iebCbc4sehg5os00"),
)

AUTHOR = "Júlia Rosell Saldaña"
DONATION_TEXT_CA = (
    "Si aquest dispensari us resulta deliciosament útil, podeu contribuir a mantenir-ne la ràdio "
    "encesa amb una donació. Els servidors que mantenen en línia les aplicacions i els serveis "
    "gratuïts també ho agrairan."
)
DONATION_TEXT_EN = (
    "If you find this dispensary deliciously useful, you can help keep its radio on with a "
    "donation. The servers that keep the free apps and services online will thank you too."
)
DONATION_TEXT_LA = (
    "Si hoc dispensarium iucunde utile tibi videtur, donatione adiuvare potes ut radio eius "
    "accensa maneat. Servitores quoque qui applicationes et officia gratuita sustinent gratias agent."
)

DEFAULT_ROM_ROOTS = [
]

SCAN_HINT_CA = "Clica a Escaneja per trobar els ROMs o selecciona'ls manualment."
SCAN_HINT_EN = "Click Scan to find ROMs or select them manually."
SCAN_HINT_LA = "Preme Perlustra ut ROMs invenias, vel eas manu elige."

SIMPLE_EDIT_HINT_CA = "Per editar el que trobis, activa el mode expert."
SIMPLE_EDIT_HINT_EN = "To edit what you find, enable expert mode."
SIMPLE_EDIT_HINT_LA = "Ut inventa mutes, modum peritum activa."

LANGUAGE_ORDER = ("ca", "en", "la")
LANGUAGE_BUTTON_LABELS = {
    "ca": "English",
    "en": "Latine",
    "la": "Català",
}

EXCLUDED_DIR_WORDS = {
    ".git",
    "__pycache__",
    "3ds",
    "android",
    "dolphin",
    "dreamcast",
    "ds",
    "dsi",
    "epsxe",
    "gamecube",
    "github",
    "ios",
    "linux",
    "nds",
    "nsz",
    "patch",
    "patches",
    "ps1",
    "ps2",
    "ps3",
    "ps4",
    "ps5",
    "psp",
    "psx",
    "ryujinx",
    "switch",
    "tools",
    "vita",
    "wii",
    "wiiu",
    "xbox",
    "xemu",
    "yuzu",
}

DEEP_SCAN_EXCLUDED_DIR_WORDS = EXCLUDED_DIR_WORDS | {
    "$recycle.bin",
    ".cache",
    ".cargo",
    ".gradle",
    ".m2",
    ".npm",
    ".nuget",
    ".rustup",
    ".venv",
    "appdata",
    "application data",
    "cookies",
    "history",
    "inetcache",
    "local settings",
    "logs",
    "node_modules",
    "program files",
    "program files (x86)",
    "programdata",
    "recent",
    "system volume information",
    "temp",
    "tmp",
    "venv",
    "windows",
}

PALETTE_LABELS = {
    "Gris": ("Gris", "Gray", "Grisea"),
    "DMG verd": ("DMG verd", "DMG green", "DMG viridis"),
    "NES fort": ("NES fort", "Bold NES", "NES clara"),
    "16 colors net": ("16 colors net", "Clean 16 colors", "16 colores nitidi"),
}

ARRANGEMENTS = {
    "direct": ("Flux directe", "Direct stream", "Fluxus directus", 1, 1),
    "sprite_8x16": ("Sprite 8x16", "8x16 sprite", "Imago 8x16", 1, 2),
    "sprite_16x8": ("Sprite 16x8", "16x8 sprite", "Imago 16x8", 2, 1),
    "sprite_16x16": ("Sprite 16x16", "16x16 sprite", "Imago 16x16", 2, 2),
    "sprite_24x24": ("Sprite 24x24", "24x24 sprite", "Imago 24x24", 3, 3),
    "sprite_32x32": ("Sprite 32x32", "32x32 sprite", "Imago 32x32", 4, 4),
}

STATIC_TEXTS = (
    ("Només ROMs clàssiques de cartutx o targeta.", "Classic cartridge/card ROMs only.", "ROMs classicae chartaceae tantum."),
    ("Carpetes", "Folders", "Plicae"),
    ("Escaneja", "Scan", "Perlustra"),
    ("Escaneig profund", "Deep scan", "Perlustratio profunda"),
    ("Atura", "Stop", "Siste"),
    ("Obre ROM...", "Open ROM...", "Aperi ROM..."),
    ("Obre binari cru...", "Open raw binary...", "Aperi binarium crudum..."),
    ("Mode simple", "Simple mode", "Modus simplex"),
    ("Mode expert", "Expert mode", "Modus peritus"),
    ("Filtre", "Filter", "Filtrum"),
    ("Sistema", "System", "Systema"),
    ("Mida", "Size", "Magnitudo"),
    ("Carrega seleccionada", "Load selected", "Electam onera"),
    ("Vista", "View", "Visus"),
    ("Format", "Format", "Forma"),
    ("Ordre", "Order", "Ordo"),
    ("Offset", "Offset", "Offset"),
    ("- Pàg", "- Page", "- Pagina"),
    ("+ Pàg", "+ Page", "+ Pagina"),
    ("- Tile", "- Tile", "- Tegula"),
    ("+ Tile", "+ Tile", "+ Tegula"),
    ("Alinea", "Align", "Alinea"),
    ("Busca zona", "Find area", "Inveni zonam"),
    ("Columnes", "Columns", "Columnae"),
    ("Files", "Rows", "Ordines"),
    ("Zoom", "Zoom", "Amplificatio"),
    ("Refresca", "Refresh", "Renova"),
    ("Desfer", "Undo", "Reverte"),
    ("Refer", "Redo", "Itera"),
    ("Exporta PNG", "Export PNG", "Exporta PNG"),
    ("Desa còpia ROM", "Save ROM copy", "Serva exemplar ROM"),
    ("Paleta i tile", "Palette and tile", "Paletta et tegula"),
    ("Paleta", "Palette", "Paletta"),
    ("Offset paleta", "Palette offset", "Offset palettae"),
    ("BGR555", "BGR555", "BGR555"),
    ("Mega Drive", "Mega Drive", "Mega Drive"),
    ("Color...", "Color...", "Color..."),
    ("Mirall H", "Flip H", "Speculum H"),
    ("Mirall V", "Flip V", "Speculum V"),
    ("Neteja tile", "Clear tile", "Munda tegulam"),
    ("Exporta tile BIN", "Export tile BIN", "Exporta tegulam BIN"),
    ("Importa tile BIN", "Import tile BIN", "Importa tegulam BIN"),
    ("Personalitzada", "Custom", "Propria"),
    ("Analitza aquesta ROM", "Analyze this ROM", "Hanc ROM perlustra"),
    ("Radiografia de ROM", "ROM radiography", "Radiographia ROM"),
    ("Resultats", "Results", "Eventus"),
    ("Resultat", "Result", "Eventus"),
    ("Motiu", "Reason", "Causa"),
    ("Extracció gràfica", "Graphic extraction", "Extractio graphica"),
    ("Analitza format", "Scan format", "Perlustra formam"),
    ("Analitza suggerits", "Scan suggested", "Perlustra suasas"),
    ("Salta", "Jump", "Salta"),
    ("Exporta zona", "Export area", "Exporta zonam"),
    ("Puntuació", "Score", "Puncta"),
    ("Tiles actius", "Active tiles", "Tegulae activae"),
    ("Coherència", "Coherence", "Cohaerentia"),
    ("Textos i mapa", "Texts and map", "Textus et mappa"),
    ("Cerca fonts", "Find fonts", "Inveni fontes"),
    ("Cerca textos", "Find texts", "Inveni textus"),
    ("Salta pista", "Jump to hint", "Salta ad indicium"),
    ("Copia offset", "Copy offset", "Copia offset"),
    ("Tipus", "Type", "Genus"),
    ("Detall", "Detail", "Singula"),
    ("Vista prèvia", "Preview", "Praevisio"),
)

GRAPHICS_SCAN_TILE_WINDOWS = (32, 64, 128, 256)
CHARACTER_MAP_TILE_WINDOWS = (64, 96, 128, 256)
GRAPHICS_FIND_TILE_WINDOW = 128

TEXT_WORD_RE = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ']+")
TEXT_SAFE_PUNCTUATION = set(" .,:;!?'-_/()[]{}<>@#$%&*+=|\"")
WINDOWS_1252_EXTRA_TEXT_BYTES = set(range(0x80, 0xA0)) - {0x81, 0x8D, 0x8F, 0x90, 0x9D}
COMMON_WORDS_BY_LANGUAGE = {
    "en": {"the", "you", "press", "start", "game", "save", "menu", "yes", "no", "continue", "option", "select"},
    "es": {"el", "la", "los", "las", "tu", "pulsa", "inicio", "juego", "guardar", "menu", "si", "no", "opcion"},
    "ca": {"el", "la", "els", "les", "tu", "prem", "inici", "joc", "desa", "menu", "menú", "si", "sí", "no", "opcio", "opció"},
    "fr": {"le", "la", "les", "vous", "appuyez", "debut", "jeu", "sauver", "menu", "oui", "non", "option"},
    "de": {"der", "die", "das", "du", "druck", "start", "spiel", "speichern", "menu", "ja", "nein", "option"},
    "it": {"il", "la", "gli", "tu", "premi", "inizio", "gioco", "salva", "menu", "si", "no", "opzione"},
}


@dataclass
class GraphicsHit:
    offset: int
    format_key: str
    score: float
    active_ratio: float
    coherence: float
    entropy: float
    duplicate_ratio: float
    tile_count: int


@dataclass
class CharacterMapHit:
    offset: int
    format_key: str
    score: float
    glyph_ratio: float
    ink_ratio: float
    tile_count: int


@dataclass
class TextHit:
    offset: int
    encoding: str
    score: float
    length: int
    preview: str


@dataclass
class PaletteHit:
    offset: int
    palette_type: str
    score: float
    colors: list[str]


@dataclass
class AnalysisItem:
    kind: str
    offset: int
    score: float
    detail: str
    reason: str
    hit: GraphicsHit | CharacterMapHit | TextHit | PaletteHit


def normalize_part(text: str) -> str:
    return text.casefold().replace("_", " ").replace("-", " ").strip()


def path_has_excluded_dir(path: Path, excluded_words: set[str] | None = None) -> bool:
    words = excluded_words if excluded_words is not None else EXCLUDED_DIR_WORDS
    for part in path.parts:
        normalized = normalize_part(part)
        compact = normalized.replace(" ", "")
        if normalized in words or compact in words:
            return True
    return False


def looks_like_bios_or_helper(path: Path) -> bool:
    name = normalize_part(path.name)
    return any(marker in name for marker in BIOS_MARKERS)


def classify_rom(path: Path) -> RomCandidate | None:
    ext = path.suffix.casefold()
    if ext in DISC_AND_MODERN_EXTENSIONS:
        return None
    if ext not in CLASSIC_ROM_EXTENSIONS:
        return None
    if path_has_excluded_dir(path) or looks_like_bios_or_helper(path):
        return None

    full_text = normalize_part(str(path))
    size = path.stat().st_size

    system = EXTENSION_SYSTEMS.get(ext)

    if ext == ".bin":
        if not any(marker in full_text for marker in BIN_ROM_MARKERS):
            return None
        if size < 8 * 1024 or size > 16 * 1024 * 1024:
            return None
        system = "Mega Drive" if any(marker in full_text for marker in {"genesis", "mega drive", "megadrive", "32x", "sega"}) else "ROM antiga"

    if ext == ".col" and size < 8 * 1024:
        return None

    data_offset = guess_data_offset(path, size)
    default_format = SYSTEM_DEFAULT_FORMAT.get(system or "", "linear_4bpp")
    if ext == ".v64":
        default_format = "n64_ci4_bswap"
    if default_format not in FORMAT_BY_KEY:
        default_format = "linear_4bpp"
    return RomCandidate(path=path, system=system or "ROM antiga", size=size, default_format=default_format, data_offset=data_offset)


def unique_existing_roots(roots: list[Path]) -> list[Path]:
    unique: list[Path] = []
    seen: set[str] = set()
    for root in roots:
        try:
            resolved = root.expanduser().resolve()
        except OSError:
            resolved = root.expanduser()
        key = str(resolved).casefold()
        if key in seen:
            continue
        seen.add(key)
        try:
            if not resolved.exists():
                continue
        except OSError:
            continue
        unique.append(resolved)
    compact: list[Path] = []

    def is_nested(candidate: Path, parent: Path) -> bool:
        if candidate == parent:
            return False
        try:
            candidate.relative_to(parent)
        except ValueError:
            return False
        return True

    for root in sorted(unique, key=lambda item: len(item.parts)):
        if any(is_nested(root, existing) for existing in compact):
            continue
        compact.append(root)
    return compact


def discover_pc_scan_roots() -> list[Path]:
    if os.name == "nt":
        roots: list[Path] = []
        try:
            import ctypes

            bitmask = ctypes.windll.kernel32.GetLogicalDrives()
            for index in range(26):
                if not bitmask & (1 << index):
                    continue
                root_text = f"{chr(65 + index)}:\\"
                drive_type = ctypes.windll.kernel32.GetDriveTypeW(root_text)
                if drive_type in {2, 3, 6}:  # removable, fixed, ramdisk
                    roots.append(Path(root_text))
        except Exception:
            roots = [Path(f"{letter}:\\") for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ" if Path(f"{letter}:\\").exists()]
        return unique_existing_roots(roots)

    roots = [Path.home()]
    try:
        roots.append(Path("/"))
    except OSError:
        pass
    return unique_existing_roots(roots)


def scan_roots(
    roots: list[Path],
    excluded_dir_words: set[str] | None = None,
    cancel_event: threading.Event | None = None,
    progress_callback=None,
) -> tuple[list[RomCandidate], int, int, bool]:
    candidates: list[RomCandidate] = []
    skipped = 0
    scanned = 0
    seen: set[Path] = set()
    roots = unique_existing_roots(roots)

    def ignore_walk_error(_error: OSError) -> None:
        return

    for root in roots:
        if cancel_event is not None and cancel_event.is_set():
            candidates.sort(key=lambda item: (item.system, item.path.name.casefold(), str(item.path).casefold()))
            return candidates, skipped, scanned, True
        for current_root, dirs, files in os.walk(root, onerror=ignore_walk_error):
            if cancel_event is not None and cancel_event.is_set():
                candidates.sort(key=lambda item: (item.system, item.path.name.casefold(), str(item.path).casefold()))
                return candidates, skipped, scanned, True
            current_path = Path(current_root)
            filtered_dirs: list[str] = []
            for dirname in dirs:
                dir_path = current_path / dirname
                if path_has_excluded_dir(dir_path, excluded_dir_words):
                    continue
                try:
                    if dir_path.is_symlink():
                        continue
                except OSError:
                    continue
                filtered_dirs.append(dirname)
            dirs[:] = filtered_dirs
            for filename in files:
                if cancel_event is not None and cancel_event.is_set():
                    candidates.sort(key=lambda item: (item.system, item.path.name.casefold(), str(item.path).casefold()))
                    return candidates, skipped, scanned, True
                scanned += 1
                path = current_path / filename
                try:
                    resolved = path.resolve()
                except OSError:
                    skipped += 1
                    continue
                if resolved in seen:
                    continue
                seen.add(resolved)
                try:
                    candidate = classify_rom(path)
                except OSError:
                    candidate = None
                if candidate:
                    candidates.append(candidate)
                else:
                    skipped += 1
                if progress_callback is not None and scanned % 500 == 0:
                    progress_callback(scanned, len(candidates), current_path)
    candidates.sort(key=lambda item: (item.system, item.path.name.casefold(), str(item.path).casefold()))
    return candidates, skipped, scanned, False


def human_size(size: int) -> str:
    value = float(size)
    for suffix in ("B", "KB", "MB", "GB"):
        if value < 1024 or suffix == "GB":
            if suffix == "B":
                return f"{int(value)} {suffix}"
            return f"{value:.2f} {suffix}"
        value /= 1024
    return f"{size} B"


def parse_hex(text: str) -> int:
    text = text.strip().casefold().replace("0x", "").replace("$", "")
    if not text:
        return 0
    return int(text, 16)


def to_hex(value: int) -> str:
    return f"0x{max(0, value):X}"


def clamp(value: int, minimum: int, maximum: int) -> int:
    return max(minimum, min(maximum, value))


def read_word_le(data: bytearray, offset: int) -> int:
    if offset + 1 >= len(data):
        return 0
    return data[offset] | (data[offset + 1] << 8)


def pixel_entropy(pixels: list[list[int]], color_count: int) -> float:
    counts: dict[int, int] = {}
    total = 0
    for row in pixels:
        for value in row:
            counts[value] = counts.get(value, 0) + 1
            total += 1
    if total == 0 or color_count <= 1:
        return 0.0
    entropy = 0.0
    for count in counts.values():
        probability = count / total
        entropy -= probability * math.log2(probability)
    return entropy / math.log2(color_count)


def pixel_coherence(pixels: list[list[int]]) -> float:
    same = 0
    comparisons = 0
    for y in range(8):
        for x in range(7):
            same += 1 if pixels[y][x] == pixels[y][x + 1] else 0
            comparisons += 1
    for y in range(7):
        for x in range(8):
            same += 1 if pixels[y][x] == pixels[y + 1][x] else 0
            comparisons += 1
    return same / comparisons if comparisons else 0.0


def score_graphics_block(data: bytes | bytearray, offset: int, length: int, fmt: TileFormat) -> GraphicsHit:
    end = min(len(data), offset + length)
    block = data[offset:end]
    tile_count = min(160, len(block) // fmt.bytes_per_tile)
    if tile_count == 0:
        return GraphicsHit(offset, fmt.key, 0.0, 0.0, 0.0, 1.0, 0.0, 0)

    active = 0
    blank = 0
    coherence_sum = 0.0
    entropy_sum = 0.0
    raw_tiles: list[bytes] = []
    color_count = min(fmt.colors, 256)

    for index in range(tile_count):
        raw = bytes(block[index * fmt.bytes_per_tile : (index + 1) * fmt.bytes_per_tile])
        raw_tiles.append(raw)
        if len(set(raw)) <= 1:
            blank += 1
            continue
        try:
            pixels = decode_tile(fmt.key, raw)
        except Exception:
            return GraphicsHit(offset, fmt.key, 0.0, 0.0, 0.0, 1.0, 0.0, tile_count)
        pixel_values = {value for row in pixels for value in row}
        if len(pixel_values) <= 1:
            blank += 1
            continue
        active += 1
        coherence_sum += pixel_coherence(pixels)
        entropy_sum += pixel_entropy(pixels, color_count)

    active_ratio = active / tile_count
    blank_ratio = blank / tile_count
    coherence = coherence_sum / active if active else 0.0
    entropy = entropy_sum / active if active else 1.0
    duplicate_ratio = 1.0 - (len(set(raw_tiles)) / tile_count)

    random_coherence = 1.0 / color_count
    coherence_component = clamp(int(((coherence - random_coherence) / max(0.01, 0.78 - random_coherence)) * 1000), 0, 1000) / 1000
    entropy_component = clamp(int(((0.96 - entropy) / 0.72) * 1000), 0, 1000) / 1000
    active_component = clamp(int((1.0 - abs(active_ratio - 0.62) / 0.62) * 1000), 0, 1000) / 1000
    blank_component = clamp(int((1.0 - abs(blank_ratio - 0.18) / 0.55) * 1000), 0, 1000) / 1000
    duplicate_component = clamp(int(duplicate_ratio * 4.0 * 1000), 0, 1000) / 1000

    score = (
        coherence_component * 0.40
        + entropy_component * 0.27
        + active_component * 0.18
        + duplicate_component * 0.10
        + blank_component * 0.05
    )

    if active_ratio < 0.08:
        score *= active_ratio / 0.08
    if entropy > 0.92 and coherence < random_coherence + 0.08:
        score *= 0.35
    if blank_ratio > 0.92:
        score *= 0.25

    return GraphicsHit(offset, fmt.key, score, active_ratio, coherence, entropy, duplicate_ratio, tile_count)


def scan_graphics_candidates(
    data: bytes | bytearray,
    formats: list[TileFormat],
    start_offset: int,
    tile_windows: tuple[int, ...] = GRAPHICS_SCAN_TILE_WINDOWS,
    max_results: int = 48,
) -> list[GraphicsHit]:
    if not data:
        return []
    hits: list[GraphicsHit] = []
    data_len = len(data)
    for fmt in formats:
        for tile_window in tile_windows:
            block = max(fmt.bytes_per_tile * tile_window, fmt.bytes_per_tile)
            step = max(fmt.bytes_per_tile * 16, block // 4)
            step -= step % fmt.bytes_per_tile
            step = max(step, fmt.bytes_per_tile)
            offset = start_offset - (start_offset % fmt.bytes_per_tile)
            limit = max(0, data_len - fmt.bytes_per_tile)
            while offset <= limit:
                try:
                    hit = score_graphics_block(data, offset, block, fmt)
                except Exception:
                    break
                if hit.score >= 0.28:
                    hits.append(hit)
                offset += step

    hits.sort(key=lambda item: item.score, reverse=True)
    filtered: list[GraphicsHit] = []
    for hit in hits:
        fmt = FORMAT_BY_KEY[hit.format_key]
        close_distance = fmt.bytes_per_tile * max(16, min(hit.tile_count, 256) // 2)
        too_close = False
        for existing in filtered:
            if existing.format_key == hit.format_key and abs(existing.offset - hit.offset) < close_distance:
                too_close = True
                break
        if too_close:
            continue
        filtered.append(hit)
        if len(filtered) >= max_results:
            break
    return filtered


def glyph_metrics(pixels: list[list[int]]) -> tuple[bool, float]:
    counts: dict[int, int] = {}
    for row in pixels:
        for value in row:
            counts[value] = counts.get(value, 0) + 1
    if not counts:
        return False, 0.0
    background = max(counts, key=counts.get)
    ink_points: list[tuple[int, int]] = []
    for y, row in enumerate(pixels):
        for x, value in enumerate(row):
            if value != background:
                ink_points.append((x, y))
    ink_ratio = len(ink_points) / 64
    if not ink_points:
        return False, ink_ratio
    min_x = min(x for x, _y in ink_points)
    max_x = max(x for x, _y in ink_points)
    min_y = min(y for _x, y in ink_points)
    max_y = max(y for _x, y in ink_points)
    width = max_x - min_x + 1
    height = max_y - min_y + 1
    touches_every_edge = min_x == 0 and max_x == 7 and min_y == 0 and max_y == 7
    looks_like_glyph = (
        0.04 <= ink_ratio <= 0.58
        and 2 <= width <= 8
        and 3 <= height <= 8
        and not touches_every_edge
    )
    return looks_like_glyph, ink_ratio


def score_character_map_block(data: bytes | bytearray, offset: int, length: int, fmt: TileFormat) -> CharacterMapHit:
    end = min(len(data), offset + length)
    block = data[offset:end]
    tile_count = min(160, len(block) // fmt.bytes_per_tile)
    if tile_count == 0:
        return CharacterMapHit(offset, fmt.key, 0.0, 0.0, 0.0, 0)

    glyphs = 0
    ink_sum = 0.0
    simple_color_tiles = 0
    blank = 0
    for index in range(tile_count):
        raw = bytes(block[index * fmt.bytes_per_tile : (index + 1) * fmt.bytes_per_tile])
        try:
            pixels = decode_tile(fmt.key, raw)
        except Exception:
            return CharacterMapHit(offset, fmt.key, 0.0, 0.0, 0.0, tile_count)
        values = {value for row in pixels for value in row}
        if len(values) <= 1:
            blank += 1
            continue
        if len(values) <= 3:
            simple_color_tiles += 1
        looks_like_glyph, ink_ratio = glyph_metrics(pixels)
        ink_sum += ink_ratio
        if looks_like_glyph:
            glyphs += 1

    active = max(1, tile_count - blank)
    glyph_ratio = glyphs / tile_count
    active_glyph_ratio = glyphs / active
    simple_ratio = simple_color_tiles / active
    blank_ratio = blank / tile_count
    ink_ratio = ink_sum / active

    glyph_component = clamp(int(active_glyph_ratio * 1000), 0, 1000) / 1000
    density_component = clamp(int((1.0 - abs(ink_ratio - 0.26) / 0.30) * 1000), 0, 1000) / 1000
    blank_component = clamp(int((1.0 - abs(blank_ratio - 0.18) / 0.45) * 1000), 0, 1000) / 1000
    score = glyph_component * 0.58 + density_component * 0.20 + simple_ratio * 0.17 + blank_component * 0.05
    if glyph_ratio < 0.18:
        score *= glyph_ratio / 0.18
    return CharacterMapHit(offset, fmt.key, score, glyph_ratio, ink_ratio, tile_count)


def scan_character_maps(
    data: bytes | bytearray,
    formats: list[TileFormat],
    start_offset: int,
    tile_windows: tuple[int, ...] = CHARACTER_MAP_TILE_WINDOWS,
    max_results: int = 32,
) -> list[CharacterMapHit]:
    hits: list[CharacterMapHit] = []
    if not data:
        return hits
    for fmt in formats:
        for tile_window in tile_windows:
            block = max(fmt.bytes_per_tile * tile_window, fmt.bytes_per_tile)
            step = max(fmt.bytes_per_tile * 8, block // 8)
            step -= step % fmt.bytes_per_tile
            step = max(step, fmt.bytes_per_tile)
            offset = start_offset - (start_offset % fmt.bytes_per_tile)
            limit = max(0, len(data) - fmt.bytes_per_tile)
            while offset <= limit:
                try:
                    hit = score_character_map_block(data, offset, block, fmt)
                except Exception:
                    break
                if hit.score >= 0.34:
                    hits.append(hit)
                offset += step

    hits.sort(key=lambda item: item.score, reverse=True)
    filtered: list[CharacterMapHit] = []
    for hit in hits:
        fmt = FORMAT_BY_KEY[hit.format_key]
        if any(existing.format_key == hit.format_key and abs(existing.offset - hit.offset) < fmt.bytes_per_tile * 48 for existing in filtered):
            continue
        filtered.append(hit)
        if len(filtered) >= max_results:
            break
    return filtered


def is_ascii_text_byte(value: int) -> bool:
    return value in {0x09, 0x0A, 0x0D} or 0x20 <= value <= 0x7E


def is_latin1_text_byte(value: int) -> bool:
    return is_ascii_text_byte(value) or 0xA0 <= value <= 0xFF


def is_windows_1252_text_byte(value: int) -> bool:
    return is_ascii_text_byte(value) or value in WINDOWS_1252_EXTRA_TEXT_BYTES or 0xA0 <= value <= 0xFF


def is_text_char(char: str) -> bool:
    if char in "\t\r\n":
        return True
    if not char or char == "\x00" or not char.isprintable():
        return False
    codepoint = ord(char)
    if 0xD800 <= codepoint <= 0xDFFF:
        return False
    return 0x20 <= codepoint <= 0x024F or char in TEXT_SAFE_PUNCTUATION


def clean_text_preview(raw: bytes, encoding: str) -> str:
    text = raw.decode(encoding, errors="replace")
    text = text.replace("\x00", " ").replace("\r", " ").replace("\n", " ").replace("\t", " ")
    text = " ".join(text.split())
    return text[:96]


def language_text_bonus(text: str) -> float:
    tokens = [token.casefold() for token in TEXT_WORD_RE.findall(text)]
    if not tokens:
        return 0.0
    best = 0.0
    token_set = set(tokens)
    for words in COMMON_WORDS_BY_LANGUAGE.values():
        matches = sum(1 for token in token_set if token in words)
        best = max(best, min(matches, 3) / 3)
    return best * 0.07


def score_text_preview(text: str) -> float:
    if len(text) < 4:
        return 0.0
    letters = sum(char.isalpha() for char in text)
    digits = sum(char.isdigit() for char in text)
    spaces = text.count(" ")
    vowels = sum(char.casefold() in "aeiouàèéíïòóúüâêîôûäëöüáàãõæœ" for char in text)
    weird = sum((not char.isalnum() and char not in TEXT_SAFE_PUNCTUATION) for char in text)
    replacement = text.count("\ufffd")
    length = len(text)
    alpha_ratio = letters / length
    digit_ratio = digits / length
    space_ratio = spaces / length
    vowel_ratio = vowels / max(1, letters)
    weird_ratio = weird / length
    replacement_ratio = replacement / length
    tokens = TEXT_WORD_RE.findall(text)
    word_component = clamp(int((len(tokens) / 5) * 1000), 0, 1000) / 1000
    alpha_component = clamp(int((alpha_ratio / 0.70) * 1000), 0, 1000) / 1000
    space_component = clamp(int((1.0 - abs(space_ratio - 0.15) / 0.24) * 1000), 0, 1000) / 1000
    vowel_component = clamp(int((1.0 - abs(vowel_ratio - 0.40) / 0.36) * 1000), 0, 1000) / 1000
    length_component = clamp(int(min(length, 72) / 72 * 1000), 0, 1000) / 1000
    clean_component = max(0.0, 1.0 - weird_ratio * 8 - replacement_ratio * 5)
    digit_component = max(0.0, 1.0 - max(0.0, digit_ratio - 0.25) * 4)
    score = (
        alpha_component * 0.31
        + space_component * 0.17
        + vowel_component * 0.16
        + length_component * 0.15
        + word_component * 0.12
        + clean_component * 0.07
        + digit_component * 0.02
    )
    return min(1.0, score * (1.0 - replacement_ratio * 0.7) + language_text_bonus(text))


def scan_single_byte_text_candidates(data: bytes | bytearray, encoding: str, byte_checker, label: str) -> list[TextHit]:
    hits: list[TextHit] = []
    index = 0
    data_len = len(data)
    while index < data_len:
        if not byte_checker(data[index]):
            index += 1
            continue
        start = index
        while index < data_len and byte_checker(data[index]):
            index += 1
        raw = bytes(data[start:index]).strip(b"\x00\r\n\t ")
        if len(raw) >= 4:
            preview = clean_text_preview(raw, encoding)
            score = score_text_preview(preview)
            if score >= 0.43:
                hits.append(TextHit(start, label, score, len(raw), preview))
        index += 1
    return hits


def scan_utf16_text_candidates(data: bytes | bytearray, encoding: str, label: str) -> list[TextHit]:
    hits: list[TextHit] = []
    data_len = len(data)
    for parity in (0, 1):
        index = parity
        while index + 1 < data_len:
            try:
                char = bytes(data[index : index + 2]).decode(encoding)
            except UnicodeDecodeError:
                index += 2
                continue
            if not is_text_char(char):
                index += 2
                continue
            start = index
            while index + 1 < data_len:
                try:
                    char = bytes(data[index : index + 2]).decode(encoding)
                except UnicodeDecodeError:
                    break
                if not is_text_char(char):
                    break
                index += 2
            raw = bytes(data[start:index])
            if len(raw) >= 8:
                preview = clean_text_preview(raw, encoding)
                score = score_text_preview(preview)
                if score >= 0.43:
                    hits.append(TextHit(start, label, score, len(raw), preview))
            index += 2
    return hits


def scan_text_candidates(data: bytes | bytearray, max_results: int = 80) -> list[TextHit]:
    hits: list[TextHit] = []
    hits.extend(scan_single_byte_text_candidates(data, "ascii", is_ascii_text_byte, "ASCII"))
    hits.extend(scan_single_byte_text_candidates(data, "latin-1", is_latin1_text_byte, "Latin-1"))
    hits.extend(scan_single_byte_text_candidates(data, "cp1252", is_windows_1252_text_byte, "Windows-1252"))
    hits.extend(scan_utf16_text_candidates(data, "utf-16le", "UTF-16LE"))
    hits.extend(scan_utf16_text_candidates(data, "utf-16be", "UTF-16BE"))

    hits.sort(key=lambda item: (item.score, min(item.length, 120)), reverse=True)
    filtered: list[TextHit] = []
    seen: set[tuple[int, str]] = set()
    for hit in hits:
        key = (hit.offset, hit.preview.casefold())
        if key in seen:
            continue
        seen.add(key)
        filtered.append(hit)
        if len(filtered) >= max_results:
            break
    return filtered


def rgb_from_hex(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    if len(color) != 6:
        return 0, 0, 0
    return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)


def palette_score(colors: list[str]) -> float:
    if len(colors) < 8:
        return 0.0
    unique = len(set(colors))
    if unique < 5:
        return 0.0
    brightness = []
    for color in colors:
        r, g, b = rgb_from_hex(color)
        brightness.append((r + g + b) / (255 * 3))
    spread = max(brightness) - min(brightness)
    mid_colors = sum(0.08 < value < 0.92 for value in brightness) / len(brightness)
    unique_component = min(unique, 16) / 16
    spread_component = clamp(int(spread * 1000), 0, 1000) / 1000
    score = unique_component * 0.48 + spread_component * 0.32 + mid_colors * 0.20
    if colors.count("#000000") > 10 or colors.count("#ffffff") > 10:
        score *= 0.65
    return score


def scan_palette_candidates(data: bytes | bytearray, start_offset: int, max_results: int = 16) -> list[PaletteHit]:
    hits: list[PaletteHit] = []
    if len(data) < 32:
        return hits
    limit = min(len(data) - 32, start_offset + 16 * 1024 * 1024)
    start = max(0, start_offset - (start_offset % 2))
    converters = (("BGR555", bgr555_to_hex), ("Mega Drive", megadrive_to_hex))
    for offset in range(start, limit + 1, 32):
        words = [data[offset + index * 2] | (data[offset + index * 2 + 1] << 8) for index in range(16)]
        if len(set(words)) < 5:
            continue
        for palette_type, converter in converters:
            colors = [converter(word) for word in words]
            score = palette_score(colors)
            if score >= 0.52:
                hits.append(PaletteHit(offset, palette_type, score, colors))
    hits.sort(key=lambda item: item.score, reverse=True)
    filtered: list[PaletteHit] = []
    for hit in hits:
        if any(existing.palette_type == hit.palette_type and abs(existing.offset - hit.offset) < 256 for existing in filtered):
            continue
        filtered.append(hit)
        if len(filtered) >= max_results:
            break
    return filtered


class EditorApp:
    def __init__(self) -> None:
        TMP_DIR.mkdir(exist_ok=True)
        EXPORT_DIR.mkdir(exist_ok=True)
        self.root = tk.Tk()
        self.root.title(f"{APP_NAME} {VERSION}")
        self.root.minsize(1050, 720)
        self.apply_theme()

        self.candidates: list[RomCandidate] = []
        self.visible_candidates: list[RomCandidate] = []
        self.current_candidate: RomCandidate | None = None
        self.rom_data = bytearray()
        self.original_hash = ""
        self.rom_path: Path | None = None
        self.language = tk.StringVar(value="ca")
        self.ui_mode = tk.StringVar(value="simple")
        self.dirty = False
        self.undo_stack: list[list[tuple[int, bytes, bytes]]] = []
        self.redo_stack: list[list[tuple[int, bytes, bytes]]] = []
        self.max_undo = 128

        self.format_var = tk.StringVar(value=FORMATS[0].label)
        self.arrangement_key = "direct"
        self.arrangement_var = tk.StringVar(value="Flux directe")
        self.offset_var = tk.StringVar(value="0x0")
        self.palette_key = "16 colors net"
        self.palette_var = tk.StringVar(value="16 colors net")
        self.palette_colors = list(PALETTES["16 colors net"])
        self.selected_color = tk.IntVar(value=1)
        self.tile_cols_var = tk.IntVar(value=16)
        self.tile_rows_var = tk.IntVar(value=16)
        self.zoom_var = tk.IntVar(value=3)
        self.filter_var = tk.StringVar()
        self.palette_offset_var = tk.StringVar(value="0x0")
        self.root_paths_var = tk.StringVar(value="\n".join(str(root) for root in DEFAULT_ROM_ROOTS))
        self.scan_hint_var = tk.StringVar(value=SCAN_HINT_CA)
        self.footer_author_var = tk.StringVar()
        self.footer_text_var = tk.StringVar()
        self.scan_running = False
        self.scan_deep_mode = False
        self.scan_cancel_event = threading.Event()

        self.raw_image: tk.PhotoImage | None = None
        self.zoomed_image: tk.PhotoImage | None = None
        self.canvas_image_id: int | None = None
        self.language_button: ttk.Button | None = None
        self.mode_button: ttk.Button | None = None
        self.roots_text: tk.Text | None = None
        self.scan_button: ttk.Button | None = None
        self.deep_scan_button: ttk.Button | None = None
        self.stop_scan_button: ttk.Button | None = None
        self.palette_combo: ttk.Combobox | None = None
        self.arrangement_combo: ttk.Combobox | None = None
        self.graphics_tree: ttk.Treeview | None = None
        self.graphics_hits: list[GraphicsHit] = []
        self.graphics_scan_running = False
        self.rom_analysis_running = False
        self.editor_pane: ttk.PanedWindow | None = None
        self.simple_frame: ttk.Frame | None = None
        self.expert_frame: ttk.Frame | None = None
        self.simple_results_tree: ttk.Treeview | None = None
        self.analysis_slider: tk.Scale | None = None
        self.analysis_slider_var = tk.IntVar(value=1)
        self.updating_analysis_slider = False
        self.simple_summary_var = tk.StringVar()
        self.simple_edit_hint_var = tk.StringVar(value=SIMPLE_EDIT_HINT_CA)
        self.simple_thumbnails: list[tk.PhotoImage] = []
        self.analysis_items: list[AnalysisItem] = []
        self.expert_frames: list[ttk.Widget] = []
        self.search_notebook: ttk.Notebook | None = None
        self.discovery_tree: ttk.Treeview | None = None
        self.discovery_hits: list[CharacterMapHit | TextHit] = []
        self.discovery_scan_running = False
        self.selected_tile_index: int | None = None
        self.last_drawn: tuple[int, int, int] | None = None
        self.stroke_originals: dict[int, bytes] = {}

        self._build_ui()
        self.apply_ui_mode()
        self._bind_shortcuts()
        self.root.protocol("WM_DELETE_WINDOW", self.request_close)
        self.refresh_language()
        self.update_tile_info()

    def apply_theme(self) -> None:
        self.root.configure(bg=BG)
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(".", background=BG, foreground=TEXT, font=("Segoe UI", 9))
        style.configure("TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("Footer.TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("Muted.TLabel", background=BG, foreground=MUTED)
        style.configure("Warn.TLabel", background=BG, foreground=WARN)
        style.configure("Footer.TLabel", background=BG, foreground=MUTED)
        style.configure("FooterTitle.TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 9, "bold"))
        style.configure("Link.TLabel", background=BG, foreground=LINK)
        style.configure("TButton", background=PANEL_ALT, foreground=TEXT, bordercolor=BORDER, focusthickness=1, focuscolor=LINK, padding=(10, 4))
        style.map(
            "TButton",
            background=[("pressed", LINK_PRESSED), ("active", "#22375F"), ("disabled", "#131F38")],
            foreground=[("pressed", "#FFFFFF"), ("disabled", DISABLED)],
            bordercolor=[("active", LINK), ("pressed", LINK_PRESSED)],
        )
        style.configure("TEntry", fieldbackground=FIELD_BG, background=FIELD_BG, foreground=TEXT, bordercolor=BORDER, insertcolor=TEXT)
        style.map("TEntry", fieldbackground=[("disabled", "#131F38")], foreground=[("disabled", DISABLED)])
        style.configure("TCombobox", fieldbackground=FIELD_BG, background=PANEL_ALT, foreground=TEXT, bordercolor=BORDER, arrowcolor=TEXT)
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", FIELD_BG)],
            foreground=[("readonly", TEXT)],
            selectbackground=[("readonly", LINK)],
            selectforeground=[("readonly", "#FFFFFF")],
        )
        style.configure("TLabelframe", background=PANEL, foreground=MUTED, bordercolor=BORDER, relief=tk.SOLID)
        style.configure("TLabelframe.Label", background=BG, foreground=MUTED, font=("Segoe UI", 9, "bold"))
        style.configure("Treeview", background=FIELD_BG, fieldbackground=FIELD_BG, foreground=TEXT, bordercolor=BORDER, rowheight=22)
        style.configure("Gallery.Treeview", background=FIELD_BG, fieldbackground=FIELD_BG, foreground=TEXT, bordercolor=BORDER, rowheight=72)
        style.map("Treeview", background=[("selected", LINK)], foreground=[("selected", "#FFFFFF")])
        style.map("Gallery.Treeview", background=[("selected", LINK)], foreground=[("selected", "#FFFFFF")])
        style.configure("Treeview.Heading", background=PANEL_ALT, foreground=MUTED, bordercolor=BORDER, padding=(5, 3))
        style.configure("TNotebook", background=BG, bordercolor=BORDER, tabmargins=(0, 0, 0, 0))
        style.configure("TNotebook.Tab", background=PANEL_ALT, foreground=MUTED, bordercolor=BORDER, padding=(12, 5))
        style.map(
            "TNotebook.Tab",
            background=[("selected", PANEL), ("active", "#22375F")],
            foreground=[("selected", TEXT), ("active", TEXT)],
        )
        style.configure("Vertical.TScrollbar", background=BG, troughcolor=BG, bordercolor=BG, arrowcolor=TEXT)
        style.configure("Horizontal.TScrollbar", background=BG, troughcolor=BG, bordercolor=BG, arrowcolor=TEXT)

    def _build_ui(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        main = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main.grid(row=0, column=0, sticky="nsew")

        left = ttk.Frame(main, padding=8)
        right = ttk.Frame(main, padding=8)
        main.add(left, weight=1)
        main.add(right, weight=3)

        self._build_browser(left)
        self._build_editor(right)
        self._build_footer()

        self.status_var = tk.StringVar(value=self.tr(SCAN_HINT_CA, SCAN_HINT_EN, SCAN_HINT_LA))
        status = ttk.Label(self.root, textvariable=self.status_var, anchor="w", padding=(8, 4), style="Muted.TLabel")
        status.grid(row=2, column=0, sticky="ew")

    def _build_footer(self) -> None:
        footer = ttk.Frame(self.root, style="Footer.TFrame", padding=(8, 8, 8, 6))
        footer.grid(row=1, column=0, sticky="ew")
        footer.columnconfigure(0, weight=1)
        border = tk.Frame(footer, height=1, background=BORDER)
        border.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        author = ttk.Label(footer, textvariable=self.footer_author_var, anchor="center", style="FooterTitle.TLabel")
        author.grid(row=1, column=0, sticky="ew")
        text = ttk.Label(footer, textvariable=self.footer_text_var, anchor="center", justify=tk.CENTER, wraplength=980, style="Footer.TLabel")
        text.grid(row=2, column=0, sticky="ew", pady=(4, 2))
        text.bind("<Configure>", lambda event: text.configure(wraplength=max(320, event.width - 24)))
        links = ttk.Frame(footer, style="Footer.TFrame")
        links.grid(row=3, column=0)
        for index, (name, url) in enumerate(DONATION_LINKS):
            label = ttk.Label(links, text=name, cursor="hand2", style="Link.TLabel")
            label.pack(side=tk.LEFT)
            label.bind("<Button-1>", lambda _event, link=url: webbrowser.open_new_tab(link))
            label.bind("<Enter>", lambda _event, widget=label: widget.configure(foreground=LINK_HOVER))
            label.bind("<Leave>", lambda _event, widget=label: widget.configure(foreground=LINK))
            if index < len(DONATION_LINKS) - 1:
                ttk.Label(links, text=" · ", style="Footer.TLabel").pack(side=tk.LEFT)

    def _build_browser(self, parent: ttk.Frame) -> None:
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(4, weight=1)

        header = ttk.Frame(parent)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)
        title = ttk.Label(header, text=APP_NAME, font=("Segoe UI", 16, "bold"))
        title.grid(row=0, column=0, sticky="w")
        self.mode_button = ttk.Button(header, text="Mode expert", command=self.toggle_ui_mode)
        self.mode_button.grid(row=0, column=1, sticky="e", padx=(0, 8))
        self.language_button = ttk.Button(header, text="English", command=self.toggle_language)
        self.language_button.grid(row=0, column=2, sticky="e")

        subtitle = ttk.Label(parent, text="Només ROMs clàssiques de cartutx o targeta.")
        subtitle.grid(row=1, column=0, sticky="w", pady=(0, 8))

        roots_box = ttk.LabelFrame(parent, text="Carpetes")
        roots_box.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        roots_box.columnconfigure(0, weight=1)
        self.roots_text = tk.Text(roots_box, height=4, width=34, wrap="none")
        self.roots_text.insert("1.0", self.root_paths_var.get())
        self.roots_text.configure(
            background=FIELD_BG,
            foreground=TEXT,
            borderwidth=1,
            relief=tk.SOLID,
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=LINK,
            insertbackground=TEXT,
        )
        self.roots_text.grid(row=0, column=0, sticky="ew", padx=6, pady=6)
        hint = ttk.Label(roots_box, textvariable=self.scan_hint_var, wraplength=320, style="Muted.TLabel")
        hint.grid(row=1, column=0, sticky="ew", padx=6, pady=(0, 6))
        hint.bind("<Configure>", lambda event: hint.configure(wraplength=max(220, event.width - 12)))

        buttons = ttk.Frame(parent)
        buttons.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        buttons.columnconfigure(0, weight=1)
        buttons.columnconfigure(1, weight=1)
        self.scan_button = ttk.Button(buttons, text="Escaneja", command=self.start_scan)
        self.scan_button.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ttk.Button(buttons, text="Obre ROM...", command=self.open_file_dialog).grid(row=0, column=1, sticky="ew", padx=(4, 0))
        self.deep_scan_button = ttk.Button(buttons, text="Escaneig profund", command=self.start_deep_scan)
        self.deep_scan_button.grid(row=1, column=0, sticky="ew", padx=(0, 4), pady=(6, 0))
        ttk.Button(buttons, text="Obre binari cru...", command=self.open_raw_binary_dialog).grid(row=1, column=1, sticky="ew", padx=(4, 0), pady=(6, 0))
        self.stop_scan_button = ttk.Button(buttons, text="Atura", command=self.stop_scan, state=tk.DISABLED)
        self.stop_scan_button.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(6, 0))

        filter_frame = ttk.Frame(parent)
        filter_frame.grid(row=4, column=0, sticky="ew", pady=(0, 4))
        filter_frame.columnconfigure(1, weight=1)
        ttk.Label(filter_frame, text="Filtre").grid(row=0, column=0, sticky="w", padx=(0, 4))
        filter_entry = ttk.Entry(filter_frame, textvariable=self.filter_var)
        filter_entry.grid(row=0, column=1, sticky="ew")
        self.filter_var.trace_add("write", lambda *_args: self.populate_tree())

        list_frame = ttk.Frame(parent)
        list_frame.grid(row=5, column=0, sticky="nsew")
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        parent.rowconfigure(5, weight=1)

        self.tree = ttk.Treeview(list_frame, columns=("system", "size"), show="tree headings", height=18)
        self.tree.heading("#0", text="ROM")
        self.tree.heading("system", text="Sistema")
        self.tree.heading("size", text="Mida")
        self.tree.column("#0", width=260, minwidth=160)
        self.tree.column("system", width=120, minwidth=90)
        self.tree.column("size", width=80, minwidth=70, anchor="e")
        yscroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=yscroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        self.tree.bind("<Double-1>", lambda _event: self.load_selected_candidate())

        ttk.Button(parent, text="Carrega seleccionada", command=self.load_selected_candidate).grid(
            row=6, column=0, sticky="ew", pady=(8, 0)
        )

    def _build_editor(self, parent: ttk.Frame) -> None:
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(1, weight=1)

        self.rom_info_var = tk.StringVar(value="Cap ROM carregada.")
        ttk.Label(parent, textvariable=self.rom_info_var, anchor="w").grid(row=0, column=0, sticky="ew", pady=(0, 6))

        self.editor_pane = ttk.PanedWindow(parent, orient=tk.VERTICAL)
        self.editor_pane.grid(row=1, column=0, sticky="nsew")

        top_frame = ttk.Frame(self.editor_pane)
        top_frame.columnconfigure(0, weight=1)
        top_frame.rowconfigure(0, weight=1)
        canvas_frame = ttk.Frame(self.editor_pane)
        canvas_frame.columnconfigure(0, weight=1)
        canvas_frame.rowconfigure(0, weight=1)
        self.editor_pane.add(top_frame, weight=2)
        self.editor_pane.add(canvas_frame, weight=1)

        self.simple_frame = ttk.LabelFrame(top_frame, text="Radiografia de ROM")
        self.simple_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
        self.simple_frame.columnconfigure(0, weight=1)
        self.simple_frame.rowconfigure(3, weight=1)
        simple_actions = ttk.Frame(self.simple_frame)
        simple_actions.grid(row=0, column=0, sticky="ew", padx=6, pady=(6, 4))
        simple_actions.columnconfigure(0, weight=1)
        simple_actions.columnconfigure(1, weight=1)
        simple_actions.columnconfigure(2, weight=1)
        ttk.Button(simple_actions, text="Analitza aquesta ROM", command=self.start_rom_analysis).grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ttk.Button(simple_actions, text="Obre ROM...", command=self.open_file_dialog).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Button(simple_actions, text="Obre binari cru...", command=self.open_raw_binary_dialog).grid(row=0, column=2, sticky="ew", padx=(4, 0))
        self.simple_summary_var.set(self.tr("Carrega una ROM i prem Analitza aquesta ROM.", "Load a ROM and press Analyze this ROM.", "ROM onera et preme Hanc ROM perlustra."))
        ttk.Label(self.simple_frame, textvariable=self.simple_summary_var, style="Muted.TLabel", wraplength=880).grid(row=1, column=0, sticky="ew", padx=6, pady=(0, 6))
        edit_hint = ttk.Label(self.simple_frame, textvariable=self.simple_edit_hint_var, style="Warn.TLabel", wraplength=880)
        edit_hint.grid(row=2, column=0, sticky="ew", padx=6, pady=(0, 6))
        edit_hint.bind("<Configure>", lambda event: edit_hint.configure(wraplength=max(260, event.width - 12)))
        simple_results_frame = ttk.Frame(self.simple_frame)
        simple_results_frame.grid(row=3, column=0, sticky="nsew", padx=6, pady=(0, 6))
        simple_results_frame.columnconfigure(0, weight=1)
        simple_results_frame.rowconfigure(0, weight=1)
        self.simple_results_tree = ttk.Treeview(
            simple_results_frame,
            columns=("offset", "score", "detail", "reason"),
            show="tree headings",
            height=7,
            style="Gallery.Treeview",
        )
        self.simple_results_tree.heading("#0", text="Resultat")
        self.simple_results_tree.heading("offset", text="Offset")
        self.simple_results_tree.heading("score", text="Puntuació")
        self.simple_results_tree.heading("detail", text="Detall")
        self.simple_results_tree.heading("reason", text="Motiu")
        self.simple_results_tree.column("#0", width=190, minwidth=140)
        self.simple_results_tree.column("offset", width=85, anchor="e")
        self.simple_results_tree.column("score", width=75, anchor="e")
        self.simple_results_tree.column("detail", width=220)
        self.simple_results_tree.column("reason", width=430)
        self.simple_results_tree.grid(row=0, column=0, sticky="nsew")
        self.simple_results_tree.bind("<Double-1>", lambda _event: self.jump_to_selected_analysis_item())
        self.simple_results_tree.bind("<<TreeviewSelect>>", lambda _event: self.sync_analysis_slider_to_selection())
        result_scroll = ttk.Scrollbar(simple_results_frame, orient=tk.VERTICAL, command=self.simple_results_tree.yview)
        self.simple_results_tree.configure(yscrollcommand=result_scroll.set)
        result_scroll.grid(row=0, column=1, sticky="ns")
        self.analysis_slider = tk.Scale(
            simple_results_frame,
            from_=1,
            to=1,
            orient=tk.VERTICAL,
            variable=self.analysis_slider_var,
            command=self.on_analysis_slider,
            background=PANEL,
            foreground=TEXT,
            troughcolor=FIELD_BG,
            activebackground=LINK,
            highlightbackground=BORDER,
            highlightcolor=LINK,
            state=tk.DISABLED,
            width=14,
        )
        self.analysis_slider.grid(row=0, column=2, sticky="ns", padx=(6, 0))

        self.expert_frame = ttk.Frame(top_frame)
        self.expert_frame.grid(row=0, column=0, sticky="nsew")
        self.expert_frame.columnconfigure(0, weight=1)
        self.expert_frame.rowconfigure(2, weight=1)

        controls = ttk.LabelFrame(self.expert_frame, text="Vista")
        controls.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        controls.columnconfigure(0, weight=1)
        view_row = ttk.Frame(controls)
        view_row.grid(row=0, column=0, sticky="ew", padx=4, pady=(4, 0))
        view_row.columnconfigure(1, weight=1)
        layout_row = ttk.Frame(controls)
        layout_row.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 4))
        layout_row.columnconfigure(1, weight=1)

        ttk.Label(view_row, text="Format").grid(row=0, column=0, sticky="w", padx=6, pady=5)
        self.format_combo = ttk.Combobox(
            view_row,
            textvariable=self.format_var,
            values=[fmt.label for fmt in FORMATS],
            state="readonly",
            width=26,
        )
        self.format_combo.grid(row=0, column=1, sticky="ew", padx=6, pady=5)
        self.format_combo.bind("<<ComboboxSelected>>", lambda _event: self.render())

        ttk.Label(view_row, text="Offset").grid(row=0, column=2, sticky="w", padx=6, pady=5)
        ttk.Entry(view_row, textvariable=self.offset_var, width=12).grid(row=0, column=3, sticky="w", padx=6, pady=5)
        ttk.Button(view_row, text="- Pàg", command=lambda: self.move_page(-1)).grid(row=0, column=4, padx=2, pady=5)
        ttk.Button(view_row, text="+ Pàg", command=lambda: self.move_page(1)).grid(row=0, column=5, padx=2, pady=5)
        ttk.Button(view_row, text="- Tile", command=lambda: self.move_tiles(-1)).grid(row=0, column=6, padx=2, pady=5)
        ttk.Button(view_row, text="+ Tile", command=lambda: self.move_tiles(1)).grid(row=0, column=7, padx=2, pady=5)
        ttk.Button(view_row, text="Alinea", command=self.align_offset).grid(row=0, column=8, padx=2, pady=5)
        ttk.Button(view_row, text="Busca zona", command=self.find_next_graphics_area).grid(row=0, column=9, padx=2, pady=5)

        ttk.Label(layout_row, text="Ordre").grid(row=0, column=0, sticky="w", padx=6, pady=5)
        self.arrangement_combo = ttk.Combobox(
            layout_row,
            textvariable=self.arrangement_var,
            values=self.arrangement_display_values(),
            state="readonly",
            width=16,
        )
        self.arrangement_combo.grid(row=0, column=1, sticky="w", padx=6, pady=5)
        self.arrangement_combo.bind("<<ComboboxSelected>>", lambda _event: self.apply_arrangement())

        ttk.Label(layout_row, text="Columnes").grid(row=0, column=2, sticky="w", padx=6, pady=5)
        tk.Spinbox(layout_row, from_=4, to=32, increment=1, textvariable=self.tile_cols_var, width=5, command=self.render, background=FIELD_BG, foreground=TEXT, buttonbackground=PANEL_ALT, insertbackground=TEXT, highlightbackground=BORDER, highlightcolor=LINK).grid(
            row=0, column=3, sticky="w", padx=6, pady=5
        )
        ttk.Label(layout_row, text="Files").grid(row=0, column=4, sticky="w", padx=6, pady=5)
        tk.Spinbox(layout_row, from_=4, to=32, increment=1, textvariable=self.tile_rows_var, width=5, command=self.render, background=FIELD_BG, foreground=TEXT, buttonbackground=PANEL_ALT, insertbackground=TEXT, highlightbackground=BORDER, highlightcolor=LINK).grid(
            row=0, column=5, sticky="w", padx=6, pady=5
        )
        ttk.Label(layout_row, text="Zoom").grid(row=0, column=6, sticky="w", padx=6, pady=5)
        tk.Spinbox(layout_row, from_=1, to=8, increment=1, textvariable=self.zoom_var, width=5, command=self.render, background=FIELD_BG, foreground=TEXT, buttonbackground=PANEL_ALT, insertbackground=TEXT, highlightbackground=BORDER, highlightcolor=LINK).grid(
            row=0, column=7, sticky="w", padx=6, pady=5
        )
        ttk.Button(layout_row, text="Refresca", command=self.render).grid(row=0, column=8, padx=2, pady=5)
        ttk.Button(layout_row, text="Desfer", command=self.undo).grid(row=0, column=9, padx=2, pady=5)
        ttk.Button(layout_row, text="Refer", command=self.redo).grid(row=0, column=10, padx=2, pady=5)
        ttk.Button(layout_row, text="Exporta PNG", command=self.export_png).grid(row=0, column=11, padx=2, pady=5)
        ttk.Button(layout_row, text="Desa còpia ROM", command=self.save_rom_as).grid(row=0, column=12, padx=2, pady=5)

        palette_frame = ttk.LabelFrame(self.expert_frame, text="Paleta i tile")
        palette_frame.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        palette_frame.columnconfigure(1, weight=1)

        ttk.Label(palette_frame, text="Paleta").grid(row=0, column=0, sticky="w", padx=6, pady=5)
        self.palette_combo = ttk.Combobox(
            palette_frame,
            textvariable=self.palette_var,
            values=self.palette_display_values(),
            state="readonly",
            width=18,
        )
        self.palette_combo.grid(row=0, column=1, sticky="w", padx=6, pady=5)
        self.palette_combo.bind("<<ComboboxSelected>>", lambda _event: self.apply_named_palette())
        ttk.Label(palette_frame, text="Offset paleta").grid(row=0, column=2, sticky="w", padx=6, pady=5)
        ttk.Entry(palette_frame, textvariable=self.palette_offset_var, width=12).grid(row=0, column=3, sticky="w", padx=6, pady=5)
        ttk.Button(palette_frame, text="BGR555", command=self.load_bgr555_palette).grid(row=0, column=4, padx=2, pady=5)
        ttk.Button(palette_frame, text="Mega Drive", command=self.load_megadrive_palette).grid(row=0, column=5, padx=2, pady=5)
        ttk.Button(palette_frame, text="Color...", command=self.choose_current_color).grid(row=0, column=6, padx=2, pady=5)

        self.palette_buttons_frame = ttk.Frame(palette_frame)
        self.palette_buttons_frame.grid(row=1, column=0, columnspan=7, sticky="ew", padx=6, pady=6)
        self.palette_buttons: list[tk.Button] = []
        self.rebuild_palette_buttons()

        tile_tools = ttk.Frame(palette_frame)
        tile_tools.grid(row=2, column=0, columnspan=7, sticky="ew", padx=6, pady=(0, 6))
        ttk.Button(tile_tools, text="Mirall H", command=lambda: self.transform_selected_tile("h")).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(tile_tools, text="Mirall V", command=lambda: self.transform_selected_tile("v")).pack(side=tk.LEFT, padx=4)
        ttk.Button(tile_tools, text="Neteja tile", command=self.clear_selected_tile).pack(side=tk.LEFT, padx=4)
        ttk.Button(tile_tools, text="Exporta tile BIN", command=self.export_tile_bin).pack(side=tk.LEFT, padx=4)
        ttk.Button(tile_tools, text="Importa tile BIN", command=self.import_tile_bin).pack(side=tk.LEFT, padx=4)
        self.tile_info_var = tk.StringVar(value="Tile: cap")
        ttk.Label(tile_tools, textvariable=self.tile_info_var).pack(side=tk.LEFT, padx=12)

        self.search_notebook = ttk.Notebook(self.expert_frame)
        self.search_notebook.grid(row=2, column=0, sticky="nsew", pady=(0, 8))

        analysis_frame = ttk.Frame(self.search_notebook, padding=6)
        analysis_frame.columnconfigure(1, weight=1)
        analysis_buttons = ttk.Frame(analysis_frame)
        analysis_buttons.grid(row=0, column=0, sticky="nsw", padx=(0, 8), pady=2)
        ttk.Button(analysis_buttons, text="Analitza format", command=lambda: self.start_graphics_scan(False)).pack(fill=tk.X, pady=(0, 3))
        ttk.Button(analysis_buttons, text="Analitza suggerits", command=lambda: self.start_graphics_scan(True)).pack(fill=tk.X, pady=3)
        ttk.Button(analysis_buttons, text="Salta", command=self.jump_to_selected_graphics_hit).pack(fill=tk.X, pady=3)
        ttk.Button(analysis_buttons, text="Exporta zona", command=self.export_selected_graphics_hit).pack(fill=tk.X, pady=(3, 0))

        self.graphics_tree = ttk.Treeview(
            analysis_frame,
            columns=("offset", "format", "score", "active", "coherence"),
            show="headings",
            height=5,
        )
        self.graphics_tree.heading("offset", text="Offset")
        self.graphics_tree.heading("format", text="Format")
        self.graphics_tree.heading("score", text="Puntuació")
        self.graphics_tree.heading("active", text="Tiles actius")
        self.graphics_tree.heading("coherence", text="Coherència")
        self.graphics_tree.column("offset", width=90, anchor="e")
        self.graphics_tree.column("format", width=180)
        self.graphics_tree.column("score", width=85, anchor="e")
        self.graphics_tree.column("active", width=90, anchor="e")
        self.graphics_tree.column("coherence", width=90, anchor="e")
        self.graphics_tree.grid(row=0, column=1, sticky="ew", pady=2)
        self.graphics_tree.bind("<Double-1>", lambda _event: self.jump_to_selected_graphics_hit())

        discovery_frame = ttk.Frame(self.search_notebook, padding=6)
        discovery_frame.columnconfigure(1, weight=1)
        discovery_buttons = ttk.Frame(discovery_frame)
        discovery_buttons.grid(row=0, column=0, sticky="nsw", padx=(0, 8), pady=2)
        ttk.Button(discovery_buttons, text="Cerca fonts", command=self.start_font_scan).pack(fill=tk.X, pady=(0, 3))
        ttk.Button(discovery_buttons, text="Cerca textos", command=self.start_text_scan).pack(fill=tk.X, pady=3)
        ttk.Button(discovery_buttons, text="Salta pista", command=self.jump_to_selected_discovery).pack(fill=tk.X, pady=3)
        ttk.Button(discovery_buttons, text="Copia offset", command=self.copy_selected_discovery_offset).pack(fill=tk.X, pady=(3, 0))

        self.discovery_tree = ttk.Treeview(
            discovery_frame,
            columns=("kind", "offset", "score", "detail", "preview"),
            show="headings",
            height=5,
        )
        self.discovery_tree.heading("kind", text="Tipus")
        self.discovery_tree.heading("offset", text="Offset")
        self.discovery_tree.heading("score", text="Puntuació")
        self.discovery_tree.heading("detail", text="Detall")
        self.discovery_tree.heading("preview", text="Vista prèvia")
        self.discovery_tree.column("kind", width=90)
        self.discovery_tree.column("offset", width=90, anchor="e")
        self.discovery_tree.column("score", width=85, anchor="e")
        self.discovery_tree.column("detail", width=180)
        self.discovery_tree.column("preview", width=420)
        self.discovery_tree.grid(row=0, column=1, sticky="ew", pady=2)
        self.discovery_tree.bind("<Double-1>", lambda _event: self.jump_to_selected_discovery())

        self.search_notebook.add(analysis_frame, text="Extracció gràfica")
        self.search_notebook.add(discovery_frame, text="Textos i mapa")
        self.expert_frames = [self.expert_frame]

        self.canvas = tk.Canvas(canvas_frame, background=FIELD_BG, highlightthickness=1, highlightbackground=BORDER, highlightcolor=LINK)
        xscroll = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        yscroll = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=xscroll.set, yscrollcommand=yscroll.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        self.canvas.bind("<Button-1>", self.on_canvas_press)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", lambda _event: self._reset_drag_memory())
        self.canvas.bind("<Button-3>", self.pick_color)

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-o>", lambda _event: self.open_file_dialog())
        self.root.bind("<Control-s>", lambda _event: self.save_rom_as())
        self.root.bind("<Control-z>", lambda _event: self.undo())
        self.root.bind("<Control-y>", lambda _event: self.redo())
        self.root.bind("<Control-m>", lambda _event: self.toggle_ui_mode())
        self.root.bind("<Return>", lambda _event: self.load_selected_candidate())
        self.root.bind("<F5>", lambda _event: self.render())

    def tr(self, ca: str, en: str, la: str | None = None) -> str:
        language = self.language.get()
        if language == "en":
            return en
        if language == "la":
            return la if la is not None else en
        return ca

    def palette_display_values(self) -> list[str]:
        return [self.tr(ca, en, la) for ca, en, la in PALETTE_LABELS.values()]

    def palette_display_for_key(self, key: str) -> str:
        ca, en, la = PALETTE_LABELS.get(key, (key, key, key))
        return self.tr(ca, en, la)

    def palette_key_from_display(self, display: str) -> str:
        for key, (ca, en, la) in PALETTE_LABELS.items():
            if display in (key, ca, en, la):
                return key
        return self.palette_key

    def arrangement_display_values(self) -> list[str]:
        return [self.tr(ca, en, la) for ca, en, la, _width, _height in ARRANGEMENTS.values()]

    def arrangement_display_for_key(self, key: str) -> str:
        ca, en, la, _width, _height = ARRANGEMENTS.get(key, ARRANGEMENTS["direct"])
        return self.tr(ca, en, la)

    def arrangement_key_from_display(self, display: str) -> str:
        for key, (ca, en, la, _width, _height) in ARRANGEMENTS.items():
            if display in (key, ca, en, la):
                return key
        return self.arrangement_key

    def apply_arrangement(self) -> None:
        self.arrangement_key = self.arrangement_key_from_display(self.arrangement_var.get())
        self.arrangement_var.set(self.arrangement_display_for_key(self.arrangement_key))
        self.selected_tile_index = None
        self.render()

    def toggle_ui_mode(self) -> None:
        self.ui_mode.set("expert" if self.ui_mode.get() == "simple" else "simple")
        self.apply_ui_mode()
        self.refresh_language()
        self.set_status(
            self.tr(
                "Mode simple activat." if self.ui_mode.get() == "simple" else "Mode expert activat.",
                "Simple mode enabled." if self.ui_mode.get() == "simple" else "Expert mode enabled.",
                "Modus simplex activus." if self.ui_mode.get() == "simple" else "Modus peritus activus.",
            )
        )

    def apply_ui_mode(self) -> None:
        simple = self.ui_mode.get() == "simple"
        if self.simple_frame is not None:
            if simple:
                self.simple_frame.grid()
            else:
                self.simple_frame.grid_remove()
        for frame in self.expert_frames:
            if simple:
                frame.grid_remove()
            else:
                frame.grid()
        if self.mode_button is not None:
            self.mode_button.configure(text=self.tr("Mode expert", "Expert mode", "Modus peritus") if simple else self.tr("Mode simple", "Simple mode", "Modus simplex"))

    def toggle_language(self) -> None:
        current = self.language.get()
        try:
            index = LANGUAGE_ORDER.index(current)
        except ValueError:
            index = 0
        self.language.set(LANGUAGE_ORDER[(index + 1) % len(LANGUAGE_ORDER)])
        self.refresh_language()
        self.update_tile_info()
        self.set_status(self.tr("Idioma canviat a català.", "Language switched to English.", "Lingua in Latinam mutata."))

    def refresh_language(self) -> None:
        target_language = self.language.get()
        self.footer_author_var.set(self.tr(f"Fet per {AUTHOR}", f"Made by {AUTHOR}", f"Factum a {AUTHOR}"))
        self.footer_text_var.set(self.tr(DONATION_TEXT_CA, DONATION_TEXT_EN, DONATION_TEXT_LA))
        for widget in self.iter_widgets(self.root):
            try:
                current_text = widget.cget("text")
            except tk.TclError:
                continue
            for ca, en, la in STATIC_TEXTS:
                if current_text in (ca, en, la):
                    widget.configure(text=self.tr(ca, en, la))
                    break
        if self.language_button is not None:
            self.language_button.configure(text=LANGUAGE_BUTTON_LABELS.get(target_language, "English"))
        if self.mode_button is not None:
            self.mode_button.configure(
                text=self.tr("Mode expert", "Expert mode", "Modus peritus")
                if self.ui_mode.get() == "simple"
                else self.tr("Mode simple", "Simple mode", "Modus simplex")
            )
        self.scan_hint_var.set(self.tr(SCAN_HINT_CA, SCAN_HINT_EN, SCAN_HINT_LA))
        self.simple_edit_hint_var.set(self.tr(SIMPLE_EDIT_HINT_CA, SIMPLE_EDIT_HINT_EN, SIMPLE_EDIT_HINT_LA))
        if self.palette_combo is not None:
            self.palette_combo.configure(values=self.palette_display_values())
            if self.palette_key == "custom":
                self.palette_var.set(self.tr("Personalitzada", "Custom", "Propria"))
            else:
                self.palette_var.set(self.palette_display_for_key(self.palette_key))
        if self.arrangement_combo is not None:
            self.arrangement_combo.configure(values=self.arrangement_display_values())
            self.arrangement_var.set(self.arrangement_display_for_key(self.arrangement_key))
        if self.search_notebook is not None:
            self.search_notebook.tab(0, text=self.tr("Extracció gràfica", "Graphic extraction", "Extractio graphica"))
            self.search_notebook.tab(1, text=self.tr("Textos i mapa", "Texts and map", "Textus et mappa"))
        if self.simple_results_tree is not None:
            self.simple_results_tree.heading("#0", text=self.tr("Resultat", "Result", "Eventus"))
            self.simple_results_tree.heading("offset", text="Offset")
            self.simple_results_tree.heading("score", text=self.tr("Puntuació", "Score", "Puncta"))
            self.simple_results_tree.heading("detail", text=self.tr("Detall", "Detail", "Singula"))
            self.simple_results_tree.heading("reason", text=self.tr("Motiu", "Reason", "Causa"))
        if not self.analysis_items:
            self.simple_summary_var.set(
                self.tr(
                    "Carrega una ROM i prem Analitza aquesta ROM.",
                    "Load a ROM and press Analyze this ROM.",
                    "ROM onera et preme Hanc ROM perlustra.",
                )
            )
        self.tree.heading("#0", text="ROM")
        self.tree.heading("system", text=self.tr("Sistema", "System", "Systema"))
        self.tree.heading("size", text=self.tr("Mida", "Size", "Magnitudo"))
        if self.graphics_tree is not None:
            self.graphics_tree.heading("offset", text="Offset")
            self.graphics_tree.heading("format", text="Format")
            self.graphics_tree.heading("score", text=self.tr("Puntuació", "Score", "Puncta"))
            self.graphics_tree.heading("active", text=self.tr("Tiles actius", "Active tiles", "Tegulae activae"))
            self.graphics_tree.heading("coherence", text=self.tr("Coherència", "Coherence", "Cohaerentia"))
        if self.discovery_tree is not None:
            self.discovery_tree.heading("kind", text=self.tr("Tipus", "Type", "Genus"))
            self.discovery_tree.heading("offset", text="Offset")
            self.discovery_tree.heading("score", text=self.tr("Puntuació", "Score", "Puncta"))
            self.discovery_tree.heading("detail", text=self.tr("Detall", "Detail", "Singula"))
            self.discovery_tree.heading("preview", text=self.tr("Vista prèvia", "Preview", "Praevisio"))
        if self.candidates:
            self.populate_tree()
        if not self.rom_data:
            self.rom_info_var.set(self.tr("Cap ROM carregada.", "No ROM loaded.", "Nulla ROM onerata."))
        elif self.current_candidate is not None:
            self.rom_info_var.set(
                f"{self.current_candidate.path.name} | {self.system_display(self.current_candidate.system)} | "
                f"{human_size(self.current_candidate.size)} | SHA-256 {self.original_hash[:16]}..."
            )

    def iter_widgets(self, widget: tk.Widget):
        for child in widget.winfo_children():
            yield child
            yield from self.iter_widgets(child)

    def set_status(self, text: str) -> None:
        marker = " *" if self.dirty else ""
        self.status_var.set(f"{text}{marker}")

    def configured_scan_roots(self) -> list[Path]:
        if self.roots_text is not None:
            roots_text = self.roots_text.get("1.0", tk.END)
        else:
            roots_text = self.root_paths_var.get()
        roots = [Path(line.strip().strip('"')) for line in roots_text.splitlines() if line.strip()]
        return unique_existing_roots(roots)

    def update_scan_buttons(self) -> None:
        if self.scan_button is not None:
            self.scan_button.configure(state=tk.DISABLED if self.scan_running else tk.NORMAL)
        if self.deep_scan_button is not None:
            self.deep_scan_button.configure(state=tk.DISABLED if self.scan_running else tk.NORMAL)
        if self.stop_scan_button is not None:
            self.stop_scan_button.configure(state=tk.NORMAL if self.scan_running else tk.DISABLED)

    def start_scan(self) -> None:
        roots = self.configured_scan_roots()
        if not roots:
            self.start_deep_scan()
            return
        self.root_paths_var.set("\n".join(str(root) for root in roots))
        self.start_rom_scan(roots, deep=False)

    def start_deep_scan(self) -> None:
        roots = discover_pc_scan_roots()
        if not roots:
            self.set_status(self.tr("No he trobat cap unitat local per escanejar.", "No local drive was found to scan.", "Nulla unitas localis perlustranda inventa est."))
            return
        self.start_rom_scan(roots, deep=True)

    def start_rom_scan(self, roots: list[Path], deep: bool) -> None:
        if self.scan_running:
            self.set_status(self.tr("Ja hi ha un escaneig en marxa.", "A scan is already running.", "Perlustratio iam currit."))
            return
        self.scan_running = True
        self.scan_deep_mode = deep
        self.scan_cancel_event.clear()
        self.update_scan_buttons()
        if deep:
            root_text = ", ".join(str(root) for root in roots)
            self.set_status(
                self.tr(
                    f"Escaneig profund del PC en marxa: {root_text}",
                    f"Deep PC scan running: {root_text}",
                    f"Perlustratio profunda computatri currit: {root_text}",
                )
            )
        else:
            self.set_status(self.tr("Escanejant carpetes de ROMs...", "Scanning ROM folders...", "Plicae ROM perlustrantur..."))
        thread = threading.Thread(target=self._scan_worker, args=(roots, deep), daemon=True)
        thread.start()

    def stop_scan(self) -> None:
        if not self.scan_running:
            return
        self.scan_cancel_event.set()
        self.set_status(self.tr("Aturant l'escaneig...", "Stopping scan...", "Perlustratio sistitur..."))

    def _scan_worker(self, roots: list[Path], deep: bool) -> None:
        excluded_words = DEEP_SCAN_EXCLUDED_DIR_WORDS if deep else EXCLUDED_DIR_WORDS

        def progress(scanned: int, found: int, current_path: Path) -> None:
            self.root.after(0, lambda s=scanned, f=found, p=str(current_path): self.update_scan_progress(s, f, p, deep))

        candidates, skipped, scanned, cancelled = scan_roots(
            roots,
            excluded_dir_words=excluded_words,
            cancel_event=self.scan_cancel_event,
            progress_callback=progress,
        )
        self.root.after(0, lambda: self.set_scan_results(candidates, skipped, scanned, cancelled, deep))

    def update_scan_progress(self, scanned: int, found: int, current_path: str, deep: bool) -> None:
        if not self.scan_running or deep != self.scan_deep_mode:
            return
        if deep:
            self.set_status(
                self.tr(
                    f"Escaneig profund: {found} ROMs trobades, {scanned} fitxers revisats. Ara: {current_path}",
                    f"Deep scan: {found} ROMs found, {scanned} files checked. Now: {current_path}",
                    f"Perlustratio profunda: {found} ROMs inventae, {scanned} fascicula inspecta. Nunc: {current_path}",
                )
            )
        else:
            self.set_status(
                self.tr(
                    f"Escaneig: {found} ROMs trobades, {scanned} fitxers revisats.",
                    f"Scan: {found} ROMs found, {scanned} files checked.",
                    f"Perlustratio: {found} ROMs inventae, {scanned} fascicula inspecta.",
                )
            )

    def set_scan_results(self, candidates: list[RomCandidate], skipped: int, scanned: int, cancelled: bool, deep: bool) -> None:
        self.scan_running = False
        self.update_scan_buttons()
        self.candidates = candidates
        self.populate_tree()
        if cancelled:
            self.set_status(
                self.tr(
                    f"Escaneig aturat. {len(candidates)} ROMs trobades de {scanned} fitxers revisats.",
                    f"Scan stopped. {len(candidates)} ROMs found from {scanned} checked files.",
                    f"Perlustratio intermissa. {len(candidates)} ROMs inventae ex {scanned} fasciculis inspectis.",
                )
            )
        elif deep:
            self.set_status(
                self.tr(
                    f"Escaneig profund acabat. {len(candidates)} ROMs trobades; {skipped} fitxers ignorats.",
                    f"Deep scan complete. {len(candidates)} ROMs found; {skipped} files ignored.",
                    f"Perlustratio profunda perfecta. {len(candidates)} ROMs inventae; {skipped} fascicula neglecta.",
                )
            )
        else:
            self.set_status(
                self.tr(
                    f"{len(candidates)} ROMs trobades. {skipped} fitxers ignorats pel filtre.",
                    f"{len(candidates)} ROMs found. {skipped} files ignored by the filter.",
                    f"{len(candidates)} ROMs inventae. {skipped} fascicula filtro neglecta.",
                )
            )

    def system_display(self, system: str) -> str:
        if system == "Binari cru":
            return self.tr("Binari cru", "Raw binary", "Binarium crudum")
        return system

    def populate_tree(self) -> None:
        search = normalize_part(self.filter_var.get())
        self.tree.delete(*self.tree.get_children())
        self.visible_candidates = []
        for candidate in self.candidates:
            system = self.system_display(candidate.system)
            haystack = normalize_part(f"{candidate.path} {candidate.system} {system}")
            if search and search not in haystack:
                continue
            index = len(self.visible_candidates)
            self.visible_candidates.append(candidate)
            self.tree.insert(
                "",
                tk.END,
                iid=str(index),
                text=candidate.display_name,
                values=(system, human_size(candidate.size)),
            )

    def selected_candidate(self) -> RomCandidate | None:
        selection = self.tree.selection()
        if not selection:
            return None
        try:
            index = int(selection[0])
        except ValueError:
            return None
        if 0 <= index < len(self.visible_candidates):
            return self.visible_candidates[index]
        return None

    def load_selected_candidate(self) -> None:
        candidate = self.selected_candidate()
        if not candidate:
            self.set_status(self.tr("Selecciona una ROM de la llista.", "Select a ROM from the list.", "Elige ROM ex indice."))
            return
        self.load_rom(candidate)

    def open_file_dialog(self) -> None:
        filetypes = [
            (self.tr("ROMs clàssiques", "Classic ROMs", "ROMs classicae"), " ".join(f"*{ext}" for ext in sorted(CLASSIC_ROM_EXTENSIONS))),
            (self.tr("Tots els fitxers", "All files", "Omnia fascicula"), "*.*"),
        ]
        path = filedialog.askopenfilename(title=self.tr("Obre una ROM", "Open a ROM", "Aperi ROM"), filetypes=filetypes)
        if not path:
            return
        candidate = classify_rom(Path(path))
        if not candidate:
            messagebox.showerror(APP_NAME, self.tr("Aquest fitxer no passa el filtre de ROM clàssica.", "This file does not pass the classic ROM filter.", "Hoc fasciculum filtrum ROM classicae non transit."))
            return
        self.load_rom(candidate)

    def open_raw_binary_dialog(self) -> None:
        filetypes = [
            (self.tr("Binaris crus", "Raw binaries", "Binaria cruda"), "*.*"),
            (self.tr("Tots els fitxers", "All files", "Omnia fascicula"), "*.*"),
        ]
        path = filedialog.askopenfilename(title=self.tr("Obre binari cru", "Open raw binary", "Aperi binarium crudum"), filetypes=filetypes)
        if not path:
            return
        raw_path = Path(path)
        try:
            size = raw_path.stat().st_size
        except OSError as exc:
            messagebox.showerror(APP_NAME, self.tr(f"No s'ha pogut llegir el fitxer:\n{exc}", f"Could not read the file:\n{exc}", f"Fasciculum legere non potui:\n{exc}"))
            return
        candidate = RomCandidate(raw_path, "Binari cru", size, "linear_4bpp", 0)
        self.load_rom(candidate)

    def confirm_discard_changes(self) -> bool:
        if not self.dirty:
            return True
        return messagebox.askyesno(
            APP_NAME,
            self.tr(
                "Hi ha canvis sense desar. Vols descartar-los?",
                "There are unsaved changes. Do you want to discard them?",
                "Mutationes nondum servatae sunt. Visne eas abicere?",
            ),
        )

    def load_rom(self, candidate: RomCandidate) -> bool:
        if not self.confirm_discard_changes():
            return False
        try:
            data = candidate.path.read_bytes()
        except OSError as exc:
            messagebox.showerror(APP_NAME, self.tr(f"No s'ha pogut llegir la ROM:\n{exc}", f"Could not read the ROM:\n{exc}", f"ROM legi non potuit:\n{exc}"))
            return False
        self.current_candidate = candidate
        self.rom_path = candidate.path
        self.rom_data = bytearray(data)
        self.original_hash = hashlib.sha256(data).hexdigest()
        self.dirty = False
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.stroke_originals.clear()
        self.selected_tile_index = None
        self.last_drawn = None
        self.clear_analysis_results()

        fmt = FORMAT_BY_KEY.get(candidate.default_format, FORMAT_BY_KEY["linear_4bpp"])
        self.format_var.set(fmt.label)
        self.offset_var.set(to_hex(candidate.data_offset))
        self.palette_offset_var.set(to_hex(candidate.data_offset))
        self.rom_info_var.set(
            f"{candidate.path.name} | {self.system_display(candidate.system)} | {human_size(candidate.size)} | SHA-256 {self.original_hash[:16]}..."
        )
        if candidate.system == "Binari cru":
            self.set_status(self.tr(f"Binari carregat: {candidate.path}", f"Binary loaded: {candidate.path}", f"Binarium oneratum: {candidate.path}"))
        else:
            self.set_status(self.tr(f"ROM carregada: {candidate.path}", f"ROM loaded: {candidate.path}", f"ROM onerata: {candidate.path}"))
        self.render()
        return True

    def current_format(self) -> TileFormat:
        label = self.format_var.get()
        for fmt in FORMATS:
            if fmt.label == label:
                return fmt
        return FORMATS[0]

    def safe_offset(self) -> int:
        if not self.rom_data:
            return 0
        try:
            offset = parse_hex(self.offset_var.get())
        except ValueError:
            offset = 0
        fmt = self.current_format()
        return clamp(offset, 0, max(0, len(self.rom_data) - fmt.bytes_per_tile))

    def page_tile_count(self) -> int:
        cols, rows = self.effective_grid()
        return cols * rows

    def page_byte_count(self) -> int:
        return self.page_tile_count() * self.current_format().bytes_per_tile

    def arrangement_size(self) -> tuple[int, int]:
        _ca, _en, _la, width, height = ARRANGEMENTS.get(self.arrangement_key, ARRANGEMENTS["direct"])
        return width, height

    def effective_grid(self) -> tuple[int, int]:
        cols = clamp(int(self.tile_cols_var.get()), 4, 32)
        rows = clamp(int(self.tile_rows_var.get()), 4, 32)
        group_width, group_height = self.arrangement_size()
        if group_width > 1:
            cols = max(group_width, cols - (cols % group_width))
        if group_height > 1:
            rows = max(group_height, rows - (rows % group_height))
        return cols, rows

    def display_to_source_tile(self, display_index: int, cols: int) -> int:
        group_width, group_height = self.arrangement_size()
        if group_width == 1 and group_height == 1:
            return display_index
        display_x = display_index % cols
        display_y = display_index // cols
        groups_per_row = max(1, cols // group_width)
        group_x = display_x // group_width
        group_y = display_y // group_height
        local_x = display_x % group_width
        local_y = display_y % group_height
        group_index = group_y * groups_per_row + group_x
        return group_index * group_width * group_height + local_y * group_width + local_x

    def source_to_display_tile(self, source_index: int, cols: int, rows: int) -> int | None:
        for display_index in range(cols * rows):
            if self.display_to_source_tile(display_index, cols) == source_index:
                return display_index
        return None

    def set_offset(self, value: int) -> None:
        fmt = self.current_format()
        value = clamp(value, 0, max(0, len(self.rom_data) - fmt.bytes_per_tile))
        self.offset_var.set(to_hex(value))
        self.render()

    def move_page(self, direction: int) -> None:
        self.set_offset(self.safe_offset() + direction * self.page_byte_count())

    def move_tiles(self, direction: int) -> None:
        self.set_offset(self.safe_offset() + direction * self.current_format().bytes_per_tile)

    def align_offset(self) -> None:
        fmt = self.current_format()
        offset = self.safe_offset()
        aligned = offset - (offset % fmt.bytes_per_tile)
        self.set_offset(aligned)

    def apply_named_palette(self) -> None:
        self.palette_key = self.palette_key_from_display(self.palette_var.get())
        self.palette_colors = list(PALETTES.get(self.palette_key, PALETTES["16 colors net"]))
        self.palette_var.set(self.palette_display_for_key(self.palette_key))
        self.rebuild_palette_buttons()
        self.render()

    def rebuild_palette_buttons(self) -> None:
        for button in self.palette_buttons:
            button.destroy()
        self.palette_buttons = []
        for index, color in enumerate(self.palette_colors[:16]):
            button = tk.Button(
                self.palette_buttons_frame,
                text=str(index),
                width=3,
                background=color,
                foreground=self.contrast_text(color),
                activebackground=color,
                activeforeground=self.contrast_text(color),
                highlightbackground=BORDER,
                highlightcolor=LINK,
                relief=tk.SUNKEN if index == self.selected_color.get() else tk.RAISED,
                command=lambda idx=index: self.select_color(idx),
            )
            button.pack(side=tk.LEFT, padx=2)
            self.palette_buttons.append(button)

    def select_color(self, index: int) -> None:
        fmt = self.current_format()
        self.selected_color.set(clamp(index, 0, min(fmt.colors, len(self.palette_colors)) - 1))
        self.rebuild_palette_buttons()

    @staticmethod
    def contrast_text(color: str) -> str:
        color = color.lstrip("#")
        if len(color) != 6:
            return "#000000"
        r = int(color[0:2], 16)
        g = int(color[2:4], 16)
        b = int(color[4:6], 16)
        return "#000000" if (r * 299 + g * 587 + b * 114) > 150000 else "#ffffff"

    def choose_current_color(self) -> None:
        index = self.selected_color.get()
        chosen = colorchooser.askcolor(color=self.palette_colors[index], title=self.tr("Tria color", "Choose color", "Elige colorem"))
        if not chosen or not chosen[1]:
            return
        self.palette_colors[index] = chosen[1]
        self.palette_key = "custom"
        self.palette_var.set(self.tr("Personalitzada", "Custom", "Propria"))
        self.rebuild_palette_buttons()
        self.render()

    def load_bgr555_palette(self) -> None:
        self.load_palette_words(bgr555_to_hex, self.tr("Paleta BGR555 carregada.", "BGR555 palette loaded.", "Paletta BGR555 onerata."))

    def load_megadrive_palette(self) -> None:
        self.load_palette_words(megadrive_to_hex, self.tr("Paleta Mega Drive carregada.", "Mega Drive palette loaded.", "Paletta Mega Drive onerata."))

    def load_palette_words(self, converter, ok_message: str) -> None:
        if not self.rom_data:
            return
        try:
            offset = parse_hex(self.palette_offset_var.get())
        except ValueError:
            messagebox.showerror(APP_NAME, self.tr("Offset de paleta invàlid.", "Invalid palette offset.", "Offset palettae invalidum."))
            return
        if offset < 0 or offset + 32 > len(self.rom_data):
            messagebox.showerror(APP_NAME, self.tr("La paleta no cap dins la ROM.", "The palette does not fit inside the ROM.", "Paletta intra ROM non capit."))
            return
        colors = []
        for index in range(16):
            colors.append(converter(read_word_le(self.rom_data, offset + index * 2)))
        self.palette_colors = colors
        self.palette_key = "custom"
        self.palette_var.set(self.tr("Personalitzada", "Custom", "Propria"))
        self.rebuild_palette_buttons()
        self.render()
        self.set_status(ok_message)

    def render(self) -> None:
        if not self.rom_data:
            self.canvas.delete("all")
            return
        fmt = self.current_format()
        offset = self.safe_offset()
        self.offset_var.set(to_hex(offset))

        cols, rows = self.effective_grid()
        zoom = clamp(int(self.zoom_var.get()), 1, 8)
        width = cols * 8
        height = rows * 8
        image = self.make_tile_image(offset, fmt, cols, rows)

        self.raw_image = image
        self.zoomed_image = image.zoom(zoom, zoom)
        self.canvas.delete("all")
        self.canvas_image_id = self.canvas.create_image(0, 0, anchor="nw", image=self.zoomed_image)
        self.draw_grid(cols, rows, zoom)
        self.canvas.configure(scrollregion=(0, 0, width * zoom, height * zoom))
        self.update_tile_info()
        order = self.arrangement_display_for_key(self.arrangement_key)
        self.set_status(
            self.tr(
                f"Vista a {to_hex(offset)} | {fmt.label} | {order} | {cols}x{rows} tiles",
                f"View at {to_hex(offset)} | {fmt.label} | {order} | {cols}x{rows} tiles",
                f"Visus ad {to_hex(offset)} | {fmt.label} | {order} | {cols}x{rows} tegulae",
            )
        )

    def make_tile_image(self, offset: int, fmt: TileFormat, cols: int, rows: int) -> tk.PhotoImage:
        width = cols * 8
        height = rows * 8
        image = tk.PhotoImage(width=width, height=height)
        decoded_tiles: list[list[list[int]]] = []
        for display_index in range(cols * rows):
            tile_index = self.display_to_source_tile(display_index, cols)
            tile_offset = offset + tile_index * fmt.bytes_per_tile
            tile_data = self.rom_data[tile_offset : tile_offset + fmt.bytes_per_tile]
            try:
                decoded_tiles.append(decode_tile(fmt.key, tile_data))
            except Exception:
                decoded_tiles.append([[0 for _x in range(8)] for _y in range(8)])
        color_rows: list[str] = []
        for y in range(height):
            tile_y = y // 8
            px_y = y % 8
            row_colors: list[str] = []
            for tile_x in range(cols):
                display_index = tile_y * cols + tile_x
                pixels = decoded_tiles[display_index]
                for px_x in range(8):
                    value = pixels[px_y][px_x] % len(self.palette_colors)
                    row_colors.append(self.palette_colors[value])
            color_rows.append("{" + " ".join(row_colors) + "}")
        image.put(" ".join(color_rows), to=(0, 0))
        return image

    def redraw_tile(self, source_index: int) -> None:
        if self.raw_image is None or self.zoomed_image is None:
            self.render()
            return
        fmt = self.current_format()
        offset = self.tile_offset(source_index)
        if offset < 0 or offset + fmt.bytes_per_tile > len(self.rom_data):
            return
        cols, rows = self.effective_grid()
        display_index = self.source_to_display_tile(source_index, cols, rows)
        if display_index is None:
            self.render()
            return
        zoom = clamp(int(self.zoom_var.get()), 1, 8)
        tile_x = display_index % cols
        tile_y = display_index // cols
        raw_x = tile_x * 8
        raw_y = tile_y * 8
        try:
            pixels = decode_tile(fmt.key, self.rom_data[offset : offset + fmt.bytes_per_tile])
        except Exception:
            pixels = [[0 for _x in range(8)] for _y in range(8)]
        for py, pixel_row in enumerate(pixels):
            colors = [self.palette_colors[value % len(self.palette_colors)] for value in pixel_row]
            self.raw_image.put("{" + " ".join(colors) + "}", to=(raw_x, raw_y + py))
            zoomed_colors: list[str] = []
            for color in colors:
                zoomed_colors.extend([color] * zoom)
            zoom_row = "{" + " ".join(zoomed_colors) + "}"
            for zy in range(zoom):
                self.zoomed_image.put(zoom_row, to=(raw_x * zoom, (raw_y + py) * zoom + zy))
        self.update_tile_info()

    def draw_grid(self, cols: int, rows: int, zoom: int) -> None:
        tile_size = 8 * zoom
        width = cols * tile_size
        height = rows * tile_size
        for x in range(cols + 1):
            self.canvas.create_line(x * tile_size, 0, x * tile_size, height, fill="#404040")
        for y in range(rows + 1):
            self.canvas.create_line(0, y * tile_size, width, y * tile_size, fill="#404040")
        if self.selected_tile_index is not None:
            display_index = self.source_to_display_tile(self.selected_tile_index, cols, rows)
            if display_index is not None:
                sx = display_index % cols
                sy = display_index // cols
                self.canvas.create_rectangle(
                    sx * tile_size,
                    sy * tile_size,
                    (sx + 1) * tile_size,
                    (sy + 1) * tile_size,
                    outline="#ffdd55",
                    width=3,
                )

    def canvas_to_tile_pixel(self, event) -> tuple[int, int, int] | None:
        if not self.rom_data:
            return None
        cols, rows = self.effective_grid()
        zoom = clamp(int(self.zoom_var.get()), 1, 8)
        x = int(self.canvas.canvasx(event.x) // zoom)
        y = int(self.canvas.canvasy(event.y) // zoom)
        if x < 0 or y < 0 or x >= cols * 8 or y >= rows * 8:
            return None
        tile_x = x // 8
        tile_y = y // 8
        pixel_x = x % 8
        pixel_y = y % 8
        display_index = tile_y * cols + tile_x
        return self.display_to_source_tile(display_index, cols), pixel_x, pixel_y

    def tile_offset(self, tile_index: int) -> int:
        return self.safe_offset() + tile_index * self.current_format().bytes_per_tile

    def on_canvas_press(self, event) -> None:
        self.last_drawn = None
        self.stroke_originals.clear()
        self.draw_at_event(event)

    def on_canvas_drag(self, event) -> None:
        self.draw_at_event(event)

    def _reset_drag_memory(self) -> None:
        self.last_drawn = None
        self.finish_stroke()

    def draw_at_event(self, event) -> None:
        location = self.canvas_to_tile_pixel(event)
        if location is None:
            return
        tile_index, px, py = location
        if self.last_drawn == (tile_index, px, py):
            return
        self.last_drawn = (tile_index, px, py)
        self.selected_tile_index = tile_index
        self.write_pixel(tile_index, px, py, self.selected_color.get(), batch=True)

    def pick_color(self, event) -> None:
        location = self.canvas_to_tile_pixel(event)
        if location is None:
            return
        tile_index, px, py = location
        fmt = self.current_format()
        offset = self.tile_offset(tile_index)
        try:
            pixels = decode_tile(fmt.key, self.rom_data[offset : offset + fmt.bytes_per_tile])
        except Exception:
            self.set_status(self.tr("Aquest connector no ha pogut llegir el tile.", "This connector could not read the tile.", "Hic connector tegulam legere non potuit."))
            return
        self.selected_tile_index = tile_index
        self.select_color(pixels[py][px] % min(fmt.colors, len(self.palette_colors)))
        self.render()

    def write_pixel(self, tile_index: int, px: int, py: int, color_index: int, batch: bool = False) -> None:
        fmt = self.current_format()
        offset = self.tile_offset(tile_index)
        if offset < 0 or offset + fmt.bytes_per_tile > len(self.rom_data):
            return
        old = bytes(self.rom_data[offset : offset + fmt.bytes_per_tile])
        try:
            pixels = decode_tile(fmt.key, old)
        except Exception:
            self.set_status(self.tr("Aquest connector no ha pogut descodificar el tile.", "This connector could not decode the tile.", "Hic connector tegulam decodificare non potuit."))
            return
        pixels[py][px] = clamp(color_index, 0, fmt.colors - 1)
        try:
            new = encode_tile(fmt.key, pixels)
        except Exception:
            self.set_status(self.tr("Aquest connector no ha pogut recodificar el tile.", "This connector could not encode the tile.", "Hic connector tegulam codificare non potuit."))
            return
        if old == new:
            return
        if batch:
            self.stroke_originals.setdefault(offset, old)
        else:
            self.push_undo([(offset, old, new)])
        self.rom_data[offset : offset + fmt.bytes_per_tile] = new
        self.dirty = True
        if batch:
            self.redraw_tile(tile_index)
        else:
            self.render()

    def finish_stroke(self) -> None:
        if not self.stroke_originals:
            return
        entry: list[tuple[int, bytes, bytes]] = []
        for offset, old in self.stroke_originals.items():
            new = bytes(self.rom_data[offset : offset + len(old)])
            if old != new:
                entry.append((offset, old, new))
        self.stroke_originals.clear()
        if entry:
            self.push_undo(entry)
            self.render()

    def push_undo(self, entry: list[tuple[int, bytes, bytes]]) -> None:
        if not entry:
            return
        self.undo_stack.append(entry)
        self.redo_stack.clear()
        if len(self.undo_stack) > self.max_undo:
            del self.undo_stack[0]

    def undo(self) -> None:
        if not self.undo_stack:
            self.set_status(self.tr("No hi ha res per desfer.", "Nothing to undo.", "Nihil est revertendum."))
            return
        entry = self.undo_stack.pop()
        for offset, old, _new in entry:
            self.rom_data[offset : offset + len(old)] = old
        self.redo_stack.append(entry)
        self.dirty = True
        self.render()
        first_offset = entry[0][0]
        self.set_status(self.tr(f"Desfet canvi a {to_hex(first_offset)}.", f"Undid change at {to_hex(first_offset)}.", f"Mutatio ad {to_hex(first_offset)} reversa."))

    def redo(self) -> None:
        if not self.redo_stack:
            self.set_status(self.tr("No hi ha res per refer.", "Nothing to redo.", "Nihil est iterandum."))
            return
        entry = self.redo_stack.pop()
        for offset, _old, new in entry:
            self.rom_data[offset : offset + len(new)] = new
        self.undo_stack.append(entry)
        self.dirty = True
        self.render()
        first_offset = entry[0][0]
        self.set_status(self.tr(f"Refet canvi a {to_hex(first_offset)}.", f"Redid change at {to_hex(first_offset)}.", f"Mutatio ad {to_hex(first_offset)} iterata."))

    def selected_tile_pixels(self) -> tuple[int, list[list[int]]] | None:
        if self.selected_tile_index is None:
            self.set_status(self.tr("Selecciona un tile primer.", "Select a tile first.", "Elige tegulam primum."))
            return None
        fmt = self.current_format()
        offset = self.tile_offset(self.selected_tile_index)
        if offset + fmt.bytes_per_tile > len(self.rom_data):
            return None
        try:
            return offset, decode_tile(fmt.key, self.rom_data[offset : offset + fmt.bytes_per_tile])
        except Exception:
            self.set_status(self.tr("Aquest connector no ha pogut llegir el tile.", "This connector could not read the tile.", "Hic connector tegulam legere non potuit."))
            return None

    def replace_selected_tile(self, pixels: list[list[int]]) -> None:
        if self.selected_tile_index is None:
            return
        fmt = self.current_format()
        offset = self.tile_offset(self.selected_tile_index)
        old = bytes(self.rom_data[offset : offset + fmt.bytes_per_tile])
        try:
            new = encode_tile(fmt.key, pixels)
        except Exception:
            self.set_status(self.tr("Aquest connector no ha pogut recodificar el tile.", "This connector could not encode the tile.", "Hic connector tegulam codificare non potuit."))
            return
        if old == new:
            return
        self.push_undo([(offset, old, new)])
        self.rom_data[offset : offset + fmt.bytes_per_tile] = new
        self.dirty = True
        self.render()

    def transform_selected_tile(self, mode: str) -> None:
        selected = self.selected_tile_pixels()
        if not selected:
            return
        _offset, pixels = selected
        if mode == "h":
            new_pixels = [list(reversed(row)) for row in pixels]
        else:
            new_pixels = list(reversed(pixels))
        self.replace_selected_tile(new_pixels)

    def clear_selected_tile(self) -> None:
        selected = self.selected_tile_pixels()
        if not selected:
            return
        _offset, pixels = selected
        color = self.selected_color.get()
        self.replace_selected_tile([[color for _x in range(8)] for _y in pixels])

    def export_tile_bin(self) -> None:
        if self.selected_tile_index is None:
            self.set_status(self.tr("Selecciona un tile primer.", "Select a tile first.", "Elige tegulam primum."))
            return
        fmt = self.current_format()
        offset = self.tile_offset(self.selected_tile_index)
        data = bytes(self.rom_data[offset : offset + fmt.bytes_per_tile])
        filename = filedialog.asksaveasfilename(
            title=self.tr("Exporta tile", "Export tile", "Exporta tegulam"),
            initialdir=EXPORT_DIR,
            defaultextension=".bin",
            initialfile=f"tile_{offset:06X}_{fmt.key}.bin",
            filetypes=[("BIN", "*.bin"), (self.tr("Tots els fitxers", "All files", "Omnia fascicula"), "*.*")],
        )
        if not filename:
            return
        try:
            Path(filename).write_bytes(data)
        except OSError as exc:
            messagebox.showerror(APP_NAME, self.tr(f"No s'ha pogut exportar el tile:\n{exc}", f"Could not export the tile:\n{exc}", f"Tegula exportari non potuit:\n{exc}"))
            return
        self.set_status(self.tr(f"Tile exportat: {filename}", f"Tile exported: {filename}", f"Tegula exportata: {filename}"))

    def import_tile_bin(self) -> None:
        if self.selected_tile_index is None:
            self.set_status(self.tr("Selecciona un tile primer.", "Select a tile first.", "Elige tegulam primum."))
            return
        fmt = self.current_format()
        filename = filedialog.askopenfilename(title=self.tr("Importa tile", "Import tile", "Importa tegulam"), initialdir=EXPORT_DIR, filetypes=[("BIN", "*.bin"), (self.tr("Tots els fitxers", "All files", "Omnia fascicula"), "*.*")])
        if not filename:
            return
        try:
            data = Path(filename).read_bytes()
        except OSError as exc:
            messagebox.showerror(APP_NAME, self.tr(f"No s'ha pogut importar el tile:\n{exc}", f"Could not import the tile:\n{exc}", f"Tegula importari non potuit:\n{exc}"))
            return
        if len(data) < fmt.bytes_per_tile:
            messagebox.showerror(APP_NAME, self.tr(f"El tile té {len(data)} bytes; aquest format en necessita {fmt.bytes_per_tile}.", f"The tile has {len(data)} bytes; this format needs {fmt.bytes_per_tile}.", f"Tegula {len(data)} bytes habet; haec forma {fmt.bytes_per_tile} requirit."))
            return
        offset = self.tile_offset(self.selected_tile_index)
        old = bytes(self.rom_data[offset : offset + fmt.bytes_per_tile])
        new = data[: fmt.bytes_per_tile]
        if old == new:
            return
        self.push_undo([(offset, old, new)])
        self.rom_data[offset : offset + fmt.bytes_per_tile] = new
        self.dirty = True
        self.render()
        self.set_status(self.tr(f"Tile importat a {to_hex(offset)}.", f"Tile imported at {to_hex(offset)}.", f"Tegula ad {to_hex(offset)} importata."))

    def update_tile_info(self) -> None:
        fmt = self.current_format()
        if self.selected_tile_index is None:
            self.tile_info_var.set(self.tr(f"Tile: cap | {fmt.bytes_per_tile} bytes/tile", f"Tile: none | {fmt.bytes_per_tile} bytes/tile", f"Tegula: nulla | {fmt.bytes_per_tile} bytes/tegula"))
            return
        offset = self.tile_offset(self.selected_tile_index)
        self.tile_info_var.set(
            self.tr(
                f"Tile {self.selected_tile_index} | offset {to_hex(offset)} | {fmt.bytes_per_tile} bytes",
                f"Tile {self.selected_tile_index} | offset {to_hex(offset)} | {fmt.bytes_per_tile} bytes",
                f"Tegula {self.selected_tile_index} | offset {to_hex(offset)} | {fmt.bytes_per_tile} bytes",
            )
        )

    def format_label_by_key(self, key: str) -> str:
        fmt = FORMAT_BY_KEY.get(key)
        return fmt.label if fmt else key

    def format_from_key(self, key: str) -> TileFormat:
        return FORMAT_BY_KEY.get(key, self.current_format())

    def clear_analysis_results(self) -> None:
        self.analysis_items = []
        self.simple_thumbnails = []
        if self.simple_results_tree is not None:
            self.simple_results_tree.delete(*self.simple_results_tree.get_children())
        if self.analysis_slider is not None:
            self.updating_analysis_slider = True
            self.analysis_slider.configure(from_=1, to=1, state=tk.DISABLED)
            self.analysis_slider_var.set(1)
            self.updating_analysis_slider = False
        self.simple_summary_var.set(
            self.tr(
                "Carrega una ROM i prem Analitza aquesta ROM.",
                "Load a ROM and press Analyze this ROM.",
                "ROM onera et preme Hanc ROM perlustra.",
            )
        )

    def start_rom_analysis(self) -> None:
        if not self.rom_data:
            self.set_status(self.tr("Carrega una ROM abans d'analitzar.", "Load a ROM before analyzing.", "ROM onera antequam perlustres."))
            return
        if self.rom_analysis_running:
            self.set_status(self.tr("La radiografia ja està en marxa.", "Radiography is already running.", "Radiographia iam currit."))
            return
        self.rom_analysis_running = True
        data = bytes(self.rom_data)
        formats = self.compatible_formats()
        start_offset = self.current_candidate.data_offset if self.current_candidate else 0
        self.simple_summary_var.set(
            self.tr(
                f"Analitzant {len(formats)} formats suggerits...",
                f"Analyzing {len(formats)} suggested formats...",
                f"{len(formats)} formae suasae perlustrantur...",
            )
        )
        self.set_status(
            self.tr(
                "Radiografia de ROM en marxa: gràfics, fonts, textos i paletes.",
                "ROM radiography running: graphics, fonts, texts, and palettes.",
                "Radiographia ROM currit: graphica, fontes, textus et palettae.",
            )
        )
        thread = threading.Thread(target=self._rom_analysis_worker, args=(data, formats, start_offset), daemon=True)
        thread.start()

    def _rom_analysis_worker(self, data: bytes, formats: list[TileFormat], start_offset: int) -> None:
        graphics_hits = scan_graphics_candidates(data, formats, start_offset, max_results=27)
        font_hits = scan_character_maps(data, formats, start_offset, max_results=18)
        text_hits = scan_text_candidates(data, max_results=24)
        palette_hits = scan_palette_candidates(data, start_offset, max_results=12)
        self.root.after(0, lambda: self.set_rom_analysis_results(graphics_hits, font_hits, text_hits, palette_hits))

    def set_rom_analysis_results(
        self,
        graphics_hits: list[GraphicsHit],
        font_hits: list[CharacterMapHit],
        text_hits: list[TextHit],
        palette_hits: list[PaletteHit],
    ) -> None:
        self.rom_analysis_running = False
        self.set_graphics_hits(graphics_hits)
        self.set_discovery_hits([*font_hits, *text_hits])
        self.analysis_items = self.build_analysis_items(graphics_hits, font_hits, text_hits, palette_hits)
        self.populate_analysis_tree()
        total = len(self.analysis_items)
        self.simple_summary_var.set(
            self.tr(
                f"He trobat {total} pistes: {len(graphics_hits)} gràfics, {len(font_hits)} fonts, {len(text_hits)} textos i {len(palette_hits)} paletes.",
                f"Found {total} hints: {len(graphics_hits)} graphics, {len(font_hits)} fonts, {len(text_hits)} texts, and {len(palette_hits)} palettes.",
                f"{total} indicia inventa: {len(graphics_hits)} graphica, {len(font_hits)} fontes, {len(text_hits)} textus et {len(palette_hits)} palettae.",
            )
        )
        self.set_status(
            self.tr(
                f"Radiografia acabada: {total} pistes trobades. Doble clic en un resultat per saltar-hi.",
                f"Radiography complete: {total} hints found. Double-click a result to jump to it.",
                f"Radiographia perfecta: {total} indicia inventa. Bis preme eventum ut salias.",
            )
        )

    def build_analysis_items(
        self,
        graphics_hits: list[GraphicsHit],
        font_hits: list[CharacterMapHit],
        text_hits: list[TextHit],
        palette_hits: list[PaletteHit],
    ) -> list[AnalysisItem]:
        items: list[AnalysisItem] = []
        for hit in graphics_hits:
            items.append(
                AnalysisItem(
                    self.tr("Gràfic", "Graphic", "Graphicum"),
                    hit.offset,
                    hit.score,
                    self.format_label_by_key(hit.format_key),
                    self.explain_graphics_hit(hit),
                    hit,
                )
            )
        for hit in font_hits:
            items.append(
                AnalysisItem(
                    self.tr("Font", "Font", "Fons"),
                    hit.offset,
                    hit.score,
                    self.format_label_by_key(hit.format_key),
                    self.explain_font_hit(hit),
                    hit,
                )
            )
        for hit in palette_hits:
            items.append(
                AnalysisItem(
                    self.tr("Paleta", "Palette", "Paletta"),
                    hit.offset,
                    hit.score,
                    hit.palette_type,
                    self.explain_palette_hit(hit),
                    hit,
                )
            )
        for hit in text_hits:
            items.append(
                AnalysisItem(
                    self.tr("Text", "Text", "Textus"),
                    hit.offset,
                    hit.score,
                    f"{hit.encoding} · {hit.length} B",
                    self.explain_text_hit(hit),
                    hit,
                )
            )
        return items

    def explain_graphics_hit(self, hit: GraphicsHit) -> str:
        return self.tr(
            f"{hit.active_ratio * 100:.0f}% tiles actius · coherència {hit.coherence:.2f} · entropia {hit.entropy:.2f} · repetició {hit.duplicate_ratio * 100:.0f}% · {hit.tile_count} tiles",
            f"{hit.active_ratio * 100:.0f}% active tiles · coherence {hit.coherence:.2f} · entropy {hit.entropy:.2f} · repetition {hit.duplicate_ratio * 100:.0f}% · {hit.tile_count} tiles",
            f"{hit.active_ratio * 100:.0f}% tegulae activae · cohaerentia {hit.coherence:.2f} · entropia {hit.entropy:.2f} · repetitio {hit.duplicate_ratio * 100:.0f}% · {hit.tile_count} tegulae",
        )

    def explain_font_hit(self, hit: CharacterMapHit) -> str:
        return self.tr(
            f"{hit.glyph_ratio * 100:.0f}% tiles semblen glifs · tinta {hit.ink_ratio * 100:.0f}% · {hit.tile_count} tiles",
            f"{hit.glyph_ratio * 100:.0f}% tiles look like glyphs · ink {hit.ink_ratio * 100:.0f}% · {hit.tile_count} tiles",
            f"{hit.glyph_ratio * 100:.0f}% tegulae glyphis similes · atramentum {hit.ink_ratio * 100:.0f}% · {hit.tile_count} tegulae",
        )

    def explain_text_hit(self, hit: TextHit) -> str:
        return self.tr(
            f"Text llegible amb {hit.encoding}; doble clic copia i situa l'offset.",
            f"Readable text with {hit.encoding}; double-click copies it and sets the offset.",
            f"Textus legibilis cum {hit.encoding}; bis preme ut copietur et offset ponatur.",
        )

    def explain_palette_hit(self, hit: PaletteHit) -> str:
        return self.tr(
            f"{len(set(hit.colors))} colors únics · rang cromàtic probable",
            f"{len(set(hit.colors))} unique colors · likely color range",
            f"{len(set(hit.colors))} colores unici · ambitus chromaticus probabilis",
        )

    def populate_analysis_tree(self) -> None:
        if self.simple_results_tree is None:
            return
        self.simple_results_tree.delete(*self.simple_results_tree.get_children())
        self.simple_thumbnails = []
        for index, item in enumerate(self.analysis_items):
            thumbnail = self.analysis_thumbnail(item)
            image_kwargs = {}
            if thumbnail is not None:
                self.simple_thumbnails.append(thumbnail)
                image_kwargs["image"] = thumbnail
            self.simple_results_tree.insert(
                "",
                tk.END,
                iid=str(index),
                text=item.kind,
                values=(to_hex(item.offset), f"{item.score:.3f}", item.detail, item.reason),
                **image_kwargs,
            )
        self.configure_analysis_slider()
        if self.analysis_items:
            self.select_analysis_index(0, update_slider=True)

    def configure_analysis_slider(self) -> None:
        if self.analysis_slider is None:
            return
        count = max(1, len(self.analysis_items))
        self.updating_analysis_slider = True
        self.analysis_slider.configure(from_=1, to=count, state=tk.NORMAL if self.analysis_items else tk.DISABLED)
        self.analysis_slider_var.set(1)
        self.updating_analysis_slider = False

    def on_analysis_slider(self, value: str) -> None:
        if self.updating_analysis_slider or not self.analysis_items:
            return
        try:
            index = int(float(value)) - 1
        except ValueError:
            return
        self.select_analysis_index(index, update_slider=False)

    def sync_analysis_slider_to_selection(self) -> None:
        if self.updating_analysis_slider or self.simple_results_tree is None or self.analysis_slider is None:
            return
        selection = self.simple_results_tree.selection()
        if not selection:
            return
        try:
            index = int(selection[0])
        except ValueError:
            return
        if 0 <= index < len(self.analysis_items):
            self.updating_analysis_slider = True
            self.analysis_slider_var.set(index + 1)
            self.updating_analysis_slider = False

    def select_analysis_index(self, index: int, update_slider: bool) -> None:
        if self.simple_results_tree is None or not self.analysis_items:
            return
        index = clamp(index, 0, len(self.analysis_items) - 1)
        iid = str(index)
        self.simple_results_tree.selection_set(iid)
        self.simple_results_tree.focus(iid)
        self.simple_results_tree.see(iid)
        if update_slider and self.analysis_slider is not None:
            self.updating_analysis_slider = True
            self.analysis_slider_var.set(index + 1)
            self.updating_analysis_slider = False

    def analysis_thumbnail(self, item: AnalysisItem) -> tk.PhotoImage | None:
        hit = item.hit
        if isinstance(hit, GraphicsHit):
            fmt = self.format_from_key(hit.format_key)
            return self.make_tile_image(hit.offset, fmt, 8, 4).zoom(2, 2)
        if isinstance(hit, CharacterMapHit):
            fmt = self.format_from_key(hit.format_key)
            return self.make_tile_image(hit.offset, fmt, 8, 4).zoom(2, 2)
        if isinstance(hit, PaletteHit):
            image = tk.PhotoImage(width=128, height=48)
            swatch_width = 8
            for index, color in enumerate(hit.colors[:16]):
                x0 = index * swatch_width
                for y in range(48):
                    image.put("{" + " ".join([color] * swatch_width) + "}", to=(x0, y))
            return image
        return None

    def current_analysis_item(self) -> AnalysisItem | None:
        if self.simple_results_tree is None:
            return None
        selection = self.simple_results_tree.selection()
        if not selection:
            return None
        try:
            index = int(selection[0])
        except ValueError:
            return None
        if 0 <= index < len(self.analysis_items):
            return self.analysis_items[index]
        return None

    def jump_to_selected_analysis_item(self) -> None:
        item = self.current_analysis_item()
        if item is None:
            return
        hit = item.hit
        if isinstance(hit, GraphicsHit):
            fmt = self.format_from_key(hit.format_key)
            self.format_var.set(fmt.label)
            self.set_offset(hit.offset)
            self.set_status(self.tr(f"Salt al gràfic {to_hex(hit.offset)}.", f"Jumped to graphic {to_hex(hit.offset)}.", f"Saltum ad graphicum {to_hex(hit.offset)}."))
        elif isinstance(hit, CharacterMapHit):
            fmt = self.format_from_key(hit.format_key)
            self.format_var.set(fmt.label)
            self.set_offset(hit.offset)
            self.set_status(self.tr(f"Salt a la font {to_hex(hit.offset)}.", f"Jumped to font {to_hex(hit.offset)}.", f"Saltum ad fontem {to_hex(hit.offset)}."))
        elif isinstance(hit, TextHit):
            self.offset_var.set(to_hex(hit.offset))
            self.copy_text_to_clipboard(f"{to_hex(hit.offset)}\t{hit.preview}")
            self.set_status(self.tr(f"Text copiat: {hit.preview}", f"Text copied: {hit.preview}", f"Textus copiatus: {hit.preview}"))
        elif isinstance(hit, PaletteHit):
            self.palette_offset_var.set(to_hex(hit.offset))
            if hit.palette_type == "BGR555":
                self.load_bgr555_palette()
            elif hit.palette_type == "Mega Drive":
                self.load_megadrive_palette()
            else:
                self.set_status(self.tr(f"Offset de paleta: {to_hex(hit.offset)}.", f"Palette offset: {to_hex(hit.offset)}.", f"Offset palettae: {to_hex(hit.offset)}."))

    def current_graphics_hit(self) -> GraphicsHit | None:
        if self.graphics_tree is None:
            return None
        selection = self.graphics_tree.selection()
        if not selection:
            return None
        try:
            index = int(selection[0])
        except ValueError:
            return None
        if 0 <= index < len(self.graphics_hits):
            return self.graphics_hits[index]
        return None

    def start_graphics_scan(self, all_formats: bool) -> None:
        if not self.rom_data:
            self.set_status(self.tr("Carrega una ROM abans d'analitzar.", "Load a ROM before scanning.", "ROM onera antequam perlustras."))
            return
        if self.graphics_scan_running:
            self.set_status(self.tr("L'anàlisi gràfica ja està en marxa.", "Graphic scan is already running.", "Perlustratio graphica iam currit."))
            return
        formats = self.compatible_formats() if all_formats else [self.current_format()]
        data = bytes(self.rom_data)
        start_offset = self.current_candidate.data_offset if self.current_candidate else 0
        self.graphics_scan_running = True
        self.set_status(
            self.tr(
                f"Analitzant gràfics amb {len(formats)} format(s)...",
                f"Scanning graphics with {len(formats)} format(s)...",
                f"Graphica cum {len(formats)} forma/formis perlustrantur...",
            )
        )
        thread = threading.Thread(
            target=self._graphics_scan_worker,
            args=(data, formats, start_offset),
            daemon=True,
        )
        thread.start()

    def compatible_formats(self) -> list[TileFormat]:
        system = self.current_candidate.system if self.current_candidate else ""
        keys_by_system = SYSTEM_FORMAT_SUGGESTIONS.get(system)
        if not keys_by_system:
            return FORMATS
        return [FORMAT_BY_KEY[key] for key in keys_by_system if key in FORMAT_BY_KEY]

    def _graphics_scan_worker(self, data: bytes, formats: list[TileFormat], start_offset: int) -> None:
        hits = scan_graphics_candidates(data, formats, start_offset)
        self.root.after(0, lambda: self.set_graphics_hits(hits))

    def set_graphics_hits(self, hits: list[GraphicsHit]) -> None:
        self.graphics_scan_running = False
        self.graphics_hits = hits
        if self.graphics_tree is not None:
            self.graphics_tree.delete(*self.graphics_tree.get_children())
            for index, hit in enumerate(hits):
                self.graphics_tree.insert(
                    "",
                    tk.END,
                    iid=str(index),
                    values=(
                        to_hex(hit.offset),
                        self.format_label_by_key(hit.format_key),
                        f"{hit.score:.3f}",
                        f"{hit.active_ratio * 100:.0f}%",
                        f"{hit.coherence:.3f}",
                    ),
                )
        if hits:
            best = hits[0]
            self.set_status(
                self.tr(
                    f"{len(hits)} zones probables. Millor: {to_hex(best.offset)} ({self.format_label_by_key(best.format_key)}, {best.score:.3f}).",
                    f"{len(hits)} probable areas. Best: {to_hex(best.offset)} ({self.format_label_by_key(best.format_key)}, {best.score:.3f}).",
                    f"{len(hits)} zonae probabiles. Optima: {to_hex(best.offset)} ({self.format_label_by_key(best.format_key)}, {best.score:.3f}).",
                )
            )
        else:
            self.set_status(self.tr("No s'han trobat zones gràfiques clares.", "No clear graphic areas found.", "Nullae zonae graphicae clarae inventae sunt."))

    def jump_to_selected_graphics_hit(self) -> None:
        hit = self.current_graphics_hit()
        if not hit:
            self.set_status(self.tr("Selecciona una zona gràfica de la llista.", "Select a graphic area from the list.", "Elige zonam graphicam ex indice."))
            return
        fmt = self.format_from_key(hit.format_key)
        self.format_var.set(fmt.label)
        self.set_offset(hit.offset)
        self.set_status(
            self.tr(
                f"Salt a {to_hex(hit.offset)} ({fmt.label}, puntuació {hit.score:.3f}).",
                f"Jumped to {to_hex(hit.offset)} ({fmt.label}, score {hit.score:.3f}).",
                f"Saltum ad {to_hex(hit.offset)} ({fmt.label}, puncta {hit.score:.3f}).",
            )
        )

    def export_selected_graphics_hit(self) -> None:
        hit = self.current_graphics_hit()
        if not hit:
            self.set_status(self.tr("Selecciona una zona gràfica de la llista.", "Select a graphic area from the list.", "Elige zonam graphicam ex indice."))
            return
        fmt = self.format_from_key(hit.format_key)
        cols = clamp(int(self.tile_cols_var.get()), 4, 32)
        rows = clamp(int(self.tile_rows_var.get()), 4, 32)
        filename = filedialog.asksaveasfilename(
            title=self.tr("Exporta zona gràfica", "Export graphic area", "Exporta zonam graphicam"),
            initialdir=EXPORT_DIR,
            defaultextension=".png",
            initialfile=f"zona_{hit.offset:06X}_{fmt.key}_{self.arrangement_key}.png",
            filetypes=[("PNG", "*.png"), ("PPM", "*.ppm"), (self.tr("Tots els fitxers", "All files", "Omnia fascicula"), "*.*")],
        )
        if not filename:
            return
        image = self.make_tile_image(hit.offset, fmt, cols, rows)
        try:
            if filename.casefold().endswith(".ppm"):
                image.write(filename, format="ppm")
            else:
                image.write(filename, format="png")
        except tk.TclError:
            fallback = str(Path(filename).with_suffix(".ppm"))
            image.write(fallback, format="ppm")
            self.set_status(self.tr(f"PNG no disponible; zona exportada com PPM: {fallback}", f"PNG is not available; area exported as PPM: {fallback}", f"PNG non praesto; zona ut PPM exportata: {fallback}"))
            return
        self.set_status(self.tr(f"Zona gràfica exportada: {filename}", f"Graphic area exported: {filename}", f"Zona graphica exportata: {filename}"))

    def current_discovery_hit(self) -> CharacterMapHit | TextHit | None:
        if self.discovery_tree is None:
            return None
        selection = self.discovery_tree.selection()
        if not selection:
            return None
        try:
            index = int(selection[0])
        except ValueError:
            return None
        if 0 <= index < len(self.discovery_hits):
            return self.discovery_hits[index]
        return None

    def start_font_scan(self) -> None:
        if not self.rom_data:
            self.set_status(self.tr("Carrega una ROM abans de cercar fonts.", "Load a ROM before finding fonts.", "ROM onera antequam fontes quaeris."))
            return
        if self.discovery_scan_running:
            self.set_status(self.tr("Ja hi ha una cerca en marxa.", "A scan is already running.", "Quaestio iam currit."))
            return
        self.discovery_scan_running = True
        data = bytes(self.rom_data)
        formats = self.compatible_formats()
        start_offset = self.current_candidate.data_offset if self.current_candidate else 0
        self.set_status(self.tr("Cercant fonts i mapes de caràcters...", "Finding fonts and character maps...", "Fontes et mappae characterum quaeruntur..."))
        thread = threading.Thread(
            target=self._font_scan_worker,
            args=(data, formats, start_offset),
            daemon=True,
        )
        thread.start()

    def _font_scan_worker(self, data: bytes, formats: list[TileFormat], start_offset: int) -> None:
        hits = scan_character_maps(data, formats, start_offset)
        self.root.after(0, lambda: self.set_discovery_hits(hits))

    def start_text_scan(self) -> None:
        if not self.rom_data:
            self.set_status(self.tr("Carrega una ROM abans de cercar textos.", "Load a ROM before finding texts.", "ROM onera antequam textus quaeris."))
            return
        if self.discovery_scan_running:
            self.set_status(self.tr("Ja hi ha una cerca en marxa.", "A scan is already running.", "Quaestio iam currit."))
            return
        self.discovery_scan_running = True
        data = bytes(self.rom_data)
        self.set_status(self.tr("Cercant textos ASCII, Latin-1, Windows-1252 i UTF-16...", "Finding ASCII, Latin-1, Windows-1252 and UTF-16 text...", "Textus ASCII, Latin-1, Windows-1252 et UTF-16 quaeruntur..."))
        thread = threading.Thread(target=self._text_scan_worker, args=(data,), daemon=True)
        thread.start()

    def _text_scan_worker(self, data: bytes) -> None:
        hits = scan_text_candidates(data)
        self.root.after(0, lambda: self.set_discovery_hits(hits))

    def set_discovery_hits(self, hits: list[CharacterMapHit] | list[TextHit]) -> None:
        self.discovery_scan_running = False
        self.discovery_hits = list(hits)
        if self.discovery_tree is not None:
            self.discovery_tree.delete(*self.discovery_tree.get_children())
            for index, hit in enumerate(self.discovery_hits):
                if isinstance(hit, CharacterMapHit):
                    kind = self.tr("Font", "Font", "Fons")
                    detail = self.tr(
                        f"{self.format_label_by_key(hit.format_key)} · glyphs {hit.glyph_ratio * 100:.0f}% · tinta {hit.ink_ratio * 100:.0f}%",
                        f"{self.format_label_by_key(hit.format_key)} · glyphs {hit.glyph_ratio * 100:.0f}% · ink {hit.ink_ratio * 100:.0f}%",
                        f"{self.format_label_by_key(hit.format_key)} · glyphi {hit.glyph_ratio * 100:.0f}% · atramentum {hit.ink_ratio * 100:.0f}%",
                    )
                    preview = self.tr("Mapa de caràcters probable", "Probable character map", "Mappa characterum probabilis")
                else:
                    kind = self.tr("Text", "Text", "Textus")
                    detail = f"{hit.encoding} · {hit.length} B"
                    preview = hit.preview
                self.discovery_tree.insert(
                    "",
                    tk.END,
                    iid=str(index),
                    values=(kind, to_hex(hit.offset), f"{hit.score:.3f}", detail, preview),
                )
        if self.discovery_hits:
            first = self.discovery_hits[0]
            if isinstance(first, CharacterMapHit):
                self.set_status(
                    self.tr(
                        f"{len(self.discovery_hits)} fonts/mapes probables. Millor: {to_hex(first.offset)}.",
                        f"{len(self.discovery_hits)} probable fonts/maps. Best: {to_hex(first.offset)}.",
                        f"{len(self.discovery_hits)} fontes/mappae probabiles. Optimum: {to_hex(first.offset)}.",
                    )
                )
            else:
                self.set_status(
                    self.tr(
                        f"{len(self.discovery_hits)} textos llegibles trobats. Millor: {to_hex(first.offset)}.",
                        f"{len(self.discovery_hits)} readable texts found. Best: {to_hex(first.offset)}.",
                        f"{len(self.discovery_hits)} textus legibiles inventi. Optimus: {to_hex(first.offset)}.",
                    )
                )
        else:
            self.set_status(
                self.tr(
                    "Cap pista clara. Si el joc usa codificació pròpia, caldrà construir una .tbl mirant la font.",
                    "No clear hint. If the game uses a custom encoding, build a .tbl by inspecting the font.",
                    "Nullum indicium clarum. Si ludus codificatione propria utitur, tabula .tbl ex fonte inspicienda construenda est.",
                )
            )

    def jump_to_selected_discovery(self) -> None:
        hit = self.current_discovery_hit()
        if not hit:
            self.set_status(self.tr("Selecciona una pista de la llista.", "Select a hint from the list.", "Elige indicium ex indice."))
            return
        if isinstance(hit, CharacterMapHit):
            fmt = self.format_from_key(hit.format_key)
            self.format_var.set(fmt.label)
            self.set_offset(hit.offset)
            self.set_status(
                self.tr(
                    f"Salt al mapa/font {to_hex(hit.offset)} ({fmt.label}).",
                    f"Jumped to font/map {to_hex(hit.offset)} ({fmt.label}).",
                    f"Saltum ad fontem/mappam {to_hex(hit.offset)} ({fmt.label}).",
                )
            )
        else:
            self.offset_var.set(to_hex(hit.offset))
            self.copy_text_to_clipboard(f"{to_hex(hit.offset)}  {hit.preview}")
            self.set_status(
                self.tr(
                    f"Text a {to_hex(hit.offset)} copiat al porta-retalls: {hit.preview}",
                    f"Text at {to_hex(hit.offset)} copied to clipboard: {hit.preview}",
                    f"Textus ad {to_hex(hit.offset)} in clipboard copiatum: {hit.preview}",
                )
            )

    def copy_selected_discovery_offset(self) -> None:
        hit = self.current_discovery_hit()
        if not hit:
            self.set_status(self.tr("Selecciona una pista de la llista.", "Select a hint from the list.", "Elige indicium ex indice."))
            return
        text = to_hex(hit.offset)
        if isinstance(hit, TextHit):
            text = f"{text}\t{hit.preview}"
        self.copy_text_to_clipboard(text)
        self.set_status(self.tr(f"Copiat: {text}", f"Copied: {text}", f"Copiatum: {text}"))

    def copy_text_to_clipboard(self, text: str) -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update_idletasks()

    def find_next_graphics_area(self) -> None:
        if not self.rom_data:
            return
        fmt = self.current_format()
        page = fmt.bytes_per_tile * GRAPHICS_FIND_TILE_WINDOW
        start = self.safe_offset() + page
        if start >= len(self.rom_data):
            self.set_status(self.tr("Ja ets al final de la ROM.", "You are already at the end of the ROM.", "Iam ad finem ROM es."))
            return
        step = max(fmt.bytes_per_tile, page // 4)
        end = min(len(self.rom_data) - fmt.bytes_per_tile, start + 16 * 1024 * 1024)
        best_offset = None
        best_score = -1.0
        for offset in range(start, end, step):
            hit = score_graphics_block(self.rom_data, offset, page, fmt)
            if hit.score > best_score:
                best_score = hit.score
                best_offset = offset
            if hit.score >= 0.45:
                self.set_offset(offset)
                self.set_status(self.tr(f"Zona probable trobada a {to_hex(offset)}.", f"Probable area found at {to_hex(offset)}.", f"Zona probabilis ad {to_hex(offset)} inventa."))
                return
        if best_offset is not None and best_score > 0.25:
            self.set_offset(best_offset)
            self.set_status(self.tr(f"Millor zona propera a {to_hex(best_offset)}.", f"Best nearby area at {to_hex(best_offset)}.", f"Optima zona proxima ad {to_hex(best_offset)}."))
        else:
            self.set_status(self.tr("No he trobat una zona gràfica clara en els propers 16 MB.", "No clear graphic area found in the next 16 MB.", "Nulla zona graphica clara in proximis 16 MB inventa est."))

    def graphics_score(self, offset: int, length: int, fmt: TileFormat) -> float:
        return score_graphics_block(self.rom_data, offset, length, fmt).score

    def export_png(self) -> None:
        if self.raw_image is None:
            return
        fmt = self.current_format()
        offset = self.safe_offset()
        order = self.arrangement_key
        filename = filedialog.asksaveasfilename(
            title=self.tr("Exporta vista", "Export view", "Exporta visum"),
            initialdir=EXPORT_DIR,
            defaultextension=".png",
            initialfile=f"vista_{offset:06X}_{fmt.key}_{order}.png",
            filetypes=[("PNG", "*.png"), ("PPM", "*.ppm"), (self.tr("Tots els fitxers", "All files", "Omnia fascicula"), "*.*")],
        )
        if not filename:
            return
        try:
            if filename.casefold().endswith(".ppm"):
                self.raw_image.write(filename, format="ppm")
            else:
                self.raw_image.write(filename, format="png")
        except tk.TclError:
            fallback = str(Path(filename).with_suffix(".ppm"))
            self.raw_image.write(fallback, format="ppm")
            self.set_status(self.tr(f"PNG no disponible en aquest Tk; exportat com PPM: {fallback}", f"PNG is not available in this Tk; exported as PPM: {fallback}", f"PNG in hoc Tk non praesto; ut PPM exportatum: {fallback}"))
            return
        self.set_status(self.tr(f"Vista exportada: {filename}", f"View exported: {filename}", f"Visus exportatus: {filename}"))

    def save_rom_as(self) -> None:
        if not self.rom_data or self.rom_path is None:
            self.set_status(self.tr("Cap ROM carregada.", "No ROM loaded.", "Nulla ROM onerata."))
            return
        default_name = f"{self.rom_path.stem}_egl_edit{self.rom_path.suffix}"
        filename = filedialog.asksaveasfilename(
            title=self.tr("Desa còpia de la ROM", "Save ROM copy", "Serva exemplar ROM"),
            initialdir=EXPORT_DIR,
            defaultextension=self.rom_path.suffix,
            initialfile=default_name,
            filetypes=[("ROM", f"*{self.rom_path.suffix}"), (self.tr("Tots els fitxers", "All files", "Omnia fascicula"), "*.*")],
        )
        if not filename:
            return
        output = Path(filename)
        if output.resolve() == self.rom_path.resolve():
            ok = messagebox.askyesno(APP_NAME, self.tr("Has triat la ROM original. Vols sobreescriure-la?", "You selected the original ROM. Do you want to overwrite it?", "ROM originalem elegisti. Visne eam superscribere?"))
            if not ok:
                return
        try:
            new_hash = self.save_rom_copy(output)
        except OSError as exc:
            messagebox.showerror(APP_NAME, self.tr(f"No s'ha pogut desar la ROM:\n{exc}", f"Could not save the ROM:\n{exc}", f"ROM servari non potuit:\n{exc}"))
            return
        self.set_status(self.tr(f"ROM desada: {output} | SHA-256 {new_hash[:16]}...", f"ROM saved: {output} | SHA-256 {new_hash[:16]}...", f"ROM servata: {output} | SHA-256 {new_hash[:16]}..."))

    def save_rom_copy(self, output: Path) -> str:
        output.write_bytes(bytes(self.rom_data))
        new_hash = hashlib.sha256(bytes(self.rom_data)).hexdigest()
        self.dirty = False
        return new_hash

    def request_close(self) -> None:
        if not self.confirm_discard_changes():
            return
        self.scan_cancel_event.set()
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    app = EditorApp()
    app.run()


if __name__ == "__main__":
    main()

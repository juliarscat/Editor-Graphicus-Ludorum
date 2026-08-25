from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class RomCandidate:
    path: Path
    system: str
    size: int
    default_format: str
    data_offset: int = 0

    @property
    def display_name(self) -> str:
        return self.path.name


DISC_AND_MODERN_EXTENSIONS = {
    ".3ds", ".7z", ".apk", ".arc", ".bfres", ".cab", ".cdi", ".chd",
    ".cia", ".ciso", ".cue", ".dol", ".elf", ".exe", ".gcm", ".gdi",
    ".iso", ".nds", ".nkit", ".nro", ".nsp", ".pkg", ".psarc", ".rvz",
    ".wbfs", ".wad", ".wia", ".xci", ".zip",
}

CLASSIC_ROM_EXTENSIONS = {
    ".a26", ".a52", ".a78", ".bin", ".col", ".fds", ".fig", ".gb",
    ".gba", ".gbc", ".gen", ".gg", ".lnx", ".md", ".mx1", ".mx2",
    ".n64", ".nes", ".ngc", ".ngp", ".pce", ".rom", ".sfc", ".sg",
    ".sgb", ".sgx", ".smc", ".smd", ".sms", ".unf", ".v64", ".ws",
    ".wsc", ".z64", ".32x",
}

BIN_ROM_MARKERS = {
    "32x", "aladdin", "atari", "coleco", "game gear", "gamegear",
    "genesis", "mega drive", "megadrive", "msx", "pc engine", "pce",
    "sega", "sg-1000", "sms", "turbografx",
}

BIOS_MARKERS = {
    "bios", "dsp_", "font_", "mcpx", "scph", "wfcsettings",
}

EXTENSION_SYSTEMS = {
    ".a26": "Atari 2600",
    ".a52": "Atari 5200",
    ".a78": "Atari 7800",
    ".col": "ColecoVision",
    ".fds": "Famicom Disk",
    ".fig": "SNES",
    ".gb": "Game Boy",
    ".gba": "Game Boy Advance",
    ".gbc": "Game Boy Color",
    ".gen": "Mega Drive",
    ".gg": "Game Gear",
    ".lnx": "Lynx",
    ".md": "Mega Drive",
    ".mx1": "MSX",
    ".mx2": "MSX",
    ".n64": "Nintendo 64",
    ".nes": "NES",
    ".ngc": "Neo Geo Pocket",
    ".ngp": "Neo Geo Pocket",
    ".pce": "PC Engine",
    ".rom": "MSX",
    ".sfc": "SNES",
    ".sg": "SG-1000",
    ".sgb": "Game Boy",
    ".sgx": "PC Engine",
    ".smc": "SNES",
    ".smd": "Mega Drive",
    ".sms": "Master System",
    ".unf": "NES",
    ".v64": "Nintendo 64",
    ".ws": "WonderSwan",
    ".wsc": "WonderSwan",
    ".z64": "Nintendo 64",
    ".32x": "Mega Drive",
}

SYSTEM_DEFAULT_FORMAT = {
    "Atari 2600": "mono_1bpp",
    "Atari 5200": "linear_2bpp",
    "Atari 7800": "linear_2bpp",
    "ColecoVision": "mono_1bpp",
    "Famicom Disk": "nes_2bpp",
    "Game Boy": "gb_2bpp",
    "Game Boy Advance": "gba_4bpp",
    "Game Boy Color": "gb_2bpp",
    "Game Gear": "sms_4bpp",
    "Lynx": "linear_4bpp",
    "Master System": "sms_4bpp",
    "Mega Drive": "md_4bpp",
    "MSX": "mono_1bpp",
    "NES": "nes_2bpp",
    "Neo Geo Pocket": "linear_2bpp",
    "Nintendo 64": "n64_ci4",
    "PC Engine": "snes_4bpp",
    "SG-1000": "mono_1bpp",
    "SNES": "snes_4bpp",
    "WonderSwan": "linear_2bpp",
    "ROM antiga": "linear_4bpp",
    "Binari cru": "linear_4bpp",
}

SYSTEM_FORMAT_SUGGESTIONS = {
    "Atari 2600": ["mono_1bpp"],
    "Atari 5200": ["linear_2bpp", "mono_1bpp"],
    "Atari 7800": ["linear_2bpp", "mono_1bpp"],
    "ColecoVision": ["mono_1bpp", "linear_2bpp"],
    "Famicom Disk": ["nes_2bpp"],
    "Game Boy": ["gb_2bpp"],
    "Game Boy Advance": ["gba_4bpp", "linear_8bpp", "md_4bpp"],
    "Game Boy Color": ["gb_2bpp"],
    "Game Gear": ["sms_4bpp"],
    "Lynx": ["linear_4bpp", "linear_2bpp", "mono_1bpp"],
    "Master System": ["sms_4bpp"],
    "Mega Drive": ["md_4bpp"],
    "MSX": ["mono_1bpp", "linear_2bpp"],
    "NES": ["nes_2bpp"],
    "Neo Geo Pocket": ["linear_2bpp", "gb_2bpp"],
    "Nintendo 64": ["n64_ci4", "n64_ci4_bswap", "n64_ci8", "n64_ci8_bswap", "linear_4bpp", "linear_8bpp", "mono_1bpp"],
    "PC Engine": ["snes_4bpp"],
    "SG-1000": ["mono_1bpp", "linear_2bpp"],
    "SNES": ["snes_4bpp"],
    "WonderSwan": ["linear_2bpp", "gb_2bpp"],
    "ROM antiga": ["linear_4bpp", "linear_8bpp", "linear_2bpp", "mono_1bpp", "md_4bpp", "gba_4bpp"],
    "Binari cru": ["linear_4bpp", "linear_8bpp", "linear_2bpp", "mono_1bpp", "md_4bpp", "gba_4bpp", "n64_ci4", "n64_ci4_bswap", "n64_ci8", "n64_ci8_bswap"],
}


def guess_data_offset(path: Path, size: int) -> int:
    ext = path.suffix.casefold()
    try:
        with path.open("rb") as fh:
            first = fh.read(64)
    except OSError:
        return 0
    if ext == ".nes" and first.startswith(b"NES\x1a"):
        return 16
    if ext == ".lnx" and first.startswith(b"LYNX") and size > 64:
        return 64
    if ext in {".smc", ".fig"} and size % 1024 == 512:
        return 512
    if ext == ".smd" and size % 16384 == 512:
        return 512
    return 0

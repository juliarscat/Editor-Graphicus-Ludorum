from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ConnectorCapability:
    name: str
    status: str
    detail: str


class SystemConnector:
    system: str = "Unknown"
    extensions: tuple[str, ...] = ()
    default_format: str = "linear_4bpp"
    suggested_formats: tuple[str, ...] = ("linear_4bpp",)
    palette_formats: tuple[str, ...] = ()

    def detect(self, data: bytes, path: Path) -> bool:
        return path.suffix.casefold() in self.extensions

    def data_offset(self, data: bytes, path: Path, size: int) -> int:
        return 0

    def capabilities(self) -> tuple[ConnectorCapability, ...]:
        return (
            ConnectorCapability("ROM detection", "ok", "Extension-based detection"),
            ConnectorCapability("Tile formats", "partial", ", ".join(self.suggested_formats)),
        )

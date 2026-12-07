from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .constants import MANIFEST_NAME


class Manifest:
    """Atomic, persistent record of downloaded Drive file revisions."""

    def __init__(self, output_root: Path):
        self.path = output_root / MANIFEST_NAME
        self.data: dict[str, Any] = {"version": 1, "files": {}}
        if self.path.exists():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict) and isinstance(loaded.get("files"), dict):
                    self.data = loaded
            except (json.JSONDecodeError, OSError):
                # A corrupt manifest must never make existing downloads disappear.
                self.data = {"version": 1, "files": {}}

    def is_current(self, file_id: str, modified_time: str | None, output_root: Path) -> bool:
        record = self.data["files"].get(file_id)
        if not record or record.get("modifiedTime") != modified_time:
            return False
        relative = record.get("path")
        return bool(relative and (output_root / relative).is_file())

    def recorded_path(self, file_id: str, output_root: Path) -> Path | None:
        relative = self.data["files"].get(file_id, {}).get("path")
        return output_root / relative if relative else None

    def record(self, file_id: str, modified_time: str | None, path: Path, output_root: Path) -> None:
        self.data["files"][file_id] = {
            "modifiedTime": modified_time,
            "path": str(path.relative_to(output_root)),
            "downloadedAt": datetime.now(timezone.utc).isoformat(),
        }
        self.save()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(json.dumps(self.data, indent=2, sort_keys=True), encoding="utf-8")
        os.replace(temporary, self.path)

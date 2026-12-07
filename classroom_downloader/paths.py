from __future__ import annotations

import os
import re
import unicodedata
from pathlib import Path

from platformdirs import user_data_path

_INVALID = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_WHITESPACE = re.compile(r"\s+")
_WINDOWS_RESERVED = {
    "con",
    "prn",
    "aux",
    "nul",
    *(f"com{number}" for number in range(1, 10)),
    *(f"lpt{number}" for number in range(1, 10)),
}


def app_data_dir() -> Path:
    """Return a private per-user application directory and enforce owner access."""
    path = user_data_path("Classroom Downloader", "ClassroomDownloader", ensure_exists=True)
    try:
        path.chmod(0o700)
    except OSError:
        pass
    return path


def default_token_path() -> Path:
    return app_data_dir() / "token.json"


def secure_file(path: Path) -> None:
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def write_private_text(path: Path, content: str) -> None:
    """Atomically write a file that is never created with group/world access."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        secure_file(path)
    except BaseException:
        try:
            temporary.unlink()
        except OSError:
            pass
        raise


def safe_name(value: str, fallback: str = "Untitled", max_length: int = 160) -> str:
    """Make an untrusted Classroom/Drive title safe as one path component."""
    value = unicodedata.normalize("NFC", value or "")
    value = _INVALID.sub("_", value)
    value = _WHITESPACE.sub(" ", value).strip(" .")
    if value in {"", ".", ".."}:
        value = fallback
    # Windows reserves these names even when they have a file extension.
    if value.split(".", 1)[0].casefold() in _WINDOWS_RESERVED:
        value = f"_{value}"
    # Leave space for suffixes and stay below common filesystem limits.
    return value[:max_length].rstrip(" .") or fallback


def unique_path(path: Path, file_id: str) -> Path:
    """Return path or a deterministic collision-safe path based on Drive ID."""
    if not path.exists():
        return path
    return path.with_name(f"{path.stem} [{safe_name(file_id[:8])}]{path.suffix}")

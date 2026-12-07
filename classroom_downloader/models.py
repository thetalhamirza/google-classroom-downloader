from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class LinkKind(str, Enum):
    EXTERNAL = "external"
    YOUTUBE = "youtube"


@dataclass(frozen=True)
class DriveAttachment:
    file_id: str
    title: str
    course_id: str
    course_name: str
    topic: str
    source_type: str
    source_title: str


@dataclass(frozen=True)
class SavedLink:
    url: str
    title: str
    course_name: str
    topic: str
    source_type: str
    source_title: str
    kind: LinkKind = LinkKind.EXTERNAL


@dataclass
class DownloadResult:
    status: str
    file_id: str
    path: Path | None = None
    error: str | None = None

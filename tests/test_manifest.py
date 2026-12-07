import json
from pathlib import Path

from classroom_downloader.manifest import Manifest


def test_manifest_tracks_revision_and_requires_existing_file(tmp_path: Path):
    downloaded = tmp_path / "Course" / "Topic" / "file.pdf"
    downloaded.parent.mkdir(parents=True)
    downloaded.write_bytes(b"pdf")

    manifest = Manifest(tmp_path)
    manifest.record("drive-id", "2026-01-01T00:00:00Z", downloaded, tmp_path)

    reloaded = Manifest(tmp_path)
    assert reloaded.is_current("drive-id", "2026-01-01T00:00:00Z", tmp_path)
    assert not reloaded.is_current("drive-id", "2026-01-02T00:00:00Z", tmp_path)
    downloaded.unlink()
    assert not reloaded.is_current("drive-id", "2026-01-01T00:00:00Z", tmp_path)


def test_corrupt_manifest_fails_safe(tmp_path: Path):
    (tmp_path / ".classroom-downloader-manifest.json").write_text("not json")
    assert Manifest(tmp_path).data == {"version": 1, "files": {}}

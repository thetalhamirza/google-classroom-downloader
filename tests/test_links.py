from pathlib import Path

from classroom_downloader.links import save_links
from classroom_downloader.models import LinkKind, SavedLink


def test_links_are_separated_and_deduplicated(tmp_path: Path):
    common = dict(course_name="Course", topic="General", source_type="Announcement", source_title="Read")
    links = [
        SavedLink(url="https://example.com", title="Example", **common),
        SavedLink(url="https://example.com", title="Duplicate", **common),
        SavedLink(url="https://youtube.com/watch?v=x", title="Video", kind=LinkKind.YOUTUBE, **common),
    ]
    assert save_links(tmp_path, links) == 2
    external = (tmp_path / "Course" / "_links" / "external_links.md").read_text()
    youtube = (tmp_path / "Course" / "_links" / "youtube_links.md").read_text()
    assert external.count("https://example.com") == 1
    assert "youtube.com" in youtube

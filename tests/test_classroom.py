from classroom_downloader.classroom import parse_materials
from classroom_downloader.models import LinkKind


def test_parse_all_supported_material_kinds():
    materials = [
        {"driveFile": {"driveFile": {"id": "file-1", "title": "Notes"}}},
        {"youtubeVideo": {"id": "abc", "title": "Lecture"}},
        {"link": {"url": "https://example.edu", "title": "Portal"}},
        {"form": {"formUrl": "https://docs.google.com/forms/d/x", "title": "Quiz"}},
    ]
    drives, links = parse_materials(
        materials,
        course_id="course-1",
        course_name="CS 101",
        topic="Week 1",
        source_type="Material",
        source_title="Resources",
    )

    assert [(item.file_id, item.title) for item in drives] == [("file-1", "Notes")]
    assert links[0].kind is LinkKind.YOUTUBE
    assert links[0].url == "https://www.youtube.com/watch?v=abc"
    assert {item.url for item in links[1:]} == {
        "https://example.edu",
        "https://docs.google.com/forms/d/x",
    }

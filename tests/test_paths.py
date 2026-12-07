from pathlib import Path

from classroom_downloader.paths import safe_name, unique_path


def test_safe_name_removes_path_separators_and_control_characters():
    assert safe_name("  Week/One:\nNotes  ") == "Week_One__Notes"
    assert safe_name("..") == "Untitled"


def test_safe_name_handles_windows_characters_and_reserved_devices():
    assert safe_name('Week * 1? "Notes" <draft>|') == "Week _ 1_ _Notes_ _draft__"
    assert safe_name("CON") == "_CON"
    assert safe_name("nul.txt") == "_nul.txt"


def test_unique_path_uses_stable_file_id_suffix(tmp_path: Path):
    path = tmp_path / "Lecture.pdf"
    path.write_bytes(b"existing")
    assert unique_path(path, "abcdef123456").name == "Lecture [abcdef12].pdf"

from pathlib import Path
from unittest.mock import Mock, patch

from classroom_downloader.drive import DriveDownloader, _filename_for_export
from classroom_downloader.manifest import Manifest
from classroom_downloader.models import DriveAttachment


def attachment() -> DriveAttachment:
    return DriveAttachment(
        file_id="doc-id",
        title="Syllabus",
        course_id="course-id",
        course_name="CS/101",
        topic="Week 1",
        source_type="Material",
        source_title="Syllabus",
    )


def test_export_filename_does_not_duplicate_extension():
    assert _filename_for_export("Notes", ".docx") == "Notes.docx"
    assert _filename_for_export("Notes.DOCX", ".docx") == "Notes.DOCX"


@patch("classroom_downloader.drive.MediaIoBaseDownload")
def test_downloads_google_doc_and_then_skips_unchanged(mock_download, tmp_path: Path):
    files = Mock()
    metadata_request = Mock()
    metadata_request.execute.return_value = {
        "id": "doc-id",
        "name": "Syllabus",
        "mimeType": "application/vnd.google-apps.document",
        "modifiedTime": "2026-01-01T00:00:00Z",
        "capabilities": {"canDownload": True},
    }
    files.get.return_value = metadata_request
    files.export_media.return_value = Mock()
    service = Mock()
    service.files.return_value = files

    instance = mock_download.return_value
    instance.next_chunk.return_value = (None, True)
    downloader = DriveDownloader(service, tmp_path, Manifest(tmp_path))

    result = downloader.download(attachment())
    assert result.status == "downloaded"
    assert result.path == tmp_path / "CS_101" / "Week 1" / "Syllabus.docx"
    assert result.path.is_file()
    files.export_media.assert_called_once_with(
        fileId="doc-id",
        mimeType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )

    second = downloader.download(attachment())
    assert second.status == "skipped"
    assert mock_download.call_count == 1


def test_respects_owner_download_restriction(tmp_path: Path):
    files = Mock()
    request = Mock()
    request.execute.return_value = {
        "id": "doc-id",
        "name": "Locked.pdf",
        "mimeType": "application/pdf",
        "modifiedTime": "2026-01-01T00:00:00Z",
        "capabilities": {"canDownload": False},
    }
    files.get.return_value = request
    service = Mock()
    service.files.return_value = files
    result = DriveDownloader(service, tmp_path, Manifest(tmp_path)).download(attachment())
    assert result.status == "failed"
    assert result.error == "Owner has disabled downloading"
    files.get_media.assert_not_called()

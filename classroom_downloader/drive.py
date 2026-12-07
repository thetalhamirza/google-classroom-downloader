from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from googleapiclient.errors import HttpError
from googleapiclient.http import MediaIoBaseDownload

from .constants import GOOGLE_EXPORTS, GOOGLE_FOLDER_MIME, GOOGLE_FORM_MIME
from .manifest import Manifest
from .models import DownloadResult, DriveAttachment
from .paths import safe_name, unique_path
from .retry import execute_with_retry


class DriveDownloader:
    def __init__(self, service: Any, output_root: Path, manifest: Manifest):
        self.service = service
        self.output_root = output_root
        self.manifest = manifest

    def download(
        self,
        attachment: DriveAttachment,
        progress: Callable[[int, int | None], None] | None = None,
    ) -> DownloadResult:
        try:
            metadata = execute_with_retry(
                self.service.files().get(
                    fileId=attachment.file_id,
                    fields="id,name,mimeType,modifiedTime,size,capabilities(canDownload),webViewLink",
                    supportsAllDrives=True,
                )
            )
            modified = metadata.get("modifiedTime")
            if self.manifest.is_current(attachment.file_id, modified, self.output_root):
                return DownloadResult("skipped", attachment.file_id, self.manifest.recorded_path(attachment.file_id, self.output_root))

            mime = metadata.get("mimeType", "application/octet-stream")
            if mime in {GOOGLE_FOLDER_MIME, GOOGLE_FORM_MIME}:
                return DownloadResult("failed", attachment.file_id, error=f"{mime} cannot be exported; its Classroom link remains available")
            if metadata.get("capabilities", {}).get("canDownload") is False:
                return DownloadResult("failed", attachment.file_id, error="Owner has disabled downloading")

            request, extension = self._request(attachment.file_id, mime)
            original_name = metadata.get("name") or attachment.title
            filename = _filename_for_export(original_name, extension)
            directory = self.output_root / safe_name(attachment.course_name) / safe_name(attachment.topic)
            directory.mkdir(parents=True, exist_ok=True)

            old_path = self.manifest.recorded_path(attachment.file_id, self.output_root)
            desired = directory / safe_name(filename)
            if old_path and old_path.exists():
                path = old_path
            else:
                path = unique_path(desired, attachment.file_id)

            temporary = path.with_name(path.name + ".part")
            try:
                self._stream(request, temporary, metadata.get("size"), progress)
            except BaseException:
                try:
                    temporary.unlink()
                except OSError:
                    pass
                raise
            temporary.replace(path)
            self.manifest.record(attachment.file_id, modified, path, self.output_root)
            return DownloadResult("downloaded", attachment.file_id, path)
        except HttpError as exc:
            status = getattr(exc.resp, "status", "unknown")
            message = "Permission denied or file unavailable" if status in {403, 404} else f"Google API error ({status})"
            return DownloadResult("failed", attachment.file_id, error=message)
        except (OSError, ValueError) as exc:
            return DownloadResult("failed", attachment.file_id, error=str(exc))

    def _request(self, file_id: str, mime: str) -> tuple[Any, str]:
        export = GOOGLE_EXPORTS.get(mime)
        if export:
            export_mime, extension = export
            return self.service.files().export_media(fileId=file_id, mimeType=export_mime), extension
        if mime.startswith("application/vnd.google-apps."):
            raise ValueError(f"Unsupported Google Workspace file type: {mime}")
        return self.service.files().get_media(fileId=file_id, supportsAllDrives=True), ""

    @staticmethod
    def _stream(
        request: Any,
        temporary: Path,
        size: str | None,
        progress: Callable[[int, int | None], None] | None,
    ) -> None:
        total = int(size) if size and size.isdigit() else None
        with temporary.open("wb") as handle:
            downloader = MediaIoBaseDownload(handle, request, chunksize=1024 * 1024)
            done = False
            while not done:
                status, done = downloader.next_chunk(num_retries=5)
                if progress and status:
                    progress(int(status.resumable_progress), total)


def _filename_for_export(name: str, extension: str) -> str:
    if not extension:
        return name
    path = Path(name)
    if path.suffix.casefold() == extension.casefold():
        return name
    return name + extension

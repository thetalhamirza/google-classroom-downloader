from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from rich.console import Console
from rich.progress import BarColumn, DownloadColumn, Progress, SpinnerColumn, TextColumn, TimeRemainingColumn
from rich.prompt import Prompt
from rich.table import Table

from . import __version__
from .auth import AuthenticationError, authenticate
from .classroom import ClassroomRepository
from .drive import DriveDownloader
from .links import save_links
from .manifest import Manifest
from .selection import parse_selection

console = Console()


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(
        prog="classroom-downloader",
        description="Incrementally download accessible materials from Google Classroom.",
    )
    result.add_argument("--credentials", type=Path, default=Path("credentials.json"), help="Desktop OAuth client JSON (default: ./credentials.json)")
    result.add_argument("--output", type=Path, default=Path("downloads"), help="Download root (default: ./downloads)")
    result.add_argument("--course", action="append", default=[], metavar="ID", help="Course ID to download; repeat for multiple courses")
    result.add_argument("--all", action="store_true", help="Download every listed course")
    result.add_argument("--list-courses", action="store_true", help="List courses and exit")
    result.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return result


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        credentials = authenticate(args.credentials.expanduser().resolve())
        classroom_service = build("classroom", "v1", credentials=credentials, cache_discovery=False)
        drive_service = build("drive", "v3", credentials=credentials, cache_discovery=False)
        repository = ClassroomRepository(classroom_service)
        with console.status("Fetching your Google Classroom courses…"):
            courses = repository.courses()
        if not courses:
            console.print("[yellow]No courses were returned for this account.[/yellow]")
            return 0
        _show_courses(courses)
        if args.list_courses:
            return 0
        selected = _choose_courses(courses, args.course, args.all)
        return _run_download(repository, drive_service, selected, args.output.expanduser().resolve())
    except AuthenticationError as exc:
        console.print(f"[red]Authentication error:[/red] {exc}", highlight=False)
        return 2
    except HttpError as exc:
        status = getattr(exc.resp, "status", "unknown")
        console.print(f"[red]Google API error ({status}):[/red] {_http_message(exc)}", highlight=False)
        return 3
    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled.[/yellow]")
        return 130
    except OSError as exc:
        console.print(f"[red]File error:[/red] {exc}", highlight=False)
        return 4
    except ValueError as exc:
        console.print(f"[red]Invalid input:[/red] {exc}", highlight=False)
        return 2


def _show_courses(courses: list[dict[str, Any]]) -> None:
    table = Table(title="Your Google Classroom courses", show_lines=False)
    table.add_column("#", justify="right", style="cyan")
    table.add_column("Course")
    table.add_column("Section", style="dim")
    table.add_column("State")
    table.add_column("ID", style="dim")
    for index, course in enumerate(courses, 1):
        table.add_row(
            str(index),
            course.get("name", "Untitled"),
            course.get("section", ""),
            course.get("courseState", ""),
            course.get("id", ""),
        )
    console.print(table)


def _choose_courses(
    courses: list[dict[str, Any]], requested_ids: list[str], select_all: bool
) -> list[dict[str, Any]]:
    if select_all:
        return courses
    if requested_ids:
        by_id = {course["id"]: course for course in courses}
        unknown = [course_id for course_id in requested_ids if course_id not in by_id]
        if unknown:
            raise ValueError(f"Unknown course ID(s): {', '.join(unknown)}")
        return [by_id[course_id] for course_id in dict.fromkeys(requested_ids)]
    while True:
        answer = Prompt.ask("Select courses (for example [cyan]1,3-5[/cyan], or [cyan]all[/cyan])")
        if answer.strip().casefold() == "all":
            return courses
        try:
            return [courses[index] for index in parse_selection(answer, len(courses))]
        except ValueError as exc:
            console.print(f"[yellow]{exc}[/yellow]")


def _run_download(
    repository: ClassroomRepository,
    drive_service: Any,
    courses: list[dict[str, Any]],
    output_root: Path,
) -> int:
    output_root.mkdir(parents=True, exist_ok=True)
    manifest = Manifest(output_root)
    downloader = DriveDownloader(drive_service, output_root, manifest)
    attachments = []
    links = []
    collection_failures: list[str] = []

    for course in courses:
        try:
            with console.status(f"Reading [bold]{course.get('name', course['id'])}[/bold]…"):
                course_attachments, course_links = repository.content(course)
            attachments.extend(course_attachments)
            links.extend(course_links)
        except HttpError as exc:
            collection_failures.append(f"{course.get('name', course['id'])}: {_http_message(exc)}")

    # The same Drive file can appear in multiple posts or courses. Download once by ID.
    attachments = list({attachment.file_id: attachment for attachment in attachments}.values())
    downloaded = skipped = failed = 0
    failures = list(collection_failures)

    progress_columns = [
        SpinnerColumn(),
        TextColumn("{task.description}"),
        BarColumn(),
        DownloadColumn(),
        TimeRemainingColumn(),
    ]
    with Progress(*progress_columns, console=console) as progress:
        overall = progress.add_task("Files", total=len(attachments))
        for attachment in attachments:
            task = progress.add_task(attachment.title, total=None, visible=False)

            def update(current: int, total: int | None, task_id: int = task) -> None:
                progress.update(task_id, completed=current, total=total, visible=True)

            result = downloader.download(attachment, update)
            progress.remove_task(task)
            progress.advance(overall)
            if result.status == "downloaded":
                downloaded += 1
            elif result.status == "skipped":
                skipped += 1
            else:
                failed += 1
                failures.append(f"{attachment.title} ({attachment.file_id}): {result.error}")

    link_count = save_links(output_root, links)
    console.print(
        f"\n[bold green]Complete[/bold green] — {downloaded} downloaded, "
        f"{skipped} unchanged, {failed + len(collection_failures)} failed, {link_count} links saved."
    )
    console.print(f"Output: [link=file://{output_root}]{output_root}[/link]")
    if failures:
        console.print("\n[bold red]Failures[/bold red]")
        for failure in failures:
            console.print(f"  • {failure}", highlight=False)
    return 1 if failures else 0


def _http_message(exc: HttpError) -> str:
    try:
        reason = exc.error_details[0].get("message") if exc.error_details else None
        return reason or str(exc)
    except (AttributeError, IndexError, TypeError):
        return str(exc)


if __name__ == "__main__":
    sys.exit(main())

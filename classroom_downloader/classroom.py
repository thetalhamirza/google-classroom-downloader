from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from .models import DriveAttachment, LinkKind, SavedLink
from .retry import iter_pages


class ClassroomRepository:
    """Read-only access to courses and published Classroom stream content."""

    def __init__(self, service: Any):
        self.service = service

    def courses(self) -> list[dict[str, Any]]:
        courses = list(
            iter_pages(
                self.service.courses(),
                "list",
                "courses",
                studentId="me",
                pageSize=100,
                fields="nextPageToken,courses(id,name,section,courseState,alternateLink)",
            )
        )
        return sorted(courses, key=lambda c: c.get("name", "").casefold())

    def topics(self, course_id: str) -> dict[str, str]:
        return {
            topic["topicId"]: topic.get("name", "General")
            for topic in iter_pages(
                self.service.courses().topics(),
                "list",
                "topic",
                courseId=course_id,
                pageSize=100,
                fields="nextPageToken,topic(topicId,name)",
            )
        }

    def content(self, course: dict[str, Any]) -> tuple[list[DriveAttachment], list[SavedLink]]:
        course_id = course["id"]
        course_name = course.get("name", course_id)
        topics = self.topics(course_id)
        drives: list[DriveAttachment] = []
        links: list[SavedLink] = []

        endpoints = (
            (
                self.service.courses().courseWorkMaterials(),
                "courseWorkMaterial",
                "Material",
                "nextPageToken,courseWorkMaterial(id,title,state,topicId,materials)",
            ),
            (
                self.service.courses().courseWork(),
                "courseWork",
                "Assignment",
                "nextPageToken,courseWork(id,title,state,topicId,materials)",
            ),
            (
                self.service.courses().announcements(),
                "announcements",
                "Announcement",
                "nextPageToken,announcements(id,text,state,materials)",
            ),
        )

        for resource, response_key, source_type, fields in endpoints:
            for item in iter_pages(
                resource,
                "list",
                response_key,
                courseId=course_id,
                pageSize=100,
                fields=fields,
            ):
                if item.get("state") != "PUBLISHED":
                    continue
                title = item.get("title") or _announcement_title(item.get("text", ""))
                topic = topics.get(item.get("topicId"), "General")
                item_drives, item_links = parse_materials(
                    item.get("materials", []),
                    course_id=course_id,
                    course_name=course_name,
                    topic=topic,
                    source_type=source_type,
                    source_title=title,
                )
                drives.extend(item_drives)
                links.extend(item_links)

        return _dedupe_drives(drives), _dedupe_links(links)


def parse_materials(
    materials: Iterable[dict[str, Any]],
    *,
    course_id: str,
    course_name: str,
    topic: str,
    source_type: str,
    source_title: str,
) -> tuple[list[DriveAttachment], list[SavedLink]]:
    drives: list[DriveAttachment] = []
    links: list[SavedLink] = []
    common = dict(
        course_name=course_name,
        topic=topic,
        source_type=source_type,
        source_title=source_title,
    )
    for material in materials:
        if "driveFile" in material:
            drive = material["driveFile"].get("driveFile", material["driveFile"])
            file_id = drive.get("id")
            if file_id:
                drives.append(
                    DriveAttachment(
                        file_id=file_id,
                        title=drive.get("title", file_id),
                        course_id=course_id,
                        **common,
                    )
                )
        elif "youtubeVideo" in material:
            video = material["youtubeVideo"]
            url = video.get("alternateLink")
            if not url and video.get("id"):
                url = f"https://www.youtube.com/watch?v={video['id']}"
            if url:
                links.append(
                    SavedLink(
                        url=url,
                        title=video.get("title", "YouTube video"),
                        kind=LinkKind.YOUTUBE,
                        **common,
                    )
                )
        elif "link" in material:
            link = material["link"]
            if link.get("url"):
                links.append(
                    SavedLink(
                        url=link["url"],
                        title=link.get("title") or link.get("url"),
                        **common,
                    )
                )
        elif "form" in material:
            form = material["form"]
            url = form.get("formUrl") or form.get("responseUrl")
            if url:
                links.append(
                    SavedLink(url=url, title=form.get("title", "Google Form"), **common)
                )
    return drives, links


def _announcement_title(text: str) -> str:
    text = " ".join(text.split())
    return text[:80] + ("…" if len(text) > 80 else "") or "Announcement"


def _dedupe_drives(items: Iterable[DriveAttachment]) -> list[DriveAttachment]:
    return list({item.file_id: item for item in items}.values())


def _dedupe_links(items: Iterable[SavedLink]) -> list[SavedLink]:
    return list({(item.kind, item.url): item for item in items}.values())

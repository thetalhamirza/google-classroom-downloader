from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from .models import LinkKind, SavedLink
from .paths import safe_name


def save_links(output_root: Path, links: list[SavedLink]) -> int:
    """Write deduplicated external and YouTube links into course link indexes."""
    grouped: dict[tuple[str, LinkKind], list[SavedLink]] = defaultdict(list)
    for link in links:
        grouped[(link.course_name, link.kind)].append(link)

    written = 0
    for (course_name, kind), course_links in grouped.items():
        directory = output_root / safe_name(course_name) / "_links"
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / ("youtube_links.md" if kind is LinkKind.YOUTUBE else "external_links.md")
        title = "YouTube Links" if kind is LinkKind.YOUTUBE else "External Links"
        lines = [f"# {title}\n"]
        seen: set[str] = set()
        for link in sorted(course_links, key=lambda item: (item.topic.casefold(), item.title.casefold())):
            if link.url in seen:
                continue
            seen.add(link.url)
            label = link.title.replace("[", "\\[").replace("]", "\\]")
            lines.append(f"- [{label}]({link.url}) — {link.topic}; {link.source_type}: {link.source_title}")
            written += 1
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return written

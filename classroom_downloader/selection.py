from __future__ import annotations


def parse_selection(value: str, count: int) -> list[int]:
    """Parse comma-separated 1-based indexes and inclusive ranges."""
    selected: set[int] = set()
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            if "-" in part:
                start_text, end_text = part.split("-", 1)
                start, end = int(start_text), int(end_text)
                if start > end:
                    raise ValueError
                selected.update(range(start, end + 1))
            else:
                selected.add(int(part))
        except ValueError as exc:
            raise ValueError(f"Invalid selection: {part!r}") from exc
    if not selected:
        raise ValueError("Select at least one course")
    if min(selected) < 1 or max(selected) > count:
        raise ValueError(f"Course numbers must be between 1 and {count}")
    return sorted(index - 1 for index in selected)

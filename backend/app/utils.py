def split_skill_tags(value: str | None) -> list[str]:
    if not value:
        return []
    return [tag.strip() for tag in value.split(",") if tag.strip()]


def join_skill_tags(tags: list[str] | None) -> str | None:
    if not tags:
        return None
    cleaned: list[str] = []
    for tag in tags:
        item = tag.strip()
        if item and item not in cleaned:
            cleaned.append(item)
    return ",".join(cleaned) if cleaned else None

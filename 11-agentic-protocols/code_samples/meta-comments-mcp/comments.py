"""Normalize Graph API comments and match them to product keywords."""

from __future__ import annotations

import csv
import io
import json
from dataclasses import asdict, dataclass, field


def parse_keywords(raw: str | list[str] | None) -> list[str]:
    """Split a comma/newline-separated keyword string into unique terms."""
    if raw is None:
        return []
    if isinstance(raw, list):
        parts = raw
    else:
        parts = raw.replace("\n", ",").split(",")
    seen: set[str] = set()
    keywords: list[str] = []
    for part in parts:
        keyword = part.strip()
        key = keyword.lower()
        if not keyword or key in seen:
            continue
        seen.add(key)
        keywords.append(keyword)
    return keywords


def matched_keywords(text: str | None, keywords: list[str]) -> list[str]:
    """Return the keywords that appear in text (case-insensitive substring)."""
    if not text or not keywords:
        return []
    haystack = text.lower()
    return [keyword for keyword in keywords if keyword.lower() in haystack]


@dataclass
class SocialComment:
    platform: str
    comment_id: str
    text: str
    created_at: str | None = None
    author_name: str | None = None
    author_id: str | None = None
    like_count: int | None = None
    parent_id: str | None = None
    parent_permalink: str | None = None
    parent_caption: str | None = None
    is_reply: bool = False
    matched_keywords: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def from_facebook(raw: dict, post: dict | None = None) -> SocialComment:
    author = raw.get("from") or {}
    parent = raw.get("parent") or {}
    post = post or {}
    return SocialComment(
        platform="facebook",
        comment_id=str(raw.get("id", "")),
        text=str(raw.get("message") or ""),
        created_at=raw.get("created_time"),
        author_name=author.get("name"),
        author_id=author.get("id"),
        like_count=raw.get("like_count"),
        parent_id=str(post.get("id") or ""),
        parent_permalink=post.get("permalink_url"),
        parent_caption=post.get("message"),
        is_reply=bool(parent.get("id")),
    )


def from_instagram(
    raw: dict,
    media: dict | None = None,
    *,
    is_reply: bool = False,
) -> SocialComment:
    media = media or {}
    return SocialComment(
        platform="instagram",
        comment_id=str(raw.get("id", "")),
        text=str(raw.get("text") or ""),
        created_at=raw.get("timestamp"),
        author_name=raw.get("username"),
        author_id=raw.get("username"),
        like_count=raw.get("like_count"),
        parent_id=str(media.get("id") or ""),
        parent_permalink=media.get("permalink"),
        parent_caption=media.get("caption"),
        is_reply=is_reply,
    )


def apply_keyword_filter(
    comments: list[SocialComment],
    keywords: list[str],
) -> list[SocialComment]:
    """If keywords are provided, keep comments that mention at least one."""
    if not keywords:
        return comments
    filtered: list[SocialComment] = []
    for comment in comments:
        hits = matched_keywords(comment.text, keywords)
        if hits:
            comment.matched_keywords = hits
            filtered.append(comment)
    return filtered


def sort_newest(comments: list[SocialComment]) -> list[SocialComment]:
    return sorted(comments, key=lambda item: item.created_at or "", reverse=True)


def to_json(comments: list[SocialComment]) -> str:
    return json.dumps([comment.to_dict() for comment in comments], indent=2, ensure_ascii=False)


def to_csv(comments: list[SocialComment]) -> str:
    buffer = io.StringIO()
    fieldnames = [
        "platform",
        "comment_id",
        "created_at",
        "author_name",
        "author_id",
        "text",
        "matched_keywords",
        "is_reply",
        "like_count",
        "parent_id",
        "parent_permalink",
        "parent_caption",
    ]
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for comment in comments:
        row = comment.to_dict()
        row["matched_keywords"] = "; ".join(comment.matched_keywords)
        writer.writerow(row)
    return buffer.getvalue()

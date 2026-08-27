"""Shared comment extraction used by the MCP server, REST API, and CLI."""

from __future__ import annotations

from comments import (
    SocialComment,
    apply_keyword_filter,
    from_facebook,
    from_instagram,
    parse_keywords,
    sort_newest,
)
from graph_client import GraphClient, MetaGraphError


async def search_product_comments(
    client: GraphClient,
    keywords: str | list[str] | None,
    *,
    platforms: str = "facebook,instagram",
    max_posts: int = 10,
    max_comments_per_post: int = 50,
) -> dict:
    keyword_list = parse_keywords(keywords)
    requested = {part.strip().lower() for part in platforms.split(",") if part.strip()}
    comments: list[SocialComment] = []
    errors: list[str] = []
    scanned = {"facebook_posts": 0, "instagram_media": 0}

    if "facebook" in requested:
        try:
            posts = await client.list_facebook_posts(limit=max_posts)
            scanned["facebook_posts"] = len(posts)
            for post in posts:
                raw_comments = await client.get_facebook_comments(
                    post["id"],
                    limit=max_comments_per_post,
                )
                comments.extend(from_facebook(raw, post) for raw in raw_comments)
        except MetaGraphError as exc:
            errors.append(f"facebook: {exc}")

    if "instagram" in requested:
        try:
            media_items = await client.list_instagram_media(limit=max_posts)
            scanned["instagram_media"] = len(media_items)
            for media in media_items:
                raw_comments = await client.get_instagram_comments(
                    media["id"],
                    limit=max_comments_per_post,
                )
                for raw in raw_comments:
                    comments.append(
                        from_instagram(raw, media, is_reply=bool(raw.get("_is_reply")))
                    )
        except MetaGraphError as exc:
            errors.append(f"instagram: {exc}")

    matched = sort_newest(apply_keyword_filter(comments, keyword_list))
    return {
        "keywords": keyword_list,
        "platforms": sorted(requested),
        "scanned": scanned,
        "total_comments_scanned": len(comments),
        "match_count": len(matched),
        "comments": [comment.to_dict() for comment in matched],
        "errors": errors,
        "demo_mode": client.demo,
        "note": (
            "Results are comments on professional accounts you manage. Meta does not "
            "allow reading comments from arbitrary public Instagram or Facebook profiles."
        ),
    }

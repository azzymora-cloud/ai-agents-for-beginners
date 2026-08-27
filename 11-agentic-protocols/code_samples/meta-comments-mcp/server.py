#!/usr/bin/env python3
"""MCP server that exposes Meta Graph API comment tools to AI agents."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

try:
    from mcp.server.mcpserver import MCPServer
except ImportError:  # mcp Python SDK 1.x
    from mcp.server.fastmcp import FastMCP as MCPServer

# Allow `python server.py` from this folder.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from graph_client import GraphClient, MetaGraphError
from service import search_product_comments as extract_product_comments

mcp = MCPServer(
    "meta-comments",
    instructions=(
        "Read comments on Facebook Pages and Instagram professional accounts that "
        "the caller manages through the official Meta Graph API. Use "
        "search_product_comments to find comments that mention product keywords. "
        "This server cannot scrape public profiles or competitor accounts."
    ),
)


def _dumps(payload: object) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False)


async def _with_client(work):
    client = GraphClient.from_env()
    try:
        return await work(client)
    except MetaGraphError as exc:
        return {
            "error": str(exc),
            "code": exc.code,
            "status_code": exc.status_code,
            "hint": "Use a Page access token from Graph API Explorer, or set META_DEMO_MODE=true.",
        }
    finally:
        await client.aclose()


@mcp.tool()
async def get_meta_accounts() -> str:
    """Show the Facebook Pages and linked Instagram professional account for the current token."""

    async def work(client: GraphClient):
        return await client.get_connection_status()

    return _dumps(await _with_client(work))


@mcp.tool()
async def list_facebook_posts(limit: int = 10) -> str:
    """List recent posts on the managed Facebook Page."""

    async def work(client: GraphClient):
        posts = await client.list_facebook_posts(limit=max(1, min(limit, 50)))
        return {"count": len(posts), "posts": posts}

    return _dumps(await _with_client(work))


@mcp.tool()
async def get_facebook_comments(post_id: str, limit: int = 50) -> str:
    """Get comments (including replies) on a Facebook Page post you manage."""

    async def work(client: GraphClient):
        comments = await client.get_facebook_comments(post_id, limit=max(1, min(limit, 100)))
        return {"post_id": post_id, "count": len(comments), "comments": comments}

    return _dumps(await _with_client(work))


@mcp.tool()
async def list_instagram_media(limit: int = 10) -> str:
    """List recent media on the Instagram professional account linked to the Page."""

    async def work(client: GraphClient):
        media = await client.list_instagram_media(limit=max(1, min(limit, 50)))
        return {"count": len(media), "media": media}

    return _dumps(await _with_client(work))


@mcp.tool()
async def get_instagram_comments(media_id: str, limit: int = 50) -> str:
    """Get comments and first-page replies on Instagram media you manage."""

    async def work(client: GraphClient):
        comments = await client.get_instagram_comments(media_id, limit=max(1, min(limit, 100)))
        return {"media_id": media_id, "count": len(comments), "comments": comments}

    return _dumps(await _with_client(work))


@mcp.tool()
async def search_product_comments(
    keywords: str,
    platforms: str = "facebook,instagram",
    max_posts: int = 10,
) -> str:
    """Search recent Facebook and Instagram comments for product or brand keywords.

    Args:
        keywords: Comma-separated terms such as "headphones, charger, warranty".
        platforms: Comma-separated list of facebook and/or instagram.
        max_posts: How many recent posts or media items to scan on each platform.
    """

    async def work(client: GraphClient):
        return await extract_product_comments(
            client,
            keywords,
            platforms=platforms,
            max_posts=max(1, min(max_posts, 25)),
        )

    return _dumps(await _with_client(work))


def main() -> None:
    # stdio is the transport Cursor, Claude Desktop, and most MCP hosts expect.
    mcp.run()


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    main()

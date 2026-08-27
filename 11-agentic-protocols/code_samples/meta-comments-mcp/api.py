#!/usr/bin/env python3
"""HTTP API and social-team UI for Meta comment extraction."""

from __future__ import annotations

import sys
from pathlib import Path

from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

sys.path.insert(0, str(Path(__file__).resolve().parent))

from comments import SocialComment, to_csv
from graph_client import GraphClient, MetaGraphError
from service import search_product_comments

STATIC_DIR = Path(__file__).resolve().parent / "static"


async def _run(work):
    client = GraphClient.from_env()
    try:
        return await work(client)
    except MetaGraphError as exc:
        return JSONResponse(
            {
                "error": str(exc),
                "code": exc.code,
                "status_code": exc.status_code,
            },
            status_code=exc.status_code if exc.status_code and 400 <= exc.status_code < 500 else 400,
        )
    finally:
        await client.aclose()


async def health(_: Request) -> JSONResponse:
    return JSONResponse({"ok": True, "service": "meta-comments"})


async def accounts(_: Request) -> Response:
    async def work(client: GraphClient):
        return JSONResponse(await client.get_connection_status())

    return await _run(work)


async def facebook_posts(request: Request) -> Response:
    limit = int(request.query_params.get("limit", "10"))

    async def work(client: GraphClient):
        posts = await client.list_facebook_posts(limit=max(1, min(limit, 50)))
        return JSONResponse({"count": len(posts), "posts": posts})

    return await _run(work)


async def facebook_comments(request: Request) -> Response:
    post_id = request.path_params["post_id"]
    limit = int(request.query_params.get("limit", "50"))

    async def work(client: GraphClient):
        comments = await client.get_facebook_comments(post_id, limit=max(1, min(limit, 100)))
        return JSONResponse({"post_id": post_id, "count": len(comments), "comments": comments})

    return await _run(work)


async def instagram_media(request: Request) -> Response:
    limit = int(request.query_params.get("limit", "10"))

    async def work(client: GraphClient):
        media = await client.list_instagram_media(limit=max(1, min(limit, 50)))
        return JSONResponse({"count": len(media), "media": media})

    return await _run(work)


async def instagram_comments(request: Request) -> Response:
    media_id = request.path_params["media_id"]
    limit = int(request.query_params.get("limit", "50"))

    async def work(client: GraphClient):
        comments = await client.get_instagram_comments(media_id, limit=max(1, min(limit, 100)))
        return JSONResponse({"media_id": media_id, "count": len(comments), "comments": comments})

    return await _run(work)


async def comments_search(request: Request) -> Response:
    keywords = request.query_params.get("keywords", "")
    platforms = request.query_params.get("platforms", "facebook,instagram")
    max_posts = int(request.query_params.get("max_posts", "10"))
    fmt = request.query_params.get("format", "json").lower()

    async def work(client: GraphClient):
        result = await search_product_comments(
            client,
            keywords,
            platforms=platforms,
            max_posts=max(1, min(max_posts, 25)),
        )
        if fmt == "csv":
            comments = [SocialComment(**item) for item in result["comments"]]
            return PlainTextResponse(
                to_csv(comments),
                media_type="text/csv; charset=utf-8",
                headers={"Content-Disposition": "attachment; filename=product-comments.csv"},
            )
        return JSONResponse(result)

    return await _run(work)


routes = [
    Route("/health", health),
    Route("/api/accounts", accounts),
    Route("/api/facebook/posts", facebook_posts),
    Route("/api/facebook/posts/{post_id}/comments", facebook_comments),
    Route("/api/instagram/media", instagram_media),
    Route("/api/instagram/media/{media_id}/comments", instagram_comments),
    Route("/api/comments/search", comments_search),
    Mount("/", app=StaticFiles(directory=str(STATIC_DIR), html=True), name="static"),
]

app = Starlette(routes=routes)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(__import__("os").getenv("PORT", "8080")), reload=False)

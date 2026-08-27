"""Official Meta Graph API client for owned Facebook Pages and Instagram professional accounts."""

from __future__ import annotations

import os
from typing import Any

import httpx
from dotenv import load_dotenv

from demo_data import (
    ACCOUNTS,
    FACEBOOK_COMMENTS,
    FACEBOOK_POSTS,
    IG_USER,
    IG_USER_ID,
    INSTAGRAM_COMMENTS,
    INSTAGRAM_MEDIA,
    INSTAGRAM_REPLIES,
    ME,
    PAGE,
    PAGE_ID,
)

DEFAULT_API_VERSION = "v22.0"
GRAPH_HOST = "https://graph.facebook.com"


class MetaGraphError(RuntimeError):
    """Raised when the Graph API returns an error payload or HTTP failure."""

    def __init__(self, message: str, *, code: int | None = None, status_code: int | None = None):
        super().__init__(message)
        self.code = code
        self.status_code = status_code


def is_demo_mode(value: str | None = None) -> bool:
    raw = (value if value is not None else os.getenv("META_DEMO_MODE", "")).strip().lower()
    return raw in {"1", "true", "yes", "on"}


def build_demo_transport() -> httpx.MockTransport:
    """Serve canned Graph API responses so the sample runs without a Meta app."""

    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path.rstrip("/")
        parts = [part for part in path.split("/") if part]
        node = parts[-1] if parts else ""
        if len(parts) >= 2 and parts[0].startswith("v") and "." in parts[0]:
            node = "/".join(parts[1:])

        if node in {"me", f"{PAGE_ID}"} and "accounts" not in node:
            fields = request.url.params.get("fields", "")
            if node == "me" and "instagram_business_account" not in fields:
                return httpx.Response(200, json=ME)
            if node == PAGE_ID or "instagram_business_account" in fields:
                return httpx.Response(200, json=PAGE)
            return httpx.Response(200, json=ME)

        if node in {"me/accounts", f"{PAGE_ID}/accounts"}:
            return httpx.Response(200, json=ACCOUNTS)

        if node == f"{PAGE_ID}/posts":
            return httpx.Response(200, json=FACEBOOK_POSTS)

        if node.endswith("/comments"):
            object_id = node[: -len("/comments")]
            if object_id in FACEBOOK_COMMENTS:
                return httpx.Response(200, json=FACEBOOK_COMMENTS[object_id])
            if object_id in INSTAGRAM_COMMENTS:
                return httpx.Response(200, json=INSTAGRAM_COMMENTS[object_id])
            return httpx.Response(200, json={"data": []})

        if node.endswith("/replies"):
            comment_id = node[: -len("/replies")]
            return httpx.Response(200, json=INSTAGRAM_REPLIES.get(comment_id, {"data": []}))

        if node == f"{IG_USER_ID}/media":
            return httpx.Response(200, json=INSTAGRAM_MEDIA)

        if node == IG_USER_ID:
            return httpx.Response(200, json=IG_USER)

        if node in FACEBOOK_COMMENTS or node in {post["id"] for post in FACEBOOK_POSTS["data"]}:
            for post in FACEBOOK_POSTS["data"]:
                if post["id"] == node:
                    return httpx.Response(200, json=post)

        if node in INSTAGRAM_COMMENTS or node in {media["id"] for media in INSTAGRAM_MEDIA["data"]}:
            for media in INSTAGRAM_MEDIA["data"]:
                if media["id"] == node:
                    return httpx.Response(200, json=media)

        return httpx.Response(
            400,
            json={"error": {"message": f"Demo Graph API has no handler for {path}", "code": 100}},
        )

    return httpx.MockTransport(handler)


class GraphClient:
    """Thin async wrapper around graph.facebook.com.

    Only owned professional assets are supported. Meta does not provide a public
    comments-search API for arbitrary Instagram or Facebook accounts.
    """

    def __init__(
        self,
        access_token: str,
        *,
        api_version: str = DEFAULT_API_VERSION,
        page_id: str | None = None,
        instagram_user_id: str | None = None,
        timeout: float = 30.0,
        client: httpx.AsyncClient | None = None,
        demo: bool = False,
    ) -> None:
        self.access_token = access_token
        self.api_version = api_version.lstrip("v")
        if not self.api_version.startswith("v"):
            self.api_version = f"v{self.api_version}"
        self.page_id = page_id
        self.instagram_user_id = instagram_user_id
        self.demo = demo
        self._owns_client = client is None
        if client is not None:
            self._client = client
        elif demo:
            self._client = httpx.AsyncClient(
                base_url=GRAPH_HOST,
                timeout=timeout,
                transport=build_demo_transport(),
            )
        else:
            self._client = httpx.AsyncClient(base_url=GRAPH_HOST, timeout=timeout)

    @classmethod
    def from_env(cls) -> "GraphClient":
        load_dotenv()
        demo = is_demo_mode()
        token = os.getenv("META_PAGE_ACCESS_TOKEN") or os.getenv("META_ACCESS_TOKEN") or ""
        if demo and not token:
            token = "DEMO_USER_ACCESS_TOKEN"
        if not token:
            raise MetaGraphError(
                "Set META_PAGE_ACCESS_TOKEN (preferred) or META_ACCESS_TOKEN, "
                "or set META_DEMO_MODE=true to try the sample data.",
                status_code=401,
            )
        return cls(
            token,
            api_version=os.getenv("META_GRAPH_API_VERSION", DEFAULT_API_VERSION),
            page_id=os.getenv("META_PAGE_ID") or None,
            instagram_user_id=os.getenv("INSTAGRAM_BUSINESS_ACCOUNT_ID") or None,
            demo=demo,
        )

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def __aenter__(self) -> "GraphClient":
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.aclose()

    def _params(self, extra: dict[str, Any] | None = None) -> dict[str, Any]:
        params: dict[str, Any] = {"access_token": self.access_token}
        if extra:
            params.update({key: value for key, value in extra.items() if value is not None})
        return params

    async def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = path if path.startswith("http") else f"/{self.api_version}/{path.lstrip('/')}"
        response = await self._client.get(url, params=self._params(params))
        try:
            payload = response.json()
        except ValueError as exc:
            raise MetaGraphError(
                f"Graph API returned non-JSON (HTTP {response.status_code})",
                status_code=response.status_code,
            ) from exc
        if not response.is_success or (isinstance(payload, dict) and payload.get("error")):
            error = payload.get("error") if isinstance(payload, dict) else {}
            message = error.get("message") if isinstance(error, dict) else str(payload)
            code = error.get("code") if isinstance(error, dict) else None
            raise MetaGraphError(
                message or f"Graph API error (HTTP {response.status_code})",
                code=code,
                status_code=response.status_code,
            )
        if not isinstance(payload, dict):
            raise MetaGraphError("Graph API returned an unexpected payload.")
        return payload

    async def get_data(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        *,
        max_items: int = 100,
    ) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        next_path = path
        next_params = dict(params or {})
        while next_path and len(items) < max_items:
            payload = await self.get(next_path, next_params)
            batch = payload.get("data") or []
            items.extend(batch)
            paging = payload.get("paging") or {}
            next_url = paging.get("next")
            if not next_url:
                break
            next_path = next_url
            next_params = {}
        return items[:max_items]

    async def resolve_page_id(self) -> str:
        if self.page_id:
            return self.page_id
        pages = await self.list_pages()
        if not pages:
            raise MetaGraphError(
                "No Facebook Pages were returned. Use a Page access token from a Page you manage.",
                status_code=404,
            )
        self.page_id = str(pages[0]["id"])
        if pages[0].get("access_token"):
            self.access_token = str(pages[0]["access_token"])
        return self.page_id

    async def resolve_instagram_user_id(self) -> str | None:
        if self.instagram_user_id:
            return self.instagram_user_id
        page_id = await self.resolve_page_id()
        page = await self.get(page_id, {"fields": "id,name,instagram_business_account"})
        ig = page.get("instagram_business_account") or {}
        ig_id = ig.get("id")
        if ig_id:
            self.instagram_user_id = str(ig_id)
        return self.instagram_user_id

    async def get_connection_status(self) -> dict[str, Any]:
        me = await self.get("me", {"fields": "id,name"})
        pages = await self.list_pages()
        page_id = self.page_id or (str(pages[0]["id"]) if pages else None)
        ig_id = None
        ig_user = None
        if page_id:
            self.page_id = page_id
            ig_id = await self.resolve_instagram_user_id()
            if ig_id:
                ig_user = await self.get(ig_id, {"fields": "id,username,name"})
        return {
            "demo_mode": self.demo,
            "api_version": self.api_version,
            "user": me,
            "pages": pages,
            "active_page_id": page_id,
            "instagram": ig_user,
            "docs": {
                "facebook_comments": "https://developers.facebook.com/docs/graph-api/reference/page-post/comments/",
                "instagram_comments": "https://developers.facebook.com/docs/instagram-platform/comment-moderation",
            },
        }

    async def list_pages(self) -> list[dict[str, Any]]:
        return await self.get_data("me/accounts", {"fields": "id,name,access_token,tasks,instagram_business_account"})

    async def list_facebook_posts(self, *, limit: int = 25) -> list[dict[str, Any]]:
        page_id = await self.resolve_page_id()
        return await self.get_data(
            f"{page_id}/posts",
            {
                "fields": "id,message,created_time,permalink_url,comments.summary(true)",
                "limit": min(limit, 100),
            },
            max_items=limit,
        )

    async def get_facebook_comments(self, post_id: str, *, limit: int = 100) -> list[dict[str, Any]]:
        return await self.get_data(
            f"{post_id}/comments",
            {
                "fields": "id,message,created_time,from,like_count,comment_count,parent",
                "filter": "stream",
                "order": "reverse_chronological",
                "limit": min(limit, 100),
            },
            max_items=limit,
        )

    async def list_instagram_media(self, *, limit: int = 25) -> list[dict[str, Any]]:
        ig_id = await self.resolve_instagram_user_id()
        if not ig_id:
            return []
        return await self.get_data(
            f"{ig_id}/media",
            {
                "fields": "id,caption,media_type,permalink,timestamp,comments_count",
                "limit": min(limit, 100),
            },
            max_items=limit,
        )

    async def get_instagram_comments(self, media_id: str, *, limit: int = 100) -> list[dict[str, Any]]:
        comments = await self.get_data(
            f"{media_id}/comments",
            {
                "fields": "id,text,timestamp,username,like_count,replies{id,text,timestamp,username,like_count}",
                "limit": min(limit, 50),
            },
            max_items=limit,
        )
        expanded: list[dict[str, Any]] = []
        for comment in comments:
            expanded.append(comment)
            replies = (comment.get("replies") or {}).get("data") or []
            for reply in replies:
                reply["_is_reply"] = True
                expanded.append(reply)
            if len(expanded) >= limit:
                break
        return expanded[:limit]

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from graph_client import GraphClient, MetaGraphError
from service import search_product_comments


class DemoGraphClientTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.client = GraphClient("DEMO", demo=True)

    async def asyncTearDown(self) -> None:
        await self.client.aclose()

    async def test_connection_status_includes_page_and_instagram(self) -> None:
        status = await self.client.get_connection_status()
        self.assertTrue(status["demo_mode"])
        self.assertEqual(status["active_page_id"], "111111111")
        self.assertEqual(status["instagram"]["username"], "contosoproducts")

    async def test_facebook_posts_and_comments(self) -> None:
        posts = await self.client.list_facebook_posts()
        self.assertGreaterEqual(len(posts), 2)
        comments = await self.client.get_facebook_comments(posts[0]["id"])
        self.assertTrue(any("Headphones" in item.get("message", "") for item in comments))

    async def test_instagram_comments_include_replies(self) -> None:
        media = await self.client.list_instagram_media()
        headphones = next(item for item in media if item["id"] == "ig_m_201")
        comments = await self.client.get_instagram_comments(headphones["id"])
        self.assertTrue(any(item.get("_is_reply") for item in comments))

    async def test_unknown_path_raises_meta_error(self) -> None:
        with self.assertRaises(MetaGraphError):
            await self.client.get("not-a-real-node")


class SearchTests(unittest.IsolatedAsyncioTestCase):
    async def test_search_finds_product_keywords_across_platforms(self) -> None:
        async with GraphClient("DEMO", demo=True) as client:
            result = await search_product_comments(client, "headphones, charger, warranty")
        texts = [item["text"].lower() for item in result["comments"]]
        self.assertGreaterEqual(result["match_count"], 6)
        self.assertTrue(any("headphones" in text for text in texts))
        self.assertTrue(any("charger" in text for text in texts))
        self.assertTrue(any("warranty" in text for text in texts))
        self.assertFalse(any("warehouse shot" in text for text in texts))
        platforms = {item["platform"] for item in result["comments"]}
        self.assertEqual(platforms, {"facebook", "instagram"})

    async def test_facebook_only_platform_filter(self) -> None:
        async with GraphClient("DEMO", demo=True) as client:
            result = await search_product_comments(client, "headphones", platforms="facebook")
        self.assertTrue(all(item["platform"] == "facebook" for item in result["comments"]))
        self.assertEqual(result["scanned"]["instagram_media"], 0)


if __name__ == "__main__":
    unittest.main()

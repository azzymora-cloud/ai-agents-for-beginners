from __future__ import annotations

import asyncio
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import server as meta_server


class McpServerTests(unittest.TestCase):
    def test_registers_comment_tools(self) -> None:
        tools = asyncio.run(meta_server.mcp.list_tools())
        names = {tool.name for tool in tools}
        self.assertEqual(
            names,
            {
                "get_meta_accounts",
                "list_facebook_posts",
                "get_facebook_comments",
                "list_instagram_media",
                "get_instagram_comments",
                "search_product_comments",
            },
        )
        search = next(tool for tool in tools if tool.name == "search_product_comments")
        self.assertIn("product", (search.description or "").lower())


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from comments import (
    SocialComment,
    apply_keyword_filter,
    from_facebook,
    from_instagram,
    matched_keywords,
    parse_keywords,
    to_csv,
)


class KeywordTests(unittest.TestCase):
    def test_parse_keywords_dedupes_and_trims(self) -> None:
        self.assertEqual(
            parse_keywords("Headphones, charger, headphones\nWarranty"),
            ["Headphones", "charger", "Warranty"],
        )

    def test_substring_match_is_case_insensitive(self) -> None:
        text = "Love the Contoso Headphones battery life!"
        self.assertEqual(matched_keywords(text, ["headphones", "charger"]), ["headphones"])

    def test_filter_keeps_only_matching_comment_text(self) -> None:
        comments = [
            SocialComment(
                platform="facebook",
                comment_id="1",
                text="When will the charger ship?",
                parent_caption="Contoso Headphones sale",
            ),
            SocialComment(
                platform="instagram",
                comment_id="2",
                text="Cool warehouse shot!",
                parent_caption="Friday team photo",
            ),
        ]
        filtered = apply_keyword_filter(comments, ["charger", "headphones"])
        self.assertEqual([item.comment_id for item in filtered], ["1"])
        self.assertEqual(filtered[0].matched_keywords, ["charger"])

    def test_empty_keywords_returns_all_comments(self) -> None:
        comments = [SocialComment(platform="facebook", comment_id="1", text="hello")]
        self.assertEqual(apply_keyword_filter(comments, []), comments)

    def test_csv_includes_matched_keywords(self) -> None:
        comment = SocialComment(
            platform="instagram",
            comment_id="ig_c_2",
            text="Is that covered by warranty?",
            matched_keywords=["warranty"],
        )
        csv_text = to_csv([comment])
        self.assertIn("warranty", csv_text)
        self.assertIn("ig_c_2", csv_text)

    def test_facebook_and_instagram_normalization(self) -> None:
        fb = from_facebook(
            {
                "id": "c1",
                "message": "Nice headphones",
                "created_time": "2026-08-20T12:00:00+0000",
                "from": {"id": "u1", "name": "Alex"},
                "parent": {"id": "parent"},
            },
            {"id": "p1", "permalink_url": "https://facebook.com/p1", "message": "Launch"},
        )
        ig = from_instagram(
            {"id": "c2", "text": "Need a charger", "timestamp": "2026-08-21T12:00:00+0000", "username": "lee"},
            {"id": "m1", "permalink": "https://instagram.com/p/x", "caption": "New gear"},
            is_reply=True,
        )
        self.assertEqual(fb.platform, "facebook")
        self.assertTrue(fb.is_reply)
        self.assertEqual(fb.author_name, "Alex")
        self.assertEqual(ig.platform, "instagram")
        self.assertTrue(ig.is_reply)
        self.assertEqual(ig.author_name, "lee")


if __name__ == "__main__":
    unittest.main()

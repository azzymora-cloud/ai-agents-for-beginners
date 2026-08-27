#!/usr/bin/env python3
"""Export Meta comments to JSON or CSV for the social media team."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from comments import SocialComment, to_csv
from graph_client import GraphClient
from service import search_product_comments


async def export_comments(args: argparse.Namespace) -> int:
    if args.demo:
        os.environ["META_DEMO_MODE"] = "true"
    async with GraphClient.from_env() as client:
        result = await search_product_comments(
            client,
            args.keywords,
            platforms=args.platforms,
            max_posts=args.max_posts,
        )
    if args.format == "csv":
        output = to_csv([SocialComment(**item) for item in result["comments"]])
    else:
        output = json.dumps(result, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(output, encoding="utf-8")
        print(f"Wrote {result['match_count']} comments to {args.out}")
    else:
        print(output)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract Facebook and Instagram comments about your products via the Meta Graph API.",
    )
    parser.add_argument(
        "--keywords",
        default="",
        help="Comma-separated product terms. Leave empty to export every scanned comment.",
    )
    parser.add_argument("--platforms", default="facebook,instagram")
    parser.add_argument("--max-posts", dest="max_posts", type=int, default=10)
    parser.add_argument("--format", choices=("json", "csv"), default="json")
    parser.add_argument("--out", help="Output file path. Prints to stdout when omitted.")
    parser.add_argument("--demo", action="store_true", help="Use bundled sample comments instead of calling Meta.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    raise SystemExit(asyncio.run(export_comments(args)))


if __name__ == "__main__":
    main()

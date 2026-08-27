# Meta Comments MCP and API

Social teams can pull **comments on Facebook Page posts and Instagram professional media they manage**, then filter those comments for product names. This sample wraps Meta’s official Graph API as:

- an **MCP server** for AI agents
- a **REST API** plus a small search UI for people
- a **CLI** that exports JSON or CSV

It does **not** scrape Instagram or Facebook, and it cannot read comments on public profiles, competitor accounts, or personal Instagram accounts.

## What Meta actually allows

| Need | Supported? | How |
| --- | --- | --- |
| Comments on **your** Facebook Page posts | Yes | [Page Post Comments](https://developers.facebook.com/docs/graph-api/reference/page-post/comments/) |
| Comments on **your** Instagram professional media | Yes | [Instagram comment moderation](https://developers.facebook.com/docs/instagram-platform/comment-moderation) |
| Keyword filter for product names | Yes | This sample filters comment text after the Graph API returns it |
| Comments on arbitrary public posts | No | Meta does not provide a public comments-search API |
| Personal Instagram accounts | No | Use a Business or Creator account linked to a Facebook Page |

For brand mentions on other people’s posts, subscribe to Meta webhooks (`comments`, `mentions`) instead of polling the whole network. See [Instagram webhooks](https://developers.facebook.com/docs/instagram-platform/webhooks).

## Quick start (demo data, no Meta app)

From this folder:

```bash
export META_DEMO_MODE=true
python api.py
```

Open `http://127.0.0.1:8080` and search for `headphones, charger, warranty`. Demo comments come from a sample Contoso Page and Instagram account.

Export without the UI:

```bash
python cli.py --demo --keywords "headphones, charger, warranty" --format csv --out product-comments.csv
```

## Live setup (your Facebook Page and Instagram)

1. Create a Business type app in the [Meta Developer Dashboard](https://developers.facebook.com/apps/).
2. Add **Facebook Login for Business** and the **Instagram** product.
3. Convert the Instagram account to a [professional account](https://help.instagram.com/502981923235522) and link it to the Facebook Page.
4. In [Graph API Explorer](https://developers.facebook.com/tools/explorer/), generate a **Page access token** with:
   - `pages_show_list`
   - `pages_read_engagement`
   - `pages_read_user_content`
   - `instagram_basic`
   - `instagram_manage_comments`
5. Exchange it for a [long-lived token](https://developers.facebook.com/docs/facebook-login/guides/access-tokens/get-long-lived) before production use.
6. Copy `.env.example` and set `META_PAGE_ACCESS_TOKEN`, `META_PAGE_ID`, and optionally `INSTAGRAM_BUSINESS_ACCOUNT_ID`.

Apps that serve Pages you do not admin need [App Review](https://developers.facebook.com/docs/app-review) and Advanced Access for those permissions. Tokens for Pages you admin can be tested in development mode.

### Confirm the token

```bash
curl "https://graph.facebook.com/v22.0/me/accounts?fields=id,name,instagram_business_account&access_token=PAGE_TOKEN"
curl "https://graph.facebook.com/v22.0/PAGE_ID/posts?fields=id,message,created_time&access_token=PAGE_TOKEN"
```

## REST API

Start the server with your token (or demo mode):

```bash
python api.py
```

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Social-team search UI |
| `GET` | `/health` | Liveness |
| `GET` | `/api/accounts` | Pages and linked Instagram account |
| `GET` | `/api/facebook/posts` | Recent Page posts |
| `GET` | `/api/facebook/posts/{post_id}/comments` | Comments on a post |
| `GET` | `/api/instagram/media` | Recent Instagram media |
| `GET` | `/api/instagram/media/{media_id}/comments` | Comments on media |
| `GET` | `/api/comments/search?keywords=headphones,charger` | Product keyword search (`format=csv` supported) |

Example:

```bash
curl "http://127.0.0.1:8080/api/comments/search?keywords=headphones,warranty"
```

## MCP server

The MCP tools call the same Graph API client:

- `get_meta_accounts`
- `list_facebook_posts`
- `get_facebook_comments`
- `list_instagram_media`
- `get_instagram_comments`
- `search_product_comments`

Cursor / Claude Desktop config:

```json
{
  "mcpServers": {
    "meta-comments": {
      "command": "python",
      "args": ["11-agentic-protocols/code_samples/meta-comments-mcp/server.py"],
      "env": {
        "META_DEMO_MODE": "true"
      }
    }
  }
}
```

For live data, replace `META_DEMO_MODE` with `META_PAGE_ACCESS_TOKEN` and `META_PAGE_ID`. Ask the agent: “Find comments about our headphones and charger.”

## Environment variables

| Variable | Required | Description |
| --- | --- | --- |
| `META_PAGE_ACCESS_TOKEN` | Live | Page access token (preferred over a user token) |
| `META_ACCESS_TOKEN` | Live | Fallback user token; the client will look up Pages via `/me/accounts` |
| `META_PAGE_ID` | Recommended | Facebook Page id |
| `INSTAGRAM_BUSINESS_ACCOUNT_ID` | Optional | Linked Instagram professional account id |
| `META_GRAPH_API_VERSION` | Optional | Defaults to `v22.0` |
| `META_DEMO_MODE` | Optional | `true` uses bundled sample comments |
| `PORT` | Optional | REST port, defaults to `8080` |

## Tests

```bash
python -m unittest discover -s tests -v
```

## Limits to plan around

- Instagram returns at most 50 comments per request; Facebook comment reads need a Page token with the Moderate task.
- Polling every post will hit [rate limits](https://developers.facebook.com/docs/graph-api/overview/rate-limiting). Prefer webhooks for high-volume Pages.
- Ad comments on Instagram use a different Marketing API path and are not included here.
- Keep tokens out of git. `.env` is already gitignored at the repo root.

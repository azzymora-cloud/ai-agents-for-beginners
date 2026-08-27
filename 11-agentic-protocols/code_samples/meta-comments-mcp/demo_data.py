"""Sample Graph API payloads for demo mode (no Meta token required)."""

PAGE_ID = "111111111"
IG_USER_ID = "17841400000000000"
PAGE_TOKEN = "DEMO_PAGE_ACCESS_TOKEN"

ME = {"id": "user123", "name": "Social Admin"}

ACCOUNTS = {
    "data": [
        {
            "id": PAGE_ID,
            "name": "Contoso Products",
            "access_token": PAGE_TOKEN,
            "tasks": ["ADVERTISE", "ANALYZE", "CREATE_CONTENT", "MESSAGING", "MODERATE"],
            "instagram_business_account": {"id": IG_USER_ID},
        }
    ]
}

PAGE = {
    "id": PAGE_ID,
    "name": "Contoso Products",
    "instagram_business_account": {"id": IG_USER_ID},
}

IG_USER = {
    "id": IG_USER_ID,
    "username": "contosoproducts",
    "name": "Contoso Products",
}

FACEBOOK_POSTS = {
    "data": [
        {
            "id": f"{PAGE_ID}_101",
            "message": "Our new Contoso Headphones just dropped. 30-hour battery, folding case, and a two-year warranty.",
            "created_time": "2026-08-20T10:00:00+0000",
            "permalink_url": "https://www.facebook.com/111111111/posts/101",
        },
        {
            "id": f"{PAGE_ID}_102",
            "message": "Summer bundle: buy Contoso Headphones, get a fast charger at 50% off this week only.",
            "created_time": "2026-08-18T15:30:00+0000",
            "permalink_url": "https://www.facebook.com/111111111/posts/102",
        },
        {
            "id": f"{PAGE_ID}_103",
            "message": "Store hours update: the downtown shop is open until 8pm on Fridays.",
            "created_time": "2026-08-12T09:00:00+0000",
            "permalink_url": "https://www.facebook.com/111111111/posts/103",
        },
    ]
}

FACEBOOK_COMMENTS = {
    f"{PAGE_ID}_101": {
        "data": [
            {
                "id": "fb_c_1",
                "message": "Love the Contoso Headphones battery life! Do they work with Android?",
                "created_time": "2026-08-20T12:04:00+0000",
                "from": {"id": "u1", "name": "Alex Rivera"},
                "like_count": 4,
                "comment_count": 1,
            },
            {
                "id": "fb_c_2",
                "message": "The case feels cheap. Returning mine.",
                "created_time": "2026-08-20T13:22:00+0000",
                "from": {"id": "u2", "name": "Jordan Blake"},
                "like_count": 1,
                "comment_count": 0,
            },
            {
                "id": "fb_c_1_r1",
                "message": "Yes, Android and iOS. The warranty also covers the charging case.",
                "created_time": "2026-08-20T12:20:00+0000",
                "from": {"id": PAGE_ID, "name": "Contoso Products"},
                "like_count": 2,
                "parent": {"id": "fb_c_1"},
            },
        ]
    },
    f"{PAGE_ID}_102": {
        "data": [
            {
                "id": "fb_c_3",
                "message": "Does the charger work with the older Contoso Headphones gen 1?",
                "created_time": "2026-08-18T16:01:00+0000",
                "from": {"id": "u3", "name": "Sam Lee"},
                "like_count": 0,
                "comment_count": 0,
            },
            {
                "id": "fb_c_4",
                "message": "Shipped fast. Bundle is a steal.",
                "created_time": "2026-08-19T08:11:00+0000",
                "from": {"id": "u4", "name": "Priya Shah"},
                "like_count": 3,
                "comment_count": 0,
            },
        ]
    },
    f"{PAGE_ID}_103": {
        "data": [
            {
                "id": "fb_c_5",
                "message": "Thanks for the hours update!",
                "created_time": "2026-08-12T09:45:00+0000",
                "from": {"id": "u5", "name": "Chris Nguyen"},
                "like_count": 0,
                "comment_count": 0,
            }
        ]
    },
}

INSTAGRAM_MEDIA = {
    "data": [
        {
            "id": "ig_m_201",
            "caption": "Contoso Headphones in matte black. Link in bio.",
            "media_type": "IMAGE",
            "permalink": "https://www.instagram.com/p/HEADPHONES/",
            "timestamp": "2026-08-21T18:00:00+0000",
            "comments_count": 3,
        },
        {
            "id": "ig_m_202",
            "caption": "Unboxing the new USB-C charger. 30W, fold-flat plug.",
            "media_type": "REELS",
            "permalink": "https://www.instagram.com/reel/CHARGER/",
            "timestamp": "2026-08-17T14:00:00+0000",
            "comments_count": 2,
        },
        {
            "id": "ig_m_203",
            "caption": "Friday team photo from the warehouse.",
            "media_type": "IMAGE",
            "permalink": "https://www.instagram.com/p/TEAM/",
            "timestamp": "2026-08-15T11:00:00+0000",
            "comments_count": 1,
        },
    ]
}

INSTAGRAM_COMMENTS = {
    "ig_m_201": {
        "data": [
            {
                "id": "ig_c_1",
                "text": "These Contoso Headphones look smaller than gen 1. Comfortable for commuting?",
                "timestamp": "2026-08-21T18:22:00+0000",
                "username": "commuter.lee",
                "like_count": 6,
                "replies": {
                    "data": [
                        {
                            "id": "ig_c_1_r1",
                            "text": "Lighter clamp force than gen 1. Great for commuting.",
                            "timestamp": "2026-08-21T18:40:00+0000",
                            "username": "contosoproducts",
                            "like_count": 2,
                        }
                    ]
                },
            },
            {
                "id": "ig_c_2",
                "text": "Need a left/right replacement ear pad. Is that covered by warranty?",
                "timestamp": "2026-08-21T19:05:00+0000",
                "username": "pad.person",
                "like_count": 1,
            },
        ]
    },
    "ig_m_202": {
        "data": [
            {
                "id": "ig_c_3",
                "text": "Does this charger include a USB-C cable?",
                "timestamp": "2026-08-17T14:18:00+0000",
                "username": "cable.q",
                "like_count": 0,
            },
            {
                "id": "ig_c_4",
                "text": "Bought it with the headphones bundle. Charge time is wild.",
                "timestamp": "2026-08-17T15:02:00+0000",
                "username": "bundle.buyer",
                "like_count": 4,
            },
        ]
    },
    "ig_m_203": {
        "data": [
            {
                "id": "ig_c_5",
                "text": "Cool warehouse shot!",
                "timestamp": "2026-08-15T11:30:00+0000",
                "username": "fan.account",
                "like_count": 2,
            }
        ]
    },
}

INSTAGRAM_REPLIES = {
    "ig_c_1": INSTAGRAM_COMMENTS["ig_m_201"]["data"][0]["replies"],
}

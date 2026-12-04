def q3_query(db, max_rows=1):
    """
    Return the accounts that posted the most tweets.
    """
    try:
        max_rows = int(max_rows)
    except (TypeError, ValueError):
        max_rows = 1
    if max_rows < 1:
        max_rows = 1

    pipeline = [
        {"$group": {"_id": "$user", "tweet_count": {"$sum": 1}}},
        {"$sort": {"tweet_count": -1}},
        {"$limit": max_rows},
        {
            "$lookup": {
                "from": "users",
                "localField": "_id",
                "foreignField": "id",
                "as": "user_doc",
            }
        },
    ]

    raw_results = list(db["tweets"].aggregate(pipeline))

    # Format results as string
    lines = []
    for row in raw_results:
        user_docs = row.get("user_doc") or []
        user = user_docs[0] if user_docs else {}
        name = user.get("name") or ""
        screen_name = user.get("screen_name") or str(row["_id"])
        lines.append(f"{name} ({screen_name}): {row['tweet_count']}")
    return "\n".join(lines)

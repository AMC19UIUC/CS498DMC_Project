def q4_query(db):
    """Return the 100 hashtags that appear in the most tweets.

    Each row should include the hashtag and its tweet count.
    """
    pipeline = [
        {"$match": {"hashtags": {"$exists": True, "$ne": []}}},
        {"$unwind": "$hashtags"},
        {"$group": {"_id": {"tag": {"$toLower": "$hashtags"}, "id": "$id"}}},
        {"$group": {"_id": "$_id.tag", "tweet_count": {"$sum": 1}}},
        {"$sort": {"tweet_count": -1, "_id": 1}},
        {"$limit": 100},
    ]

    rows = db["tweets"].aggregate(pipeline)
    return "\n".join(f"#{row['_id']}: {row['tweet_count']}" for row in rows)

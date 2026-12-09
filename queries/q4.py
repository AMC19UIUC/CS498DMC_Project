def q4_query(db):
    """Return the 100 hashtags that appear in the most tweets.

    Each row should include the hashtag and its tweet count.
    """

    # from stage 2 pesudocode
    pipeline = [
        # filter for all tweets where hashtags exist
        {"$match": {"hashtags": {"$exists": True, "$ne": []}}},

        # arrawy -> rows
        {"$unwind": "$hashtags"},

        # remove duplicates
        {"$group": {"_id": {"tag": {"$toLower": "$hashtags"}, "id": "$id"}}},

        # count per hashtag
        {"$group": {"_id": "$_id.tag", "tweet_count": {"$sum": 1}}},

        # sort descending
        {"$sort": {"tweet_count": -1, "_id": 1}},

        # top 100
        {"$limit": 100},
    ]

    rows = db["tweets"].aggregate(pipeline)
    return "\n".join(f"#{row['_id']}: {row['tweet_count']}" for row in rows)

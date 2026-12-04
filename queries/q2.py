def q2_query(db):
    """Return the country with the most tweets and that tweet count."""
    pipeline = [
        {"$group": {"_id": "$country_code", "tweet_count": {"$sum": 1}}},
        {"$sort": {"tweet_count": -1}},
    ]

    results = list(collection.aggregate(pipeline))
    for doc in results:
        print(doc)
    return {"message": "q2_query is not implemented yet."}


KINDS = ("simple", "reply", "retweet", "quote")

def classify():
    # Order decides its label, as a post can have multiple indicators.
    signals = [
        ("retweet", {"$ne": [
            {"$ifNull": ["$retweet_of_id", None]}, None
        ]}),
        ("quote", {"$eq": ["$is_quote_status", True]}),
        ("reply", {"$ne": [
            {"$ifNull": ["$reply_to_id", None]}, None
        ]})
    ]
    return {
        "$switch": {
            "branches": [
                {"case": condition, "then": label}
                for label, condition in signals
            ],
            "default": "simple"
        }
    }

def q6_query(db):
    # Build the 4 counters from the same category list used later for percentages.
    counters = {}
    for kind in KINDS:
        counters[kind] = {
            "$sum": {
                "$cond": [{"$eq": ["$kind", kind]}, 1, 0]
            }
        }
    pipeline = [
        {"$match": {"user": {"$exists": True, "$ne": None}}},
        {"$project": {"user": 1, "kind": classify()}},
        {"$group": {
            "_id": "$user",
            "total": {"$sum": 1},
            **counters
        }}
    ]
    # Count first. Then, look up the account once per author.
    pipeline += [
        {"$lookup": {
            "from": "users",
            "localField": "_id",
            "foreignField": "id",
            "as": "account"
        }},
        {"$unwind": "$account"},
        {"$match": {"account.verified": True}},
        {"$sort": {"total": -1, "_id": 1}}
    ]

    answers = []

    for row in db["tweets"].aggregate(pipeline, allowDiskUse=True):
        total = row["total"]
        if total < 1:
            continue
        split = {kind: row[kind] for kind in KINDS}
        # Every stored post should land in one of these buckets.
        if sum(split.values()) != total:
            raise ValueError(f"Counts disagree for user {row['_id']}")
        profile = row["account"]
        handle = profile.get("screen_name") or str(row["_id"])
        portions = {}
        for kind, count in split.items():
            portions[kind] = round(count * 100 / total, 2)
        # Rounding wouldn't shift the sum enough to change the breakdown.
        if abs(sum(portions.values()) - 100) > 0.05:
            raise ValueError(f"Percentages disagree for {handle}")
        # Keep raw counts so percentages don't hide differences in posting volume.
        answers.append({
            "name": profile.get("name") or handle,
            "screen_name": handle,
            "total_tweets": total,
            "counts": split,
            "percentages": portions
        })
    return answers

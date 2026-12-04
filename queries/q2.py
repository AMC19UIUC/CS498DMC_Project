import json
from pathlib import Path

COUNTRY_CODE_MAP = Path(__file__).resolve().parent / "data" / "country_code_map.txt"


def country_names_by_code():
    """Load country_code_map.txt and return each code mapped to its English name."""
    with COUNTRY_CODE_MAP.open(encoding="utf-8") as handle:
        names_by_code = json.load(handle)
    return names_by_code


def q2_query(db, max_rows=1):
    """Return the top countries by tweet count
    """
    try:
        max_rows = int(max_rows)
    except (TypeError, ValueError):
        max_rows = 1
    if max_rows < 1:
        max_rows = 1

    pipeline = [
        {"$match": {"country_code": {"$nin": [None, ""]}}},  # exclude empty
        {"$group": {"_id": "$country_code", "tweet_count": {"$sum": 1}}},  # group by country
        {"$sort": {"tweet_count": -1}},  # sort by tweet count descending
        {"$limit": max_rows},
    ]

    raw_results = list(db["tweets"].aggregate(pipeline))
    results = json.loads(json.dumps(raw_results))
    country_names = country_names_by_code()

    # Format results as string
    lines = []
    for row in results:
        code = str(row["_id"]).upper()
        name = country_names.get(code, code)
        lines.append(f"{name}: {row['tweet_count']}")
    return "\n".join(lines)

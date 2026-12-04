import json
from pathlib import Path

COUNTRY_CODE_MAP = Path(__file__).resolve().parent / "data" / "country_code_map.txt"


def country_names_by_code():
    """Load country_code_map.txt and return each code mapped to its English name."""
    with COUNTRY_CODE_MAP.open(encoding="utf-8") as handle:
        names_by_code = json.load(handle)
    return names_by_code


def q2_query(db, max_rows=1):
    """Return the top countries by tweet count, named in English.

    max_rows: how many countries to return, highest tweet count first.
    Defaults to 1, the single top country, whenever the value is missing or invalid.
    Each country is one line: English name, then the tweet count.
    """
    try:
        limit = int(max_rows)
    except (TypeError, ValueError):
        limit = 1
    if limit < 1:
        limit = 1

    pipeline = [
        {"$match": {"country_code": {"$nin": [None, ""]}}},  # exclude empty
        {"$group": {"_id": "$country_code", "tweet_count": {"$sum": 1}}},  # group by country
        {"$sort": {"tweet_count": -1}},  # sort by tweet count descending
        {"$limit": limit},
    ]

    raw_results = list(db["tweets"].aggregate(pipeline))
    results = json.loads(json.dumps(raw_results))
    country_names = country_names_by_code()

    lines = []
    for row in results:
        code = str(row["_id"]).upper()
        name = country_names.get(code, code)
        lines.append(f"{name}: {row['tweet_count']}")
    return "\n".join(lines)

# from stage 2 pseudocode
def q5_query(db):
    """Return sets of three users who have all replied to each other.

    Each trio should include name and screen_name for all three users.
    """

   # first stage
    pipeline = [
        # filter for replies, remove self replies
        {"$match": {
            "reply_to_userid": {"$ne": None},
            "$expr": {"$ne": ["$user", "$reply_to_userid"]},
        }},

        # remove duplicates (more efficient)
        {"$group": {"_id": {"a": "$user", "b": "$reply_to_userid"}}},
    ]

    rows = db["tweets"].aggregate(pipeline)

    # stage 2
    # build edge list
    edges = set()
    for row in rows:
        replier = row["_id"]["a"]
        replied_to = row["_id"]["b"]
        edges.add((replier, replied_to))

    # reduce to mutual replies between two users
    mutual = set()
    for a, b in edges:
        if a < b and (b, a) in edges:
            mutual.add((a, b))

    # stage 3
    # kinda long loop to find trios
    trios = []
    for a, b in mutual:
        for b2, c in mutual:
            if b == b2 and ((a, c) or (c,a)) in mutual:
                trios.append((a, b, c))

    if not trios:
        return "No trios found."

    # change from pseudocode:
    # getting the name and screenname was slightly more complicated, which the following code does

    # lookup speedup (same user in mult groups)
    all_users = []
    for trio in trios: all_users.extend(trio)
    users = {}
    # we run one query to grab all the users
    db_users = db["users"].find({"id": {"$in": all_users}})
    for user in db_users:
        users[user["id"]] = user

    # we need to display name, screen name for each user.
    # if a user was not found, just display their id
    def label(id):
        user = users.get(id, {})
        name = user.get("name", "")
        screen_name = user.get("screen_name", id)
        return f"{name} ({screen_name})"

    lines = []
    for trio in trios:
        labels = [label(id) for id in trio]
        lines.append(" --- ".join(labels))

    return "\n".join(lines)

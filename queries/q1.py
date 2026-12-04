def q1_query(db, screen_name="blcklcfr"):
    """
    Return one user's self-threads.
    """
    user = db["users"].find_one({"screen_name": screen_name})
    if not user:
        return f"No account found for @{screen_name}."

    user_id = user["id"]
    user_tweets = list(db["tweets"].find({"user": user_id}).sort("created-at", 1))

    seen = {}
    threads = []
    thread_of = {}
    for tweet in user_tweets:
        seen[tweet["id"]] = tweet
        if tweet.get("reply_to_userid") != user_id:
            continue

        reply_to = tweet.get("reply_to_id")
        if reply_to in thread_of:
            thread = thread_of[reply_to]
            thread["tweets"].append(tweet)
        elif reply_to in seen:
            parent = seen[reply_to]
            thread = {"missing": False, "tweets": [parent, tweet]}
            threads.append(thread)
            thread_of[parent["id"]] = thread
        else:
            thread = {"missing": True, "tweets": [tweet]}
            threads.append(thread)
            thread_of[reply_to] = thread
        thread_of[tweet["id"]] = thread

    threads = [thread for thread in threads if len(thread["tweets"]) >= 2]
    threads.sort(key=lambda thread: thread["tweets"][0].get("created-at"))
    if not threads:
        return f"No self-threads found for {screen_name}."

    name = user.get("name")
    handle = user.get("screen_name")
    blocks = []
    for index, thread in enumerate(threads, start=1):
        lines = [f"THREAD {index}", "-" * 40]
        if thread["missing"]:
            lines.append("[earlier tweets not in dataset]")
        for tweet in thread["tweets"]:
            lines.append(f"created-at: {tweet.get('created-at')}")
            lines.append(f"id: {tweet.get('id')}")
            lines.append(f"reply_to_id: {tweet.get('reply_to_id')}")
            lines.append(f"name: {name}")
            lines.append(f"screen_name: {handle}")
            lines.append(f"text: {tweet.get('text')}")
            lines.append("")
        blocks.append("\n".join(lines).rstrip())

    return "\n\n".join(blocks)
